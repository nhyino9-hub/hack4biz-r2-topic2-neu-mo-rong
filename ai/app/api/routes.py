"""Top-level API router aggregating /health, V1 flows (1–3), and V2 Contextual Assistant."""

from __future__ import annotations

from fastapi import APIRouter

from app.api import schemas
from app.api.routes_assistant import router as assistant_router
from app.api.routes_orders import router as orders_router
from app.api.routes_summary import router as summary_router
from app.api.routes_vpbank import router as vpbank_router

router = APIRouter()


@router.get("/health", response_model=schemas.HealthResponse)
def health() -> dict:
    return {"status": "ok"}


router.include_router(orders_router)
router.include_router(vpbank_router)
router.include_router(summary_router)
router.include_router(assistant_router)
