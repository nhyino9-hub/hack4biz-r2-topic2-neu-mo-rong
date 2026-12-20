"""HTTP client adapter calling the internal DOSANA AI Service (timeout 65s, X-Internal-API-Key)."""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from app.application.errors import (
    AiConsentDeniedError,
    AiDraftLockedError,
    AiServiceTimeoutError,
    AiServiceUnavailableError,
)


class HttpAiClientAdapter:
    """Implements AiAdvisorPort via stdlib urllib with 65s cold-start timeout and error mapping."""

    def __init__(
        self,
        *,
        base_url: str,
        internal_api_key: str,
        timeout_seconds: int = 65,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._internal_api_key = internal_api_key
        self._timeout_seconds = max(5, int(timeout_seconds))

    def _headers(self) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
        }
        if self._internal_api_key:
            headers["X-Internal-API-Key"] = self._internal_api_key
        return headers

    def _request_json(
        self, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        url = f"{self._base_url}{path}"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(
            url=url,
            data=body,
            headers=self._headers(),
            method=method,
        )
        try:
            with urllib.request.urlopen(req, timeout=self._timeout_seconds) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            detail = "Dịch vụ AI tạm thời không phản hồi."
            try:
                err_body = json.loads(exc.read().decode("utf-8"))
                if isinstance(err_body, dict) and err_body.get("detail"):
                    detail = str(err_body["detail"])
            except Exception:
                pass
            if exc.code == 403:
                raise AiConsentDeniedError(detail) from exc
            if exc.code == 409:
                raise AiDraftLockedError(detail) from exc
            if exc.code == 404:
                return {}
            raise AiServiceUnavailableError(
                f"Dịch vụ AI gặp sự cố (HTTP {exc.code}): {detail}"
            ) from exc
        except (TimeoutError, socket.timeout) as exc:
            raise AiServiceTimeoutError(
                "Dịch vụ AI đang khởi động và quá thời gian chờ — vui lòng thử lại sau ít giây."
            ) from exc
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                raise AiServiceTimeoutError(
                    "Dịch vụ AI quá thời gian chờ — vui lòng thử lại."
                ) from exc
            raise AiServiceUnavailableError(
                "Không thể kết nối tới dịch vụ AI nội bộ — vui lòng kiểm tra AI Service đang chạy."
            ) from exc

    def explain_order(self, order_payload: dict) -> dict:
        return self._request_json("POST", "/v1/explain", order_payload)

    def generate_draft(self, draft_payload: dict) -> dict:
        return self._request_json("POST", "/v1/draft", draft_payload)

    def suggest_vpbank(self, order_payload: dict) -> dict:
        return self._request_json("POST", "/v1/vpbank-suggestion", order_payload)

    def advise_vpbank(self, advisory_payload: dict) -> dict:
        return self._request_json("POST", "/v1/vpbank-advisory", advisory_payload)

    def summarize_period(self, summary_payload: dict) -> dict:
        return self._request_json("POST", "/v1/period-summary", summary_payload)

    def summarize_cashflow(self, cashflow_payload: dict) -> dict:
        return self._request_json("POST", "/v1/cashflow-summary", cashflow_payload)

    def assistant_query(self, query_payload: dict) -> dict:
        return self._request_json("POST", "/v1/assistant/query", query_payload)

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict | None:
        safe_inv = urllib.parse.quote(investigation_id, safe="")
        safe_mch = urllib.parse.quote(merchant_id, safe="")
        data = self._request_json(
            "GET", f"/v1/assistant/investigations/{safe_inv}?merchant_id={safe_mch}"
        )
        return data if data else None
