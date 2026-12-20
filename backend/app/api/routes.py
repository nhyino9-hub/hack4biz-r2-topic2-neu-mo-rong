from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api import schemas
from app.api.dependencies import get_query_service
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
