from __future__ import annotations

import unittest
from datetime import date, datetime

from app.config import load_timezone
from app.domain.models import (
    CodShipment,
    Contract,
    Dataset,
    Payment,
    SalesOrder,
    SettlementLine,
    SlaPolicy,
)
from app.domain.payout import PayoutEngine
from app.ingest.quarantine import QuarantineReport

TZ = load_timezone("Asia/Ho_Chi_Minh")
AS_OF = date(2026, 12, 2)


def make_order(
    order_id: str = "ORD-T1",
    *,
    merchant_id: str = "MCH-T1",
    channel_code: str = "POS",
    channel_order_ref: str = "REF-T1",
    order_time: datetime = datetime(2026, 9, 3, 10, 0, tzinfo=TZ),
    gmv_vnd: int = 100000,
    discount_merchant_vnd: int = 0,
    discount_platform_vnd: int = 0,
    shipping_customer_vnd: int = 0,
    shipping_merchant_vnd: int = 0,
) -> SalesOrder:
    return SalesOrder(
        order_id=order_id,
        merchant_id=merchant_id,
        channel_code=channel_code,
        channel_order_ref=channel_order_ref,
        order_time=order_time,
        fulfillment_status="delivered",
        promise_deliver_by=None,
        delivered_at=None,
        cancelled_at=None,
        oms_payment_status="paid",
        oms_settlement_status="settled",
        oms_paid_amount_vnd=None,
        gmv_vnd=gmv_vnd,
        discount_merchant_vnd=discount_merchant_vnd,
        discount_platform_vnd=discount_platform_vnd,
        shipping_customer_vnd=shipping_customer_vnd,
        shipping_merchant_vnd=shipping_merchant_vnd,
        seller_basis_vnd=None,
        customer_payable_vnd=None,
        vat_rate_bps=0,
    )


def make_payment(
    payment_id: str = "PAY-T1",
    *,
    order: SalesOrder,
    provider_code: str = "VNPAY",
    method_code: str = "QR_GATEWAY",
    status: str = "success",
    fee_vnd: int | None = 880,
    amount_vnd: int = 100000,
    completed_at: datetime | None = datetime(2026, 9, 3, 10, 5, tzinfo=TZ),
    initiated_at: datetime | None = datetime(2026, 9, 3, 10, 0, tzinfo=TZ),
) -> Payment:
    return Payment(
        payment_id=payment_id,
        merchant_id=order.merchant_id,
        order_id=order.order_id,
        channel_code=order.channel_code,
        provider_code=provider_code,
        method_code=method_code,
        provider_txn_id=f"TXN-{payment_id}",
        provider_order_ref=order.channel_order_ref,
        initiated_at=initiated_at,
        completed_at=completed_at,
        status=status,
        amount_vnd=amount_vnd,
        fee_vnd=fee_vnd,
        net_vnd=(amount_vnd - fee_vnd) if fee_vnd is not None else None,
        failure_reason="",
    )


def make_contract(
    contract_id: str = "CTR-T1",
    *,
    merchant_id: str = "MCH-T1",
    rail_code: str = "VNPAY",
    provider_code: str = "VNPAY",
    method_code: str = "QR_GATEWAY",
    effective_from: date = date(2026, 1, 1),
    effective_to: date | None = None,
    percent_bps: int = 88,
    fixed_fee_vnd: int = 0,
    commission_bps: int = 0,
    payment_fee_bps: int = 0,
    withholding_bps: int = 0,
    sla_business_days: int = 1,
    cutoff_hour: int = 17,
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
        fixed_fee_vnd=fixed_fee_vnd,
        commission_bps=commission_bps,
        payment_fee_bps=payment_fee_bps,
        withholding_bps=withholding_bps,
        sla_business_days=sla_business_days,
        cutoff_hour=cutoff_hour,
    )


