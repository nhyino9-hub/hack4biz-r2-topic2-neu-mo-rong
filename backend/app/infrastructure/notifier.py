"""Outbound notification adapter for Zalo/Email webhooks or sandbox audit mode."""

from __future__ import annotations

import httpx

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
    ) -> None:
        self._zalo_url = zalo_webhook_url.strip()
        self._email_url = email_webhook_url.strip()
        self._timeout = max(
            MIN_NOTIFIER_TIMEOUT_SECONDS,
            min(float(timeout_seconds), MAX_NOTIFIER_TIMEOUT_SECONDS),
        )
        self._client = client

    def _target_url(self, channel: str) -> str:
        if channel == "zalo":
            return self._zalo_url
        if channel == "email":
            return self._email_url
        return ""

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
        except httpx.HTTPError:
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
