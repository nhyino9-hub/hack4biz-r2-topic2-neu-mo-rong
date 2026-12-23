import { ApiError, withNetworkErrorMessage } from '../application/errors.ts'
import type { RevenueRepository } from '../application/ports.ts'
import type {
  AuditLogEntry,
  Merchant,
  MerchantChannelAdvisory,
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

const DEFAULT_CACHE_TTL_MS = 30_000

interface CacheEntry<T> {
  readonly data: T
  readonly expiresAt: number
}

export interface HttpRevenueRepositoryOptions {
  readonly ttlMs?: number
  readonly now?: () => number
}

function createAbortError(signal?: AbortSignal): Error {
  const reason = signal?.reason
  if (reason instanceof Error && reason.name === 'AbortError') {
    return reason
  }
  const err = new Error('The operation was aborted.')
  err.name = 'AbortError'
  return err
}

function withAbortSignal<T>(
  promise: Promise<T>,
  signal?: AbortSignal,
): Promise<T> {
  if (!signal) return promise
  if (signal.aborted) {
    return Promise.reject(createAbortError(signal))
  }
  return new Promise<T>((resolve, reject) => {
    const onAbort = () => {
      reject(createAbortError(signal))
    }
    signal.addEventListener('abort', onAbort, { once: true })
    promise.then(
      (value) => {
        signal.removeEventListener('abort', onAbort)
        resolve(value)
      },
      (err: unknown) => {
        signal.removeEventListener('abort', onAbort)
        reject(err)
      },
    )
  })
}

export class HttpRevenueRepository implements RevenueRepository {
  private readonly baseUrl?: string
  private readonly fetchImpl: typeof fetch
  private readonly tokenProvider?: () => string | null
  private readonly ttlMs: number
  private readonly now: () => number
  private readonly cache = new Map<string, CacheEntry<unknown>>()
  private readonly inFlight = new Map<string, Promise<unknown>>()
  private cacheGeneration = 0

  constructor(
    baseUrl?: string,
    fetchImpl: typeof fetch = fetch,
    tokenProvider?: () => string | null,
    options?: HttpRevenueRepositoryOptions,
  ) {
    this.baseUrl = baseUrl
    this.fetchImpl = withNetworkErrorMessage(fetchImpl)
    this.tokenProvider = tokenProvider
    this.ttlMs = options?.ttlMs ?? DEFAULT_CACHE_TTL_MS
    this.now = options?.now ?? (() => Date.now())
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

  clearCache(): void {
    this.cacheGeneration += 1
    this.cache.clear()
    this.inFlight.clear()
  }

  private getCachedJson<T>(path: string, signal?: AbortSignal): Promise<T> {
    const base = this.resolveBase()
    const token = this.resolveToken()
    const trimmedBase = base?.trim()
    if (!trimmedBase) {
      return fetchJson<T>(path, signal, base, this.fetchImpl, token)
    }
    if (signal?.aborted) {
      return Promise.reject(createAbortError(signal))
    }

    const key = JSON.stringify([trimmedBase, token ?? '', path])
    const cached = this.cache.get(key)
    if (cached) {
      if (this.now() < cached.expiresAt) {
        return Promise.resolve(cached.data as T)
      }
      this.cache.delete(key)
    }

    const existing = this.inFlight.get(key)
    if (existing) {
      return withAbortSignal(existing as Promise<T>, signal)
    }

    const gen = this.cacheGeneration
    const shared = fetchJson<T>(path, undefined, base, this.fetchImpl, token)
      .then((data) => {
        if (this.cacheGeneration === gen) {
          this.cache.set(key, {
            data,
            expiresAt: this.now() + this.ttlMs,
          })
        }
        return data
      })
      .finally(() => {
        if (this.inFlight.get(key) === shared) {
          this.inFlight.delete(key)
        }
      })

    shared.catch(() => {})
    this.inFlight.set(key, shared)
    return withAbortSignal(shared, signal)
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
    return this.getCachedJson<MerchantDashboard>(
      `merchants/${encodeURIComponent(merchantId)}/dashboard`,
      signal,
    )
  }

  getChannelAdvisory(
    merchantId: string,
    signal?: AbortSignal,
  ): Promise<MerchantChannelAdvisory> {
    return this.getCachedJson<MerchantChannelAdvisory>(
      `merchants/${encodeURIComponent(merchantId)}/channel-advisory`,
      signal,
    )
  }

  getOrders(merchantId: string, signal?: AbortSignal): Promise<OrderSummary[]> {
    return this.getCachedJson<OrderSummary[]>(
      `merchants/${encodeURIComponent(merchantId)}/orders`,
      signal,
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
