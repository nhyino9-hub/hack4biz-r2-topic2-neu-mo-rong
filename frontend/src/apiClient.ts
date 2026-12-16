import { apiUrl } from './apiUrl.ts'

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

export type ConsentStatus = 'GRANTED' | 'PENDING' | 'REVOKED'

export interface MerchantConsent {
  representative_name: string
  purpose: string
  status: ConsentStatus
  at: string
}

export class ApiError extends Error {
  readonly status: number
  readonly url: string
  readonly detail?: string

  constructor(status: number, statusText: string, url: string, detail?: string) {
    const suffix = detail ? ` — ${detail}` : ''
    super(`Lỗi tải dữ liệu (${status} ${statusText}): ${url}${suffix}`)
    this.name = 'ApiError'
    this.status = status
    this.url = url
    this.detail = detail
  }
}

export function getApiBase(): string | undefined {
  return (import.meta as { env?: Record<string, string | undefined> }).env
    ?.VITE_API_URL
}

export function isLiveApiMode(): boolean {
  return Boolean(getApiBase()?.trim())
}

async function readErrorDetail(response: Response): Promise<string | undefined> {
  const contentType = response.headers.get('content-type')?.toLowerCase() ?? ''
  if (!contentType.includes('application/json')) return undefined
  try {
    const payload = (await response.json()) as {
      detail?: unknown
      error?: { message?: unknown }
    }
    if (typeof payload.detail === 'string' && payload.detail.trim()) {
      return payload.detail.trim()
    }
    if (typeof payload.error?.message === 'string' && payload.error.message.trim()) {
      return payload.error.message.trim()
    }
  } catch {
    // Ignore malformed error bodies
  }
  return undefined
}

export async function fetchJson<T>(
  path: string,
  signal?: AbortSignal,
  baseOverride?: string,
): Promise<T> {
  const base = baseOverride !== undefined ? baseOverride : getApiBase()
  const url = apiUrl(path, base)
  const response = await fetch(url, { signal })

  if (!response.ok) {
    const detail = await readErrorDetail(response)
    throw new ApiError(response.status, response.statusText, url, detail)
  }

  const contentType = response.headers.get('content-type')?.toLowerCase() ?? ''
  if (contentType.includes('text/html')) {
    throw new ApiError(404, 'Not Found', url)
  }
  if (response.status === 204 || (contentType && !contentType.includes('json'))) {
    throw new ApiError(response.status, 'Invalid content type', url)
  }

  try {
    return (await response.json()) as T
  } catch {
    throw new ApiError(response.status, 'Invalid JSON', url)
  }
}

export function getMerchants(signal?: AbortSignal): Promise<Merchant[]> {
  return fetchJson<Merchant[]>('merchants', signal)
}

export function getDashboard(
  merchantId: string,
  signal?: AbortSignal,
): Promise<MerchantDashboard> {
  return fetchJson<MerchantDashboard>(
    `merchants/${encodeURIComponent(merchantId)}/dashboard`,
    signal,
  )
}

export function getOrders(
  merchantId: string,
  signal?: AbortSignal,
): Promise<OrderSummary[]> {
  return fetchJson<OrderSummary[]>(
    `merchants/${encodeURIComponent(merchantId)}/orders`,
    signal,
  )
}

export function getOrder(
  orderId: string,
  signal?: AbortSignal,
): Promise<OrderDetail> {
  return fetchJson<OrderDetail>(`orders/${encodeURIComponent(orderId)}`, signal)
}

export function getAuditLogs(
  merchantId: string,
  signal?: AbortSignal,
): Promise<AuditLogEntry[]> {
  return fetchJson<AuditLogEntry[]>(
    `merchants/${encodeURIComponent(merchantId)}/audit-logs`,
    signal,
  )
}

export function getConsent(
  merchantId: string,
  signal?: AbortSignal,
): Promise<MerchantConsent> {
  return fetchJson<MerchantConsent>(
    `merchants/${encodeURIComponent(merchantId)}/consent`,
    signal,
  )
}
