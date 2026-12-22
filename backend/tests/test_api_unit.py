from __future__ import annotations

import os
import sqlite3
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.config import Config, cors_origins_from_env, load_timezone
from app.domain.models import (
    Contract,
    Dataset,
    Merchant,
    Payment,
    SalesOrder,
    Settlement,
    SettlementLine,
)
from app.ingest.loader import DatasetError
from app.ingest.quarantine import QuarantineReport
from app.main import create_app
from app.persistence.queries import ReadQueries
from app.pipeline import run_pipeline

TZ = load_timezone("Asia/Ho_Chi_Minh")


def _build_synthetic_dataset() -> Dataset:
    o1 = SalesOrder(
        order_id="ORD-1",
        merchant_id="MCH-A",
        channel_code="WEB",
        channel_order_ref="REF-1",
        order_time=datetime(2026, 11, 2, 10, 0, tzinfo=TZ),
        fulfillment_status="delivered",
        promise_deliver_by=None,
        delivered_at=None,
        cancelled_at=None,
        oms_payment_status="paid",
        oms_settlement_status="",
        oms_paid_amount_vnd=200000,
        gmv_vnd=200000,
        discount_merchant_vnd=0,
        discount_platform_vnd=0,
        shipping_customer_vnd=0,
        shipping_merchant_vnd=0,
        seller_basis_vnd=200000,
        customer_payable_vnd=200000,
        vat_rate_bps=0,
    )
    o2 = SalesOrder(
        order_id="ORD-2",
        merchant_id="MCH-A",
        channel_code="POS",
        channel_order_ref="REF-2",
        order_time=datetime(2026, 11, 25, 10, 0, tzinfo=TZ),
        fulfillment_status="pending",
        promise_deliver_by=None,
        delivered_at=None,
        cancelled_at=None,
        oms_payment_status="unpaid",
        oms_settlement_status="",
        oms_paid_amount_vnd=0,
        gmv_vnd=100000,
        discount_merchant_vnd=0,
        discount_platform_vnd=0,
        shipping_customer_vnd=0,
        shipping_merchant_vnd=0,
        seller_basis_vnd=100000,
        customer_payable_vnd=100000,
        vat_rate_bps=0,
    )
    p1 = Payment(
        "PAY-1", "MCH-A", "ORD-1", "WEB", "VNPAY", "QR_GATEWAY", "TXN-1", "REF-1",
        o1.order_time, o1.order_time, "success", 200000, 2000, 198000, "",
    )
    # Unconfirmed settlement for ORD-1 (status != paid) -> tests unconfirmed evidence persistence & SETTLEMENT_LATE
    stl = Settlement("STL-U", "MCH-A", "VNPAY", date(2026, 11, 4), "pending", 198000, "E2E-U", None)
    lines = (
        SettlementLine("LN-1", "STL-U", "MCH-A", "VNPAY", "REF-1", "TXN-1", "sale", 200000),
        SettlementLine("LN-2", "STL-U", "MCH-A", "VNPAY", "", "", "adjustment", -25000),
    )
    contract = Contract(
        "CTR-1", "MCH-A", "QR", "VNPAY", "QR_GATEWAY", date(2026, 9, 1), None,
        100, 0, 0, 0, 0, 1, 17,
    )
    bank = (
        {
            "statement_line_id": "BNK-INT",
            "merchant_id": "MCH-A",
            "booking_date": date(2026, 11, 15),
            "amount_vnd": 15000,
            "description": "TRA LAI TIEN GUI",
            "bank_ref": "",
            "end_to_end_id": "",
        },
    )
    return Dataset(
        counts={"sales_orders": 2},
        tables={"bank_statement": bank},
        merchants={"MCH-A": Merchant("MCH-A", "Shop A", "company", ("WEB", "POS"), True)},
        orders={"ORD-1": o1, "ORD-2": o2},
        payments=(p1,),
        cod_shipments={},
        settlements={"STL-U": stl},
        settlement_lines=lines,
        contracts=(contract,),
        sla_policies={},
        practice=(),
        quarantine=QuarantineReport(),
    )


