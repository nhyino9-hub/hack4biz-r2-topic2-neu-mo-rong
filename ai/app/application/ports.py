"""Application ports for external LLM providers and local RAG retrieval (AD-1, AD-5, AD-6)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Protocol

from app.domain.models import (
    ChoiceResult,
    KnowledgeChunk,
    KnowledgeShelf,
    NoulResult,
    ScoreResult,
)


class LlmProviderPort(Protocol):
    """Legacy Story 1 text-generation port (retained through Story 1.1; migrated in Story 1.2)."""

    def generate_text(self, prompt: str) -> str: ...


class FastDecisionPort(Protocol):
    """System 1 fast, typed decision primitives and fast structured JSON generation (AD-5)."""

    def noul(
        self,
        context: str,
        statement: str,
        *,
        timeout_seconds: float,
    ) -> NoulResult: ...

    def choice(
        self,
        context: str,
        options: Sequence[str],
        instruction: str,
        *,
        timeout_seconds: float,
    ) -> ChoiceResult: ...

    def score(
        self,
        context: str,
        rubric: str,
        *,
        scale_min: int = 1,
        scale_max: int = 5,
        timeout_seconds: float,
    ) -> ScoreResult: ...

    def generate_fast_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        *,
        schema_name: str,
        timeout_seconds: float,
    ) -> dict[str, Any]: ...


class SlowReasonerPort(Protocol):
    """System 2 deep structured JSON reasoning and Vietnamese text drafting (AD-5)."""

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        *,
        schema_name: str,
        timeout_seconds: float,
    ) -> dict[str, Any]: ...


class KnowledgeRetrieverPort(Protocol):
    """Dual-shelf local structured RAG retriever port (AD-6)."""

    def retrieve(
        self,
        shelf: KnowledgeShelf,
        *,
        keys: Mapping[str, str] | None = None,
        query: str = "",
        top_k: int = 4,
    ) -> list[KnowledgeChunk]: ...
