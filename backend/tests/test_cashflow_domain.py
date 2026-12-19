from __future__ import annotations

import unittest

from app.domain.cashflow import (
    build_timeline,
    compute_cashflow_health,
    validate_summary_bullets,
)


def _row(**overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "order_id": "ORD-00001",
        "channel_code": "WEB",
        "customer_payable_vnd": 1_000_000,
        "contractual_net_vnd": 1_000_000,
        "estimated_net_vnd": None,
        "expected_payout_date": "2026-12-01",
        "actual_net_vnd": 0,
        "open_exposure_vnd": 0,
        "root_cause_code": "NONE",
        "is_exception": False,
    }
    row.update(overrides)
    return row


class TimelineTests(unittest.TestCase):
    def _rows(self) -> list[dict[str, object]]:
        return [
            _row(
                order_id="ORD-02186",
                channel_code="ONEPAY",
                customer_payable_vnd=120990,
                contractual_net_vnd=None,
                estimated_net_vnd=120990,
                expected_payout_date="2026-12-02",
                actual_net_vnd=0,
                open_exposure_vnd=0,
                root_cause_code="IN_TRANSIT",
                is_exception=False,
            ),
            _row(order_id="ORD-MATCH", root_cause_code="NONE"),
            _row(
                order_id="ORD-EXC",
                root_cause_code="SETTLEMENT_LATE",
                open_exposure_vnd=100000,
                is_exception=True,
            ),
        ]

    def test_ord_02186_in_transit_at_t1_and_t2_overdue_at_t3(self) -> None:
        rows = self._rows()

        t1 = build_timeline("MCH-018", rows, "T1", "2026-12-02")
        self.assertEqual(t1["as_of"], "2026-11-30")
        self.assertEqual(t1["base_as_of"], "2026-12-02")
        self.assertEqual(t1["mode"], "simulation")
        self.assertTrue(t1["simulation"])
        self.assertEqual(
            t1["counts"], {"cohort_total": 1, "in_transit": 1, "overdue": 0}
        )
        self.assertEqual(t1["changed_orders"], [])
        self.assertEqual(
            t1["base_snapshot"],
            {
                "total_orders": 3,
                "matched": 1,
                "exception_other": 1,
                "in_transit": 1,
            },
        )
        self.assertEqual(
            t1["supplementary_statement"]["status"], "not_applicable"
        )
        self.assertFalse(t1["supplementary_statement"]["simulated"])

        t2 = build_timeline("MCH-018", rows, "T2", "2026-12-02")
        self.assertEqual(t2["as_of"], "2026-12-02")
        self.assertEqual(t2["mode"], "standard")
        self.assertFalse(t2["simulation"])
        self.assertEqual(
            t2["counts"], {"cohort_total": 1, "in_transit": 1, "overdue": 0}
        )
        self.assertEqual(t2["changed_orders"], [])
        self.assertEqual(
            t2["supplementary_statement"]["status"], "not_applicable"
        )

        t3 = build_timeline("MCH-018", rows, "T3", "2026-12-02")
        self.assertEqual(t3["as_of"], "2026-12-04")
        self.assertEqual(t3["mode"], "simulation")
        self.assertTrue(t3["simulation"])
        self.assertEqual(
            t3["counts"], {"cohort_total": 1, "in_transit": 0, "overdue": 1}
        )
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
                    "open_exposure_vnd": 0,
                }
            ],
        )
        self.assertEqual(
            t3["supplementary_statement"]["status"],
            "simulated_no_new_evidence",
        )
        self.assertTrue(t3["supplementary_statement"]["simulated"])
        self.assertIn("mô phỏng", t3["supplementary_statement"]["note"])
        self.assertEqual(t1["base_snapshot"], t3["base_snapshot"])

    def test_timeline_vnd_sums_and_strict_grace_boundary(self) -> None:
        rows = [
            _row(
                order_id="ORD-STRICT",
                expected_payout_date="2026-12-03",
                open_exposure_vnd=30000,
                root_cause_code="IN_TRANSIT",
            ),
            _row(
                order_id="ORD-LATE",
                expected_payout_date="2026-12-02",
                open_exposure_vnd=70000,
                root_cause_code="IN_TRANSIT",
            ),
        ]
        t3 = build_timeline("MCH-018", rows, "T3", "2026-12-02")
        self.assertEqual(t3["in_transit_vnd"], 30000)
        self.assertEqual(t3["overdue_vnd"], 70000)
        self.assertEqual(
            [item["order_id"] for item in t3["changed_orders"]], ["ORD-LATE"]
        )

    def test_unknown_milestone_raises(self) -> None:
        with self.assertRaises(ValueError):
            build_timeline("MCH-018", [], "T4", "2026-12-02")


