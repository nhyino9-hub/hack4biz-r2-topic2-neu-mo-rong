"""FastAPI dependency providers backed by the application container."""

from __future__ import annotations

from fastapi import Depends, Request

from app.application.ai_bridge_service import AiBridgeService
from app.application.ai_service import AiService
from app.application.cashflow_service import CashflowService
from app.application.channel_service import ChannelScoreService
from app.application.query_service import MerchantQueryService
from app.application.write_service import WriteService
from app.container import AppContainer, build_container


def get_container(request: Request) -> AppContainer:
    configured: AppContainer | None = getattr(request.app.state, "container", None)
    if configured is not None:
        return configured
    return build_container()


def get_demo_mode(
    container: AppContainer = Depends(get_container),
) -> bool:
    return container.config.demo_mode


def get_query_service(
    container: AppContainer = Depends(get_container),
) -> MerchantQueryService:
    return container.get_query_service()


def get_ai_bridge_service(
    container: AppContainer = Depends(get_container),
) -> AiBridgeService:
    return container.get_ai_bridge_service()


def get_write_service(
    container: AppContainer = Depends(get_container),
) -> WriteService:
    return container.get_write_service()


def get_channel_score_service(
    container: AppContainer = Depends(get_container),
) -> ChannelScoreService:
    return container.get_channel_score_service()


def get_ai_service(
    container: AppContainer = Depends(get_container),
) -> AiService:
    return container.get_ai_service()


def get_cashflow_service(
    container: AppContainer = Depends(get_container),
) -> CashflowService:
    return container.get_cashflow_service()
