from __future__ import annotations

import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Config, load_timezone
from app.container import build_container
from app.main import create_app
from app.persistence.migrations import ensure_write_schema
from app.pii import mask_text

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1] / "app" / "persistence" / "schema.sql"
)
TZ = load_timezone("Asia/Ho_Chi_Minh")

SUBMITTER = {"X-Demo-Actor-Id": "acc_staff_01", "X-Demo-Role": "SUBMITTER"}
APPROVER_L1 = {"X-Demo-Actor-Id": "acc_lead_01", "X-Demo-Role": "APPROVER_L1"}
OWNER = {"X-Demo-Actor-Id": "owner_01", "X-Demo-Role": "APPROVER_L2"}
RM = {"X-Demo-Actor-Id": "mch018_rm_vpbank", "X-Demo-Role": "RM_VPBANK"}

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

ALL_PERMISSIONS = {
    "reconciliation.view",
    "proposal.submit",
    "proposal.approve_l1",
    "proposal.approve_l2",
    "consent.manage",
    "roles.configure",
    "vpbank_summary.view",
}


class FlexibleRolesTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db_path = Path(self._tmp.name) / "roles.sqlite"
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
                proposal_id="ACT-00047-01",
                approval_level=2,
                changes_books=1,
            )
            self._seed_order(
                connection,
                order_id="ORD-00048",
                proposal_id="ACT-00048-01",
                approval_level=1,
                changes_books=0,
            )
            self._seed_order(
                connection,
                order_id="ORD-00049",
                proposal_id="ACT-00049-01",
                approval_level=1,
                changes_books=0,
            )
            self._seed_order(
                connection,
                order_id="ORD-00050",
                proposal_id="ACT-00050-01",
                approval_level=2,
                changes_books=1,
            )
            self._seed_order(
                connection,
                order_id="ORD-02186",
                proposal_id="ACT-02186-01",
                approval_level=0,
                changes_books=0,
                root_cause_code="IN_TRANSIT",
                approval_status="NONE",
                is_exception=0,
                exposure=0,
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _seed_order(
        connection: sqlite3.Connection,
        *,
        order_id: str,
        proposal_id: str,
        approval_level: int,
        changes_books: int,
        root_cause_code: str = "DUPLICATE_CAPTURE",
        approval_status: str = "PROPOSED",
        is_exception: int = 1,
        exposure: int = 500_000,
    ) -> None:
        connection.execute(
            f"INSERT INTO reconciliation_results ({RESULT_COLUMNS}) "
            f"VALUES ({', '.join('?' for _ in range(27))})",
            (
                order_id,
                "MCH-018",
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
                "P2" if is_exception else "NONE",
                "Cash Accounting",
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
        connection.execute(
            f"INSERT INTO action_proposals ({PROPOSAL_COLUMNS}) "
            f"VALUES ({', '.join('?' for _ in range(21))})",
            (
                proposal_id,
                order_id,
                "MCH-018",
                root_cause_code,
                exposure,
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

    def _rows(self, sql: str, params: tuple = ()) -> list[tuple]:
        connection = sqlite3.connect(self.db_path)
        try:
            return connection.execute(sql, params).fetchall()
        finally:
            connection.close()

    def _scalar(self, sql: str, params: tuple = ()):
        rows = self._rows(sql, params)
        return rows[0][0] if rows else None

    def _roles(self, headers: dict = SUBMITTER) -> dict:
        response = self.client.get("/api/merchants/MCH-018/roles", headers=headers)
        self.assertEqual(response.status_code, 200)
        return response.json()

    def _submit(self, proposal_id: str, headers: dict, key: str) -> object:
        return self.client.post(
            f"/api/proposals/{proposal_id}/submit",
            headers={**headers, "Idempotency-Key": key},
            json={"expected_version": 1},
        )

    def _approve(
        self,
        proposal_id: str,
        headers: dict,
        key: str,
        expected_version: int,
        note: str | None = None,
    ) -> object:
        body: dict = {"expected_version": expected_version}
        if note is not None:
            body["note"] = note
        return self.client.post(
            f"/api/proposals/{proposal_id}/approve",
            headers={**headers, "Idempotency-Key": key},
            json=body,
        )

    def test_seed_template_roles_for_every_merchant(self) -> None:
        config = self._roles()
        permissions = config["permissions"]
        self.assertEqual(len(permissions), 7)
        self.assertEqual({item["code"] for item in permissions}, ALL_PERMISSIONS)
        self.assertTrue(all(item["label"] for item in permissions))
        self.assertEqual(config["policy"], "DUAL_CONTROL")

        roles = {role["role_id"]: role for role in config["roles"]}
        self.assertEqual(
            set(roles),
            {
                "mch018_role_owner",
                "mch018_role_accountant",
                "mch018_role_ops_lead",
                "mch018_role_rm_vpbank",
            },
        )
        self.assertEqual(roles["mch018_role_owner"]["name"], "Chủ shop")
        self.assertTrue(roles["mch018_role_owner"]["is_template"])
        self.assertEqual(
            set(roles["mch018_role_owner"]["permissions"]), ALL_PERMISSIONS
        )
        self.assertEqual(roles["mch018_role_accountant"]["name"], "Kế toán")
        self.assertEqual(
            set(roles["mch018_role_accountant"]["permissions"]),
            {"reconciliation.view", "proposal.submit"},
        )
        self.assertEqual(roles["mch018_role_ops_lead"]["name"], "Trưởng vận hành")
        self.assertEqual(
            set(roles["mch018_role_ops_lead"]["permissions"]),
            {"reconciliation.view", "proposal.approve_l1"},
        )
        self.assertEqual(roles["mch018_role_rm_vpbank"]["name"], "RM VPBank")
        self.assertEqual(
            set(roles["mch018_role_rm_vpbank"]["permissions"]),
            {"vpbank_summary.view"},
        )
        self.assertEqual(roles["mch018_role_rm_vpbank"]["actor_count"], 1)

        actors = self.client.get(
            "/api/demo-actors", params={"merchant_id": "MCH-018"}
        ).json()
        by_id = {actor["actor_id"]: actor for actor in actors}
        self.assertEqual(by_id["acc_staff_01"]["role_id"], "mch018_role_accountant")
        self.assertEqual(by_id["acc_lead_01"]["role_id"], "mch018_role_ops_lead")
        self.assertEqual(by_id["owner_01"]["role_id"], "mch018_role_owner")
        self.assertEqual(by_id["mch018_rm_vpbank"]["role"], "RM_VPBANK")
        self.assertEqual(by_id["mch018_rm_vpbank"]["role_name"], "RM VPBank")
        self.assertEqual(
            set(by_id["mch018_rm_vpbank"]["permissions"]),
            {"vpbank_summary.view"},
        )

        connection = sqlite3.connect(self.db_path)
        try:
            ensure_write_schema(connection)
            connection.commit()
            role_count = connection.execute(
                "SELECT count(*) FROM merchant_roles WHERE merchant_id = 'MCH-018'"
            ).fetchone()[0]
        finally:
            connection.close()
        self.assertEqual(role_count, 4)

        edited = self.client.put(
            "/api/merchants/MCH-018/roles/mch018_role_accountant",
            headers=OWNER,
            json={
                "name": "Kế toán sửa",
                "permissions": ["reconciliation.view", "proposal.submit"],
            },
        )
        self.assertEqual(edited.status_code, 200)
        connection = sqlite3.connect(self.db_path)
        try:
            ensure_write_schema(connection)
            connection.commit()
        finally:
            connection.close()
        roles_after = {
            role["role_id"]: role for role in self._roles()["roles"]
        }
        self.assertEqual(
            roles_after["mch018_role_accountant"]["name"], "Kế toán sửa"
        )

        mch011_roles = self.client.get(
            "/api/merchants/MCH-011/roles", headers=SUBMITTER
        )
        self.assertEqual(mch011_roles.status_code, 404)
        mch011_actor = self.client.get(
            "/api/demo-actors", params={"merchant_id": "MCH-011"}
        ).json()
        self.assertTrue(
            any(actor["actor_id"] == "mch011_rm_vpbank" for actor in mch011_actor)
        )

    def test_custom_role_grants_and_revokes_approve_l1(self) -> None:
        created = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={
                "name": "Duyệt tạm",
                "permissions": ["reconciliation.view", "proposal.approve_l1"],
            },
        )
        self.assertEqual(created.status_code, 200)
        role = created.json()
        role_id = role["role_id"]
        self.assertTrue(role_id.startswith("mch018_role_"))
        self.assertFalse(role["is_template"])

        assigned = self.client.put(
            "/api/merchants/MCH-018/actors/mch018_approver_l1/role",
            headers=OWNER,
            json={"role_id": role_id},
        )
        self.assertEqual(assigned.status_code, 200)
        self.assertEqual(assigned.json()["role_name"], "Duyệt tạm")

        self.assertEqual(self._submit("ACT-00048-01", SUBMITTER, "k-submit-1").status_code, 200)
        custom_headers = {
            "X-Demo-Actor-Id": "mch018_approver_l1",
            "X-Demo-Role": role_id,
        }
        approved = self._approve("ACT-00048-01", custom_headers, "k-app-1", 2)
        self.assertEqual(approved.status_code, 200)
        self.assertEqual(approved.json()["status"], "APPROVED")

        self.assertEqual(self._submit("ACT-00049-01", SUBMITTER, "k-submit-2").status_code, 200)
        updated = self.client.put(
            f"/api/merchants/MCH-018/roles/{role_id}",
            headers=OWNER,
            json={"name": "Duyệt tạm", "permissions": ["reconciliation.view"]},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["permissions"], ["reconciliation.view"])
        denied = self._approve("ACT-00049-01", custom_headers, "k-app-2", 2)
        self.assertEqual(denied.status_code, 403)
        self.assertEqual(denied.json()["detail"]["code"], "ROLE_FORBIDDEN")

    def test_dual_control_blocks_self_approval_and_duplicate_approver(self) -> None:
        submitted = self._submit("ACT-00047-01", OWNER, "dual-owner-submit")
        self.assertEqual(submitted.status_code, 200)
        self.assertEqual(submitted.json()["status"], "PENDING_APPROVAL")
        self_approved = self._approve("ACT-00047-01", OWNER, "dual-owner-approve", 2)
        self.assertEqual(self_approved.status_code, 403)
        self.assertEqual(
            self_approved.json()["detail"]["code"], "SELF_APPROVAL_FORBIDDEN"
        )

        self.assertEqual(self._submit("ACT-00050-01", SUBMITTER, "dual-submit").status_code, 200)
        first = self._approve("ACT-00050-01", OWNER, "dual-l1", 2)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["status"], "PENDING_APPROVAL")
        second = self._approve("ACT-00050-01", OWNER, "dual-l2", 3)
        self.assertEqual(second.status_code, 403)
        self.assertEqual(second.json()["detail"]["code"], "DUPLICATE_APPROVER")

    def test_sole_owner_two_step_same_actor_level1_and_reject_one_step(self) -> None:
        policy = self.client.put(
            "/api/merchants/MCH-018/policy",
            headers=OWNER,
            json={"policy": "SOLE_OWNER_2STEP"},
        )
        self.assertEqual(policy.status_code, 200)
        self.assertEqual(policy.json()["policy"], "SOLE_OWNER_2STEP")

        submitted = self._submit("ACT-00048-01", OWNER, "sole-submit")
        self.assertEqual(submitted.status_code, 200)
        self.assertEqual(submitted.json()["status"], "PENDING_APPROVAL")
        self.assertEqual(submitted.json()["version"], 2)

        step1 = self._approve("ACT-00048-01", OWNER, "sole-step1", 2, "Duyệt bước 1")
        self.assertEqual(step1.status_code, 200)
        body1 = step1.json()
        self.assertEqual(body1["status"], "PENDING_APPROVAL")
        self.assertEqual(body1["version"], 3)
        self.assertEqual(len(body1["approvals"]), 1)
        self.assertEqual(body1["approvals"][0]["level"], 1)
        self.assertEqual(body1["approvals"][0]["actor_id"], "owner_01")

        missing_note = self._approve("ACT-00048-01", OWNER, "sole-step2-bad", 3, "   ")
        self.assertEqual(missing_note.status_code, 422)
        self.assertEqual(
            missing_note.json()["detail"]["code"], "VALIDATION_ERROR"
        )
        self.assertEqual(
            self._scalar(
                "SELECT version FROM action_proposals WHERE action_id = 'ACT-00048-01'"
            ),
            3,
        )

        step2 = self._approve("ACT-00048-01", OWNER, "sole-step2", 3, "Tôi xác nhận")
        self.assertEqual(step2.status_code, 200)
        body2 = step2.json()
        self.assertEqual(body2["status"], "APPROVED")
        self.assertEqual(body2["version"], 4)
        self.assertEqual(len(body2["approvals"]), 2)
        self.assertEqual(body2["approvals"][1]["level"], 2)
        self.assertEqual(body2["approvals"][1]["actor_id"], "owner_01")

        actions = [
            row[0]
            for row in self._rows(
                "SELECT action FROM audit_logs "
                "WHERE action_id = 'ACT-00048-01' ORDER BY rowid"
            )
        ]
        self.assertEqual(
            actions,
            [
                "PROPOSAL_SUBMITTED",
                "PROPOSAL_APPROVAL_RECORDED",
                "PROPOSAL_APPROVAL_RECORDED",
                "PROPOSAL_APPROVED",
            ],
        )
        recorded_reasons = [
            row[0]
            for row in self._rows(
                "SELECT reason FROM audit_logs "
                "WHERE action_id = 'ACT-00048-01' "
                "AND action = 'PROPOSAL_APPROVAL_RECORDED' ORDER BY rowid"
            )
        ]
        self.assertEqual(recorded_reasons, ["Duyệt bước 1", "Tôi xác nhận"])

        self.assertEqual(
            self._submit("ACT-00049-01", OWNER, "sole-rej-submit").status_code, 200
        )
        rejected = self.client.post(
            "/api/proposals/ACT-00049-01/reject",
            headers={**OWNER, "Idempotency-Key": "sole-reject"},
            json={"expected_version": 2, "reason": "Thiếu chứng từ"},
        )
        self.assertEqual(rejected.status_code, 200)
        self.assertEqual(rejected.json()["status"], "REJECTED")

        self.assertEqual(
            self._submit("ACT-00050-01", OWNER, "sole-same-reject-submit").status_code,
            200,
        )
        step1_again = self._approve(
            "ACT-00050-01", APPROVER_L1, "sole-same-step1", 2
        )
        self.assertEqual(step1_again.status_code, 200)
        same_actor_reject = self.client.post(
            "/api/proposals/ACT-00050-01/reject",
            headers={**APPROVER_L1, "Idempotency-Key": "sole-same-reject"},
            json={"expected_version": 3, "reason": "Cùng người duyệt từ chối"},
        )
        self.assertEqual(same_actor_reject.status_code, 200)
        self.assertEqual(same_actor_reject.json()["status"], "REJECTED")
        self.assertEqual(len(same_actor_reject.json()["approvals"]), 2)
        self.assertEqual(same_actor_reject.json()["approvals"][1]["decision"], "REJECTED")

    def test_rm_forbidden_on_order_submit_approve_consent_wait_and_reset(self) -> None:
        detail = self.client.get("/api/orders/ORD-00047", headers=RM)
        self.assertEqual(detail.status_code, 403)
        self.assertEqual(detail.json()["detail"]["code"], "ROLE_FORBIDDEN")

        submit = self._submit("ACT-00047-01", RM, "rm-submit")
        self.assertEqual(submit.status_code, 403)
        self.assertEqual(submit.json()["detail"]["code"], "ROLE_FORBIDDEN")

        self.assertEqual(self._submit("ACT-00047-01", SUBMITTER, "sub-for-rm").status_code, 200)
        approve = self._approve("ACT-00047-01", RM, "rm-approve", 2)
        self.assertEqual(approve.status_code, 403)
        self.assertEqual(approve.json()["detail"]["code"], "ROLE_FORBIDDEN")

        consent = self.client.put(
            "/api/merchants/MCH-018/consent",
            headers=RM,
            json={"vpbank_sharing": True},
        )
        self.assertEqual(consent.status_code, 403)
        self.assertEqual(consent.json()["detail"]["code"], "ROLE_FORBIDDEN")

        wait = self.client.post(
            "/api/orders/ORD-02186/wait-confirmations",
            headers={**RM, "Idempotency-Key": "rm-wait"},
            json={"note": "Chờ"},
        )
        self.assertEqual(wait.status_code, 403)
        self.assertEqual(wait.json()["detail"]["code"], "ROLE_FORBIDDEN")

        reset = self.client.post("/api/demo/reset", headers=RM)
        self.assertEqual(reset.status_code, 403)
        self.assertEqual(reset.json()["detail"]["code"], "ROLE_FORBIDDEN")

    def test_cross_shop_role_api_404(self) -> None:
        calls = (
            ("get", "/api/merchants/MCH-011/roles", None),
            ("post", "/api/merchants/MCH-011/roles", {"name": "X", "permissions": []}),
            (
                "put",
                "/api/merchants/MCH-011/roles/mch011_role_owner",
                {"name": "X", "permissions": ["reconciliation.view"]},
            ),
            ("delete", "/api/merchants/MCH-011/roles/mch011_role_owner", None),
            (
                "put",
                "/api/merchants/MCH-011/actors/mch011_submitter/role",
                {"role_id": "mch018_role_owner"},
            ),
            ("get", "/api/merchants/MCH-011/policy", None),
            ("put", "/api/merchants/MCH-011/policy", {"policy": "SOLE_OWNER_2STEP"}),
        )
        for method, path, body in calls:
            with self.subTest(method=method, path=path):
                kwargs: dict = {"headers": SUBMITTER}
                if body is not None:
                    kwargs["json"] = body
                response = getattr(self.client, method)(path, **kwargs)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"]["code"], "NOT_FOUND")

    def test_self_lockout_delete_in_use_and_validation(self) -> None:
        lockout = self.client.put(
            "/api/merchants/MCH-018/roles/mch018_role_owner",
            headers=OWNER,
            json={
                "name": "Chủ shop",
                "permissions": ["reconciliation.view"],
            },
        )
        self.assertEqual(lockout.status_code, 403)
        self.assertEqual(lockout.json()["detail"]["code"], "ROLE_FORBIDDEN")
        owner_role = {
            role["role_id"]: role for role in self._roles()["roles"]
        }["mch018_role_owner"]
        self.assertIn("roles.configure", owner_role["permissions"])

        invalid_perm = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "Lỗi", "permissions": ["khong.ton_tai"]},
        )
        self.assertEqual(invalid_perm.status_code, 422)
        self.assertEqual(
            invalid_perm.json()["detail"]["code"], "VALIDATION_ERROR"
        )
        empty_name = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "   ", "permissions": []},
        )
        self.assertEqual(empty_name.status_code, 422)
        duplicate_name = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "Chủ shop", "permissions": ["reconciliation.view"]},
        )
        self.assertEqual(duplicate_name.status_code, 409)
        self.assertEqual(
            duplicate_name.json()["detail"]["code"], "ROLE_NAME_CONFLICT"
        )

        in_use = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "Có người dùng", "permissions": ["reconciliation.view"]},
        ).json()
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/actors/mch018_submitter/role",
                headers=OWNER,
                json={"role_id": in_use["role_id"]},
            ).status_code,
            200,
        )
        blocked_delete = self.client.delete(
            f"/api/merchants/MCH-018/roles/{in_use['role_id']}",
            headers=OWNER,
        )
        self.assertEqual(blocked_delete.status_code, 409)
        self.assertEqual(blocked_delete.json()["detail"]["code"], "ROLE_IN_USE")

        unused = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "Chưa dùng", "permissions": ["reconciliation.view"]},
        ).json()
        deleted = self.client.delete(
            f"/api/merchants/MCH-018/roles/{unused['role_id']}",
            headers=OWNER,
        )
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.json()["deleted"])
        remaining = {role["role_id"] for role in self._roles()["roles"]}
        self.assertNotIn(unused["role_id"], remaining)

    def test_self_lockout_via_role_assignment_is_forbidden(self) -> None:
        created = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "Chỉ xem", "permissions": ["reconciliation.view"]},
        )
        self.assertEqual(created.status_code, 200)
        role_id = created.json()["role_id"]

        self_assign = self.client.put(
            "/api/merchants/MCH-018/actors/owner_01/role",
            headers=OWNER,
            json={"role_id": role_id},
        )
        self.assertEqual(self_assign.status_code, 403)
        self.assertEqual(
            self_assign.json()["detail"]["code"], "ROLE_FORBIDDEN"
        )
        self.assertEqual(
            self._scalar(
                "SELECT role_id FROM demo_actors WHERE actor_id = 'owner_01'"
            ),
            "mch018_role_owner",
        )

        other_assign = self.client.put(
            "/api/merchants/MCH-018/actors/mch018_approver_l1/role",
            headers=OWNER,
            json={"role_id": role_id},
        )
        self.assertEqual(other_assign.status_code, 200)
        self.assertEqual(other_assign.json()["role_id"], role_id)

    def test_rm_and_zero_permission_roles_are_denied_data_endpoints(self) -> None:
        approve = self._approve("ACT-00047-01", RM, "rm-approve-proposed", 1)
        self.assertEqual(approve.status_code, 403)
        self.assertEqual(approve.json()["detail"]["code"], "ROLE_FORBIDDEN")
        reject = self.client.post(
            "/api/proposals/ACT-00047-01/reject",
            headers={**RM, "Idempotency-Key": "rm-reject-proposed"},
            json={"expected_version": 1, "reason": "Không đồng ý"},
        )
        self.assertEqual(reject.status_code, 403)
        self.assertEqual(reject.json()["detail"]["code"], "ROLE_FORBIDDEN")
        self.assertEqual(
            self._scalar(
                "SELECT status FROM action_proposals WHERE action_id = 'ACT-00047-01'"
            ),
            "PROPOSED",
        )

        for method, path, body in (
            ("get", "/api/merchants/MCH-018/channel-scores", None),
            ("get", "/api/merchants/MCH-018/cashflow/timeline?milestone=T2", None),
            ("get", "/api/merchants/MCH-018/cashflow-health", None),
            ("post", "/api/orders/ORD-00047/explain", {}),
            ("post", "/api/orders/ORD-00047/draft", {"draft_type": "claim"}),
        ):
            with self.subTest(method=method, path=path):
                kwargs: dict = {"headers": RM}
                if body is not None:
                    kwargs["json"] = body
                response = getattr(self.client, method)(path, **kwargs)
                self.assertEqual(response.status_code, 403)
                self.assertEqual(
                    response.json()["detail"]["code"], "ROLE_FORBIDDEN"
                )

        vpbank = self.client.get(
            "/api/merchants/MCH-018/vpbank-summary/preview", headers=RM
        )
        self.assertEqual(vpbank.status_code, 403)
        self.assertEqual(
            vpbank.json()["detail"]["code"], "CONSENT_REQUIRED"
        )

        empty_role = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "Không quyền", "permissions": []},
        ).json()
        assign = self.client.put(
            "/api/merchants/MCH-018/actors/mch018_submitter/role",
            headers=OWNER,
            json={"role_id": empty_role["role_id"]},
        )
        self.assertEqual(assign.status_code, 200)
        empty_headers = {
            "X-Demo-Actor-Id": "mch018_submitter",
            "X-Demo-Role": empty_role["role_id"],
        }
        denied = self.client.get(
            "/api/merchants/MCH-018/channel-scores", headers=empty_headers
        )
        self.assertEqual(denied.status_code, 403)
        self.assertEqual(denied.json()["detail"]["code"], "ROLE_FORBIDDEN")

    def test_role_names_are_masked_in_responses_audit_and_are_audited(self) -> None:
        raw_name = "Hotline 0901234567"
        masked_name = mask_text(raw_name)
        created = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": raw_name, "permissions": ["reconciliation.view"]},
        )
        self.assertEqual(created.status_code, 200)
        role = created.json()
        role_id = role["role_id"]
        self.assertEqual(role["name"], masked_name)
        self.assertEqual(
            self._scalar(
                "SELECT name FROM merchant_roles WHERE role_id = ?", (role_id,)
            ),
            masked_name,
        )

        raw_update = "Liên hệ 0987654321"
        masked_update = mask_text(raw_update)
        updated = self.client.put(
            f"/api/merchants/MCH-018/roles/{role_id}",
            headers=OWNER,
            json={"name": raw_update, "permissions": ["reconciliation.view"]},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["name"], masked_update)

        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/actors/mch018_approver_l1/role",
                headers=OWNER,
                json={"role_id": role_id},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/policy",
                headers=OWNER,
                json={"policy": "SOLE_OWNER_2STEP"},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/actors/mch018_approver_l1/role",
                headers=OWNER,
                json={"role_id": "mch018_role_ops_lead"},
            ).status_code,
            200,
        )
        deleted = self.client.delete(
            f"/api/merchants/MCH-018/roles/{role_id}", headers=OWNER
        )
        self.assertEqual(deleted.status_code, 200)

        audits = self._rows(
            "SELECT action, reason FROM audit_logs "
            "WHERE merchant_id = 'MCH-018' "
            "AND action IN ('ROLE_CREATED', 'ROLE_UPDATED', 'ROLE_DELETED', "
            "'ACTOR_ROLE_ASSIGNED', 'APPROVAL_POLICY_CHANGED') "
            "ORDER BY rowid"
        )
        self.assertEqual(
            [row[0] for row in audits],
            [
                "ROLE_CREATED",
                "ROLE_UPDATED",
                "ACTOR_ROLE_ASSIGNED",
                "APPROVAL_POLICY_CHANGED",
                "ACTOR_ROLE_ASSIGNED",
                "ROLE_DELETED",
            ],
        )
        reasons = [row[1] for row in audits]
        self.assertEqual(reasons[0], masked_name)
        self.assertEqual(reasons[1], masked_update)
        self.assertEqual(reasons[2], masked_update)
        self.assertEqual(reasons[3], "SOLE_OWNER_2STEP")
        self.assertEqual(reasons[5], masked_update)
        self.assertNotIn(raw_name, reasons)
        self.assertNotIn(raw_update, reasons)

    def test_sole_owner_level2_requires_two_steps_and_second_step_permission(self) -> None:
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/policy",
                headers=OWNER,
                json={"policy": "SOLE_OWNER_2STEP"},
            ).status_code,
            200,
        )
        self.assertEqual(
            self._submit("ACT-00047-01", OWNER, "sole-l2-submit").status_code,
            200,
        )
        step1 = self._approve(
            "ACT-00047-01", APPROVER_L1, "sole-l2-step1", 2, "Bước 1"
        )
        self.assertEqual(step1.status_code, 200)
        self.assertEqual(step1.json()["status"], "PENDING_APPROVAL")
        self.assertEqual(step1.json()["version"], 3)

        denied = self._approve(
            "ACT-00047-01", APPROVER_L1, "sole-l2-step2-denied", 3, "Bước 2"
        )
        self.assertEqual(denied.status_code, 403)
        self.assertEqual(denied.json()["detail"]["code"], "ROLE_FORBIDDEN")

        step2 = self._approve(
            "ACT-00047-01", OWNER, "sole-l2-step2", 3, "Chủ hộ xác nhận"
        )
        self.assertEqual(step2.status_code, 200)
        self.assertEqual(step2.json()["status"], "APPROVED")
        self.assertEqual(step2.json()["version"], 4)
        self.assertEqual(len(step2.json()["approvals"]), 2)

    def test_demo_reset_restores_templates_assignments_and_policy(self) -> None:
        custom = self.client.post(
            "/api/merchants/MCH-018/roles",
            headers=OWNER,
            json={"name": "Tùy biến", "permissions": ["reconciliation.view"]},
        ).json()
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/roles/mch018_role_accountant",
                headers=OWNER,
                json={
                    "name": "Kế toán đổi",
                    "permissions": ["reconciliation.view", "proposal.submit"],
                },
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/policy",
                headers=OWNER,
                json={"policy": "SOLE_OWNER_2STEP"},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                "/api/merchants/MCH-018/actors/mch018_approver_l1/role",
                headers=OWNER,
                json={"role_id": custom["role_id"]},
            ).status_code,
            200,
        )

        reset = self.client.post("/api/demo/reset", headers=OWNER)
        self.assertEqual(reset.status_code, 200)

        config = self._roles()
        self.assertEqual(config["policy"], "DUAL_CONTROL")
        roles = {role["role_id"]: role for role in config["roles"]}
        self.assertEqual(
            set(roles),
            {
                "mch018_role_owner",
                "mch018_role_accountant",
                "mch018_role_ops_lead",
                "mch018_role_rm_vpbank",
            },
        )
        self.assertEqual(roles["mch018_role_accountant"]["name"], "Kế toán")
        self.assertEqual(
            set(roles["mch018_role_owner"]["permissions"]), ALL_PERMISSIONS
        )

        actors = self.client.get(
            "/api/demo-actors", params={"merchant_id": "MCH-018"}
        ).json()
        by_id = {actor["actor_id"]: actor for actor in actors}
        self.assertEqual(by_id["mch018_approver_l1"]["role_id"], "mch018_role_ops_lead")
        self.assertEqual(by_id["mch018_rm_vpbank"]["role_id"], "mch018_role_rm_vpbank")
        self.assertEqual(
            self._scalar("SELECT count(*) FROM audit_logs WHERE action = 'DEMO_RESET'"),
            1,
        )


if __name__ == "__main__":
    unittest.main()
