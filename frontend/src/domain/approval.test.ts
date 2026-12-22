import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  canManualCloseOrder,
  defaultApprovalPolicy,
  formatIsoDateTimeToVn,
  formatIsoDateToVn,
  requiresSecondApprover,
  sameApprover,
  validateManualCloseReason,
} from './approval.ts'

describe('requiresSecondApprover', () => {
  it('returns false at the exact 1,000,000 VND threshold when books are unchanged', () => {
    assert.equal(requiresSecondApprover(1_000_000, false), false)
  })

  it('returns true when positive amount exceeds 1,000,000 VND', () => {
    assert.equal(requiresSecondApprover(1_000_001, false), true)
  })

  it('returns true when negative amount magnitude exceeds 1,000,000 VND', () => {
    assert.equal(requiresSecondApprover(-1_000_001, false), true)
  })

  it('returns true when changes_books is true even below the threshold', () => {
    assert.equal(requiresSecondApprover(922_807, true), true)
  })

  it('returns false when amount is 0 and books are unchanged', () => {
    assert.equal(requiresSecondApprover(0, false), false)
  })

  it('fails safe and requires second approver on NaN or non-finite amount', () => {
    assert.equal(requiresSecondApprover(Number.NaN, false), true)
    assert.equal(requiresSecondApprover(Number.POSITIVE_INFINITY, false), true)
  })
})

describe('sameApprover', () => {
  it('returns true for NFC vs NFD Vietnamese names', () => {
    const nfc = 'Nguyễn Văn A'.normalize('NFC')
    const nfd = 'Nguyễn Văn A'.normalize('NFD')
    assert.equal(sameApprover(nfc, nfd), true)
  })

  it('returns true when names differ only by repeated whitespace', () => {
    assert.equal(sameApprover('Nguyễn  Văn   A', 'Nguyễn Văn A'), true)
  })

  it('returns false for different approver names', () => {
    assert.equal(sameApprover('A', 'B'), false)
  })

  it('returns false when inputs are empty or whitespace-only', () => {
    assert.equal(sameApprover('', ''), false)
    assert.equal(sameApprover('   ', ' '), false)
  })

  it('compares case-insensitively including Vietnamese Đ/đ and trims outer whitespace', () => {
    assert.equal(sameApprover('  Đỗ Nguyễn Văn A  ', 'đỗ nguyễn văn a'), true)
  })

  it('strips zero-width Unicode format characters to prevent bypass', () => {
    assert.equal(sameApprover('Nguyễn\u200b Văn A', 'Nguyễn Văn A'), true)
  })
})

describe('Package 3 sole-owner policy & manual close domain rules', () => {
  it('selects SOLE_OWNER_2STEP for household and DUAL_CONTROL for company', () => {
    assert.equal(defaultApprovalPolicy('household'), 'SOLE_OWNER_2STEP')
    assert.equal(defaultApprovalPolicy('company'), 'DUAL_CONTROL')
  })

  it('restricts manual close to merchant_owner and blocks forbidden root causes', () => {
    const acctRes = canManualCloseOrder(
      { root_cause_code: 'SETTLEMENT_LATE', open_exposure_vnd: 500_000 },
      'accountant',
      false,
    )
    assert.equal(acctRes.allowed, false)
    assert.equal(acctRes.reason?.includes('merchant_owner'), false)
    assert.equal(
      canManualCloseOrder(
        { root_cause_code: 'SETTLEMENT_LATE', open_exposure_vnd: 500_000 },
        'rm_vpbank',
        false,
      ).allowed,
      false,
    )
    for (const forbidden of [
      'IN_TRANSIT',
      'NONE',
      'DUPLICATE_CAPTURE',
      'CANCEL_NOT_REFUNDED',
    ]) {
      const blocked = canManualCloseOrder(
        { root_cause_code: forbidden, open_exposure_vnd: 500_000 },
        'merchant_owner',
        false,
      )
      assert.equal(blocked.allowed, false)
      assert.equal(blocked.reason?.includes('IN_TRANSIT'), false)
      assert.equal(blocked.reason?.includes('DUPLICATE_CAPTURE'), false)
    }
    const eligibleSmall = canManualCloseOrder(
      { root_cause_code: 'FEE_OVERCHARGE', open_exposure_vnd: 95_000 },
      'merchant_owner',
      false,
    )
    assert.equal(eligibleSmall.allowed, true)
    assert.equal(eligibleSmall.requiresStep2, false)

    const eligibleLarge = canManualCloseOrder(
      { root_cause_code: 'SETTLEMENT_LATE', open_exposure_vnd: 1_500_000 },
      'merchant_owner',
      false,
    )
    assert.equal(eligibleLarge.allowed, true)
    assert.equal(eligibleLarge.requiresStep2, true)
  })

  it('validates manual close reason length between 5 and 500 chars', () => {
    assert.notEqual(validateManualCloseReason('ok'), null)
    assert.equal(validateManualCloseReason('Đã đối chiếu biên bản sàn'), null)
    assert.notEqual(validateManualCloseReason('a'.repeat(501)), null)
  })

  it('formats ISO YYYY-MM-DD dates to DD/MM/YYYY safely', () => {
    assert.equal(formatIsoDateToVn('2026-12-05'), '05/12/2026')
    assert.equal(formatIsoDateToVn(''), '02/12/2026')
  })

  it('formats ISO timestamps to DD/MM/YYYY HH:mm using wall-clock parts', () => {
    assert.equal(
      formatIsoDateTimeToVn('2026-09-02T11:05:28+07:00'),
      '02/09/2026 11:05',
    )
    assert.equal(formatIsoDateTimeToVn('2026-09-02T11:05:28Z'), '02/09/2026 11:05')
    assert.equal(formatIsoDateTimeToVn('not-a-timestamp'), 'not-a-timestamp')
    assert.equal(formatIsoDateTimeToVn('2026-09-02'), '2026-09-02')
  })
})
