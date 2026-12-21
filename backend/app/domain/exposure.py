from __future__ import annotations

from datetime import date

from app.domain.models import ReconciliationSnapshot

NONE = "NONE"
IN_TRANSIT = "IN_TRANSIT"

ZERO_EXPOSURE = frozenset(
    {
        NONE,
        IN_TRANSIT,
        "FEE_NOT_ACCRUED",
        "STALE_FEE_SCHEDULE",
        "COMMISSION_NOT_ACCRUED",
        "WITHHOLDING_NOT_ACCRUED",
        "PLATFORM_SUBSIDY_MISSING",
        "REFUND_NOT_SYNCED",
        "TRANSFER_UNMATCHED",
        "ORDER_MAPPING_ERROR",
    }
)

TIER = {
    "DUPLICATE_CAPTURE": 1,
    "CANCEL_NOT_REFUNDED": 1,
    "ORDER_MAPPING_ERROR": 2,
    "FALSE_PAYMENT_SUCCESS": 2,
    "TRANSFER_UNMATCHED": 2,
    "CHARGEBACK": 3,
    "CASH_DRAWER_SHORT": 3,
    "COD_NOT_REMITTED": 3,
    "PROVIDER_HOLD": 3,
    "SETTLEMENT_LATE": 3,
    "SHIPPING_OMITTED": 3,
    "PAYOUT_NETTING": 3,
    "FEE_OVERCHARGE": 3,
    "PARTIAL_PAYMENT": 3,
    "FEE_NOT_ACCRUED": 4,
    "STALE_FEE_SCHEDULE": 4,
    "COMMISSION_NOT_ACCRUED": 4,
    "WITHHOLDING_NOT_ACCRUED": 4,
    "PLATFORM_SUBSIDY_MISSING": 4,
    "REFUND_NOT_SYNCED": 4,
    IN_TRANSIT: 5,
    NONE: 5,
}

P1 = frozenset(
    {"DUPLICATE_CAPTURE", "CANCEL_NOT_REFUNDED", "CHARGEBACK", "CASH_DRAWER_SHORT"}
)
P3 = frozenset(
    {
        "FEE_NOT_ACCRUED",
        "STALE_FEE_SCHEDULE",
        "COMMISSION_NOT_ACCRUED",
        "WITHHOLDING_NOT_ACCRUED",
        "PLATFORM_SUBSIDY_MISSING",
        "REFUND_NOT_SYNCED",
    }
)

CHANGES_BOOKS = frozenset(
    {
        "DUPLICATE_CAPTURE",
        "CANCEL_NOT_REFUNDED",
        "REFUND_NOT_SYNCED",
        "FEE_NOT_ACCRUED",
        "STALE_FEE_SCHEDULE",
        "COMMISSION_NOT_ACCRUED",
        "WITHHOLDING_NOT_ACCRUED",
        "PLATFORM_SUBSIDY_MISSING",
        "CASH_DRAWER_SHORT",
        "CHARGEBACK",
        "ORDER_MAPPING_ERROR",
    }
)

APPROVAL_THRESHOLD_VND = 1_000_000


def exposure_for(code: str, snapshot: ReconciliationSnapshot) -> int:
    if code in ZERO_EXPOSURE:
        return 0
    expected = snapshot.expected_net_vnd or 0
    if code == "FEE_OVERCHARGE":
        return snapshot.fee_overcharge_vnd or 0
    if code in {"SETTLEMENT_LATE", "COD_NOT_REMITTED", "PROVIDER_HOLD"}:
        return expected - snapshot.actual_net_vnd
    if code == "DUPLICATE_CAPTURE":
        return (
            expected - snapshot.actual_net_vnd
            if snapshot.actual_net_vnd > expected
            else -expected
        )
    if code == "PARTIAL_PAYMENT":
        return snapshot.partial_missing_vnd or 0
    if code == "SHIPPING_OMITTED":
        return snapshot.shipping_omitted_vnd or 0
    if code == "CHARGEBACK":
        return snapshot.chargeback_vnd or 0
    if code == "CANCEL_NOT_REFUNDED":
        basis = (
            snapshot.expected_net_vnd
            if snapshot.expected_net_vnd is not None
            else snapshot.actual_net_vnd
        )
        return -basis
    if code == "FALSE_PAYMENT_SUCCESS":
        return snapshot.customer_payable_vnd
    if code == "CASH_DRAWER_SHORT":
        return snapshot.cash_drawer_short_vnd or 0
    if code == "PAYOUT_NETTING":
        return snapshot.payout_netting_vnd or 0
    return 0


def tier_for(code: str) -> int:
    return TIER[code]


def priority_for(code: str) -> str:
    if code in {NONE, IN_TRANSIT}:
        return "NONE"
    if code in P1:
        return "P1"
    if code in P3:
        return "P3"
    return "P2"


def changes_books_for(code: str) -> bool:
    return code in CHANGES_BOOKS


def approval_for(code: str, exposure_vnd: int, changes_books: bool) -> int:
    if code in {NONE, IN_TRANSIT}:
        return 0
    if abs(exposure_vnd) > APPROVAL_THRESHOLD_VND or changes_books:
        return 2
    return 1


def sort_key(code: str, exposure_vnd: int, expected_payout_date: date | None):
    return (
        tier_for(code),
        -abs(exposure_vnd),
        expected_payout_date or date.max,
        code,
    )
