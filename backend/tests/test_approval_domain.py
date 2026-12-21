from __future__ import annotations

import unittest

from app.domain.approval import approval_level_for, next_actions
from app.domain.permissions import (
    PERMISSION_CODES,
    PERMISSION_PROPOSAL_APPROVE_L1,
    PERMISSION_PROPOSAL_APPROVE_L2,
    PERMISSION_PROPOSAL_SUBMIT,
    PERMISSION_RECONCILIATION_VIEW,
)

SUBMITTER_PERMS = (
    PERMISSION_RECONCILIATION_VIEW,
    PERMISSION_PROPOSAL_SUBMIT,
)
APPROVER_L1_PERMS = (
    PERMISSION_RECONCILIATION_VIEW,
    PERMISSION_PROPOSAL_APPROVE_L1,
)
APPROVER_L2_ONLY_PERMS = (
    PERMISSION_RECONCILIATION_VIEW,
    PERMISSION_PROPOSAL_APPROVE_L2,
)
OWNER_PERMS = PERMISSION_CODES


class NextActionsTests(unittest.TestCase):
    def test_in_transit_only_allows_wait_confirmation_and_explain(self) -> None:
        for status in ("NONE", "PROPOSED", "PENDING_APPROVAL", "APPROVED"):
            for perms in (
                SUBMITTER_PERMS,
                APPROVER_L1_PERMS,
                APPROVER_L2_ONLY_PERMS,
                OWNER_PERMS,
            ):
                self.assertEqual(
                    next_actions(
                        status=status,
                        approval_level=2,
                        root_cause_code="IN_TRANSIT",
                        permissions=perms,
                        actor_id="actor_1",
                        submitted_by_actor_id="actor_1",
                        approvals_count=0,
                    ),
                    ["wait_confirmation", "explain"],
                )

    def test_proposed_submitter_submits_explains_and_drafts(self) -> None:
        self.assertEqual(
            next_actions(
                status="PROPOSED",
                approval_level=1,
                root_cause_code="DUPLICATE_CAPTURE",
                permissions=SUBMITTER_PERMS,
                actor_id="acc_staff_01",
                submitted_by_actor_id=None,
                approvals_count=0,
            ),
            ["submit", "explain", "draft"],
        )

    def test_proposed_non_submitter_only_explains_and_drafts(self) -> None:
        for perms in (APPROVER_L1_PERMS, APPROVER_L2_ONLY_PERMS):
            self.assertEqual(
                next_actions(
                    "PROPOSED", 1, "DUPLICATE_CAPTURE", perms,
                    "acc_lead_01", None, 0,
                ),
                ["explain", "draft"],
            )

    def test_pending_level1_approver_l1_can_decide(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 1, "COD_NOT_REMITTED", APPROVER_L1_PERMS,
                "acc_lead_01", "acc_staff_01", 0,
            ),
            ["approve", "reject", "explain", "draft"],
        )

    def test_pending_level1_other_roles_cannot_decide(self) -> None:
        for perms in (SUBMITTER_PERMS, APPROVER_L2_ONLY_PERMS):
            self.assertEqual(
                next_actions(
                    "PENDING_APPROVAL", 1, "COD_NOT_REMITTED", perms,
                    "other_actor", "acc_staff_01", 0,
                ),
                ["explain", "draft"],
            )

    def test_pending_level2_without_decisions_approver_l1_can_decide(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", APPROVER_L1_PERMS,
                "acc_lead_01", "acc_staff_01", 0,
            ),
            ["approve", "reject", "explain", "draft"],
        )

    def test_pending_level2_without_decisions_l2_only_cannot_decide_yet(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", APPROVER_L2_ONLY_PERMS,
                "owner_01", "acc_staff_01", 0,
            ),
            ["explain", "draft"],
        )

    def test_pending_level2_with_one_decision_approver_l2_can_decide(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", APPROVER_L2_ONLY_PERMS,
                "owner_01", "acc_staff_01", 1,
            ),
            ["approve", "reject", "explain", "draft"],
        )

    def test_pending_level2_with_one_decision_approver_l1_cannot_decide_again(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", APPROVER_L1_PERMS,
                "acc_lead_01", "acc_staff_01", 1,
            ),
            ["explain", "draft"],
        )

    def test_submitter_never_approves_or_rejects(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 1, "COD_NOT_REMITTED", APPROVER_L1_PERMS,
                "acc_staff_01", "acc_staff_01", 0,
            ),
            ["explain", "draft"],
        )
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", APPROVER_L2_ONLY_PERMS,
                "acc_staff_01", "acc_staff_01", 1,
            ),
            ["explain", "draft"],
        )

    def test_approved_and_rejected_only_explain_and_draft(self) -> None:
        for status in ("APPROVED", "REJECTED"):
            for perms in (
                SUBMITTER_PERMS,
                APPROVER_L1_PERMS,
                APPROVER_L2_ONLY_PERMS,
            ):
                self.assertEqual(
                    next_actions(
                        status, 2, "DUPLICATE_CAPTURE", perms,
                        "actor_1", "actor_2", 2,
                    ),
                    ["explain", "draft"],
                )


class ApprovalLevelTests(unittest.TestCase):
    def test_threshold_and_sign_rules(self) -> None:
        self.assertEqual(approval_level_for(0, False), 0)
        self.assertEqual(approval_level_for(1, False), 1)
        self.assertEqual(approval_level_for(1_000_000, False), 1)
        self.assertEqual(approval_level_for(1_000_001, False), 2)
        self.assertEqual(approval_level_for(-1_000_000, False), 1)
        self.assertEqual(approval_level_for(-1_000_001, False), 2)

    def test_changes_books_always_requires_level_two(self) -> None:
        self.assertEqual(approval_level_for(0, True), 2)
        self.assertEqual(approval_level_for(500, True), 2)
        self.assertEqual(approval_level_for(-500, True), 2)


if __name__ == "__main__":
    unittest.main()
