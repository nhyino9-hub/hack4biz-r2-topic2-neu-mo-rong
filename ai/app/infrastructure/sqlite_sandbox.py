"""Zero-privilege read-only SQLite :memory: sandbox implementing SandboxRunnerPort (Shadow-Ledger Proof)."""

from __future__ import annotations

import re
import sqlite3
from typing import Any

from app.domain.models import DiscrepancyProof, SandboxQueryResult, SnapshotData, format_vnd

_FORBIDDEN_SQL_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX)\b",
    re.IGNORECASE,
)


def _validate_select_only(sql: str) -> str:
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise ValueError("Sandbox SQL query must not be empty.")
    if ";" in cleaned:
        raise ValueError("Sandbox permits only a single SQL SELECT statement.")
    if not cleaned.upper().startswith("SELECT"):
        raise ValueError("Sandbox permits strictly read-only SELECT statements.")
    if _FORBIDDEN_SQL_RE.search(cleaned):
        raise ValueError("Forbidden SQL keyword detected in read-only sandbox.")
    return cleaned


def _int_value(val: Any) -> int | None:
    if val is None or val == "":
        return None
    try:
        return int(round(float(str(val).strip())))
    except (ValueError, TypeError):
        return None


def _round_half_up_bps(amount_vnd: int, bps: int) -> int:
    """Exact integer half-up fee calculation in VND (ZERO float)."""
    numerator = amount_vnd * bps
    return (numerator + 5000) // 10000


def _load_snapshot_db(snapshot: SnapshotData) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    for table_name, rows in snapshot.tables.items():
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
            continue
        if not rows:
            conn.execute(f'CREATE TABLE "{table_name}" (_empty INTEGER)')
            continue
        columns = list(dict.fromkeys(col for row in rows for col in row.keys()))
        col_defs = ", ".join(f'"{c}" TEXT' for c in columns)
        conn.execute(f'CREATE TABLE "{table_name}" ({col_defs})')
        placeholders = ", ".join("?" for _ in columns)
        col_list = ", ".join(f'"{c}"' for c in columns)
        conn.executemany(
            f'INSERT INTO "{table_name}" ({col_list}) VALUES ({placeholders})',
            [
                tuple(None if row.get(c) is None else str(row.get(c)) for c in columns)
                for row in rows
            ],
        )
    conn.execute("PRAGMA query_only = ON")
    return conn


