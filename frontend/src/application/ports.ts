import type {
  ActorRoleAssignmentResponse,
  AssistantQueryRequest,
  AssistantQueryResponse,
  AuditLogEntry,
  ApprovalPolicy,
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
  PolicyResponse,
  ProposalView,
  RoleDeleteResponse,
  RoleView,
  RolesConfigResponse,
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

export interface RoleConfigService {
  isLiveMode(): boolean
  getRoles(
    merchantId: string,
    actor: DemoActor,
    signal?: AbortSignal,
  ): Promise<RolesConfigResponse>
  createRole(
    merchantId: string,
    actor: DemoActor,
    name: string,
    permissions: string[],
    signal?: AbortSignal,
  ): Promise<RoleView>
  updateRole(
    merchantId: string,
    actor: DemoActor,
    roleId: string,
    name: string,
    permissions: string[],
    signal?: AbortSignal,
  ): Promise<RoleView>
  deleteRole(
    merchantId: string,
    actor: DemoActor,
    roleId: string,
    signal?: AbortSignal,
  ): Promise<RoleDeleteResponse>
  assignActorRole(
    merchantId: string,
    actor: DemoActor,
    targetActorId: string,
    roleId: string,
    signal?: AbortSignal,
  ): Promise<ActorRoleAssignmentResponse>
  updatePolicy(
    merchantId: string,
    actor: DemoActor,
    policy: ApprovalPolicy,
    signal?: AbortSignal,
  ): Promise<PolicyResponse>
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
    note?: string,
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
