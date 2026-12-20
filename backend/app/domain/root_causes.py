from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.domain import exposure
from app.domain.models import ReconciliationSnapshot


@dataclass(frozen=True)
class RootCauseMeta:
    code: str
    is_exception: bool
    owner_team: str
    loss_stage: str


ROOT_CAUSE_META: dict[str, RootCauseMeta] = {
    "NONE": RootCauseMeta("NONE", False, "", "none"),
    "IN_TRANSIT": RootCauseMeta("IN_TRANSIT", False, "", "in_transit"),
    "FEE_NOT_ACCRUED": RootCauseMeta("FEE_NOT_ACCRUED", True, "merchant_finance", "accounting"),
    "FEE_OVERCHARGE": RootCauseMeta("FEE_OVERCHARGE", True, "payment_ops", "at_risk"),
    "STALE_FEE_SCHEDULE": RootCauseMeta("STALE_FEE_SCHEDULE", True, "merchant_finance", "accounting"),
    "SETTLEMENT_LATE": RootCauseMeta("SETTLEMENT_LATE", True, "payment_ops", "at_risk"),
    "REFUND_NOT_SYNCED": RootCauseMeta("REFUND_NOT_SYNCED", True, "merchant_finance", "accounting"),
    "COD_NOT_REMITTED": RootCauseMeta("COD_NOT_REMITTED", True, "carrier_ops", "at_risk"),
    "TRANSFER_UNMATCHED": RootCauseMeta("TRANSFER_UNMATCHED", True, "bank_recon", "unapplied"),
    "DUPLICATE_CAPTURE": RootCauseMeta("DUPLICATE_CAPTURE", True, "payment_ops", "excess"),
    "PARTIAL_PAYMENT": RootCauseMeta("PARTIAL_PAYMENT", True, "merchant_finance", "at_risk"),
    "PLATFORM_SUBSIDY_MISSING": RootCauseMeta("PLATFORM_SUBSIDY_MISSING", True, "merchant_finance", "accounting"),
    "COMMISSION_NOT_ACCRUED": RootCauseMeta("COMMISSION_NOT_ACCRUED", True, "merchant_finance", "accounting"),
    "PROVIDER_HOLD": RootCauseMeta("PROVIDER_HOLD", True, "payment_ops", "at_risk"),
    "SHIPPING_OMITTED": RootCauseMeta("SHIPPING_OMITTED", True, "payment_ops", "at_risk"),
    "CHARGEBACK": RootCauseMeta("CHARGEBACK", True, "payment_ops", "realized"),
    "CANCEL_NOT_REFUNDED": RootCauseMeta("CANCEL_NOT_REFUNDED", True, "merchant_finance", "excess"),
    "ORDER_MAPPING_ERROR": RootCauseMeta("ORDER_MAPPING_ERROR", True, "payment_ops", "allocation"),
    "FALSE_PAYMENT_SUCCESS": RootCauseMeta("FALSE_PAYMENT_SUCCESS", True, "payment_ops", "at_risk"),
    "CASH_DRAWER_SHORT": RootCauseMeta("CASH_DRAWER_SHORT", True, "store_ops", "realized"),
    "WITHHOLDING_NOT_ACCRUED": RootCauseMeta("WITHHOLDING_NOT_ACCRUED", True, "merchant_finance", "accounting"),
    "PAYOUT_NETTING": RootCauseMeta("PAYOUT_NETTING", True, "marketplace_ops", "at_risk"),
}


@dataclass(frozen=True)
class RootCauseDecision:
    code: str
    exposure_vnd: int
    priority: str
    approval_level: int
    changes_books: bool
    owner_team: str
    is_exception: bool
    contributing_signals: tuple[str, ...]
    candidates: tuple[str, ...]


def catalog_from_dataset(dataset) -> dict[str, RootCauseMeta]:
    rows = dataset.tables.get("root_causes", ())
    if not rows:
        return ROOT_CAUSE_META
    catalog = dict(ROOT_CAUSE_META)
    for row in rows:
        code = str(row.get("root_cause_code") or "").strip()
        if code not in catalog:
            continue
        current = catalog[code]
        is_exception = row.get("is_exception")
        catalog[code] = RootCauseMeta(
            code=code,
            is_exception=is_exception if isinstance(is_exception, bool) else current.is_exception,
            owner_team=str(row.get("default_owner") or ""),
            loss_stage=str(row.get("loss_stage") or current.loss_stage),
        )
    return catalog


