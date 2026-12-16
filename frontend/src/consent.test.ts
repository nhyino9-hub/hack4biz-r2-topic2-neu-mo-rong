import assert from 'node:assert/strict'
import { afterEach, beforeEach, describe, it } from 'node:test'
import type { MerchantConsent } from './apiClient.ts'
import {
  apiDefaultForPurpose,
  consentStorageKey,
  readStoredConsent,
  resolveConsent,
  writeConsent,
} from './consent.ts'

const store = new Map<string, string>()

const mockWindow = {
  localStorage: {
    getItem(key: string) {
      return store.has(key) ? store.get(key)! : null
    },
    setItem(key: string, value: string) {
      store.set(key, value)
    },
    removeItem(key: string) {
      store.delete(key)
    },
    clear() {
      store.clear()
    },
  },
}

const originalWindow = (globalThis as { window?: unknown }).window

beforeEach(() => {
  store.clear()
  ;(globalThis as { window?: unknown }).window = mockWindow
})

afterEach(() => {
  ;(globalThis as { window?: unknown }).window = originalWindow
})

describe('consent resolution and storage', () => {
  it('forces both purposes false when API consent is REVOKED even if localStorage is true', () => {
    writeConsent('MCH-1', { vpbank_sharing: true, ai_explanation: true })
    const revoked: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'Chia sẻ VPBank và AI giải thích',
      status: 'REVOKED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(resolveConsent('MCH-1', revoked), {
      vpbank_sharing: false,
      ai_explanation: false,
    })
  })

  it('allows explicit local false override over API GRANTED', () => {
    writeConsent('MCH-2', { vpbank_sharing: false, ai_explanation: false })
    const granted: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'Chia sẻ dữ liệu hạn mức VPBank và giải thích AI',
      status: 'GRANTED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(resolveConsent('MCH-2', granted), {
      vpbank_sharing: false,
      ai_explanation: false,
    })
  })

  it('does not falsely match Vietnamese words "ai" or "đai" for ai_explanation', () => {
    const vietnameseOnly: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'Không chia sẻ cho ai ngoài hạn mức VPBank; bán đai lưng',
      status: 'GRANTED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.equal(apiDefaultForPurpose(vietnameseOnly, 'vpbank_sharing'), true)
    assert.equal(apiDefaultForPurpose(vietnameseOnly, 'ai_explanation'), false)

    const aiAllowed: MerchantConsent = {
      ...vietnameseOnly,
      purpose: 'Cho phép AI hỗ trợ đối soát',
    }
    assert.equal(apiDefaultForPurpose(aiAllowed, 'ai_explanation'), true)
  })

  it('handles null/PENDING consent and corrupt localStorage safely', () => {
    assert.equal(apiDefaultForPurpose(null, 'vpbank_sharing'), false)
    assert.equal(
      apiDefaultForPurpose(
        { representative_name: '', purpose: 'AI', status: 'PENDING', at: '' },
        'ai_explanation',
      ),
      false,
    )
    store.set(consentStorageKey('MCH-BAD'), '{not-json')
    assert.deepEqual(readStoredConsent('MCH-BAD'), {})
    store.set(
      consentStorageKey('MCH-TYPE'),
      JSON.stringify({ vpbank_sharing: 'yes', ai_explanation: 1 }),
    )
    assert.deepEqual(readStoredConsent('MCH-TYPE'), {})
  })
})
