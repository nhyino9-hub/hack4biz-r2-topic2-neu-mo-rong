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
  order_id: string | null
  source_record_ids: string[]
}

export interface MerchantConsent {
  merchant_id: string
  vpbank_sharing: boolean
  ai_explanation: boolean
  updated_at: string | null
  updated_by: string | null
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

export type ChannelCriterionKey =
  | 'fee_vs_contract'
  | 'effective_fee'
  | 'payout_speed'
  | 'match_rate'
  | 'money_at_risk'
  | 'debt_age'
  | 'third_party_dependence'

export type ChannelCriterionStatus = 'available' | 'derived' | 'missing'

export interface ChannelScoreCriterion {
  key: ChannelCriterionKey
  weight: number
  status: ChannelCriterionStatus
  value: number | null
  unit: string
  score: number | null
  source: string | null
  as_of: string | null
}

export interface ChannelScoreWeights {
  fee_vs_contract: number
  effective_fee: number
  payout_speed: number
  match_rate: number
  money_at_risk: number
  debt_age: number
  third_party_dependence: number
}

export interface ChannelScore {
  channel_code: string
  criteria: ChannelScoreCriterion[]
  coverage_weight: number
  partial_score: number | null
  total_score: number | null
  rank: number | null
}

export type ChannelRecommendationStatus =
  | 'keep_current'
  | 'recommend_switch'
  | 'consider_switch_partial_evidence'

export interface ChannelRecommendation {
  status: ChannelRecommendationStatus
  headline_vnd_delta: number | null
  missing: ChannelCriterionKey[]
  reason_codes: string[]
}

export type VpbankAlternativeProduct =
  | 'MerchantQR'
  | 'EcomPay'
  | 'SmartPOS'
  | 'SoftPOS'

export type VpbankAlternativeKind = 'replacement' | 'channel_shift'

export interface VpbankAlternativeCoverage {
  coverage_weight: number
  missing: ChannelCriterionKey[]
}

export interface VpbankAlternative {
  product: VpbankAlternativeProduct
  kind: VpbankAlternativeKind
  fee_rate: number
  fee_fixed_vnd: number
  fee_source: 'vpbank_published_2026-08-01'
  payout_timing: 'needs_vpbank_confirmation'
  estimated_fee_vnd: number | null
  vnd_delta_headline: number | null
  coverage: VpbankAlternativeCoverage
  criteria: ChannelScoreCriterion[]
}

export interface ChannelScoresResponse {
  merchant_id: string
  as_of: string
  weights: ChannelScoreWeights
  channels: ChannelScore[]
  recommendation: ChannelRecommendation
  vpbank_alternative: VpbankAlternative | null
}

export type AiResponseSource = 'mock' | 'http'

export interface OrderExplanationResponse {
  orderId: string
  whatHappened: string
  why: string
  nextStep: string
  advisoryOnly: boolean
  disclaimer: string
  generatedAt: string
  source: AiResponseSource
  model: string
}

export interface DraftResponse {
  orderId: string
  draftType: DraftType
  text: string
  advisoryOnly: boolean
  disclaimer: string
  generatedAt: string
  source: AiResponseSource
  model: string
}
