from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Mapping

from app.ingest.quarantine import QuarantineReport


@dataclass(frozen=True)
class Merchant:
    merchant_id: str
    trade_name: str
    business_type: str
    channels: tuple[str, ...]
    vat_registered: bool | None


@dataclass(frozen=True)
class SalesOrder:
    order_id: str
    merchant_id: str
    channel_code: str
    channel_order_ref: str
    order_time: datetime
    fulfillment_status: str
    promise_deliver_by: datetime | None
    delivered_at: datetime | None
    cancelled_at: datetime | None
    oms_payment_status: str
    oms_settlement_status: str
    oms_paid_amount_vnd: int | None
    gmv_vnd: int | None
    discount_merchant_vnd: int | None
    discount_platform_vnd: int | None
    shipping_customer_vnd: int | None
    shipping_merchant_vnd: int | None
    seller_basis_vnd: int | None
    customer_payable_vnd: int | None
    vat_rate_bps: int | None


@dataclass(frozen=True)
class Payment:
    payment_id: str
    merchant_id: str
    order_id: str
    channel_code: str
    provider_code: str
    method_code: str
    provider_txn_id: str
    provider_order_ref: str
    initiated_at: datetime | None
    completed_at: datetime | None
    status: str
    amount_vnd: int | None
    fee_vnd: int | None
    net_vnd: int | None
    failure_reason: str


@dataclass(frozen=True)
class CodShipment:
    shipment_id: str
    order_id: str
    merchant_id: str
    carrier: str
    cod_amount_vnd: int | None
    carrier_fee_vnd: int | None
    expected_remit_date: date | None
    remittance_status: str
    remitted_at: datetime | None


@dataclass(frozen=True)
class Contract:
    contract_id: str
    merchant_id: str
    rail_code: str
    provider_code: str
    method_code: str
    effective_from: date
    effective_to: date | None
    percent_bps: int
    fixed_fee_vnd: int
    commission_bps: int
    payment_fee_bps: int
    withholding_bps: int
    sla_business_days: int
    cutoff_hour: int


@dataclass(frozen=True)
class SlaPolicy:
    provider_code: str
    method_code: str
    sla_business_days: int
    cutoff_hour_local: int
    grace_business_days: int


@dataclass(frozen=True)
class Settlement:
    settlement_id: str
    merchant_id: str
    provider_code: str
    settlement_date: date | None
    status: str
    net_vnd: int | None
    bank_reference: str
    paid_out_at: datetime | None


@dataclass(frozen=True)
class SettlementLine:
    line_id: str
    settlement_id: str
    merchant_id: str
    provider_code: str
    channel_order_ref: str
    provider_txn_id: str
    line_type: str
    amount_vnd: int | None


@dataclass(frozen=True)
class Refund:
    refund_id: str
    payment_id: str
    order_id: str
    merchant_id: str
    completed_at: datetime | None
    status: str
    amount_vnd: int | None


@dataclass(frozen=True)
class BankStatementLine:
    statement_line_id: str
    merchant_id: str
    booking_date: date | None
    amount_vnd: int | None
    description: str
    bank_ref: str
    end_to_end_id: str


@dataclass(frozen=True)
class ArSubledgerRow:
    order_id: str
    merchant_id: str
    invoice_ar_vnd: int
    revenue_511_vnd: int
    fee_booked_vnd: int
    commission_booked_vnd: int
    withholding_booked_vnd: int
    shipping_expense_booked_vnd: int
    bank_booked_vnd: int
    cash_booked_vnd: int
    open_ar_vnd: int
    liability_3387_vnd: int


@dataclass(frozen=True)
class CashDrawerDay:
    merchant_id: str
    business_date: date | None
    expected_cash_vnd: int
    counted_cash_vnd: int
    variance_vnd: int


@dataclass(frozen=True)
class OpsTicket:
    ticket_id: str
    merchant_id: str
    order_id: str
    status: str
    assigned_team: str
    amount_claimed_vnd: int | None


@dataclass(frozen=True)
class GlJournalLine:
    journal_id: str
    line_no: int | None
    merchant_id: str
    order_id: str
    account_code: str
    debit_vnd: int
    credit_vnd: int
    memo: str


@dataclass(frozen=True)
class ReconciliationSnapshot:
    order_id: str
    merchant_id: str
    provider_code: str
    method_code: str
    customer_payable_vnd: int
    expected_net_vnd: int | None
    actual_net_vnd: int
    expected_payout_date: date | None
    overdue: bool
    captured: bool
    capture_source: str
    cancelled: bool = False
    refunded_completed: bool = False
    duplicate_capture: bool = False
    mapping_error: bool = False
    false_payment_success: bool = False
    transfer_unmatched: bool = False
    provider_hold: bool = False
    cod_not_remitted: bool = False
    settlement_late: bool = False
    partial_missing_vnd: int | None = None
    refund_not_synced: bool = False
    fee_overcharge_vnd: int | None = None
    fee_not_accrued_vnd: int | None = None
    commission_not_accrued_vnd: int | None = None
    withholding_not_accrued_vnd: int | None = None
    platform_subsidy_missing_vnd: int | None = None
    stale_fee_schedule_vnd: int | None = None
    shipping_omitted_vnd: int | None = None
    chargeback_vnd: int | None = None
    cash_drawer_short_vnd: int | None = None
    payout_netting_vnd: int | None = None
    evidence_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class PracticeRow:
    order_id: str
    contractual_net_vnd: int | None
    expected_payout_date: date | None
    raw_net: str
    raw_date: str


@dataclass(frozen=True)
class Dataset:
    counts: Mapping[str, int]
    tables: Mapping[str, tuple[Mapping[str, object], ...]]
    merchants: Mapping[str, Merchant]
    orders: Mapping[str, SalesOrder]
    payments: tuple[Payment, ...]
    cod_shipments: Mapping[str, CodShipment]
    settlements: Mapping[str, Settlement]
    settlement_lines: tuple[SettlementLine, ...]
    contracts: tuple[Contract, ...]
    sla_policies: Mapping[tuple[str, str], SlaPolicy]
    practice: tuple[PracticeRow, ...]
    quarantine: QuarantineReport
    manifest_notes: tuple[str, ...] = ()
