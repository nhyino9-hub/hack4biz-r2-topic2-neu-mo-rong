from __future__ import annotations

import sqlite3
import tempfile
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Config, load_timezone
from app.container import build_container
from app.main import create_app
from app.persistence.migrations import ensure_write_schema

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1] / "app" / "persistence" / "schema.sql"
)
TZ = load_timezone("Asia/Ho_Chi_Minh")

SUBMITTER = {"X-Demo-Actor-Id": "acc_staff_01", "X-Demo-Role": "SUBMITTER"}
APPROVER_L1 = {"X-Demo-Actor-Id": "acc_lead_01", "X-Demo-Role": "APPROVER_L1"}
APPROVER_L2 = {"X-Demo-Actor-Id": "owner_01", "X-Demo-Role": "APPROVER_L2"}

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


class WriteApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db_path = Path(self._tmp.name) / "write.sqlite"
        self._initialize_db()
        self.config = Config(
            Path(self._tmp.name),
            self.db_path,
            date(2026, 12, 2),
            TZ,
            demo_mode=True,
        )
        self.client = TestClient(create_app(container=build_container(self.config)))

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

    def _execute(self, sql: str, params: tuple = ()) -> None:
        connection = sqlite3.connect(self.db_path)
        try:
            connection.execute(sql, params)
            connection.commit()
        finally:
            connection.close()

    def _scalar(self, sql: str, params: tuple = ()):
        connection = sqlite3.connect(self.db_path)
        try:
            row = connection.execute(sql, params).fetchone()
            return row[0] if row is not None else None
        finally:
            connection.close()

    def test_demo_actors_list_filter_and_demo_mode_disabled(self) -> None:
        response = self.client.get("/api/demo-actors")
        self.assertEqual(response.status_code, 200)
        actors = response.json()
        by_id = {actor["actor_id"]: actor for actor in actors}
        self.assertIn("acc_staff_01", by_id)
        self.assertEqual(
            by_id["acc_staff_01"],
            {
                "actor_id": "acc_staff_01",
                "display_name": "Kế toán viên demo",
                "role": "SUBMITTER",
                "merchant_id": "MCH-018",
                "role_id": "mch018_role_accountant",
                "role_name": "Kế toán",
                "permissions": ["proposal.submit", "reconciliation.view"],
            },
        )
        self.assertEqual(
            set(by_id["owner_01"]),
            {
                "actor_id",
                "display_name",
                "role",
                "merchant_id",
                "role_id",
                "role_name",
                "permissions",
            },
        )
        self.assertEqual(by_id["mch018_rm_vpbank"]["role"], "RM_VPBANK")
        self.assertEqual(by_id["mch018_rm_vpbank"]["role_name"], "RM VPBank")
        filtered = self.client.get(
            "/api/demo-actors", params={"merchant_id": "MCH-011"}
        )
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(
            {actor["merchant_id"] for actor in filtered.json()}, {"MCH-011"}
        )

        disabled = TestClient(
            create_app(
                container=build_container(replace(self.config, demo_mode=False))
            )
        )
        blocked = disabled.get("/api/demo-actors")
        self.assertEqual(blocked.status_code, 404)
        self.assertEqual(blocked.json()["detail"]["code"], "NOT_FOUND")

    def test_order_detail_requires_actor_and_returns_proposal_and_next_actions(self) -> None:
        missing = self.client.get("/api/orders/ORD-00047")
        self.assertEqual(missing.status_code, 401)
        self.assertEqual(missing.json()["detail"]["code"], "ACTOR_REQUIRED")
        self.assertIsInstance(missing.json()["detail"]["message"], str)

        response = self.client.get("/api/orders/ORD-00047", headers=SUBMITTER)
        self.assertEqual(response.status_code, 200)
        order = response.json()
        self.assertEqual(order["order_id"], "ORD-00047")
        self.assertEqual(order["next_actions"], ["submit", "explain", "draft"])
        proposal = order["proposal"]
        self.assertEqual(proposal["action_id"], "ACT-00047-01")
        self.assertEqual(proposal["status"], "PROPOSED")
        self.assertEqual(proposal["version"], 1)
        self.assertIsNone(proposal["submitted_by"])
        self.assertEqual(proposal["execution"], "advisory_only")
        self.assertEqual(proposal["next_actions"], order["next_actions"])

        transit = self.client.get("/api/orders/ORD-02186", headers=APPROVER_L2)
        self.assertEqual(transit.status_code, 200)
        self.assertEqual(
            transit.json()["next_actions"], ["wait_confirmation", "explain"]
        )

    def test_submit_approve_l1_l2_flow_and_idempotency_replay(self) -> None:
        submit_body = {"expected_version": 1, "note": "Gửi duyệt"}
        submitted = self.client.post(
            "/api/proposals/ACT-00047-01/submit",
            headers={**SUBMITTER, "Idempotency-Key": "submit-key-1"},
            json=submit_body,
        )
        self.assertEqual(submitted.status_code, 200)
        view = submitted.json()
        self.assertEqual(view["status"], "PENDING_APPROVAL")
        self.assertEqual(view["version"], 2)
        self.assertEqual(
            view["submitted_by"],
            {"actor_id": "acc_staff_01", "display_name": "Kế toán viên demo"},
        )
        self.assertEqual(view["execution"], "advisory_only")

        replayed = self.client.post(
            "/api/proposals/ACT-00047-01/submit",
            headers={**SUBMITTER, "Idempotency-Key": "submit-key-1"},
            json=submit_body,
        )
        self.assertEqual(replayed.status_code, 200)
        self.assertEqual(replayed.json(), view)

        level1 = self.client.post(
            "/api/proposals/ACT-00047-01/approve",
            headers={**APPROVER_L1, "Idempotency-Key": "approve-l1"},
            json={"expected_version": 2, "note": "OK"},
        )
        self.assertEqual(level1.status_code, 200)
        view_l1 = level1.json()
        self.assertEqual(view_l1["status"], "PENDING_APPROVAL")
        self.assertEqual(view_l1["version"], 3)
        self.assertEqual(len(view_l1["approvals"]), 1)
        self.assertEqual(view_l1["approvals"][0]["level"], 1)
        self.assertEqual(view_l1["approvals"][0]["decision"], "APPROVED")

        final = self.client.post(
            "/api/proposals/ACT-00047-01/approve",
            headers={**APPROVER_L2, "Idempotency-Key": "approve-l2"},
            json={"expected_version": 3, "note": "Duyệt"},
        )
        self.assertEqual(final.status_code, 200)
        view_final = final.json()
        self.assertEqual(view_final["status"], "APPROVED")
        self.assertEqual(view_final["version"], 4)
        self.assertEqual(len(view_final["approvals"]), 2)
        self.assertEqual(view_final["approvals"][1]["level"], 2)
        self.assertEqual(view_final["next_actions"], ["explain", "draft"])

    def test_self_approval_forbidden_403_code(self) -> None:
        self._execute(
            "UPDATE action_proposals SET status = 'PENDING_APPROVAL', version = 2, "
            "submitted_by_actor_id = 'acc_lead_01', submitted_at = ? "
            "WHERE action_id = 'ACT-00047-01'",
            ("2026-12-18T10:00:00+07:00",),
        )
        response = self.client.post(
            "/api/proposals/ACT-00047-01/approve",
            headers={**APPROVER_L1, "Idempotency-Key": "self-approve"},
            json={"expected_version": 2},
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.json()["detail"]["code"], "SELF_APPROVAL_FORBIDDEN"
        )

    def test_wait_confirmation_in_transit(self) -> None:
        response = self.client.post(
            "/api/orders/ORD-02186/wait-confirmations",
            headers={**SUBMITTER, "Idempotency-Key": "wait-key-1"},
            json={"note": "Đang chờ đối tác xác nhận"},
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["order_id"], "ORD-02186")
        self.assertEqual(body["note"], "Đang chờ đối tác xác nhận")
        self.assertEqual(
            body["recorded_by"],
            {"actor_id": "acc_staff_01", "display_name": "Kế toán viên demo"},
        )
        self.assertIsInstance(body["recorded_at"], str)

        conflict = self.client.post(
            "/api/orders/ORD-00047/wait-confirmations",
            headers={**SUBMITTER, "Idempotency-Key": "wait-key-2"},
            json={"note": "Không hợp lệ"},
        )
        self.assertEqual(conflict.status_code, 409)
        self.assertEqual(conflict.json()["detail"]["code"], "STATE_CONFLICT")

    def test_consent_put_by_owner_and_get_shape(self) -> None:
        updated = self.client.put(
            "/api/merchants/MCH-018/consent",
            headers=APPROVER_L2,
            json={"vpbank_sharing": True},
        )
        self.assertEqual(updated.status_code, 200)
        body = updated.json()
        self.assertEqual(body["merchant_id"], "MCH-018")
        self.assertTrue(body["vpbank_sharing"])
        self.assertFalse(body["ai_explanation"])
        self.assertEqual(body["updated_by"], "owner_01")
        self.assertIsNotNone(body["updated_at"])

        fetched = self.client.get("/api/merchants/MCH-018/consent")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json(), body)

        both = self.client.put(
            "/api/merchants/MCH-018/consent",
            headers=APPROVER_L2,
            json={"ai_explanation": True},
        )
        self.assertEqual(both.status_code, 200)
        self.assertTrue(both.json()["vpbank_sharing"])
        self.assertTrue(both.json()["ai_explanation"])

    def test_write_validation_envelopes(self) -> None:
        empty_consent = self.client.put(
            "/api/merchants/MCH-018/consent",
            headers=APPROVER_L2,
            json={},
        )
        self.assertEqual(empty_consent.status_code, 422)
        self.assertEqual(
            empty_consent.json()["detail"]["code"], "VALIDATION_ERROR"
        )

        extra_field = self.client.post(
            "/api/proposals/ACT-00047-01/submit",
            headers={**SUBMITTER, "Idempotency-Key": "extra-key"},
            json={"expected_version": 1, "amount_vnd": 10},
        )
        self.assertEqual(extra_field.status_code, 422)
        self.assertEqual(
            extra_field.json()["detail"]["code"], "VALIDATION_ERROR"
        )

        missing_key = self.client.post(
            "/api/proposals/ACT-00047-01/submit",
            headers=SUBMITTER,
            json={"expected_version": 1},
        )
        self.assertEqual(missing_key.status_code, 422)
        self.assertEqual(
            missing_key.json()["detail"]["code"], "VALIDATION_ERROR"
        )

    def test_cross_shop_404(self) -> None:
        submit = self.client.post(
            "/api/proposals/ACT-01101-01/submit",
            headers={**SUBMITTER, "Idempotency-Key": "cross-submit"},
            json={"expected_version": 1},
        )
        self.assertEqual(submit.status_code, 404)
        self.assertEqual(submit.json()["detail"]["code"], "NOT_FOUND")

        detail = self.client.get("/api/orders/ORD-01101", headers=SUBMITTER)
        self.assertEqual(detail.status_code, 404)
        self.assertEqual(detail.json()["detail"]["code"], "NOT_FOUND")

    def test_demo_reset_restores_initial_state_and_allows_reapproval(self) -> None:
        self.client.put(
            "/api/merchants/MCH-018/consent",
            headers=APPROVER_L2,
            json={"vpbank_sharing": True, "ai_explanation": True},
        )
        self.client.post(
            "/api/orders/ORD-02186/wait-confirmations",
            headers={**SUBMITTER, "Idempotency-Key": "wait-reset"},
            json={"note": "Chờ đối tác"},
        )
        submit_headers = {**SUBMITTER, "Idempotency-Key": "reset-submit"}
        self.assertEqual(
            self.client.post(
                "/api/proposals/ACT-00047-01/submit",
                headers=submit_headers,
                json={"expected_version": 1, "note": "Gửi"},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                "/api/proposals/ACT-00047-01/approve",
                headers={**APPROVER_L1, "Idempotency-Key": "reset-l1"},
                json={"expected_version": 2},
            ).status_code,
            200,
        )
        approved = self.client.post(
            "/api/proposals/ACT-00047-01/approve",
            headers={**APPROVER_L2, "Idempotency-Key": "reset-l2"},
            json={"expected_version": 3},
        )
        self.assertEqual(approved.status_code, 200)
        self.assertEqual(approved.json()["status"], "APPROVED")
        self._execute(
            "UPDATE action_proposals SET stale = 1, "
            "stale_at = '2026-12-18T09:00:00+07:00' "
            "WHERE action_id = 'ACT-01101-01'"
        )
        audit_before = self._scalar("SELECT count(*) FROM audit_logs")

        reset = self.client.post("/api/demo/reset", headers=APPROVER_L2)
        self.assertEqual(reset.status_code, 200)
        body = reset.json()
        self.assertEqual(set(body), {"reset", "demo_mode", "reset_at"})
        self.assertIs(body["reset"], True)
        self.assertIs(body["demo_mode"], True)
        self.assertIsInstance(body["reset_at"], str)

        detail = self.client.get("/api/orders/ORD-00047", headers=SUBMITTER).json()
        proposal = detail["proposal"]
        self.assertEqual(proposal["status"], "PROPOSED")
        self.assertEqual(proposal["version"], 1)
        self.assertIsNone(proposal["submitted_by"])
        self.assertEqual(proposal["approvals"], [])
        self.assertEqual(proposal["next_actions"], ["submit", "explain", "draft"])
        self.assertEqual(
            self._scalar(
                "SELECT approval_status FROM reconciliation_results "
                "WHERE order_id = 'ORD-00047'"
            ),
            "PROPOSED",
        )
        self.assertEqual(self._scalar("SELECT count(*) FROM proposal_decisions"), 0)
        self.assertEqual(self._scalar("SELECT count(*) FROM idempotency_keys"), 0)
        self.assertEqual(self._scalar("SELECT count(*) FROM wait_confirmations"), 0)
        self.assertEqual(
            self._scalar(
                "SELECT stale FROM action_proposals "
                "WHERE action_id = 'ACT-01101-01'"
            ),
            1,
        )
        consent = self.client.get("/api/merchants/MCH-018/consent").json()
        self.assertFalse(consent["vpbank_sharing"])
        self.assertFalse(consent["ai_explanation"])
        self.assertIsNone(consent["updated_at"])
        self.assertIsNone(consent["updated_by"])
        self.assertEqual(
            self._scalar("SELECT count(*) FROM audit_logs WHERE action = 'DEMO_RESET'"),
            1,
        )
        self.assertEqual(
            self._scalar("SELECT count(*) FROM audit_logs"), audit_before + 1
        )

        resubmitted = self.client.post(
            "/api/proposals/ACT-00047-01/submit",
            headers=submit_headers,
            json={"expected_version": 1, "note": "Gửi lại"},
        )
        self.assertEqual(resubmitted.status_code, 200)
        self.assertEqual(resubmitted.json()["status"], "PENDING_APPROVAL")
        self.assertEqual(resubmitted.json()["version"], 2)
        reapproved = self.client.post(
            "/api/proposals/ACT-00047-01/approve",
            headers={**APPROVER_L1, "Idempotency-Key": "reset-l1"},
            json={"expected_version": 2},
        )
        self.assertEqual(reapproved.status_code, 200)
        final = self.client.post(
            "/api/proposals/ACT-00047-01/approve",
            headers={**APPROVER_L2, "Idempotency-Key": "reset-l2"},
            json={"expected_version": 3},
        )
        self.assertEqual(final.status_code, 200)
        self.assertEqual(final.json()["status"], "APPROVED")

    def test_demo_reset_disabled_returns_404_not_found(self) -> None:
        disabled = TestClient(
            create_app(
                container=build_container(replace(self.config, demo_mode=False))
            )
        )
        response = disabled.post("/api/demo/reset", headers=SUBMITTER)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"]["code"], "NOT_FOUND")
        self.assertIsInstance(response.json()["detail"]["message"], str)

    def test_demo_reset_requires_valid_actor(self) -> None:
        missing = self.client.post("/api/demo/reset")
        self.assertEqual(missing.status_code, 401)
        self.assertEqual(missing.json()["detail"]["code"], "ACTOR_REQUIRED")
        self.assertIsInstance(missing.json()["detail"]["message"], str)

        wrong_role = self.client.post(
            "/api/demo/reset",
            headers={
                "X-Demo-Actor-Id": "acc_staff_01",
                "X-Demo-Role": "APPROVER_L1",
            },
        )
        self.assertEqual(wrong_role.status_code, 403)
        self.assertEqual(wrong_role.json()["detail"]["code"], "ROLE_FORBIDDEN")

        unknown = self.client.post(
            "/api/demo/reset",
            headers={
                "X-Demo-Actor-Id": "ghost_actor",
                "X-Demo-Role": "SUBMITTER",
            },
        )
        self.assertEqual(unknown.status_code, 401)
        self.assertEqual(unknown.json()["detail"]["code"], "ACTOR_REQUIRED")


if __name__ == "__main__":
    unittest.main()
