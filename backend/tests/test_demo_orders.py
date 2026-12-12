from __future__ import annotations

import unittest

from app.config import Config
from app.domain.reconciliation import ReconciliationEngine
from app.ingest.loader import DatasetLoader

DEMO_ORDERS = ("ORD-00047", "ORD-00373", "ORD-02186", "ORD-01646")


class DemoOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = Config.from_env()
        if not cls.config.sqlite_path.exists():
            raise unittest.SkipTest(f"dataset missing: {cls.config.sqlite_path}")
        dataset = DatasetLoader(cls.config).load()
        cls.engine = ReconciliationEngine(dataset, cls.config.as_of_date)
        cls.results = {order_id: cls.engine.reconcile(order_id) for order_id in DEMO_ORDERS}

    def test_ord_00047_cod_not_remitted(self) -> None:
        result = self.results["ORD-00047"]
        self.assertEqual(result.root_cause_code, "COD_NOT_REMITTED")
        self.assertEqual(result.expected_net_vnd, 418460)
        self.assertEqual(result.actual_net_vnd, 0)
        self.assertEqual(result.open_exposure_vnd, 418460)
        self.assertEqual(result.approval_level, 1)
        self.assertFalse(result.changes_books)
        self.assertEqual(result.owner_team, "carrier_ops")
        self.assertEqual(result.priority, "P2")

    def test_ord_00373_duplicate_capture(self) -> None:
        result = self.results["ORD-00373"]
        self.assertEqual(result.root_cause_code, "DUPLICATE_CAPTURE")
        self.assertEqual(result.expected_net_vnd, 922807)
        self.assertEqual(result.actual_net_vnd, 1845614)
        self.assertEqual(result.open_exposure_vnd, -922807)
        self.assertTrue(result.changes_books)
        self.assertEqual(result.approval_level, 2)
        self.assertEqual(result.owner_team, "payment_ops")
        self.assertEqual(result.priority, "P1")

    def test_ord_02186_in_transit_is_not_loss(self) -> None:
        result = self.results["ORD-02186"]
        self.assertEqual(result.root_cause_code, "IN_TRANSIT")
        self.assertEqual(result.expected_net_vnd, 120990)
        self.assertEqual(result.actual_net_vnd, 0)
        self.assertEqual(result.open_exposure_vnd, 0)
        self.assertFalse(result.is_exception)
        self.assertEqual(result.approval_level, 0)

    def test_ord_01646_cod_not_remitted_large_amount(self) -> None:
        result = self.results["ORD-01646"]
        self.assertEqual(result.root_cause_code, "COD_NOT_REMITTED")
        self.assertEqual(result.expected_net_vnd, 2483020)
        self.assertEqual(result.open_exposure_vnd, 2483020)
        self.assertEqual(result.approval_level, 2)
        self.assertEqual(result.owner_team, "carrier_ops")


if __name__ == "__main__":
    unittest.main()
