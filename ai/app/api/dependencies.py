from __future__ import annotations

from fastapi import Depends, Request

from app.application.advisor_service import AdvisorService
from app.container import AiContainer, build_ai_container


def get_ai_container(request: Request) -> AiContainer:
    configured: AiContainer | None = getattr(request.app.state, "container", None)
    if configured is not None:
        return configured
    return build_ai_container()


def get_advisor_service(
    container: AiContainer = Depends(get_ai_container),
) -> AdvisorService:
    return container.get_advisor_service()
