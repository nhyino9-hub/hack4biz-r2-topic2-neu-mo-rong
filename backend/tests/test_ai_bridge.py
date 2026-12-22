"""Tests for Backend B3 & V2 Contextual AI Assistant bridge (DI, PII masking, error translation)."""

from __future__ import annotations

import unittest
from datetime import date
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from app.application.errors import (
    AiConsentDeniedError,
    AiDraftLockedError,
    AiServiceTimeoutError,
)
from app.config import Config, load_timezone
from app.container import build_container
from app.main import create_app


class _FakeRepo:
    def __init__(self, *, consent_status: str = "GRANTED") -> None:
        self._consent_status = consent_status

    def ensure_ready(self) -> None:
        return None

    def merchants(self) -> list[dict]:
        return [{"merchant_id": "MCH-011", "trade_name": "Denim Dust", "business_type": "company", "channels": ["WEB"]}]

    def dashboard(self, merchant_id: str) -> dict | None:
        if merchant_id != "MCH-011":
            return None
        return {"merchant_id": "MCH-011", "channels": [], "ageing": [], "non_revenue_credits": []}

    def orders(self, merchant_id: str) -> list[dict] | None:
        return [] if merchant_id == "MCH-011" else None

    def order(self, order_id: str) -> dict | None:
        if order_id != "ORD-00373":
            return None
        return {
            "order_id": "ORD-00373",
            "merchant_id": "MCH-011",
            "channel_code": "WEB",
            "order_time": "2026-09-12T10:00:00+07:00",
            "gmv_vnd": 931000,
            "seller_basis_vnd": 931000,
            "customer_payable_vnd": 931000,
            "fees": {"processing_fee_vnd": 8193, "commission_vnd": 0, "withholding_vnd": 0, "shipping_merchant_vnd": 0},
            "contractual_net_vnd": 922807,
            "expected_payout_date": "2026-09-15",
            "root_cause_code": "DUPLICATE_CAPTURE",
            "open_exposure_vnd": -922807,
            "approval_level": 2,
            "changes_books": True,
            "owner_team": "payment_ops",
            "evidence": [
                {
                    "source": "Payment",
                    "record_id": "PAY-000369",
                    "summary": "Thu trùng 931.000đ; SĐT khách 0912345678",
                    "amount_vnd": 931000,
                    "mismatch": True,
                }
            ],
        }

    def audit_logs(self, merchant_id: str) -> list[dict] | None:
        return [] if merchant_id == "MCH-011" else None

    def consent(self, merchant_id: str) -> dict | None:
        if merchant_id != "MCH-011":
            return None
        return {
            "representative_name": "Chủ shop",
            "purpose": "AI",
            "status": self._consent_status,
            "at": "2026-12-01T00:00:00+07:00",
        }


class _FakeConsentWriter:
    def __init__(
        self,
        *,
        consent_status: str = "GRANTED",
        raise_exc: Exception | None = None,
    ) -> None:
        self._consent_status = consent_status
        self._raise_exc = raise_exc

    def get_purpose_consents(self, merchant_id: str) -> dict | None:
        if self._raise_exc is not None:
            raise self._raise_exc
        if merchant_id != "MCH-011":
            return None
        status = self._consent_status.upper()
        if status == "GRANTED":
            return {
                "has_records": True,
                "system_revoked": False,
                "purposes": {
                    "data_processing": True,
                    "ai_explanation": True,
                    "vpbank_sharing": False,
                },
                "revoked_purposes": {
                    "data_processing": False,
                    "ai_explanation": False,
                    "vpbank_sharing": False,
                },
                "latest": {
                    "representative_name": "Chủ shop",
                    "purpose": "ai_explanation",
                    "status": "GRANTED",
                    "at": "2026-12-01T00:00:00+07:00",
                },
            }
        if status == "REVOKED":
            return {
                "has_records": True,
                "system_revoked": True,
                "purposes": {
                    "data_processing": False,
                    "ai_explanation": False,
                    "vpbank_sharing": False,
                },
                "revoked_purposes": {
                    "data_processing": True,
                    "ai_explanation": True,
                    "vpbank_sharing": True,
                },
                "latest": {
                    "representative_name": "Chủ shop",
                    "purpose": "Thu hồi toàn bộ",
                    "status": "REVOKED",
                    "at": "2026-12-01T00:00:00+07:00",
                },
            }
        return {
            "has_records": False,
            "system_revoked": False,
            "purposes": {
                "data_processing": False,
                "ai_explanation": False,
                "vpbank_sharing": False,
            },
            "revoked_purposes": {
                "data_processing": False,
                "ai_explanation": False,
                "vpbank_sharing": False,
            },
            "latest": None,
        }

    def record_consent(
        self,
        *,
        merchant_id: str,
        purpose: str,
        granted: bool,
        actor_label: str,
        representative_name: str,
    ) -> dict:
        raise NotImplementedError


