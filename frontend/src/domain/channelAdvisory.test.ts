import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  ADVISORY_CRITERION_ORDER,
  criterionLabel,
  formatAdvisoryHeadline,
  formatBpsPercent,
  formatFeeChangeNote,
  formatFlowReason,
  formatTerminalRuleNote,
  formatVpbankAlternative,
  sortAdvisoryFlows,
  verdictLabel,
} from './channelAdvisory.ts'
import type { ChannelAdvisoryFlow, MerchantChannelAdvisory } from './types.ts'

const VIETNAMESE_LETTER_RE =
  /[ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúýĂăĐđĨĩŨũƠơƯư\u1EA0-\u1EF9]/

function makeFlow(
  overrides: Partial<ChannelAdvisoryFlow> = {},
): ChannelAdvisoryFlow {
  return {
    channel_code: 'WEB',
    provider_code: 'VNPAY',
    method_code: 'QR_GATEWAY',
    orders: 10,
    resolved_orders: 10,
    in_transit_orders: 0,
    matched_orders: 10,
    customer_payable_vnd: 10_000_000,
    total_fees_vnd: 88_000,
    effective_fee_bps: 88,
    current_contract_bps: 88,
    current_contract_max_bps: 88,
    current_contract_fixed_fee_vnd: 0,
    sla_business_days: 1,
    at_risk_exposure_vnd: 0,
    score: 92,
    criteria: {
      fee_vs_contract: 100,
      effective_fee: 94,
      settlement_speed: 93,
      match_rate: 100,
      money_at_risk: 100,
      ageing: 100,
      concentration: 80,
    },
    missing_criteria: [],
    verdict: 'keep',
    reason_code: 'KEEP_NO_CONTRACT_ALTERNATIVE',
    evidence_thin: false,
    suggested_provider_code: null,
    suggested_provider_bps: null,
    comparison_provider_code: null,
    score_gap: null,
    fee_change: null,
    terminal_rule: null,
    vpbank_alternative: {
      service: 'EcomPay',
      direct_replacement: true,
      mapping_code: 'WEB_EWALLET_OR_QR_GATEWAY',
      published_fee_code: 'NEEDS_VPBANK_CONFIRMATION',
      published_fee_bps: null,
      published_fee_fixed_vnd: null,
      vpbank_estimated_bps: null,
      settlement_sla_code: 'NEEDS_VPBANK_CONFIRMATION',
      fee_comparison_code: 'NEEDS_VPBANK_CONFIRMATION',
      vpbank_costs_more: null,
      better_choice_code: 'BETTER_IF_CONSOLIDATE_WEB_GATEWAY_AND_SLA_CONFIRMED',
      schedule_effective_date: '2026-08-01',
      excl_vat: true,
      domestic_cards_only: false,
    },
    ...overrides,
  }
}

