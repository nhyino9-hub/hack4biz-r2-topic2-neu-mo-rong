import { ApiError, withNetworkErrorMessage } from '../application/errors.ts'
import type { OperationsRepository } from '../application/ports.ts'
import {
  DEFAULT_AS_OF_DATE,
  MAKER_CHECKER_THRESHOLD_VND,
  MANUAL_CLOSE_FORBIDDEN_ROOT_CAUSES,
  defaultApprovalPolicy,
  sameApprover,
  validateManualCloseReason,
} from '../domain/approval.ts'
import { formatVnd } from '../domain/rootCauses.ts'
import type {
  AlertChannel,
  AlertDispatchResult,
  ApprovalPolicy,
  BusinessType,
  DailySummary,
  Locale,
  ManualClosePayload,
  ManualCloseRecord,
  McpResetResult,
  McpSyncResult,
  MerchantApprover,
  MerchantPolicy,
  OrderApprovalRecord,
  OrderOpsState,
  OrderSummary,
  SimulatedOrder,
  SubmitApprovalPayload,
} from '../domain/types.ts'
import { apiUrl } from './apiUrl.ts'

function readApiBase(): string {
  const env = (
    import.meta as ImportMeta & { env?: Record<string, string | undefined> }
  ).env
  return (env?.VITE_API_URL ?? '').trim()
}

async function readErrorDetail(response: Response): Promise<string> {
  try {
    const parsed = (await response.json()) as { detail?: unknown }
    if (typeof parsed.detail === 'string' && parsed.detail.trim()) {
      return parsed.detail.trim()
    }
  } catch {
    // ignore JSON errors
  }
  return `Yêu cầu vận hành thất bại (HTTP ${response.status}).`
}

function maskOfflinePii(input: string): string {
  return input
    .replace(/(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){9}(?!\d)/g, '09******00')
    .replace(/(?<!\d)\d{10,}(?!\d)/g, '19******00')
    .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '***@***')
}

function nextIsoDay(isoDate: string): string {
  const parsed = new Date(`${isoDate}T00:00:00Z`)
  if (Number.isNaN(parsed.getTime())) return '2026-12-03'
  parsed.setUTCDate(parsed.getUTCDate() + 1)
  return parsed.toISOString().slice(0, 10)
}

export class HttpOpsRepository implements OperationsRepository {
  private readonly baseUrl: string
  private readonly fetchImpl: typeof fetch
  private readonly tokenProvider: () => string | null

  // Offline demo state (never used when baseUrl is configured)
  private readonly offlinePolicies = new Map<string, MerchantPolicy>()
  private readonly offlineApprovals = new Map<string, OrderApprovalRecord[]>()
  private readonly offlineIdempotency = new Map<string, OrderApprovalRecord>()
  private readonly offlineClosures = new Map<string, ManualCloseRecord>()
  private readonly offlineSimulated = new Map<string, SimulatedOrder[]>()
  private readonly offlineAlerts = new Map<string, AlertDispatchResult>()

  constructor(
    baseUrl: string = readApiBase(),
    fetchImpl: typeof fetch = globalThis.fetch.bind(globalThis),
    tokenProvider: () => string | null = () => null,
  ) {
    this.baseUrl = baseUrl.trim()
    this.fetchImpl = withNetworkErrorMessage(fetchImpl)
    this.tokenProvider = tokenProvider
  }

  isLiveMode(): boolean {
    return this.baseUrl.length > 0
  }

  private buildHeaders(withJson: boolean = false): Record<string, string> {
    const headers: Record<string, string> = {}
    if (withJson) {
      headers['Content-Type'] = 'application/json'
    }
    const token = this.tokenProvider()
    if (token) {
      headers['X-Session-Token'] = token
    }
    return headers
  }

  private async requestJson<T>(
    path: string,
    init: RequestInit,
  ): Promise<T> {
    const url = apiUrl(path, this.baseUrl)
    const response = await this.fetchImpl(url, init)
    if (!response.ok) {
      throw new ApiError(
        response.status,
        response.statusText,
        url,
        await readErrorDetail(response),
      )
    }
    return (await response.json()) as T
  }

