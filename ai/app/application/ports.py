"""Application ports for LLM providers, local RAG, and V2 pluggable Agent Harness (AD-1, AD-5, AD-6)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Protocol

from app.domain.models import (
    CaseLifecycleStats,
    ChannelEvaluationInput,
    ChoiceResult,
    DiscrepancyProof,
    InvestigationReport,
    KnowledgeChunk,
    KnowledgeShelf,
    NoulResult,
    OrderContext,
    PeriodOverviewMetrics,
    SandboxQueryResult,
    ScoreResult,
    SnapshotData,
)


class LlmProviderPort(Protocol):
    """Legacy Story 1 text-generation port (retained for backward compatibility)."""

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


class EmbeddingPort(Protocol):
    """Text embedding port for Step 1 FAQ semantic matching."""

    def embed(
        self,
        texts: Sequence[str],
        *,
        timeout_seconds: float = 5.0,
    ) -> list[list[float]]: ...


# --- V2 Pluggable Ports (Local-First -> HTTP Backend / Codex CLI Swappable via container.py) ---


class ToolGatewayPort(Protocol):
    """Read-only business data & snapshot gateway (LocalDatasetToolAdapter now -> HTTP Backend later)."""

    def get_order_context(
        self,
        merchant_id: str,
        order_id: str,
    ) -> OrderContext | None: ...

    def get_period_metrics(
        self,
        merchant_id: str,
        *,
        period_from: str | None = None,
        period_to: str | None = None,
        channel_code: str | None = None,
    ) -> PeriodOverviewMetrics | None: ...

    def get_anomaly_summary(
        self,
        merchant_id: str,
        *,
        channel_code: str | None = None,
        root_cause_code: str | None = None,
        priority: str | None = None,
        approval_status: str | None = None,
        period_from: str | None = None,
        period_to: str | None = None,
    ) -> dict[str, Any] | None: ...

    def get_case_stats(
        self,
        merchant_id: str,
        *,
        period_from: str,
        period_to: str,
        channel_code: str | None = None,
        root_cause_code: str | None = None,
        owner_team: str | None = None,
        mode: str = "standard",
    ) -> CaseLifecycleStats: ...

    def get_approval_status(
        self,
        merchant_id: str,
        order_id: str,
    ) -> dict[str, Any] | None: ...

    def get_channel_evaluations(
        self,
        merchant_id: str,
    ) -> list[ChannelEvaluationInput]: ...

    def get_rm_portfolio_summary(
        self,
        authorized_merchant_ids: Sequence[str],
    ) -> list[dict[str, Any]]: ...

    def create_snapshot(
        self,
        merchant_id: str,
        *,
        order_id: str | None = None,
        as_of_date: str | None = None,
    ) -> SnapshotData | None: ...


class SandboxRunnerPort(Protocol):
    """Read-only isolated calculation sandbox (SQLite :memory: now -> DuckDB/Container later)."""

    def execute_readonly_sql(
        self,
        snapshot: SnapshotData,
        sql: str,
        params: Sequence[Any] = (),
        *,
        max_rows: int = 200,
        timeout_seconds: float = 2.0,
    ) -> SandboxQueryResult: ...

    def verify_shadow_ledger(
        self,
        snapshot: SnapshotData,
        order_id: str,
    ) -> list[DiscrepancyProof]: ...


class InvestigationRuntimePort(Protocol):
    """Pluggable Agent Harness runtime (PythonAgentHarnessRuntime now -> CodexCliAdapter later)."""

    def investigate(
        self,
        *,
        merchant_id: str,
        order_id: str | None,
        question: str,
        as_of_date: str | None = None,
        timeout_seconds: float = 20.0,
    ) -> InvestigationReport: ...
