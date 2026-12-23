"""Application ports (DI protocols) and persistence DTOs.

Infrastructure adapters (SQLite, Neon Postgres, dataset loaders, AI clients)
implement these structural protocols so upper layers never depend on concrete I/O.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.domain.kpi import KpiBundle
from app.domain.models import Contract, Dataset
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


class ContractSource(Protocol):
    def contracts_for_merchant(self, merchant_id: str) -> tuple[Contract, ...]: ...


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

    def channel_advisory_inputs(self, merchant_id: str) -> dict | None: ...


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


class NotificationPort(Protocol):
    """Outbound notification adapter for Zalo/Email webhook or sandbox audit delivery."""

    def send(
        self,
        *,
        channel: str,
        merchant_id: str,
        subject: str,
        message: str,
        metadata: dict,
    ) -> dict: ...


class ZaloBotClientPort(Protocol):
    """Outbound HTTP adapter for Zalo Bot Platform API (sendMessage, setWebhook)."""

    def is_configured(self) -> bool: ...

    def send_message(
        self,
        *,
        chat_id: str,
        text: str,
        preserve_literal: str | None = None,
    ) -> dict: ...

    def set_webhook(self, *, url: str, secret_token: str) -> dict: ...


class OpsWriteRepository(Protocol):
    """Persistent operations port for policies, approvals, manual closures, MCP sim, and alerts."""

    def get_merchant_meta(self, merchant_id: str) -> dict | None: ...

    def get_policy(self, merchant_id: str) -> dict | None: ...

    def set_policy(
        self,
        *,
        merchant_id: str,
        approval_policy: str,
        updated_by: str,
        updated_at: str,
    ) -> dict: ...

    def get_order_ops_snapshot(self, order_id: str) -> dict | None: ...

    def find_approval_by_idempotency_key(self, idempotency_key: str) -> dict | None: ...

    def list_order_approvals(self, order_id: str) -> list[dict]: ...

    def list_merchant_approver_names(self, merchant_id: str) -> list[str]: ...

    def record_approval(
        self,
        *,
        approval_id: str,
        order_id: str,
        merchant_id: str,
        approval_policy: str,
        step: int,
        status: str,
        approver_1: str,
        approver_2: str | None,
        expected_exposure_vnd: int,
        note: str,
        idempotency_key: str | None,
        at: str,
        audit_actor: str,
        audit_action: str,
    ) -> dict: ...

    def record_manual_close(
        self,
        *,
        closure_id: str,
        order_id: str,
        merchant_id: str,
        root_cause_code: str,
        open_exposure_vnd: int,
        reason: str,
        confirmed_step2: bool,
        closed_by: str,
        closed_at: str,
    ) -> dict: ...

    def get_daily_summary_inputs(self, merchant_id: str) -> dict | None: ...

    def append_simulated_orders(
        self,
        *,
        merchant_id: str,
        rows: list[dict],
        actor: str,
        at: str,
    ) -> dict: ...

    def reset_simulated_orders(
        self,
        *,
        merchant_id: str,
        actor: str,
        at: str,
    ) -> dict: ...

    def list_simulated_orders(self, merchant_id: str) -> list[dict]: ...

    def find_alert_by_dedupe_key(
        self, merchant_id: str, dedupe_key: str
    ) -> dict | None: ...

    def record_alert_dispatch(
        self,
        *,
        dispatch_id: str,
        merchant_id: str,
        channel: str,
        dedupe_key: str,
        status: str,
        summary_text: str,
        dispatched_at: str,
        actor: str,
    ) -> dict: ...
