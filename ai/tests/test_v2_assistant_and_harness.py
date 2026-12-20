"""Comprehensive tests for V2 Contextual Assistant, UI Actions, SQLite Sandbox, and Python Agent Harness."""

from __future__ import annotations

import inspect
import json
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.application import ports as app_ports
from app.config import AiConfig
from app.container import build_ai_container
from app.infrastructure.local_dataset_tools import LocalDatasetToolAdapter
from app.infrastructure.sqlite_sandbox import SqliteMemorySandboxAdapter
from app.main import create_app


class V2AssistantAndHarnessTests(unittest.TestCase):
    def _build_client(self, *, case_events: list[dict] | None = None) -> TestClient:
        cfg = AiConfig.from_env(env_file=None, environ={"AI_PROVIDER": "mock"})
        tool_adapter = LocalDatasetToolAdapter(case_events=case_events or ())
        container = build_ai_container(config=cfg, tool_gateway=tool_adapter)
        return TestClient(create_app(container=container))

    def test_v2_ports_are_synchronous_def(self) -> None:
        for port_cls, methods in (
            (
                app_ports.ToolGatewayPort,
                ("get_order_context", "get_period_metrics", "get_case_stats", "create_snapshot"),
            ),
            (
                app_ports.SandboxRunnerPort,
                ("execute_readonly_sql", "verify_shadow_ledger"),
            ),
            (app_ports.InvestigationRuntimePort, ("investigate",)),
        ):
            for method_name in methods:
                fn = getattr(port_cls, method_name)
                self.assertFalse(
                    inspect.iscoroutinefunction(fn),
                    f"{port_cls.__name__}.{method_name} must be synchronous def",
                )

    def test_sqlite_sandbox_readonly_enforcement_and_real_dataset_shadow_ledger(self) -> None:
        adapter = LocalDatasetToolAdapter()
        sandbox = SqliteMemorySandboxAdapter()

        # Verify real dataset snapshot for ORD-00223 (MCH-028 OnePay card rail ambiguity)
        snap_223 = adapter.create_snapshot("MCH-028", order_id="ORD-00223")
        if snap_223 is None:
            self.skipTest("Local dataset backend/.local/reconciliation.sqlite not present")

        # PII column payer_name must never enter snapshot
        for pay in snap_223.tables["payments"]:
            self.assertNotIn("payer_name", pay)

        # Forbidden mutating SQL must be rejected
        for bad_sql in (
            "DELETE FROM payments",
            "DROP TABLE orders",
            "SELECT 1; DROP TABLE payments",
            "PRAGMA table_info(payments)",
        ):
            with self.subTest(bad_sql=bad_sql):
                with self.assertRaises(ValueError):
                    sandbox.execute_readonly_sql(snap_223, bad_sql)

        # Valid SELECT works
        q = sandbox.execute_readonly_sql(snap_223, "SELECT payment_id, fee_vnd FROM payments")
        self.assertGreaterEqual(q.row_count, 1)

        # Shadow-Ledger Proof detects fee variance against CTR-0324 / CTR-0325
        proofs_223 = sandbox.verify_shadow_ledger(snap_223, "ORD-00223")
        self.assertTrue(any(p.metric_name == "contract_fee_vs_observed_fee" for p in proofs_223))
        fee_proof = next(p for p in proofs_223 if p.metric_name == "contract_fee_vs_observed_fee")
        self.assertEqual(fee_proof.backend_value_vnd, 25034)
        self.assertTrue(fee_proof.verified_by_code)
        self.assertIn("PAY-000219", fee_proof.evidence_ids)

    def test_case_lifecycle_stats_exact_v2_example_and_missing_coverage(self) -> None:
        # V2 §4.4 worked example: A (created 20/10, closed 02/11), B (created 10/11, open), C (created 15/11, closed 20/11)
        # Expected for 2026-11-01..2026-11-30 (+07:00): 2 new (B, C), 2 resolved (A, C), 1 open_at_end (B)
        sample_events = [
            {"case_id": "CASE-A", "merchant_id": "MCH-011", "root_cause_code": "COD_NOT_REMITTED", "event_type": "created", "at": "2026-10-20T09:00:00+07:00"},
            {"case_id": "CASE-A", "merchant_id": "MCH-011", "root_cause_code": "COD_NOT_REMITTED", "event_type": "closed", "status": "CLOSED", "at": "2026-11-02T14:30:00+07:00"},
            {"case_id": "CASE-B", "merchant_id": "MCH-011", "root_cause_code": "DUPLICATE_CAPTURE", "event_type": "created", "at": "2026-11-10T10:15:00+07:00"},
            {"case_id": "CASE-C", "merchant_id": "MCH-011", "root_cause_code": "FEE_VARIANCE", "event_type": "created", "at": "2026-11-15T08:00:00+07:00"},
            {"case_id": "CASE-C", "merchant_id": "MCH-011", "root_cause_code": "FEE_VARIANCE", "event_type": "closed", "status": "CLOSED", "at": "2026-11-20T18:00:00+07:00"},
            # IN_TRANSIT / NONE must never be counted
            {"case_id": "CASE-IGNORED", "merchant_id": "MCH-011", "root_cause_code": "IN_TRANSIT", "event_type": "created", "at": "2026-11-12T08:00:00+07:00"},
        ]
        client = self._build_client(case_events=sample_events)
        res = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-stats-01",
                "question": "Từ 01/11 đến 30/11/2026 có bao nhiêu hồ sơ mới và đã giải quyết?",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-3",
                    "merchant_id": "MCH-011",
                    "order_id": "ORD-00373",
                    "as_of_date": "2026-12-02",
                },
                "target_context": {
                    "screen_id": "SC-2",
                    "period": {"from": "2026-11-01", "to": "2026-11-30"},
                },
            },
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "answered")
        self.assertEqual(body["facts"]["new_created"], 2)
        self.assertEqual(body["facts"]["resolved"], 2)
        self.assertEqual(body["facts"]["open_at_end"], 1)
        action_types = [a["type"] for a in body["ui_actions"]]
        self.assertIn("navigate", action_types)
        self.assertIn("apply_filter", action_types)

        # Missing history must return needs_review (NOT fake 0)
        empty_adapter = LocalDatasetToolAdapter(
            db_path=Path("nonexistent.sqlite"),
            data_root=Path("nonexistent_dir"),
        )
        empty_client = TestClient(
            create_app(
                container=build_ai_container(
                    config=AiConfig.from_env(env_file=None, environ={"AI_PROVIDER": "mock"}),
                    tool_gateway=empty_adapter,
                )
            )
        )
        missing_res = empty_client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-empty",
                "question": "Tháng 11 có bao nhiêu hồ sơ mới?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-999"},
            },
        )
        self.assertEqual(missing_res.status_code, 200)
        self.assertEqual(missing_res.json()["status"], "needs_review")
        self.assertIsNone(missing_res.json()["facts"]["new_created"])

    def test_v2_reinvestigate_ord_00223_multi_agent_voting_and_streaming(self) -> None:
        client = self._build_client()
        payload = {
            "thread_id": "thread-inv-223",
            "question": "Vì sao phí thẻ cao như vậy? Kiểm tra lại giúp anh xem có chắc đã chọn đúng tuyến thẻ không?",
            "consent_ai_granted": True,
            "explicit_reinvestigate": True,
            "page_context": {
                "screen_id": "SC-3",
                "merchant_id": "MCH-028",
                "order_id": "ORD-00223",
                "as_of_date": "2026-12-02",
            },
        }
        res = client.post("/v1/assistant/query", json=payload)
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "needs_review")
        self.assertIsNotNone(body["investigation_id"])
        report = body["investigation_report"]
        self.assertEqual(report["consensus_ratio"], "2/2")
        self.assertEqual(report["telemetry"]["agents_run"], 2)
        self.assertGreaterEqual(report["telemetry"]["parallel_batches"], 2)
        self.assertGreaterEqual(len(report["progress_events"]), 4)
        self.assertTrue(report["missing_evidence"])

        # Investigation lookup enforces merchant scope
        inv_id = body["investigation_id"]
        ok_lookup = client.get(f"/v1/assistant/investigations/{inv_id}?merchant_id=MCH-028")
        self.assertEqual(ok_lookup.status_code, 200)
        wrong_lookup = client.get(f"/v1/assistant/investigations/{inv_id}?merchant_id=MCH-011")
        self.assertEqual(wrong_lookup.status_code, 404)

        # Progress streaming endpoint emits NDJSON progress events followed by final payload
        stream_res = client.post("/v1/assistant/query/stream", json=payload)
        self.assertEqual(stream_res.status_code, 200)
        lines = [json.loads(line) for line in stream_res.text.strip().splitlines() if line.strip()]
        self.assertGreaterEqual(len(lines), 2)
        self.assertEqual(lines[0]["type"], "progress")
        self.assertEqual(lines[-1]["type"], "final")
        self.assertEqual(lines[-1]["response"]["status"], "needs_review")

    def test_v2_prefill_draft_ui_action_and_merchant_switch_and_rm_scope(self) -> None:
        client = self._build_client()

        # Safe UI action prefill_draft for ORD-00373 (MCH-011)
        prefill = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-ui-01",
                "question": "Điền sẵn bản nháp hoàn tiền cho đơn này giúp anh",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-3",
                    "merchant_id": "MCH-011",
                    "order_id": "ORD-00373",
                },
            },
        )
        self.assertEqual(prefill.status_code, 200)
        p_body = prefill.json()
        self.assertEqual(p_body["status"], "answered")
        prefill_actions = [a for a in p_body["ui_actions"] if a["type"] == "prefill_draft"]
        self.assertEqual(len(prefill_actions), 1)
        self.assertTrue(prefill_actions[0]["requires_confirm"])
        self.assertIn("931.000 ₫", prefill_actions[0]["params"]["content"])

        # Switch merchant on same thread_id -> resets scope cleanly
        switched = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-ui-01",
                "question": "Tháng này tổng quan doanh thu thế nào?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(switched.status_code, 200)
        self.assertIn("làm mới ngữ cảnh", switched.json()["answer"].lower())

        # Unauthorized merchant -> denied
        denied = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-rbac",
                "question": "Giải thích đơn này",
                "consent_ai_granted": True,
                "authorized_merchant_ids": ["MCH-018"],
                "page_context": {"screen_id": "SC-3", "merchant_id": "MCH-011", "order_id": "ORD-00373"},
            },
        )
        self.assertEqual(denied.status_code, 200)
        self.assertEqual(denied.json()["status"], "denied")

        # RM SC-7: requires dual consent (403 without vpbank_sharing), denies order detail, allows portfolio
        rm_base = {
            "thread_id": "thread-rm",
            "question": "Những cửa hàng được phân công có vấn đề dòng tiền nào đáng chú ý?",
            "actor_role": "rm_vpbank",
            "authorized_merchant_ids": ["MCH-011", "MCH-018"],
            "consent_ai_granted": True,
            "consent_vpbank_granted": False,
            "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-011"},
        }
        self.assertEqual(client.post("/v1/assistant/query", json=rm_base).status_code, 403)

        rm_ok = client.post(
            "/v1/assistant/query",
            json={**rm_base, "consent_vpbank_granted": True},
        )
        self.assertEqual(rm_ok.status_code, 200)
        self.assertEqual(rm_ok.json()["status"], "answered")

        rm_order_denied = client.post(
            "/v1/assistant/query",
            json={
                **rm_base,
                "consent_vpbank_granted": True,
                "question": "Xem chi tiết đơn ORD-00373",
            },
        )
        self.assertEqual(rm_order_denied.status_code, 200)
        self.assertEqual(rm_order_denied.json()["status"], "denied")


if __name__ == "__main__":
    unittest.main()
