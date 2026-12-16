from __future__ import annotations

import unittest

from app.domain.money import bps_fee, require_non_negative, vat_from_gross


class BpsFeeTests(unittest.TestCase):
    def test_known_values(self) -> None:
        self.assertEqual(bps_fee(161000, 275), 4428)
        self.assertEqual(bps_fee(1761000, 150), 26415)
        self.assertEqual(bps_fee(2475000, 176), 43560)

    def test_round_half_up(self) -> None:
        self.assertEqual(bps_fee(1, 5000), 1)
        self.assertEqual(bps_fee(1, 4999), 0)

    def test_zero_inputs(self) -> None:
        self.assertEqual(bps_fee(0, 150), 0)
        self.assertEqual(bps_fee(1000, 0), 0)

    def test_negative_rejected(self) -> None:
        with self.assertRaises(ValueError):
            bps_fee(-1, 100)
        with self.assertRaises(ValueError):
            bps_fee(100, -1)
        with self.assertRaises(ValueError):
            require_non_negative(-1, "value")

    def test_vat_from_gross(self) -> None:
        self.assertEqual(vat_from_gross(1100000, 1000), 100000)
        self.assertEqual(vat_from_gross(1000, 0), 0)


if __name__ == "__main__":
    unittest.main()
