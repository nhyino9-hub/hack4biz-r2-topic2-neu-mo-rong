"""FastAPI dependency providers backed by the application container."""

from __future__ import annotations

from fastapi import Depends, Request

from app.application.ai_bridge_service import AiBridgeService
from app.application.query_service import MerchantQueryService
from app.container import AppContainer, build_container


def get_container(request: Request) -> AppContainer:
    configured: AppContainer | None = getattr(request.app.state, "container", None)
    if configured is not None:
        return configured
    return build_container()


def get_query_service(
    container: AppContainer = Depends(get_container),
) -> MerchantQueryService:
    return container.get_query_service()


def get_ai_bridge_service(
    container: AppContainer = Depends(get_container),
) -> AiBridgeService:
    return container.get_ai_bridge_service()
