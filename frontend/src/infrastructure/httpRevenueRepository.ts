import { ApiError, withNetworkErrorMessage } from '../application/errors.ts'
import type { RevenueRepository } from '../application/ports.ts'
import type {
  AuditLogEntry,
  Merchant,
  MerchantConsent,
  MerchantDashboard,
  OrderDetail,
  OrderSummary,
} from '../domain/types.ts'
import { apiUrl } from './apiUrl.ts'

export function getEnvApiBase(): string | undefined {
  return (import.meta as { env?: Record<string, string | undefined> }).env
    ?.VITE_API_URL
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
    if (
      typeof payload.error?.message === 'string' &&
      payload.error.message.trim()
    ) {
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
  fetchImpl: typeof fetch = fetch,
  sessionToken?: string | null,
): Promise<T> {
  const base = baseOverride !== undefined ? baseOverride : getEnvApiBase()
  const url = apiUrl(path, base)
  const headers: Record<string, string> | undefined =
    base?.trim() && sessionToken
      ? { 'X-Session-Token': sessionToken }
      : undefined
  const response = await fetchImpl(
    url,
    headers ? { signal, headers } : { signal },
  )

  if (!response.ok) {
    const detail = await readErrorDetail(response)
    throw new ApiError(response.status, response.statusText, url, detail)
  }

  const contentType = response.headers.get('content-type')?.toLowerCase() ?? ''
  if (contentType.includes('text/html')) {
    throw new ApiError(404, 'Not Found', url)
  }
  if (
    response.status === 204 ||
    (contentType && !contentType.includes('json'))
  ) {
    throw new ApiError(response.status, 'Invalid content type', url)
  }

  try {
    return (await response.json()) as T
  } catch {
    throw new ApiError(response.status, 'Invalid JSON', url)
  }
}

export class HttpRevenueRepository implements RevenueRepository {
  private readonly baseUrl?: string
  private readonly fetchImpl: typeof fetch
  private readonly tokenProvider?: () => string | null

  constructor(
    baseUrl?: string,
    fetchImpl: typeof fetch = fetch,
    tokenProvider?: () => string | null,
  ) {
    this.baseUrl = baseUrl
    this.fetchImpl = withNetworkErrorMessage(fetchImpl)
    this.tokenProvider = tokenProvider
  }

  private resolveBase(): string | undefined {
    return this.baseUrl !== undefined ? this.baseUrl : getEnvApiBase()
  }

  private resolveToken(): string | null {
    return this.tokenProvider ? this.tokenProvider() : null
  }

  isLiveMode(): boolean {
    return Boolean(this.resolveBase()?.trim())
  }

  getMerchants(signal?: AbortSignal): Promise<Merchant[]> {
    return fetchJson<Merchant[]>(
      'merchants',
      signal,
      this.resolveBase(),
      this.fetchImpl,
      this.resolveToken(),
    )
  }

  getDashboard(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<MerchantDashboard> {
    return fetchJson<MerchantDashboard>(
      `merchants/${encodeURIComponent(merchantId)}/dashboard`,
      signal,
      this.resolveBase(),
      this.fetchImpl,
      this.resolveToken(),
    )
  }

  getOrders(merchantId: string, signal?: AbortSignal): Promise<OrderSummary[]> {
    return fetchJson<OrderSummary[]>(
      `merchants/${encodeURIComponent(merchantId)}/orders`,
      signal,
      this.resolveBase(),
      this.fetchImpl,
      this.resolveToken(),
    )
  }

  getOrder(orderId: string, signal?: AbortSignal): Promise<OrderDetail> {
    return fetchJson<OrderDetail>(
      `orders/${encodeURIComponent(orderId)}`,
      signal,
      this.resolveBase(),
      this.fetchImpl,
      this.resolveToken(),
    )
  }

  getAuditLogs(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<AuditLogEntry[]> {
    return fetchJson<AuditLogEntry[]>(
      `merchants/${encodeURIComponent(merchantId)}/audit-logs`,
      signal,
      this.resolveBase(),
      this.fetchImpl,
      this.resolveToken(),
    )
  }

  getConsent(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<MerchantConsent> {
    return fetchJson<MerchantConsent>(
      `merchants/${encodeURIComponent(merchantId)}/consent`,
      signal,
      this.resolveBase(),
      this.fetchImpl,
      this.resolveToken(),
    )
  }
}
