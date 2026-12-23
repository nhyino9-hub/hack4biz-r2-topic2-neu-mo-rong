"""Pydantic v2 DTO schemas with extra='ignore' (PII boundary stripping) for V1 & V2 endpoints."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

DraftType = Literal["claim", "refund", "journal"]
ConfidenceLevel = Literal["high", "medium", "low"]
ConsentStatus = Literal["GRANTED", "PENDING", "REVOKED"]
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


class _StrictPiiBoundaryModel(BaseModel):
    """Silently strips unknown keys (such as customer_name/customer_phone) at the HTTP boundary."""

    model_config = ConfigDict(extra="ignore")


class ConsentFields(_StrictPiiBoundaryModel):
    consent_granted: bool | None = None
    consent_ai_granted: bool | None = None
    consent_vpbank_granted: bool | None = None
    consent_status: ConsentStatus | None = None


class HealthResponse(BaseModel):
    status: str


# --- Flow 1 Schemas ---


class EvidenceItemDto(_StrictPiiBoundaryModel):
    source: str
    record_id: str
    summary: str
    amount_vnd: int | None = None
    mismatch: bool | None = None


class OrderFeesDto(_StrictPiiBoundaryModel):
    processing_fee_vnd: int = 0
    commission_vnd: int = 0
    withholding_vnd: int = 0
    shipping_merchant_vnd: int = 0


class OrderAdvisoryRequest(ConsentFields):
    order_id: str
    merchant_id: str
    channel_code: str
    root_cause_code: str
    open_exposure_vnd: int
    changes_books: bool
    approval_level: int
    method_code: str | None = None
    contributing_signals: list[str] = Field(default_factory=list)
    order_time: str | None = None
    gmv_vnd: int | None = None
    seller_basis_vnd: int | None = None
    customer_payable_vnd: int | None = None
    fees: OrderFeesDto | None = None
    contractual_net_vnd: int | None = None
    estimated_net_vnd: int | None = None
    rail_assumption: bool = False
    expected_payout_date: str | None = None
    owner_team: str | None = None
    evidence: list[EvidenceItemDto] = Field(default_factory=list)
    locale: Locale = "vi"


class DraftRequest(OrderAdvisoryRequest):
    draft_type: DraftType


class HypothesisItemDto(BaseModel):
    statement: str
    evidence_ids: list[str]
    confidence: ConfidenceLevel


class ExplanationResponse(BaseModel):
    what_happened: str
    why: str
    next_step: str
    confidence: ConfidenceLevel = "high"
    hypotheses: list[HypothesisItemDto] = Field(default_factory=list)
    advisory_only: bool = True
    disclaimer: str
    model: str = "mock"
    fallback_used: bool = False


class DraftResponse(BaseModel):
    draft_type: DraftType
    content: str
    advisory_only: bool = True
    disclaimer: str
    model: str = "mock"
    fallback_used: bool = False


# --- Flow 2 Schemas (7 Channel Scoring Criteria per BRD v1.1 §11.1) ---


class ChannelCriteriaScoresDto(_StrictPiiBoundaryModel):
    fee_vs_contract: float | None = None
    effective_fee_rate: float | None = None
    settlement_speed: float | None = None
    match_rate: float | None = None
    exposure_at_risk: float | None = None
    ageing_profile: float | None = None
    provider_concentration: float | None = None


class ChannelEvaluationDto(_StrictPiiBoundaryModel):
    channel_code: str
    method_codes: list[str] = Field(default_factory=list)
    verdict: ChannelVerdict
    criteria_scores: ChannelCriteriaScoresDto = Field(default_factory=ChannelCriteriaScoresDto)
    monthly_noncash_vnd: int = 0
    effective_fee_rate: float | None = None
    match_rate: float | None = None
    avg_settlement_days: float | None = None
    open_exposure_vnd: int = 0


class VpbankAdvisoryRequest(ConsentFields):
    merchant_id: str
    business_type: str = "sme"
    channels: list[ChannelEvaluationDto]


class VpbankSuggestionResponse(BaseModel):
    service: VpbankServiceName
    reason: str
    scope_note: str | None = None
    fee_text: str
    settlement_time_text: str
    source_text: str
    effective_date: str = "2026-08-01"
    advisory_only: bool = True
    disclaimer: str
    model: str = "mock"
    fallback_used: bool = False


class ChannelRecommendationDto(BaseModel):
    channel_code: str
    eligible: bool
    recommendation_mode: RecommendationMode
    recommended_service: VpbankServiceName | None = None
    reason: str
    scope_note: str
    fee_text: str
    settlement_time_text: str
    source_text: str
    effective_date: str = "2026-08-01"
    unpublished_notes: list[str] = Field(default_factory=list)
    missing_criteria: list[str] = Field(default_factory=list)


class VpbankAdvisoryResponse(BaseModel):
    merchant_id: str
    recommendations: list[ChannelRecommendationDto]
    criteria_count: int = 7
    advisory_only: bool = True
    disclaimer: str
    model: str = "mock"
    fallback_used: bool = False


# --- Flow 3 Schemas ---


class PeriodOverviewMetricsDto(_StrictPiiBoundaryModel):
    total_orders: int
    gmv_vnd: int
    match_rate: float
    open_exposure_vnd: int
    in_transit_vnd: int
    open_discrepancies: int = 0


class OpenIssueBreakdownDto(_StrictPiiBoundaryModel):
    root_cause_code: str
    order_count: int
    open_exposure_vnd: int


class PeriodSummaryRequest(ConsentFields):
    merchant_id: str
    period_label: str
    overview_metrics: PeriodOverviewMetricsDto
    open_issues_by_root_cause: list[OpenIssueBreakdownDto] = Field(default_factory=list)
    resolved_actions_summary: str = ""


class SummaryPointDto(BaseModel):
    section: str
    title: str
    body: str


class PeriodSummaryResponse(BaseModel):
    period_label: str
    summary_points: list[SummaryPointDto]
    advisory_only: bool = True
    disclaimer: str
    model: str = "mock"
    fallback_used: bool = False


class CashflowMetricsDto(_StrictPiiBoundaryModel):
    cs1_matched_vnd: int
    cs2_on_time_rate: float
    cs3a_overpaid_rate: float
    cs3b_other_open_rate: float
    cs4_top_channel_code: str
    cs4_top_channel_share: float
    cs4_cod_share: float
    cs5_in_transit_vnd: int


class CashflowSummaryRequest(ConsentFields):
    merchant_id: str
    perspective: CashflowPerspective
    as_of_date: str
    overall_level: CashflowOverallLevel
    metrics: CashflowMetricsDto


class CashflowSummaryResponse(BaseModel):
    perspective: CashflowPerspective
    overall_level: CashflowOverallLevel
    priority_alert: str | None = None
    summary_points: list[SummaryPointDto]
    data_limitations: str
    advisory_only: bool = True
    disclaimer: str
    model: str = "mock"
    fallback_used: bool = False


# --- V2 Contextual Assistant & Agent Harness Schemas ---


class PeriodRangeDto(_StrictPiiBoundaryModel):
    from_date: str | None = Field(default=None, alias="from")
    to_date: str | None = Field(default=None, alias="to")

    model_config = ConfigDict(extra="ignore", populate_by_name=True)


class PageContextDto(_StrictPiiBoundaryModel):
    screen_id: str
    merchant_id: str
    order_id: str | None = None
    case_id: str | None = None
    as_of_date: str | None = None
    mode: Literal["standard", "simulation"] = "standard"
    filters: dict[str, Any] = Field(default_factory=dict)


class TargetContextDto(_StrictPiiBoundaryModel):
    screen_id: str | None = None
    order_id: str | None = None
    case_id: str | None = None
    period: PeriodRangeDto | None = None
    period_from: str | None = None
    period_to: str | None = None
    channel_code: str | None = None
    root_cause_code: str | None = None
    owner_team: str | None = None


class ConversationTurnDto(_StrictPiiBoundaryModel):
    role: Literal["user", "assistant"]
    content: str
    merchant_id: str | None = None
    order_id: str | None = None


class AssistantQueryRequest(ConsentFields):
    thread_id: str
    question: str
    page_context: PageContextDto
    target_context: TargetContextDto | None = None
    actor_role: ActorRole = "merchant_owner"
    authorized_merchant_ids: list[str] = Field(default_factory=list)
    explicit_reinvestigate: bool = False
    history: list[ConversationTurnDto] = Field(default_factory=list)
    locale: Locale = "vi"


class UiActionDto(BaseModel):
    type: UiActionType
    label: str
    params: dict[str, Any] = Field(default_factory=dict)
    requires_confirm: bool = False


class ProgressEventDto(BaseModel):
    step: str
    stage: str
    detail: str
    elapsed_ms: int = 0


class HarnessTelemetryDto(BaseModel):
    model_turns: int = 0
    tool_calls: int = 0
    parallel_batches: int = 0
    compaction_count: int = 0
    agents_run: int = 0
    voting_outcome: str = "not_applicable"
    elapsed_ms: int = 0


class DiscrepancyProofDto(BaseModel):
    snapshot_id: str
    rule_version: str
    order_id: str
    metric_name: str
    backend_value_vnd: int | None = None
    recomputed_value_vnd: int | None = None
    delta_vnd: int | None = None
    reproducible_sql: str
    evidence_ids: list[str] = Field(default_factory=list)
    verified_by_code: bool
    note: str


class AgentFindingDto(BaseModel):
    agent_id: str
    method_name: str
    hypothesis_code: str
    summary: str
    evidence_ids: list[str] = Field(default_factory=list)
    recomputed_exposure_vnd: int | None = None
    discrepancy_detected: bool = False
    missing_evidence: list[str] = Field(default_factory=list)
    reflection_checks: list[str] = Field(default_factory=list)
    proof: DiscrepancyProofDto | None = None


class InvestigationReportDto(BaseModel):
    investigation_id: str
    snapshot_id: str
    rule_version: str
    as_of_date: str
    order_id: str | None = None
    status: Literal["confirmed", "discrepancy_found", "needs_review"]
    consensus_ratio: str
    summary: str
    findings: list[AgentFindingDto] = Field(default_factory=list)
    proofs: list[DiscrepancyProofDto] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    recommended_next_step: str
    progress_events: list[ProgressEventDto] = Field(default_factory=list)
    telemetry: HarnessTelemetryDto = Field(default_factory=HarnessTelemetryDto)


class AssistantQueryResponse(BaseModel):
    thread_id: str
    status: AssistantStatus
    answer: str
    facts: dict[str, Any] = Field(default_factory=dict)
    filters_used: dict[str, Any] = Field(default_factory=dict)
    evidence_refs: list[str] = Field(default_factory=list)
    ui_actions: list[UiActionDto] = Field(default_factory=list)
    data_version: dict[str, str] = Field(default_factory=dict)
    investigation_id: str | None = None
    investigation_report: InvestigationReportDto | None = None
    progress_events: list[ProgressEventDto] = Field(default_factory=list)
    telemetry: HarnessTelemetryDto = Field(default_factory=HarnessTelemetryDto)
    advisory_only: bool = True
    disclaimer: str
    model: str = "mock"
    fallback_used: bool = False
    suggested_questions: list[str] = Field(default_factory=list)
