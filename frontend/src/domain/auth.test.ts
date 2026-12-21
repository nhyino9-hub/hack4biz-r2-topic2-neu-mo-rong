import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  buildOfflineDemoSession,
  canAccessNav,
  canOpenOrderDetail,
  defaultNavForRole,
  hasRequiredAiConsent,
  isSessionExpired,
  parseStoredSession,
} from './auth.ts'

describe('auth domain rules', () => {
  it('restricts rm_vpbank to aggregate views and blocks SC-2/SC-3 order access', () => {
    assert.equal(canAccessNav('rm_vpbank', 'cashflow'), true)
    assert.equal(canAccessNav('rm_vpbank', 'reports'), true)
    assert.equal(canAccessNav('rm_vpbank', 'documents'), true)

    assert.equal(canAccessNav('rm_vpbank', 'orders'), false)
    assert.equal(canAccessNav('rm_vpbank', 'overview'), false)
    assert.equal(canAccessNav('rm_vpbank', 'tasks'), false)
    assert.equal(canAccessNav('rm_vpbank', 'channels'), false)
    assert.equal(canAccessNav('rm_vpbank', 'audit'), false)
    assert.equal(canOpenOrderDetail('rm_vpbank'), false)
    assert.equal(defaultNavForRole('rm_vpbank'), 'cashflow')
  })

  it('allows merchant_owner and accountant full nav and order detail access', () => {
    for (const role of ['merchant_owner', 'accountant'] as const) {
      assert.equal(canAccessNav(role, 'overview'), true)
      assert.equal(canAccessNav(role, 'orders'), true)
      assert.equal(canAccessNav(role, 'cashflow'), true)
      assert.equal(canAccessNav(role, 'channels'), true)
      assert.equal(canAccessNav(role, 'audit'), true)
      assert.equal(canOpenOrderDetail(role), true)
      assert.equal(defaultNavForRole(role), 'overview')
    }
  })

  it('requires dual consent for rm_vpbank and single ai_explanation for merchant/accountant', () => {
    assert.equal(
      hasRequiredAiConsent('merchant_owner', {
        data_processing: false,
        ai_explanation: true,
        vpbank_sharing: false,
      }),
      true,
    )
    assert.equal(
      hasRequiredAiConsent('rm_vpbank', {
        data_processing: true,
        ai_explanation: true,
        vpbank_sharing: false,
      }),
      false,
    )
    assert.equal(
      hasRequiredAiConsent('rm_vpbank', {
        data_processing: false,
        ai_explanation: true,
        vpbank_sharing: true,
      }),
      true,
    )
  })

  it('validates session expiry and parses stored session safely', () => {
    const s = buildOfflineDemoSession('sme_owner', 1_700_000_000)
    assert.equal(s.actor_role, 'merchant_owner')
    assert.equal(s.business_segment, 'sme')
    assert.equal(isSessionExpired(s, 1_700_000_100), false)
    assert.equal(isSessionExpired(s, s.expires_at), true)

    const roundTrip = parseStoredSession(JSON.stringify(s))
    assert.deepEqual(roundTrip, s)
    assert.equal(parseStoredSession('not-json'), null)
    assert.equal(parseStoredSession(JSON.stringify({ actor_role: 'admin' })), null)
  })
})
