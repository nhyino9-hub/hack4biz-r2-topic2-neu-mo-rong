"""Outbound notification adapter for Zalo/Email webhooks or sandbox audit mode."""

from __future__ import annotations

import httpx

from app.application.ports import ZaloBotClientPort
from app.pii import mask_text

MAX_NOTIFIER_TIMEOUT_SECONDS = 5.0
MIN_NOTIFIER_TIMEOUT_SECONDS = 0.2


class HttpNotificationAdapter:
    """Implements NotificationPort with bounded timeout (<=5s) and defense-in-depth PII masking."""

    def __init__(
        self,
        *,
        zalo_webhook_url: str = "",
        email_webhook_url: str = "",
        timeout_seconds: float = MAX_NOTIFIER_TIMEOUT_SECONDS,
        client: httpx.Client | None = None,
        zalo_bot_client: ZaloBotClientPort | None = None,
        zalo_default_chat_id: str = "",
        zalo_default_merchant_id: str = "",
        merchant_chat_map: dict[str, str] | None = None,
        allowlist_enabled: bool = False,
    ) -> None:
        self._zalo_url = zalo_webhook_url.strip()
        self._email_url = email_webhook_url.strip()
        self._timeout = max(
            MIN_NOTIFIER_TIMEOUT_SECONDS,
            min(float(timeout_seconds), MAX_NOTIFIER_TIMEOUT_SECONDS),
        )
        self._client = client
        self._zalo_bot_client = zalo_bot_client
        self._zalo_default_chat_id = zalo_default_chat_id.strip()
        self._zalo_default_merchant_id = zalo_default_merchant_id.strip()
        self._merchant_chat_map: dict[str, str] = {
            str(mid).strip(): str(cid).strip()
            for mid, cid in (merchant_chat_map or {}).items()
            if str(mid).strip() and str(cid).strip()
        }
        self._allowlist_enabled = bool(allowlist_enabled)

    def _target_url(self, channel: str) -> str:
        if channel == "zalo":
            return self._zalo_url
        if channel == "email":
            return self._email_url
        return ""

    def _resolve_zalo_bot_chat_id(self, merchant_id: str) -> str:
        clean_mid = (merchant_id or "").strip()
        if self._allowlist_enabled or self._merchant_chat_map:
            return self._merchant_chat_map.get(clean_mid, "")

        if not self._zalo_default_chat_id:
            return ""

        # When default_merchant_id is bound, restrict default_chat_id to that merchant
        # to prevent cross-merchant alert leaks.
        if self._zalo_default_merchant_id and self._zalo_default_merchant_id != clean_mid:
            return ""
        return self._zalo_default_chat_id

    def send(
        self,
        *,
        channel: str,
        merchant_id: str,
        subject: str,
        message: str,
        metadata: dict,
    ) -> dict:
        masked_subject = mask_text(subject)
        masked_message = mask_text(message)
        target_url = self._target_url(channel)

        if not target_url:
            if (
                channel == "zalo"
                and self._zalo_bot_client is not None
                and self._zalo_bot_client.is_configured()
            ):
                target_chat_id = self._resolve_zalo_bot_chat_id(merchant_id)
                if target_chat_id:
                    bot_text = f"{masked_subject}\n\n{masked_message}"
                    bot_res = self._zalo_bot_client.send_message(
                        chat_id=target_chat_id,
                        text=bot_text,
                    )
                    if bot_res.get("ok"):
                        return {
                            "delivered": True,
                            "mode": "zalo_bot",
                            "status": "SENT",
                            "detail": str(
                                bot_res.get("detail")
                                or "Đã gửi cảnh báo qua Zalo Bot Platform."
                            ),
                        }
                    return {
                        "delivered": False,
                        "mode": "zalo_bot",
                        "status": "FAILED",
                        "detail": str(
                            bot_res.get("detail")
                            or "Gửi cảnh báo qua Zalo Bot Platform thất bại."
                        ),
                    }

            return {
                "delivered": True,
                "mode": "sandbox",
                "status": "SANDBOX_LOGGED",
                "detail": "Đã ghi nhận cảnh báo ở chế độ Sandbox (chưa cấu hình webhook thật).",
            }

        payload = {
            "channel": channel,
            "merchant_id": merchant_id,
            "subject": masked_subject,
            "message": masked_message,
            "metadata": metadata,
            "advisory_only": True,
        }

        try:
            if self._client is not None:
                response = self._client.post(
                    target_url, json=payload, timeout=self._timeout
                )
            else:
                with httpx.Client(timeout=self._timeout) as client:
                    response = client.post(target_url, json=payload)
        except httpx.TimeoutException:
            return {
                "delivered": False,
                "mode": "webhook",
                "status": "FAILED",
                "detail": f"Webhook {channel} quá thời gian phản hồi ({self._timeout:.1f}s).",
            }
        except (httpx.InvalidURL, httpx.HTTPError):
            return {
                "delivered": False,
                "mode": "webhook",
                "status": "FAILED",
                "detail": f"Không thể kết nối webhook {channel}.",
            }

        if 200 <= response.status_code < 300:
            return {
                "delivered": True,
                "mode": "webhook",
                "status": "SENT",
                "detail": f"Đã gửi cảnh báo qua webhook {channel} (HTTP {response.status_code}).",
            }
        return {
            "delivered": False,
            "mode": "webhook",
            "status": "FAILED",
            "detail": f"Webhook {channel} trả về lỗi HTTP {response.status_code}.",
        }