class Cs2ThresholdTests(unittest.TestCase):
    def _health_for_numerator(self, numerator: int) -> dict:
        row = _row(
            contractual_net_vnd=1000,
            actual_net_vnd=numerator,
            expected_payout_date="2026-12-02",
            root_cause_code="NONE",
        )
        return compute_cashflow_health("MCH-018", [row], "2026-12-02")

    def test_cs2_exact_boundaries(self) -> None:
        cases = (
            (980, 0.98, "stable"),
            (979, 0.979, "watch"),
            (950, 0.95, "watch"),
            (949, 0.949, "action"),
        )
        for numerator, ratio, level in cases:
            with self.subTest(ratio=ratio):
                health = self._health_for_numerator(numerator)
                self.assertEqual(health["cs2"]["ratio"], ratio)
                self.assertEqual(health["rating"]["level"], level)

    def test_zero_denominator_gives_null_ratio_insufficient(self) -> None:
        row = _row(
            contractual_net_vnd=None,
            estimated_net_vnd=None,
            actual_net_vnd=0,
            expected_payout_date="2026-12-02",
        )
        health = compute_cashflow_health("MCH-018", [row], "2026-12-02")
        self.assertEqual(health["cs2"]["denominator_vnd"], 0)
        self.assertIsNone(health["cs2"]["ratio"])
        self.assertEqual(health["rating"]["level"], "insufficient")
        codes = [reason["code"] for reason in health["rating"]["reasons"]]
        self.assertIn("CS2_INSUFFICIENT", codes)

    def test_cs3a_overpaid_forces_action(self) -> None:
        row = _row(
            contractual_net_vnd=1000,
            actual_net_vnd=1000,
            expected_payout_date="2026-12-01",
            open_exposure_vnd=-500000,
            root_cause_code="DUPLICATE_CAPTURE",
            is_exception=True,
        )
        health = compute_cashflow_health("MCH-018", [row], "2026-12-02")
        self.assertEqual(health["cs3a"]["count"], 1)
        self.assertEqual(health["cs3a"]["amount_vnd"], 500000)
        self.assertEqual(health["cs3a"]["ratio"], 1.0)
        self.assertEqual(health["rating"]["level"], "action")
        codes = [reason["code"] for reason in health["rating"]["reasons"]]
        self.assertIn("CS3A_OVERPAID", codes)

    def test_cs3b_ratio_boundaries(self) -> None:
        def health_with(exceptions: int) -> dict:
            rows = []
            for index in range(100):
                is_exception = index < exceptions
                rows.append(
                    _row(
                        order_id=f"ORD-{index:05d}",
                        contractual_net_vnd=1000,
                        actual_net_vnd=1000,
                        expected_payout_date="2026-12-01",
                        open_exposure_vnd=1000 if is_exception else 0,
                        root_cause_code=(
                            "SETTLEMENT_LATE" if is_exception else "NONE"
                        ),
                        is_exception=is_exception,
                    )
                )
            return compute_cashflow_health("MCH-018", rows, "2026-12-02")

        stable = health_with(2)
        self.assertEqual(stable["cs3b"]["count"], 2)
        self.assertEqual(stable["cs3b"]["ratio"], 0.02)
        self.assertEqual(stable["rating"]["level"], "stable")

        watch_low = health_with(3)
        self.assertEqual(watch_low["cs3b"]["ratio"], 0.03)
        self.assertEqual(watch_low["rating"]["level"], "watch")
        self.assertIn(
            "CS3B_WATCH",
            [reason["code"] for reason in watch_low["rating"]["reasons"]],
        )

        watch_high = health_with(5)
        self.assertEqual(watch_high["cs3b"]["ratio"], 0.05)
        self.assertEqual(watch_high["rating"]["level"], "watch")

        action = health_with(6)
        self.assertEqual(action["cs3b"]["ratio"], 0.06)
        self.assertEqual(action["rating"]["level"], "action")
        self.assertIn(
            "CS3B_ABOVE_WATCH",
            [reason["code"] for reason in action["rating"]["reasons"]],
        )


