from __future__ import annotations

import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Config, load_timezone
from app.container import build_container
from app.main import create_app
from app.persistence.migrations import ensure_write_schema

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1] / "app" / "persistence" / "schema.sql"
)
TZ = load_timezone("Asia/Ho_Chi_Minh")
AS_OF = "2026-12-02"

MCH018_HEADERS = {
    "X-Demo-Actor-Id": "acc_staff_01",
    "X-Demo-Role": "SUBMITTER",
}
MCH011_HEADERS = {
    "X-Demo-Actor-Id": "mch011_submitter",
    "X-Demo-Role": "SUBMITTER",
}

RESULT_COLUMNS = (
    "order_id, merchant_id, channel_code, provider_code, method_code, "
    "rail_code, order_time, gmv_vnd, seller_basis_vnd, customer_payable_vnd, "
    "shipping_merchant_vnd, rail_assumption, actual_net_vnd, open_exposure_vnd, "
    "root_cause_code, is_exception, priority, owner_team, approval_level, "
    "approval_status, changes_books, evidence_json, contributing_signals_json, "
    "rule_version, contract_version, as_of_date, computed_at"
)

RESPONSE_KEYS = {
    "merchant_id",
    "as_of",
    "weights",
    "channels",
    "recommendation",
    "vpbank_alternative",
}
CHANNEL_KEYS = {
    "channel_code",
    "criteria",
    "coverage_weight",
    "partial_score",
    "total_score",
    "rank",
}
CRITERION_KEYS = {
    "key",
    "weight",
    "status",
    "value",
    "unit",
    "score",
    "source",
    "as_of",
}
CRITERION_ORDER = [
    "fee_vs_contract",
    "effective_fee",
    "payout_speed",
    "match_rate",
    "money_at_risk",
    "debt_age",
    "third_party_dependence",
]
WEIGHTS = {
    "fee_vs_contract": 15,
    "effective_fee": 15,
    "payout_speed": 20,
    "match_rate": 20,
    "money_at_risk": 15,
    "debt_age": 5,
    "third_party_dependence": 10,
}


class ChannelScoresApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db_path = Path(self._tmp.name) / "channel_scores.sqlite"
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
                    ("MCH-018", "Organic Góc Bếp", "company", '["POS","WEB"]'),
                    (
                        "MCH-011",
                        "Denim Dust Studio",
                        "company",
                        '["WEB","SHOPEE","TIKTOK"]',
                    ),
                ],
            )
            connection.commit()
            ensure_write_schema(connection)
            self._seed_kpi(
                connection,
                "MCH-018",
                "POS",
                orders=420,
                match_rate=0.981,
                gross_vnd=210_000_000,
                deductions_vnd=2_940_000,
                effective_fee_rate=0.014,
                avg_settlement_days=1.2,
                open_exposure_vnd=4_850_000,
            )
            self._seed_kpi(
                connection,
                "MCH-018",
                "WEB",
                orders=185,
                match_rate=0.946,
                gross_vnd=125_000_000,
                deductions_vnd=3_500_000,
                effective_fee_rate=0.028,
                avg_settlement_days=2.6,
                open_exposure_vnd=7_650_000,
            )
            self._seed_kpi(
                connection,
                "MCH-011",
                "WEB",
                orders=160,
                match_rate=0.975,
                gross_vnd=144_000_000,
                deductions_vnd=3_600_000,
                effective_fee_rate=0.025,
                avg_settlement_days=2.1,
                open_exposure_vnd=3_400_000,
            )
            self._seed_kpi(
                connection,
                "MCH-011",
                "SHOPEE",
                orders=540,
                match_rate=0.935,
                gross_vnd=320_000_000,
                deductions_vnd=35_200_000,
                effective_fee_rate=0.11,
                avg_settlement_days=4.8,
                open_exposure_vnd=19_600_000,
            )
            self._seed_kpi(
                connection,
                "MCH-011",
                "TIKTOK",
                orders=380,
                match_rate=0.921,
                gross_vnd=250_000_000,
                deductions_vnd=25_000_000,
                effective_fee_rate=0.1,
                avg_settlement_days=5.4,
                open_exposure_vnd=15_500_000,
            )
            self._seed_result(
                connection,
                order_id="ORD-018-POS-1",
                merchant_id="MCH-018",
                channel_code="POS",
                open_exposure_vnd=100_000,
                expected_payout_date="2026-11-22",
            )
            self._seed_result(
                connection,
                order_id="ORD-018-POS-2",
                merchant_id="MCH-018",
                channel_code="POS",
                open_exposure_vnd=300_000,
                expected_payout_date="2026-11-28",
            )
            self._seed_result(
                connection,
                order_id="ORD-018-WEB-0",
                merchant_id="MCH-018",
                channel_code="WEB",
                open_exposure_vnd=0,
                expected_payout_date="2026-11-20",
            )
            self._seed_result(
                connection,
                order_id="ORD-011-WEB-1",
                merchant_id="MCH-011",
                channel_code="WEB",
                open_exposure_vnd=500_000,
                expected_payout_date="2026-12-01",
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _seed_kpi(
        connection: sqlite3.Connection,
        merchant_id: str,
        channel_code: str,
        *,
        orders: int,
        match_rate: float,
        gross_vnd: int,
        deductions_vnd: int,
        effective_fee_rate: float,
        avg_settlement_days: float,
        open_exposure_vnd: int,
    ) -> None:
        connection.execute(
            "INSERT INTO merchant_channel_kpis ("
            "merchant_id, channel_code, orders, matched_orders, in_transit_orders, "
            "match_rate, gross_vnd, deductions_vnd, effective_fee_rate, "
            "avg_settlement_days, open_discrepancies, open_exposure_vnd, "
            "positive_exposure_vnd, negative_exposure_vnd, as_of_date"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                merchant_id,
                channel_code,
                orders,
                int(orders * match_rate),
                0,
                match_rate,
                gross_vnd,
                deductions_vnd,
                effective_fee_rate,
                avg_settlement_days,
                0,
                open_exposure_vnd,
                max(0, open_exposure_vnd),
                min(0, open_exposure_vnd),
                AS_OF,
            ),
        )

    @staticmethod
    def _seed_result(
        connection: sqlite3.Connection,
        *,
        order_id: str,
        merchant_id: str,
        channel_code: str,
        open_exposure_vnd: int,
        expected_payout_date: str,
    ) -> None:
        connection.execute(
            f"INSERT INTO reconciliation_results ({RESULT_COLUMNS}) "
            f"VALUES ({', '.join('?' for _ in range(27))})",
            (
                order_id,
                merchant_id,
                channel_code,
                "ONEPAY",
                "CARD",
                "CARD_DOM",
                "2026-11-15T10:00:00+07:00",
                1_000_000,
                1_000_000,
                1_000_000,
                0,
                0,
                0,
                open_exposure_vnd,
                "SETTLEMENT_LATE",
                1,
                "P2",
                "Cash Accounting",
                1,
                "PROPOSED",
                0,
                "[]",
                "[]",
                "b1-1",
                "0.1",
                AS_OF,
                "2026-12-02T00:00:00+07:00",
            ),
        )
        connection.execute(
            "UPDATE reconciliation_results SET expected_payout_date = ? "
            "WHERE order_id = ?",
            (expected_payout_date, order_id),
        )

    def test_requires_demo_actor_and_enforces_role_and_cross_shop_404(self) -> None:
        missing = self.client.get("/api/merchants/MCH-018/channel-scores")
        self.assertEqual(missing.status_code, 401)
        self.assertEqual(missing.json()["detail"]["code"], "ACTOR_REQUIRED")

        wrong_role = self.client.get(
            "/api/merchants/MCH-018/channel-scores",
            headers={
                "X-Demo-Actor-Id": "acc_staff_01",
                "X-Demo-Role": "APPROVER_L1",
            },
        )
        self.assertEqual(wrong_role.status_code, 403)
        self.assertEqual(wrong_role.json()["detail"]["code"], "ROLE_FORBIDDEN")

        cross_shop = self.client.get(
            "/api/merchants/MCH-011/channel-scores",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(cross_shop.status_code, 404)
        self.assertEqual(cross_shop.json()["detail"]["code"], "NOT_FOUND")

        unknown = self.client.get(
            "/api/merchants/MCH-MISSING/channel-scores",
            headers=MCH018_HEADERS,
        )
        self.assertEqual(unknown.status_code, 404)
        self.assertEqual(unknown.json()["detail"]["code"], "NOT_FOUND")

    def test_mch018_partial_coverage_total_null_and_missing_fee_vs_contract(
        self,
    ) -> None:
        response = self.client.get(
            "/api/merchants/MCH-018/channel-scores", headers=MCH018_HEADERS
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(set(body), RESPONSE_KEYS)
        self.assertEqual(body["merchant_id"], "MCH-018")
        self.assertEqual(body["as_of"], AS_OF)
        self.assertEqual(body["weights"], WEIGHTS)
        self.assertEqual([c["channel_code"] for c in body["channels"]], ["POS", "WEB"])

        for channel in body["channels"]:
            self.assertEqual(set(channel), CHANNEL_KEYS)
            criteria = channel["criteria"]
            self.assertEqual([item["key"] for item in criteria], CRITERION_ORDER)
            for item in criteria:
                self.assertEqual(set(item), CRITERION_KEYS)
                self.assertEqual(item["weight"], WEIGHTS[item["key"]])
            fee_contract = criteria[0]
            self.assertEqual(fee_contract["status"], "missing")
            self.assertIsNone(fee_contract["value"])
            self.assertIsNone(fee_contract["score"])
            self.assertIsNone(fee_contract["source"])
            self.assertIsNone(fee_contract["as_of"])
            self.assertEqual(channel["coverage_weight"], 85)
            self.assertIsNone(channel["total_score"])
            self.assertIsNone(channel["rank"])
            self.assertIsNotNone(channel["partial_score"])

        by_code = {c["channel_code"]: c for c in body["channels"]}
        pos_criteria = {item["key"]: item for item in by_code["POS"]["criteria"]}
        web_criteria = {item["key"]: item for item in by_code["WEB"]["criteria"]}

        self.assertEqual(pos_criteria["debt_age"]["status"], "derived")
        self.assertEqual(pos_criteria["debt_age"]["source"], "reconciliation_results")
        self.assertEqual(pos_criteria["debt_age"]["value"], 5.5)
        self.assertEqual(web_criteria["debt_age"]["status"], "derived")
        self.assertEqual(web_criteria["debt_age"]["value"], 0.0)

        expected_share = round(125_000_000 / 335_000_000, 6)
        self.assertEqual(
            pos_criteria["third_party_dependence"]["status"], "derived"
        )
        self.assertEqual(
            pos_criteria["third_party_dependence"]["value"], expected_share
        )
        self.assertEqual(
            web_criteria["third_party_dependence"]["value"], expected_share
        )

        recommendation = body["recommendation"]
        self.assertEqual(
            recommendation["status"], "consider_switch_partial_evidence"
        )
        self.assertIn("fee_vs_contract", recommendation["missing"])
        self.assertIn("PARTIAL_EVIDENCE", recommendation["reason_codes"])
        self.assertIn("MISSING_CRITERIA", recommendation["reason_codes"])

    def test_mch018_vpbank_smartpos_rent_and_delta_arithmetic(self) -> None:
        response = self.client.get(
            "/api/merchants/MCH-018/channel-scores", headers=MCH018_HEADERS
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        alternative = body["vpbank_alternative"]
        self.assertIsNotNone(alternative)
        self.assertEqual(alternative["product"], "SmartPOS")
        self.assertEqual(alternative["kind"], "replacement")
        self.assertEqual(alternative["fee_rate"], 0.0)
        self.assertEqual(alternative["fee_fixed_vnd"], 200_000)
        self.assertEqual(
            alternative["fee_source"], "vpbank_published_2026-08-01"
        )
        self.assertEqual(
            alternative["payout_timing"], "needs_vpbank_confirmation"
        )
        self.assertEqual(alternative["estimated_fee_vnd"], 200_000)
        self.assertEqual(alternative["vnd_delta_headline"], 200_000 - 2_940_000)
        self.assertEqual(
            body["recommendation"]["headline_vnd_delta"], 200_000 - 2_940_000
        )
        self.assertIn("fee_vs_contract", alternative["coverage"]["missing"])
        self.assertEqual(
            [item["key"] for item in alternative["criteria"]], CRITERION_ORDER
        )

    def test_mch011_ecompay_fee_and_vnd_delta_arithmetic(self) -> None:
        response = self.client.get(
            "/api/merchants/MCH-011/channel-scores", headers=MCH011_HEADERS
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["merchant_id"], "MCH-011")
        self.assertEqual(
            [c["channel_code"] for c in body["channels"]],
            ["SHOPEE", "TIKTOK", "WEB"],
        )
        alternative = body["vpbank_alternative"]
        self.assertIsNotNone(alternative)
        self.assertEqual(alternative["product"], "EcomPay")
        self.assertEqual(alternative["kind"], "replacement")
        self.assertEqual(alternative["fee_rate"], 0.007)
        self.assertEqual(alternative["fee_fixed_vnd"], 1500)
        self.assertEqual(
            alternative["fee_source"], "vpbank_published_2026-08-01"
        )
        expected_fee = 1_008_000 + 1500 * 160
        self.assertEqual(alternative["estimated_fee_vnd"], expected_fee)
        self.assertEqual(
            alternative["vnd_delta_headline"], expected_fee - 3_600_000
        )
        self.assertEqual(
            body["recommendation"]["headline_vnd_delta"],
            expected_fee - 3_600_000,
        )
        self.assertIn("fee_vs_contract", body["recommendation"]["missing"])
        self.assertIn("fee_vs_contract", alternative["coverage"]["missing"])

        by_code = {c["channel_code"]: c for c in body["channels"]}
        web_debt = {
            item["key"]: item for item in by_code["WEB"]["criteria"]
        }["debt_age"]
        self.assertEqual(web_debt["value"], 1.0)
        self.assertEqual(by_code["SHOPEE"]["coverage_weight"], 85)
        self.assertEqual(
            {item["key"]: item for item in by_code["SHOPEE"]["criteria"]}[
                "third_party_dependence"
            ]["value"],
            1.0,
        )


if __name__ == "__main__":
    unittest.main()
