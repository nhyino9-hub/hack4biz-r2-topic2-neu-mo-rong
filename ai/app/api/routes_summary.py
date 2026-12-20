"""Flow 3 endpoints: POST /v1/period-summary and POST /v1/cashflow-summary."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.api import schemas
from app.api.dependencies import get_summary_service
from app.application.summary_service import SummaryAdvisorService
from app.domain.models import (
    CashflowMetrics,
    CashflowSummaryContext,
    ConsentContext,
    OpenIssueBreakdown,
    PeriodOverviewMetrics,
    PeriodSummaryContext,
)

router = APIRouter()


@router.post("/v1/period-summary", response_model=schemas.PeriodSummaryResponse)
def summarize_period(
    payload: schemas.PeriodSummaryRequest,
    service: SummaryAdvisorService = Depends(get_summary_service),
) -> dict:
    ctx = PeriodSummaryContext(
        merchant_id=payload.merchant_id,
        period_label=payload.period_label,
        overview_metrics=PeriodOverviewMetrics(
            total_orders=payload.overview_metrics.total_orders,
            gmv_vnd=payload.overview_metrics.gmv_vnd,
            match_rate=payload.overview_metrics.match_rate,
            open_exposure_vnd=payload.overview_metrics.open_exposure_vnd,
            in_transit_vnd=payload.overview_metrics.in_transit_vnd,
            open_discrepancies=payload.overview_metrics.open_discrepancies,
        ),
        open_issues_by_root_cause=tuple(
            OpenIssueBreakdown(
                root_cause_code=item.root_cause_code,
                order_count=item.order_count,
                open_exposure_vnd=item.open_exposure_vnd,
            )
            for item in payload.open_issues_by_root_cause
        ),
        resolved_actions_summary=payload.resolved_actions_summary,
        consent=ConsentContext(
            consent_granted=payload.consent_granted,
            consent_ai_granted=payload.consent_ai_granted,
            consent_vpbank_granted=payload.consent_vpbank_granted,
            consent_status=payload.consent_status,
        ),
    )
    result = service.summarize_period(ctx)
    return asdict(result)


@router.post("/v1/cashflow-summary", response_model=schemas.CashflowSummaryResponse)
def summarize_cashflow(
    payload: schemas.CashflowSummaryRequest,
    service: SummaryAdvisorService = Depends(get_summary_service),
) -> dict:
    ctx = CashflowSummaryContext(
        merchant_id=payload.merchant_id,
        perspective=payload.perspective,
        as_of_date=payload.as_of_date,
        overall_level=payload.overall_level,
        metrics=CashflowMetrics(
            cs1_matched_vnd=payload.metrics.cs1_matched_vnd,
            cs2_on_time_rate=payload.metrics.cs2_on_time_rate,
            cs3a_overpaid_rate=payload.metrics.cs3a_overpaid_rate,
            cs3b_other_open_rate=payload.metrics.cs3b_other_open_rate,
            cs4_top_channel_code=payload.metrics.cs4_top_channel_code,
            cs4_top_channel_share=payload.metrics.cs4_top_channel_share,
            cs4_cod_share=payload.metrics.cs4_cod_share,
            cs5_in_transit_vnd=payload.metrics.cs5_in_transit_vnd,
        ),
        consent=ConsentContext(
            consent_granted=payload.consent_granted,
            consent_ai_granted=payload.consent_ai_granted,
            consent_vpbank_granted=payload.consent_vpbank_granted,
            consent_status=payload.consent_status,
        ),
    )
    result = service.summarize_cashflow(ctx)
    return asdict(result)
