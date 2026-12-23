import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { OrderDetail } from './types.ts'
import { buildMoneyFlow, parseEvidenceItem } from './moneyFlow.ts'

function baseOrder(overrides: Partial<OrderDetail> = {}): OrderDetail {
  return {
    order_id: 'ORD-00001',
    merchant_id: 'MCH-011',
    channel_code: 'WEB',
    order_time: '2026-09-14T11:11:56+07:00',
    gmv_vnd: 999_000,
    seller_basis_vnd: 916_000,
    customer_payable_vnd: 931_000,
    fees: {
      processing_fee_vnd: 8_193,
      commission_vnd: 0,
      withholding_vnd: 0,
      shipping_merchant_vnd: 0,
    },
    contractual_net_vnd: 922_807,
    expected_payout_date: '2026-09-15',
    root_cause_code: 'DUPLICATE_CAPTURE',
    open_exposure_vnd: -922_807,
    approval_level: 2,
    changes_books: true,
    owner_team: 'payment_ops',
    evidence: [],
    ...overrides,
  }
}

describe('parseEvidenceItem', () => {
  it('parses live API summary formats with strict regex', () => {
    assert.deepEqual(
      parseEvidenceItem({
        source: 'Settlement',
        record_id: 'STL-00203-002',
        summary: 'settlement_line · -8,193 VND',
      }),
      {
        source: 'Settlement',
        recordId: 'STL-00203-002',
        kind: 'settlement_line',
        amountVnd: -8_193,
        summary: 'settlement_line · -8,193 VND',
        isLiveSummary: true,
      },
    )

    assert.deepEqual(
      parseEvidenceItem({
        source: 'Settlement',
        record_id: 'MCH-001:2026-10-19',
        summary: 'cash_drawer · -10,000 VND',
      }),
      {
        source: 'Settlement',
        recordId: 'MCH-001:2026-10-19',
        kind: 'cash_drawer',
        amountVnd: -10_000,
        summary: 'cash_drawer · -10,000 VND',
        isLiveSummary: true,
      },
    )
  })

  it('rejects garbage summaries and falls back to amount_vnd only when valid', () => {
    const garbage = parseEvidenceItem({
      source: 'BankStatement',
      record_id: 'BNK-BAD',
      summary: 'bank_credit · 12,34 VND',
    })
    assert.equal(garbage.amountVnd, null)

    const decimalGarbage = parseEvidenceItem({
      source: 'Settlement',
      record_id: 'STL-BAD',
      summary: 'settlement_line · 100.50 VND',
    })
    assert.equal(decimalGarbage.amountVnd, null)
    assert.equal(decimalGarbage.kind, 'settlement')

    const mockFallback = parseEvidenceItem({
      source: 'Payment',
      record_id: 'PAY-000368',
      summary: 'VNPAY TXN-000362 thu thành công 931.000 ₫ lúc 11:12.',
      amount_vnd: 931_000,
    })
    assert.equal(mockFallback.kind, 'payment')
    assert.equal(mockFallback.amountVnd, 931_000)
    assert.equal(mockFallback.isLiveSummary, false)
    assert.equal(garbage.isLiveSummary, false)
    assert.equal(decimalGarbage.isLiveSummary, false)
  })
})

