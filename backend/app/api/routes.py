from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Body, Depends, Query

from app.api import schemas
from app.api.dependencies import get_ai_bridge_service, get_query_service
from app.application.ai_bridge_service import AiBridgeService
from app.application.query_service import MerchantQueryService

router = APIRouter()


@router.get("/health", response_model=schemas.HealthResponse)
def health() -> dict:
    return {"status": "ok"}


@router.get("/api/merchants", response_model=list[schemas.Merchant])
def list_merchants(
    service: MerchantQueryService = Depends(get_query_service),
) -> list[dict]:
    return service.list_merchants()


@router.get(
    "/api/merchants/{merchant_id}/dashboard",
    response_model=schemas.MerchantDashboard,
)
def merchant_dashboard(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> dict:
    return service.get_dashboard(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/orders",
    response_model=list[schemas.OrderSummary],
)
def merchant_orders(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> list[dict]:
    return service.list_orders(merchant_id)


@router.get("/api/orders/{order_id}", response_model=schemas.OrderDetail)
def order_detail(
    order_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> dict:
    return service.get_order(order_id)


@router.get(
    "/api/merchants/{merchant_id}/audit-logs",
    response_model=list[schemas.AuditLogEntry],
)
def merchant_audit_logs(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> list[dict]:
    return service.list_audit_logs(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/consent",
    response_model=schemas.MerchantConsent,
)
def merchant_consent(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> dict:
    return service.get_consent(merchant_id)


# --- B3 & V2 Contextual AI Assistant Bridge ---


@router.post("/api/orders/{order_id}/explain")
def explain_order_ai(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.explain_order(order_id, payload)


@router.post("/api/orders/{order_id}/draft")
def draft_order_ai(
    order_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    draft_type = str(payload.get("draft_type") or "claim")
    return service.generate_draft(order_id, draft_type, payload)


@router.post("/api/orders/{order_id}/vpbank-suggestion")
def suggest_vpbank_ai(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.suggest_vpbank(order_id, payload)


@router.post("/api/merchants/{merchant_id}/vpbank-advisory")
def advise_vpbank_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.advise_vpbank(merchant_id, payload)


@router.post("/api/merchants/{merchant_id}/period-summary")
def period_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.summarize_period(merchant_id, payload)


@router.post("/api/merchants/{merchant_id}/cashflow-summary")
def cashflow_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.summarize_cashflow(merchant_id, payload)


@router.post("/api/assistant/query")
def assistant_query_ai(
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.assistant_query(payload)


@router.get("/api/assistant/investigations/{investigation_id}")
def get_assistant_investigation(
    investigation_id: str,
    merchant_id: str = Query(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.get_investigation(investigation_id, merchant_id=merchant_id)
