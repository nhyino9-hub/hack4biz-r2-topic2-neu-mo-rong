from __future__ import annotations

import unittest
from datetime import date, datetime

from app.config import load_timezone
from app.domain.kpi import business_days_between, compute_kpis, open_ageing_bucket
from app.domain.models import (
    CodShipment,
    Contract,
    Dataset,
    Merchant,
    Payment,
    SalesOrder,
    Settlement,
    SettlementLine,
    SlaPolicy,
)
from app.domain.reconciliation import ReconciliationEngine
from app.ingest.quarantine import QuarantineReport

TZ = load_timezone("Asia/Ho_Chi_Minh")
AS_OF = date(2026, 12, 2)


def _order(
    order_id: str,
    *,
    merchant_id: str = "MCH-1",
    channel_code: str = "WEB",
    ref: str = "REF-1",
    order_time: datetime = datetime(2026, 10, 10, 10, 0, tzinfo=TZ),
    fulfillment_status: str = "delivered",
    oms_payment_status: str = "paid",
    gmv: int = 100000,
    discount_merchant: int = 0,
    discount_platform: int = 0,
    shipping_customer: int = 0,
    shipping_merchant: int = 0,
    delivered_at: datetime | None = None,
    promise_deliver_by: datetime | None = None,
    cancelled_at: datetime | None = None,
) -> SalesOrder:
    seller_basis = gmv - discount_merchant
    customer_payable = seller_basis - discount_platform + shipping_customer
    return SalesOrder(
        order_id=order_id,
        merchant_id=merchant_id,
        channel_code=channel_code,
        channel_order_ref=ref,
        order_time=order_time,
        fulfillment_status=fulfillment_status,
        promise_deliver_by=promise_deliver_by,
        delivered_at=delivered_at,
        cancelled_at=cancelled_at,
        oms_payment_status=oms_payment_status,
        oms_settlement_status="",
        oms_paid_amount_vnd=customer_payable,
        gmv_vnd=gmv,
        discount_merchant_vnd=discount_merchant,
        discount_platform_vnd=discount_platform,
        shipping_customer_vnd=shipping_customer,
        shipping_merchant_vnd=shipping_merchant,
        seller_basis_vnd=seller_basis,
        customer_payable_vnd=customer_payable,
        vat_rate_bps=0,
    )


def _contract(
    contract_id: str = "CTR-1",
    *,
    merchant_id: str = "MCH-1",
    provider: str = "VNPAY",
    method: str = "QR_GATEWAY",
    rail: str = "QR_GATEWAY",
    effective_from: date = date(2026, 9, 1),
    effective_to: date | None = None,
    percent_bps: int = 100,
    fixed_fee_vnd: int = 0,
    commission_bps: int = 0,
    payment_fee_bps: int = 0,
    withholding_bps: int = 0,
    sla_days: int = 1,
    cutoff: int = 17,
) -> Contract:
    return Contract(
        contract_id=contract_id,
        merchant_id=merchant_id,
        rail_code=rail,
        provider_code=provider,
        method_code=method,
        effective_from=effective_from,
        effective_to=effective_to,
        percent_bps=percent_bps,
        fixed_fee_vnd=fixed_fee_vnd,
        commission_bps=commission_bps,
        payment_fee_bps=payment_fee_bps,
        withholding_bps=withholding_bps,
        sla_business_days=sla_days,
        cutoff_hour=cutoff,
    )


def _dataset(
    *,
    orders: tuple[SalesOrder, ...] = (),
    payments: tuple[Payment, ...] = (),
    cod_shipments: tuple[CodShipment, ...] = (),
    settlements: tuple[Settlement, ...] = (),
    settlement_lines: tuple[SettlementLine, ...] = (),
    contracts: tuple[Contract, ...] = (),
    tables: dict[str, tuple[dict[str, object], ...]] | None = None,
    sla_policies: dict[tuple[str, str], SlaPolicy] | None = None,
) -> Dataset:
    merchant_ids = {o.merchant_id for o in orders} or {"MCH-1"}
    merchants = {
        mid: Merchant(mid, f"Shop {mid}", "company", ("WEB", "POS"), True)
        for mid in sorted(merchant_ids)
    }
    return Dataset(
        counts={},
        tables=tables or {},
        merchants=merchants,
        orders={o.order_id: o for o in orders},
        payments=payments,
        cod_shipments={c.order_id: c for c in cod_shipments},
        settlements={s.settlement_id: s for s in settlements},
        settlement_lines=settlement_lines,
        contracts=contracts,
        sla_policies=sla_policies or {},
        practice=(),
        quarantine=QuarantineReport(),
    )


