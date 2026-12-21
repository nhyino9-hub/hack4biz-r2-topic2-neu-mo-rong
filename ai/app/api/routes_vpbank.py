"""Flow 2 endpoints: POST /v1/vpbank-suggestion and POST /v1/vpbank-advisory (7 criteria BRD v1.1)."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.api import schemas
from app.api.dependencies import get_vpbank_service
from app.api.routes_orders import to_order_context
from app.application.vpbank_service import VpbankAdvisorService
from app.domain.models import (
    ChannelCriteriaScores,
    ChannelEvaluationInput,
    ConsentContext,
    VpbankAdvisoryRequestContext,
)

router = APIRouter()


@router.post("/v1/vpbank-suggestion", response_model=schemas.VpbankSuggestionResponse)
def suggest_vpbank(
    payload: schemas.OrderAdvisoryRequest,
    service: VpbankAdvisorService = Depends(get_vpbank_service),
) -> dict:
    result = service.suggest_for_order(to_order_context(payload))
    return asdict(result)


@router.post("/v1/vpbank-advisory", response_model=schemas.VpbankAdvisoryResponse)
def advise_vpbank(
    payload: schemas.VpbankAdvisoryRequest,
    service: VpbankAdvisorService = Depends(get_vpbank_service),
) -> dict:
    channels = tuple(
        ChannelEvaluationInput(
            channel_code=ch.channel_code,
            method_codes=tuple(ch.method_codes),
            verdict=ch.verdict,
            criteria_scores=ChannelCriteriaScores(
                fee_vs_contract=ch.criteria_scores.fee_vs_contract,
                effective_fee_rate=ch.criteria_scores.effective_fee_rate,
                settlement_speed=ch.criteria_scores.settlement_speed,
                match_rate=ch.criteria_scores.match_rate,
                exposure_at_risk=ch.criteria_scores.exposure_at_risk,
                ageing_profile=ch.criteria_scores.ageing_profile,
                provider_concentration=ch.criteria_scores.provider_concentration,
            ),
            monthly_noncash_vnd=ch.monthly_noncash_vnd,
            effective_fee_rate=ch.effective_fee_rate,
            match_rate=ch.match_rate,
            avg_settlement_days=ch.avg_settlement_days,
            open_exposure_vnd=ch.open_exposure_vnd,
        )
        for ch in payload.channels
    )
    ctx = VpbankAdvisoryRequestContext(
        merchant_id=payload.merchant_id,
        business_type=payload.business_type,
        channels=channels,
        consent=ConsentContext(
            consent_granted=payload.consent_granted,
            consent_ai_granted=payload.consent_ai_granted,
            consent_vpbank_granted=payload.consent_vpbank_granted,
            consent_status=payload.consent_status,
        ),
    )
    result = service.advise_merchant_channels(ctx)
    return asdict(result)
