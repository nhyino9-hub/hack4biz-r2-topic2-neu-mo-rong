from __future__ import annotations

import unittest
from collections import defaultdict

from app.domain.calendar import is_overdue
from app.domain.kpi import (
    AGEING_BUCKETS,
    NON_REVENUE_KINDS,
    ageing_bucket,
)

from pipeline_support import get_pipeline


def _deductions(result) -> int:
    return (
        (result.processing_fee_vnd or 0)
        + (result.commission_vnd or 0)
        + (result.withholding_vnd or 0)
        + result.shipping_merchant_vnd
        + (result.snapshot.payout_netting_vnd or 0)
    )


class KpiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.outcome = get_pipeline()
        cls.results = cls.outcome.results
        cls.bundle = cls.outcome.bundle
        cls.dataset = cls.outcome.dataset
        cls.as_of = cls.outcome.config.as_of_date

    def test_channel_kpis_reconcile_to_results(self) -> None:
        expected: dict[tuple[str, str], dict[str, int]] = defaultdict(
            lambda: {
                "orders": 0,
                "matched": 0,
                "in_transit": 0,
                "gross": 0,
                "deductions": 0,
                "discrepancies": 0,
                "exposure": 0,
            }
        )
        for result in self.results:
            cell = expected[(result.merchant_id, result.channel_code)]
            cell["orders"] += 1
            cell["gross"] += result.customer_payable_vnd
            cell["deductions"] += _deductions(result)
            cell["exposure"] += result.open_exposure_vnd
            if result.root_cause_code == "NONE":
                cell["matched"] += 1
            if result.root_cause_code == "IN_TRANSIT":
                cell["in_transit"] += 1
            if result.is_exception:
                cell["discrepancies"] += 1

        actual = {
            (row.merchant_id, row.channel_code): row for row in self.bundle.channels
        }
        self.assertEqual(set(expected), set(actual))
        for key, want in expected.items():
            row = actual[key]
            self.assertEqual(row.orders, want["orders"], key)
            self.assertEqual(row.matched_orders, want["matched"], key)
            self.assertEqual(row.in_transit_orders, want["in_transit"], key)
            self.assertEqual(row.gross_vnd, want["gross"], key)
            self.assertEqual(row.deductions_vnd, want["deductions"], key)
            self.assertEqual(row.open_discrepancies, want["discrepancies"], key)
            self.assertEqual(row.open_exposure_vnd, want["exposure"], key)
            self.assertAlmostEqual(
                row.match_rate, want["matched"] / want["orders"], places=12
            )

        self.assertEqual(sum(row.orders for row in self.bundle.channels), 2400)
        self.assertEqual(
            sum(row.open_exposure_vnd for row in self.bundle.channels),
            sum(result.open_exposure_vnd for result in self.results),
        )
        self.assertEqual(
            sum(row.gross_vnd for row in self.bundle.channels),
            sum(result.customer_payable_vnd for result in self.results),
        )

    def test_effective_fee_rate_uses_seller_basis(self) -> None:
        basis: dict[tuple[str, str], int] = defaultdict(int)
        deductions: dict[tuple[str, str], int] = defaultdict(int)
        for result in self.results:
            key = (result.merchant_id, result.channel_code)
            basis[key] += result.seller_basis_vnd
            deductions[key] += _deductions(result)
        for row in self.bundle.channels:
            key = (row.merchant_id, row.channel_code)
            if basis[key] == 0:
                self.assertIsNone(row.effective_fee_rate, key)
            else:
                self.assertAlmostEqual(
                    row.effective_fee_rate, deductions[key] / basis[key], places=12
                )

    def test_avg_settlement_days_is_bounded_and_present(self) -> None:
        values = [
            row.avg_settlement_days
            for row in self.bundle.channels
            if row.avg_settlement_days is not None
        ]
        self.assertTrue(values)
        for value in values:
            self.assertGreaterEqual(value, 0)
            self.assertLess(value, 120)

    def test_ageing_reconciles_to_positive_overdue_exposure(self) -> None:
        total = 0
        count = 0
        for result in self.results:
            if result.root_cause_code == "IN_TRANSIT":
                continue
            if not result.is_exception or result.open_exposure_vnd <= 0:
                continue
            if result.expected_payout_date is None:
                continue
            policy = self.dataset.sla_policies.get(
                (result.provider_code, result.method_code)
            )
            grace = policy.grace_business_days if policy is not None else 1
            if is_overdue(self.as_of, result.expected_payout_date, grace):
                total += result.open_exposure_vnd
                count += 1

        self.assertEqual(sum(row.exposure_vnd for row in self.bundle.ageing), total)
        self.assertEqual(sum(row.order_count for row in self.bundle.ageing), count)
        for row in self.bundle.ageing:
            self.assertIn(row.bucket, AGEING_BUCKETS)
            self.assertGreater(row.exposure_vnd, 0)
            self.assertGreater(row.order_count, 0)

    def test_ageing_bucket_boundaries(self) -> None:
        self.assertEqual(ageing_bucket(0), "0-7")
        self.assertEqual(ageing_bucket(7), "0-7")
        self.assertEqual(ageing_bucket(8), "8-14")
        self.assertEqual(ageing_bucket(14), "8-14")
        self.assertEqual(ageing_bucket(15), "15-30")
        self.assertEqual(ageing_bucket(30), "15-30")
        self.assertEqual(ageing_bucket(31), ">30")

    def test_non_revenue_summary_is_separate_and_signed(self) -> None:
        expected: dict[tuple[str, str, str], int] = defaultdict(int)
        for line in self.outcome.engine.index.non_revenue_bank_lines:
            label = line.description.strip()
            kind = NON_REVENUE_KINDS.get(label, label)
            expected[(line.merchant_id, kind, label)] += line.amount_vnd or 0
        actual = {
            (row.merchant_id, row.kind, row.label): row.amount_vnd
            for row in self.bundle.non_revenue
        }
        self.assertEqual(dict(expected), actual)
        self.assertEqual(
            {row.kind for row in self.bundle.non_revenue},
            {"interest", "account_fee", "owner_capital"},
        )

    def test_period_adjustments_are_reported_separately(self) -> None:
        expected = sum(
            line.amount_vnd or 0
            for line in self.dataset.settlement_lines
            if line.line_type == "adjustment" and not line.channel_order_ref.strip()
        )
        actual = sum(row.amount_vnd for row in self.bundle.adjustments)
        self.assertEqual(actual, expected)
        self.assertTrue(self.bundle.adjustments)
        for row in self.bundle.adjustments:
            self.assertEqual(row.kind, "adjustment")


class KpiUnitTests(unittest.TestCase):
    def test_ageing_bucket_boundaries_without_dataset(self) -> None:
        self.assertEqual(ageing_bucket(0), "0-7")
        self.assertEqual(ageing_bucket(7), "0-7")
        self.assertEqual(ageing_bucket(8), "8-14")
        self.assertEqual(ageing_bucket(14), "8-14")
        self.assertEqual(ageing_bucket(15), "15-30")
        self.assertEqual(ageing_bucket(30), "15-30")
        self.assertEqual(ageing_bucket(31), ">30")


if __name__ == "__main__":
    unittest.main()