  async getDailySummary(
    merchantId: string,
    opts?: {
      refresh?: boolean
      fallbackOrders?: OrderSummary[]
      signal?: AbortSignal
    },
  ): Promise<DailySummary> {
    if (this.baseUrl) {
      const qs = opts?.refresh ? '?refresh=true' : ''
      return this.requestJson<DailySummary>(
        `merchants/${encodeURIComponent(merchantId)}/daily-summary${qs}`,
        {
          method: 'GET',
          headers: this.buildHeaders(false),
          signal: opts?.signal,
        },
      )
    }

    const baseOrders = opts?.fallbackOrders ?? []
    const simOrders = this.offlineSimulated.get(merchantId) ?? []
    const asOfDate =
      simOrders.length > 0
        ? simOrders.reduce(
            (maxD, item) => (item.as_of_date > maxD ? item.as_of_date : maxD),
            DEFAULT_AS_OF_DATE,
          )
        : DEFAULT_AS_OF_DATE

    let matchedOrders = 0
    let p1Count = 0
    let p1Vnd = 0
    let overdueCount = 0
    let overdueVnd = 0
    let inTransitCount = 0
    let inTransitVnd = 0
    let closedCount = 0
    const openCandidates: DailySummary['top_actions'] = []

    for (const o of baseOrders) {
      if (o.root_cause_code === 'NONE') {
        matchedOrders += 1
        continue
      }
      if (o.root_cause_code === 'IN_TRANSIT') {
        inTransitCount += 1
        inTransitVnd += o.customer_payable_vnd
        continue
      }
      if (this.offlineClosures.has(o.order_id)) {
        closedCount += 1
        continue
      }
      if (
        o.open_exposure_vnd < 0 ||
        o.root_cause_code === 'DUPLICATE_CAPTURE' ||
        o.root_cause_code === 'CANCEL_NOT_REFUNDED'
      ) {
        p1Count += 1
        p1Vnd += Math.abs(o.open_exposure_vnd)
      } else {
        overdueCount += 1
        overdueVnd += o.open_exposure_vnd
      }
      openCandidates.push({
        order_id: o.order_id,
        channel_code: o.channel_code,
        root_cause_code: o.root_cause_code,
        priority: o.priority,
        open_exposure_vnd: o.open_exposure_vnd,
      })
    }

    openCandidates.sort((a, b) => {
      const aOver = a.open_exposure_vnd < 0 ? 0 : 1
      const bOver = b.open_exposure_vnd < 0 ? 0 : 1
      if (aOver !== bOver) return aOver - bOver
      return Math.abs(b.open_exposure_vnd) - Math.abs(a.open_exposure_vnd)
    })

    const totalOrders = baseOrders.length
    const simExposure = simOrders.reduce(
      (sum, item) => sum + (item.is_exception ? Math.abs(item.open_exposure_vnd) : 0),
      0,
    )

    return {
      merchant_id: merchantId,
      as_of_date: asOfDate,
      timezone: 'Asia/Ho_Chi_Minh',
      generated_at: new Date().toISOString(),
      cached: false,
      total_orders: totalOrders,
      matched_orders: matchedOrders,
      // Offline fallbackOrders only holds problem orders, so matched/total would falsely read 0%.
      match_rate: null,
      p1_overpaid_count: p1Count,
      p1_overpaid_vnd: p1Vnd,
      overdue_discrepancy_count: overdueCount,
      overdue_discrepancy_vnd: overdueVnd,
      in_transit_count: inTransitCount,
      in_transit_vnd: inTransitVnd,
      manually_closed_count: closedCount,
      simulated_order_count: simOrders.length,
      simulated_exposure_vnd: simExposure,
      is_simulated: simOrders.length > 0,
      headline_vi: `Tóm tắt ngày ${asOfDate} (${merchantId}): ${p1Count} đơn P1 thu thừa (${formatVnd(p1Vnd)}), ${overdueCount} đơn lệch/quá hạn (${formatVnd(overdueVnd)}); tách riêng ${inTransitCount} đơn đang về trong hạn (${formatVnd(inTransitVnd)}, không phải thất thoát).`,
      headline_en: `Daily Summary as of ${asOfDate} (${merchantId}): ${p1Count} P1 overpaid (${formatVnd(p1Vnd)}), ${overdueCount} overdue/discrepancy (${formatVnd(overdueVnd)}); ${inTransitCount} in-transit (${formatVnd(inTransitVnd)}, excluded from losses).`,
      top_actions: openCandidates.slice(0, 3),
      advisory_only: true,
    }
  }

