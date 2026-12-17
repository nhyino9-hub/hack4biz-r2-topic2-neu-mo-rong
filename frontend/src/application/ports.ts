import type { CashflowHealthMetrics } from '../domain/cashflowHealth.ts'
import type { ChannelAdvice } from '../domain/channelScoring.ts'
import type {
  ActionProposal,
  ApprovalDecisionRequest,
  ConsultRequest,
  ConsultStatus,
  CreateProposalRequest,
  RejectDecisionRequest,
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
  /** SC-5: AI giải thích kết quả chấm kênh, chỉ dùng số luật đã tính. */
  explainChannelAdvice(
    advice: readonly ChannelAdvice[],
    signal?: AbortSignal,
  ): Promise<string[]>
  /** SC-7: tóm tắt ba ý sức khỏe dòng tiền cho RM (không phải điểm tín dụng). */
  summarizeCashflow(
    metrics: CashflowHealthMetrics,
    signal?: AbortSignal,
  ): Promise<string[]>
}

/** SC-4: đề xuất xử lý và phê duyệt Maker–Checker (API_SPEC Nhóm B). */
export interface ProposalRepository {
  list(merchantId: string, signal?: AbortSignal): Promise<ActionProposal[]>
  create(orderId: string, request: CreateProposalRequest): Promise<ActionProposal>
  approve(actionId: string, request: ApprovalDecisionRequest): Promise<ActionProposal>
  reject(actionId: string, request: RejectDecisionRequest): Promise<ActionProposal>
}

/** SC-7: yêu cầu kết nối tư vấn (mô phỏng, chưa có API). */
export interface ConsultRequestStore {
  get(merchantId: string): ConsultRequest | null
  advance(merchantId: string, status: ConsultStatus, actor: string): ConsultRequest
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
