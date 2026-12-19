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


class DemoActor(BaseModel):
    actor_id: str
    display_name: str
    role: DemoRole
    merchant_id: str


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


class StrictRequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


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
