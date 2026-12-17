import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { CHANNEL_SCORING_CONFIG, scoreChannels } from './channelScoring.ts'
import type { DashboardChannelSummary } from './types.ts'

const ch = (o: Partial<DashboardChannelSummary>): DashboardChannelSummary => ({
  channel_code: 'WEB', orders: 185, match_rate: 0.946, gross_vnd: 125_000_000,
  deductions_vnd: 3_500_000, effective_fee_rate: 0.028, avg_settlement_days: 2.6,
  open_discrepancies: 10, open_exposure_vnd: 7_650_000, ...o,
})

const MCH018 = [
  ch({ channel_code: 'POS', orders: 420, match_rate: 0.981, gross_vnd: 210_000_000, effective_fee_rate: 0.014, avg_settlement_days: 1.2, open_exposure_vnd: 4_850_000 }),
  ch({}),
]

describe('scoreChannels', () => {
  it('scores MCH-018 channels and never invents missing criteria', () => {
    const [pos, web] = scoreChannels(MCH018)
    for (const a of [pos, web]) {
      assert.ok(a.totalScore > 0 && a.totalScore <= 100)
      assert.equal(a.criteria.find((c) => c.key === 'contract_fee')?.score, null)
      assert.equal(a.criteria.find((c) => c.key === 'ageing')?.score, null)
      assert.equal(a.evidenceWeight, 80)
    }
    assert.equal(web.vpbank?.quote.service, 'EcomPay')
    assert.equal(web.vpbank?.quote.settlementText, 'Cần VPBank xác nhận')
    // Only fee is comparable, so the rule keeps the current gateway (BRD 11.4).
    assert.equal(web.verdict, 'keep')
  })

  it('keeps marketplaces with an order-level evidence note and no VPBank alternative', () => {
    const [shopee] = scoreChannels([ch({ channel_code: 'SHOPEE', effective_fee_rate: 0.11 })])
    assert.equal(shopee.verdict, 'keep')
    assert.equal(shopee.vpbank, null)
    assert.ok(shopee.orderLevelNote)
  })

  it('changes the score when weights change in config', () => {
    const base = scoreChannels(MCH018)[1].totalScore
    const heavyFee = { ...CHANNEL_SCORING_CONFIG, weights: { ...CHANNEL_SCORING_CONFIG.weights, effective_fee: 60 } }
    assert.notEqual(scoreChannels(MCH018, heavyFee)[1].totalScore, base)
  })

  it('suggests adding dynamic QR for a low-match counter flow', () => {
    const [pos] = scoreChannels([ch({ channel_code: 'POS', match_rate: 0.9, open_exposure_vnd: 0 })])
    assert.equal(pos.verdict, 'add')
  })
})
