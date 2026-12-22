"""Local-first ToolGatewayPort adapter reading backend/.local/reconciliation.sqlite & backend/data CSVs."""

from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from app.domain.models import (
    CaseLifecycleStats,
    ChannelCriteriaScores,
    ChannelEvaluationInput,
    EvidenceItem,
    OrderContext,
    OrderFees,
    PeriodOverviewMetrics,
    SnapshotData,
    format_vnd,
)
from app.domain.pii import mask_text

VN_TZ = timezone(timedelta(hours=7))
_PII_COLUMNS = frozenset({"payer_name", "customer_name", "customer_phone", "customer_email"})
_EVIDENCE_SOURCE_MAP: dict[str, str] = {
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


def _default_repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _safe_int(val: Any, default: int = 0) -> int:
    parsed = _safe_opt_int(val)
    return default if parsed is None else parsed


def _safe_opt_int(val: Any) -> int | None:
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


def _parse_vn_timestamp(raw: str) -> datetime | None:
    text = (raw or "").strip()
    if not text:
        return None
    normalized = text.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        try:
            dt = datetime.strptime(text[:10], "%Y-%m-%d")
        except ValueError:
            return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=VN_TZ)
    return dt.astimezone(VN_TZ)


def _period_bounds_vn(period_from: str, period_to: str) -> tuple[datetime, datetime]:
    start = datetime.strptime(period_from[:10], "%Y-%m-%d").replace(tzinfo=VN_TZ)
    end_exclusive = (
        datetime.strptime(period_to[:10], "%Y-%m-%d").replace(tzinfo=VN_TZ)
        + timedelta(days=1)
    )
    return start, end_exclusive


def _sanitize_row(row: dict[str, Any], allowlist: Sequence[str] = ()) -> dict[str, Any]:
    cleaned: dict[str, Any] = {}
    for key, val in row.items():
        if key.lower() in _PII_COLUMNS:
            continue
        if isinstance(val, str):
            cleaned[key] = mask_text(val, allowlist=allowlist)
        else:
            cleaned[key] = val
    return cleaned


def _load_evidence_links(
    conn: sqlite3.Connection,
    *,
    order_id: str,
    merchant_id: str,
    as_of_date: str,
    allowlist: list[str],
) -> list[EvidenceItem]:
    try:
        ev_rows = conn.execute(
            """
            SELECT source_table, source_record_id, evidence_type, amount_vnd, match_method
            FROM evidence_links
            WHERE order_id = ? AND merchant_id = ? AND as_of_date = ?
            ORDER BY source_table, source_record_id, evidence_type
            """,
            (order_id, merchant_id, as_of_date),
        ).fetchall()
    except sqlite3.OperationalError:
        return []

    items: list[EvidenceItem] = []
    seen: set[tuple[str, str]] = set()
    for ev_row in ev_rows:
        source_table = str(ev_row["source_table"] or "").strip()
        source = _EVIDENCE_SOURCE_MAP.get(source_table, source_table or "System")
        rec_id = str(ev_row["source_record_id"] or "").strip()
        key = (source, rec_id)
        if rec_id and key in seen:
            continue
        if rec_id:
            seen.add(key)
            allowlist.append(rec_id)
        ev_type = str(ev_row["evidence_type"] or "").strip()
        match_method = str(ev_row["match_method"] or "").strip()
        amount_vnd = _safe_opt_int(ev_row["amount_vnd"])
        summary_parts = [part for part in (ev_type, match_method) if part]
        if amount_vnd is not None:
            summary_parts.append(format_vnd(amount_vnd))
        summary = mask_text(" · ".join(summary_parts), allowlist=allowlist)
        items.append(
            EvidenceItem(
                source=source,
                record_id=rec_id,
                summary=summary,
                amount_vnd=amount_vnd,
                mismatch=None,
            )
        )
    return items


