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
VpbankServiceName = Literal["MerchantQR", "POS/SmartPOS", "SoftPOS", "EcomPay"]
ChannelVerdict = Literal["keep", "switch_provider", "add", "drop"]
RecommendationMode = Literal["service", "evidence_only"]
CashflowPerspective = Literal["merchant", "bank"]
CashflowOverallLevel = Literal["stable", "watch", "action", "insufficient"]
ActorRole = Literal["merchant_owner", "accountant", "rm_vpbank"]
Locale = Literal["vi", "en"]
AssistantStatus = Literal[
    "answered",
    "needs_clarification",
    "needs_review",
    "investigating",
    "denied",
]
UiActionType = Literal[
    "navigate",
    "apply_filter",
    "open_order",
    "highlight_evidence",
    "prefill_draft",
]

# BRD_DOSANA_v1.1.md §11.1 — 7 channel scoring criteria (P-13 total weight = 100)
CHANNEL_SCORING_CRITERIA_WEIGHTS: dict[str, int] = {
    "fee_vs_contract": 15,
    "effective_fee_rate": 15,
    "settlement_speed": 20,
    "match_rate": 20,
    "exposure_at_risk": 15,
    "ageing_profile": 5,
    "provider_concentration": 10,
}

SAFE_UI_ACTION_TYPES: frozenset[str] = frozenset(
    {
        "navigate",
        "apply_filter",
        "open_order",
        "highlight_evidence",
        "prefill_draft",
    }
)

IN_TRANSIT_LOCK_REASON = "Đơn đang trong hạn quyết toán — chưa được khiếu nại"
NONE_LOCK_REASON = "Đơn đã đối soát khớp (0 ₫) — không cần lập bản nháp xử lý"
ADVISORY_DISCLAIMER = (
    "Nội dung AI chỉ mang tính đề xuất tham khảo — cần con người kiểm tra và phê duyệt trước khi thực hiện."
)
ADVISORY_DISCLAIMER_EN = (
    "AI content is advisory only — human review and approval are required before taking any action."
)
VPBANK_SLA_ASSUMPTION_TEXT = (
    "Cần VPBank xác nhận [GIẢ ĐỊNH — biểu phí 01/08/2026 không nêu SLA]"
)
CASHFLOW_DATA_LIMITATIONS = (
    "Dữ liệu hiện có chỉ phản ánh doanh thu và đối soát thanh toán; chưa có giá vốn, "
    "chi phí vận hành và dư nợ nên không chấm điểm tín dụng hay đề xuất hạn mức vay."
)


def format_vnd(amount: int) -> str:
    """Format integer VND in Vietnamese dot-separated style with ₫ symbol."""
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise ValueError("VND amount must be an integer.")
    sign = "-" if amount < 0 else ""
    grouped = f"{abs(amount):,}".replace(",", ".")
    return f"{sign}{grouped} ₫"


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
class ConsentContext:
    """Multi-purpose fail-closed consent inputs shared across V1 & V2 flows."""

    consent_granted: bool | None = None
    consent_ai_granted: bool | None = None
    consent_vpbank_granted: bool | None = None
    consent_status: ConsentStatus | None = None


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
    locale: Locale = "vi"


@dataclass(frozen=True)
class ExplanationResult:
    what_happened: str
    why: str
    next_step: str
    confidence: ConfidenceLevel = "high"
    hypotheses: tuple[HypothesisItem, ...] = ()
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER
    model: str = "mock"
    fallback_used: bool = False


@dataclass(frozen=True)
class DraftResult:
    draft_type: DraftType
    content: str
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER
    model: str = "mock"
    fallback_used: bool = False


# --- Flow 2: VPBank Suggestion & 7-Criteria Channel Advisory (BRD v1.1 §11.1) ---


@dataclass(frozen=True)
class ChannelCriteriaScores:
    """7 channel scoring criteria per BRD_DOSANA_v1.1.md §11.1 (0..100 or None if missing evidence)."""

    fee_vs_contract: float | None = None
    effective_fee_rate: float | None = None
    settlement_speed: float | None = None
    match_rate: float | None = None
    exposure_at_risk: float | None = None
    ageing_profile: float | None = None
    provider_concentration: float | None = None

    def missing_criteria(self) -> tuple[str, ...]:
        return tuple(
            name
            for name in CHANNEL_SCORING_CRITERIA_WEIGHTS
            if getattr(self, name) is None
        )


@dataclass(frozen=True)
class ChannelEvaluationInput:
    channel_code: str
    method_codes: tuple[str, ...]
    verdict: ChannelVerdict
    criteria_scores: ChannelCriteriaScores
    monthly_noncash_vnd: int
    effective_fee_rate: float | None = None
    match_rate: float | None = None
    avg_settlement_days: float | None = None
    open_exposure_vnd: int = 0


