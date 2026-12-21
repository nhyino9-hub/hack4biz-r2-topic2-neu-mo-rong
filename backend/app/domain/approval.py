from __future__ import annotations

APPROVAL_THRESHOLD_VND = 1_000_000


def next_actions(
    status: str,
    approval_level: int,
    root_cause_code: str,
    actor_role: str,
    actor_id: str,
    submitted_by_actor_id: str | None,
    approvals_count: int,
) -> list[str]:
    if root_cause_code == "IN_TRANSIT":
        return ["wait_confirmation", "explain"]

    is_submitter = (
        submitted_by_actor_id is not None and actor_id == submitted_by_actor_id
    )

    if status == "PROPOSED":
        if actor_role == "SUBMITTER":
            return ["submit", "explain", "draft"]
        return ["explain", "draft"]

    if status == "PENDING_APPROVAL":
        can_decide = False
        if approval_level == 1:
            can_decide = actor_role == "APPROVER_L1"
        elif approval_level == 2:
            if approvals_count <= 0:
                can_decide = actor_role == "APPROVER_L1"
            elif approvals_count == 1:
                can_decide = actor_role == "APPROVER_L2"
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
