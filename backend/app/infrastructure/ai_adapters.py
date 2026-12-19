from __future__ import annotations

import json
import urllib.error
import urllib.request
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Callable

from app.application.errors import AiUnavailable, AiUnavailableError
from app.domain.cashflow import HEALTH_DISCLAIMER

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


def _format_amount(amount: object) -> str:
    return _format_vnd(int(amount or 0))


def _format_ratio_percent(value: object) -> str:
    try:
        ratio = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return "0,0"
    percent = (ratio * Decimal(100)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return f"{percent:.1f}".replace(".", ",")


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

    def summarize_cashflow(self, payload: dict) -> dict:
        cs1 = payload.get("cs1") if isinstance(payload.get("cs1"), dict) else {}
        cs2 = payload.get("cs2") if isinstance(payload.get("cs2"), dict) else {}
        cs3a = payload.get("cs3a") if isinstance(payload.get("cs3a"), dict) else {}
        cs3b = payload.get("cs3b") if isinstance(payload.get("cs3b"), dict) else {}
        cs4 = payload.get("cs4") if isinstance(payload.get("cs4"), dict) else {}
        cs5 = payload.get("cs5") if isinstance(payload.get("cs5"), dict) else {}
        rating = (
            payload.get("rating") if isinstance(payload.get("rating"), dict) else {}
        )
        ratio = cs2.get("ratio")
        if ratio is None:
            first = (
                "CS2 chưa đủ dữ liệu tỷ lệ thực thu/kỳ vọng; kỳ vọng "
                f"{_format_amount(cs2.get('denominator_vnd'))} VND."
            )
        else:
            first = (
                f"CS2 đạt tỷ lệ {_format_ratio_percent(ratio)}% "
                f"({_format_amount(cs2.get('numerator_vnd'))} / "
                f"{_format_amount(cs2.get('denominator_vnd'))} VND)."
            )
        second = (
            f"CS1 đã xác minh {_format_amount(cs1.get('verified_received_vnd'))} VND "
            f"từ {int(cs1.get('matched_orders') or 0)} đơn khớp; "
            f"CS3a {int(cs3a.get('count') or 0)} đơn thu thừa "
            f"{_format_amount(cs3a.get('amount_vnd'))} VND, "
            f"CS3b {int(cs3b.get('count') or 0)} đơn sai lệch khác "
            f"{_format_amount(cs3b.get('exposure_vnd'))} VND."
        )
        top_channel = cs4.get("top_channel_code")
        top_share = cs4.get("top_channel_share")
        if isinstance(top_channel, str) and top_channel:
            if top_share is None:
                lead = f"CS4 kênh dẫn đầu là {top_channel}."
            else:
                lead = (
                    f"CS4 kênh dẫn đầu là {top_channel} với "
                    f"{_format_ratio_percent(top_share)}% tổng giá trị."
                )
        else:
            lead = "CS4 chưa có dữ liệu kênh."
        label = rating.get("label_vi")
        label_text = (
            label if isinstance(label, str) and label else "chưa đủ dữ liệu"
        )
        third = (
            f"{lead} CS5 có {int(cs5.get('in_transit') or 0)} đơn IN_TRANSIT, "
            f"kỳ vọng {_format_amount(cs5.get('expected_net_vnd'))} VND; "
            f"xếp hạng hiện tại: {label_text}."
        )
        return {
            "bullets": [first, second, third],
            "advisory_only": True,
            "disclaimer": HEALTH_DISCLAIMER,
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

    def summarize_cashflow(self, payload: dict) -> dict:
        data = self._request("/v1/cashflow-summary", payload)
        bullets = data.get("bullets")
        if not isinstance(bullets, list) or not all(
            isinstance(item, str) for item in bullets
        ):
            raise AiUnavailableError("AI response missing bullets.")
        advisory_only = self._require_advisory(data)
        if advisory_only is not True:
            raise AiUnavailableError("AI response advisory_only must be true.")
        disclaimer = self._require_str(data, "disclaimer")
        if not disclaimer.strip():
            raise AiUnavailableError("AI response missing disclaimer.")
        return {
            "bullets": list(bullets),
            "advisory_only": True,
            "disclaimer": disclaimer,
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
