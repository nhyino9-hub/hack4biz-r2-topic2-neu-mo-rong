"""Zero-privilege read-only SQLite :memory: sandbox implementing SandboxRunnerPort (Shadow-Ledger Proof)."""

from __future__ import annotations

import re
import sqlite3
import time
from collections.abc import Sequence
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

from app.domain.models import DiscrepancyProof, SandboxQueryResult, SnapshotData, format_vnd

_FORBIDDEN_SQL_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX)\b",
    re.IGNORECASE,
)

_INTEGER_COL_SUFFIXES: tuple[str, ...] = ("_vnd", "_bps", "_count", "_level")
_INTEGER_COL_NAMES: frozenset[str] = frozenset(
    {
        "is_exception",
        "rail_assumption",
        "changes_books",
        "orders",
        "matched_orders",
        "in_transit_orders",
        "open_discrepancies",
        "order_count",
        "line_no",
    }
)
_SUCCEEDED_PAYMENT_STATUSES: frozenset[str] = frozenset(
    {"success", "captured", "succeeded", "paid", "collected_by_carrier"}
)
_SUCCEEDED_REFUND_STATUSES: frozenset[str] = frozenset(
    {"success", "succeeded", "completed", "refunded", "paid", "settled"}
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
    """Parse exact integer VND / bps using Decimal ROUND_HALF_UP (ZERO float)."""
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    text = str(val).strip()
    if not text:
        return None
    try:
        dec = Decimal(text)
    except InvalidOperation:
        return None
    if not dec.is_finite():
        return None
    return int(dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _round_half_up_bps(amount_vnd: int, bps: int) -> int:
    """Exact Decimal/integer half-up fee calculation in VND (ZERO float)."""
    scaled = (Decimal(amount_vnd) * Decimal(bps)) / Decimal(10000)
    return int(scaled.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _is_integer_column(col_name: str, rows: Sequence[dict[str, Any]]) -> bool:
    lower = col_name.lower()
    if lower in _INTEGER_COL_NAMES or any(lower.endswith(sfx) for sfx in _INTEGER_COL_SUFFIXES):
        return True
    has_value = False
    for row in rows:
        raw = row.get(col_name)
        if raw is None or raw == "":
            continue
        if isinstance(raw, bool):
            return False
        if isinstance(raw, int):
            has_value = True
            continue
        return False
    return has_value


def _load_snapshot_db(snapshot: SnapshotData) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    for table_name, rows in snapshot.tables.items():
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
            continue
        if not rows:
            conn.execute(f'CREATE TABLE "{table_name}" (_empty INTEGER)')
            continue
        columns = list(dict.fromkeys(col for row in rows for col in row.keys()))
        int_cols = {c for c in columns if _is_integer_column(c, rows)}
        col_defs = ", ".join(
            f'"{c}" INTEGER' if c in int_cols else f'"{c}" TEXT' for c in columns
        )
        conn.execute(f'CREATE TABLE "{table_name}" ({col_defs})')
        placeholders = ", ".join("?" for _ in columns)
        col_list = ", ".join(f'"{c}"' for c in columns)
        prepared_rows: list[tuple[Any, ...]] = []
        for row in rows:
            vals: list[Any] = []
            for c in columns:
                raw = row.get(c)
                if raw is None or raw == "":
                    vals.append(None)
                elif c in int_cols:
                    vals.append(int(raw) if isinstance(raw, bool) else _int_value(raw))
                else:
                    vals.append(str(raw))
            prepared_rows.append(tuple(vals))
        conn.executemany(
            f'INSERT INTO "{table_name}" ({col_list}) VALUES ({placeholders})',
            prepared_rows,
        )
    conn.execute("PRAGMA query_only = ON")
    return conn


class SqliteMemorySandboxAdapter:
    """Isolated read-only SQLite :memory: sandbox for reproducible Shadow-Ledger Proofs."""

    def execute_readonly_sql(
        self,
        snapshot: SnapshotData,
        sql: str,
        params: Sequence[Any] = (),
        *,
        max_rows: int = 200,
        timeout_seconds: float = 2.0,
    ) -> SandboxQueryResult:
        safe_sql = _validate_select_only(sql)
        bounded_timeout = max(0.005, min(float(timeout_seconds), 10.0))
        deadline = time.monotonic() + bounded_timeout
        conn = _load_snapshot_db(snapshot)

        def _progress_handler() -> int:
            return 1 if time.monotonic() >= deadline else 0

        try:
            conn.set_progress_handler(_progress_handler, 500)
            try:
                cur = conn.execute(safe_sql, tuple(params))
                cols = tuple(desc[0] for desc in (cur.description or ()))
                fetched = cur.fetchmany(max(1, min(max_rows, 500)))
            except sqlite3.OperationalError as exc:
                if "interrupted" in str(exc).lower():
                    raise TimeoutError(
                        f"Sandbox SQL query exceeded execution deadline ({bounded_timeout:.3f}s)."
                    ) from exc
                raise
            rows = tuple(tuple(r) for r in fetched)
            return SandboxQueryResult(
                snapshot_id=snapshot.snapshot_id,
                sql=safe_sql,
                columns=cols,
                rows=rows,
                row_count=len(rows),
            )
        finally:
            conn.set_progress_handler(None, 0)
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

        if not snapshot.tables.get("payments"):
            return proofs

        # Proof 1: Parameterized payment capture & refund reconciliation via SQLite SELECT
        pay_sql = (
            "SELECT payment_id, status, amount_vnd, fee_vnd, net_vnd, provider_code, method_code "
            "FROM payments WHERE order_id = ?"
        )
        pay_res = self.execute_readonly_sql(snapshot, pay_sql, (order_id,))
        succeeded_payments = [
            row
            for row in pay_res.rows
            if str(row[1] or "").strip().lower() in _SUCCEEDED_PAYMENT_STATUSES
        ]
        pay_ids = tuple(str(row[0]) for row in pay_res.rows if row[0])

        # Query refunds (parameterized) so refunded duplicate captures are deducted cleanly
        total_refunded = 0
        refund_ids: tuple[str, ...] = ()
        if snapshot.tables.get("refunds"):
            refund_sql = (
                "SELECT refund_id, status, amount_vnd "
                "FROM refunds WHERE order_id = ?"
            )
            refund_res = self.execute_readonly_sql(snapshot, refund_sql, (order_id,))
            succeeded_refunds = [
                row
                for row in refund_res.rows
                if not str(row[1] or "").strip()
                or str(row[1] or "").strip().lower() in _SUCCEEDED_REFUND_STATUSES
            ]
            total_refunded = sum(abs(_int_value(r[2]) or 0) for r in succeeded_refunds)
            refund_ids = tuple(str(r[0]) for r in succeeded_refunds if r[0])

        if succeeded_payments:
            total_gross = sum(_int_value(r[2]) or 0 for r in succeeded_payments)
            total_fee = sum(_int_value(r[3]) or 0 for r in succeeded_payments)
            total_net = sum(_int_value(r[4]) or 0 for r in succeeded_payments)
            customer_payable = (
                _int_value(order_row.get("customer_payable_vnd")) if order_row else None
            )
            backend_exposure = (
                _int_value(order_row.get("open_exposure_vnd")) if order_row else None
            )

            if len(succeeded_payments) >= 2 and customer_payable is not None:
                effective_gross = total_gross - total_refunded
                overpaid_gross = effective_gross - customer_payable
                if overpaid_gross > 0:
                    recomputed_net_held = max(
                        0,
                        total_net
                        - total_refunded
                        - (customer_payable - total_fee // len(succeeded_payments)),
                    )
                    refund_note = (
                        f" Đã khấu trừ hoàn tiền {format_vnd(total_refunded)}."
                        if total_refunded > 0
                        else ""
                    )
                    note = (
                        f"Phát hiện {len(succeeded_payments)} giao dịch thu thành công "
                        f"(tổng thu {format_vnd(total_gross)}, tổng phí {format_vnd(total_fee)}, "
                        f"tổng ròng {format_vnd(total_net)}).{refund_note} "
                        f"Số thu thừa cần hoàn/void cho khách: {format_vnd(overpaid_gross)}."
                    )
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
                            evidence_ids=tuple(dict.fromkeys((*pay_ids, *refund_ids))),
                            verified_by_code=True,
                            note=note,
                        )
                    )

            # Proof 2: Parameterized contract fee comparison (e.g. ORD-00223 card rails)
            provider_code = str(succeeded_payments[0][5] or "")
            method_code = str(succeeded_payments[0][6] or "")
            if provider_code and total_fee > 0 and snapshot.tables.get("contracts"):
                contract_sql = (
                    "SELECT contract_id, rail_code, percent_bps, fixed_fee_vnd, payment_fee_bps "
                    "FROM contracts WHERE provider_code = ? AND method_code = ?"
                )
                contract_res = self.execute_readonly_sql(
                    snapshot, contract_sql, (provider_code, method_code)
                )
                if contract_res.rows:
                    contract_ids = tuple(str(r[0]) for r in contract_res.rows if r[0])
                    comparisons: list[str] = []
                    nearest_fee: int | None = None
                    for crow in contract_res.rows:
                        cid, rail, pbps, fixed, pay_bps = crow
                        rate_bps = _int_value(pbps) or _int_value(pay_bps) or 0
                        fixed_vnd = _int_value(fixed) or 0
                        expected_fee = _round_half_up_bps(total_gross, rate_bps) + fixed_vnd
                        if nearest_fee is None or abs(expected_fee - total_fee) < abs(
                            nearest_fee - total_fee
                        ):
                            nearest_fee = expected_fee
                        comparisons.append(
                            f"{cid} ({rail}, {rate_bps} bps): {format_vnd(expected_fee)}"
                        )

                    delta = (total_fee - nearest_fee) if nearest_fee is not None else None
                    stl_ids: tuple[str, ...] = ()
                    if snapshot.tables.get("settlement_lines"):
                        stl_sql = "SELECT line_id, line_type, amount_vnd FROM settlement_lines"
                        stl_res = self.execute_readonly_sql(snapshot, stl_sql)
                        stl_ids = tuple(
                            str(r[0])
                            for r in stl_res.rows
                            if r[0] and str(r[0]) != "None"
                        )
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
