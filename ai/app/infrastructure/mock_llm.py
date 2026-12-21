"""Deterministic fallback LLM adapter implementing LlmProviderPort."""

from __future__ import annotations


class MockLlmAdapter:
    def generate_text(self, prompt: str) -> str:
        return f"[Mock LLM] {prompt}"
