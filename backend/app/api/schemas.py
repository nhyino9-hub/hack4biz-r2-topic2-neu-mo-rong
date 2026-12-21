from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool

BusinessType = Literal["company", "household"]
AgeingBucket = Literal["0-7", "8-14", "15-30", ">30"]
NonRevenueKind = Literal["interest", "account_fee", "owner_capital"]
OrderPriority = Literal["P1", "P2", "P3", "NONE"]
ApprovalLevel = Literal[0, 1, 2]
ApprovalStatus = Literal[
    "NONE", "PROPOSED", "PENDING_APPROVAL", "APPROVED", "REJECTED"
]
DemoRole = Literal["SUBMITTER", "APPROVER_L1", "APPROVER_L2"]
ProposalStatus = Literal["PROPOSED", "PENDING_APPROVAL", "APPROVED", "REJECTED"]
DecisionValue = Literal["APPROVED", "REJECTED"]
EvidenceSource = Literal[
    "OMS", "Payment", "Refund", "COD", "Settlement", "BankStatement", "GL", "Ticket"
]
ChannelCriterionKey = Literal[
    "fee_vs_contract",
    "effective_fee",
    "payout_speed",
    "match_rate",
    "money_at_risk",
    "debt_age",
    "third_party_dependence",
]
ChannelCriterionStatus = Literal["available", "derived", "missing"]
ChannelRecommendationStatus = Literal[
    "keep_current", "recommend_switch", "consider_switch_partial_evidence"
]
VpbankAlternativeProduct = Literal["MerchantQR", "EcomPay", "SmartPOS", "SoftPOS"]
VpbankAlternativeKind = Literal["replacement", "channel_shift"]
AiResponseSource = Literal["mock", "http"]


class HealthResponse(BaseModel):
    status: str


class Merchant(BaseModel):
    merchant_id: str
    trade_name: str
    business_type: BusinessType
    channels: list[str]


class DashboardChannelSummary(BaseModel):
    channel_code: str
    orders: int
    match_rate: float
    gross_vnd: int
    deductions_vnd: int
    effective_fee_rate: float | None
    avg_settlement_days: float | None
    open_discrepancies: int
    open_exposure_vnd: int


class DashboardAgeingBucket(BaseModel):
    bucket: AgeingBucket
    exposure_vnd: int


class DashboardNonRevenueCredit(BaseModel):
    kind: NonRevenueKind
    label: str
    amount_vnd: int


class MerchantDashboard(BaseModel):
    merchant_id: str
    channels: list[DashboardChannelSummary]
    ageing: list[DashboardAgeingBucket]
    non_revenue_credits: list[DashboardNonRevenueCredit]


class OrderFees(BaseModel):
    processing_fee_vnd: int
    commission_vnd: int
    withholding_vnd: int
    shipping_merchant_vnd: int


class OrderEvidence(BaseModel):
    source: EvidenceSource
    record_id: str
    summary: str


class OrderSummary(BaseModel):
    order_id: str
    channel_code: str
    order_time: str
    customer_payable_vnd: int
    root_cause_code: str
    priority: OrderPriority
    open_exposure_vnd: int
    approval_level: ApprovalLevel
    approval_status: ApprovalStatus


DemoPolicy = Literal["DUAL_CONTROL", "SOLE_OWNER_2STEP"]


class StrictRequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PermissionItem(BaseModel):
    code: str
    label: str


class RoleView(BaseModel):
    role_id: str
    name: str
    is_template: bool
    permissions: list[str]
    actor_count: int


class RolesConfigResponse(BaseModel):
    permissions: list[PermissionItem]
    roles: list[RoleView]
    policy: DemoPolicy


class RoleCreateRequest(StrictRequestModel):
    name: str
    permissions: list[str]


class RoleUpdateRequest(StrictRequestModel):
    name: str
    permissions: list[str]


class ActorRoleAssignRequest(StrictRequestModel):
    role_id: str


class ActorRoleAssignmentResponse(BaseModel):
    actor_id: str
    role_id: str
    role_name: str


class RoleDeleteResponse(BaseModel):
    deleted: bool
    role_id: str


class PolicyResponse(BaseModel):
    merchant_id: str
    policy: DemoPolicy


class PolicyUpdateRequest(StrictRequestModel):
    policy: str


class DemoActor(BaseModel):
    actor_id: str
    display_name: str
    role: str
    merchant_id: str
    role_id: str | None = None
    role_name: str | None = None
    permissions: list[str] = Field(default_factory=list)


