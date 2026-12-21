from __future__ import annotations

PERMISSION_RECONCILIATION_VIEW = "reconciliation.view"
PERMISSION_PROPOSAL_SUBMIT = "proposal.submit"
PERMISSION_PROPOSAL_APPROVE_L1 = "proposal.approve_l1"
PERMISSION_PROPOSAL_APPROVE_L2 = "proposal.approve_l2"
PERMISSION_CONSENT_MANAGE = "consent.manage"
PERMISSION_ROLES_CONFIGURE = "roles.configure"
PERMISSION_VPBANK_SUMMARY_VIEW = "vpbank_summary.view"

PERMISSION_LABELS: tuple[tuple[str, str], ...] = (
    (PERMISSION_RECONCILIATION_VIEW, "Xem đối soát và chi tiết đơn"),
    (PERMISSION_PROPOSAL_SUBMIT, "Gửi đề xuất xử lý"),
    (PERMISSION_PROPOSAL_APPROVE_L1, "Duyệt đề xuất cấp 1"),
    (PERMISSION_PROPOSAL_APPROVE_L2, "Duyệt đề xuất cấp 2"),
    (PERMISSION_CONSENT_MANAGE, "Quản lý đồng ý chia sẻ và AI"),
    (PERMISSION_ROLES_CONFIGURE, "Cấu hình vai trò và chính sách duyệt"),
    (PERMISSION_VPBANK_SUMMARY_VIEW, "Xem tóm tắt VPBank"),
)
PERMISSION_CODES: tuple[str, ...] = tuple(code for code, _ in PERMISSION_LABELS)
PERMISSION_LABEL_BY_CODE: dict[str, str] = dict(PERMISSION_LABELS)

POLICY_DUAL_CONTROL = "DUAL_CONTROL"
POLICY_SOLE_OWNER_2STEP = "SOLE_OWNER_2STEP"
APPROVAL_POLICIES: tuple[str, ...] = (
    POLICY_DUAL_CONTROL,
    POLICY_SOLE_OWNER_2STEP,
)
DEFAULT_APPROVAL_POLICY = POLICY_DUAL_CONTROL

LEGACY_ROLE_ALIASES: tuple[str, ...] = (
    "SUBMITTER",
    "APPROVER_L1",
    "APPROVER_L2",
    "RM_VPBANK",
)

LEGACY_ROLE_PERMISSIONS: dict[str, tuple[str, ...]] = {
    "SUBMITTER": (
        PERMISSION_RECONCILIATION_VIEW,
        PERMISSION_PROPOSAL_SUBMIT,
    ),
    "APPROVER_L1": (
        PERMISSION_RECONCILIATION_VIEW,
        PERMISSION_PROPOSAL_APPROVE_L1,
    ),
    "APPROVER_L2": PERMISSION_CODES,
    "RM_VPBANK": (PERMISSION_VPBANK_SUMMARY_VIEW,),
}


def is_valid_permission(code: object) -> bool:
    return isinstance(code, str) and code in PERMISSION_LABEL_BY_CODE


def is_valid_policy(policy: object) -> bool:
    return isinstance(policy, str) and policy in APPROVAL_POLICIES
