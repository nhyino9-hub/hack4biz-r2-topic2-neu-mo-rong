"""Read-write SQLite adapter persisting Package 3 operational tables safely alongside B1 results."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.application.errors import (
    ConflictError,
    ResourceNotFoundError,
    StorageUnavailableError,
)
from app.pii import mask_text

_OPS_DDL = """
CREATE TABLE IF NOT EXISTS merchant_policies (
    merchant_id     TEXT PRIMARY KEY,
    approval_policy TEXT NOT NULL,
    updated_at      TEXT NOT NULL,
    updated_by      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_approvals (
    approval_id           TEXT PRIMARY KEY,
    order_id              TEXT NOT NULL,
    merchant_id           TEXT NOT NULL,
    approval_policy       TEXT NOT NULL,
    step                  INTEGER NOT NULL,
    status                TEXT NOT NULL,
    approver_1            TEXT NOT NULL,
    approver_2            TEXT,
    expected_exposure_vnd INTEGER NOT NULL,
    note                  TEXT NOT NULL,
    idempotency_key       TEXT UNIQUE,
    created_at            TEXT NOT NULL,
    updated_at            TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_order_approvals_order
    ON order_approvals (merchant_id, order_id, created_at);

CREATE TABLE IF NOT EXISTS order_case_closures (
    closure_id        TEXT PRIMARY KEY,
    order_id          TEXT NOT NULL UNIQUE,
    merchant_id       TEXT NOT NULL,
    root_cause_code   TEXT NOT NULL,
    open_exposure_vnd INTEGER NOT NULL,
    reason            TEXT NOT NULL,
    confirmed_step2   INTEGER NOT NULL,
    closed_by         TEXT NOT NULL,
    closed_at         TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_case_closures_merchant
    ON order_case_closures (merchant_id, closed_at);

CREATE TABLE IF NOT EXISTS simulated_orders (
    order_id             TEXT PRIMARY KEY,
    merchant_id          TEXT NOT NULL,
    channel_code         TEXT NOT NULL,
    order_time           TEXT NOT NULL,
    as_of_date           TEXT NOT NULL,
    gmv_vnd              INTEGER NOT NULL,
    customer_payable_vnd INTEGER NOT NULL,
    open_exposure_vnd    INTEGER NOT NULL,
    root_cause_code      TEXT NOT NULL,
    is_exception         INTEGER NOT NULL,
    priority             TEXT NOT NULL,
    approval_level       INTEGER NOT NULL,
    approval_status      TEXT NOT NULL,
    changes_books        INTEGER NOT NULL,
    owner_team           TEXT NOT NULL,
    is_simulated         INTEGER NOT NULL DEFAULT 1,
    batch_id             TEXT NOT NULL,
    created_at           TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_simulated_orders_merchant
    ON simulated_orders (merchant_id, as_of_date);

CREATE TABLE IF NOT EXISTS alert_dispatches (
    dispatch_id   TEXT PRIMARY KEY,
    merchant_id   TEXT NOT NULL,
    channel       TEXT NOT NULL,
    dedupe_key    TEXT NOT NULL,
    status        TEXT NOT NULL,
    summary_text  TEXT NOT NULL,
    dispatched_at TEXT NOT NULL,
    actor         TEXT NOT NULL,
    UNIQUE (merchant_id, dedupe_key)
);

CREATE INDEX IF NOT EXISTS idx_alert_dispatches_merchant
    ON alert_dispatches (merchant_id, dispatched_at);
"""


def _approval_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "approval_id": str(row["approval_id"]),
        "order_id": str(row["order_id"]),
        "merchant_id": str(row["merchant_id"]),
        "approval_policy": str(row["approval_policy"]),
        "step": int(row["step"]),
        "status": str(row["status"]),
        "approver_1": str(row["approver_1"]),
        "approver_2": str(row["approver_2"]) if row["approver_2"] is not None else None,
        "expected_exposure_vnd": int(row["expected_exposure_vnd"]),
        "note": str(row["note"]),
        "idempotency_key": str(row["idempotency_key"]) if row["idempotency_key"] is not None else None,
        "created_at": str(row["created_at"]),
        "updated_at": str(row["updated_at"]),
    }


def _closure_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "closure_id": str(row["closure_id"]),
        "order_id": str(row["order_id"]),
        "merchant_id": str(row["merchant_id"]),
        "root_cause_code": str(row["root_cause_code"]),
        "open_exposure_vnd": int(row["open_exposure_vnd"]),
        "status": "MANUALLY_CLOSED",
        "reason": str(row["reason"]),
        "confirmed_step2": bool(row["confirmed_step2"]),
        "closed_by": str(row["closed_by"]),
        "closed_at": str(row["closed_at"]),
    }


def _sim_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "order_id": str(row["order_id"]),
        "merchant_id": str(row["merchant_id"]),
        "channel_code": str(row["channel_code"]),
        "order_time": str(row["order_time"]),
        "as_of_date": str(row["as_of_date"]),
        "gmv_vnd": int(row["gmv_vnd"]),
        "customer_payable_vnd": int(row["customer_payable_vnd"]),
        "open_exposure_vnd": int(row["open_exposure_vnd"]),
        "root_cause_code": str(row["root_cause_code"]),
        "is_exception": bool(row["is_exception"]),
        "priority": str(row["priority"]),
        "approval_level": int(row["approval_level"]),
        "approval_status": str(row["approval_status"]),
        "changes_books": bool(row["changes_books"]),
        "owner_team": str(row["owner_team"]),
        "is_simulated": bool(row["is_simulated"]),
        "batch_id": str(row["batch_id"]),
        "created_at": str(row["created_at"]),
    }


class SqliteOpsStore:
    """Implements OpsWriteRepository against SQLite output DB without mutating B1 KPI invariants."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)

    def _connect_rw(self) -> sqlite3.Connection:
        if not self.db_path.is_file():
            raise StorageUnavailableError(
                "output database not initialized; run `python -m app.cli run`"
            )
        try:
            connection = sqlite3.connect(str(self.db_path), timeout=5.0)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA busy_timeout = 5000")
            connection.executescript(_OPS_DDL)
            return connection
        except sqlite3.Error as exc:
            raise StorageUnavailableError(
                "output database unavailable for operational storage"
            ) from exc

    @staticmethod
    def _insert_audit(
        connection: sqlite3.Connection,
        *,
        at: str,
        actor: str,
        action: str,
        order_id: str,
        merchant_id: str,
        source_record_ids: list[str],
    ) -> str:
        audit_id = f"AUD-{uuid4().hex[:12].upper()}"
        connection.execute(
            "INSERT INTO audit_logs "
            "(audit_id, at, actor, action, order_id, merchant_id, source_record_ids_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                audit_id,
                at,
                mask_text(actor)[:100],
                mask_text(action)[:500],
                order_id,
                merchant_id,
                json.dumps(source_record_ids),
            ),
        )
        return audit_id

    def get_merchant_meta(self, merchant_id: str) -> dict[str, Any] | None:
        try:
            with closing(self._connect_rw()) as conn:
                row = conn.execute(
                    "SELECT merchant_id, trade_name, business_type, channels_json "
                    "FROM merchants WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                if row is None:
                    return None
                return {
                    "merchant_id": str(row["merchant_id"]),
                    "trade_name": str(row["trade_name"]),
                    "business_type": str(row["business_type"]),
                    "channels": json.loads(row["channels_json"]),
                }
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to query merchant metadata") from exc

    def get_policy(self, merchant_id: str) -> dict[str, Any] | None:
        try:
            with closing(self._connect_rw()) as conn:
                m_row = conn.execute(
                    "SELECT merchant_id, business_type FROM merchants WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                if m_row is None:
                    return None
                p_row = conn.execute(
                    "SELECT merchant_id, approval_policy, updated_at, updated_by "
                    "FROM merchant_policies WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                business_type = str(m_row["business_type"])
                default_policy = (
                    "SOLE_OWNER_2STEP" if business_type == "household" else "DUAL_CONTROL"
                )
                if p_row is None:
                    return {
                        "merchant_id": merchant_id,
                        "business_type": business_type,
                        "approval_policy": default_policy,
                        "updated_at": "",
                        "updated_by": "system_default",
                    }
                return {
                    "merchant_id": merchant_id,
                    "business_type": business_type,
                    "approval_policy": str(p_row["approval_policy"]),
                    "updated_at": str(p_row["updated_at"]),
                    "updated_by": str(p_row["updated_by"]),
                }
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to read merchant policy") from exc

    def set_policy(
        self,
        *,
        merchant_id: str,
        approval_policy: str,
        updated_by: str,
        updated_at: str,
    ) -> dict[str, Any]:
        safe_actor = mask_text(updated_by)[:100]
        try:
            with closing(self._connect_rw()) as conn:
                m_row = conn.execute(
                    "SELECT merchant_id, business_type FROM merchants WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                if m_row is None:
                    raise ResourceNotFoundError("merchant not found")
                with conn:
                    conn.execute(
                        "INSERT INTO merchant_policies (merchant_id, approval_policy, updated_at, updated_by) "
                        "VALUES (?, ?, ?, ?) "
                        "ON CONFLICT(merchant_id) DO UPDATE SET "
                        "approval_policy = excluded.approval_policy, "
                        "updated_at = excluded.updated_at, "
                        "updated_by = excluded.updated_by",
                        (merchant_id, approval_policy, updated_at, safe_actor),
                    )
                    self._insert_audit(
                        conn,
                        at=updated_at,
                        actor=safe_actor,
                        action=f"POLICY_UPDATED:{approval_policy}",
                        order_id="POLICY",
                        merchant_id=merchant_id,
                        source_record_ids=[f"POLICY:{merchant_id}"],
                    )
                return {
                    "merchant_id": merchant_id,
                    "business_type": str(m_row["business_type"]),
                    "approval_policy": approval_policy,
                    "updated_at": updated_at,
                    "updated_by": safe_actor,
                }
        except (ResourceNotFoundError, StorageUnavailableError):
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to persist merchant policy") from exc

    def get_order_ops_snapshot(self, order_id: str) -> dict[str, Any] | None:
        try:
            with closing(self._connect_rw()) as conn:
                row = conn.execute(
                    "SELECT order_id, merchant_id, channel_code, root_cause_code, "
                    "open_exposure_vnd, approval_level, approval_status, changes_books, "
                    "is_exception, priority, as_of_date, rule_version "
                    "FROM reconciliation_results WHERE order_id = ? "
                    "ORDER BY as_of_date DESC, rule_version DESC, computed_at DESC LIMIT 1",
                    (order_id,),
                ).fetchone()
                if row is None:
                    return None
                merchant_id = str(row["merchant_id"])
                m_row = conn.execute(
                    "SELECT business_type FROM merchants WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                business_type = str(m_row["business_type"]) if m_row is not None else "company"
                p_row = conn.execute(
                    "SELECT approval_policy FROM merchant_policies WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                effective_policy = (
                    str(p_row["approval_policy"])
                    if p_row is not None
                    else ("SOLE_OWNER_2STEP" if business_type == "household" else "DUAL_CONTROL")
                )
                closure_row = conn.execute(
                    "SELECT * FROM order_case_closures WHERE order_id = ?",
                    (order_id,),
                ).fetchone()
                approval_rows = conn.execute(
                    "SELECT * FROM order_approvals WHERE order_id = ? ORDER BY created_at ASC, rowid ASC",
                    (order_id,),
                ).fetchall()
                return {
                    "order_id": str(row["order_id"]),
                    "merchant_id": merchant_id,
                    "business_type": business_type,
                    "approval_policy": effective_policy,
                    "channel_code": str(row["channel_code"]),
                    "root_cause_code": str(row["root_cause_code"]),
                    "open_exposure_vnd": int(row["open_exposure_vnd"]),
                    "approval_level": int(row["approval_level"]),
                    "approval_status": str(row["approval_status"]),
                    "changes_books": bool(row["changes_books"]),
                    "is_exception": bool(row["is_exception"]),
                    "priority": str(row["priority"]),
                    "as_of_date": str(row["as_of_date"]),
                    "rule_version": str(row["rule_version"]),
                    "closure": _closure_row_to_dict(closure_row) if closure_row is not None else None,
                    "approvals": [_approval_row_to_dict(a) for a in approval_rows],
                }
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to query order operational state") from exc

    def find_approval_by_idempotency_key(self, idempotency_key: str) -> dict[str, Any] | None:
        try:
            with closing(self._connect_rw()) as conn:
                row = conn.execute(
                    "SELECT * FROM order_approvals WHERE idempotency_key = ?",
                    (idempotency_key,),
                ).fetchone()
                return _approval_row_to_dict(row) if row is not None else None
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to lookup approval idempotency key") from exc

    def list_order_approvals(self, order_id: str) -> list[dict[str, Any]]:
        try:
            with closing(self._connect_rw()) as conn:
                rows = conn.execute(
                    "SELECT * FROM order_approvals WHERE order_id = ? ORDER BY created_at ASC, rowid ASC",
                    (order_id,),
                ).fetchall()
                return [_approval_row_to_dict(r) for r in rows]
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to list order approvals") from exc

    def list_merchant_approver_names(self, merchant_id: str) -> list[str]:
        try:
            with closing(self._connect_rw()) as conn:
                rows = conn.execute(
                    "SELECT approver_1, approver_2 FROM order_approvals "
                    "WHERE merchant_id = ? AND status != 'REJECTED' ORDER BY created_at DESC LIMIT 100",
                    (merchant_id,),
                ).fetchall()
                names: list[str] = []
                for row in rows:
                    for col in ("approver_1", "approver_2"):
                        val = str(row[col] or "").strip()
                        if val:
                            names.append(mask_text(val)[:120])
                return names
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to list merchant approver names") from exc

    def record_approval(
        self,
        *,
        approval_id: str,
        order_id: str,
        merchant_id: str,
        approval_policy: str,
        step: int,
        status: str,
        approver_1: str,
        approver_2: str | None,
        expected_exposure_vnd: int,
        note: str,
        idempotency_key: str | None,
        at: str,
        audit_actor: str,
        audit_action: str,
    ) -> dict[str, Any]:
        safe_a1 = mask_text(approver_1)[:120]
        safe_a2 = mask_text(approver_2)[:120] if approver_2 is not None else None
        safe_note = mask_text(note)[:500]
        try:
            with closing(self._connect_rw()) as conn:
                with conn:
                    conn.execute(
                        "INSERT INTO order_approvals "
                        "(approval_id, order_id, merchant_id, approval_policy, step, status, "
                        "approver_1, approver_2, expected_exposure_vnd, note, idempotency_key, "
                        "created_at, updated_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            approval_id,
                            order_id,
                            merchant_id,
                            approval_policy,
                            step,
                            status,
                            safe_a1,
                            safe_a2,
                            int(expected_exposure_vnd),
                            safe_note,
                            idempotency_key,
                            at,
                            at,
                        ),
                    )
                    conn.execute(
                        "UPDATE reconciliation_results SET approval_status = ? "
                        "WHERE order_id = ? AND merchant_id = ?",
                        (status, order_id, merchant_id),
                    )
                    conn.execute(
                        "UPDATE action_proposals SET status = ? "
                        "WHERE order_id = ? AND merchant_id = ?",
                        (status, order_id, merchant_id),
                    )
                    audit_id = self._insert_audit(
                        conn,
                        at=at,
                        actor=audit_actor,
                        action=audit_action,
                        order_id=order_id,
                        merchant_id=merchant_id,
                        source_record_ids=[approval_id],
                    )
            return {
                "approval_id": approval_id,
                "order_id": order_id,
                "merchant_id": merchant_id,
                "approval_policy": approval_policy,
                "step": step,
                "status": status,
                "approver_1": safe_a1,
                "approver_2": safe_a2,
                "expected_exposure_vnd": int(expected_exposure_vnd),
                "note": safe_note,
                "idempotency_key": idempotency_key,
                "created_at": at,
                "updated_at": at,
                "audit_id": audit_id,
                "idempotent_replay": False,
            }
        except sqlite3.IntegrityError as exc:
            raise ConflictError("Duplicate idempotency_key conflict while recording approval.") from exc
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to persist order approval") from exc

    def record_manual_close(
        self,
        *,
        closure_id: str,
        order_id: str,
        merchant_id: str,
        root_cause_code: str,
        open_exposure_vnd: int,
        reason: str,
        confirmed_step2: bool,
        closed_by: str,
        closed_at: str,
    ) -> dict[str, Any]:
        safe_reason = mask_text(reason)[:500]
        safe_actor = mask_text(closed_by)[:120]
        try:
            with closing(self._connect_rw()) as conn:
                with conn:
                    conn.execute(
                        "INSERT INTO order_case_closures "
                        "(closure_id, order_id, merchant_id, root_cause_code, open_exposure_vnd, "
                        "reason, confirmed_step2, closed_by, closed_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            closure_id,
                            order_id,
                            merchant_id,
                            root_cause_code,
                            int(open_exposure_vnd),
                            safe_reason,
                            int(bool(confirmed_step2)),
                            safe_actor,
                            closed_at,
                        ),
                    )
                    audit_id = self._insert_audit(
                        conn,
                        at=closed_at,
                        actor=safe_actor,
                        action=f"MANUAL_CLOSE: {safe_reason}",
                        order_id=order_id,
                        merchant_id=merchant_id,
                        source_record_ids=[closure_id],
                    )
            return {
                "closure_id": closure_id,
                "order_id": order_id,
                "merchant_id": merchant_id,
                "root_cause_code": root_cause_code,
                "open_exposure_vnd": int(open_exposure_vnd),
                "status": "MANUALLY_CLOSED",
                "reason": safe_reason,
                "confirmed_step2": bool(confirmed_step2),
                "closed_by": safe_actor,
                "closed_at": closed_at,
                "audit_id": audit_id,
                "match_rate_unchanged": True,
            }
        except sqlite3.IntegrityError as exc:
            raise ConflictError("Order has already been manually closed.") from exc
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to persist manual case closure") from exc

    def get_daily_summary_inputs(self, merchant_id: str) -> dict[str, Any] | None:
        try:
            with closing(self._connect_rw()) as conn:
                m_row = conn.execute(
                    "SELECT merchant_id, trade_name, business_type, channels_json "
                    "FROM merchants WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchone()
                if m_row is None:
                    return None
                latest = conn.execute(
                    "SELECT as_of_date, rule_version FROM reconciliation_results "
                    "WHERE merchant_id = ? "
                    "ORDER BY as_of_date DESC, rule_version DESC, computed_at DESC LIMIT 1",
                    (merchant_id,),
                ).fetchone()
                base_as_of = str(latest["as_of_date"]) if latest is not None else "2026-12-02"
                base_orders: list[dict[str, Any]] = []
                if latest is not None:
                    rows = conn.execute(
                        "SELECT order_id, channel_code, root_cause_code, is_exception, priority, "
                        "open_exposure_vnd, customer_payable_vnd, contractual_net_vnd, "
                        "estimated_net_vnd, approval_status "
                        "FROM reconciliation_results "
                        "WHERE merchant_id = ? AND as_of_date = ? AND rule_version = ?",
                        (merchant_id, latest["as_of_date"], latest["rule_version"]),
                    ).fetchall()
                    base_orders = [dict(r) for r in rows]

                closed_rows = conn.execute(
                    "SELECT order_id FROM order_case_closures WHERE merchant_id = ?",
                    (merchant_id,),
                ).fetchall()
                closed_order_ids = {str(r["order_id"]) for r in closed_rows}

                sim_rows = conn.execute(
                    "SELECT * FROM simulated_orders WHERE merchant_id = ? ORDER BY created_at ASC, order_id ASC",
                    (merchant_id,),
                ).fetchall()
                simulated = [_sim_row_to_dict(r) for r in sim_rows]

                return {
                    "merchant_id": merchant_id,
                    "trade_name": str(m_row["trade_name"]),
                    "business_type": str(m_row["business_type"]),
                    "base_as_of_date": base_as_of,
                    "base_orders": base_orders,
                    "closed_order_ids": closed_order_ids,
                    "simulated_orders": simulated,
                }
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to read daily summary inputs") from exc

    def append_simulated_orders(
        self,
        *,
        merchant_id: str,
        rows: list[dict[str, Any]],
        actor: str,
        at: str,
    ) -> dict[str, Any]:
        safe_actor = mask_text(actor)[:100]
        try:
            with closing(self._connect_rw()) as conn:
                m_row = conn.execute(
                    "SELECT 1 FROM merchants WHERE merchant_id = ?", (merchant_id,)
                ).fetchone()
                if m_row is None:
                    raise ResourceNotFoundError("merchant not found")
                with conn:
                    conn.executemany(
                        "INSERT INTO simulated_orders "
                        "(order_id, merchant_id, channel_code, order_time, as_of_date, "
                        "gmv_vnd, customer_payable_vnd, open_exposure_vnd, root_cause_code, "
                        "is_exception, priority, approval_level, approval_status, changes_books, "
                        "owner_team, is_simulated, batch_id, created_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)",
                        [
                            (
                                r["order_id"],
                                merchant_id,
                                r["channel_code"],
                                r["order_time"],
                                r["as_of_date"],
                                int(r["gmv_vnd"]),
                                int(r["customer_payable_vnd"]),
                                int(r["open_exposure_vnd"]),
                                r["root_cause_code"],
                                int(bool(r["is_exception"])),
                                r["priority"],
                                int(r["approval_level"]),
                                r["approval_status"],
                                int(bool(r["changes_books"])),
                                r["owner_team"],
                                r["batch_id"],
                                at,
                            )
                            for r in rows
                        ],
                    )
                    self._insert_audit(
                        conn,
                        at=at,
                        actor=safe_actor,
                        action=f"MCP_MOCK_SYNC (+{len(rows)} simulated orders)",
                        order_id="MCP_SYNC",
                        merchant_id=merchant_id,
                        source_record_ids=[str(r["order_id"]) for r in rows],
                    )
                all_sim = conn.execute(
                    "SELECT * FROM simulated_orders WHERE merchant_id = ? ORDER BY created_at ASC, order_id ASC",
                    (merchant_id,),
                ).fetchall()
                return {
                    "added_count": len(rows),
                    "total_simulated_count": len(all_sim),
                    "orders": [_sim_row_to_dict(r) for r in all_sim],
                }
        except (ResourceNotFoundError, StorageUnavailableError):
            raise
        except sqlite3.IntegrityError as exc:
            raise ConflictError("Duplicate simulated order_id encountered during MCP sync.") from exc
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to persist simulated MCP orders") from exc

    def reset_simulated_orders(
        self,
        *,
        merchant_id: str,
        actor: str,
        at: str,
    ) -> dict[str, Any]:
        safe_actor = mask_text(actor)[:100]
        try:
            with closing(self._connect_rw()) as conn:
                m_row = conn.execute(
                    "SELECT 1 FROM merchants WHERE merchant_id = ?", (merchant_id,)
                ).fetchone()
                if m_row is None:
                    raise ResourceNotFoundError("merchant not found")
                with conn:
                    cur = conn.execute(
                        "DELETE FROM simulated_orders WHERE merchant_id = ?",
                        (merchant_id,),
                    )
                    removed = int(cur.rowcount or 0)
                    self._insert_audit(
                        conn,
                        at=at,
                        actor=safe_actor,
                        action=f"MCP_MOCK_RESET (-{removed} simulated orders)",
                        order_id="MCP_RESET",
                        merchant_id=merchant_id,
                        source_record_ids=[f"RESET:{merchant_id}"],
                    )
                return {"removed_count": removed, "total_simulated_count": 0}
        except (ResourceNotFoundError, StorageUnavailableError):
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to reset simulated MCP orders") from exc

    def list_simulated_orders(self, merchant_id: str) -> list[dict[str, Any]]:
        try:
            with closing(self._connect_rw()) as conn:
                m_row = conn.execute(
                    "SELECT 1 FROM merchants WHERE merchant_id = ?", (merchant_id,)
                ).fetchone()
                if m_row is None:
                    raise ResourceNotFoundError("merchant not found")
                rows = conn.execute(
                    "SELECT * FROM simulated_orders WHERE merchant_id = ? ORDER BY created_at ASC, order_id ASC",
                    (merchant_id,),
                ).fetchall()
                return [_sim_row_to_dict(r) for r in rows]
        except (ResourceNotFoundError, StorageUnavailableError):
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to list simulated orders") from exc

    @staticmethod
    def _scoped_alert_key(merchant_id: str, dedupe_key: str) -> str:
        prefix = f"{merchant_id}::"
        return dedupe_key if dedupe_key.startswith(prefix) else f"{prefix}{dedupe_key}"

    @staticmethod
    def _unscope_alert_key(merchant_id: str, stored_key: str) -> str:
        prefix = f"{merchant_id}::"
        return stored_key[len(prefix) :] if stored_key.startswith(prefix) else stored_key

    def find_alert_by_dedupe_key(
        self, merchant_id: str, dedupe_key: str
    ) -> dict[str, Any] | None:
        scoped = self._scoped_alert_key(merchant_id, dedupe_key)
        try:
            with closing(self._connect_rw()) as conn:
                row = conn.execute(
                    "SELECT * FROM alert_dispatches "
                    "WHERE merchant_id = ? AND dedupe_key IN (?, ?) LIMIT 1",
                    (merchant_id, scoped, dedupe_key),
                ).fetchone()
                if row is None or str(row["merchant_id"]) != merchant_id:
                    return None
                return {
                    "dispatch_id": str(row["dispatch_id"]),
                    "merchant_id": str(row["merchant_id"]),
                    "channel": str(row["channel"]),
                    "dedupe_key": self._unscope_alert_key(
                        merchant_id, str(row["dedupe_key"])
                    ),
                    "status": str(row["status"]),
                    "summary_text": str(row["summary_text"]),
                    "dispatched_at": str(row["dispatched_at"]),
                    "actor": str(row["actor"]),
                }
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to query alert dedupe key") from exc

    def record_alert_dispatch(
        self,
        *,
        dispatch_id: str,
        merchant_id: str,
        channel: str,
        dedupe_key: str,
        status: str,
        summary_text: str,
        dispatched_at: str,
        actor: str,
    ) -> dict[str, Any]:
        safe_summary = mask_text(summary_text)[:1000]
        safe_actor = mask_text(actor)[:100]
        scoped_key = self._scoped_alert_key(merchant_id, dedupe_key)
        try:
            with closing(self._connect_rw()) as conn:
                with conn:
                    conn.execute(
                        "INSERT INTO alert_dispatches "
                        "(dispatch_id, merchant_id, channel, dedupe_key, status, summary_text, dispatched_at, actor) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            dispatch_id,
                            merchant_id,
                            channel,
                            scoped_key,
                            status,
                            safe_summary,
                            dispatched_at,
                            safe_actor,
                        ),
                    )
                    self._insert_audit(
                        conn,
                        at=dispatched_at,
                        actor=safe_actor,
                        action=f"ALERT_DISPATCH:{channel}:{status}",
                        order_id="ALERT",
                        merchant_id=merchant_id,
                        source_record_ids=[dispatch_id],
                    )
            return {
                "dispatch_id": dispatch_id,
                "merchant_id": merchant_id,
                "channel": channel,
                "dedupe_key": self._unscope_alert_key(merchant_id, scoped_key),
                "status": status,
                "summary_text": safe_summary,
                "dispatched_at": dispatched_at,
                "actor": safe_actor,
            }
        except sqlite3.IntegrityError:
            existing = self.find_alert_by_dedupe_key(merchant_id, dedupe_key)
            if existing is not None:
                return existing
            raise ConflictError("Duplicate alert dedupe key conflict.")
        except StorageUnavailableError:
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("failed to persist alert dispatch") from exc
