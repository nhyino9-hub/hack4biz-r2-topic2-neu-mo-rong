import type { ProposalRepository } from '../application/ports.ts'
import type {
  ActionProposal,
  ApprovalDecisionRequest,
  CreateProposalRequest,
  RejectDecisionRequest,
} from '../domain/types.ts'
import { fetchJson } from './httpRevenueRepository.ts'

/** Gọi API ghi B2 của Backend theo docs/specs/API_SPEC.md (Nhóm B). */
export class HttpProposalRepository implements ProposalRepository {
  private readonly baseUrl?: string
  private readonly fetchImpl: typeof fetch

  constructor(baseUrl?: string, fetchImpl: typeof fetch = fetch) {
    this.baseUrl = baseUrl
    this.fetchImpl = fetchImpl
  }

  private post<T>(path: string, body: unknown): Promise<T> {
    return fetchJson<T>(path, undefined, this.baseUrl, this.fetchImpl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
  }

  list(merchantId: string, signal?: AbortSignal): Promise<ActionProposal[]> {
    return fetchJson<ActionProposal[]>(
      `merchants/${encodeURIComponent(merchantId)}/proposals`,
      signal,
      this.baseUrl,
      this.fetchImpl,
    )
  }

  create(orderId: string, request: CreateProposalRequest): Promise<ActionProposal> {
    return this.post(`orders/${encodeURIComponent(orderId)}/proposals`, request)
  }

  approve(actionId: string, request: ApprovalDecisionRequest): Promise<ActionProposal> {
    return this.post(`proposals/${encodeURIComponent(actionId)}/approve`, request)
  }

  reject(actionId: string, request: RejectDecisionRequest): Promise<ActionProposal> {
    return this.post(`proposals/${encodeURIComponent(actionId)}/reject`, request)
  }
}
