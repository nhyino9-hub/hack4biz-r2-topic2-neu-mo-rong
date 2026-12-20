"""Application ports (DI protocols) and persistence DTOs.

Infrastructure adapters (SQLite, Neon Postgres, dataset loaders, AI clients)
implement these structural protocols so upper layers never depend on concrete I/O.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.domain.kpi import KpiBundle
from app.domain.models import Dataset
from app.domain.reconciliation import ReconciledOrder, ReconciliationEngine


@dataclass(frozen=True)
class PersistStats:
    batch_id: str
    computed_at: str
    results: int
    evidence_links: int
    proposals: int
    kpi_rows: int
    ageing_rows: int
    non_revenue_rows: int


@dataclass(frozen=True)
class PersistMeta:
    dataset_hash: str
    as_of_date: date
    contract_version: str
    rule_version: str


class DatasetSource(Protocol):
    def load(self) -> Dataset: ...


class ReconciliationWriter(Protocol):
    def initialize(self) -> None: ...

    def persist(
        self,
        dataset: Dataset,
        engine: ReconciliationEngine,
        results: list[ReconciledOrder],
        bundle: KpiBundle,
        meta: PersistMeta,
    ) -> PersistStats: ...


class MerchantReadRepository(Protocol):
    def ensure_ready(self) -> None: ...

    def merchants(self) -> list[dict]: ...

    def dashboard(self, merchant_id: str) -> dict | None: ...

    def orders(self, merchant_id: str) -> list[dict] | None: ...

    def order(self, order_id: str) -> dict | None: ...

    def audit_logs(self, merchant_id: str) -> list[dict] | None: ...

    def consent(self, merchant_id: str) -> dict | None: ...


class ConsentWriteRepository(Protocol):
    """Separate write/purpose-read port for persisted consent & audit logs (preserves MerchantReadRepository)."""

    def record_consent(
        self,
        *,
        merchant_id: str,
        purpose: str,
        granted: bool,
        actor_label: str,
        representative_name: str,
    ) -> dict: ...

    def get_purpose_consents(self, merchant_id: str) -> dict | None: ...


class AiAdvisorPort(Protocol):
    """Port for B3 + V2 AI Service integration (implemented in infrastructure)."""

    def explain_order(self, order_payload: dict) -> dict: ...

    def generate_draft(self, draft_payload: dict) -> dict: ...

    def suggest_vpbank(self, order_payload: dict) -> dict: ...

    def advise_vpbank(self, advisory_payload: dict) -> dict: ...

    def summarize_period(self, summary_payload: dict) -> dict: ...

    def summarize_cashflow(self, cashflow_payload: dict) -> dict: ...

    def assistant_query(self, query_payload: dict) -> dict: ...

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict | None: ...
