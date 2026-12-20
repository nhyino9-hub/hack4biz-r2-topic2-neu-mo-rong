import type {
  AssistantQueryRequest,
  AssistantQueryResponse,
  AuditLogEntry,
  ConsentState,
  DraftOption,
  DraftType,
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
  write(merchantId: string, state: ConsentState): void
  resolve(
    merchantId: string,
    apiConsent: MerchantConsent | null,
  ): ConsentState
  subscribe(merchantId: string, onChange: () => void): () => void
}

export interface AssistantService {
  isLiveMode(): boolean
  query(
    request: AssistantQueryRequest,
    signal?: AbortSignal,
  ): Promise<AssistantQueryResponse>
}
