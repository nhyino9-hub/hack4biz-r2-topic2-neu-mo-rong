from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, datetime

from app.domain.joins import OrderEvidence, TrustedIndex
from app.domain.models import (
    Contract,
    Dataset,
    Payment,
    ReconciliationSnapshot,
    SalesOrder,
)
from app.domain.money import bps_fee
from app.domain.payout import PayoutEngine, PayoutResult
from app.domain.root_causes import RootCauseDecision, catalog_from_dataset, classify


@dataclass(frozen=True)
class ReconciledOrder:
    order_id: str
    merchant_id: str
    channel_code: str
    provider_code: str
    method_code: str
    rail_code: str
    contract_id: str | None
    order_time: datetime
    gmv_vnd: int
    seller_basis_vnd: int
    customer_payable_vnd: int
    processing_fee_vnd: int | None
    commission_vnd: int | None
    withholding_vnd: int | None
    shipping_merchant_vnd: int
    contractual_net_vnd: int | None
    expected_net_vnd: int | None
    estimated_net_vnd: int | None
    rail_assumption: bool
    actual_net_vnd: int
    actual_source: str
    expected_payout_date: date | None
    base_date: date | None
    overdue: bool
    captured: bool
    capture_source: str
    root_cause_code: str
    open_exposure_vnd: int
    priority: str
    approval_level: int
    changes_books: bool
    owner_team: str
    is_exception: bool
    contributing_signals: tuple[str, ...]
    evidence_ids: tuple[str, ...]
    snapshot: ReconciliationSnapshot


