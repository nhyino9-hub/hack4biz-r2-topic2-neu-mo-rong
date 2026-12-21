from __future__ import annotations

import hashlib
import json
import uuid
from collections.abc import Callable

from app.application.errors import WriteError
from app.application.ports import (
    MerchantReadRepository,
    WriteRepository,
    WriteTransaction,
)
from app.domain.approval import next_actions
from app.domain.permissions import (
    DEFAULT_APPROVAL_POLICY,
    LEGACY_ROLE_ALIASES,
    LEGACY_ROLE_PERMISSIONS,
    PERMISSION_CONSENT_MANAGE,
    PERMISSION_LABELS,
    PERMISSION_PROPOSAL_APPROVE_L1,
    PERMISSION_PROPOSAL_APPROVE_L2,
    PERMISSION_PROPOSAL_SUBMIT,
    PERMISSION_RECONCILIATION_VIEW,
    PERMISSION_ROLES_CONFIGURE,
    POLICY_SOLE_OWNER_2STEP,
    is_valid_permission,
    is_valid_policy,
)

SUBMITTER = "SUBMITTER"
APPROVER_L1 = "APPROVER_L1"
APPROVER_L2 = "APPROVER_L2"
RM_VPBANK = "RM_VPBANK"
ALL_ROLES = (SUBMITTER, APPROVER_L1, APPROVER_L2)
APPROVER_ROLES = (APPROVER_L1, APPROVER_L2)
CONSENT_PURPOSES = ("vpbank_sharing", "ai_explanation")

ENDPOINT_SUBMIT = "submit"
ENDPOINT_APPROVE = "approve"
ENDPOINT_REJECT = "reject"
ENDPOINT_WAIT = "wait-confirmations"