describe('buildMoneyFlow', () => {
  it('builds duplicate branch flow for live ORD-00373', () => {
    const order = baseOrder({
      order_id: 'ORD-00373',
      evidence: [
        { source: 'OMS', record_id: 'ORD-00373', summary: 'order · 931,000 VND' },
        {
          source: 'Payment',
          record_id: 'PAY-000368',
          summary: 'payment · 922,807 VND',
        },
        {
          source: 'Payment',
          record_id: 'PAY-000369',
          summary: 'payment · 922,807 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00203-001',
          summary: 'settlement_line · 931,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00203-002',
          summary: 'settlement_line · -8,193 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00203-003',
          summary: 'settlement_line · 931,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00203-004',
          summary: 'settlement_line · -8,193 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00203',
          summary: 'settlement · 1,845,614 VND',
        },
        {
          source: 'BankStatement',
          record_id: 'BNK-000512',
          summary: 'bank_credit · 1,845,614 VND',
        },
        { source: 'GL', record_id: 'JNL-00373:1', summary: 'gl · 922,807 VND' },
        { source: 'GL', record_id: 'ORD-00373', summary: 'ar · 0 VND' },
      ],
    })

    const flow = buildMoneyFlow(order)

    assert.equal(flow.layout, 'duplicate_branch')
    assert.equal(flow.orderDateVn, '14/09/2026')
    assert.equal(flow.orderValueVnd, 931_000)
    assert.deepEqual(flow.branches, [
      {
        recordId: 'PAY-000368',
        isDuplicate: false,
        grossVnd: 931_000,
        feeVnd: -8_193,
        netVnd: 922_807,
      },
      {
        recordId: 'PAY-000369',
        isDuplicate: true,
        grossVnd: 931_000,
        feeVnd: -8_193,
        netVnd: 922_807,
      },
    ])
    assert.equal(flow.receivedVnd, 1_845_614)
    assert.equal(flow.receivedIsNoneYet, false)
    assert.deepEqual(flow.receivedRecordIds, ['BNK-000512', 'STL-00203'])
    assert.equal(flow.batchNoteTotalVnd, null)
    assert.equal(flow.contractualNetVnd, 922_807)
    assert.deepEqual(flow.gap, {
      amountVnd: -922_807,
      tone: 'danger',
      status: 'overpaid',
      expectedPayoutDateVn: '15/09/2026',
    })
    assert.equal(flow.refundSuggestionVnd, 931_000)
    assert.equal(flow.requiresTwoApprovers, true)
    assert.equal(
      flow.evidenceRecords.some((rec) => rec.source === 'GL'),
      false,
    )
  })

  it('builds duplicate branch flow for mock ORD-00373 and hides unpaired branch fees', () => {
    const order = baseOrder({
      order_id: 'ORD-00373',
      evidence: [
        {
          source: 'OMS',
          record_id: 'ORD-00373',
          summary: 'Đơn WEB đã giao ngày 2026-09-15; khách phải trả 931.000 ₫.',
          amount_vnd: 931_000,
        },
        {
          source: 'Payment',
          record_id: 'PAY-000368',
          summary: 'VNPAY TXN-000362 thu thành công 931.000 ₫.',
          amount_vnd: 931_000,
        },
        {
          source: 'Payment',
          record_id: 'PAY-000369',
          summary: 'VNPAY TXN-000363 thu thành công 931.000 ₫ (thu trùng).',
          amount_vnd: 931_000,
          mismatch: true,
        },
        {
          source: 'Settlement',
          record_id: 'STL-00203',
          summary: 'VNPAY chi trả cả hai lần thu: 1.845.614 ₫.',
          amount_vnd: 1_845_614,
        },
        {
          source: 'BankStatement',
          record_id: 'BNK-000512',
          summary: 'Nhận 1.845.614 ₫ ngày 2026-09-15.',
          amount_vnd: 1_845_614,
        },
        {
          source: 'GL',
          record_id: 'JNL-00373',
          summary: 'Sổ chỉ ghi một lần thu.',
          amount_vnd: 922_807,
          mismatch: true,
        },
      ],
    })

    const flow = buildMoneyFlow(order)

    assert.equal(flow.layout, 'duplicate_branch')
    assert.deepEqual(flow.branches, [
      {
        recordId: 'PAY-000368',
        isDuplicate: false,
        grossVnd: 931_000,
        feeVnd: null,
        netVnd: null,
      },
      {
        recordId: 'PAY-000369',
        isDuplicate: true,
        grossVnd: 931_000,
        feeVnd: null,
        netVnd: null,
      },
    ])
    assert.equal(flow.receivedVnd, 1_845_614)
    assert.deepEqual(flow.receivedRecordIds, ['BNK-000512', 'STL-00203'])
    assert.equal(flow.refundSuggestionVnd, 931_000)
    assert.equal(flow.gap.amountVnd, -922_807)
    assert.equal(flow.gap.tone, 'danger')
    assert.equal(
      flow.evidenceRecords.some((rec) => rec.source === 'GL'),
      false,
    )
  })

  it('keeps order-level received amount and batch note for ORD-00700', () => {
    const order = baseOrder({
      order_id: 'ORD-00700',
      channel_code: 'SHOPEE',
      customer_payable_vnd: 923_000,
      fees: {
        processing_fee_vnd: 0,
        commission_vnd: 125_760,
        withholding_vnd: 0,
        shipping_merchant_vnd: 0,
      },
      contractual_net_vnd: 0,
      root_cause_code: 'CANCEL_NOT_REFUNDED',
      open_exposure_vnd: -797_240,
      approval_level: 2,
      changes_books: true,
      evidence: [
        { source: 'OMS', record_id: 'ORD-00700', summary: 'order · 923,000 VND' },
        {
          source: 'Settlement',
          record_id: 'STL-00700-001',
          summary: 'settlement_line · 923,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00700-002',
          summary: 'settlement_line · -125,760 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00700',
          summary: 'settlement · 1,958,200 VND',
        },
        {
          source: 'BankStatement',
          record_id: 'BNK-00700',
          summary: 'bank_credit · 1,958,200 VND',
        },
      ],
    })

    const flow = buildMoneyFlow(order)

    assert.equal(flow.layout, 'vertical')
    assert.equal(flow.orderValueVnd, 923_000)
    assert.equal(flow.deductionsVnd, -125_760)
    assert.equal(flow.receivedVnd, 797_240)
    assert.equal(flow.batchNoteTotalVnd, 1_958_200)
    assert.equal(flow.refundSuggestionVnd, 923_000)
    assert.equal(flow.contractualNetVnd, null)
    assert.equal(flow.gap.amountVnd, -797_240)
    assert.equal(flow.gap.tone, 'danger')
    assert.equal(flow.gap.status, 'overpaid')
  })

  it('builds COD carrier step and zero received for ORD-00985', () => {
    const order = baseOrder({
      order_id: 'ORD-00985',
      channel_code: 'WEB',
      customer_payable_vnd: 1_761_000,
      fees: {
        processing_fee_vnd: 0,
        commission_vnd: 0,
        withholding_vnd: 0,
        shipping_merchant_vnd: 37_415,
      },
      contractual_net_vnd: 1_723_585,
      root_cause_code: 'COD_NOT_REMITTED',
      open_exposure_vnd: 1_723_585,
      approval_level: 2,
      changes_books: false,
      evidence: [
        {
          source: 'OMS',
          record_id: 'ORD-00985',
          summary: 'order · 1,761,000 VND',
        },
        {
          source: 'COD',
          record_id: 'SHP-000065',
          summary: 'cod · 1,761,000 VND',
        },
      ],
    })

    const flow = buildMoneyFlow(order)

    assert.equal(flow.layout, 'vertical')
    assert.equal(flow.orderValueVnd, 1_761_000)
    assert.deepEqual(flow.codStep, {
      amountVnd: 1_761_000,
      recordIds: ['SHP-000065'],
    })
    assert.equal(flow.deductionsVnd, -37_415)
    assert.equal(flow.contractualNetVnd, 1_723_585)
    assert.equal(flow.receivedVnd, 0)
    assert.equal(flow.receivedIsNoneYet, true)
    assert.equal(flow.gap.amountVnd, 1_723_585)
    assert.equal(flow.gap.tone, 'warning')
    assert.equal(flow.gap.status, 'underpaid')
    assert.equal(flow.refundSuggestionVnd, null)
  })

  it('builds chargeback debit box and hides null contractual net for ORD-00436', () => {
    const order = baseOrder({
      order_id: 'ORD-00436',
      channel_code: 'WEB',
      customer_payable_vnd: 388_000,
      fees: {
        processing_fee_vnd: 10_670,
        commission_vnd: 0,
        withholding_vnd: 0,
        shipping_merchant_vnd: 0,
      },
      contractual_net_vnd: null,
      root_cause_code: 'CHARGEBACK',
      open_exposure_vnd: 488_000,
      approval_level: 1,
      changes_books: true,
      evidence: [
        {
          source: 'OMS',
          record_id: 'ORD-00436',
          summary: 'order · 388,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00436-001',
          summary: 'settlement_line · 388,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00436-002',
          summary: 'settlement_line · -10,670 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00436',
          summary: 'settlement · 377,330 VND',
        },
        {
          source: 'BankStatement',
          record_id: 'BNK-00436-CR',
          summary: 'bank_credit · 377,330 VND',
        },
        {
          source: 'BankStatement',
          record_id: 'BNK-00436-DB',
          summary: 'bank_debit · -488,000 VND',
        },
      ],
    })

    const flow = buildMoneyFlow(order)

    assert.equal(flow.layout, 'vertical')
    assert.equal(flow.orderValueVnd, 388_000)
    assert.equal(flow.deductionsVnd, -10_670)
    assert.deepEqual(flow.chargebackStep, {
      amountVnd: -488_000,
      recordIds: ['BNK-00436-DB'],
    })
    assert.equal(flow.receivedVnd, -110_670)
    assert.equal(flow.batchNoteTotalVnd, null)
    assert.equal(flow.contractualNetVnd, null)
    assert.equal(flow.gap.amountVnd, 488_000)
    assert.equal(flow.gap.tone, 'warning')
    assert.equal(flow.refundSuggestionVnd, null)
    assert.equal(flow.requiresTwoApprovers, false)
  })

  it('never invents numbers on garbage summaries and handles unknown received', () => {
    const order = baseOrder({
      order_id: 'ORD-GARBAGE',
      customer_payable_vnd: 500_000,
      fees: {
        processing_fee_vnd: 0,
        commission_vnd: 0,
        withholding_vnd: 0,
        shipping_merchant_vnd: 0,
      },
      contractual_net_vnd: null,
      root_cause_code: 'FEE_OVERCHARGE',
      open_exposure_vnd: 25_000,
      approval_level: 1,
      changes_books: false,
      evidence: [
        { source: 'OMS', record_id: 'ORD-GARBAGE', summary: 'nonsense 500k' },
        {
          source: 'Settlement',
          record_id: 'STL-X',
          summary: 'settlement_line · 1,23 VND',
        },
        {
          source: 'BankStatement',
          record_id: 'BNK-X',
          summary: 'bank_credit · ??? VND',
        },
        { source: 'COD', record_id: 'SHP-X', summary: 'cod · NaN VND' },
      ],
    })

    const flow = buildMoneyFlow(order)

    assert.equal(flow.receivedVnd, null)
    assert.equal(flow.receivedIsNoneYet, false)
    assert.equal(flow.codStep, null)
    assert.equal(flow.chargebackStep, null)
    assert.equal(flow.deductionsVnd, 0)
    assert.equal(flow.contractualNetVnd, null)
    assert.equal(flow.batchNoteTotalVnd, null)
    assert.equal(flow.refundSuggestionVnd, null)
  })

  it('handles IN_TRANSIT, book-only zero gap, positive extra lines, and unpaired duplicate fees', () => {
    const inTransit = buildMoneyFlow(
      baseOrder({
        root_cause_code: 'IN_TRANSIT',
        open_exposure_vnd: 0,
        expected_payout_date: '2026-12-08',
        changes_books: false,
        approval_level: 0,
        evidence: [],
      }),
    )
    assert.equal(inTransit.gap.tone, 'info')
    assert.equal(inTransit.gap.status, 'in_transit')
    assert.equal(inTransit.gap.expectedPayoutDateVn, '08/12/2026')
    assert.equal(inTransit.receivedVnd, 0)
    assert.equal(inTransit.receivedIsNoneYet, true)

    const bookOnly = buildMoneyFlow(
      baseOrder({
        root_cause_code: 'FEE_NOT_ACCRUED',
        open_exposure_vnd: 0,
        changes_books: true,
        evidence: [
          {
            source: 'Settlement',
            record_id: 'STL-1',
            summary: 'settlement_line · 500,000 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-2',
            summary: 'settlement_line · 50,000 VND',
          },
        ],
      }),
    )
    assert.equal(bookOnly.gap.tone, 'neutral')
    assert.equal(bookOnly.gap.status, 'books_only')
    assert.equal(bookOnly.deductionsVnd, 0)

    const subsidised = buildMoneyFlow(
      baseOrder({
        root_cause_code: 'PAYOUT_NETTING',
        customer_payable_vnd: 142_000,
        open_exposure_vnd: 15_000,
        evidence: [162_000, 20_000, -13_770, -2_130, -20_000, -15_000].map(
          (amount, index) => ({
            source: 'Settlement' as const,
            record_id: `STL-00513-00${index + 1}`,
            summary: `settlement_line · ${amount} VND`,
          }),
        ),
      }),
    )
    assert.equal(subsidised.addedVnd, 40_000)
    assert.equal(subsidised.receivedVnd, 131_100)
    assert.equal(
      subsidised.orderValueVnd +
        subsidised.addedVnd +
        subsidised.deductionsVnd,
      subsidised.receivedVnd,
    )

    const unpairedDup = buildMoneyFlow(
      baseOrder({
        root_cause_code: 'DUPLICATE_CAPTURE',
        evidence: [
          {
            source: 'Payment',
            record_id: 'PAY-1',
            summary: 'payment · 900,000 VND',
          },
          {
            source: 'Payment',
            record_id: 'PAY-2',
            summary: 'payment · 900,000 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-1',
            summary: 'settlement_line · 931,000 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-2',
            summary: 'settlement_line · -5,000 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-3',
            summary: 'settlement_line · -3,193 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-4',
            summary: 'settlement_line · 931,000 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-5',
            summary: 'settlement_line · -8,193 VND',
          },
        ],
      }),
    )
    assert.equal(unpairedDup.layout, 'duplicate_branch')
    assert.equal(unpairedDup.branches[0].feeVnd, null)
    assert.equal(unpairedDup.branches[1].feeVnd, null)
  })

  it('separates completed refund from deductions for ORD-00055 (REFUND_NOT_SYNCED)', () => {
    const order = baseOrder({
      order_id: 'ORD-00055',
      channel_code: 'WEB',
      customer_payable_vnd: 407_000,
      fees: {
        processing_fee_vnd: 7_163,
        commission_vnd: 0,
        withholding_vnd: 0,
        shipping_merchant_vnd: 0,
      },
      contractual_net_vnd: 399_837,
      root_cause_code: 'REFUND_NOT_SYNCED',
      open_exposure_vnd: 0,
      approval_level: 1,
      changes_books: true,
      evidence: [
        { source: 'OMS', record_id: 'ORD-00055', summary: 'order · 407,000 VND' },
        {
          source: 'Refund',
          record_id: 'RFD-00055',
          summary: 'refund · 407,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00055-001',
          summary: 'settlement_line · 407,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00055-002',
          summary: 'settlement_line · -7,163 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00055-003',
          summary: 'settlement_line · -407,000 VND',
        },
      ],
    })

    const flow = buildMoneyFlow(order)

    assert.equal(flow.layout, 'vertical')
    assert.equal(flow.orderValueVnd, 407_000)
    assert.equal(flow.deductionsVnd, -7_163)
    assert.deepEqual(flow.refundedStep, {
      amountVnd: -407_000,
      recordIds: ['RFD-00055'],
    })
    assert.equal(flow.receivedVnd, -7_163)
    assert.equal(flow.contractualNetVnd, null)
    assert.equal(flow.gap.status, 'books_only')
    assert.equal(flow.gap.tone, 'neutral')
    assert.equal(flow.gap.amountVnd, 0)
    assert.equal(flow.refundSuggestionVnd, null)

    // Negative refund evidence sign also matches -abs(refund).
    const negativeSignFlow = buildMoneyFlow({
      ...order,
      evidence: order.evidence.map((ev) =>
        ev.record_id === 'RFD-00055'
          ? { ...ev, summary: 'refund · -407,000 VND' }
          : ev,
      ),
    })
    assert.equal(negativeSignFlow.deductionsVnd, -7_163)
    assert.deepEqual(negativeSignFlow.refundedStep, {
      amountVnd: -407_000,
      recordIds: ['RFD-00055'],
    })

    // Refund evidence without a matching settlement line keeps deductions untouched.
    const unmatchedRefundLineFlow = buildMoneyFlow({
      ...order,
      evidence: [
        { source: 'OMS', record_id: 'ORD-00055', summary: 'order · 407,000 VND' },
        {
          source: 'Refund',
          record_id: 'RFD-00055',
          summary: 'refund · 407,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00055-001',
          summary: 'settlement_line · 407,000 VND',
        },
        {
          source: 'Settlement',
          record_id: 'STL-00055-002',
          summary: 'settlement_line · -7,163 VND',
        },
      ],
    })
    assert.equal(unmatchedRefundLineFlow.deductionsVnd, -7_163)
    assert.deepEqual(unmatchedRefundLineFlow.refundedStep, {
      amountVnd: -407_000,
      recordIds: ['RFD-00055'],
    })
    assert.equal(unmatchedRefundLineFlow.receivedVnd, 399_837)
  })

  it('omits batch note when multiple settlements exist and falls back only to a single bank credit', () => {
    const twoSettlements = buildMoneyFlow(
      baseOrder({
        order_id: 'ORD-00055',
        customer_payable_vnd: 407_000,
        root_cause_code: 'REFUND_NOT_SYNCED',
        open_exposure_vnd: 0,
        changes_books: true,
        evidence: [
          {
            source: 'Settlement',
            record_id: 'STL-00055-001',
            summary: 'settlement_line · 407,000 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-00055-002',
            summary: 'settlement_line · -7,163 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-00055-003',
            summary: 'settlement_line · -407,000 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-00010',
            summary: 'settlement · 733,855 VND',
          },
          {
            source: 'Settlement',
            record_id: 'STL-00011',
            summary: 'settlement · -407,000 VND',
          },
          {
            source: 'BankStatement',
            record_id: 'BNK-00010',
            summary: 'bank_credit · 733,855 VND',
          },
        ],
      }),
    )
    assert.equal(twoSettlements.batchNoteTotalVnd, null)

    const singleCreditNoSettlement = buildMoneyFlow(
      baseOrder({
        root_cause_code: 'FEE_NOT_ACCRUED',
        open_exposure_vnd: 0,
        changes_books: true,
        evidence: [
          {
            source: 'Settlement',
            record_id: 'STL-1-001',
            summary: 'settlement_line · 500,000 VND',
          },
          {
            source: 'BankStatement',
            record_id: 'BNK-1',
            summary: 'bank_credit · 1,250,000 VND',
          },
        ],
      }),
    )
    assert.equal(singleCreditNoSettlement.batchNoteTotalVnd, 1_250_000)

    const twoCreditsNoSettlement = buildMoneyFlow(
      baseOrder({
        root_cause_code: 'FEE_NOT_ACCRUED',
        open_exposure_vnd: 0,
        changes_books: true,
        evidence: [
          {
            source: 'Settlement',
            record_id: 'STL-1-001',
            summary: 'settlement_line · 500,000 VND',
          },
          {
            source: 'BankStatement',
            record_id: 'BNK-1',
            summary: 'bank_credit · 700,000 VND',
          },
          {
            source: 'BankStatement',
            record_id: 'BNK-2',
            summary: 'bank_credit · 550,000 VND',
          },
        ],
      }),
    )
    assert.equal(twoCreditsNoSettlement.batchNoteTotalVnd, null)
  })

  it('marks TRANSFER_UNMATCHED and evidence-less ORDER_MAPPING_ERROR as unmatched, but not POS cash orders', () => {
    const transferUnmatched = buildMoneyFlow(
      baseOrder({
        order_id: 'ORD-TR-1',
        root_cause_code: 'TRANSFER_UNMATCHED',
        open_exposure_vnd: 0,
        changes_books: false,
        evidence: [
          { source: 'OMS', record_id: 'ORD-TR-1', summary: 'order · 500,000 VND' },
          {
            source: 'Payment',
            record_id: 'PAY-TR-1',
            summary: 'payment · 500,000 VND',
          },
        ],
      }),
    )
    assert.equal(transferUnmatched.receivedVnd, null)
    assert.equal(transferUnmatched.gap.status, 'unmatched')
    assert.equal(transferUnmatched.gap.tone, 'warning')
    assert.equal(transferUnmatched.gap.amountVnd, 0)

    const mappingUnmatched = buildMoneyFlow(
      baseOrder({
        order_id: 'ORD-MAP-1',
        root_cause_code: 'ORDER_MAPPING_ERROR',
        open_exposure_vnd: 0,
        changes_books: true,
        evidence: [
          { source: 'OMS', record_id: 'ORD-MAP-1', summary: 'order · 500,000 VND' },
        ],
      }),
    )
    assert.equal(mappingUnmatched.receivedVnd, null)
    assert.equal(mappingUnmatched.gap.status, 'unmatched')
    assert.equal(mappingUnmatched.gap.tone, 'warning')

    const posCashMatched = buildMoneyFlow(
      baseOrder({
        order_id: 'ORD-POS-1',
        channel_code: 'POS',
        customer_payable_vnd: 250_000,
        root_cause_code: 'NONE',
        open_exposure_vnd: 0,
        changes_books: false,
        evidence: [
          { source: 'OMS', record_id: 'ORD-POS-1', summary: 'order · 250,000 VND' },
          {
            source: 'Payment',
            record_id: 'PAY-POS-1',
            summary: 'payment · 250,000 VND',
          },
        ],
      }),
    )
    assert.equal(posCashMatched.receivedVnd, null)
    assert.notEqual(posCashMatched.gap.status, 'unmatched')
    assert.equal(posCashMatched.gap.status, 'balanced')

    const posCashWithPaymentAndOtherCause = buildMoneyFlow(
      baseOrder({
        order_id: 'ORD-POS-2',
        channel_code: 'POS',
        customer_payable_vnd: 250_000,
        root_cause_code: 'ORDER_MAPPING_ERROR',
        open_exposure_vnd: 0,
        changes_books: true,
        evidence: [
          { source: 'OMS', record_id: 'ORD-POS-2', summary: 'order · 250,000 VND' },
          {
            source: 'Payment',
            record_id: 'PAY-POS-2',
            summary: 'payment · 250,000 VND',
          },
        ],
      }),
    )
    assert.notEqual(posCashWithPaymentAndOtherCause.gap.status, 'unmatched')
    assert.equal(posCashWithPaymentAndOtherCause.gap.status, 'books_only')
  })

  it('exposes cashDrawerStep for CASH_DRAWER_SHORT and does not mark it unmatched', () => {
    const cashDrawer = buildMoneyFlow(
      baseOrder({
        order_id: 'ORD-CASH-1',
        channel_code: 'POS',
        customer_payable_vnd: 180_000,
        fees: {
          processing_fee_vnd: 0,
          commission_vnd: 0,
          withholding_vnd: 0,
          shipping_merchant_vnd: 0,
        },
        contractual_net_vnd: 180_000,
        root_cause_code: 'CASH_DRAWER_SHORT',
        open_exposure_vnd: 10_000,
        approval_level: 1,
        changes_books: true,
        evidence: [
          { source: 'OMS', record_id: 'ORD-CASH-1', summary: 'order · 180,000 VND' },
          {
            source: 'Settlement',
            record_id: 'MCH-001:2026-10-19',
            summary: 'cash_drawer · -10,000 VND',
          },
        ],
      }),
    )
    assert.deepEqual(cashDrawer.cashDrawerStep, {
      amountVnd: -10_000,
      recordIds: ['MCH-001:2026-10-19'],
    })
    assert.equal(cashDrawer.gap.status, 'underpaid')
    assert.equal(cashDrawer.gap.tone, 'warning')

    const cashDrawerZeroExposure = buildMoneyFlow(
      baseOrder({
        order_id: 'ORD-CASH-2',
        channel_code: 'POS',
        root_cause_code: 'CASH_DRAWER_SHORT',
        open_exposure_vnd: 0,
        changes_books: true,
        evidence: [
          {
            source: 'Settlement',
            record_id: 'MCH-001:2026-10-19',
            summary: 'cash_drawer · -10,000 VND',
          },
        ],
      }),
    )
    assert.deepEqual(cashDrawerZeroExposure.cashDrawerStep, {
      amountVnd: -10_000,
      recordIds: ['MCH-001:2026-10-19'],
    })
    assert.notEqual(cashDrawerZeroExposure.gap.status, 'unmatched')
  })
})