@dataclass(frozen=True)
class VpbankAdvisoryRequestContext:
    merchant_id: str
    business_type: str
    channels: tuple[ChannelEvaluationInput, ...]
    consent: ConsentContext = field(default_factory=ConsentContext)


@dataclass(frozen=True)
class VpbankSuggestionResult:
    service: VpbankServiceName
    reason: str
    scope_note: str | None
    fee_text: str
    settlement_time_text: str
    source_text: str
    effective_date: str = "2026-08-01"
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER
    model: str = "mock"
    fallback_used: bool = False


@dataclass(frozen=True)
class ChannelVpbankRecommendation:
    channel_code: str
    eligible: bool
    recommendation_mode: RecommendationMode
    recommended_service: VpbankServiceName | None
    reason: str
    scope_note: str
    fee_text: str
    settlement_time_text: str
    source_text: str
    effective_date: str = "2026-08-01"
    unpublished_notes: tuple[str, ...] = ()
    missing_criteria: tuple[str, ...] = ()


@dataclass(frozen=True)
class VpbankAdvisoryResult:
    merchant_id: str
    recommendations: tuple[ChannelVpbankRecommendation, ...]
    criteria_count: int = 7
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER
    model: str = "mock"
    fallback_used: bool = False


# --- Flow 3: Period Summary & Dual-Perspective Cashflow Summary ---


@dataclass(frozen=True)
class SummaryPoint:
    section: str
    title: str
    body: str


@dataclass(frozen=True)
class OpenIssueBreakdown:
    root_cause_code: str
    order_count: int
    open_exposure_vnd: int


@dataclass(frozen=True)
class PeriodOverviewMetrics:
    total_orders: int
    gmv_vnd: int
    match_rate: float
    open_exposure_vnd: int
    in_transit_vnd: int
    open_discrepancies: int = 0


@dataclass(frozen=True)
class PeriodSummaryContext:
    merchant_id: str
    period_label: str
    overview_metrics: PeriodOverviewMetrics
    open_issues_by_root_cause: tuple[OpenIssueBreakdown, ...] = ()
    resolved_actions_summary: str = ""
    consent: ConsentContext = field(default_factory=ConsentContext)


@dataclass(frozen=True)
class PeriodSummaryResult:
    period_label: str
    summary_points: tuple[SummaryPoint, ...]
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER
    model: str = "mock"
    fallback_used: bool = False


@dataclass(frozen=True)
class CashflowMetrics:
    cs1_matched_vnd: int
    cs2_on_time_rate: float
    cs3a_overpaid_rate: float
    cs3b_other_open_rate: float
    cs4_top_channel_code: str
    cs4_top_channel_share: float
    cs4_cod_share: float
    cs5_in_transit_vnd: int


@dataclass(frozen=True)
class CashflowSummaryContext:
    merchant_id: str
    perspective: CashflowPerspective
    as_of_date: str
    overall_level: CashflowOverallLevel
    metrics: CashflowMetrics
    consent: ConsentContext = field(default_factory=ConsentContext)


@dataclass(frozen=True)
class CashflowSummaryResult:
    perspective: CashflowPerspective
    overall_level: CashflowOverallLevel
    priority_alert: str | None
    summary_points: tuple[SummaryPoint, ...]
    data_limitations: str = CASHFLOW_DATA_LIMITATIONS
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER
    model: str = "mock"
    fallback_used: bool = False


# --- V2: Contextual AI Assistant, Safe UI Actions, Sandbox & Agent Harness ---


@dataclass(frozen=True)
class UiAction:
    """Safe, advisory-only UI action executed by Frontend (never approves/sends/refunds)."""

    type: UiActionType
    label: str
    params: dict[str, Any] = field(default_factory=dict)
    requires_confirm: bool = False

    def __post_init__(self) -> None:
        if self.type not in SAFE_UI_ACTION_TYPES:
            raise ValueError(f"Unsupported or unsafe UI action type: {self.type!r}")


@dataclass(frozen=True)
class PageContext:
    screen_id: str
    merchant_id: str
    order_id: str | None = None
    case_id: str | None = None
    as_of_date: str | None = None
    mode: Literal["standard", "simulation"] = "standard"
    filters: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TargetContext:
    screen_id: str | None = None
    order_id: str | None = None
    case_id: str | None = None
    period_from: str | None = None
    period_to: str | None = None
    channel_code: str | None = None
    root_cause_code: str | None = None
    owner_team: str | None = None


@dataclass(frozen=True)
class ConversationTurn:
    role: Literal["user", "assistant"]
    content: str
    merchant_id: str | None = None
    order_id: str | None = None


@dataclass(frozen=True)
class AssistantQueryContext:
    thread_id: str
    question: str
    page_context: PageContext
    target_context: TargetContext | None = None
    actor_role: ActorRole = "merchant_owner"
    authorized_merchant_ids: tuple[str, ...] = ()
    consent: ConsentContext = field(default_factory=ConsentContext)
    explicit_reinvestigate: bool = False
    history: tuple[ConversationTurn, ...] = ()
    locale: Locale = "vi"


