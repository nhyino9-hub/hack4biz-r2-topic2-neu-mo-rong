import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  ACTION_BRIEFS,
  FALLBACK_ACTION_BRIEF,
  buildDailySummaryHeadline,
  getActionBrief,
} from './actionBrief.ts'
import { KNOWN_ROOT_CAUSE_CODES } from './rootCauses.ts'

function wordCount(text: string): number {
  return text.trim().split(/\s+/).filter(Boolean).length
}

describe('actionBrief domain mapping', () => {
  it('covers every known root cause except NONE in both Vietnamese and English', () => {
    const expectedCodes = [...KNOWN_ROOT_CAUSE_CODES].filter(
      (code) => code !== 'NONE',
    )

    assert.equal(
      Object.prototype.hasOwnProperty.call(ACTION_BRIEFS, 'NONE'),
      false,
    )

    for (const code of expectedCodes) {
      assert.equal(
        Object.prototype.hasOwnProperty.call(ACTION_BRIEFS, code),
        true,
        `Missing action brief for ${code}`,
      )

      for (const locale of ['vi', 'en'] as const) {
        const brief = getActionBrief(code, locale)
        assert.ok(
          brief.reason.trim().length > 0,
          `Empty reason for ${code} (${locale})`,
        )
        assert.ok(
          brief.nextStep.trim().length > 0,
          `Empty nextStep for ${code} (${locale})`,
        )
        assert.ok(
          wordCount(brief.reason) <= 14,
          `Reason too long for ${code} (${locale}): ${brief.reason}`,
        )
        assert.ok(
          wordCount(brief.nextStep) <= 14,
          `Next step too long for ${code} (${locale}): ${brief.nextStep}`,
        )
        assert.equal(
          /\d/.test(brief.reason),
          false,
          `Invented number in reason for ${code} (${locale})`,
        )
        assert.equal(
          /\d/.test(brief.nextStep),
          false,
          `Invented number in nextStep for ${code} (${locale})`,
        )
      }
    }
  })

  it('keeps overpaid root causes advisory without claiming the net discrepancy is the refund amount', () => {
    for (const code of ['DUPLICATE_CAPTURE', 'CANCEL_NOT_REFUNDED']) {
      const vi = getActionBrief(code, 'vi')
      const en = getActionBrief(code, 'en')
      assert.equal(vi.nextStep.toLowerCase().includes('hoàn số tiền này'), false)
      assert.equal(en.nextStep.toLowerCase().includes('refund this amount'), false)
    }
  })

  it('returns a safe generic fallback for unknown or NONE codes in both languages', () => {
    for (const unknownCode of ['UNKNOWN_CODE', '', 'NONE', 'toString']) {
      assert.deepEqual(
        getActionBrief(unknownCode, 'vi'),
        FALLBACK_ACTION_BRIEF.vi,
      )
      assert.deepEqual(
        getActionBrief(unknownCode, 'en'),
        FALLBACK_ACTION_BRIEF.en,
      )
      assert.ok(getActionBrief(unknownCode, 'vi').reason.trim().length > 0)
      assert.ok(getActionBrief(unknownCode, 'en').nextStep.trim().length > 0)
    }
  })
})

describe('buildDailySummaryHeadline', () => {
  it('prioritizes overpaid orders when both overpaid and overdue discrepancies exist', () => {
    const input = {
      total_orders: 120,
      p1_overpaid_count: 2,
      p1_overpaid_vnd: 1_720_047,
      overdue_discrepancy_count: 6,
      overdue_discrepancy_vnd: 950_000,
      in_transit_count: 4,
      in_transit_vnd: 3_100_000,
    }
    const vi = buildDailySummaryHeadline(input, 'vi')
    const en = buildDailySummaryHeadline(input, 'en')

    assert.ok(vi.includes('8'))
    assert.ok(vi.includes('2'))
    assert.ok(vi.includes('1.720.047 ₫'))
    assert.equal(vi.includes('MCH-'), false)

    assert.ok(en.includes('8'))
    assert.ok(en.includes('2'))
    assert.ok(en.includes('1.720.047 ₫'))
  })

  it('handles only overpaid orders without repeating total count awkwardly', () => {
    const input = {
      total_orders: 40,
      p1_overpaid_count: 2,
      p1_overpaid_vnd: 1_720_047,
      overdue_discrepancy_count: 0,
      overdue_discrepancy_vnd: 0,
      in_transit_count: 0,
      in_transit_vnd: 0,
    }
    assert.ok(buildDailySummaryHeadline(input, 'vi').includes('2 đơn thu thừa'))
    assert.ok(
      buildDailySummaryHeadline(input, 'en').includes('2 customer-overpaid'),
    )
  })

  it('handles overdue discrepancies when there are no overpaid orders', () => {
    const input = {
      total_orders: 80,
      p1_overpaid_count: 0,
      p1_overpaid_vnd: 0,
      overdue_discrepancy_count: 5,
      overdue_discrepancy_vnd: 840_000,
      in_transit_count: 2,
      in_transit_vnd: 600_000,
    }
    const vi = buildDailySummaryHeadline(input, 'vi')
    const en = buildDailySummaryHeadline(input, 'en')

    assert.ok(vi.includes('5'))
    assert.ok(vi.includes('840.000 ₫'))
    assert.ok(en.includes('5'))
    assert.ok(en.includes('840.000 ₫'))
    assert.ok(en.includes('no customer overpayments'))
  })

  it('handles in-transit-only summaries clearly as not a loss', () => {
    const input = {
      total_orders: 50,
      p1_overpaid_count: 0,
      p1_overpaid_vnd: 0,
      overdue_discrepancy_count: 0,
      overdue_discrepancy_vnd: 0,
      in_transit_count: 3,
      in_transit_vnd: 2_500_000,
    }
    const vi = buildDailySummaryHeadline(input, 'vi')
    const en = buildDailySummaryHeadline(input, 'en')

    assert.ok(vi.includes('3'))
    assert.ok(vi.includes('2.500.000 ₫'))
    assert.ok(vi.includes('không phải thất thoát'))
    assert.ok(en.includes('3'))
    assert.ok(en.includes('not a loss'))
  })

  it('returns a calm positive line when all orders are matched and nothing needs action', () => {
    const input = {
      total_orders: 64,
      p1_overpaid_count: 0,
      p1_overpaid_vnd: 0,
      overdue_discrepancy_count: 0,
      overdue_discrepancy_vnd: 0,
      in_transit_count: 0,
      in_transit_vnd: 0,
    }
    assert.ok(buildDailySummaryHeadline(input, 'vi').includes('đã khớp'))
    assert.ok(buildDailySummaryHeadline(input, 'en').includes('matched'))
  })

  it('handles zero orders cleanly', () => {
    const input = {
      total_orders: 0,
      p1_overpaid_count: 0,
      p1_overpaid_vnd: 0,
      overdue_discrepancy_count: 0,
      overdue_discrepancy_vnd: 0,
      in_transit_count: 0,
      in_transit_vnd: 0,
    }
    assert.ok(buildDailySummaryHeadline(input, 'vi').length > 0)
    assert.ok(buildDailySummaryHeadline(input, 'en').length > 0)
  })
})