def make_sla(
    provider_code: str = "VNPAY",
    method_code: str = "QR_GATEWAY",
    *,
    sla_business_days: int = 1,
    cutoff_hour_local: int = 17,
    grace_business_days: int = 1,
) -> SlaPolicy:
    return SlaPolicy(
        provider_code=provider_code,
        method_code=method_code,
        sla_business_days=sla_business_days,
        cutoff_hour_local=cutoff_hour_local,
        grace_business_days=grace_business_days,
    )


def make_dataset(
    *,
    orders: tuple[SalesOrder, ...] = (),
    payments: tuple[Payment, ...] = (),
    cod: tuple[CodShipment, ...] = (),
    sale_lines: tuple[SettlementLine, ...] = (),
    contracts: tuple[Contract, ...] = (),
    slas: tuple[SlaPolicy, ...] = (),
) -> Dataset:
    return Dataset(
        counts={},
        tables={},
        merchants={},
        orders={order.order_id: order for order in orders},
        payments=payments,
        cod_shipments={shipment.order_id: shipment for shipment in cod},
        settlements={},
        settlement_lines=sale_lines,
        contracts=contracts,
        sla_policies={(policy.provider_code, policy.method_code): policy for policy in slas},
        practice=(),
        quarantine=QuarantineReport(),
    )


def make_cod(
    order: SalesOrder,
    *,
    carrier: str = "JNT",
    remittance_status: str = "pending",
) -> CodShipment:
    return CodShipment(
        shipment_id=f"SHP-{order.order_id}",
        order_id=order.order_id,
        merchant_id=order.merchant_id,
        carrier=carrier,
        cod_amount_vnd=120000,
        carrier_fee_vnd=12800,
        expected_remit_date=date(2026, 9, 15),
        remittance_status=remittance_status,
        remitted_at=None,
    )


