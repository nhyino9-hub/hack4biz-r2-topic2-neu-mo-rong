from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from app.application.errors import DatasetError
from app.config import Config
from app.domain.models import (
    CodShipment,
    Contract,
    Dataset,
    Merchant,
    Payment,
    PracticeRow,
    SalesOrder,
    Settlement,
    SettlementLine,
    SlaPolicy,
)
from app.ingest.parse import ParseError, parse_date, parse_optional_int, parse_value
from app.ingest.quarantine import QuarantineReport

TABLES = (
    "merchants",
    "sales_orders",
    "order_lines",
    "payments",
    "refunds",
    "cod_shipments",
    "settlements",
    "settlement_lines",
    "bank_statement",
    "bank_accounts",
    "gl_journal",
    "ar_subledger",
    "cash_drawer_daily",
    "ops_tickets",
    "merchant_provider_contracts",
    "sla_policies",
    "chart_of_accounts",
    "root_causes",
)

EXPECTED_COUNTS = {
    "merchants": 40,
    "sales_orders": 2400,
    "order_lines": 3970,
    "payments": 2397,
    "refunds": 20,
    "cod_shipments": 146,
    "settlements": 1695,
    "settlement_lines": 4668,
    "bank_statement": 2019,
    "bank_accounts": 40,
    "gl_journal": 15969,
    "ar_subledger": 2400,
    "cash_drawer_daily": 202,
    "ops_tickets": 226,
    "merchant_provider_contracts": 465,
    "sla_policies": 15,
    "chart_of_accounts": 11,
    "root_causes": 22,
}

ID_COLUMNS = {
    "merchants": ("merchant_id",),
    "sales_orders": ("order_id",),
    "order_lines": ("line_id",),
    "payments": ("payment_id",),
    "refunds": ("refund_id",),
    "cod_shipments": ("shipment_id",),
    "settlements": ("settlement_id",),
    "settlement_lines": ("line_id",),
    "bank_statement": ("statement_line_id",),
    "bank_accounts": ("merchant_id",),
    "gl_journal": ("journal_id", "line_no"),
    "ar_subledger": ("order_id",),
    "cash_drawer_daily": ("merchant_id", "business_date"),
    "ops_tickets": ("ticket_id",),
    "merchant_provider_contracts": ("contract_id",),
    "sla_policies": ("provider_code", "method_code"),
    "chart_of_accounts": ("account_code",),
    "root_causes": ("root_cause_code",),
}

COLUMN_KINDS: dict[str, dict[str, str]] = {
    "merchants": {"vat_registered": "bool", "onboarded_date": "date"},
    "sales_orders": {
        "order_time": "datetime",
        "promise_deliver_by": "datetime",
        "delivered_at": "datetime",
        "cancelled_at": "datetime",
        "oms_paid_amount_vnd": "int",
        "gmv_vnd": "int",
        "discount_merchant_vnd": "int",
        "discount_platform_vnd": "int",
        "shipping_customer_vnd": "int",
        "shipping_merchant_vnd": "int",
        "seller_basis_vnd": "int",
        "customer_payable_vnd": "int",
        "vat_rate_bps": "int",
        "vat_base_vnd": "int",
        "vat_amount_vnd": "int",
        "einvoice_issued_at": "datetime",
    },
    "order_lines": {"qty": "int", "unit_price_vnd": "int", "line_amount_vnd": "int"},
    "payments": {
        "initiated_at": "datetime",
        "completed_at": "datetime",
        "amount_vnd": "int",
        "fee_vnd": "int",
        "net_vnd": "int",
    },
    "refunds": {"requested_at": "datetime", "completed_at": "datetime", "amount_vnd": "int"},
    "cod_shipments": {
        "picked_at": "datetime",
        "delivered_at": "datetime",
        "cod_amount_vnd": "int",
        "carrier_fee_vnd": "int",
        "expected_remit_date": "date",
        "remitted_at": "datetime",
    },
    "settlements": {
        "settlement_date": "date",
        "gross_credit_vnd": "int",
        "gross_debit_vnd": "int",
        "net_vnd": "int",
        "paid_out_at": "datetime",
    },
    "settlement_lines": {"amount_vnd": "int"},
    "bank_statement": {
        "booking_date": "date",
        "value_date": "date",
        "amount_vnd": "int",
        "balance_after_vnd": "int",
    },
    "bank_accounts": {"opening_date": "date", "opening_balance_vnd": "int"},
    "gl_journal": {
        "line_no": "int",
        "posted_at": "datetime",
        "debit_vnd": "int",
        "credit_vnd": "int",
    },
    "ar_subledger": {
        "invoice_ar_vnd": "int",
        "vat_amount_vnd": "int",
        "revenue_511_vnd": "int",
        "fee_booked_vnd": "int",
        "commission_booked_vnd": "int",
        "withholding_booked_vnd": "int",
        "shipping_expense_booked_vnd": "int",
        "bank_booked_vnd": "int",
        "cash_booked_vnd": "int",
        "open_ar_vnd": "int",
        "liability_3387_vnd": "int",
        "updated_at": "datetime",
    },
    "cash_drawer_daily": {
        "business_date": "date",
        "expected_cash_vnd": "int",
        "counted_cash_vnd": "int",
        "variance_vnd": "int",
    },
    "ops_tickets": {"opened_at": "datetime", "updated_at": "datetime", "amount_claimed_vnd": "int"},
    "merchant_provider_contracts": {
        "effective_from": "date",
        "effective_to": "date",
        "percent_bps": "int",
        "fixed_fee_vnd": "int",
        "commission_bps": "int",
        "payment_fee_bps": "int",
        "withholding_bps": "int",
        "sla_business_days": "int",
        "cutoff_hour": "int",
    },
    "sla_policies": {
        "sla_business_days": "int",
        "cutoff_hour_local": "int",
        "grace_business_days": "int",
    },
    "root_causes": {"is_exception": "bool"},
}


