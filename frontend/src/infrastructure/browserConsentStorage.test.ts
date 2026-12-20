import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { consentStorageKey } from '../domain/consent.ts'
import type { MerchantConsent } from '../domain/types.ts'
import { BrowserConsentStorage } from './browserConsentStorage.ts'

describe('BrowserConsentStorage', () => {
  it('reads, writes, and resolves consent against an injected storage backend', () => {
    const map = new Map<string, string>()
    const storage = new BrowserConsentStorage(() => ({
      getItem: (k) => (map.has(k) ? map.get(k)! : null),
      setItem: (k, v) => {
        map.set(k, v)
      },
    }))

    storage.write('MCH-1', {
      data_processing: true,
      vpbank_sharing: true,
      ai_explanation: true,
    })
    assert.deepEqual(storage.read('MCH-1'), {
      data_processing: true,
      vpbank_sharing: true,
      ai_explanation: true,
    })

    const revoked: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'VPBank AI',
      status: 'REVOKED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(storage.resolve('MCH-1', revoked), {
      data_processing: false,
      vpbank_sharing: false,
      ai_explanation: false,
    })

    map.set(consentStorageKey('MCH-BAD'), '{invalid-json')
    assert.deepEqual(storage.read('MCH-BAD'), {})
  })
})
