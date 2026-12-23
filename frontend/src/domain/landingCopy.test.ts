import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { getLandingCopy, WORKED_EXAMPLE_NUMBERS } from './landingCopy.ts'

function wordCount(text: string): number {
  return text.trim().split(/\s+/).filter(Boolean).length
}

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

  it('matches actual processing fee overcharge to discrepancyVnd', () => {
    assert.equal(
      WORKED_EXAMPLE_NUMBERS.actualProcessingFeeVnd -
        WORKED_EXAMPLE_NUMBERS.processingFeeVnd,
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
    assert.equal(vi.features.tiles.length, 3)
    assert.equal(vi.features.tiles.length, en.features.tiles.length)
    for (let i = 0; i < vi.features.tiles.length; i += 1) {
      assert.equal(vi.features.tiles[i].id, en.features.tiles[i].id)
      assert.equal(vi.features.tiles[i].span, en.features.tiles[i].span)
      assert.equal(vi.features.tiles[i].tone, en.features.tiles[i].tone)
      assert.equal(vi.features.tiles[i].width, en.features.tiles[i].width)
      assert.equal(vi.features.tiles[i].height, en.features.tiles[i].height)
    }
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
    for (let i = 0; i < vi.audiences.roles.length; i += 1) {
      assert.equal(
        vi.audiences.roles[i].permissions.length,
        en.audiences.roles[i].permissions.length,
      )
      assert.equal(
        Boolean(vi.audiences.roles[i].restricted),
        Boolean(en.audiences.roles[i].restricted),
      )
    }
    assert.equal(vi.safety.points.length, en.safety.points.length)
    assert.equal(vi.faq.items.length, en.faq.items.length)
  })
})

