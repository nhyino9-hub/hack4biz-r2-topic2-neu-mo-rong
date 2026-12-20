import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  filterSafeUiActions,
  isSafeUiAction,
  navIdToScreenId,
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

    assert.equal(screenIdToNavId('SC-2'), 'orders')
    assert.equal(screenIdToNavId('SC-3'), 'orders')
    assert.equal(screenIdToNavId('SC-5'), 'reports')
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
})
