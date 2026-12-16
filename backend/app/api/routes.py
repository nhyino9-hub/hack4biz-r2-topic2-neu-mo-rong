from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from app.api import schemas
from app.config import Config
from app.persistence.queries import ReadQueries

router = APIRouter()


def get_queries() -> ReadQueries:
    config = Config.from_env()
    if not config.output_db.is_file():
        raise HTTPException(
            status_code=503,
            detail="output database not initialized; run `python -m app.cli run`",
        )
    queries = ReadQueries(config.output_db)
    try:
        queries.merchant_exists("__probe__")
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail="output database not initialized or unreadable; run `python -m app.cli run`",
        ) from exc
    return queries


@router.get("/health", response_model=schemas.HealthResponse)
def health() -> dict:
    return {"status": "ok"}


@router.get("/api/merchants", response_model=list[schemas.Merchant])
def list_merchants(queries: ReadQueries = Depends(get_queries)) -> list[dict]:
    return queries.merchants()


@router.get(
    "/api/merchants/{merchant_id}/dashboard",
    response_model=schemas.MerchantDashboard,
)
def merchant_dashboard(
    merchant_id: str, queries: ReadQueries = Depends(get_queries)
) -> dict:
    dashboard = queries.dashboard(merchant_id)
    if dashboard is None:
        raise HTTPException(status_code=404, detail="merchant not found")
    return dashboard


@router.get(
    "/api/merchants/{merchant_id}/orders",
    response_model=list[schemas.OrderSummary],
)
def merchant_orders(
    merchant_id: str, queries: ReadQueries = Depends(get_queries)
) -> list[dict]:
    orders = queries.orders(merchant_id)
    if orders is None:
        raise HTTPException(status_code=404, detail="merchant not found")
    return orders


@router.get("/api/orders/{order_id}", response_model=schemas.OrderDetail)
def order_detail(
    order_id: str, queries: ReadQueries = Depends(get_queries)
) -> dict:
    order = queries.order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    return order


@router.get(
    "/api/merchants/{merchant_id}/audit-logs",
    response_model=list[schemas.AuditLogEntry],
)
def merchant_audit_logs(
    merchant_id: str, queries: ReadQueries = Depends(get_queries)
) -> list[dict]:
    logs = queries.audit_logs(merchant_id)
    if logs is None:
        raise HTTPException(status_code=404, detail="merchant not found")
    return logs


@router.get(
    "/api/merchants/{merchant_id}/consent",
    response_model=schemas.MerchantConsent,
)
def merchant_consent(
    merchant_id: str, queries: ReadQueries = Depends(get_queries)
) -> dict:
    consent = queries.consent(merchant_id)
    if consent is None:
        raise HTTPException(status_code=404, detail="merchant not found")
    return consent