class ActorRef(BaseModel):
    actor_id: str
    display_name: str


class ApprovalDecisionView(BaseModel):
    level: int
    actor_id: str
    display_name: str
    decision: DecisionValue
    created_at: str


class ProposalView(BaseModel):
    action_id: str
    order_id: str
    amount_vnd: int
    approval_level: ApprovalLevel
    changes_books: bool
    status: ProposalStatus
    stale: bool
    version: int
    execution: Literal["advisory_only"]
    submitted_by: ActorRef | None
    approvals: list[ApprovalDecisionView]
    next_actions: list[str]


class WaitConfirmationResponse(BaseModel):
    order_id: str
    note: str | None
    recorded_by: ActorRef
    recorded_at: str


class DemoResetResponse(BaseModel):
    reset: Literal[True]
    demo_mode: Literal[True]
    reset_at: str


class SubmitRequest(StrictRequestModel):
    expected_version: int
    note: str | None = None


class ApproveRequest(StrictRequestModel):
    expected_version: int
    note: str | None = None


class RejectRequest(StrictRequestModel):
    expected_version: int
    reason: str


class WaitConfirmationRequest(StrictRequestModel):
    note: str | None = None


class ConsentUpdateRequest(StrictRequestModel):
    vpbank_sharing: StrictBool | None = None
    ai_explanation: StrictBool | None = None


class ExplainRequest(StrictRequestModel):
    pass


class DraftRequest(StrictRequestModel):
    draft_type: Literal["claim", "refund", "journal"] | None = None


class OrderDetail(BaseModel):
    order_id: str
    merchant_id: str
    channel_code: str
    order_time: str
    gmv_vnd: int
    seller_basis_vnd: int
    customer_payable_vnd: int
    fees: OrderFees
    contractual_net_vnd: int | None
    expected_payout_date: str | None
    root_cause_code: str
    open_exposure_vnd: int
    approval_level: ApprovalLevel
    changes_books: bool
    owner_team: str
    evidence: list[OrderEvidence]
    proposal: ProposalView | None = None
    next_actions: list[str] = Field(default_factory=list)


class AuditLogEntry(BaseModel):
    at: str
    actor: str
    action: str
    order_id: str | None
    source_record_ids: list[str]


class MerchantConsent(BaseModel):
    merchant_id: str
    vpbank_sharing: bool
    ai_explanation: bool
    updated_at: str | None
    updated_by: str | None


class ChannelScoreCriterion(BaseModel):
    key: ChannelCriterionKey
    weight: int
    status: ChannelCriterionStatus
    value: int | float | None
    unit: str
    score: float | None
    source: str | None
    as_of: str | None


class ChannelScoreWeights(BaseModel):
    fee_vs_contract: int
    effective_fee: int
    payout_speed: int
    match_rate: int
    money_at_risk: int
    debt_age: int
    third_party_dependence: int


class ChannelScore(BaseModel):
    channel_code: str
    criteria: list[ChannelScoreCriterion]
    coverage_weight: int
    partial_score: float | None
    total_score: float | None
    rank: int | None


class ChannelRecommendation(BaseModel):
    status: ChannelRecommendationStatus
    headline_vnd_delta: int | None
    missing: list[ChannelCriterionKey]
    reason_codes: list[str]


class VpbankAlternativeCoverage(BaseModel):
    coverage_weight: int
    missing: list[ChannelCriterionKey]


class VpbankAlternative(BaseModel):
    product: VpbankAlternativeProduct
    kind: VpbankAlternativeKind
    fee_rate: float
    fee_fixed_vnd: int
    fee_source: Literal["vpbank_published_2026-08-01"]
    payout_timing: Literal["needs_vpbank_confirmation"]
    estimated_fee_vnd: int | None
    vnd_delta_headline: int | None
    coverage: VpbankAlternativeCoverage
    criteria: list[ChannelScoreCriterion]


class ChannelScoresResponse(BaseModel):
    merchant_id: str
    as_of: str
    weights: ChannelScoreWeights
    channels: list[ChannelScore]
    recommendation: ChannelRecommendation
    vpbank_alternative: VpbankAlternative | None


class OrderExplanationResponse(BaseModel):
    orderId: str
    whatHappened: str
    why: str
    nextStep: str
    advisoryOnly: bool
    disclaimer: str
    generatedAt: str
    source: AiResponseSource
    model: str


