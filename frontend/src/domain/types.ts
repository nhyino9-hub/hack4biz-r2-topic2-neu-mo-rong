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

export type Locale = 'vi' | 'en'

export type ActorRole = 'merchant_owner' | 'accountant' | 'rm_vpbank'

export type AuthProfile =
  | 'merchant_owner'
  | 'sme_owner'
  | 'accountant'
  | 'rm_vpbank'

export interface AuthSession {
  session_token: string
  sub: string
  profile: AuthProfile | string
  actor_role: ActorRole
  display_name: string
  business_segment: string
  auth_provider: 'demo' | 'google'
  authorized_merchant_ids: string[]
  issued_at: number
  expires_at: number
}

export type ConsentStatus = 'GRANTED' | 'PENDING' | 'REVOKED'

export interface MerchantConsent {
  representative_name: string
  purpose: string
  status: ConsentStatus
  at: string
}

export type ConsentPurposeKey =
  | 'data_processing'
  | 'vpbank_sharing'
  | 'ai_explanation'

export interface ConsentState {
  data_processing: boolean
  vpbank_sharing: boolean
  ai_explanation: boolean
}

export interface StoredConsentMap {
  data_processing?: boolean
  vpbank_sharing?: boolean
  ai_explanation?: boolean
}

export interface ConsentWriteResponse {
  merchant_id: string
  consent_id: string
  audit_id: string
  purpose: ConsentPurposeKey
  status: ConsentStatus
  representative_name: string
  at: string
  purposes: ConsentState
}

export interface OrderExplanationHypothesis {
  statement: string
  evidence_ids: string[]
  confidence: 'high' | 'medium' | 'low'
}

export interface OrderExplanation {
  whatHappened: string
  why: string
  nextStep: string
  confidence?: 'high' | 'medium' | 'low'
  hypotheses?: OrderExplanationHypothesis[]
  model?: string
  fallbackUsed?: boolean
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

export type AssistantStatus =
  | 'answered'
  | 'needs_clarification'
  | 'needs_review'
  | 'investigating'
  | 'denied'

export type UiActionType =
  | 'navigate'
  | 'apply_filter'
  | 'open_order'
  | 'highlight_evidence'
  | 'prefill_draft'

export interface UiAction {
  type: UiActionType
  label: string
  params: Record<string, unknown>
  requires_confirm: boolean
}

export interface AssistantPageContext {
  screen_id: string
  merchant_id: string
  order_id?: string | null
  as_of_date?: string | null
  mode?: 'standard' | 'simulation'
  filters?: Record<string, unknown>
}

export interface AssistantTargetContext {
  screen_id?: string | null
  order_id?: string | null
  period_from?: string | null
  period_to?: string | null
  channel_code?: string | null
  root_cause_code?: string | null
}

export interface AssistantTurn {
  role: 'user' | 'assistant'
  content: string
  merchant_id?: string | null
  order_id?: string | null
}

export interface AssistantQueryRequest {
  thread_id: string
  question: string
  page_context: AssistantPageContext
  target_context?: AssistantTargetContext | null
  actor_role?: ActorRole
  consent_ai_granted: boolean
  consent_vpbank_granted?: boolean
  consent_status?: ConsentStatus
  consent_source?: 'db' | 'client'
  locale?: Locale
  explicit_reinvestigate?: boolean
  history?: AssistantTurn[]
}

export interface ProgressEvent {
  step: string
  stage: string
  detail: string
  elapsed_ms: number
}

export interface HarnessTelemetry {
  model_turns: number
  tool_calls: number
  parallel_batches: number
  compaction_count: number
  agents_run: number
  voting_outcome: string
  elapsed_ms: number
}

export interface DiscrepancyProof {
  snapshot_id: string
  rule_version: string
  order_id: string
  metric_name: string
  backend_value_vnd: number | null
  recomputed_value_vnd: number | null
  delta_vnd: number | null
  reproducible_sql: string
  evidence_ids: string[]
  verified_by_code: boolean
  note: string
}

export interface InvestigationReport {
  investigation_id: string
  snapshot_id: string
  rule_version: string
  as_of_date: string
  order_id: string | null
  status: 'confirmed' | 'discrepancy_found' | 'needs_review'
  consensus_ratio: string
  summary: string
  proofs: DiscrepancyProof[]
  evidence_refs: string[]
  missing_evidence: string[]
  recommended_next_step: string
  progress_events: ProgressEvent[]
  telemetry: HarnessTelemetry
}

export interface AssistantQueryResponse {
  thread_id: string
  status: AssistantStatus
  answer: string
  facts: Record<string, unknown>
  filters_used: Record<string, unknown>
  evidence_refs: string[]
  ui_actions: UiAction[]
  data_version: Record<string, string>
  investigation_id: string | null
  investigation_report: InvestigationReport | null
  progress_events: ProgressEvent[]
  telemetry: HarnessTelemetry
  advisory_only: boolean
  disclaimer: string
  model: string
  fallback_used: boolean
}
