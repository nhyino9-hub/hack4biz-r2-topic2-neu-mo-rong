import { requiresSecondApprover, sameApprover } from './approval.ts'
import type {
  ActionProposal,
  ApprovalDecisionRequest,
  CreateProposalRequest,
  OrderDetail,
  ProposalActionType,
  RejectDecisionRequest,
} from './types.ts'

// Luật Maker–Checker dùng chung cho adapter mô phỏng; khớp quy tắc Nhóm B trong API_SPEC.md.

export class ProposalRuleError extends Error {
  readonly status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

export const ACTION_TYPE_LABEL: Record<ProposalActionType, string> = {
  claim: 'Khiếu nại / truy thu',
  refund: 'Hoàn tiền cho khách',
  journal: 'Bút toán sửa sổ',
  investigate: 'Kiểm tra thủ công',
}

export function defaultActionType(
  openExposureVnd: number,
  changesBooks: boolean,
): ProposalActionType {
  if (openExposureVnd > 0) return 'claim'
  if (openExposureVnd < 0) return 'refund'
  return changesBooks ? 'journal' : 'investigate'
}

export function isActionTypeAllowed(
  type: ProposalActionType,
  openExposureVnd: number,
  changesBooks: boolean,
): boolean {
  switch (type) {
    case 'claim':
      return openExposureVnd > 0
    case 'refund':
      return openExposureVnd < 0
    case 'journal':
      return changesBooks
    case 'investigate':
      return openExposureVnd === 0 && !changesBooks
  }
}

function requireName(name: string, label: string): string {
  const trimmed = name.normalize('NFC').replace(/\p{Cf}+/gu, '').trim()
  if (!trimmed) throw new ProposalRuleError(422, `Cần nhập ${label}.`)
  return trimmed
}

export function createProposal(
  order: OrderDetail,
  request: CreateProposalRequest,
  existing: readonly ActionProposal[],
  actionId: string,
  nowIso: string,
): ActionProposal {
  const maker = requireName(request.maker_name, 'tên người lập đề xuất')
  if (order.root_cause_code === 'IN_TRANSIT' || order.root_cause_code === 'NONE') {
    throw new ProposalRuleError(409, 'Đơn đang trong hạn quyết toán — chưa được lập đề xuất.')
  }
  const active = existing.some(
    (p) => p.order_id === order.order_id && p.status !== 'REJECTED',
  )
  if (active) {
    throw new ProposalRuleError(409, 'Đơn này đã có đề xuất đang xử lý.')
  }
  if (!isActionTypeAllowed(request.action_type, order.open_exposure_vnd, order.changes_books)) {
    throw new ProposalRuleError(409, 'Loại hành động không khớp với bản chất khoản lệch.')
  }
  const needsTwo =
    order.approval_level === 2 ||
    requiresSecondApprover(order.open_exposure_vnd, order.changes_books)
  return {
    action_id: actionId,
    order_id: order.order_id,
    merchant_id: order.merchant_id,
    root_cause_code: order.root_cause_code,
    action_type: request.action_type,
    amount_vnd: order.open_exposure_vnd,
    owner_team: order.owner_team,
    approval_level: needsTwo ? 2 : 1,
    changes_books: order.changes_books,
    status: 'PROPOSED',
    maker_name: maker,
    note: request.note?.trim() || null,
    draft_content: request.draft_content,
    approver_1_name: null,
    approver_1_at: null,
    approver_2_name: null,
    approver_2_at: null,
    rejected_by: null,
    rejection_reason: null,
    source_record_ids: order.evidence.map((e) => e.record_id),
    created_at: nowIso,
  }
}

export function approveProposal(
  proposal: ActionProposal,
  request: ApprovalDecisionRequest,
  nowIso: string,
): ActionProposal {
  const approver = requireName(request.approver_name, 'tên người duyệt')
  if (proposal.status !== 'PROPOSED' && proposal.status !== 'PENDING_APPROVAL') {
    throw new ProposalRuleError(409, 'Đề xuất này đã được xử lý xong.')
  }
  if (sameApprover(proposal.maker_name, approver)) {
    throw new ProposalRuleError(400, 'Người duyệt phải khác người lập đề xuất.')
  }
  if (proposal.status === 'PROPOSED') {
    return {
      ...proposal,
      approver_1_name: approver,
      approver_1_at: nowIso,
      status: proposal.approval_level === 2 ? 'PENDING_APPROVAL' : 'APPROVED',
    }
  }
  if (sameApprover(proposal.approver_1_name ?? '', approver)) {
    throw new ProposalRuleError(400, 'Người duyệt cấp 2 phải khác người duyệt cấp 1.')
  }
  return {
    ...proposal,
    approver_2_name: approver,
    approver_2_at: nowIso,
    status: 'APPROVED',
  }
}

export function rejectProposal(
  proposal: ActionProposal,
  request: RejectDecisionRequest,
): ActionProposal {
  const approver = requireName(request.approver_name, 'tên người từ chối')
  const reason = request.reason.trim()
  if (!reason) throw new ProposalRuleError(422, 'Cần nhập lý do từ chối.')
  if (proposal.status !== 'PROPOSED' && proposal.status !== 'PENDING_APPROVAL') {
    throw new ProposalRuleError(409, 'Đề xuất này đã được xử lý xong.')
  }
  if (sameApprover(proposal.maker_name, approver)) {
    throw new ProposalRuleError(400, 'Người duyệt phải khác người lập đề xuất.')
  }
  return { ...proposal, status: 'REJECTED', rejected_by: approver, rejection_reason: reason }
}

export function approvalStepLabel(p: ActionProposal): string {
  switch (p.status) {
    case 'PROPOSED':
      return p.approval_level === 2 ? 'Chờ người duyệt cấp 1/2' : 'Chờ người duyệt'
    case 'PENDING_APPROVAL':
      return 'Chờ người duyệt thứ hai'
    case 'APPROVED':
      return 'Đã duyệt'
    case 'REJECTED':
      return 'Đã từ chối'
  }
}