class DraftResponse(BaseModel):
    orderId: str
    draftType: Literal["claim", "refund", "journal"]
    text: str
    advisoryOnly: bool
    disclaimer: str
    generatedAt: str
    source: AiResponseSource
    model: str


CashflowMilestone = Literal["T1", "T2", "T3"]
CashflowMode = Literal["standard", "simulation"]
CashflowCohortStatus = Literal["IN_TRANSIT", "OVERDUE"]
CashflowSupplementaryStatus = Literal["simulated_no_new_evidence", "not_applicable"]
CashflowHealthLevel = Literal["stable", "watch", "action", "insufficient"]
CashflowAiSummaryStatus = Literal[
    "consent_required", "not_requested", "generated", "unavailable"
]
CashflowParameterSource = Literal["team_proposed_pending_vpbank_confirmation"]


class CashflowTimelineCounts(BaseModel):
    cohort_total: int
    in_transit: int
    overdue: int


class CashflowBaseSnapshot(BaseModel):
    total_orders: int
    matched: int
    exception_other: int
    in_transit: int


class CashflowChangedOrder(BaseModel):
    order_id: str
    channel_code: str
    from_status: CashflowCohortStatus
    to_status: CashflowCohortStatus
    expected_payout_date: str
    grace_end_date: str
    open_exposure_vnd: int


class CashflowSupplementaryStatement(BaseModel):
    status: CashflowSupplementaryStatus
    simulated: bool
    note: str


class CashflowTimelineResponse(BaseModel):
    merchant_id: str
    milestone: CashflowMilestone
    as_of: str
    base_as_of: str
    mode: CashflowMode
    simulation: bool
    label: str
    counts: CashflowTimelineCounts
    base_snapshot: CashflowBaseSnapshot
    in_transit_vnd: int
    overdue_vnd: int
    changed_orders: list[CashflowChangedOrder]
    supplementary_statement: CashflowSupplementaryStatement


class CashflowCs1(BaseModel):
    verified_received_vnd: int
    matched_orders: int


class CashflowCs2(BaseModel):
    numerator_vnd: int
    denominator_vnd: int
    ratio: float | None


class CashflowCs3a(BaseModel):
    count: int
    amount_vnd: int
    ratio: float | None


class CashflowCs3b(BaseModel):
    count: int
    exposure_vnd: int
    ratio: float | None


class CashflowChannelShare(BaseModel):
    channel_code: str
    gross_vnd: int
    share: float


class CashflowCs4(BaseModel):
    channels: list[CashflowChannelShare]
    top_channel_code: str | None
    top_channel_share: float | None
    cod_share: float | None


class CashflowCs5(BaseModel):
    in_transit: int
    expected_net_vnd: int
    payable_vnd: int


class CashflowRatingReason(BaseModel):
    code: str
    text: str


class CashflowRating(BaseModel):
    level: CashflowHealthLevel
    label_vi: str
    reasons: list[CashflowRatingReason]


class CashflowThresholds(BaseModel):
    cs2_stable_min: float
    cs2_watch_min: float
    cs3a_stable_max: float
    cs3b_stable_max: float
    cs3b_watch_max: float


class CashflowAiSummary(BaseModel):
    status: CashflowAiSummaryStatus
    bullets: list[str] | None
    source: AiResponseSource | None
    model: str | None
    generated_at: str | None
    advisory_only: bool
    disclaimer: str | None
    notice: str | None


class CashflowHealthCore(BaseModel):
    as_of: str
    total_orders: int
    cs1: CashflowCs1
    cs2: CashflowCs2
    cs3a: CashflowCs3a
    cs3b: CashflowCs3b
    cs4: CashflowCs4
    cs5: CashflowCs5
    rating: CashflowRating
    thresholds: CashflowThresholds
    parameter_source: CashflowParameterSource
    not_credit_score: bool
    disclaimer: str


class CashflowHealthResponse(CashflowHealthCore):
    merchant_id: str
    ai_summary: CashflowAiSummary


class CashflowAiSummaryRequest(StrictRequestModel):
    pass


class VpbankSummaryPeriod(BaseModel):
    as_of: str
    label: str


class VpbankSummaryDelivery(BaseModel):
    mode: Literal["simulated"]
    sent: bool
    recipient: Literal["VPBank"]


class VpbankSummaryResponse(BaseModel):
    summary_id: str | None
    merchant_id: str
    period: VpbankSummaryPeriod
    generated_at: str
    health: CashflowHealthCore
    ai_summary: CashflowAiSummary
    delivery: VpbankSummaryDelivery
    contains_pii: bool
    disclaimer: str
