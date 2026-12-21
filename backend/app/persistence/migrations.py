from __future__ import annotations

import sqlite3

from app.domain.permissions import (
    DEFAULT_APPROVAL_POLICY,
    PERMISSION_CODES,
    PERMISSION_PROPOSAL_APPROVE_L1,
    PERMISSION_PROPOSAL_SUBMIT,
    PERMISSION_RECONCILIATION_VIEW,
    PERMISSION_VPBANK_SUMMARY_VIEW,
)

ACTION_PROPOSAL_COLUMNS: tuple[tuple[str, str], ...] = (
    ("submitted_by_actor_id", "TEXT"),
    ("submitted_at", "TEXT"),
    ("decided_at", "TEXT"),
    ("rejection_reason", "TEXT"),
    ("version", "INTEGER NOT NULL DEFAULT 1"),
    ("stale", "INTEGER NOT NULL DEFAULT 0"),
    ("stale_at", "TEXT"),
    ("superseded_by_action_id", "TEXT"),
)

AUDIT_LOG_COLUMNS: tuple[tuple[str, str], ...] = (
    ("role", "TEXT"),
    ("action_id", "TEXT"),
    ("before_status", "TEXT"),
    ("after_status", "TEXT"),
    ("reason", "TEXT"),
    ("idempotency_key", "TEXT"),
)

AUDIT_LOG_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id              TEXT PRIMARY KEY,
    at                    TEXT NOT NULL,
    actor                 TEXT NOT NULL,
    action                TEXT NOT NULL,
    order_id              TEXT,
    merchant_id           TEXT NOT NULL,
    source_record_ids_json TEXT NOT NULL,
    role                  TEXT,
    action_id             TEXT,
    before_status         TEXT,
    after_status          TEXT,
    reason                TEXT,
    idempotency_key       TEXT
)
"""

AUDIT_LOG_COLUMN_ORDER = (
    "audit_id",
    "at",
    "actor",
    "action",
    "order_id",
    "merchant_id",
    "source_record_ids_json",
    "role",
    "action_id",
    "before_status",
    "after_status",
    "reason",
    "idempotency_key",
)

NEW_TABLE_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS proposal_decisions (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        action_id  TEXT NOT NULL,
        level      INTEGER NOT NULL,
        actor_id   TEXT NOT NULL,
        decision   TEXT NOT NULL,
        note       TEXT,
        created_at TEXT NOT NULL,
        UNIQUE(action_id, level)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS demo_actors (
        actor_id     TEXT PRIMARY KEY,
        display_name TEXT NOT NULL,
        role         TEXT NOT NULL,
        merchant_id  TEXT NOT NULL,
        role_id      TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS merchant_roles (
        role_id     TEXT PRIMARY KEY,
        merchant_id TEXT NOT NULL,
        name        TEXT NOT NULL,
        is_template INTEGER NOT NULL DEFAULT 0
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS role_permissions (
        role_id    TEXT NOT NULL,
        permission TEXT NOT NULL,
        PRIMARY KEY (role_id, permission)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS merchant_approval_policy (
        merchant_id TEXT PRIMARY KEY,
        policy      TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS idempotency_keys (
        actor_id           TEXT NOT NULL,
        endpoint           TEXT NOT NULL,
        key                TEXT NOT NULL,
        request_hash       TEXT NOT NULL,
        response_status    INTEGER NOT NULL,
        response_body_json TEXT NOT NULL,
        created_at         TEXT NOT NULL,
        PRIMARY KEY (actor_id, endpoint, key)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS wait_confirmations (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id    TEXT NOT NULL,
        merchant_id TEXT NOT NULL,
        actor_id    TEXT NOT NULL,
        note        TEXT,
        created_at  TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS merchant_consents (
        merchant_id TEXT NOT NULL,
        purpose     TEXT NOT NULL,
        granted     INTEGER NOT NULL DEFAULT 0,
        updated_by  TEXT,
        updated_at  TEXT,
        PRIMARY KEY (merchant_id, purpose)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ai_analyses (
        analysis_id  TEXT PRIMARY KEY,
        order_id     TEXT NOT NULL,
        merchant_id  TEXT NOT NULL,
        created_at   TEXT NOT NULL,
        model        TEXT NOT NULL,
        payload_json TEXT NOT NULL
    )
    """,
)

