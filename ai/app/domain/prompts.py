"""Pure prompt builders (no PII, no network calls)."""

from __future__ import annotations

from app.domain.models import DraftType, OrderContext


def build_explain_prompt(order: OrderContext) -> str:
    return (
        f"Explain reconciliation order {order.order_id} ({order.channel_code}): "
        f"root_cause={order.root_cause_code}, exposure_vnd={order.open_exposure_vnd}, "
        f"approval_level={order.approval_level}, changes_books={order.changes_books}."
    )


def build_draft_prompt(order: OrderContext, draft_type: DraftType) -> str:
    return (
        f"Draft {draft_type} for order {order.order_id} ({order.channel_code}): "
        f"root_cause={order.root_cause_code}, exposure_vnd={order.open_exposure_vnd}."
    )
