"""V2 Contextual AI Assistant endpoints: query, NDJSON progress streaming, and investigation lookup."""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.api import schemas
from app.api.dependencies import get_assistant_service
from app.application.assistant_service import AssistantService
from app.domain.models import (
    AssistantQueryContext,
    ConsentContext,
    ConversationTurn,
    PageContext,
    TargetContext,
)

router = APIRouter()


def _to_assistant_query(req: schemas.AssistantQueryRequest) -> AssistantQueryContext:
    tc_dto = req.target_context
    target_ctx = None
    if tc_dto is not None:
        p_from = tc_dto.period_from or (tc_dto.period.from_date if tc_dto.period else None)
        p_to = tc_dto.period_to or (tc_dto.period.to_date if tc_dto.period else None)
        target_ctx = TargetContext(
            screen_id=tc_dto.screen_id,
            order_id=tc_dto.order_id,
            case_id=tc_dto.case_id,
            period_from=p_from,
            period_to=p_to,
            channel_code=tc_dto.channel_code,
            root_cause_code=tc_dto.root_cause_code,
            owner_team=tc_dto.owner_team,
        )

    return AssistantQueryContext(
        thread_id=req.thread_id,
        question=req.question,
        page_context=PageContext(
            screen_id=req.page_context.screen_id,
            merchant_id=req.page_context.merchant_id,
            order_id=req.page_context.order_id,
            case_id=req.page_context.case_id,
            as_of_date=req.page_context.as_of_date,
            mode=req.page_context.mode,
            filters=dict(req.page_context.filters),
        ),
        target_context=target_ctx,
        actor_role=req.actor_role,
        authorized_merchant_ids=tuple(req.authorized_merchant_ids),
        consent=ConsentContext(
            consent_granted=req.consent_granted,
            consent_ai_granted=req.consent_ai_granted,
            consent_vpbank_granted=req.consent_vpbank_granted,
            consent_status=req.consent_status,
        ),
        explicit_reinvestigate=req.explicit_reinvestigate,
        locale=req.locale,
        history=tuple(
            ConversationTurn(
                role=t.role,
                content=t.content,
                merchant_id=t.merchant_id,
                order_id=t.order_id,
            )
            for t in req.history
        ),
    )


@router.post("/v1/assistant/query", response_model=schemas.AssistantQueryResponse)
def assistant_query(
    payload: schemas.AssistantQueryRequest,
    service: AssistantService = Depends(get_assistant_service),
) -> dict:
    result = service.query(_to_assistant_query(payload))
    return asdict(result)


@router.post("/v1/assistant/query/stream")
def assistant_query_stream(
    payload: schemas.AssistantQueryRequest,
    service: AssistantService = Depends(get_assistant_service),
) -> StreamingResponse:
    """Stream structured progress events followed by the final AssistantQueryResponse as NDJSON."""
    result = service.query(_to_assistant_query(payload))
    serialized = asdict(result)

    def _event_stream() -> Iterator[str]:
        for ev in serialized.get("progress_events", ()):
            yield json.dumps({"type": "progress", "event": ev}, ensure_ascii=False) + "\n"
        yield json.dumps({"type": "final", "response": serialized}, ensure_ascii=False) + "\n"

    return StreamingResponse(_event_stream(), media_type="application/x-ndjson")


@router.get(
    "/v1/assistant/investigations/{investigation_id}",
    response_model=schemas.InvestigationReportDto,
)
def get_investigation(
    investigation_id: str,
    merchant_id: str = Query(..., description="Merchant scope required to read investigation report"),
    service: AssistantService = Depends(get_assistant_service),
) -> dict:
    report = service.get_investigation(investigation_id, merchant_id=merchant_id)
    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy báo cáo điều tra trong phạm vi cửa hàng được cấp quyền.",
        )
    return asdict(report)
