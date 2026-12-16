from __future__ import annotations

import json
import unittest
from pathlib import Path

from app.domain.root_causes import classify, snapshot_from_mapping

FIXTURE = Path(__file__).parent / "fixtures" / "worked_examples.json"


class WorkedExamplesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_21_worked_examples_root_cause_and_exposure(self) -> None:
        samples = self.data["samples"]
        self.assertEqual(len(samples), 21)
        passed = 0
        failures: list[str] = []
        for sample in samples:
            decision = classify(snapshot_from_mapping(sample["snapshot"]))
            if decision.code == sample["root_cause_code"] and decision.exposure_vnd == sample["exposure_vnd"]:
                passed += 1
            else:
                failures.append(
                    f"{sample['id']}: expected {sample['root_cause_code']} {sample['exposure_vnd']} "
                    f"got {decision.code} {decision.exposure_vnd}"
                )
        if failures:
            self.fail("\n".join(failures))
        self.assertEqual(passed, 21)

    def test_synthetic_order_mapping_error_exposure_is_not_double_counted(self) -> None:
        cases = self.data["synthetic_order_mapping_error"]
        self.assertEqual(len(cases), 2)
        total = 0
        for case in cases:
            decision = classify(snapshot_from_mapping(case["snapshot"]))
            self.assertEqual(decision.code, "ORDER_MAPPING_ERROR")
            self.assertEqual(decision.exposure_vnd, 0)
            self.assertTrue(decision.is_exception)
            self.assertTrue(decision.changes_books)
            self.assertEqual(decision.approval_level, 2)
            total += decision.exposure_vnd
        self.assertEqual(total, 0)

    def test_worked_examples_all_codes_are_known(self) -> None:
        for sample in self.data["samples"]:
            decision = classify(snapshot_from_mapping(sample["snapshot"]))
            self.assertIn(decision.priority, {"P1", "P2", "P3", "NONE"})


if __name__ == "__main__":
    unittest.main()
