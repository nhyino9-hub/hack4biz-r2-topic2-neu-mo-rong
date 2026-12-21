import { ApiError } from '../application/errors.ts'
import type { ApprovalService } from '../application/ports.ts'
import { createIdempotencyKey } from '../domain/approval.ts'
import { actorRoleHeaderValue } from '../domain/roles.ts'
import type { DemoActor, OrderDetail, ProposalView } from '../domain/types.ts'
import { apiUrl } from './apiUrl.ts'
import { getEnvApiBase } from './httpRevenueRepository.ts'

interface ParsedError {
  message?: string
  code?: string
}

function nonEmptyString(value: unknown): string | undefined {
  if (typeof value !== 'string') return undefined
  const trimmed = value.trim()
  return trimmed ? trimmed : undefined
}

async function readErrorEnvelope(response: Response): Promise<ParsedError> {
  const contentType = response.headers.get('content-type')?.toLowerCase() ?? ''
  if (!contentType.includes('application/json')) return {}
  try {
    const payload = (await response.json()) as {
      detail?: unknown
      error?: unknown
    }
    const detail = payload.detail
    if (typeof detail === 'string') {
      return { message: nonEmptyString(detail) }
    }
    if (detail && typeof detail === 'object') {
      const record = detail as { code?: unknown; message?: unknown }
      return {
        code: nonEmptyString(record.code),
        message: nonEmptyString(record.message),
      }
    }
    const error = payload.error
    if (error && typeof error === 'object') {
      const record = error as { code?: unknown; message?: unknown }
      return {
        code: nonEmptyString(record.code),
        message: nonEmptyString(record.message),
      }
    }
  } catch {
    return {}
  }
  return {}
}

function actorHeaders(
  actor: DemoActor,
  extra: Record<string, string> = {},
): Record<string, string> {
  return {
    'X-Demo-Actor-Id': actor.actor_id,
    'X-Demo-Role': actorRoleHeaderValue(actor),
    ...extra,
  }
}

export class HttpApprovalService implements ApprovalService {
  private readonly baseUrl?: string
  private readonly fetchImpl: typeof fetch

  constructor(baseUrl?: string, fetchImpl: typeof fetch = fetch) {
    this.baseUrl = baseUrl
    this.fetchImpl = fetchImpl
  }

  private resolveBase(): string | undefined {
    return this.baseUrl !== undefined ? this.baseUrl : getEnvApiBase()
  }

  isLiveMode(): boolean {
    return Boolean(this.resolveBase()?.trim())
  }

  private async request<T>(path: string, init: RequestInit): Promise<T> {
    const url = apiUrl(path, this.resolveBase())
    const response = await this.fetchImpl(url, init)

    if (!response.ok) {
      const parsed = await readErrorEnvelope(response)
      throw new ApiError(
        response.status,
        response.statusText,
        url,
        parsed.message,
        parsed.code,
      )
    }

    const contentType = response.headers.get('content-type')?.toLowerCase() ?? ''
    if (contentType.includes('text/html')) {
      throw new ApiError(404, 'Not Found', url)
    }
    if (contentType && !contentType.includes('json')) {
      throw new ApiError(response.status, 'Invalid content type', url)
    }

    try {
      return (await response.json()) as T
    } catch {
      throw new ApiError(response.status, 'Invalid JSON', url)
    }
  }

  getDemoActors(signal?: AbortSignal): Promise<DemoActor[]> {
    return this.request<DemoActor[]>('demo-actors', { signal })
  }

  getOrder(
    orderId: string,
    actor: DemoActor,
    signal?: AbortSignal,
  ): Promise<OrderDetail> {
    return this.request<OrderDetail>(
      `orders/${encodeURIComponent(orderId)}`,
      {
        headers: actorHeaders(actor),
        signal,
      },
    )
  }

  submitProposal(
    actionId: string,
    actor: DemoActor,
    expectedVersion: number,
    signal?: AbortSignal,
    idempotencyKey?: string,
  ): Promise<ProposalView> {
    return this.request<ProposalView>(
      `proposals/${encodeURIComponent(actionId)}/submit`,
      {
        method: 'POST',
        headers: actorHeaders(actor, {
          'Content-Type': 'application/json',
          'Idempotency-Key': idempotencyKey?.trim() || createIdempotencyKey(),
        }),
        body: JSON.stringify({ expected_version: expectedVersion }),
        signal,
      },
    )
  }

  approveProposal(
    actionId: string,
    actor: DemoActor,
    expectedVersion: number,
    signal?: AbortSignal,
    idempotencyKey?: string,
    note?: string,
  ): Promise<ProposalView> {
    const trimmedNote = note?.trim()
    const body = trimmedNote
      ? { expected_version: expectedVersion, note: trimmedNote }
      : { expected_version: expectedVersion }
    return this.request<ProposalView>(
      `proposals/${encodeURIComponent(actionId)}/approve`,
      {
        method: 'POST',
        headers: actorHeaders(actor, {
          'Content-Type': 'application/json',
          'Idempotency-Key': idempotencyKey?.trim() || createIdempotencyKey(),
        }),
        body: JSON.stringify(body),
        signal,
      },
    )
  }

  rejectProposal(
    actionId: string,
    actor: DemoActor,
    expectedVersion: number,
    reason: string,
    signal?: AbortSignal,
    idempotencyKey?: string,
  ): Promise<ProposalView> {
    return this.request<ProposalView>(
      `proposals/${encodeURIComponent(actionId)}/reject`,
      {
        method: 'POST',
        headers: actorHeaders(actor, {
          'Content-Type': 'application/json',
          'Idempotency-Key': idempotencyKey?.trim() || createIdempotencyKey(),
        }),
        body: JSON.stringify({ expected_version: expectedVersion, reason }),
        signal,
      },
    )
  }
}
