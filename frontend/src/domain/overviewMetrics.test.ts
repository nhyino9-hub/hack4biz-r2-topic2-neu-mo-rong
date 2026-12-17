import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { OrderSummary } from './types.ts'
import {
  buildWeeklyCashflow,
  getIsoWeekInfo,
  getIsoWeekMondayUtc,
  getSortedOpenOrders,
  isActionNeededOrder,
  parseOrderDateUtc,
} from './overviewMetrics.ts'

function ord(overrides: Partial<OrderSummary> = {}): OrderSummary {
  return {
    order_id: 'ORD-1',
    channel_code: 'WEB',
    order_time: '2026-11-30T10:00:00+07:00',
    customer_payable_vnd: 500_000,
    root_cause_code: 'NONE',
    priority: 'NONE',
    open_exposure_vnd: 0,
    approval_level: 0,
    approval_status: 'NONE',
    ...overrides,
  }
}

describe('overviewMetrics', () => {
  it('includes zero-exposure accounting exceptions with approval_level > 0 and sorts overpaid first', () => {
    const zeroExpException = ord({
      order_id: 'ORD-ACC',
      root_cause_code: 'FEE_NOT_ACCRUED',
      open_exposure_vnd: 0,
      approval_level: 2,
      approval_status: 'PROPOSED',
    })
    const approved = ord({
      order_id: 'ORD-DONE',
      root_cause_code: 'COD_NOT_REMITTED',
      open_exposure_vnd: 900_000,
      approval_level: 1,
      approval_status: 'APPROVED',
    })
    const overpaid = ord({
      order_id: 'ORD-OVER',
      root_cause_code: 'DUPLICATE_CAPTURE',
      open_exposure_vnd: -100_000,
      approval_level: 2,
      approval_status: 'PROPOSED',
    })
    const underpaid = ord({
      order_id: 'ORD-UNDER',
      root_cause_code: 'COD_NOT_REMITTED',
      open_exposure_vnd: 400_000,
      approval_level: 1,
      approval_status: 'PROPOSED',
    })
    const inTransit = ord({
      order_id: 'ORD-IT',
      root_cause_code: 'IN_TRANSIT',
      customer_payable_vnd: 300_000,
      open_exposure_vnd: 0,
      approval_level: 0,
      approval_status: 'NONE',
    })

    assert.equal(isActionNeededOrder(zeroExpException), true)
    assert.equal(isActionNeededOrder(approved), false)

    const sorted = getSortedOpenOrders([
      inTransit,
      zeroExpException,
      approved,
      underpaid,
      overpaid,
    ])
    assert.deepEqual(
      sorted.map((o) => o.order_id),
      ['ORD-OVER', 'ORD-UNDER', 'ORD-ACC', 'ORD-IT'],
    )
  })

  it('rejects calendar rollover dates and keeps zero-exposure exceptions out of reconciled series', () => {
    assert.equal(parseOrderDateUtc('2026-02-31T10:00:00Z'), null)
    const sunday = parseOrderDateUtc('2026-11-29T10:00:00Z')!
    const monday = getIsoWeekMondayUtc(sunday)
    assert.equal(monday.toISOString().slice(0, 10), '2026-11-23')
    assert.deepEqual(getIsoWeekInfo(monday), { year: 2026, week: 48 })

    const points = buildWeeklyCashflow(
      [
        ord({
          order_id: 'ORD-OK',
          order_time: '2026-12-01T10:00:00+07:00',
          customer_payable_vnd: 200_000,
          root_cause_code: 'NONE',
        }),
        ord({
          order_id: 'ORD-ACC',
          order_time: '2026-12-01T11:00:00+07:00',
          customer_payable_vnd: 300_000,
          root_cause_code: 'FEE_NOT_ACCRUED',
          open_exposure_vnd: 0,
          approval_level: 2,
          approval_status: 'PROPOSED',
        }),
        ord({
          order_id: 'ORD-IT',
          order_time: '2026-12-01T12:00:00+07:00',
          customer_payable_vnd: 150_000,
          root_cause_code: 'IN_TRANSIT',
        }),
      ],
      '8w',
    )
    assert.equal(points.length, 8)
    const last = points[points.length - 1]
    assert.equal(last.revenue, 650_000)
    assert.equal(last.reconciled, 200_000)
    assert.equal(last.pending, 150_000)
  })
})

describe('buildMoneyMap', () => {
  it('splits by holder, keeps in-transit in grace and customer money apart', async () => {
    const { buildMoneyMap } = await import('./overviewMetrics.ts')
    const map = buildMoneyMap([
      ord({ order_id: 'A', channel_code: 'WEB', root_cause_code: 'COD_NOT_REMITTED', open_exposure_vnd: 418_460 }),
      ord({ order_id: 'B', channel_code: 'WEB', root_cause_code: 'IN_TRANSIT', customer_payable_vnd: 134_000 }),
      ord({ order_id: 'C', channel_code: 'SHOPEE', root_cause_code: 'SETTLEMENT_LATE', open_exposure_vnd: 200_000 }),
      ord({ order_id: 'D', channel_code: 'POS', root_cause_code: 'DUPLICATE_CAPTURE', open_exposure_vnd: -931_000, approval_level: 2 }),
      ord({ order_id: 'E', channel_code: 'POS' }),
    ])
    assert.equal(map.inGraceVnd, 134_000)
    assert.equal(map.overdueVnd, 618_460)
    assert.equal(map.customerHeldVnd, 931_000)
    const carrier = map.rows.find((r) => r.holder === 'carrier')
    assert.equal(carrier?.overdueVnd, 418_460)
    const gateway = map.rows.find((r) => r.holder === 'gateway')
    assert.equal(gateway?.inGraceVnd, 134_000)
    assert.equal(map.rows.reduce((s, r) => s + r.inGraceVnd + r.overdueVnd, 0), map.inGraceVnd + map.overdueVnd)
  })
})
