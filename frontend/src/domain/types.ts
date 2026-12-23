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
  matched_vnd: number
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

export type ChannelAdvisoryCriterionKey =
  | 'fee_vs_contract'
  | 'effective_fee'
  | 'settlement_speed'
  | 'match_rate'
  | 'money_at_risk'
  | 'ageing'
  | 'concentration'

export type ChannelAdvisoryVerdict =
  | 'keep'
  | 'switch_provider'
  | 'add_channel'
  | 'drop_channel'

export interface ChannelFeeChange {
  rail_code: string
  old_bps: number
  new_bps: number
  effective_date: string
}

export interface ChannelTerminalRule {
  advise_against_rental: boolean
  avg_monthly_volume_vnd: number
  waiver_threshold_vnd: number
  monthly_rental_vnd: number
  softpos_monthly_fee_vnd: number
  softpos_waiver_threshold_vnd: number
}

export interface VpbankFlowAlternative {
  service: string
  direct_replacement: boolean
  mapping_code: string
  published_fee_code: string
  published_fee_bps: number | null
  published_fee_fixed_vnd: number | null
  vpbank_estimated_bps: number | null
  settlement_sla_code: string
  fee_comparison_code: string
  vpbank_costs_more: boolean | null
  better_choice_code: string
  schedule_effective_date: string
  excl_vat: boolean
  domestic_cards_only: boolean
}

export interface ChannelAdvisoryFlow {
  channel_code: string
  provider_code: string
  method_code: string
  orders: number
  resolved_orders: number
  in_transit_orders: number
  matched_orders: number
  customer_payable_vnd: number
  total_fees_vnd: number
  effective_fee_bps: number | null
  current_contract_bps: number | null
  current_contract_max_bps: number | null
  current_contract_fixed_fee_vnd: number | null
  sla_business_days: number | null
  at_risk_exposure_vnd: number
  score: number | null
  criteria: Record<ChannelAdvisoryCriterionKey, number | null>
  missing_criteria: ChannelAdvisoryCriterionKey[]
  verdict: ChannelAdvisoryVerdict
  reason_code: string
  evidence_thin: boolean
  suggested_provider_code: string | null
  suggested_provider_bps: number | null
  comparison_provider_code: string | null
  score_gap: number | null
  fee_change: ChannelFeeChange | null
  terminal_rule: ChannelTerminalRule | null
  vpbank_alternative: VpbankFlowAlternative | null
}

export interface ChannelAdvisorySummary {
  total_flows: number
  non_keep_count: number
  fee_change_count: number
  terminal_rule_count: number
  headline_code: string
  primary_channel_code: string | null
  primary_provider_code: string | null
  primary_method_code: string | null
  primary_verdict: ChannelAdvisoryVerdict | null
}

export interface MerchantChannelAdvisory {
  merchant_id: string
  as_of_date: string
  observation_days: number
  contracts_loaded: boolean
  weights: Record<ChannelAdvisoryCriterionKey, number>
  vpbank_schedule_effective_date: string
  vpbank_schedule_excl_vat: boolean
  advisory_only: boolean
  summary: ChannelAdvisorySummary
  flows: ChannelAdvisoryFlow[]
}

export type OrderPriority = 'P1' | 'P2' | 'P3' | 'NONE'

export type ApprovalLevel = 0 | 1 | 2

export type ApprovalStatus =
  | 'NONE'
  | 'PROPOSED'
  | 'PENDING_APPROVAL'
  | 'APPROVED'
  | 'REJECTED'

export interface OrderDateRange {
  periodFrom: string
  periodTo: string
}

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
  suggested_questions?: string[]
}

export interface ChatHistoryEntry {
  id: string
  role: 'user' | 'assistant'
  text: string
  merchantId: string
  orderId: string | null
  response?: AssistantQueryResponse
}

export interface ChatThread {
  thread_id: string
  title: string
  updated_at: string
  entries: ChatHistoryEntry[]
}

// --- Package 3 Operations, Daily Summary, Sole-Owner Approvals, Manual Close, MCP Sync & Alerts ---