  async getPolicy(
    merchantId: string,
    businessType: BusinessType = 'household',
    signal?: AbortSignal,
  ): Promise<MerchantPolicy> {
    if (this.baseUrl) {
      return this.requestJson<MerchantPolicy>(
        `merchants/${encodeURIComponent(merchantId)}/policy`,
        {
          method: 'GET',
          headers: this.buildHeaders(false),
          signal,
        },
      )
    }

    const existing = this.offlinePolicies.get(merchantId)
    if (existing) return existing
    const created: MerchantPolicy = {
      merchant_id: merchantId,
      business_type: businessType,
      approval_policy: defaultApprovalPolicy(businessType),
      updated_at: '',
      updated_by: 'system_default',
    }
    this.offlinePolicies.set(merchantId, created)
    return created
  }

  async updatePolicy(
    merchantId: string,
    approvalPolicy: ApprovalPolicy,
    signal?: AbortSignal,
  ): Promise<MerchantPolicy> {
    if (this.baseUrl) {
      return this.requestJson<MerchantPolicy>(
        `merchants/${encodeURIComponent(merchantId)}/policy`,
        {
          method: 'PUT',
          headers: this.buildHeaders(true),
          body: JSON.stringify({ approval_policy: approvalPolicy }),
          signal,
        },
      )
    }

    const current = await this.getPolicy(merchantId)
    if (
      current.business_type === 'company' &&
      approvalPolicy === 'SOLE_OWNER_2STEP'
    ) {
      throw new ApiError(
        403,
        'Forbidden',
        'offline://policy',
        'Doanh nghiệp SME (company) bắt buộc áp dụng DUAL_CONTROL.',
      )
    }
    const updated: MerchantPolicy = {
      ...current,
      approval_policy: approvalPolicy,
      updated_at: new Date().toISOString(),
      updated_by: 'merchant_owner (offline)',
    }
    this.offlinePolicies.set(merchantId, updated)
    return updated
  }

  async listApprovers(
    merchantId: string,
    opts?: {
      businessType?: BusinessType
      currentUserName?: string
      currentUserRole?: string
      signal?: AbortSignal
    },
  ): Promise<MerchantApprover[]> {
    if (this.baseUrl) {
      return this.requestJson<MerchantApprover[]>(
        `merchants/${encodeURIComponent(merchantId)}/approvers`,
        {
          method: 'GET',
          headers: this.buildHeaders(false),
          signal: opts?.signal,
        },
      )
    }

    if (opts?.currentUserRole === 'rm_vpbank') {
      throw new ApiError(
        403,
        'Forbidden',
        'offline://approvers',
        'Vai trò RM VPBank không được xem danh sách người phê duyệt của cửa hàng.',
      )
    }

    const businessType = opts?.businessType ?? 'household'
    const approvers: MerchantApprover[] = []
    const seen = new Set<string>()
    const isForbiddenRmName = (norm: string) =>
      /(?:^|[^a-z0-9])rm(?:$|[^a-z0-9])/.test(norm) || norm.includes('vpbank')
    const add = (
      displayName: string,
      roleLabel: string,
      isCurrentUser = false,
    ) => {
      const cleaned = maskOfflinePii(displayName.trim())
      const norm = cleaned.normalize('NFC').replace(/\s+/g, ' ').toLowerCase()
      if (!norm || seen.has(norm) || isForbiddenRmName(norm)) return
      seen.add(norm)
      approvers.push({
        id: `apr-${approvers.length + 1}`,
        display_name: cleaned,
        role_label: roleLabel,
        is_current_user: isCurrentUser,
      })
    }

    if (opts?.currentUserName?.trim()) {
      add(
        opts.currentUserName,
        opts.currentUserRole === 'accountant'
          ? 'Kế toán'
          : businessType === 'company'
            ? 'Giám đốc SME'
            : 'Chủ hộ kinh doanh',
        true,
      )
    }
    if (businessType === 'company') {
      add('Giám đốc doanh nghiệp SME', 'Chủ doanh nghiệp')
      add('Kế toán trưởng', 'Kế toán')
      add('Kế toán viên', 'Kế toán')
    } else {
      add('Chủ hộ kinh doanh', 'Chủ cửa hàng')
      add('Quản lý cửa hàng', 'Quản lý')
      add('Kế toán viên', 'Kế toán')
    }
    for (const records of this.offlineApprovals.values()) {
      for (const rec of records) {
        if (rec.merchant_id !== merchantId || rec.status === 'REJECTED') continue
        if (rec.approver_1) add(rec.approver_1, 'Đã từng phê duyệt')
        if (rec.approver_2) add(rec.approver_2, 'Đã từng phê duyệt')
      }
    }
    return approvers
  }

