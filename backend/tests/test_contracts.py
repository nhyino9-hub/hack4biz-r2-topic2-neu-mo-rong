from __future__ import annotations

import unittest
from datetime import date

from app.domain.contracts import ContractBook
from app.domain.models import Contract


def make_contract(
    contract_id: str,
    *,
    merchant_id: str = "MCH-T1",
    rail_code: str = "RAIL",
    provider_code: str = "MOMO",
    method_code: str = "EWALLET",
    effective_from: date = date(2026, 1, 1),
    effective_to: date | None = None,
    percent_bps: int = 110,
) -> Contract:
    return Contract(
        contract_id=contract_id,
        merchant_id=merchant_id,
        rail_code=rail_code,
        provider_code=provider_code,
        method_code=method_code,
        effective_from=effective_from,
        effective_to=effective_to,
        percent_bps=percent_bps,
        fixed_fee_vnd=0,
        commission_bps=0,
        payment_fee_bps=0,
        withholding_bps=0,
        sla_business_days=1,
        cutoff_hour=17,
    )


class ContractBookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.old = make_contract("CTR-OLD", effective_to=date(2026, 10, 14), percent_bps=110)
        self.new = make_contract("CTR-NEW", effective_from=date(2026, 10, 15), percent_bps=150)
        self.book = ContractBook((self.old, self.new))

    def test_effective_is_inclusive_on_both_ends(self) -> None:
        self.assertEqual(self.book.select("MCH-T1", "MOMO", "EWALLET", date(2026, 10, 14)), self.old)
        self.assertEqual(self.book.select("MCH-T1", "MOMO", "EWALLET", date(2026, 10, 15)), self.new)

    def test_open_ended_contract(self) -> None:
        self.assertEqual(self.book.select("MCH-T1", "MOMO", "EWALLET", date(2027, 1, 1)), self.new)

    def test_before_any_contract_is_none(self) -> None:
        self.assertIsNone(self.book.select("MCH-T1", "MOMO", "EWALLET", date(2025, 12, 31)))

    def test_merchant_isolation(self) -> None:
        self.assertIsNone(self.book.select("MCH-T2", "MOMO", "EWALLET", date(2026, 10, 1)))

    def test_card_rails_are_returned_separately(self) -> None:
        dom = make_contract("CTR-DOM", rail_code="CARD_DOM", provider_code="ONEPAY", method_code="CARD", percent_bps=176)
        intl = make_contract("CTR-INT", rail_code="CARD_INT", provider_code="ONEPAY", method_code="CARD", percent_bps=275)
        book = ContractBook((intl, dom))
        rows = book.effective("MCH-T1", "ONEPAY", "CARD", date(2026, 9, 3))
        self.assertEqual([row.rail_code for row in rows], ["CARD_DOM", "CARD_INT"])


if __name__ == "__main__":
    unittest.main()
