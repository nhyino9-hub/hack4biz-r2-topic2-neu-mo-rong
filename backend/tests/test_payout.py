from __future__ import annotations

import unittest
from datetime import date, datetime
from zoneinfo import ZoneInfo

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

TZ = ZoneInfo("Asia/Ho_Chi_Minh")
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
    fee_vnd: int = 880,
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
        net_vnd=amount_vnd - fee_vnd,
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


if __name__ == "__main__":
    unittest.main()