class ReconciliationSyntheticTests(unittest.TestCase):
    def test_provider_hold_keeps_fees_and_ageing_but_null_contractual_net(self) -> None:
        order = _order("ORD-HOLD", order_time=datetime(2026, 11, 2, 10, 0, tzinfo=TZ), gmv=500000)
        payment = Payment(
            "PAY-H", "MCH-1", "ORD-HOLD", "WEB", "VNPAY", "QR_GATEWAY",
            "TXN-H", "REF-1", datetime(2026, 11, 2, 10, 0, tzinfo=TZ),
            datetime(2026, 11, 2, 10, 1, tzinfo=TZ), "held", 500000, 5000, 495000, "",
        )
        ds = _dataset(orders=(order,), payments=(payment,), contracts=(_contract(percent_bps=100),))
        engine = ReconciliationEngine(ds, AS_OF)
        res = engine.reconcile("ORD-HOLD")
        self.assertEqual(res.root_cause_code, "PROVIDER_HOLD")
        self.assertIsNone(res.contractual_net_vnd)
        self.assertEqual(res.expected_net_vnd, 495000)
        self.assertEqual(res.processing_fee_vnd, 5000)
        self.assertEqual(res.open_exposure_vnd, 495000)
        self.assertIsNotNone(res.expected_payout_date)
        self.assertIsNotNone(open_ageing_bucket(res, AS_OF, 1))

    def test_rail_assumption_keeps_contractual_net_null_and_estimated_net_set(self) -> None:
        order = _order("ORD-RAIL", order_time=datetime(2026, 11, 2, 10, 0, tzinfo=TZ), gmv=100000)
        payment = Payment(
            "PAY-R", "MCH-1", "ORD-RAIL", "WEB", "ONEPAY", "CARD",
            "TXN-R", "REF-1", datetime(2026, 11, 2, 10, 0, tzinfo=TZ),
            datetime(2026, 11, 2, 10, 1, tzinfo=TZ), "success", 100000, 9999, 90001, "",
        )
        dom = _contract("CTR-DOM", provider="ONEPAY", method="CARD", rail="CARD_DOM", percent_bps=120)
        intl = _contract("CTR-INT", provider="ONEPAY", method="CARD", rail="CARD_INT", percent_bps=280)
        ds = _dataset(orders=(order,), payments=(payment,), contracts=(dom, intl))
        res = ReconciliationEngine(ds, AS_OF).reconcile("ORD-RAIL")
        self.assertTrue(res.rail_assumption)
        self.assertIsNone(res.contractual_net_vnd)
        self.assertEqual(res.estimated_net_vnd, 98800)
        self.assertEqual(res.expected_net_vnd, 98800)

    def test_compound_fee_not_accrued_and_stale_fee_schedule_with_card_rail(self) -> None:
        order1 = _order("ORD-FNA", ref="REF-FNA", gmv=100000)
        p1 = Payment("P1", "MCH-1", "ORD-FNA", "WEB", "VNPAY", "QR_GATEWAY", "T1", "REF-FNA",
                     order1.order_time, order1.order_time, "success", 100000, 1000, 99000, "")
        s1 = Settlement("S1", "MCH-1", "VNPAY", date(2026, 10, 12), "paid", 99000, "E2E-1", datetime(2026, 10, 12, 12, 0, tzinfo=TZ))
        lines = (
            SettlementLine("L1", "S1", "MCH-1", "VNPAY", "REF-FNA", "T1", "sale", 100000),
            SettlementLine("L2", "S1", "MCH-1", "VNPAY", "REF-FNA", "T1", "payment_fee", -1000),
        )
        bank = ({"statement_line_id": "B1", "merchant_id": "MCH-1", "booking_date": date(2026, 10, 12), "amount_vnd": 99000, "description": "STL", "bank_ref": "", "end_to_end_id": "E2E-1"},)
        # open_ar_vnd includes fee (1000) + other unaccrued item (500) -> 1500 >= 1000
        ar = ({"order_id": "ORD-FNA", "merchant_id": "MCH-1", "invoice_ar_vnd": 100000, "revenue_511_vnd": 100000, "fee_booked_vnd": 0, "commission_booked_vnd": 0, "withholding_booked_vnd": 0, "shipping_expense_booked_vnd": 0, "bank_booked_vnd": 99000, "cash_booked_vnd": 0, "open_ar_vnd": 1500, "liability_3387_vnd": 0},)
        ds = _dataset(
            orders=(order1,),
            payments=(p1,),
            settlements=(s1,),
            settlement_lines=lines,
            contracts=(_contract(percent_bps=100),),
            tables={"bank_statement": bank, "ar_subledger": ar},
        )
        res = ReconciliationEngine(ds, AS_OF).reconcile("ORD-FNA")
        self.assertEqual(res.root_cause_code, "FEE_NOT_ACCRUED")
        self.assertEqual(res.open_exposure_vnd, 0)
        self.assertTrue(res.is_exception)

    def test_partial_refund_does_not_suppress_cancel_not_refunded(self) -> None:
        order = _order("ORD-CAN", ref="REF-CAN", gmv=200000, fulfillment_status="cancelled", cancelled_at=datetime(2026, 10, 11, 10, 0, tzinfo=TZ))
        p = Payment("PC", "MCH-1", "ORD-CAN", "WEB", "VNPAY", "QR_GATEWAY", "TC", "REF-CAN",
                    order.order_time, order.order_time, "success", 200000, 2000, 198000, "")
        refunds = ({"refund_id": "RF-1", "payment_id": "PC", "order_id": "ORD-CAN", "merchant_id": "MCH-1", "completed_at": order.order_time, "status": "completed", "amount_vnd": 50000},)
        ds = _dataset(orders=(order,), payments=(p,), contracts=(_contract(percent_bps=100),), tables={"refunds": refunds})
        res = ReconciliationEngine(ds, AS_OF).reconcile("ORD-CAN")
        self.assertEqual(res.root_cause_code, "CANCEL_NOT_REFUNDED")
        self.assertEqual(res.open_exposure_vnd, -198000)

    def test_partial_payment_followed_by_full_success_clears_partial_missing(self) -> None:
        order = _order("ORD-PART", ref="REF-PART", gmv=200000)
        p1 = Payment("PP1", "MCH-1", "ORD-PART", "WEB", "VNPAY", "QR_GATEWAY", "TP1", "REF-PART",
                     order.order_time, order.order_time, "partial", 80000, 0, 80000, "")
        p2 = Payment("PP2", "MCH-1", "ORD-PART", "WEB", "VNPAY", "QR_GATEWAY", "TP2", "REF-PART",
                     order.order_time, order.order_time, "success", 120000, 2000, 118000, "")
        s = Settlement("SP", "MCH-1", "VNPAY", date(2026, 10, 12), "paid", 198000, "E2E-P", datetime(2026, 10, 12, 12, 0, tzinfo=TZ))
        lines = (
            SettlementLine("LP1", "SP", "MCH-1", "VNPAY", "REF-PART", "TP2", "sale", 200000),
            SettlementLine("LP2", "SP", "MCH-1", "VNPAY", "REF-PART", "TP2", "payment_fee", -2000),
        )
        bank = ({"statement_line_id": "BP", "merchant_id": "MCH-1", "booking_date": date(2026, 10, 12), "amount_vnd": 198000, "description": "STL", "bank_ref": "", "end_to_end_id": "E2E-P"},)
        ds = _dataset(orders=(order,), payments=(p1, p2), settlements=(s,), settlement_lines=lines, contracts=(_contract(percent_bps=100),), tables={"bank_statement": bank})
        res = ReconciliationEngine(ds, AS_OF).reconcile("ORD-PART")
        self.assertEqual(res.root_cause_code, "NONE")
        self.assertIsNone(res.snapshot.partial_missing_vnd)

    def test_transfer_unmatched_survives_prior_failed_payment(self) -> None:
        order = _order("ORD-TR", ref="REF-TR", gmv=300000, oms_payment_status="pending_transfer")
        p_fail = Payment("PF", "MCH-1", "ORD-TR", "WEB", "VNPAY", "QR_GATEWAY", "TF", "REF-TR",
                         order.order_time, None, "failed", 300000, None, None, "timeout")
        p_pend = Payment("PP", "MCH-1", "ORD-TR", "WEB", "BANK_TRANSFER", "TRANSFER", "TT", "REF-TR",
                         order.order_time, None, "pending", 300000, None, None, "")
        bank = ({"statement_line_id": "BT1", "merchant_id": "MCH-1", "booking_date": date(2026, 10, 11), "amount_vnd": 300000, "description": "CHUYEN KHOAN", "bank_ref": "", "end_to_end_id": ""},)
        ds = _dataset(orders=(order,), payments=(p_fail, p_pend), tables={"bank_statement": bank})
        res = ReconciliationEngine(ds, AS_OF).reconcile("ORD-TR")
        self.assertEqual(res.root_cause_code, "TRANSFER_UNMATCHED")
        self.assertTrue(res.is_exception)

    def test_chargeback_zeroing_settled_order_does_not_fire_settlement_late(self) -> None:
        order = _order("ORD-CB", ref="REF-CB", gmv=100000)
        p = Payment("PCB", "MCH-1", "ORD-CB", "WEB", "VNPAY", "QR_GATEWAY", "TCB", "REF-CB",
                    order.order_time, order.order_time, "success", 100000, 1000, 99000, "")
        s = Settlement("SCB", "MCH-1", "VNPAY", date(2026, 10, 12), "paid", 99000, "E2E-CB", datetime(2026, 10, 12, 12, 0, tzinfo=TZ))
        lines = (
            SettlementLine("LCB1", "SCB", "MCH-1", "VNPAY", "REF-CB", "TCB", "sale", 100000),
            SettlementLine("LCB2", "SCB", "MCH-1", "VNPAY", "REF-CB", "TCB", "payment_fee", -1000),
        )
        bank = (
            {"statement_line_id": "BCB1", "merchant_id": "MCH-1", "booking_date": date(2026, 10, 12), "amount_vnd": 99000, "description": "STL", "bank_ref": "", "end_to_end_id": "E2E-CB"},
            {"statement_line_id": "BCB2", "merchant_id": "MCH-1", "booking_date": date(2026, 10, 20), "amount_vnd": -99000, "description": "CHARGEBACK REF-CB", "bank_ref": "", "end_to_end_id": ""},
        )
        ds = _dataset(orders=(order,), payments=(p,), settlements=(s,), settlement_lines=lines, contracts=(_contract(percent_bps=100),), tables={"bank_statement": bank})
        res = ReconciliationEngine(ds, AS_OF).reconcile("ORD-CB")
        self.assertEqual(res.root_cause_code, "CHARGEBACK")
        self.assertFalse(res.snapshot.settlement_late)
        self.assertEqual(res.open_exposure_vnd, 99000)

    def test_unsettled_duplicate_capture_reports_negative_exposure(self) -> None:
        order = _order("ORD-DUP", ref="REF-DUP", gmv=200000)
        p1 = Payment("PD1", "MCH-1", "ORD-DUP", "WEB", "VNPAY", "QR_GATEWAY", "TD1", "REF-DUP",
                     order.order_time, order.order_time, "success", 200000, 2000, 198000, "")
        p2 = Payment("PD2", "MCH-1", "ORD-DUP", "WEB", "VNPAY", "QR_GATEWAY", "TD2", "REF-DUP",
                     order.order_time, order.order_time, "success", 200000, 2000, 198000, "")
        ds = _dataset(orders=(order,), payments=(p1, p2), contracts=(_contract(percent_bps=100),))
        res = ReconciliationEngine(ds, AS_OF).reconcile("ORD-DUP")
        self.assertEqual(res.root_cause_code, "DUPLICATE_CAPTURE")
        self.assertLess(res.open_exposure_vnd, 0)
        self.assertEqual(res.open_exposure_vnd, -198000)

    def test_kpi_synthetic_settlement_days_ageing_and_non_double_counted_adjustments(self) -> None:
        # 2026-09-01 (Tue) -> 2026-09-04 (Fri) skips holiday 2026-09-02 => 2 business days (Sep 3, Sep 4)
        self.assertEqual(business_days_between(date(2026, 9, 1), date(2026, 9, 4)), 2)

        order_settled = _order("ORD-S", ref="REF-S", order_time=datetime(2026, 11, 2, 10, 0, tzinfo=TZ), gmv=100000)
        p_s = Payment("PS", "MCH-1", "ORD-S", "WEB", "VNPAY", "QR_GATEWAY", "TS", "REF-S",
                      order_settled.order_time, order_settled.order_time, "success", 100000, 1000, 99000, "")
        stl = Settlement("STL-S", "MCH-1", "VNPAY", date(2026, 11, 4), "paid", 99000, "E2E-S", datetime(2026, 11, 4, 15, 0, tzinfo=TZ))
        lines = (
            SettlementLine("LS1", "STL-S", "MCH-1", "VNPAY", "REF-S", "TS", "sale", 100000),
            SettlementLine("LS2", "STL-S", "MCH-1", "VNPAY", "REF-S", "TS", "payment_fee", -1000),
            # Order-linked adjustment by provider_txn_id (must NOT also appear in period adjustments)
            SettlementLine("LS3", "STL-S", "MCH-1", "VNPAY", "", "TS", "adjustment", 0),
            # True period adjustment (no ref and no txn match)
            SettlementLine("LS4", "STL-S", "MCH-1", "VNPAY", "", "", "adjustment", -50000),
        )
        bank = ({"statement_line_id": "BS1", "merchant_id": "MCH-1", "booking_date": date(2026, 11, 4), "amount_vnd": 99000, "description": "STL", "bank_ref": "", "end_to_end_id": "E2E-S"},)
        order_late = _order("ORD-LATE", channel_code="POS", ref="REF-LATE", order_time=datetime(2026, 11, 10, 10, 0, tzinfo=TZ), gmv=250000)
        p_l = Payment("PL", "MCH-1", "ORD-LATE", "POS", "VNPAY", "QR_GATEWAY", "TL", "REF-LATE",
                      order_late.order_time, order_late.order_time, "success", 250000, 2500, 247500, "")
        ds = _dataset(
            orders=(order_settled, order_late),
            payments=(p_s, p_l),
            settlements=(stl,),
            settlement_lines=lines,
            contracts=(_contract(percent_bps=100),),
            tables={"bank_statement": bank},
        )
        engine = ReconciliationEngine(ds, AS_OF)
        results = engine.reconcile_all()
        bundle = compute_kpis(results, engine, AS_OF)
        by_channel = {c.channel_code: c for c in bundle.channels}
        self.assertEqual(by_channel["WEB"].avg_settlement_days, 2.0)
        self.assertIsNone(by_channel["POS"].avg_settlement_days)
        self.assertEqual(len(bundle.ageing), 1)
        self.assertEqual(bundle.ageing[0].bucket, "8-14")
        self.assertEqual(bundle.ageing[0].exposure_vnd, 247500)
        self.assertEqual(len(bundle.adjustments), 1)
        self.assertEqual(bundle.adjustments[0].amount_vnd, -50000)


if __name__ == "__main__":
    unittest.main()
