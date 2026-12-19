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
  if (!consent) return false
  return consent[purposeKey] === true
}

export function resolveConsentState(
  _stored: StoredConsentMap,
  apiConsent: MerchantConsent | null,
): ConsentState {
  if (!apiConsent) {
    return {
      vpbank_sharing: false,
      ai_explanation: false,
    }
  }
  return {
    vpbank_sharing: apiDefaultForPurpose(apiConsent, 'vpbank_sharing'),
    ai_explanation: apiDefaultForPurpose(apiConsent, 'ai_explanation'),
  }
}