def request_fingerprint(method: str, resource: str, body: dict | None) -> str:
    canonical = json.dumps(
        {"method": method, "resource": resource, "body": body or {}},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class WriteService:
    def __init__(
        self,
        repository: WriteRepository,
        read_repository: MerchantReadRepository,
        mask_text: Callable[[str], str],
        clock: Callable[[], str],
    ) -> None:
        self._repository = repository
        self._read_repository = read_repository
        self._mask_text = mask_text
        self._clock = clock

    @staticmethod
    def _role_record(
        tx: WriteTransaction, role_id: str | None, merchant_id: str
    ) -> dict | None:
        if not role_id:
            return None
        getter = getattr(tx, "get_role", None)
        if not callable(getter):
            return None
        role = getter(role_id)
        if role is None or role.get("merchant_id") != merchant_id:
            return None
        return role

    @staticmethod
    def permissions_for_actor(
        tx: WriteTransaction, actor: dict
    ) -> list[str]:
        role_id = actor.get("role_id")
        getter = getattr(tx, "get_role", None)
        if role_id and callable(getter):
            role = getter(role_id)
            if (
                role is not None
                and role.get("merchant_id") == actor.get("merchant_id")
            ):
                return list(role.get("permissions") or [])
        return list(LEGACY_ROLE_PERMISSIONS.get(actor.get("role", ""), ()))

    def _enrich_actor(
        self, tx: WriteTransaction, actor: dict
    ) -> dict:
        role_id = actor.get("role_id")
        role = self._role_record(tx, role_id, actor["merchant_id"])
        if role is not None:
            permissions = list(role.get("permissions") or [])
            role_name = role.get("name")
        else:
            permissions = list(
                self.permissions_for_actor(tx, actor)
            )
            role_name = actor.get("role")
        enriched = dict(actor)
        enriched["role_id"] = role_id
        enriched["role_name"] = role_name
        enriched["permissions"] = permissions
        return enriched

    def _authenticate(
        self,
        tx: WriteTransaction,
        actor_id: str,
        role: str,
        allowed_roles: tuple[str, ...] | None = None,
    ) -> dict:
        if not isinstance(actor_id, str) or not actor_id.strip():
            raise WriteError(
                "ACTOR_REQUIRED",
                401,
                "Thiếu X-Demo-Actor-Id hoặc actor không có trong roster.",
            )
        actor = tx.get_actor(actor_id)
        if actor is None:
            raise WriteError(
                "ACTOR_REQUIRED",
                401,
                "Actor không có trong roster demo.",
            )
        assigned_role_id = actor.get("role_id")
        role_matches = False
        if isinstance(role, str) and role:
            if assigned_role_id and role == assigned_role_id:
                role_matches = True
            elif role in LEGACY_ROLE_ALIASES and role == actor.get("role"):
                role_matches = True
        if not role_matches:
            raise WriteError(
                "ROLE_FORBIDDEN",
                403,
                "Vai trò không khớp roster demo.",
            )
        if allowed_roles is not None and role not in allowed_roles:
            raise WriteError(
                "ROLE_FORBIDDEN",
                403,
                "Vai trò không được phép cho hành động này.",
            )
        return self._enrich_actor(tx, actor)

    def authenticate(
        self,
        actor_id: str,
        role: str,
        allowed_roles: tuple[str, ...] | None = None,
    ) -> dict:
        with self._repository.transaction() as tx:
            return self._authenticate(tx, actor_id, role, allowed_roles)

    @staticmethod
    def require_permission(actor: dict, permission: str) -> None:
        if permission not in (actor.get("permissions") or ()):
            raise WriteError(
                "ROLE_FORBIDDEN",
                403,
                "Vai trò không được phép cho hành động này.",
            )

    @staticmethod
    def require_any_permission(
        actor: dict, permissions: tuple[str, ...]
    ) -> None:
        owned = set(actor.get("permissions") or ())
        if not any(permission in owned for permission in permissions):
            raise WriteError(
                "ROLE_FORBIDDEN",
                403,
                "Vai trò không được phép cho hành động này.",
            )

    @staticmethod
    def _policy(tx: WriteTransaction, merchant_id: str) -> str:
        getter = getattr(tx, "get_approval_policy", None)
        if not callable(getter):
            return DEFAULT_APPROVAL_POLICY
        policy = getter(merchant_id)
        return policy or DEFAULT_APPROVAL_POLICY

    def _authorize_merchant_actor(
        self,
        tx: WriteTransaction,
        actor_id: str,
        role: str,
        merchant_id: str,
        required_permission: str | None = None,
    ) -> dict:
        actor = self._authenticate(tx, actor_id, role)
        if actor["merchant_id"] != merchant_id:
            raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
        if required_permission is not None:
            self.require_permission(actor, required_permission)
        return actor

    def list_demo_actors(self, merchant_id: str | None = None) -> list[dict]:
        with self._repository.transaction() as tx:
            actors = tx.list_actors(merchant_id)
            return [self._enrich_actor(tx, actor) for actor in actors]

    def reset_demo(
        self, actor_id: str, role: str, demo_mode: bool
    ) -> dict:
        if not demo_mode:
            raise WriteError("NOT_FOUND", 404, "Demo mode đang tắt.")
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            is_rm = actor.get("role") == RM_VPBANK or str(
                actor.get("role_id") or ""
            ).endswith("_role_rm_vpbank")
            if is_rm:
                raise WriteError(
                    "ROLE_FORBIDDEN",
                    403,
                    "RM VPBank không được phép đặt lại demo.",
                )
            tx.clear_proposal_decisions()
            tx.reset_action_proposals()
            tx.clear_idempotency_keys()
            tx.clear_wait_confirmations()
            tx.reset_merchant_consents()
            tx.reset_roles_and_policy()
            tx.sync_reconciliation_approval_statuses()
            now = self._clock()
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="DEMO_RESET",
                    merchant_id=actor["merchant_id"],
                    order_id=None,
                    action_id=None,
                    before_status=None,
                    after_status=None,
                    reason=None,
                    idempotency_key=None,
                    now=now,
                )
            )
            return {"reset": True, "demo_mode": True, "reset_at": now}

    @staticmethod
    def _require_idempotency_key(key: object) -> str:
        if (
            not isinstance(key, str)
            or not key.strip()
            or len(key) > 255
        ):
            raise WriteError(
                "VALIDATION_ERROR",
                422,
                "Thiếu hoặc sai Idempotency-Key.",
            )
        return key

    def _mask(self, value: str | None) -> str | None:
        if value is None:
            return None
        return self._mask_text(value)

    @staticmethod
    def _replay(
        tx: WriteTransaction,
        actor_id: str,
        endpoint: str,
        key: str,
        fingerprint: str,
    ) -> dict | None:
        record = tx.find_idempotency(actor_id, endpoint, key)
        if record is None:
            return None
        if record.get("request_hash") != fingerprint:
            raise WriteError(
                "IDEMPOTENCY_CONFLICT",
                409,
                "Idempotency-Key đã được dùng với yêu cầu khác.",
            )
        return record.get("response_body")

    @staticmethod
    def _audit_entry(
        *,
        actor_id: str,
        role: str,
        action: str,
        merchant_id: str,
        order_id: str | None,
        action_id: str | None,
        before_status: str | None,
        after_status: str | None,
        reason: str | None,
        idempotency_key: str | None,
        now: str,
    ) -> dict:
        return {
            "audit_id": f"AUD-{uuid.uuid4().hex}",
            "at": now,
            "actor": actor_id,
            "action": action,
            "order_id": order_id,
            "merchant_id": merchant_id,
            "source_record_ids_json": "[]",
            "role": role,
            "action_id": action_id,
            "before_status": before_status,
            "after_status": after_status,
            "reason": reason,
            "idempotency_key": idempotency_key,
        }

    def proposal_view(
        self, tx: WriteTransaction, proposal: dict, actor: dict
    ) -> dict:
        submitted_by_id = proposal.get("submitted_by_actor_id")
        submitted_by = None
        if submitted_by_id:
            submitter = tx.get_actor(submitted_by_id)
            submitted_by = {
                "actor_id": submitted_by_id,
                "display_name": (
                    submitter["display_name"] if submitter else submitted_by_id
                ),
            }

        decisions = tx.list_decisions(proposal["action_id"])
        approvals: list[dict] = []
        for decision in decisions:
            display_name = decision.get("display_name")
            if display_name is None:
                resolved = tx.get_actor(decision["actor_id"])
                display_name = (
                    resolved["display_name"] if resolved else decision["actor_id"]
                )
            approvals.append(
                {
                    "level": int(decision["level"]),
                    "actor_id": decision["actor_id"],
                    "display_name": display_name,
                    "decision": decision["decision"],
                    "created_at": decision["created_at"],
                }
            )

        actions = next_actions(
            status=proposal["status"],
            approval_level=int(proposal["approval_level"]),
            root_cause_code=proposal["root_cause_code"],
            permissions=actor.get("permissions") or (),
            actor_id=actor["actor_id"],
            submitted_by_actor_id=submitted_by_id,
            approvals_count=len(approvals),
            policy=self._policy(tx, proposal["merchant_id"]),
        )
        return {
            "action_id": proposal["action_id"],
            "order_id": proposal["order_id"],
            "amount_vnd": int(proposal["amount_vnd"]),
            "approval_level": int(proposal["approval_level"]),
            "changes_books": bool(proposal["changes_books"]),
            "status": proposal["status"],
            "stale": bool(proposal["stale"]),
            "version": int(proposal["version"]),
            "execution": "advisory_only",
            "submitted_by": submitted_by,
            "approvals": approvals,
            "next_actions": actions,
        }

    def get_order_detail(
        self, order_id: str, actor_id: str, role: str
    ) -> dict:
        self._read_repository.ensure_ready()
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            self.require_permission(actor, PERMISSION_RECONCILIATION_VIEW)
            order = self._read_repository.order(order_id)
            if order is None or order.get("merchant_id") != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy đơn hàng.")
            proposal = tx.get_latest_proposal(order_id)
            if proposal is not None:
                view = self.proposal_view(tx, proposal, actor)
                order_actions = list(view["next_actions"])
            else:
                view = None
                order_actions = next_actions(
                    status=order.get("approval_status", "NONE"),
                    approval_level=int(order.get("approval_level", 0)),
                    root_cause_code=order.get("root_cause_code", "NONE"),
                    permissions=actor.get("permissions") or (),
                    actor_id=actor["actor_id"],
                    submitted_by_actor_id=None,
                    approvals_count=0,
                    policy=self._policy(tx, actor["merchant_id"]),
                )
            detail = dict(order)
            detail["proposal"] = view
            detail["next_actions"] = order_actions
            return detail

    def submit(
        self,
        action_id: str,
        actor_id: str,
        role: str,
        idempotency_key: str,
        expected_version: int,
        note: str | None = None,
    ) -> dict:
        key = self._require_idempotency_key(idempotency_key)
        fingerprint = request_fingerprint(
            "POST",
            f"/api/proposals/{action_id}/submit",
            {"expected_version": expected_version, "note": note},
        )
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            self.require_permission(actor, PERMISSION_PROPOSAL_SUBMIT)
            replayed = self._replay(
                tx, actor_id, ENDPOINT_SUBMIT, key, fingerprint
            )
            if replayed is not None:
                return replayed

            proposal = tx.get_proposal(action_id)
            if proposal is None or proposal["merchant_id"] != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy đề xuất.")
            if proposal["root_cause_code"] == "IN_TRANSIT":
                raise WriteError(
                    "ORDER_IN_TRANSIT_LOCKED",
                    409,
                    "Đơn đang IN_TRANSIT; chỉ cho phép ghi nhận chờ xác nhận.",
                )
            current_version = int(proposal["version"])
            if bool(proposal["stale"]):
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    "Đề xuất đã hết hiệu lực. Vui lòng tải lại.",
                )
            if expected_version != current_version:
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    f"Đề xuất đã đổi phiên bản "
                    f"(expected {expected_version}, current {current_version}). "
                    "Vui lòng tải lại.",
                )
            if proposal["status"] != "PROPOSED":
                raise WriteError(
                    "STATE_CONFLICT",
                    409,
                    "Chỉ đề xuất ở trạng thái PROPOSED mới được gửi duyệt.",
                )

            now = self._clock()
            masked_note = self._mask(note)
            level = int(proposal["approval_level"])
            if level == 0:
                new_status = "APPROVED"
                decided_at = now
            else:
                new_status = "PENDING_APPROVAL"
                decided_at = None
            fields = {
                "status": new_status,
                "version": current_version + 1,
                "submitted_by_actor_id": actor_id,
                "submitted_at": now,
                "decided_at": decided_at,
            }
            if not tx.update_proposal(action_id, current_version, fields):
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    "Đề xuất đã đổi phiên bản. Vui lòng tải lại.",
                )

            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="PROPOSAL_SUBMITTED",
                    merchant_id=proposal["merchant_id"],
                    order_id=proposal["order_id"],
                    action_id=action_id,
                    before_status="PROPOSED",
                    after_status=new_status,
                    reason=masked_note,
                    idempotency_key=key,
                    now=now,
                )
            )
            if level == 0:
                tx.insert_audit(
                    self._audit_entry(
                        actor_id=actor_id,
                        role=role,
                        action="PROPOSAL_APPROVED",
                        merchant_id=proposal["merchant_id"],
                        order_id=proposal["order_id"],
                        action_id=action_id,
                        before_status="PROPOSED",
                        after_status="APPROVED",
                        reason=masked_note,
                        idempotency_key=key,
                        now=now,
                    )
                )
            tx.sync_result_status(
                proposal["order_id"],
                proposal["as_of_date"],
                proposal["rule_version"],
                new_status,
            )
            updated = tx.get_proposal(action_id)
            view = self.proposal_view(tx, updated, actor)
            tx.insert_idempotency(
                actor_id,
                ENDPOINT_SUBMIT,
                key,
                fingerprint,
                200,
                view,
                now,
            )
            return view

    def _require_decision_permission(
        self,
        actor: dict,
        *,
        policy: str,
        next_level: int,
    ) -> None:
        permissions = set(actor.get("permissions") or ())
        if policy == POLICY_SOLE_OWNER_2STEP:
            if next_level == 1:
                if (
                    PERMISSION_PROPOSAL_APPROVE_L1 not in permissions
                    and PERMISSION_PROPOSAL_APPROVE_L2 not in permissions
                ):
                    self.require_permission(
                        actor, PERMISSION_PROPOSAL_APPROVE_L1
                    )
            else:
                self.require_permission(actor, PERMISSION_PROPOSAL_APPROVE_L2)
            return
        required = (
            PERMISSION_PROPOSAL_APPROVE_L1
            if next_level == 1
            else PERMISSION_PROPOSAL_APPROVE_L2
        )
        self.require_permission(actor, required)

    def approve(
        self,
        action_id: str,
        actor_id: str,
        role: str,
        idempotency_key: str,
        expected_version: int,
        note: str | None = None,
    ) -> dict:
        key = self._require_idempotency_key(idempotency_key)
        fingerprint = request_fingerprint(
            "POST",
            f"/api/proposals/{action_id}/approve",
            {"expected_version": expected_version, "note": note},
        )
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            replayed = self._replay(
                tx, actor_id, ENDPOINT_APPROVE, key, fingerprint
            )
            if replayed is not None:
                return replayed

            proposal = tx.get_proposal(action_id)
            if proposal is None or proposal["merchant_id"] != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy đề xuất.")
            policy = self._policy(tx, proposal["merchant_id"])
            is_sole = policy == POLICY_SOLE_OWNER_2STEP
            submitted_by = proposal.get("submitted_by_actor_id")
            if not is_sole and submitted_by is not None and submitted_by == actor_id:
                raise WriteError(
                    "SELF_APPROVAL_FORBIDDEN",
                    403,
                    "Người nộp không được tự duyệt đề xuất.",
                )
            self.require_any_permission(
                actor,
                (
                    PERMISSION_PROPOSAL_APPROVE_L1,
                    PERMISSION_PROPOSAL_APPROVE_L2,
                ),
            )
            if proposal["status"] != "PENDING_APPROVAL":
                raise WriteError(
                    "STATE_CONFLICT",
                    409,
                    "Chỉ đề xuất đang chờ duyệt mới được duyệt.",
                )
            current_version = int(proposal["version"])
            if bool(proposal["stale"]):
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    "Đề xuất đã hết hiệu lực. Vui lòng tải lại.",
                )
            if expected_version != current_version:
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    f"Đề xuất đã đổi phiên bản "
                    f"(expected {expected_version}, current {current_version}). "
                    "Vui lòng tải lại.",
                )

            decisions = tx.list_decisions(action_id)
            next_level = 1 if not decisions else 2
            self._require_decision_permission(
                actor, policy=policy, next_level=next_level
            )
            if (
                not is_sole
                and next_level == 2
                and any(
                    decision["actor_id"] == actor_id
                    for decision in decisions
                )
            ):
                raise WriteError(
                    "DUPLICATE_APPROVER",
                    403,
                    "Cấp 2 cần người duyệt khác người đã duyệt cấp 1.",
                )
            if is_sole and next_level == 2 and (
                not isinstance(note, str) or not note.strip()
            ):
                raise WriteError(
                    "VALIDATION_ERROR",
                    422,
                    "Bước 2 cần lý do xác nhận không rỗng.",
                )

            now = self._clock()
            masked_note = self._mask(note)
            tx.insert_decision(
                action_id, next_level, actor_id, "APPROVED", masked_note, now
            )
            approval_level = int(proposal["approval_level"])
            if is_sole:
                final = next_level >= 2
            else:
                final = approval_level <= next_level
            new_status = "APPROVED" if final else "PENDING_APPROVAL"
            fields = {
                "status": new_status,
                "version": current_version + 1,
            }
            if final:
                fields["decided_at"] = now
            if not tx.update_proposal(action_id, current_version, fields):
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    "Đề xuất đã đổi phiên bản. Vui lòng tải lại.",
                )

            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="PROPOSAL_APPROVAL_RECORDED",
                    merchant_id=proposal["merchant_id"],
                    order_id=proposal["order_id"],
                    action_id=action_id,
                    before_status="PENDING_APPROVAL",
                    after_status=new_status,
                    reason=masked_note,
                    idempotency_key=key,
                    now=now,
                )
            )
            if final:
                tx.insert_audit(
                    self._audit_entry(
                        actor_id=actor_id,
                        role=role,
                        action="PROPOSAL_APPROVED",
                        merchant_id=proposal["merchant_id"],
                        order_id=proposal["order_id"],
                        action_id=action_id,
                        before_status="PENDING_APPROVAL",
                        after_status="APPROVED",
                        reason=masked_note,
                        idempotency_key=key,
                        now=now,
                    )
                )
            tx.sync_result_status(
                proposal["order_id"],
                proposal["as_of_date"],
                proposal["rule_version"],
                new_status,
            )
            updated = tx.get_proposal(action_id)
            view = self.proposal_view(tx, updated, actor)
            tx.insert_idempotency(
                actor_id,
                ENDPOINT_APPROVE,
                key,
                fingerprint,
                200,
                view,
                now,
            )
            return view

    def reject(
        self,
        action_id: str,
        actor_id: str,
        role: str,
        idempotency_key: str,
        expected_version: int,
        reason: str,
    ) -> dict:
        key = self._require_idempotency_key(idempotency_key)
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            if not isinstance(reason, str) or not reason.strip():
                raise WriteError(
                    "VALIDATION_ERROR",
                    422,
                    "Lý do từ chối là bắt buộc.",
                )
            fingerprint = request_fingerprint(
                "POST",
                f"/api/proposals/{action_id}/reject",
                {"expected_version": expected_version, "reason": reason},
            )
            replayed = self._replay(
                tx, actor_id, ENDPOINT_REJECT, key, fingerprint
            )
            if replayed is not None:
                return replayed

            proposal = tx.get_proposal(action_id)
            if proposal is None or proposal["merchant_id"] != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy đề xuất.")
            policy = self._policy(tx, proposal["merchant_id"])
            is_sole = policy == POLICY_SOLE_OWNER_2STEP
            submitted_by = proposal.get("submitted_by_actor_id")
            if not is_sole and submitted_by is not None and submitted_by == actor_id:
                raise WriteError(
                    "SELF_APPROVAL_FORBIDDEN",
                    403,
                    "Người nộp không được tự từ chối đề xuất.",
                )
            self.require_any_permission(
                actor,
                (
                    PERMISSION_PROPOSAL_APPROVE_L1,
                    PERMISSION_PROPOSAL_APPROVE_L2,
                ),
            )
            if proposal["status"] != "PENDING_APPROVAL":
                raise WriteError(
                    "STATE_CONFLICT",
                    409,
                    "Chỉ đề xuất đang chờ duyệt mới được từ chối.",
                )
            current_version = int(proposal["version"])
            if bool(proposal["stale"]):
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    "Đề xuất đã hết hiệu lực. Vui lòng tải lại.",
                )
            if expected_version != current_version:
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    f"Đề xuất đã đổi phiên bản "
                    f"(expected {expected_version}, current {current_version}). "
                    "Vui lòng tải lại.",
                )

            decisions = tx.list_decisions(action_id)
            next_level = 1 if not decisions else 2
            if is_sole:
                self.require_any_permission(
                    actor,
                    (
                        PERMISSION_PROPOSAL_APPROVE_L1,
                        PERMISSION_PROPOSAL_APPROVE_L2,
                    ),
                )
            else:
                self._require_decision_permission(
                    actor, policy=policy, next_level=next_level
                )
            if (
                not is_sole
                and next_level == 2
                and any(
                    decision["actor_id"] == actor_id
                    for decision in decisions
                )
            ):
                raise WriteError(
                    "DUPLICATE_APPROVER",
                    403,
                    "Cấp 2 cần người duyệt khác người đã duyệt cấp 1.",
                )
            now = self._clock()
            masked_reason = self._mask(reason)
            tx.insert_decision(
                action_id,
                next_level,
                actor_id,
                "REJECTED",
                masked_reason,
                now,
            )
            fields = {
                "status": "REJECTED",
                "version": current_version + 1,
                "rejection_reason": masked_reason,
                "decided_at": now,
            }
            if not tx.update_proposal(action_id, current_version, fields):
                raise WriteError(
                    "PROPOSAL_STALE",
                    409,
                    "Đề xuất đã đổi phiên bản. Vui lòng tải lại.",
                )
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="PROPOSAL_REJECTED",
                    merchant_id=proposal["merchant_id"],
                    order_id=proposal["order_id"],
                    action_id=action_id,
                    before_status="PENDING_APPROVAL",
                    after_status="REJECTED",
                    reason=masked_reason,
                    idempotency_key=key,
                    now=now,
                )
            )
            tx.sync_result_status(
                proposal["order_id"],
                proposal["as_of_date"],
                proposal["rule_version"],
                "REJECTED",
            )
            updated = tx.get_proposal(action_id)
            view = self.proposal_view(tx, updated, actor)
            tx.insert_idempotency(
                actor_id,
                ENDPOINT_REJECT,
                key,
                fingerprint,
                200,
                view,
                now,
            )
            return view

    def wait_confirmation(
        self,
        order_id: str,
        actor_id: str,
        role: str,
        idempotency_key: str,
        note: str | None = None,
    ) -> dict:
        key = self._require_idempotency_key(idempotency_key)
        fingerprint = request_fingerprint(
            "POST",
            f"/api/orders/{order_id}/wait-confirmations",
            {"note": note},
        )
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            self.require_permission(actor, PERMISSION_RECONCILIATION_VIEW)
            replayed = self._replay(
                tx, actor_id, ENDPOINT_WAIT, key, fingerprint
            )
            if replayed is not None:
                return replayed

            order = tx.get_order(order_id)
            if order is None or order["merchant_id"] != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy đơn hàng.")
            if order["root_cause_code"] != "IN_TRANSIT":
                raise WriteError(
                    "STATE_CONFLICT",
                    409,
                    "Chỉ đơn IN_TRANSIT mới ghi nhận chờ xác nhận.",
                )

            now = self._clock()
            masked_note = self._mask(note)
            tx.insert_wait(
                order_id,
                actor["merchant_id"],
                actor_id,
                masked_note,
                now,
            )
            status = order.get("approval_status")
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="WAIT_CONFIRMATION_RECORDED",
                    merchant_id=actor["merchant_id"],
                    order_id=order_id,
                    action_id=None,
                    before_status=status,
                    after_status=status,
                    reason=masked_note,
                    idempotency_key=key,
                    now=now,
                )
            )
            response = {
                "order_id": order_id,
                "note": masked_note,
                "recorded_by": {
                    "actor_id": actor_id,
                    "display_name": actor["display_name"],
                },
                "recorded_at": now,
            }
            tx.insert_idempotency(
                actor_id,
                ENDPOINT_WAIT,
                key,
                fingerprint,
                200,
                response,
                now,
            )
            return response

    def get_consent(
        self, merchant_id: str, actor_id: str, role: str
    ) -> dict:
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            if merchant_id != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
            consent = tx.get_consent(merchant_id)
            if consent is None:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
            return consent

    def update_consent(
        self,
        merchant_id: str,
        actor_id: str,
        role: str,
        vpbank_sharing: bool | None = None,
        ai_explanation: bool | None = None,
    ) -> dict:
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            self.require_permission(actor, PERMISSION_CONSENT_MANAGE)
            if merchant_id != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
            if vpbank_sharing is None and ai_explanation is None:
                raise WriteError(
                    "VALIDATION_ERROR",
                    422,
                    "Cần ít nhất một trường consent để cập nhật.",
                )
            if vpbank_sharing is not None and not isinstance(
                vpbank_sharing, bool
            ):
                raise WriteError(
                    "VALIDATION_ERROR",
                    422,
                    "vpbank_sharing phải là boolean.",
                )
            if ai_explanation is not None and not isinstance(
                ai_explanation, bool
            ):
                raise WriteError(
                    "VALIDATION_ERROR",
                    422,
                    "ai_explanation phải là boolean.",
                )
            current = tx.get_consent(merchant_id)
            if current is None:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")

            now = self._clock()
            provided = {
                "vpbank_sharing": vpbank_sharing,
                "ai_explanation": ai_explanation,
            }
            for purpose in CONSENT_PURPOSES:
                value = provided[purpose]
                if value is None:
                    continue
                old_value = bool(current[purpose])
                if old_value == value:
                    continue
                tx.upsert_consent(
                    merchant_id, purpose, value, actor_id, now
                )
                event = "CONSENT_GRANTED" if value else "CONSENT_REVOKED"
                tx.insert_audit(
                    self._audit_entry(
                        actor_id=actor_id,
                        role=role,
                        action=event,
                        merchant_id=merchant_id,
                        order_id=None,
                        action_id=None,
                        before_status="true" if old_value else "false",
                        after_status="true" if value else "false",
                        reason=purpose,
                        idempotency_key=None,
                        now=now,
                    )
                )
            updated = tx.get_consent(merchant_id)
            if updated is None:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
            return updated

    @staticmethod
    def _normalize_role_name(name: object) -> str:
        if not isinstance(name, str) or not name.strip():
            raise WriteError(
                "VALIDATION_ERROR",
                422,
                "Tên vai trò không được để trống.",
            )
        return name.strip()

    @staticmethod
    def _normalize_permissions(permissions: object) -> list[str]:
        if not isinstance(permissions, list):
            raise WriteError(
                "VALIDATION_ERROR",
                422,
                "Danh sách quyền không hợp lệ.",
            )
        normalized: list[str] = []
        for code in permissions:
            if not is_valid_permission(code):
                raise WriteError(
                    "VALIDATION_ERROR",
                    422,
                    "Mã quyền không hợp lệ.",
                )
            if code not in normalized:
                normalized.append(code)
        return normalized

    @staticmethod
    def _role_view(role: dict, actor_count: int) -> dict:
        return {
            "role_id": role["role_id"],
            "name": role["name"],
            "is_template": bool(role["is_template"]),
            "permissions": list(role.get("permissions") or []),
            "actor_count": int(actor_count),
        }

    def list_roles_config(
        self, merchant_id: str, actor_id: str, role: str
    ) -> dict:
        with self._repository.transaction() as tx:
            self._authorize_merchant_actor(
                tx, actor_id, role, merchant_id
            )
            roles = tx.list_roles(merchant_id)
            return {
                "permissions": [
                    {"code": code, "label": label}
                    for code, label in PERMISSION_LABELS
                ],
                "roles": roles,
                "policy": self._policy(tx, merchant_id),
            }

    def create_role(
        self,
        merchant_id: str,
        actor_id: str,
        role: str,
        name: object,
        permissions: object,
    ) -> dict:
        with self._repository.transaction() as tx:
            self._authorize_merchant_actor(
                tx,
                actor_id,
                role,
                merchant_id,
                PERMISSION_ROLES_CONFIGURE,
            )
            clean_name = self._mask_text(
                self._normalize_role_name(name)
            )
            clean_permissions = self._normalize_permissions(permissions)
            if tx.get_role_by_name(merchant_id, clean_name) is not None:
                raise WriteError(
                    "ROLE_NAME_CONFLICT",
                    409,
                    "Tên vai trò đã tồn tại trong cửa hàng.",
                )
            prefix = merchant_id.lower().replace("-", "")
            role_id = f"{prefix}_role_{uuid.uuid4().hex[:8]}"
            tx.insert_role(
                merchant_id, role_id, clean_name, False, clean_permissions
            )
            now = self._clock()
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="ROLE_CREATED",
                    merchant_id=merchant_id,
                    order_id=None,
                    action_id=role_id,
                    before_status=None,
                    after_status=None,
                    reason=clean_name,
                    idempotency_key=None,
                    now=now,
                )
            )
            created = tx.get_role(role_id)
            return self._role_view(created or {}, 0)

    def update_role(
        self,
        merchant_id: str,
        role_id: str,
        actor_id: str,
        role: str,
        name: object,
        permissions: object,
    ) -> dict:
        with self._repository.transaction() as tx:
            actor = self._authorize_merchant_actor(
                tx,
                actor_id,
                role,
                merchant_id,
                PERMISSION_ROLES_CONFIGURE,
            )
            existing = tx.get_role(role_id)
            if existing is None or existing["merchant_id"] != merchant_id:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy vai trò.")
            clean_name = self._mask_text(
                self._normalize_role_name(name)
            )
            clean_permissions = self._normalize_permissions(permissions)
            duplicate = tx.get_role_by_name(
                merchant_id, clean_name, exclude_role_id=role_id
            )
            if duplicate is not None:
                raise WriteError(
                    "ROLE_NAME_CONFLICT",
                    409,
                    "Tên vai trò đã tồn tại trong cửa hàng.",
                )
            if (
                actor.get("role_id") == role_id
                and PERMISSION_ROLES_CONFIGURE not in clean_permissions
            ):
                raise WriteError(
                    "ROLE_FORBIDDEN",
                    403,
                    "Không thể tự bỏ quyền cấu hình vai trò của chính mình.",
                )
            if not tx.update_role(
                role_id, merchant_id, clean_name, clean_permissions
            ):
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy vai trò.")
            now = self._clock()
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="ROLE_UPDATED",
                    merchant_id=merchant_id,
                    order_id=None,
                    action_id=role_id,
                    before_status=self._mask_text(existing["name"]),
                    after_status=clean_name,
                    reason=clean_name,
                    idempotency_key=None,
                    now=now,
                )
            )
            updated = tx.get_role(role_id)
            return self._role_view(
                updated or {}, tx.count_role_actors(role_id)
            )

    def delete_role(
        self,
        merchant_id: str,
        role_id: str,
        actor_id: str,
        role: str,
    ) -> dict:
        with self._repository.transaction() as tx:
            self._authorize_merchant_actor(
                tx,
                actor_id,
                role,
                merchant_id,
                PERMISSION_ROLES_CONFIGURE,
            )
            existing = tx.get_role(role_id)
            if existing is None or existing["merchant_id"] != merchant_id:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy vai trò.")
            if tx.count_role_actors(role_id) > 0:
                raise WriteError(
                    "ROLE_IN_USE",
                    409,
                    "Vai trò đang được gán cho actor, không thể xóa.",
                )
            tx.delete_role(role_id, merchant_id)
            now = self._clock()
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="ROLE_DELETED",
                    merchant_id=merchant_id,
                    order_id=None,
                    action_id=role_id,
                    before_status=self._mask_text(existing["name"]),
                    after_status=None,
                    reason=self._mask_text(existing["name"]),
                    idempotency_key=None,
                    now=now,
                )
            )
            return {"deleted": True, "role_id": role_id}

    def assign_actor_role(
        self,
        merchant_id: str,
        target_actor_id: str,
        role_id: object,
        actor_id: str,
        role: str,
    ) -> dict:
        with self._repository.transaction() as tx:
            self._authorize_merchant_actor(
                tx,
                actor_id,
                role,
                merchant_id,
                PERMISSION_ROLES_CONFIGURE,
            )
            if not isinstance(role_id, str) or not role_id:
                raise WriteError(
                    "VALIDATION_ERROR", 422, "Cần role_id hợp lệ."
                )
            target_role = tx.get_role(role_id)
            if target_role is None or target_role["merchant_id"] != merchant_id:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy vai trò.")
            if (
                target_actor_id == actor_id
                and PERMISSION_ROLES_CONFIGURE
                not in (target_role.get("permissions") or ())
            ):
                raise WriteError(
                    "ROLE_FORBIDDEN",
                    403,
                    "Không thể tự bỏ quyền cấu hình vai trò của chính mình.",
                )
            target_actor = tx.get_actor(target_actor_id)
            if (
                target_actor is None
                or target_actor["merchant_id"] != merchant_id
            ):
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy actor.")
            if not tx.assign_actor_role(target_actor_id, merchant_id, role_id):
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy actor.")
            now = self._clock()
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="ACTOR_ROLE_ASSIGNED",
                    merchant_id=merchant_id,
                    order_id=None,
                    action_id=target_actor_id,
                    before_status=target_actor.get("role_id"),
                    after_status=role_id,
                    reason=self._mask_text(target_role["name"]),
                    idempotency_key=None,
                    now=now,
                )
            )
            return {
                "actor_id": target_actor_id,
                "role_id": role_id,
                "role_name": target_role["name"],
            }

    def get_policy(
        self, merchant_id: str, actor_id: str, role: str
    ) -> dict:
        with self._repository.transaction() as tx:
            self._authorize_merchant_actor(
                tx, actor_id, role, merchant_id
            )
            return {
                "merchant_id": merchant_id,
                "policy": self._policy(tx, merchant_id),
            }

    def update_policy(
        self,
        merchant_id: str,
        policy: object,
        actor_id: str,
        role: str,
    ) -> dict:
        with self._repository.transaction() as tx:
            self._authorize_merchant_actor(
                tx,
                actor_id,
                role,
                merchant_id,
                PERMISSION_ROLES_CONFIGURE,
            )
            if not is_valid_policy(policy):
                raise WriteError(
                    "VALIDATION_ERROR",
                    422,
                    "Chính sách phê duyệt không hợp lệ.",
                )
            before = self._policy(tx, merchant_id)
            tx.set_approval_policy(merchant_id, policy)
            now = self._clock()
            tx.insert_audit(
                self._audit_entry(
                    actor_id=actor_id,
                    role=role,
                    action="APPROVAL_POLICY_CHANGED",
                    merchant_id=merchant_id,
                    order_id=None,
                    action_id=None,
                    before_status=before,
                    after_status=policy,
                    reason=policy,
                    idempotency_key=None,
                    now=now,
                )
            )
            return {"merchant_id": merchant_id, "policy": policy}
