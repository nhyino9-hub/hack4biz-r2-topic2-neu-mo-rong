import { ApiError, withNetworkErrorMessage } from '../application/errors.ts'
import type { AiAdvisorService } from '../application/ports.ts'
import type {
  DraftOption,
  DraftType,
  Locale,
  OrderDetail,
  OrderExplanation,
  VpbankSuggestionData,
} from '../domain/types.ts'
import { apiUrl } from './apiUrl.ts'
import { MockAiAdvisorService } from './mockAiAdvisorService.ts'

function readApiBase(): string {
  const env = (import.meta as ImportMeta & { env?: Record<string, string | undefined> }).env
  return (env?.VITE_API_URL ?? '').trim()
}

interface BackendExplainResponse {
  what_happened: string
  why: string
  next_step: string
  confidence?: 'high' | 'medium' | 'low'
  hypotheses?: OrderExplanation['hypotheses']
  model?: string
  fallback_used?: boolean
}

interface BackendDraftResponse {
  draft_type: DraftType
  content: string
}

export class HttpAiAdvisorService implements AiAdvisorService {
  readonly inTransitLockReason: string
  private readonly baseUrl: string
  private readonly fetchImpl: typeof fetch
  private readonly fallback: MockAiAdvisorService
  private readonly tokenProvider?: () => string | null

  constructor(
    baseUrl: string = readApiBase(),
    fetchImpl: typeof fetch = globalThis.fetch.bind(globalThis),
    fallback: MockAiAdvisorService = new MockAiAdvisorService(),
    tokenProvider?: () => string | null,
  ) {
    this.baseUrl = baseUrl.trim()
    this.fetchImpl = withNetworkErrorMessage(fetchImpl)
    this.fallback = fallback
    this.inTransitLockReason = fallback.inTransitLockReason
    this.tokenProvider = tokenProvider
  }

  private buildHeaders(): Record<string, string> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    }
    const token = this.tokenProvider?.()
    if (token) {
      headers['X-Session-Token'] = token
    }
    return headers
  }

  getDraftOptions(order: OrderDetail): DraftOption[] {
    return this.fallback.getDraftOptions(order)
  }

  async explainOrder(
    order: OrderDetail,
    signal?: AbortSignal,
    locale: Locale = 'vi',
  ): Promise<OrderExplanation> {
    if (!this.baseUrl) {
      return this.fallback.explainOrder(order, signal)
    }

    const url = apiUrl(
      `orders/${encodeURIComponent(order.order_id)}/explain`,
      this.baseUrl,
    )
    const response = await this.fetchImpl(url, {
      method: 'POST',
      headers: this.buildHeaders(),
      body: JSON.stringify({
        consent_ai_granted: true,
        consent_granted: true,
        consent_status: 'GRANTED',
        locale,
      }),
      signal,
    })

    if (!response.ok) {
      const detail = await readErrorDetail(response)
      throw new ApiError(response.status, response.statusText, url, detail)
    }

    const data = (await response.json()) as BackendExplainResponse
    return {
      whatHappened: data.what_happened,
      why: data.why,
      nextStep: data.next_step,
      confidence: data.confidence,
      hypotheses: data.hypotheses,
      model: data.model,
      fallbackUsed: data.fallback_used,
    }
  }

  async generateOrderDraft(
    order: OrderDetail,
    draftType: DraftType,
    signal?: AbortSignal,
    locale: Locale = 'vi',
  ): Promise<string> {
    if (!this.baseUrl) {
      return this.fallback.generateOrderDraft(order, draftType, signal)
    }

    const url = apiUrl(
      `orders/${encodeURIComponent(order.order_id)}/draft`,
      this.baseUrl,
    )
    const response = await this.fetchImpl(url, {
      method: 'POST',
      headers: this.buildHeaders(),
      body: JSON.stringify({
        draft_type: draftType,
        consent_ai_granted: true,
        consent_granted: true,
        consent_status: 'GRANTED',
        locale,
      }),
      signal,
    })

    if (!response.ok) {
      const detail = await readErrorDetail(response)
      throw new ApiError(response.status, response.statusText, url, detail)
    }

    const data = (await response.json()) as BackendDraftResponse
    return data.content
  }

  getVpbankSuggestion(
    order: OrderDetail,
    locale: Locale = 'vi',
  ): VpbankSuggestionData | null {
    return this.fallback.getVpbankSuggestion(order, locale)
  }
}

async function readErrorDetail(response: Response): Promise<string> {
  try {
    const parsed = (await response.json()) as { detail?: unknown }
    if (typeof parsed.detail === 'string' && parsed.detail.trim()) {
      return parsed.detail
    }
  } catch {
    // ignore JSON parse errors
  }
  return `Không thể gọi dịch vụ AI (HTTP ${response.status}).`
}