export type ApprovalPolicy = 'DUAL_CONTROL' | 'SOLE_OWNER_2STEP'
export type AlertChannel = 'zalo' | 'email'

export interface MerchantPolicy {
  merchant_id: string
  business_type: BusinessType
  approval_policy: ApprovalPolicy
  updated_at: string
  updated_by: string
}

export interface MerchantApprover {
  id: string
  display_name: string
  role_label: string
  is_current_user: boolean
}

export interface OrderApprovalRecord {
  approval_id: string
  order_id: string
  merchant_id: string
  approval_policy: ApprovalPolicy
  step: number
  status: ApprovalStatus
  approver_1: string
  approver_2: string | null
  expected_exposure_vnd: number
  note: string
  idempotency_key: string | null
  created_at: string
  updated_at: string
  audit_id?: string | null
  idempotent_replay?: boolean
}

export interface ManualCloseRecord {
  closure_id: string
  order_id: string
  merchant_id: string
  root_cause_code: string
  open_exposure_vnd: number
  status: 'MANUALLY_CLOSED'
  reason: string
  confirmed_step2: boolean
  closed_by: string
  closed_at: string
  audit_id?: string | null
  match_rate_unchanged?: boolean
}

export interface OrderOpsState {
  order_id: string
  merchant_id: string
  business_type: BusinessType
  approval_policy: ApprovalPolicy
  approval_status: ApprovalStatus
  open_exposure_vnd: number
  approval_level: ApprovalLevel
  changes_books: boolean
  root_cause_code: string
  manually_closed: boolean
  closure: ManualCloseRecord | null
  approvals: OrderApprovalRecord[]
}

export interface SubmitApprovalPayload {
  action?: 'APPROVE' | 'REJECT'
  approver_1?: string
  approver_2?: string | null
  step?: 1 | 2
  expected_exposure_vnd: number
  note?: string
  idempotency_key?: string
}

export interface ManualClosePayload {
  reason: string
  confirmed_step2?: boolean
  expected_exposure_vnd?: number
}

export interface DailySummaryTopAction {
  order_id: string
  channel_code: string
  root_cause_code: string
  priority: OrderPriority
  open_exposure_vnd: number
}

export interface DailySummary {
  merchant_id: string
  as_of_date: string
  timezone: string
  generated_at: string
  cached: boolean
  total_orders: number
  matched_orders: number
  match_rate: number | null
  p1_overpaid_count: number
  p1_overpaid_vnd: number
  overdue_discrepancy_count: number
  overdue_discrepancy_vnd: number
  in_transit_count: number
  in_transit_vnd: number
  manually_closed_count: number
  simulated_order_count: number
  simulated_exposure_vnd: number
  is_simulated: boolean
  headline_vi: string
  headline_en: string
  top_actions: DailySummaryTopAction[]
  advisory_only: boolean
}

export interface SimulatedOrder {
  order_id: string
  merchant_id: string
  channel_code: string
  order_time: string
  as_of_date: string
  gmv_vnd: number
  customer_payable_vnd: number
  open_exposure_vnd: number
  root_cause_code: string
  is_exception: boolean
  priority: OrderPriority
  approval_level: ApprovalLevel
  approval_status: ApprovalStatus
  changes_books: boolean
  owner_team: string
  is_simulated: boolean
  batch_id: string
  created_at: string
}

export interface McpSyncResult {
  merchant_id: string
  batch_id: string
  added_count: number
  total_simulated_count: number
  as_of_date: string
  is_simulated: boolean
  orders: SimulatedOrder[]
}

export interface McpResetResult {
  merchant_id: string
  removed_count: number
  total_simulated_count: number
  as_of_date: string
  is_simulated: boolean
}

export interface AlertDispatchResult {
  dispatch_id: string
  merchant_id: string
  channel: AlertChannel
  dedupe_key: string
  status: string
  mode: string
  deduplicated: boolean
  summary_text: string
  dispatched_at: string
}
