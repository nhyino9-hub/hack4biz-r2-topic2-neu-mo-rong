from __future__ import annotations

import json
import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.application.errors import StorageUnavailableError
from app.application.ports import WriteTransaction
from app.persistence.migrations import ensure_write_schema, reset_demo_roles

CONSENT_PURPOSES = ("vpbank_sharing", "ai_explanation")
PROPOSAL_SELECT_COLUMNS = (
    "p.action_id, p.order_id, p.merchant_id, "
    "COALESCE(r.root_cause_code, p.root_cause_code) AS root_cause_code, "
    "p.amount_vnd, p.owner_team, p.approval_level, p.changes_books, "
    "p.status, p.evidence_json, p.created_at, p.rule_version, p.as_of_date, "
    "p.submitted_by_actor_id, p.submitted_at, p.decided_at, p.rejection_reason, "
    "p.version, p.stale, p.stale_at, p.superseded_by_action_id"
)
PROPOSAL_FROM_JOIN = (
    "FROM action_proposals p LEFT JOIN reconciliation_results r "
    "ON r.order_id = p.order_id "
    "AND r.as_of_date = p.as_of_date "
    "AND r.rule_version = p.rule_version "
)
PROPOSAL_UPDATABLE_COLUMNS = frozenset(
    {
        "status",
        "submitted_by_actor_id",
        "submitted_at",
        "decided_at",
        "rejection_reason",
        "version",
        "stale",
        "stale_at",
        "superseded_by_action_id",
    }
)


