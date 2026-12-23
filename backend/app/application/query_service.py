"""Application query use-cases for merchant reconciliation read endpoints."""

from __future__ import annotations

from datetime import date

from app.application.errors import ResourceNotFoundError
from app.application.ports import ContractSource, MerchantReadRepository
from app.domain.channel_advisory import (
    ChannelFlowAggregate,
    build_channel_advisory,
)


class MerchantQueryService:
    """Orchestrates read-only merchant and order queries over an injected repository."""

    def __init__(
        self,
        repository: MerchantReadRepository,
        contract_source: ContractSource | None = None,
        default_as_of_date: date | None = None,
    ) -> None:
        self._repository = repository
        self._contract_source = contract_source
        self._default_as_of_date = default_as_of_date or date(2026, 12, 2)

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

    def get_channel_advisory(self, merchant_id: str) -> dict:
        self._repository.ensure_ready()
        inputs = self._repository.channel_advisory_inputs(merchant_id)
        if inputs is None:
            raise ResourceNotFoundError("merchant not found")
        raw_as_of = inputs.get("as_of_date")
        as_of_dt = (
            date.fromisoformat(str(raw_as_of)[:10])
            if raw_as_of
            else self._default_as_of_date
        )
        contracts = (
            self._contract_source.contracts_for_merchant(merchant_id)
            if self._contract_source is not None
            else ()
        )
        flow_aggregates = [
            ChannelFlowAggregate(
                channel_code=str(row["channel_code"]),
                provider_code=str(row["provider_code"]),
                method_code=str(row["method_code"]),
                orders=int(row["orders"]),
                matched_orders=int(row["matched_orders"]),
                in_transit_orders=int(row["in_transit_orders"]),
                exception_orders=int(row["exception_orders"]),
                customer_payable_vnd=int(row["customer_payable_vnd"]),
                processing_fee_vnd=int(row.get("processing_fee_vnd", 0)),
                commission_vnd=int(row.get("commission_vnd", 0)),
                withholding_vnd=int(row.get("withholding_vnd", 0)),
                fee_overcharge_orders=int(row.get("fee_overcharge_orders", 0)),
                late_or_hold_orders=int(row.get("late_or_hold_orders", 0)),
                transfer_unmatched_orders=int(row.get("transfer_unmatched_orders", 0)),
                at_risk_exposure_vnd=int(row.get("at_risk_exposure_vnd", 0)),
                positive_overdue_exposure_vnd=int(
                    row.get("positive_overdue_exposure_vnd", 0)
                ),
                ageing_0_7_vnd=int(row.get("ageing_0_7_vnd", 0)),
                ageing_8_14_vnd=int(row.get("ageing_8_14_vnd", 0)),
                ageing_15_30_vnd=int(row.get("ageing_15_30_vnd", 0)),
                ageing_gt_30_vnd=int(row.get("ageing_gt_30_vnd", 0)),
                fee_base_vnd=row.get("fee_base_vnd"),
                bookkeeping_only_orders=int(row.get("bookkeeping_only_orders", 0)),
                domestic_card_orders=int(row.get("domestic_card_orders", 0)),
                domestic_card_payable_vnd=int(row.get("domestic_card_payable_vnd", 0)),
                domestic_card_fee_vnd=int(row.get("domestic_card_fee_vnd", 0)),
                other_card_orders=int(row.get("other_card_orders", 0)),
            )
            for row in inputs.get("flows", [])
        ]
        return build_channel_advisory(
            merchant_id=merchant_id,
            as_of_date=as_of_dt,
            flows=flow_aggregates,
            contracts=contracts,
            observation_days=int(inputs.get("observation_days", 90)),
        )