class SqliteMemorySandboxAdapter:
    """Isolated read-only SQLite :memory: sandbox for reproducible Shadow-Ledger Proofs."""

    def execute_readonly_sql(
        self,
        snapshot: SnapshotData,
        sql: str,
        *,
        max_rows: int = 200,
    ) -> SandboxQueryResult:
        safe_sql = _validate_select_only(sql)
        conn = _load_snapshot_db(snapshot)
        try:
            cur = conn.execute(safe_sql)
            cols = tuple(desc[0] for desc in (cur.description or ()))
            fetched = cur.fetchmany(max(1, min(max_rows, 500)))
            rows = tuple(tuple(r) for r in fetched)
            return SandboxQueryResult(
                snapshot_id=snapshot.snapshot_id,
                sql=safe_sql,
                columns=cols,
                rows=rows,
                row_count=len(rows),
            )
        finally:
            conn.close()

    def verify_shadow_ledger(
        self,
        snapshot: SnapshotData,
        order_id: str,
    ) -> list[DiscrepancyProof]:
        """Run deterministic integer-VND Shadow-Ledger checks (duplicate capture + contract fee check)."""
        proofs: list[DiscrepancyProof] = []
        orders = snapshot.tables.get("orders", ())
        order_row = next((r for r in orders if str(r.get("order_id")) == order_id), None)

        # Proof 1: Payment capture & refund reconciliation via SQLite SELECT
        pay_sql = (
            "SELECT payment_id, status, amount_vnd, fee_vnd, net_vnd, provider_code, method_code "
            f"FROM payments WHERE order_id = '{order_id}'"
        )
        pay_res = self.execute_readonly_sql(snapshot, pay_sql)
        succeeded_payments = [
            row
            for row in pay_res.rows
            if str(row[1] or "").lower()
            in ("success", "captured", "succeeded", "paid", "collected_by_carrier")
        ]
        pay_ids = tuple(str(row[0]) for row in pay_res.rows if row[0])

        if succeeded_payments:
            total_gross = sum(_int_value(r[2]) or 0 for r in succeeded_payments)
            total_fee = sum(_int_value(r[3]) or 0 for r in succeeded_payments)
            total_net = sum(_int_value(r[4]) or 0 for r in succeeded_payments)
            customer_payable = _int_value(order_row.get("customer_payable_vnd")) if order_row else None
            backend_exposure = _int_value(order_row.get("open_exposure_vnd")) if order_row else None

            if len(succeeded_payments) >= 2 and customer_payable is not None:
                overpaid_gross = total_gross - customer_payable
                recomputed_net_held = total_net - (customer_payable - total_fee // len(succeeded_payments))
                note = (
                    f"Phát hiện {len(succeeded_payments)} giao dịch thu thành công "
                    f"(tổng thu {total_gross:,} ₫, tổng phí {total_fee:,} ₫, tổng ròng {total_net:,} ₫). "
                    f"Số thu thừa cần hoàn/void cho khách: {overpaid_gross:,} ₫."
                ).replace(",", ".")
                proofs.append(
                    DiscrepancyProof(
                        snapshot_id=snapshot.snapshot_id,
                        rule_version=snapshot.rule_version,
                        order_id=order_id,
                        metric_name="duplicate_capture_check",
                        backend_value_vnd=backend_exposure,
                        recomputed_value_vnd=-abs(recomputed_net_held),
                        delta_vnd=(
                            (-abs(recomputed_net_held) - backend_exposure)
                            if backend_exposure is not None
                            else None
                        ),
                        reproducible_sql=pay_sql,
                        evidence_ids=pay_ids,
                        verified_by_code=True,
                        note=note,
                    )
                )

            # Proof 2: Contract fee comparison (e.g. ORD-00223 domestic vs international card rails)
            provider_code = str(succeeded_payments[0][5] or "")
            method_code = str(succeeded_payments[0][6] or "")
            if provider_code and total_fee > 0:
                contract_sql = (
                    "SELECT contract_id, rail_code, percent_bps, fixed_fee_vnd, payment_fee_bps "
                    f"FROM contracts WHERE provider_code = '{provider_code}' AND method_code = '{method_code}'"
                )
                contract_res = self.execute_readonly_sql(snapshot, contract_sql)
                if contract_res.rows:
                    contract_ids = tuple(str(r[0]) for r in contract_res.rows if r[0])
                    comparisons: list[str] = []
                    nearest_fee: int | None = None
                    for crow in contract_res.rows:
                        cid, rail, pbps, fixed, pay_bps = crow
                        rate_bps = _int_value(pbps) or _int_value(pay_bps) or 0
                        fixed_vnd = _int_value(fixed) or 0
                        expected_fee = _round_half_up_bps(total_gross, rate_bps) + fixed_vnd
                        if nearest_fee is None or abs(expected_fee - total_fee) < abs(nearest_fee - total_fee):
                            nearest_fee = expected_fee
                        comparisons.append(
                            f"{cid} ({rail}, {rate_bps} bps): {format_vnd(expected_fee)}"
                        )

                    delta = (total_fee - nearest_fee) if nearest_fee is not None else None
                    stl_sql = "SELECT line_id, line_type, amount_vnd FROM settlement_lines"
                    stl_res = self.execute_readonly_sql(snapshot, stl_sql)
                    stl_ids = tuple(str(r[0]) for r in stl_res.rows if r[0] and str(r[0]) != "None")
                    all_eids = tuple(dict.fromkeys((*pay_ids, *contract_ids, *stl_ids)))
                    note = (
                        f"Phí thực thu quan sát: {format_vnd(total_fee)} trên giá trị {format_vnd(total_gross)}. "
                        f"Đối chiếu các hợp đồng hiệu lực: {'; '.join(comparisons)}."
                    )
                    proofs.append(
                        DiscrepancyProof(
                            snapshot_id=snapshot.snapshot_id,
                            rule_version=snapshot.rule_version,
                            order_id=order_id,
                            metric_name="contract_fee_vs_observed_fee",
                            backend_value_vnd=total_fee,
                            recomputed_value_vnd=nearest_fee,
                            delta_vnd=delta,
                            reproducible_sql=contract_sql,
                            evidence_ids=all_eids,
                            verified_by_code=True,
                            note=note,
                        )
                    )
        return proofs
