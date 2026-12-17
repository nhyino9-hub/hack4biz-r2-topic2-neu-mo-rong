export type BusinessType = 'company' | 'household'

export interface Merchant {
  merchant_id: string
  trade_name: string
  business_type: BusinessType
  channels: string[]
}

export type AgeingBucket = '0-7' | '8-14' | '15-30' | '>30'

export type NonRevenueCreditKind = 'interest' | 'account_fee' | 'owner_capital'

export interface DashboardChannelSummary {
  channel_code: string
  orders: number
  match_rate: number
  gross_vnd: number
  deductions_vnd: number
  effective_fee_rate: number | null
  avg_settlement_days: number | null
  open_discrepancies: number
  open_exposure_vnd: number
}

export interface DashboardAgeingBucket {
  bucket: AgeingBucket
  exposure_vnd: number
}

export interface DashboardNonRevenueCredit {
  kind: NonRevenueCreditKind
  label: string
  amount_vnd: number
}

export interface MerchantDashboard {
  merchant_id: string
  channels: DashboardChannelSummary[]
  ageing: DashboardAgeingBucket[]
  non_revenue_credits: DashboardNonRevenueCredit[]
}

export type OrderPriority = 'P1' | 'P2' | 'P3' | 'NONE'

export type ApprovalLevel = 0 | 1 | 2

export type ApprovalStatus =
  | 'NONE'
  | 'PROPOSED'
  | 'PENDING_APPROVAL'
  | 'APPROVED'
  | 'REJECTED'

export interface OrderSummary {
  order_id: string
  channel_code: string
  order_time: string
  customer_payable_vnd: number
  root_cause_code: string
  priority: OrderPriority
  open_exposure_vnd: number
  approval_level: ApprovalLevel
  approval_status: ApprovalStatus
}

export type EvidenceSource =
  | 'OMS'
  | 'Payment'
  | 'Refund'
  | 'COD'
  | 'Settlement'
  | 'BankStatement'
  | 'GL'
  | 'Ticket'

export interface OrderFees {
  processing_fee_vnd: number
  commission_vnd: number
  withholding_vnd: number
  shipping_merchant_vnd: number
}

export interface OrderEvidence {
  source: EvidenceSource
  record_id: string
  summary: string
  amount_vnd?: number
  mismatch?: boolean
}

export interface OrderDetail {
  order_id: string
  merchant_id: string
  channel_code: string
  order_time: string
  gmv_vnd: number
  seller_basis_vnd: number
  customer_payable_vnd: number
  fees: OrderFees
  contractual_net_vnd: number | null
  expected_payout_date: string | null
  root_cause_code: string
  open_exposure_vnd: number
  approval_level: ApprovalLevel
  changes_books: boolean
  owner_team: string
  evidence: OrderEvidence[]
}

export interface AuditLogEntry {
  at: string
  actor: string
  action: string
  order_id: string
  source_record_ids: string[]
}

export type ConsentStatus = 'GRANTED' | 'PENDING' | 'REVOKED'

export interface MerchantConsent {
  representative_name: string
  purpose: string
  status: ConsentStatus
  at: string
}

export type ConsentPurposeKey = 'vpbank_sharing' | 'ai_explanation'

export interface ConsentState {
  vpbank_sharing: boolean
  ai_explanation: boolean
}

export interface StoredConsentMap {
  vpbank_sharing?: boolean
  ai_explanation?: boolean
}

export interface OrderExplanation {
  whatHappened: string
  why: string
  nextStep: string
}

export type DraftType = 'claim' | 'refund' | 'journal'

export interface DraftOption {
  type: DraftType
  label: string
  enabled: boolean
  disabledReason: string | null
}

export type VpbankServiceName =
  | 'MerchantQR'
  | 'POS/SmartPOS'
  | 'SoftPOS'
  | 'EcomPay'

export interface VpbankSuggestionData {
  service: VpbankServiceName
  reason: string
  scopeNote: string | null
  feeText: string
  settlementTimeText: string
  sourceText: string
}

// ---- SC-4 Hàng chờ duyệt (khớp ActionProposalResponse trong docs/specs/API_SPEC.md) ----
export type ProposalActionType = 'claim' | 'refund' | 'journal' | 'investigate'

export type ProposalStatus =
  | 'PROPOSED'
  | 'PENDING_APPROVAL'
  | 'APPROVED'
  | 'REJECTED'

export interface ActionProposal {
  action_id: string
  order_id: string
  merchant_id: string
  root_cause_code: string
  action_type: ProposalActionType
  amount_vnd: number
  owner_team: string
  approval_level: 1 | 2
  changes_books: boolean
  status: ProposalStatus
  maker_name: string
  note: string | null
  draft_content: string | null
  approver_1_name: string | null
  approver_1_at: string | null
  approver_2_name: string | null
  approver_2_at: string | null
  rejected_by: string | null
  rejection_reason: string | null
  source_record_ids: string[]
  created_at: string
}

export interface CreateProposalRequest {
  maker_name: string
  action_type: ProposalActionType
  note: string | null
  draft_content: string | null
}

export interface ApprovalDecisionRequest {
  approver_name: string
  note: string | null
}

export interface RejectDecisionRequest {
  approver_name: string
  reason: string
}

// ---- SC-7 Yêu cầu kết nối tư vấn (mô phỏng) ----
export type ConsultStatus = 'SENT' | 'RECEIVED' | 'CONTACTED'

export interface ConsultRequest {
  merchant_id: string
  status: ConsultStatus
  requested_by: string
  history: { status: ConsultStatus; actor: string; at: string }[]
}
