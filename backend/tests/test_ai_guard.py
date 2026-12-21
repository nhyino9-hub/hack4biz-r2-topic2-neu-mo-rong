from __future__ import annotations

import unittest

from app.domain.ai_guard import (
    WHITELIST_FIELDS,
    build_ai_payload,
    context_from_order,
    validate_ai_text,
    validate_ai_text_reasons,
)


def _order() -> dict[str, object]:
    return {
        "order_id": "ORD-00047",
        "merchant_id": "MCH-018",
        "channel_code": "ONEPAY",
        "root_cause_code": "COD_NOT_REMITTED",
        "open_exposure_vnd": 418460,
        "changes_books": False,
        "approval_level": 1,
        "consent_granted": True,
        "expected_payout_date": "2026-09-14",
        "customer_name": "Nguyễn Văn A",
        "customer_phone": "0912345678",
        "payer_name": "Trần Thị B",
        "account_number": "0123456789",
        "note": "ghi chú tự do",
        "evidence": [{"source": "Payment", "record_id": "PAY-00041", "summary": "PII"}],
    }


class WhitelistPayloadTests(unittest.TestCase):
    def test_explain_payload_contains_only_whitelisted_fields(self) -> None:
        payload = build_ai_payload(_order())
        self.assertEqual(tuple(payload.keys()), WHITELIST_FIELDS)
        self.assertEqual(set(payload), set(WHITELIST_FIELDS))
        self.assertEqual(payload["order_id"], "ORD-00047")
        self.assertEqual(payload["open_exposure_vnd"], 418460)
        self.assertNotIn("draft_type", payload)
        self.assertNotIn("customer_name", payload)
        self.assertNotIn("customer_phone", payload)
        self.assertNotIn("account_number", payload)
        self.assertNotIn("expected_payout_date", payload)
        serialized = str(payload)
        self.assertNotIn("Nguyễn", serialized)
        self.assertNotIn("0912345678", serialized)
        self.assertNotIn("0123456789", serialized)

    def test_draft_payload_adds_explicit_draft_type(self) -> None:
        payload = build_ai_payload(_order(), draft_type="claim")
        self.assertEqual(
            tuple(payload.keys()),
            (*WHITELIST_FIELDS, "draft_type"),
        )
        self.assertEqual(payload["draft_type"], "claim")
        self.assertNotIn("customer_name", payload)
        with self.assertRaises(ValueError):
            build_ai_payload(_order(), draft_type="invoice")

    def test_draft_type_can_come_from_order_dict_and_extra_fields_dropped(self) -> None:
        order = _order()
        order["draft_type"] = "journal"
        order["bank_account"] = "9704360123456"
        payload = build_ai_payload(order)
        self.assertEqual(payload["draft_type"], "journal")
        self.assertNotIn("bank_account", payload)

    def test_missing_whitelist_field_raises(self) -> None:
        order = _order()
        del order["merchant_id"]
        with self.assertRaises(ValueError):
            build_ai_payload(order)