  async getOrderOpsState(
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
  ): Promise<OrderOpsState> {
    if (this.baseUrl) {
      return this.requestJson<OrderOpsState>(
        `orders/${encodeURIComponent(orderId)}/approvals`,
        {
          method: 'GET',
          headers: this.buildHeaders(false),
          signal,
        },
      )
    }

    const merchantId = fallback?.merchant_id ?? 'MCH-018'
    const businessType = fallback?.business_type ?? 'household'
    const policy = await this.getPolicy(merchantId, businessType)
    const approvals = this.offlineApprovals.get(orderId) ?? []
    const closure = this.offlineClosures.get(orderId) ?? null
    const latest = approvals[approvals.length - 1]
    return {
      order_id: orderId,
      merchant_id: merchantId,
      business_type: businessType,
      approval_policy: policy.approval_policy,
      approval_status:
        latest?.status ??
        (fallback?.approval_level === 0 ? 'NONE' : 'PROPOSED'),
      open_exposure_vnd: fallback?.open_exposure_vnd ?? 0,
      approval_level: fallback?.approval_level ?? 1,
      changes_books: fallback?.changes_books ?? false,
      root_cause_code: fallback?.root_cause_code ?? 'SETTLEMENT_LATE',
      manually_closed: closure !== null,
      closure,
      approvals: [...approvals],
    }
  }

