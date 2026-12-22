import { ApiError, withNetworkErrorMessage } from '../application/errors.ts'
import type { ConsentStorage, ConsentWriter } from '../application/ports.ts'
import type {
  ConsentPurposeKey,
  ConsentState,
  ConsentWriteResponse,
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
  return `Không thể lưu trạng thái đồng ý (HTTP ${response.status}).`
}

export class HttpConsentWriter implements ConsentWriter {
  private readonly baseUrl: string
  private readonly fetchImpl: typeof fetch
  private readonly tokenProvider: () => string | null
  private readonly consentStorage?: ConsentStorage

  constructor(
    baseUrl: string = readApiBase(),
    fetchImpl: typeof fetch = globalThis.fetch.bind(globalThis),
    tokenProvider: () => string | null = () => null,
    consentStorage?: ConsentStorage,
  ) {
    this.baseUrl = baseUrl.trim()
    this.fetchImpl = withNetworkErrorMessage(fetchImpl)
    this.tokenProvider = tokenProvider
    this.consentStorage = consentStorage
  }

  isLiveMode(): boolean {
    return this.baseUrl.length > 0
  }

  async recordConsent(
    merchantId: string,
    purpose: ConsentPurposeKey,
    granted: boolean,
    representativeName: string = '',
    signal?: AbortSignal,
  ): Promise<ConsentWriteResponse> {
    if (!this.baseUrl) {
      const current = this.consentStorage?.read(merchantId) ?? {}
      const nextStored = {
        ...current,
        [purpose]: granted,
      }
      this.consentStorage?.write(merchantId, nextStored)
      const nextPurposes: ConsentState = {
        data_processing: Boolean(nextStored.data_processing),
        ai_explanation: Boolean(nextStored.ai_explanation),
        vpbank_sharing: Boolean(nextStored.vpbank_sharing),
      }
      const now = new Date().toISOString()
      return {
        merchant_id: merchantId,
        consent_id: `CNS-MOCK-${Date.now().toString(36).toUpperCase()}`,
        audit_id: `AUD-MOCK-${Date.now().toString(36).toUpperCase()}`,
        purpose,
        status: granted ? 'GRANTED' : 'REVOKED',
        representative_name: representativeName || 'Đại diện cửa hàng (Demo)',
        at: now,
        purposes: nextPurposes,
      }
    }

    const url = apiUrl(
      `merchants/${encodeURIComponent(merchantId)}/consent`,
      this.baseUrl,
    )
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    }
    const token = this.tokenProvider()
    if (token) {
      headers['X-Session-Token'] = token
    }

    const response = await this.fetchImpl(url, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        purpose,
        granted,
        representative_name: representativeName,
      }),
      signal,
    })

    if (!response.ok) {
      throw new ApiError(
        response.status,
        response.statusText,
        url,
        await readErrorDetail(response),
      )
    }

    const data = (await response.json()) as ConsentWriteResponse
    if (data.purposes && this.consentStorage) {
      this.consentStorage.write(merchantId, {
        data_processing: Boolean(data.purposes.data_processing),
        ai_explanation: Boolean(data.purposes.ai_explanation),
        vpbank_sharing: Boolean(data.purposes.vpbank_sharing),
      })
    }
    return data
  }
}
