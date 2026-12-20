"""FastAPI dependency providers resolving services via thread-safe lazy AiContainer."""

from __future__ import annotations

import threading

from fastapi import Depends, Request

from app.application.advisor_service import OrderAdvisorService
from app.application.assistant_service import AssistantService
from app.application.summary_service import SummaryAdvisorService
from app.application.vpbank_service import VpbankAdvisorService
from app.container import AiContainer, build_ai_container

_CONTAINER_LOCK = threading.Lock()


def get_ai_container(request: Request) -> AiContainer:
    configured: AiContainer | None = getattr(request.app.state, "container", None)
    if configured is not None:
        return configured
    with _CONTAINER_LOCK:
        configured = getattr(request.app.state, "container", None)
        if configured is None:
            configured = build_ai_container()
            request.app.state.container = configured
        return configured


def get_advisor_service(
    container: AiContainer = Depends(get_ai_container),
) -> OrderAdvisorService:
    return container.get_advisor_service()


def get_vpbank_service(
    container: AiContainer = Depends(get_ai_container),
) -> VpbankAdvisorService:
    return container.get_vpbank_service()


def get_summary_service(
    container: AiContainer = Depends(get_ai_container),
) -> SummaryAdvisorService:
    return container.get_summary_service()


def get_assistant_service(
    container: AiContainer = Depends(get_ai_container),
) -> AssistantService:
    return container.get_assistant_service()