class _FakeAiPort:
    def __init__(self, *, raise_exc: Exception | None = None) -> None:
        self.last_payload: dict[str, Any] = {}
        self.call_count: int = 0
        self._raise_exc = raise_exc

    def _check(self, payload: dict[str, Any]) -> None:
        self.call_count += 1
        self.last_payload = payload
        if self._raise_exc is not None:
            raise self._raise_exc

    def explain_order(self, order_payload: dict) -> dict:
        self._check(order_payload)
        return {
            "what_happened": "Thu trùng 931.000 ₫",
            "why": "DUPLICATE_CAPTURE",
            "next_step": "Hoàn tiền Ưu tiên #1",
            "advisory_only": True,
            "disclaimer": "Advisory",
            "model": "gemini-2.5-flash",
            "fallback_used": False,
        }

    def generate_draft(self, draft_payload: dict) -> dict:
        self._check(draft_payload)
        return {
            "draft_type": draft_payload["draft_type"],
            "content": "Tiêu đề: Nháp hoàn 931.000 ₫",
            "advisory_only": True,
            "disclaimer": "Advisory",
            "model": "gemini-2.5-flash",
            "fallback_used": False,
        }

    def suggest_vpbank(self, order_payload: dict) -> dict:
        self._check(order_payload)
        return {"service": "EcomPay", "reason": "OK"}

    def advise_vpbank(self, advisory_payload: dict) -> dict:
        self._check(advisory_payload)
        return {"merchant_id": advisory_payload["merchant_id"], "recommendations": [], "criteria_count": 7}

    def summarize_period(self, summary_payload: dict) -> dict:
        self._check(summary_payload)
        return {"period_label": summary_payload.get("period_label", "all"), "summary_points": []}

    def summarize_cashflow(self, cashflow_payload: dict) -> dict:
        self._check(cashflow_payload)
        return {"perspective": cashflow_payload.get("perspective", "merchant"), "summary_points": []}

    def assistant_query(self, query_payload: dict) -> dict:
        self._check(query_payload)
        return {
            "thread_id": query_payload["thread_id"],
            "status": "answered",
            "answer": "Đã kiểm tra đơn ORD-00373.",
            "ui_actions": [{"type": "open_order", "label": "Mở đơn", "params": {"order_id": "ORD-00373"}, "requires_confirm": False}],
            "advisory_only": True,
            "disclaimer": "Advisory",
        }

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict | None:
        self.call_count += 1
        if investigation_id == "inv-001" and merchant_id == "MCH-011":
            return {"investigation_id": "inv-001", "status": "needs_review"}
        return None


