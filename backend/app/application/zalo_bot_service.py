"""Application service for 2-way Zalo Bot Platform webhook & conversational AI bridge."""

from __future__ import annotations

import hmac
import re
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any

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
from app.application.ports import MerchantReadRepository, ZaloBotClientPort
from app.pii import mask_text

SUPPORTED_TEXT_EVENTS: frozenset[str] = frozenset(
    {"message.text.received", "user_send_text"}
)
MAX_DEDUPE_MESSAGE_IDS = 1024
MAX_HISTORY_TURNS = 6
ORDER_ID_RE = re.compile(r"\bORD-[A-Za-z0-9_-]{3,40}\b", re.IGNORECASE)
ADVISORY_FOOTER = (
    "\n\n[DOSANA · Chỉ mang tính tham khảo — không tự động ghi sổ, "
    "hoàn tiền hay đòi tiền; không chứa PII khách hàng.]"
)


def _format_vnd(amount: int | None) -> str:
    if amount is None:
        return "0 đ"
    return f"{int(amount):,} đ".replace(",", ".")


def _parse_chat_merchant_map(raw: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for item in (raw or "").split(","):
        part = item.strip()
        if not part or ":" not in part:
            continue
        chat_id, merchant_id = part.split(":", 1)
        c_clean = chat_id.strip()
        m_clean = merchant_id.strip()
        if c_clean and m_clean:
            mapping[c_clean] = m_clean
    return mapping


@dataclass(frozen=True)
class IncomingZaloMessage:
    event_name: str
    chat_id: str
    text: str
    message_id: str


class ZaloBotService:
    """Orchestrates Zalo Bot Platform 2-way webhook verification, commands, and AI replies."""

    def __init__(
        self,
        *,
        repository: MerchantReadRepository,
        ai_bridge: AiBridgeService,
        ops_service: OperationsService,
        zalo_client: ZaloBotClientPort,
        webhook_secret: str = "",
        default_merchant_id: str = "",
        default_chat_id: str = "",
        chat_merchant_map: str = "",
        as_of_date: str = "2026-12-02",
        api_base_url: str = "https://bot-api.zaloplatforms.com",
        shared_state: dict[str, Any] | None = None,
    ) -> None:
        self._repository = repository
        self._ai_bridge = ai_bridge
        self._ops_service = ops_service
        self._zalo_client = zalo_client
        self._webhook_secret = webhook_secret.strip()
        self._default_merchant_id = default_merchant_id.strip()
        self._default_chat_id = default_chat_id.strip()
        self._static_chat_map = _parse_chat_merchant_map(chat_merchant_map)
        self._as_of_date = as_of_date
        self._api_base_url = api_base_url.strip()

        state = shared_state if shared_state is not None else {}
        self._state = state
        if "lock" not in self._state:
            self._state["lock"] = threading.Lock()
        if "seen_message_ids" not in self._state:
            self._state["seen_message_ids"] = OrderedDict()
        if "chat_merchants" not in self._state:
            self._state["chat_merchants"] = {}
        if "chat_histories" not in self._state:
            self._state["chat_histories"] = {}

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
                return True
            seen[message_id] = True
            while len(seen) > MAX_DEDUPE_MESSAGE_IDS:
                seen.popitem(last=False)
            return False

    def parse_incoming_event(self, payload: dict[str, Any]) -> IncomingZaloMessage | None:
        if not isinstance(payload, dict):
            return None
        event_name = str(payload.get("event_name") or "").strip()
        if event_name not in SUPPORTED_TEXT_EVENTS:
            return None

        message = payload.get("message")
        if not isinstance(message, dict):
            return None

        from_obj = message.get("from")
        if isinstance(from_obj, dict) and bool(from_obj.get("is_bot")):
            return None

        chat_obj = message.get("chat")
        sender_obj = payload.get("sender")
        chat_id = ""
        if isinstance(chat_obj, dict) and chat_obj.get("id"):
            chat_id = str(chat_obj["id"]).strip()
        elif isinstance(sender_obj, dict) and sender_obj.get("id"):
            chat_id = str(sender_obj["id"]).strip()
        elif isinstance(from_obj, dict) and from_obj.get("id"):
            chat_id = str(from_obj["id"]).strip()

        raw_text = str(message.get("text") or "").strip()
        if not chat_id or not raw_text:
            return None

        message_id = str(
            message.get("message_id") or message.get("msg_id") or ""
        ).strip()
        if self._is_duplicate_message(message_id):
            return None

        return IncomingZaloMessage(
            event_name=event_name,
            chat_id=chat_id,
            text=mask_text(raw_text),
            message_id=message_id,
        )

    def register_webhook(self, webhook_url: str) -> dict[str, Any]:
        clean_url = (webhook_url or "").strip()
        if not clean_url.startswith("https://"):
            raise ValidationError(
                "Webhook URL của Zalo Bot Platform bắt buộc phải dùng HTTPS công khai (https://...)."
            )
        if not self._zalo_client.is_configured():
            raise ValidationError("Chưa cấu hình ZALO_BOT_TOKEN trên backend.")
        if not (8 <= len(self._webhook_secret) <= 256):
            raise ValidationError(
                "ZALO_BOT_WEBHOOK_SECRET phải có độ dài từ 8 đến 256 ký tự theo yêu cầu Zalo Bot Platform."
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

    def _resolve_merchant_id(self, chat_id: str) -> tuple[str | None, list[dict[str, Any]]]:
        merchants = self._list_merchants_safe()
        valid_ids = [str(m["merchant_id"]) for m in merchants if m.get("merchant_id")]
        if not valid_ids:
            return None, merchants

        lock: threading.Lock = self._state["lock"]
        chat_merchants: dict[str, str] = self._state["chat_merchants"]
        with lock:
            selected = chat_merchants.get(chat_id)
        if selected in valid_ids:
            return selected, merchants

        mapped = self._static_chat_map.get(chat_id)
        if mapped in valid_ids:
            return mapped, merchants

        if self._default_merchant_id in valid_ids:
            return self._default_merchant_id, merchants

        return valid_ids[0], merchants

    def _set_chat_merchant(self, chat_id: str, merchant_id: str) -> None:
        lock: threading.Lock = self._state["lock"]
        chat_merchants: dict[str, str] = self._state["chat_merchants"]
        with lock:
            chat_merchants[chat_id] = merchant_id

    def _get_history(self, chat_id: str, merchant_id: str) -> list[dict[str, Any]]:
        lock: threading.Lock = self._state["lock"]
        histories: dict[tuple[str, str], list[dict[str, Any]]] = self._state["chat_histories"]
        with lock:
            return list(histories.get((chat_id, merchant_id), ()))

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
        histories: dict[tuple[str, str], list[dict[str, Any]]] = self._state["chat_histories"]
        key = (chat_id, merchant_id)
        with lock:
            turns = list(histories.get(key, ()))
            turns.append(
                {
                    "role": "user",
                    "content": mask_text(user_text),
                    "merchant_id": merchant_id,
                    "order_id": order_id,
                }
            )
            turns.append(
                {
                    "role": "assistant",
                    "content": mask_text(assistant_text),
                    "merchant_id": merchant_id,
                    "order_id": order_id,
                }
            )
            histories[key] = turns[-(MAX_HISTORY_TURNS * 2) :]

    def _clear_history(self, chat_id: str, merchant_id: str) -> None:
        lock: threading.Lock = self._state["lock"]
        histories: dict[tuple[str, str], list[dict[str, Any]]] = self._state["chat_histories"]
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

    def _format_help(self, merchant_id: str | None) -> str:
        active = merchant_id or "(chưa có dữ liệu)"
        return (
            f"Xin chào! Tôi là trợ lý đối soát DOSANA trên Zalo.\n"
            f"Cửa hàng đang chọn: {active}\n\n"
            "Các lệnh nhanh:\n"
            "• /summary — Xem tóm tắt đối soát trong ngày\n"
            "• /shops — Xem danh sách cửa hàng\n"
            "• /shop <MÃ_CỬA_HÀNG> — Chuyển cửa hàng (vd: /shop MCH-018)\n"
            "• /id — Xem chat_id Zalo của bạn (dùng cấu hình cảnh báo)\n"
            "• /reset — Xóa ngữ cảnh hội thoại hiện tại\n\n"
            "Hoặc nhắn câu hỏi tự nhiên (vd: \"Hôm nay có đơn nào lệch tiền không?\", "
            "\"Giải thích đơn ORD-...\")."
            f"{ADVISORY_FOOTER}"
        )

    def _format_summary(self, merchant_id: str, chat_id: str) -> str:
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

    def _generate_reply(self, incoming: IncomingZaloMessage) -> str:
        text = incoming.text.strip()
        lower = text.lower()

        if lower in ("/id", "id"):
            return (
                f"Chat ID Zalo của bạn là:\n{incoming.chat_id}\n\n"
                "Bạn có thể dán mã này vào biến môi trường ZALO_BOT_DEFAULT_CHAT_ID "
                "để nhận cảnh báo tự động từ nút 'Gửi Zalo' trên web DOSANA."
            )

        try:
            merchant_id, merchants = self._resolve_merchant_id(incoming.chat_id)
        except StorageUnavailableError:
            return (
                "Hệ thống DOSANA chưa sẵn sàng dữ liệu đối soát (DB chưa được khởi tạo). "
                "Vui lòng chạy pipeline đối soát hoặc thử lại sau."
            )

        if lower in ("/start", "/help", "/trogiup", "help"):
            return self._format_help(merchant_id)

        if lower in ("/shops", "/cuahang"):
            if not merchants:
                return "Hiện chưa có cửa hàng nào trong cơ sở dữ liệu DOSANA."
            lines = ["Danh sách cửa hàng hiện có:"]
            for m in merchants[:15]:
                mid = str(m.get("merchant_id") or "")
                name = mask_text(str(m.get("trade_name") or mid))
                marker = " (đang chọn)" if mid == merchant_id else ""
                lines.append(f"• {mid} — {name}{marker}")
            lines.append("\nDùng lệnh: /shop <MÃ_CỬA_HÀNG> để chuyển cửa hàng.")
            return "\n".join(lines)

        if lower.startswith("/shop ") or lower.startswith("/cuahang "):
            target = text.split(None, 1)[1].strip().upper()
            valid_ids = {str(m.get("merchant_id") or "").upper(): str(m.get("merchant_id") or "") for m in merchants}
            if target not in valid_ids:
                return (
                    f"Không tìm thấy cửa hàng '{target}'. "
                    "Gõ /shops để xem danh sách mã cửa hàng hợp lệ."
                )
            canonical_id = valid_ids[target]
            self._set_chat_merchant(incoming.chat_id, canonical_id)
            self._clear_history(incoming.chat_id, canonical_id)
            return f"Đã chuyển sang cửa hàng {canonical_id}. Bạn có thể gõ /summary hoặc đặt câu hỏi ngay."

        if not merchant_id:
            return "Hiện chưa có cửa hàng nào trong dữ liệu DOSANA để tra cứu."

        if lower in ("/reset", "/moi"):
            self._clear_history(incoming.chat_id, merchant_id)
            return f"Đã làm mới lịch sử hội thoại cho cửa hàng {merchant_id}."

        if lower in ("/summary", "/tomtat"):
            return self._format_summary(merchant_id, incoming.chat_id)

        # Natural-language question -> forward to V2 Contextual AI Assistant via AiBridgeService
        order_match = ORDER_ID_RE.search(text)
        order_id = order_match.group(0).upper() if order_match else None
        session = self._build_bot_session(incoming.chat_id, merchant_id)
        history = self._get_history(incoming.chat_id, merchant_id)

        query_payload: dict[str, Any] = {
            "thread_id": f"zalo:{incoming.chat_id}:{merchant_id}",
            "question": text,
            "page_context": {
                "screen_id": "order_detail" if order_id else "overview",
                "merchant_id": merchant_id,
                "order_id": order_id,
                "as_of_date": self._as_of_date,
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
                "hoặc gõ /summary để xem tóm tắt số liệu đối soát trực tiếp."
            )
        except AiServiceTimeoutError:
            return (
                "Trợ lý AI đang mất nhiều thời gian xử lý (dịch vụ AI có thể đang khởi động lại). "
                "Bạn vui lòng thử gửi lại câu hỏi sau khoảng 30 giây hoặc gõ /summary."
            )
        except AiServiceUnavailableError:
            return (
                "Dịch vụ AI DOSANA hiện tạm thời chưa kết nối được. "
                "Bạn vẫn có thể dùng lệnh /summary để xem nhanh tình trạng đối soát hôm nay."
            )
        except ResourceNotFoundError:
            return (
                f"Không tìm thấy dữ liệu cho cửa hàng {merchant_id}. "
                "Gõ /shops để chọn lại cửa hàng."
            )

        answer = mask_text(str(ai_result.get("answer") or "").strip())
        if not answer:
            answer = "Tôi chưa có đủ dữ liệu đối soát để trả lời câu hỏi này."

        evidence_refs = [
            mask_text(str(ref))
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
        disclaimer = mask_text(str(ai_result.get("disclaimer") or "").strip())
        if disclaimer:
            parts.append(f"[{disclaimer}]")
        else:
            parts.append(ADVISORY_FOOTER.strip())
        return "\n\n".join(parts)

    def handle_message(self, incoming: IncomingZaloMessage) -> dict[str, Any]:
        reply_text = mask_text(self._generate_reply(incoming))
        delivery = self._zalo_client.send_message(
            chat_id=incoming.chat_id,
            text=reply_text,
        )
        return {
            "chat_id": incoming.chat_id,
            "message_id": incoming.message_id,
            "delivered": bool(delivery.get("ok")),
            "detail": str(delivery.get("detail") or ""),
            "reply_preview": reply_text[:200],
        }
