"""Application ports (DI protocols) and persistence DTOs.

Infrastructure adapters (SQLite, Neon Postgres, dataset loaders, AI clients)
implement these structural protocols so upper layers never depend on concrete I/O.
"""

from __future__ import annotations

from contextlib import AbstractContextManager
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

    def channel_inputs(self, merchant_id: str) -> dict | None: ...

    def cashflow_inputs(self, merchant_id: str) -> dict | None: ...


class AiAdvisorPort(Protocol):
    """Port for B3 + V2 AI Service integration (implemented in infrastructure)."""

    def explain_order(self, order_payload: dict) -> dict: ...

    def draft_order(self, order_payload: dict) -> dict: ...

    def generate_draft(self, draft_payload: dict) -> dict: ...

    def suggest_vpbank(self, order_payload: dict) -> dict: ...

    def advise_vpbank(self, advisory_payload: dict) -> dict: ...

    def summarize_period(self, summary_payload: dict) -> dict: ...

    def summarize_cashflow(self, cashflow_payload: dict) -> dict: ...

    def assistant_query(self, query_payload: dict) -> dict: ...

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict | None: ...


class WriteTransaction(Protocol):
    def get_actor(self, actor_id: str) -> dict | None: ...

    def list_actors(self, merchant_id: str | None = None) -> list[dict]: ...

    def get_role(self, role_id: str) -> dict | None: ...

    def list_roles(self, merchant_id: str) -> list[dict]: ...

    def get_role_by_name(
        self, merchant_id: str, name: str, exclude_role_id: str | None = None
    ) -> dict | None: ...

    def insert_role(
        self,
        merchant_id: str,
        role_id: str,
        name: str,
        is_template: bool,
        permissions: list[str],
    ) -> None: ...

    def update_role(
        self,
        role_id: str,
        merchant_id: str,
        name: str,
        permissions: list[str],
    ) -> bool: ...

    def delete_role(self, role_id: str, merchant_id: str) -> bool: ...

    def count_role_actors(self, role_id: str) -> int: ...

    def assign_actor_role(
        self, actor_id: str, merchant_id: str, role_id: str
    ) -> bool: ...

    def get_approval_policy(self, merchant_id: str) -> str: ...

    def set_approval_policy(self, merchant_id: str, policy: str) -> None: ...

    def reset_roles_and_policy(self) -> None: ...

    def get_order(self, order_id: str) -> dict | None: ...

    def get_proposal(self, action_id: str) -> dict | None: ...

    def get_latest_proposal(self, order_id: str) -> dict | None: ...

    def list_decisions(self, action_id: str) -> list[dict]: ...

    def get_consent(self, merchant_id: str) -> dict | None: ...

    def find_idempotency(
        self, actor_id: str, endpoint: str, key: str
    ) -> dict | None: ...

    def update_proposal(
        self, action_id: str, expected_version: int, fields: dict
    ) -> bool: ...

    def insert_decision(
        self,
        action_id: str,
        level: int,
        actor_id: str,
        decision: str,
        note: str | None,
        created_at: str,
    ) -> None: ...

    def insert_audit(self, entry: dict) -> None: ...

    def insert_ai_analysis(self, entry: dict) -> None: ...

    def insert_idempotency(
        self,
        actor_id: str,
        endpoint: str,
        key: str,
        request_hash: str,
        response_status: int,
        response_body: dict,
        created_at: str,
    ) -> None: ...

    def insert_wait(
        self,
        order_id: str,
        merchant_id: str,
        actor_id: str,
        note: str | None,
        created_at: str,
    ) -> None: ...

    def upsert_consent(
        self,
        merchant_id: str,
        purpose: str,
        granted: bool,
        updated_by: str,
        updated_at: str,
    ) -> None: ...

    def sync_result_status(
        self, order_id: str, as_of_date: str, rule_version: str, status: str
    ) -> None: ...

    def clear_proposal_decisions(self) -> None: ...

    def reset_action_proposals(self) -> None: ...

    def clear_idempotency_keys(self) -> None: ...

    def clear_wait_confirmations(self) -> None: ...

    def reset_merchant_consents(self) -> None: ...

    def sync_reconciliation_approval_statuses(self) -> None: ...

    def merchant_exists(self, merchant_id: str) -> bool: ...


class WriteRepository(Protocol):
    def transaction(self) -> AbstractContextManager[WriteTransaction]: ...
