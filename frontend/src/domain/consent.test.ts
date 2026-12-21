import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { MerchantConsent } from './types.ts'
import {
  apiDefaultForPurpose,
  parseStoredConsent,
  resolveConsentState,
} from './consent.ts'

describe('consent domain rules', () => {
  it('forces all three purposes false when API consent is REVOKED even if stored map is true', () => {
    const revoked: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'data_processing, vpbank_sharing, ai_explanation',
      status: 'REVOKED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(
      resolveConsentState(
        { data_processing: true, vpbank_sharing: true, ai_explanation: true },
        revoked,
      ),
      {
        data_processing: false,
        vpbank_sharing: false,
        ai_explanation: false,
      },
    )
  })

  it('keeps data_processing, ai_explanation, and vpbank_sharing strictly separate', () => {
    const dpOnly: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'data_processing',
      status: 'GRANTED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(resolveConsentState({}, dpOnly), {
      data_processing: true,
      vpbank_sharing: false,
      ai_explanation: false,
    })

    const aiOnly: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'ai_explanation',
      status: 'GRANTED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(resolveConsentState({}, aiOnly), {
      data_processing: false,
      vpbank_sharing: false,
      ai_explanation: true,
    })
  })

  it('allows explicit local false override over API GRANTED', () => {
    const granted: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'Chia sẻ dữ liệu hạn mức VPBank và giải thích AI',
      status: 'GRANTED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(
      resolveConsentState(
        { data_processing: false, vpbank_sharing: false, ai_explanation: false },
        granted,
      ),
      {
        data_processing: false,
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
    assert.equal(apiDefaultForPurpose(vietnameseOnly, 'data_processing'), false)

    const aiAllowed: MerchantConsent = {
      ...vietnameseOnly,
      purpose: 'Cho phép AI hỗ trợ đối soát',
    }
    assert.equal(apiDefaultForPurpose(aiAllowed, 'ai_explanation'), true)
  })

  it('handles null/PENDING consent and corrupt serialized JSON safely', () => {
    assert.equal(apiDefaultForPurpose(null, 'vpbank_sharing'), false)
    assert.equal(apiDefaultForPurpose(null, 'data_processing'), false)
    assert.equal(
      apiDefaultForPurpose(
        { representative_name: '', purpose: 'AI', status: 'PENDING', at: '' },
        'ai_explanation',
      ),
      false,
    )
    assert.deepEqual(parseStoredConsent('{not-json'), {})
    assert.deepEqual(
      parseStoredConsent(
        JSON.stringify({
          data_processing: 'true',
          vpbank_sharing: 'yes',
          ai_explanation: 1,
        }),
      ),
      {},
    )
  })

  it('fails closed in liveMode on PENDING/null API consent ignoring stale localStorage', () => {
    const pending: MerchantConsent = {
      representative_name: '',
      purpose: 'Chưa thu thập đồng ý',
      status: 'PENDING',
      at: '',
    }
    const staleStored = {
      data_processing: true,
      ai_explanation: true,
      vpbank_sharing: true,
    }
    assert.deepEqual(resolveConsentState(staleStored, pending, true), {
      data_processing: false,
      vpbank_sharing: false,
      ai_explanation: false,
    })
    assert.deepEqual(resolveConsentState(staleStored, null, true), {
      data_processing: false,
      vpbank_sharing: false,
      ai_explanation: false,
    })
  })

  it('preserves untouched API-granted purposes when stored map only overrides one key', () => {
    const apiVpbankOnly: MerchantConsent = {
      representative_name: 'Rep',
      purpose: 'Chia sẻ dòng tiền VPBank',
      status: 'GRANTED',
      at: '2026-12-01T00:00:00Z',
    }
    assert.deepEqual(
      resolveConsentState({ ai_explanation: true }, apiVpbankOnly, false),
      {
        data_processing: false,
        vpbank_sharing: true,
        ai_explanation: true,
      },
    )
  })
})
