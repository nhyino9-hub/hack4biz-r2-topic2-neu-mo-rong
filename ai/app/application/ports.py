"""Application ports for external LLM providers."""

from __future__ import annotations

from typing import Protocol


class LlmProviderPort(Protocol):
    def generate_text(self, prompt: str) -> str: ...
