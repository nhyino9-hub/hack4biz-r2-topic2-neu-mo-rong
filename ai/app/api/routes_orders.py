"""Flow 1 endpoints: POST /v1/explain and POST /v1/draft."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.api import schemas
from app.api.dependencies import get_advisor_service
from app.application.advisor_service import OrderAdvisorService
from app.domain.models import EvidenceItem, OrderContext, OrderFees

router = APIRouter()


def to_order_context(req: schemas.OrderAdvisoryRequest) -> OrderContext:
    fees = (
        OrderFees(
            processing_fee_vnd=req.fees.processing_fee_vnd,
            commission_vnd=req.fees.commission_vnd,
            withholding_vnd=req.fees.withholding_vnd,
            shipping_merchant_vnd=req.fees.shipping_merchant_vnd,
        )
        if req.fees is not None
        else None
    )
    evidence = tuple(
        EvidenceItem(
            source=item.source,
            record_id=item.record_id,
            summary=item.summary,
            amount_vnd=item.amount_vnd,
            mismatch=item.mismatch,
        )
        for item in req.evidence
    )
    return OrderContext(
        order_id=req.order_id,
        merchant_id=req.merchant_id,
        channel_code=req.channel_code,
        root_cause_code=req.root_cause_code,
        open_exposure_vnd=req.open_exposure_vnd,
        changes_books=req.changes_books,
        approval_level=req.approval_level,
        consent_granted=req.consent_granted,
        consent_ai_granted=req.consent_ai_granted,
        consent_vpbank_granted=req.consent_vpbank_granted,
        consent_status=req.consent_status,
        method_code=req.method_code,
        contributing_signals=tuple(req.contributing_signals),
        order_time=req.order_time,
        gmv_vnd=req.gmv_vnd,
        seller_basis_vnd=req.seller_basis_vnd,
        customer_payable_vnd=req.customer_payable_vnd,
        fees=fees,
        contractual_net_vnd=req.contractual_net_vnd,
        estimated_net_vnd=req.estimated_net_vnd,
        rail_assumption=req.rail_assumption,
        expected_payout_date=req.expected_payout_date,
        owner_team=req.owner_team,
        evidence=evidence,
        locale=req.locale,
    )


@router.post("/v1/explain", response_model=schemas.ExplanationResponse)
def explain_order(
    payload: schemas.OrderAdvisoryRequest,
    service: OrderAdvisorService = Depends(get_advisor_service),
) -> dict:
    result = service.explain_order(to_order_context(payload))
    return asdict(result)


@router.post("/v1/draft", response_model=schemas.DraftResponse)
def generate_draft(
    payload: schemas.DraftRequest,
    service: OrderAdvisorService = Depends(get_advisor_service),
) -> dict:
    result = service.generate_draft(to_order_context(payload), payload.draft_type)
    return asdict(result)
