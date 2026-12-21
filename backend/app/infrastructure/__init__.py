"""Infrastructure adapters for external internal services (AI Service HTTP client)."""

from __future__ import annotations

from app.infrastructure.ai_adapters import (
    AiUnavailable,
    AiUnavailableError,
    HttpAiAdvisorAdapter,
    MockAiAdvisor,
)
from app.infrastructure.ai_client import HttpAiClientAdapter

__all__ = [
    "AiUnavailable",
    "AiUnavailableError",
    "HttpAiAdvisorAdapter",
    "HttpAiClientAdapter",
    "MockAiAdvisor",
]
