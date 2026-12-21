from __future__ import annotations

from collections.abc import Iterable

from app.domain.permissions import (
    DEFAULT_APPROVAL_POLICY,
    PERMISSION_PROPOSAL_APPROVE_L1,
    PERMISSION_PROPOSAL_APPROVE_L2,
    PERMISSION_PROPOSAL_SUBMIT,
    POLICY_SOLE_OWNER_2STEP,
)

APPROVAL_THRESHOLD_VND = 1_000_000


def next_actions(
    status: str,
    approval_level: int,
    root_cause_code: str,
    permissions: Iterable[str],
    actor_id: str,
    submitted_by_actor_id: str | None,
    approvals_count: int,
    policy: str = DEFAULT_APPROVAL_POLICY,
) -> list[str]:
    if root_cause_code == "IN_TRANSIT":
        return ["wait_confirmation", "explain"]

    permission_set = set(permissions)
    is_submitter = (
        submitted_by_actor_id is not None and actor_id == submitted_by_actor_id
    )

    if status == "PROPOSED":
        if PERMISSION_PROPOSAL_SUBMIT in permission_set:
            return ["submit", "explain", "draft"]
        return ["explain", "draft"]

    if status == "PENDING_APPROVAL":
        can_decide = False
        if policy == POLICY_SOLE_OWNER_2STEP:
            if approvals_count <= 0:
                can_decide = (
                    PERMISSION_PROPOSAL_APPROVE_L1 in permission_set
                    or PERMISSION_PROPOSAL_APPROVE_L2 in permission_set
                )
            else:
                can_decide = PERMISSION_PROPOSAL_APPROVE_L2 in permission_set
            if can_decide:
                return ["approve", "reject", "explain", "draft"]
            return ["explain", "draft"]

        if approval_level == 1:
            can_decide = PERMISSION_PROPOSAL_APPROVE_L1 in permission_set
        elif approval_level == 2:
            if approvals_count <= 0:
                can_decide = PERMISSION_PROPOSAL_APPROVE_L1 in permission_set
            elif approvals_count == 1:
                can_decide = PERMISSION_PROPOSAL_APPROVE_L2 in permission_set
        if can_decide and not is_submitter:
            return ["approve", "reject", "explain", "draft"]
        return ["explain", "draft"]

    return ["explain", "draft"]


def approval_level_for(amount_vnd: int, changes_books: bool) -> int:
    if abs(amount_vnd) > APPROVAL_THRESHOLD_VND or changes_books:
        return 2
    if amount_vnd != 0:
        return 1
    return 0
