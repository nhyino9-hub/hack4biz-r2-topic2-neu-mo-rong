"""Pure domain models, primitives, and guardrails for AI advisory flows (ZERO I/O)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

DraftType = Literal["claim", "refund", "journal"]
ConfidenceLevel = Literal["high", "medium", "low"]
ConsentStatus = Literal["GRANTED", "PENDING", "REVOKED"]
KnowledgeShelf = Literal["reconciliation_playbook", "vpbank_official"]

IN_TRANSIT_LOCK_REASON = "Đơn đang trong hạn quyết toán — chưa được khiếu nại"
ADVISORY_DISCLAIMER = (
    "Nội dung AI chỉ mang tính đề xuất tham khảo — cần con người kiểm tra và phê duyệt trước khi thực hiện."
)


def _validate_unit_interval(value: float, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a finite number in [0.0, 1.0].")
    numeric = float(value)
    if not math.isfinite(numeric) or not (0.0 <= numeric <= 1.0):
        raise ValueError(
            f"{field_name} must be within [0.0, 1.0], got {value!r}."
        )


def confidence_to_level(confidence: float) -> ConfidenceLevel:
    """Map numeric confidence in [0.0, 1.0] to AD-5 discrete confidence level."""
    _validate_unit_interval(confidence, "confidence")
    value = float(confidence)
    if value >= 0.75:
        return "high"
    if value >= 0.45:
        return "medium"
    return "low"


def normalize_probabilities(
    items: Sequence[Mapping[str, Any]] | Mapping[str, float | int],
) -> dict[str, float]:
    """Normalize wire-format `[{'label': str, 'probability': float}]` or a label->weight mapping to sum 1.0."""
    if isinstance(items, (str, bytes)):
        raise ValueError("probabilities must be a mapping or a sequence of items.")

    pairs: list[tuple[str, float]] = []
    if isinstance(items, Mapping):
        for raw_label, raw_weight in items.items():
            if not isinstance(raw_label, str):
                raise ValueError("probability label must be a string.")
            label = raw_label.strip()
            if not label:
                raise ValueError("probability label must not be empty.")
            if isinstance(raw_weight, bool) or not isinstance(raw_weight, (int, float)):
                raise ValueError(f"probability for {label!r} must be numeric.")
            weight = float(raw_weight)
            if not math.isfinite(weight) or weight < 0.0:
                raise ValueError(
                    f"probability for {label!r} must be finite and non-negative."
                )
            pairs.append((label, weight))
    else:
        for entry in items:
            if not isinstance(entry, Mapping):
                raise ValueError("each probability entry must be a mapping.")
            if "label" not in entry or "probability" not in entry:
                raise ValueError(
                    "each probability entry must contain 'label' and 'probability'."
                )
            raw_label = entry["label"]
            if not isinstance(raw_label, str):
                raise ValueError("probability label must be a string.")
            label = raw_label.strip()
            if not label:
                raise ValueError("probability label must not be empty.")
            raw_weight = entry["probability"]
            if isinstance(raw_weight, bool) or not isinstance(raw_weight, (int, float)):
                raise ValueError(f"probability for {label!r} must be numeric.")
            weight = float(raw_weight)
            if not math.isfinite(weight) or weight < 0.0:
                raise ValueError(
                    f"probability for {label!r} must be finite and non-negative."
                )
            pairs.append((label, weight))

    if not pairs:
        raise ValueError("probabilities must not be empty.")

    aggregated: dict[str, float] = {}
    for label, weight in pairs:
        aggregated[label] = aggregated.get(label, 0.0) + weight

    total = sum(aggregated.values())
    if not math.isfinite(total) or total <= 0.0:
        raise ValueError("sum of probabilities must be greater than zero.")

    return {label: weight / total for label, weight in aggregated.items()}


@dataclass(frozen=True)
class NoulResult:
    """System 1 binary polarity judgment primitive (AD-5)."""

    value: float

    def __post_init__(self) -> None:
        _validate_unit_interval(self.value, "NoulResult.value")


@dataclass(frozen=True)
class ChoiceResult:
    """System 1 discrete classification primitive with normalized probabilities (AD-5)."""

    choice: str
    probabilities: dict[str, float]
    confidence: float

    def __post_init__(self) -> None:
        _validate_unit_interval(self.confidence, "ChoiceResult.confidence")


@dataclass(frozen=True)
class ScoreResult:
    """System 1 ordinal rubric scoring primitive (AD-5)."""

    score: int
    probabilities: dict[str, float]
    confidence: float

    def __post_init__(self) -> None:
        if isinstance(self.score, bool) or not isinstance(self.score, int):
            raise ValueError("ScoreResult.score must be an integer.")
        _validate_unit_interval(self.confidence, "ScoreResult.confidence")


@dataclass(frozen=True)
class KnowledgeChunk:
    """Structured local RAG document chunk with provenance and effective date (AD-6)."""

    doc_id: str
    shelf: KnowledgeShelf
    source_name: str
    effective_date: str
    content: str
    unpublished_notes: list[str] = field(default_factory=list)
    scope_constraints: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class HypothesisItem:
    """Grounded hypothesis for ambiguous Flow 1 explanations (AD-10)."""

    statement: str
    evidence_ids: tuple[str, ...] = ()
    confidence: ConfidenceLevel = "medium"


@dataclass(frozen=True)
class EvidenceItem:
    """Single reconciliation evidence record (masked, integer VND)."""

    source: str
    record_id: str
    summary: str
    amount_vnd: int | None = None
    mismatch: bool | None = None


@dataclass(frozen=True)
class OrderFees:
    """Integer VND fee breakdown for an order."""

    processing_fee_vnd: int = 0
    commission_vnd: int = 0
    withholding_vnd: int = 0
    shipping_merchant_vnd: int = 0


@dataclass(frozen=True)
class OrderContext:
    order_id: str
    merchant_id: str
    channel_code: str
    root_cause_code: str
    open_exposure_vnd: int
    changes_books: bool
    approval_level: int
    consent_granted: bool | None = None
    consent_ai_granted: bool | None = None
    consent_vpbank_granted: bool | None = None
    consent_status: ConsentStatus | None = None
    method_code: str | None = None
    contributing_signals: tuple[str, ...] = ()
    order_time: str | None = None
    gmv_vnd: int | None = None
    seller_basis_vnd: int | None = None
    customer_payable_vnd: int | None = None
    fees: OrderFees | None = None
    contractual_net_vnd: int | None = None
    estimated_net_vnd: int | None = None
    rail_assumption: bool = False
    expected_payout_date: str | None = None
    owner_team: str | None = None
    evidence: tuple[EvidenceItem, ...] = ()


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
