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
