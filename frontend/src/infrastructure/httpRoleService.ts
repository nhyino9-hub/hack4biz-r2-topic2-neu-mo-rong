import { ApiError } from '../application/errors.ts'
import type { RoleConfigService } from '../application/ports.ts'
import { actorRoleHeaderValue } from '../domain/roles.ts'
import type {
  ActorRoleAssignmentResponse,
  ApprovalPolicy,
  DemoActor,
  PolicyResponse,
  RoleDeleteResponse,
  RoleView,
  RolesConfigResponse,
} from '../domain/types.ts'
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

export class HttpRoleService implements RoleConfigService {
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

  private jsonInit(
    actor: DemoActor,
    method: 'POST' | 'PUT',
    body: unknown,
    signal?: AbortSignal,
  ): RequestInit {
    return {
      method,
      headers: actorHeaders(actor, { 'Content-Type': 'application/json' }),
      body: JSON.stringify(body),
      signal,
    }
  }

  getRoles(
    merchantId: string,
    actor: DemoActor,
    signal?: AbortSignal,
  ): Promise<RolesConfigResponse> {
    return this.request<RolesConfigResponse>(
      `merchants/${encodeURIComponent(merchantId)}/roles`,
      { headers: actorHeaders(actor), signal },
    )
  }

  createRole(
    merchantId: string,
    actor: DemoActor,
    name: string,
    permissions: string[],
    signal?: AbortSignal,
  ): Promise<RoleView> {
    return this.request<RoleView>(
      `merchants/${encodeURIComponent(merchantId)}/roles`,
      this.jsonInit(actor, 'POST', { name, permissions }, signal),
    )
  }

  updateRole(
    merchantId: string,
    actor: DemoActor,
    roleId: string,
    name: string,
    permissions: string[],
    signal?: AbortSignal,
  ): Promise<RoleView> {
    return this.request<RoleView>(
      `merchants/${encodeURIComponent(merchantId)}/roles/${encodeURIComponent(roleId)}`,
      this.jsonInit(actor, 'PUT', { name, permissions }, signal),
    )
  }

  deleteRole(
    merchantId: string,
    actor: DemoActor,
    roleId: string,
    signal?: AbortSignal,
  ): Promise<RoleDeleteResponse> {
    return this.request<RoleDeleteResponse>(
      `merchants/${encodeURIComponent(merchantId)}/roles/${encodeURIComponent(roleId)}`,
      {
        method: 'DELETE',
        headers: actorHeaders(actor),
        signal,
      },
    )
  }

  assignActorRole(
    merchantId: string,
    actor: DemoActor,
    targetActorId: string,
    roleId: string,
    signal?: AbortSignal,
  ): Promise<ActorRoleAssignmentResponse> {
    return this.request<ActorRoleAssignmentResponse>(
      `merchants/${encodeURIComponent(merchantId)}/actors/${encodeURIComponent(targetActorId)}/role`,
      this.jsonInit(actor, 'PUT', { role_id: roleId }, signal),
    )
  }

  updatePolicy(
    merchantId: string,
    actor: DemoActor,
    policy: ApprovalPolicy,
    signal?: AbortSignal,
  ): Promise<PolicyResponse> {
    return this.request<PolicyResponse>(
      `merchants/${encodeURIComponent(merchantId)}/policy`,
      this.jsonInit(actor, 'PUT', { policy }, signal),
    )
  }
}
