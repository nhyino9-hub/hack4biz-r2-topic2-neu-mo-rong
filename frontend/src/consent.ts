import type { MerchantConsent } from './apiClient.ts'

export type ConsentPurposeKey = 'vpbank_sharing' | 'ai_explanation'

export interface ConsentState {
  vpbank_sharing: boolean
  ai_explanation: boolean
}

export interface StoredConsentMap {
  vpbank_sharing?: boolean
  ai_explanation?: boolean
}

interface StorageLike {
  getItem(key: string): string | null
  setItem(key: string, value: string): void
}

function getLocalStorage(): StorageLike | null {
  const g = globalThis as {
    localStorage?: StorageLike
    window?: { localStorage?: StorageLike }
  }
  return g.window?.localStorage ?? g.localStorage ?? null
}

export function consentStorageKey(merchantId: string): string {
  return `dosana-consent-${merchantId}`
}

export function readStoredConsent(merchantId: string): StoredConsentMap {
  try {
    const raw = getLocalStorage()?.getItem(consentStorageKey(merchantId))
    if (!raw) return {}
    const parsed: unknown = JSON.parse(raw)
    if (typeof parsed !== 'object' || parsed === null) return {}
    const obj = parsed as Record<string, unknown>
    return {
      ...(typeof obj.vpbank_sharing === 'boolean'
        ? { vpbank_sharing: obj.vpbank_sharing }
        : {}),
      ...(typeof obj.ai_explanation === 'boolean'
        ? { ai_explanation: obj.ai_explanation }
        : {}),
    }
  } catch {
    return {}
  }
}

export function writeConsent(merchantId: string, state: ConsentState): void {
  try {
    getLocalStorage()?.setItem(
      consentStorageKey(merchantId),
      JSON.stringify(state),
    )
  } catch {
    // Ignore storage unavailability (e.g. private mode)
  }
}

export function apiDefaultForPurpose(
  consent: MerchantConsent | null,
  purposeKey: ConsentPurposeKey,
): boolean {
  if (!consent || consent.status !== 'GRANTED') return false
  const raw = typeof consent.purpose === 'string' ? consent.purpose : ''
  const text = raw.toLocaleLowerCase('vi-VN')
  if (purposeKey === 'vpbank_sharing') {
    return (
      text.includes('vpbank') ||
      text.includes('hạn mức') ||
      text.includes('tín dụng') ||
      text.includes('cho vay') ||
      text.includes('ngân sách') ||
      text.includes('ngân hàng') ||
      text.includes('dòng tiền')
    )
  }
  return (
    /(^|[^\p{L}\p{N}_])AI($|[^\p{L}\p{N}_])/u.test(raw) ||
    text.includes('giải thích') ||
    text.includes('trí tuệ nhân tạo')
  )
}

export function resolveConsent(
  merchantId: string,
  apiConsent: MerchantConsent | null,
): ConsentState {
  if (apiConsent?.status === 'REVOKED') {
    return {
      vpbank_sharing: false,
      ai_explanation: false,
    }
  }
  const stored = readStoredConsent(merchantId)
  return {
    vpbank_sharing:
      stored.vpbank_sharing ??
      apiDefaultForPurpose(apiConsent, 'vpbank_sharing'),
    ai_explanation:
      stored.ai_explanation ??
      apiDefaultForPurpose(apiConsent, 'ai_explanation'),
  }
}
