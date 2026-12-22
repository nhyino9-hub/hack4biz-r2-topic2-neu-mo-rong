import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  buildFallbackSuggestions,
  filterSafeUiActions,
  isAnomalousOrder,
  isSafeUiAction,
  isUserGuideSuggestion,
  navIdToScreenId,
  parseOrderFilterAction,
  screenIdToNavId,
  screenLabel,
} from './assistantActions.ts'
import type { UiAction } from './types.ts'

describe('assistantActions domain rules', () => {
  it('maps nav ids and screen ids consistently', () => {
    assert.equal(navIdToScreenId('overview'), 'SC-1')
    assert.equal(navIdToScreenId('orders'), 'SC-2')
    assert.equal(navIdToScreenId('orders', 'ORD-00373'), 'SC-3')
    assert.equal(navIdToScreenId('tasks'), 'SC-4')
    assert.equal(navIdToScreenId('reports'), 'SC-5')
    assert.equal(navIdToScreenId('documents'), 'SC-6')
    assert.equal(navIdToScreenId('cashflow'), 'SC-7')
    assert.equal(navIdToScreenId('audit'), 'SC-8')

    assert.equal(screenIdToNavId('SC-2'), 'orders')
    assert.equal(screenIdToNavId('SC-3'), 'orders')
    assert.equal(screenIdToNavId('SC-5'), 'reports')
    assert.equal(screenIdToNavId('SC-8'), 'audit')
    assert.equal(screenIdToNavId('UNKNOWN'), null)
    assert.equal(screenLabel('SC-3'), 'Chi tiết đơn')
  })

  it('allows only advisory-only safe UI actions and strips forbidden params', () => {
    const safe: UiAction = {
      type: 'prefill_draft',
      label: 'Điền sẵn nháp hoàn tiền',
      params: { order_id: 'ORD-00373', draft_type: 'refund', content: 'Nháp' },
      requires_confirm: true,
    }
    const unsafeParam: UiAction = {
      type: 'prefill_draft',
      label: 'Bad',
      params: { auto_approve: true },
      requires_confirm: false,
    }

    assert.equal(isSafeUiAction(safe), true)
    assert.equal(isSafeUiAction(unsafeParam), false)
    assert.deepEqual(filterSafeUiActions([safe, unsafeParam]), [safe])
  })

  it('normalizes valid apply_filter params and ignores unknown/malformed enum values', () => {
    const parsed = parseOrderFilterAction({
      channel_code: '  shopee ',
      root_cause_code: 'cod_not_remitted',
      priority: 'p1',
      approval_status: 'pending_approval',
      only_anomalies: true,
    })

    assert.deepEqual(parsed, {
      channelCode: 'SHOPEE',
      rootCauseCode: 'COD_NOT_REMITTED',
      priority: 'P1',
      approvalStatus: 'PENDING_APPROVAL',
      onlyAnomalies: true,
    })

    const invalid = parseOrderFilterAction({
      channel_code: 'bad channel!!',
      root_cause_code: 'NOT_A_REAL_CAUSE',
      priority: 'P9',
      approval_status: 'AUTO_APPROVED',
      only_anomalies: 'maybe',
    })

    assert.deepEqual(invalid, {})
  })

  it('matches channel and rootCause case-insensitively against available merchant options', () => {
    const matched = parseOrderFilterAction(
      {
        channelCode: 'shopee',
        rootCauseCode: 'fee_overcharge',
        onlyAnomalies: 'true',
      },
      {
        channels: ['SHOPEE', 'WEB'],
        rootCauses: ['FEE_OVERCHARGE', 'NONE'],
      },
    )
    assert.deepEqual(matched, {
      channelCode: 'SHOPEE',
      rootCauseCode: 'FEE_OVERCHARGE',
      onlyAnomalies: true,
    })

    const missing = parseOrderFilterAction(
      {
        channelCode: 'TIKTOK',
        rootCauseCode: 'CHARGEBACK',
      },
      {
        channels: ['SHOPEE', 'WEB'],
        rootCauses: ['FEE_OVERCHARGE'],
      },
    )
    assert.deepEqual(missing, {})
  })

  it('excludes NONE and IN_TRANSIT from anomalous orders', () => {
    assert.equal(isAnomalousOrder({ root_cause_code: 'NONE' }), false)
    assert.equal(isAnomalousOrder({ root_cause_code: 'IN_TRANSIT' }), false)
    assert.equal(isAnomalousOrder({ root_cause_code: 'DUPLICATE_CAPTURE' }), true)
    assert.equal(isAnomalousOrder({ root_cause_code: 'COD_NOT_REMITTED' }), true)
  })

  it('builds fallback suggestions with User Guide button first alongside AI chat prompts', () => {
    const viMerchant = buildFallbackSuggestions(
      ['Có bao nhiêu giao dịch bất thường?'],
      'vi',
      'merchant_owner',
      null,
    )
    assert.equal(viMerchant[0], 'Hướng dẫn sử dụng')
    assert.equal(isUserGuideSuggestion(viMerchant[0]), true)
    assert.ok(viMerchant.length >= 4)
    assert.ok(viMerchant.slice(1).every((item) => !isUserGuideSuggestion(item)))

    const enRm = buildFallbackSuggestions(undefined, 'en', 'rm_vpbank', 'ORD-00047')
    assert.equal(enRm[0], 'User guide')
    assert.equal(isUserGuideSuggestion(enRm[0]), true)
    assert.ok(enRm.length >= 4)
    assert.ok(enRm.every((item) => !item.includes('ORD-')))
  })
})
