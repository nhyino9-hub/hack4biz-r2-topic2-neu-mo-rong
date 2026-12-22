"""Comprehensive tests for V2 Contextual Assistant, UI Actions, SQLite Sandbox, and Python Agent Harness."""

from __future__ import annotations

import inspect
import json
import time
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.application import ports as app_ports
from app.config import AiConfig
from app.container import build_ai_container
from app.infrastructure.knowledge.retriever import LocalKnowledgeRetriever
from app.infrastructure.local_dataset_tools import LocalDatasetToolAdapter
from app.infrastructure.python_harness_runtime import PythonAgentHarnessRuntime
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
                (
                    "get_order_context",
                    "get_period_metrics",
                    "get_anomaly_summary",
                    "get_case_stats",
                    "create_snapshot",
                ),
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

    def test_anomaly_query_sc7_owner_routing_and_apply_filter_payload(self) -> None:
        adapter = LocalDatasetToolAdapter()
        expected = adapter.get_anomaly_summary("MCH-018")
        if expected is None:
            self.skipTest("Local dataset backend/.local/reconciliation.sqlite not present")

        client = self._build_client()

        # 1. Merchant owner on SC-7 (CashflowHealth) asking about anomalies must NOT misroute to rm_portfolio
        res = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-anomaly-sc7",
                "question": "Có bao nhiêu giao dịch bất thường?",
                "actor_role": "merchant_owner",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "answered")
        self.assertEqual(body["facts"]["total_anomalies"], expected["total_anomalies"])
        self.assertEqual(body["facts"]["in_transit_excluded"], expected["in_transit_excluded"])
        self.assertIsInstance(body["facts"]["total_open_exposure_vnd"], int)
        # Ensure NONE and IN_TRANSIT never appear in by_root_cause
        rc_codes = {item["root_cause_code"] for item in body["facts"]["by_root_cause"]}
        self.assertNotIn("NONE", rc_codes)
        self.assertNotIn("IN_TRANSIT", rc_codes)
        # Must emit apply_filter with only_anomalies=True
        filter_actions = [a for a in body["ui_actions"] if a["type"] == "apply_filter"]
        self.assertEqual(len(filter_actions), 1)
        self.assertTrue(filter_actions[0]["params"]["only_anomalies"])
        self.assertEqual(filter_actions[0]["params"]["screen_id"], "SC-2")

        # 2. Filtered anomaly query: high-risk (P1) + channel + approval status
        filtered_res = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-anomaly-filtered",
                "question": "Lọc giúp anh các đơn rủi ro cao kênh Shopee đang chờ duyệt",
                "actor_role": "merchant_owner",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(filtered_res.status_code, 200)
        f_body = filtered_res.json()
        self.assertEqual(f_body["status"], "answered")
        f_actions = [a for a in f_body["ui_actions"] if a["type"] == "apply_filter"]
        self.assertEqual(len(f_actions), 1)
        params = f_actions[0]["params"]
        self.assertEqual(params["priority"], "P1")
        self.assertEqual(params["channel_code"], "SHOPEE")
        self.assertEqual(params["approval_status"], "PENDING_APPROVAL")
        self.assertTrue(params["only_anomalies"])

        # 3. Single-order question containing 'lệch tiền' still routes to order_explain (not anomaly_query)
        single_res = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-single-order",
                "question": "Vì sao đơn ORD-00373 bị lệch tiền?",
                "actor_role": "merchant_owner",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-3",
                    "merchant_id": "MCH-011",
                    "order_id": "ORD-00373",
                },
            },
        )
        self.assertEqual(single_res.status_code, 200)
        self.assertEqual(single_res.json()["facts"].get("order_id"), "ORD-00373")

        # 4. Anomaly query with "chờ phê duyệt" routes to anomaly_query (not approval_status)
        #    and uses Vietnamese labels in UiAction.label & answer without leaking snake_case codes
        pending_res = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-anomaly-pending-approval",
                "question": "Lọc các đơn bất thường COD chưa nộp đang chờ phê duyệt",
                "actor_role": "merchant_owner",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(pending_res.status_code, 200)
        p_body = pending_res.json()
        self.assertEqual(p_body["status"], "answered")
        self.assertIn("total_anomalies", p_body["facts"])
        p_actions = [a for a in p_body["ui_actions"] if a["type"] == "apply_filter"]
        self.assertEqual(len(p_actions), 1)
        self.assertEqual(p_actions[0]["params"]["approval_status"], "PENDING_APPROVAL")
        self.assertEqual(p_actions[0]["params"]["root_cause_code"], "COD_NOT_REMITTED")
        self.assertIn("Chờ phê duyệt", p_actions[0]["label"])
        self.assertIn("COD đã thu nhưng chưa nộp về", p_actions[0]["label"])
        self.assertNotIn("PENDING_APPROVAL", p_actions[0]["label"])
        self.assertNotIn("COD_NOT_REMITTED", p_actions[0]["label"])
        self.assertNotIn("PENDING_APPROVAL", p_body["answer"])
        self.assertNotIn("COD_NOT_REMITTED", p_body["answer"])

        # 5. target_context.root_cause_code with invalid / NONE / IN_TRANSIT is safely ignored
        for bad_rc in ("NONE", "IN_TRANSIT", "INVALID_CODE"):
            with self.subTest(bad_rc=bad_rc):
                bad_res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-bad-rc-{bad_rc}",
                        "question": "Có bao nhiêu giao dịch bất thường?",
                        "actor_role": "merchant_owner",
                        "consent_ai_granted": True,
                        "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018"},
                        "target_context": {"root_cause_code": bad_rc},
                    },
                )
                self.assertEqual(bad_res.status_code, 200)
                b_body = bad_res.json()
                self.assertEqual(b_body["status"], "answered")
                self.assertNotIn("root_cause_code", b_body["filters_used"])
                b_actions = [a for a in b_body["ui_actions"] if a["type"] == "apply_filter"]
                self.assertEqual(len(b_actions), 1)
                self.assertNotIn("root_cause_code", b_actions[0]["params"])

    def test_harness_enforces_bounded_timeout_without_hanging(self) -> None:
        class _SlowToolAdapter(LocalDatasetToolAdapter):
            def create_snapshot(self, merchant_id: str, *, order_id: str | None = None, as_of_date: str | None = None):
                time.sleep(0.5)
                return None

        runtime = PythonAgentHarnessRuntime(
            tool_gateway=_SlowToolAdapter(),
            sandbox=SqliteMemorySandboxAdapter(),
            knowledge_retriever=LocalKnowledgeRetriever(),
        )
        t0 = time.monotonic()
        report = runtime.investigate(
            merchant_id="MCH-028",
            order_id="ORD-00223",
            question="Kiểm tra lại đơn này",
            timeout_seconds=0.1,
        )
        elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 0.45)
        self.assertEqual(report.status, "needs_review")
        self.assertEqual(report.telemetry.voting_outcome, "timeout")

    def test_v2_bilingual_english_assistant_queries_and_locale_fallback(self) -> None:
        client = self._build_client()

        # 1. Explicit English question with locale="en" -> English anomaly response & EN UI action label
        en_anomaly = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-en-01",
                "question": "Filter high-risk P1 anomalies on Shopee pending approval",
                "locale": "en",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(en_anomaly.status_code, 200)
        en_body = en_anomaly.json()
        self.assertEqual(en_body["status"], "answered")
        self.assertIn("Merchant MCH-018", en_body["answer"])
        self.assertIn("advisory only", en_body["disclaimer"].lower())
        f_actions = [a for a in en_body["ui_actions"] if a["type"] == "apply_filter"]
        self.assertEqual(len(f_actions), 1)
        self.assertIn("Filter orders:", f_actions[0]["label"])
        self.assertEqual(f_actions[0]["params"]["priority"], "P1")
        self.assertEqual(f_actions[0]["params"]["channel_code"], "SHOPEE")
        self.assertEqual(f_actions[0]["params"]["approval_status"], "PENDING_APPROVAL")

        # 2. English question even when locale="vi" -> auto-detects English response
        en_explain = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-en-02",
                "question": "Why is order ORD-00373 discrepant?",
                "locale": "vi",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-3", "merchant_id": "MCH-011", "order_id": "ORD-00373"},
            },
        )
        self.assertEqual(en_explain.status_code, 200)
        exp_body = en_explain.json()
        self.assertEqual(exp_body["status"], "answered")
        self.assertIn("Order ORD-00373", exp_body["answer"])
        self.assertIn("advisory only", exp_body["disclaimer"].lower())

        # 3. English RM order-detail denial & consent error localized in English
        rm_denied_consent = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-en-rm",
                "question": "Show portfolio summary",
                "locale": "en",
                "actor_role": "rm_vpbank",
                "consent_ai_granted": True,
                "consent_vpbank_granted": False,
                "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-011"},
            },
        )
        self.assertEqual(rm_denied_consent.status_code, 403)
        self.assertIn("dual consent", rm_denied_consent.json()["detail"].lower())

        rm_order_en = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-en-rm-ord",
                "question": "Show detail for ORD-00373",
                "locale": "en",
                "actor_role": "rm_vpbank",
                "consent_ai_granted": True,
                "consent_vpbank_granted": True,
                "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-011"},
            },
        )
        self.assertEqual(rm_order_en.status_code, 200)
        self.assertEqual(rm_order_en.json()["status"], "denied")
        self.assertIn("aggregate metrics", rm_order_en.json()["answer"].lower())

        # 4. RM cannot bypass aggregate-only guard via explicit_reinvestigate or reinvestigate keywords
        rm_reinv = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-en-rm-reinv",
                "question": "Reinvestigate ORD-00373 right now",
                "locale": "en",
                "actor_role": "rm_vpbank",
                "explicit_reinvestigate": True,
                "consent_ai_granted": True,
                "consent_vpbank_granted": True,
                "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-011"},
            },
        )
        self.assertEqual(rm_reinv.status_code, 200)
        self.assertEqual(rm_reinv.json()["status"], "denied")
        self.assertIsNone(rm_reinv.json()["investigation_id"])

        # 5. EN quick prompt "Prepare an advisory draft for order {orderId}" routes to prefill_draft
        en_draft = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-en-draft",
                "question": "Prepare an advisory draft for order ORD-00373",
                "locale": "en",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-3",
                    "merchant_id": "MCH-011",
                    "order_id": "ORD-00373",
                },
            },
        )
        self.assertEqual(en_draft.status_code, 200)
        en_draft_body = en_draft.json()
        self.assertEqual(en_draft_body["status"], "answered")
        self.assertTrue(
            any(a["type"] == "prefill_draft" for a in en_draft_body["ui_actions"])
        )

    def test_sqlite_sandbox_parameterized_integer_refund_deduction_and_deadline(self) -> None:
        from app.domain.models import SnapshotData
        from app.infrastructure.sqlite_sandbox import _int_value, _round_half_up_bps

        # Decimal ROUND_HALF_UP (zero float) including negative VND
        self.assertEqual(_int_value("-150000"), -150000)
        self.assertEqual(_int_value("1234.5"), 1235)
        self.assertEqual(_int_value("-1234.5"), -1235)
        self.assertIsNone(_int_value(True))
        self.assertEqual(_round_half_up_bps(100_000, 150), 1500)
        self.assertEqual(_round_half_up_bps(100_005, 100), 1000)

        sandbox = SqliteMemorySandboxAdapter()

        # Special chars in provider_code & negative VND with INTEGER affinity
        snap_special = SnapshotData(
            snapshot_id="snap-test-special",
            merchant_id="MCH-028",
            order_id="ORD-99001",
            as_of_date="2026-12-05",
            rule_version="b1-1",
            tables={
                "orders": (
                    {
                        "order_id": "ORD-99001",
                        "customer_payable_vnd": "500000",
                        "open_exposure_vnd": "-500000",
                    },
                ),
                "payments": (
                    {
                        "payment_id": "PAY-1",
                        "order_id": "ORD-99001",
                        "status": "success",
                        "amount_vnd": "500000",
                        "fee_vnd": "7500",
                        "net_vnd": "492500",
                        "provider_code": "ONE'PAY; DROP TABLE orders--",
                        "method_code": "CARD",
                    },
                ),
                "contracts": (
                    {
                        "contract_id": "CTR-SPECIAL",
                        "provider_code": "ONE'PAY; DROP TABLE orders--",
                        "method_code": "CARD",
                        "rail_code": "CARD_DOM",
                        "percent_bps": "100",
                        "fixed_fee_vnd": "0",
                        "payment_fee_bps": "0",
                    },
                ),
                "refunds": (),
                "settlement_lines": (),
            },
            evidence_ids=("PAY-1", "CTR-SPECIAL"),
        )
        proofs_special = sandbox.verify_shadow_ledger(snap_special, "ORD-99001")
        self.assertEqual(len(proofs_special), 1)
        self.assertEqual(proofs_special[0].metric_name, "contract_fee_vs_observed_fee")
        self.assertIn("WHERE provider_code = ? AND method_code = ?", proofs_special[0].reproducible_sql)
        self.assertEqual(proofs_special[0].backend_value_vnd, 7500)
        self.assertEqual(proofs_special[0].recomputed_value_vnd, 5000)
        self.assertEqual(proofs_special[0].delta_vnd, 2500)

        # Verify INTEGER affinity in SQLite (negative numbers sum as int, bool flags become 1/0, not NULL)
        snap_bools = SnapshotData(
            snapshot_id="snap-test-bools",
            merchant_id="MCH-028",
            order_id="ORD-99001",
            as_of_date="2026-12-05",
            rule_version="b1-1",
            tables={
                "orders": (
                    {
                        "order_id": "ORD-99001",
                        "open_exposure_vnd": -500000,
                        "is_exception": True,
                        "changes_books": False,
                        "rail_assumption": True,
                    },
                ),
            },
            evidence_ids=(),
        )
        agg = sandbox.execute_readonly_sql(
            snap_bools,
            "SELECT SUM(open_exposure_vnd), is_exception, changes_books, rail_assumption "
            "FROM orders WHERE open_exposure_vnd < 0",
        )
        self.assertEqual(agg.rows[0], (-500000, 1, 0, 1))
        self.assertIsInstance(agg.rows[0][0], int)

        # Refunded duplicate capture: full refund cancels overpayment proof
        snap_refunded_dup = SnapshotData(
            snapshot_id="snap-test-refunded",
            merchant_id="MCH-011",
            order_id="ORD-99002",
            as_of_date="2026-12-05",
            rule_version="b1-1",
            tables={
                "orders": (
                    {
                        "order_id": "ORD-99002",
                        "customer_payable_vnd": 300000,
                        "open_exposure_vnd": 0,
                    },
                ),
                "payments": (
                    {
                        "payment_id": "PAY-A",
                        "order_id": "ORD-99002",
                        "status": "success",
                        "amount_vnd": 300000,
                        "fee_vnd": 3000,
                        "net_vnd": 297000,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                    {
                        "payment_id": "PAY-B",
                        "order_id": "ORD-99002",
                        "status": "success",
                        "amount_vnd": 300000,
                        "fee_vnd": 3000,
                        "net_vnd": 297000,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                ),
                "refunds": (
                    {
                        "refund_id": "REF-1",
                        "order_id": "ORD-99002",
                        "status": "succeeded",
                        "amount_vnd": 300000,
                    },
                ),
                "contracts": (),
                "settlement_lines": (),
            },
            evidence_ids=("PAY-A", "PAY-B", "REF-1"),
        )
        proofs_refunded = sandbox.verify_shadow_ledger(snap_refunded_dup, "ORD-99002")
        self.assertFalse(any(p.metric_name == "duplicate_capture_check" for p in proofs_refunded))

        # Heavy recursive query aborts cleanly at progress handler deadline
        heavy_sql = (
            "SELECT COUNT(*) FROM ("
            "WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM cnt WHERE x < 5000000) "
            "SELECT x FROM cnt)"
        )
        with self.assertRaises(TimeoutError):
            sandbox.execute_readonly_sql(snap_special, heavy_sql, timeout_seconds=0.01)

    def test_invalid_dates_rejected_and_dynamic_as_of_date_preserved(self) -> None:
        client = self._build_client()

        # Invalid calendar date 30/02/2026 must be rejected cleanly (needs_clarification)
        res_feb30 = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-bad-date-1",
                "question": "Từ 01/02/2026 đến 30/02/2026 có bao nhiêu hồ sơ mới?",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-2",
                    "merchant_id": "MCH-011",
                    "as_of_date": "2026-12-05",
                },
            },
        )
        self.assertEqual(res_feb30.status_code, 200)
        self.assertEqual(res_feb30.json()["status"], "needs_clarification")
        self.assertEqual(res_feb30.json()["data_version"]["as_of_date"], "2026-12-05")
        self.assertIsInstance(res_feb30.json().get("suggested_questions"), list)

        # Reversed range d1 > d2 must be rejected cleanly
        res_reversed = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-bad-date-2",
                "question": "How many new cases from 2026-11-30 to 2026-11-01?",
                "locale": "en",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-2",
                    "merchant_id": "MCH-011",
                    "as_of_date": "2026-12-06",
                },
            },
        )
        self.assertEqual(res_reversed.status_code, 200)
        self.assertEqual(res_reversed.json()["status"], "needs_clarification")
        self.assertEqual(res_reversed.json()["data_version"]["as_of_date"], "2026-12-06")

        # Anomaly query with invalid date (30/02/2026) and reversed range -> needs_clarification
        res_anom_feb30 = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-bad-date-anom-1",
                "question": "Có bao nhiêu giao dịch bất thường từ 01/02/2026 đến 30/02/2026?",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-2",
                    "merchant_id": "MCH-018",
                    "as_of_date": "2026-12-05",
                },
            },
        )
        self.assertEqual(res_anom_feb30.status_code, 200)
        self.assertEqual(res_anom_feb30.json()["status"], "needs_clarification")
        self.assertEqual(res_anom_feb30.json()["data_version"]["as_of_date"], "2026-12-05")

        res_anom_rev = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-bad-date-anom-2",
                "question": "How many anomalous orders from 2026-12-10 to 2026-11-01?",
                "locale": "en",
                "consent_ai_granted": True,
                "page_context": {
                    "screen_id": "SC-2",
                    "merchant_id": "MCH-018",
                    "as_of_date": "2026-12-06",
                },
            },
        )
        self.assertEqual(res_anom_rev.status_code, 200)
        self.assertEqual(res_anom_rev.json()["status"], "needs_clarification")
        self.assertEqual(res_anom_rev.json()["data_version"]["as_of_date"], "2026-12-06")

    def test_sqlite_sandbox_proof1_contractual_net_and_proof2_effective_date_and_combined_bps(self) -> None:
        from app.domain.models import SnapshotData

        sandbox = SqliteMemorySandboxAdapter()

        # Proof 1: Asymmetric capture fees + contractual_net_vnd must NOT use avg fee approximation
        snap_asym = SnapshotData(
            snapshot_id="snap-test-asym-dup",
            merchant_id="MCH-011",
            order_id="ORD-99010",
            as_of_date="2026-12-02",
            rule_version="b1-1",
            tables={
                "orders": (
                    {
                        "order_id": "ORD-99010",
                        "order_time": "2026-10-10T10:00:00+07:00",
                        "customer_payable_vnd": 300000,
                        "contractual_net_vnd": 297000,
                        "open_exposure_vnd": -291000,
                    },
                ),
                "payments": (
                    {
                        "payment_id": "PAY-1",
                        "order_id": "ORD-99010",
                        "status": "success",
                        "amount_vnd": 300000,
                        "fee_vnd": 3000,
                        "net_vnd": 297000,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                    {
                        "payment_id": "PAY-2",
                        "order_id": "ORD-99010",
                        "status": "success",
                        "amount_vnd": 300000,
                        "fee_vnd": 9000,
                        "net_vnd": 291000,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                ),
                "refunds": (),
                "contracts": (),
                "settlement_lines": (),
            },
            evidence_ids=("PAY-1", "PAY-2"),
        )
        proofs_asym = sandbox.verify_shadow_ledger(snap_asym, "ORD-99010")
        dup_asym = next(p for p in proofs_asym if p.metric_name == "duplicate_capture_check")
        # expected_net=297000, actual_net=588000 => 297000 - 588000 = -291000 (not -294000)
        self.assertEqual(dup_asym.recomputed_value_vnd, -291000)
        self.assertEqual(dup_asym.delta_vnd, 0)

        # Proof 1: Settlement refund line must not be double-subtracted with refunds table
        snap_partial_stl = SnapshotData(
            snapshot_id="snap-test-partial-stl",
            merchant_id="MCH-011",
            order_id="ORD-99011",
            as_of_date="2026-12-02",
            rule_version="b1-1",
            tables={
                "orders": (
                    {
                        "order_id": "ORD-99011",
                        "order_time": "2026-10-10T10:00:00+07:00",
                        "customer_payable_vnd": 300000,
                        "contractual_net_vnd": 297000,
                        "open_exposure_vnd": -197000,
                    },
                ),
                "payments": (
                    {
                        "payment_id": "PAY-1",
                        "order_id": "ORD-99011",
                        "status": "success",
                        "amount_vnd": 300000,
                        "fee_vnd": 3000,
                        "net_vnd": 297000,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                    {
                        "payment_id": "PAY-2",
                        "order_id": "ORD-99011",
                        "status": "success",
                        "amount_vnd": 300000,
                        "fee_vnd": 3000,
                        "net_vnd": 297000,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                ),
                "refunds": (
                    {
                        "refund_id": "REF-P1",
                        "order_id": "ORD-99011",
                        "status": "succeeded",
                        "amount_vnd": 100000,
                    },
                ),
                "settlement_lines": (
                    {"line_id": "STL-1", "line_type": "sale", "amount_vnd": 297000},
                    {"line_id": "STL-2", "line_type": "sale", "amount_vnd": 297000},
                    {"line_id": "STL-3", "line_type": "refund", "amount_vnd": -100000},
                ),
                "contracts": (),
            },
            evidence_ids=("PAY-1", "PAY-2", "REF-P1", "STL-1", "STL-2", "STL-3"),
        )
        proofs_partial = sandbox.verify_shadow_ledger(snap_partial_stl, "ORD-99011")
        dup_partial = next(p for p in proofs_partial if p.metric_name == "duplicate_capture_check")
        # settlement_net=494000 already includes -100000 refund => 297000 - 494000 = -197000
        self.assertEqual(dup_partial.recomputed_value_vnd, -197000)
        self.assertEqual(dup_partial.delta_vnd, 0)

        # Proof 2: Effective date filter around MoMo 2026-10-15 rate change + combined bps + fixed fee
        momo_contracts = (
            {
                "contract_id": "CTR-OLD",
                "provider_code": "MOMO",
                "method_code": "EWALLET",
                "rail_code": "MOMO",
                "effective_from": "2026-01-01",
                "effective_to": "2026-10-14",
                "percent_bps": "110",
                "payment_fee_bps": "0",
                "fixed_fee_vnd": "0",
            },
            {
                "contract_id": "CTR-NEW",
                "provider_code": "MOMO",
                "method_code": "EWALLET",
                "rail_code": "MOMO",
                "effective_from": "2026-10-15",
                "effective_to": "",
                "percent_bps": "150",
                "payment_fee_bps": "20",
                "fixed_fee_vnd": "500",
            },
        )

        # On 2026-10-14 (last day of 110 bps): 258,000 * 110 bps = 2,838; observed 30,838 => delta 28,000
        snap_before = SnapshotData(
            snapshot_id="snap-momo-before",
            merchant_id="MCH-016",
            order_id="ORD-99012",
            as_of_date="2026-12-02",
            rule_version="b1-1",
            tables={
                "orders": (
                    {
                        "order_id": "ORD-99012",
                        "order_time": "2026-10-14T23:50:00+07:00",
                        "customer_payable_vnd": 258000,
                        "open_exposure_vnd": 28000,
                    },
                ),
                "payments": (
                    {
                        "payment_id": "PAY-OLD",
                        "order_id": "ORD-99012",
                        "status": "success",
                        "amount_vnd": 258000,
                        "fee_vnd": 30838,
                        "net_vnd": 227162,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                ),
                "contracts": momo_contracts,
                "refunds": (),
                "settlement_lines": (),
            },
            evidence_ids=("PAY-OLD", "CTR-OLD"),
        )
        fee_before = next(
            p
            for p in sandbox.verify_shadow_ledger(snap_before, "ORD-99012")
            if p.metric_name == "contract_fee_vs_observed_fee"
        )
        self.assertEqual(fee_before.recomputed_value_vnd, 2838)
        self.assertEqual(fee_before.delta_vnd, 28000)
        self.assertIn("CTR-OLD", fee_before.evidence_ids)
        self.assertNotIn("CTR-NEW", fee_before.evidence_ids)

        # On 2026-10-15 (new contract with percent_bps=150 + payment_fee_bps=20 + fixed=500):
        # bps_fee(200000, 150) + bps_fee(200000, 20) + 500 = 3000 + 400 + 500 = 3900
        snap_after = SnapshotData(
            snapshot_id="snap-momo-after",
            merchant_id="MCH-016",
            order_id="ORD-99013",
            as_of_date="2026-12-02",
            rule_version="b1-1",
            tables={
                "orders": (
                    {
                        "order_id": "ORD-99013",
                        "order_time": "2026-10-15T00:10:00+07:00",
                        "customer_payable_vnd": 200000,
                        "open_exposure_vnd": 1100,
                    },
                ),
                "payments": (
                    {
                        "payment_id": "PAY-NEW",
                        "order_id": "ORD-99013",
                        "status": "success",
                        "amount_vnd": 200000,
                        "fee_vnd": 5000,
                        "net_vnd": 195000,
                        "provider_code": "MOMO",
                        "method_code": "EWALLET",
                    },
                ),
                "contracts": momo_contracts,
                "refunds": (),
                "settlement_lines": (),
            },
            evidence_ids=("PAY-NEW", "CTR-NEW"),
        )
        fee_after = next(
            p
            for p in sandbox.verify_shadow_ledger(snap_after, "ORD-99013")
            if p.metric_name == "contract_fee_vs_observed_fee"
        )
        self.assertEqual(fee_after.recomputed_value_vnd, 3900)
        self.assertEqual(fee_after.delta_vnd, 1100)
        self.assertIn("CTR-NEW", fee_after.evidence_ids)
        self.assertNotIn("CTR-OLD", fee_after.evidence_ids)

        # Verify real dataset MoMo pre-15/10 order (ORD-00061) and ONEPAY CARD order (ORD-00223)
        adapter = LocalDatasetToolAdapter()
        snap_61 = adapter.create_snapshot("MCH-016", order_id="ORD-00061")
        if snap_61 is not None:
            fee_61 = next(
                p
                for p in sandbox.verify_shadow_ledger(snap_61, "ORD-00061")
                if p.metric_name == "contract_fee_vs_observed_fee"
            )
            self.assertEqual(fee_61.recomputed_value_vnd, 2838)
            self.assertEqual(fee_61.delta_vnd, 28000)
            self.assertIn("CTR-0178", fee_61.evidence_ids)
            self.assertNotIn("CTR-0179", fee_61.evidence_ids)

        snap_223 = adapter.create_snapshot("MCH-028", order_id="ORD-00223")
        if snap_223 is not None:
            fee_223 = next(
                p
                for p in sandbox.verify_shadow_ledger(snap_223, "ORD-00223")
                if p.metric_name == "contract_fee_vs_observed_fee"
            )
            self.assertEqual(fee_223.recomputed_value_vnd, 5034)
            self.assertEqual(fee_223.delta_vnd, 20000)


if __name__ == "__main__":
    unittest.main()