class LocalDatasetToolAdapter:
    """Implements ToolGatewayPort against local SQLite + CSV dataset (zero network calls)."""

    def __init__(
        self,
        *,
        db_path: Path | None = None,
        data_root: Path | None = None,
        case_events: Sequence[dict[str, Any]] = (),
    ) -> None:
        repo_root = _default_repo_root()
        self._db_path = db_path or (repo_root / "backend" / ".local" / "reconciliation.sqlite")
        self._data_root = data_root or (repo_root / "backend" / "data")
        self._injected_case_events = tuple(case_events)

    def _connect(self) -> sqlite3.Connection | None:
        if not self._db_path.is_file():
            return None
        conn = sqlite3.connect(f"file:{self._db_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    def _read_csv_filtered(
        self,
        rel_path: str,
        predicate: Any,
        *,
        allowlist: Sequence[str] = (),
        limit: int | None = 200,
    ) -> tuple[dict[str, Any], ...]:
        path = self._data_root / rel_path
        if not path.is_file():
            return ()
        rows: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            for raw in reader:
                if predicate(raw):
                    rows.append(_sanitize_row(dict(raw), allowlist=allowlist))
                    if limit is not None and len(rows) >= limit:
                        break
        return tuple(rows)

    def get_order_context(self, merchant_id: str, order_id: str) -> OrderContext | None:
        conn = self._connect()
        if conn is None:
            return None
        try:
            row = conn.execute(
                """
                SELECT * FROM reconciliation_results
                WHERE order_id = ? AND merchant_id = ?
                ORDER BY as_of_date DESC, computed_at DESC
                LIMIT 1
                """,
                (order_id, merchant_id),
            ).fetchone()
            if row is None:
                return None

            raw_evidence = json.loads(row["evidence_json"] or "[]")
            allowlist = [order_id, merchant_id]
            evidence_items: list[EvidenceItem] = []
            seen_evidence: set[tuple[str, str]] = set()
            for item in raw_evidence:
                if not isinstance(item, dict):
                    continue
                source = str(item.get("source") or item.get("source_table") or "System").strip() or "System"
                rec_id = str(item.get("record_id") or item.get("source_record_id") or "").strip()
                key = (source, rec_id)
                if rec_id and key in seen_evidence:
                    continue
                if rec_id:
                    seen_evidence.add(key)
                    allowlist.append(rec_id)
                evidence_items.append(
                    EvidenceItem(
                        source=source,
                        record_id=rec_id,
                        summary=mask_text(str(item.get("summary") or ""), allowlist=allowlist),
                        amount_vnd=_safe_opt_int(item.get("amount_vnd")),
                        mismatch=item.get("mismatch"),
                    )
                )

            if not evidence_items:
                as_of_date = str(row["as_of_date"] or "") if "as_of_date" in row.keys() else ""
                if as_of_date:
                    evidence_items = _load_evidence_links(
                        conn,
                        order_id=order_id,
                        merchant_id=merchant_id,
                        as_of_date=as_of_date,
                        allowlist=allowlist,
                    )

            signals_raw = json.loads(row["contributing_signals_json"] or "[]")
            signals = tuple(str(s) for s in signals_raw if s)

            return OrderContext(
                order_id=str(row["order_id"]),
                merchant_id=str(row["merchant_id"]),
                channel_code=str(row["channel_code"]),
                root_cause_code=str(row["root_cause_code"]),
                open_exposure_vnd=int(row["open_exposure_vnd"]),
                changes_books=bool(row["changes_books"]),
                approval_level=int(row["approval_level"]),
                consent_granted=True,
                consent_ai_granted=True,
                consent_status="GRANTED",
                method_code=str(row["method_code"] or "") or None,
                contributing_signals=signals,
                order_time=str(row["order_time"] or "") or None,
                gmv_vnd=int(row["gmv_vnd"]),
                seller_basis_vnd=int(row["seller_basis_vnd"]),
                customer_payable_vnd=int(row["customer_payable_vnd"]),
                fees=OrderFees(
                    processing_fee_vnd=_safe_int(row["processing_fee_vnd"]),
                    commission_vnd=_safe_int(row["commission_vnd"]),
                    withholding_vnd=_safe_int(row["withholding_vnd"]),
                    shipping_merchant_vnd=_safe_int(row["shipping_merchant_vnd"]),
                ),
                contractual_net_vnd=_safe_opt_int(row["contractual_net_vnd"]),
                estimated_net_vnd=_safe_opt_int(row["estimated_net_vnd"]),
                rail_assumption=bool(row["rail_assumption"]),
                expected_payout_date=str(row["expected_payout_date"] or "") or None,
                owner_team=str(row["owner_team"] or "") or None,
                evidence=tuple(evidence_items),
            )
        finally:
            conn.close()

    def get_period_metrics(
        self,
        merchant_id: str,
        *,
        period_from: str | None = None,
        period_to: str | None = None,
        channel_code: str | None = None,
    ) -> PeriodOverviewMetrics | None:
        conn = self._connect()
        if conn is None:
            return None
        try:
            clauses = ["merchant_id = ?"]
            params: list[Any] = [merchant_id]
            if channel_code:
                clauses.append("UPPER(channel_code) = UPPER(?)")
                params.append(channel_code)
            if period_from:
                clauses.append("substr(order_time, 1, 10) >= ?")
                params.append(period_from[:10])
            if period_to:
                clauses.append("substr(order_time, 1, 10) <= ?")
                params.append(period_to[:10])

            sql = f"""
                SELECT
                    COUNT(*) AS total_orders,
                    COALESCE(SUM(gmv_vnd), 0) AS gmv_vnd,
                    COALESCE(SUM(CASE WHEN root_cause_code = 'NONE' THEN 1 ELSE 0 END), 0) AS matched_orders,
                    COALESCE(SUM(CASE WHEN is_exception = 1 THEN 1 ELSE 0 END), 0) AS open_discrepancies,
                    COALESCE(SUM(open_exposure_vnd), 0) AS open_exposure_vnd,
                    COALESCE(SUM(CASE WHEN root_cause_code = 'IN_TRANSIT' THEN COALESCE(contractual_net_vnd, estimated_net_vnd, 0) ELSE 0 END), 0) AS in_transit_vnd
                FROM reconciliation_results
                WHERE {' AND '.join(clauses)}
            """
            row = conn.execute(sql, params).fetchone()
            if row is None or int(row["total_orders"]) == 0:
                return None
            total = int(row["total_orders"])
            matched = int(row["matched_orders"])
            return PeriodOverviewMetrics(
                total_orders=total,
                gmv_vnd=int(row["gmv_vnd"]),
                match_rate=round(matched / total, 4) if total > 0 else 0.0,
                open_exposure_vnd=int(row["open_exposure_vnd"]),
                in_transit_vnd=int(row["in_transit_vnd"]),
                open_discrepancies=int(row["open_discrepancies"]),
            )
        finally:
            conn.close()

    def get_anomaly_summary(
        self,
        merchant_id: str,
        *,
        channel_code: str | None = None,
        root_cause_code: str | None = None,
        priority: str | None = None,
        approval_status: str | None = None,
        period_from: str | None = None,
        period_to: str | None = None,
    ) -> dict[str, Any] | None:
        """Deterministic count & integer-VND exposure of anomalous orders (excluding NONE & IN_TRANSIT)."""
        conn = self._connect()
        if conn is None:
            return None
        try:
            latest = conn.execute(
                """
                SELECT as_of_date, rule_version
                FROM reconciliation_results
                WHERE merchant_id = ?
                ORDER BY as_of_date DESC, rule_version DESC, computed_at DESC
                LIMIT 1
                """,
                (merchant_id,),
            ).fetchone()
            if latest is None:
                return None

            as_of_date = str(latest["as_of_date"])
            rule_version = str(latest["rule_version"])

            scope_clauses = ["merchant_id = ?", "as_of_date = ?", "rule_version = ?"]
            scope_params: list[Any] = [merchant_id, as_of_date, rule_version]
            if channel_code:
                scope_clauses.append("UPPER(channel_code) = UPPER(?)")
                scope_params.append(channel_code)
            if period_from:
                scope_clauses.append("substr(order_time, 1, 10) >= ?")
                scope_params.append(period_from[:10])
            if period_to:
                scope_clauses.append("substr(order_time, 1, 10) <= ?")
                scope_params.append(period_to[:10])

            scope_row = conn.execute(
                f"""
                SELECT
                    COUNT(*) AS total_orders,
                    COALESCE(SUM(CASE WHEN root_cause_code = 'IN_TRANSIT' THEN 1 ELSE 0 END), 0) AS in_transit_count,
                    COALESCE(SUM(CASE WHEN root_cause_code = 'NONE' THEN 1 ELSE 0 END), 0) AS matched_orders,
                    COALESCE(SUM(CASE WHEN root_cause_code = 'NONE' THEN customer_payable_vnd ELSE 0 END), 0) AS matched_vnd
                FROM reconciliation_results
                WHERE {' AND '.join(scope_clauses)}
                """,
                scope_params,
            ).fetchone()

            anomaly_clauses = [
                *scope_clauses,
                "is_exception = 1",
                "root_cause_code NOT IN ('NONE', 'IN_TRANSIT')",
            ]
            anomaly_params: list[Any] = list(scope_params)
            if root_cause_code:
                anomaly_clauses.append("UPPER(root_cause_code) = UPPER(?)")
                anomaly_params.append(root_cause_code)
            if priority:
                anomaly_clauses.append("UPPER(priority) = UPPER(?)")
                anomaly_params.append(priority)
            if approval_status:
                anomaly_clauses.append("UPPER(approval_status) = UPPER(?)")
                anomaly_params.append(approval_status)

            where_sql = " AND ".join(anomaly_clauses)
            agg_row = conn.execute(
                f"""
                SELECT
                    COUNT(*) AS total_anomalies,
                    COALESCE(SUM(open_exposure_vnd), 0) AS total_open_exposure_vnd,
                    COALESCE(SUM(ABS(open_exposure_vnd)), 0) AS total_abs_exposure_vnd,
                    COALESCE(SUM(CASE WHEN open_exposure_vnd < 0 THEN 1 ELSE 0 END), 0) AS overpaid_count,
                    COALESCE(SUM(CASE WHEN open_exposure_vnd > 0 THEN 1 ELSE 0 END), 0) AS underpaid_count
                FROM reconciliation_results
                WHERE {where_sql}
                """,
                anomaly_params,
            ).fetchone()

            priority_rows = conn.execute(
                f"""
                SELECT
                    priority,
                    COUNT(*) AS cnt,
                    COALESCE(SUM(open_exposure_vnd), 0) AS open_exposure_vnd
                FROM reconciliation_results
                WHERE {where_sql}
                GROUP BY priority
                ORDER BY CASE priority WHEN 'P1' THEN 1 WHEN 'P2' THEN 2 WHEN 'P3' THEN 3 ELSE 4 END
                """,
                anomaly_params,
            ).fetchall()

            rc_rows = conn.execute(
                f"""
                SELECT
                    root_cause_code,
                    COUNT(*) AS cnt,
                    COALESCE(SUM(open_exposure_vnd), 0) AS open_exposure_vnd
                FROM reconciliation_results
                WHERE {where_sql}
                GROUP BY root_cause_code
                ORDER BY cnt DESC, ABS(COALESCE(SUM(open_exposure_vnd), 0)) DESC, root_cause_code ASC
                """,
                anomaly_params,
            ).fetchall()

            ch_rows = conn.execute(
                f"""
                SELECT
                    channel_code,
                    COUNT(*) AS cnt,
                    COALESCE(SUM(open_exposure_vnd), 0) AS open_exposure_vnd
                FROM reconciliation_results
                WHERE {where_sql}
                GROUP BY channel_code
                ORDER BY cnt DESC, ABS(COALESCE(SUM(open_exposure_vnd), 0)) DESC, channel_code ASC
                """,
                anomaly_params,
            ).fetchall()

            return {
                "merchant_id": merchant_id,
                "total_orders": int(scope_row["total_orders"]) if scope_row else 0,
                "in_transit_excluded": int(scope_row["in_transit_count"]) if scope_row else 0,
                "matched_orders": int(scope_row["matched_orders"]) if scope_row else 0,
                "matched_vnd": int(scope_row["matched_vnd"]) if scope_row else 0,
                "total_anomalies": int(agg_row["total_anomalies"]) if agg_row else 0,
                "total_open_exposure_vnd": int(agg_row["total_open_exposure_vnd"]) if agg_row else 0,
                "total_abs_exposure_vnd": int(agg_row["total_abs_exposure_vnd"]) if agg_row else 0,
                "overpaid_count": int(agg_row["overpaid_count"]) if agg_row else 0,
                "underpaid_count": int(agg_row["underpaid_count"]) if agg_row else 0,
                "by_priority": {
                    str(r["priority"]): {
                        "count": int(r["cnt"]),
                        "open_exposure_vnd": int(r["open_exposure_vnd"]),
                    }
                    for r in priority_rows
                },
                "by_root_cause": [
                    {
                        "root_cause_code": str(r["root_cause_code"]),
                        "count": int(r["cnt"]),
                        "open_exposure_vnd": int(r["open_exposure_vnd"]),
                    }
                    for r in rc_rows
                ],
                "by_channel": [
                    {
                        "channel_code": str(r["channel_code"]),
                        "count": int(r["cnt"]),
                        "open_exposure_vnd": int(r["open_exposure_vnd"]),
                    }
                    for r in ch_rows
                ],
                "as_of_date": as_of_date,
                "rule_version": rule_version,
            }
        finally:
            conn.close()

    def get_case_stats(
        self,
        merchant_id: str,
        *,
        period_from: str,
        period_to: str,
        channel_code: str | None = None,
        root_cause_code: str | None = None,
        owner_team: str | None = None,
        mode: str = "standard",
    ) -> CaseLifecycleStats:
        """Compute distinct case_id lifecycle counts in +07:00 per V2 §4.4 (never invent fake 0)."""
        filters_applied = {
            k: v
            for k, v in {
                "merchant_id": merchant_id,
                "period_from": period_from,
                "period_to": period_to,
                "channel_code": channel_code,
                "root_cause_code": root_cause_code,
                "owner_team": owner_team,
                "mode": mode,
            }.items()
            if v is not None
        }
        start_dt, end_dt = _period_bounds_vn(period_from, period_to)

        events: list[dict[str, Any]] = [
            ev for ev in self._injected_case_events if ev.get("merchant_id") == merchant_id
        ]
        if not events:
            conn = self._connect()
            if conn is not None:
                try:
                    rows = conn.execute(
                        """
                        SELECT action_id, order_id, merchant_id, root_cause_code, owner_team, status, created_at
                        FROM action_proposals
                        WHERE merchant_id = ?
                        """,
                        (merchant_id,),
                    ).fetchall()
                    for r in rows:
                        rc = str(r["root_cause_code"])
                        if rc in ("NONE", "IN_TRANSIT"):
                            continue
                        events.append(
                            {
                                "case_id": str(r["action_id"]),
                                "merchant_id": str(r["merchant_id"]),
                                "root_cause_code": rc,
                                "owner_team": str(r["owner_team"]),
                                "event_type": "created",
                                "status": str(r["status"]),
                                "at": str(r["created_at"]),
                            }
                        )
                    audit_rows = conn.execute(
                        """
                        SELECT order_id, action, at FROM audit_logs
                        WHERE merchant_id = ?
                        """,
                        (merchant_id,),
                    ).fetchall()
                    for ar in audit_rows:
                        act = str(ar["action"]).lower()
                        if "close" in act or "đóng" in act or "resolved" in act:
                            events.append(
                                {
                                    "case_id": str(ar["order_id"]),
                                    "merchant_id": merchant_id,
                                    "event_type": "closed",
                                    "status": "CLOSED",
                                    "at": str(ar["at"]),
                                }
                            )
                finally:
                    conn.close()

        if not events:
            return CaseLifecycleStats(
                merchant_id=merchant_id,
                period_from=period_from,
                period_to=period_to,
                timezone="+07:00",
                new_created=None,
                resolved=None,
                open_at_end=None,
                coverage_sufficient=False,
                coverage_note=(
                    "Chưa đủ lịch sử sự kiện vòng đời hồ sơ (case_events) trong kỳ truy vấn; "
                    "không khẳng định giá trị 0."
                ),
                filters_applied=filters_applied,
                is_simulated=(mode == "simulation"),
            )

        # Group lifecycle timestamps per distinct case_id after applying non-temporal filters
        case_meta: dict[str, dict[str, Any]] = {}
        for ev in events:
            rc = str(ev.get("root_cause_code") or "")
            if rc in ("NONE", "IN_TRANSIT"):
                continue
            if channel_code and str(ev.get("channel_code") or "").upper() != channel_code.upper():
                continue
            if root_cause_code and rc.upper() != root_cause_code.upper():
                continue
            if owner_team and str(ev.get("owner_team") or "").lower() != owner_team.lower():
                continue
            if mode == "simulation" and not ev.get("is_simulated", False):
                continue
            if mode == "standard" and ev.get("is_simulated", False):
                continue

            cid = str(ev.get("case_id") or "")
            ts = _parse_vn_timestamp(str(ev.get("at") or ""))
            if not cid or ts is None:
                continue

            entry = case_meta.setdefault(cid, {"created_at": None, "closed_at": None})
            ev_type = str(ev.get("event_type") or "").lower()
            ev_status = str(ev.get("status") or "").upper()
            if ev_type in ("created", "opened") or entry["created_at"] is None:
                if entry["created_at"] is None or ts < entry["created_at"]:
                    entry["created_at"] = ts
            if ev_type in ("closed", "resolved") or ev_status in ("CLOSED", "ĐÃ ĐÓNG"):
                if entry["closed_at"] is None or ts < entry["closed_at"]:
                    entry["closed_at"] = ts

        new_cases: set[str] = set()
        resolved_cases: set[str] = set()
        open_at_end_cases: set[str] = set()

        for cid, info in case_meta.items():
            created = info["created_at"]
            closed = info["closed_at"]
            if created is not None and start_dt <= created < end_dt:
                new_cases.add(cid)
            if closed is not None and start_dt <= closed < end_dt:
                resolved_cases.add(cid)
            if created is not None and created < end_dt:
                if closed is None or closed >= end_dt:
                    open_at_end_cases.add(cid)

        return CaseLifecycleStats(
            merchant_id=merchant_id,
            period_from=period_from,
            period_to=period_to,
            timezone="+07:00",
            new_created=len(new_cases),
            resolved=len(resolved_cases),
            open_at_end=len(open_at_end_cases),
            coverage_sufficient=True,
            coverage_note="Đếm theo distinct case_id từ lịch sử sự kiện vòng đời hồ sơ (+07:00).",
            filters_applied=filters_applied,
            is_simulated=(mode == "simulation"),
        )

    def get_approval_status(self, merchant_id: str, order_id: str) -> dict[str, Any] | None:
        order = self.get_order_context(merchant_id, order_id)
        if order is None:
            return None
        reasons: list[str] = []
        if abs(order.open_exposure_vnd) > 1_000_000:
            reasons.append("sai lệch mở vượt 1.000.000 ₫")
        if order.changes_books:
            reasons.append("có phát sinh điều chỉnh sổ kế toán")
        return {
            "order_id": order.order_id,
            "merchant_id": order.merchant_id,
            "approval_level": order.approval_level,
            "requires_two_approvers": order.approval_level >= 2,
            "changes_books": order.changes_books,
            "reasons": reasons or (["dưới ngưỡng 1.000.000 ₫ và không sửa sổ"] if order.approval_level == 1 else ["không cần phê duyệt"]),
        }

    def get_channel_evaluations(self, merchant_id: str) -> list[ChannelEvaluationInput]:
        conn = self._connect()
        if conn is None:
            return []
        try:
            rows = conn.execute(
                """
                SELECT * FROM merchant_channel_kpis
                WHERE merchant_id = ?
                ORDER BY gross_vnd DESC
                """,
                (merchant_id,),
            ).fetchall()
            if not rows:
                return []
            total_gross = sum(int(r["gross_vnd"]) for r in rows) or 1
            evaluations: list[ChannelEvaluationInput] = []
            for r in rows:
                ch = str(r["channel_code"])
                methods_rows = conn.execute(
                    "SELECT DISTINCT method_code FROM reconciliation_results WHERE merchant_id = ? AND channel_code = ?",
                    (merchant_id, ch),
                ).fetchall()
                methods = tuple(str(m["method_code"]) for m in methods_rows if m["method_code"])
                match_rate = float(r["match_rate"])
                eff_fee = float(r["effective_fee_rate"]) if r["effective_fee_rate"] is not None else None
                avg_days = float(r["avg_settlement_days"]) if r["avg_settlement_days"] is not None else None
                exposure = int(r["open_exposure_vnd"])
                gross = int(r["gross_vnd"])
                share = gross / total_gross

                scores = ChannelCriteriaScores(
                    fee_vs_contract=85.0 if exposure == 0 else 65.0,
                    effective_fee_rate=round(max(0.0, 100.0 - (eff_fee or 0.0) * 2000), 1)
                    if eff_fee is not None
                    else None,
                    settlement_speed=round(max(0.0, 100.0 - (avg_days or 0.0) * 8), 1)
                    if avg_days is not None
                    else None,
                    match_rate=round(match_rate * 100.0, 1),
                    exposure_at_risk=round(max(0.0, 100.0 - (abs(exposure) / max(gross, 1)) * 500), 1),
                    ageing_profile=80.0 if exposure == 0 else 55.0,
                    provider_concentration=round(max(0.0, 100.0 - share * 100.0), 1),
                )
                verdict = "switch_provider" if (ch == "WEB" and eff_fee and eff_fee > 0.015) else "keep"
                evaluations.append(
                    ChannelEvaluationInput(
                        channel_code=ch,
                        method_codes=methods or ("QR",),
                        verdict=verdict,  # type: ignore[arg-type]
                        criteria_scores=scores,
                        monthly_noncash_vnd=gross,
                        effective_fee_rate=eff_fee,
                        match_rate=match_rate,
                        avg_settlement_days=avg_days,
                        open_exposure_vnd=exposure,
                    )
                )
            return evaluations
        finally:
            conn.close()

    def get_rm_portfolio_summary(
        self, authorized_merchant_ids: Sequence[str]
    ) -> list[dict[str, Any]]:
        """Aggregate-only metrics for RM SC-7 — never returns individual order details or PII."""
        conn = self._connect()
        if conn is None or not authorized_merchant_ids:
            return []
        try:
            placeholders = ",".join("?" for _ in authorized_merchant_ids)
            rows = conn.execute(
                f"""
                SELECT
                    m.merchant_id,
                    m.business_type,
                    COUNT(r.order_id) AS total_orders,
                    COALESCE(SUM(r.gmv_vnd), 0) AS gmv_vnd,
                    COALESCE(SUM(CASE WHEN r.is_exception = 1 THEN 1 ELSE 0 END), 0) AS open_discrepancies,
                    COALESCE(SUM(r.open_exposure_vnd), 0) AS open_exposure_vnd,
                    COALESCE(SUM(CASE WHEN r.open_exposure_vnd < 0 THEN 1 ELSE 0 END), 0) AS overpaid_orders
                FROM merchants m
                LEFT JOIN reconciliation_results r ON r.merchant_id = m.merchant_id
                WHERE m.merchant_id IN ({placeholders})
                GROUP BY m.merchant_id, m.business_type
                ORDER BY ABS(COALESCE(SUM(r.open_exposure_vnd), 0)) DESC
                """,
                tuple(authorized_merchant_ids),
            ).fetchall()
            return [
                {
                    "merchant_id": str(r["merchant_id"]),
                    "business_type": str(r["business_type"]),
                    "total_orders": int(r["total_orders"]),
                    "gmv_vnd": int(r["gmv_vnd"]),
                    "open_discrepancies": int(r["open_discrepancies"]),
                    "open_exposure_vnd": int(r["open_exposure_vnd"]),
                    "overpaid_orders": int(r["overpaid_orders"]),
                }
                for r in rows
            ]
        finally:
            conn.close()

    def create_snapshot(
        self,
        merchant_id: str,
        *,
        order_id: str | None = None,
        as_of_date: str | None = None,
    ) -> SnapshotData | None:
        """Export a scoped, PII-masked read-only snapshot for Sandbox & Investigation Agents."""
        conn = self._connect()
        orders_rows: list[dict[str, Any]] = []
        resolved_as_of = as_of_date or "2026-12-02"
        rule_version = "b1-v1"
        evidence_ids: list[str] = []

        if conn is not None:
            try:
                table_cols = {
                    str(info[1])
                    for info in conn.execute("PRAGMA table_info(reconciliation_results)").fetchall()
                }
                has_version_cols = {"as_of_date", "rule_version"}.issubset(table_cols)
                has_computed_at = "computed_at" in table_cols
                has_order_time = "order_time" in table_cols
                order_clause = (
                    "ORDER BY order_time DESC, order_id ASC"
                    if has_order_time
                    else "ORDER BY order_id ASC"
                )
                if order_id:
                    latest_order_clause = (
                        "ORDER BY as_of_date DESC, rule_version DESC, computed_at DESC LIMIT 1"
                        if (has_version_cols and has_computed_at)
                        else ("ORDER BY as_of_date DESC, rule_version DESC LIMIT 1" if has_version_cols else "LIMIT 1")
                    )
                    rows = conn.execute(
                        f"SELECT * FROM reconciliation_results WHERE merchant_id = ? AND order_id = ? {latest_order_clause}",
                        (merchant_id, order_id),
                    ).fetchall()
                elif has_version_cols:
                    latest_order = (
                        "as_of_date DESC, rule_version DESC, computed_at DESC"
                        if has_computed_at
                        else "as_of_date DESC, rule_version DESC"
                    )
                    latest = conn.execute(
                        f"""
                        SELECT as_of_date, rule_version
                        FROM reconciliation_results
                        WHERE merchant_id = ?
                        ORDER BY {latest_order}
                        LIMIT 1
                        """,
                        (merchant_id,),
                    ).fetchone()
                    if latest is not None:
                        rows = conn.execute(
                            f"""
                            SELECT * FROM reconciliation_results
                            WHERE merchant_id = ? AND as_of_date = ? AND rule_version = ?
                            {order_clause}
                            """,
                            (merchant_id, str(latest["as_of_date"]), str(latest["rule_version"])),
                        ).fetchall()
                    else:
                        rows = []
                else:
                    rows = conn.execute(
                        f"SELECT * FROM reconciliation_results WHERE merchant_id = ? {order_clause}",
                        (merchant_id,),
                    ).fetchall()
                for r in rows:
                    r_keys = set(r.keys())
                    if "as_of_date" in r_keys and r["as_of_date"]:
                        resolved_as_of = str(r["as_of_date"])
                    if "rule_version" in r_keys and r["rule_version"]:
                        rule_version = str(r["rule_version"])
                    d = dict(r)
                    d.pop("evidence_json", None)
                    orders_rows.append(_sanitize_row(d, allowlist=[merchant_id, str(r["order_id"])]))
                if order_id:
                    ev_rows = conn.execute(
                        "SELECT source_record_id FROM evidence_links WHERE merchant_id = ? AND order_id = ?",
                        (merchant_id, order_id),
                    ).fetchall()
                    evidence_ids.extend(str(e["source_record_id"]) for e in ev_rows)
            finally:
                conn.close()

        allowlist = [merchant_id] + ([order_id] if order_id else []) + evidence_ids
        payments = self._read_csv_filtered(
            "data/payments.csv",
            lambda r: r.get("merchant_id") == merchant_id
            and (not order_id or r.get("order_id") == order_id),
            allowlist=allowlist,
            limit=None,
        )
        txn_ids = {str(p.get("provider_txn_id") or "") for p in payments if p.get("provider_txn_id")}
        order_refs = {str(p.get("provider_order_ref") or "") for p in payments if p.get("provider_order_ref")}
        if order_id:
            order_refs.add(order_id)

        refunds = self._read_csv_filtered(
            "data/refunds.csv",
            lambda r: r.get("merchant_id") == merchant_id
            and (not order_id or r.get("order_id") == order_id),
            allowlist=allowlist,
            limit=None,
        )
        settlement_lines = self._read_csv_filtered(
            "data/settlement_lines.csv",
            lambda r: r.get("merchant_id") == merchant_id
            and (
                not order_id
                or str(r.get("provider_txn_id") or "") in txn_ids
                or str(r.get("channel_order_ref") or "") in order_refs
            ),
            allowlist=allowlist,
            limit=None,
        )
        contracts = self._read_csv_filtered(
            "reference/merchant_provider_contracts.csv",
            lambda r: r.get("merchant_id") == merchant_id,
            allowlist=allowlist,
            limit=None,
        )

        if not orders_rows and not payments and not contracts:
            return None

        for p in payments:
            if p.get("payment_id"):
                evidence_ids.append(str(p["payment_id"]))
        for rf in refunds:
            if rf.get("refund_id"):
                evidence_ids.append(str(rf["refund_id"]))
        for sl in settlement_lines:
            if sl.get("line_id"):
                evidence_ids.append(str(sl["line_id"]))
        for ct in contracts:
            if ct.get("contract_id"):
                evidence_ids.append(str(ct["contract_id"]))

        unique_evidence = tuple(dict.fromkeys(eid for eid in evidence_ids if eid))
        digest = hashlib.sha256(
            f"{merchant_id}:{order_id}:{resolved_as_of}:{rule_version}:{len(payments)}:{len(settlement_lines)}".encode(
                "utf-8"
            )
        ).hexdigest()[:12]
        snapshot_id = f"snap-{merchant_id.lower()}-{digest}"

        return SnapshotData(
            snapshot_id=snapshot_id,
            merchant_id=merchant_id,
            order_id=order_id,
            as_of_date=resolved_as_of,
            rule_version=rule_version,
            tables={
                "orders": tuple(orders_rows),
                "payments": payments,
                "refunds": refunds,
                "settlement_lines": settlement_lines,
                "contracts": contracts,
            },
            evidence_ids=unique_evidence,
        )