  async submitApproval(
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
  ): Promise<OrderApprovalRecord> {
    if (this.baseUrl) {
      return this.requestJson<OrderApprovalRecord>(
        `orders/${encodeURIComponent(orderId)}/approvals`,
        {
          method: 'POST',
          headers: this.buildHeaders(true),
          body: JSON.stringify(payload),
          signal,
        },
      )
    }

    if (payload.idempotency_key && this.offlineIdempotency.has(payload.idempotency_key)) {
      const existing = this.offlineIdempotency.get(payload.idempotency_key)!
      return { ...existing, idempotent_replay: true }
    }
    if (this.offlineClosures.has(orderId)) {
      throw new ApiError(
        409,
        'Conflict',
        'offline://approvals',
        'Đơn hàng đã đóng thủ công, không thể phê duyệt.',
      )
    }
    const merchantId = fallback?.merchant_id ?? 'MCH-018'
    const businessType = fallback?.business_type ?? 'household'
    const policy = (await this.getPolicy(merchantId, businessType)).approval_policy
    const existingList = this.offlineApprovals.get(orderId) ?? []
    const last = existingList[existingList.length - 1]
    if (last?.status === 'APPROVED') {
      throw new ApiError(
        409,
        'Conflict',
        'offline://approvals',
        'Đơn hàng đã được phê duyệt hoàn tất.',
      )
    }

    const needsL2 =
      (fallback?.approval_level ?? 1) >= 2 ||
      Math.abs(payload.expected_exposure_vnd) > MAKER_CHECKER_THRESHOLD_VND ||
      Boolean(fallback?.changes_books)

    const a1 = (payload.approver_1 ?? '').trim() || 'Chủ cửa hàng'
    const a2 = (payload.approver_2 ?? '').trim() || null
    let step = payload.step ?? 1
    let status: OrderApprovalRecord['status'] = 'APPROVED'

    if (payload.action === 'REJECT') {
      status = 'REJECTED'
    } else if (policy === 'SOLE_OWNER_2STEP' && needsL2) {
      const hasStep1 = last?.status === 'PENDING_APPROVAL' && last.step === 1
      if (step === 2 && !hasStep1) {
        throw new ApiError(
          409,
          'Conflict',
          'offline://approvals',
          'Cần hoàn tất Bước 1 trước khi xác nhận Bước 2.',
        )
      }
      if (step === 1 && hasStep1) {
        throw new ApiError(
          409,
          'Conflict',
          'offline://approvals',
          'Bước 1 đã hoàn tất; vui lòng xác nhận Bước 2.',
        )
      }
      if (step === 1) {
        status = 'PENDING_APPROVAL'
      } else {
        step = 2
        status = 'APPROVED'
      }
    } else if (policy === 'DUAL_CONTROL' && needsL2) {
      if (a2) {
        if (sameApprover(a1, a2)) {
          throw new ApiError(
            409,
            'Conflict',
            'offline://approvals',
            'Người duyệt 2 phải khác Người duyệt 1 trong chính sách DUAL_CONTROL.',
          )
        }
        step = 2
        status = 'APPROVED'
      } else {
        step = 1
        status = 'PENDING_APPROVAL'
      }
    }

    const now = new Date().toISOString()
    const record: OrderApprovalRecord = {
      approval_id: `APR-MOCK-${Date.now().toString(36).toUpperCase()}`,
      order_id: orderId,
      merchant_id: merchantId,
      approval_policy: policy,
      step,
      status,
      approver_1: maskOfflinePii(a1),
      approver_2: a2 ? maskOfflinePii(a2) : null,
      expected_exposure_vnd: payload.expected_exposure_vnd,
      note: maskOfflinePii(payload.note ?? ''),
      idempotency_key: payload.idempotency_key ?? null,
      created_at: now,
      updated_at: now,
      idempotent_replay: false,
    }
    this.offlineApprovals.set(orderId, [...existingList, record])
    if (payload.idempotency_key) {
      this.offlineIdempotency.set(payload.idempotency_key, record)
    }
    return record
  }