describe('landing copy brevity and facts', () => {
  it('keeps headings, leads, card lines, and assistant answers within word limits', () => {
    for (const locale of ['vi', 'en'] as const) {
      const copy = getLandingCopy(locale)

      const sectionHeadings = [
        copy.features.title,
        copy.problem.title,
        copy.workedExample.sectionTitle,
        copy.howItWorks.title,
        copy.assistant.title,
        copy.audiences.title,
        copy.safety.title,
      ]
      for (const heading of sectionHeadings) {
        assert.ok(
          wordCount(heading) <= 8,
          `[${locale}] heading too long (${wordCount(heading)}): ${heading}`,
        )
      }

      const sectionLeads = [copy.assistant.lead, copy.safety.lead]
      for (const lead of sectionLeads) {
        assert.ok(
          wordCount(lead) <= 18,
          `[${locale}] lead too long (${wordCount(lead)}): ${lead}`,
        )
      }

      assert.ok(copy.features.sampleNote.trim().length > 0)
      for (const tile of copy.features.tiles) {
        assert.ok(
          wordCount(tile.title) <= 8,
          `[${locale}] feature tile title too long: ${tile.title}`,
        )
        assert.ok(
          wordCount(tile.body) <= 14,
          `[${locale}] feature tile body too long: ${tile.body}`,
        )
        assert.ok(tile.imageAlt.trim().length > 0)
        assert.ok(
          tile.imageSrc.startsWith('/brand/feature-') &&
            tile.imageSrc.endsWith(`-${locale}.webp`),
          `[${locale}] unexpected feature image src: ${tile.imageSrc}`,
        )
      }

      const summaryTile = copy.features.tiles.find((t) => t.id === 'summary')
      assert.ok(summaryTile)
      assert.equal(summaryTile.span, 'full')
      assert.equal(summaryTile.width, 1840)
      assert.equal(summaryTile.height, 860)
      assert.ok(!summaryTile.title.toLowerCase().includes('mỗi sáng'))
      assert.ok(!summaryTile.title.toLowerCase().includes('every morning'))

      for (const halfId of ['flow', 'orders'] as const) {
        const halfTile = copy.features.tiles.find((t) => t.id === halfId)
        assert.ok(halfTile)
        assert.equal(halfTile.span, 'half')
        assert.equal(halfTile.width, 1400)
        assert.equal(halfTile.height, 1000)
      }

      for (const channel of copy.problem.channels) {
        assert.ok(
          wordCount(channel.painPoint) <= 8,
          `[${locale}] channel pain point too long: ${channel.painPoint}`,
        )
      }

      for (const status of copy.problem.statuses) {
        assert.ok(
          wordCount(status.detail) <= 14,
          `[${locale}] status detail too long: ${status.detail}`,
        )
      }

      for (const step of copy.howItWorks.steps) {
        assert.ok(
          wordCount(step.title) <= 8,
          `[${locale}] step title too long: ${step.title}`,
        )
        assert.ok(
          wordCount(step.body) <= 14,
          `[${locale}] step body too long: ${step.body}`,
        )
      }

      for (const sample of copy.assistant.samples) {
        assert.ok(
          wordCount(sample.answer) <= 30,
          `[${locale}] assistant answer too long (${wordCount(sample.answer)}): ${sample.answer}`,
        )
      }

      for (const role of copy.audiences.roles) {
        assert.ok(
          wordCount(role.title) <= 8,
          `[${locale}] role title too long: ${role.title}`,
        )
        assert.ok(
          wordCount(role.body) <= 14,
          `[${locale}] role body too long: ${role.body}`,
        )
      }

      for (const point of copy.safety.points) {
        assert.ok(
          wordCount(point.title) <= 8,
          `[${locale}] safety title too long: ${point.title}`,
        )
        assert.ok(
          wordCount(point.body) <= 14,
          `[${locale}] safety body too long: ${point.body}`,
        )
      }
    }
  })

  it('preserves exact reconciliation facts in both locales', () => {
    for (const locale of ['vi', 'en'] as const) {
      const copy = getLandingCopy(locale)

      assert.ok(copy.workedExample.causeSentence.includes('36.250 ₫'))
      assert.ok(copy.workedExample.causeSentence.includes('16.250 ₫'))

      const approvalSample = copy.assistant.samples.find(
        (s) => s.id === 'approval-rule',
      )
      assert.ok(approvalSample)
      assert.ok(approvalSample.answer.includes('1.000.000 ₫'))

      const ownerRole = copy.audiences.roles.find((r) => r.icon === 'store')
      assert.ok(ownerRole)
      assert.ok(
        ownerRole.body.includes(locale === 'vi' ? '2 bước' : '2 steps'),
      )

      const smeRole = copy.audiences.roles.find((r) => r.icon === 'building')
      assert.ok(smeRole)
      assert.ok(smeRole.body.includes('1.000.000 ₫'))
      assert.ok(
        smeRole.body.includes(
          locale === 'vi'
            ? 'hai người duyệt khác tên'
            : 'two differently named approvers',
        ),
      )

      assert.ok(
        approvalSample.answer.includes(
          locale === 'vi'
            ? 'chủ hộ xác nhận 2 bước'
            : 'Sole owners confirm in 2 steps',
        ),
      )
      assert.ok(
        approvalSample.answer.includes(
          locale === 'vi'
            ? 'hai tên người duyệt khác nhau'
            : 'two different approver names',
        ),
      )

      const approvalSafety = copy.safety.points.find(
        (p) => p.icon === 'approval',
      )
      assert.ok(approvalSafety)
      assert.ok(approvalSafety.body.includes('1.000.000 ₫'))
      assert.ok(
        approvalSafety.body.includes(
          locale === 'vi' ? 'chủ hộ 2 bước' : '2-step owner',
        ),
      )
      assert.ok(
        approvalSafety.body.includes(
          locale === 'vi' ? '2 tên khác nhau' : 'two different approver names',
        ),
      )

      const loginCaveat =
        locale === 'vi'
          ? 'chưa xác minh hai tài khoản đăng nhập riêng'
          : 'does not verify two separate logins'
      assert.equal(
        copy.faq.items.filter((item) => item.answer.includes(loginCaveat))
          .length,
        1,
      )

      const rmRole = copy.audiences.roles.find((r) => r.icon === 'landmark')
      assert.ok(rmRole)
      assert.equal(rmRole.restricted, true)
      assert.ok(
        rmRole.body.includes(
          locale === 'vi'
            ? 'Chỉ xem dòng tiền tổng hợp'
            : 'aggregate cashflow totals only',
        ),
      )
      assert.ok(
        rmRole.permissions.includes(
          locale === 'vi' ? 'Chỉ số tổng hợp' : 'Aggregate totals only',
        ),
      )
      assert.ok(
        rmRole.permissions.includes(
          locale === 'vi' ? 'Không xem từng đơn' : 'No order details',
        ),
      )
    }
  })
})
