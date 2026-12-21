import type {
  DemoActor,
  DemoRole,
  OrderDetail,
  ProposalAction,
  ProposalDecision,
  ProposalStatus,
  ProposalView,
} from './types.ts'

export const MAKER_CHECKER_THRESHOLD_VND = 1_000_000

export function requiresSecondApprover(
  amount: number,
  changesBooks: boolean,
): boolean {
  if (!Number.isFinite(amount)) return true
  return Math.abs(amount) > MAKER_CHECKER_THRESHOLD_VND || changesBooks
}

function normalizeApproverName(name: string): string {
  return name
    .normalize('NFC')
    .replace(/\p{Cf}+/gu, '')
    .trim()
    .replace(/\s+/g, ' ')
    .toLocaleLowerCase('vi')
}

export function sameApprover(a: string, b: string): boolean {
  const normA = normalizeApproverName(a)
  const normB = normalizeApproverName(b)
  return normA.length > 0 && normA === normB
}

const ROLE_LABEL_VI: Record<DemoRole, string> = {
  SUBMITTER: 'Người lập',
  APPROVER_L1: 'Người duyệt 1',
  APPROVER_L2: 'Người duyệt 2',
}

const PROPOSAL_STATUS_LABEL_VI: Record<ProposalStatus, string> = {
  PROPOSED: 'Đã đề xuất',
  PENDING_APPROVAL: 'Chờ phê duyệt',
  APPROVED: 'Đã duyệt',
  REJECTED: 'Không duyệt',
}

export function demoRoleLabelVi(role: string): string {
  return ROLE_LABEL_VI[role as DemoRole] ?? role
}

export function proposalStatusLabelVi(status: ProposalStatus): string {
  return PROPOSAL_STATUS_LABEL_VI[status]
}

export function approvalDecisionLabelVi(decision: ProposalDecision): string {
  return decision === 'APPROVED' ? 'Đã duyệt' : 'Không duyệt'
}

export function filterDemoActorsByMerchant(
  actors: DemoActor[],
  merchantId: string,
): DemoActor[] {
  return actors.filter((actor) => actor.merchant_id === merchantId)
}

export function uniqueDemoActorChoices(actors: DemoActor[]): DemoActor[] {
  const seen = new Set<string>()
  return actors.filter((actor) => {
    const roleKey = actor.role_id?.trim() || actor.role
    const key = `${roleKey}|${actor.display_name}`
    if (seen.has(key)) return false
    seen.add(key)
    return true
  })
}

export function nextPendingApprovalLevel(
  proposal: ProposalView | null | undefined,
): 1 | 2 {
  return proposal && proposal.approvals.length > 0 ? 2 : 1
}

export function pickDefaultActor(
  order: Pick<OrderDetail, 'root_cause_code' | 'proposal'>,
  actors: DemoActor[],
): DemoActor | null {
  if (actors.length === 0) return null

  const proposal = order.proposal ?? null
  let preferredRole: DemoRole = 'SUBMITTER'
  if (order.root_cause_code === 'IN_TRANSIT' || !proposal) {
    preferredRole = 'SUBMITTER'
  } else if (proposal.status === 'PROPOSED') {
    preferredRole = 'SUBMITTER'
  } else if (proposal.status === 'PENDING_APPROVAL') {
    preferredRole =
      nextPendingApprovalLevel(proposal) === 1 ? 'APPROVER_L1' : 'APPROVER_L2'
  } else {
    preferredRole = 'SUBMITTER'
  }

  const roles: DemoRole[] = [
    preferredRole,
    'SUBMITTER',
    'APPROVER_L1',
    'APPROVER_L2',
  ]
  for (const role of roles) {
    const found = actors.find((actor) => actor.role === role)
    if (found) return found
  }
  return actors[0]
}

export function hasProposalAction(
  order: Pick<OrderDetail, 'next_actions'>,
  action: ProposalAction,
): boolean {
  return (order.next_actions ?? []).includes(action)
}

export function createIdempotencyKey(): string {
  const cryptoApi = globalThis.crypto
  if (cryptoApi && typeof cryptoApi.randomUUID === 'function') {
    return cryptoApi.randomUUID()
  }
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (char) => {
    const random = Math.floor(Math.random() * 16)
    const value = char === 'x' ? random : (random & 0x3) | 0x8
    return value.toString(16)
  })
}
