from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date

from app.domain.models import (
    ArSubledgerRow,
    BankStatementLine,
    CashDrawerDay,
    CodShipment,
    Dataset,
    GlJournalLine,
    OpsTicket,
    Payment,
    Refund,
    Settlement,
    SettlementLine,
)

TRANSFER_MARKERS = ("CHUYEN KHOAN",)
CHARGEBACK_PREFIX = "CHARGEBACK "
NON_REVENUE_MARKERS = ("TRA LAI TIEN GUI", "PHI DICH VU TAI KHOAN", "BO SUNG VON LUU DONG")


def _int(row: dict[str, object], key: str, default: int = 0) -> int:
    value = row.get(key)
    return value if isinstance(value, int) else default


def _str(row: dict[str, object], key: str) -> str:
    value = row.get(key)
    return "" if value is None else str(value)


def _date(row: dict[str, object], key: str) -> date | None:
    value = row.get(key)
    return value if isinstance(value, date) else None


@dataclass(frozen=True)
class OrderEvidence:
    order_id: str
    merchant_id: str
    payments: tuple[Payment, ...]
    settlement_lines: tuple[SettlementLine, ...]
    unconfirmed_settlement_lines: tuple[SettlementLine, ...]
    refunds: tuple[Refund, ...]
    cod: CodShipment | None
    ar: ArSubledgerRow | None
    bank_lines: tuple[BankStatementLine, ...]
    cash_day: CashDrawerDay | None
    cash_short_vnd: int
    tickets: tuple[OpsTicket, ...]
    gl_lines: tuple[GlJournalLine, ...]
    mapping_error: bool
    chargeback_vnd: int
    evidence_ids: tuple[str, ...]

    @property
    def successes(self) -> tuple[Payment, ...]:
        return tuple(payment for payment in self.payments if payment.status == "success")

    @property
    def held(self) -> tuple[Payment, ...]:
        return tuple(payment for payment in self.payments if payment.status == "held")

    @property
    def partial(self) -> tuple[Payment, ...]:
        return tuple(payment for payment in self.payments if payment.status == "partial")


@dataclass
class JoinStats:
    orphan_payments: list[str] = field(default_factory=list)
    orphan_lines: list[str] = field(default_factory=list)
    period_adjustment_lines: list[str] = field(default_factory=list)
    unconfirmed_settlements: list[str] = field(default_factory=list)
    unjoined_bank_lines: list[str] = field(default_factory=list)
    non_revenue_bank_lines: list[str] = field(default_factory=list)
    unapplied_transfer_lines: list[str] = field(default_factory=list)
    bank_amount_mismatches: list[str] = field(default_factory=list)
    mapping_error_orders: set[str] = field(default_factory=set)
    unallocated_cash_shortages: list[str] = field(default_factory=list)

    def summary(self) -> dict[str, int]:
        return {
            "orphan_payments": len(self.orphan_payments),
            "orphan_settlement_lines": len(self.orphan_lines),
            "period_adjustment_lines": len(self.period_adjustment_lines),
            "unconfirmed_settlements": len(self.unconfirmed_settlements),
            "unjoined_bank_lines": len(self.unjoined_bank_lines),
            "non_revenue_bank_lines": len(self.non_revenue_bank_lines),
            "unapplied_transfer_lines": len(self.unapplied_transfer_lines),
            "bank_amount_mismatches": len(self.bank_amount_mismatches),
            "mapping_error_orders": len(self.mapping_error_orders),
            "unallocated_cash_shortages": len(self.unallocated_cash_shortages),
        }


