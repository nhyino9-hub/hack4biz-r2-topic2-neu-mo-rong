"""FastAPI dependency providers resolving services via thread-safe lazy AiContainer."""

from __future__ import annotations

import threading
from typing import Any

from fastapi import Depends, Request

from app.application.advisor_service import OrderAdvisorService
from app.application.assistant_service import AssistantService
from app.application.summary_service import SummaryAdvisorService
from app.application.vpbank_service import VpbankAdvisorService
from app.container import AiContainer, build_ai_container

_CONTAINER_LOCK = threading.Lock()


def resolve_ai_container(fastapi_app: Any) -> AiContainer:
    configured: AiContainer | None = getattr(fastapi_app.state, "container", None)
    if configured is not None:
        return configured
    with _CONTAINER_LOCK:
        configured = getattr(fastapi_app.state, "container", None)
        if configured is None:
            configured = build_ai_container()
            fastapi_app.state.container = configured
        return configured


def get_ai_container(request: Request) -> AiContainer:
    return resolve_ai_container(request.app)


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
