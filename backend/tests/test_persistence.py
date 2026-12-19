from __future__ import annotations

import sqlite3
import unittest

from app.domain.root_causes import ROOT_CAUSE_META
from app.pipeline import run_pipeline

try:
    from tests.pipeline_support import get_pipeline
except ImportError:
    from pipeline_support import get_pipeline

THRESHOLD = 1_000_000


def _scalar(connection: sqlite3.Connection, sql: str, params: tuple = ()):
    return connection.execute(sql, params).fetchone()[0]


def _snapshot(db_path) -> dict:
    connection = sqlite3.connect(db_path)
    try:
        return {
            "results": _scalar(connection, "SELECT count(*) FROM reconciliation_results"),
            "orders": _scalar(
                connection, "SELECT count(DISTINCT order_id) FROM reconciliation_results"
            ),
            "merchants": _scalar(
                connection,
                "SELECT count(DISTINCT merchant_id) FROM reconciliation_results",
            ),
            "evidence": _scalar(connection, "SELECT count(*) FROM evidence_links"),
            "proposals": _scalar(connection, "SELECT count(*) FROM action_proposals"),
            "kpi": _scalar(connection, "SELECT count(*) FROM merchant_channel_kpis"),
            "ageing": _scalar(connection, "SELECT count(*) FROM merchant_ageing"),
            "non_revenue": _scalar(connection, "SELECT count(*) FROM non_revenue_summary"),
            "batches": _scalar(connection, "SELECT count(*) FROM import_batches"),
            "sum_exposure": _scalar(
                connection, "SELECT sum(open_exposure_vnd) FROM reconciliation_results"
            ),
            "sum_kpi_orders": _scalar(
                connection, "SELECT sum(orders) FROM merchant_channel_kpis"
            ),
            "sum_kpi_gross": _scalar(
                connection, "SELECT sum(gross_vnd) FROM merchant_channel_kpis"
            ),
            "sum_kpi_exposure": _scalar(
                connection, "SELECT sum(open_exposure_vnd) FROM merchant_channel_kpis"
            ),
            "sum_ageing": _scalar(
                connection, "SELECT sum(exposure_vnd) FROM merchant_ageing"
            ),
        }
    finally:
        connection.close()


class PersistenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.outcome = get_pipeline()
        cls.db = cls.outcome.config.output_db

    def test_exactly_2400_results_for_40_merchants(self) -> None:
        connection = sqlite3.connect(self.db)
        try:
            self.assertEqual(
                _scalar(connection, "SELECT count(*) FROM reconciliation_results"), 2400
            )
            self.assertEqual(
                _scalar(connection, "SELECT count(DISTINCT order_id) FROM reconciliation_results"),
                2400,
            )
            self.assertEqual(
                _scalar(connection, "SELECT count(DISTINCT merchant_id) FROM reconciliation_results"),
                40,
            )
        finally:
            connection.close()

    def test_one_result_per_order_under_rule_key(self) -> None:
        connection = sqlite3.connect(self.db)
        try:
            duplicates = connection.execute(
                "SELECT order_id, count(*) FROM reconciliation_results "
                "GROUP BY order_id, rule_version, as_of_date HAVING count(*) > 1"
            ).fetchall()
        finally:
            connection.close()
        self.assertEqual(duplicates, [])

    def test_evidence_proposals_and_dimensions_are_persisted(self) -> None:
        connection = sqlite3.connect(self.db)
        try:
            evidence = _scalar(connection, "SELECT count(*) FROM evidence_links")
            proposals = _scalar(connection, "SELECT count(*) FROM action_proposals")
            exceptions = _scalar(
                connection, "SELECT sum(is_exception) FROM reconciliation_results"
            )
            merchants = _scalar(connection, "SELECT count(*) FROM merchants")
            batches = _scalar(connection, "SELECT count(*) FROM import_batches")
        finally:
            connection.close()
        self.assertGreater(evidence, 0)
        self.assertEqual(proposals, exceptions)
        self.assertEqual(merchants, 40)
        self.assertEqual(batches, 1)

    def test_approval_status_matches_exception_flag(self) -> None:
        connection = sqlite3.connect(self.db)
        try:
            rows = connection.execute(
                "SELECT is_exception, approval_status FROM reconciliation_results"
            ).fetchall()
        finally:
            connection.close()
        for is_exception, status in rows:
            self.assertEqual(status, "PROPOSED" if is_exception else "NONE")

    def test_output_database_is_separate_from_source_and_has_only_app_tables(self) -> None:
        self.assertNotEqual(self.outcome.config.output_db, self.outcome.config.sqlite_path)
        connection = sqlite3.connect(self.db)
        try:
            names = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
        finally:
            connection.close()
        for source_table in ("sales_orders", "payments", "settlement_lines", "bank_statement"):
            self.assertNotIn(source_table, names)
        for app_table in (
            "import_batches",
            "reconciliation_results",
            "evidence_links",
            "merchant_channel_kpis",
            "merchant_ageing",
            "non_revenue_summary",
            "action_proposals",
            "proposal_decisions",
            "demo_actors",
            "idempotency_keys",
            "wait_confirmations",
            "audit_logs",
            "merchant_consents",
            "ai_analyses",
        ):
            self.assertIn(app_table, names)

    def test_rerun_is_idempotent(self) -> None:
        before = _snapshot(self.db)
        second = run_pipeline(self.outcome.config)
        after = _snapshot(self.db)
        self.assertEqual(before, after)
        self.assertEqual(second.stats.results, 2400)
        self.assertEqual(second.stats.proposals, before["proposals"])
        self.assertEqual(second.stats.evidence_links, before["evidence"])

    def test_persisted_rows_keep_root_cause_and_approval_rules(self) -> None:
        connection = sqlite3.connect(self.db)
        try:
            rows = connection.execute(
                "SELECT order_id, root_cause_code, is_exception, priority, "
                "open_exposure_vnd, changes_books, approval_level FROM reconciliation_results"
            ).fetchall()
        finally:
            connection.close()
        self.assertEqual(len(rows), 2400)
        for (
            order_id,
            code,
            is_exception,
            priority,
            exposure,
            changes_books,
            approval_level,
        ) in rows:
            self.assertIn(code, ROOT_CAUSE_META, order_id)
            self.assertEqual(bool(is_exception), ROOT_CAUSE_META[code].is_exception, order_id)
            if code in {"NONE", "IN_TRANSIT"}:
                self.assertEqual(approval_level, 0, order_id)
                self.assertEqual(priority, "NONE", order_id)
                continue
            expected = (
                2 if abs(exposure) > THRESHOLD or changes_books else 1
            )
            self.assertEqual(approval_level, expected, order_id)
            self.assertIn(priority, {"P1", "P2", "P3"}, order_id)



if __name__ == "__main__":
    unittest.main()
