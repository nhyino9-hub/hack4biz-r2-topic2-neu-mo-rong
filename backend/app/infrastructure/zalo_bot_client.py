"""Outbound HTTP adapter for Zalo Bot Platform (bot-api.zaloplatforms.com)."""

from __future__ import annotations

import logging
import re
import threading
import time
from typing import Any

import httpx

from app.config import DEFAULT_ZALO_BOT_API_BASE_URL
from app.pii import mask_email, mask_text

MAX_ZALO_TEXT_CHARS = 1900
MAX_ZALO_CHUNKS = 3
DEFAULT_ZALO_HTTP_TIMEOUT_SECONDS = 10.0
MIN_ZALO_HTTP_TIMEOUT_SECONDS = 0.2

TRUNCATION_ADVISORY_SUFFIX = (
    "\n...(xem chi tiết trên ứng dụng DOSANA)\n"
    "[DOSANA · Chỉ mang tính tham khảo (advisory-only) — "
    "không tự động ghi sổ, hoàn tiền hay đòi tiền.]"
)

_BOT_TOKEN_PATH_RE = re.compile(r"(/bot)([^/\s\"']+)(/)")
_ORDER_ID_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])(?:ORD|SIM)-[A-Za-z0-9_-]{3,40}\b(?!@)",
    re.IGNORECASE,
)

_TOKEN_FILTER_LOCK = threading.Lock()
_REGISTERED_TOKENS: set[str] = set()
_MAX_REGISTERED_TOKENS = 64


def _register_token_for_log_redaction(token: str) -> None:
    clean = token.strip()
    if not clean:
        return
    with _TOKEN_FILTER_LOCK:
        if len(_REGISTERED_TOKENS) >= _MAX_REGISTERED_TOKENS and clean not in _REGISTERED_TOKENS:
            _REGISTERED_TOKENS.clear()
        _REGISTERED_TOKENS.add(clean)


def _redact_token(text: str, token: str = "") -> str:
    if not text:
        return ""
    redacted = _BOT_TOKEN_PATH_RE.sub(r"\1[REDACTED]\3", text)
    if token:
        redacted = redacted.replace(token, "[REDACTED]")
    return redacted


def _redact_for_log(value: str) -> str:
    redacted = _BOT_TOKEN_PATH_RE.sub(r"\1[REDACTED]\3", value)
    with _TOKEN_FILTER_LOCK:
        tokens = tuple(_REGISTERED_TOKENS)
    for token in tokens:
        if token in redacted:
            redacted = redacted.replace(token, "[REDACTED]")
    return redacted


