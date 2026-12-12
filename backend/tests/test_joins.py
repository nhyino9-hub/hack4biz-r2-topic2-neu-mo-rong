from __future__ import annotations

import unittest

from app.config import Config
from app.domain.joins import TrustedIndex
from app.ingest.loader import DatasetLoader


class TrustedJoinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = Config.from_env()
        if not cls.config.sqlite_path.exists():
            raise unittest.SkipTest(f"dataset missing: {cls.config.sqlite_path}")
        cls.dataset = DatasetLoader(cls.config).load()
        cls.index = TrustedIndex(cls.dataset)

    def test_every_settlement_is_paid_and_bank_joined(self) -> None:
        self.assertEqual(len(self.dataset.settlements), 1695)
        self.assertEqual(len(self.index.confirmed_settlement_ids), 1695)
        self.assertEqual(self.index.stats.unconfirmed_settlements, [])
        self.assertEqual(self.index.stats.bank_amount_mismatches, [])
        with_e2e = [line for line in self.index.bank_lines if line.end_to_end_id]
        self.assertEqual(len(with_e2e), 1695)

    def test_evidence_includes_payout_bank_line(self) -> None:
        evidence = self.index.evidence("ORD-00001")
        self.assertTrue(any(record_id.startswith("BNK-") for record_id in evidence.evidence_ids))

    def test_settlement_lines_sum_to_settlement_net(self) -> None:
        totals: dict[str, int] = {}
        for line in self.dataset.settlement_lines:
            totals[line.settlement_id] = totals.get(line.settlement_id, 0) + (line.amount_vnd or 0)
        for settlement_id, settlement in self.dataset.settlements.items():
            self.assertEqual(totals.get(settlement_id, 0), settlement.net_vnd or 0, settlement_id)

    def test_no_orphan_payments_or_settlement_lines(self) -> None:
        self.assertEqual(self.index.stats.orphan_payments, [])
        self.assertEqual(self.index.stats.orphan_lines, [])
        self.assertEqual(self.index.stats.unjoined_bank_lines, [])

    def test_adjustment_period_cost_is_separated_from_order_actual(self) -> None:
        adjustments = [line for line in self.dataset.settlement_lines if line.line_type == "adjustment"]
        self.assertEqual(len(adjustments), 24)
        self.assertEqual(sum(line.amount_vnd or 0 for line in adjustments), -13_600_000)
        adjustment_ids = {line.line_id for line in adjustments}
        assigned = {
            evidence_id
            for order_id in self.dataset.orders
            for evidence_id in self.index.evidence(order_id).evidence_ids
        }
        self.assertEqual(adjustment_ids & assigned, set())

    def test_non_revenue_bank_lines_are_separated(self) -> None:
        kinds = {line.description for line in self.index.non_revenue_bank_lines}
        self.assertEqual(
            kinds,
            {"TRA LAI TIEN GUI", "PHI DICH VU TAI KHOAN", "BO SUNG VON LUU DONG"},
        )
        self.assertEqual(len(self.index.non_revenue_bank_lines), 284)

    def test_unapplied_transfer_credits_are_counted(self) -> None:
        self.assertEqual(len(self.index.stats.unapplied_transfer_lines), 25)
        self.assertEqual(sum(self.index.unapplied_transfer_count.values()), 25)

    def test_mapping_errors_form_eight_pairs(self) -> None:
        self.assertEqual(len(self.index.mapping_error_orders), 16)
        orders = self.index.mapping_error_orders
        self.assertEqual(len(orders) % 2, 0)

    def test_all_links_are_merchant_scoped(self) -> None:
        for order_id, lines in self.index.lines_by_order.items():
            merchant_id = self.dataset.orders[order_id].merchant_id
            for line in lines:
                self.assertEqual(line.merchant_id, merchant_id, order_id)
        for order_id, payments in self.index.payments_by_order.items():
            merchant_id = self.dataset.orders[order_id].merchant_id
            for payment in payments:
                self.assertEqual(payment.merchant_id, merchant_id, order_id)

    def test_chargeback_and_duplicate_capture_counts(self) -> None:
        self.assertEqual(len(self.index.chargebacks_by_order), 15)
        duplicates = [
            order_id
            for order_id in self.dataset.orders
            if sum(
                1
                for payment in self.index.payments_by_order.get(order_id, ())
                if payment.status == "success"
            )
            > 1
        ]
        self.assertEqual(len(duplicates), 15)

    def test_cash_shortage_allocated_to_largest_cash_order_of_the_day(self) -> None:
        self.assertEqual(len(self.index.cash_short_by_order), 15)
        for order_id, (shortage, day) in self.index.cash_short_by_order.items():
            order = self.dataset.orders[order_id]
            self.assertEqual(order.merchant_id, day.merchant_id)
            self.assertEqual(shortage, abs(day.variance_vnd))
            candidates = [
                candidate
                for candidate in self.dataset.orders.values()
                if candidate.merchant_id == day.merchant_id
                and candidate.order_time.date() == day.business_date
                and any(
                    payment.method_code == "CASH" and payment.status == "success"
                    for payment in self.index.payments_by_order.get(candidate.order_id, ())
                )
            ]
            chosen = max(
                candidates,
                key=lambda candidate: (candidate.customer_payable_vnd or 0, candidate.order_id),
            )
            self.assertEqual(chosen.order_id, order_id)


if __name__ == "__main__":
    unittest.main()