DEMO_ROLE_PRESETS = (
    ("_submitter", "Kế toán viên demo", "SUBMITTER"),
    ("_approver_l1", "Kế toán trưởng demo", "APPROVER_L1"),
    ("_approver_l2", "Chủ cửa hàng demo", "APPROVER_L2"),
    ("_rm_vpbank", "RM VPBank demo", "RM_VPBANK"),
)

ROLE_TEMPLATES: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("owner", "Chủ shop", tuple(PERMISSION_CODES)),
    (
        "accountant",
        "Kế toán",
        (PERMISSION_RECONCILIATION_VIEW, PERMISSION_PROPOSAL_SUBMIT),
    ),
    (
        "ops_lead",
        "Trưởng vận hành",
        (PERMISSION_RECONCILIATION_VIEW, PERMISSION_PROPOSAL_APPROVE_L1),
    ),
    ("rm_vpbank", "RM VPBank", (PERMISSION_VPBANK_SUMMARY_VIEW,)),
)

LEGACY_ROLE_TO_TEMPLATE = {
    "SUBMITTER": "accountant",
    "APPROVER_L1": "ops_lead",
    "APPROVER_L2": "owner",
    "RM_VPBANK": "rm_vpbank",
}

CONTRACT_EXAMPLE_ACTORS = (
    ("acc_staff_01", "Kế toán viên demo", "SUBMITTER"),
    ("acc_lead_01", "Kế toán trưởng demo", "APPROVER_L1"),
    ("owner_01", "Chủ cửa hàng demo", "APPROVER_L2"),
)


def _table_exists(connection: sqlite3.Connection, table: str) -> bool:
    row = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
        (table,),
    ).fetchone()
    return row is not None


def _columns(connection: sqlite3.Connection, table: str) -> dict[str, sqlite3.Row]:
    rows = connection.execute(f"PRAGMA table_info({table})").fetchall()
    return {row[1]: row for row in rows}


def _add_missing_columns(
    connection: sqlite3.Connection,
    table: str,
    columns: tuple[tuple[str, str], ...],
) -> None:
    if not _table_exists(connection, table):
        return
    existing = _columns(connection, table)
    for name, definition in columns:
        if name not in existing:
            connection.execute(
                f"ALTER TABLE {table} ADD COLUMN {name} {definition}"
            )


