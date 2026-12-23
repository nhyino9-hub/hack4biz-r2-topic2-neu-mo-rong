from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

BusinessType = Literal["company", "household"]
AgeingBucket = Literal["0-7", "8-14", "15-30", ">30"]
NonRevenueKind = Literal["interest", "account_fee", "owner_capital"]
OrderPriority = Literal["P1", "P2", "P3", "NONE"]
ApprovalLevel = Literal[0, 1, 2]
ApprovalStatus = Literal[
    "NONE", "PROPOSED", "PENDING_APPROVAL", "APPROVED", "REJECTED"
]
ConsentStatus = Literal["GRANTED", "PENDING", "REVOKED"]
EvidenceSource = Literal[
    "OMS", "Payment", "Refund", "COD", "Settlement", "BankStatement", "GL", "Ticket"
]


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
    matched_vnd: int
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


ChannelAdvisoryVerdict = Literal[
    "keep", "switch_provider", "add_channel", "drop_channel"
]


class ChannelFeeChange(BaseModel):
    rail_code: str
    old_bps: int
    new_bps: int
    effective_date: str


class ChannelTerminalRule(BaseModel):
    advise_against_rental: bool
    avg_monthly_volume_vnd: int
    waiver_threshold_vnd: int
    monthly_rental_vnd: int
    softpos_monthly_fee_vnd: int
    softpos_waiver_threshold_vnd: int


class VpbankFlowAlternative(BaseModel):
    service: str
    direct_replacement: bool
    mapping_code: str
    published_fee_code: str
    published_fee_bps: int | None
    published_fee_fixed_vnd: int | None
    vpbank_estimated_bps: int | None
    settlement_sla_code: str
    fee_comparison_code: str
    vpbank_costs_more: bool | None
    better_choice_code: str
    schedule_effective_date: str
    excl_vat: bool
    domestic_cards_only: bool


class ChannelAdvisoryFlow(BaseModel):
    channel_code: str
    provider_code: str
    method_code: str
    orders: int
    resolved_orders: int
    in_transit_orders: int
    matched_orders: int
    customer_payable_vnd: int
    total_fees_vnd: int
    effective_fee_bps: int | None
    current_contract_bps: int | None
    current_contract_max_bps: int | None
    current_contract_fixed_fee_vnd: int | None
    sla_business_days: int | None
    at_risk_exposure_vnd: int
    score: int | None
    criteria: dict[str, int | None]
    missing_criteria: list[str]
    verdict: ChannelAdvisoryVerdict
    reason_code: str
    evidence_thin: bool
    suggested_provider_code: str | None
    suggested_provider_bps: int | None
    comparison_provider_code: str | None
    score_gap: int | None
    fee_change: ChannelFeeChange | None
    terminal_rule: ChannelTerminalRule | None
    vpbank_alternative: VpbankFlowAlternative | None


class ChannelAdvisorySummary(BaseModel):
    total_flows: int
    non_keep_count: int
    fee_change_count: int
    terminal_rule_count: int
    headline_code: str
    primary_channel_code: str | None
    primary_provider_code: str | None
    primary_method_code: str | None
    primary_verdict: ChannelAdvisoryVerdict | None


class MerchantChannelAdvisory(BaseModel):
    merchant_id: str
    as_of_date: str
    observation_days: int
    contracts_loaded: bool
    weights: dict[str, int]
    vpbank_schedule_effective_date: str
    vpbank_schedule_excl_vat: bool
    advisory_only: bool
    summary: ChannelAdvisorySummary
    flows: list[ChannelAdvisoryFlow]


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


class AuditLogEntry(BaseModel):
    at: str
    actor: str
    action: str
    order_id: str
    source_record_ids: list[str]


class MerchantConsent(BaseModel):
    representative_name: str
    purpose: str
    status: ConsentStatus
    at: str


ActorRole = Literal["merchant_owner", "accountant", "rm_vpbank"]
ConsentPurpose = Literal["data_processing", "ai_explanation", "vpbank_sharing"]


class DemoLoginRequest(BaseModel):
    profile: str = "merchant_owner"
    display_name: str | None = None
    merchant_ids: list[str] | None = None


class GoogleLoginRequest(BaseModel):
    id_token: str
    profile: str = "merchant_owner"
    merchant_ids: list[str] | None = None


class SessionMeResponse(BaseModel):
    sub: str
    profile: str
    actor_role: ActorRole
    display_name: str
    business_segment: str
    auth_provider: Literal["demo", "google"]
    authorized_merchant_ids: list[str]
    issued_at: int
    expires_at: int


class SessionResponse(SessionMeResponse):
    session_token: str


class ConsentWriteRequest(BaseModel):
    purpose: ConsentPurpose
    granted: bool
    representative_name: str = ""


class ConsentWriteResponse(BaseModel):
    merchant_id: str
    consent_id: str
    audit_id: str
    purpose: ConsentPurpose
    status: ConsentStatus
    representative_name: str
    at: str
    purposes: dict[str, bool]


class AuthConfigResponse(BaseModel):
    google_client_id: str
    demo_enabled: bool


# --- Package 3 Operations Schemas ---