class NumberDateCodeAllowlistTests(unittest.TestCase):
    def test_accepts_exact_amount_formatted_and_context_codes_and_date(self) -> None:
        text = (
            "Đơn ORD-00047 của cửa hàng MCH-018 thiếu 418.460đ do "
            "COD_NOT_REMITTED; hạn dự kiến 2026-09-14, cần duyệt cấp 1."
        )
        result = validate_ai_text(text, _order())
        self.assertTrue(result.ok)
        self.assertEqual(result.reasons, ())
        self.assertEqual(validate_ai_text_reasons(text, _order()), [])

    def test_accepts_comma_formatted_amount_and_dmy_date_variant(self) -> None:
        text = (
            "ORD-00047 · MCH-018 · 418,460đ · COD_NOT_REMITTED · 14/09/2026 · cấp 1"
        )
        result = validate_ai_text(text, _order())
        self.assertTrue(result.ok, result.reasons)

    def test_accepts_other_context_amount_fields_but_not_in_payload(self) -> None:
        order = _order()
        order["customer_payable_vnd"] = 436000
        order["fees"] = {"processing_fee_vnd": 17540}
        payload = build_ai_payload(order)
        self.assertNotIn("customer_payable_vnd", payload)
        text = "Khách trả 436.000đ, phí 17.540đ, còn thiếu 418.460đ."
        result = validate_ai_text(text, order)
        self.assertTrue(result.ok, result.reasons)

    def test_rejects_invented_amount(self) -> None:
        result = validate_ai_text(
            "Đơn ORD-00047 còn thiếu 500.000đ, nguyên nhân COD_NOT_REMITTED.",
            _order(),
        )
        self.assertFalse(result.ok)
        self.assertIn("unexpected_number:500.000", result.reasons)

        near_miss = validate_ai_text(
            "Đơn ORD-00047 còn thiếu 418.461đ.",
            _order(),
        )
        self.assertFalse(near_miss.ok)
        self.assertIn("unexpected_number:418.461", near_miss.reasons)

    def test_rejects_number_that_is_not_context_amount_or_approval_level(self) -> None:
        result = validate_ai_text(
            "Đơn ORD-00047 cần duyệt cấp 2.",
            _order(),
        )
        self.assertFalse(result.ok)
        self.assertIn("unexpected_number:2", result.reasons)

    def test_rejects_invented_date_and_accepts_matching_date(self) -> None:
        accepted = validate_ai_text(
            "Hạn thanh toán dự kiến 2026-09-14 cho ORD-00047.",
            _order(),
        )
        self.assertTrue(accepted.ok, accepted.reasons)

        rejected = validate_ai_text(
            "Hạn thanh toán dự kiến 2026-09-15 cho ORD-00047.",
            _order(),
        )
        self.assertFalse(rejected.ok)
        self.assertIn("unexpected_date:2026-09-15", rejected.reasons)

        rejected_variant = validate_ai_text(
            "Hạn thanh toán dự kiến 15/09/2026 cho ORD-00047.",
            _order(),
        )
        self.assertFalse(rejected_variant.ok)
        self.assertIn("unexpected_date:15/09/2026", rejected_variant.reasons)

    def test_rejects_date_when_expected_payout_date_is_absent(self) -> None:
        order = _order()
        order["expected_payout_date"] = None
        result = validate_ai_text(
            "Đơn ORD-00047 hạn 2026-09-14 còn thiếu 418.460đ.",
            order,
        )
        self.assertFalse(result.ok)
        self.assertIn("unexpected_date:2026-09-14", result.reasons)

    def test_rejects_wrong_order_merchant_and_root_cause_codes(self) -> None:
        result = validate_ai_text(
            "Đơn ORD-99999 của MCH-999 bị CHARGEBACK.",
            _order(),
        )
        self.assertFalse(result.ok)
        self.assertIn("unexpected_order_code:ORD-99999", result.reasons)
        self.assertIn("unexpected_merchant_code:MCH-999", result.reasons)
        self.assertIn("unexpected_root_cause_code:CHARGEBACK", result.reasons)

    def test_rejects_invented_root_cause_code(self) -> None:
        result = validate_ai_text(
            "Đơn ORD-00047 bị FAKE_ROOT_CAUSE.",
            _order(),
        )
        self.assertFalse(result.ok)
        self.assertIn("unexpected_root_cause_code:FAKE_ROOT_CAUSE", result.reasons)

    def test_accepts_correct_codes_but_rejects_extra_wrong_code(self) -> None:
        result = validate_ai_text(
            "ORD-00047 MCH-018 COD_NOT_REMITTED và thêm ORD-00048.",
            _order(),
        )
        self.assertFalse(result.ok)
        self.assertEqual(result.reasons, ("unexpected_order_code:ORD-00048",))

    def test_rejects_phone_number_as_unmatched_number(self) -> None:
        result = validate_ai_text(
            "Liên hệ khách 0912345678 về đơn ORD-00047.",
            _order(),
        )
        self.assertFalse(result.ok)
        self.assertIn("unexpected_number:0912345678", result.reasons)

    def test_explicit_expected_payout_date_override(self) -> None:
        context = context_from_order(
            _order(),
            expected_payout_date="2026-10-01",
        )
        accepted = validate_ai_text(
            "Hạn 2026-10-01 cho ORD-00047, còn 418.460đ.",
            context,
        )
        self.assertTrue(accepted.ok, accepted.reasons)
        rejected = validate_ai_text(
            "Hạn 2026-09-14 cho ORD-00047, còn 418.460đ.",
            context,
        )
        self.assertFalse(rejected.ok)
        self.assertIn("unexpected_date:2026-09-14", rejected.reasons)


if __name__ == "__main__":
    unittest.main()
