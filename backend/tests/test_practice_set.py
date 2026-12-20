from __future__ import annotations

import unittest

from app.config import Config
from app.domain.payout import PayoutEngine
from app.domain.practice import report_lines, run_practice
from app.ingest.loader import DatasetLoader


class PracticeSetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = Config.from_env()
        if not config.practice_path.exists():
            raise unittest.SkipTest(f"practice set missing: {config.practice_path}")
        dataset = DatasetLoader(config).load()
        cls.report = run_practice(dataset, PayoutEngine(dataset, config.as_of_date))

    def test_exact_net_match(self) -> None:
        self.assertEqual(self.report.net_ok, self.report.total)

    def test_exact_date_match(self) -> None:
        self.assertEqual(self.report.date_ok, self.report.total)

    def test_diff_report_on_failure(self) -> None:
        if not self.report.passed:
            self.fail("\n".join(report_lines(self.report)))

    def test_blank_counts(self) -> None:
        self.assertEqual(
            sum(1 for result in self.report.results if result.contractual_net_vnd is None), 9
        )
        self.assertEqual(
            sum(1 for result in self.report.results if result.expected_payout_date is None), 8
        )

    def test_card_rail_assumption_count(self) -> None:
        self.assertEqual(sum(1 for result in self.report.results if result.rail_assumption), 1)


if __name__ == "__main__":
    unittest.main()
