import type { ConsultRequestStore } from '../application/ports.ts'
import type { ConsultRequest, ConsultStatus } from '../domain/types.ts'
import { defaultBrowserStorage, type StorageLike } from './browserConsentStorage.ts'

const key = (merchantId: string) => `dosana:consult:${merchantId}`

/** shortcut: yêu cầu tư vấn chỉ lưu trên trình duyệt (BRD: liên hệ là mô phỏng); thay bằng API khi Backend có. */
export class BrowserConsultRequestStore implements ConsultRequestStore {
  private readonly storageProvider: () => StorageLike | null

  constructor(storageProvider: () => StorageLike | null = defaultBrowserStorage) {
    this.storageProvider = storageProvider
  }

  get(merchantId: string): ConsultRequest | null {
    try {
      const raw = this.storageProvider()?.getItem(key(merchantId))
      return raw ? (JSON.parse(raw) as ConsultRequest) : null
    } catch {
      return null
    }
  }

  advance(merchantId: string, status: ConsultStatus, actor: string): ConsultRequest {
    const at = new Date().toISOString()
    const prev = this.get(merchantId)
    const next: ConsultRequest = {
      merchant_id: merchantId,
      status,
      requested_by: prev?.requested_by ?? actor,
      history: [...(prev?.history ?? []), { status, actor, at }],
    }
    this.storageProvider()?.setItem(key(merchantId), JSON.stringify(next))
    return next
  }
}
