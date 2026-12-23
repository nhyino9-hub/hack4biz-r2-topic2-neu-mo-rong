"""Pure merchant payment-channel scoring, verdict, and VPBank alternative rules.

ZERO I/O, ZERO framework imports, pure integer VND and basis-point math.
Published VPBank fee constants are copied verbatim from
``ai/app/infrastructure/knowledge/vpbank_official_2026_08.json`` (effective 2026-08-01, excl. VAT).
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any, Literal

from app.domain.models import Contract
from app.domain.money import bps_fee

# BRD 11.1 / P-13 weights (must sum to 100).
CRITERION_ORDER: tuple[str, ...] = (
    "fee_vs_contract",
    "effective_fee",
    "settlement_speed",
    "match_rate",
    "money_at_risk",
    "ageing",
    "concentration",
)

CRITERION_WEIGHTS: dict[str, int] = {
    "fee_vs_contract": 15,
    "effective_fee": 15,
    "settlement_speed": 20,
    "match_rate": 20,
    "money_at_risk": 15,
    "ageing": 5,
    "concentration": 10,
}

# BRD 11.1 / P-14 minimum score gap (on 0-100 scale) and minimum orders per side.
P14_MIN_SCORE_DIFF = 10
MIN_COMPARISON_ORDERS = 3
DROP_MAX_SCORE = 49
DROP_MIN_AT_RISK_BPS = 1_500  # 15% of flow gross value at risk

# Published VPBank merchant acquiring fee schedule constants.
# Source: ai/app/infrastructure/knowledge/vpbank_official_2026_08.json
# Document: VPBank — Biểu phí dịch vụ chấp nhận thanh toán (effective 2026-08-01, excl. VAT)
VPBANK_SCHEDULE_EFFECTIVE_DATE = "2026-08-01"
VPBANK_SCHEDULE_EXCL_VAT = True

VPBANK_MERCHANTQR_VIETQR_PAY_BPS = 30          # 0.3%
VPBANK_MERCHANTQR_VIETQR_GLOBAL_BPS = 60       # 0.6%
VPBANK_ECOMPAY_DOM_CARD_BPS = 70               # 0.7%
VPBANK_ECOMPAY_DOM_CARD_FIXED_VND = 1_500      # 1,500 VND / txn
VPBANK_POS_DOM_DEBIT_BPS = 70                  # 0.7%
VPBANK_POS_3G_MONTHLY_VND = 160_000            # 160,000 VND / month
VPBANK_SMARTPOS_MONTHLY_VND = 200_000          # 200,000 VND / month
VPBANK_SMARTPOS_WAIVER_MONTHLY_VND = 60_000_000  # waived if >= 60,000,000 VND / month
VPBANK_SOFTPOS_MONTHLY_VND = 50_000            # 50,000 VND / month
VPBANK_SOFTPOS_WAIVER_MONTHLY_VND = 100_000_000  # waived if >= 100,000,000 VND / month

MARKETPLACE_CHANNELS = frozenset(
    {"SHOPEE", "TIKTOK", "LAZADA", "GRAB", "SFOOD", "TIKI", "SENDO"}
)
COD_PROVIDERS = frozenset({"GHN", "GHTK", "JNT", "VTP", "VIETTELPOST"})
COUNTER_CHANNELS = frozenset({"POS", "STORE", "COUNTER", "OFFLINE"})
VPBANK_PROVIDERS = frozenset(
    {"VPBANK", "VPB", "MERCHANTQR", "ECOMPAY", "SMARTPOS", "SOFTPOS"}
)

Verdict = Literal["keep", "switch_provider", "add_channel", "drop_channel"]


@dataclass(frozen=True)
class ChannelFlowAggregate:
    """Aggregated non-PII metrics for one (channel_code, provider_code, method_code) flow."""

    channel_code: str
    provider_code: str
    method_code: str
    orders: int
    matched_orders: int
    in_transit_orders: int
    exception_orders: int
    customer_payable_vnd: int
    processing_fee_vnd: int = 0
    commission_vnd: int = 0
    withholding_vnd: int = 0
    fee_overcharge_orders: int = 0
    late_or_hold_orders: int = 0
    transfer_unmatched_orders: int = 0
    at_risk_exposure_vnd: int = 0
    positive_overdue_exposure_vnd: int = 0
    ageing_0_7_vnd: int = 0
    ageing_8_14_vnd: int = 0
    ageing_15_30_vnd: int = 0
    ageing_gt_30_vnd: int = 0
    fee_base_vnd: int | None = None  # payable of the orders whose fee is known; None = all of them
    bookkeeping_only_orders: int = 0  # exceptions in the shop's own books, not the provider's fault
    domestic_card_orders: int = 0
    domestic_card_payable_vnd: int = 0
    domestic_card_fee_vnd: int = 0
    other_card_orders: int = 0  # international or unknown card rail


@dataclass(frozen=True)
class FeeChange:
    rail_code: str
    old_bps: int
    new_bps: int
    effective_date: str


@dataclass(frozen=True)
class TerminalRule:
    advise_against_rental: bool
    avg_monthly_volume_vnd: int
    waiver_threshold_vnd: int
    monthly_rental_vnd: int
    softpos_monthly_fee_vnd: int
    softpos_waiver_threshold_vnd: int


@dataclass(frozen=True)
class VpbankAlternative:
    service: str
    direct_replacement: bool
    mapping_code: str
    published_fee_code: str
    published_fee_bps: int | None
    published_fee_fixed_vnd: int | None
    vpbank_estimated_bps: int | None
    settlement_sla_code: str
    fee_comparison_code: str
    vpbank_costs_more: bool | None
    better_choice_code: str
    schedule_effective_date: str
    excl_vat: bool
    domestic_cards_only: bool = False


def _clamp(value: int, low: int = 0, high: int = 100) -> int:
    if value < low:
        return low
    if value > high:
        return high
    return value


def _round_div(numerator: int, denominator: int) -> int:
    """Half-up integer division for non-negative numerator and positive denominator."""
    if denominator <= 0:
        raise ValueError(f"denominator must be positive, got {denominator}")
    return (numerator + denominator // 2) // denominator


def _is_cash_flow(flow: ChannelFlowAggregate) -> bool:
    return (
        flow.method_code.strip().upper() == "CASH"
        or flow.provider_code.strip().upper() == "CASH"
    )


def _is_vpbank_provider(provider_code: str) -> bool:
    upper = provider_code.strip().upper()
    return upper in VPBANK_PROVIDERS or upper.startswith("VPBANK")


def _active_contracts(
    contracts: Sequence[Contract],
    provider_code: str,
    method_code: str,
    as_of_date: date,
) -> tuple[Contract, ...]:
    p_upper = provider_code.strip().upper()
    m_upper = method_code.strip().upper()
    rows = [
        c
        for c in contracts
        if c.provider_code.strip().upper() == p_upper
        and c.method_code.strip().upper() == m_upper
        and c.effective_from <= as_of_date
        and (c.effective_to is None or as_of_date <= c.effective_to)
    ]
    return tuple(sorted(rows, key=lambda c: (c.effective_from, c.contract_id)))


def _detect_fee_change(
    contracts: Sequence[Contract],
    provider_code: str,
    method_code: str,
    as_of_date: date,
) -> FeeChange | None:
    p_upper = provider_code.strip().upper()
    m_upper = method_code.strip().upper()
    by_rail: dict[str, list[Contract]] = defaultdict(list)
    for contract in contracts:
        if (
            contract.provider_code.strip().upper() == p_upper
            and contract.method_code.strip().upper() == m_upper
        ):
            by_rail[contract.rail_code.strip().upper()].append(contract)

    latest_change: tuple[date, str, FeeChange] | None = None
    for rail_code, rail_contracts in sorted(by_rail.items()):
        ordered = sorted(
            rail_contracts, key=lambda c: (c.effective_from, c.contract_id)
        )
        for prev_c, curr_c in zip(ordered, ordered[1:]):
            if curr_c.effective_from > as_of_date:
                continue
            if prev_c.percent_bps != curr_c.percent_bps:
                change = FeeChange(
                    rail_code=curr_c.rail_code,
                    old_bps=prev_c.percent_bps,
                    new_bps=curr_c.percent_bps,
                    effective_date=curr_c.effective_from.isoformat(),
                )
                key = (curr_c.effective_from, rail_code)
                if latest_change is None or key > (latest_change[0], latest_change[1]):
                    latest_change = (curr_c.effective_from, rail_code, change)
    return latest_change[2] if latest_change is not None else None


def _contract_bps(contract: Contract) -> int:
    return contract.percent_bps + contract.payment_fee_bps + contract.commission_bps


def _pick_representative_contract(active: tuple[Contract, ...]) -> Contract | None:
    if not active:
        return None
    domestic = [c for c in active if c.rail_code.strip().upper() == "CARD_DOM"]
    return domestic[-1] if domestic else active[-1]


def _score_criteria(
    flow: ChannelFlowAggregate,
    active_contract: Contract | None,
    total_non_cash_gross_vnd: int,
    fee_change: FeeChange | None = None,
) -> tuple[dict[str, int | None], int | None, int | None]:
    """Compute all 7 BRD 11.1 criteria (0-100 int or None when data is missing).

    Formulas (one line each):
    - fee_vs_contract (15): 100 - round_div(fee_overcharge_orders * 100, resolved_orders); null if no contract or resolved_orders == 0.
    - effective_fee (15): clamp(0, 100, 100 - round_div(fee_bps * 100, 1500)), fee_bps = fees / payable of orders with a known fee, or the new contract rate after a fee change; null if no fee is known.
    - settlement_speed (20): clamp(0, 100, 100 - min(70, contract SLA days * 7) - share of late or held orders * 50); null if no contract.
    - match_rate (20): round_div((matched + bookkeeping-only) * 100, orders - in_transit_orders), since a shop booking error is not a payment mismatch; null when all orders are in-transit.
    - money_at_risk (15): clamp(0, 100, 100 - round_div(at_risk_bps * 100, 2000)) excluding IN_TRANSIT; null if gross <= 0 or resolved_orders == 0.
    - ageing (5): 100 when overdue == 0, else 100 - weighted_bucket_severity(0-7:25, 8-14:50, 15-30:75, >30:100); null if resolved_orders == 0 or gross <= 0.
    - concentration (10): clamp(0, 100, 100 - round_div(flow_gross_vnd * 100, total_non_cash_gross_vnd)); null if total gross <= 0.
    """
    resolved_orders = max(0, flow.orders - flow.in_transit_orders)
    total_fees_vnd = (
        flow.processing_fee_vnd + flow.commission_vnd + flow.withholding_vnd
    )

    # 1. fee_vs_contract: compliance with active contract terms on non-in-transit orders.
    if active_contract is None or resolved_orders <= 0:
        fee_vs_contract: int | None = None
    else:
        overcharge_pct = _round_div(flow.fee_overcharge_orders * 100, resolved_orders)
        fee_vs_contract = _clamp(100 - overcharge_pct)

    # 2. effective_fee: total fees divided by customer_payable_vnd mapped 0%->100, >=15%->0.
    fee_base_vnd = (
        flow.customer_payable_vnd if flow.fee_base_vnd is None else flow.fee_base_vnd
    )
    if fee_base_vnd <= 0:
        effective_fee_bps: int | None = None
        effective_fee: int | None = None
    else:
        effective_fee_bps = _round_div(
            max(0, total_fees_vnd) * 10_000, fee_base_vnd
        )
        scored_bps = fee_change.new_bps if fee_change is not None else effective_fee_bps
        effective_fee = _clamp(100 - _round_div(scored_bps * 100, 1_500))

    # 3. settlement_speed: contractual payout days of this provider plus its late/hold rate.
    if active_contract is None:
        settlement_speed: int | None = None
    else:
        speed_drag = min(70, max(0, active_contract.sla_business_days) * 7)
        late_penalty = (
            _round_div(flow.late_or_hold_orders * 50, resolved_orders)
            if resolved_orders > 0
            else 0
        )
        settlement_speed = _clamp(100 - speed_drag - late_penalty)

    # 4. match_rate: strict matched / (orders - in_transit), treating IN_TRANSIT as neither matched nor failed.
    if resolved_orders <= 0:
        match_rate: int | None = None
    else:
        settled_right = flow.matched_orders + flow.bookkeeping_only_orders
        match_rate = _clamp(_round_div(settled_right * 100, resolved_orders))

    # 5. money_at_risk: non-in-transit at-risk exposure ratio mapped 0%->100, >=20%->0.
    if flow.customer_payable_vnd <= 0 or resolved_orders <= 0:
        at_risk_bps: int | None = None
        money_at_risk: int | None = None
    else:
        at_risk_bps = _round_div(
            max(0, flow.at_risk_exposure_vnd) * 10_000, flow.customer_payable_vnd
        )
        money_at_risk = _clamp(100 - _round_div(at_risk_bps * 100, 2_000))

    # 6. ageing: overdue bucket distribution (0-7:25, 8-14:50, 15-30:75, >30:100), 100 when 0 overdue.
    if resolved_orders <= 0 or flow.customer_payable_vnd <= 0:
        ageing: int | None = None
    else:
        bucket_sum = (
            max(0, flow.ageing_0_7_vnd)
            + max(0, flow.ageing_8_14_vnd)
            + max(0, flow.ageing_15_30_vnd)
            + max(0, flow.ageing_gt_30_vnd)
        )
        overdue_total = max(bucket_sum, max(0, flow.positive_overdue_exposure_vnd))
        if overdue_total <= 0:
            ageing = 100
        elif bucket_sum > 0:
            weighted_sev = _round_div(
                max(0, flow.ageing_0_7_vnd) * 25
                + max(0, flow.ageing_8_14_vnd) * 50
                + max(0, flow.ageing_15_30_vnd) * 75
                + max(0, flow.ageing_gt_30_vnd) * 100,
                bucket_sum,
            )
            ageing = _clamp(100 - weighted_sev)
        else:
            # Overdue exposure exists without bucket detail -> treat as missing ageing breakdown.
            ageing = None

    # 7. concentration: flow share of merchant non-cash gross volume (0%->100, 100%->0).
    if total_non_cash_gross_vnd <= 0 or flow.customer_payable_vnd <= 0:
        concentration: int | None = None
    else:
        share_pct = _round_div(
            flow.customer_payable_vnd * 100, total_non_cash_gross_vnd
        )
        concentration = _clamp(100 - share_pct)

    criteria: dict[str, int | None] = {
        "fee_vs_contract": fee_vs_contract,
        "effective_fee": effective_fee,
        "settlement_speed": settlement_speed,
        "match_rate": match_rate,
        "money_at_risk": money_at_risk,
        "ageing": ageing,
        "concentration": concentration,
    }
    return criteria, effective_fee_bps, at_risk_bps


def _weighted_score(
    criteria: dict[str, int | None],
    allowed_keys: Sequence[str] | None = None,
) -> int | None:
    keys = allowed_keys if allowed_keys is not None else CRITERION_ORDER
    weighted_sum = 0
    weight_sum = 0
    for key in keys:
        val = criteria.get(key)
        if val is None:
            continue
        weight = CRITERION_WEIGHTS[key]
        weighted_sum += val * weight
        weight_sum += weight
    if weight_sum <= 0:
        return None
    return _clamp(_round_div(weighted_sum, weight_sum))


def _evaluate_terminal_rule(
    flow: ChannelFlowAggregate,
    observation_days: int,
) -> TerminalRule | None:
    if (
        flow.channel_code.strip().upper() not in COUNTER_CHANNELS
        or flow.method_code.strip().upper() != "CARD"
    ):
        return None
    effective_days = max(30, observation_days)
    avg_monthly = _round_div(max(0, flow.customer_payable_vnd) * 30, effective_days)
    return TerminalRule(
        advise_against_rental=avg_monthly < VPBANK_SMARTPOS_WAIVER_MONTHLY_VND,
        avg_monthly_volume_vnd=avg_monthly,
        waiver_threshold_vnd=VPBANK_SMARTPOS_WAIVER_MONTHLY_VND,
        monthly_rental_vnd=VPBANK_SMARTPOS_MONTHLY_VND,
        softpos_monthly_fee_vnd=VPBANK_SOFTPOS_MONTHLY_VND,
        softpos_waiver_threshold_vnd=VPBANK_SOFTPOS_WAIVER_MONTHLY_VND,
    )


def _domestic_card_bps(flow: ChannelFlowAggregate) -> int | None:
    if flow.domestic_card_payable_vnd <= 0:
        return None
    return _round_div(flow.domestic_card_fee_vnd * 10_000, flow.domestic_card_payable_vnd)


def _build_vpbank_alternative(
    flow: ChannelFlowAggregate,
    effective_fee_bps: int | None,
    terminal_rule: TerminalRule | None,
) -> VpbankAlternative | None:
    if _is_vpbank_provider(flow.provider_code):
        return None

    ch = flow.channel_code.strip().upper()
    prov = flow.provider_code.strip().upper()
    meth = flow.method_code.strip().upper()

    # 1. Marketplace flows (BRD 11.3): no direct replacement; EcomPay for own web/social orders.
    if ch in MARKETPLACE_CHANNELS or meth == "ESCROW":
        return VpbankAlternative(
            service="EcomPay",
            direct_replacement=False,
            mapping_code="MARKETPLACE_NO_DIRECT_REPLACEMENT",
            published_fee_code="ECOMPAY_DOM_CARD",
            published_fee_bps=VPBANK_ECOMPAY_DOM_CARD_BPS,
            published_fee_fixed_vnd=VPBANK_ECOMPAY_DOM_CARD_FIXED_VND,
            vpbank_estimated_bps=None,
            settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
            fee_comparison_code="NO_DIRECT_REPLACEMENT_MARKETPLACE",
            vpbank_costs_more=None,
            better_choice_code="BETTER_IF_OWN_WEB_ORDERS_LOWER_FEE",
            schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
            excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
        )

    # 2. COD flows (BRD 11.2 / 11.3): no direct replacement; suggest prepay via MerchantQR / EcomPay.
    if meth == "COD" or prov in COD_PROVIDERS:
        return VpbankAlternative(
            service="MerchantQR / EcomPay",
            direct_replacement=False,
            mapping_code="COD_PREPAY_ALTERNATIVE",
            published_fee_code="MERCHANTQR_OR_ECOMPAY",
            published_fee_bps=VPBANK_MERCHANTQR_VIETQR_PAY_BPS,
            published_fee_fixed_vnd=None,
            vpbank_estimated_bps=None,
            settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
            fee_comparison_code="NO_DIRECT_REPLACEMENT_COD",
            vpbank_costs_more=None,
            better_choice_code="BETTER_IF_SHIFT_COD_TO_PREPAY",
            schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
            excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
        )

    # 3. Counter card flows -> SmartPOS / SoftPOS (BRD 11.2 / 11.3).
    if ch in COUNTER_CHANNELS and meth == "CARD":
        avg_monthly = terminal_rule.avg_monthly_volume_vnd if terminal_rule else 0
        vpbank_est_bps: int | None = None
        fee_comparison = "NEEDS_VPBANK_CONFIRMATION"
        vpbank_costs_more: bool | None = None

        current_bps = _domestic_card_bps(flow)
        if avg_monthly > 0 and current_bps is not None:
            # Published counter fee covers domestic cards, so only that part is compared.
            avg_monthly = max(1, _round_div(avg_monthly * flow.domestic_card_payable_vnd, flow.customer_payable_vnd))
            var_fee = bps_fee(avg_monthly, VPBANK_POS_DOM_DEBIT_BPS)
            smartpos_monthly = var_fee + (
                0
                if avg_monthly >= VPBANK_SMARTPOS_WAIVER_MONTHLY_VND
                else VPBANK_SMARTPOS_MONTHLY_VND
            )
            softpos_monthly = var_fee + (
                0
                if avg_monthly >= VPBANK_SOFTPOS_WAIVER_MONTHLY_VND
                else VPBANK_SOFTPOS_MONTHLY_VND
            )
            best_vpbank_monthly = min(smartpos_monthly, softpos_monthly)
            vpbank_est_bps = _round_div(best_vpbank_monthly * 10_000, avg_monthly)
            if vpbank_est_bps > current_bps:
                fee_comparison = "VPBANK_COSTS_MORE"
                vpbank_costs_more = True
            elif vpbank_est_bps < current_bps:
                fee_comparison = "VPBANK_LOWER_ESTIMATED_FEE"
                vpbank_costs_more = False
            else:
                fee_comparison = "VPBANK_SIMILAR_FEE"
                vpbank_costs_more = False

        return VpbankAlternative(
            domestic_cards_only=flow.other_card_orders > 0,
            service="SmartPOS / SoftPOS",
            direct_replacement=True,
            mapping_code="COUNTER_CARD",
            published_fee_code="POS_DOM_DEBIT_AND_TERMINAL",
            published_fee_bps=VPBANK_POS_DOM_DEBIT_BPS,
            published_fee_fixed_vnd=VPBANK_SMARTPOS_MONTHLY_VND,
            vpbank_estimated_bps=vpbank_est_bps,
            settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
            fee_comparison_code=fee_comparison,
            vpbank_costs_more=vpbank_costs_more,
            better_choice_code="BETTER_IF_CARD_VOLUME_MEETS_WAIVER_AND_SLA",
            schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
            excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
        )

    # 4. VietQR / Bank Transfer -> MerchantQR (0.3% VietQR Pay, excl. VAT).
    if meth in ("VIETQR", "TRANSFER") or prov in ("VIETQR", "BANK_TRANSFER"):
        vpbank_bps = VPBANK_MERCHANTQR_VIETQR_PAY_BPS
        if effective_fee_bps is None:
            fee_comparison = "NEEDS_VPBANK_CONFIRMATION"
            vpbank_costs_more = None
        elif vpbank_bps > effective_fee_bps:
            fee_comparison = "VPBANK_COSTS_MORE"
            vpbank_costs_more = True
        elif vpbank_bps < effective_fee_bps:
            fee_comparison = "VPBANK_LOWER_ESTIMATED_FEE"
            vpbank_costs_more = False
        else:
            fee_comparison = "VPBANK_SIMILAR_FEE"
            vpbank_costs_more = False

        return VpbankAlternative(
            service="MerchantQR",
            direct_replacement=True,
            mapping_code="VIETQR_OR_TRANSFER",
            published_fee_code="MERCHANTQR_VIETQR_PAY",
            published_fee_bps=vpbank_bps,
            published_fee_fixed_vnd=0,
            vpbank_estimated_bps=vpbank_bps,
            settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
            fee_comparison_code=fee_comparison,
            vpbank_costs_more=vpbank_costs_more,
            better_choice_code="BETTER_IF_DYNAMIC_QR_SAVES_RECON_TIME",
            schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
            excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
        )

    # 5. Counter QR Gateway / E-wallet -> MerchantQR (VietQR Pay 0.3%; e-wallet fee unpublished).
    if ch in COUNTER_CHANNELS:
        if meth == "QR_GATEWAY":
            vpbank_bps = VPBANK_MERCHANTQR_VIETQR_PAY_BPS
            if effective_fee_bps is None:
                fee_comparison = "NEEDS_VPBANK_CONFIRMATION"
                vpbank_costs_more = None
            elif vpbank_bps > effective_fee_bps:
                fee_comparison = "VPBANK_COSTS_MORE"
                vpbank_costs_more = True
            elif vpbank_bps < effective_fee_bps:
                fee_comparison = "VPBANK_LOWER_ESTIMATED_FEE"
                vpbank_costs_more = False
            else:
                fee_comparison = "VPBANK_SIMILAR_FEE"
                vpbank_costs_more = False
            return VpbankAlternative(
                service="MerchantQR",
                direct_replacement=True,
                mapping_code="COUNTER_QR_GATEWAY",
                published_fee_code="MERCHANTQR_VIETQR_PAY",
                published_fee_bps=vpbank_bps,
                published_fee_fixed_vnd=0,
                vpbank_estimated_bps=vpbank_bps,
                settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
                fee_comparison_code=fee_comparison,
                vpbank_costs_more=vpbank_costs_more,
                better_choice_code="BETTER_IF_DYNAMIC_QR_SAVES_RECON_TIME",
                schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
                excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
            )

        return VpbankAlternative(
            service="MerchantQR",
            direct_replacement=True,
            mapping_code="COUNTER_EWALLET",
            published_fee_code="MERCHANTQR_VIETQR_PAY_EWALLET_UNPUBLISHED",
            published_fee_bps=VPBANK_MERCHANTQR_VIETQR_PAY_BPS,
            published_fee_fixed_vnd=0,
            vpbank_estimated_bps=None,
            settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
            fee_comparison_code="NEEDS_VPBANK_CONFIRMATION",
            vpbank_costs_more=None,
            better_choice_code="BETTER_IF_SHIFT_COUNTER_TO_VIETQR",
            schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
            excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
        )

    # 6. Web card / e-wallet / QR gateway -> EcomPay (BRD 11.2 / 11.3).
    if meth == "CARD":
        vpbank_est_bps = None
        fee_comparison = "NEEDS_VPBANK_CONFIRMATION"
        vpbank_costs_more = None
        current_bps = _domestic_card_bps(flow)
        if current_bps is not None:
            # The 0.7% + 1,500 VND tariff is for domestic cards; international cards cost more.
            vpbank_dom_total = (
                bps_fee(flow.domestic_card_payable_vnd, VPBANK_ECOMPAY_DOM_CARD_BPS)
                + flow.domestic_card_orders * VPBANK_ECOMPAY_DOM_CARD_FIXED_VND
            )
            vpbank_est_bps = _round_div(
                vpbank_dom_total * 10_000, flow.domestic_card_payable_vnd
            )
            if vpbank_est_bps > current_bps:
                fee_comparison = "VPBANK_COSTS_MORE"
                vpbank_costs_more = True
            elif vpbank_est_bps < current_bps:
                fee_comparison = "VPBANK_LOWER_ESTIMATED_FEE"
                vpbank_costs_more = False
            else:
                fee_comparison = "VPBANK_SIMILAR_FEE"
                vpbank_costs_more = False

        return VpbankAlternative(
            domestic_cards_only=flow.other_card_orders > 0,
            service="EcomPay",
            direct_replacement=True,
            mapping_code="WEB_CARD",
            published_fee_code="ECOMPAY_DOM_CARD",
            published_fee_bps=VPBANK_ECOMPAY_DOM_CARD_BPS,
            published_fee_fixed_vnd=VPBANK_ECOMPAY_DOM_CARD_FIXED_VND,
            vpbank_estimated_bps=vpbank_est_bps,
            settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
            fee_comparison_code=fee_comparison,
            vpbank_costs_more=vpbank_costs_more,
            better_choice_code="BETTER_IF_CONSOLIDATE_WEB_GATEWAY_AND_SLA_CONFIRMED",
            schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
            excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
        )

    # Web e-wallet / QR gateway: EcomPay is closest service, e-wallet & QR fees unpublished in 01/08/2026 schedule.
    return VpbankAlternative(
        service="EcomPay",
        direct_replacement=True,
        mapping_code="WEB_EWALLET_OR_QR_GATEWAY",
        published_fee_code="NEEDS_VPBANK_CONFIRMATION",
        published_fee_bps=None,
        published_fee_fixed_vnd=None,
        vpbank_estimated_bps=None,
        settlement_sla_code="NEEDS_VPBANK_CONFIRMATION",
        fee_comparison_code="NEEDS_VPBANK_CONFIRMATION",
        vpbank_costs_more=None,
        better_choice_code="BETTER_IF_CONSOLIDATE_WEB_GATEWAY_AND_SLA_CONFIRMED",
        schedule_effective_date=VPBANK_SCHEDULE_EFFECTIVE_DATE,
        excl_vat=VPBANK_SCHEDULE_EXCL_VAT,
    )


def _vpbank_to_dict(alt: VpbankAlternative | None) -> dict[str, Any] | None:
    if alt is None:
        return None
    return {
        "service": alt.service,
        "direct_replacement": alt.direct_replacement,
        "mapping_code": alt.mapping_code,
        "published_fee_code": alt.published_fee_code,
        "published_fee_bps": alt.published_fee_bps,
        "published_fee_fixed_vnd": alt.published_fee_fixed_vnd,
        "vpbank_estimated_bps": alt.vpbank_estimated_bps,
        "settlement_sla_code": alt.settlement_sla_code,
        "fee_comparison_code": alt.fee_comparison_code,
        "vpbank_costs_more": alt.vpbank_costs_more,
        "better_choice_code": alt.better_choice_code,
        "schedule_effective_date": alt.schedule_effective_date,
        "excl_vat": alt.excl_vat,
        "domestic_cards_only": alt.domestic_cards_only,
    }


def _fee_change_to_dict(fc: FeeChange | None) -> dict[str, Any] | None:
    if fc is None:
        return None
    return {
        "rail_code": fc.rail_code,
        "old_bps": fc.old_bps,
        "new_bps": fc.new_bps,
        "effective_date": fc.effective_date,
    }


def _terminal_rule_to_dict(rule: TerminalRule | None) -> dict[str, Any] | None:
    if rule is None:
        return None
    return {
        "advise_against_rental": rule.advise_against_rental,
        "avg_monthly_volume_vnd": rule.avg_monthly_volume_vnd,
        "waiver_threshold_vnd": rule.waiver_threshold_vnd,
        "monthly_rental_vnd": rule.monthly_rental_vnd,
        "softpos_monthly_fee_vnd": rule.softpos_monthly_fee_vnd,
        "softpos_waiver_threshold_vnd": rule.softpos_waiver_threshold_vnd,
    }


def build_channel_advisory(
    *,
    merchant_id: str,
    as_of_date: date,
    flows: Sequence[ChannelFlowAggregate],
    contracts: Sequence[Contract],
    observation_days: int = 90,
) -> dict[str, Any]:
    """Score each non-cash merchant flow and return structured advisory codes + integer figures."""
    non_cash = [
        flow
        for flow in flows
        if flow.orders > 0
        and not _is_cash_flow(flow)
        and (flow.provider_code.strip() or flow.method_code.strip())
    ]
    total_non_cash_gross_vnd = sum(max(0, f.customer_payable_vnd) for f in non_cash)
    contracts_loaded = len(contracts) > 0

    # Active contracts indexed by (provider_code, method_code).
    active_by_pm: dict[tuple[str, str], tuple[Contract, ...]] = {}
    active_providers_by_method: dict[str, set[str]] = defaultdict(set)
    for contract in contracts:
        if contract.effective_from <= as_of_date and (
            contract.effective_to is None or as_of_date <= contract.effective_to
        ):
            p_key = contract.provider_code.strip().upper()
            m_key = contract.method_code.strip().upper()
            active_providers_by_method[m_key].add(p_key)

    scored_entries: list[dict[str, Any]] = []
    for flow in non_cash:
        pm_key = (flow.provider_code.strip().upper(), flow.method_code.strip().upper())
        if pm_key not in active_by_pm:
            active_by_pm[pm_key] = _active_contracts(
                contracts, flow.provider_code, flow.method_code, as_of_date
            )
        rep_contract = _pick_representative_contract(active_by_pm[pm_key])
        fee_change = _detect_fee_change(
            contracts, flow.provider_code, flow.method_code, as_of_date
        )
        criteria, effective_fee_bps, at_risk_bps = _score_criteria(
            flow, rep_contract, total_non_cash_gross_vnd, fee_change
        )
        score = _weighted_score(criteria)
        missing_criteria = [k for k in CRITERION_ORDER if criteria[k] is None]
        terminal_rule = _evaluate_terminal_rule(flow, observation_days)
        scored_entries.append(
            {
                "flow": flow,
                "active_contract": rep_contract,
                "criteria": criteria,
                "missing_criteria": missing_criteria,
                "score": score,
                "effective_fee_bps": effective_fee_bps,
                "at_risk_bps": at_risk_bps,
                "fee_change": fee_change,
                "terminal_rule": terminal_rule,
            }
        )

    # Group scored entries by (channel_code, method_code) for peer provider comparisons.
    peers_by_cm: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for entry in scored_entries:
        fl: ChannelFlowAggregate = entry["flow"]
        peers_by_cm[(fl.channel_code.strip().upper(), fl.method_code.strip().upper())].append(
            entry
        )

    output_flows: list[dict[str, Any]] = []
    for entry in scored_entries:
        flow = entry["flow"]
        rep_contract: Contract | None = entry["active_contract"]
        criteria: dict[str, int | None] = entry["criteria"]
        score: int | None = entry["score"]
        effective_fee_bps: int | None = entry["effective_fee_bps"]
        at_risk_bps: int | None = entry["at_risk_bps"]
        fee_change: FeeChange | None = entry["fee_change"]
        terminal_rule: TerminalRule | None = entry["terminal_rule"]

        resolved_orders = max(0, flow.orders - flow.in_transit_orders)
        ch_key = flow.channel_code.strip().upper()
        prov_key = flow.provider_code.strip().upper()
        meth_key = flow.method_code.strip().upper()

        peers = [
            peer
            for peer in peers_by_cm[(ch_key, meth_key)]
            if peer["flow"].provider_code.strip().upper() != prov_key
        ]
        # Eligible comparison peers: active contract at as_of_date, same channel & method, both sides >= 3 orders.
        best_alt: dict[str, Any] | None = None
        best_gap: int | None = None
        # A marketplace collects its own orders, so another marketplace's contract is not an alternative.
        has_active_alt_contract = meth_key != "ESCROW" and any(
            alt_prov != prov_key for alt_prov in active_providers_by_method.get(meth_key, set())
        )
        has_thin_peer = False

        for peer in peers:
            peer_contract: Contract | None = peer["active_contract"]
            if peer_contract is None:
                continue
            if flow.orders < MIN_COMPARISON_ORDERS or peer["flow"].orders < MIN_COMPARISON_ORDERS:
                has_thin_peer = True
                continue
            shared_keys = [
                k
                for k in CRITERION_ORDER
                if criteria[k] is not None and peer["criteria"][k] is not None
            ]
            if not shared_keys:
                continue
            my_shared = _weighted_score(criteria, shared_keys)
            peer_shared = _weighted_score(peer["criteria"], shared_keys)
            if my_shared is None or peer_shared is None:
                continue
            gap = peer_shared - my_shared
            if best_gap is None or gap > best_gap or (
                gap == best_gap
                and best_alt is not None
                and (
                    peer["flow"].orders > best_alt["flow"].orders
                    or (
                        peer["flow"].orders == best_alt["flow"].orders
                        and peer["flow"].provider_code < best_alt["flow"].provider_code
                    )
                )
            ):
                best_gap = gap
                best_alt = peer

        verdict: Verdict = "keep"
        reason_code = "KEEP_NO_CONTRACT_ALTERNATIVE"
        evidence_thin = False
        suggested_provider_code: str | None = None
        comparison_provider_code: str | None = (
            best_alt["flow"].provider_code if best_alt is not None else None
        )

        if not contracts_loaded:
            verdict = "keep"
            reason_code = "KEEP_MISSING_CONTRACT_EVIDENCE"
            evidence_thin = True
        elif resolved_orders == 0:
            reason_code = "KEEP_ALL_IN_TRANSIT"
            evidence_thin = True
        elif flow.orders < MIN_COMPARISON_ORDERS:
            verdict = "keep"
            reason_code = "KEEP_THIN_EVIDENCE"
            evidence_thin = True
        elif best_alt is not None and best_gap is not None and best_gap >= P14_MIN_SCORE_DIFF:
            verdict = "switch_provider"
            reason_code = "SWITCH_HIGHER_SCORING_PROVIDER"
            suggested_provider_code = best_alt["flow"].provider_code
        elif (
            resolved_orders >= MIN_COMPARISON_ORDERS
            and score is not None
            and score <= DROP_MAX_SCORE
            and at_risk_bps is not None
            and at_risk_bps >= DROP_MIN_AT_RISK_BPS
            and ch_key not in MARKETPLACE_CHANNELS
        ):
            verdict = "drop_channel"
            reason_code = "DROP_HIGH_RISK_LOW_SCORE"
        elif (
            meth_key in ("TRANSFER", "VIETQR") or prov_key in ("BANK_TRANSFER", "VIETQR")
        ) and flow.transfer_unmatched_orders > 0:
            verdict = "add_channel"
            reason_code = "ADD_DYNAMIC_QR_FOR_UNMATCHED_TRANSFERS"
        elif best_alt is not None:
            verdict = "keep"
            reason_code = "KEEP_BEST_OR_WITHIN_THRESHOLD"
        elif has_thin_peer or has_active_alt_contract:
            verdict = "keep"
            reason_code = "KEEP_ALT_EVIDENCE_THIN"
            evidence_thin = True
        else:
            verdict = "keep"
            reason_code = "KEEP_NO_CONTRACT_ALTERNATIVE"

        vpbank_alt = (
            _build_vpbank_alternative(flow, effective_fee_bps, terminal_rule)
            if verdict in ("keep", "switch_provider", "add_channel")
            else None
        )

        suggested_contract = (
            best_alt["active_contract"]
            if best_alt is not None and suggested_provider_code is not None
            else None
        )
        current_contract_bps: int | None = None
        current_contract_max_bps: int | None = None
        current_contract_fixed_fee_vnd: int | None = None
        sla_business_days: int | None = None
        if rep_contract is not None:
            current_contract_bps = _contract_bps(rep_contract)
            current_contract_max_bps = max(
                _contract_bps(c) for c in active_by_pm[(prov_key, meth_key)]
            )
            current_contract_fixed_fee_vnd = rep_contract.fixed_fee_vnd
            sla_business_days = rep_contract.sla_business_days

        total_fees_vnd = (
            flow.processing_fee_vnd + flow.commission_vnd + flow.withholding_vnd
        )
        output_flows.append(
            {
                "channel_code": flow.channel_code,
                "provider_code": flow.provider_code,
                "method_code": flow.method_code,
                "orders": flow.orders,
                "resolved_orders": resolved_orders,
                "in_transit_orders": flow.in_transit_orders,
                "matched_orders": flow.matched_orders,
                "customer_payable_vnd": flow.customer_payable_vnd,
                "total_fees_vnd": total_fees_vnd,
                "effective_fee_bps": effective_fee_bps,
                "current_contract_bps": current_contract_bps,
                "current_contract_max_bps": current_contract_max_bps,
                "current_contract_fixed_fee_vnd": current_contract_fixed_fee_vnd,
                "sla_business_days": sla_business_days,
                "at_risk_exposure_vnd": flow.at_risk_exposure_vnd,
                "score": score,
                "criteria": criteria,
                "missing_criteria": entry["missing_criteria"],
                "verdict": verdict,
                "reason_code": reason_code,
                "evidence_thin": evidence_thin,
                "suggested_provider_code": suggested_provider_code,
                "suggested_provider_bps": (
                    _contract_bps(suggested_contract) if suggested_contract is not None else None
                ),
                "comparison_provider_code": comparison_provider_code,
                "score_gap": best_gap,
                "fee_change": _fee_change_to_dict(fee_change),
                "terminal_rule": _terminal_rule_to_dict(terminal_rule),
                "vpbank_alternative": _vpbank_to_dict(vpbank_alt),
            }
        )

    # Order: flows with a non-keep verdict, a fee change, or a terminal rental warning first.
    def _sort_key(item: dict[str, Any]) -> tuple[int, int, int, int, int, str, str, str]:
        non_keep = item["verdict"] != "keep"
        has_fee_change = item["fee_change"] is not None
        has_terminal_warn = bool(
            item["terminal_rule"] and item["terminal_rule"]["advise_against_rental"]
        )
        priority = 0 if (non_keep or has_fee_change or has_terminal_warn) else 1
        return (
            priority,
            0 if non_keep else 1,
            0 if has_fee_change else 1,
            0 if has_terminal_warn else 1,
            -int(item["customer_payable_vnd"]),
            str(item["channel_code"]),
            str(item["provider_code"]),
            str(item["method_code"]),
        )

    output_flows.sort(key=_sort_key)

    non_keep_count = sum(1 for item in output_flows if item["verdict"] != "keep")
    fee_change_count = sum(1 for item in output_flows if item["fee_change"] is not None)
    terminal_rule_count = sum(
        1
        for item in output_flows
        if item["terminal_rule"] and item["terminal_rule"]["advise_against_rental"]
    )

    primary = output_flows[0] if output_flows else None
    if not output_flows:
        headline_code = "NO_NON_CASH_FLOWS"
    elif not contracts_loaded:
        headline_code = "MISSING_CONTRACT_EVIDENCE"
    elif non_keep_count > 0:
        headline_code = "ACTION_RECOMMENDED"
    elif fee_change_count > 0 and terminal_rule_count > 0:
        headline_code = "KEEP_WATCH_FEE_CHANGE_AND_TERMINAL"
    elif fee_change_count > 0:
        headline_code = "KEEP_WATCH_FEE_CHANGE"
    elif terminal_rule_count > 0:
        headline_code = "KEEP_WATCH_TERMINAL_RULE"
    else:
        headline_code = "KEEP_CURRENT_CHANNELS"

    return {
        "merchant_id": merchant_id,
        "as_of_date": as_of_date.isoformat(),
        "observation_days": max(30, observation_days),
        "contracts_loaded": contracts_loaded,
        "weights": dict(CRITERION_WEIGHTS),
        "vpbank_schedule_effective_date": VPBANK_SCHEDULE_EFFECTIVE_DATE,
        "vpbank_schedule_excl_vat": VPBANK_SCHEDULE_EXCL_VAT,
        "advisory_only": True,
        "summary": {
            "total_flows": len(output_flows),
            "non_keep_count": non_keep_count,
            "fee_change_count": fee_change_count,
            "terminal_rule_count": terminal_rule_count,
            "headline_code": headline_code,
            "primary_channel_code": primary["channel_code"] if primary else None,
            "primary_provider_code": primary["provider_code"] if primary else None,
            "primary_method_code": primary["method_code"] if primary else None,
            "primary_verdict": primary["verdict"] if primary else None,
        },
        "flows": output_flows,
    }
