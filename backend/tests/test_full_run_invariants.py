from __future__ import annotations

import unittest

from app.config import Config
from app.domain.reconciliation import ReconciliationEngine
from app.domain.root_causes import ROOT_CAUSE_META
from app.ingest.loader import DatasetLoader

THRESHOLD = 1_000_000


class FullRunInvariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = Config.from_env()
        if not cls.config.sqlite_path.exists():
            raise unittest.SkipTest(f"dataset missing: {cls.config.sqlite_path}")
        cls.dataset = DatasetLoader(cls.config).load()
        cls.engine = ReconciliationEngine(cls.dataset, cls.config.as_of_date)
        cls.results = cls.engine.reconcile_all()

    def test_one_result_per_order_for_40_merchants(self) -> None:
        self.assertEqual(len(self.results), 2400)
        self.assertEqual(len({result.order_id for result in self.results}), 2400)
        self.assertEqual(len({result.merchant_id for result in self.results}), 40)
        self.assertEqual(
            {result.order_id for result in self.results}, set(self.dataset.orders)
        )

    def test_every_code_is_in_the_22_code_reference(self) -> None:
        codes = {result.root_cause_code for result in self.results}
        self.assertLessEqual(codes, set(ROOT_CAUSE_META))

    def test_is_exception_comes_from_the_reference(self) -> None:
        for result in self.results:
            self.assertEqual(
                result.is_exception,
                ROOT_CAUSE_META[result.root_cause_code].is_exception,
                result.order_id,
            )

    def test_approval_and_priority_rules_hold_for_every_result(self) -> None:
        for result in self.results:
            if result.root_cause_code in {"NONE", "IN_TRANSIT"}:
                self.assertEqual(result.approval_level, 0, result.order_id)
                self.assertEqual(result.priority, "NONE", result.order_id)
                continue
            expected = (
                2
                if abs(result.open_exposure_vnd) > THRESHOLD or result.changes_books
                else 1
            )
            self.assertEqual(result.approval_level, expected, result.order_id)
            self.assertIn(result.priority, {"P1", "P2", "P3"}, result.order_id)
        for code in ("DUPLICATE_CAPTURE", "CANCEL_NOT_REFUNDED"):
            rows = [result for result in self.results if result.root_cause_code == code]
            self.assertTrue(rows)
            self.assertTrue(all(row.priority == "P1" for row in rows))

    def test_none_means_actual_equals_expected(self) -> None:
        for result in self.results:
            if result.root_cause_code != "NONE":
                continue
            if result.expected_net_vnd is not None:
                self.assertEqual(result.actual_net_vnd, result.expected_net_vnd, result.order_id)
            else:
                self.assertEqual(result.actual_net_vnd, 0, result.order_id)

    def test_in_transit_has_zero_exposure_and_is_not_an_exception(self) -> None:
        rows = [result for result in self.results if result.root_cause_code == "IN_TRANSIT"]
        self.assertTrue(rows)
        for result in rows:
            self.assertEqual(result.open_exposure_vnd, 0)
            self.assertFalse(result.is_exception)
            self.assertEqual(result.approval_level, 0)

    def test_rerun_is_deterministic(self) -> None:
        first = {result.order_id: result for result in self.results}
        for order_id in ("ORD-00047", "ORD-00373", "ORD-02186", "ORD-01646"):
            again = self.engine.reconcile(order_id)
            self.assertEqual(again.root_cause_code, first[order_id].root_cause_code)
            self.assertEqual(again.open_exposure_vnd, first[order_id].open_exposure_vnd)
            self.assertEqual(again.approval_level, first[order_id].approval_level)


if __name__ == "__main__":
    unittest.main()
