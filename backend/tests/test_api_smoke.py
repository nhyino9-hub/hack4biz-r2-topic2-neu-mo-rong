from __future__ import annotations

import json
import re
import unittest

from pipeline_support import get_pipeline

MERCHANT_KEYS = {"merchant_id", "trade_name", "business_type", "channels"}
CHANNEL_KEYS = {
    "channel_code",
    "orders",
    "match_rate",
    "matched_vnd",
    "gross_vnd",
    "deductions_vnd",
    "effective_fee_rate",
    "avg_settlement_days",
    "open_discrepancies",
    "open_exposure_vnd",
}
AGEING_KEYS = {"bucket", "exposure_vnd"}
NON_REVENUE_KEYS = {"kind", "label", "amount_vnd"}
DASHBOARD_KEYS = {"merchant_id", "channels", "ageing", "non_revenue_credits"}
ORDER_SUMMARY_KEYS = {
    "order_id",
    "channel_code",
    "order_time",
    "customer_payable_vnd",
    "root_cause_code",
    "priority",
    "open_exposure_vnd",
    "approval_level",
    "approval_status",
}
ORDER_DETAIL_KEYS = {
    "order_id",
    "merchant_id",
    "channel_code",
    "order_time",
    "gmv_vnd",
    "seller_basis_vnd",
    "customer_payable_vnd",
    "fees",
    "contractual_net_vnd",
    "expected_payout_date",
    "root_cause_code",
    "open_exposure_vnd",
    "approval_level",
    "changes_books",
    "owner_team",
    "evidence",
}
FEES_KEYS = {
    "processing_fee_vnd",
    "commission_vnd",
    "withholding_vnd",
    "shipping_merchant_vnd",
}
EVIDENCE_KEYS = {"source", "record_id", "summary"}
EVIDENCE_SOURCES = {
    "OMS",
    "Payment",
    "Refund",
    "COD",
    "Settlement",
    "BankStatement",
    "GL",
    "Ticket",
}
AUDIT_KEYS = {"at", "actor", "action", "order_id", "source_record_ids"}
CONSENT_KEYS = {"representative_name", "purpose", "status", "at"}


class ApiSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.outcome = get_pipeline()
        from fastapi.testclient import TestClient

        from app.main import app

        cls.client = TestClient(app)
        login = cls.client.post("/api/auth/demo", json={"profile": "merchant_owner"})
        assert login.status_code == 200, login.text
        cls.auth_headers = {"X-Session-Token": login.json()["session_token"]}
        cls.results_by_order = {
            result.order_id: result for result in cls.outcome.results
        }

    def test_health(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_merchants_include_pinned_ids_and_contract_fields(self) -> None:
        response = self.client.get("/api/merchants", headers=self.auth_headers)
        self.assertEqual(response.status_code, 200)
        merchants = response.json()
        self.assertEqual(len(merchants), 40)
        ids = {merchant["merchant_id"] for merchant in merchants}
        self.assertIn("MCH-018", ids)
        self.assertIn("MCH-011", ids)
        for merchant in merchants:
            self.assertEqual(set(merchant), MERCHANT_KEYS)
            self.assertIn(merchant["business_type"], {"company", "household"})

    def test_dashboard_mch018_and_mch011(self) -> None:
        for merchant_id in ("MCH-018", "MCH-011"):
            response = self.client.get(
                f"/api/merchants/{merchant_id}/dashboard",
                headers=self.auth_headers,
            )
            self.assertEqual(response.status_code, 200)
            dashboard = response.json()
            self.assertEqual(set(dashboard), DASHBOARD_KEYS)
            self.assertEqual(dashboard["merchant_id"], merchant_id)
            self.assertTrue(dashboard["channels"])
            for channel in dashboard["channels"]:
                self.assertEqual(set(channel), CHANNEL_KEYS)
                self.assertGreaterEqual(channel["match_rate"], 0)
                self.assertLessEqual(channel["match_rate"], 1)
            for bucket in dashboard["ageing"]:
                self.assertEqual(set(bucket), AGEING_KEYS)
                self.assertIn(bucket["bucket"], {"0-7", "8-14", "15-30", ">30"})
            for credit in dashboard["non_revenue_credits"]:
                self.assertEqual(set(credit), NON_REVENUE_KEYS)
                self.assertIn(
                    credit["kind"], {"interest", "account_fee", "owner_capital"}
                )
            orders = self.client.get(
                f"/api/merchants/{merchant_id}/orders",
                headers=self.auth_headers,
            ).json()
            self.assertEqual(
                sum(channel["orders"] for channel in dashboard["channels"]),
                len(orders),
            )
            self.assertEqual(
                sum(channel["matched_vnd"] for channel in dashboard["channels"]),
                sum(
                    order["customer_payable_vnd"]
                    for order in orders
                    if order["root_cause_code"] == "NONE"
                ),
            )

    def test_orders_include_demo_orders_and_match_summary_contract(self) -> None:
        expected = {
            "MCH-018": {"ORD-00047", "ORD-02186"},
            "MCH-011": {"ORD-00373"},
        }
        for merchant_id, demo_ids in expected.items():
            response = self.client.get(
                f"/api/merchants/{merchant_id}/orders",
                headers=self.auth_headers,
            )
            self.assertEqual(response.status_code, 200)
            orders = response.json()
            ids = {order["order_id"] for order in orders}
            self.assertTrue(demo_ids <= ids)
            for order in orders:
                self.assertEqual(set(order), ORDER_SUMMARY_KEYS)
                self.assertIn(order["priority"], {"P1", "P2", "P3", "NONE"})
                self.assertIn(order["approval_level"], {0, 1, 2})
                self.assertIn(
                    order["approval_status"],
                    {"NONE", "PROPOSED", "PENDING_APPROVAL", "APPROVED", "REJECTED"},
                )
                self.assertEqual(
                    self.results_by_order[order["order_id"]].merchant_id, merchant_id
                )

    def test_order_detail_contract_fields(self) -> None:
        response = self.client.get("/api/orders/ORD-00373", headers=self.auth_headers)
        self.assertEqual(response.status_code, 200)
        order = response.json()
        self.assertEqual(set(order), ORDER_DETAIL_KEYS)
        self.assertEqual(set(order["fees"]), FEES_KEYS)
        for item in order["evidence"]:
            self.assertEqual(set(item), EVIDENCE_KEYS)
            self.assertIn(item["source"], EVIDENCE_SOURCES)

    def test_demo_order_expectations(self) -> None:
        cases = {
            "ORD-00047": {
                "root_cause_code": "COD_NOT_REMITTED",
                "open_exposure_vnd": 418460,
                "approval_level": 1,
                "changes_books": False,
                "owner_team": "carrier_ops",
                "merchant_id": "MCH-018",
            },
            "ORD-00373": {
                "root_cause_code": "DUPLICATE_CAPTURE",
                "open_exposure_vnd": -922807,
                "approval_level": 2,
                "changes_books": True,
                "owner_team": "payment_ops",
                "merchant_id": "MCH-011",
            },
            "ORD-02186": {
                "root_cause_code": "IN_TRANSIT",
                "open_exposure_vnd": 0,
                "approval_level": 0,
                "changes_books": False,
                "owner_team": "",
                "merchant_id": "MCH-018",
            },
            "ORD-01646": {
                "root_cause_code": "COD_NOT_REMITTED",
                "open_exposure_vnd": 2483020,
                "approval_level": 2,
                "changes_books": False,
                "owner_team": "carrier_ops",
                "merchant_id": "MCH-030",
            },
        }
        for order_id, want in cases.items():
            response = self.client.get(
                f"/api/orders/{order_id}",
                headers=self.auth_headers,
            )
            self.assertEqual(response.status_code, 200)
            order = response.json()
            for field, value in want.items():
                self.assertEqual(order[field], value, f"{order_id}.{field}")

    def test_demo_order_priority_and_approval_status(self) -> None:
        orders = {
            order["order_id"]: order
            for order in self.client.get(
                "/api/merchants/MCH-018/orders",
                headers=self.auth_headers,
            ).json()
        }
        self.assertEqual(orders["ORD-00047"]["priority"], "P2")
        self.assertEqual(orders["ORD-00047"]["approval_status"], "PROPOSED")
        self.assertEqual(orders["ORD-02186"]["priority"], "NONE")
        self.assertEqual(orders["ORD-02186"]["approval_status"], "NONE")
        orders_011 = {
            order["order_id"]: order
            for order in self.client.get(
                "/api/merchants/MCH-011/orders",
                headers=self.auth_headers,
            ).json()
        }
        self.assertEqual(orders_011["ORD-00373"]["priority"], "P1")
        self.assertEqual(orders_011["ORD-00373"]["approval_status"], "PROPOSED")

    def test_audit_and_consent_are_contract_shaped_empty_or_pending(self) -> None:
        logs = self.client.get(
            "/api/merchants/MCH-018/audit-logs",
            headers=self.auth_headers,
        )
        self.assertEqual(logs.status_code, 200)
        self.assertEqual(logs.json(), [])
        consent = self.client.get(
            "/api/merchants/MCH-018/consent",
            headers=self.auth_headers,
        )
        self.assertEqual(consent.status_code, 200)
        body = consent.json()
        self.assertEqual(set(body), CONSENT_KEYS)
        self.assertEqual(body["status"], "PENDING")

    def test_unknown_ids_return_404(self) -> None:
        # Unknown order ID is looked up before merchant scope check, so it stays 404.
        self.assertEqual(
            self.client.get("/api/orders/ORD-99999", headers=self.auth_headers).status_code,
            404,
        )
        # Signed-in sessions are not authorized for unknown merchant IDs, so RBAC rejects
        # with 403 before querying the database.
        self.assertEqual(
            self.client.get(
                "/api/merchants/MCH-999/dashboard",
                headers=self.auth_headers,
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                "/api/merchants/MCH-999/orders",
                headers=self.auth_headers,
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                "/api/merchants/MCH-999/consent",
                headers=self.auth_headers,
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                "/api/merchants/MCH-999/audit-logs",
                headers=self.auth_headers,
            ).status_code,
            403,
        )

    def test_no_pii_in_responses(self) -> None:
        endpoints = [
            "/api/merchants",
            "/api/merchants/MCH-018/dashboard",
            "/api/merchants/MCH-011/dashboard",
            "/api/merchants/MCH-018/orders",
            "/api/merchants/MCH-011/orders",
            "/api/orders/ORD-00047",
            "/api/orders/ORD-00373",
            "/api/orders/ORD-02186",
            "/api/orders/ORD-01646",
        ]
        payloads = [
            self.client.get(path, headers=self.auth_headers).json()
            for path in endpoints
        ]
        blob = json.dumps(payloads, ensure_ascii=False)

        forbidden_keys = {
            "customer_name",
            "customer_phone",
            "customer_phone_masked",
            "bank_account_no",
            "bank_account_name",
            "legal_name",
            "checkout_phone",
            "payer_name",
        }
        self.assertEqual(self._collect_keys(payloads) & forbidden_keys, set())
        string_blob = "\n".join(self._collect_strings(payloads))
        self.assertEqual(re.findall(r"(?<!\d)0\d{9}(?!\d)", string_blob), [])
        self.assertNotIn("+84", string_blob)
        self.assertEqual(re.findall(r"(?<!\d)\d{10,}(?!\d)", string_blob), [])

        demo_ids = {"ORD-00047", "ORD-00373", "ORD-02186", "ORD-01646"}
        for row in self.outcome.dataset.tables["sales_orders"]:
            name = (row.get("customer_name") or "").strip()
            if not name:
                continue
            if row.get("order_id") in demo_ids or len(name) >= 4:
                self.assertNotIn(name, blob)
            phone = (row.get("customer_phone_masked") or "").strip()
            if len(phone) >= 6:
                self.assertNotIn(phone, blob)
        for row in self.outcome.dataset.tables["merchants"]:
            account_no = (row.get("bank_account_no") or "").strip()
            if account_no:
                self.assertNotIn(account_no, blob)

    @staticmethod
    def _collect_keys(payloads) -> set[str]:
        keys: set[str] = set()

        def walk(value) -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    keys.add(key)
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(payloads)
        return keys

    @staticmethod
    def _collect_strings(payloads) -> list[str]:
        strings: list[str] = []

        def walk(value) -> None:
            if isinstance(value, str):
                strings.append(value)
            elif isinstance(value, dict):
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(payloads)
        return strings


if __name__ == "__main__":
    unittest.main()
