import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { OrderDetail } from './apiClient.ts'
import {
  IN_TRANSIT_LOCK_REASON,
  VPBANK_CONFIRM_TEXT,
  VPBANK_SOURCE_FOOTER,
  explainOrder,
  generateOrderDraft,
  getDraftOptions,
  getVpbankSuggestion,
} from './aiMock.ts'

function makeOrder(overrides: Partial<OrderDetail> = {}): OrderDetail {
  return {
    order_id: 'ORD-00047',
    merchant_id: 'MCH-018',
    channel_code: 'WEB',
    order_time: '2026-11-10T10:00:00+07:00',
    gmv_vnd: 450000,
    seller_basis_vnd: 450000,
    customer_payable_vnd: 450000,
    fees: {
      processing_fee_vnd: 0,
      commission_vnd: 0,
      withholding_vnd: 0,
      shipping_merchant_vnd: 31540,
    },
    contractual_net_vnd: 418460,
    expected_payout_date: '2026-11-19',
    root_cause_code: 'COD_NOT_REMITTED',
    open_exposure_vnd: 418460,
    approval_level: 1,
    changes_books: false,
    owner_team: 'carrier_ops',
    evidence: [
      { source: 'COD', record_id: 'SHP-1', summary: 'collected_by_carrier' },
    ],
    ...overrides,
  }
}

describe('getDraftOptions & generateOrderDraft', () => {
  it('locks all drafts on IN_TRANSIT regardless of exposure or changes_books', async () => {
    const order = makeOrder({
      root_cause_code: 'IN_TRANSIT',
      open_exposure_vnd: 500000,
      changes_books: true,
    })
    const options = getDraftOptions(order)
    assert.equal(options.length, 3)
    for (const opt of options) {
      assert.equal(opt.enabled, false)
      assert.equal(opt.disabledReason, IN_TRANSIT_LOCK_REASON)
    }
    await assert.rejects(() => generateOrderDraft(order, 'claim'))
  })

  it('enables claim on positive exposure, refund on negative, journal on changes_books', async () => {
    const claimOrder = makeOrder({ open_exposure_vnd: 418460, changes_books: false })
    const claimMap = Object.fromEntries(getDraftOptions(claimOrder).map((o) => [o.type, o.enabled]))
    assert.deepEqual(claimMap, { claim: true, refund: false, journal: false })

    const refundOrder = makeOrder({
      root_cause_code: 'DUPLICATE_CAPTURE',
      open_exposure_vnd: -922807,
      changes_books: true,
      contractual_net_vnd: null,
      evidence: [{ source: 'Payment', record_id: 'PAY-1', summary: 'dup', amount_vnd: undefined }],
    })
    const refundMap = Object.fromEntries(getDraftOptions(refundOrder).map((o) => [o.type, o.enabled]))
    assert.deepEqual(refundMap, { claim: false, refund: true, journal: true })

    await assert.rejects(() => generateOrderDraft(refundOrder, 'claim'))
    const explanation = await explainOrder(refundOrder)
    assert.match(explanation.whatHappened, /Chưa xác định/)
    assert.match(explanation.nextStep, /Vận hành vận chuyển \/ COD/)
  })
})

describe('getVpbankSuggestion', () => {
  it('prioritizes COD over WEB and sets scopeNote + VPBANK disclaimers', () => {
    const codOnWeb = makeOrder({
      channel_code: 'WEB',
      root_cause_code: 'IN_TRANSIT',
      evidence: [{ source: 'COD', record_id: 'SHP-1', summary: 'cod' }],
    })
    const res = getVpbankSuggestion(codOnWeb)
    assert.ok(res)
    assert.equal(res.service, 'MerchantQR')
    assert.ok(res.scopeNote)
    assert.equal(res.feeText, VPBANK_CONFIRM_TEXT)
    assert.equal(res.settlementTimeText, VPBANK_CONFIRM_TEXT)
    assert.equal(res.sourceText, VPBANK_SOURCE_FOOTER)

    const nonCodWeb = makeOrder({
      channel_code: 'WEB',
      root_cause_code: 'DUPLICATE_CAPTURE',
      evidence: [{ source: 'Payment', record_id: 'PAY-1', summary: 'card' }],
    })
    const webRes = getVpbankSuggestion(nonCodWeb)
    assert.ok(webRes)
    assert.equal(webRes.service, 'EcomPay')
    assert.equal(webRes.scopeNote, null)
  })

  it('routes marketplace, POS, SoftPOS, QR, and returns null on blank channel', () => {
    assert.equal(getVpbankSuggestion(makeOrder({ channel_code: '   ' })), null)
    assert.equal(
      getVpbankSuggestion(makeOrder({ channel_code: 'POS', root_cause_code: 'NONE', evidence: [] }))?.service,
      'POS/SmartPOS',
    )
    assert.equal(
      getVpbankSuggestion(makeOrder({ channel_code: 'SOFTPOS', root_cause_code: 'NONE', evidence: [] }))?.service,
      'SoftPOS',
    )
    const mkt = getVpbankSuggestion(makeOrder({ channel_code: 'SHOPEE', root_cause_code: 'NONE', evidence: [] }))
    assert.equal(mkt?.service, 'MerchantQR')
    assert.ok(mkt?.scopeNote)
  })
})
