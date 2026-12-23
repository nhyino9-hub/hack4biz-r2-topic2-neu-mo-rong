"""Comprehensive unit and API tests for Package 3 Backend operations, Maker-Checker, Manual Close, Daily Summary, MCP Sync & Alerts."""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

import httpx
from fastapi.testclient import TestClient

from app.application.ports import PersistMeta
from app.config import Config, load_timezone
from app.container import build_container
from app.domain.kpi import KpiBundle
from app.domain.models import Dataset, Merchant
from app.domain.quarantine import QuarantineReport
from app.domain.reconciliation import ReconciliationEngine
from app.infrastructure.notifier import HttpNotificationAdapter
from app.main import create_app
from app.persistence.store import ReconciliationStore


def _seed_test_db(db_path: Path) -> None:
    store = ReconciliationStore(db_path)
    store.initialize()
    conn = sqlite3.connect(db_path)
    try:
        with conn:
            conn.executemany(
                "INSERT INTO merchants (merchant_id, trade_name, business_type, channels_json) VALUES (?, ?, ?, ?)",
                [
                    ("MCH-HH", "Tiệm Tạp Hóa Minh", "household", json.dumps(["SHOPEE", "WEB"])),
                    ("MCH-SME", "Công ty TNHH Sao Việt", "company", json.dumps(["WEB", "SHOPEE"])),
                    ("MCH-EMPTY", "Cửa hàng Mới", "household", json.dumps(["WEB"])),
                ],
            )
            conn.executemany(
                "INSERT INTO merchant_channel_kpis VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    ("MCH-HH", "SHOPEE", 5, 1, 1, 0.2, 5000000, 100000, 0.02, 2.0, 3, 2100000, 2600000, -500000, "2026-12-02"),
                    ("MCH-SME", "WEB", 3, 1, 0, 0.333333, 4000000, 80000, 0.02, 2.0, 2, 1800000, 1800000, 0, "2026-12-02"),
                ],
            )
            orders = [
                # Household orders:
                # 1) High-value >1M SETTLEMENT_LATE (eligible for SOLE_OWNER_2STEP & manual close with step2)
                ("ORD-HH-BIG", "MCH-HH", "SHOPEE", "SHOPEE", "WALLET", "DEFAULT", "CTR-1", "2026-11-20T10:00:00+07:00", 1500000, 1500000, 1500000, 15000, 0, 0, 0, 1485000, None, 0, "2026-11-24", 0, 1485000, "SETTLEMENT_LATE", 1, "P2", "finance_ops", 2, "PROPOSED", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                # 2) Small FEE_OVERCHARGE (eligible for manual close without step2)
                ("ORD-HH-FEE", "MCH-HH", "SHOPEE", "SHOPEE", "WALLET", "DEFAULT", "CTR-1", "2026-11-21T10:00:00+07:00", 300000, 300000, 300000, 5000, 0, 0, 0, 295000, None, 0, "2026-11-25", 200000, 95000, "FEE_OVERCHARGE", 1, "P2", "finance_ops", 1, "PROPOSED", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                # 3) P1 DUPLICATE_CAPTURE (overpaid < 0, forbidden to manual close)
                ("ORD-HH-DUP", "MCH-HH", "WEB", "VNPAY", "QR", "DEFAULT", "CTR-2", "2026-11-22T10:00:00+07:00", 500000, 500000, 500000, 5000, 0, 0, 0, 495000, None, 0, "2026-11-25", 995000, -500000, "DUPLICATE_CAPTURE", 1, "P1", "cs_refund", 2, "PROPOSED", 1, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                # 4) IN_TRANSIT (separate from losses, forbidden to manual close & approve)
                ("ORD-HH-TRN", "MCH-HH", "SHOPEE", "SHOPEE", "WALLET", "DEFAULT", "CTR-1", "2026-12-01T10:00:00+07:00", 700000, 700000, 700000, 7000, 0, 0, 0, 693000, None, 0, "2026-12-05", 0, 0, "IN_TRANSIT", 0, "NONE", "operations", 0, "NONE", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                # 5) Matched NONE
                ("ORD-HH-OK", "MCH-HH", "SHOPEE", "SHOPEE", "WALLET", "DEFAULT", "CTR-1", "2026-11-18T10:00:00+07:00", 400000, 400000, 400000, 4000, 0, 0, 0, 396000, None, 0, "2026-11-21", 396000, 0, "NONE", 0, "NONE", "operations", 0, "NONE", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                # 6) CANCEL_NOT_REFUNDED (forbidden to manual close)
                ("ORD-HH-CAN", "MCH-HH", "WEB", "MOMO", "EWALLET", "DEFAULT", "CTR-3", "2026-11-23T10:00:00+07:00", 250000, 250000, 250000, 0, 0, 0, 0, 250000, None, 0, "2026-11-26", 250000, -250000, "CANCEL_NOT_REFUNDED", 1, "P1", "cs_refund", 1, "PROPOSED", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                # SME orders:
                ("ORD-SME-L2", "MCH-SME", "WEB", "ONEPAY", "CARD", "CARD_DOM", "CTR-4", "2026-11-22T11:00:00+07:00", 2000000, 2000000, 2000000, 20000, 0, 0, 0, 1980000, None, 0, "2026-11-26", 180000, 1800000, "SETTLEMENT_LATE", 1, "P2", "finance_ops", 2, "PROPOSED", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                ("ORD-SME-OK", "MCH-SME", "WEB", "ONEPAY", "CARD", "CARD_DOM", "CTR-4", "2026-11-20T11:00:00+07:00", 500000, 500000, 500000, 5000, 0, 0, 0, 495000, None, 0, "2026-11-24", 495000, 0, "NONE", 0, "NONE", "operations", 0, "NONE", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
            ]
            conn.executemany(
                "INSERT INTO reconciliation_results VALUES ("
                + ", ".join("?" for _ in range(34))
                + ")",
                orders,
            )
            conn.executemany(
                "INSERT INTO action_proposals VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    ("ORD-HH-BIG:b1-1:2026-12-02", "ORD-HH-BIG", "MCH-HH", "SETTLEMENT_LATE", 1485000, "finance_ops", 2, 0, "PROPOSED", "[]", "2026-12-02T12:00:00+00:00", "b1-1", "2026-12-02"),
                    ("ORD-SME-L2:b1-1:2026-12-02", "ORD-SME-L2", "MCH-SME", "SETTLEMENT_LATE", 1800000, "finance_ops", 2, 0, "PROPOSED", "[]", "2026-12-02T12:00:00+00:00", "b1-1", "2026-12-02"),
                ],
            )
    finally:
        conn.close()


class Package3OpsAndAlertsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "ops_test.sqlite"
        _seed_test_db(self.db_path)
        self.cfg = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            auth_secret="test-secret-package-3",
        )
        self.container = build_container(self.cfg)
        self.client = TestClient(create_app(container=self.container))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _login(self, profile: str, merchant_ids: list[str], display_name: str | None = None) -> dict[str, str]:
        res = self.client.post(
            "/api/auth/demo",
            json={
                "profile": profile,
                "merchant_ids": merchant_ids,
                "display_name": display_name,
            },
        )
        self.assertEqual(res.status_code, 200)
        return {"X-Session-Token": res.json()["session_token"]}

    def test_sole_owner_2step_approval_idempotency_and_audit_events(self) -> None:
        owner_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")

        # Default policy for household must be SOLE_OWNER_2STEP
        pol = self.client.get("/api/merchants/MCH-HH/policy", headers=owner_hdr)
        self.assertEqual(pol.status_code, 200)
        self.assertEqual(pol.json()["approval_policy"], "SOLE_OWNER_2STEP")

        # Accountant cannot execute SOLE_OWNER_2STEP approval -> 403
        acct_hdr = self._login("accountant", ["MCH-HH"], "Kế toán Bình")
        acct_sole = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=acct_hdr,
            json={"step": 1, "expected_exposure_vnd": 1485000, "approver_1": "Kế toán Bình"},
        )
        self.assertEqual(acct_sole.status_code, 403)

        # Attempting step 2 before step 1 -> 409
        skip_step = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={"step": 2, "expected_exposure_vnd": 1485000, "approver_1": "Chủ Tiệm Minh"},
        )
        self.assertEqual(skip_step.status_code, 409)

        # Exposure drift -> 409
        drift = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={"step": 1, "expected_exposure_vnd": 999999, "approver_1": "Chủ Tiệm Minh"},
        )
        self.assertEqual(drift.status_code, 409)

        # Step 1 initiated
        step1 = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={
                "step": 1,
                "expected_exposure_vnd": 1485000,
                "approver_1": "Chủ Tiệm Minh",
                "idempotency_key": "idem-hh-step1",
            },
        )
        self.assertEqual(step1.status_code, 200)
        self.assertEqual(step1.json()["status"], "PENDING_APPROVAL")
        self.assertEqual(step1.json()["step"], 1)
        self.assertFalse(step1.json()["idempotent_replay"])

        # Replay with same idempotency_key returns existing record idempotently
        step1_replay = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={
                "step": 1,
                "expected_exposure_vnd": 1485000,
                "approver_1": "Chủ Tiệm Minh",
                "idempotency_key": "idem-hh-step1",
            },
        )
        self.assertEqual(step1_replay.status_code, 200)
        self.assertTrue(step1_replay.json()["idempotent_replay"])
        self.assertEqual(step1_replay.json()["approval_id"], step1.json()["approval_id"])

        # Step 2 confirmed by sole owner -> APPROVED
        step2 = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={
                "step": 2,
                "expected_exposure_vnd": 1485000,
                "approver_1": "Chủ Tiệm Minh",
                "idempotency_key": "idem-hh-step2",
            },
        )
        self.assertEqual(step2.status_code, 200)
        self.assertEqual(step2.json()["status"], "APPROVED")
        self.assertEqual(step2.json()["step"], 2)

        # Already APPROVED -> 409 on new request
        again = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={"step": 2, "expected_exposure_vnd": 1485000, "idempotency_key": "idem-hh-step3"},
        )
        self.assertEqual(again.status_code, 409)

        # Distinct audit events recorded
        audits = self.client.get("/api/merchants/MCH-HH/audit-logs", headers=owner_hdr).json()
        actions = [a["action"] for a in audits if a["order_id"] == "ORD-HH-BIG"]
        self.assertIn("STEP_1_INITIATED", actions)
        self.assertIn("STEP_2_CONFIRMED_SOLE_OWNER", actions)

    def test_sme_dual_control_duplicate_approver_and_policy_downgrade_guards(self) -> None:
        sme_owner_hdr = self._login("sme_owner", ["MCH-SME"], "Giám đốc An")
        acct_hdr = self._login("accountant", ["MCH-SME", "MCH-HH"], "Kế toán Bình")
        rm_hdr = self._login("rm_vpbank", ["MCH-SME"], "RM Cường")

        # Default policy for company is DUAL_CONTROL
        pol = self.client.get("/api/merchants/MCH-SME/policy", headers=sme_owner_hdr)
        self.assertEqual(pol.json()["approval_policy"], "DUAL_CONTROL")

        # Accountant & RM cannot change policy -> 403
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-HH/policy",
                headers=acct_hdr,
                json={"approval_policy": "SOLE_OWNER_2STEP"},
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-SME/policy",
                headers=rm_hdr,
                json={"approval_policy": "SOLE_OWNER_2STEP"},
            ).status_code,
            403,
        )

        # Company owner cannot downgrade company to SOLE_OWNER_2STEP -> 403
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-SME/policy",
                headers=sme_owner_hdr,
                json={"approval_policy": "SOLE_OWNER_2STEP"},
            ).status_code,
            403,
        )

        # Duplicate approver (with zero-width char + case difference) -> 409
        dup = self.client.post(
            "/api/orders/ORD-SME-L2/approvals",
            headers=sme_owner_hdr,
            json={
                "approver_1": "Nguyễn Văn An",
                "approver_2": "nguyễn\u200b văn an",
                "expected_exposure_vnd": 1800000,
            },
        )
        self.assertEqual(dup.status_code, 409)

        # Two distinct approvers -> APPROVED
        ok = self.client.post(
            "/api/orders/ORD-SME-L2/approvals",
            headers=sme_owner_hdr,
            json={
                "approver_1": "Kế toán Bình",
                "approver_2": "Giám đốc An",
                "expected_exposure_vnd": 1800000,
                "idempotency_key": "idem-sme-ok",
            },
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["status"], "APPROVED")
        self.assertEqual(ok.json()["approver_1"], "Kế toán Bình")
        self.assertEqual(ok.json()["approver_2"], "Giám đốc An")

        # RM cannot access order approvals -> 403
        self.assertEqual(
            self.client.get("/api/orders/ORD-SME-L2/approvals", headers=rm_hdr).status_code,
            403,
        )

    def test_manual_close_guards_pii_masking_and_preserves_match_rate(self) -> None:
        owner_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")
        acct_hdr = self._login("accountant", ["MCH-HH"], "Kế toán Bình")
        rm_hdr = self._login("rm_vpbank", ["MCH-HH"], "RM Cường")

        dash_before = self.client.get("/api/merchants/MCH-HH/dashboard", headers=owner_hdr).json()
        summary_before = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr).json()

        # Unauthorized roles -> 403
        for hdr in (acct_hdr, rm_hdr):
            res = self.client.post(
                "/api/orders/ORD-HH-FEE/manual-close",
                headers=hdr,
                json={"reason": "Đã xác nhận đối soát thủ công"},
            )
            self.assertEqual(res.status_code, 403)

        # Short reason (<5 chars) -> 400
        self.assertEqual(
            self.client.post(
                "/api/orders/ORD-HH-FEE/manual-close",
                headers=owner_hdr,
                json={"reason": "ok"},
            ).status_code,
            400,
        )

        # Forbidden root causes -> 409
        for forbidden_oid in ("ORD-HH-TRN", "ORD-HH-OK", "ORD-HH-DUP", "ORD-HH-CAN"):
            with self.subTest(order_id=forbidden_oid):
                res = self.client.post(
                    f"/api/orders/{forbidden_oid}/manual-close",
                    headers=owner_hdr,
                    json={"reason": "Đóng thử trường hợp bị cấm", "confirmed_step2": True},
                )
                self.assertEqual(res.status_code, 409)

        # >1M VND requires confirmed_step2=true -> 409 without it, 200 with it
        big_no_step2 = self.client.post(
            "/api/orders/ORD-HH-BIG/manual-close",
            headers=owner_hdr,
            json={"reason": "Đã đối chiếu biên bản Shopee ngoài hệ thống", "confirmed_step2": False},
        )
        self.assertEqual(big_no_step2.status_code, 409)

        big_with_step2 = self.client.post(
            "/api/orders/ORD-HH-BIG/manual-close",
            headers=owner_hdr,
            json={"reason": "Chủ hộ xác nhận bước 2 theo biên bản đối chiếu", "confirmed_step2": True},
        )
        self.assertEqual(big_with_step2.status_code, 200)
        self.assertTrue(big_with_step2.json()["confirmed_step2"])

        # Eligible small exception with PII in reason -> masks PII in closure and audit log
        closed = self.client.post(
            "/api/orders/ORD-HH-FEE/manual-close",
            headers=owner_hdr,
            json={
                "reason": "Đã chốt với hỗ trợ SĐT 0912345678 STK 19034567890123 email test@shop.vn",
                "confirmed_step2": False,
            },
        )
        self.assertEqual(closed.status_code, 200)
        body = closed.json()
        self.assertEqual(body["status"], "MANUALLY_CLOSED")
        self.assertTrue(body["match_rate_unchanged"])
        self.assertNotIn("0912345678", body["reason"])
        self.assertNotIn("19034567890123", body["reason"])
        self.assertNotIn("test@shop.vn", body["reason"])

        # Already closed -> 409 on second close or approval
        self.assertEqual(
            self.client.post(
                "/api/orders/ORD-HH-FEE/manual-close",
                headers=owner_hdr,
                json={"reason": "Thử đóng lại lần nữa"},
            ).status_code,
            409,
        )
        self.assertEqual(
            self.client.post(
                "/api/orders/ORD-HH-FEE/approvals",
                headers=owner_hdr,
                json={"expected_exposure_vnd": 95000},
            ).status_code,
            409,
        )

        # root_cause_code and match_rate MUST remain untouched
        order_after = self.client.get("/api/orders/ORD-HH-FEE", headers=owner_hdr).json()
        self.assertEqual(order_after["root_cause_code"], "FEE_OVERCHARGE")
        dash_after = self.client.get("/api/merchants/MCH-HH/dashboard", headers=owner_hdr).json()
        self.assertEqual(dash_after["channels"][0]["match_rate"], dash_before["channels"][0]["match_rate"])
        summary_after = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr).json()
        self.assertEqual(summary_after["match_rate"], summary_before["match_rate"])
        self.assertEqual(summary_after["manually_closed_count"], 2)

        # Audit log also masks PII
        audits = self.client.get("/api/merchants/MCH-HH/audit-logs", headers=owner_hdr).json()
        manual_logs = [a for a in audits if a["order_id"] == "ORD-HH-FEE"]
        self.assertEqual(len(manual_logs), 1)
        self.assertNotIn("0912345678", manual_logs[0]["action"])
        self.assertNotIn("19034567890123", manual_logs[0]["action"])

    def test_daily_summary_separates_in_transit_caches_and_handles_zero_orders(self) -> None:
        owner_hdr = self._login("merchant_owner", ["MCH-HH", "MCH-EMPTY"], "Chủ Tiệm Minh")

        s1 = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr)
        self.assertEqual(s1.status_code, 200)
        d1 = s1.json()
        self.assertFalse(d1["cached"])
        self.assertEqual(d1["timezone"], "Asia/Ho_Chi_Minh")
        self.assertEqual(d1["as_of_date"], "2026-12-02")
        # P1 overpaid: ORD-HH-DUP (-500k) + ORD-HH-CAN (-250k) = 750k
        self.assertEqual(d1["p1_overpaid_count"], 2)
        self.assertEqual(d1["p1_overpaid_vnd"], 750000)
        # Overdue/discrepancy: ORD-HH-BIG (1,485,000) + ORD-HH-FEE (95,000) = 1,580,000
        self.assertEqual(d1["overdue_discrepancy_count"], 2)
        self.assertEqual(d1["overdue_discrepancy_vnd"], 1580000)
        # IN_TRANSIT strictly separated: ORD-HH-TRN (693,000)
        self.assertEqual(d1["in_transit_count"], 1)
        self.assertEqual(d1["in_transit_vnd"], 693000)
        self.assertIsNotNone(d1["match_rate"])

        # Second call hits cache
        s2 = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr)
        self.assertEqual(s2.status_code, 200)
        self.assertTrue(s2.json()["cached"])

        # Zero orders merchant -> match_rate must be None (null)
        s_empty = self.client.get("/api/merchants/MCH-EMPTY/daily-summary", headers=owner_hdr)
        self.assertEqual(s_empty.status_code, 200)
        self.assertEqual(s_empty.json()["total_orders"], 0)
        self.assertIsNone(s_empty.json()["match_rate"])

    def test_mcp_sync_isolation_concurrency_and_reset(self) -> None:
        owner_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")
        base_orders_before = self.client.get("/api/merchants/MCH-HH/orders", headers=owner_hdr).json()

        # Run 4 concurrent MCP sync calls — per-merchant lock must prevent duplicate IDs
        def _sync_once(_idx: int) -> dict[str, Any]:
            res = self.client.post("/api/merchants/MCH-HH/mcp-sync", headers=owner_hdr, json={})
            self.assertEqual(res.status_code, 200)
            return res.json()

        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(_sync_once, range(4)))

        sim_list = self.client.get("/api/merchants/MCH-HH/simulated-orders", headers=owner_hdr).json()
        self.assertEqual(len(sim_list), 12)  # 4 batches * 3 orders
        self.assertEqual(len({o["order_id"] for o in sim_list}), 12)
        self.assertTrue(all(o["is_simulated"] for o in sim_list))

        # Base orders untouched!
        base_orders_after = self.client.get("/api/merchants/MCH-HH/orders", headers=owner_hdr).json()
        self.assertEqual(len(base_orders_after), len(base_orders_before))

        # Daily Summary reflects dynamic as_of_date (> 2026-12-02) & is_simulated=True
        summary_sim = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr).json()
        self.assertTrue(summary_sim["is_simulated"])
        self.assertEqual(summary_sim["simulated_order_count"], 12)
        self.assertGreater(summary_sim["as_of_date"], "2026-12-02")
        self.assertEqual(max(r["as_of_date"] for r in results), summary_sim["as_of_date"])

        # Reset cleans all simulated rows and restores as_of_date to 2026-12-02
        reset = self.client.post("/api/merchants/MCH-HH/mcp-reset", headers=owner_hdr)
        self.assertEqual(reset.status_code, 200)
        self.assertEqual(reset.json()["removed_count"], 12)
        self.assertEqual(reset.json()["as_of_date"], "2026-12-02")
        self.assertFalse(reset.json()["is_simulated"])

        summary_reset = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr).json()
        self.assertEqual(summary_reset["as_of_date"], "2026-12-02")
        self.assertEqual(summary_reset["simulated_order_count"], 0)
        self.assertFalse(summary_reset["is_simulated"])

    def test_alert_dispatch_pii_masking_dedupe_and_bounded_timeout(self) -> None:
        captured_payloads: list[dict[str, Any]] = []

        def _webhook_handler(request: httpx.Request) -> httpx.Response:
            captured_payloads.append(json.loads(request.content.decode("utf-8")))
            return httpx.Response(200, json={"ok": True})

        with httpx.Client(transport=httpx.MockTransport(_webhook_handler)) as mock_http:
            notifier = HttpNotificationAdapter(
                zalo_webhook_url="https://hooks.zalo.example/notify",
                timeout_seconds=99.0,  # must clamp to <= 5.0s
                client=mock_http,
            )
            self.assertLessEqual(notifier._timeout, 5.0)
            container = build_container(self.cfg, notifier=notifier)
            client = TestClient(create_app(container=container))

            login = client.post(
                "/api/auth/demo",
                json={"profile": "merchant_owner", "merchant_ids": ["MCH-HH"]},
            ).json()
            hdr = {"X-Session-Token": login["session_token"]}

            # First dispatch with PII in custom_note -> masked & SENT
            r1 = client.post(
                "/api/merchants/MCH-HH/alerts/dispatch",
                headers=hdr,
                json={
                    "channel": "zalo",
                    "dedupe_key": "alert-key-001",
                    "custom_note": "Gọi 0987654321 STK 001122334455 email khach@gmail.com",
                },
            )
            self.assertEqual(r1.status_code, 200)
            b1 = r1.json()
            self.assertEqual(b1["status"], "SENT")
            self.assertFalse(b1["deduplicated"])
            self.assertNotIn("0987654321", b1["summary_text"])
            self.assertNotIn("001122334455", b1["summary_text"])
            self.assertNotIn("khach@gmail.com", b1["summary_text"])
            self.assertEqual(len(captured_payloads), 1)
            self.assertNotIn("0987654321", captured_payloads[0]["message"])

            # Second dispatch with same dedupe_key -> skipped idempotently, webhook NOT called again
            r2 = client.post(
                "/api/merchants/MCH-HH/alerts/dispatch",
                headers=hdr,
                json={
                    "channel": "zalo",
                    "dedupe_key": "alert-key-001",
                    "custom_note": "ignored on replay",
                },
            )
            self.assertEqual(r2.status_code, 200)
            self.assertTrue(r2.json()["deduplicated"])
            self.assertEqual(r2.json()["status"], "SKIPPED_DUPLICATE")
            self.assertEqual(len(captured_payloads), 1)

    def test_reconciliation_store_persist_preserves_all_five_ops_tables(self) -> None:
        owner_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")

        # Populate all 5 ops tables
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-HH/policy",
                headers=owner_hdr,
                json={"approval_policy": "DUAL_CONTROL"},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                "/api/orders/ORD-HH-BIG/approvals",
                headers=owner_hdr,
                json={"approver_1": "A", "approver_2": "B", "expected_exposure_vnd": 1485000},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                "/api/orders/ORD-HH-FEE/manual-close",
                headers=owner_hdr,
                json={"reason": "Đã xác nhận đóng thủ công hợp lệ"},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/api/merchants/MCH-HH/mcp-sync", headers=owner_hdr, json={}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                "/api/merchants/MCH-HH/alerts/dispatch",
                headers=owner_hdr,
                json={"channel": "email", "dedupe_key": "persist-check-1"},
            ).status_code,
            200,
        )

        # Re-run ReconciliationStore.persist() for the same as_of_date
        empty_ds = Dataset(
            counts={},
            tables={},
            merchants={"MCH-HH": Merchant("MCH-HH", "Tiệm Tạp Hóa Minh", "household", ("SHOPEE", "WEB"), True)},
            orders={},
            payments=(),
            cod_shipments={},
            settlements={},
            settlement_lines=(),
            contracts=(),
            sla_policies={},
            practice=(),
            quarantine=QuarantineReport(),
        )
        engine = ReconciliationEngine(empty_ds, date(2026, 12, 2))
        store = ReconciliationStore(self.db_path)
        store.persist(
            empty_ds,
            engine,
            [],
            KpiBundle(channels=(), ageing=(), non_revenue=(), adjustments=()),
            PersistMeta(
                dataset_hash="rerun-hash",
                as_of_date=date(2026, 12, 2),
                contract_version="0.1",
                rule_version="b1-1",
            ),
        )

        # All 5 ops tables must still have their persisted rows intact!
        conn = sqlite3.connect(self.db_path)
        try:
            for table in (
                "merchant_policies",
                "order_approvals",
                "order_case_closures",
                "simulated_orders",
                "alert_dispatches",
            ):
                count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                self.assertGreaterEqual(count, 1, f"{table} was unexpectedly wiped by persist()")
        finally:
            conn.close()

    def test_rm_daily_summary_enforces_vpbank_consent_strips_top_actions_and_isolates_cache(self) -> None:
        owner_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")
        rm_hdr = self._login("rm_vpbank", ["MCH-HH"], "RM Cường")

        # Warm merchant cache first (populates top_actions)
        owner_res = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr)
        self.assertEqual(owner_res.status_code, 200)
        self.assertGreater(len(owner_res.json()["top_actions"]), 0)

        # RM without vpbank_sharing consent -> 403
        rm_blocked = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=rm_hdr)
        self.assertEqual(rm_blocked.status_code, 403)

        # Grant vpbank_sharing consent as owner
        grant = self.client.post(
            "/api/merchants/MCH-HH/consent",
            headers=owner_hdr,
            json={"purpose": "vpbank_sharing", "granted": True, "representative_name": "Chủ Tiệm Minh"},
        )
        self.assertEqual(grant.status_code, 200)

        # RM now gets 200 with top_actions strictly stripped to [] (no order_ids exposed)
        rm_ok = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=rm_hdr)
        self.assertEqual(rm_ok.status_code, 200)
        self.assertEqual(rm_ok.json()["top_actions"], [])

        # Subsequent owner call still gets its own cached top_actions (no RM cache bleed)
        owner_cached = self.client.get("/api/merchants/MCH-HH/daily-summary", headers=owner_hdr)
        self.assertEqual(owner_cached.status_code, 200)
        self.assertGreater(len(owner_cached.json()["top_actions"]), 0)

    def test_alert_text_follows_requested_language(self) -> None:
        hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")
        texts = {
            loc: self.client.post(
                "/api/merchants/MCH-HH/alerts/dispatch",
                headers=hdr,
                json={"channel": "zalo", "dedupe_key": f"lang-{loc}", **extra},
            ).json()["summary_text"]
            for loc, extra in (("default", {}), ("en", {"locale": "en"}))
        }
        self.assertTrue(texts["default"].startswith("Tóm tắt ngày"))
        self.assertTrue(texts["en"].startswith("Daily Summary"))
        self.assertIn("no customer personal data", texts["en"])

    def test_alert_dedupe_is_merchant_scoped_and_failed_delivery_allows_retry(self) -> None:
        hh_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")
        sme_hdr = self._login("sme_owner", ["MCH-SME"], "Giám đốc An")

        # Same dedupe_key on two different merchants must NOT collide or leak summary_text
        a1 = self.client.post(
            "/api/merchants/MCH-HH/alerts/dispatch",
            headers=hh_hdr,
            json={"channel": "zalo", "dedupe_key": "shared-daily-key"},
        )
        self.assertEqual(a1.status_code, 200)
        self.assertFalse(a1.json()["deduplicated"])
        self.assertIn("MCH-HH", a1.json()["summary_text"])

        b1 = self.client.post(
            "/api/merchants/MCH-SME/alerts/dispatch",
            headers=sme_hdr,
            json={"channel": "zalo", "dedupe_key": "shared-daily-key"},
        )
        self.assertEqual(b1.status_code, 200)
        self.assertFalse(b1.json()["deduplicated"])
        self.assertIn("MCH-SME", b1.json()["summary_text"])
        self.assertNotIn("MCH-HH", b1.json()["summary_text"])

        # Failed webhook delivery must NOT persist blocking dedupe_key; retry succeeds
        attempts = {"count": 0}

        def _flaky_webhook(_request: httpx.Request) -> httpx.Response:
            attempts["count"] += 1
            if attempts["count"] == 1:
                return httpx.Response(503, json={"error": "temporary outage"})
            return httpx.Response(200, json={"ok": True})

        with httpx.Client(transport=httpx.MockTransport(_flaky_webhook)) as mock_http:
            notifier = HttpNotificationAdapter(
                zalo_webhook_url="https://hooks.zalo.example/flaky",
                timeout_seconds=2.0,
                client=mock_http,
            )
            flaky_client = TestClient(create_app(container=build_container(self.cfg, notifier=notifier)))
            tok = flaky_client.post(
                "/api/auth/demo",
                json={"profile": "merchant_owner", "merchant_ids": ["MCH-HH"]},
            ).json()["session_token"]
            hdr = {"X-Session-Token": tok}

            first = flaky_client.post(
                "/api/merchants/MCH-HH/alerts/dispatch",
                headers=hdr,
                json={"channel": "zalo", "dedupe_key": "retry-key-1"},
            )
            self.assertEqual(first.status_code, 200)
            self.assertEqual(first.json()["status"], "FAILED")
            self.assertFalse(first.json()["deduplicated"])

            second = flaky_client.post(
                "/api/merchants/MCH-HH/alerts/dispatch",
                headers=hdr,
                json={"channel": "zalo", "dedupe_key": "retry-key-1"},
            )
            self.assertEqual(second.status_code, 200)
            self.assertEqual(second.json()["status"], "SENT")
            self.assertFalse(second.json()["deduplicated"])
            self.assertEqual(attempts["count"], 2)

            # Third call now deduplicates cleanly
            third = flaky_client.post(
                "/api/merchants/MCH-HH/alerts/dispatch",
                headers=hdr,
                json={"channel": "zalo", "dedupe_key": "retry-key-1"},
            )
            self.assertEqual(third.status_code, 200)
            self.assertTrue(third.json()["deduplicated"])
            self.assertEqual(attempts["count"], 2)

    def test_sole_owner_reject_blocks_accountant_and_clears_stale_step1_state(self) -> None:
        owner_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")
        acct_hdr = self._login("accountant", ["MCH-HH"], "Kế toán Bình")

        # Accountant cannot REJECT under SOLE_OWNER_2STEP -> 403
        acct_rej = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=acct_hdr,
            json={"action": "REJECT", "expected_exposure_vnd": 1485000, "approver_1": "Kế toán Bình"},
        )
        self.assertEqual(acct_rej.status_code, 403)

        # Owner completes Step 1 -> PENDING_APPROVAL, then REJECTS -> REJECTED
        s1 = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={"step": 1, "expected_exposure_vnd": 1485000, "approver_1": "Chủ Tiệm Minh"},
        )
        self.assertEqual(s1.status_code, 200)
        self.assertEqual(s1.json()["status"], "PENDING_APPROVAL")

        rej = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={"action": "REJECT", "expected_exposure_vnd": 1485000, "approver_1": "Chủ Tiệm Minh"},
        )
        self.assertEqual(rej.status_code, 200)
        self.assertEqual(rej.json()["status"], "REJECTED")

        # After REJECTED, stale historical Step 1 must NOT satisfy Step 2 -> 409
        stale_s2 = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={"step": 2, "expected_exposure_vnd": 1485000, "approver_1": "Chủ Tiệm Minh"},
        )
        self.assertEqual(stale_s2.status_code, 409)

        # Fresh Step 1 succeeds again cleanly
        fresh_s1 = self.client.post(
            "/api/orders/ORD-HH-BIG/approvals",
            headers=owner_hdr,
            json={"step": 1, "expected_exposure_vnd": 1485000, "approver_1": "Chủ Tiệm Minh"},
        )
        self.assertEqual(fresh_s1.status_code, 200)
        self.assertEqual(fresh_s1.json()["status"], "PENDING_APPROVAL")

    def test_approved_order_blocks_manual_close_exits_daily_summary_and_masks_email_in_audit(self) -> None:
        # Unauthenticated Package 3 read endpoints fail closed with 401
        for path in (
            "/api/merchants/MCH-SME/daily-summary",
            "/api/merchants/MCH-SME/policy",
            "/api/merchants/MCH-SME/approvers",
            "/api/orders/ORD-SME-L2/approvals",
            "/api/merchants/MCH-SME/simulated-orders",
        ):
            with self.subTest(unauth_path=path):
                self.assertEqual(self.client.get(path).status_code, 401)

        sme_owner_hdr = self._login("sme_owner", ["MCH-SME"], "Giám đốc An")
        before = self.client.get("/api/merchants/MCH-SME/daily-summary", headers=sme_owner_hdr).json()
        self.assertEqual(before["overdue_discrepancy_count"], 1)
        self.assertEqual(len(before["top_actions"]), 1)

        # Approve ORD-SME-L2 with email PII in approver/note
        ok = self.client.post(
            "/api/orders/ORD-SME-L2/approvals",
            headers=sme_owner_hdr,
            json={
                "approver_1": "ketoan@saoviet.vn",
                "approver_2": "giamdoc@saoviet.vn",
                "expected_exposure_vnd": 1800000,
                "note": "Liên hệ boss@saoviet.vn nếu cần thêm chứng từ",
            },
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["status"], "APPROVED")

        # Manual close on an already APPROVED order must be rejected -> 409
        mc_after_approved = self.client.post(
            "/api/orders/ORD-SME-L2/manual-close",
            headers=sme_owner_hdr,
            json={
                "reason": "Thử đóng thủ công sau khi đã duyệt chính thức",
                "confirmed_step2": True,
            },
        )
        self.assertEqual(mc_after_approved.status_code, 409)

        # APPROVED order must no longer count as open overdue/discrepancy in daily summary,
        # while match_rate remains completely unchanged
        after = self.client.get("/api/merchants/MCH-SME/daily-summary", headers=sme_owner_hdr).json()
        self.assertEqual(after["overdue_discrepancy_count"], 0)
        self.assertEqual(after["overdue_discrepancy_vnd"], 0)
        self.assertEqual(after["top_actions"], [])
        self.assertEqual(after["match_rate"], before["match_rate"])

        # Audit logs must mask all email addresses via mask_text()
        audits = self.client.get("/api/merchants/MCH-SME/audit-logs", headers=sme_owner_hdr).json()
        order_audits = [a for a in audits if a["order_id"] == "ORD-SME-L2"]
        self.assertTrue(order_audits)
        for entry in order_audits:
            self.assertNotIn("ketoan@saoviet.vn", entry["actor"])
            self.assertNotIn("giamdoc@saoviet.vn", entry["actor"])
            self.assertNotIn("boss@saoviet.vn", entry["action"])

    def test_approvers_endpoint_real_sqlite_isolation_masking_and_rm_rejection(self) -> None:
        sme_hdr = self._login("sme_owner", ["MCH-SME"], "Giám đốc An")
        hh_hdr = self._login("merchant_owner", ["MCH-HH"], "Chủ Tiệm Minh")

        # 1. Submit approval on MCH-HH -> must never leak into MCH-SME approvers
        hh_res = self.client.post(
            "/api/orders/ORD-HH-FEE/approvals",
            headers=hh_hdr,
            json={"expected_exposure_vnd": 95000, "approver_1": "Người Duyệt Riêng HH"},
        )
        self.assertEqual(hh_res.status_code, 200)

        # 2. Submit a REJECTED approval on MCH-SME -> rejected approver must NOT pollute dropdown
        rej_res = self.client.post(
            "/api/orders/ORD-SME-L2/approvals",
            headers=sme_hdr,
            json={
                "action": "REJECT",
                "expected_exposure_vnd": 1800000,
                "approver_1": "Người Bị Từ Chối",
            },
        )
        self.assertEqual(rej_res.status_code, 200)

        # 3. RM/VPBank approver name must be rejected on submit_approval
        rm_name_res = self.client.post(
            "/api/orders/ORD-SME-L2/approvals",
            headers=sme_hdr,
            json={
                "expected_exposure_vnd": 1800000,
                "approver_1": "RM-VPBank Hùng",
                "approver_2": "Giám đốc An",
            },
        )
        self.assertEqual(rm_name_res.status_code, 400)

        # 4. Approve ORD-SME-L2 with step-1 (NULL approver_2) then step-2 with email PII
        s1 = self.client.post(
            "/api/orders/ORD-SME-L2/approvals",
            headers=sme_hdr,
            json={
                "expected_exposure_vnd": 1800000,
                "approver_1": "Trần Kế Toán 0912345678",
            },
        )
        self.assertEqual(s1.status_code, 200)
        s2 = self.client.post(
            "/api/orders/ORD-SME-L2/approvals",
            headers=sme_hdr,
            json={
                "expected_exposure_vnd": 1800000,
                "approver_1": "Trần Kế Toán 0912345678",
                "approver_2": "checker@saoviet.vn",
            },
        )
        self.assertEqual(s2.status_code, 200)

        # 5. Fetch real SQLite-backed approvers for MCH-SME
        res = self.client.get("/api/merchants/MCH-SME/approvers", headers=sme_hdr)
        self.assertEqual(res.status_code, 200)
        names = [item["display_name"] for item in res.json()]
        self.assertIn("Giám đốc An", names)
        self.assertNotIn("Người Duyệt Riêng HH", names)
        self.assertNotIn("Người Bị Từ Chối", names)
        self.assertTrue(all("0912345678" not in n for n in names))
        self.assertTrue(all("checker@saoviet.vn" not in n for n in names))
        self.assertTrue(any("Trần Kế Toán" in n for n in names))


if __name__ == "__main__":
    unittest.main()
