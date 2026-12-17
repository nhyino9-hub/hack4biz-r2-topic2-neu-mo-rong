import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  approveProposal,
  createProposal,
  ProposalRuleError,
  rejectProposal,
} from './proposals.ts'
import type { OrderDetail } from './types.ts'

const NOW = '2026-12-17T09:00:00+07:00'

function order(overrides: Partial<OrderDetail> = {}): OrderDetail {
  return {
    order_id: 'ORD-00047',
    merchant_id: 'MCH-018',
    channel_code: 'WEB',
    order_time: '2026-09-02T11:05:28+07:00',
    gmv_vnd: 411000,
    seller_basis_vnd: 411000,
    customer_payable_vnd: 436000,
    fees: { processing_fee_vnd: 17540, commission_vnd: 0, withholding_vnd: 0, shipping_merchant_vnd: 0 },
    contractual_net_vnd: 418460,
    expected_payout_date: '2026-09-14',
    root_cause_code: 'COD_NOT_REMITTED',
    open_exposure_vnd: 418460,
    approval_level: 1,
    changes_books: false,
    owner_team: 'carrier_ops',
    evidence: [{ source: 'OMS', record_id: 'ORD-00047', summary: 'x' }],
    ...overrides,
  }
}

const make = (o = order()) =>
  createProposal(o, { maker_name: 'Kế toán A', action_type: 'claim', note: null, draft_content: null }, [], 'ACT-1', NOW)

function rejectsWith(fn: () => unknown, status: number) {
  assert.throws(fn, (e: unknown) => e instanceof ProposalRuleError && e.status === status)
}

describe('proposals (Maker–Checker)', () => {
  it('ORD-00047 needs one approver and is approved in one step', () => {
    const p = make()
    assert.equal(p.approval_level, 1)
    assert.equal(approveProposal(p, { approver_name: 'Chủ shop B', note: null }, NOW).status, 'APPROVED')
  })

  it('amount above 1,000,000 VND needs a second, different approver', () => {
    const p = make(order({ open_exposure_vnd: 1_200_000 }))
    assert.equal(p.approval_level, 2)
    const step1 = approveProposal(p, { approver_name: 'Người duyệt 1', note: null }, NOW)
    assert.equal(step1.status, 'PENDING_APPROVAL')
    rejectsWith(() => approveProposal(step1, { approver_name: ' người  duyệt 1 ', note: null }, NOW), 400)
    assert.equal(approveProposal(step1, { approver_name: 'Người duyệt 2', note: null }, NOW).status, 'APPROVED')
  })

  it('changes_books forces two levels even for small amounts', () => {
    const p = createProposal(order({ open_exposure_vnd: 0, changes_books: true, root_cause_code: 'X' }), { maker_name: 'A', action_type: 'journal', note: null, draft_content: null }, [], 'ACT-3', NOW)
    assert.equal(p.approval_level, 2)
  })

  it('blocks maker self-approval, in-transit orders, duplicates and wrong action types', () => {
    rejectsWith(() => approveProposal(make(), { approver_name: 'kế toán a', note: null }, NOW), 400)
    rejectsWith(() => make(order({ root_cause_code: 'IN_TRANSIT' })), 409)
    rejectsWith(
      () => createProposal(order(), { maker_name: 'A', action_type: 'claim', note: null, draft_content: null }, [make()], 'ACT-2', NOW),
      409,
    )
    rejectsWith(
      () => createProposal(order(), { maker_name: 'A', action_type: 'refund', note: null, draft_content: null }, [], 'ACT-2', NOW),
      409,
    )
  })

  it('rejection requires a reason and keeps approver 1 stamp', () => {
    const step1 = approveProposal(make(order({ open_exposure_vnd: 2_000_000 })), { approver_name: 'D1', note: null }, NOW)
    rejectsWith(() => rejectProposal(step1, { approver_name: 'D2', reason: '  ' }), 422)
    const r = rejectProposal(step1, { approver_name: 'D2', reason: 'Thiếu chứng từ' })
    assert.equal(r.status, 'REJECTED')
    assert.equal(r.approver_1_name, 'D1')
  })
})
