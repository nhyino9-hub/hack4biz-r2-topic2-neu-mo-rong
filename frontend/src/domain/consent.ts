import type {
  ConsentPurposeKey,
  ConsentState,
  MerchantConsent,
  StoredConsentMap,
} from './types.ts'

export function consentStorageKey(merchantId: string): string {
  return `dosana-consent-${merchantId}`
}

export function parseStoredConsent(raw: string | null): StoredConsentMap {
  if (!raw) return {}
  try {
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

export function resolveConsentState(
  stored: StoredConsentMap,
  apiConsent: MerchantConsent | null,
): ConsentState {
  if (apiConsent?.status === 'REVOKED') {
    return {
      vpbank_sharing: false,
      ai_explanation: false,
    }
  }
  return {
    vpbank_sharing:
      stored.vpbank_sharing ??
      apiDefaultForPurpose(apiConsent, 'vpbank_sharing'),
    ai_explanation:
      stored.ai_explanation ??
      apiDefaultForPurpose(apiConsent, 'ai_explanation'),
  }
}
