from __future__ import annotations

import io
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

from app.cli import _print_quarantine
from app.ingest.quarantine import QuarantineReport
from app.persistence.queries import ReadQueries
from app.persistence.store import ReconciliationStore
from app.pii import mask_account, mask_phone, mask_text


class PiiMaskingTests(unittest.TestCase):
    def test_mask_contiguous_and_formatted_vietnamese_phones(self) -> None:
        self.assertEqual(mask_phone("0912345678"), "09******78")
        self.assertEqual(mask_phone("+84912345678"), "+8********78")
        self.assertEqual(mask_phone("84912345678"), "84*******78")
        self.assertEqual(mask_phone("tel: 091 234 5678"), "tel: 09********78")
        self.assertEqual(mask_phone("tel: 091-234-5678"), "tel: 09********78")
        self.assertEqual(mask_phone("tel: +84 91.234.5678"), "tel: +8***********78")

    def test_mask_account_numbers(self) -> None:
        self.assertEqual(mask_account("acct 123456789012"), "acct 12********12")
        self.assertEqual(mask_account("amount 500,000 VND"), "amount 500,000 VND")

    def test_mask_text_combines_phone_and_account(self) -> None:
        masked = mask_text("call 090 123 4567 acct 9876543210")
        self.assertNotIn("090 123 4567", masked)
        self.assertNotIn("9876543210", masked)

    def test_print_quarantine_masks_raw_values(self) -> None:
        report = QuarantineReport()
        report.add("sales_orders", "ORD-1", "raw", "bad", "091-234-5678 / 123456789012")
        buf = io.StringIO()
        with redirect_stdout(buf):
            _print_quarantine(SimpleNamespace(quarantine=report))
        output = buf.getvalue()
        self.assertNotIn("091-234-5678", output)
        self.assertNotIn("123456789012", output)

    def test_read_queries_order_masks_evidence_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "out.sqlite"
            store = ReconciliationStore(db)
            store.initialize()
            con = sqlite3.connect(db)
            try:
                con.execute(
                    "INSERT INTO reconciliation_results VALUES ("
                    "'ORD-1','MCH-1','WEB','VNPAY','QR','QR','CTR-1','2026-10-01T10:00:00+07:00',"
                    "100000,100000,100000,1000,0,0,0,99000,NULL,0,'2026-10-02',99000,0,'NONE',0,'NONE','',0,'NONE',0,'[]','[]','b1-1','0.1','2026-12-02','2026-12-02T00:00:00+00:00')"
                )
                con.execute(
                    "INSERT INTO evidence_links VALUES ("
                    "'ORD-1','MCH-1','ops_tickets','TKT-1','phone 091 234 5678',NULL,'order_id','2026-12-02')"
                )
                con.commit()
            finally:
                con.close()
            order = ReadQueries(db).order("ORD-1")
            self.assertIsNotNone(order)
            summary = order["evidence"][0]["summary"]
            self.assertNotIn("091 234 5678", summary)


if __name__ == "__main__":
    unittest.main()
