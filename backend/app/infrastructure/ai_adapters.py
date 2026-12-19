from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Callable

from app.application.errors import AiUnavailable, AiUnavailableError

MOCK_SOURCE = "mock"
HTTP_SOURCE = "http"
MOCK_MODEL = "mock-template-v1"
DEFAULT_HTTP_MODEL = "gemini-2.5-flash"

EXPLAIN_DISCLAIMER = (
    "Nội dung chỉ mang tính tư vấn, cần người có thẩm quyền xác nhận trước khi hành động."
)
DRAFT_DISCLAIMER = (
    "Bản nháp chỉ mang tính tư vấn, cần người có thẩm quyền xem xét trước khi gửi."
)


def _format_vnd(amount: object) -> str:
    return f"{int(amount):,}".replace(",", ".")


class MockAiAdvisor:
    source = MOCK_SOURCE
    model = MOCK_MODEL

    def explain_order(self, order_payload: dict) -> dict:
        order_id = str(order_payload["order_id"])
        merchant_id = str(order_payload["merchant_id"])
        root_cause = str(order_payload["root_cause_code"])
        amount = _format_vnd(order_payload["open_exposure_vnd"])
        approval_level = int(order_payload["approval_level"])
        return {
            "what_happened": (
                f"Đơn {order_id} của cửa hàng {merchant_id} có sai lệch mở "
                f"{amount} VND; nguyên nhân đối soát là {root_cause}."
            ),
            "why": (
                f"Đối soát xác định nguyên nhân {root_cause} trên đơn {order_id}; "
                "cần kiểm tra chứng từ liên quan."
            ),
            "next_step": (
                f"Đối chiếu chứng từ và trình người có thẩm quyền xem xét ở cấp {approval_level}."
            ),
            "advisory_only": True,
            "disclaimer": EXPLAIN_DISCLAIMER,
            "source": self.source,
            "model": self.model,
        }

    def draft_order(self, order_payload: dict) -> dict:
        draft_type = str(order_payload.get("draft_type") or "claim")
        order_id = str(order_payload["order_id"])
        merchant_id = str(order_payload["merchant_id"])
        root_cause = str(order_payload["root_cause_code"])
        amount = _format_vnd(order_payload["open_exposure_vnd"])
        return {
            "draft_type": draft_type,
            "content": (
                f"Bản nháp {draft_type} cho đơn {order_id} của cửa hàng {merchant_id}: "
                f"sai lệch mở {amount} VND, nguyên nhân {root_cause}. "
                "Nội dung chỉ mang tính tư vấn và không được tự động gửi."
            ),
            "advisory_only": True,
            "disclaimer": DRAFT_DISCLAIMER,
            "source": self.source,
            "model": self.model,
        }


class HttpAiAdvisorAdapter:
    source = HTTP_SOURCE

    def __init__(
        self,
        base_url: str = "",
        timeout_seconds: int = 60,
        *,
        model: str = DEFAULT_HTTP_MODEL,
        urlopen: Callable[..., Any] | None = None,
        timeout: int | None = None,
        ai_url: str | None = None,
    ) -> None:
        if ai_url is not None:
            base_url = ai_url
        if timeout is not None:
            timeout_seconds = timeout
        self._base_url = str(base_url or "").strip()
        self._timeout_seconds = max(60, int(timeout_seconds))
        self._model = model.strip() if isinstance(model, str) and model.strip() else DEFAULT_HTTP_MODEL
        self._urlopen_override = urlopen
        self.model = self._model

    def _open(self, request: urllib.request.Request) -> Any:
        opener = self._urlopen_override or urllib.request.urlopen
        return opener(request, timeout=self._timeout_seconds)

    def _request(self, path: str, payload: dict) -> dict:
        if not self._base_url:
            raise AiUnavailableError("AI_URL is not configured.")
        url = f"{self._base_url.rstrip('/')}{path}"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            response = self._open(request)
            try:
                status = getattr(response, "status", None)
                if status is None:
                    status = getattr(response, "code", 200)
                if not isinstance(status, int) or not 200 <= status < 300:
                    raise AiUnavailableError(f"AI service returned HTTP {status}.")
                raw = response.read()
            finally:
                close = getattr(response, "close", None)
                if callable(close):
                    close()
        except AiUnavailableError:
            raise
        except urllib.error.HTTPError as exc:
            raise AiUnavailableError(f"AI service returned HTTP {exc.code}.") from exc
        except Exception as exc:
            raise AiUnavailableError("AI service request failed.") from exc
        try:
            text = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
            parsed = json.loads(text)
        except Exception as exc:
            raise AiUnavailableError("AI service returned invalid JSON.") from exc
        if not isinstance(parsed, dict):
            raise AiUnavailableError("AI service returned an invalid response.")
        return parsed

    @staticmethod
    def _require_str(data: dict, key: str) -> str:
        value = data.get(key)
        if not isinstance(value, str):
            raise AiUnavailableError(f"AI response missing {key}.")
        return value

    @staticmethod
    def _require_advisory(data: dict) -> bool:
        value = data.get("advisory_only")
        if not isinstance(value, bool):
            raise AiUnavailableError("AI response missing advisory_only.")
        return value

    def _model_for(self, data: dict) -> str:
        candidate = data.get("model")
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
        return self._model

    def explain_order(self, order_payload: dict) -> dict:
        data = self._request("/v1/explain", order_payload)
        return {
            "what_happened": self._require_str(data, "what_happened"),
            "why": self._require_str(data, "why"),
            "next_step": self._require_str(data, "next_step"),
            "advisory_only": self._require_advisory(data),
            "disclaimer": self._require_str(data, "disclaimer"),
            "source": self.source,
            "model": self._model_for(data),
        }

    def draft_order(self, order_payload: dict) -> dict:
        data = self._request("/v1/draft", order_payload)
        return {
            "draft_type": self._require_str(data, "draft_type"),
            "content": self._require_str(data, "content"),
            "advisory_only": self._require_advisory(data),
            "disclaimer": self._require_str(data, "disclaimer"),
            "source": self.source,
            "model": self._model_for(data),
        }


__all__ = [
    "AiUnavailable",
    "AiUnavailableError",
    "DEFAULT_HTTP_MODEL",
    "HttpAiAdvisorAdapter",
    "MockAiAdvisor",
]
