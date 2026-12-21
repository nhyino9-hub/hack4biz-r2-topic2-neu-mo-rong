from __future__ import annotations

import unittest

from app.domain.approval import approval_level_for, next_actions


class NextActionsTests(unittest.TestCase):
    def test_in_transit_only_allows_wait_confirmation_and_explain(self) -> None:
        for status in ("NONE", "PROPOSED", "PENDING_APPROVAL", "APPROVED"):
            for role in ("SUBMITTER", "APPROVER_L1", "APPROVER_L2"):
                self.assertEqual(
                    next_actions(
                        status=status,
                        approval_level=2,
                        root_cause_code="IN_TRANSIT",
                        actor_role=role,
                        actor_id="actor_1",
                        submitted_by_actor_id="actor_1",
                        approvals_count=0,
                    ),
                    ["wait_confirmation", "explain"],
                )

    def test_proposed_submitter_submits_explains_and_drafts(self) -> None:
        self.assertEqual(
            next_actions(
                "PROPOSED", 1, "DUPLICATE_CAPTURE", "SUBMITTER",
                "acc_staff_01", None, 0,
            ),
            ["submit", "explain", "draft"],
        )

    def test_proposed_non_submitter_only_explains_and_drafts(self) -> None:
        for role in ("APPROVER_L1", "APPROVER_L2"):
            self.assertEqual(
                next_actions(
                    "PROPOSED", 1, "DUPLICATE_CAPTURE", role,
                    "acc_lead_01", None, 0,
                ),
                ["explain", "draft"],
            )

    def test_pending_level1_approver_l1_can_decide(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 1, "COD_NOT_REMITTED", "APPROVER_L1",
                "acc_lead_01", "acc_staff_01", 0,
            ),
            ["approve", "reject", "explain", "draft"],
        )

    def test_pending_level1_other_roles_cannot_decide(self) -> None:
        for role in ("SUBMITTER", "APPROVER_L2"):
            self.assertEqual(
                next_actions(
                    "PENDING_APPROVAL", 1, "COD_NOT_REMITTED", role,
                    "other_actor", "acc_staff_01", 0,
                ),
                ["explain", "draft"],
            )

    def test_pending_level2_without_decisions_approver_l1_can_decide(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", "APPROVER_L1",
                "acc_lead_01", "acc_staff_01", 0,
            ),
            ["approve", "reject", "explain", "draft"],
        )

    def test_pending_level2_without_decisions_approver_l2_cannot_decide_yet(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", "APPROVER_L2",
                "owner_01", "acc_staff_01", 0,
            ),
            ["explain", "draft"],
        )

    def test_pending_level2_with_one_decision_approver_l2_can_decide(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", "APPROVER_L2",
                "owner_01", "acc_staff_01", 1,
            ),
            ["approve", "reject", "explain", "draft"],
        )

    def test_pending_level2_with_one_decision_approver_l1_cannot_decide_again(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", "APPROVER_L1",
                "acc_lead_01", "acc_staff_01", 1,
            ),
            ["explain", "draft"],
        )

    def test_submitter_never_approves_or_rejects(self) -> None:
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 1, "COD_NOT_REMITTED", "APPROVER_L1",
                "acc_staff_01", "acc_staff_01", 0,
            ),
            ["explain", "draft"],
        )
        self.assertEqual(
            next_actions(
                "PENDING_APPROVAL", 2, "DUPLICATE_CAPTURE", "APPROVER_L2",
                "acc_staff_01", "acc_staff_01", 1,
            ),
            ["explain", "draft"],
        )

    def test_approved_and_rejected_only_explain_and_draft(self) -> None:
        for status in ("APPROVED", "REJECTED"):
            for role in ("SUBMITTER", "APPROVER_L1", "APPROVER_L2"):
                self.assertEqual(
                    next_actions(
                        status, 2, "DUPLICATE_CAPTURE", role,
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
