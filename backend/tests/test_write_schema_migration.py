from __future__ import annotations

import sqlite3
import unittest

from app.persistence.migrations import ensure_write_schema

OLD_SCHEMA = """
CREATE TABLE merchants (
    merchant_id   TEXT PRIMARY KEY,
    trade_name    TEXT NOT NULL,
    business_type TEXT NOT NULL,
    channels_json TEXT NOT NULL
);

CREATE TABLE action_proposals (
    action_id       TEXT PRIMARY KEY,
    order_id        TEXT NOT NULL,
    merchant_id     TEXT NOT NULL,
    root_cause_code TEXT NOT NULL,
    amount_vnd      INTEGER NOT NULL,
    owner_team      TEXT NOT NULL,
    approval_level  INTEGER NOT NULL,
    changes_books   INTEGER NOT NULL,
    status          TEXT NOT NULL,
    evidence_json   TEXT NOT NULL,
    created_at      TEXT NOT NULL,
    rule_version    TEXT NOT NULL,
    as_of_date      TEXT NOT NULL
);

CREATE TABLE audit_logs (
    audit_id              TEXT PRIMARY KEY,
    at                    TEXT NOT NULL,
    actor                 TEXT NOT NULL,
    action                TEXT NOT NULL,
    order_id              TEXT NOT NULL,
    merchant_id           TEXT NOT NULL,
    source_record_ids_json TEXT NOT NULL
);

CREATE TABLE merchant_consents (
    consent_id          TEXT PRIMARY KEY,
    merchant_id         TEXT NOT NULL,
    representative_name TEXT NOT NULL,
    purpose             TEXT NOT NULL,
    status              TEXT NOT NULL,
    at                  TEXT NOT NULL
);

CREATE INDEX idx_audit_merchant_at ON audit_logs (merchant_id, at);
CREATE INDEX idx_consent_merchant_at ON merchant_consents (merchant_id, at);
"""


