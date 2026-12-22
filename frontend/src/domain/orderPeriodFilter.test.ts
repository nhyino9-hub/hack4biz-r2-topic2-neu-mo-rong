import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  extractOrderIsoDate,
  formatOrderDateRange,
  isOrderInDateRange,
  parseOrderPeriodParams,
} from './orderPeriodFilter.ts'

describe('orderPeriodFilter domain rules', () => {
  it('parses valid snake_case and camelCase period params', () => {
    assert.deepEqual(
      parseOrderPeriodParams({
        period_from: '2026-11-01',
        period_to: '2026-11-30',
      }),
      { periodFrom: '2026-11-01', periodTo: '2026-11-30' },
    )

    assert.deepEqual(
      parseOrderPeriodParams({
        periodFrom: ' 2024-02-29 ',
        periodTo: '2024-03-01',
      }),
      { periodFrom: '2024-02-29', periodTo: '2024-03-01' },
    )

    assert.deepEqual(
      parseOrderPeriodParams({
        period_from: '2026-12-02',
        period_to: '2026-12-02',
      }),
      { periodFrom: '2026-12-02', periodTo: '2026-12-02' },
    )
  })

  it('ignores missing, partial, malformed, impossible, or reversed date params', () => {
    assert.equal(parseOrderPeriodParams(null), null)
    assert.equal(parseOrderPeriodParams(undefined), null)
    assert.equal(parseOrderPeriodParams({}), null)
    assert.equal(parseOrderPeriodParams({ period_from: '2026-11-01' }), null)
    assert.equal(parseOrderPeriodParams({ period_to: '2026-11-30' }), null)
    assert.equal(
      parseOrderPeriodParams({
        period_from: '01/11/2026',
        period_to: '30/11/2026',
      }),
      null,
    )
    assert.equal(
      parseOrderPeriodParams({
        period_from: '2026-02-29',
        period_to: '2026-03-01',
      }),
      null,
    )
    assert.equal(
      parseOrderPeriodParams({
        period_from: '2026-04-31',
        period_to: '2026-05-01',
      }),
      null,
    )
    assert.equal(
      parseOrderPeriodParams({
        period_from: '2026-12-10',
        period_to: '2026-12-01',
      }),
      null,
    )
    assert.equal(
      parseOrderPeriodParams({
        period_from: 20261101,
        period_to: '2026-11-30',
      }),
      null,
    )
  })

  it('matches order dates within inclusive bounds and excludes outside dates', () => {
    const range = { periodFrom: '2026-11-01', periodTo: '2026-11-30' }

    assert.equal(isOrderInDateRange('2026-10-31T23:59:59+07:00', range), false)
    assert.equal(isOrderInDateRange('2026-11-01T00:00:00+07:00', range), true)
    assert.equal(isOrderInDateRange('2026-11-15 12:30:00', range), true)
    assert.equal(isOrderInDateRange('2026-11-30', range), true)
    assert.equal(isOrderInDateRange('2026-11-30T23:59:59Z', range), true)
    assert.equal(isOrderInDateRange('2026-12-01T00:00:00+07:00', range), false)
  })

  it('handles single-day inclusive range', () => {
    const singleDay = { periodFrom: '2026-12-02', periodTo: '2026-12-02' }

    assert.equal(isOrderInDateRange('2026-12-01T23:59:59Z', singleDay), false)
    assert.equal(isOrderInDateRange('2026-12-02T09:15:00+07:00', singleDay), true)
    assert.equal(isOrderInDateRange('2026-12-03T00:00:00Z', singleDay), false)
  })

  it('handles invalid order_time or invalid/missing range safely', () => {
    const validRange = { periodFrom: '2026-11-01', periodTo: '2026-11-30' }

    assert.equal(extractOrderIsoDate('not-a-date'), null)
    assert.equal(extractOrderIsoDate('2026-02-30T10:00:00Z'), null)
    assert.equal(isOrderInDateRange('', validRange), false)
    assert.equal(isOrderInDateRange(null, validRange), false)
    assert.equal(isOrderInDateRange('2026-02-30T10:00:00Z', validRange), false)

    assert.equal(isOrderInDateRange('2026-10-01T00:00:00Z', null), true)
    assert.equal(isOrderInDateRange('2026-10-01T00:00:00Z', undefined), true)
    assert.equal(
      isOrderInDateRange('2026-10-01T00:00:00Z', {
        periodFrom: '2026-12-10',
        periodTo: '2026-12-01',
      }),
      true,
    )
    assert.equal(
      isOrderInDateRange('2026-10-01T00:00:00Z', {
        periodFrom: 'bad',
        periodTo: '2026-12-01',
      }),
      true,
    )
  })

  it('formats range as dd/mm/yyyy - dd/mm/yyyy', () => {
    assert.equal(
      formatOrderDateRange({
        periodFrom: '2026-11-01',
        periodTo: '2026-11-30',
      }),
      '01/11/2026 - 30/11/2026',
    )
    assert.equal(
      formatOrderDateRange({
        periodFrom: '2026-12-02',
        periodTo: '2026-12-02',
      }),
      '02/12/2026 - 02/12/2026',
    )
  })
})
