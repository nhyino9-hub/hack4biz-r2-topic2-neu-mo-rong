from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.application.errors import AiUnavailableError
from app.config import Config, load_timezone
from app.container import build_container
from app.domain.cashflow import validate_summary_bullets
from app.infrastructure.ai_adapters import (
    HttpAiAdvisorAdapter,
    MockAiAdvisor,
)
from app.main import create_app
from app.persistence.migrations import ensure_write_schema

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1] / "app" / "persistence" / "schema.sql"
)
TZ = load_timezone("Asia/Ho_Chi_Minh")
AS_OF = "2026-12-02"
CLOCK = "2026-12-18T10:00:00+07:00"

MCH018_HEADERS = {
    "X-Demo-Actor-Id": "acc_staff_01",
    "X-Demo-Role": "SUBMITTER",
}

RESULT_COLUMNS = (
    "order_id, merchant_id, channel_code, provider_code, method_code, "
    "rail_code, order_time, gmv_vnd, seller_basis_vnd, customer_payable_vnd, "
    "shipping_merchant_vnd, contractual_net_vnd, estimated_net_vnd, "
    "rail_assumption, expected_payout_date, actual_net_vnd, open_exposure_vnd, "
    "root_cause_code, is_exception, priority, owner_team, approval_level, "
    "approval_status, changes_books, evidence_json, contributing_signals_json, "
    "rule_version, contract_version, as_of_date, computed_at"
)

HEALTH_CORE_KEYS = {
    "as_of",
    "total_orders",
    "cs1",
    "cs2",
    "cs3a",
    "cs3b",
    "cs4",
    "cs5",
    "rating",
    "thresholds",
    "parameter_source",
    "not_credit_score",
    "disclaimer",
}
AI_SUMMARY_KEYS = {
    "status",
    "bullets",
    "source",
    "model",
    "generated_at",
    "advisory_only",
    "disclaimer",
    "notice",
}
VPBANK_KEYS = {
    "summary_id",
    "merchant_id",
    "period",
    "generated_at",
    "health",
    "ai_summary",
    "delivery",
    "contains_pii",
    "disclaimer",
}
ALL_ENDPOINTS = (
    ("get", "/cashflow/timeline?milestone=T2", None),
    ("get", "/cashflow-health", None),
    ("post", "/cashflow-health/ai-summary", {}),
    ("get", "/vpbank-summary/preview", None),
    ("post", "/vpbank-summary", {}),
)


class CashflowApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db_path = Path(self._tmp.name) / "cashflow.sqlite"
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
                    ("MCH-018", "Cửa hàng 018", "company", '["WEB","POS","COD"]'),
                    ("MCH-011", "Cửa hàng 011", "household", '["WEB"]'),
                ],
            )
            connection.commit()
            ensure_write_schema(connection)
            self._seed_result(
                connection,
                order_id="ORD-MATCH-1",
                channel_code="WEB",
                customer_payable_vnd=1_000_000,
                contractual_net_vnd=1_000_000,
                actual_net_vnd=980_000,
                expected_payout_date="2026-12-01",
                root_cause_code="NONE",
                is_exception=0,
            )
            self._seed_result(
                connection,
                order_id="ORD-MATCH-2",
                channel_code="POS",
                customer_payable_vnd=500_000,
                contractual_net_vnd=500_000,
                actual_net_vnd=500_000,
                expected_payout_date="2026-11-30",
                root_cause_code="NONE",
                is_exception=0,
            )
            self._seed_result(
                connection,
                order_id="ORD-EXC",
                channel_code="COD",
                customer_payable_vnd=300_000,
                contractual_net_vnd=250_000,
                actual_net_vnd=0,
                expected_payout_date="2026-12-01",
                open_exposure_vnd=100_000,
                root_cause_code="SETTLEMENT_LATE",
                is_exception=1,
            )
            self._seed_result(
                connection,
                order_id="ORD-OVER",
                channel_code="WEB",
                customer_payable_vnd=400_000,
                contractual_net_vnd=400_000,
                actual_net_vnd=400_000,
                expected_payout_date="2026-12-02",
                open_exposure_vnd=-50_000,
                root_cause_code="DUPLICATE_CAPTURE",
                is_exception=1,
            )
            self._seed_result(
                connection,
                order_id="ORD-02186",
                channel_code="ONEPAY",
                customer_payable_vnd=120_990,
                contractual_net_vnd=None,
                estimated_net_vnd=120_990,
                actual_net_vnd=0,
                expected_payout_date="2026-12-02",
                open_exposure_vnd=120_990,
                root_cause_code="IN_TRANSIT",
                is_exception=0,
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _seed_result(
        connection: sqlite3.Connection,
        *,
        order_id: str,
        channel_code: str,
        customer_payable_vnd: int,
        contractual_net_vnd: int | None,
        actual_net_vnd: int,
        expected_payout_date: str,
        root_cause_code: str,
        is_exception: int,
        estimated_net_vnd: int | None = None,
        open_exposure_vnd: int = 0,
        merchant_id: str = "MCH-018",
    ) -> None:
        ordinary = root_cause_code not in ("NONE", "IN_TRANSIT")
        connection.execute(
            f"INSERT INTO reconciliation_results ({RESULT_COLUMNS}) "
            f"VALUES ({', '.join('?' for _ in range(30))})",
            (
                order_id,
                merchant_id,
                channel_code,
                "ONEPAY",
                "CARD",
                "CARD_DOM",
                "2026-11-20T14:32:00+07:00",
                customer_payable_vnd,
                customer_payable_vnd,
                customer_payable_vnd,
                0,
                contractual_net_vnd,
                estimated_net_vnd,
                0,
                expected_payout_date,
                actual_net_vnd,
                open_exposure_vnd,
                root_cause_code,
                is_exception,
                "P2" if ordinary else "NONE",
                "Cash Accounting",
                1 if ordinary else 0,
                "PROPOSED" if ordinary else "NONE",
                0,
                "[]",
                "[]",
                "b1-1",
                "0.1",
                AS_OF,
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

    def _set_consent(
        self, merchant_id: str, purpose: str, granted: bool
    ) -> None:
        self._execute(
            "INSERT INTO merchant_consents "
            "(merchant_id, purpose, granted, updated_by, updated_at) "
            "VALUES (?, ?, ?, 'owner_01', ?) "
            "ON CONFLICT(merchant_id, purpose) DO UPDATE SET "
            "granted = excluded.granted, "
            "updated_by = excluded.updated_by, "
            "updated_at = excluded.updated_at",
            (merchant_id, purpose, int(granted), CLOCK),
        )

    def test_timeline_t2_in_transit_t3_overdue_and_validation(self) -> None:
        response = self.client.get(
            "/api/merchants/MCH-018/cashflow/timeline",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(response.status_code, 200)
        t2 = response.json()
        self.assertEqual(t2["merchant_id"], "MCH-018")
        self.assertEqual(t2["milestone"], "T2")
        self.assertEqual(t2["as_of"], "2026-12-02")
        self.assertEqual(t2["base_as_of"], "2026-12-02")
        self.assertEqual(t2["mode"], "standard")
        self.assertFalse(t2["simulation"])
        self.assertEqual(t2["label"], "T2 — Ảnh chụp chuẩn")
        self.assertEqual(
            t2["counts"], {"cohort_total": 1, "in_transit": 1, "overdue": 0}
        )
        self.assertEqual(
            t2["base_snapshot"],
            {
                "total_orders": 5,
                "matched": 2,
                "exception_other": 2,
                "in_transit": 1,
            },
        )
        self.assertEqual(t2["in_transit_vnd"], 120_990)
        self.assertEqual(t2["overdue_vnd"], 0)
        self.assertEqual(t2["changed_orders"], [])
        self.assertEqual(
            t2["supplementary_statement"]["status"], "not_applicable"
        )
        self.assertFalse(t2["supplementary_statement"]["simulated"])

        t1_res = self.client.get(
            "/api/merchants/MCH-018/cashflow/timeline?milestone=T1",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(t1_res.status_code, 200)
        t1 = t1_res.json()
        self.assertEqual(t1["as_of"], "2026-11-30")
        self.assertEqual(t1["mode"], "simulation")
        self.assertTrue(t1["simulation"])
        self.assertEqual(t1["counts"]["in_transit"], 1)
        self.assertEqual(t1["counts"]["overdue"], 0)

        t3_res = self.client.get(
            "/api/merchants/MCH-018/cashflow/timeline?milestone=T3",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(t3_res.status_code, 200)
        t3 = t3_res.json()
        self.assertEqual(t3["as_of"], "2026-12-04")
        self.assertEqual(t3["mode"], "simulation")
        self.assertTrue(t3["simulation"])
        self.assertEqual(t3["label"], "T3 — Mô phỏng sau kỳ chuẩn")
        self.assertEqual(
            t3["counts"], {"cohort_total": 1, "in_transit": 0, "overdue": 1}
        )
        self.assertEqual(t3["in_transit_vnd"], 0)
        self.assertEqual(t3["overdue_vnd"], 120_990)
        self.assertEqual(
            t3["changed_orders"],
            [
                {
                    "order_id": "ORD-02186",
                    "channel_code": "ONEPAY",
                    "from_status": "IN_TRANSIT",
                    "to_status": "OVERDUE",
                    "expected_payout_date": "2026-12-02",
                    "grace_end_date": "2026-12-03",
                    "open_exposure_vnd": 120_990,
                }
            ],
        )
        self.assertEqual(
            t3["supplementary_statement"]["status"],
            "simulated_no_new_evidence",
        )
        self.assertTrue(t3["supplementary_statement"]["simulated"])
        self.assertIn("mô phỏng", t3["supplementary_statement"]["note"])
        self.assertEqual(t3["base_snapshot"], t2["base_snapshot"])

        invalid = self.client.get(
            "/api/merchants/MCH-018/cashflow/timeline?milestone=T4",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(invalid.status_code, 422)
        self.assertEqual(invalid.json()["detail"]["code"], "VALIDATION_ERROR")

    def test_health_cs_values_rating_and_ai_summary_status(self) -> None:
        response = self.client.get(
            "/api/merchants/MCH-018/cashflow-health",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertTrue(HEALTH_CORE_KEYS.issubset(body))
        self.assertEqual(body["merchant_id"], "MCH-018")
        self.assertEqual(body["as_of"], AS_OF)
        self.assertEqual(body["total_orders"], 5)
        self.assertEqual(
            body["cs1"],
            {"verified_received_vnd": 1_480_000, "matched_orders": 2},
        )
        self.assertEqual(body["cs2"]["numerator_vnd"], 1_880_000)
        self.assertEqual(body["cs2"]["denominator_vnd"], 2_150_000)
        self.assertAlmostEqual(
            body["cs2"]["ratio"], 1_880_000 / 2_150_000, places=9
        )
        self.assertEqual(
            body["cs3a"],
            {"count": 1, "amount_vnd": 50_000, "ratio": 0.2},
        )
        self.assertEqual(
            body["cs3b"],
            {"count": 1, "exposure_vnd": 100_000, "ratio": 0.2},
        )
        cs4 = body["cs4"]
        self.assertEqual(
            [channel["channel_code"] for channel in cs4["channels"]],
            ["COD", "ONEPAY", "POS", "WEB"],
        )
        total_gross = 2_320_990
        self.assertAlmostEqual(
            cs4["top_channel_share"], 1_400_000 / total_gross, places=9
        )
        self.assertEqual(cs4["top_channel_code"], "WEB")
        self.assertAlmostEqual(cs4["cod_share"], 300_000 / total_gross, places=9)
        self.assertEqual(
            body["cs5"],
            {
                "in_transit": 1,
                "expected_net_vnd": 120_990,
                "payable_vnd": 120_990,
            },
        )
        self.assertEqual(body["rating"]["level"], "action")
        self.assertEqual(body["rating"]["label_vi"], "Cần xử lý")
        reasons = [item["code"] for item in body["rating"]["reasons"]]
        self.assertEqual(
            reasons,
            ["CS3A_OVERPAID", "CS2_BELOW_WATCH", "CS3B_ABOVE_WATCH"],
        )
        self.assertEqual(
            body["thresholds"],
            {
                "cs2_stable_min": 0.98,
                "cs2_watch_min": 0.95,
                "cs3a_stable_max": 0.0,
                "cs3b_stable_max": 0.02,
                "cs3b_watch_max": 0.05,
            },
        )
        self.assertEqual(
            body["parameter_source"], "team_proposed_pending_vpbank_confirmation"
        )
        self.assertTrue(body["not_credit_score"])
        self.assertTrue(body["disclaimer"])
        self.assertEqual(body["ai_summary"]["status"], "consent_required")

        self._set_consent("MCH-018", "ai_explanation", True)
        with_ai = self.client.get(
            "/api/merchants/MCH-018/cashflow-health",
            headers=MCH018_HEADERS,
        ).json()
        self.assertEqual(with_ai["ai_summary"]["status"], "not_requested")
        self.assertIsNone(with_ai["ai_summary"]["bullets"])

    def test_ai_summary_consent_off_and_on(self) -> None:
        blocked = self.client.post(
            "/api/merchants/MCH-018/cashflow-health/ai-summary",
            headers=MCH018_HEADERS,
            json={},
        )
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(blocked.json()["detail"]["code"], "CONSENT_REQUIRED")
        audits = self._rows(
            "SELECT action, actor, role, order_id, merchant_id, reason "
            "FROM audit_logs ORDER BY rowid"
        )
        self.assertEqual(
            audits,
            [
                (
                    "AI_REQUEST_BLOCKED",
                    "acc_staff_01",
                    "SUBMITTER",
                    None,
                    "MCH-018",
                    "CONSENT_REQUIRED",
                )
            ],
        )

        self._set_consent("MCH-018", "ai_explanation", True)
        response = self.client.post(
            "/api/merchants/MCH-018/cashflow-health/ai-summary",
            headers=MCH018_HEADERS,
            json={},
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(set(body), AI_SUMMARY_KEYS)
        self.assertEqual(body["status"], "generated")
        self.assertEqual(len(body["bullets"]), 3)
        self.assertTrue(all(isinstance(item, str) for item in body["bullets"]))
        self.assertEqual(body["source"], "mock")
        self.assertEqual(body["model"], "mock-template-v1")
        self.assertTrue(body["advisory_only"])
        self.assertTrue(body["disclaimer"])
        self.assertTrue(body["generated_at"])
        self.assertIsNone(body["notice"])
        self.assertNotIn("ORD-", json.dumps(body, ensure_ascii=False))

        audits = self._rows(
            "SELECT action, actor, role, order_id, merchant_id, reason "
            "FROM audit_logs ORDER BY rowid"
        )
        self.assertEqual(len(audits), 2)
        self.assertEqual(
            audits[1],
            (
                "AI_CASHFLOW_SUMMARY_REQUESTED",
                "acc_staff_01",
                "SUBMITTER",
                None,
                "MCH-018",
                None,
            ),
        )

    def test_vpbank_preview_create_consent_audit_and_no_order_ids(self) -> None:
        blocked = self.client.get(
            "/api/merchants/MCH-018/vpbank-summary/preview",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(blocked.json()["detail"]["code"], "CONSENT_REQUIRED")
        audits = self._rows(
            "SELECT action, actor, role, order_id, merchant_id, reason "
            "FROM audit_logs ORDER BY rowid"
        )
        self.assertEqual(
            audits,
            [
                (
                    "VPBANK_SUMMARY_BLOCKED",
                    "acc_staff_01",
                    "SUBMITTER",
                    None,
                    "MCH-018",
                    "CONSENT_REQUIRED",
                )
            ],
        )

        self._set_consent("MCH-018", "vpbank_sharing", True)
        preview = self.client.get(
            "/api/merchants/MCH-018/vpbank-summary/preview",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(preview.status_code, 200)
        body = preview.json()
        self.assertEqual(set(body), VPBANK_KEYS)
        self.assertIsNone(body["summary_id"])
        self.assertEqual(body["merchant_id"], "MCH-018")
        self.assertEqual(
            body["period"],
            {"as_of": AS_OF, "label": "T2 — Ảnh chụp chuẩn"},
        )
        self.assertTrue(body["generated_at"])
        self.assertEqual(set(body["health"]), HEALTH_CORE_KEYS)
        self.assertEqual(body["health"]["as_of"], AS_OF)
        self.assertEqual(body["health"]["cs1"]["verified_received_vnd"], 1_480_000)
        self.assertEqual(body["health"]["cs5"]["in_transit"], 1)
        self.assertEqual(body["health"]["rating"]["level"], "action")
        self.assertEqual(body["ai_summary"]["status"], "consent_required")
        self.assertIsNone(body["ai_summary"]["bullets"])
        self.assertEqual(
            body["delivery"],
            {"mode": "simulated", "sent": False, "recipient": "VPBank"},
        )
        self.assertFalse(body["contains_pii"])
        self.assertTrue(body["disclaimer"])

        def all_keys(node: object) -> set[str]:
            keys: set[str] = set()
            if isinstance(node, dict):
                for key, value in node.items():
                    keys.add(str(key))
                    keys.update(all_keys(value))
            elif isinstance(node, list):
                for item in node:
                    keys.update(all_keys(item))
            return keys

        keys = all_keys(body)
        self.assertNotIn("order_id", keys)
        self.assertNotIn("customer_name", keys)
        self.assertNotIn("customer_phone", keys)
        self.assertNotIn("account_number", keys)
        serialized = json.dumps(body, ensure_ascii=False)
        for order_id in ("ORD-02186", "ORD-MATCH-1", "ORD-EXC", "ORD-OVER"):
            self.assertNotIn(order_id, serialized)

        created = self.client.post(
            "/api/merchants/MCH-018/vpbank-summary",
            headers=MCH018_HEADERS,
            json={},
        )
        self.assertEqual(created.status_code, 200)
        created_body = created.json()
        self.assertIsInstance(created_body["summary_id"], str)
        self.assertTrue(created_body["summary_id"].startswith("VPB-"))
        self.assertEqual(created_body["delivery"]["mode"], "simulated")
        self.assertFalse(created_body["delivery"]["sent"])
        self.assertFalse(created_body["contains_pii"])

        audits = self._rows(
            "SELECT action, actor, role, order_id, merchant_id, reason "
            "FROM audit_logs ORDER BY rowid"
        )
        self.assertEqual(
            [row[0] for row in audits],
            [
                "VPBANK_SUMMARY_BLOCKED",
                "VPBANK_SUMMARY_PREVIEWED",
                "VPBANK_SUMMARY_CREATED_SIMULATED",
            ],
        )
        self.assertTrue(all(row[3] is None for row in audits))

        self._set_consent("MCH-018", "ai_explanation", True)
        with_ai = self.client.get(
            "/api/merchants/MCH-018/vpbank-summary/preview",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(with_ai.status_code, 200)
        ai_summary = with_ai.json()["ai_summary"]
        self.assertEqual(ai_summary["status"], "generated")
        self.assertEqual(len(ai_summary["bullets"]), 3)
        self.assertEqual(ai_summary["source"], "mock")
        self.assertEqual(ai_summary["model"], "mock-template-v1")

        self._set_consent("MCH-018", "vpbank_sharing", False)
        revoked = self.client.get(
            "/api/merchants/MCH-018/vpbank-summary/preview",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(revoked.status_code, 403)
        self.assertEqual(revoked.json()["detail"]["code"], "CONSENT_REQUIRED")
        blocked_count = self._rows(
            "SELECT count(*) FROM audit_logs "
            "WHERE action = 'VPBANK_SUMMARY_BLOCKED'"
        )[0][0]
        self.assertEqual(blocked_count, 2)

    def test_cross_shop_404_and_missing_actor_401_all_endpoints(self) -> None:
        for method, suffix, body in ALL_ENDPOINTS:
            with self.subTest(suffix=suffix, case="cross_shop"):
                kwargs = {"headers": MCH018_HEADERS}
                if body is not None:
                    kwargs["json"] = body
                response = getattr(self.client, method)(
                    f"/api/merchants/MCH-011{suffix}", **kwargs
                )
                self.assertEqual(response.status_code, 404)
                self.assertEqual(
                    response.json()["detail"]["code"], "NOT_FOUND"
                )

            with self.subTest(suffix=suffix, case="missing_actor"):
                kwargs = {}
                if body is not None:
                    kwargs["json"] = body
                response = getattr(self.client, method)(
                    f"/api/merchants/MCH-018{suffix}", **kwargs
                )
                self.assertEqual(response.status_code, 401)
                self.assertEqual(
                    response.json()["detail"]["code"], "ACTOR_REQUIRED"
                )


class CashflowAiAdapterTests(unittest.TestCase):
    PAYLOAD = {
        "as_of": "2026-12-02",
        "total_orders": 5,
        "cs1": {"verified_received_vnd": 1_480_000, "matched_orders": 2},
        "cs2": {
            "numerator_vnd": 1_880_000,
            "denominator_vnd": 2_150_000,
            "ratio": 1_880_000 / 2_150_000,
        },
        "cs3a": {"count": 1, "amount_vnd": 50_000, "ratio": 0.2},
        "cs3b": {"count": 1, "exposure_vnd": 100_000, "ratio": 0.2},
        "cs4": {
            "channels": [
                {"channel_code": "WEB", "gross_vnd": 1_400_000, "share": 0.6}
            ],
            "top_channel_code": "WEB",
            "top_channel_share": 1_400_000 / 2_320_990,
            "cod_share": 300_000 / 2_320_990,
        },
        "cs5": {
            "in_transit": 1,
            "expected_net_vnd": 120_990,
            "payable_vnd": 120_990,
        },
        "rating": {
            "level": "action",
            "label_vi": "Cần xử lý",
            "reasons": [{"code": "CS2_BELOW_WATCH", "text": "CS2 dưới 95%."}],
        },
        "thresholds": {
            "cs2_stable_min": 0.98,
            "cs2_watch_min": 0.95,
            "cs3a_stable_max": 0.0,
            "cs3b_stable_max": 0.02,
            "cs3b_watch_max": 0.05,
        },
    }

    def test_mock_cashflow_summary_deterministic_and_guard_safe(self) -> None:
        advisor = MockAiAdvisor()
        summary = advisor.summarize_cashflow(self.PAYLOAD)
        self.assertEqual(summary, advisor.summarize_cashflow(self.PAYLOAD))
        self.assertEqual(len(summary["bullets"]), 3)
        self.assertTrue(validate_summary_bullets(summary["bullets"], self.PAYLOAD).ok)
        self.assertTrue(summary["advisory_only"])
        self.assertEqual(summary["source"], "mock")
        self.assertEqual(summary["model"], "mock-template-v1")
        self.assertTrue(summary["disclaimer"])

    def test_http_cashflow_summary_validates_and_maps(self) -> None:
        class FakeResponse:
            def __init__(self, body: dict) -> None:
                self._body = json.dumps(body, ensure_ascii=False).encode("utf-8")
                self.status = 200

            def read(self) -> bytes:
                return self._body

            def close(self) -> None:
                return None

        calls: list[tuple[str, bytes, float | None]] = []
        good = {
            "bullets": ["Một.", "Hai.", "Ba."],
            "advisory_only": True,
            "disclaimer": "Tư vấn.",
            "model": "http-model",
        }

        def fake_open(request, timeout=None):
            calls.append((request.full_url, request.data, timeout))
            return FakeResponse(good)

        adapter = HttpAiAdvisorAdapter("https://ai.example", 60)
        with patch("urllib.request.urlopen", fake_open):
            result = adapter.summarize_cashflow(self.PAYLOAD)
        self.assertEqual(calls[0][0], "https://ai.example/v1/cashflow-summary")
        self.assertGreaterEqual(calls[0][2], 60)
        self.assertEqual(json.loads(calls[0][1].decode("utf-8")), self.PAYLOAD)
        self.assertEqual(result["source"], "http")
        self.assertEqual(result["model"], "http-model")
        self.assertEqual(result["bullets"], ["Một.", "Hai.", "Ba."])
        self.assertTrue(result["advisory_only"])

        for bad in (
            {**good, "bullets": "not-list"},
            {**good, "advisory_only": False},
            {key: value for key, value in good.items() if key != "disclaimer"},
        ):
            with self.subTest(bad=bad):
                with patch(
                    "urllib.request.urlopen",
                    lambda request, timeout=None, body=bad: FakeResponse(body),
                ):
                    with self.assertRaises(AiUnavailableError):
                        adapter.summarize_cashflow(self.PAYLOAD)


if __name__ == "__main__":
    unittest.main()