def _migrate_merchant_consents(connection: sqlite3.Connection) -> None:
    if _table_exists(connection, "merchant_consents"):
        columns = _columns(connection, "merchant_consents")
        if "representative_name" in columns or "status" in columns:
            if not _table_exists(connection, "merchant_consents_legacy"):
                connection.execute(
                    "ALTER TABLE merchant_consents RENAME TO merchant_consents_legacy"
                )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS merchant_consents (
            merchant_id TEXT NOT NULL,
            purpose     TEXT NOT NULL,
            granted     INTEGER NOT NULL DEFAULT 0,
            updated_by  TEXT,
            updated_at  TEXT,
            PRIMARY KEY (merchant_id, purpose)
        )
        """
    )


def _migrate_audit_logs(connection: sqlite3.Connection) -> None:
    if not _table_exists(connection, "audit_logs"):
        return
    _add_missing_columns(connection, "audit_logs", AUDIT_LOG_COLUMNS)
    columns = _columns(connection, "audit_logs")
    order_id = columns.get("order_id")
    if order_id is None or order_id[3] == 0:
        return
    copied = [name for name in AUDIT_LOG_COLUMN_ORDER if name in columns]
    column_sql = ", ".join(copied)
    connection.execute("DROP TABLE IF EXISTS audit_logs_new")
    connection.execute(AUDIT_LOG_TABLE_SQL.replace("audit_logs", "audit_logs_new"))
    connection.execute(
        f"INSERT INTO audit_logs_new ({column_sql}) "
        f"SELECT {column_sql} FROM audit_logs"
    )
    connection.execute("DROP TABLE audit_logs")
    connection.execute("ALTER TABLE audit_logs_new RENAME TO audit_logs")
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_audit_merchant_at "
        "ON audit_logs (merchant_id, at)"
    )


def _seed_demo_actors(connection: sqlite3.Connection) -> None:
    if not _table_exists(connection, "merchants"):
        return
    merchant_ids = [
        row[0]
        for row in connection.execute(
            "SELECT merchant_id FROM merchants ORDER BY merchant_id"
        ).fetchall()
    ]
    rows: list[tuple[str, str, str, str]] = []
    for merchant_id in merchant_ids:
        prefix = merchant_id.lower().replace("-", "")
        for suffix, display_name, role in DEMO_ROLE_PRESETS:
            rows.append((f"{prefix}{suffix}", display_name, role, merchant_id))
    if "MCH-018" in merchant_ids:
        for actor_id, display_name, role in CONTRACT_EXAMPLE_ACTORS:
            rows.append((actor_id, display_name, role, "MCH-018"))
    if rows:
        connection.executemany(
            "INSERT OR IGNORE INTO demo_actors "
            "(actor_id, display_name, role, merchant_id) VALUES (?, ?, ?, ?)",
            rows,
        )


def seed_demo_actors(connection: sqlite3.Connection) -> None:
    _seed_demo_actors(connection)


def role_template_id(merchant_id: str, suffix: str) -> str:
    prefix = merchant_id.lower().replace("-", "")
    return f"{prefix}_role_{suffix}"


def _seed_demo_roles(
    connection: sqlite3.Connection, *, reset_roles: bool = False
) -> None:
    if not _table_exists(connection, "merchants"):
        return
    merchant_ids = [
        row[0]
        for row in connection.execute(
            "SELECT merchant_id FROM merchants ORDER BY merchant_id"
        ).fetchall()
    ]
    for merchant_id in merchant_ids:
        existing_count = connection.execute(
            "SELECT count(*) FROM merchant_roles WHERE merchant_id = ?",
            (merchant_id,),
        ).fetchone()[0]
        if reset_roles or existing_count == 0:
            for suffix, name, permissions in ROLE_TEMPLATES:
                role_id = role_template_id(merchant_id, suffix)
                connection.execute(
                    "INSERT OR IGNORE INTO merchant_roles "
                    "(role_id, merchant_id, name, is_template) "
                    "VALUES (?, ?, ?, 1)",
                    (role_id, merchant_id, name),
                )
                for permission in permissions:
                    connection.execute(
                        "INSERT OR IGNORE INTO role_permissions "
                        "(role_id, permission) VALUES (?, ?)",
                        (role_id, permission),
                    )
        connection.execute(
            "INSERT OR IGNORE INTO merchant_approval_policy "
            "(merchant_id, policy) VALUES (?, ?)",
            (merchant_id, DEFAULT_APPROVAL_POLICY),
        )

    actors = connection.execute(
        "SELECT actor_id, role, merchant_id, role_id FROM demo_actors"
    ).fetchall()
    for actor_id, legacy_role, merchant_id, current_role_id in actors:
        suffix = LEGACY_ROLE_TO_TEMPLATE.get(legacy_role)
        if suffix is None:
            continue
        default_role_id = role_template_id(merchant_id, suffix)
        if reset_roles or current_role_id is None:
            connection.execute(
                "UPDATE demo_actors SET role_id = ? WHERE actor_id = ?",
                (default_role_id, actor_id),
            )


def seed_demo_roles(connection: sqlite3.Connection) -> None:
    _seed_demo_roles(connection)


def reset_demo_roles(connection: sqlite3.Connection) -> None:
    connection.execute("DELETE FROM role_permissions")
    connection.execute("DELETE FROM merchant_roles")
    connection.execute("DELETE FROM merchant_approval_policy")
    _seed_demo_roles(connection, reset_roles=True)


def ensure_write_schema(connection: sqlite3.Connection) -> None:
    owns_transaction = not connection.in_transaction
    if owns_transaction:
        connection.execute("BEGIN")
    try:
        for statement in NEW_TABLE_STATEMENTS:
            connection.execute(statement)
        _add_missing_columns(connection, "action_proposals", ACTION_PROPOSAL_COLUMNS)
        if _table_exists(connection, "demo_actors"):
            _add_missing_columns(connection, "demo_actors", (("role_id", "TEXT"),))
        _migrate_merchant_consents(connection)
        _migrate_audit_logs(connection)
        seed_demo_actors(connection)
        seed_demo_roles(connection)
    except Exception:
        if owns_transaction and connection.in_transaction:
            connection.execute("ROLLBACK")
        raise
    if owns_transaction:
        connection.execute("COMMIT")