ApprovalPolicy = Literal["DUAL_CONTROL", "SOLE_OWNER_2STEP"]
AlertChannel = Literal["zalo", "email"]


class MerchantPolicyResponse(BaseModel):
    merchant_id: str
    business_type: BusinessType
    approval_policy: ApprovalPolicy
    updated_at: str
    updated_by: str


class MerchantPolicyUpdateRequest(BaseModel):
    approval_policy: ApprovalPolicy


class MerchantApproverItem(BaseModel):
    id: str
    display_name: str
    role_label: str
    is_current_user: bool = False


class OrderApprovalRequest(BaseModel):
    action: Literal["APPROVE", "REJECT"] = "APPROVE"
    approver_1: str = ""
    approver_2: str | None = None
    step: Literal[1, 2] | None = None
    expected_exposure_vnd: int
    note: str = ""
    idempotency_key: str | None = None


class OrderApprovalRecord(BaseModel):
    approval_id: str
    order_id: str
    merchant_id: str
    approval_policy: ApprovalPolicy
    step: int
    status: ApprovalStatus
    approver_1: str
    approver_2: str | None
    expected_exposure_vnd: int
    note: str
    idempotency_key: str | None
    created_at: str
    updated_at: str
    audit_id: str | None = None
    idempotent_replay: bool = False


class ManualCloseRequest(BaseModel):
    reason: str
    confirmed_step2: bool = False
    expected_exposure_vnd: int | None = None


class ManualCloseRecord(BaseModel):
    closure_id: str
    order_id: str
    merchant_id: str
    root_cause_code: str
    open_exposure_vnd: int
    status: Literal["MANUALLY_CLOSED"]
    reason: str
    confirmed_step2: bool
    closed_by: str
    closed_at: str
    audit_id: str | None = None
    match_rate_unchanged: bool = True


class OrderOpsStateResponse(BaseModel):
    order_id: str
    merchant_id: str
    business_type: BusinessType
    approval_policy: ApprovalPolicy
    approval_status: ApprovalStatus
    open_exposure_vnd: int
    approval_level: ApprovalLevel
    changes_books: bool
    root_cause_code: str
    manually_closed: bool
    closure: ManualCloseRecord | None
    approvals: list[OrderApprovalRecord]


class DailySummaryTopAction(BaseModel):
    order_id: str
    channel_code: str
    root_cause_code: str
    priority: OrderPriority
    open_exposure_vnd: int


class DailySummaryResponse(BaseModel):
    merchant_id: str
    as_of_date: str
    timezone: str
    generated_at: str
    cached: bool
    total_orders: int
    matched_orders: int
    match_rate: float | None
    p1_overpaid_count: int
    p1_overpaid_vnd: int
    overdue_discrepancy_count: int
    overdue_discrepancy_vnd: int
    in_transit_count: int
    in_transit_vnd: int
    manually_closed_count: int
    simulated_order_count: int
    simulated_exposure_vnd: int
    is_simulated: bool
    headline_vi: str
    headline_en: str
    top_actions: list[DailySummaryTopAction]
    advisory_only: bool


class SimulatedOrderItem(BaseModel):
    order_id: str
    merchant_id: str
    channel_code: str
    order_time: str
    as_of_date: str
    gmv_vnd: int
    customer_payable_vnd: int
    open_exposure_vnd: int
    root_cause_code: str
    is_exception: bool
    priority: OrderPriority
    approval_level: ApprovalLevel
    approval_status: ApprovalStatus
    changes_books: bool
    owner_team: str
    is_simulated: bool
    batch_id: str
    created_at: str


class McpSyncRequest(BaseModel):
    channel_code: str | None = None
    as_of_date: str | None = None


class McpSyncResponse(BaseModel):
    merchant_id: str
    batch_id: str
    added_count: int
    total_simulated_count: int
    as_of_date: str
    is_simulated: bool
    orders: list[SimulatedOrderItem]


class McpResetResponse(BaseModel):
    merchant_id: str
    removed_count: int
    total_simulated_count: int
    as_of_date: str
    is_simulated: bool


class AlertDispatchRequest(BaseModel):
    channel: AlertChannel
    dedupe_key: str | None = None
    custom_note: str = ""
    locale: Literal["vi", "en"] = "vi"


class AlertDispatchResponse(BaseModel):
    dispatch_id: str
    merchant_id: str
    channel: AlertChannel
    dedupe_key: str
    status: str
    mode: str
    deduplicated: bool
    summary_text: str
    dispatched_at: str


# --- Zalo Bot Platform 2-Way Integration Schemas ---


class ZaloWebhookAckResponse(BaseModel):
    ok: bool
    accepted: bool
    queued: bool


class ZaloSetWebhookRequest(BaseModel):
    webhook_url: str


class ZaloSetWebhookResponse(BaseModel):
    ok: bool
    webhook_url: str
    status_code: int
    detail: str


class ZaloBotStatusResponse(BaseModel):
    bot_configured: bool
    webhook_secret_configured: bool
    default_chat_configured: bool
    default_merchant_id: str | None = None
    api_base_url: str
    webhook_path: str