class ReconciliationEngine:
    def __init__(self, dataset: Dataset, as_of_date: date):
        self.dataset = dataset
        self.as_of_date = as_of_date
        self.index = TrustedIndex(dataset)
        self.payout = PayoutEngine(dataset, as_of_date)
        self.hold_payout = self._hold_payout_engine(dataset)
        self.catalog = catalog_from_dataset(dataset)

    def _hold_payout_engine(self, dataset: Dataset) -> PayoutEngine:
        if not any(payment.status == "held" for payment in dataset.payments):
            return self.payout
        payments = tuple(
            replace(payment, status="success") if payment.status == "held" else payment
            for payment in dataset.payments
        )
        return PayoutEngine(replace(dataset, payments=payments), self.as_of_date)

    def reconcile(self, order_id: str) -> ReconciledOrder:
        order = self.dataset.orders[order_id]
        evidence = self.index.evidence(order_id)
        payout = self.payout.compute(order_id)
        held_payout = (
            self.hold_payout.compute(order_id)
            if evidence.held and payout.contractual_net_vnd is None
            else None
        )
        expected_net = self._expected_net(payout, held_payout)
        actual_net, actual_source = self._actual(evidence)
        effective_payout = held_payout if held_payout is not None else payout
        snapshot = self._snapshot(order, effective_payout, evidence, expected_net, actual_net)
        decision = classify(snapshot, self.catalog)
        return self._result(
            order,
            payout,
            held_payout,
            expected_net,
            actual_net,
            actual_source,
            evidence,
            snapshot,
            decision,
        )

    def reconcile_all(self) -> list[ReconciledOrder]:
        return [self.reconcile(order_id) for order_id in sorted(self.dataset.orders)]

    @staticmethod
    def _expected_net(
        payout: PayoutResult, held_payout: PayoutResult | None
    ) -> int | None:
        if payout.contractual_net_vnd is not None:
            return payout.contractual_net_vnd
        if payout.estimated_net_vnd is not None:
            return payout.estimated_net_vnd
        if held_payout is not None:
            if held_payout.contractual_net_vnd is not None:
                return held_payout.contractual_net_vnd
            return held_payout.estimated_net_vnd
        return None

    @staticmethod
    def _actual(evidence: OrderEvidence) -> tuple[int, str]:
        if evidence.settlement_lines:
            total = sum(line.amount_vnd or 0 for line in evidence.settlement_lines)
            source = "settlement"
        elif evidence.cod is not None and evidence.cod.remittance_status == "remitted":
            cod = evidence.cod
            total = (cod.cod_amount_vnd or 0) - (cod.carrier_fee_vnd or 0)
            source = "cod_remittance"
        else:
            cash = [
                payment
                for payment in evidence.successes
                if payment.method_code == "CASH"
            ]
            if cash:
                total = sum(
                    payment.net_vnd
                    if payment.net_vnd is not None
                    else (payment.amount_vnd or 0) - (payment.fee_vnd or 0)
                    for payment in cash
                )
                source = "cash"
            else:
                total = 0
                source = "none"
        if evidence.chargeback_vnd:
            total -= evidence.chargeback_vnd
        return total, source

    def _snapshot(
        self,
        order: SalesOrder,
        payout: PayoutResult,
        evidence: OrderEvidence,
        expected_net: int | None,
        actual_net: int,
    ) -> ReconciliationSnapshot:
        ar = evidence.ar
        lines = evidence.settlement_lines
        sale_lines = [line for line in lines if line.line_type == "sale"]
        sale_amount = sum(line.amount_vnd or 0 for line in sale_lines)
        fee_amount = self._line_debit(lines, "payment_fee")
        commission_amount = self._line_debit(lines, "commission")
        withholding_amount = self._line_debit(lines, "withholding")
        subsidy_amount = self._line_credit(lines, "platform_subsidy")
        penalty_amount = self._line_debit(lines, "penalty")

        successes = evidence.successes
        duplicate_capture = len(successes) > 1
        mapping_error = evidence.mapping_error
        cod = evidence.cod
        has_cod_capture = cod is not None and (
            cod.remittance_status in {"remitted", "collected_by_carrier"}
            or any(payment.status == "collected_by_carrier" for payment in evidence.payments)
        )
        cancelled = order.fulfillment_status == "cancelled" or order.cancelled_at is not None
        completed_refunds = [
            refund for refund in evidence.refunds if refund.status == "completed"
        ]
        refunded_total = sum(refund.amount_vnd or 0 for refund in completed_refunds)
        if payout.customer_payable_vnd > 0:
            refunded_completed = (
                bool(completed_refunds)
                and refunded_total >= payout.customer_payable_vnd
            )
        else:
            refunded_completed = bool(completed_refunds)

        false_payment_success = (
            not mapping_error
            and not successes
            and not has_cod_capture
            and not sale_lines
            and order.oms_payment_status == "paid"
            and ar is not None
            and (ar.bank_booked_vnd > 0 or ar.cash_booked_vnd > 0)
        )

        partial_missing = None
        if evidence.partial:
            collected = sum(
                payment.amount_vnd or 0
                for payment in (*evidence.partial, *evidence.successes)
            )
            partial_missing = max(0, payout.customer_payable_vnd - collected) or None

        settlement_late = (
            payout.capture_source in {"payment_success", "settlement_sale"}
            and payout.overdue
            and not evidence.settlement_lines
            and not evidence.held
            and not refunded_completed
            and payout.method_code not in {"CASH", "COD"}
        )

        cod_pending = (
            cod.remittance_status != "remitted"
            if cod is not None
            else any(
                payment.method_code == "COD"
                and payment.status == "collected_by_carrier"
                for payment in evidence.payments
            )
        )
        cod_not_remitted = cod_pending and payout.overdue and actual_net == 0

        has_pending_transfer = any(
            payment.status == "pending"
            and (
                payment.method_code == "TRANSFER"
                or payment.provider_code == "BANK_TRANSFER"
            )
            for payment in evidence.payments
        )
        transfer_unmatched = (
            not payout.captured
            and has_pending_transfer
            and order.oms_payment_status == "pending_transfer"
            and self.index.unapplied_transfer_count.get(order.merchant_id, 0) > 0
        )

        fee_overcharge = None
        if (
            not duplicate_capture
            and not mapping_error
            and payout.processing_fee_vnd is not None
            and fee_amount > payout.processing_fee_vnd
        ):
            fee_overcharge = fee_amount - payout.processing_fee_vnd

        fee_not_accrued = None
        stale_fee = None
        if ar is not None and fee_amount > 0:
            if ar.fee_booked_vnd == 0 and ar.open_ar_vnd >= fee_amount:
                fee_not_accrued = fee_amount
            elif (
                not duplicate_capture
                and not mapping_error
                and ar.fee_booked_vnd > 0
                and ar.fee_booked_vnd != fee_amount
            ):
                prior_fee = self._prior_contract_fee(order, payout)
                diff = fee_amount - ar.fee_booked_vnd
                if (
                    prior_fee is not None
                    and ar.fee_booked_vnd == prior_fee
                    and ar.open_ar_vnd == diff
                ):
                    stale_fee = abs(diff)

        commission_not_accrued = None
        if ar is not None and ar.commission_booked_vnd == 0 and commission_amount > 0:
            commission_not_accrued = commission_amount

        withholding_not_accrued = None
        if ar is not None and ar.withholding_booked_vnd == 0 and withholding_amount > 0:
            withholding_not_accrued = withholding_amount

        platform_subsidy_missing = None
        if ar is not None and subsidy_amount > 0:
            seller_basis = (order.gmv_vnd or 0) - (order.discount_merchant_vnd or 0)
            expected_invoice = seller_basis + (order.shipping_customer_vnd or 0)
            if ar.invoice_ar_vnd == expected_invoice and ar.liability_3387_vnd == 0:
                platform_subsidy_missing = subsidy_amount

        shipping_customer = order.shipping_customer_vnd or 0
        shipping_omitted = None
        if (
            shipping_customer > 0
            and sale_amount > 0
            and sale_amount == payout.customer_payable_vnd - shipping_customer
        ):
            shipping_omitted = shipping_customer

        payout_netting = None
        if (
            penalty_amount > 0
            and order.delivered_at is not None
            and order.promise_deliver_by is not None
            and order.delivered_at <= order.promise_deliver_by
        ):
            payout_netting = penalty_amount

        return ReconciliationSnapshot(
            order_id=order.order_id,
            merchant_id=order.merchant_id,
            provider_code=payout.provider_code,
            method_code=payout.method_code,
            customer_payable_vnd=payout.customer_payable_vnd,
            expected_net_vnd=expected_net,
            actual_net_vnd=actual_net,
            expected_payout_date=payout.expected_payout_date,
            overdue=payout.overdue,
            captured=payout.captured,
            capture_source=payout.capture_source,
            cancelled=cancelled,
            refunded_completed=refunded_completed,
            duplicate_capture=duplicate_capture,
            mapping_error=mapping_error,
            false_payment_success=false_payment_success,
            transfer_unmatched=transfer_unmatched,
            provider_hold=bool(evidence.held),
            cod_not_remitted=cod_not_remitted,
            settlement_late=settlement_late,
            partial_missing_vnd=partial_missing,
            refund_not_synced=(
                refunded_completed and ar is not None and ar.revenue_511_vnd > 0
            ),
            fee_overcharge_vnd=fee_overcharge,
            fee_not_accrued_vnd=fee_not_accrued,
            commission_not_accrued_vnd=commission_not_accrued,
            withholding_not_accrued_vnd=withholding_not_accrued,
            platform_subsidy_missing_vnd=platform_subsidy_missing,
            stale_fee_schedule_vnd=stale_fee,
            shipping_omitted_vnd=shipping_omitted,
            chargeback_vnd=evidence.chargeback_vnd or None,
            cash_drawer_short_vnd=evidence.cash_short_vnd or None,
            payout_netting_vnd=payout_netting,
            evidence_ids=evidence.evidence_ids,
        )

    @staticmethod
    def _line_debit(lines, line_type: str) -> int:
        return max(
            0, -sum(line.amount_vnd or 0 for line in lines if line.line_type == line_type)
        )

    @staticmethod
    def _line_credit(lines, line_type: str) -> int:
        return max(
            0, sum(line.amount_vnd or 0 for line in lines if line.line_type == line_type)
        )

    def _prior_contract_fee(self, order: SalesOrder, payout: PayoutResult) -> int | None:
        contract_date = order.order_time.date()
        rows = [
            contract
            for contract in self.dataset.contracts
            if contract.merchant_id == order.merchant_id
            and contract.provider_code == payout.provider_code
            and contract.method_code == payout.method_code
            and (not payout.rail_code or contract.rail_code == payout.rail_code)
            and contract.effective_to is not None
            and contract.effective_to < contract_date
        ]
        if not rows:
            return None
        prior: Contract = max(rows, key=lambda contract: contract.effective_from)
        return (
            bps_fee(payout.customer_payable_vnd, prior.percent_bps)
            + bps_fee(payout.customer_payable_vnd, prior.payment_fee_bps)
            + prior.fixed_fee_vnd
        )

    @staticmethod
    def _result(
        order: SalesOrder,
        payout: PayoutResult,
        held_payout: PayoutResult | None,
        expected_net: int | None,
        actual_net: int,
        actual_source: str,
        evidence: OrderEvidence,
        snapshot: ReconciliationSnapshot,
        decision: RootCauseDecision,
    ) -> ReconciledOrder:
        fee_source = held_payout if held_payout is not None else payout
        return ReconciledOrder(
            order_id=order.order_id,
            merchant_id=order.merchant_id,
            channel_code=order.channel_code,
            provider_code=fee_source.provider_code,
            method_code=fee_source.method_code,
            rail_code=fee_source.rail_code,
            contract_id=fee_source.contract_id,
            order_time=order.order_time,
            gmv_vnd=order.gmv_vnd or 0,
            seller_basis_vnd=payout.seller_basis_vnd,
            customer_payable_vnd=payout.customer_payable_vnd,
            processing_fee_vnd=fee_source.processing_fee_vnd,
            commission_vnd=fee_source.commission_vnd,
            withholding_vnd=fee_source.withholding_vnd,
            shipping_merchant_vnd=payout.shipping_merchant_vnd,
            contractual_net_vnd=payout.contractual_net_vnd,
            expected_net_vnd=expected_net,
            estimated_net_vnd=payout.estimated_net_vnd,
            rail_assumption=payout.rail_assumption,
            actual_net_vnd=actual_net,
            actual_source=actual_source,
            expected_payout_date=fee_source.expected_payout_date,
            base_date=fee_source.base_date,
            overdue=fee_source.overdue,
            captured=payout.captured,
            capture_source=payout.capture_source,
            root_cause_code=decision.code,
            open_exposure_vnd=decision.exposure_vnd,
            priority=decision.priority,
            approval_level=decision.approval_level,
            changes_books=decision.changes_books,
            owner_team=decision.owner_team,
            is_exception=decision.is_exception,
            contributing_signals=decision.contributing_signals,
            evidence_ids=evidence.evidence_ids,
            snapshot=snapshot,
        )
