"""Tests for the B3/V2 AI bridge and the write-integrated AI bridge (DI, masking, guards)."""

from __future__ import annotations

import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.application.ai_service import AiService
from app.application.errors import (
    AiConsentDeniedError,
    AiDraftLockedError,
    AiServiceTimeoutError,
    AiUnavailable,
    AiUnavailableError,
    WriteError,
)
from app.config import Config, load_timezone
from app.container import build_container
from app.infrastructure.ai_adapters import (
    HttpAiAdvisorAdapter,
    MockAiAdvisor,
)
from app.main import create_app
from app.persistence.migrations import ensure_write_schema
from app.pii import mask_text

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1] / "app" / "persistence" / "schema.sql"
)
TZ = load_timezone("Asia/Ho_Chi_Minh")
CLOCK = "2026-12-18T10:00:00+07:00"

SUBMITTER = {"X-Demo-Actor-Id": "acc_staff_01", "X-Demo-Role": "SUBMITTER"}
APPROVER_L2 = {"X-Demo-Actor-Id": "owner_01", "X-Demo-Role": "APPROVER_L2"}

RESULT_COLUMNS = (
    "order_id, merchant_id, channel_code, provider_code, method_code, "
    "rail_code, order_time, gmv_vnd, seller_basis_vnd, customer_payable_vnd, "
    "shipping_merchant_vnd, rail_assumption, actual_net_vnd, open_exposure_vnd, "
    "root_cause_code, is_exception, priority, owner_team, approval_level, "
    "approval_status, changes_books, evidence_json, contributing_signals_json, "
    "rule_version, contract_version, as_of_date, computed_at"
)


def _order(
    order_id: str = "ORD-00047",
    merchant_id: str = "MCH-018",
    root_cause_code: str = "DUPLICATE_CAPTURE",
    exposure: int = 2_450_000,
    approval_level: int = 2,
    changes_books: bool = True,
    expected_payout_date: str | None = "2026-11-27",
) -> dict:
    return {
        "order_id": order_id,
        "merchant_id": merchant_id,
        "channel_code": "ONEPAY",
        "root_cause_code": root_cause_code,
        "open_exposure_vnd": exposure,
        "changes_books": changes_books,
        "approval_level": approval_level,
        "expected_payout_date": expected_payout_date,
        "gmv_vnd": 3_200_000,
        "customer_payable_vnd": 3_150_000,
    }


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


class _FakeAiPort:
    def __init__(self, *, raise_exc: Exception | None = None) -> None:
        self.last_payload: dict[str, Any] = {}
        self._raise_exc = raise_exc

    def _check(self, payload: dict[str, Any]) -> None:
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
        if investigation_id == "inv-001" and merchant_id == "MCH-011":
            return {"investigation_id": "inv-001", "status": "needs_review"}
        return None


