import type {
  AssistantQueryRequest,
  AssistantQueryResponse,
  AuditLogEntry,
  ConsentState,
  DemoActor,
  DraftOption,
  DraftType,
  Merchant,
  MerchantConsent,
  MerchantDashboard,
  OrderDetail,
  OrderExplanation,
  OrderSummary,
  ProposalView,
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

export interface ApprovalService {
  isLiveMode(): boolean
  getDemoActors(signal?: AbortSignal): Promise<DemoActor[]>
  getOrder(
    orderId: string,
    actor: DemoActor,
    signal?: AbortSignal,
  ): Promise<OrderDetail>
  submitProposal(
    actionId: string,
    actor: DemoActor,
    expectedVersion: number,
    signal?: AbortSignal,
    idempotencyKey?: string,
  ): Promise<ProposalView>
  approveProposal(
    actionId: string,
    actor: DemoActor,
    expectedVersion: number,
    signal?: AbortSignal,
    idempotencyKey?: string,
  ): Promise<ProposalView>
  rejectProposal(
    actionId: string,
    actor: DemoActor,
    expectedVersion: number,
    reason: string,
    signal?: AbortSignal,
    idempotencyKey?: string,
  ): Promise<ProposalView>
}
