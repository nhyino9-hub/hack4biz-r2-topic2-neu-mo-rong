import type {
  AssistantQueryRequest,
  AssistantQueryResponse,
  AuditLogEntry,
  AuthProfile,
  AuthSession,
  ConsentPurposeKey,
  ConsentState,
  ConsentWriteResponse,
  DraftOption,
  DraftType,
  Locale,
  Merchant,
  MerchantConsent,
  MerchantDashboard,
  OrderDetail,
  OrderExplanation,
  OrderSummary,
  StoredConsentMap,
  VpbankSuggestionData,
} from '../domain/types.ts'

export interface RevenueRepository {
  isLiveMode(): boolean
  getMerchants(signal?: AbortSignal): Promise<Merchant[]>
  getDashboard(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<MerchantDashboard>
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
  ): Promise<OrderExplanation>
  generateOrderDraft(
    order: OrderDetail,
    draftType: DraftType,
    signal?: AbortSignal,
  ): Promise<string>
  getVpbankSuggestion(order: OrderDetail): VpbankSuggestionData | null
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

export interface AuthService {
  isLiveMode(): boolean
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
