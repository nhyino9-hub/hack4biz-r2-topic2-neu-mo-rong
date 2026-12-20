from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from app.domain.calendar import add_business_days, base_date, is_overdue
from app.domain.contracts import ContractBook
from app.domain.money import bps_fee
from app.domain.models import (
    CodShipment,
    Contract,
    Dataset,
    Payment,
    SalesOrder,
    SettlementLine,
)


@dataclass(frozen=True)
class PayoutResult:
    order_id: str
    merchant_id: str
    channel_code: str
    provider_code: str
    method_code: str
    rail_code: str
    contract_id: str | None
    seller_basis_vnd: int
    customer_payable_vnd: int
    processing_fee_vnd: int | None
    commission_vnd: int | None
    withholding_vnd: int | None
    shipping_merchant_vnd: int
    contractual_net_vnd: int | None
    estimated_net_vnd: int | None
    rail_assumption: bool
    expected_payout_date: date | None
    captured: bool
    capture_source: str
    transaction_at: datetime | None
    base_date: date | None
    sla_business_days: int | None
    cutoff_hour: int | None
    overdue: bool


@dataclass(frozen=True)
class _Capture:
    captured: bool
    source: str
    successes: tuple[Payment, ...]
    payments: tuple[Payment, ...]
    cod: CodShipment | None
    sale_lines: tuple[SettlementLine, ...]