describe('channelAdvisory domain helpers', () => {
  it('orders non-keep, fee-change, and terminal-rule flows ahead of plain keep flows', () => {
    const plainKeep = makeFlow({
      provider_code: 'VNPAY',
      customer_payable_vnd: 90_000_000,
    })
    const terminalWarn = makeFlow({
      channel_code: 'POS',
      provider_code: 'ONEPAY',
      method_code: 'CARD',
      customer_payable_vnd: 12_000_000,
      terminal_rule: {
        advise_against_rental: true,
        avg_monthly_volume_vnd: 4_000_000,
        waiver_threshold_vnd: 60_000_000,
        monthly_rental_vnd: 200_000,
        softpos_monthly_fee_vnd: 50_000,
        softpos_waiver_threshold_vnd: 100_000_000,
      },
    })
    const feeChangeFlow = makeFlow({
      provider_code: 'MOMO',
      method_code: 'EWALLET',
      customer_payable_vnd: 5_000_000,
      fee_change: {
        rail_code: 'MOMO',
        old_bps: 110,
        new_bps: 150,
        effective_date: '2026-10-15',
      },
    })
    const switchFlow = makeFlow({
      provider_code: 'JNT',
      method_code: 'COD',
      customer_payable_vnd: 3_000_000,
      verdict: 'switch_provider',
      reason_code: 'SWITCH_HIGHER_SCORING_PROVIDER',
      suggested_provider_code: 'GHN',
      score_gap: 15,
    })

    const sorted = sortAdvisoryFlows([
      plainKeep,
      terminalWarn,
      feeChangeFlow,
      switchFlow,
    ])
    assert.deepEqual(
      sorted.map((f) => f.provider_code),
      ['JNT', 'MOMO', 'ONEPAY', 'VNPAY'],
    )
  })

  it('formats fee-change note exactly in English and Vietnamese', () => {
    const change = {
      rail_code: 'MOMO',
      old_bps: 110,
      new_bps: 150,
      effective_date: '2026-10-15',
    }
    assert.equal(
      formatFeeChangeNote(change, 'en'),
      'Fee rose from 1.1% to 1.5% on 15/10/2026',
    )
    assert.equal(
      formatFeeChangeNote(change, 'vi'),
      'Phí tăng từ 1,1% lên 1,5% từ 15/10/2026',
    )
    assert.equal(formatBpsPercent(88, 'en'), '0.88%')
  })

  it('formats VPBank dearer case, terminal rule, and all English labels without Vietnamese letters', () => {
    const dearerAlt = formatVpbankAlternative(
      {
        service: 'MerchantQR',
        direct_replacement: true,
        mapping_code: 'VIETQR_OR_TRANSFER',
        published_fee_code: 'MERCHANTQR_VIETQR_PAY',
        published_fee_bps: 30,
        published_fee_fixed_vnd: 0,
        vpbank_estimated_bps: 30,
        settlement_sla_code: 'NEEDS_VPBANK_CONFIRMATION',
        fee_comparison_code: 'VPBANK_COSTS_MORE',
        vpbank_costs_more: true,
        better_choice_code: 'BETTER_IF_DYNAMIC_QR_SAVES_RECON_TIME',
        schedule_effective_date: '2026-08-01',
        excl_vat: true,
        domestic_cards_only: false,
      },
      'en',
    )
    assert.equal(dearerAlt.costsMore, true)
    assert.match(dearerAlt.comparisonText, /VPBank costs more/)
    assert.match(dearerAlt.betterChoiceText, /^Better choice if /)
    assert.equal(dearerAlt.settlementSlaText, 'Needs VPBank confirmation')

    const terminalText = formatTerminalRuleNote(
      {
        advise_against_rental: true,
        avg_monthly_volume_vnd: 12_000_000,
        waiver_threshold_vnd: 60_000_000,
        monthly_rental_vnd: 200_000,
        softpos_monthly_fee_vnd: 50_000,
        softpos_waiver_threshold_vnd: 100_000_000,
      },
      'en',
    )
    assert.match(terminalText, /60\.000\.000/)
    assert.equal(VIETNAMESE_LETTER_RE.test(terminalText), false)

    for (const key of ADVISORY_CRITERION_ORDER) {
      const label = criterionLabel(key, 'en')
      assert.equal(VIETNAMESE_LETTER_RE.test(label), false)
    }
    for (const verdict of [
      'keep',
      'switch_provider',
      'add_channel',
      'drop_channel',
    ] as const) {
      assert.equal(VIETNAMESE_LETTER_RE.test(verdictLabel(verdict, 'en')), false)
    }

    const flow = makeFlow({
      reason_code: 'KEEP_THIN_EVIDENCE',
      orders: 2,
      evidence_thin: true,
    })
    const reasonEn = formatFlowReason(flow, 'en')
    assert.match(reasonEn, /too thin/i)
    assert.equal(VIETNAMESE_LETTER_RE.test(reasonEn), false)

    const advisory: MerchantChannelAdvisory = {
      merchant_id: 'MCH-018',
      as_of_date: '2026-12-02',
      observation_days: 93,
      contracts_loaded: true,
      weights: {
        fee_vs_contract: 15,
        effective_fee: 15,
        settlement_speed: 20,
        match_rate: 20,
        money_at_risk: 15,
        ageing: 5,
        concentration: 10,
      },
      vpbank_schedule_effective_date: '2026-08-01',
      vpbank_schedule_excl_vat: true,
      advisory_only: true,
      summary: {
        total_flows: 1,
        non_keep_count: 0,
        fee_change_count: 1,
        terminal_rule_count: 1,
        headline_code: 'KEEP_WATCH_FEE_CHANGE_AND_TERMINAL',
        primary_channel_code: 'WEB',
        primary_provider_code: 'MOMO',
        primary_method_code: 'EWALLET',
        primary_verdict: 'keep',
      },
      flows: [flow],
    }
    const headlineEn = formatAdvisoryHeadline(advisory, 'en')
    assert.equal(VIETNAMESE_LETTER_RE.test(headlineEn), false)
  })
})
