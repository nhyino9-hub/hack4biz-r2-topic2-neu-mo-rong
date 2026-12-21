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

export type DemoRole = 'SUBMITTER' | 'APPROVER_L1' | 'APPROVER_L2'

export interface DemoActor {
  actor_id: string
  display_name: string
  role: string
  merchant_id: string
  role_id?: string | null
  role_name?: string | null
  permissions?: string[]
}

export type ApprovalPolicy = 'DUAL_CONTROL' | 'SOLE_OWNER_2STEP'

export interface PermissionItem {
  code: string
  label: string
}

export interface RoleView {
  role_id: string
  name: string
  is_template: boolean
  permissions: string[]
  actor_count: number
}

export interface RolesConfigResponse {
  permissions: PermissionItem[]
  roles: RoleView[]
  policy: ApprovalPolicy
}

export interface RoleCreateRequest {
  name: string
  permissions: string[]
}

export interface RoleUpdateRequest {
  name: string
  permissions: string[]
}

export interface RoleDeleteResponse {
  deleted: boolean
  role_id: string
}

export interface ActorRoleAssignmentResponse {
  actor_id: string
  role_id: string
  role_name: string
}

export interface PolicyResponse {
  merchant_id: string
  policy: ApprovalPolicy
}

export interface ActorRef {
  actor_id: string
  display_name: string
}

export type ProposalStatus =
  | 'PROPOSED'
  | 'PENDING_APPROVAL'
  | 'APPROVED'
  | 'REJECTED'

export type ProposalDecision = 'APPROVED' | 'REJECTED'

export interface ApprovalDecisionView {
  level: number
  actor_id: string
  display_name: string
  decision: ProposalDecision
  created_at: string
}

export type ProposalAction =
  | 'submit'
  | 'approve'
  | 'reject'
  | 'wait_confirmation'
  | 'explain'
  | 'draft'

export interface ProposalView {
  action_id: string
  order_id: string
  amount_vnd: number
  approval_level: ApprovalLevel
  changes_books: boolean
  status: ProposalStatus
  stale: boolean
  version: number
  execution: 'advisory_only'
  submitted_by: ActorRef | null
  approvals: ApprovalDecisionView[]
  next_actions: ProposalAction[]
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
  proposal?: ProposalView | null
  next_actions?: ProposalAction[]
}

export interface AuditLogEntry {
  at: string
  actor: string
  action: string
  order_id: string | null
  source_record_ids: string[]
}

export type ConsentStatus = 'GRANTED' | 'PENDING' | 'REVOKED'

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
  actor_role?: 'merchant_owner' | 'accountant' | 'rm_vpbank'
  consent_ai_granted: boolean
  consent_vpbank_granted?: boolean
  consent_status?: ConsentStatus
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

export type CashflowMilestone = 'T1' | 'T2' | 'T3'

export type CashflowMode = 'standard' | 'simulation'

export type CashflowCohortStatus = 'IN_TRANSIT' | 'OVERDUE'

export type CashflowSupplementaryStatus =
  | 'simulated_no_new_evidence'
  | 'not_applicable'

export interface CashflowTimelineCounts {
  cohort_total: number
  in_transit: number
  overdue: number
}

export interface CashflowBaseSnapshot {
  total_orders: number
  matched: number
  exception_other: number
  in_transit: number
}

export interface CashflowChangedOrder {
  order_id: string
  channel_code: string
  from_status: CashflowCohortStatus
  to_status: CashflowCohortStatus
  expected_payout_date: string
  grace_end_date: string
  open_exposure_vnd: number
}

export interface CashflowSupplementaryStatement {
  status: CashflowSupplementaryStatus
  simulated: boolean
  note: string
}

export interface CashflowTimelineResponse {
  merchant_id: string
  milestone: CashflowMilestone
  as_of: string
  base_as_of: string
  mode: CashflowMode
  simulation: boolean
  label: string
  counts: CashflowTimelineCounts
  base_snapshot: CashflowBaseSnapshot
  in_transit_vnd: number
  overdue_vnd: number
  changed_orders: CashflowChangedOrder[]
  supplementary_statement: CashflowSupplementaryStatement
}

export type CashflowHealthLevel = 'stable' | 'watch' | 'action' | 'insufficient'

export type CashflowAiSummaryStatus =
  | 'consent_required'
  | 'not_requested'
  | 'generated'
  | 'unavailable'

export type CashflowParameterSource =
  'team_proposed_pending_vpbank_confirmation'

export interface CashflowCs1 {
  verified_received_vnd: number
  matched_orders: number
}

export interface CashflowCs2 {
  numerator_vnd: number
  denominator_vnd: number
  ratio: number | null
}

export interface CashflowCs3a {
  count: number
  amount_vnd: number
  ratio: number | null
}

export interface CashflowCs3b {
  count: number
  exposure_vnd: number
  ratio: number | null
}

export interface CashflowChannelShare {
  channel_code: string
  gross_vnd: number
  share: number
}

export interface CashflowCs4 {
  channels: CashflowChannelShare[]
  top_channel_code: string | null
  top_channel_share: number | null
  cod_share: number | null
}

export interface CashflowCs5 {
  in_transit: number
  expected_net_vnd: number
  payable_vnd: number
}

export interface CashflowRatingReason {
  code: string
  text: string
}

export interface CashflowRating {
  level: CashflowHealthLevel
  label_vi: string
  reasons: CashflowRatingReason[]
}

export interface CashflowThresholds {
  cs2_stable_min: number
  cs2_watch_min: number
  cs3a_stable_max: number
  cs3b_stable_max: number
  cs3b_watch_max: number
}

export interface CashflowAiSummary {
  status: CashflowAiSummaryStatus
  bullets: string[] | null
  source: AiResponseSource | null
  model: string | null
  generated_at: string | null
  advisory_only: boolean
  disclaimer: string | null
  notice: string | null
}

export interface CashflowHealthCore {
  as_of: string
  total_orders: number
  cs1: CashflowCs1
  cs2: CashflowCs2
  cs3a: CashflowCs3a
  cs3b: CashflowCs3b
  cs4: CashflowCs4
  cs5: CashflowCs5
  rating: CashflowRating
  thresholds: CashflowThresholds
  parameter_source: CashflowParameterSource
  not_credit_score: boolean
  disclaimer: string
}

export interface CashflowHealthResponse extends CashflowHealthCore {
  merchant_id: string
  ai_summary: CashflowAiSummary
}

export type CashflowAiSummaryRequest = Record<string, never>

export interface VpbankSummaryPeriod {
  as_of: string
  label: string
}

export interface VpbankSummaryDelivery {
  mode: 'simulated'
  sent: boolean
  recipient: 'VPBank'
}

export interface VpbankSummaryResponse {
  summary_id: string | null
  merchant_id: string
  period: VpbankSummaryPeriod
  generated_at: string
  health: CashflowHealthCore
  ai_summary: CashflowAiSummary
  delivery: VpbankSummaryDelivery
  contains_pii: boolean
  disclaimer: string
}