def _positive(value: int | None) -> bool:
    return value is not None and value > 0


def candidate_codes(snapshot: ReconciliationSnapshot) -> tuple[str, ...]:
    found: list[str] = []
    if snapshot.duplicate_capture:
        found.append("DUPLICATE_CAPTURE")
    if snapshot.cancelled and not snapshot.refunded_completed and (
        snapshot.captured or snapshot.actual_net_vnd != 0
    ):
        found.append("CANCEL_NOT_REFUNDED")
    if snapshot.mapping_error:
        found.append("ORDER_MAPPING_ERROR")
    if snapshot.false_payment_success:
        found.append("FALSE_PAYMENT_SUCCESS")
    if snapshot.transfer_unmatched:
        found.append("TRANSFER_UNMATCHED")
    if snapshot.provider_hold:
        found.append("PROVIDER_HOLD")
    if snapshot.cod_not_remitted:
        found.append("COD_NOT_REMITTED")
    if snapshot.settlement_late:
        found.append("SETTLEMENT_LATE")
    if _positive(snapshot.partial_missing_vnd):
        found.append("PARTIAL_PAYMENT")
    if snapshot.refund_not_synced:
        found.append("REFUND_NOT_SYNCED")
    if _positive(snapshot.fee_overcharge_vnd):
        found.append("FEE_OVERCHARGE")
    if _positive(snapshot.fee_not_accrued_vnd):
        found.append("FEE_NOT_ACCRUED")
    if _positive(snapshot.stale_fee_schedule_vnd):
        found.append("STALE_FEE_SCHEDULE")
    if _positive(snapshot.commission_not_accrued_vnd):
        found.append("COMMISSION_NOT_ACCRUED")
    if _positive(snapshot.withholding_not_accrued_vnd):
        found.append("WITHHOLDING_NOT_ACCRUED")
    if _positive(snapshot.platform_subsidy_missing_vnd):
        found.append("PLATFORM_SUBSIDY_MISSING")
    if _positive(snapshot.shipping_omitted_vnd):
        found.append("SHIPPING_OMITTED")
    if _positive(snapshot.chargeback_vnd):
        found.append("CHARGEBACK")
    if _positive(snapshot.cash_drawer_short_vnd):
        found.append("CASH_DRAWER_SHORT")
    if _positive(snapshot.payout_netting_vnd):
        found.append("PAYOUT_NETTING")

    if found:
        return tuple(found)
    if (
        snapshot.captured
        and snapshot.expected_net_vnd is not None
        and not snapshot.overdue
        and snapshot.actual_net_vnd < snapshot.expected_net_vnd
    ):
        return ("IN_TRANSIT",)
    return ("NONE",)


def classify(
    snapshot: ReconciliationSnapshot,
    catalog: dict[str, RootCauseMeta] | None = None,
) -> RootCauseDecision:
    reference = catalog or ROOT_CAUSE_META
    candidates = candidate_codes(snapshot)
    scored = [
        (exposure.sort_key(code, exposure.exposure_for(code, snapshot), snapshot.expected_payout_date), code)
        for code in candidates
    ]
    scored.sort(key=lambda item: item[0])
    chosen = scored[0][1]
    exposure_vnd = exposure.exposure_for(chosen, snapshot)
    changes_books = exposure.changes_books_for(chosen)
    meta = reference[chosen]
    contributing = tuple(sorted(code for _, code in scored[1:]))
    return RootCauseDecision(
        code=chosen,
        exposure_vnd=exposure_vnd,
        priority=exposure.priority_for(chosen),
        approval_level=exposure.approval_for(chosen, exposure_vnd, changes_books),
        changes_books=changes_books,
        owner_team=meta.owner_team,
        is_exception=meta.is_exception,
        contributing_signals=contributing,
        candidates=candidates,
    )


def snapshot_from_mapping(data: dict[str, object]) -> ReconciliationSnapshot:
    values = dict(data)
    raw_date = values.get("expected_payout_date")
    if isinstance(raw_date, str):
        values["expected_payout_date"] = (
            date.fromisoformat(raw_date.strip()) if raw_date.strip() else None
        )
    values.setdefault("evidence_ids", ())
    if isinstance(values.get("evidence_ids"), list):
        values["evidence_ids"] = tuple(values["evidence_ids"])
    return ReconciliationSnapshot(**values)
