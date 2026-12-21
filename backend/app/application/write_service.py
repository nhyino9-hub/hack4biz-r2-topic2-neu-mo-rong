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

SUBMITTER = "SUBMITTER"
APPROVER_L1 = "APPROVER_L1"
APPROVER_L2 = "APPROVER_L2"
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
        if not isinstance(role, str) or actor["role"] != role:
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
        return actor

    def authenticate(
        self,
        actor_id: str,
        role: str,
        allowed_roles: tuple[str, ...] | None = None,
    ) -> dict:
        with self._repository.transaction() as tx:
            return self._authenticate(tx, actor_id, role, allowed_roles)

    def list_demo_actors(self, merchant_id: str | None = None) -> list[dict]:
        with self._repository.transaction() as tx:
            return tx.list_actors(merchant_id)

    def reset_demo(
        self, actor_id: str, role: str, demo_mode: bool
    ) -> dict:
        if not demo_mode:
            raise WriteError("NOT_FOUND", 404, "Demo mode đang tắt.")
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role, ALL_ROLES)
            tx.clear_proposal_decisions()
            tx.reset_action_proposals()
            tx.clear_idempotency_keys()
            tx.clear_wait_confirmations()
            tx.reset_merchant_consents()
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
            actor_role=actor["role"],
            actor_id=actor["actor_id"],
            submitted_by_actor_id=submitted_by_id,
            approvals_count=len(approvals),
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
            actor = self._authenticate(tx, actor_id, role, ALL_ROLES)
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
                    actor_role=actor["role"],
                    actor_id=actor["actor_id"],
                    submitted_by_actor_id=None,
                    approvals_count=0,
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
            actor = self._authenticate(tx, actor_id, role, (SUBMITTER,))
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
            actor = self._authenticate(tx, actor_id, role, APPROVER_ROLES)
            replayed = self._replay(
                tx, actor_id, ENDPOINT_APPROVE, key, fingerprint
            )
            if replayed is not None:
                return replayed

            proposal = tx.get_proposal(action_id)
            if proposal is None or proposal["merchant_id"] != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy đề xuất.")
            submitted_by = proposal.get("submitted_by_actor_id")
            if submitted_by is not None and submitted_by == actor_id:
                raise WriteError(
                    "SELF_APPROVAL_FORBIDDEN",
                    403,
                    "Người nộp không được tự duyệt đề xuất.",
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
            expected_role = APPROVER_L1 if next_level == 1 else APPROVER_L2
            if role != expected_role:
                raise WriteError(
                    "ROLE_FORBIDDEN",
                    403,
                    "Vai trò không đúng cấp duyệt kế tiếp.",
                )
            if next_level == 2 and any(
                decision["actor_id"] == actor_id for decision in decisions
            ):
                raise WriteError(
                    "DUPLICATE_APPROVER",
                    403,
                    "Cấp 2 cần người duyệt khác người đã duyệt cấp 1.",
                )

            now = self._clock()
            masked_note = self._mask(note)
            tx.insert_decision(
                action_id, next_level, actor_id, "APPROVED", masked_note, now
            )
            approval_level = int(proposal["approval_level"])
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
            actor = self._authenticate(tx, actor_id, role, APPROVER_ROLES)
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
            submitted_by = proposal.get("submitted_by_actor_id")
            if submitted_by is not None and submitted_by == actor_id:
                raise WriteError(
                    "SELF_APPROVAL_FORBIDDEN",
                    403,
                    "Người nộp không được tự từ chối đề xuất.",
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
            if next_level == 2 and any(
                decision["actor_id"] == actor_id for decision in decisions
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
            actor = self._authenticate(tx, actor_id, role, ALL_ROLES)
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
            actor = self._authenticate(tx, actor_id, role, ALL_ROLES)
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
            actor = self._authenticate(tx, actor_id, role, (APPROVER_L2,))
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
