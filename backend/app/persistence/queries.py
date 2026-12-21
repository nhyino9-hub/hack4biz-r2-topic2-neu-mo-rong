from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from app.application.errors import StorageUnavailableError
from app.domain.channel_scoring import channel_is_intermediary
from app.domain.kpi import AGEING_BUCKETS, API_NON_REVENUE_KINDS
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
CONSENT_PURPOSES = ("vpbank_sharing", "ai_explanation")
CONSENT_COLUMNS = {"merchant_id", "purpose", "granted", "updated_by", "updated_at"}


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
            else:
                channel_rows = connection.execute(
                    "SELECT channel_code, orders, match_rate, gross_vnd, deductions_vnd, "
                    "effective_fee_rate, avg_settlement_days, open_discrepancies, "
                    "open_exposure_vnd "
                    "FROM merchant_channel_kpis "
                    "WHERE merchant_id = ? AND as_of_date = ? ORDER BY channel_code",
                    (merchant_id, latest_as_of),
                ).fetchall()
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

        return {
            "order_id": row["order_id"],
            "merchant_id": row["merchant_id"],
            "channel_code": row["channel_code"],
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
            "expected_payout_date": row["expected_payout_date"],
            "root_cause_code": row["root_cause_code"],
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

    @staticmethod
    def _table_columns(
        connection: sqlite3.Connection, table: str
    ) -> set[str]:
        table_exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
            (table,),
        ).fetchone()
        if table_exists is None:
            return set()
        return {
            row[1]
            for row in connection.execute(f"PRAGMA table_info({table})").fetchall()
        }

    @staticmethod
    def _debt_age_by_channel(
        connection: sqlite3.Connection,
        merchant_id: str,
        as_of: str | None,
        columns: set[str],
    ) -> dict[str, float] | None:
        required = {
            "channel_code",
            "open_exposure_vnd",
            "expected_payout_date",
            "as_of_date",
        }
        if not required.issubset(columns):
            return None
        if as_of is None:
            return None
        try:
            as_of_date = date.fromisoformat(str(as_of)[:10])
        except ValueError:
            return None
        where = "merchant_id = ? AND as_of_date = ?"
        params: list[object] = [merchant_id, as_of]
        if "rule_version" in columns:
            latest_rule = connection.execute(
                "SELECT max(rule_version) FROM reconciliation_results "
                "WHERE merchant_id = ? AND as_of_date = ?",
                (merchant_id, as_of),
            ).fetchone()
            if latest_rule is not None and latest_rule[0] is not None:
                where += " AND rule_version = ?"
                params.append(latest_rule[0])
        rows = connection.execute(
            "SELECT channel_code, open_exposure_vnd, expected_payout_date "
            f"FROM reconciliation_results WHERE {where}",
            params,
        ).fetchall()
        if not rows:
            return None
        weighted: dict[str, list[int]] = {}
        for row in rows:
            exposure = row["open_exposure_vnd"]
            expected = row["expected_payout_date"]
            if exposure is None or int(exposure) <= 0 or not expected:
                continue
            try:
                expected_date = date.fromisoformat(str(expected)[:10])
            except ValueError:
                continue
            days = (as_of_date - expected_date).days
            if days <= 0:
                continue
            cell = weighted.setdefault(row["channel_code"], [0, 0])
            cell[0] += days * int(exposure)
            cell[1] += int(exposure)
        return {
            code: (values[0] / values[1] if values[1] else 0.0)
            for code, values in weighted.items()
        }

    def channel_inputs(self, merchant_id: str) -> dict | None:
        with closing(self._connect()) as connection:
            if not self._merchant_exists(connection, merchant_id):
                return None
            kpi_columns = self._table_columns(connection, "merchant_channel_kpis")
            result_columns = self._table_columns(
                connection, "reconciliation_results"
            )
            latest_kpi = None
            if kpi_columns:
                row = connection.execute(
                    "SELECT max(as_of_date) FROM merchant_channel_kpis "
                    "WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                latest_kpi = row[0] if row is not None else None
            latest_result = None
            if "as_of_date" in result_columns:
                row = connection.execute(
                    "SELECT max(as_of_date) FROM reconciliation_results "
                    "WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                latest_result = row[0] if row is not None else None
            latest_as_of = latest_kpi or latest_result

            channel_rows: list[dict] = []
            if kpi_columns and latest_kpi is not None:
                rate_column = next(
                    (
                        candidate
                        for candidate in ("contract_fee_rate", "contract_rate")
                        if candidate in kpi_columns
                    ),
                    None,
                )
                rate_sql = (
                    f", {rate_column} AS contract_fee_rate"
                    if rate_column
                    else ", NULL AS contract_fee_rate"
                )
                rows = connection.execute(
                    "SELECT channel_code, orders, match_rate, gross_vnd, "
                    "deductions_vnd, effective_fee_rate, avg_settlement_days, "
                    "open_exposure_vnd"
                    + rate_sql
                    + " FROM merchant_channel_kpis "
                    "WHERE merchant_id = ? AND as_of_date = ? "
                    "ORDER BY channel_code",
                    (merchant_id, latest_kpi),
                ).fetchall()
                for row in rows:
                    channel_rows.append(
                        {
                            "channel_code": row["channel_code"],
                            "orders": row["orders"],
                            "match_rate": round(row["match_rate"], 6),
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
                            "open_exposure_vnd": row["open_exposure_vnd"],
                            "contract_fee_rate": row["contract_fee_rate"],
                            "as_of": latest_kpi,
                        }
                    )

            debt_as_of = latest_result or latest_as_of
            debt_map = self._debt_age_by_channel(
                connection,
                merchant_id,
                debt_as_of,
                result_columns,
            )

        classifications = {
            row["channel_code"]: channel_is_intermediary(row["channel_code"])
            for row in channel_rows
        }
        share: float | None
        if any(value is None for value in classifications.values()):
            share = None
        else:
            total_gross = sum(int(row["gross_vnd"] or 0) for row in channel_rows)
            intermediary_gross = sum(
                int(row["gross_vnd"] or 0)
                for row in channel_rows
                if classifications[row["channel_code"]]
            )
            share = (
                round(intermediary_gross / total_gross, 6)
                if total_gross > 0
                else None
            )

        for row in channel_rows:
            if debt_map is None:
                row["debt_age"] = {
                    "status": "missing",
                    "value": None,
                    "source": None,
                    "as_of": None,
                }
            else:
                row["debt_age"] = {
                    "status": "derived",
                    "value": round(debt_map.get(row["channel_code"], 0.0), 6),
                    "source": "reconciliation_results",
                    "as_of": debt_as_of,
                }
            row["third_party_share"] = share
            row["third_party_source"] = (
                "merchant_channel_kpis" if share is not None else None
            )
            row["third_party_as_of"] = (
                latest_as_of if share is not None else None
            )

        return {
            "merchant_id": merchant_id,
            "as_of": latest_as_of,
            "channels": channel_rows,
        }

    def cashflow_inputs(self, merchant_id: str) -> dict | None:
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
                return {
                    "merchant_id": merchant_id,
                    "base_as_of": None,
                    "rows": [],
                }
            result_rows = connection.execute(
                "SELECT order_id, channel_code, customer_payable_vnd, "
                "contractual_net_vnd, estimated_net_vnd, expected_payout_date, "
                "actual_net_vnd, open_exposure_vnd, root_cause_code, is_exception "
                "FROM reconciliation_results "
                "WHERE merchant_id = ? AND as_of_date = ? AND rule_version = ? "
                "ORDER BY order_id",
                (merchant_id, latest["as_of_date"], latest["rule_version"]),
            ).fetchall()
        return {
            "merchant_id": merchant_id,
            "base_as_of": latest["as_of_date"],
            "rows": [
                {
                    "order_id": row["order_id"],
                    "channel_code": row["channel_code"],
                    "customer_payable_vnd": row["customer_payable_vnd"],
                    "contractual_net_vnd": row["contractual_net_vnd"],
                    "estimated_net_vnd": row["estimated_net_vnd"],
                    "expected_payout_date": row["expected_payout_date"],
                    "actual_net_vnd": row["actual_net_vnd"],
                    "open_exposure_vnd": row["open_exposure_vnd"],
                    "root_cause_code": row["root_cause_code"],
                    "is_exception": bool(row["is_exception"]),
                }
                for row in result_rows
            ],
        }

    @staticmethod
    def _empty_consent(merchant_id: str) -> dict:
        return {
            "merchant_id": merchant_id,
            "vpbank_sharing": False,
            "ai_explanation": False,
            "updated_at": None,
            "updated_by": None,
        }

    def consent(self, merchant_id: str) -> dict | None:
        with closing(self._connect()) as connection:
            if not self._merchant_exists(connection, merchant_id):
                return None
            table_exists = connection.execute(
                "SELECT 1 FROM sqlite_master "
                "WHERE type = 'table' AND name = 'merchant_consents'"
            ).fetchone()
            if table_exists is None:
                return self._empty_consent(merchant_id)
            columns = {
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(merchant_consents)"
                ).fetchall()
            }
            if not CONSENT_COLUMNS.issubset(columns):
                return self._empty_consent(merchant_id)
            rows = connection.execute(
                "SELECT purpose, granted, updated_by, updated_at "
                "FROM merchant_consents WHERE merchant_id = ?",
                (merchant_id,),
            ).fetchall()
        result = self._empty_consent(merchant_id)
        if not rows:
            return result
        latest = None
        for row in rows:
            if row["purpose"] in CONSENT_PURPOSES:
                result[row["purpose"]] = bool(row["granted"])
            if latest is None or (row["updated_at"] or "") >= (
                latest["updated_at"] or ""
            ):
                latest = row
        result["updated_at"] = latest["updated_at"]
        result["updated_by"] = latest["updated_by"]
        return result
