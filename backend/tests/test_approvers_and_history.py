"""Unit tests for tenant approvers endpoint and AI bridge 20-turn merchant-scoped history."""

from __future__ import annotations

import unittest
from typing import Any

from fastapi.testclient import TestClient

from app.application.ai_bridge_service import AiBridgeService
from app.application.auth_service import AuthService
from app.application.ops_service import OperationsService
from app.config import Config
from app.container import AppContainer
from app.main import create_app


class _FakeOpsStore:
    def __init__(self) -> None:
        self.meta = {
            "MCH-011": {
                "merchant_id": "MCH-011",
                "trade_name": "SME Alpha",
                "business_type": "company",
                "channels": ["SHOPEE"],
            },
            "MCH-018": {
                "merchant_id": "MCH-018",
                "trade_name": "Organic Góc Bếp",
                "business_type": "household",
                "channels": ["WEB"],
            },
        }

    def get_merchant_meta(self, merchant_id: str) -> dict[str, Any] | None:
        return self.meta.get(merchant_id)

    def list_merchant_approver_names(self, merchant_id: str) -> list[str]:
        if merchant_id == "MCH-011":
            return ["Nguyễn Văn Duyệt", "Kế toán trưởng"]
        return []


class _FakeNotifier:
    def send(self, **kwargs: Any) -> dict[str, Any]:
        return {"delivered": True, "status": "SANDBOX_LOGGED", "mode": "sandbox"}


class _FakeRepo:
    def ensure_ready(self) -> None:
        pass

    def merchants(self) -> list[dict[str, Any]]:
        return [
            {
                "merchant_id": "MCH-011",
                "trade_name": "SME Alpha",
                "business_type": "company",
                "channels": ["SHOPEE"],
            },
            {
                "merchant_id": "MCH-018",
                "trade_name": "Organic Góc Bếp",
                "business_type": "household",
                "channels": ["WEB"],
            },
        ]

    def dashboard(self, merchant_id: str) -> dict[str, Any] | None:
        return {"merchant_id": merchant_id, "channels": [], "ageing": [], "non_revenue_credits": []}

    def orders(self, merchant_id: str) -> list[dict[str, Any]] | None:
        return []

    def order(self, order_id: str) -> dict[str, Any] | None:
        return None

    def audit_logs(self, merchant_id: str) -> list[dict[str, Any]] | None:
        return []

    def consent(self, merchant_id: str) -> dict[str, Any] | None:
        return {
            "representative_name": "Owner",
            "purpose": "ai_explanation, vpbank_sharing",
            "status": "GRANTED",
            "at": "2026-12-01T00:00:00Z",
        }


class _CapturingAiAdvisor:
    def __init__(self) -> None:
        self.last_payload: dict[str, Any] | None = None

    def assistant_query(self, query_payload: dict[str, Any]) -> dict[str, Any]:
        self.last_payload = query_payload
        return {
            "thread_id": query_payload.get("thread_id", "t1"),
            "status": "answered",
            "answer": "OK",
            "suggested_questions": ["Q1", "Q2"],
        }


