"""English explanations and drafts keep the figures and never leak Vietnamese template text."""

import re
import unittest

from app.domain.fallbacks import build_draft_fallback, build_explain_fallback
from app.domain.models import EvidenceItem, OrderContext, OrderFees

_VIETNAMESE = re.compile(r"[ăâđêôơưĂÂĐÊÔƠƯ\u1ea0-\u1ef9]")


def _order(code: str, exposure: int, **extra) -> OrderContext:
    return OrderContext(
        order_id="ORD-00373", merchant_id="MCH-011", channel_code="WEB", root_cause_code=code,
        open_exposure_vnd=exposure, changes_books=exposure < 0, approval_level=2 if exposure < 0 else 1,
        customer_payable_vnd=931_000, fees=OrderFees(processing_fee_vnd=8_193), contractual_net_vnd=922_807,
        evidence=(EvidenceItem(source="Bank", record_id="BNK-000512", summary=""),), **extra,
    )


class EnglishOrderTextTests(unittest.TestCase):
    def test_all_texts_are_english(self) -> None:
        for code, exposure in (("DUPLICATE_CAPTURE", -922_807), ("COD_NOT_REMITTED", 418_460), ("IN_TRANSIT", 0), ("NONE", 0)):
            order = _order(code, exposure, locale="en")
            res = build_explain_fallback(order)
            texts = [res.what_happened, res.why, res.next_step, res.disclaimer]
            texts += [build_draft_fallback(order, kind).content for kind in ("refund", "journal", "claim")]
            for text in texts:
                self.assertIsNone(_VIETNAMESE.search(text), text)

    def test_refund_draft_splits_gross_and_net(self) -> None:
        text = build_draft_fallback(_order("DUPLICATE_CAPTURE", -922_807, locale="en"), "refund").content
        for expected in ("931.000", "922.807", "8.193", "2 independent approvers", "no refund has been made"):
            self.assertIn(expected, text)

    def test_vietnamese_stays_the_default(self) -> None:
        self.assertIn("Tiêu đề", build_draft_fallback(_order("COD_NOT_REMITTED", 418_460), "claim").content)


if __name__ == "__main__":
    unittest.main()
