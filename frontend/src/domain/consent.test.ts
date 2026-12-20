import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { MerchantConsent } from './types.ts'
import {
  apiDefaultForPurpose,
  parseStoredConsent,
  resolveConsentState,
} from './consent.ts'

describe('consent domain rules', () => {
  it('forces both purposes false when API consent is REVOKED even if stored map is true', () => {
    const revoked: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'Chia sẻ VPBank và AI giải thích',
      status: 'REVOKED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(
      resolveConsentState({ vpbank_sharing: true, ai_explanation: true }, revoked),
      {
        vpbank_sharing: false,
        ai_explanation: false,
      },
    )
  })

  it('allows explicit local false override over API GRANTED', () => {
    const granted: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'Chia sẻ dữ liệu hạn mức VPBank và giải thích AI',
      status: 'GRANTED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(
      resolveConsentState({ vpbank_sharing: false, ai_explanation: false }, granted),
      {
        vpbank_sharing: false,
        ai_explanation: false,
      },
    )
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

  it('handles null/PENDING consent and corrupt serialized JSON safely', () => {
    assert.equal(apiDefaultForPurpose(null, 'vpbank_sharing'), false)
    assert.equal(
      apiDefaultForPurpose(
        { representative_name: '', purpose: 'AI', status: 'PENDING', at: '' },
        'ai_explanation',
      ),
      false,
    )
    assert.deepEqual(parseStoredConsent('{not-json'), {})
    assert.deepEqual(
      parseStoredConsent(JSON.stringify({ vpbank_sharing: 'yes', ai_explanation: 1 })),
      {},
    )
  })
})