  async manualCloseOrder(
    orderId: string,
    payload: ManualClosePayload,
    fallback?: {
      merchant_id: string
      root_cause_code: string
      open_exposure_vnd: number
      actor_label?: string
    },
    signal?: AbortSignal,
  ): Promise<ManualCloseRecord> {
    if (this.baseUrl) {
      return this.requestJson<ManualCloseRecord>(
        `orders/${encodeURIComponent(orderId)}/manual-close`,
        {
          method: 'POST',
          headers: this.buildHeaders(true),
          body: JSON.stringify(payload),
          signal,
        },
      )
    }

    const reasonErr = validateManualCloseReason(payload.reason)
    if (reasonErr) {
      throw new ApiError(400, 'Bad Request', 'offline://manual-close', reasonErr)
    }
    const rootCause = fallback?.root_cause_code ?? 'SETTLEMENT_LATE'
    if (
      (MANUAL_CLOSE_FORBIDDEN_ROOT_CAUSES as readonly string[]).includes(
        rootCause,
      )
    ) {
      throw new ApiError(
        409,
        'Conflict',
        'offline://manual-close',
        `Không được đóng thủ công đơn thuộc nhóm ${rootCause}.`,
      )
    }
    if (this.offlineClosures.has(orderId)) {
      throw new ApiError(
        409,
        'Conflict',
        'offline://manual-close',
        'Đơn hàng đã được đóng thủ công trước đó.',
      )
    }
    const exposure = fallback?.open_exposure_vnd ?? 0
    if (Math.abs(exposure) > MAKER_CHECKER_THRESHOLD_VND && !payload.confirmed_step2) {
      throw new ApiError(
        409,
        'Conflict',
        'offline://manual-close',
        'Đơn lệch vượt 1.000.000 ₫ yêu cầu xác nhận bước 2.',
      )
    }
    const record: ManualCloseRecord = {
      closure_id: `CLS-MOCK-${Date.now().toString(36).toUpperCase()}`,
      order_id: orderId,
      merchant_id: fallback?.merchant_id ?? 'MCH-018',
      root_cause_code: rootCause,
      open_exposure_vnd: exposure,
      status: 'MANUALLY_CLOSED',
      reason: maskOfflinePii(payload.reason.trim()),
      confirmed_step2: Boolean(payload.confirmed_step2),
      closed_by: fallback?.actor_label ?? 'merchant_owner (offline)',
      closed_at: new Date().toISOString(),
      match_rate_unchanged: true,
    }
    this.offlineClosures.set(orderId, record)
    return record
  }

  async runMcpSync(
    merchantId: string,
    payload?: { channel_code?: string; as_of_date?: string },
    signal?: AbortSignal,
  ): Promise<McpSyncResult> {
    if (this.baseUrl) {
      return this.requestJson<McpSyncResult>(
        `merchants/${encodeURIComponent(merchantId)}/mcp-sync`,
        {
          method: 'POST',
          headers: this.buildHeaders(true),
          body: JSON.stringify(payload ?? {}),
          signal,
        },
      )
    }

    const existing = this.offlineSimulated.get(merchantId) ?? []
    const currentDate =
      existing.length > 0
        ? existing[existing.length - 1].as_of_date
        : DEFAULT_AS_OF_DATE
    const targetDate = payload?.as_of_date?.trim() || nextIsoDay(currentDate)
    const channel = (payload?.channel_code ?? 'SHOPEE').toUpperCase()
    const batchId = `MCP-MOCK-${Date.now().toString(36).toUpperCase()}`
    const now = new Date().toISOString()
    const startIdx = existing.length + 1
    const added: SimulatedOrder[] = [
      {
        order_id: `SIM-${merchantId}-${String(startIdx).padStart(4, '0')}`,
        merchant_id: merchantId,
        channel_code: channel,
        order_time: `${targetDate}T09:15:00+07:00`,
        as_of_date: targetDate,
        gmv_vnd: 450_000,
        customer_payable_vnd: 450_000,
        open_exposure_vnd: 0,
        root_cause_code: 'NONE',
        is_exception: false,
        priority: 'NONE',
        approval_level: 0,
        approval_status: 'NONE',
        changes_books: false,
        owner_team: 'operations',
        is_simulated: true,
        batch_id: batchId,
        created_at: now,
      },
      {
        order_id: `SIM-${merchantId}-${String(startIdx + 1).padStart(4, '0')}`,
        merchant_id: merchantId,
        channel_code: channel,
        order_time: `${targetDate}T09:25:00+07:00`,
        as_of_date: targetDate,
        gmv_vnd: 620_000,
        customer_payable_vnd: 620_000,
        open_exposure_vnd: 0,
        root_cause_code: 'IN_TRANSIT',
        is_exception: false,
        priority: 'NONE',
        approval_level: 0,
        approval_status: 'NONE',
        changes_books: false,
        owner_team: 'operations',
        is_simulated: true,
        batch_id: batchId,
        created_at: now,
      },
      {
        order_id: `SIM-${merchantId}-${String(startIdx + 2).padStart(4, '0')}`,
        merchant_id: merchantId,
        channel_code: channel,
        order_time: `${targetDate}T09:35:00+07:00`,
        as_of_date: targetDate,
        gmv_vnd: 1_250_000,
        customer_payable_vnd: 1_250_000,
        open_exposure_vnd: 385_000,
        root_cause_code: 'SETTLEMENT_LATE',
        is_exception: true,
        priority: 'P2',
        approval_level: 1,
        approval_status: 'PROPOSED',
        changes_books: false,
        owner_team: 'finance_ops',
        is_simulated: true,
        batch_id: batchId,
        created_at: now,
      },
    ]
    const merged = [...existing, ...added]
    this.offlineSimulated.set(merchantId, merged)
    return {
      merchant_id: merchantId,
      batch_id: batchId,
      added_count: added.length,
      total_simulated_count: merged.length,
      as_of_date: targetDate,
      is_simulated: true,
      orders: merged,
    }
  }

