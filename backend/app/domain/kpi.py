from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

from app.domain.calendar import add_business_days, is_business_day, is_overdue
from app.domain.reconciliation import ReconciledOrder

AGEING_BUCKETS = ("0-7", "8-14", "15-30", ">30")
NON_REVENUE_KINDS = {
    "TRA LAI TIEN GUI": "interest",
    "PHI DICH VU TAI KHOAN": "account_fee",
    "BO SUNG VON LUU DONG": "owner_capital",
}
API_NON_REVENUE_KINDS = frozenset(NON_REVENUE_KINDS.values())


@dataclass(frozen=True)
class ChannelKpi:
    merchant_id: str
    channel_code: str
    orders: int
    matched_orders: int
    in_transit_orders: int
    match_rate: float
    gross_vnd: int
    deductions_vnd: int
    effective_fee_rate: float | None
    avg_settlement_days: float | None
    open_discrepancies: int
    open_exposure_vnd: int
    positive_exposure_vnd: int
    negative_exposure_vnd: int
    as_of_date: date


@dataclass(frozen=True)
class AgeingRow:
    merchant_id: str
    bucket: str
    exposure_vnd: int
    order_count: int
    as_of_date: date


@dataclass(frozen=True)
class NonRevenueRow:
    merchant_id: str
    kind: str
    label: str
    amount_vnd: int
    as_of_date: date


@dataclass(frozen=True)
class KpiBundle:
    channels: tuple[ChannelKpi, ...]
    ageing: tuple[AgeingRow, ...]
    non_revenue: tuple[NonRevenueRow, ...]
    adjustments: tuple[NonRevenueRow, ...]


def grace_business_days(dataset, provider_code: str, method_code: str) -> int:
    policy = dataset.sla_policies.get((provider_code, method_code))
    return policy.grace_business_days if policy is not None else 1


def business_days_between(start: date, end: date) -> int:
    """Count business days strictly after ``start`` up to and including ``end``."""
    if end <= start:
        return 0
    day = start + timedelta(days=1)
    count = 0
    while day <= end:
        if is_business_day(day):
            count += 1
        day += timedelta(days=1)
    return count


def ageing_bucket(days_overdue: int) -> str:
    if days_overdue <= 7:
        return "0-7"
    if days_overdue <= 14:
        return "8-14"
    if days_overdue <= 30:
        return "15-30"
    return ">30"


def open_ageing_bucket(
    result: ReconciledOrder, as_of_date: date, grace_days: int
) -> str | None:
    if result.root_cause_code == "IN_TRANSIT":
        return None
    if not result.is_exception or result.open_exposure_vnd <= 0:
        return None
    if result.expected_payout_date is None:
        return None
    if not is_overdue(as_of_date, result.expected_payout_date, grace_days):
        return None
    grace_date = add_business_days(result.expected_payout_date, grace_days)
    return ageing_bucket(business_days_between(grace_date, as_of_date))


def _deductions(result: ReconciledOrder) -> int:
    return (
        (result.processing_fee_vnd or 0)
        + (result.commission_vnd or 0)
        + (result.withholding_vnd or 0)
        + result.shipping_merchant_vnd
        + (result.snapshot.payout_netting_vnd or 0)
    )


def _settlement_days(result: ReconciledOrder, engine) -> int | None:
    if result.base_date is None:
        return None
    actual_date: date | None = None
    if result.actual_source == "settlement":
        evidence = engine.index.evidence(result.order_id)
        dates = []
        for line in evidence.settlement_lines:
            settlement = engine.dataset.settlements.get(line.settlement_id)
            if settlement is None:
                continue
            if settlement.paid_out_at is not None:
                dates.append(settlement.paid_out_at.date())
            elif settlement.settlement_date is not None:
                dates.append(settlement.settlement_date)
        if dates:
            actual_date = max(dates)
    elif result.actual_source == "cod_remittance":
        evidence = engine.index.evidence(result.order_id)
        if evidence.cod is not None and evidence.cod.remitted_at is not None:
            actual_date = evidence.cod.remitted_at.date()
    elif result.actual_source == "cash":
        evidence = engine.index.evidence(result.order_id)
        completed = [
            (payment.completed_at or payment.initiated_at).date()
            for payment in evidence.successes
            if payment.method_code == "CASH"
            and (payment.completed_at is not None or payment.initiated_at is not None)
        ]
        if completed:
            actual_date = max(completed)
    if actual_date is None:
        return None
    return business_days_between(result.base_date, actual_date)


