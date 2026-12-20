import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { requiresSecondApprover, sameApprover } from './approval.ts'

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
