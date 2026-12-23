"""Application service for 2-way Zalo Bot Platform webhook & conversational AI bridge."""

from __future__ import annotations

import hmac
import ipaddress
import logging
import re
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

from app.application.ai_bridge_service import AiBridgeService
from app.application.auth_service import SessionClaims
from app.application.errors import (
    AiConsentDeniedError,
    AiServiceTimeoutError,
    AiServiceUnavailableError,
    AuthorizationError,
    ResourceNotFoundError,
    StorageUnavailableError,
    ValidationError,
)
from app.application.ops_service import OperationsService
from app.application.ports import (
    ConsentWriteRepository,
    MerchantReadRepository,
    ZaloBotClientPort,
)
from app.pii import mask_email, mask_text

logger = logging.getLogger(__name__)

SUPPORTED_TEXT_EVENTS: frozenset[str] = frozenset(
    {"message.text.received", "user_send_text"}
)
MAX_DEDUPE_MESSAGE_IDS = 1024
MAX_CHAT_MERCHANTS = 512
MAX_CHAT_HISTORIES = 512
MAX_HISTORY_TURNS = 6
ORDER_ID_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])(?:ORD|SIM)-[A-Za-z0-9_-]{3,40}\b(?!@)",
    re.IGNORECASE,
)
WEBHOOK_SECRET_RE = re.compile(r"^[A-Za-z0-9_-]{8,256}$")
LEADING_MENTION_CMD_RE = re.compile(
    r"^@\S+(?:\s+\S+)?\s+("
    r"/(?:id|help|start|trogiup|shops|cuahang|summary|tomtat|reset|moi)\s*$"
    r"|/(?:shop|switch|cuahang)\s+\S+\s*$"
    r")",
    re.IGNORECASE,
)
LEADING_SINGLE_MENTION_RE = re.compile(r"^@\S+(?:\s+(.*))?$", re.DOTALL)
ADVISORY_FOOTER = (
    "\n\n[DOSANA · Chỉ mang tính tham khảo — không tự động ghi sổ, "
    "hoàn tiền hay đòi tiền; không chứa PII khách hàng.]"
)


def _format_vnd(amount: int | None) -> str:
    if amount is None:
        return "0 đ"
    return f"{int(amount):,} đ".replace(",", ".")