class ApproversAndHistoryBridgeTests(unittest.TestCase):
    def test_approvers_endpoint_scoped_by_tenant_and_blocks_rm(self) -> None:
        auth = AuthService(secret="test-secret-key-approvers", repository=_FakeRepo())
        ops = OperationsService(ops_store=_FakeOpsStore(), notifier=_FakeNotifier())  # type: ignore[arg-type]

        container = AppContainer(
            config=Config.from_env(),
            read_repository=_FakeRepo(),  # type: ignore[arg-type]
            auth_service=auth,
            ops_service=ops,
        )
        client = TestClient(create_app(container=container))

        sme_session = auth.issue_demo_session("sme_owner", merchant_ids=["MCH-011"])
        res = client.get(
            "/api/merchants/MCH-011/approvers",
            headers={"X-Session-Token": sme_session.token},
        )
        self.assertEqual(res.status_code, 200)
        items = res.json()
        names = [item["display_name"] for item in items]
        self.assertIn("Giám đốc doanh nghiệp SME", names)
        self.assertIn("Kế toán trưởng", names)
        self.assertIn("Nguyễn Văn Duyệt", names)
        self.assertTrue(items[0]["is_current_user"])

        # Unauthorized merchant -> 403
        res_other = client.get(
            "/api/merchants/MCH-018/approvers",
            headers={"X-Session-Token": sme_session.token},
        )
        self.assertEqual(res_other.status_code, 403)

        # RM role -> 403
        rm_session = auth.issue_demo_session("rm_vpbank", merchant_ids=["MCH-011"])
        res_rm = client.get(
            "/api/merchants/MCH-011/approvers",
            headers={"X-Session-Token": rm_session.token},
        )
        self.assertEqual(res_rm.status_code, 403)

    def test_ai_bridge_filters_history_by_merchant_caps_20_and_masks_pii(self) -> None:
        auth = AuthService(secret="test-secret-key-approvers", repository=_FakeRepo())
        owner_session = auth.issue_demo_session(
            "merchant_owner", merchant_ids=["MCH-018"]
        ).claims
        ai_port = _CapturingAiAdvisor()
        bridge = AiBridgeService(
            repository=_FakeRepo(),  # type: ignore[arg-type]
            ai_advisor=ai_port,  # type: ignore[arg-type]
        )
        history = [
            {"role": "user", "content": f"Other {i}", "merchant_id": "MCH-011"}
            for i in range(5)
        ] + [
            {"role": "user", "content": f"M18 turn {i} 0987654321", "merchant_id": "MCH-018"}
            for i in range(25)
        ]
        res = bridge.assistant_query(
            {
                "thread_id": "t-bridge",
                "question": "Kiểm tra giúp 0912345678",
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
                "consent_ai_granted": True,
                "history": history,
            },
            session=owner_session,
        )
        self.assertEqual(res["suggested_questions"], ["Q1", "Q2"])
        assert ai_port.last_payload is not None
        fwd_hist = ai_port.last_payload["history"]
        self.assertEqual(len(fwd_hist), 20)
        self.assertEqual(fwd_hist[0]["content"].startswith("M18 turn 5"), True)
        self.assertNotIn("0987654321", fwd_hist[-1]["content"])
        self.assertNotIn("0912345678", ai_port.last_payload["question"])
        self.assertTrue(all(h["merchant_id"] == "MCH-018" for h in fwd_hist))

    def test_ai_bridge_fail_closed_history_drops_null_merchant_non_list_and_rm_order_id(self) -> None:
        auth = AuthService(secret="test-secret-key-approvers", repository=_FakeRepo())
        owner_session = auth.issue_demo_session(
            "merchant_owner", merchant_ids=["MCH-018"]
        ).claims
        rm_session = auth.issue_demo_session(
            "rm_vpbank", merchant_ids=["MCH-018"]
        ).claims
        ai_port = _CapturingAiAdvisor()
        bridge = AiBridgeService(
            repository=_FakeRepo(),  # type: ignore[arg-type]
            ai_advisor=ai_port,  # type: ignore[arg-type]
        )

        # 1. Non-list history doesn't crash
        bridge.assistant_query(
            {
                "thread_id": "t-nonlist",
                "question": "Tổng quan",
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
                "consent_ai_granted": True,
                "history": "not-a-list",
            },
            session=owner_session,
        )
        assert ai_port.last_payload is not None
        self.assertEqual(ai_port.last_payload["history"], [])

        # 2. Missing merchant_id turns are dropped (fail-closed), and RM turns strip order_id
        bridge.assistant_query(
            {
                "thread_id": "t-rm",
                "question": "Tóm tắt danh mục",
                "actor_role": "rm_vpbank",
                "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-018"},
                "consent_ai_granted": True,
                "consent_vpbank_sharing": True,
                "history": [
                    {"role": "user", "content": "Untagged turn", "merchant_id": None},
                    {"role": "system", "content": "Valid RM turn", "merchant_id": "MCH-018", "order_id": "ORD-00047"},
                ],
            },
            session=rm_session,
        )
        assert ai_port.last_payload is not None
        fwd = ai_port.last_payload["history"]
        self.assertEqual(len(fwd), 1)
        self.assertEqual(fwd[0]["content"], "Valid RM turn")
        self.assertEqual(fwd[0]["role"], "user")
        self.assertIsNone(fwd[0]["order_id"])


if __name__ == "__main__":
    unittest.main()
