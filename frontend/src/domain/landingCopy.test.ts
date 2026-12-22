import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { getLandingCopy, WORKED_EXAMPLE_NUMBERS } from './landingCopy.ts'

describe('WORKED_EXAMPLE_NUMBERS', () => {
  it('sums contractual deductions to totalDeductionsVnd', () => {
    const sum =
      WORKED_EXAMPLE_NUMBERS.processingFeeVnd +
      WORKED_EXAMPLE_NUMBERS.commissionVnd +
      WORKED_EXAMPLE_NUMBERS.shippingVnd +
      WORKED_EXAMPLE_NUMBERS.withholdingVnd

    assert.equal(sum, WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd)
  })

  it('computes expectedNetVnd as gross minus total deductions', () => {
    assert.equal(
      WORKED_EXAMPLE_NUMBERS.grossVnd -
        WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd,
      WORKED_EXAMPLE_NUMBERS.expectedNetVnd,
    )
  })

  it('computes discrepancyVnd as expected net minus actual received', () => {
    assert.equal(
      WORKED_EXAMPLE_NUMBERS.expectedNetVnd -
        WORKED_EXAMPLE_NUMBERS.actualReceivedVnd,
      WORKED_EXAMPLE_NUMBERS.discrepancyVnd,
    )
  })

  it('matches workedExample deduction sums and totals in both locales', () => {
    for (const locale of ['vi', 'en'] as const) {
      const worked = getLandingCopy(locale).workedExample
      const deductionSum = worked.deductions.reduce(
        (acc, item) => acc + item.amountVnd,
        0,
      )
      assert.equal(deductionSum, worked.totalDeductionsVnd)
      assert.equal(
        worked.grossVnd - worked.totalDeductionsVnd,
        worked.expectedNetVnd,
      )
      assert.equal(
        worked.expectedNetVnd - worked.actualReceivedVnd,
        worked.discrepancyVnd,
      )
    }
  })
})

describe('getLandingCopy locale parity', () => {
  it('keeps identical list lengths across vi and en', () => {
    const vi = getLandingCopy('vi')
    const en = getLandingCopy('en')

    assert.equal(vi.navLinks.length, en.navLinks.length)
    assert.equal(vi.problem.channels.length, en.problem.channels.length)
    assert.equal(vi.problem.statuses.length, en.problem.statuses.length)
    assert.equal(
      vi.workedExample.deductions.length,
      en.workedExample.deductions.length,
    )
    assert.equal(vi.howItWorks.steps.length, en.howItWorks.steps.length)
    assert.equal(vi.assistant.samples.length, en.assistant.samples.length)
    for (let i = 0; i < vi.assistant.samples.length; i += 1) {
      assert.equal(
        vi.assistant.samples[i].evidenceIds.length,
        en.assistant.samples[i].evidenceIds.length,
      )
    }
    assert.equal(vi.audiences.roles.length, en.audiences.roles.length)
    assert.equal(vi.safety.points.length, en.safety.points.length)
    assert.equal(vi.faq.items.length, en.faq.items.length)
  })
})