@dataclass(frozen=True)
class CaseLifecycleStats:
    """Event-based case lifecycle counts in Asia/Ho_Chi_Minh (+07:00) per V2 §4.4."""

    merchant_id: str
    period_from: str
    period_to: str
    timezone: str = "+07:00"
    new_created: int | None = None
    resolved: int | None = None
    open_at_end: int | None = None
    coverage_sufficient: bool = True
    coverage_note: str = ""
    filters_applied: dict[str, Any] = field(default_factory=dict)
    is_simulated: bool = False


@dataclass(frozen=True)
class SnapshotData:
    """Immutable, PII-masked read-only snapshot handed to sandbox & investigation agents."""

    snapshot_id: str
    merchant_id: str
    order_id: str | None
    as_of_date: str
    rule_version: str
    tables: dict[str, tuple[dict[str, Any], ...]]
    evidence_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class SandboxQueryResult:
    """Read-only SQLite in-memory query result for Shadow-Ledger Proof."""

    snapshot_id: str
    sql: str
    columns: tuple[str, ...]
    rows: tuple[tuple[Any, ...], ...]
    row_count: int


@dataclass(frozen=True)
class DiscrepancyProof:
    """Reproducible Shadow-Ledger Proof comparing Backend vs Sandbox recomputation (integer VND)."""

    snapshot_id: str
    rule_version: str
    order_id: str
    metric_name: str
    backend_value_vnd: int | None
    recomputed_value_vnd: int | None
    delta_vnd: int | None
    reproducible_sql: str
    evidence_ids: tuple[str, ...]
    verified_by_code: bool
    note: str


@dataclass(frozen=True)
class AgentInvestigationFinding:
    agent_id: str
    method_name: str
    hypothesis_code: str
    summary: str
    evidence_ids: tuple[str, ...]
    recomputed_exposure_vnd: int | None = None
    discrepancy_detected: bool = False
    missing_evidence: tuple[str, ...] = ()
    reflection_checks: tuple[str, ...] = ()
    proof: DiscrepancyProof | None = None


@dataclass(frozen=True)
class ProgressEvent:
    step: str
    stage: str
    detail: str
    elapsed_ms: int = 0


@dataclass(frozen=True)
class HarnessTelemetry:
    model_turns: int = 0
    tool_calls: int = 0
    parallel_batches: int = 0
    compaction_count: int = 0
    agents_run: int = 0
    voting_outcome: str = "not_applicable"
    elapsed_ms: int = 0


@dataclass(frozen=True)
class InvestigationReport:
    investigation_id: str
    snapshot_id: str
    rule_version: str
    as_of_date: str
    order_id: str | None
    status: Literal["confirmed", "discrepancy_found", "needs_review"]
    consensus_ratio: str
    summary: str
    findings: tuple[AgentInvestigationFinding, ...]
    proofs: tuple[DiscrepancyProof, ...]
    evidence_refs: tuple[str, ...]
    missing_evidence: tuple[str, ...]
    recommended_next_step: str
    progress_events: tuple[ProgressEvent, ...] = ()
    telemetry: HarnessTelemetry = field(default_factory=HarnessTelemetry)


@dataclass(frozen=True)
class AssistantResponse:
    thread_id: str
    status: AssistantStatus
    answer: str
    facts: dict[str, Any] = field(default_factory=dict)
    filters_used: dict[str, Any] = field(default_factory=dict)
    evidence_refs: tuple[str, ...] = ()
    ui_actions: tuple[UiAction, ...] = ()
    data_version: dict[str, str] = field(default_factory=dict)
    investigation_id: str | None = None
    investigation_report: InvestigationReport | None = None
    progress_events: tuple[ProgressEvent, ...] = ()
    telemetry: HarnessTelemetry = field(default_factory=HarnessTelemetry)
    advisory_only: bool = True
    disclaimer: str = ADVISORY_DISCLAIMER
    model: str = "mock"
    fallback_used: bool = False
    suggested_questions: tuple[str, ...] = ()


def check_draft_allowed(order: OrderContext, draft_type: DraftType) -> str | None:
    """Return a Vietnamese lock reason if the draft is disallowed, else None."""
    if order.root_cause_code == "IN_TRANSIT":
        return IN_TRANSIT_LOCK_REASON
    if order.root_cause_code == "NONE":
        return NONE_LOCK_REASON
    if draft_type == "claim" and order.open_exposure_vnd <= 0:
        return "Chỉ bật khi shop còn thiếu tiền phải thu (sai lệch mở > 0 ₫)."
    if draft_type == "refund" and order.open_exposure_vnd >= 0:
        return "Chỉ bật khi shop đang giữ thừa tiền của khách (sai lệch mở < 0 ₫)."
    if draft_type == "journal" and not order.changes_books:
        return "Đơn hàng này không phát sinh điều chỉnh sổ kế toán."
    return None
