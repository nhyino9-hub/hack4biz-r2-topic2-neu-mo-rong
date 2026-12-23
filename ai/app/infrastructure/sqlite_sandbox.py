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
_ISO_DATE_PREFIX_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})")


def _extract_iso_date(raw: Any) -> str | None:
    """Extract YYYY-MM-DD prefix from an ISO date/timestamp string."""
    if raw is None:
        return None
    m = _ISO_DATE_PREFIX_RE.match(str(raw).strip())
    return m.group(1) if m else None


def _resolve_order_date(
    order_row: dict[str, Any] | None,
    snapshot: SnapshotData,
) -> str | None:
    """Resolve contract effective date (order date per CONTRACT.md §4, fallback payment timestamp)."""
    if order_row:
        order_date = _extract_iso_date(order_row.get("order_time"))
        if order_date:
            return order_date
    for pay in snapshot.tables.get("payments", ()):
        for col in ("completed_at", "initiated_at"):
            dt = _extract_iso_date(pay.get(col))
            if dt:
                return dt
    return None


def _resolve_expected_net(
    order_row: dict[str, Any] | None,
    customer_payable: int,
    total_fee: int,
    payment_count: int,
) -> int:
    """Resolve expected net VND using exact contractual/estimated net from order_row first."""
    if order_row:
        contractual_net = _int_value(order_row.get("contractual_net_vnd"))
        if contractual_net is not None:
            return contractual_net
        estimated_net = _int_value(order_row.get("estimated_net_vnd"))
        if estimated_net is not None:
            return estimated_net
        fee_keys = (
            "processing_fee_vnd",
            "commission_vnd",
            "withholding_vnd",
            "shipping_merchant_vnd",
        )
        if any(order_row.get(k) not in (None, "") for k in fee_keys):
            total_deductions = sum(_int_value(order_row.get(k)) or 0 for k in fee_keys)
            return customer_payable - total_deductions
    return customer_payable - (total_fee // max(payment_count, 1))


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

        # Query settlement lines once when present (for both Proof 1 actual net & Proof 2 evidence)
        stl_ids: tuple[str, ...] = ()
        settlement_net: int | None = None
        has_refund_settlement_line = False
        stl_rows = snapshot.tables.get("settlement_lines") or ()
        if stl_rows:
            stl_cols = {k for row in stl_rows for k in row.keys()}
            if {"line_id", "line_type", "amount_vnd"}.issubset(stl_cols):
                if "order_id" in stl_cols:
                    stl_sql = "SELECT line_id, line_type, amount_vnd FROM settlement_lines WHERE order_id = ?"
                    stl_res = self.execute_readonly_sql(snapshot, stl_sql, (order_id,))
                    order_scoped_stl = True
                else:
                    stl_sql = "SELECT line_id, line_type, amount_vnd FROM settlement_lines"
                    stl_res = self.execute_readonly_sql(snapshot, stl_sql)
                    order_scoped_stl = snapshot.order_id == order_id
                stl_ids = tuple(
                    str(r[0])
                    for r in stl_res.rows
                    if r[0] and str(r[0]) != "None"
                )
                if stl_res.rows and order_scoped_stl:
                    settlement_net = sum(_int_value(r[2]) or 0 for r in stl_res.rows)
                    has_refund_settlement_line = any(
                        str(r[1] or "").strip().lower() == "refund" for r in stl_res.rows
                    )

        if succeeded_payments:
            total_gross = sum(_int_value(r[2]) or 0 for r in succeeded_payments)
            total_fee = sum(_int_value(r[3]) or 0 for r in succeeded_payments)
            total_net = sum(
                _int_value(r[4])
                if _int_value(r[4]) is not None
                else ((_int_value(r[2]) or 0) - (_int_value(r[3]) or 0))
                for r in succeeded_payments
            )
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
                    expected_net = _resolve_expected_net(
                        order_row, customer_payable, total_fee, len(succeeded_payments)
                    )
                    if settlement_net is not None:
                        actual_net_observed = (
                            settlement_net
                            if has_refund_settlement_line
                            else settlement_net - total_refunded
                        )
                    else:
                        actual_net_observed = total_net - total_refunded

                    # Mirror backend/app/domain/exposure.py DUPLICATE_CAPTURE rule (signed VND)
                    if actual_net_observed > expected_net:
                        recomputed_exposure_vnd = expected_net - actual_net_observed
                    elif total_refunded == 0:
                        recomputed_exposure_vnd = -max(0, expected_net)
                    else:
                        recomputed_exposure_vnd = -max(0, min(expected_net, overpaid_gross))

                    refund_note = (
                        f" Đã khấu trừ hoàn tiền {format_vnd(total_refunded)}."
                        if total_refunded > 0
                        else ""
                    )
                    note = (
                        f"Phát hiện {len(succeeded_payments)} giao dịch thu thành công "
                        f"(tổng thu {format_vnd(total_gross)}, tổng phí {format_vnd(total_fee)}, "
                        f"tổng ròng thực nhận {format_vnd(actual_net_observed)}, "
                        f"ròng hợp đồng kỳ vọng {format_vnd(expected_net)}).{refund_note} "
                        f"Số thu thừa cần hoàn/void cho khách: {format_vnd(overpaid_gross)}."
                    )
                    proofs.append(
                        DiscrepancyProof(
                            snapshot_id=snapshot.snapshot_id,
                            rule_version=snapshot.rule_version,
                            order_id=order_id,
                            metric_name="duplicate_capture_check",
                            backend_value_vnd=backend_exposure,
                            recomputed_value_vnd=recomputed_exposure_vnd,
                            delta_vnd=(
                                (recomputed_exposure_vnd - backend_exposure)
                                if backend_exposure is not None
                                else None
                            ),
                            reproducible_sql=pay_sql,
                            evidence_ids=tuple(
                                dict.fromkeys((*pay_ids, *refund_ids, *stl_ids))
                            ),
                            verified_by_code=True,
                            note=note,
                        )
                    )

            # Proof 2: Parameterized contract fee comparison with effective_from/to date filtering
            provider_code = str(succeeded_payments[0][5] or "")
            method_code = str(succeeded_payments[0][6] or "")
            if len(succeeded_payments) == 1:
                fee_base_vnd = customer_payable if customer_payable is not None else total_gross
                observed_fee_vnd = total_fee
            else:
                fee_base_vnd = (
                    customer_payable
                    if customer_payable is not None
                    else (_int_value(succeeded_payments[0][2]) or 0)
                )
                observed_fee_vnd = _int_value(succeeded_payments[0][3]) or 0

            contract_rows = snapshot.tables.get("contracts") or ()
            if provider_code and observed_fee_vnd > 0 and contract_rows:
                order_date = _resolve_order_date(order_row, snapshot)
                contract_cols = {k for row in contract_rows for k in row.keys()}
                has_eff_from = "effective_from" in contract_cols
                has_eff_to = "effective_to" in contract_cols

                contract_sql = (
                    "SELECT contract_id, rail_code, percent_bps, fixed_fee_vnd, payment_fee_bps "
                    "FROM contracts WHERE provider_code = ? AND method_code = ?"
                )
                contract_params: list[Any] = [provider_code, method_code]
                if order_date is not None and has_eff_from:
                    contract_sql += (
                        " AND (effective_from IS NULL OR effective_from = '' OR effective_from <= ?)"
                    )
                    contract_params.append(order_date)
                if order_date is not None and has_eff_to:
                    contract_sql += (
                        " AND (effective_to IS NULL OR effective_to = '' OR ? <= effective_to)"
                    )
                    contract_params.append(order_date)
                contract_sql += (
                    " ORDER BY effective_from ASC, contract_id ASC"
                    if has_eff_from
                    else " ORDER BY contract_id ASC"
                )

                contract_res = self.execute_readonly_sql(
                    snapshot, contract_sql, contract_params
                )
                if contract_res.rows:
                    contract_ids = tuple(str(r[0]) for r in contract_res.rows if r[0])
                    comparisons: list[str] = []
                    candidates: list[tuple[str, str, int]] = []
                    for crow in contract_res.rows:
                        cid, rail, pbps, fixed, pay_bps = crow
                        pct_bps = _int_value(pbps) or 0
                        pay_fee_bps = _int_value(pay_bps) or 0
                        fixed_vnd = _int_value(fixed) or 0
                        expected_fee = (
                            _round_half_up_bps(fee_base_vnd, pct_bps)
                            + _round_half_up_bps(fee_base_vnd, pay_fee_bps)
                            + fixed_vnd
                        )
                        rail_str = str(rail or "")
                        candidates.append((str(cid or ""), rail_str, expected_fee))
                        total_bps = pct_bps + pay_fee_bps
                        fixed_label = f" + {format_vnd(fixed_vnd)}" if fixed_vnd > 0 else ""
                        comparisons.append(
                            f"{cid} ({rail_str}, {total_bps} bps{fixed_label}): {format_vnd(expected_fee)}"
                        )

                    # Per CONTRACT.md §4: exact match wins; if no card rail matches, fallback to CARD_DOM;
                    # otherwise pick nearest candidate.
                    exact_match = next(
                        (fee for _, _, fee in candidates if fee == observed_fee_vnd),
                        None,
                    )
                    if exact_match is not None:
                        selected_fee: int | None = exact_match
                    elif len(candidates) > 1 and any(r == "CARD_DOM" for _, r, _ in candidates):
                        selected_fee = next(
                            fee for _, r, fee in candidates if r == "CARD_DOM"
                        )
                    else:
                        selected_fee = min(
                            (fee for _, _, fee in candidates),
                            key=lambda fee: abs(fee - observed_fee_vnd),
                        )

                    delta = (
                        (observed_fee_vnd - selected_fee)
                        if selected_fee is not None
                        else None
                    )
                    all_eids = tuple(dict.fromkeys((*pay_ids, *contract_ids, *stl_ids)))
                    date_note = f" (ngày đơn {order_date})" if order_date else ""
                    note = (
                        f"Phí thực thu quan sát: {format_vnd(observed_fee_vnd)} trên giá trị "
                        f"{format_vnd(fee_base_vnd)}{date_note}. "
                        f"Đối chiếu các hợp đồng hiệu lực: {'; '.join(comparisons)}."
                    )
                    proofs.append(
                        DiscrepancyProof(
                            snapshot_id=snapshot.snapshot_id,
                            rule_version=snapshot.rule_version,
                            order_id=order_id,
                            metric_name="contract_fee_vs_observed_fee",
                            backend_value_vnd=observed_fee_vnd,
                            recomputed_value_vnd=selected_fee,
                            delta_vnd=delta,
                            reproducible_sql=contract_sql,
                            evidence_ids=all_eids,
                            verified_by_code=True,
                            note=note,
                        )
                    )
        return proofs
