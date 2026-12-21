import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { MerchantConsent } from './types.ts'
import {
  apiDefaultForPurpose,
  parseStoredConsent,
  resolveConsentState,
} from './consent.ts'

const baseConsent: MerchantConsent = {
  merchant_id: 'MCH-018',
  vpbank_sharing: true,
  ai_explanation: true,
  updated_at: '2026-12-17T10:20:00+07:00',
  updated_by: 'owner_01',
}

describe('consent domain rules', () => {
  it('returns both purposes true when API consent grants both', () => {
    assert.deepEqual(resolveConsentState({}, baseConsent), {
      vpbank_sharing: true,
      ai_explanation: true,
    })
    assert.equal(apiDefaultForPurpose(baseConsent, 'vpbank_sharing'), true)
    assert.equal(apiDefaultForPurpose(baseConsent, 'ai_explanation'), true)
  })

  it('returns API booleans exactly when one purpose is false', () => {
    const onlyVpbank: MerchantConsent = {
      ...baseConsent,
      ai_explanation: false,
    }
    assert.deepEqual(resolveConsentState({}, onlyVpbank), {
      vpbank_sharing: true,
      ai_explanation: false,
    })
    assert.equal(apiDefaultForPurpose(onlyVpbank, 'vpbank_sharing'), true)
    assert.equal(apiDefaultForPurpose(onlyVpbank, 'ai_explanation'), false)
  })

  it('fails closed when API consent is null', () => {
    assert.deepEqual(
      resolveConsentState({ vpbank_sharing: true, ai_explanation: true }, null),
      {
        vpbank_sharing: false,
        ai_explanation: false,
      },
    )
    assert.equal(apiDefaultForPurpose(null, 'vpbank_sharing'), false)
    assert.equal(apiDefaultForPurpose(null, 'ai_explanation'), false)
  })

  it('never lets stored map override API consent', () => {
    const denied: MerchantConsent = {
      ...baseConsent,
      vpbank_sharing: false,
      ai_explanation: false,
    }
    assert.deepEqual(
      resolveConsentState({ vpbank_sharing: true, ai_explanation: true }, denied),
      {
        vpbank_sharing: false,
        ai_explanation: false,
      },
    )
    assert.deepEqual(
      resolveConsentState({ vpbank_sharing: false, ai_explanation: false }, baseConsent),
      {
        vpbank_sharing: true,
        ai_explanation: true,
      },
    )
  })

  it('parses stored consent and corrupt serialized JSON safely', () => {
    assert.deepEqual(parseStoredConsent('{not-json'), {})
    assert.deepEqual(
      parseStoredConsent(JSON.stringify({ vpbank_sharing: 'yes', ai_explanation: 1 })),
      {},
    )
    assert.deepEqual(
      parseStoredConsent(JSON.stringify({ vpbank_sharing: true, ai_explanation: false })),
      { vpbank_sharing: true, ai_explanation: false },
    )
  })
})
