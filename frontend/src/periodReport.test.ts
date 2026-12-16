import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { OrderSummary } from './apiClient.ts'
import { summarizePeriodOpenIssues } from './periodReport.ts'

function ord(overrides: Partial<OrderSummary> = {}): OrderSummary {
  return {
    order_id: 'ORD-1',
    channel_code: 'WEB',
    order_time: '2026-11-15T10:00:00+07:00',
    customer_payable_vnd: 500_000,
    root_cause_code: 'COD_NOT_REMITTED',
    priority: 'P2',
    open_exposure_vnd: 500_000,
    approval_level: 1,
    approval_status: 'PROPOSED',
    ...overrides,
  }
}

describe('summarizePeriodOpenIssues', () => {
  it('places overpaid root causes ahead of larger underpaid ones, includes zero-exposure exceptions, and excludes resolved/IN_TRANSIT', () => {
    const res = summarizePeriodOpenIssues([
      ord({ order_id: 'O-BIG', root_cause_code: 'COD_NOT_REMITTED', open_exposure_vnd: 2_000_000 }),
      ord({ order_id: 'O-DUP', root_cause_code: 'DUPLICATE_CAPTURE', open_exposure_vnd: -100_000, approval_level: 2 }),
      ord({ order_id: 'O-ACC', root_cause_code: 'FEE_NOT_ACCRUED', open_exposure_vnd: 0, approval_level: 2 }),
      ord({ order_id: 'O-DONE', root_cause_code: 'COD_NOT_REMITTED', open_exposure_vnd: 900_000, approval_status: 'APPROVED' }),
      ord({ order_id: 'O-IT', root_cause_code: 'IN_TRANSIT', open_exposure_vnd: 0, approval_level: 0, approval_status: 'NONE' }),
    ])

    assert.equal(res.openOrders.length, 3)
    assert.equal(res.overpaidOpenVnd, 100_000)
    assert.equal(res.underpaidOpenVnd, 2_000_000)
    assert.equal(res.totalOpenAbsVnd, 2_100_000)
    assert.deepEqual(
      res.openIssuesByRootCause.map((g) => g.code),
      ['DUPLICATE_CAPTURE', 'COD_NOT_REMITTED', 'FEE_NOT_ACCRUED'],
    )
  })
})
