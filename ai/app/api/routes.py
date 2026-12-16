from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.api import schemas
from app.api.dependencies import get_advisor_service
from app.application.advisor_service import AdvisorService
from app.domain.models import OrderContext

router = APIRouter()


def _to_order_context(req: schemas.OrderAdvisoryRequest) -> OrderContext:
    return OrderContext(
        order_id=req.order_id,
        merchant_id=req.merchant_id,
        channel_code=req.channel_code,
        root_cause_code=req.root_cause_code,
        open_exposure_vnd=req.open_exposure_vnd,
        changes_books=req.changes_books,
        approval_level=req.approval_level,
        consent_granted=req.consent_granted,
    )


@router.get("/health", response_model=schemas.HealthResponse)
def health() -> dict:
    return {"status": "ok"}


@router.post("/v1/explain", response_model=schemas.ExplanationResponse)
def explain_order(
    payload: schemas.OrderAdvisoryRequest,
    service: AdvisorService = Depends(get_advisor_service),
) -> dict:
    result = service.explain_order(_to_order_context(payload))
    return asdict(result)


@router.post("/v1/draft", response_model=schemas.DraftResponse)
def generate_draft(
    payload: schemas.DraftRequest,
    service: AdvisorService = Depends(get_advisor_service),
) -> dict:
    result = service.generate_draft(_to_order_context(payload), payload.draft_type)
    return asdict(result)
