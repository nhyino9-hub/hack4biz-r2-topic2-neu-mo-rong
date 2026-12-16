from __future__ import annotations

import json
import unittest
from pathlib import Path

from app.config import Config
from app.domain import exposure
from app.domain.root_causes import (
    ROOT_CAUSE_META,
    catalog_from_dataset,
    classify,
    snapshot_from_mapping,
)
from app.ingest.loader import DatasetLoader

FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_root_causes.json"


class RootCauseDecisionTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]

    def test_reference_has_22_codes(self) -> None:
        self.assertEqual(len(ROOT_CAUSE_META), 22)
        self.assertEqual(len(self.cases), 22)
        self.assertEqual({case["root_cause_code"] for case in self.cases}, set(ROOT_CAUSE_META))

    def test_every_code_is_selectable_with_expected_exposure(self) -> None:
        failures = []
        for case in self.cases:
            decision = classify(snapshot_from_mapping(case["snapshot"]))
            if decision.code != case["root_cause_code"] or decision.exposure_vnd != case["exposure_vnd"]:
                failures.append(
                    f"{case['id']}: expected {case['root_cause_code']} {case['exposure_vnd']} "
                    f"got {decision.code} {decision.exposure_vnd}"
                )
        self.assertEqual(failures, [])

    def test_priority_tiers(self) -> None:
        self.assertEqual(exposure.priority_for("DUPLICATE_CAPTURE"), "P1")
        self.assertEqual(exposure.priority_for("CANCEL_NOT_REFUNDED"), "P1")
        self.assertEqual(exposure.priority_for("CHARGEBACK"), "P1")
        self.assertEqual(exposure.priority_for("CASH_DRAWER_SHORT"), "P1")
        self.assertEqual(exposure.priority_for("COD_NOT_REMITTED"), "P2")
        self.assertEqual(exposure.priority_for("ORDER_MAPPING_ERROR"), "P2")
        self.assertEqual(exposure.priority_for("FEE_NOT_ACCRUED"), "P3")
        self.assertEqual(exposure.priority_for("IN_TRANSIT"), "NONE")
        self.assertEqual(exposure.priority_for("NONE"), "NONE")

    def test_approval_levels(self) -> None:
        self.assertEqual(exposure.approval_for("NONE", 0, False), 0)
        self.assertEqual(exposure.approval_for("IN_TRANSIT", 0, False), 0)
        self.assertEqual(exposure.approval_for("COD_NOT_REMITTED", 418460, False), 1)
        self.assertEqual(exposure.approval_for("COD_NOT_REMITTED", 1_000_000, False), 1)
        self.assertEqual(exposure.approval_for("COD_NOT_REMITTED", 1_000_001, False), 2)
        self.assertEqual(exposure.approval_for("COD_NOT_REMITTED", -1_000_001, False), 2)
        self.assertEqual(exposure.approval_for("DUPLICATE_CAPTURE", 922807, True), 2)

    def test_multi_signal_tier_precedence_and_contributing_signals(self) -> None:
        snap = snapshot_from_mapping(
            {
                "order_id": "SYN-MULTI",
                "merchant_id": "MCH-X",
                "provider_code": "VNPAY",
                "method_code": "QR_GATEWAY",
                "customer_payable_vnd": 500000,
                "expected_net_vnd": 490000,
                "actual_net_vnd": 980000,
                "expected_payout_date": "2026-10-01",
                "overdue": True,
                "captured": True,
                "capture_source": "payment_success",
                "duplicate_capture": True,
                "fee_not_accrued_vnd": 10000,
                "chargeback_vnd": 500000,
            }
        )
        decision = classify(snap)
        self.assertEqual(decision.code, "DUPLICATE_CAPTURE")
        self.assertEqual(decision.exposure_vnd, -490000)
        self.assertEqual(decision.contributing_signals, ("CHARGEBACK", "FEE_NOT_ACCRUED"))

    def test_same_tier_magnitude_tie_breaking(self) -> None:
        snap = snapshot_from_mapping(
            {
                "order_id": "SYN-TIE",
                "merchant_id": "MCH-X",
                "provider_code": "VNPAY",
                "method_code": "QR_GATEWAY",
                "customer_payable_vnd": 500000,
                "expected_net_vnd": 490000,
                "actual_net_vnd": 400000,
                "expected_payout_date": "2026-10-01",
                "overdue": True,
                "captured": True,
                "capture_source": "payment_success",
                "fee_overcharge_vnd": 15000,
                "chargeback_vnd": 120000,
            }
        )
        decision = classify(snap)
        self.assertEqual(decision.code, "CHARGEBACK")
        self.assertEqual(decision.exposure_vnd, 120000)
        self.assertEqual(decision.contributing_signals, ("FEE_OVERCHARGE",))

    def test_snapshot_from_mapping_handles_empty_date_string(self) -> None:
        snap = snapshot_from_mapping(
            {
                "order_id": "SYN-EMPTY-DATE",
                "merchant_id": "MCH-X",
                "provider_code": "VNPAY",
                "method_code": "QR_GATEWAY",
                "customer_payable_vnd": 100000,
                "expected_net_vnd": None,
                "actual_net_vnd": 0,
                "expected_payout_date": "",
                "overdue": False,
                "captured": False,
                "capture_source": "none",
            }
        )
        self.assertIsNone(snap.expected_payout_date)

    def test_accounting_only_exposure_zero_but_exception(self) -> None:
        for code in (
            "FEE_NOT_ACCRUED",
            "STALE_FEE_SCHEDULE",
            "COMMISSION_NOT_ACCRUED",
            "WITHHOLDING_NOT_ACCRUED",
            "PLATFORM_SUBSIDY_MISSING",
            "REFUND_NOT_SYNCED",
        ):
            self.assertEqual(exposure.exposure_for(code, _snapshot()), 0, code)
            self.assertTrue(ROOT_CAUSE_META[code].is_exception, code)

    def test_embedded_metadata_matches_dataset_reference(self) -> None:
        config = Config.from_env()
        if not config.sqlite_path.exists():
            raise unittest.SkipTest(f"dataset missing: {config.sqlite_path}")
        catalog = catalog_from_dataset(DatasetLoader(config).load())
        self.assertEqual(set(catalog), set(ROOT_CAUSE_META))
        for code, meta in ROOT_CAUSE_META.items():
            self.assertEqual(catalog[code].is_exception, meta.is_exception, code)
            self.assertEqual(catalog[code].owner_team, meta.owner_team, code)
            self.assertEqual(catalog[code].loss_stage, meta.loss_stage, code)


def _snapshot():
    return snapshot_from_mapping(
        {
            "order_id": "SYN-ZERO",
            "merchant_id": "MCH-X",
            "provider_code": "VNPAY",
            "method_code": "QR_GATEWAY",
            "customer_payable_vnd": 100000,
            "expected_net_vnd": 100000,
            "actual_net_vnd": 100000,
            "expected_payout_date": "2026-09-15",
            "overdue": False,
            "captured": True,
            "capture_source": "payment_success",
        }
    )


if __name__ == "__main__":
    unittest.main()