class SqliteWriteTransaction:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def get_actor(self, actor_id: str) -> dict | None:
        row = self._connection.execute(
            "SELECT actor_id, display_name, role, merchant_id, role_id "
            "FROM demo_actors WHERE actor_id = ?",
            (actor_id,),
        ).fetchone()
        return dict(row) if row is not None else None

    def list_actors(self, merchant_id: str | None = None) -> list[dict]:
        if merchant_id is None:
            rows = self._connection.execute(
                "SELECT actor_id, display_name, role, merchant_id, role_id "
                "FROM demo_actors ORDER BY merchant_id, rowid"
            ).fetchall()
        else:
            rows = self._connection.execute(
                "SELECT actor_id, display_name, role, merchant_id, role_id "
                "FROM demo_actors WHERE merchant_id = ? ORDER BY rowid",
                (merchant_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def _role_permissions(self, role_id: str) -> list[str]:
        rows = self._connection.execute(
            "SELECT permission FROM role_permissions WHERE role_id = ? "
            "ORDER BY permission",
            (role_id,),
        ).fetchall()
        return [row["permission"] for row in rows]

    def get_role(self, role_id: str) -> dict | None:
        row = self._connection.execute(
            "SELECT role_id, merchant_id, name, is_template "
            "FROM merchant_roles WHERE role_id = ?",
            (role_id,),
        ).fetchone()
        if row is None:
            return None
        role = dict(row)
        role["permissions"] = self._role_permissions(role_id)
        return role

    def list_roles(self, merchant_id: str) -> list[dict]:
        rows = self._connection.execute(
            "SELECT r.role_id, r.name, r.is_template, "
            "(SELECT count(*) FROM demo_actors a WHERE a.role_id = r.role_id) "
            "AS actor_count FROM merchant_roles r "
            "WHERE r.merchant_id = ? ORDER BY r.rowid",
            (merchant_id,),
        ).fetchall()
        return [
            {
                "role_id": row["role_id"],
                "name": row["name"],
                "is_template": bool(row["is_template"]),
                "permissions": self._role_permissions(row["role_id"]),
                "actor_count": int(row["actor_count"]),
            }
            for row in rows
        ]

    def get_role_by_name(
        self, merchant_id: str, name: str, exclude_role_id: str | None = None
    ) -> dict | None:
        if exclude_role_id is None:
            row = self._connection.execute(
                "SELECT role_id FROM merchant_roles "
                "WHERE merchant_id = ? AND name = ?",
                (merchant_id, name),
            ).fetchone()
        else:
            row = self._connection.execute(
                "SELECT role_id FROM merchant_roles "
                "WHERE merchant_id = ? AND name = ? AND role_id <> ?",
                (merchant_id, name, exclude_role_id),
            ).fetchone()
        return dict(row) if row is not None else None

    def insert_role(
        self,
        merchant_id: str,
        role_id: str,
        name: str,
        is_template: bool,
        permissions: list[str],
    ) -> None:
        self._connection.execute(
            "INSERT INTO merchant_roles "
            "(role_id, merchant_id, name, is_template) VALUES (?, ?, ?, ?)",
            (role_id, merchant_id, name, int(bool(is_template))),
        )
        for permission in permissions:
            self._connection.execute(
                "INSERT OR IGNORE INTO role_permissions (role_id, permission) "
                "VALUES (?, ?)",
                (role_id, permission),
            )

    def update_role(
        self,
        role_id: str,
        merchant_id: str,
        name: str,
        permissions: list[str],
    ) -> bool:
        cursor = self._connection.execute(
            "UPDATE merchant_roles SET name = ? "
            "WHERE role_id = ? AND merchant_id = ?",
            (name, role_id, merchant_id),
        )
        if cursor.rowcount == 0:
            return False
        self._connection.execute(
            "DELETE FROM role_permissions WHERE role_id = ?", (role_id,)
        )
        for permission in permissions:
            self._connection.execute(
                "INSERT OR IGNORE INTO role_permissions (role_id, permission) "
                "VALUES (?, ?)",
                (role_id, permission),
            )
        return True

    def delete_role(self, role_id: str, merchant_id: str) -> bool:
        cursor = self._connection.execute(
            "DELETE FROM merchant_roles WHERE role_id = ? AND merchant_id = ?",
            (role_id, merchant_id),
        )
        if cursor.rowcount == 0:
            return False
        self._connection.execute(
            "DELETE FROM role_permissions WHERE role_id = ?", (role_id,)
        )
        return True

    def count_role_actors(self, role_id: str) -> int:
        row = self._connection.execute(
            "SELECT count(*) FROM demo_actors WHERE role_id = ?", (role_id,)
        ).fetchone()
        return int(row[0])

    def assign_actor_role(
        self, actor_id: str, merchant_id: str, role_id: str
    ) -> bool:
        cursor = self._connection.execute(
            "UPDATE demo_actors SET role_id = ? "
            "WHERE actor_id = ? AND merchant_id = ?",
            (role_id, actor_id, merchant_id),
        )
        return cursor.rowcount > 0

    def get_approval_policy(self, merchant_id: str) -> str:
        row = self._connection.execute(
            "SELECT policy FROM merchant_approval_policy WHERE merchant_id = ?",
            (merchant_id,),
        ).fetchone()
        if row is None or not row["policy"]:
            return "DUAL_CONTROL"
        return str(row["policy"])

    def set_approval_policy(self, merchant_id: str, policy: str) -> None:
        self._connection.execute(
            "INSERT INTO merchant_approval_policy (merchant_id, policy) "
            "VALUES (?, ?) "
            "ON CONFLICT(merchant_id) DO UPDATE SET policy = excluded.policy",
            (merchant_id, policy),
        )

    def reset_roles_and_policy(self) -> None:
        reset_demo_roles(self._connection)

    def get_order(self, order_id: str) -> dict | None:
        row = self._connection.execute(
            "SELECT * FROM reconciliation_results WHERE order_id = ? "
            "ORDER BY as_of_date DESC, rule_version DESC, computed_at DESC LIMIT 1",
            (order_id,),
        ).fetchone()
        return dict(row) if row is not None else None

    def get_proposal(self, action_id: str) -> dict | None:
        row = self._connection.execute(
            f"SELECT {PROPOSAL_SELECT_COLUMNS} {PROPOSAL_FROM_JOIN} "
            "WHERE p.action_id = ?",
            (action_id,),
        ).fetchone()
        return dict(row) if row is not None else None

    def get_latest_proposal(self, order_id: str) -> dict | None:
        row = self._connection.execute(
            f"SELECT {PROPOSAL_SELECT_COLUMNS} {PROPOSAL_FROM_JOIN} "
            "WHERE p.order_id = ? "
            "ORDER BY p.stale ASC, p.as_of_date DESC, p.rule_version DESC, "
            "p.created_at DESC LIMIT 1",
            (order_id,),
        ).fetchone()
        return dict(row) if row is not None else None

    def list_decisions(self, action_id: str) -> list[dict]:
        rows = self._connection.execute(
            "SELECT d.level, d.actor_id, "
            "COALESCE(a.display_name, d.actor_id) AS display_name, "
            "d.decision, d.note, d.created_at "
            "FROM proposal_decisions d "
            "LEFT JOIN demo_actors a ON a.actor_id = d.actor_id "
            "WHERE d.action_id = ? ORDER BY d.level ASC, d.id ASC",
            (action_id,),
        ).fetchall()
        return [dict(row) for row in rows]

    def merchant_exists(self, merchant_id: str) -> bool:
        row = self._connection.execute(
            "SELECT 1 FROM merchants WHERE merchant_id = ?", (merchant_id,)
        ).fetchone()
        return row is not None

    def get_consent(self, merchant_id: str) -> dict | None:
        if not self.merchant_exists(merchant_id):
            return None
        rows = self._connection.execute(
            "SELECT purpose, granted, updated_by, updated_at "
            "FROM merchant_consents WHERE merchant_id = ?",
            (merchant_id,),
        ).fetchall()
        result = {
            "merchant_id": merchant_id,
            "vpbank_sharing": False,
            "ai_explanation": False,
            "updated_at": None,
            "updated_by": None,
        }
        latest: sqlite3.Row | None = None
        for row in rows:
            if row["purpose"] in CONSENT_PURPOSES:
                result[row["purpose"]] = bool(row["granted"])
            if latest is None or (row["updated_at"] or "") >= (
                latest["updated_at"] or ""
            ):
                latest = row
        if latest is not None:
            result["updated_at"] = latest["updated_at"]
            result["updated_by"] = latest["updated_by"]
        return result

    def find_idempotency(
        self, actor_id: str, endpoint: str, key: str
    ) -> dict | None:
        row = self._connection.execute(
            "SELECT actor_id, endpoint, key, request_hash, response_status, "
            "response_body_json, created_at FROM idempotency_keys "
            "WHERE actor_id = ? AND endpoint = ? AND key = ?",
            (actor_id, endpoint, key),
        ).fetchone()
        if row is None:
            return None
        record = dict(row)
        record["response_body"] = json.loads(record.pop("response_body_json"))
        return record

    def update_proposal(
        self, action_id: str, expected_version: int, fields: dict
    ) -> bool:
        if not fields:
            return False
        unknown = set(fields) - PROPOSAL_UPDATABLE_COLUMNS
        if unknown:
            raise ValueError(f"unsupported proposal columns: {sorted(unknown)}")
        assignments = ", ".join(f"{column} = ?" for column in fields)
        params = [*fields.values(), action_id, expected_version]
        cursor = self._connection.execute(
            f"UPDATE action_proposals SET {assignments} "
            "WHERE action_id = ? AND version = ?",
            params,
        )
        return cursor.rowcount > 0

    def insert_decision(
        self,
        action_id: str,
        level: int,
        actor_id: str,
        decision: str,
        note: str | None,
        created_at: str,
    ) -> None:
        self._connection.execute(
            "INSERT INTO proposal_decisions "
            "(action_id, level, actor_id, decision, note, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (action_id, level, actor_id, decision, note, created_at),
        )

    def insert_audit(self, entry: dict) -> None:
        source_ids = entry.get("source_record_ids_json")
        if source_ids is None:
            source_ids = json.dumps(
                entry.get("source_record_ids", []), ensure_ascii=False
            )
        audit_id = entry.get("audit_id") or f"AUD-{uuid.uuid4().hex}"
        self._connection.execute(
            "INSERT INTO audit_logs ("
            "audit_id, at, actor, action, order_id, merchant_id, "
            "source_record_ids_json, role, action_id, before_status, "
            "after_status, reason, idempotency_key) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                audit_id,
                entry["at"],
                entry["actor"],
                entry["action"],
                entry.get("order_id"),
                entry["merchant_id"],
                source_ids,
                entry.get("role"),
                entry.get("action_id"),
                entry.get("before_status"),
                entry.get("after_status"),
                entry.get("reason"),
                entry.get("idempotency_key"),
            ),
        )

    def insert_ai_analysis(self, entry: dict) -> None:
        payload = entry.get("payload")
        if isinstance(payload, dict):
            stored = dict(payload)
            stored.setdefault("order_id", entry["order_id"])
            stored.setdefault("merchant_id", entry["merchant_id"])
            stored.setdefault("created_at", entry["created_at"])
            stored.setdefault("model", entry["model"])
            payload_json = json.dumps(
                stored, ensure_ascii=False, sort_keys=True
            )
        elif isinstance(payload, str):
            payload_json = payload
        else:
            payload_json = json.dumps(
                entry.get("payload_json", {}), ensure_ascii=False, sort_keys=True
            )
        analysis_id = entry.get("analysis_id") or f"AIA-{uuid.uuid4().hex}"
        self._connection.execute(
            "INSERT INTO ai_analyses ("
            "analysis_id, order_id, merchant_id, created_at, model, payload_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                analysis_id,
                entry["order_id"],
                entry["merchant_id"],
                entry["created_at"],
                entry["model"],
                payload_json,
            ),
        )

    def insert_idempotency(
        self,
        actor_id: str,
        endpoint: str,
        key: str,
        request_hash: str,
        response_status: int,
        response_body: dict,
        created_at: str,
    ) -> None:
        body_json = (
            response_body
            if isinstance(response_body, str)
            else json.dumps(response_body, ensure_ascii=False, sort_keys=True)
        )
        self._connection.execute(
            "INSERT INTO idempotency_keys ("
            "actor_id, endpoint, key, request_hash, response_status, "
            "response_body_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                actor_id,
                endpoint,
                key,
                request_hash,
                response_status,
                body_json,
                created_at,
            ),
        )

    def insert_wait(
        self,
        order_id: str,
        merchant_id: str,
        actor_id: str,
        note: str | None,
        created_at: str,
    ) -> None:
        self._connection.execute(
            "INSERT INTO wait_confirmations "
            "(order_id, merchant_id, actor_id, note, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (order_id, merchant_id, actor_id, note, created_at),
        )

    def upsert_consent(
        self,
        merchant_id: str,
        purpose: str,
        granted: bool,
        updated_by: str,
        updated_at: str,
    ) -> None:
        self._connection.execute(
            "INSERT INTO merchant_consents "
            "(merchant_id, purpose, granted, updated_by, updated_at) "
            "VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(merchant_id, purpose) DO UPDATE SET "
            "granted = excluded.granted, "
            "updated_by = excluded.updated_by, "
            "updated_at = excluded.updated_at",
            (merchant_id, purpose, int(bool(granted)), updated_by, updated_at),
        )

    def sync_result_status(
        self, order_id: str, as_of_date: str, rule_version: str, status: str
    ) -> None:
        self._connection.execute(
            "UPDATE reconciliation_results SET approval_status = ? "
            "WHERE order_id = ? AND as_of_date = ? AND rule_version = ?",
            (status, order_id, as_of_date, rule_version),
        )

    def clear_proposal_decisions(self) -> None:
        self._connection.execute("DELETE FROM proposal_decisions")

    def reset_action_proposals(self) -> None:
        self._connection.execute(
            "UPDATE action_proposals SET status = 'PROPOSED', version = 1, "
            "submitted_by_actor_id = NULL, submitted_at = NULL, "
            "decided_at = NULL, rejection_reason = NULL"
        )

    def clear_idempotency_keys(self) -> None:
        self._connection.execute("DELETE FROM idempotency_keys")

    def clear_wait_confirmations(self) -> None:
        self._connection.execute("DELETE FROM wait_confirmations")

    def reset_merchant_consents(self) -> None:
        self._connection.execute("DELETE FROM merchant_consents")

    def sync_reconciliation_approval_statuses(self) -> None:
        self._connection.execute(
            "UPDATE reconciliation_results SET approval_status = COALESCE("
            "(SELECT p.status FROM action_proposals p "
            "WHERE p.order_id = reconciliation_results.order_id "
            "AND p.as_of_date = reconciliation_results.as_of_date "
            "AND p.rule_version = reconciliation_results.rule_version), "
            "CASE WHEN is_exception = 1 THEN 'PROPOSED' ELSE 'NONE' END)"
        )


class SqliteWriteRepository:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        if not self.db_path.is_file():
            raise StorageUnavailableError(
                "output database not initialized; run `python -m app.cli run`"
            )
        connection: sqlite3.Connection | None = None
        try:
            connection = sqlite3.connect(self.db_path, timeout=5.0)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA busy_timeout = 5000")
            ensure_write_schema(connection)
            connection.commit()
            connection.execute("SELECT 1 FROM merchants LIMIT 1").fetchone()
        except sqlite3.Error as exc:
            if connection is not None:
                connection.close()
            raise StorageUnavailableError(
                "output database not initialized or unreadable; "
                "run `python -m app.cli run`"
            ) from exc
        return connection

    @contextmanager
    def transaction(self) -> Iterator[WriteTransaction]:
        connection = self._connect()
        try:
            connection.execute("BEGIN")
            yield SqliteWriteTransaction(connection)
            connection.commit()
        except Exception:
            if connection.in_transaction:
                connection.rollback()
            raise
        finally:
            connection.close()
