"""Outbound HTTP adapter for Zalo Bot Platform (bot-api.zaloplatforms.com)."""

from __future__ import annotations

from typing import Any

import httpx

from app.config import DEFAULT_ZALO_BOT_API_BASE_URL
from app.pii import mask_text

MAX_ZALO_TEXT_CHARS = 1900
MAX_ZALO_CHUNKS = 3
DEFAULT_ZALO_HTTP_TIMEOUT_SECONDS = 10.0


def _chunk_text(text: str, *, max_chars: int = MAX_ZALO_TEXT_CHARS, max_chunks: int = MAX_ZALO_CHUNKS) -> list[str]:
    clean = text.strip()
    if not clean:
        return []
    if len(clean) <= max_chars:
        return [clean]

    chunks: list[str] = []
    remaining = clean
    while remaining and len(chunks) < max_chunks:
        if len(remaining) <= max_chars:
            chunks.append(remaining)
            remaining = ""
            break
        split_at = remaining.rfind("\n", 0, max_chars)
        if split_at < max_chars // 2:
            split_at = remaining.rfind(" ", 0, max_chars)
        if split_at < max_chars // 2:
            split_at = max_chars
        chunks.append(remaining[:split_at].rstrip())
        remaining = remaining[split_at:].lstrip()

    if remaining and chunks:
        suffix = "\n...(xem chi tiết trên ứng dụng DOSANA)"
        head_limit = max(1, max_chars - len(suffix))
        chunks[-1] = chunks[-1][:head_limit].rstrip() + suffix
    return chunks


class HttpZaloBotClient:
    """Implements ZaloBotClientPort with PII masking, chunking (<=2000 chars), and token redaction."""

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
        self._timeout = max(0.5, float(timeout_seconds))
        self._client = client

    def is_configured(self) -> bool:
        return bool(self._token)

    def _endpoint(self, method: str) -> str:
        return f"{self._base_url}/bot{self._token}/{method}"

    def _post_json(self, method: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._token:
            return {
                "ok": False,
                "status_code": 0,
                "detail": "Chưa cấu hình ZALO_BOT_TOKEN.",
            }

        url = self._endpoint(method)
        try:
            if self._client is not None:
                response = self._client.post(url, json=payload, timeout=self._timeout)
            else:
                with httpx.Client(timeout=self._timeout) as client:
                    response = client.post(url, json=payload)
        except httpx.TimeoutException:
            return {
                "ok": False,
                "status_code": 0,
                "detail": f"Zalo Bot API ({method}) quá thời gian phản hồi ({self._timeout:.1f}s).",
            }
        except httpx.HTTPError:
            return {
                "ok": False,
                "status_code": 0,
                "detail": f"Không thể kết nối Zalo Bot API ({method}).",
            }

        body: dict[str, Any] = {}
        try:
            parsed = response.json()
            if isinstance(parsed, dict):
                body = parsed
        except ValueError:
            body = {}

        if 200 <= response.status_code < 300 and body.get("ok", True) is not False:
            return {
                "ok": True,
                "status_code": response.status_code,
                "result": body.get("result"),
                "detail": f"Zalo Bot API ({method}) thành công (HTTP {response.status_code}).",
            }

        api_desc = mask_text(str(body.get("description") or body.get("message") or ""))
        if self._token and self._token in api_desc:
            api_desc = api_desc.replace(self._token, "[REDACTED]")
        detail = f"Zalo Bot API ({method}) trả về lỗi HTTP {response.status_code}."
        if api_desc:
            detail = f"{detail} {api_desc}"
        return {
            "ok": False,
            "status_code": response.status_code,
            "detail": detail,
        }

    def send_message(self, *, chat_id: str, text: str) -> dict[str, Any]:
        clean_chat_id = (chat_id or "").strip()
        if not clean_chat_id:
            return {"ok": False, "status_code": 0, "detail": "Thiếu chat_id người nhận Zalo."}

        masked = mask_text(text)
        chunks = _chunk_text(masked)
        if not chunks:
            return {"ok": False, "status_code": 0, "detail": "Nội dung tin nhắn trống."}

        last_res: dict[str, Any] = {"ok": False, "status_code": 0, "detail": "Không có dữ liệu gửi."}
        sent_chunks = 0
        for chunk in chunks:
            last_res = self._post_json(
                "sendMessage",
                {"chat_id": clean_chat_id, "text": chunk},
            )
            if not last_res.get("ok"):
                return {**last_res, "chunks_sent": sent_chunks}
            sent_chunks += 1
        return {**last_res, "chunks_sent": sent_chunks}

    def set_webhook(self, *, url: str, secret_token: str) -> dict[str, Any]:
        return self._post_json(
            "setWebhook",
            {"url": url.strip(), "secret_token": secret_token.strip()},
        )