def open_readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise DatasetError(f"SQLite dataset not found: {path}")
    return sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)


def _s(row: dict[str, object], key: str) -> str:
    value = row.get(key)
    return "" if value is None else str(value)


def _i(row: dict[str, object], key: str, default: int | None = None) -> int | None:
    value = row.get(key)
    return value if isinstance(value, int) else default


def _dt(row: dict[str, object], key: str):
    return row.get(key)


def _record_id(table: str, raw: dict[str, object]) -> str:
    parts = [str(raw.get(col, "")) for col in ID_COLUMNS[table]]
    return ":".join(parts)


class DatasetLoader:
    def __init__(self, config: Config):
        self.config = config

    def load(self) -> Dataset:
        quarantine = QuarantineReport()
        counts, tables = self._load_tables(quarantine)
        self._validate_counts(counts)
        tables = {
            table: tuple(
                {key: value for key, value in row.items() if value is not None}
                for row in rows
            )
            for table, rows in tables.items()
        }
        merchants = self._build_merchants(tables["merchants"], quarantine)
        orders = self._build_orders(tables["sales_orders"], quarantine)
        payments = self._build_payments(tables["payments"], quarantine)
        cod_shipments = self._build_cod_shipments(tables["cod_shipments"], quarantine)
        settlements = self._build_settlements(tables["settlements"], quarantine)
        settlement_lines = self._build_settlement_lines(tables["settlement_lines"], quarantine)
        contracts = self._build_contracts(tables["merchant_provider_contracts"], quarantine)
        sla_policies = self._build_sla_policies(tables["sla_policies"], quarantine)
        practice = self._load_practice(quarantine)
        manifest_notes = self._check_manifest(counts)
        return Dataset(
            counts=counts,
            tables=tables,
            merchants=merchants,
            orders=orders,
            payments=tuple(payments),
            cod_shipments=cod_shipments,
            settlements=settlements,
            settlement_lines=tuple(settlement_lines),
            contracts=tuple(contracts),
            sla_policies=sla_policies,
            practice=tuple(practice),
            quarantine=quarantine,
            manifest_notes=tuple(manifest_notes),
        )

    def _load_tables(self, quarantine: QuarantineReport):
        with closing(open_readonly(self.config.sqlite_path)) as con:
            con.row_factory = sqlite3.Row
            present = tuple(
                row[0]
                for row in con.execute(
                    "select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name"
                )
            )
            missing = sorted(set(TABLES) - set(present))
            extra = sorted(set(present) - set(TABLES))
            if missing or extra:
                raise DatasetError(f"table mismatch: missing={missing} extra={extra}")

            counts: dict[str, int] = {}
            tables: dict[str, tuple[dict[str, object], ...]] = {}
            for table in TABLES:
                raw_rows = con.execute(f'select * from "{table}"').fetchall()
                counts[table] = len(raw_rows)
                parsed_rows = []
                kinds = COLUMN_KINDS.get(table, {})
                for raw_row in raw_rows:
                    raw = dict(raw_row)
                    record_id = _record_id(table, raw)
                    typed: dict[str, object] = {}
                    row_ok = True
                    for column, value in raw.items():
                        try:
                            typed[column] = parse_value(value, kinds.get(column, "str"), self.config.timezone)
                        except ParseError as exc:
                            quarantine.add(table, record_id, column, exc.reason, exc.raw)
                            row_ok = False
                            break
                    if row_ok:
                        parsed_rows.append(typed)
                tables[table] = tuple(parsed_rows)
        return counts, tables

    def _validate_counts(self, counts: dict[str, int]) -> None:
        mismatches = [
            f"{table}: expected {expected}, got {counts.get(table)}"
            for table, expected in EXPECTED_COUNTS.items()
            if counts.get(table) != expected
        ]
        if mismatches:
            raise DatasetError("row count mismatch: " + "; ".join(mismatches))

    def _build_merchants(self, rows, quarantine: QuarantineReport) -> dict[str, Merchant]:
        result: dict[str, Merchant] = {}
        for row in rows:
            merchant_id = _s(row, "merchant_id").strip()
            record_id = merchant_id or _record_id("merchants", row)
            if not merchant_id:
                quarantine.add("merchants", record_id, "merchant_id", "required value missing", "")
                continue
            if merchant_id in result:
                quarantine.add("merchants", merchant_id, "merchant_id", "duplicate key", merchant_id)
                continue
            channels = tuple(part for part in _s(row, "channels").split("|") if part)
            result[merchant_id] = Merchant(
                merchant_id=merchant_id,
                trade_name=_s(row, "trade_name"),
                business_type=_s(row, "business_type"),
                channels=channels,
                vat_registered=row.get("vat_registered") if isinstance(row.get("vat_registered"), bool) else None,
            )
        return result

    def _build_orders(self, rows, quarantine: QuarantineReport) -> dict[str, SalesOrder]:
        result: dict[str, SalesOrder] = {}
        for row in rows:
            order_id = _s(row, "order_id").strip()
            record_id = order_id or _record_id("sales_orders", row)
            missing = [
                column
                for column in ("order_id", "merchant_id", "channel_code", "order_time")
                if not _s(row, column).strip()
            ]
            if missing:
                for column in missing:
                    quarantine.add("sales_orders", record_id, column, "required value missing", "")
                continue
            if order_id in result:
                quarantine.add("sales_orders", order_id, "order_id", "duplicate key", order_id)
                continue
            result[order_id] = SalesOrder(
                order_id=order_id,
                merchant_id=_s(row, "merchant_id").strip(),
                channel_code=_s(row, "channel_code").strip(),
                channel_order_ref=_s(row, "channel_order_ref"),
                order_time=_dt(row, "order_time"),
                fulfillment_status=_s(row, "fulfillment_status"),
                promise_deliver_by=_dt(row, "promise_deliver_by"),
                delivered_at=_dt(row, "delivered_at"),
                cancelled_at=_dt(row, "cancelled_at"),
                oms_payment_status=_s(row, "oms_payment_status"),
                oms_settlement_status=_s(row, "oms_settlement_status"),
                oms_paid_amount_vnd=_i(row, "oms_paid_amount_vnd"),
                gmv_vnd=_i(row, "gmv_vnd"),
                discount_merchant_vnd=_i(row, "discount_merchant_vnd"),
                discount_platform_vnd=_i(row, "discount_platform_vnd"),
                shipping_customer_vnd=_i(row, "shipping_customer_vnd"),
                shipping_merchant_vnd=_i(row, "shipping_merchant_vnd"),
                seller_basis_vnd=_i(row, "seller_basis_vnd"),
                customer_payable_vnd=_i(row, "customer_payable_vnd"),
                vat_rate_bps=_i(row, "vat_rate_bps"),
            )
        return result

    def _build_payments(self, rows, quarantine: QuarantineReport) -> list[Payment]:
        result: list[Payment] = []
        for row in rows:
            payment_id = _s(row, "payment_id").strip()
            record_id = payment_id or _record_id("payments", row)
            missing = [
                column
                for column in ("payment_id", "merchant_id", "provider_code", "method_code", "status")
                if not _s(row, column).strip()
            ]
            if missing:
                for column in missing:
                    quarantine.add("payments", record_id, column, "required value missing", "")
                continue
            result.append(
                Payment(
                    payment_id=payment_id,
                    merchant_id=_s(row, "merchant_id").strip(),
                    order_id=_s(row, "order_id").strip(),
                    channel_code=_s(row, "channel_code"),
                    provider_code=_s(row, "provider_code").strip(),
                    method_code=_s(row, "method_code").strip(),
                    provider_txn_id=_s(row, "provider_txn_id"),
                    provider_order_ref=_s(row, "provider_order_ref"),
                    initiated_at=_dt(row, "initiated_at"),
                    completed_at=_dt(row, "completed_at"),
                    status=_s(row, "status").strip(),
                    amount_vnd=_i(row, "amount_vnd"),
                    fee_vnd=_i(row, "fee_vnd"),
                    net_vnd=_i(row, "net_vnd"),
                    failure_reason=_s(row, "failure_reason"),
                )
            )
        return result

    def _build_cod_shipments(self, rows, quarantine: QuarantineReport) -> dict[str, CodShipment]:
        result: dict[str, CodShipment] = {}
        for row in rows:
            order_id = _s(row, "order_id").strip()
            record_id = _s(row, "shipment_id").strip() or _record_id("cod_shipments", row)
            missing = [
                column
                for column in ("shipment_id", "order_id", "merchant_id", "carrier", "remittance_status")
                if not _s(row, column).strip()
            ]
            if missing:
                for column in missing:
                    quarantine.add("cod_shipments", record_id, column, "required value missing", "")
                continue
            if order_id in result:
                quarantine.add("cod_shipments", record_id, "order_id", "duplicate key", order_id)
                continue
            result[order_id] = CodShipment(
                shipment_id=_s(row, "shipment_id").strip(),
                order_id=order_id,
                merchant_id=_s(row, "merchant_id").strip(),
                carrier=_s(row, "carrier").strip(),
                cod_amount_vnd=_i(row, "cod_amount_vnd"),
                carrier_fee_vnd=_i(row, "carrier_fee_vnd"),
                expected_remit_date=row.get("expected_remit_date"),
                remittance_status=_s(row, "remittance_status").strip(),
                remitted_at=_dt(row, "remitted_at"),
            )
        return result

    def _build_settlements(self, rows, quarantine: QuarantineReport) -> dict[str, Settlement]:
        result: dict[str, Settlement] = {}
        for row in rows:
            settlement_id = _s(row, "settlement_id").strip()
            record_id = settlement_id or _record_id("settlements", row)
            missing = [
                column
                for column in ("settlement_id", "merchant_id", "provider_code", "status")
                if not _s(row, column).strip()
            ]
            if missing:
                for column in missing:
                    quarantine.add("settlements", record_id, column, "required value missing", "")
                continue
            if settlement_id in result:
                quarantine.add("settlements", settlement_id, "settlement_id", "duplicate key", settlement_id)
                continue
            result[settlement_id] = Settlement(
                settlement_id=settlement_id,
                merchant_id=_s(row, "merchant_id").strip(),
                provider_code=_s(row, "provider_code").strip(),
                settlement_date=row.get("settlement_date"),
                status=_s(row, "status").strip(),
                net_vnd=_i(row, "net_vnd"),
                bank_reference=_s(row, "bank_reference"),
                paid_out_at=_dt(row, "paid_out_at"),
            )
        return result

    def _build_settlement_lines(self, rows, quarantine: QuarantineReport) -> list[SettlementLine]:
        result: list[SettlementLine] = []
        for row in rows:
            line_id = _s(row, "line_id").strip()
            record_id = line_id or _record_id("settlement_lines", row)
            missing = [
                column
                for column in ("line_id", "settlement_id", "merchant_id", "provider_code", "line_type")
                if not _s(row, column).strip()
            ]
            if missing:
                for column in missing:
                    quarantine.add("settlement_lines", record_id, column, "required value missing", "")
                continue
            result.append(
                SettlementLine(
                    line_id=line_id,
                    settlement_id=_s(row, "settlement_id").strip(),
                    merchant_id=_s(row, "merchant_id").strip(),
                    provider_code=_s(row, "provider_code").strip(),
                    channel_order_ref=_s(row, "channel_order_ref"),
                    provider_txn_id=_s(row, "provider_txn_id"),
                    line_type=_s(row, "line_type").strip(),
                    amount_vnd=_i(row, "amount_vnd"),
                )
            )
        return result

    def _build_contracts(self, rows, quarantine: QuarantineReport) -> list[Contract]:
        result: list[Contract] = []
        for row in rows:
            contract_id = _s(row, "contract_id").strip()
            record_id = contract_id or _record_id("merchant_provider_contracts", row)
            missing = [
                column
                for column in ("contract_id", "merchant_id", "provider_code", "method_code", "effective_from")
                if not _s(row, column).strip()
            ]
            if missing:
                for column in missing:
                    quarantine.add(
                        "merchant_provider_contracts", record_id, column, "required value missing", ""
                    )
                continue
            effective_from = row.get("effective_from")
            effective_to = row.get("effective_to")
            percent_bps = _i(row, "percent_bps", 0)
            fixed_fee_vnd = _i(row, "fixed_fee_vnd", 0)
            commission_bps = _i(row, "commission_bps", 0)
            payment_fee_bps = _i(row, "payment_fee_bps", 0)
            withholding_bps = _i(row, "withholding_bps", 0)
            sla_business_days = _i(row, "sla_business_days", 0)
            cutoff_hour = _i(row, "cutoff_hour", 24)
            if (
                any(
                    val < 0
                    for val in (
                        percent_bps,
                        fixed_fee_vnd,
                        commission_bps,
                        payment_fee_bps,
                        withholding_bps,
                        sla_business_days,
                    )
                )
                or not (0 <= cutoff_hour <= 24)
                or (effective_to is not None and effective_from > effective_to)
            ):
                quarantine.add(
                    "merchant_provider_contracts",
                    record_id,
                    "contract_terms",
                    "invalid contract bounds",
                    record_id,
                )
                continue
            result.append(
                Contract(
                    contract_id=contract_id,
                    merchant_id=_s(row, "merchant_id").strip(),
                    rail_code=_s(row, "rail_code").strip(),
                    provider_code=_s(row, "provider_code").strip(),
                    method_code=_s(row, "method_code").strip(),
                    effective_from=effective_from,
                    effective_to=effective_to,
                    percent_bps=percent_bps,
                    fixed_fee_vnd=fixed_fee_vnd,
                    commission_bps=commission_bps,
                    payment_fee_bps=payment_fee_bps,
                    withholding_bps=withholding_bps,
                    sla_business_days=sla_business_days,
                    cutoff_hour=cutoff_hour,
                )
            )
        return result

    def _build_sla_policies(self, rows, quarantine: QuarantineReport) -> dict[tuple[str, str], SlaPolicy]:
        result: dict[tuple[str, str], SlaPolicy] = {}
        for row in rows:
            provider_code = _s(row, "provider_code")
            method_code = _s(row, "method_code")
            record_id = f"{provider_code}:{method_code}"
            if not provider_code or not method_code:
                quarantine.add(
                    "sla_policies", record_id, "provider_code" if not provider_code else "method_code",
                    "required value missing", "",
                )
                continue
            result[(provider_code, method_code)] = SlaPolicy(
                provider_code=provider_code,
                method_code=method_code,
                sla_business_days=_i(row, "sla_business_days", 0),
                cutoff_hour_local=_i(row, "cutoff_hour_local", 24),
                grace_business_days=_i(row, "grace_business_days", 1),
            )
        return result

    def _load_practice(self, quarantine: QuarantineReport) -> list[PracticeRow]:
        path = self.config.practice_path
        if not path.exists():
            return []
        rows: list[PracticeRow] = []
        with path.open(newline="", encoding="utf-8-sig") as handle:
            for raw in csv.DictReader(handle):
                order_id = (raw.get("order_id") or "").strip()
                raw_net = (raw.get("contractual_net_vnd") or "").strip()
                raw_date = (raw.get("expected_payout_date") or "").strip()
                if not order_id:
                    quarantine.add("practice_set", "", "order_id", "required value missing", "")
                    continue
                try:
                    net = parse_optional_int(raw_net)
                    expected = parse_date(raw_date)
                except ParseError as exc:
                    quarantine.add("practice_set", order_id, "practice", exc.reason, exc.raw)
                    continue
                rows.append(
                    PracticeRow(
                        order_id=order_id,
                        contractual_net_vnd=net,
                        expected_payout_date=expected,
                        raw_net=raw_net,
                        raw_date=raw_date,
                    )
                )
        if quarantine.by_table().get("practice_set"):
            raise DatasetError("malformed practice_set rows")
        return rows

    def _check_manifest(self, counts: dict[str, int]) -> list[str]:
        notes: list[str] = []
        manifest_path = self.config.manifest_path
        if not manifest_path.exists():
            notes.append(f"manifest: missing {manifest_path}")
            return notes
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected_hash = manifest.get("sqlite", {}).get("sha256")
        actual_hash = hashlib.sha256(self.config.sqlite_path.read_bytes()).hexdigest()
        if expected_hash == actual_hash:
            notes.append("manifest: sqlite sha256 matches")
        else:
            notes.append(f"manifest: sqlite sha256 mismatch (expected {expected_hash}, got {actual_hash})")
        expected_as_of = manifest.get("as_of")
        if expected_as_of != self.config.as_of_date.isoformat():
            notes.append(f"manifest: as_of mismatch (manifest {expected_as_of}, config {self.config.as_of_date})")
        manifest_tables = manifest.get("sqlite", {}).get("tables", {})
        count_mismatch = {
            table: (manifest_tables.get(table), counts.get(table))
            for table in TABLES
            if manifest_tables.get(table) != counts.get(table)
        }
        if count_mismatch:
            notes.append(f"manifest: table count mismatch {count_mismatch}")

        file_mismatch = []
        files = manifest.get("files", {})
        for relative, meta in files.items():
            path = self.config.dataset_dir / relative
            if not path.exists():
                file_mismatch.append(f"{relative}: missing")
                continue
            digest = hashlib.md5(path.read_bytes()).hexdigest()
            if digest != meta.get("md5"):
                file_mismatch.append(f"{relative}: md5 mismatch")
        if file_mismatch:
            notes.append("manifest: source file mismatch " + "; ".join(file_mismatch))
        else:
            notes.append(f"manifest: {len(files)} source files md5 match")
        return notes