class _ZaloBotTokenLogFilter(logging.Filter):
    """Prevents Zalo Bot tokens embedded in URL paths from appearing in httpx/httpcore logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = _redact_for_log(record.msg)
        args = record.args
        if isinstance(args, tuple):
            new_args = []
            changed = False
            for item in args:
                if isinstance(item, (int, float)) and not isinstance(item, bool):
                    new_args.append(item)
                    continue
                rendered = str(item)
                sanitized = _redact_for_log(rendered)
                if sanitized != rendered:
                    new_args.append(sanitized)
                    changed = True
                else:
                    new_args.append(item)
            if changed:
                record.args = tuple(new_args)
        elif isinstance(args, dict):
            new_dict: dict[Any, Any] = {}
            changed = False
            for key, item in args.items():
                if isinstance(item, (int, float)) and not isinstance(item, bool):
                    new_dict[key] = item
                    continue
                rendered = str(item)
                sanitized = _redact_for_log(rendered)
                if sanitized != rendered:
                    new_dict[key] = sanitized
                    changed = True
                else:
                    new_dict[key] = item
            if changed:
                record.args = new_dict
        elif args is not None and not isinstance(args, (int, float)):
            rendered = str(args)
            sanitized = _redact_for_log(rendered)
            if sanitized != rendered:
                record.args = sanitized
        return True


def _ensure_httpx_log_filter() -> None:
    with _TOKEN_FILTER_LOCK:
        for logger_name in (
            "httpx",
            "httpcore",
            "httpcore.http11",
            "httpcore.http2",
            "httpcore.connection",
            "httpcore.proxy",
            "httpcore.socks",
        ):
            target = logging.getLogger(logger_name)
            if not any(isinstance(f, _ZaloBotTokenLogFilter) for f in target.filters):
                target.addFilter(_ZaloBotTokenLogFilter())


_ensure_httpx_log_filter()


def _mask_text_preserving(text: str, *, preserve_literal: str | None = None) -> str:
    if not text:
        return ""
    text = mask_email(text)
    spans: list[tuple[int, int]] = [
        (m.start(), m.end()) for m in _ORDER_ID_RE.finditer(text)
    ]
    literal = (preserve_literal or "").strip()
    if literal:
        pattern = (
            rf"(?<!\d){re.escape(literal)}(?!\d)"
            if literal.isdigit()
            else re.escape(literal)
        )
        for m in re.finditer(pattern, text):
            spans.append((m.start(), m.end()))

    if not spans:
        return mask_text(text)

    spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    merged: list[tuple[int, int]] = []
    for start, end in spans:
        if not merged or start >= merged[-1][1]:
            merged.append((start, end))

    parts: list[str] = []
    cursor = 0
    for start, end in merged:
        if start > cursor:
            parts.append(mask_text(text[cursor:start]))
        parts.append(text[start:end])
        cursor = end
    if cursor < len(text):
        parts.append(mask_text(text[cursor:]))
    return "".join(parts)


def _utf16_len(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def _utf16_cut_index(text: str, max_units: int) -> int:
    if max_units <= 0:
        return 0
    units = 0
    for idx, ch in enumerate(text):
        ch_units = 2 if ord(ch) > 0xFFFF else 1
        if units + ch_units > max_units:
            return idx
        units += ch_units
    return len(text)


def _chunk_text(
    text: str,
    *,
    max_chars: int = MAX_ZALO_TEXT_CHARS,
    max_chunks: int = MAX_ZALO_CHUNKS,
) -> list[str]:
    clean = text.strip()
    if not clean:
        return []
    if _utf16_len(clean) <= max_chars:
        return [clean]

    chunks: list[str] = []
    remaining = clean
    while remaining and len(chunks) < max_chunks:
        if _utf16_len(remaining) <= max_chars:
            chunks.append(remaining)
            remaining = ""
            break
        cut_idx = _utf16_cut_index(remaining, max_chars)
        if cut_idx <= 0:
            cut_idx = 1
        split_at = remaining.rfind("\n", 0, cut_idx)
        if split_at < cut_idx // 2:
            split_at = remaining.rfind(" ", 0, cut_idx)
        if split_at < cut_idx // 2:
            split_at = cut_idx
        piece = remaining[:split_at].rstrip()
        if piece:
            chunks.append(piece)
        remaining = remaining[split_at:].lstrip()

    if remaining and chunks:
        suffix = TRUNCATION_ADVISORY_SUFFIX
        suffix_units = _utf16_len(suffix)
        if max_chars <= suffix_units:
            chunks[-1] = suffix[: _utf16_cut_index(suffix, max_chars)]
        else:
            head_limit = max_chars - suffix_units
            head_cut = _utf16_cut_index(chunks[-1], head_limit)
            chunks[-1] = chunks[-1][:head_cut].rstrip() + suffix
    return chunks


def _is_zalo_api_success(status_code: int, body: dict[str, Any]) -> bool:
    if not (200 <= status_code < 300):
        return False
    has_ok = "ok" in body
    has_error = "error" in body
    if not has_ok and not has_error:
        return False
    if has_ok and body["ok"] is not True:
        return False
    if has_error:
        err_val = body["error"]
        if isinstance(err_val, bool) or err_val != 0:
            return False
    return True


class HttpZaloBotClient:
    """Implements ZaloBotClientPort with PII masking, UTF-16 chunking, and token redaction."""

    def __init__(
        self,
        *,
        bot_token: str = "",
        api_base_url: str = DEFAULT_ZALO_BOT_API_BASE_URL,
        timeout_seconds: float = DEFAULT_ZALO_HTTP_TIMEOUT_SECONDS,
        client: httpx.Client | None = None,
    ) -> None:
        self._token = bot_token.strip()
        self._base_url = (api_base_url.strip() or DEFAULT_ZALO_BOT_API_BASE_URL).rstrip("/")
        self._timeout = max(MIN_ZALO_HTTP_TIMEOUT_SECONDS, float(timeout_seconds))
        self._client = client
        _ensure_httpx_log_filter()
        _register_token_for_log_redaction(self._token)

    def is_configured(self) -> bool:
        return bool(self._token)

    def _endpoint(self, method: str) -> str:
        return f"{self._base_url}/bot{self._token}/{method}"

    def _post_json(
        self,
        method: str,
        payload: dict[str, Any],
        *,
        timeout_seconds: float | None = None,
        active_client: httpx.Client | None = None,
    ) -> dict[str, Any]:
        if not self._token:
            return {
                "ok": False,
                "status_code": 0,
                "detail": "Chưa cấu hình ZALO_BOT_TOKEN.",
            }

        effective_timeout = (
            self._timeout
            if timeout_seconds is None
            else max(0.05, float(timeout_seconds))
        )
        url = self._endpoint(method)
        client = active_client or self._client
        try:
            if client is not None:
                response = client.post(url, json=payload, timeout=effective_timeout)
            else:
                with httpx.Client(timeout=effective_timeout) as managed_client:
                    response = managed_client.post(url, json=payload)
        except httpx.TimeoutException:
            return {
                "ok": False,
                "status_code": 0,
                "detail": f"Zalo Bot API ({method}) quá thời gian phản hồi ({self._timeout:.1f}s).",
            }
        except httpx.InvalidURL:
            return {
                "ok": False,
                "status_code": 0,
                "detail": f"URL Zalo Bot API ({method}) không hợp lệ.",
            }
        except httpx.HTTPError:
            return {
                "ok": False,
                "status_code": 0,
                "detail": f"Không thể kết nối Zalo Bot API ({method}).",
            }

        try:
            parsed = response.json()
        except ValueError:
            parsed = None

        if not isinstance(parsed, dict):
            return {
                "ok": False,
                "status_code": response.status_code,
                "detail": (
                    f"Zalo Bot API ({method}) trả về phản hồi không phải JSON hợp lệ "
                    f"(HTTP {response.status_code})."
                ),
            }

        body = parsed
        if _is_zalo_api_success(response.status_code, body):
            return {
                "ok": True,
                "status_code": response.status_code,
                "result": body.get("result"),
                "detail": f"Zalo Bot API ({method}) thành công (HTTP {response.status_code}).",
            }

        raw_desc = str(
            body.get("description")
            or body.get("message")
            or body.get("error_message")
            or ""
        )
        # Redact token BEFORE mask_text so numeric-prefix tokens (e.g. 123456789012:secret)
        # are never partially mutated into unmatchable strings before redaction.
        api_desc = _mask_text_preserving(_redact_token(raw_desc, self._token))
        detail = f"Zalo Bot API ({method}) trả về lỗi HTTP {response.status_code}."
        if api_desc:
            detail = f"{detail} {api_desc}"
        return {
            "ok": False,
            "status_code": response.status_code,
            "detail": detail,
        }

    def send_message(
        self,
        *,
        chat_id: str,
        text: str,
        preserve_literal: str | None = None,
    ) -> dict[str, Any]:
        clean_chat_id = (chat_id or "").strip()
        if not clean_chat_id:
            return {"ok": False, "status_code": 0, "detail": "Thiếu chat_id người nhận Zalo."}

        redacted = _redact_token(text, self._token)
        masked = _mask_text_preserving(redacted, preserve_literal=preserve_literal)
        chunks = _chunk_text(masked)
        if not chunks:
            return {"ok": False, "status_code": 0, "detail": "Nội dung tin nhắn trống."}

        deadline = time.monotonic() + self._timeout
        last_res: dict[str, Any] = {
            "ok": False,
            "status_code": 0,
            "detail": "Không có dữ liệu gửi.",
        }
        sent_chunks = 0

        def _send_all(active_client: httpx.Client) -> dict[str, Any]:
            nonlocal last_res, sent_chunks
            for chunk in chunks:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return {
                        "ok": False,
                        "status_code": 0,
                        "detail": (
                            f"Zalo Bot API (sendMessage) quá thời gian phản hồi ({self._timeout:.1f}s)."
                        ),
                        "chunks_sent": sent_chunks,
                    }
                last_res = self._post_json(
                    "sendMessage",
                    {"chat_id": clean_chat_id, "text": chunk},
                    timeout_seconds=remaining,
                    active_client=active_client,
                )
                if not last_res.get("ok"):
                    return {**last_res, "chunks_sent": sent_chunks}
                sent_chunks += 1
            return {**last_res, "chunks_sent": sent_chunks}

        if self._client is not None:
            return _send_all(self._client)
        with httpx.Client(timeout=self._timeout) as managed_client:
            return _send_all(managed_client)

    def set_webhook(self, *, url: str, secret_token: str) -> dict[str, Any]:
        return self._post_json(
            "setWebhook",
            {"url": url.strip(), "secret_token": secret_token.strip()},
        )
