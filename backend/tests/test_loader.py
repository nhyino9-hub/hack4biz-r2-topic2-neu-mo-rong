from __future__ import annotations

import sqlite3
import unittest

from app.config import Config
from app.ingest.loader import EXPECTED_COUNTS, TABLES, DatasetLoader, open_readonly


class LoaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = Config.from_env()
        if not cls.config.sqlite_path.exists():
            raise unittest.SkipTest(f"dataset missing: {cls.config.sqlite_path}")
        cls.dataset = DatasetLoader(cls.config).load()

    def test_all_18_tables_loaded(self) -> None:
        self.assertEqual(len(self.dataset.counts), 18)
        self.assertEqual(set(self.dataset.counts), set(TABLES))
        for table, expected in EXPECTED_COUNTS.items():
            self.assertEqual(self.dataset.counts[table], expected, table)

    def test_identity_counts(self) -> None:
        self.assertEqual(len(self.dataset.merchants), 40)
        self.assertEqual(len(self.dataset.orders), 2400)
        self.assertEqual(len(self.dataset.practice), 50)

    def test_no_blocking_quarantine(self) -> None:
        self.assertFalse(self.dataset.quarantine.is_blocking)
        self.assertEqual(self.dataset.quarantine.critical_count, 0)

    def test_values_are_typed(self) -> None:
        order = self.dataset.orders["ORD-00047"]
        self.assertIsInstance(order.gmv_vnd, int)
        self.assertIsInstance(order.order_time.year, int)
        contract = self.dataset.contracts[0]
        self.assertIsInstance(contract.percent_bps, int)
        self.assertEqual(contract.effective_to, None)
        self.assertTrue(any(payment.completed_at is None for payment in self.dataset.payments))

    def test_sqlite_is_read_only(self) -> None:
        con = open_readonly(self.config.sqlite_path)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                con.execute("insert into merchants(merchant_id) values ('MCH-TEST')")
        finally:
            con.close()

    def test_manifest_notes_have_no_mismatch(self) -> None:
        joined = " ".join(self.dataset.manifest_notes)
        self.assertIn("sha256 matches", joined)
        self.assertNotIn("mismatch", joined)


if __name__ == "__main__":
    unittest.main()
