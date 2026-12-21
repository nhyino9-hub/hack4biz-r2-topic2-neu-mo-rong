from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.application.errors import StorageUnavailableError, WriteError
from app.application.write_service import WriteService
from app.persistence.migrations import ensure_write_schema
from app.persistence.queries import ReadQueries
from app.persistence.write_repository import SqliteWriteRepository
from app.pii import mask_text

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1] / "app" / "persistence" / "schema.sql"
)
CLOCK = "2026-12-18T10:00:00+07:00"

RESULT_COLUMNS = (
    "order_id, merchant_id, channel_code, provider_code, method_code, "
    "rail_code, order_time, gmv_vnd, seller_basis_vnd, customer_payable_vnd, "
    "shipping_merchant_vnd, rail_assumption, actual_net_vnd, open_exposure_vnd, "
    "root_cause_code, is_exception, priority, owner_team, approval_level, "
    "approval_status, changes_books, evidence_json, contributing_signals_json, "
    "rule_version, contract_version, as_of_date, computed_at"
)

PROPOSAL_COLUMNS = (
    "action_id, order_id, merchant_id, root_cause_code, amount_vnd, "
    "owner_team, approval_level, changes_books, status, evidence_json, "
    "created_at, rule_version, as_of_date, submitted_by_actor_id, submitted_at, "
    "decided_at, rejection_reason, version, stale, stale_at, "
    "superseded_by_action_id"
)


class WriteServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db_path = Path(self._tmp.name) / "write.sqlite"
        self._initialize_db()
        self.service = WriteService(
            repository=SqliteWriteRepository(self.db_path),
            read_repository=ReadQueries(self.db_path),
            mask_text=mask_text,
            clock=lambda: CLOCK,
        )

    def _initialize_db(self) -> None:
        connection = sqlite3.connect(self.db_path)
        try:
            connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
            connection.executemany(
                "INSERT INTO merchants "
                "(merchant_id, trade_name, business_type, channels_json) "
                "VALUES (?, ?, ?, ?)",
                [
                    ("MCH-018", "Cửa hàng 018", "company", '["WEB","POS"]'),
                    ("MCH-011", "Cửa hàng 011", "household", '["POS"]'),
                ],
            )
            connection.commit()
            ensure_write_schema(connection)
            connection.commit()
            self._seed_order(
                connection,
                order_id="ORD-00047",
                merchant_id="MCH-018",
                root_cause_code="DUPLICATE_CAPTURE",
                approval_level=2,
                changes_books=1,
                exposure=2_450_000,
                approval_status="PROPOSED",
                is_exception=1,
                priority="P1",
                owner_team="Cash Accounting",
            )
            self._seed_proposal(
                connection,
                action_id="ACT-00047-01",
                order_id="ORD-00047",
                merchant_id="MCH-018",
                root_cause_code="DUPLICATE_CAPTURE",
                amount_vnd=2_450_000,
                approval_level=2,
                changes_books=1,
            )
            self._seed_order(
                connection,
                order_id="ORD-00048",
                merchant_id="MCH-018",
                root_cause_code="COD_NOT_REMITTED",
                approval_level=1,
                changes_books=0,
                exposure=100_000,
                approval_status="PROPOSED",
                is_exception=1,
                priority="P2",
                owner_team="Carrier Ops",
            )
            self._seed_proposal(
                connection,
                action_id="ACT-00048-01",
                order_id="ORD-00048",
                merchant_id="MCH-018",
                root_cause_code="COD_NOT_REMITTED",
                amount_vnd=100_000,
                approval_level=1,
                changes_books=0,
            )
            self._seed_order(
                connection,
                order_id="ORD-02186",
                merchant_id="MCH-018",
                root_cause_code="IN_TRANSIT",
                approval_level=0,
                changes_books=0,
                exposure=0,
                approval_status="NONE",
                is_exception=0,
                priority="NONE",
                owner_team="Carrier Ops",
            )
            self._seed_proposal(
                connection,
                action_id="ACT-02186-01",
                order_id="ORD-02186",
                merchant_id="MCH-018",
                root_cause_code="IN_TRANSIT",
                amount_vnd=0,
                approval_level=0,
                changes_books=0,
            )
            self._seed_order(
                connection,
                order_id="ORD-01101",
                merchant_id="MCH-011",
                root_cause_code="FEE_OVERCHARGE",
                approval_level=2,
                changes_books=1,
                exposure=500_000,
                approval_status="PROPOSED",
                is_exception=1,
                priority="P2",
                owner_team="Cash Accounting",
            )
            self._seed_proposal(
                connection,
                action_id="ACT-01101-01",
                order_id="ORD-01101",
                merchant_id="MCH-011",
                root_cause_code="FEE_OVERCHARGE",
                amount_vnd=500_000,
                approval_level=2,
                changes_books=1,
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _seed_order(
        connection: sqlite3.Connection,
        *,
        order_id: str,
        merchant_id: str,
        root_cause_code: str,
        approval_level: int,
        changes_books: int,
        exposure: int,
        approval_status: str,
        is_exception: int,
        priority: str,
        owner_team: str,
    ) -> None:
        connection.execute(
            f"INSERT INTO reconciliation_results ({RESULT_COLUMNS}) "
            f"VALUES ({', '.join('?' for _ in range(27))})",
            (
                order_id,
                merchant_id,
                "ONEPAY",
                "ONEPAY",
                "CARD",
                "CARD_DOM",
                "2026-11-20T14:32:00+07:00",
                3_200_000,
                3_000_000,
                3_150_000,
                0,
                0,
                0,
                exposure,
                root_cause_code,
                is_exception,
                priority,
                owner_team,
                approval_level,
                approval_status,
                changes_books,
                "[]",
                "[]",
                "b1-1",
                "0.1",
                "2026-12-02",
                "2026-12-02T00:00:00+07:00",
            ),
        )

    @staticmethod
    def _seed_proposal(
        connection: sqlite3.Connection,
        *,
        action_id: str,
        order_id: str,
        merchant_id: str,
        root_cause_code: str,
        amount_vnd: int,
        approval_level: int,
        changes_books: int,
    ) -> None:
        connection.execute(
            f"INSERT INTO action_proposals ({PROPOSAL_COLUMNS}) "
            f"VALUES ({', '.join('?' for _ in range(21))})",
            (
                action_id,
                order_id,
                merchant_id,
                root_cause_code,
                amount_vnd,
                "Cash Accounting",
                approval_level,
                changes_books,
                "PROPOSED",
                "[]",
                "2026-12-02T00:00:00+07:00",
                "b1-1",
                "2026-12-02",
                None,
                None,
                None,
                None,
                1,
                0,
                None,
                None,
            ),
        )

    def _scalar(self, sql: str, params: tuple = ()):
        connection = sqlite3.connect(self.db_path)
        try:
            return connection.execute(sql, params).fetchone()[0]
        finally:
            connection.close()

    def _rows(self, sql: str, params: tuple = ()) -> list[tuple]:
        connection = sqlite3.connect(self.db_path)
        try:
            return connection.execute(sql, params).fetchall()
        finally:
            connection.close()

    def _execute(self, sql: str, params: tuple = ()) -> None:
        connection = sqlite3.connect(self.db_path)
        try:
            connection.execute(sql, params)
            connection.commit()
        finally:
            connection.close()

    def _assert_error(self, code: str, status: int, fn, *args, **kwargs) -> None:
        with self.assertRaises(WriteError) as ctx:
            fn(*args, **kwargs)
        self.assertEqual(ctx.exception.code, code)
        self.assertEqual(ctx.exception.status, status)

    def test_submit_approve_l1_then_l2_final(self) -> None:
        submitted = self.service.submit(
            "ACT-00047-01", "acc_staff_01", "SUBMITTER", "submit-key-1", 1, "Gửi duyệt"
        )
        self.assertEqual(submitted["status"], "PENDING_APPROVAL")
        self.assertEqual(submitted["version"], 2)
        self.assertEqual(
            submitted["submitted_by"],
            {"actor_id": "acc_staff_01", "display_name": "Kế toán viên demo"},
        )
        self.assertEqual(submitted["approvals"], [])
        self.assertEqual(submitted["execution"], "advisory_only")
        self.assertTrue(submitted["changes_books"])
        self.assertFalse(submitted["stale"])
        self.assertEqual(submitted["next_actions"], ["explain", "draft"])
        self.assertEqual(
            self._scalar(
                "SELECT approval_status FROM reconciliation_results "
                "WHERE order_id = 'ORD-00047'"
            ),
            "PENDING_APPROVAL",
        )

        level1 = self.service.approve(
            "ACT-00047-01", "acc_lead_01", "APPROVER_L1", "approve-l1", 2, "OK"
        )
        self.assertEqual(level1["status"], "PENDING_APPROVAL")
        self.assertEqual(level1["version"], 3)
        self.assertEqual(len(level1["approvals"]), 1)
        self.assertEqual(
            level1["approvals"][0],
            {
                "level": 1,
                "actor_id": "acc_lead_01",
                "display_name": "Kế toán trưởng demo",
                "decision": "APPROVED",
                "created_at": CLOCK,
            },
        )
        self.assertEqual(
            self._scalar(
                "SELECT approval_status FROM reconciliation_results "
                "WHERE order_id = 'ORD-00047'"
            ),
            "PENDING_APPROVAL",
        )

        final = self.service.approve(
            "ACT-00047-01", "owner_01", "APPROVER_L2", "approve-l2", 3, "Duyệt"
        )
        self.assertEqual(final["status"], "APPROVED")
        self.assertEqual(final["version"], 4)
        self.assertEqual(len(final["approvals"]), 2)
        self.assertEqual(final["approvals"][1]["level"], 2)
        self.assertEqual(final["approvals"][1]["actor_id"], "owner_01")
        self.assertEqual(
            final["approvals"][1]["display_name"], "Chủ cửa hàng demo"
        )
        self.assertEqual(final["approvals"][1]["decision"], "APPROVED")
        self.assertEqual(final["next_actions"], ["explain", "draft"])
        self.assertEqual(
            self._scalar(
                "SELECT approval_status FROM reconciliation_results "
                "WHERE order_id = 'ORD-00047'"
            ),
            "APPROVED",
        )
        self.assertEqual(
            self._scalar(
                "SELECT decided_at FROM action_proposals "
                "WHERE action_id = 'ACT-00047-01'"
            ),
            CLOCK,
        )

        audits = self._rows(
            "SELECT action, role, actor, order_id, merchant_id, action_id, "
            "before_status, after_status, idempotency_key FROM audit_logs "
            "WHERE action_id = 'ACT-00047-01' ORDER BY rowid"
        )
        self.assertEqual(
            [row[0] for row in audits],
            [
                "PROPOSAL_SUBMITTED",
                "PROPOSAL_APPROVAL_RECORDED",
                "PROPOSAL_APPROVAL_RECORDED",
                "PROPOSAL_APPROVED",
            ],
        )
        self.assertTrue(
            all(
                row[3] == "ORD-00047" and row[4] == "MCH-018"
                for row in audits
            )
        )
        self.assertEqual(audits[0][1], "SUBMITTER")
        self.assertEqual(audits[1][1], "APPROVER_L1")
        self.assertEqual(audits[2][1], "APPROVER_L2")
        self.assertEqual(audits[3][8], "approve-l2")

    def test_level1_single_approval_and_role_mismatch(self) -> None:
        self.service.submit(
            "ACT-00048-01", "acc_staff_01", "SUBMITTER", "l1-submit", 1
        )
        self._assert_error(
            "ROLE_FORBIDDEN",
            403,
            self.service.approve,
            "ACT-00048-01",
            "mch018_rm_vpbank",
            "RM_VPBANK",
            "wrong-role",
            2,
        )
        final = self.service.approve(
            "ACT-00048-01", "acc_lead_01", "APPROVER_L1", "l1-approve", 2
        )
        self.assertEqual(final["status"], "APPROVED")
        self.assertEqual(final["version"], 3)
        self.assertEqual(len(final["approvals"]), 1)
        self.assertEqual(
            [row[0] for row in self._rows(
                "SELECT action FROM audit_logs WHERE action_id = 'ACT-00048-01' "
                "ORDER BY rowid"
            )],
            ["PROPOSAL_SUBMITTED", "PROPOSAL_APPROVAL_RECORDED", "PROPOSAL_APPROVED"],
        )

    def test_self_approval_forbidden(self) -> None:
        self._execute(
            "UPDATE action_proposals SET status = 'PENDING_APPROVAL', version = 2, "
            "submitted_by_actor_id = 'acc_lead_01', submitted_at = ? "
            "WHERE action_id = 'ACT-00048-01'",
            (CLOCK,),
        )
        self._assert_error(
            "SELF_APPROVAL_FORBIDDEN",
            403,
            self.service.approve,
            "ACT-00048-01",
            "acc_lead_01",
            "APPROVER_L1",
            "self-approve",
            2,
        )
        self._assert_error(
            "SELF_APPROVAL_FORBIDDEN",
            403,
            self.service.reject,
            "ACT-00048-01",
            "acc_lead_01",
            "APPROVER_L1",
            "self-reject",
            2,
            "Không đồng ý",
        )

    def test_duplicate_approver(self) -> None:
        self._execute(
            "UPDATE action_proposals SET status = 'PENDING_APPROVAL', version = 2, "
            "submitted_by_actor_id = 'acc_staff_01', submitted_at = ? "
            "WHERE action_id = 'ACT-00047-01'",
            (CLOCK,),
        )
        self._execute(
            "INSERT INTO proposal_decisions "
            "(action_id, level, actor_id, decision, note, created_at) "
            "VALUES ('ACT-00047-01', 1, 'owner_01', 'APPROVED', NULL, ?)",
            (CLOCK,),
        )
        self._assert_error(
            "DUPLICATE_APPROVER",
            403,
            self.service.approve,
            "ACT-00047-01",
            "owner_01",
            "APPROVER_L2",
            "dup-key",
            2,
        )

    def test_idempotency_replay_and_conflict(self) -> None:
        first = self.service.submit(
            "ACT-00047-01", "acc_staff_01", "SUBMITTER", "same-key", 1, "first"
        )
        replayed = self.service.submit(
            "ACT-00047-01", "acc_staff_01", "SUBMITTER", "same-key", 1, "first"
        )
        self.assertEqual(replayed, first)
        self.assertEqual(
            self._scalar(
                "SELECT version FROM action_proposals WHERE action_id = 'ACT-00047-01'"
            ),
            2,
        )
        self.assertEqual(
            self._scalar("SELECT count(*) FROM audit_logs WHERE action_id = 'ACT-00047-01'"),
            1,
        )
        self.assertEqual(
            self._scalar("SELECT count(*) FROM idempotency_keys"), 1
        )
        self.assertEqual(
            self._scalar(
                "SELECT endpoint FROM idempotency_keys WHERE key = 'same-key'"
            ),
            "submit",
        )
        self._assert_error(
            "IDEMPOTENCY_CONFLICT",
            409,
            self.service.submit,
            "ACT-00047-01",
            "acc_staff_01",
            "SUBMITTER",
            "same-key",
            1,
            "different",
        )

    def test_stale_version_and_state_conflict(self) -> None:
        self.service.submit(
            "ACT-00047-01", "acc_staff_01", "SUBMITTER", "stale-key-1", 1
        )
        self._assert_error(
            "PROPOSAL_STALE",
            409,
            self.service.submit,
            "ACT-00047-01",
            "acc_staff_01",
            "SUBMITTER",
            "stale-key-2",
            1,
        )
        self._execute(
            "UPDATE action_proposals SET stale = 1 WHERE action_id = 'ACT-00048-01'"
        )
        self._assert_error(
            "PROPOSAL_STALE",
            409,
            self.service.submit,
            "ACT-00048-01",
            "acc_staff_01",
            "SUBMITTER",
            "stale-key-3",
            1,
        )
        self._assert_error(
            "STATE_CONFLICT",
            409,
            self.service.submit,
            "ACT-00047-01",
            "acc_staff_01",
            "SUBMITTER",
            "stale-key-4",
            2,
        )

    def test_in_transit_submit_locked_and_wait_confirmation(self) -> None:
        self._assert_error(
            "ORDER_IN_TRANSIT_LOCKED",
            409,
            self.service.submit,
            "ACT-02186-01",
            "acc_staff_01",
            "SUBMITTER",
            "transit-submit",
            1,
        )
        note = "Chờ đối tác 0912345678"
        response = self.service.wait_confirmation(
            "ORD-02186", "owner_01", "APPROVER_L2", "wait-key-1", note
        )
        self.assertEqual(response["order_id"], "ORD-02186")
        self.assertEqual(response["note"], mask_text(note))
        self.assertEqual(
            response["recorded_by"],
            {"actor_id": "owner_01", "display_name": "Chủ cửa hàng demo"},
        )
        self.assertEqual(response["recorded_at"], CLOCK)
        replayed = self.service.wait_confirmation(
            "ORD-02186", "owner_01", "APPROVER_L2", "wait-key-1", note
        )
        self.assertEqual(replayed, response)
        self.assertEqual(
            self._scalar("SELECT count(*) FROM wait_confirmations"), 1
        )
        self.assertEqual(
            self._scalar(
                "SELECT count(*) FROM audit_logs "
                "WHERE action = 'WAIT_CONFIRMATION_RECORDED'"
            ),
            1,
        )
        self._assert_error(
            "IDEMPOTENCY_CONFLICT",
            409,
            self.service.wait_confirmation,
            "ORD-02186",
            "owner_01",
            "APPROVER_L2",
            "wait-key-1",
            "Khác",
        )
        self._assert_error(
            "STATE_CONFLICT",
            409,
            self.service.wait_confirmation,
            "ORD-00047",
            "acc_staff_01",
            "SUBMITTER",
            "wait-key-2",
        )
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.wait_confirmation,
            "ORD-02186",
            "mch011_submitter",
            "SUBMITTER",
            "wait-key-3",
        )

        stored_note = self._scalar("SELECT note FROM wait_confirmations")
        audit_reason = self._scalar(
            "SELECT reason FROM audit_logs "
            "WHERE action = 'WAIT_CONFIRMATION_RECORDED'"
        )
        self.assertEqual(stored_note, mask_text(note))
        self.assertEqual(audit_reason, mask_text(note))
        self.assertNotIn("0912345678", stored_note)
        self.assertNotIn("0912345678", audit_reason)

    def test_reject_requires_reason_and_masks(self) -> None:
        self.service.submit(
            "ACT-00047-01", "acc_staff_01", "SUBMITTER", "rej-submit", 1
        )
        self._assert_error(
            "VALIDATION_ERROR",
            422,
            self.service.reject,
            "ACT-00047-01",
            "acc_lead_01",
            "APPROVER_L1",
            "rej-empty",
            2,
            "   ",
        )
        reason = "Sai chứng từ 0912345678"
        rejected = self.service.reject(
            "ACT-00047-01", "acc_lead_01", "APPROVER_L1", "rej-key", 2, reason
        )
        self.assertEqual(rejected["status"], "REJECTED")
        self.assertEqual(rejected["version"], 3)
        self.assertEqual(len(rejected["approvals"]), 1)
        self.assertEqual(rejected["approvals"][0]["decision"], "REJECTED")
        self.assertEqual(rejected["approvals"][0]["level"], 1)
        self.assertEqual(rejected["next_actions"], ["explain", "draft"])

        stored_reason = self._scalar(
            "SELECT rejection_reason FROM action_proposals "
            "WHERE action_id = 'ACT-00047-01'"
        )
        audit_reason = self._scalar(
            "SELECT reason FROM audit_logs "
            "WHERE action = 'PROPOSAL_REJECTED' AND action_id = 'ACT-00047-01'"
        )
        self.assertEqual(stored_reason, mask_text(reason))
        self.assertEqual(audit_reason, mask_text(reason))
        self.assertNotIn("0912345678", stored_reason)
        self.assertNotIn("0912345678", audit_reason)
        self.assertEqual(
            self._scalar(
                "SELECT decision FROM proposal_decisions "
                "WHERE action_id = 'ACT-00047-01'"
            ),
            "REJECTED",
        )
        self.assertEqual(
            self._scalar(
                "SELECT approval_status FROM reconciliation_results "
                "WHERE order_id = 'ORD-00047'"
            ),
            "REJECTED",
        )
        replayed = self.service.reject(
            "ACT-00047-01", "acc_lead_01", "APPROVER_L1", "rej-key", 2, reason
        )
        self.assertEqual(replayed, rejected)
        self._assert_error(
            "STATE_CONFLICT",
            409,
            self.service.reject,
            "ACT-00047-01",
            "acc_lead_01",
            "APPROVER_L1",
            "rej-key-2",
            3,
            "Đã từ chối",
        )

    def test_submit_note_pii_masked(self) -> None:
        note = "Gọi lại 0912345678"
        self.service.submit(
            "ACT-00047-01", "acc_staff_01", "SUBMITTER", "pii-key", 1, note
        )
        audit_reason = self._scalar(
            "SELECT reason FROM audit_logs "
            "WHERE action = 'PROPOSAL_SUBMITTED' AND action_id = 'ACT-00047-01'"
        )
        self.assertEqual(audit_reason, mask_text(note))
        self.assertNotIn("0912345678", audit_reason)

    def test_consent_get_put_and_role_forbidden(self) -> None:
        initial = self.service.get_consent(
            "MCH-018", "acc_staff_01", "SUBMITTER"
        )
        self.assertEqual(
            initial,
            {
                "merchant_id": "MCH-018",
                "vpbank_sharing": False,
                "ai_explanation": False,
                "updated_at": None,
                "updated_by": None,
            },
        )
        self._assert_error(
            "ROLE_FORBIDDEN",
            403,
            self.service.update_consent,
            "MCH-018",
            "acc_staff_01",
            "SUBMITTER",
            True,
            None,
        )
        self._assert_error(
            "VALIDATION_ERROR",
            422,
            self.service.update_consent,
            "MCH-018",
            "owner_01",
            "APPROVER_L2",
            None,
            None,
        )
        granted = self.service.update_consent(
            "MCH-018", "owner_01", "APPROVER_L2", True, None
        )
        self.assertEqual(
            granted,
            {
                "merchant_id": "MCH-018",
                "vpbank_sharing": True,
                "ai_explanation": False,
                "updated_at": CLOCK,
                "updated_by": "owner_01",
            },
        )
        audits = self._rows(
            "SELECT action, reason, order_id, merchant_id, actor, idempotency_key "
            "FROM audit_logs WHERE merchant_id = 'MCH-018' "
            "AND action IN ('CONSENT_GRANTED', 'CONSENT_REVOKED') ORDER BY rowid"
        )
        self.assertEqual(
            audits,
            [("CONSENT_GRANTED", "vpbank_sharing", None, "MCH-018", "owner_01", None)],
        )

        both = self.service.update_consent(
            "MCH-018", "owner_01", "APPROVER_L2", None, True
        )
        self.assertTrue(both["vpbank_sharing"])
        self.assertTrue(both["ai_explanation"])
        revoked = self.service.update_consent(
            "MCH-018", "owner_01", "APPROVER_L2", False, None
        )
        self.assertFalse(revoked["vpbank_sharing"])
        self.assertTrue(revoked["ai_explanation"])
        fetched = self.service.get_consent(
            "MCH-018", "acc_staff_01", "SUBMITTER"
        )
        self.assertEqual(fetched, revoked)
        self.assertEqual(
            self._scalar(
                "SELECT count(*) FROM audit_logs WHERE action = 'CONSENT_GRANTED' "
                "AND merchant_id = 'MCH-018'"
            ),
            2,
        )
        self.assertEqual(
            self._rows(
                "SELECT action, reason FROM audit_logs "
                "WHERE action IN ('CONSENT_GRANTED', 'CONSENT_REVOKED') "
                "ORDER BY rowid"
            ),
            [
                ("CONSENT_GRANTED", "vpbank_sharing"),
                ("CONSENT_GRANTED", "ai_explanation"),
                ("CONSENT_REVOKED", "vpbank_sharing"),
            ],
        )
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.get_consent,
            "MCH-011",
            "owner_01",
            "APPROVER_L2",
        )
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.update_consent,
            "MCH-011",
            "owner_01",
            "APPROVER_L2",
            True,
            None,
        )

    def test_cross_shop_404(self) -> None:
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.submit,
            "ACT-00047-01",
            "mch011_submitter",
            "SUBMITTER",
            "cross-submit",
            1,
        )
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.approve,
            "ACT-00047-01",
            "mch011_approver_l1",
            "APPROVER_L1",
            "cross-approve",
            1,
        )
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.reject,
            "ACT-00047-01",
            "mch011_approver_l2",
            "APPROVER_L2",
            "cross-reject",
            1,
            "Không hợp lệ",
        )

    def test_get_order_detail_auth_and_demo_actors(self) -> None:
        self._assert_error(
            "ACTOR_REQUIRED", 401, self.service.authenticate, "ghost", "SUBMITTER"
        )
        self._assert_error(
            "ROLE_FORBIDDEN",
            403,
            self.service.authenticate,
            "acc_staff_01",
            "APPROVER_L1",
        )
        self._assert_error(
            "ROLE_FORBIDDEN",
            403,
            self.service.authenticate,
            "acc_staff_01",
            "SUBMITTER",
            ("APPROVER_L1",),
        )
        actors = self.service.list_demo_actors("MCH-018")
        actor_ids = {actor["actor_id"] for actor in actors}
        self.assertTrue({"acc_staff_01", "acc_lead_01", "owner_01"} <= actor_ids)

        detail = self.service.get_order_detail(
            "ORD-00047", "acc_staff_01", "SUBMITTER"
        )
        self.assertEqual(detail["order_id"], "ORD-00047")
        self.assertEqual(detail["merchant_id"], "MCH-018")
        proposal = detail["proposal"]
        self.assertEqual(proposal["action_id"], "ACT-00047-01")
        self.assertEqual(proposal["status"], "PROPOSED")
        self.assertEqual(proposal["version"], 1)
        self.assertIsNone(proposal["submitted_by"])
        self.assertEqual(proposal["approvals"], [])
        self.assertEqual(proposal["execution"], "advisory_only")
        self.assertEqual(proposal["next_actions"], ["submit", "explain", "draft"])
        self.assertEqual(detail["next_actions"], proposal["next_actions"])

        transit = self.service.get_order_detail(
            "ORD-02186", "owner_01", "APPROVER_L2"
        )
        self.assertEqual(
            transit["next_actions"], ["wait_confirmation", "explain"]
        )
        self.assertEqual(
            transit["proposal"]["next_actions"], ["wait_confirmation", "explain"]
        )
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.get_order_detail,
            "ORD-00047",
            "mch011_submitter",
            "SUBMITTER",
        )
        self._assert_error(
            "NOT_FOUND",
            404,
            self.service.get_order_detail,
            "ORD-MISSING",
            "acc_staff_01",
            "SUBMITTER",
        )

    def test_missing_db_raises_storage_unavailable_without_creating_file(self) -> None:
        missing = Path(self._tmp.name) / "missing.sqlite"
        repository = SqliteWriteRepository(missing)
        with self.assertRaises(StorageUnavailableError):
            with repository.transaction():
                pass
        self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