class CsvContractSource:
    """Loads merchant provider contracts from reference/merchant_provider_contracts.csv.

    Reuses ``DatasetLoader._build_contracts`` and strict field parsing, and degrades
    gracefully to an empty tuple when the external dataset CSV is absent.
    """

    def __init__(self, config: Config) -> None:
        self.config = config

    def _load_all(self) -> tuple[Contract, ...]:
        csv_path = self.config.reference_dir / "merchant_provider_contracts.csv"
        if not csv_path.is_file():
            return ()
        kinds = COLUMN_KINDS["merchant_provider_contracts"]
        quarantine = QuarantineReport()
        parsed_rows: list[dict[str, object]] = []
        try:
            with csv_path.open(newline="", encoding="utf-8-sig") as handle:
                for raw in csv.DictReader(handle):
                    typed: dict[str, object] = {}
                    row_ok = True
                    for column, value in raw.items():
                        if column is None:
                            continue
                        try:
                            parsed = parse_value(
                                value, kinds.get(column, "str"), self.config.timezone
                            )
                        except ParseError:
                            row_ok = False
                            break
                        if parsed is not None:
                            typed[column] = parsed
                    if row_ok:
                        parsed_rows.append(typed)
        except OSError:
            return ()
        loader = DatasetLoader(self.config)
        return tuple(loader._build_contracts(parsed_rows, quarantine))

    def contracts_for_merchant(self, merchant_id: str) -> tuple[Contract, ...]:
        target = merchant_id.strip()
        if not target:
            return ()
        return tuple(c for c in self._load_all() if c.merchant_id == target)