class PayoutEngineTests(unittest.TestCase):
    def test_non_card_fee_and_payout_date(self) -> None:
        order = make_order()
        payment = make_payment(order=order)
        dataset = make_dataset(
            orders=(order,),
            payments=(payment,),
            contracts=(make_contract(),),
            slas=(make_sla(),),
        )
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertTrue(result.captured)
        self.assertEqual(result.capture_source, "payment_success")
        self.assertEqual(result.customer_payable_vnd, 100000)
        self.assertEqual(result.processing_fee_vnd, 880)
        self.assertEqual(result.contractual_net_vnd, 99120)
        self.assertEqual(result.expected_payout_date, date(2026, 9, 4))
        self.assertTrue(result.overdue)

    def test_basis_uses_discounts_and_shipping(self) -> None:
        order = make_order(
            gmv_vnd=120000,
            discount_merchant_vnd=20000,
            discount_platform_vnd=5000,
            shipping_customer_vnd=10000,
            shipping_merchant_vnd=3000,
        )
        payment = make_payment(order=order, fee_vnd=1100, amount_vnd=105000)
        contract = make_contract(percent_bps=100)
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=(contract,), slas=(make_sla(),))
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertEqual(result.seller_basis_vnd, 100000)
        self.assertEqual(result.customer_payable_vnd, 105000)
        self.assertEqual(result.processing_fee_vnd, 1050)
        self.assertEqual(result.shipping_merchant_vnd, 3000)
        self.assertEqual(result.contractual_net_vnd, 100000 + 5000 + 10000 - 1050 - 3000)

    def test_cod_uses_order_time_after_cutoff(self) -> None:
        order = make_order(
            order_time=datetime(2026, 9, 3, 19, 0, tzinfo=TZ),
            shipping_customer_vnd=20000,
        )
        payment = make_payment(
            order=order,
            provider_code="JNT",
            method_code="COD",
            status="collected_by_carrier",
            fee_vnd=12800,
            amount_vnd=120000,
            completed_at=None,
        )
        contract = make_contract(
            provider_code="JNT",
            method_code="COD",
            rail_code="COD",
            percent_bps=150,
            fixed_fee_vnd=11000,
            sla_business_days=7,
        )
        dataset = make_dataset(
            orders=(order,),
            payments=(payment,),
            cod=(make_cod(order),),
            contracts=(contract,),
            slas=(make_sla("JNT", "COD", sla_business_days=7),),
        )
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertTrue(result.captured)
        self.assertEqual(result.processing_fee_vnd, 12800)
        self.assertEqual(result.contractual_net_vnd, 107200)
        self.assertEqual(result.base_date, date(2026, 9, 4))
        self.assertEqual(result.expected_payout_date, date(2026, 9, 15))
        self.assertTrue(result.overdue)

    def test_card_domestic_rail_matches_charged_fee(self) -> None:
        order = make_order()
        payment = make_payment(order=order, provider_code="ONEPAY", method_code="CARD", fee_vnd=1760)
        dom = make_contract("CTR-DOM", rail_code="CARD_DOM", provider_code="ONEPAY", method_code="CARD", percent_bps=176, sla_business_days=2)
        intl = make_contract("CTR-INT", rail_code="CARD_INT", provider_code="ONEPAY", method_code="CARD", percent_bps=275, sla_business_days=2)
        dataset = make_dataset(
            orders=(order,),
            payments=(payment,),
            contracts=(dom, intl),
            slas=(make_sla("ONEPAY", "CARD", sla_business_days=2),),
        )
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertEqual(result.rail_code, "CARD_DOM")
        self.assertFalse(result.rail_assumption)
        self.assertEqual(result.contractual_net_vnd, 98240)
        self.assertEqual(result.expected_payout_date, date(2026, 9, 7))

    def test_card_international_rail_matches_charged_fee(self) -> None:
        order = make_order()
        payment = make_payment(order=order, provider_code="ONEPAY", method_code="CARD", fee_vnd=2750)
        dom = make_contract("CTR-DOM", rail_code="CARD_DOM", provider_code="ONEPAY", method_code="CARD", percent_bps=176, sla_business_days=2)
        intl = make_contract("CTR-INT", rail_code="CARD_INT", provider_code="ONEPAY", method_code="CARD", percent_bps=275, sla_business_days=2)
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=(dom, intl), slas=())
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertEqual(result.rail_code, "CARD_INT")
        self.assertEqual(result.contractual_net_vnd, 97250)

    def test_card_no_rail_match_blanks_net_and_keeps_date(self) -> None:
        order = make_order()
        payment = make_payment(order=order, provider_code="ONEPAY", method_code="CARD", fee_vnd=999)
        dom = make_contract("CTR-DOM", rail_code="CARD_DOM", provider_code="ONEPAY", method_code="CARD", percent_bps=176, sla_business_days=2)
        intl = make_contract("CTR-INT", rail_code="CARD_INT", provider_code="ONEPAY", method_code="CARD", percent_bps=275, sla_business_days=2)
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=(dom, intl), slas=())
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertTrue(result.rail_assumption)
        self.assertIsNone(result.contractual_net_vnd)
        self.assertEqual(result.estimated_net_vnd, 98240)
        self.assertEqual(result.expected_payout_date, date(2026, 9, 7))

    def test_no_capture_blanks_net_and_date(self) -> None:
        order = make_order()
        payment = make_payment(order=order, status="failed", fee_vnd=0, completed_at=None)
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=(make_contract(),))
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertFalse(result.captured)
        self.assertIsNone(result.contractual_net_vnd)
        self.assertIsNone(result.expected_payout_date)

    def test_partial_with_settlement_sale_is_not_capture(self) -> None:
        order = make_order()
        payment = make_payment(order=order, status="partial", fee_vnd=0, amount_vnd=50000)
        line = SettlementLine(
            line_id="STL-L1",
            settlement_id="STL-1",
            merchant_id=order.merchant_id,
            provider_code="VNPAY",
            channel_order_ref=order.channel_order_ref,
            provider_txn_id=payment.provider_txn_id,
            line_type="sale",
            amount_vnd=50000,
        )
        dataset = make_dataset(orders=(order,), payments=(payment,), sale_lines=(line,), contracts=(make_contract(),))
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertFalse(result.captured)
        self.assertIsNone(result.contractual_net_vnd)
        self.assertIsNone(result.expected_payout_date)

    def test_settlement_sale_without_payment_is_capture(self) -> None:
        order = make_order()
        line = SettlementLine(
            line_id="STL-L1",
            settlement_id="STL-1",
            merchant_id=order.merchant_id,
            provider_code="VNPAY",
            channel_order_ref=order.channel_order_ref,
            provider_txn_id="TXN-1",
            line_type="sale",
            amount_vnd=100000,
        )
        dataset = make_dataset(orders=(order,), sale_lines=(line,), contracts=(make_contract(),))
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertTrue(result.captured)
        self.assertEqual(result.capture_source, "settlement_sale")
        self.assertEqual(result.contractual_net_vnd, 99120)
        self.assertEqual(result.expected_payout_date, date(2026, 9, 4))

    def test_timestamp_exactly_at_cutoff_moves_to_next_business_day(self) -> None:
        order = make_order()
        payment = make_payment(order=order, completed_at=datetime(2026, 9, 3, 17, 0, tzinfo=TZ))
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=(make_contract(),))
        result = PayoutEngine(dataset, AS_OF).compute(order.order_id)
        self.assertEqual(result.base_date, date(2026, 9, 4))
        self.assertEqual(result.expected_payout_date, date(2026, 9, 7))

    def test_momo_effective_date_boundary(self) -> None:
        old_order = make_order("ORD-OLD", order_time=datetime(2026, 10, 14, 10, 0, tzinfo=TZ))
        new_order = make_order("ORD-NEW", order_time=datetime(2026, 10, 15, 10, 0, tzinfo=TZ), channel_order_ref="REF-T2")
        old_payment = make_payment("PAY-OLD", order=old_order, provider_code="MOMO", method_code="EWALLET", fee_vnd=1100, completed_at=datetime(2026, 10, 14, 10, 5, tzinfo=TZ))
        new_payment = make_payment("PAY-NEW", order=new_order, provider_code="MOMO", method_code="EWALLET", fee_vnd=1500, completed_at=datetime(2026, 10, 15, 10, 5, tzinfo=TZ))
        old_contract = make_contract("CTR-OLD", provider_code="MOMO", method_code="EWALLET", effective_to=date(2026, 10, 14), percent_bps=110)
        new_contract = make_contract("CTR-NEW", provider_code="MOMO", method_code="EWALLET", effective_from=date(2026, 10, 15), percent_bps=150)
        dataset = make_dataset(
            orders=(old_order, new_order),
            payments=(old_payment, new_payment),
            contracts=(old_contract, new_contract),
        )
        engine = PayoutEngine(dataset, AS_OF)
        self.assertEqual(engine.compute("ORD-OLD").contractual_net_vnd, 98900)
        self.assertEqual(engine.compute("ORD-NEW").contractual_net_vnd, 98500)

    def test_provider_ref_wins_over_order_id(self) -> None:
        order = make_order()
        other = make_order("ORD-OTHER", channel_order_ref="REF-OTHER")
        payment = make_payment(order=other, provider_code="MOMO", method_code="EWALLET", fee_vnd=1000)
        payment = Payment(
            payment_id=payment.payment_id,
            merchant_id=payment.merchant_id,
            order_id=other.order_id,
            channel_code=payment.channel_code,
            provider_code=payment.provider_code,
            method_code=payment.method_code,
            provider_txn_id=payment.provider_txn_id,
            provider_order_ref=order.channel_order_ref,
            initiated_at=payment.initiated_at,
            completed_at=payment.completed_at,
            status=payment.status,
            amount_vnd=payment.amount_vnd,
            fee_vnd=payment.fee_vnd,
            net_vnd=payment.net_vnd,
            failure_reason=payment.failure_reason,
        )
        momo = make_contract(provider_code="MOMO", method_code="EWALLET", percent_bps=100)
        dataset = make_dataset(orders=(order, other), payments=(payment,), contracts=(momo,))
        engine = PayoutEngine(dataset, AS_OF)
        self.assertTrue(engine.compute(order.order_id).captured)
        self.assertFalse(engine.compute(other.order_id).captured)

    def test_settlement_only_card_fee_filters_multi_order_batch(self) -> None:
        order1 = make_order("ORD-C1", channel_order_ref="REF-C1", gmv_vnd=100000)
        order2 = make_order("ORD-C2", channel_order_ref="REF-C2", gmv_vnd=200000)
        dom = make_contract("CTR-DOM", provider_code="ONEPAY", method_code="CARD", rail_code="CARD_DOM", percent_bps=120)
        intl = make_contract("CTR-INT", provider_code="ONEPAY", method_code="CARD", rail_code="CARD_INT", percent_bps=280)
        sale1 = SettlementLine("LN-S1", "STL-BATCH", "MCH-T1", "ONEPAY", "REF-C1", "", "sale", 100000)
        fee1 = SettlementLine("LN-F1", "STL-BATCH", "MCH-T1", "ONEPAY", "REF-C1", "", "payment_fee", -1200)
        sale2 = SettlementLine("LN-S2", "STL-BATCH", "MCH-T1", "ONEPAY", "REF-C2", "", "sale", 200000)
        fee2 = SettlementLine("LN-F2", "STL-BATCH", "MCH-T1", "ONEPAY", "REF-C2", "", "payment_fee", -5600)
        dataset = make_dataset(
            orders=(order1, order2),
            sale_lines=(sale1, fee1, sale2, fee2),
            contracts=(dom, intl),
        )
        engine = PayoutEngine(dataset, AS_OF)
        res1 = engine.compute("ORD-C1")
        res2 = engine.compute("ORD-C2")
        self.assertEqual(res1.rail_code, "CARD_DOM")
        self.assertFalse(res1.rail_assumption)
        self.assertEqual(res1.contractual_net_vnd, 98800)
        self.assertEqual(res2.rail_code, "CARD_INT")
        self.assertFalse(res2.rail_assumption)
        self.assertEqual(res2.contractual_net_vnd, 194400)

    def test_card_payment_none_fee_falls_back_to_settlement_fee(self) -> None:
        order = make_order("ORD-CNF", channel_order_ref="REF-CNF", gmv_vnd=100000)
        payment = make_payment("PAY-CNF", order=order, provider_code="ONEPAY", method_code="CARD", fee_vnd=None)
        dom = make_contract("CTR-DOM", provider_code="ONEPAY", method_code="CARD", rail_code="CARD_DOM", percent_bps=120)
        intl = make_contract("CTR-INT", provider_code="ONEPAY", method_code="CARD", rail_code="CARD_INT", percent_bps=280)
        fee_line = SettlementLine("LN-F", "STL-1", "MCH-T1", "ONEPAY", "REF-CNF", payment.provider_txn_id, "payment_fee", -2800)
        dataset = make_dataset(orders=(order,), payments=(payment,), sale_lines=(fee_line,), contracts=(dom, intl))
        res = PayoutEngine(dataset, AS_OF).compute("ORD-CNF")
        self.assertEqual(res.rail_code, "CARD_INT")
        self.assertFalse(res.rail_assumption)
        self.assertEqual(res.contractual_net_vnd, 97200)

    def test_missing_contract_returns_unknown_and_records_quarantine(self) -> None:
        order = make_order("ORD-NOC")
        payment = make_payment("PAY-NOC", order=order, provider_code="MOMO", method_code="EWALLET", fee_vnd=1000)
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=())
        res = PayoutEngine(dataset, AS_OF).compute("ORD-NOC")
        self.assertTrue(res.captured)
        self.assertEqual(res.capture_source, "contract_unknown")
        self.assertIsNone(res.contract_id)
        self.assertIsNone(res.processing_fee_vnd)
        self.assertIsNone(res.contractual_net_vnd)
        self.assertIsNone(res.expected_payout_date)
        self.assertTrue(dataset.quarantine.is_blocking)
        self.assertEqual(dataset.quarantine.by_table().get("merchant_provider_contracts"), 1)

    def test_marketplace_bps_uses_correct_bases(self) -> None:
        order = make_order(
            "ORD-MKT",
            channel_code="SHOPEE",
            gmv_vnd=500000,
            discount_merchant_vnd=50000,  # seller_basis = 450,000
            discount_platform_vnd=30000,
            shipping_customer_vnd=20000,  # customer_payable = 440,000
            shipping_merchant_vnd=10000,
        )
        payment = make_payment("PAY-MKT", order=order, provider_code="SHOPEE", method_code="ESCROW", fee_vnd=0)
        contract = make_contract(
            "CTR-MKT",
            provider_code="SHOPEE",
            method_code="ESCROW",
            percent_bps=100,        # 1% of 440,000 = 4,400
            payment_fee_bps=200,    # 2% of 440,000 = 8,800 -> processing = 13,200
            commission_bps=500,     # 5% of 450,000 = 22,500
            withholding_bps=150,    # 1.5% of 450,000 = 6,750
        )
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=(contract,))
        res = PayoutEngine(dataset, AS_OF).compute("ORD-MKT")
        self.assertEqual(res.seller_basis_vnd, 450000)
        self.assertEqual(res.customer_payable_vnd, 440000)
        self.assertEqual(res.processing_fee_vnd, 13200)
        self.assertEqual(res.commission_vnd, 22500)
        self.assertEqual(res.withholding_vnd, 6750)
        # contractual_net = 450,000 + 30,000 + 20,000 - 13,200 - 22,500 - 6,750 - 10,000 = 447,550
        self.assertEqual(res.contractual_net_vnd, 447550)

    def test_cod_collected_by_carrier_shipment_only_is_captured(self) -> None:
        order = make_order("ORD-COD-S", channel_code="WEB", gmv_vnd=200000, order_time=datetime(2026, 11, 10, 10, 0, tzinfo=TZ))
        cod = CodShipment("SHP-1", "ORD-COD-S", "MCH-T1", "GHN", 200000, 10000, date(2026, 11, 19), "collected_by_carrier", None)
        contract = make_contract("CTR-COD", provider_code="GHN", method_code="COD", percent_bps=0, fixed_fee_vnd=10000, sla_business_days=7)
        dataset = make_dataset(orders=(order,), cod=(cod,), contracts=(contract,))
        res = PayoutEngine(dataset, AS_OF).compute("ORD-COD-S")
        self.assertTrue(res.captured)
        self.assertEqual(res.capture_source, "cod_collected")
        self.assertTrue(res.overdue)
        self.assertEqual(res.contractual_net_vnd, 190000)

    def test_contract_selection_uses_order_date_not_completion_date(self) -> None:
        order = make_order("ORD-MID", order_time=datetime(2026, 10, 14, 23, 55, tzinfo=TZ))
        payment = make_payment(
            "PAY-MID",
            order=order,
            provider_code="MOMO",
            method_code="EWALLET",
            fee_vnd=1100,
            completed_at=datetime(2026, 10, 15, 0, 5, tzinfo=TZ),
        )
        old_c = make_contract("CTR-OLD", provider_code="MOMO", method_code="EWALLET", effective_to=date(2026, 10, 14), percent_bps=110)
        new_c = make_contract("CTR-NEW", provider_code="MOMO", method_code="EWALLET", effective_from=date(2026, 10, 15), percent_bps=150)
        dataset = make_dataset(orders=(order,), payments=(payment,), contracts=(old_c, new_c))
        res = PayoutEngine(dataset, AS_OF).compute("ORD-MID")
        self.assertEqual(res.contract_id, "CTR-OLD")
        self.assertEqual(res.contractual_net_vnd, 98900)


if __name__ == "__main__":
    unittest.main()
