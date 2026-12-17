import type { ProposalRepository, RevenueRepository } from '../application/ports.ts'
import {
  approveProposal,
  createProposal,
  ProposalRuleError,
  rejectProposal,
} from '../domain/proposals.ts'
import type {
  ActionProposal,
  ApprovalDecisionRequest,
  CreateProposalRequest,
  RejectDecisionRequest,
} from '../domain/types.ts'
import { defaultBrowserStorage, type StorageLike } from './browserConsentStorage.ts'

const KEY = 'dosana:proposals:v1'

function nowIso(): string {
  // Giờ Việt Nam dạng +07:00 như Backend trả về.
  const d = new Date(Date.now() + 7 * 3600_000)
  return d.toISOString().replace(/\.\d{3}Z$/, '+07:00')
}

/**
 * Chế độ mock (chưa có VITE_API_URL): lưu đề xuất trong trình duyệt, áp đúng luật Maker–Checker của domain.
 * shortcut: dữ liệu chỉ nằm trên máy này, đổi sang HttpProposalRepository khi Backend B2 deploy.
 */
export class BrowserProposalRepository implements ProposalRepository {
  private readonly revenueRepo: RevenueRepository
  private readonly storageProvider: () => StorageLike | null

  constructor(
    revenueRepo: RevenueRepository,
    storageProvider: () => StorageLike | null = defaultBrowserStorage,
  ) {
    this.revenueRepo = revenueRepo
    this.storageProvider = storageProvider
  }

  private readAll(): ActionProposal[] {
    try {
      const raw = this.storageProvider()?.getItem(KEY)
      const parsed: unknown = raw ? JSON.parse(raw) : []
      return Array.isArray(parsed) ? (parsed as ActionProposal[]) : []
    } catch {
      return []
    }
  }

  private writeAll(items: ActionProposal[]): void {
    this.storageProvider()?.setItem(KEY, JSON.stringify(items))
  }

  private update(actionId: string, fn: (p: ActionProposal) => ActionProposal): ActionProposal {
    const all = this.readAll()
    const idx = all.findIndex((p) => p.action_id === actionId)
    if (idx < 0) throw new ProposalRuleError(404, 'Không tìm thấy đề xuất.')
    const next = fn(all[idx])
    all[idx] = next
    this.writeAll(all)
    return next
  }

  async list(merchantId: string): Promise<ActionProposal[]> {
    return this.readAll().filter((p) => p.merchant_id === merchantId)
  }

  async create(orderId: string, request: CreateProposalRequest): Promise<ActionProposal> {
    const order = await this.revenueRepo.getOrder(orderId)
    const all = this.readAll()
    const stamp = nowIso()
    const id = `ACT-${stamp.slice(0, 10).replaceAll('-', '')}-${String(all.length + 1).padStart(4, '0')}`
    const created = createProposal(order, request, all, id, stamp)
    this.writeAll([...all, created])
    return created
  }

  async approve(actionId: string, request: ApprovalDecisionRequest): Promise<ActionProposal> {
    return this.update(actionId, (p) => approveProposal(p, request, nowIso()))
  }

  async reject(actionId: string, request: RejectDecisionRequest): Promise<ActionProposal> {
    return this.update(actionId, (p) => rejectProposal(p, request))
  }
}