class BackendAiBridgeTests(unittest.TestCase):
    def _client(self, *, ai_port: _FakeAiPort | None = None, consent_status: str = "GRANTED") -> tuple[TestClient, _FakeAiPort]:
        cfg = Config(Path("."), Path("unused.sqlite"), date(2026, 12, 2), load_timezone("Asia/Ho_Chi_Minh"))
        fake_ai = ai_port or _FakeAiPort()
        container = build_container(cfg, read_repository=_FakeRepo(consent_status=consent_status), ai_advisor=fake_ai)
        return TestClient(create_app(container=container)), fake_ai

    def test_explain_masks_pii_and_forwards_consent_and_404_unknown_order(self) -> None:
        client, fake_ai = self._client()
        res = client.post("/api/orders/ORD-00373/explain", json={"consent_ai_granted": True})
        self.assertEqual(res.status_code, 200)
        self.assertNotIn("0912345678", fake_ai.last_payload["evidence"][0]["summary"])
        self.assertEqual(client.post("/api/orders/ORD-MISSING/explain", json={}).status_code, 404)

    def test_revoked_db_consent_overrides_request_boolean(self) -> None:
        client, fake_ai = self._client(consent_status="REVOKED")
        res = client.post("/api/orders/ORD-00373/explain", json={"consent_ai_granted": True})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(fake_ai.last_payload["consent_status"], "REVOKED")
        self.assertFalse(fake_ai.last_payload["consent_ai_granted"])

    def test_assistant_query_masks_question_and_translates_ai_errors(self) -> None:
        client, fake_ai = self._client()
        res = client.post(
            "/api/assistant/query",
            json={
                "thread_id": "t-1",
                "question": "Kiểm tra đơn ORD-00373 cho khách 0912345678",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-3", "merchant_id": "MCH-011", "order_id": "ORD-00373"},
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertNotIn("0912345678", fake_ai.last_payload["question"])
        self.assertEqual(res.json()["ui_actions"][0]["type"], "open_order")

        # Investigation lookup
        self.assertEqual(client.get("/api/assistant/investigations/inv-001?merchant_id=MCH-011").status_code, 200)
        self.assertEqual(client.get("/api/assistant/investigations/inv-999?merchant_id=MCH-011").status_code, 404)

        # Error translation: 403 / 409 / 504
        c403, _ = self._client(ai_port=_FakeAiPort(raise_exc=AiConsentDeniedError("No consent")))
        self.assertEqual(c403.post("/api/orders/ORD-00373/explain", json={}).status_code, 403)

        c409, _ = self._client(ai_port=_FakeAiPort(raise_exc=AiDraftLockedError("IN_TRANSIT")))
        self.assertEqual(c409.post("/api/orders/ORD-00373/draft", json={"draft_type": "claim"}).status_code, 409)

        c504, _ = self._client(ai_port=_FakeAiPort(raise_exc=AiServiceTimeoutError("Timeout")))
        self.assertEqual(c504.post("/api/orders/ORD-00373/explain", json={}).status_code, 504)


class _State:
    def __init__(self) -> None:
        self.actors = {
            "acc_staff_01": {
                "actor_id": "acc_staff_01",
                "display_name": "Kế toán viên demo",
                "role": "SUBMITTER",
                "merchant_id": "MCH-018",
            },
            "owner_01": {
                "actor_id": "owner_01",
                "display_name": "Chủ cửa hàng demo",
                "role": "APPROVER_L2",
                "merchant_id": "MCH-018",
            },
            "mch011_submitter": {
                "actor_id": "mch011_submitter",
                "display_name": "Kế toán viên 011",
                "role": "SUBMITTER",
                "merchant_id": "MCH-011",
            },
        }
        self.orders = {
            "ORD-00047": _order(),
            "ORD-02186": _order(
                order_id="ORD-02186",
                root_cause_code="IN_TRANSIT",
                exposure=0,
                approval_level=0,
                changes_books=False,
                expected_payout_date=None,
            ),
            "ORD-01101": _order(order_id="ORD-01101", merchant_id="MCH-011"),
        }
        self.consents = {
            "MCH-018": {
                "merchant_id": "MCH-018",
                "vpbank_sharing": False,
                "ai_explanation": True,
                "updated_at": CLOCK,
                "updated_by": "owner_01",
            }
        }
        self.audits: list[dict] = []
        self.analyses: list[dict] = []

    def set_consent(self, merchant_id: str, granted: bool) -> None:
        consent = self.consents.setdefault(
            merchant_id,
            {
                "merchant_id": merchant_id,
                "vpbank_sharing": False,
                "ai_explanation": False,
                "updated_at": None,
                "updated_by": None,
            },
        )
        consent["ai_explanation"] = granted


class _FakeTx:
    def __init__(self, state: _State) -> None:
        self._state = state

    def get_actor(self, actor_id: str) -> dict | None:
        return self._state.actors.get(actor_id)

    def get_order(self, order_id: str) -> dict | None:
        order = self._state.orders.get(order_id)
        return dict(order) if order is not None else None

    def get_consent(self, merchant_id: str) -> dict | None:
        consent = self._state.consents.get(merchant_id)
        return dict(consent) if consent is not None else None

    def insert_audit(self, entry: dict) -> None:
        self._state.audits.append(dict(entry))

    def insert_ai_analysis(self, entry: dict) -> None:
        self._state.analyses.append(dict(entry))


class _FakeWriteRepository:
    def __init__(self, state: _State) -> None:
        self._state = state

    @contextmanager
    def transaction(self):
        yield _FakeTx(self._state)


class _FakeReadRepository:
    def __init__(self, state: _State) -> None:
        self._state = state

    def ensure_ready(self) -> None:
        return None

    def order(self, order_id: str) -> dict | None:
        order = self._state.orders.get(order_id)
        return dict(order) if order is not None else None


class _FakeAdvisor:
    source = "mock"
    model = "fake-model"

    def __init__(
        self,
        *,
        explain=None,
        draft=None,
        on_explain=None,
        on_draft=None,
    ) -> None:
        self.calls: list[tuple[str, dict]] = []
        self._explain = explain
        self._draft = draft
        self._on_explain = on_explain
        self._on_draft = on_draft

    def _default_explain(self, payload: dict) -> dict:
        return MockAiAdvisor().explain_order(payload)

    def _default_draft(self, payload: dict) -> dict:
        return MockAiAdvisor().draft_order(payload)

    def explain_order(self, order_payload: dict) -> dict:
        self.calls.append(("explain", dict(order_payload)))
        if self._on_explain is not None:
            self._on_explain(order_payload)
        if isinstance(self._explain, Exception):
            raise self._explain
        if callable(self._explain):
            return self._explain(order_payload)
        if self._explain is not None:
            return dict(self._explain)
        return self._default_explain(order_payload)

    def draft_order(self, order_payload: dict) -> dict:
        self.calls.append(("draft", dict(order_payload)))
        if self._on_draft is not None:
            self._on_draft(order_payload)
        if isinstance(self._draft, Exception):
            raise self._draft
        if callable(self._draft):
            return self._draft(order_payload)
        if self._draft is not None:
            return dict(self._draft)
        return self._default_draft(order_payload)


class _FakeResponse:
    def __init__(self, body: bytes, status: int = 200) -> None:
        self._body = body
        self.status = status
        self.closed = False

    def read(self) -> bytes:
        return self._body

    def close(self) -> None:
        self.closed = True


class AiServiceBridgeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.state = _State()

    def _service(self, advisor: _FakeAdvisor) -> AiService:
        return AiService(
            repository=_FakeWriteRepository(self.state),
            read_repository=_FakeReadRepository(self.state),
            advisor=advisor,
            mask_text=mask_text,
            clock=lambda: CLOCK,
        )

    def _assert_error(self, code: str, status: int, fn, *args, **kwargs) -> WriteError:
        with self.assertRaises(WriteError) as ctx:
            fn(*args, **kwargs)
        self.assertEqual(ctx.exception.code, code)
        self.assertEqual(ctx.exception.status, status)
        return ctx.exception

    def test_consent_off_returns_403_without_calling_advisor(self) -> None:
        self.state.set_consent("MCH-018", False)
        advisor = _FakeAdvisor()
        service = self._service(advisor)

        self._assert_error(
            "CONSENT_REQUIRED",
            403,
            service.explain_order,
            "ORD-00047",
            "acc_staff_01",
            "SUBMITTER",
        )
        self.assertEqual(advisor.calls, [])
        self.assertEqual(self.state.analyses, [])
        self.assertEqual(
            [entry["action"] for entry in self.state.audits],
            ["AI_REQUEST_BLOCKED"],
        )

    def test_consent_revoked_mid_call_discards_result_and_analysis(self) -> None:
        advisor = _FakeAdvisor(
            on_explain=lambda _payload: self.state.set_consent("MCH-018", False)
        )
        service = self._service(advisor)

        self._assert_error(
            "CONSENT_REVOKED",
            403,
            service.explain_order,
            "ORD-00047",
            "acc_staff_01",
            "SUBMITTER",
        )
        self.assertEqual(len(advisor.calls), 1)
        self.assertEqual(self.state.analyses, [])
        blocked = [e for e in self.state.audits if e["action"] == "AI_REQUEST_BLOCKED"]
        self.assertEqual(len(blocked), 1)
        self.assertEqual(blocked[0]["reason"], "CONSENT_REVOKED")

    def test_in_transit_draft_locked_but_explain_allowed(self) -> None:
        advisor = _FakeAdvisor()
        service = self._service(advisor)

        self._assert_error(
            "ORDER_IN_TRANSIT_LOCKED",
            409,
            service.draft_order,
            "ORD-02186",
            "acc_staff_01",
            "SUBMITTER",
            "claim",
        )
        self.assertEqual(advisor.calls, [])
        self.assertTrue(
            any(
                e["action"] == "AI_REQUEST_BLOCKED"
                and e["reason"] == "ORDER_IN_TRANSIT_LOCKED"
                for e in self.state.audits
            )
        )

        explained = service.explain_order(
            "ORD-02186", "acc_staff_01", "SUBMITTER"
        )
        self.assertEqual(explained["orderId"], "ORD-02186")
        self.assertEqual(explained["source"], "mock")
        self.assertEqual(explained["model"], "mock-template-v1")
        self.assertTrue(explained["advisoryOnly"])
        self.assertEqual(len(advisor.calls), 1)
        self.assertEqual(len(self.state.analyses), 1)

    def test_validator_rejects_invented_number_with_503_and_no_persist(self) -> None:
        invented = {
            "what_happened": "Đơn ORD-00047 còn thiếu 999.999 VND.",
            "why": "Nguyên nhân DUPLICATE_CAPTURE.",
            "next_step": "Kiểm tra chứng từ.",
            "advisory_only": True,
            "disclaimer": "Chỉ mang tính tư vấn.",
            "source": "mock",
            "model": "fake-model",
        }
        advisor = _FakeAdvisor(explain=invented)
        service = self._service(advisor)

        self._assert_error(
            "AI_UNAVAILABLE",
            503,
            service.explain_order,
            "ORD-00047",
            "acc_staff_01",
            "SUBMITTER",
        )
        self.assertEqual(self.state.analyses, [])
        self.assertEqual(
            [e["action"] for e in self.state.audits],
            ["AI_REQUEST_BLOCKED"],
        )

    def test_cross_shop_404_and_actor_required(self) -> None:
        advisor = _FakeAdvisor()
        service = self._service(advisor)
        self._assert_error(
            "NOT_FOUND",
            404,
            service.explain_order,
            "ORD-01101",
            "acc_staff_01",
            "SUBMITTER",
        )
        self._assert_error(
            "ACTOR_REQUIRED",
            401,
            service.explain_order,
            "ORD-00047",
            "ghost",
            "SUBMITTER",
        )
        self.assertEqual(advisor.calls, [])

    def test_success_persists_analysis_and_audit_in_transaction(self) -> None:
        advisor = _FakeAdvisor()
        service = self._service(advisor)
        response = service.draft_order(
            "ORD-00047", "acc_staff_01", "SUBMITTER", "claim"
        )
        self.assertEqual(
            set(response),
            {
                "orderId",
                "draftType",
                "text",
                "advisoryOnly",
                "disclaimer",
                "generatedAt",
                "source",
                "model",
            },
        )
        self.assertEqual(response["draftType"], "claim")
        self.assertIn("2.450.000", response["text"])
        self.assertIn("DUPLICATE_CAPTURE", response["text"])
        self.assertEqual(len(self.state.analyses), 1)
        self.assertEqual(self.state.analyses[0]["order_id"], "ORD-00047")
        self.assertEqual(self.state.analyses[0]["model"], "mock-template-v1")
        self.assertEqual(
            [e["action"] for e in self.state.audits],
            ["AI_DRAFT_REQUESTED"],
        )
        payload = advisor.calls[0][1]
        self.assertEqual(payload["consent_granted"], True)
        self.assertEqual(payload["draft_type"], "claim")
        self.assertNotIn("customer_name", payload)
        self.assertNotIn("evidence", payload)


class MockAndHttpAdapterTests(unittest.TestCase):
    PAYLOAD = {
        "order_id": "ORD-00047",
        "merchant_id": "MCH-018",
        "channel_code": "ONEPAY",
        "root_cause_code": "DUPLICATE_CAPTURE",
        "open_exposure_vnd": 2_450_000,
        "changes_books": True,
        "approval_level": 2,
        "consent_granted": True,
    }

    def test_mock_advisor_exact_amount_root_cause_and_metadata(self) -> None:
        advisor = MockAiAdvisor()
        explain = advisor.explain_order(self.PAYLOAD)
        self.assertIn("2.450.000", explain["what_happened"])
        self.assertIn("DUPLICATE_CAPTURE", explain["what_happened"])
        self.assertEqual(explain["source"], "mock")
        self.assertEqual(explain["model"], "mock-template-v1")
        self.assertTrue(explain["advisory_only"])

        draft = advisor.draft_order({**self.PAYLOAD, "draft_type": "refund"})
        self.assertEqual(draft["draft_type"], "refund")
        self.assertIn("2.450.000", draft["content"])
        self.assertIn("DUPLICATE_CAPTURE", draft["content"])
        self.assertEqual(draft["source"], "mock")
        self.assertEqual(draft["model"], "mock-template-v1")
        self.assertEqual(explain, advisor.explain_order(self.PAYLOAD))

    def test_http_adapter_timeout_500_and_bad_json_raise_ai_unavailable(self) -> None:
        adapter = HttpAiAdvisorAdapter("https://ai.example", 60)

        def timeout_open(request, timeout=None):
            raise TimeoutError("timed out")

        with self.assertRaises(AiUnavailable):
            with patch("urllib.request.urlopen", timeout_open):
                adapter.explain_order(self.PAYLOAD)

        def server_error_open(request, timeout=None):
            return _FakeResponse(b"oops", status=500)

        with self.assertRaises(AiUnavailableError):
            with patch("urllib.request.urlopen", server_error_open):
                adapter.explain_order(self.PAYLOAD)

        def bad_json_open(request, timeout=None):
            return _FakeResponse(b"not-json")

        with self.assertRaises(AiUnavailableError):
            with patch("urllib.request.urlopen", bad_json_open):
                adapter.draft_order(self.PAYLOAD)
        self.assertEqual(adapter.source, "http")

    def test_http_adapter_success_maps_response_and_uses_timeout(self) -> None:
        calls: list[tuple[str, bytes, float | None]] = []

        def fake_open(request, timeout=None):
            calls.append((request.full_url, request.data, timeout))
            if request.full_url.endswith("/v1/explain"):
                body = {
                    "what_happened": "Đơn ORD-00047 thiếu 2.450.000 VND.",
                    "why": "DUPLICATE_CAPTURE.",
                    "next_step": "Kiểm tra chứng từ.",
                    "advisory_only": True,
                    "disclaimer": "Tư vấn.",
                }
            else:
                body = {
                    "draft_type": "claim",
                    "content": "Bản nháp claim cho ORD-00047.",
                    "advisory_only": True,
                    "disclaimer": "Tư vấn.",
                }
            return _FakeResponse(json.dumps(body, ensure_ascii=False).encode("utf-8"))

        adapter = HttpAiAdvisorAdapter(
            "https://ai.example/", 30, ai_url="https://ai.example/", timeout=75
        )
        with patch("urllib.request.urlopen", fake_open):
            explain = adapter.explain_order(self.PAYLOAD)
            draft = adapter.draft_order({**self.PAYLOAD, "draft_type": "claim"})

        self.assertEqual(explain["source"], "http")
        self.assertEqual(explain["what_happened"], "Đơn ORD-00047 thiếu 2.450.000 VND.")
        self.assertEqual(draft["draft_type"], "claim")
        self.assertEqual(draft["content"], "Bản nháp claim cho ORD-00047.")
        self.assertEqual(calls[0][0], "https://ai.example/v1/explain")
        self.assertEqual(calls[1][0], "https://ai.example/v1/draft")
        self.assertTrue(all(call[2] >= 60 for call in calls))
        sent = json.loads(calls[0][1].decode("utf-8"))
        self.assertEqual(sent, self.PAYLOAD)

    def test_config_and_container_wiring_by_mode(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            cfg = Config.from_env()
            self.assertEqual(cfg.ai_mode, "mock")
            self.assertEqual(cfg.ai_url, "")
            self.assertEqual(cfg.ai_timeout_seconds, 60)
        with patch.dict(
            os.environ,
            {
                "AI_MODE": "http",
                "AI_URL": "https://ai.example",
                "AI_TIMEOUT_SECONDS": "25",
            },
            clear=True,
        ):
            cfg = Config.from_env()
            self.assertEqual(cfg.ai_mode, "http")
            self.assertEqual(cfg.ai_url, "https://ai.example")
            self.assertEqual(cfg.ai_timeout_seconds, 60)
        container = build_container(
            Config(
                Path("."),
                Path("unused.sqlite"),
                date(2026, 12, 2),
                TZ,
                ai_mode="http",
                ai_url="https://ai.example",
            )
        )
        self.assertIsInstance(container.get_ai_advisor(), HttpAiAdvisorAdapter)
        mock_container = build_container(
            Config(Path("."), Path("unused.sqlite"), date(2026, 12, 2), TZ)
        )
        self.assertIsInstance(mock_container.get_ai_advisor(), MockAiAdvisor)


class AiBridgeApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db_path = Path(self._tmp.name) / "ai.sqlite"
        self._initialize_db()
        self.config = Config(
            Path(self._tmp.name),
            self.db_path,
            date(2026, 12, 2),
            TZ,
            demo_mode=True,
        )
        self.client = TestClient(create_app(container=build_container(self.config)))

    def _initialize_db(self) -> None:
        connection = sqlite3.connect(self.db_path)
        try:
            connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
            connection.executemany(
                "INSERT INTO merchants "
                "(merchant_id, trade_name, business_type, channels_json) "
                "VALUES (?, ?, ?, ?)",
                [
                    ("MCH-018", "Cửa hàng 018", "company", '["WEB","ONEPAY"]'),
                    ("MCH-011", "Cửa hàng 011", "household", '["POS"]'),
                ],
            )
            connection.commit()
            ensure_write_schema(connection)
            connection.commit()
            self._seed_order(
                connection,
                order_id="ORD-00047",
                merchant_id="MCH-018",
                root_cause_code="DUPLICATE_CAPTURE",
                approval_level=2,
                changes_books=1,
                exposure=2_450_000,
            )
            self._seed_order(
                connection,
                order_id="ORD-02186",
                merchant_id="MCH-018",
                root_cause_code="IN_TRANSIT",
                approval_level=0,
                changes_books=0,
                exposure=0,
            )
            self._seed_order(
                connection,
                order_id="ORD-01101",
                merchant_id="MCH-011",
                root_cause_code="FEE_OVERCHARGE",
                approval_level=2,
                changes_books=1,
                exposure=500_000,
            )
            connection.execute(
                "INSERT INTO merchant_consents "
                "(merchant_id, purpose, granted, updated_by, updated_at) "
                "VALUES ('MCH-018', 'ai_explanation', 1, 'owner_01', ?)",
                (CLOCK,),
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _seed_order(
        connection: sqlite3.Connection,
        *,
        order_id: str,
        merchant_id: str,
        root_cause_code: str,
        approval_level: int,
        changes_books: int,
        exposure: int,
    ) -> None:
        connection.execute(
            f"INSERT INTO reconciliation_results ({RESULT_COLUMNS}) "
            f"VALUES ({', '.join('?' for _ in range(27))})",
            (
                order_id,
                merchant_id,
                "ONEPAY",
                "ONEPAY",
                "CARD",
                "CARD_DOM",
                "2026-11-20T14:32:00+07:00",
                3_200_000,
                3_000_000,
                3_150_000,
                0,
                0,
                0,
                exposure,
                root_cause_code,
                1 if root_cause_code != "IN_TRANSIT" else 0,
                "P1" if root_cause_code != "IN_TRANSIT" else "NONE",
                "Cash Accounting",
                approval_level,
                "PROPOSED" if root_cause_code != "IN_TRANSIT" else "NONE",
                changes_books,
                "[]",
                "[]",
                "b1-1",
                "0.1",
                "2026-12-02",
                "2026-12-02T00:00:00+07:00",
            ),
        )

    def _execute(self, sql: str, params: tuple = ()) -> None:
        connection = sqlite3.connect(self.db_path)
        try:
            connection.execute(sql, params)
            connection.commit()
        finally:
            connection.close()

    def _rows(self, sql: str, params: tuple = ()) -> list[tuple]:
        connection = sqlite3.connect(self.db_path)
        try:
            return connection.execute(sql, params).fetchall()
        finally:
            connection.close()

    def test_explain_and_draft_success_persist_analysis_and_audit(self) -> None:
        explain = self.client.post(
            "/api/orders/ORD-00047/explain",
            headers=SUBMITTER,
            json={},
        )
        self.assertEqual(explain.status_code, 200)
        body = explain.json()
        self.assertEqual(
            set(body),
            {
                "orderId",
                "whatHappened",
                "why",
                "nextStep",
                "advisoryOnly",
                "disclaimer",
                "generatedAt",
                "source",
                "model",
            },
        )
        self.assertEqual(body["orderId"], "ORD-00047")
        self.assertIn("2.450.000", body["whatHappened"])
        self.assertIn("DUPLICATE_CAPTURE", body["whatHappened"])
        self.assertTrue(body["advisoryOnly"])
        self.assertEqual(body["source"], "mock")
        self.assertEqual(body["model"], "mock-template-v1")

        draft = self.client.post(
            "/api/orders/ORD-00047/draft",
            headers=APPROVER_L2,
            json={"draft_type": "claim"},
        )
        self.assertEqual(draft.status_code, 200)
        draft_body = draft.json()
        self.assertEqual(draft_body["draftType"], "claim")
        self.assertIn("2.450.000", draft_body["text"])
        self.assertEqual(draft_body["source"], "mock")
        self.assertEqual(draft_body["model"], "mock-template-v1")
        self.assertTrue(draft_body["advisoryOnly"])

        analyses = self._rows(
            "SELECT order_id, merchant_id, model, payload_json "
            "FROM ai_analyses ORDER BY rowid"
        )
        self.assertEqual(len(analyses), 2)
        self.assertEqual(analyses[0][:3], ("ORD-00047", "MCH-018", "mock-template-v1"))
        stored = json.loads(analyses[0][3])
        self.assertEqual(stored["order_id"], "ORD-00047")
        self.assertEqual(stored["merchant_id"], "MCH-018")
        self.assertEqual(stored["model"], "mock-template-v1")
        self.assertIn("generatedAt", stored)

        audits = self._rows(
            "SELECT action, actor, role, order_id, merchant_id "
            "FROM audit_logs WHERE action LIKE 'AI_%' ORDER BY rowid"
        )
        self.assertEqual(
            audits,
            [
                ("AI_EXPLAIN_REQUESTED", "acc_staff_01", "SUBMITTER", "ORD-00047", "MCH-018"),
                ("AI_DRAFT_REQUESTED", "owner_01", "APPROVER_L2", "ORD-00047", "MCH-018"),
            ],
        )

    def test_consent_off_in_transit_and_validation_errors_via_api(self) -> None:
        self._execute(
            "UPDATE merchant_consents SET granted = 0 "
            "WHERE merchant_id = 'MCH-018' AND purpose = 'ai_explanation'"
        )
        blocked = self.client.post(
            "/api/orders/ORD-00047/explain",
            headers=SUBMITTER,
            json={},
        )
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(blocked.json()["detail"]["code"], "CONSENT_REQUIRED")
        self.assertEqual(
            self._rows("SELECT count(*) FROM ai_analyses")[0][0], 0
        )
        self.assertEqual(
            self._rows(
                "SELECT count(*) FROM audit_logs WHERE action = 'AI_REQUEST_BLOCKED'"
            )[0][0],
            1,
        )

        self._execute(
            "UPDATE merchant_consents SET granted = 1 "
            "WHERE merchant_id = 'MCH-018' AND purpose = 'ai_explanation'"
        )
        in_transit = self.client.post(
            "/api/orders/ORD-02186/draft",
            headers=SUBMITTER,
            json={"draft_type": "claim"},
        )
        self.assertEqual(in_transit.status_code, 409)
        self.assertEqual(
            in_transit.json()["detail"]["code"], "ORDER_IN_TRANSIT_LOCKED"
        )
        explained = self.client.post(
            "/api/orders/ORD-02186/explain",
            headers=SUBMITTER,
            json={},
        )
        self.assertEqual(explained.status_code, 200)

        extra = self.client.post(
            "/api/orders/ORD-00047/explain",
            headers=SUBMITTER,
            json={"unexpected": True},
        )
        self.assertEqual(extra.status_code, 422)
        self.assertEqual(extra.json()["detail"]["code"], "VALIDATION_ERROR")
        bad_type = self.client.post(
            "/api/orders/ORD-00047/draft",
            headers=SUBMITTER,
            json={"draft_type": "invoice"},
        )
        self.assertEqual(bad_type.status_code, 422)
        self.assertEqual(bad_type.json()["detail"]["code"], "VALIDATION_ERROR")
        cross_shop = self.client.post(
            "/api/orders/ORD-01101/explain",
            headers=SUBMITTER,
            json={},
        )
        self.assertEqual(cross_shop.status_code, 404)
        self.assertEqual(cross_shop.json()["detail"]["code"], "NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