def _channel_rows(
    results: list[ReconciledOrder], engine, as_of_date: date
) -> tuple[ChannelKpi, ...]:
    grouped: dict[tuple[str, str], list[ReconciledOrder]] = defaultdict(list)
    for result in results:
        grouped[(result.merchant_id, result.channel_code)].append(result)

    rows: list[ChannelKpi] = []
    for (merchant_id, channel_code), group in sorted(grouped.items()):
        orders = len(group)
        matched = sum(1 for result in group if result.root_cause_code == "NONE")
        in_transit = sum(
            1 for result in group if result.root_cause_code == "IN_TRANSIT"
        )
        gross = sum(result.customer_payable_vnd for result in group)
        deductions = sum(_deductions(result) for result in group)
        basis = sum(result.seller_basis_vnd for result in group)
        fee_rate = (deductions / basis) if basis else None
        days = [
            value
            for value in (_settlement_days(result, engine) for result in group)
            if value is not None
        ]
        avg_days = (sum(days) / len(days)) if days else None
        exposure = sum(result.open_exposure_vnd for result in group)
        positive = sum(
            result.open_exposure_vnd for result in group if result.open_exposure_vnd > 0
        )
        negative = sum(
            result.open_exposure_vnd for result in group if result.open_exposure_vnd < 0
        )
        rows.append(
            ChannelKpi(
                merchant_id=merchant_id,
                channel_code=channel_code,
                orders=orders,
                matched_orders=matched,
                in_transit_orders=in_transit,
                match_rate=(matched / orders) if orders else 0.0,
                gross_vnd=gross,
                deductions_vnd=deductions,
                effective_fee_rate=fee_rate,
                avg_settlement_days=avg_days,
                open_discrepancies=sum(1 for result in group if result.is_exception),
                open_exposure_vnd=exposure,
                positive_exposure_vnd=positive,
                negative_exposure_vnd=negative,
                as_of_date=as_of_date,
            )
        )
    return tuple(rows)


def _ageing_rows(
    results: list[ReconciledOrder], engine, as_of_date: date
) -> tuple[AgeingRow, ...]:
    aggregated: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    for result in results:
        grace = grace_business_days(
            engine.dataset, result.provider_code, result.method_code
        )
        bucket = open_ageing_bucket(result, as_of_date, grace)
        if bucket is None:
            continue
        cell = aggregated[(result.merchant_id, bucket)]
        cell[0] += result.open_exposure_vnd
        cell[1] += 1

    order = {bucket: index for index, bucket in enumerate(AGEING_BUCKETS)}
    rows = [
        AgeingRow(
            merchant_id=merchant_id,
            bucket=bucket,
            exposure_vnd=values[0],
            order_count=values[1],
            as_of_date=as_of_date,
        )
        for (merchant_id, bucket), values in aggregated.items()
    ]
    rows.sort(key=lambda row: (row.merchant_id, order[row.bucket]))
    return tuple(rows)


def _non_revenue_rows(
    engine, as_of_date: date
) -> tuple[tuple[NonRevenueRow, ...], tuple[NonRevenueRow, ...]]:
    aggregated: dict[tuple[str, str, str], int] = defaultdict(int)
    for line in engine.index.non_revenue_bank_lines:
        description = line.description.strip()
        kind = NON_REVENUE_KINDS.get(description, description)
        aggregated[(line.merchant_id, kind, description)] += line.amount_vnd or 0

    non_revenue = tuple(
        NonRevenueRow(
            merchant_id=merchant_id,
            kind=kind,
            label=label,
            amount_vnd=amount,
            as_of_date=as_of_date,
        )
        for (merchant_id, kind, label), amount in sorted(aggregated.items())
    )

    descriptions = {
        str(row.get("line_id")): str(row.get("description") or "").strip()
        for row in engine.dataset.tables.get("settlement_lines", ())
    }
    period_adjustment_ids = set(engine.index.stats.period_adjustment_lines)
    adjustments: dict[tuple[str, str], int] = defaultdict(int)
    for line in engine.dataset.settlement_lines:
        if line.line_id not in period_adjustment_ids:
            continue
        label = descriptions.get(line.line_id) or "period_adjustment"
        adjustments[(line.merchant_id, label)] += line.amount_vnd or 0

    adjustment_rows = tuple(
        NonRevenueRow(
            merchant_id=merchant_id,
            kind="adjustment",
            label=label,
            amount_vnd=amount,
            as_of_date=as_of_date,
        )
        for (merchant_id, label), amount in sorted(adjustments.items())
    )
    return non_revenue, adjustment_rows


def compute_kpis(results: list[ReconciledOrder], engine, as_of_date: date) -> KpiBundle:
    non_revenue, adjustments = _non_revenue_rows(engine, as_of_date)
    return KpiBundle(
        channels=_channel_rows(results, engine, as_of_date),
        ageing=_ageing_rows(results, engine, as_of_date),
        non_revenue=non_revenue,
        adjustments=adjustments,
    )
