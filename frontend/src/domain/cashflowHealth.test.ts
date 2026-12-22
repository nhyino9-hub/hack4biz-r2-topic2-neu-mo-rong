import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { DashboardChannelSummary, OrderSummary } from './types.ts'
import { computeCashflowHealth } from './cashflowHealth.ts'

function ch(overrides: Partial<DashboardChannelSummary> = {}): DashboardChannelSummary {
  return {
    channel_code: 'WEB',
    orders: 100,
    match_rate: 0.98,
    matched_vnd: 9_800_000,
    gross_vnd: 10_000_000,
    deductions_vnd: 100_000,
    effective_fee_rate: 0.01,
    avg_settlement_days: 2,
    open_discrepancies: 1,
    open_exposure_vnd: 100_000,
    ...overrides,
  }
}

function ord(overrides: Partial<OrderSummary> = {}): OrderSummary {
  return {
    order_id: 'ORD-1',
    channel_code: 'WEB',
    order_time: '2026-11-15T10:00:00+07:00',
    customer_payable_vnd: 1_000_000,
    root_cause_code: 'SETTLEMENT_LATE',
    priority: 'P2',
    open_exposure_vnd: 100_000,
    approval_level: 1,
    approval_status: 'PROPOSED',
    ...overrides,
  }
}

describe('computeCashflowHealth', () => {
  it('subtracts CS5 in-transit revenue from CS2 numerator so in-transit never masks overdue losses', () => {
    const res = computeCashflowHealth(
      [ch({ gross_vnd: 10_000_000, open_exposure_vnd: 1_000_000, open_discrepancies: 1 })],
      [
        ord({ order_id: 'ORD-LATE', open_exposure_vnd: 1_000_000 }),
        ord({
          order_id: 'ORD-IT',
          root_cause_code: 'IN_TRANSIT',
          customer_payable_vnd: 2_000_000,
          open_exposure_vnd: 0,
          approval_level: 0,
          approval_status: 'NONE',
        }),
      ],
    )
    assert.equal(res.cs2ExpectedVnd, 8_000_000)
    assert.equal(res.cs2NumeratorVnd, 7_000_000)
    assert.equal(res.cs2Ratio, 7 / 8)
    assert.equal(res.cs2Level, 'action')
    assert.equal(res.overallLevel, 'action')
  })

  it('does not promote insufficient CS2 to stable when all revenue is in-transit', () => {
    const res = computeCashflowHealth(
      [ch({ orders: 1, gross_vnd: 1_000_000, open_discrepancies: 0, open_exposure_vnd: 0 })],
      [
        ord({
          order_id: 'ORD-IT',
          root_cause_code: 'IN_TRANSIT',
          customer_payable_vnd: 1_000_000,
          open_exposure_vnd: 0,
          approval_level: 0,
          approval_status: 'NONE',
        }),
      ],
    )
    assert.equal(res.cs2Ratio, null)
    assert.equal(res.cs2Level, 'insufficient')
    assert.equal(res.overallLevel, 'insufficient')
  })

  it('excludes APPROVED/REJECTED overpaid orders from CS3a and reconstructs positive CS3b exposure from signed backend channel sum', () => {
    const resolvedOverpaid = ord({
      order_id: 'ORD-DUP-DONE',
      root_cause_code: 'DUPLICATE_CAPTURE',
      open_exposure_vnd: -500_000,
      approval_status: 'APPROVED',
    })
    const openOverpaid = ord({
      order_id: 'ORD-DUP-OPEN',
      root_cause_code: 'DUPLICATE_CAPTURE',
      open_exposure_vnd: -500_000,
      approval_status: 'PROPOSED',
    })
    const openUnderpaid = ord({
      order_id: 'ORD-LATE',
      open_exposure_vnd: 300_000,
      approval_status: 'PROPOSED',
    })
    const res = computeCashflowHealth(
      [ch({ orders: 100, gross_vnd: 10_000_000, open_discrepancies: 2, open_exposure_vnd: -200_000 })],
      [resolvedOverpaid, openOverpaid, openUnderpaid],
    )
    assert.equal(res.overpaidOrders.length, 1)
    assert.equal(res.overpaidVnd, 500_000)
    assert.equal(res.cs3bExposureVnd, 300_000)
    assert.equal(res.cs3aLevel, 'action')
    assert.equal(res.overallLevel, 'action')
  })

  it('checks CS2 and CS3b exact threshold boundaries', () => {
    const exactStable = computeCashflowHealth(
      [ch({ orders: 100, gross_vnd: 10_000_000, open_discrepancies: 2, open_exposure_vnd: 200_000 })],
      [ord({ open_exposure_vnd: 200_000 })],
    )
    assert.equal(exactStable.cs2Ratio, 0.98)
    assert.equal(exactStable.cs2Level, 'stable')
    assert.equal(exactStable.cs3bRatio, 0.02)
    assert.equal(exactStable.cs3bLevel, 'stable')
    assert.equal(exactStable.overallLevel, 'stable')

    const watch = computeCashflowHealth(
      [ch({ orders: 100, gross_vnd: 10_000_000, open_discrepancies: 5, open_exposure_vnd: 500_000 })],
      [ord({ open_exposure_vnd: 500_000 })],
    )
    assert.equal(watch.cs2Level, 'watch')
    assert.equal(watch.cs3bLevel, 'watch')
    assert.equal(watch.overallLevel, 'watch')
  })

  it('computes cs1MatchedVnd as the sum of matched_vnd rather than gross_vnd * match_rate', () => {
    const res = computeCashflowHealth(
      [
        ch({
          channel_code: 'WEB',
          orders: 2,
          match_rate: 0.5,
          matched_vnd: 100_000,
          gross_vnd: 1_000_000,
          open_discrepancies: 1,
          open_exposure_vnd: 900_000,
        }),
        ch({
          channel_code: 'POS',
          orders: 4,
          match_rate: 0.75,
          matched_vnd: 420_000,
          gross_vnd: 500_000,
          open_discrepancies: 1,
          open_exposure_vnd: 80_000,
        }),
      ],
      [],
    )
    assert.equal(res.cs1MatchedVnd, 520_000)
  })
})
