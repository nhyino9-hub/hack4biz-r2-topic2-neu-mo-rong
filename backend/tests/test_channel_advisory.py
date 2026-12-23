"""Domain unit tests and API tests for merchant channel advisory."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Config, load_timezone
from app.container import build_container
from app.domain.channel_advisory import (
    CRITERION_ORDER,
    CRITERION_WEIGHTS,
    VPBANK_SMARTPOS_WAIVER_MONTHLY_VND,
    ChannelFlowAggregate,
    build_channel_advisory,
)
from app.domain.models import (
    Contract,
    Dataset,
    Merchant,
    Payment,
    SalesOrder,
)
from app.ingest.quarantine import QuarantineReport
from app.main import create_app
from app.pipeline import run_pipeline

from pipeline_support import get_pipeline

TZ = load_timezone("Asia/Ho_Chi_Minh")
AS_OF = date(2026, 12, 2)


def _contract(
    contract_id: str,
    merchant_id: str,
    rail_code: str,
    provider_code: str,
    method_code: str,
    *,
    effective_from: date = date(2026, 1, 1),
    effective_to: date | None = None,
    percent_bps: int = 100,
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


class ChannelAdvisoryDomainTests(unittest.TestCase):
    def test_weights_sum_to_100(self) -> None:
        self.assertEqual(set(CRITERION_WEIGHTS), set(CRITERION_ORDER))
        self.assertEqual(sum(CRITERION_WEIGHTS.values()), 100)
        self.assertEqual(
            CRITERION_WEIGHTS,
            {
                "fee_vs_contract": 15,
                "effective_fee": 15,
                "settlement_speed": 20,
                "match_rate": 20,
                "money_at_risk": 15,
                "ageing": 5,
                "concentration": 10,
            },
        )

    def test_excludes_cash_flows(self) -> None:
        flows = [
            ChannelFlowAggregate("POS", "CASH", "CASH", 10, 10, 0, 0, 1_000_000),
            ChannelFlowAggregate(
                "POS",
                "VIETQR",
                "VIETQR",
                5,
                5,
                0,
                0,
                2_000_000,
            ),
        ]
        contracts = [_contract("C1", "MCH-1", "VIETQR", "VIETQR", "VIETQR", percent_bps=0)]
        result = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=flows,
            contracts=contracts,
        )
        self.assertEqual(len(result["flows"]), 1)
        self.assertEqual(result["flows"][0]["provider_code"], "VIETQR")

    def test_missing_criterion_omitted_from_weighted_average(self) -> None:
        # No order has a known fee -> effective_fee must be None & listed, never a perfect 0%.
        flow = ChannelFlowAggregate(
            channel_code="WEB",
            provider_code="VNPAY",
            method_code="QR_GATEWAY",
            orders=10,
            matched_orders=10,
            in_transit_orders=0,
            exception_orders=0,
            customer_payable_vnd=10_000_000,
            fee_base_vnd=0,
        )
        contracts = [
            _contract("C1", "MCH-1", "VNPAY", "VNPAY", "QR_GATEWAY", percent_bps=88)
        ]
        result = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=[flow],
            contracts=contracts,
        )
        item = result["flows"][0]
        self.assertIsNone(item["criteria"]["effective_fee"])
        self.assertEqual(item["missing_criteria"], ["effective_fee"])

        # Recompute weighted average strictly over the 6 non-null criteria (weight sum = 85).
        present = {
            k: v for k, v in item["criteria"].items() if v is not None
        }
        expected_weight = sum(CRITERION_WEIGHTS[k] for k in present)
        self.assertEqual(expected_weight, 85)
        expected_score = (
            sum(present[k] * CRITERION_WEIGHTS[k] for k in present)
            + expected_weight // 2
        ) // expected_weight
        self.assertEqual(item["score"], expected_score)

        # Missing dataset contracts degrades cleanly to missing evidence.
        no_contract = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=[flow],
            contracts=[],
        )
        nc_item = no_contract["flows"][0]
        self.assertFalse(no_contract["contracts_loaded"])
        self.assertIsNone(nc_item["criteria"]["fee_vs_contract"])
        self.assertIn("fee_vs_contract", nc_item["missing_criteria"])
        self.assertEqual(nc_item["verdict"], "keep")
        self.assertEqual(nc_item["reason_code"], "KEEP_MISSING_CONTRACT_EVIDENCE")

    def test_in_transit_not_counted_as_matched_or_failure(self) -> None:
        # 5 orders: 2 matched, 2 in-transit, 1 exception -> resolved=3, match_rate = round(2/3*100) = 67.
        flow = ChannelFlowAggregate(
            channel_code="WEB",
            provider_code="VNPAY",
            method_code="QR_GATEWAY",
            orders=5,
            matched_orders=2,
            in_transit_orders=2,
            exception_orders=1,
            customer_payable_vnd=5_000_000,
            processing_fee_vnd=44_000,
        )
        contracts = [
            _contract("C1", "MCH-1", "VNPAY", "VNPAY", "QR_GATEWAY", percent_bps=88)
        ]
        res = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=[flow],
            contracts=contracts,
        )
        item = res["flows"][0]
        self.assertEqual(item["resolved_orders"], 3)
        self.assertEqual(item["criteria"]["match_rate"], 67)

        # All orders in-transit -> match_rate, fee_vs_contract, money_at_risk, ageing all None.
        all_transit = ChannelFlowAggregate(
            channel_code="WEB",
            provider_code="VNPAY",
            method_code="QR_GATEWAY",
            orders=4,
            matched_orders=0,
            in_transit_orders=4,
            exception_orders=0,
            customer_payable_vnd=4_000_000,
            processing_fee_vnd=35_200,
        )
        res_transit = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=[all_transit],
            contracts=contracts,
        )
        t_item = res_transit["flows"][0]
        self.assertIsNone(t_item["criteria"]["match_rate"])
        self.assertIsNone(t_item["criteria"]["money_at_risk"])
        self.assertIn("match_rate", t_item["missing_criteria"])
        self.assertEqual(t_item["verdict"], "keep")
        self.assertTrue(t_item["evidence_thin"])

    def test_thin_evidence_keeps_even_when_alternative_scores_higher(self) -> None:
        weak_momo = ChannelFlowAggregate(
            channel_code="WEB",
            provider_code="MOMO",
            method_code="EWALLET",
            orders=2,  # < 3 orders -> thin evidence!
            matched_orders=0,
            in_transit_orders=0,
            exception_orders=2,
            customer_payable_vnd=2_000_000,
            processing_fee_vnd=30_000,
            fee_overcharge_orders=2,
            late_or_hold_orders=2,
            at_risk_exposure_vnd=500_000,
            positive_overdue_exposure_vnd=500_000,
            ageing_gt_30_vnd=500_000,
        )
        strong_zalo = ChannelFlowAggregate(
            channel_code="WEB",
            provider_code="ZALOPAY",
            method_code="EWALLET",
            orders=10,
            matched_orders=10,
            in_transit_orders=0,
            exception_orders=0,
            customer_payable_vnd=10_000_000,
            processing_fee_vnd=120_000,
        )
        contracts = [
            _contract("C1", "MCH-1", "MOMO", "MOMO", "EWALLET", percent_bps=150),
            _contract("C2", "MCH-1", "ZALOPAY", "ZALOPAY", "EWALLET", percent_bps=120),
        ]
        res = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=[weak_momo, strong_zalo],
            contracts=contracts,
        )
        by_prov = {f["provider_code"]: f for f in res["flows"]}
        self.assertEqual(by_prov["MOMO"]["verdict"], "keep")
        self.assertTrue(by_prov["MOMO"]["evidence_thin"])
        self.assertEqual(by_prov["MOMO"]["reason_code"], "KEEP_THIN_EVIDENCE")

    def test_switch_provider_when_gap_meets_p14_and_both_sides_have_3_orders(self) -> None:
        weak_momo = ChannelFlowAggregate(
            channel_code="WEB",
            provider_code="MOMO",
            method_code="EWALLET",
            orders=6,
            matched_orders=2,
            in_transit_orders=0,
            exception_orders=4,
            customer_payable_vnd=6_000_000,
            processing_fee_vnd=90_000,
            fee_overcharge_orders=3,
            late_or_hold_orders=2,
            at_risk_exposure_vnd=1_000_000,
            positive_overdue_exposure_vnd=1_000_000,
            ageing_15_30_vnd=1_000_000,
        )
        strong_zalo = ChannelFlowAggregate(
            channel_code="WEB",
            provider_code="ZALOPAY",
            method_code="EWALLET",
            orders=6,
            matched_orders=6,
            in_transit_orders=0,
            exception_orders=0,
            customer_payable_vnd=6_000_000,
            processing_fee_vnd=72_000,
        )
        contracts = [
            _contract("C1", "MCH-1", "MOMO", "MOMO", "EWALLET", percent_bps=150),
            _contract("C2", "MCH-1", "ZALOPAY", "ZALOPAY", "EWALLET", percent_bps=120),
        ]
        res = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=[weak_momo, strong_zalo],
            contracts=contracts,
        )
        by_prov = {f["provider_code"]: f for f in res["flows"]}
        self.assertEqual(by_prov["MOMO"]["verdict"], "switch_provider")
        self.assertEqual(by_prov["MOMO"]["suggested_provider_code"], "ZALOPAY")
        self.assertGreaterEqual(by_prov["MOMO"]["score_gap"], 10)
        self.assertEqual(by_prov["ZALOPAY"]["verdict"], "keep")
        # Non-keep flow must be sorted first!
        self.assertEqual(res["flows"][0]["provider_code"], "MOMO")

    def test_fee_change_detected_for_same_rail_only(self) -> None:
        flows = [
            ChannelFlowAggregate(
                "WEB", "MOMO", "EWALLET", 5, 5, 0, 0, 5_000_000, processing_fee_vnd=65_000
            ),
            ChannelFlowAggregate(
                "WEB", "ONEPAY", "CARD", 5, 5, 0, 0, 5_000_000, processing_fee_vnd=88_000
            ),
        ]
        contracts = [
            _contract(
                "CTR-1",
                "MCH-018",
                "MOMO",
                "MOMO",
                "EWALLET",
                effective_from=date(2026, 1, 1),
                effective_to=date(2026, 10, 14),
                percent_bps=110,
            ),
            _contract(
                "CTR-2",
                "MCH-018",
                "MOMO",
                "MOMO",
                "EWALLET",
                effective_from=date(2026, 10, 15),
                effective_to=None,
                percent_bps=150,
            ),
            _contract("CTR-3", "MCH-018", "CARD_DOM", "ONEPAY", "CARD", percent_bps=176, sla_business_days=2),
            _contract("CTR-4", "MCH-018", "CARD_INT", "ONEPAY", "CARD", percent_bps=275, sla_business_days=2),
        ]
        res = build_channel_advisory(
            merchant_id="MCH-018",
            as_of_date=AS_OF,
            flows=flows,
            contracts=contracts,
        )
        by_prov = {f["provider_code"]: f for f in res["flows"]}
        self.assertEqual(
            by_prov["MOMO"]["fee_change"],
            {
                "rail_code": "MOMO",
                "old_bps": 110,
                "new_bps": 150,
                "effective_date": "2026-10-15",
            },
        )
        self.assertIsNone(by_prov["ONEPAY"]["fee_change"])
        # Fee-change flow is prioritized ahead of plain keep flow.
        self.assertEqual(res["flows"][0]["provider_code"], "MOMO")

    def test_counter_terminal_rule_below_and_above_waiver_threshold(self) -> None:
        contracts = [
            _contract("CTR-1", "MCH-018", "CARD_DOM", "ONEPAY", "CARD", percent_bps=176, sla_business_days=2)
        ]
        # 45M over 90 days -> 15M/month (< 60M waiver threshold) -> advise against rental.
        low_vol = ChannelFlowAggregate(
            "POS", "ONEPAY", "CARD", 15, 15, 0, 0, 45_000_000, processing_fee_vnd=792_000
        )
        res_low = build_channel_advisory(
            merchant_id="MCH-018",
            as_of_date=AS_OF,
            flows=[low_vol],
            contracts=contracts,
            observation_days=90,
        )
        rule_low = res_low["flows"][0]["terminal_rule"]
        self.assertIsNotNone(rule_low)
        self.assertTrue(rule_low["advise_against_rental"])
        self.assertEqual(rule_low["avg_monthly_volume_vnd"], 15_000_000)
        self.assertEqual(rule_low["waiver_threshold_vnd"], VPBANK_SMARTPOS_WAIVER_MONTHLY_VND)

        # 210M over 90 days -> 70M/month (>= 60M waiver threshold) -> rental waived.
        high_vol = ChannelFlowAggregate(
            "POS", "ONEPAY", "CARD", 40, 40, 0, 0, 210_000_000, processing_fee_vnd=3_696_000
        )
        res_high = build_channel_advisory(
            merchant_id="MCH-018",
            as_of_date=AS_OF,
            flows=[high_vol],
            contracts=contracts,
            observation_days=90,
        )
        rule_high = res_high["flows"][0]["terminal_rule"]
        self.assertIsNotNone(rule_high)
        self.assertFalse(rule_high["advise_against_rental"])
        self.assertEqual(rule_high["avg_monthly_volume_vnd"], 70_000_000)

    def _single(self, flow: ChannelFlowAggregate, *contracts: Contract) -> dict:
        return build_channel_advisory(
            merchant_id="MCH-1", as_of_date=AS_OF, flows=[flow], contracts=contracts
        )["flows"][0]

    def test_card_comparison_uses_domestic_cards_only(self) -> None:
        cards = (
            _contract("D", "MCH-1", "CARD_DOM", "ONEPAY", "CARD", percent_bps=176),
            _contract("I", "MCH-1", "CARD_INT", "ONEPAY", "CARD", percent_bps=275),
        )
        mixed = self._single(
            ChannelFlowAggregate("WEB", "ONEPAY", "CARD", 4, 4, 0, 0, 2_738_000, processing_fee_vnd=64_723,
                                 domestic_card_orders=2, domestic_card_payable_vnd=1_068_000,
                                 domestic_card_fee_vnd=18_797, other_card_orders=2),
            *cards,
        )
        self.assertEqual(mixed["vpbank_alternative"]["vpbank_estimated_bps"], 98)  # 0.7% + 2 x 1,500 on 1,068,000
        self.assertTrue(mixed["vpbank_alternative"]["domestic_cards_only"])
        self.assertEqual((mixed["current_contract_bps"], mixed["current_contract_max_bps"]), (176, 275))
        foreign = self._single(
            ChannelFlowAggregate("WEB", "ONEPAY", "CARD", 4, 4, 0, 0, 1_000_000, processing_fee_vnd=27_500, other_card_orders=4),
            *cards,
        )
        self.assertEqual(foreign["vpbank_alternative"]["fee_comparison_code"], "NEEDS_VPBANK_CONFIRMATION")

    def test_dynamic_qr_needs_an_actual_unmatched_transfer(self) -> None:
        contract = _contract("V", "MCH-1", "VIETQR", "VIETQR", "VIETQR", percent_bps=0)
        other_issue = ChannelFlowAggregate("POS", "VIETQR", "VIETQR", 5, 3, 0, 2, 1_000_000)
        self.assertEqual(self._single(other_issue, contract)["verdict"], "keep")
        unmatched = ChannelFlowAggregate("POS", "VIETQR", "VIETQR", 5, 3, 0, 2, 1_000_000, transfer_unmatched_orders=1)
        self.assertEqual(self._single(unmatched, contract)["verdict"], "add_channel")

    def test_bookkeeping_errors_do_not_lower_provider_match_rate(self) -> None:
        flow = ChannelFlowAggregate("POS", "MOMO", "EWALLET", 5, 3, 0, 2, 1_000_000, bookkeeping_only_orders=2)
        self.assertEqual(self._single(flow, _contract("M", "MCH-1", "MOMO", "MOMO", "EWALLET"))["criteria"]["match_rate"], 100)

    def test_all_in_transit_has_its_own_reason(self) -> None:
        flow = ChannelFlowAggregate("WEB", "MOMO", "EWALLET", 5, 0, 5, 0, 1_000_000)
        self.assertEqual(self._single(flow, _contract("M", "MCH-1", "MOMO", "MOMO", "EWALLET"))["reason_code"], "KEEP_ALL_IN_TRANSIT")

    def test_another_marketplace_is_not_an_alternative_provider(self) -> None:
        flows = [
            ChannelFlowAggregate(name, name, "ESCROW", 10, 10, 0, 0, 10_000_000, processing_fee_vnd=1_000_000)
            for name in ("SHOPEE", "TIKTOK")
        ]
        contracts = [_contract(n, "MCH-1", n, n, "ESCROW", commission_bps=1_000) for n in ("SHOPEE", "TIKTOK")]
        result = build_channel_advisory(merchant_id="MCH-1", as_of_date=AS_OF, flows=flows, contracts=contracts)
        for item in result["flows"]:
            self.assertEqual(item["reason_code"], "KEEP_NO_CONTRACT_ALTERNATIVE")
            self.assertFalse(item["evidence_thin"])

    def test_vpbank_dearer_case_and_no_direct_replacement_flows(self) -> None:
        flows = [
            # VietQR sandbox contract is 0 bps; VPBank MerchantQR published fee is 30 bps (0.3%) -> VPBank costs more!
            ChannelFlowAggregate(
                "POS", "VIETQR", "VIETQR", 10, 10, 0, 0, 10_000_000, processing_fee_vnd=0
            ),
            # COD & Marketplace: no direct VPBank replacement.
            ChannelFlowAggregate(
                "WEB", "JNT", "COD", 6, 5, 0, 1, 6_000_000, processing_fee_vnd=156_000
            ),
            ChannelFlowAggregate(
                "SHOPEE", "SHOPEE", "ESCROW", 10, 10, 0, 0, 10_000_000, processing_fee_vnd=150_000, commission_vnd=850_000
            ),
        ]
        contracts = [
            _contract("C1", "MCH-1", "VIETQR", "VIETQR", "VIETQR", percent_bps=0),
            _contract("C2", "MCH-1", "COD", "JNT", "COD", percent_bps=150, fixed_fee_vnd=11_000, sla_business_days=7),
            _contract("C3", "MCH-1", "SHOPEE", "SHOPEE", "ESCROW", percent_bps=0, commission_bps=850, payment_fee_bps=150, sla_business_days=2),
        ]
        res = build_channel_advisory(
            merchant_id="MCH-1",
            as_of_date=AS_OF,
            flows=flows,
            contracts=contracts,
        )
        by_prov = {f["provider_code"]: f for f in res["flows"]}

        qr_vpb = by_prov["VIETQR"]["vpbank_alternative"]
        self.assertEqual(qr_vpb["service"], "MerchantQR")
        self.assertEqual(qr_vpb["published_fee_bps"], 30)
        self.assertTrue(qr_vpb["vpbank_costs_more"])
        self.assertEqual(qr_vpb["fee_comparison_code"], "VPBANK_COSTS_MORE")
        self.assertEqual(qr_vpb["settlement_sla_code"], "NEEDS_VPBANK_CONFIRMATION")
        self.assertEqual(qr_vpb["better_choice_code"], "BETTER_IF_DYNAMIC_QR_SAVES_RECON_TIME")

        cod_vpb = by_prov["JNT"]["vpbank_alternative"]
        self.assertFalse(cod_vpb["direct_replacement"])
        self.assertEqual(cod_vpb["mapping_code"], "COD_PREPAY_ALTERNATIVE")

        shp_vpb = by_prov["SHOPEE"]["vpbank_alternative"]
        self.assertEqual(shp_vpb["service"], "EcomPay")
        self.assertFalse(shp_vpb["direct_replacement"])
        self.assertEqual(shp_vpb["mapping_code"], "MARKETPLACE_NO_DIRECT_REPLACEMENT")


def _build_api_test_dataset() -> Dataset:
    def _order(oid: str, mid: str, ch: str, amount: int, day: int) -> SalesOrder:
        return SalesOrder(
            order_id=oid,
            merchant_id=mid,
            channel_code=ch,
            channel_order_ref=f"REF-{oid}",
            order_time=datetime(2026, 10, day, 10, 0, tzinfo=TZ),
            fulfillment_status="delivered",
            promise_deliver_by=None,
            delivered_at=None,
            cancelled_at=None,
            oms_payment_status="paid",
            oms_settlement_status="",
            oms_paid_amount_vnd=amount,
            gmv_vnd=amount,
            discount_merchant_vnd=0,
            discount_platform_vnd=0,
            shipping_customer_vnd=0,
            shipping_merchant_vnd=0,
            seller_basis_vnd=amount,
            customer_payable_vnd=amount,
            vat_rate_bps=0,
        )

    orders = {
        "ORD-18-1": _order("ORD-18-1", "MCH-018", "WEB", 500_000, 16),
        "ORD-18-2": _order("ORD-18-2", "MCH-018", "POS", 1_000_000, 18),
        "ORD-18-3": _order("ORD-18-3", "MCH-018", "POS", 200_000, 19),
        "ORD-11-1": _order("ORD-11-1", "MCH-011", "WEB", 800_000, 20),
    }
    payments = (
        Payment("PAY-1", "MCH-018", "ORD-18-1", "WEB", "MOMO", "EWALLET", "T1", "REF-ORD-18-1", orders["ORD-18-1"].order_time, orders["ORD-18-1"].order_time, "success", 500_000, 7_500, 492_500, ""),
        Payment("PAY-2", "MCH-018", "ORD-18-2", "POS", "ONEPAY", "CARD", "T2", "REF-ORD-18-2", orders["ORD-18-2"].order_time, orders["ORD-18-2"].order_time, "success", 1_000_000, 17_600, 982_400, ""),
        Payment("PAY-3", "MCH-018", "ORD-18-3", "POS", "CASH", "CASH", "T3", "REF-ORD-18-3", orders["ORD-18-3"].order_time, orders["ORD-18-3"].order_time, "success", 200_000, 0, 200_000, ""),
        Payment("PAY-4", "MCH-011", "ORD-11-1", "WEB", "MOMO", "EWALLET", "T4", "REF-ORD-11-1", orders["ORD-11-1"].order_time, orders["ORD-11-1"].order_time, "success", 800_000, 12_000, 788_000, ""),
    )
    contracts = (
        _contract("CTR-1", "MCH-018", "MOMO", "MOMO", "EWALLET", effective_from=date(2026, 1, 1), effective_to=date(2026, 10, 14), percent_bps=110),
        _contract("CTR-2", "MCH-018", "MOMO", "MOMO", "EWALLET", effective_from=date(2026, 10, 15), effective_to=None, percent_bps=150),
        _contract("CTR-3", "MCH-018", "CARD_DOM", "ONEPAY", "CARD", percent_bps=176, sla_business_days=2),
        _contract("CTR-4", "MCH-018", "CASH", "CASH", "CASH", percent_bps=0, sla_business_days=0, cutoff_hour=24),
        _contract("CTR-5", "MCH-011", "MOMO", "MOMO", "EWALLET", effective_from=date(2026, 1, 1), effective_to=date(2026, 10, 14), percent_bps=110),
        _contract("CTR-6", "MCH-011", "MOMO", "MOMO", "EWALLET", effective_from=date(2026, 10, 15), effective_to=None, percent_bps=150),
    )
    return Dataset(
        counts={"sales_orders": len(orders)},
        tables={"bank_statement": ()},
        merchants={
            "MCH-018": Merchant("MCH-018", "Tiệm Mẫu 18", "household", ("POS", "WEB"), True),
            "MCH-011": Merchant("MCH-011", "Denim Dust", "company", ("WEB",), True),
        },
        orders=orders,
        payments=payments,
        cod_shipments={},
        settlements={},
        settlement_lines=(),
        contracts=contracts,
        sla_policies={},
        practice=(),
        quarantine=QuarantineReport(),
    )


def _write_contracts_csv(dataset_dir: Path, contracts: tuple[Contract, ...]) -> None:
    ref_dir = dataset_dir / "reference"
    ref_dir.mkdir(parents=True, exist_ok=True)
    header = (
        "contract_id,merchant_id,rail_code,provider_code,method_code,"
        "effective_from,effective_to,percent_bps,fixed_fee_vnd,commission_bps,"
        "payment_fee_bps,withholding_bps,sla_business_days,cutoff_hour,notes\n"
    )
    lines = [header]
    for c in contracts:
        lines.append(
            f"{c.contract_id},{c.merchant_id},{c.rail_code},{c.provider_code},"
            f"{c.method_code},{c.effective_from.isoformat()},"
            f"{c.effective_to.isoformat() if c.effective_to else ''},"
            f"{c.percent_bps},{c.fixed_fee_vnd},{c.commission_bps},"
            f"{c.payment_fee_bps},{c.withholding_bps},{c.sla_business_days},"
            f"{c.cutoff_hour},synthetic\n"
        )
    (ref_dir / "merchant_provider_contracts.csv").write_text(
        "".join(lines), encoding="utf-8"
    )


class ChannelAdvisoryApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self._tmp.name)
        self.db_path = self.tmp_dir / "reconciliation.sqlite"
        ds = _build_api_test_dataset()
        _write_contracts_csv(self.tmp_dir, ds.contracts)
        self.cfg = Config(
            self.tmp_dir,
            self.db_path,
            AS_OF,
            TZ,
            auth_secret="channel-advisory-test-secret",
            auth_demo_enabled=True,
        )
        run_pipeline(self.cfg, dataset=ds, persist=True)
        self.client = TestClient(create_app(container=build_container(self.cfg)))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_401_without_session_and_403_for_rm_without_consent(self) -> None:
        # Unauthenticated -> 401
        self.assertEqual(
            self.client.get("/api/merchants/MCH-018/channel-advisory").status_code,
            401,
        )

        # RM without vpbank_sharing -> 403
        rm_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "rm_vpbank", "merchant_ids": ["MCH-018"]},
        ).json()["session_token"]
        rm_headers = {"X-Session-Token": rm_token}
        self.assertEqual(
            self.client.get(
                "/api/merchants/MCH-018/channel-advisory", headers=rm_headers
            ).status_code,
            403,
        )

        # Owner grants only ai_explanation -> RM still 403
        owner_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-018"]},
        ).json()["session_token"]
        owner_headers = {"X-Session-Token": owner_token}
        self.client.post(
            "/api/merchants/MCH-018/consent",
            headers=owner_headers,
            json={"purpose": "ai_explanation", "granted": True},
        )
        self.assertEqual(
            self.client.get(
                "/api/merchants/MCH-018/channel-advisory", headers=rm_headers
            ).status_code,
            403,
        )

        # Owner grants vpbank_sharing -> RM gets 200
        self.client.post(
            "/api/merchants/MCH-018/consent",
            headers=owner_headers,
            json={"purpose": "vpbank_sharing", "granted": True},
        )
        rm_ok = self.client.get(
            "/api/merchants/MCH-018/channel-advisory", headers=rm_headers
        )
        self.assertEqual(rm_ok.status_code, 200)

    def test_200_for_mch_018_and_mch_011_with_fee_change_terminal_rule_and_no_order_ids(self) -> None:
        owner_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-018", "MCH-011"]},
        ).json()["session_token"]
        headers = {"X-Session-Token": owner_token}

        res18 = self.client.get("/api/merchants/MCH-018/channel-advisory", headers=headers)
        self.assertEqual(res18.status_code, 200)
        body18 = res18.json()
        self.assertTrue(body18["contracts_loaded"])
        self.assertEqual(sum(body18["weights"].values()), 100)
        # CASH flow excluded -> only MOMO and ONEPAY remain
        providers18 = {f["provider_code"] for f in body18["flows"]}
        self.assertEqual(providers18, {"MOMO", "ONEPAY"})
        momo18 = next(f for f in body18["flows"] if f["provider_code"] == "MOMO")
        self.assertEqual(momo18["fee_change"]["old_bps"], 110)
        self.assertEqual(momo18["fee_change"]["new_bps"], 150)
        self.assertEqual(momo18["fee_change"]["effective_date"], "2026-10-15")
        card18 = next(f for f in body18["flows"] if f["provider_code"] == "ONEPAY")
        self.assertTrue(card18["terminal_rule"]["advise_against_rental"])
        # Aggregates only: no order_id anywhere in payload
        self.assertNotIn("ORD-18-1", json.dumps(body18))

        res11 = self.client.get("/api/merchants/MCH-011/channel-advisory", headers=headers)
        self.assertEqual(res11.status_code, 200)
        body11 = res11.json()
        momo11 = next(f for f in body11["flows"] if f["provider_code"] == "MOMO")
        self.assertEqual(momo11["fee_change"]["old_bps"], 110)
        self.assertEqual(momo11["fee_change"]["new_bps"], 150)
        self.assertEqual(momo11["fee_change"]["effective_date"], "2026-10-15")
        self.assertNotIn("ORD-11-1", json.dumps(body11))

    def test_degrades_gracefully_when_contracts_csv_is_absent(self) -> None:
        empty_dataset_dir = self.tmp_dir / "absent_dataset"
        cfg_no_csv = Config(
            empty_dataset_dir,
            self.db_path,
            AS_OF,
            TZ,
            auth_secret="channel-advisory-test-secret",
            auth_demo_enabled=True,
        )
        client = TestClient(create_app(container=build_container(cfg_no_csv)))
        token = client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-018"]},
        ).json()["session_token"]
        res = client.get(
            "/api/merchants/MCH-018/channel-advisory",
            headers={"X-Session-Token": token},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertFalse(body["contracts_loaded"])
        self.assertTrue(body["flows"])
        for flow in body["flows"]:
            self.assertIn("fee_vs_contract", flow["missing_criteria"])
            self.assertIsNone(flow["fee_change"])


class ChannelAdvisoryPipelineIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.outcome = get_pipeline()
        cls.client = TestClient(
            create_app(container=build_container(cls.outcome.config))
        )

    def test_real_dataset_200_for_mch_018_and_mch_011(self) -> None:
        token = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-018", "MCH-011"]},
        ).json()["session_token"]
        headers = {"X-Session-Token": token}

        for mid in ("MCH-018", "MCH-011"):
            with self.subTest(merchant_id=mid):
                res = self.client.get(
                    f"/api/merchants/{mid}/channel-advisory", headers=headers
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["merchant_id"], mid)
                self.assertTrue(body["contracts_loaded"])
                self.assertTrue(body["flows"])
                self.assertTrue(
                    all(f["method_code"] != "CASH" for f in body["flows"])
                )
                momo_flows = [f for f in body["flows"] if f["provider_code"] == "MOMO"]
                self.assertTrue(momo_flows)
                for mf in momo_flows:
                    self.assertEqual(
                        mf["fee_change"],
                        {
                            "rail_code": "MOMO",
                            "old_bps": 110,
                            "new_bps": 150,
                            "effective_date": "2026-10-15",
                        },
                    )
                for flow in body["flows"]:
                    if flow["verdict"] in ("keep", "switch_provider", "add_channel"):
                        self.assertIsNotNone(flow["vpbank_alternative"])
                self.assertNotIn("ORD-", json.dumps(body))


if __name__ == "__main__":
    unittest.main()