def _mask_text_preserving(text: str, *, preserve_literal: str | None = None) -> str:
    if not text:
        return ""
    text = mask_email(text)
    spans: list[tuple[int, int]] = [
        (m.start(), m.end()) for m in ORDER_ID_RE.finditer(text)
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


def _parse_chat_merchant_map(raw: str) -> dict[str, tuple[str, ...]]:
    grouped: dict[str, list[str]] = {}
    for item in (raw or "").split(","):
        part = item.strip()
        if not part or ":" not in part:
            continue
        chat_id, merchant_id = part.split(":", 1)
        c_clean = chat_id.strip()
        m_clean = merchant_id.strip()
        if c_clean and m_clean:
            bucket = grouped.setdefault(c_clean, [])
            if m_clean not in bucket:
                bucket.append(m_clean)
    return {cid: tuple(mids) for cid, mids in grouped.items()}


def _is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _extract_id_str(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if _is_strict_int(value):
        return str(value)
    return ""


def _normalize_post_mention_remainder(remainder: str) -> str:
    clean = remainder.strip()
    if not clean:
        return "/help"
    if clean.lower() in ("id", "help"):
        return f"/{clean.lower()}"
    return clean


def _strip_leading_bot_mention(
    raw_text: str,
    message: dict[str, Any],
    *,
    bot_display_name: str = "",
) -> str:
    # Slice unstripped text first when mention metadata provides character offsets.
    mentions = message.get("mentions")
    if isinstance(mentions, list):
        for m in mentions:
            if not isinstance(m, dict):
                continue
            pos = m["pos"] if "pos" in m and m["pos"] is not None else m.get("offset")
            length = m["len"] if "len" in m and m["len"] is not None else m.get("length")
            if (
                _is_strict_int(pos)
                and _is_strict_int(length)
                and pos >= 0
                and length > 0
                and pos + length <= len(raw_text)
                and not raw_text[:pos].strip()
            ):
                return _normalize_post_mention_remainder(raw_text[pos + length :])

    text = raw_text.strip()
    if not text.startswith("@"):
        return text

    clean_bot_name = bot_display_name.strip().lstrip("@")
    if clean_bot_name:
        prefix = f"@{clean_bot_name}"
        if text.lower().startswith(prefix.lower()):
            end_idx = len(prefix)
            if end_idx == len(text) or text[end_idx].isspace():
                return _normalize_post_mention_remainder(text[end_idx:])

    cmd_match = LEADING_MENTION_CMD_RE.match(text)
    if cmd_match:
        return cmd_match.group(1).strip()

    single_match = LEADING_SINGLE_MENTION_RE.match(text)
    if single_match:
        return _normalize_post_mention_remainder(single_match.group(1) or "")
    return text


def _validate_public_https_url(webhook_url: str) -> str:
    clean_url = (webhook_url or "").strip()
    if not clean_url or any(ch.isspace() or ord(ch) < 32 for ch in clean_url):
        raise ValidationError(
            "Webhook URL của Zalo Bot Platform bắt buộc phải dùng HTTPS công khai hợp lệ (https://...)."
        )
    try:
        parsed = urlparse(clean_url)
        port = parsed.port
    except ValueError as exc:
        raise ValidationError(
            "Webhook URL của Zalo Bot Platform không hợp lệ (sai định dạng host hoặc port)."
        ) from exc
    if port is not None and not (1 <= port <= 65535):
        raise ValidationError(
            "Webhook URL của Zalo Bot Platform có cổng (port) không hợp lệ."
        )
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise ValidationError(
            "Webhook URL của Zalo Bot Platform bắt buộc phải dùng HTTPS công khai (https://...)."
        )
    if parsed.username is not None or parsed.password is not None:
        raise ValidationError(
            "Webhook URL không được chứa thông tin xác thực trong URL."
        )
    host = parsed.hostname.lower().rstrip(".")
    if (
        not host
        or host == "localhost"
        or host.endswith(".localhost")
        or host.endswith(".local")
        or host.endswith(".internal")
    ):
        raise ValidationError(
            "Webhook URL phải là tên miền công khai, không chấp nhận localhost hoặc mạng nội bộ."
        )
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        if "." not in host:
            raise ValidationError(
                "Webhook URL phải là tên miền công khai hợp lệ (ví dụ: https://api.example.com/...)."
            )
    else:
        if not ip.is_global:
            raise ValidationError(
                "Webhook URL không chấp nhận địa chỉ IP loopback, nội bộ hoặc link-local."
            )
    return clean_url


@dataclass(frozen=True)
class IncomingZaloMessage:
    event_name: str
    chat_id: str
    text: str
    message_id: str
    order_id: str | None = None


class ZaloBotService:
    """Orchestrates Zalo Bot Platform 2-way webhook verification, commands, and AI replies."""

    def __init__(
        self,
        *,
        repository: MerchantReadRepository,
        ai_bridge: AiBridgeService,
        ops_service: OperationsService,
        zalo_client: ZaloBotClientPort,
        consent_writer: ConsentWriteRepository | None = None,
        webhook_secret: str = "",
        default_merchant_id: str = "",
        default_chat_id: str = "",
        chat_merchant_map: str = "",
        bot_display_name: str = "",
        as_of_date: str = "2026-12-02",
        api_base_url: str = "https://bot-api.zaloplatforms.com",
        shared_state: dict[str, Any] | None = None,
    ) -> None:
        self._repository = repository
        self._ai_bridge = ai_bridge
        self._ops_service = ops_service
        self._zalo_client = zalo_client
        self._consent_writer = consent_writer
        self._webhook_secret = webhook_secret.strip()
        self._default_merchant_id = default_merchant_id.strip()
        self._default_chat_id = default_chat_id.strip()
        self._allowlist_enabled = bool((chat_merchant_map or "").strip())
        self._static_chat_map = _parse_chat_merchant_map(chat_merchant_map)
        self._bot_display_name = bot_display_name.strip()
        self._as_of_date = as_of_date
        self._api_base_url = api_base_url.strip()

        state = shared_state if shared_state is not None else {}
        self._state = state
        lock = self._state.setdefault("lock", threading.Lock())
        with lock:
            if not isinstance(self._state.get("seen_message_ids"), OrderedDict):
                self._state["seen_message_ids"] = OrderedDict(
                    self._state.get("seen_message_ids") or ()
                )
            if not isinstance(self._state.get("chat_merchants"), OrderedDict):
                self._state["chat_merchants"] = OrderedDict(
                    self._state.get("chat_merchants") or ()
                )
            if not isinstance(self._state.get("chat_histories"), OrderedDict):
                self._state["chat_histories"] = OrderedDict(
                    self._state.get("chat_histories") or ()
                )

    def get_status(self) -> dict[str, Any]:
        return {
            "bot_configured": self._zalo_client.is_configured(),
            "webhook_secret_configured": bool(self._webhook_secret),
            "default_chat_configured": bool(self._default_chat_id),
            "default_merchant_id": self._default_merchant_id or None,
            "api_base_url": self._api_base_url,
            "webhook_path": "/api/integrations/zalo/webhook",
        }

    def verify_webhook_secret(self, received_secret: str | None) -> None:
        if not self._webhook_secret:
            raise AuthorizationError(
                "Zalo Bot webhook chưa được cấu hình ZALO_BOT_WEBHOOK_SECRET (fail-closed)."
            )
        candidate = (received_secret or "").strip()
        if not candidate or not hmac.compare_digest(candidate, self._webhook_secret):
            raise AuthorizationError("X-Bot-Api-Secret-Token không hợp lệ.")

    def _is_duplicate_message(self, message_id: str) -> bool:
        if not message_id:
            return False
        lock: threading.Lock = self._state["lock"]
        seen: OrderedDict[str, bool] = self._state["seen_message_ids"]
        with lock:
            if message_id in seen:
                seen.move_to_end(message_id)
                return True
            seen[message_id] = True
            while len(seen) > MAX_DEDUPE_MESSAGE_IDS:
                seen.popitem(last=False)
            return False

    def _forget_message_id(self, message_id: str) -> None:
        if not message_id:
            return
        lock: threading.Lock = self._state["lock"]
        seen: OrderedDict[str, bool] = self._state["seen_message_ids"]
        with lock:
            seen.pop(message_id, None)

    def parse_incoming_event(self, payload: dict[str, Any]) -> IncomingZaloMessage | None:
        if not isinstance(payload, dict):
            return None
        raw_event = payload.get("event_name")
        if not isinstance(raw_event, str):
            return None
        event_name = raw_event.strip()
        if event_name not in SUPPORTED_TEXT_EVENTS and not event_name.endswith(".text.received"):
            return None

        message = payload.get("message")
        if not isinstance(message, dict):
            return None

        from_obj = message.get("from")
        if isinstance(from_obj, dict):
            is_bot_val = from_obj.get("is_bot")
            if is_bot_val is True or (
                isinstance(is_bot_val, str) and is_bot_val.strip().lower() == "true"
            ):
                return None

        chat_obj = message.get("chat")
        sender_obj = payload.get("sender")
        chat_id = ""
        if isinstance(chat_obj, dict):
            chat_id = _extract_id_str(chat_obj.get("id"))
        if not chat_id and isinstance(sender_obj, dict):
            chat_id = _extract_id_str(sender_obj.get("id"))
        if not chat_id and isinstance(from_obj, dict):
            chat_id = _extract_id_str(from_obj.get("id"))

        raw_text_val = message.get("text")
        if not isinstance(raw_text_val, str) or not chat_id or not raw_text_val.strip():
            return None

        normalized_text = _strip_leading_bot_mention(
            raw_text_val,
            message,
            bot_display_name=self._bot_display_name,
        )
        if not normalized_text:
            return None

        message_id = _extract_id_str(
            message.get("message_id")
            if message.get("message_id") is not None
            else message.get("msg_id")
        )
        if self._is_duplicate_message(message_id):
            return None

        # Extract ORD-/SIM- identifier BEFORE masking so >=10-digit order IDs stay intact,
        # while masking emails first so local-parts like ord-admin@shop.vn are never treated as order IDs.
        order_match = ORDER_ID_RE.search(mask_email(normalized_text))
        extracted_order_id = order_match.group(0).upper() if order_match else None

        return IncomingZaloMessage(
            event_name=event_name,
            chat_id=chat_id,
            text=_mask_text_preserving(normalized_text),
            message_id=message_id,
            order_id=extracted_order_id,
        )

    def register_webhook(
        self,
        webhook_url: str,
        *,
        session: SessionClaims | None = None,
    ) -> dict[str, Any]:
        if session is None or session.actor_role != "merchant_owner":
            raise AuthorizationError(
                "Chỉ chủ cửa hàng (merchant_owner) mới được cấu hình Zalo Bot webhook."
            )
        clean_url = _validate_public_https_url(webhook_url)
        if not self._zalo_client.is_configured():
            raise ValidationError("Chưa cấu hình ZALO_BOT_TOKEN trên backend.")
        if not WEBHOOK_SECRET_RE.fullmatch(self._webhook_secret):
            raise ValidationError(
                "ZALO_BOT_WEBHOOK_SECRET phải có độ dài từ 8 đến 256 ký tự "
                "(chỉ gồm chữ cái, chữ số, '_' hoặc '-') theo yêu cầu Zalo Bot Platform."
            )
        result = self._zalo_client.set_webhook(
            url=clean_url,
            secret_token=self._webhook_secret,
        )
        return {
            "ok": bool(result.get("ok")),
            "webhook_url": clean_url,
            "status_code": int(result.get("status_code") or 0),
            "detail": str(result.get("detail") or ""),
        }

    def _list_merchants_safe(self) -> list[dict[str, Any]]:
        self._repository.ensure_ready()
        return self._repository.merchants()

    def _is_allowlist_enabled(self) -> bool:
        return self._allowlist_enabled

    def _allowed_merchants_for_chat(
        self,
        chat_id: str,
        merchants: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        if not self._is_allowlist_enabled():
            return merchants
        allowed_ids = set(self._static_chat_map.get(chat_id, ()))
        if not allowed_ids:
            return []
        return [m for m in merchants if str(m.get("merchant_id") or "") in allowed_ids]

    def _resolve_merchant_id(
        self, chat_id: str
    ) -> tuple[str | None, list[dict[str, Any]], bool]:
        """Returns (active_merchant_id, accessible_merchants, is_chat_authorized)."""
        merchants = self._list_merchants_safe()
        if self._is_allowlist_enabled():
            allowed_merchants = self._allowed_merchants_for_chat(chat_id, merchants)
            if not allowed_merchants:
                return None, [], False
            allowed_ids = [
                str(m["merchant_id"]) for m in allowed_merchants if m.get("merchant_id")
            ]
            if not allowed_ids:
                return None, allowed_merchants, False
            lock: threading.Lock = self._state["lock"]
            chat_merchants: OrderedDict[str, str] = self._state["chat_merchants"]
            with lock:
                selected = chat_merchants.get(chat_id)
                if selected in allowed_ids:
                    chat_merchants.move_to_end(chat_id)
                    return selected, allowed_merchants, True
            return allowed_ids[0], allowed_merchants, True

        valid_ids = [str(m["merchant_id"]) for m in merchants if m.get("merchant_id")]
        if not valid_ids:
            return None, merchants, True

        lock = self._state["lock"]
        chat_merchants = self._state["chat_merchants"]
        with lock:
            selected = chat_merchants.get(chat_id)
            if selected in valid_ids:
                chat_merchants.move_to_end(chat_id)
                return selected, merchants, True

        if self._default_merchant_id in valid_ids:
            return self._default_merchant_id, merchants, True

        return valid_ids[0], merchants, True

    def _set_chat_merchant(self, chat_id: str, merchant_id: str) -> None:
        lock: threading.Lock = self._state["lock"]
        chat_merchants: OrderedDict[str, str] = self._state["chat_merchants"]
        with lock:
            chat_merchants[chat_id] = merchant_id
            chat_merchants.move_to_end(chat_id)
            while len(chat_merchants) > MAX_CHAT_MERCHANTS:
                chat_merchants.popitem(last=False)

    def _get_history(self, chat_id: str, merchant_id: str) -> list[dict[str, Any]]:
        lock: threading.Lock = self._state["lock"]
        histories: OrderedDict[tuple[str, str], list[dict[str, Any]]] = self._state[
            "chat_histories"
        ]
        key = (chat_id, merchant_id)
        with lock:
            turns = histories.get(key)
            if turns is None:
                return []
            histories.move_to_end(key)
            return list(turns)

    def _append_history(
        self,
        chat_id: str,
        merchant_id: str,
        *,
        user_text: str,
        assistant_text: str,
        order_id: str | None = None,
    ) -> None:
        lock: threading.Lock = self._state["lock"]
        histories: OrderedDict[tuple[str, str], list[dict[str, Any]]] = self._state[
            "chat_histories"
        ]
        key = (chat_id, merchant_id)
        with lock:
            turns = list(histories.get(key, ()))
            turns.append(
                {
                    "role": "user",
                    "content": _mask_text_preserving(user_text),
                    "merchant_id": merchant_id,
                    "order_id": order_id,
                }
            )
            turns.append(
                {
                    "role": "assistant",
                    "content": _mask_text_preserving(assistant_text),
                    "merchant_id": merchant_id,
                    "order_id": order_id,
                }
            )
            histories[key] = turns[-(MAX_HISTORY_TURNS * 2) :]
            histories.move_to_end(key)
            while len(histories) > MAX_CHAT_HISTORIES:
                histories.popitem(last=False)

    def _clear_history(self, chat_id: str, merchant_id: str) -> None:
        lock: threading.Lock = self._state["lock"]
        histories: OrderedDict[tuple[str, str], list[dict[str, Any]]] = self._state[
            "chat_histories"
        ]
        with lock:
            histories.pop((chat_id, merchant_id), None)

    @staticmethod
    def _build_bot_session(chat_id: str, merchant_id: str) -> SessionClaims:
        now = int(time.time())
        return SessionClaims(
            sub=f"zalo-bot:{chat_id}",
            profile="merchant_owner",
            actor_role="merchant_owner",
            display_name="Zalo Bot Merchant",
            business_segment="sme",
            auth_provider="demo",
            authorized_merchant_ids=(merchant_id,),
            issued_at=now,
            expires_at=now + 3600,
        )

    def _check_summary_consent(self, merchant_id: str) -> str | None:
        """Fail-closed consent gate for /summary."""
        try:
            consent_rec = self._repository.consent(merchant_id)
        except StorageUnavailableError:
            raise
        except Exception:
            return (
                f"Không thể xác minh trạng thái đồng thuận dữ liệu của cửa hàng {merchant_id} "
                "(fail-closed). Vui lòng thử lại sau."
            )

        if consent_rec is None:
            return (
                f"Không tìm thấy dữ liệu cho cửa hàng {merchant_id}. "
                "Gõ /shops để chọn lại cửa hàng."
            )

        status = str(consent_rec.get("status") or "").upper()
        if status == "REVOKED" or status not in ("GRANTED", "PENDING"):
            return (
                f"Cửa hàng {merchant_id} đã thu hồi đồng thuận dữ liệu (REVOKED) "
                "nên lệnh /summary đang tạm khóa (fail-closed)."
            )

        if self._consent_writer is not None:
            try:
                purpose_summary = self._consent_writer.get_purpose_consents(merchant_id)
            except StorageUnavailableError:
                raise
            except Exception:
                return (
                    f"Không thể xác minh trạng thái đồng thuận dữ liệu của cửa hàng {merchant_id} "
                    "(fail-closed). Vui lòng thử lại sau."
                )
            if purpose_summary is None:
                return (
                    f"Không tìm thấy dữ liệu cho cửa hàng {merchant_id}. "
                    "Gõ /shops để chọn lại cửa hàng."
                )
            if purpose_summary.get("system_revoked"):
                return (
                    f"Cửa hàng {merchant_id} đã thu hồi đồng thuận dữ liệu (REVOKED) "
                    "nên lệnh /summary đang tạm khóa (fail-closed)."
                )
            purposes = purpose_summary.get("purposes") or {}
            revoked_purposes = purpose_summary.get("revoked_purposes") or {}
            latest = purpose_summary.get("latest") or {}
            data_processing_revoked = bool(
                revoked_purposes.get("data_processing", False)
            ) or (
                purpose_summary.get("has_records")
                and not bool(purposes.get("data_processing", False))
                and str(latest.get("status") or "").upper() == "REVOKED"
                and str(latest.get("purpose") or "").strip().lower() == "data_processing"
            )
            if data_processing_revoked:
                return (
                    f"Cửa hàng {merchant_id} đã thu hồi quyền xử lý dữ liệu 'data_processing' "
                    "nên lệnh /summary đang tạm khóa (fail-closed)."
                )

        return None

    def _resolve_as_of_date(self, merchant_id: str, session: SessionClaims) -> str:
        try:
            summary = self._ops_service.get_daily_summary(
                merchant_id, session=session, force_refresh=False
            )
            dynamic_date = str(summary.get("as_of_date") or "").strip()
            if dynamic_date:
                return dynamic_date
        except (ResourceNotFoundError, StorageUnavailableError):
            pass
        return self._as_of_date

    def _format_help(
        self, merchant_id: str | None, *, authorized: bool = True
    ) -> str:
        if not authorized:
            active = "(chưa liên kết cửa hàng)"
        else:
            active = merchant_id or "(chưa có dữ liệu)"
        return (
            f"Xin chào! Tôi là trợ lý đối soát DOSANA trên Zalo.\n"
            f"Cửa hàng đang chọn: {active}\n\n"
            "Các lệnh nhanh:\n"
            "• /summary — Xem tóm tắt đối soát trong ngày\n"
            "• /shops — Xem danh sách cửa hàng\n"
            "• /shop <MÃ_CỬA_HÀNG> — Chuyển cửa hàng (vd: /shop MCH-018)\n"
            "• /id — Xem mã chat Zalo của bạn (dùng liên kết nhận cảnh báo)\n"
            "• /reset — Xóa ngữ cảnh hội thoại hiện tại\n\n"
            "Hoặc nhắn câu hỏi tự nhiên (vd: \"Hôm nay có đơn nào lệch tiền không?\", "
            "\"Giải thích đơn ORD-...\")."
            f"{ADVISORY_FOOTER}"
        )

    def _format_summary(self, merchant_id: str, chat_id: str) -> str:
        consent_denial = self._check_summary_consent(merchant_id)
        if consent_denial is not None:
            return consent_denial + ADVISORY_FOOTER

        session = self._build_bot_session(chat_id, merchant_id)
        summary = self._ops_service.get_daily_summary(
            merchant_id, session=session, force_refresh=False
        )
        lines = [
            f"[DOSANA] Tóm tắt đối soát {merchant_id} ({summary['as_of_date']})",
            str(summary.get("headline_vi") or ""),
            f"• P1 thu thừa / cần hoàn sớm: {summary['p1_overpaid_count']} đơn ({_format_vnd(summary['p1_overpaid_vnd'])})",
            f"• Sai lệch quá hạn cần xử lý: {summary['overdue_discrepancy_count']} đơn ({_format_vnd(summary['overdue_discrepancy_vnd'])})",
            f"• Đang đối soát (IN_TRANSIT): {summary['in_transit_count']} đơn ({_format_vnd(summary['in_transit_vnd'])})",
        ]
        return "\n".join(lines) + ADVISORY_FOOTER

    def _generate_reply_with_preserve(
        self, incoming: IncomingZaloMessage
    ) -> tuple[str, str | None]:
        text = incoming.text.strip()
        lower = text.lower()

        if lower in ("/id", "id"):
            return (
                (
                    f"Chat ID Zalo của bạn là:\n{incoming.chat_id}\n\n"
                    "Bạn có thể gửi mã này cho quản trị viên DOSANA để liên kết "
                    "nhận cảnh báo đối soát tự động trên Zalo."
                ),
                incoming.chat_id,
            )

        try:
            merchant_id, merchants, authorized = self._resolve_merchant_id(
                incoming.chat_id
            )
        except StorageUnavailableError:
            return (
                "Hệ thống DOSANA chưa sẵn sàng dữ liệu đối soát (DB chưa được khởi tạo). "
                "Vui lòng chạy pipeline đối soát hoặc thử lại sau.",
                None,
            )

        if lower in ("/start", "/help", "/trogiup", "help"):
            return self._format_help(merchant_id, authorized=authorized), None

        if not authorized:
            return (
                "Tài khoản Zalo này chưa được cấp quyền truy cập cửa hàng nào trong DOSANA. "
                "Bạn chỉ có thể dùng lệnh /id để lấy mã chat gửi quản trị viên hoặc /help để xem hướng dẫn.",
                None,
            )

        if lower in ("/shops", "/cuahang"):
            if not merchants:
                return "Hiện chưa có cửa hàng nào trong cơ sở dữ liệu DOSANA.", None
            lines = ["Danh sách cửa hàng hiện có:"]
            for m in merchants[:15]:
                mid = str(m.get("merchant_id") or "")
                name = _mask_text_preserving(str(m.get("trade_name") or mid))
                marker = " (đang chọn)" if mid == merchant_id else ""
                lines.append(f"• {mid} — {name}{marker}")
            lines.append("\nDùng lệnh: /shop <MÃ_CỬA_HÀNG> để chuyển cửa hàng.")
            return "\n".join(lines), None

        if (
            lower.startswith("/shop ")
            or lower.startswith("/switch ")
            or lower.startswith("/cuahang ")
        ):
            target = text.split(None, 1)[1].strip().upper()
            valid_ids = {
                str(m.get("merchant_id") or "").upper(): str(m.get("merchant_id") or "")
                for m in merchants
            }
            if target not in valid_ids:
                if self._is_allowlist_enabled():
                    return (
                        f"Tài khoản Zalo này không có quyền truy cập cửa hàng '{target}'. "
                        "Gõ /shops để xem các cửa hàng được phép truy cập.",
                        None,
                    )
                return (
                    f"Không tìm thấy cửa hàng '{target}'. "
                    "Gõ /shops để xem danh sách mã cửa hàng hợp lệ.",
                    None,
                )
            canonical_id = valid_ids[target]
            self._set_chat_merchant(incoming.chat_id, canonical_id)
            self._clear_history(incoming.chat_id, canonical_id)
            return (
                f"Đã chuyển sang cửa hàng {canonical_id}. Bạn có thể gõ /summary hoặc đặt câu hỏi ngay.",
                None,
            )

        if not merchant_id:
            return "Hiện chưa có cửa hàng nào trong dữ liệu DOSANA để tra cứu.", None

        if lower in ("/reset", "/moi"):
            self._clear_history(incoming.chat_id, merchant_id)
            return f"Đã làm mới lịch sử hội thoại cho cửa hàng {merchant_id}.", None

        if lower in ("/summary", "/tomtat"):
            return self._format_summary(merchant_id, incoming.chat_id), None

        # Natural-language question -> forward to V2 Contextual AI Assistant via AiBridgeService
        order_id = incoming.order_id
        if not order_id:
            order_match = ORDER_ID_RE.search(text)
            order_id = order_match.group(0).upper() if order_match else None

        session = self._build_bot_session(incoming.chat_id, merchant_id)
        history = self._get_history(incoming.chat_id, merchant_id)
        effective_as_of = self._resolve_as_of_date(merchant_id, session)

        query_payload: dict[str, Any] = {
            "thread_id": f"zalo:{incoming.chat_id}:{merchant_id}",
            "question": text,
            "page_context": {
                "screen_id": "order_detail" if order_id else "overview",
                "merchant_id": merchant_id,
                "order_id": order_id,
                "as_of_date": effective_as_of,
                "mode": "standard",
                "filters": {},
            },
            "history": history,
            "locale": "vi",
        }

        try:
            ai_result = self._ai_bridge.assistant_query(query_payload, session=session)
        except AiConsentDeniedError:
            return (
                f"Cửa hàng {merchant_id} chưa cấp quyền (hoặc đã thu hồi quyền) 'ai_explanation' "
                "trong hệ thống DOSANA nên trợ lý AI đang tạm khóa (fail-closed).\n"
                "Vui lòng mở web DOSANA -> mục Đồng thuận dữ liệu (Consent) để bật quyền AI, "
                "hoặc gõ /summary để xem tóm tắt số liệu đối soát trực tiếp.",
                None,
            )
        except AiServiceTimeoutError:
            return (
                "Trợ lý AI đang mất nhiều thời gian xử lý (dịch vụ AI có thể đang khởi động lại). "
                "Bạn vui lòng thử gửi lại câu hỏi sau khoảng 30 giây hoặc gõ /summary.",
                None,
            )
        except AiServiceUnavailableError:
            return (
                "Dịch vụ AI DOSANA hiện tạm thời chưa kết nối được. "
                "Bạn vẫn có thể dùng lệnh /summary để xem nhanh tình trạng đối soát hôm nay.",
                None,
            )
        except ResourceNotFoundError:
            if order_id:
                return (
                    f"Không tìm thấy đơn hàng {order_id} trong dữ liệu cửa hàng {merchant_id}. "
                    "Vui lòng kiểm tra lại mã đơn hoặc gõ /summary để xem tổng quan.",
                    None,
                )
            return (
                f"Không tìm thấy dữ liệu cho cửa hàng {merchant_id}. "
                "Gõ /shops để chọn lại cửa hàng.",
                None,
            )

        answer = _mask_text_preserving(str(ai_result.get("answer") or "").strip())
        if not answer:
            answer = "Tôi chưa có đủ dữ liệu đối soát để trả lời câu hỏi này."

        evidence_refs = [
            _mask_text_preserving(str(ref))
            for ref in (ai_result.get("evidence_refs") or ())
            if ref
        ][:5]
        self._append_history(
            incoming.chat_id,
            merchant_id,
            user_text=text,
            assistant_text=answer,
            order_id=order_id,
        )

        parts = [answer]
        if evidence_refs:
            parts.append("Chứng từ tham chiếu: " + ", ".join(evidence_refs))
        disclaimer = _mask_text_preserving(str(ai_result.get("disclaimer") or "").strip())
        if disclaimer:
            parts.append(f"[{disclaimer}]")
        else:
            parts.append(ADVISORY_FOOTER.strip())
        return "\n\n".join(parts), None

    def _generate_reply(self, incoming: IncomingZaloMessage) -> str:
        reply_text, _ = self._generate_reply_with_preserve(incoming)
        return reply_text

    def handle_message(self, incoming: IncomingZaloMessage) -> dict[str, Any]:
        preserve_literal: str | None = None
        try:
            raw_reply, preserve_literal = self._generate_reply_with_preserve(incoming)
        except Exception:
            logger.exception(
                "Unexpected error generating Zalo Bot reply for message_id=%s",
                incoming.message_id or "-",
            )
            raw_reply = (
                "Xin lỗi, hệ thống DOSANA gặp sự cố tạm thời khi xử lý yêu cầu của bạn. "
                "Vui lòng thử lại sau hoặc gõ /help để xem các lệnh hỗ trợ."
                f"{ADVISORY_FOOTER}"
            )
            preserve_literal = None

        reply_text = _mask_text_preserving(raw_reply, preserve_literal=preserve_literal)
        try:
            if preserve_literal is not None:
                delivery = self._zalo_client.send_message(
                    chat_id=incoming.chat_id,
                    text=reply_text,
                    preserve_literal=preserve_literal,
                )
            else:
                delivery = self._zalo_client.send_message(
                    chat_id=incoming.chat_id,
                    text=reply_text,
                )
        except Exception:
            logger.exception(
                "Unexpected error sending Zalo Bot reply for message_id=%s",
                incoming.message_id or "-",
            )
            delivery = {
                "ok": False,
                "status_code": 0,
                "detail": "Lỗi gửi phản hồi tới Zalo Bot API.",
            }

        delivered = bool(delivery.get("ok"))
        chunks_sent = int(delivery.get("chunks_sent") or 0)
        if not delivered and chunks_sent == 0:
            self._forget_message_id(incoming.message_id)

        return {
            "chat_id": incoming.chat_id,
            "message_id": incoming.message_id,
            "delivered": delivered,
            "detail": str(delivery.get("detail") or ""),
            "reply_preview": reply_text[:200],
        }
