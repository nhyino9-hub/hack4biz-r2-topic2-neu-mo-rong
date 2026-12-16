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


class SyntheticLoaderAndQuarantineTests(unittest.TestCase):
    def test_quarantine_blocking_and_cli_exit_code_2(self) -> None:
        import tempfile
        from datetime import date
        from pathlib import Path
        from unittest.mock import patch

        from app.cli import main as cli_main
        from app.config import load_timezone
        from app.ingest.loader import DatasetError
        from app.ingest.quarantine import CRITICAL_TABLES, QuarantineReport

        report = QuarantineReport()
        report.add("ops_tickets", "T1", "amount", "bad", "x")
        self.assertFalse(report.is_blocking)
        for critical in ("sales_orders", "bank_statement", "merchant_provider_contracts", "cod_shipments", "refunds"):
            self.assertIn(critical, CRITICAL_TABLES)
        report.add("bank_statement", "B1", "amount_vnd", "expected int", "12.5")
        self.assertTrue(report.is_blocking)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db_path = root / "data" / "revenue_assurance.sqlite"
            db_path.parent.mkdir(parents=True)
            con = sqlite3.connect(db_path)
            try:
                for table in TABLES:
                    if table == "sales_orders":
                        con.execute('CREATE TABLE "sales_orders" (order_id TEXT, merchant_id TEXT, channel_code TEXT, order_time TEXT, gmv_vnd TEXT)')
                        con.execute("INSERT INTO sales_orders VALUES ('ORD-1', 'M1', 'WEB', '2026-10-01T10:00:00+07:00', '12.5')")
                    else:
                        con.execute(f'CREATE TABLE "{table}" (id TEXT)')
                con.commit()
            finally:
                con.close()

            cfg = Config(root, root / "out.sqlite", date(2026, 12, 2), load_timezone("Asia/Ho_Chi_Minh"))
            loader = DatasetLoader(cfg)
            q = QuarantineReport()
            counts, tables = loader._load_tables(q)
            self.assertEqual(counts["sales_orders"], 1)
            self.assertEqual(tables["sales_orders"], ())
            self.assertTrue(q.is_blocking)

            with self.assertRaises(DatasetError):
                loader._validate_counts(counts)

            with patch("app.cli.Config.from_env", return_value=cfg), patch(
                "app.ingest.loader.DatasetLoader._validate_counts", return_value=None
            ):
                exit_code = cli_main(["check-dataset"])
                self.assertEqual(exit_code, 2)


if __name__ == "__main__":
    unittest.main()