class Cs1Cs4Cs5Tests(unittest.TestCase):
    def test_cs1_cs4_cs5_sums(self) -> None:
        rows = [
            _row(
                order_id="ORD-1",
                channel_code="WEB",
                customer_payable_vnd=1000,
                contractual_net_vnd=900,
                estimated_net_vnd=None,
                actual_net_vnd=800,
                expected_payout_date="2026-12-01",
                root_cause_code="NONE",
            ),
            _row(
                order_id="ORD-2",
                channel_code="WEB",
                customer_payable_vnd=500,
                contractual_net_vnd=400,
                estimated_net_vnd=None,
                actual_net_vnd=200,
                expected_payout_date="2026-12-01",
                root_cause_code="NONE",
            ),
            _row(
                order_id="ORD-3",
                channel_code="COD",
                customer_payable_vnd=300,
                contractual_net_vnd=250,
                actual_net_vnd=0,
                expected_payout_date="2026-12-01",
                open_exposure_vnd=100,
                root_cause_code="SETTLEMENT_LATE",
                is_exception=True,
            ),
            _row(
                order_id="ORD-4",
                channel_code="MOMO",
                customer_payable_vnd=400,
                contractual_net_vnd=None,
                estimated_net_vnd=350,
                actual_net_vnd=0,
                expected_payout_date="2026-12-02",
                root_cause_code="IN_TRANSIT",
            ),
            _row(
                order_id="ORD-5",
                channel_code="WEB",
                customer_payable_vnd=100,
                contractual_net_vnd=80,
                estimated_net_vnd=70,
                actual_net_vnd=0,
                expected_payout_date="2026-12-02",
                root_cause_code="IN_TRANSIT",
            ),
        ]
        health = compute_cashflow_health("MCH-018", rows, "2026-12-02")

        self.assertEqual(
            health["cs1"],
            {"verified_received_vnd": 1000, "matched_orders": 2},
        )

        cs4 = health["cs4"]
        self.assertEqual(
            [(ch["channel_code"], ch["gross_vnd"]) for ch in cs4["channels"]],
            [("COD", 300), ("MOMO", 400), ("WEB", 1600)],
        )
        shares = {ch["channel_code"]: ch["share"] for ch in cs4["channels"]}
        self.assertAlmostEqual(shares["WEB"], 1600 / 2300)
        self.assertAlmostEqual(shares["COD"], 300 / 2300)
        self.assertEqual(cs4["top_channel_code"], "WEB")
        self.assertAlmostEqual(cs4["top_channel_share"], 1600 / 2300)
        self.assertAlmostEqual(cs4["cod_share"], 300 / 2300)

        self.assertEqual(
            health["cs5"],
            {"in_transit": 2, "expected_net_vnd": 430, "payable_vnd": 500},
        )

    def test_cs4_handles_empty_and_zero_gross(self) -> None:
        empty = compute_cashflow_health("MCH-018", [], "2026-12-02")
        self.assertEqual(empty["total_orders"], 0)
        self.assertEqual(empty["cs4"]["channels"], [])
        self.assertIsNone(empty["cs4"]["top_channel_code"])
        self.assertIsNone(empty["cs4"]["top_channel_share"])
        self.assertIsNone(empty["cs4"]["cod_share"])
        self.assertIsNone(empty["cs2"]["ratio"])
        self.assertEqual(empty["rating"]["level"], "insufficient")

        zero_rows = [
            _row(
                order_id="ORD-Z1",
                channel_code="WEB",
                customer_payable_vnd=0,
            ),
            _row(
                order_id="ORD-Z2",
                channel_code="COD",
                customer_payable_vnd=0,
            ),
        ]
        zero = compute_cashflow_health("MCH-018", zero_rows, "2026-12-02")
        self.assertEqual(zero["cs4"]["top_channel_code"], "COD")
        self.assertEqual(zero["cs4"]["top_channel_share"], 0.0)
        self.assertEqual(zero["cs4"]["cod_share"], 0.0)


class SummaryGuardTests(unittest.TestCase):
    def _health(self) -> dict:
        rows = [
            _row(
                order_id="ORD-1",
                channel_code="WEB",
                customer_payable_vnd=1_000_000,
                contractual_net_vnd=1_000_000,
                estimated_net_vnd=None,
                actual_net_vnd=980_000,
                expected_payout_date="2026-12-01",
                root_cause_code="NONE",
            ),
            _row(
                order_id="ORD-2",
                channel_code="MOMO",
                customer_payable_vnd=500_000,
                contractual_net_vnd=None,
                estimated_net_vnd=500_000,
                actual_net_vnd=0,
                expected_payout_date="2026-12-02",
                root_cause_code="IN_TRANSIT",
            ),
        ]
        return compute_cashflow_health("MCH-018", rows, "2026-12-02")

    def test_accepts_mock_style_bullets_with_allowed_numbers(self) -> None:
        health = self._health()
        bullets = [
            "CS2 đạt 98,0% (tỷ lệ 0.98), mức Ổn định.",
            "Đã xác minh 980.000đ từ 1 đơn khớp; 1 đơn IN_TRANSIT kỳ vọng 500.000đ.",
            "CS3a = 0% và CS3b = 0%, ngưỡng 98% / 95% / 2% / 5%.",
        ]
        result = validate_summary_bullets(bullets, health)
        self.assertTrue(result.ok, result.reasons)
        self.assertEqual(result.reasons, ())
        self.assertTrue(bool(result))

    def test_rejects_invented_amount(self) -> None:
        health = self._health()
        bullets = [
            "CS2 đạt 98,0%.",
            "Số tiền bất thường 500.000.000đ.",
            "CS3a = 0%.",
        ]
        result = validate_summary_bullets(bullets, health)
        self.assertFalse(result.ok)
        self.assertFalse(bool(result))
        self.assertTrue(
            any(reason.startswith("unexpected_number:") for reason in result.reasons)
        )

    def test_rejects_wrong_bullet_count_and_empty_bullet(self) -> None:
        health = self._health()
        self.assertFalse(validate_summary_bullets(["a", "b"], health).ok)
        self.assertFalse(
            validate_summary_bullets(["a", "   ", "c"], health).ok
        )


if __name__ == "__main__":
    unittest.main()