  async resetMcpSync(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<McpResetResult> {
    if (this.baseUrl) {
      return this.requestJson<McpResetResult>(
        `merchants/${encodeURIComponent(merchantId)}/mcp-reset`,
        {
          method: 'POST',
          headers: this.buildHeaders(false),
          signal,
        },
      )
    }

    const removed = this.offlineSimulated.get(merchantId)?.length ?? 0
    this.offlineSimulated.delete(merchantId)
    return {
      merchant_id: merchantId,
      removed_count: removed,
      total_simulated_count: 0,
      as_of_date: DEFAULT_AS_OF_DATE,
      is_simulated: false,
    }
  }

  async listSimulatedOrders(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<SimulatedOrder[]> {
    if (this.baseUrl) {
      return this.requestJson<SimulatedOrder[]>(
        `merchants/${encodeURIComponent(merchantId)}/simulated-orders`,
        {
          method: 'GET',
          headers: this.buildHeaders(false),
          signal,
        },
      )
    }
    return [...(this.offlineSimulated.get(merchantId) ?? [])]
  }

  async dispatchAlert(
    merchantId: string,
    payload: {
      channel: AlertChannel
      dedupe_key?: string
      custom_note?: string
      locale?: Locale
    },
    signal?: AbortSignal,
  ): Promise<AlertDispatchResult> {
    if (this.baseUrl) {
      return this.requestJson<AlertDispatchResult>(
        `merchants/${encodeURIComponent(merchantId)}/alerts/dispatch`,
        {
          method: 'POST',
          headers: this.buildHeaders(true),
          body: JSON.stringify(payload),
          signal,
        },
      )
    }

    const simOrders = this.offlineSimulated.get(merchantId) ?? []
    const currentAsOf =
      simOrders.length > 0
        ? simOrders.reduce(
            (maxD, item) => (item.as_of_date > maxD ? item.as_of_date : maxD),
            DEFAULT_AS_OF_DATE,
          )
        : DEFAULT_AS_OF_DATE

    const dedupeKey =
      payload.dedupe_key?.trim() ||
      `${merchantId}:${payload.channel}:${currentAsOf}`
    const scopedKey = `${merchantId}::${dedupeKey}`
    const existing = this.offlineAlerts.get(scopedKey)
    if (existing) {
      return {
        ...existing,
        status: 'SKIPPED_DUPLICATE',
        mode: 'dedupe_cache',
        deduplicated: true,
      }
    }
    const summaryText = maskOfflinePii(
      `[DOSANA Demo] Cảnh báo ${payload.channel.toUpperCase()} cho ${merchantId} (${currentAsOf}) — đã ẩn toàn bộ PII khách hàng.${payload.custom_note ? ` Ghi chú: ${payload.custom_note}` : ''}`,
    )
    const created: AlertDispatchResult = {
      dispatch_id: `ALT-MOCK-${Date.now().toString(36).toUpperCase()}`,
      merchant_id: merchantId,
      channel: payload.channel,
      dedupe_key: dedupeKey,
      status: 'SANDBOX_LOGGED',
      mode: 'sandbox',
      deduplicated: false,
      summary_text: summaryText,
      dispatched_at: new Date().toISOString(),
    }
    this.offlineAlerts.set(scopedKey, created)
    return created
  }
}
