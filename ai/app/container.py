"""Composition root for the AI service."""

from __future__ import annotations

from dataclasses import dataclass

from app.application.advisor_service import AdvisorService
from app.application.ports import LlmProviderPort
from app.config import AiConfig
from app.infrastructure.mock_llm import MockLlmAdapter


@dataclass(frozen=True)
class AiContainer:
    config: AiConfig
    llm_provider: LlmProviderPort | None = None

    def get_llm_provider(self) -> LlmProviderPort:
        if self.llm_provider is not None:
            return self.llm_provider
        return MockLlmAdapter()

    def get_advisor_service(self) -> AdvisorService:
        return AdvisorService(llm_provider=self.get_llm_provider())


def build_ai_container(
    config: AiConfig | None = None,
    *,
    llm_provider: LlmProviderPort | None = None,
) -> AiContainer:
    resolved = config if config is not None else AiConfig.from_env()
    return AiContainer(config=resolved, llm_provider=llm_provider)
