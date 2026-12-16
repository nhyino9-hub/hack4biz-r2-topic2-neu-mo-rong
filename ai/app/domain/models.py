"""Pure domain models and guardrails for AI advisory flows (ZERO I/O)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

DraftType = Literal["claim", "refund", "journal"]

IN_TRANSIT_LOCK_REASON = "Đơn đang trong hạn quyết toán — chưa được khiếu nại"
ADVISORY_DISCLAIMER = (
    "Nội dung AI chỉ mang tính đề xuất tham khảo — cần con người kiểm tra và phê duyệt trước khi thực hiện."
)


@dataclass(frozen=True)
class OrderContext:
    order_id: str
    merchant_id: str
    channel_code: str
    root_cause_code: str
    open_exposure_vnd: int
    changes_books: bool
    approval_level: int
    consent_granted: bool


@dataclass(frozen=True)
class ExplanationResult:
    what_happened: str
    why: str
    next_step: str
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER


@dataclass(frozen=True)
class DraftResult:
    draft_type: DraftType
    content: str
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER


def check_draft_allowed(order: OrderContext, draft_type: DraftType) -> str | None:
    """Return a Vietnamese lock reason if the draft is disallowed, else None."""
    if order.root_cause_code == "IN_TRANSIT":
        return IN_TRANSIT_LOCK_REASON
    if draft_type == "claim" and order.open_exposure_vnd <= 0:
        return "Chỉ bật khi shop còn thiếu tiền phải thu (sai lệch mở > 0 ₫)."
    if draft_type == "refund" and order.open_exposure_vnd >= 0:
        return "Chỉ bật khi shop đang giữ thừa tiền của khách (sai lệch mở < 0 ₫)."
    if draft_type == "journal" and not order.changes_books:
        return "Đơn hàng này không phát sinh điều chỉnh sổ kế toán."
    return None
