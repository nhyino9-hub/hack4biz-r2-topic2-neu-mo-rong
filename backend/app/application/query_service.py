"""Application query use-cases for merchant reconciliation read endpoints."""

from __future__ import annotations

from app.application.errors import ResourceNotFoundError
from app.application.ports import MerchantReadRepository


class MerchantQueryService:
    """Orchestrates read-only merchant and order queries over an injected repository."""

    def __init__(self, repository: MerchantReadRepository) -> None:
        self._repository = repository

    def list_merchants(self) -> list[dict]:
        self._repository.ensure_ready()
        return self._repository.merchants()

    def get_dashboard(self, merchant_id: str) -> dict:
        self._repository.ensure_ready()
        dashboard = self._repository.dashboard(merchant_id)
        if dashboard is None:
            raise ResourceNotFoundError("merchant not found")
        return dashboard

    def list_orders(self, merchant_id: str) -> list[dict]:
        self._repository.ensure_ready()
        orders = self._repository.orders(merchant_id)
        if orders is None:
            raise ResourceNotFoundError("merchant not found")
        return orders

    def get_order(self, order_id: str) -> dict:
        self._repository.ensure_ready()
        order = self._repository.order(order_id)
        if order is None:
            raise ResourceNotFoundError("order not found")
        return order

    def list_audit_logs(self, merchant_id: str) -> list[dict]:
        self._repository.ensure_ready()
        logs = self._repository.audit_logs(merchant_id)
        if logs is None:
            raise ResourceNotFoundError("merchant not found")
        return logs

    def get_consent(self, merchant_id: str) -> dict:
        self._repository.ensure_ready()
        consent = self._repository.consent(merchant_id)
        if consent is None:
            raise ResourceNotFoundError("merchant not found")
        return consent