class TrustedIndex:
    def __init__(self, dataset: Dataset):
        self.dataset = dataset
        self.stats = JoinStats()
        self.orders_by_ref: dict[tuple[str, str], str] = {}
        for order_id in sorted(dataset.orders):
            order = dataset.orders[order_id]
            ref = order.channel_order_ref.strip()
            if ref:
                self.orders_by_ref.setdefault((order.merchant_id, ref), order.order_id)

        self._load_refunds()
        self._load_ar()
        self._load_cash_drawers()
        self._load_tickets()
        self._load_gl()
        self._load_bank_lines()
        self._load_payments()
        self._load_settlement_lines()
        self._confirm_settlements()
        self._allocate_cash_shortage()

    def _rows(self, table: str) -> tuple[dict[str, object], ...]:
        return tuple(self.dataset.tables.get(table, ()))

    def _load_refunds(self) -> None:
        self.refunds: tuple[Refund, ...] = tuple(
            Refund(
                refund_id=_str(row, "refund_id"),
                payment_id=_str(row, "payment_id"),
                order_id=_str(row, "order_id"),
                merchant_id=_str(row, "merchant_id"),
                completed_at=row.get("completed_at"),
                status=_str(row, "status"),
                amount_vnd=_int(row, "amount_vnd"),
            )
            for row in self._rows("refunds")
        )
        self.refunds_by_order: dict[str, list[Refund]] = defaultdict(list)
        for refund in self.refunds:
            if refund.order_id:
                self.refunds_by_order[refund.order_id].append(refund)

    def _load_ar(self) -> None:
        self.ar_by_order: dict[str, ArSubledgerRow] = {}
        for row in self._rows("ar_subledger"):
            order_id = _str(row, "order_id")
            if not order_id:
                continue
            self.ar_by_order[order_id] = ArSubledgerRow(
                order_id=order_id,
                merchant_id=_str(row, "merchant_id"),
                invoice_ar_vnd=_int(row, "invoice_ar_vnd"),
                revenue_511_vnd=_int(row, "revenue_511_vnd"),
                fee_booked_vnd=_int(row, "fee_booked_vnd"),
                commission_booked_vnd=_int(row, "commission_booked_vnd"),
                withholding_booked_vnd=_int(row, "withholding_booked_vnd"),
                shipping_expense_booked_vnd=_int(row, "shipping_expense_booked_vnd"),
                bank_booked_vnd=_int(row, "bank_booked_vnd"),
                cash_booked_vnd=_int(row, "cash_booked_vnd"),
                open_ar_vnd=_int(row, "open_ar_vnd"),
                liability_3387_vnd=_int(row, "liability_3387_vnd"),
            )

    def _load_cash_drawers(self) -> None:
        self.cash_days: tuple[CashDrawerDay, ...] = tuple(
            CashDrawerDay(
                merchant_id=_str(row, "merchant_id"),
                business_date=_date(row, "business_date"),
                expected_cash_vnd=_int(row, "expected_cash_vnd"),
                counted_cash_vnd=_int(row, "counted_cash_vnd"),
                variance_vnd=_int(row, "variance_vnd"),
            )
            for row in self._rows("cash_drawer_daily")
        )
        self.cash_day_by_key = {
            (day.merchant_id, day.business_date): day for day in self.cash_days
        }

    def _load_tickets(self) -> None:
        self.tickets_by_order: dict[str, list[OpsTicket]] = defaultdict(list)
        for row in self._rows("ops_tickets"):
            ticket = OpsTicket(
                ticket_id=_str(row, "ticket_id"),
                merchant_id=_str(row, "merchant_id"),
                order_id=_str(row, "order_id"),
                status=_str(row, "status"),
                assigned_team=_str(row, "assigned_team"),
                amount_claimed_vnd=row.get("amount_claimed_vnd")
                if isinstance(row.get("amount_claimed_vnd"), int)
                else None,
            )
            if ticket.order_id:
                self.tickets_by_order[ticket.order_id].append(ticket)

    def _load_gl(self) -> None:
        self.gl_by_order: dict[str, list[GlJournalLine]] = defaultdict(list)
        for row in self._rows("gl_journal"):
            order_id = _str(row, "order_id")
            if not order_id:
                continue
            self.gl_by_order[order_id].append(
                GlJournalLine(
                    journal_id=_str(row, "journal_id"),
                    line_no=row.get("line_no") if isinstance(row.get("line_no"), int) else None,
                    merchant_id=_str(row, "merchant_id"),
                    order_id=order_id,
                    account_code=_str(row, "account_code"),
                    debit_vnd=_int(row, "debit_vnd"),
                    credit_vnd=_int(row, "credit_vnd"),
                    memo=_str(row, "memo"),
                )
            )

    def _load_bank_lines(self) -> None:
        self.bank_lines: tuple[BankStatementLine, ...] = tuple(
            BankStatementLine(
                statement_line_id=_str(row, "statement_line_id"),
                merchant_id=_str(row, "merchant_id"),
                booking_date=_date(row, "booking_date"),
                amount_vnd=_int(row, "amount_vnd"),
                description=_str(row, "description"),
                bank_ref=_str(row, "bank_ref"),
                end_to_end_id=_str(row, "end_to_end_id"),
            )
            for row in self._rows("bank_statement")
        )
        settlement_refs = {
            (settlement.merchant_id, settlement.bank_reference.strip())
            for settlement in self.dataset.settlements.values()
            if settlement.bank_reference.strip()
        }
        self.bank_e2e: set[tuple[str, str]] = set()
        self.bank_line_by_e2e: dict[tuple[str, str], str] = {}
        self.bank_amount_by_e2e: dict[tuple[str, str], int] = defaultdict(int)
        for line in self.bank_lines:
            e2e = line.end_to_end_id.strip()
            if not e2e:
                continue
            key = (line.merchant_id, e2e)
            self.bank_e2e.add(key)
            self.bank_line_by_e2e.setdefault(key, line.statement_line_id)
            self.bank_amount_by_e2e[key] += line.amount_vnd or 0
        self.chargebacks_by_order: dict[str, int] = defaultdict(int)
        self.chargeback_lines_by_order: dict[str, list[BankStatementLine]] = defaultdict(list)
        self.unapplied_transfer_lines: dict[str, list[BankStatementLine]] = defaultdict(list)
        self.unjoined_bank_lines: list[BankStatementLine] = []
        self.non_revenue_bank_lines: list[BankStatementLine] = []
        for line in self.bank_lines:
            description = line.description.strip()
            e2e = line.end_to_end_id.strip()
            if e2e and (line.merchant_id, e2e) in settlement_refs:
                continue
            if description.startswith(CHARGEBACK_PREFIX):
                ref = description[len(CHARGEBACK_PREFIX):].strip()
                order_id = self.orders_by_ref.get((line.merchant_id, ref))
                if order_id:
                    self.chargebacks_by_order[order_id] -= line.amount_vnd or 0
                    self.chargeback_lines_by_order[order_id].append(line)
                else:
                    self.unjoined_bank_lines.append(line)
                continue
            if description in NON_REVENUE_MARKERS:
                self.non_revenue_bank_lines.append(line)
                continue
            if (line.amount_vnd or 0) > 0 and (
                description in TRANSFER_MARKERS or description.endswith(" CK")
            ):
                self.unapplied_transfer_lines[line.merchant_id].append(line)
                continue
            self.unjoined_bank_lines.append(line)
        self.chargebacks_by_order = defaultdict(
            int,
            {
                order_id: amount
                for order_id, amount in self.chargebacks_by_order.items()
                if amount > 0
            },
        )
        self.unapplied_transfer_count = {
            merchant_id: len(lines)
            for merchant_id, lines in self.unapplied_transfer_lines.items()
        }
        self.stats.unjoined_bank_lines = [line.statement_line_id for line in self.unjoined_bank_lines]
        self.stats.non_revenue_bank_lines = [
            line.statement_line_id for line in self.non_revenue_bank_lines
        ]
        self.stats.unapplied_transfer_lines = [
            line.statement_line_id
            for lines in self.unapplied_transfer_lines.values()
            for line in lines
        ]

    def _load_payments(self) -> None:
        self.payments_by_order: dict[str, list[Payment]] = defaultdict(list)
        self.payments_by_txn: dict[str, list[Payment]] = defaultdict(list)
        self.txn_to_order: dict[tuple[str, str, str], str] = {}
        self.mapping_error_orders: set[str] = set()
        for payment in self.dataset.payments:
            if payment.provider_txn_id:
                self.payments_by_txn[payment.provider_txn_id].append(payment)
            ref = payment.provider_order_ref.strip()
            target = self.orders_by_ref.get((payment.merchant_id, ref)) if ref else None
            if target and payment.order_id and target != payment.order_id:
                self.mapping_error_orders.update((payment.order_id, target))
            attributed = target or payment.order_id
            order = self.dataset.orders.get(attributed)
            if order is not None and order.merchant_id == payment.merchant_id:
                self.payments_by_order[attributed].append(payment)
                if payment.provider_txn_id:
                    txn_key = (
                        payment.merchant_id,
                        payment.provider_code,
                        payment.provider_txn_id,
                    )
                    self.txn_to_order.setdefault(txn_key, attributed)
            else:
                self.stats.orphan_payments.append(payment.payment_id)
        self.stats.mapping_error_orders = set(self.mapping_error_orders)

    def _load_settlement_lines(self) -> None:
        self.lines_by_order: dict[str, list[SettlementLine]] = defaultdict(list)
        for line in self.dataset.settlement_lines:
            target = (
                self.txn_to_order.get(
                    (line.merchant_id, line.provider_code, line.provider_txn_id)
                )
                if line.provider_txn_id
                else None
            )
            if not target:
                ref = line.channel_order_ref.strip()
                target = self.orders_by_ref.get((line.merchant_id, ref)) if ref else None
                if target:
                    providers = {
                        payment.provider_code
                        for payment in self.payments_by_order.get(target, ())
                    }
                    if providers and line.provider_code not in providers:
                        target = None
            if target:
                self.lines_by_order[target].append(line)
            elif line.line_type == "adjustment" and not line.channel_order_ref.strip():
                self.stats.period_adjustment_lines.append(line.line_id)
            else:
                self.stats.orphan_lines.append(line.line_id)

    def _confirm_settlements(self) -> None:
        self.confirmed_settlement_ids: set[str] = set()
        for settlement in self.dataset.settlements.values():
            key = (settlement.merchant_id, settlement.bank_reference.strip())
            if settlement.status == "paid" and key in self.bank_e2e:
                if self.bank_amount_by_e2e.get(key, 0) != (settlement.net_vnd or 0):
                    self.stats.bank_amount_mismatches.append(settlement.settlement_id)
                    self.stats.unconfirmed_settlements.append(settlement.settlement_id)
                else:
                    self.confirmed_settlement_ids.add(settlement.settlement_id)
            else:
                self.stats.unconfirmed_settlements.append(settlement.settlement_id)

    def _allocate_cash_shortage(self) -> None:
        cash_orders_by_day: dict[tuple[str, date], list[str]] = defaultdict(list)
        for order in self.dataset.orders.values():
            for payment in self.payments_by_order.get(order.order_id, ()):
                if payment.method_code == "CASH" and payment.status == "success":
                    cash_orders_by_day[(order.merchant_id, order.order_time.date())].append(
                        order.order_id
                    )
                    break
        self.cash_short_by_order: dict[str, tuple[int, CashDrawerDay]] = {}
        for day in self.cash_days:
            if day.variance_vnd >= 0 or day.business_date is None:
                continue
            candidates = cash_orders_by_day.get((day.merchant_id, day.business_date), [])
            if not candidates:
                self.stats.unallocated_cash_shortages.append(
                    f"{day.merchant_id}:{day.business_date.isoformat()}"
                )
                continue
            chosen = max(
                candidates,
                key=lambda order_id: (
                    self._computed_customer_payable(self.dataset.orders[order_id]),
                    order_id,
                ),
            )
            self.cash_short_by_order[chosen] = (abs(day.variance_vnd), day)

    @staticmethod
    def _computed_customer_payable(order) -> int:
        if order.customer_payable_vnd is not None:
            return order.customer_payable_vnd
        seller_basis = (order.gmv_vnd or 0) - (order.discount_merchant_vnd or 0)
        return (
            seller_basis
            - (order.discount_platform_vnd or 0)
            + (order.shipping_customer_vnd or 0)
        )

    def settlement_for(self, settlement_id: str) -> Settlement | None:
        return self.dataset.settlements.get(settlement_id)

    def evidence(self, order_id: str) -> OrderEvidence:
        order = self.dataset.orders[order_id]
        payments = tuple(self.payments_by_order.get(order_id, ()))
        lines = tuple(self.lines_by_order.get(order_id, ()))
        confirmed = tuple(
            line for line in lines if line.settlement_id in self.confirmed_settlement_ids
        )
        unconfirmed = tuple(
            line for line in lines if line.settlement_id not in self.confirmed_settlement_ids
        )
        refunds = tuple(self.refunds_by_order.get(order_id, ()))
        cod = self.dataset.cod_shipments.get(order_id)
        ar = self.ar_by_order.get(order_id)
        bank_lines = tuple(self.chargeback_lines_by_order.get(order_id, ()))
        cash_short = self.cash_short_by_order.get(order_id)
        is_cash = any(
            payment.method_code == "CASH" and payment.status == "success"
            for payment in payments
        )
        cash_day = None
        if cash_short:
            cash_day = cash_short[1]
        elif is_cash:
            cash_day = self.cash_day_by_key.get((order.merchant_id, order.order_time.date()))
        tickets = tuple(self.tickets_by_order.get(order_id, ()))
        gl_lines = tuple(self.gl_by_order.get(order_id, ()))

        ids: set[str] = set()
        ids.add(order_id)
        ids.update(payment.payment_id for payment in payments)
        ids.update(line.line_id for line in lines)
        for line in lines:
            ids.add(line.settlement_id)
            settlement = self.dataset.settlements.get(line.settlement_id)
            if settlement is not None:
                bank_id = self.bank_line_by_e2e.get(
                    (settlement.merchant_id, settlement.bank_reference.strip())
                )
                if bank_id:
                    ids.add(bank_id)
        ids.update(refund.refund_id for refund in refunds)
        if cod is not None:
            ids.add(cod.shipment_id)
        ids.update(line.statement_line_id for line in bank_lines)
        if cash_day is not None:
            ids.add(f"{cash_day.merchant_id}:{cash_day.business_date}")
        ids.update(ticket.ticket_id for ticket in tickets)
        ids.update(f"{line.journal_id}:{line.line_no}" for line in gl_lines)

        return OrderEvidence(
            order_id=order_id,
            merchant_id=order.merchant_id,
            payments=payments,
            settlement_lines=confirmed,
            unconfirmed_settlement_lines=unconfirmed,
            refunds=refunds,
            cod=cod,
            ar=ar,
            bank_lines=bank_lines,
            cash_day=cash_day,
            cash_short_vnd=cash_short[0] if cash_short else 0,
            tickets=tickets,
            gl_lines=gl_lines,
            mapping_error=order_id in self.mapping_error_orders,
            chargeback_vnd=self.chargebacks_by_order.get(order_id, 0),
            evidence_ids=tuple(sorted(ids)),
        )