class WriteSchemaMigrationTests(unittest.TestCase):
    def _old_db(self) -> sqlite3.Connection:
        connection = sqlite3.connect(":memory:")
        connection.executescript(OLD_SCHEMA)
        connection.executemany(
            "INSERT INTO merchants VALUES (?, ?, ?, ?)",
            [
                ("MCH-018", "Cửa hàng 018", "company", '["WEB"]'),
                ("MCH-011", "Cửa hàng 011", "household", '["POS"]'),
            ],
        )
        connection.execute(
            "INSERT INTO action_proposals VALUES ("
            "'ORD-1:rul-v1:2026-12-01', 'ORD-1', 'MCH-018', 'COD_NOT_REMITTED', "
            "100000, 'carrier_ops', 1, 0, 'PROPOSED', '[]', "
            "'2026-12-01T00:00:00Z', 'rul-v1', '2026-12-01')"
        )
        connection.execute(
            "INSERT INTO audit_logs VALUES ("
            "'AUD-OLD', '2026-12-01T01:00:00Z', 'legacy_actor', "
            "'PROPOSAL_SUBMITTED', 'ORD-1', 'MCH-018', '[\"SO-1\"]')"
        )
        connection.execute(
            "INSERT INTO merchant_consents VALUES ("
            "'CON-OLD', 'MCH-018', 'Legacy Rep', 'vpbank_sharing', "
            "'GRANTED', '2026-12-01T02:00:00Z')"
        )
        connection.commit()
        return connection

    def test_old_shape_db_migrates_twice_in_transaction(self) -> None:
        connection = self._old_db()
        try:
            connection.execute("BEGIN")
            ensure_write_schema(connection)
            ensure_write_schema(connection)
            connection.commit()

            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
            }
            for table in (
                "proposal_decisions",
                "demo_actors",
                "idempotency_keys",
                "wait_confirmations",
                "merchant_consents_legacy",
            ):
                self.assertIn(table, tables)

            proposal_columns = {
                row[1]: row
                for row in connection.execute(
                    "PRAGMA table_info(action_proposals)"
                ).fetchall()
            }
            for column in (
                "submitted_by_actor_id",
                "submitted_at",
                "decided_at",
                "rejection_reason",
                "version",
                "stale",
                "stale_at",
                "superseded_by_action_id",
            ):
                self.assertIn(column, proposal_columns)
            self.assertEqual(proposal_columns["version"][4], "1")
            self.assertEqual(proposal_columns["stale"][4], "0")

            proposal = connection.execute(
                "SELECT version, stale, submitted_by_actor_id "
                "FROM action_proposals WHERE action_id = ?",
                ("ORD-1:rul-v1:2026-12-01",),
            ).fetchone()
            self.assertEqual(proposal, (1, 0, None))

            audit_columns = {
                row[1]: row
                for row in connection.execute("PRAGMA table_info(audit_logs)").fetchall()
            }
            for column in (
                "order_id",
                "role",
                "action_id",
                "before_status",
                "after_status",
                "reason",
                "idempotency_key",
            ):
                self.assertIn(column, audit_columns)
            self.assertEqual(audit_columns["order_id"][3], 0)

            legacy_audit = connection.execute(
                "SELECT order_id, source_record_ids_json, role "
                "FROM audit_logs WHERE audit_id = 'AUD-OLD'"
            ).fetchone()
            self.assertEqual(legacy_audit, ("ORD-1", '["SO-1"]', None))
            connection.execute(
                "INSERT INTO audit_logs ("
                "audit_id, at, actor, action, order_id, merchant_id, "
                "source_record_ids_json) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("AUD-NEW", "2026-12-18T00:00:00Z", "acc_staff_01",
                 "DEMO_RESET", None, "MCH-018", "[]"),
            )

            consent_columns = {
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(merchant_consents)"
                ).fetchall()
            }
            self.assertEqual(
                consent_columns,
                {"merchant_id", "purpose", "granted", "updated_by", "updated_at"},
            )
            legacy_consent = connection.execute(
                "SELECT merchant_id, representative_name, purpose, status "
                "FROM merchant_consents_legacy WHERE consent_id = 'CON-OLD'"
            ).fetchone()
            self.assertEqual(
                legacy_consent,
                ("MCH-018", "Legacy Rep", "vpbank_sharing", "GRANTED"),
            )
            connection.execute(
                "INSERT INTO merchant_consents "
                "(merchant_id, purpose, granted, updated_by, updated_at) "
                "VALUES ('MCH-018', 'vpbank_sharing', 1, 'owner_01', "
                "'2026-12-18T00:00:00Z')"
            )

            actors = {
                row[0]: (row[1], row[2], row[3])
                for row in connection.execute(
                    "SELECT actor_id, display_name, role, merchant_id "
                    "FROM demo_actors"
                ).fetchall()
            }
            expected_actor_ids = {
                "mch018_submitter",
                "mch018_approver_l1",
                "mch018_approver_l2",
                "mch011_submitter",
                "mch011_approver_l1",
                "mch011_approver_l2",
                "mch018_rm_vpbank",
                "mch011_rm_vpbank",
                "acc_staff_01",
                "acc_lead_01",
                "owner_01",
            }
            self.assertEqual(set(actors), expected_actor_ids)
            self.assertEqual(
                actors["mch011_submitter"],
                ("Kế toán viên demo", "SUBMITTER", "MCH-011"),
            )
            self.assertEqual(
                actors["acc_lead_01"],
                ("Kế toán trưởng demo", "APPROVER_L1", "MCH-018"),
            )
            self.assertEqual(
                actors["owner_01"],
                ("Chủ cửa hàng demo", "APPROVER_L2", "MCH-018"),
            )

            ensure_write_schema(connection)
            connection.commit()
            self.assertEqual(
                connection.execute("SELECT count(*) FROM demo_actors").fetchone()[0],
                len(expected_actor_ids),
            )
            self.assertEqual(
                connection.execute(
                    "SELECT count(*) FROM merchant_consents_legacy"
                ).fetchone()[0],
                1,
            )
        finally:
            connection.close()


    def test_old_db_seeds_roles_policy_and_preserves_shop_edits(self) -> None:
        connection = self._old_db()
        try:
            ensure_write_schema(connection)
            ensure_write_schema(connection)

            roles = connection.execute(
                "SELECT merchant_id, role_id, name, is_template "
                "FROM merchant_roles ORDER BY merchant_id, role_id"
            ).fetchall()
            self.assertEqual(len(roles), 8)
            self.assertEqual(
                {row[1] for row in roles},
                {
                    "mch018_role_owner",
                    "mch018_role_accountant",
                    "mch018_role_ops_lead",
                    "mch018_role_rm_vpbank",
                    "mch011_role_owner",
                    "mch011_role_accountant",
                    "mch011_role_ops_lead",
                    "mch011_role_rm_vpbank",
                },
            )
            self.assertTrue(all(row[3] == 1 for row in roles))

            actor_roles = dict(
                connection.execute(
                    "SELECT actor_id, role_id FROM demo_actors"
                ).fetchall()
            )
            self.assertEqual(
                actor_roles["mch018_submitter"], "mch018_role_accountant"
            )
            self.assertEqual(
                actor_roles["mch018_approver_l1"], "mch018_role_ops_lead"
            )
            self.assertEqual(
                actor_roles["mch018_approver_l2"], "mch018_role_owner"
            )
            self.assertEqual(
                actor_roles["mch018_rm_vpbank"], "mch018_role_rm_vpbank"
            )
            self.assertEqual(
                actor_roles["acc_staff_01"], "mch018_role_accountant"
            )
            self.assertEqual(
                actor_roles["mch011_rm_vpbank"], "mch011_role_rm_vpbank"
            )

            policies = dict(
                connection.execute(
                    "SELECT merchant_id, policy FROM merchant_approval_policy"
                ).fetchall()
            )
            self.assertEqual(
                policies,
                {"MCH-018": "DUAL_CONTROL", "MCH-011": "DUAL_CONTROL"},
            )

            connection.execute(
                "UPDATE merchant_roles SET name = 'Chủ shop sửa' "
                "WHERE role_id = 'mch018_role_owner'"
            )
            connection.execute(
                "UPDATE merchant_approval_policy SET policy = 'SOLE_OWNER_2STEP' "
                "WHERE merchant_id = 'MCH-018'"
            )
            connection.commit()
            ensure_write_schema(connection)
            ensure_write_schema(connection)
            connection.commit()

            self.assertEqual(
                connection.execute(
                    "SELECT count(*) FROM merchant_roles WHERE merchant_id = 'MCH-018'"
                ).fetchone()[0],
                4,
            )
            self.assertEqual(
                connection.execute(
                    "SELECT name FROM merchant_roles "
                    "WHERE role_id = 'mch018_role_owner'"
                ).fetchone()[0],
                "Chủ shop sửa",
            )
            self.assertEqual(
                connection.execute(
                    "SELECT policy FROM merchant_approval_policy "
                    "WHERE merchant_id = 'MCH-018'"
                ).fetchone()[0],
                "SOLE_OWNER_2STEP",
            )
            self.assertEqual(
                connection.execute(
                    "SELECT role_id FROM demo_actors "
                    "WHERE actor_id = 'mch018_approver_l2'"
                ).fetchone()[0],
                "mch018_role_owner",
            )
        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
