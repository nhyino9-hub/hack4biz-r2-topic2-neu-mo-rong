from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path

from app.application.errors import StorageUnavailableError
from app.domain.kpi import AGEING_BUCKETS, API_NON_REVENUE_KINDS
from app.persistence.consent_store import (
    VALID_CONSENT_PURPOSES,
    summarize_consent_rows,
)
from app.pii import mask_text

EVIDENCE_SOURCE = {
    "sales_orders": "OMS",
    "payments": "Payment",
    "refunds": "Refund",
    "cod_shipments": "COD",
    "settlements": "Settlement",
    "settlement_lines": "Settlement",
    "bank_statement": "BankStatement",
    "gl_journal": "GL",
    "ar_subledger": "GL",
    "ops_tickets": "Ticket",
    "cash_drawer_daily": "Settlement",
}

AGEING_ORDER = {bucket: index for index, bucket in enumerate(AGEING_BUCKETS)}
PENDING_CONSENT = {
    "representative_name": "",
    "purpose": "Chưa thu thập đồng ý chia sẻ dữ liệu trong B1",
    "status": "PENDING",
    "at": "",
}


class ReadQueries:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            f"{self.db_path.resolve().as_uri()}?mode=ro",
            uri=True,
            timeout=5.0,
        )
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _merchant_exists(connection: sqlite3.Connection, merchant_id: str) -> bool:
        row = connection.execute(
            "SELECT 1 FROM merchants WHERE merchant_id = ?", (merchant_id,)
        ).fetchone()
        return row is not None

    def ensure_ready(self) -> None:
        if not self.db_path.is_file():
            raise StorageUnavailableError(
                "output database not initialized; run `python -m app.cli run`"
            )
        try:
            self.merchant_exists("__probe__")
        except sqlite3.Error as exc:
            raise StorageUnavailableError(
                "output database not initialized or unreadable; run `python -m app.cli run`"
            ) from exc

    def merchant_exists(self, merchant_id: str) -> bool:
        with closing(self._connect()) as connection:
            return self._merchant_exists(connection, merchant_id)

    def merchants(self) -> list[dict]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT merchant_id, trade_name, business_type, channels_json "
                "FROM merchants ORDER BY merchant_id"
            ).fetchall()
        return [
            {
                "merchant_id": row["merchant_id"],
                "trade_name": row["trade_name"],
                "business_type": row["business_type"],
                "channels": json.loads(row["channels_json"]),
            }
            for row in rows
        ]

    def dashboard(self, merchant_id: str) -> dict | None:
        with closing(self._connect()) as connection:
            if not self._merchant_exists(connection, merchant_id):
                return None
            latest_row = connection.execute(
                "SELECT max(as_of_date) AS as_of_date FROM ("
                "SELECT as_of_date FROM merchant_channel_kpis WHERE merchant_id = ? "
                "UNION ALL "
                "SELECT as_of_date FROM merchant_ageing WHERE merchant_id = ? "
                "UNION ALL "
                "SELECT as_of_date FROM non_revenue_summary WHERE merchant_id = ?"
                ")",
                (merchant_id, merchant_id, merchant_id),
            ).fetchone()
            latest_as_of = latest_row["as_of_date"] if latest_row is not None else None
            if latest_as_of is None:
                channel_rows = []
                ageing_rows = []
                non_revenue_rows = []
                matched_by_channel: dict[str, int] = {}
            else:
                channel_rows = connection.execute(
                    "SELECT channel_code, orders, match_rate, gross_vnd, deductions_vnd, "
                    "effective_fee_rate, avg_settlement_days, open_discrepancies, "
                    "open_exposure_vnd "
                    "FROM merchant_channel_kpis "
                    "WHERE merchant_id = ? AND as_of_date = ? ORDER BY channel_code",
                    (merchant_id, latest_as_of),
                ).fetchall()
                latest_rule_row = connection.execute(
                    "SELECT rule_version FROM reconciliation_results "
                    "WHERE merchant_id = ? AND as_of_date = ? "
                    "ORDER BY rule_version DESC, computed_at DESC LIMIT 1",
                    (merchant_id, latest_as_of),
                ).fetchone()
                if latest_rule_row is None:
                    matched_by_channel = {}
                else:
                    matched_rows = connection.execute(
                        "SELECT channel_code, COALESCE(SUM(customer_payable_vnd), 0) AS matched_vnd "
                        "FROM reconciliation_results "
                        "WHERE merchant_id = ? AND as_of_date = ? AND rule_version = ? "
                        "AND root_cause_code = 'NONE' "
                        "GROUP BY channel_code",
                        (merchant_id, latest_as_of, latest_rule_row["rule_version"]),
                    ).fetchall()
                    matched_by_channel = {
                        row["channel_code"]: int(row["matched_vnd"])
                        for row in matched_rows
                    }
                ageing_rows = connection.execute(
                    "SELECT bucket, exposure_vnd FROM merchant_ageing "
                    "WHERE merchant_id = ? AND as_of_date = ? ORDER BY bucket",
                    (merchant_id, latest_as_of),
                ).fetchall()
                non_revenue_rows = connection.execute(
                    "SELECT kind, label, amount_vnd FROM non_revenue_summary "
                    "WHERE merchant_id = ? AND as_of_date = ? ORDER BY kind, label",
                    (merchant_id, latest_as_of),
                ).fetchall()

        channels = [
            {
                "channel_code": row["channel_code"],
                "orders": row["orders"],
                "match_rate": round(row["match_rate"], 6),
                "matched_vnd": matched_by_channel.get(row["channel_code"], 0),
                "gross_vnd": row["gross_vnd"],
                "deductions_vnd": row["deductions_vnd"],
                "effective_fee_rate": (
                    round(row["effective_fee_rate"], 6)
                    if row["effective_fee_rate"] is not None
                    else None
                ),
                "avg_settlement_days": (
                    round(row["avg_settlement_days"], 6)
                    if row["avg_settlement_days"] is not None
                    else None
                ),
                "open_discrepancies": row["open_discrepancies"],
                "open_exposure_vnd": row["open_exposure_vnd"],
            }
            for row in channel_rows
        ]
        ageing = sorted(
            (
                {"bucket": row["bucket"], "exposure_vnd": row["exposure_vnd"]}
                for row in ageing_rows
            ),
            key=lambda item: AGEING_ORDER.get(item["bucket"], len(AGEING_ORDER)),
        )
        non_revenue_credits = [
            {
                "kind": row["kind"],
                "label": row["label"],
                "amount_vnd": row["amount_vnd"],
            }
            for row in non_revenue_rows
            if row["kind"] in API_NON_REVENUE_KINDS
        ]
        return {
            "merchant_id": merchant_id,
            "channels": channels,
            "ageing": ageing,
            "non_revenue_credits": non_revenue_credits,
        }

    def orders(self, merchant_id: str) -> list[dict] | None:
        with closing(self._connect()) as connection:
            if not self._merchant_exists(connection, merchant_id):
                return None
            latest = connection.execute(
                "SELECT as_of_date, rule_version FROM reconciliation_results "
                "WHERE merchant_id = ? "
                "ORDER BY as_of_date DESC, rule_version DESC, computed_at DESC LIMIT 1",
                (merchant_id,),
            ).fetchone()
            if latest is None:
                return []
            rows = connection.execute(
                "SELECT order_id, channel_code, order_time, customer_payable_vnd, "
                "root_cause_code, priority, open_exposure_vnd, approval_level, "
                "approval_status "
                "FROM reconciliation_results "
                "WHERE merchant_id = ? AND as_of_date = ? AND rule_version = ? "
                "ORDER BY order_time, order_id",
                (merchant_id, latest["as_of_date"], latest["rule_version"]),
            ).fetchall()
        return [
            {
                "order_id": row["order_id"],
                "channel_code": row["channel_code"],
                "order_time": row["order_time"],
                "customer_payable_vnd": row["customer_payable_vnd"],
                "root_cause_code": row["root_cause_code"],
                "priority": row["priority"],
                "open_exposure_vnd": row["open_exposure_vnd"],
                "approval_level": row["approval_level"],
                "approval_status": row["approval_status"],
            }
            for row in rows
        ]

    def order(self, order_id: str) -> dict | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT * FROM reconciliation_results WHERE order_id = ? "
                "ORDER BY as_of_date DESC, rule_version DESC, computed_at DESC LIMIT 1",
                (order_id,),
            ).fetchone()
            if row is None:
                return None
            evidence_rows = connection.execute(
                "SELECT source_table, source_record_id, evidence_type, amount_vnd "
                "FROM evidence_links WHERE order_id = ? AND as_of_date = ? "
                "ORDER BY source_table, source_record_id, evidence_type",
                (order_id, row["as_of_date"]),
            ).fetchall()

        evidence: list[dict] = []
        seen: set[tuple[str, str]] = set()
        for link in evidence_rows:
            source = EVIDENCE_SOURCE.get(link["source_table"])
            if source is None:
                continue
            record_id = link["source_record_id"]
            key = (source, record_id)
            if key in seen:
                continue
            seen.add(key)
            amount = link["amount_vnd"]
            summary = (
                f"{link['evidence_type']} · {amount:,} VND"
                if amount is not None
                else link["evidence_type"]
            )
            evidence.append(
                {
                    "source": source,
                    "record_id": record_id,
                    "summary": mask_text(summary),
                }
            )

        raw_signals = row["contributing_signals_json"] if "contributing_signals_json" in row.keys() else "[]"
        try:
            contributing_signals = json.loads(raw_signals) if raw_signals else []
            if not isinstance(contributing_signals, list):
                contributing_signals = []
        except ValueError:
            contributing_signals = []

        return {
            "order_id": row["order_id"],
            "merchant_id": row["merchant_id"],
            "channel_code": row["channel_code"],
            "method_code": row["method_code"] if "method_code" in row.keys() else None,
            "order_time": row["order_time"],
            "gmv_vnd": row["gmv_vnd"],
            "seller_basis_vnd": row["seller_basis_vnd"],
            "customer_payable_vnd": row["customer_payable_vnd"],
            "fees": {
                "processing_fee_vnd": row["processing_fee_vnd"] or 0,
                "commission_vnd": row["commission_vnd"] or 0,
                "withholding_vnd": row["withholding_vnd"] or 0,
                "shipping_merchant_vnd": row["shipping_merchant_vnd"],
            },
            "contractual_net_vnd": row["contractual_net_vnd"],
            "estimated_net_vnd": row["estimated_net_vnd"] if "estimated_net_vnd" in row.keys() else None,
            "rail_assumption": bool(row["rail_assumption"]) if "rail_assumption" in row.keys() else False,
            "expected_payout_date": row["expected_payout_date"],
            "root_cause_code": row["root_cause_code"],
            "contributing_signals": contributing_signals,
            "open_exposure_vnd": row["open_exposure_vnd"],
            "approval_level": row["approval_level"],
            "changes_books": bool(row["changes_books"]),
            "owner_team": row["owner_team"],
            "evidence": evidence,
        }

    def audit_logs(self, merchant_id: str) -> list[dict] | None:
        with closing(self._connect()) as connection:
            if not self._merchant_exists(connection, merchant_id):
                return None
            rows = connection.execute(
                "SELECT at, actor, action, order_id, source_record_ids_json "
                "FROM audit_logs WHERE merchant_id = ? ORDER BY at",
                (merchant_id,),
            ).fetchall()
        return [
            {
                "at": row["at"],
                "actor": row["actor"],
                "action": row["action"],
                "order_id": row["order_id"],
                "source_record_ids": json.loads(row["source_record_ids_json"]),
            }
            for row in rows
        ]

    def consent(self, merchant_id: str) -> dict | None:
        with closing(self._connect()) as connection:
            if not self._merchant_exists(connection, merchant_id):
                return None
            rows = connection.execute(
                "SELECT representative_name, purpose, status, at "
                "FROM merchant_consents WHERE merchant_id = ? "
                "ORDER BY rowid ASC",
                (merchant_id,),
            ).fetchall()
        if not rows:
            return dict(PENDING_CONSENT)
        latest = rows[-1]
        summary = summarize_consent_rows(rows)
        if summary["system_revoked"]:
            return {
                "representative_name": latest["representative_name"],
                "purpose": latest["purpose"],
                "status": "REVOKED",
                "at": latest["at"],
            }
        active = [
            p for p in VALID_CONSENT_PURPOSES if summary["purposes"].get(p, False)
        ]
        if active:
            return {
                "representative_name": latest["representative_name"],
                "purpose": ", ".join(active),
                "status": "GRANTED",
                "at": latest["at"],
            }
        return {
            "representative_name": latest["representative_name"],
            "purpose": (
                latest["purpose"]
                if str(latest["status"] or "").upper() == "PENDING"
                else "Chưa bật mục đích đồng ý"
            ),
            "status": "PENDING",
            "at": latest["at"],
        }
