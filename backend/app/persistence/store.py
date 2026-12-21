from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.application.ports import PersistMeta, PersistStats
from app.domain.joins import OrderEvidence
from app.domain.kpi import KpiBundle
from app.domain.reconciliation import ReconciledOrder
from app.persistence.migrations import (
    ensure_write_schema,
    seed_demo_actors,
    seed_demo_roles,
)

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


class ReconciliationStore:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path, timeout=5.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    def initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = self._connect()
        try:
            connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
            ensure_write_schema(connection)
            connection.commit()
        finally:
            connection.close()

    def persist(
        self,
        dataset,
        engine,
        results: list[ReconciledOrder],
        bundle: KpiBundle,
        meta: PersistMeta,
    ) -> PersistStats:
        computed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        batch_id = f"{meta.dataset_hash}:{meta.as_of_date.isoformat()}"
        as_of = meta.as_of_date.isoformat()

        result_rows: list[tuple] = []
        link_rows: list[tuple] = []
        for result in results:
            evidence = engine.index.evidence(result.order_id)
            link_rows.extend(
                self._evidence_rows(result, evidence, engine, meta.as_of_date)
            )
        proposal_rows: list[tuple] = []
        kpi_rows = [self._kpi_row(row) for row in bundle.channels]
        ageing_rows = [self._ageing_row(row) for row in bundle.ageing]
        non_revenue_rows = [
            self._non_revenue_row(row)
            for row in (*bundle.non_revenue, *bundle.adjustments)
        ]

        connection = self._connect()
        try:
            with connection:
                ensure_write_schema(connection)
                existing_result_statuses = {
                    row["order_id"]: row["approval_status"]
                    for row in connection.execute(
                        "SELECT order_id, approval_status FROM reconciliation_results "
                        "WHERE as_of_date = ? AND rule_version = ? "
                        "AND approval_status NOT IN ('NONE', 'PROPOSED')",
                        (as_of, meta.rule_version),
                    ).fetchall()
                }
                existing_proposals = {
                    row["action_id"]: row
                    for row in connection.execute(
                        "SELECT action_id, status, submitted_by_actor_id, submitted_at, "
                        "decided_at, rejection_reason, version, stale, stale_at, "
                        "superseded_by_action_id "
                        "FROM action_proposals "
                        "WHERE as_of_date = ? AND rule_version = ?",
                        (as_of, meta.rule_version),
                    ).fetchall()
                }
                result_rows = [
                    self._result_row(
                        result,
                        meta,
                        computed_at,
                        existing_result_statuses.get(result.order_id),
                    )
                    for result in results
                ]
                proposal_rows = [
                    self._proposal_row(
                        result,
                        meta,
                        computed_at,
                        existing_proposals.get(
                            f"{result.order_id}:{meta.rule_version}:{as_of}"
                        ),
                    )
                    for result in results
                    if result.is_exception
                ]

                self._upsert_merchants(connection, dataset)
                seed_demo_actors(connection)
                seed_demo_roles(connection)
                connection.execute(
                    "INSERT OR REPLACE INTO import_batches "
                    "(batch_id, dataset_hash, as_of_date, imported_at, row_counts_json, status) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        batch_id,
                        meta.dataset_hash,
                        as_of,
                        computed_at,
                        json.dumps(dict(dataset.counts), sort_keys=True),
                        "completed",
                    ),
                )
                connection.execute(
                    "DELETE FROM reconciliation_results WHERE as_of_date = ? AND rule_version = ?",
                    (as_of, meta.rule_version),
                )
                connection.execute(
                    "DELETE FROM evidence_links WHERE as_of_date = ?", (as_of,)
                )
                connection.execute(
                    "DELETE FROM action_proposals WHERE as_of_date = ? AND rule_version = ?",
                    (as_of, meta.rule_version),
                )
                connection.execute(
                    "DELETE FROM merchant_channel_kpis WHERE as_of_date = ?", (as_of,)
                )
                connection.execute(
                    "DELETE FROM merchant_ageing WHERE as_of_date = ?", (as_of,)
                )
                connection.execute(
                    "DELETE FROM non_revenue_summary WHERE as_of_date = ?", (as_of,)
                )

                connection.executemany(
                    "INSERT INTO reconciliation_results ("
                    "order_id, merchant_id, channel_code, provider_code, method_code, "
                    "rail_code, contract_id, order_time, gmv_vnd, seller_basis_vnd, "
                    "customer_payable_vnd, processing_fee_vnd, commission_vnd, "
                    "withholding_vnd, shipping_merchant_vnd, contractual_net_vnd, "
                    "estimated_net_vnd, rail_assumption, expected_payout_date, "
                    "actual_net_vnd, open_exposure_vnd, root_cause_code, is_exception, "
                    "priority, owner_team, approval_level, approval_status, changes_books, "
                    "evidence_json, contributing_signals_json, rule_version, "
                    "contract_version, as_of_date, computed_at) VALUES ("
                    "?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, "
                    "?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    result_rows,
                )
                connection.executemany(
                    "INSERT OR IGNORE INTO evidence_links VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    link_rows,
                )
                connection.executemany(
                    "INSERT INTO action_proposals ("
                    "action_id, order_id, merchant_id, root_cause_code, amount_vnd, "
                    "owner_team, approval_level, changes_books, status, evidence_json, "
                    "created_at, rule_version, as_of_date, submitted_by_actor_id, "
                    "submitted_at, decided_at, rejection_reason, version, stale, "
                    "stale_at, superseded_by_action_id) VALUES ("
                    "?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    proposal_rows,
                )
                connection.execute(
                    "UPDATE action_proposals SET stale = 1, stale_at = ? "
                    "WHERE status IN ('PROPOSED', 'PENDING_APPROVAL') "
                    "AND NOT (as_of_date = ? AND rule_version = ?)",
                    (computed_at, as_of, meta.rule_version),
                )
                for result in results:
                    if not result.is_exception:
                        continue
                    new_action_id = f"{result.order_id}:{meta.rule_version}:{as_of}"
                    connection.execute(
                        "UPDATE action_proposals SET superseded_by_action_id = ? "
                        "WHERE order_id = ? "
                        "AND status IN ('PROPOSED', 'PENDING_APPROVAL') "
                        "AND NOT (as_of_date = ? AND rule_version = ?)",
                        (new_action_id, result.order_id, as_of, meta.rule_version),
                    )
                connection.executemany(
                    "INSERT INTO merchant_channel_kpis VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    kpi_rows,
                )
                connection.executemany(
                    "INSERT INTO merchant_ageing VALUES (?, ?, ?, ?, ?)", ageing_rows
                )
                connection.executemany(
                    "INSERT INTO non_revenue_summary VALUES (?, ?, ?, ?, ?)",
                    non_revenue_rows,
                )
        finally:
            connection.close()

        return PersistStats(
            batch_id=batch_id,
            computed_at=computed_at,
            results=len(result_rows),
            evidence_links=len(link_rows),
            proposals=len(proposal_rows),
            kpi_rows=len(kpi_rows),
            ageing_rows=len(ageing_rows),
            non_revenue_rows=len(non_revenue_rows),
        )

    @staticmethod
    def _upsert_merchants(connection: sqlite3.Connection, dataset) -> None:
        rows = [
            (
                merchant.merchant_id,
                merchant.trade_name,
                merchant.business_type,
                json.dumps(list(merchant.channels)),
            )
            for merchant in dataset.merchants.values()
        ]
        connection.executemany(
            "INSERT OR REPLACE INTO merchants "
            "(merchant_id, trade_name, business_type, channels_json) VALUES (?, ?, ?, ?)",
            rows,
        )

    @staticmethod
    def _result_row(
        result: ReconciledOrder,
        meta: PersistMeta,
        computed_at: str,
        preserved_status: str | None = None,
    ) -> tuple:
        default_status = "PROPOSED" if result.is_exception else "NONE"
        approval_status = (
            preserved_status
            if preserved_status is not None and result.is_exception
            else default_status
        )
        return (
            result.order_id,
            result.merchant_id,
            result.channel_code,
            result.provider_code,
            result.method_code,
            result.rail_code,
            result.contract_id,
            result.order_time.isoformat(),
            result.gmv_vnd,
            result.seller_basis_vnd,
            result.customer_payable_vnd,
            result.processing_fee_vnd,
            result.commission_vnd,
            result.withholding_vnd,
            result.shipping_merchant_vnd,
            result.contractual_net_vnd,
            result.estimated_net_vnd,
            int(result.rail_assumption),
            result.expected_payout_date.isoformat()
            if result.expected_payout_date is not None
            else None,
            result.actual_net_vnd,
            result.open_exposure_vnd,
            result.root_cause_code,
            int(result.is_exception),
            result.priority,
            result.owner_team,
            result.approval_level,
            approval_status,
            int(result.changes_books),
            json.dumps(list(result.evidence_ids)),
            json.dumps(list(result.contributing_signals)),
            meta.rule_version,
            meta.contract_version,
            meta.as_of_date.isoformat(),
            computed_at,
        )

    @staticmethod
    def _evidence_rows(
        result: ReconciledOrder,
        evidence: OrderEvidence,
        engine,
        as_of_date: date,
    ) -> list[tuple]:
        as_of = as_of_date.isoformat()
        collected: dict[tuple[str, str, str], tuple] = {}

        def add(
            source_table: str,
            record_id: str,
            evidence_type: str,
            amount: int | None,
            match_method: str,
        ) -> None:
            key = (source_table, record_id, evidence_type)
            if key in collected:
                return
            collected[key] = (
                result.order_id,
                result.merchant_id,
                source_table,
                record_id,
                evidence_type,
                amount,
                match_method,
                as_of,
            )

        add(
            "sales_orders",
            result.order_id,
            "order",
            result.customer_payable_vnd,
            "primary_key",
        )
        for payment in evidence.payments:
            amount = payment.net_vnd if payment.net_vnd is not None else payment.amount_vnd
            method = (
                "provider_txn"
                if payment.provider_txn_id
                else ("channel_ref" if payment.provider_order_ref.strip() else "order_id")
            )
            add("payments", payment.payment_id, "payment", amount, method)
        for line in (*evidence.settlement_lines, *evidence.unconfirmed_settlement_lines):
            method = "provider_txn" if line.provider_txn_id else "channel_ref"
            add("settlement_lines", line.line_id, "settlement_line", line.amount_vnd, method)
            settlement = engine.dataset.settlements.get(line.settlement_id)
            if settlement is None:
                continue
            add(
                "settlements",
                settlement.settlement_id,
                "settlement",
                settlement.net_vnd,
                "bank_reference",
            )
            e2e = settlement.bank_reference.strip()
            bank_id = engine.index.bank_line_by_e2e.get(
                (settlement.merchant_id, e2e)
            )
            if bank_id:
                add(
                    "bank_statement",
                    bank_id,
                    "bank_credit",
                    engine.index.bank_amount_by_e2e.get(
                        (settlement.merchant_id, e2e)
                    ),
                    "end_to_end_id",
                )
        for refund in evidence.refunds:
            add("refunds", refund.refund_id, "refund", refund.amount_vnd, "order_id")
        if evidence.cod is not None:
            add(
                "cod_shipments",
                evidence.cod.shipment_id,
                "cod",
                evidence.cod.cod_amount_vnd,
                "order_id",
            )
        if evidence.ar is not None:
            add("ar_subledger", evidence.ar.order_id, "ar", evidence.ar.open_ar_vnd, "order_id")
        for line in evidence.bank_lines:
            add(
                "bank_statement",
                line.statement_line_id,
                "bank_debit",
                line.amount_vnd,
                "chargeback_ref",
            )
        if evidence.cash_day is not None:
            add(
                "cash_drawer_daily",
                f"{evidence.cash_day.merchant_id}:{evidence.cash_day.business_date}",
                "cash_drawer",
                evidence.cash_day.variance_vnd,
                "merchant_date",
            )
        for ticket in evidence.tickets:
            add("ops_tickets", ticket.ticket_id, "ticket", ticket.amount_claimed_vnd, "order_id")
        for line in evidence.gl_lines:
            add(
                "gl_journal",
                f"{line.journal_id}:{line.line_no}",
                "gl",
                line.debit_vnd - line.credit_vnd,
                "order_id",
            )
        return list(collected.values())

    @staticmethod
    def _proposal_row(
        result: ReconciledOrder,
        meta: PersistMeta,
        computed_at: str,
        existing: sqlite3.Row | None = None,
    ) -> tuple:
        action_id = f"{result.order_id}:{meta.rule_version}:{meta.as_of_date.isoformat()}"
        if existing is None:
            status = "PROPOSED"
            submitted_by = None
            submitted_at = None
            decided_at = None
            rejection_reason = None
            version = 1
            stale = 0
            stale_at = None
            superseded_by = None
        else:
            status = existing["status"]
            submitted_by = existing["submitted_by_actor_id"]
            submitted_at = existing["submitted_at"]
            decided_at = existing["decided_at"]
            rejection_reason = existing["rejection_reason"]
            version = existing["version"]
            stale = existing["stale"]
            stale_at = existing["stale_at"]
            superseded_by = existing["superseded_by_action_id"]
        return (
            action_id,
            result.order_id,
            result.merchant_id,
            result.root_cause_code,
            result.open_exposure_vnd,
            result.owner_team,
            result.approval_level,
            int(result.changes_books),
            status,
            json.dumps(list(result.evidence_ids)),
            computed_at,
            meta.rule_version,
            meta.as_of_date.isoformat(),
            submitted_by,
            submitted_at,
            decided_at,
            rejection_reason,
            version,
            stale,
            stale_at,
            superseded_by,
        )

    @staticmethod
    def _kpi_row(row) -> tuple:
        return (
            row.merchant_id,
            row.channel_code,
            row.orders,
            row.matched_orders,
            row.in_transit_orders,
            row.match_rate,
            row.gross_vnd,
            row.deductions_vnd,
            row.effective_fee_rate,
            row.avg_settlement_days,
            row.open_discrepancies,
            row.open_exposure_vnd,
            row.positive_exposure_vnd,
            row.negative_exposure_vnd,
            row.as_of_date.isoformat(),
        )

    @staticmethod
    def _ageing_row(row) -> tuple:
        return (
            row.merchant_id,
            row.bucket,
            row.exposure_vnd,
            row.order_count,
            row.as_of_date.isoformat(),
        )

    @staticmethod
    def _non_revenue_row(row) -> tuple:
        return (
            row.merchant_id,
            row.kind,
            row.label,
            row.amount_vnd,
            row.as_of_date.isoformat(),
        )