class PayoutEngine:
    def __init__(self, dataset: Dataset, as_of_date: date):
        self.dataset = dataset
        self.as_of_date = as_of_date
        self._book = ContractBook(dataset.contracts)
        self._payments_by_order = self._index_payments()
        self._sale_lines_by_ref = self._index_sale_lines()
        self._recorded_missing_contracts: set[str] = set()

    def compute(self, order_id: str) -> PayoutResult:
        order = self.dataset.orders[order_id]
        capture = self._capture(order)
        provider, method, transaction_at = self._instrument(order, capture)

        seller_basis = (order.gmv_vnd or 0) - (order.discount_merchant_vnd or 0)
        customer_payable = (
            seller_basis
            - (order.discount_platform_vnd or 0)
            + (order.shipping_customer_vnd or 0)
        )
        shipping_merchant = order.shipping_merchant_vnd or 0

        if not capture.captured:
            return PayoutResult(
                order_id=order.order_id,
                merchant_id=order.merchant_id,
                channel_code=order.channel_code,
                provider_code=provider,
                method_code=method,
                rail_code="",
                contract_id=None,
                seller_basis_vnd=seller_basis,
                customer_payable_vnd=customer_payable,
                processing_fee_vnd=None,
                commission_vnd=None,
                withholding_vnd=None,
                shipping_merchant_vnd=shipping_merchant,
                contractual_net_vnd=None,
                estimated_net_vnd=None,
                rail_assumption=False,
                expected_payout_date=None,
                captured=False,
                capture_source=capture.source,
                transaction_at=transaction_at,
                base_date=None,
                sla_business_days=None,
                cutoff_hour=None,
                overdue=False,
            )

        if seller_basis < 0 or customer_payable < 0:
            self._record_missing_contract(
                order.order_id,
                "negative_basis",
                f"seller_basis={seller_basis},customer_payable={customer_payable}",
            )
            return self._unknown_contract(
                order, provider, method, transaction_at, seller_basis, customer_payable, shipping_merchant
            )

        contract_date = order.order_time.date()
        rows = self._book.effective(order.merchant_id, provider, method, contract_date)
        if not rows:
            self._record_missing_contract(
                order.order_id,
                f"missing effective contract for {provider}/{method}",
                f"{order.merchant_id}:{provider}:{method}:{contract_date.isoformat()}",
            )
            return self._unknown_contract(
                order, provider, method, transaction_at, seller_basis, customer_payable, shipping_merchant
            )

        rail_assumption = False
        if provider == "ONEPAY" and method == "CARD":
            chosen, processing_fee, net, rail_assumption = self._select_card_rail(
                rows, customer_payable, capture, seller_basis, order, shipping_merchant
            )
        else:
            chosen = rows[-1]
            processing_fee = self._processing_fee(chosen, customer_payable)
            net = self._net(
                seller_basis, order, processing_fee, chosen, shipping_merchant
            )

        contractual_net = None if rail_assumption else net
        estimated_net = net if rail_assumption else None

        expected = None
        base = None
        if chosen.sla_business_days >= 0 and transaction_at is not None:
            base = base_date(transaction_at, chosen.cutoff_hour)
            expected = add_business_days(base, chosen.sla_business_days)

        policy = self.dataset.sla_policies.get((provider, method))
        grace = policy.grace_business_days if policy is not None else 1
        if grace < 0:
            raise ValueError(f"grace_business_days must be non-negative, got {grace}")
        overdue = expected is not None and is_overdue(self.as_of_date, expected, grace)

        return PayoutResult(
            order_id=order.order_id,
            merchant_id=order.merchant_id,
            channel_code=order.channel_code,
            provider_code=provider,
            method_code=method,
            rail_code=chosen.rail_code,
            contract_id=chosen.contract_id,
            seller_basis_vnd=seller_basis,
            customer_payable_vnd=customer_payable,
            processing_fee_vnd=processing_fee,
            commission_vnd=bps_fee(seller_basis, chosen.commission_bps),
            withholding_vnd=bps_fee(seller_basis, chosen.withholding_bps),
            shipping_merchant_vnd=shipping_merchant,
            contractual_net_vnd=contractual_net,
            estimated_net_vnd=estimated_net,
            rail_assumption=rail_assumption,
            expected_payout_date=expected,
            captured=True,
            capture_source=capture.source,
            transaction_at=transaction_at,
            base_date=base,
            sla_business_days=chosen.sla_business_days,
            cutoff_hour=chosen.cutoff_hour,
            overdue=overdue,
        )

    def _unknown_contract(
        self,
        order: SalesOrder,
        provider: str,
        method: str,
        transaction_at: datetime | None,
        seller_basis: int,
        customer_payable: int,
        shipping_merchant: int,
    ) -> PayoutResult:
        return PayoutResult(
            order_id=order.order_id,
            merchant_id=order.merchant_id,
            channel_code=order.channel_code,
            provider_code=provider,
            method_code=method,
            rail_code="",
            contract_id=None,
            seller_basis_vnd=seller_basis,
            customer_payable_vnd=customer_payable,
            processing_fee_vnd=None,
            commission_vnd=None,
            withholding_vnd=None,
            shipping_merchant_vnd=shipping_merchant,
            contractual_net_vnd=None,
            estimated_net_vnd=None,
            rail_assumption=False,
            expected_payout_date=None,
            captured=True,
            capture_source="contract_unknown",
            transaction_at=transaction_at,
            base_date=None,
            sla_business_days=None,
            cutoff_hour=None,
            overdue=False,
        )

    @staticmethod
    def _processing_fee(contract: Contract, customer_payable: int) -> int:
        return (
            bps_fee(customer_payable, contract.percent_bps)
            + bps_fee(customer_payable, contract.payment_fee_bps)
            + contract.fixed_fee_vnd
        )

    @staticmethod
    def _net(
        seller_basis: int,
        order: SalesOrder,
        processing_fee: int,
        contract: Contract,
        shipping_merchant: int,
    ) -> int:
        return (
            seller_basis
            + (order.discount_platform_vnd or 0)
            + (order.shipping_customer_vnd or 0)
            - processing_fee
            - bps_fee(seller_basis, contract.commission_bps)
            - bps_fee(seller_basis, contract.withholding_bps)
            - shipping_merchant
        )

    def _record_missing_contract(self, order_id: str, reason: str, raw: str) -> None:
        if order_id in self._recorded_missing_contracts:
            return
        self._recorded_missing_contracts.add(order_id)
        self.dataset.quarantine.add(
            "merchant_provider_contracts",
            order_id,
            "contract_id",
            reason,
            raw,
        )

    def _select_card_rail(
        self,
        rows: tuple[Contract, ...],
        customer_payable: int,
        capture: _Capture,
        seller_basis: int,
        order: SalesOrder,
        shipping_merchant: int,
    ) -> tuple[Contract, int, int, bool]:
        actual_fee = self._actual_card_fee(order, capture)
        latest_by_rail: dict[str, Contract] = {}
        for contract in rows:
            latest_by_rail[contract.rail_code] = contract
        deduped = tuple(latest_by_rail.values())
        candidates = [(contract, self._processing_fee(contract, customer_payable)) for contract in deduped]
        matches = [item for item in candidates if actual_fee is not None and item[1] == actual_fee]

        if len(matches) == 1:
            chosen, processing_fee = matches[0]
            net = self._net(seller_basis, order, processing_fee, chosen, shipping_merchant)
            return chosen, processing_fee, net, False

        domestic_candidates = [item for item in candidates if item[0].rail_code == "CARD_DOM"]
        chosen, processing_fee = domestic_candidates[-1] if domestic_candidates else candidates[-1]
        net = self._net(seller_basis, order, processing_fee, chosen, shipping_merchant)
        return chosen, processing_fee, net, True

    def _actual_card_fee(self, order: SalesOrder, capture: _Capture) -> int | None:
        if capture.successes:
            with_fee = [p for p in capture.successes if p.fee_vnd is not None]
            if with_fee:
                payment = min(with_fee, key=self._payment_sort_key)
                return payment.fee_vnd
        ref = order.channel_order_ref.strip()
        txn_ids = {p.provider_txn_id for p in capture.payments if p.provider_txn_id}
        settlement_ids = {line.settlement_id for line in capture.sale_lines}
        if not settlement_ids and not txn_ids:
            return None
        fees = [
            abs(line.amount_vnd or 0)
            for line in self.dataset.settlement_lines
            if line.line_type == "payment_fee"
            and line.merchant_id == order.merchant_id
            and (not settlement_ids or line.settlement_id in settlement_ids)
            and (
                (line.provider_txn_id and line.provider_txn_id in txn_ids)
                or (ref and line.channel_order_ref.strip() == ref)
            )
        ]
        return sum(fees) if fees else None

    @staticmethod
    def _payment_sort_key(payment: Payment):
        timestamp = payment.completed_at or payment.initiated_at
        return (timestamp is None, timestamp, payment.payment_id)

    def _capture(self, order: SalesOrder) -> _Capture:
        payments = tuple(self._payments_by_order.get(order.order_id, ()))
        successes = tuple(payment for payment in payments if payment.status == "success")
        cod = self.dataset.cod_shipments.get(order.order_id)
        cod_confirmed = (
            cod is not None
            and cod.remittance_status in {"remitted", "collected_by_carrier"}
        ) or any(
            payment.status == "collected_by_carrier" for payment in payments
        )
        ref = order.channel_order_ref.strip()
        sale_lines = tuple(self._sale_lines_by_ref.get((order.merchant_id, ref), ()))
        settlement_only = bool(sale_lines) and not payments

        if successes:
            return _Capture(True, "payment_success", successes, payments, cod, sale_lines)
        if cod_confirmed:
            return _Capture(True, "cod_collected", successes, payments, cod, sale_lines)
        if settlement_only:
            return _Capture(True, "settlement_sale", successes, payments, cod, sale_lines)
        return _Capture(False, "none", successes, payments, cod, sale_lines)

    def _instrument(
        self, order: SalesOrder, capture: _Capture
    ) -> tuple[str, str, datetime | None]:
        payments = capture.payments
        cod = capture.cod
        cod_payment = next((p for p in payments if p.method_code == "COD"), None)

        non_cod_successes = [p for p in capture.successes if p.method_code != "COD"]
        if non_cod_successes:
            payment = min(non_cod_successes, key=self._payment_sort_key)
            timestamp = payment.completed_at or payment.initiated_at or order.order_time
            return payment.provider_code, payment.method_code, timestamp

        if cod is not None or cod_payment is not None:
            provider = cod.carrier if cod is not None else cod_payment.provider_code
            return provider, "COD", order.order_time

        if capture.successes:
            payment = min(capture.successes, key=self._payment_sort_key)
            timestamp = payment.completed_at or payment.initiated_at or order.order_time
            return payment.provider_code, payment.method_code, timestamp

        if capture.sale_lines:
            provider = capture.sale_lines[0].provider_code
            method = self._infer_method(order.merchant_id, provider)
            return provider, method, order.order_time

        if payments:
            payment = min(payments, key=self._payment_sort_key)
            timestamp = payment.completed_at or payment.initiated_at or order.order_time
            return payment.provider_code, payment.method_code, timestamp

        return "", "", order.order_time

    def _infer_method(self, merchant_id: str, provider_code: str) -> str:
        methods = {
            contract.method_code
            for contract in self.dataset.contracts
            if contract.merchant_id == merchant_id and contract.provider_code == provider_code
        }
        return next(iter(methods)) if len(methods) == 1 else ""

    def _index_payments(self) -> dict[str, list[Payment]]:
        ref_map: dict[tuple[str, str], str] = {}
        for order_id in sorted(self.dataset.orders):
            order = self.dataset.orders[order_id]
            ref = order.channel_order_ref.strip()
            if ref:
                ref_map.setdefault((order.merchant_id, ref), order.order_id)

        by_order: dict[str, list[Payment]] = {}
        for payment in self.dataset.payments:
            ref = payment.provider_order_ref.strip()
            target = ref_map.get((payment.merchant_id, ref)) if ref else None
            if target:
                by_order.setdefault(target, []).append(payment)
            elif (
                payment.order_id
                and payment.order_id in self.dataset.orders
                and self.dataset.orders[payment.order_id].merchant_id == payment.merchant_id
            ):
                by_order.setdefault(payment.order_id, []).append(payment)
        return by_order

    def _index_sale_lines(self) -> dict[tuple[str, str], list[SettlementLine]]:
        index: dict[tuple[str, str], list[SettlementLine]] = {}
        for line in self.dataset.settlement_lines:
            if line.line_type != "sale":
                continue
            ref = line.channel_order_ref.strip()
            if ref:
                index.setdefault((line.merchant_id, ref), []).append(line)
        return index
