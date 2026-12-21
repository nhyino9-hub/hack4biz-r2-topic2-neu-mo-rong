import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { DemoActor, OrderDetail, ProposalView } from './types.ts'
import {
  filterDemoActorsByMerchant,
  hasProposalAction,
  nextPendingApprovalLevel,
  pickDefaultActor,
  requiresSecondApprover,
  sameApprover,
  uniqueDemoActorChoices,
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

const ACTORS: DemoActor[] = [
  {
    actor_id: 'mch018_submitter',
    display_name: 'Kế toán viên demo',
    role: 'SUBMITTER',
    merchant_id: 'MCH-018',
  },
  {
    actor_id: 'acc_staff_01',
    display_name: 'Kế toán viên demo',
    role: 'SUBMITTER',
    merchant_id: 'MCH-018',
  },
  {
    actor_id: 'acc_lead_01',
    display_name: 'Kế toán trưởng demo',
    role: 'APPROVER_L1',
    merchant_id: 'MCH-018',
  },
  {
    actor_id: 'owner_01',
    display_name: 'Chủ cửa hàng demo',
    role: 'APPROVER_L2',
    merchant_id: 'MCH-018',
  },
  {
    actor_id: 'other_submitter',
    display_name: 'Kế toán viên cửa hàng khác',
    role: 'SUBMITTER',
    merchant_id: 'MCH-011',
  },
]

function proposal(overrides: Partial<ProposalView> = {}): ProposalView {
  return {
    action_id: 'ACT-00047-01',
    order_id: 'ORD-00047',
    amount_vnd: 2450000,
    approval_level: 2,
    changes_books: true,
    status: 'PENDING_APPROVAL',
    stale: false,
    version: 2,
    execution: 'advisory_only',
    submitted_by: null,
    approvals: [],
    next_actions: [],
    ...overrides,
  }
}

function order(overrides: Partial<OrderDetail> = {}): OrderDetail {
  return {
    order_id: 'ORD-00047',
    merchant_id: 'MCH-018',
    channel_code: 'WEB',
    order_time: '2026-11-20T14:32:00+07:00',
    gmv_vnd: 3200000,
    seller_basis_vnd: 3000000,
    customer_payable_vnd: 3150000,
    fees: {
      processing_fee_vnd: 47250,
      commission_vnd: 30000,
      withholding_vnd: 15000,
      shipping_merchant_vnd: 0,
    },
    contractual_net_vnd: 2907750,
    expected_payout_date: '2026-11-27',
    root_cause_code: 'DUPLICATE_CAPTURE',
    open_exposure_vnd: 2450000,
    approval_level: 2,
    changes_books: true,
    owner_team: 'Cash Accounting',
    evidence: [],
    ...overrides,
  }
}

describe('demo actor selection helpers', () => {
  it('filters demo actors by merchant_id', () => {
    const filtered = filterDemoActorsByMerchant(ACTORS, 'MCH-018')
    assert.equal(filtered.length, 4)
    assert.ok(filtered.every((actor) => actor.merchant_id === 'MCH-018'))
  })

  it('deduplicates role + display_name duplicate roster entries', () => {
    const unique = uniqueDemoActorChoices(ACTORS)
    assert.deepEqual(
      unique.map((actor) => actor.actor_id),
      ['mch018_submitter', 'acc_lead_01', 'owner_01', 'other_submitter'],
    )
  })

  it('keeps actors with the same legacy role and name when assigned different role_id', () => {
    const unique = uniqueDemoActorChoices([
      {
        ...ACTORS[3],
        role_id: 'mch018_role_ops_lead',
        role_name: 'Trưởng vận hành',
      },
      {
        ...ACTORS[3],
        actor_id: 'owner_02',
        role_id: 'mch018_role_owner',
        role_name: 'Chủ shop',
      },
    ])
    assert.deepEqual(
      unique.map((actor) => actor.actor_id),
      ['owner_01', 'owner_02'],
    )
  })

  it('picks SUBMITTER for PROPOSED proposal', () => {
    const merchantActors = filterDemoActorsByMerchant(ACTORS, 'MCH-018')
    const picked = pickDefaultActor(
      order({ proposal: proposal({ status: 'PROPOSED' }) }),
      merchantActors,
    )
    assert.equal(picked?.role, 'SUBMITTER')
  })

  it('picks APPROVER_L1 when PENDING_APPROVAL has no decision yet', () => {
    const merchantActors = filterDemoActorsByMerchant(ACTORS, 'MCH-018')
    const picked = pickDefaultActor(
      order({ proposal: proposal({ approvals: [] }) }),
      merchantActors,
    )
    assert.equal(picked?.role, 'APPROVER_L1')
  })

  it('picks APPROVER_L2 when PENDING_APPROVAL already has level 1 decision', () => {
    const merchantActors = filterDemoActorsByMerchant(ACTORS, 'MCH-018')
    const picked = pickDefaultActor(
      order({
        proposal: proposal({
          approvals: [
            {
              level: 1,
              actor_id: 'acc_lead_01',
              display_name: 'Kế toán trưởng demo',
              decision: 'APPROVED',
              created_at: '2026-12-17T09:30:00+07:00',
            },
          ],
        }),
      }),
      merchantActors,
    )
    assert.equal(picked?.role, 'APPROVER_L2')
  })

  it('falls back safely when preferred role is absent from roster', () => {
    const picked = pickDefaultActor(order(), [ACTORS[2]])
    assert.equal(picked?.actor_id, 'acc_lead_01')
    assert.equal(pickDefaultActor(order(), []), null)
  })

  it('computes next pending approval level from existing decisions', () => {
    assert.equal(nextPendingApprovalLevel(null), 1)
    assert.equal(nextPendingApprovalLevel(proposal({ approvals: [] })), 1)
    assert.equal(
      nextPendingApprovalLevel(
        proposal({
          approvals: [
            {
              level: 1,
              actor_id: 'acc_lead_01',
              display_name: 'Kế toán trưởng demo',
              decision: 'APPROVED',
              created_at: '2026-12-17T09:30:00+07:00',
            },
          ],
        }),
      ),
      2,
    )
  })

  it('reads server next_actions without inventing actions', () => {
    assert.equal(hasProposalAction(order(), 'submit'), false)
    assert.equal(
      hasProposalAction(order({ next_actions: ['submit', 'explain'] }), 'submit'),
      true,
    )
    assert.equal(
      hasProposalAction(order({ next_actions: ['submit', 'explain'] }), 'approve'),
      false,
    )
  })
})