class ApiAndPersistenceUnitTests(unittest.TestCase):
    def test_pipeline_blocks_on_critical_quarantine(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ds = _build_synthetic_dataset()
            ds.quarantine.add("sales_orders", "ORD-BAD", "gmv_vnd", "expected int", "12.5")
            cfg = Config(Path(tmp), Path(tmp) / "out.sqlite", date(2026, 12, 2), TZ)
            with self.assertRaises(DatasetError):
                run_pipeline(cfg, dataset=ds, persist=True)
            self.assertFalse(cfg.output_db.exists())

    def test_missing_and_uninitialized_db_return_503(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing_db = Path(tmp) / "missing.sqlite"
            empty_db = Path(tmp) / "empty.sqlite"
            empty_db.write_bytes(b"")
            app = create_app()
            client = TestClient(app)

            with patch.dict(os.environ, {"B1_OUTPUT_DB": str(missing_db)}):
                login = client.post("/api/auth/demo", json={"profile": "merchant_owner"})
                self.assertEqual(login.status_code, 200)
                headers = {"X-Session-Token": login.json()["session_token"]}
                self.assertEqual(client.get("/api/merchants", headers=headers).status_code, 503)
                self.assertFalse(missing_db.exists())

            with patch.dict(os.environ, {"B1_OUTPUT_DB": str(empty_db)}):
                login = client.post("/api/auth/demo", json={"profile": "merchant_owner"})
                self.assertEqual(login.status_code, 200)
                headers = {"X-Session-Token": login.json()["session_token"]}
                self.assertEqual(client.get("/api/merchants", headers=headers).status_code, 503)

    def test_multi_run_dedup_chronological_ageing_nullable_kpis_and_populated_audit_consent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "out.sqlite"
            ds = _build_synthetic_dataset()

            # Run 1 (older date) and Run 2 (newer date) -> API must return only latest snapshot
            cfg1 = Config(Path(tmp), db, date(2026, 12, 1), TZ)
            cfg2 = Config(Path(tmp), db, date(2026, 12, 2), TZ)
            run_pipeline(cfg1, dataset=ds, persist=True)
            run_pipeline(cfg2, dataset=ds, persist=True)

            # Simulate an approved order and verify re-run preserves APPROVED status
            con = sqlite3.connect(db)
            try:
                con.execute(
                    "UPDATE reconciliation_results SET approval_status = 'APPROVED' "
                    "WHERE order_id = 'ORD-1' AND as_of_date = '2026-12-02'"
                )
                con.execute(
                    "UPDATE action_proposals SET status = 'APPROVED' "
                    "WHERE order_id = 'ORD-1' AND as_of_date = '2026-12-02'"
                )
                # Seed all 4 ageing buckets to verify chronological sort (not lexicographical)
                for bucket, amount in (("8-14", 100), ("0-7", 200), (">30", 300), ("15-30", 400)):
                    con.execute(
                        "INSERT OR REPLACE INTO merchant_ageing VALUES ('MCH-A', ?, ?, 1, '2026-12-02')",
                        (bucket, amount),
                    )
                # Seed populated audit_logs and multiple merchant_consents
                con.execute(
                    "INSERT INTO audit_logs VALUES ('AUD-1','2026-12-01T10:00:00Z','Alice','APPROVE','ORD-1','MCH-A','[\"PAY-1\"]')"
                )
                con.execute(
                    "INSERT INTO merchant_consents VALUES ('CON-1','MCH-A','Old Rep','Chia sẻ VPBank','GRANTED','2026-11-01T00:00:00Z')"
                )
                con.execute(
                    "INSERT INTO merchant_consents VALUES ('CON-2','MCH-A','New Rep','Thu hồi chia sẻ','REVOKED','2026-12-02T00:00:00Z')"
                )
                con.commit()
            finally:
                con.close()

            # Re-run on 2026-12-02: must preserve APPROVED on ORD-1
            run_pipeline(cfg2, dataset=ds, persist=True)
            # Re-seed ageing buckets after rerun to test chronological sort via API
            con = sqlite3.connect(db)
            try:
                for bucket, amount in (("8-14", 100), ("0-7", 200), (">30", 300), ("15-30", 400)):
                    con.execute(
                        "INSERT OR REPLACE INTO merchant_ageing VALUES ('MCH-A', ?, ?, 1, '2026-12-02')",
                        (bucket, amount),
                    )
                con.commit()
            finally:
                con.close()

            with patch.dict(os.environ, {"B1_OUTPUT_DB": str(db)}):
                client = TestClient(create_app())
                login = client.post("/api/auth/demo", json={"profile": "merchant_owner"})
                self.assertEqual(login.status_code, 200)
                headers = {"X-Session-Token": login.json()["session_token"]}

                # Dashboard: no duplicates across 2 dates, chronological ageing, null avg_settlement_days, no adjustment in non_revenue_credits
                dash = client.get("/api/merchants/MCH-A/dashboard", headers=headers).json()
                self.assertEqual([c["channel_code"] for c in dash["channels"]], ["POS", "WEB"])
                self.assertEqual(
                    [b["bucket"] for b in dash["ageing"]],
                    ["0-7", "8-14", "15-30", ">30"],
                )
                self.assertEqual([c["kind"] for c in dash["non_revenue_credits"]], ["interest"])
                for ch in dash["channels"]:
                    self.assertIsNone(ch["avg_settlement_days"])

                # Orders: no duplicates across 2 dates, preserved APPROVED on ORD-1
                orders = client.get("/api/merchants/MCH-A/orders", headers=headers).json()
                self.assertEqual([o["order_id"] for o in orders], ["ORD-1", "ORD-2"])
                self.assertEqual(orders[0]["approval_status"], "APPROVED")

                # Order detail: unconfirmed settlement line included in evidence; ORD-2 contractual_net_vnd is null
                d1 = client.get("/api/orders/ORD-1", headers=headers).json()
                self.assertTrue(any(ev["record_id"] == "LN-1" for ev in d1["evidence"]))
                d2 = client.get("/api/orders/ORD-2", headers=headers).json()
                self.assertIsNone(d2["contractual_net_vnd"])

                # Populated audit logs and latest consent (ORDER BY at DESC)
                logs = client.get("/api/merchants/MCH-A/audit-logs", headers=headers).json()
                self.assertEqual(len(logs), 1)
                self.assertEqual(logs[0]["source_record_ids"], ["PAY-1"])
                consent = client.get("/api/merchants/MCH-A/consent", headers=headers).json()
                self.assertEqual(consent["status"], "REVOKED")
                self.assertEqual(consent["representative_name"], "New Rep")

                # Unknown order stays 404; unknown merchant IDs are unauthorized for the
                # signed-in session so RBAC rejects them with 403 before querying the DB.
                self.assertEqual(
                    client.get("/api/orders/ORD-MISSING", headers=headers).status_code,
                    404,
                    "/api/orders/ORD-MISSING",
                )
                for path in (
                    "/api/merchants/MCH-MISSING/dashboard",
                    "/api/merchants/MCH-MISSING/orders",
                    "/api/merchants/MCH-MISSING/audit-logs",
                    "/api/merchants/MCH-MISSING/consent",
                ):
                    self.assertEqual(client.get(path, headers=headers).status_code, 403, path)

    def test_dashboard_matched_vnd_sums_only_none_orders_latest_rule_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "out.sqlite"
            ds = _build_synthetic_dataset()
            cfg = Config(Path(tmp), db, date(2026, 12, 2), TZ)
            run_pipeline(cfg, dataset=ds, persist=True)

            # Set WEB to 2 orders with different amounts:
            # ORD-1 unmatched (900_000), ORD-2 matched NONE (100_000).
            # match_rate * gross_vnd = 0.5 * 1_000_000 = 500_000, whereas true matched_vnd = 100_000.
            # Also insert an older rule_version row on the same date to ensure only latest rule_version is summed.
            con = sqlite3.connect(db)
            try:
                con.execute(
                    "UPDATE reconciliation_results "
                    "SET channel_code = 'WEB', customer_payable_vnd = 900000, root_cause_code = 'SETTLEMENT_LATE' "
                    "WHERE order_id = 'ORD-1' AND as_of_date = '2026-12-02'"
                )
                con.execute(
                    "UPDATE reconciliation_results "
                    "SET channel_code = 'WEB', customer_payable_vnd = 100000, root_cause_code = 'NONE' "
                    "WHERE order_id = 'ORD-2' AND as_of_date = '2026-12-02'"
                )
                con.execute(
                    "UPDATE merchant_channel_kpis "
                    "SET orders = 2, matched_orders = 1, match_rate = 0.5, gross_vnd = 1000000 "
                    "WHERE merchant_id = 'MCH-A' AND channel_code = 'WEB' AND as_of_date = '2026-12-02'"
                )
                con.execute(
                    "INSERT INTO reconciliation_results ("
                    "order_id, merchant_id, channel_code, provider_code, method_code, rail_code, "
                    "contract_id, order_time, gmv_vnd, seller_basis_vnd, customer_payable_vnd, "
                    "processing_fee_vnd, commission_vnd, withholding_vnd, shipping_merchant_vnd, "
                    "contractual_net_vnd, estimated_net_vnd, rail_assumption, expected_payout_date, "
                    "actual_net_vnd, open_exposure_vnd, root_cause_code, is_exception, priority, "
                    "owner_team, approval_level, approval_status, changes_books, evidence_json, "
                    "contributing_signals_json, rule_version, contract_version, as_of_date, computed_at"
                    ") "
                    "SELECT "
                    "order_id, merchant_id, channel_code, provider_code, method_code, rail_code, "
                    "contract_id, order_time, gmv_vnd, seller_basis_vnd, 777777, "
                    "processing_fee_vnd, commission_vnd, withholding_vnd, shipping_merchant_vnd, "
                    "contractual_net_vnd, estimated_net_vnd, rail_assumption, expected_payout_date, "
                    "actual_net_vnd, open_exposure_vnd, 'NONE', is_exception, priority, "
                    "owner_team, approval_level, approval_status, changes_books, evidence_json, "
                    "contributing_signals_json, 'b0-0', contract_version, as_of_date, computed_at "
                    "FROM reconciliation_results "
                    "WHERE order_id = 'ORD-2' AND as_of_date = '2026-12-02'"
                )
                con.commit()
            finally:
                con.close()

            with patch.dict(os.environ, {"B1_OUTPUT_DB": str(db)}):
                client = TestClient(create_app())
                login = client.post("/api/auth/demo", json={"profile": "merchant_owner"})
                self.assertEqual(login.status_code, 200)
                headers = {"X-Session-Token": login.json()["session_token"]}
                res = client.get("/api/merchants/MCH-A/dashboard", headers=headers)
                self.assertEqual(res.status_code, 200)
                dash = res.json()
                by_channel = {ch["channel_code"]: ch for ch in dash["channels"]}
                self.assertEqual(by_channel["WEB"]["matched_vnd"], 100000)
                self.assertNotEqual(
                    by_channel["WEB"]["matched_vnd"],
                    int(by_channel["WEB"]["gross_vnd"] * by_channel["WEB"]["match_rate"]),
                )
                self.assertEqual(by_channel["POS"]["matched_vnd"], 0)

    def test_config_empty_env_vars_and_cors_origins(self) -> None:
        with patch.dict(
            os.environ,
            {
                "B1_AS_OF_DATE": "   ",
                "B1_TIMEZONE": "",
                "CORS_ORIGINS": "https://app.vercel.app, http://localhost:5173",
            },
        ):
            cfg = Config.from_env()
            self.assertEqual(cfg.as_of_date, date(2026, 12, 2))
            self.assertEqual(
                cors_origins_from_env(),
                ["https://app.vercel.app", "http://localhost:5173"],
            )


if __name__ == "__main__":
    unittest.main()
