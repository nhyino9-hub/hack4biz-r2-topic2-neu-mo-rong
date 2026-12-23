import type {
  AlertChannel,
  AlertDispatchResult,
  ApprovalPolicy,
  AssistantQueryRequest,
  AssistantQueryResponse,
  AuditLogEntry,
  AuthProfile,
  AuthSession,
  BusinessType,
  ChatThread,
  ConsentPurposeKey,
  ConsentState,
  ConsentWriteResponse,
  DailySummary,
  DraftOption,
  DraftType,
  Locale,
  ManualClosePayload,
  ManualCloseRecord,
  McpResetResult,
  McpSyncResult,
  Merchant,
  MerchantApprover,
  MerchantChannelAdvisory,
  MerchantConsent,
  MerchantDashboard,
  MerchantPolicy,
  OrderApprovalRecord,
  OrderDetail,
  OrderExplanation,
  OrderOpsState,
  OrderSummary,
  SimulatedOrder,
  StoredConsentMap,
  SubmitApprovalPayload,
  VpbankSuggestionData,
} from '../domain/types.ts'

export interface RevenueRepository {
  isLiveMode(): boolean
  clearCache?(): void
  getMerchants(signal?: AbortSignal): Promise<Merchant[]>
  getDashboard(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<MerchantDashboard>
  getChannelAdvisory(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<MerchantChannelAdvisory>
  getOrders(merchantId: string, signal?: AbortSignal): Promise<OrderSummary[]>
  getOrder(orderId: string, signal?: AbortSignal): Promise<OrderDetail>
  getAuditLogs(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<AuditLogEntry[]>
  getConsent(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<MerchantConsent>
}

export interface AiAdvisorService {
  readonly inTransitLockReason: string
  getDraftOptions(order: OrderDetail): DraftOption[]
  explainOrder(
    order: OrderDetail,
    signal?: AbortSignal,
    locale?: Locale,
  ): Promise<OrderExplanation>
  generateOrderDraft(
    order: OrderDetail,
    draftType: DraftType,
    signal?: AbortSignal,
    locale?: Locale,
  ): Promise<string>
  getVpbankSuggestion(
    order: OrderDetail,
    locale?: Locale,
  ): VpbankSuggestionData | null
}

export interface ConsentStorage {
  read(merchantId: string): StoredConsentMap
  write(merchantId: string, state: StoredConsentMap): void
  resolve(
    merchantId: string,
    apiConsent: MerchantConsent | null,
    liveMode?: boolean,
  ): ConsentState
  subscribe(merchantId: string, onChange: () => void): () => void
}

export interface ConsentWriter {
  isLiveMode(): boolean
  recordConsent(
    merchantId: string,
    purpose: ConsentPurposeKey,
    granted: boolean,
    representativeName?: string,
    signal?: AbortSignal,
  ): Promise<ConsentWriteResponse>
}

export interface AuthPublicConfig {
  readonly google_client_id: string
  readonly demo_enabled: boolean
}

export interface AuthService {
  isLiveMode(): boolean
  getAuthConfig?(signal?: AbortSignal): Promise<AuthPublicConfig>
  loginDemo(profile: AuthProfile, signal?: AbortSignal): Promise<AuthSession>
  loginGoogle(
    idToken: string,
    profile: AuthProfile,
    signal?: AbortSignal,
  ): Promise<AuthSession>
  getMe(token: string, signal?: AbortSignal): Promise<AuthSession>
}

export interface SessionStorage {
  readSession(): AuthSession | null
  writeSession(session: AuthSession | null): void
  getToken(): string | null
  readLocale(): Locale
  writeLocale(locale: Locale): void
  hasSeenOnboarding(): boolean
  markOnboardingSeen(): void
}

export interface AssistantService {
  isLiveMode(): boolean
  query(
    request: AssistantQueryRequest,
    signal?: AbortSignal,
  ): Promise<AssistantQueryResponse>
}

export interface ChatHistoryStorage {
  listThreads(userId: string, merchantId: string): ChatThread[]
  saveThread(userId: string, merchantId: string, thread: ChatThread): ChatThread[]
  deleteThread(userId: string, merchantId: string, threadId: string): ChatThread[]
}

export interface OperationsRepository {
  isLiveMode(): boolean
  getDailySummary(
    merchantId: string,
    opts?: {
      refresh?: boolean
      fallbackOrders?: OrderSummary[]
      signal?: AbortSignal
    },
  ): Promise<DailySummary>
  getPolicy(
    merchantId: string,
    businessType?: BusinessType,
    signal?: AbortSignal,
  ): Promise<MerchantPolicy>
  updatePolicy(
    merchantId: string,
    approvalPolicy: ApprovalPolicy,
    signal?: AbortSignal,
  ): Promise<MerchantPolicy>
  listApprovers(
    merchantId: string,
    opts?: {
      businessType?: BusinessType
      currentUserName?: string
      currentUserRole?: string
      signal?: AbortSignal
    },
  ): Promise<MerchantApprover[]>
  getOrderOpsState(
    orderId: string,
    fallback?: {
      merchant_id: string
      business_type: BusinessType
      open_exposure_vnd: number
      approval_level: 0 | 1 | 2
      changes_books: boolean
      root_cause_code: string
    },
    signal?: AbortSignal,
  ): Promise<OrderOpsState>
  submitApproval(
    orderId: string,
    payload: SubmitApprovalPayload,
    fallback?: {
      merchant_id: string
      business_type: BusinessType
      changes_books: boolean
      approval_level: 0 | 1 | 2
      root_cause_code: string
    },
    signal?: AbortSignal,
  ): Promise<OrderApprovalRecord>
  manualCloseOrder(
    orderId: string,
    payload: ManualClosePayload,
    fallback?: {
      merchant_id: string
      root_cause_code: string
      open_exposure_vnd: number
      actor_label?: string
    },
    signal?: AbortSignal,
  ): Promise<ManualCloseRecord>
  runMcpSync(
    merchantId: string,
    payload?: { channel_code?: string; as_of_date?: string },
    signal?: AbortSignal,
  ): Promise<McpSyncResult>
  resetMcpSync(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<McpResetResult>
  listSimulatedOrders(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<SimulatedOrder[]>
  dispatchAlert(
    merchantId: string,
    payload: {
      channel: AlertChannel
      dedupe_key?: string
      custom_note?: string
      locale?: Locale
    },
    signal?: AbortSignal,
  ): Promise<AlertDispatchResult>
}