class BackendAiBridgeTests(unittest.TestCase):
    def _client(
        self,
        *,
        ai_port: _FakeAiPort | None = None,
        consent_status: str = "GRANTED",
        consent_writer_exc: Exception | None = None,
    ) -> tuple[TestClient, _FakeAiPort, dict[str, str]]:
        cfg = Config(Path("."), Path("unused.sqlite"), date(2026, 12, 2), load_timezone("Asia/Ho_Chi_Minh"))
        fake_ai = ai_port or _FakeAiPort()
        container = build_container(
            cfg,
            read_repository=_FakeRepo(consent_status=consent_status),
            consent_writer=_FakeConsentWriter(
                consent_status=consent_status,
                raise_exc=consent_writer_exc,
            ),
            ai_advisor=fake_ai,
        )
        client = TestClient(create_app(container=container))
        login = client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-011"]},
        )
        self.assertEqual(login.status_code, 200)
        return client, fake_ai, {"X-Session-Token": login.json()["session_token"]}

    def test_explain_masks_pii_and_forwards_consent_and_404_unknown_order(self) -> None:
        client, fake_ai, headers = self._client(consent_status="GRANTED")
        res = client.post("/api/orders/ORD-00373/explain", headers=headers, json={})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(fake_ai.last_payload["consent_status"], "GRANTED")
        self.assertTrue(fake_ai.last_payload["consent_ai_granted"])
        self.assertNotIn("0912345678", fake_ai.last_payload["evidence"][0]["summary"])
        self.assertEqual(
            client.post("/api/orders/ORD-MISSING/explain", headers=headers, json={}).status_code,
            404,
        )

    def test_revoked_db_consent_overrides_request_boolean(self) -> None:
        client, fake_ai, headers = self._client(consent_status="REVOKED")
        res = client.post(
            "/api/orders/ORD-00373/explain",
            headers=headers,
            json={"consent_ai_granted": True},
        )
        # DB REVOKED fails closed with 403 and never invokes the AI service.
        self.assertEqual(res.status_code, 403)
        self.assertEqual(fake_ai.last_payload, {})

    def test_assistant_query_masks_question_and_translates_ai_errors(self) -> None:
        client, fake_ai, headers = self._client(consent_status="GRANTED")
        res = client.post(
            "/api/assistant/query",
            headers=headers,
            json={
                "thread_id": "t-1",
                "question": "Kiểm tra đơn ORD-00373 cho khách 0912345678",
                "page_context": {"screen_id": "SC-3", "merchant_id": "MCH-011", "order_id": "ORD-00373"},
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertNotIn("0912345678", fake_ai.last_payload["question"])
        self.assertEqual(res.json()["ui_actions"][0]["type"], "open_order")

        # Investigation lookup
        self.assertEqual(
            client.get(
                "/api/assistant/investigations/inv-001?merchant_id=MCH-011",
                headers=headers,
            ).status_code,
            200,
        )
        self.assertEqual(
            client.get(
                "/api/assistant/investigations/inv-999?merchant_id=MCH-011",
                headers=headers,
            ).status_code,
            404,
        )

        # Error translation: 403 / 409 / 504
        c403, _, h403 = self._client(ai_port=_FakeAiPort(raise_exc=AiConsentDeniedError("No consent")))
        self.assertEqual(
            c403.post("/api/orders/ORD-00373/explain", headers=h403, json={}).status_code,
            403,
        )

        c409, _, h409 = self._client(ai_port=_FakeAiPort(raise_exc=AiDraftLockedError("IN_TRANSIT")))
        self.assertEqual(
            c409.post("/api/orders/ORD-00373/draft", headers=h409, json={"draft_type": "claim"}).status_code,
            409,
        )

        c504, _, h504 = self._client(ai_port=_FakeAiPort(raise_exc=AiServiceTimeoutError("Timeout")))
        self.assertEqual(
            c504.post("/api/orders/ORD-00373/explain", headers=h504, json={}).status_code,
            504,
        )

    def test_consent_writer_exception_fails_closed_403_without_calling_ai(self) -> None:
        client, fake_ai, headers = self._client(
            consent_status="GRANTED",
            consent_writer_exc=RuntimeError("database unavailable"),
        )
        res = client.post("/api/orders/ORD-00373/explain", headers=headers, json={})
        self.assertEqual(res.status_code, 403)
        self.assertEqual(fake_ai.call_count, 0)
        self.assertEqual(fake_ai.last_payload, {})

    def test_get_investigation_requires_granted_consent(self) -> None:
        for status in ("REVOKED", "PENDING"):
            with self.subTest(consent_status=status):
                client, fake_ai, headers = self._client(consent_status=status)
                res = client.get(
                    "/api/assistant/investigations/inv-001?merchant_id=MCH-011",
                    headers=headers,
                )
                self.assertEqual(res.status_code, 403)
                self.assertEqual(fake_ai.call_count, 0)

    def test_assistant_query_non_object_page_context_returns_404_not_500(self) -> None:
        client, fake_ai, headers = self._client(consent_status="GRANTED")
        for bad_ctx in ("MCH-011", ["MCH-011"], 123, True):
            with self.subTest(page_context=bad_ctx):
                res = client.post(
                    "/api/assistant/query",
                    headers=headers,
                    json={
                        "thread_id": "t-bad-ctx",
                        "question": "Kiểm tra đơn",
                        "page_context": bad_ctx,
                    },
                )
                self.assertEqual(res.status_code, 404)
        self.assertEqual(fake_ai.call_count, 0)


if __name__ == "__main__":
    unittest.main()
