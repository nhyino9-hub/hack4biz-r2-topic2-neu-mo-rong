import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { ApiError } from '../application/errors.ts'
import type { DemoActor, RoleView, RolesConfigResponse } from '../domain/types.ts'
import { HttpRoleService } from './httpRoleService.ts'

const OWNER: DemoActor = {
  actor_id: 'owner_01',
  display_name: 'Chủ cửa hàng demo',
  role: 'APPROVER_L2',
  merchant_id: 'MCH-018',
  role_id: 'mch018_role_owner',
  role_name: 'Chủ shop',
  permissions: ['roles.configure'],
}

const SAMPLE_CONFIG: RolesConfigResponse = {
  permissions: [
    { code: 'reconciliation.view', label: 'Xem đối soát và chi tiết đơn' },
    { code: 'roles.configure', label: 'Cấu hình vai trò và chính sách duyệt' },
  ],
  roles: [
    {
      role_id: 'mch018_role_owner',
      name: 'Chủ shop',
      is_template: true,
      permissions: ['reconciliation.view', 'roles.configure'],
      actor_count: 1,
    },
  ],
  policy: 'DUAL_CONTROL',
}

function jsonResponse(payload: unknown, status = 200): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { 'content-type': 'application/json' },
  })
}

interface CapturedCall {
  url: string
  method: string
  headers: Record<string, string>
  body: Record<string, unknown> | null
}

function createCapturingFetch(
  handler: (call: CapturedCall) => Response,
): { fetchImpl: typeof fetch; calls: CapturedCall[] } {
  const calls: CapturedCall[] = []
  const fetchImpl = (async (url: string | URL | Request, init?: RequestInit) => {
    const headers: Record<string, string> = {}
    const rawHeaders = init?.headers
    if (rawHeaders && typeof rawHeaders === 'object' && !Array.isArray(rawHeaders)) {
      for (const [key, value] of Object.entries(rawHeaders)) {
        if (typeof value === 'string') headers[key] = value
      }
    }
    const rawBody = typeof init?.body === 'string' ? init.body : null
    const call: CapturedCall = {
      url: String(url),
      method: init?.method ?? 'GET',
      headers,
      body: rawBody ? (JSON.parse(rawBody) as Record<string, unknown>) : null,
    }
    calls.push(call)
    return handler(call)
  }) as typeof fetch
  return { fetchImpl, calls }
}

describe('HttpRoleService', () => {
  it('detects mock mode when base URL is empty', () => {
    const service = new HttpRoleService('', (async () => {
      throw new Error('network should not be called')
    }) as typeof fetch)
    assert.equal(service.isLiveMode(), false)
    assert.equal(new HttpRoleService('/api').isLiveMode(), true)
  })

  it('loads roles config with demo actor headers using role_id when present', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() => jsonResponse(SAMPLE_CONFIG))
    const service = new HttpRoleService('/api', fetchImpl)
    const config = await service.getRoles('MCH-018', OWNER)
    assert.equal(config.policy, 'DUAL_CONTROL')
    assert.equal(calls[0].url, '/api/merchants/MCH-018/roles')
    assert.equal(calls[0].method, 'GET')
    assert.equal(calls[0].headers['X-Demo-Actor-Id'], 'owner_01')
    assert.equal(calls[0].headers['X-Demo-Role'], 'mch018_role_owner')
  })

  it('creates and updates roles with name and permissions payload', async () => {
    const role: RoleView = {
      role_id: 'mch018_role_ab12cd34',
      name: 'Thu quỹ',
      is_template: false,
      permissions: ['reconciliation.view'],
      actor_count: 0,
    }
    const { fetchImpl, calls } = createCapturingFetch(() => jsonResponse(role))
    const service = new HttpRoleService('/api', fetchImpl)

    await service.createRole('MCH-018', OWNER, 'Thu quỹ', ['reconciliation.view'])
    await service.updateRole(
      'MCH-018',
      OWNER,
      'mch018_role_ab12cd34',
      'Thu quỹ ca tối',
      ['reconciliation.view', 'proposal.submit'],
    )

    assert.equal(calls[0].method, 'POST')
    assert.equal(calls[0].url, '/api/merchants/MCH-018/roles')
    assert.deepEqual(calls[0].body, {
      name: 'Thu quỹ',
      permissions: ['reconciliation.view'],
    })
    assert.equal(calls[1].method, 'PUT')
    assert.equal(calls[1].url, '/api/merchants/MCH-018/roles/mch018_role_ab12cd34')
    assert.deepEqual(calls[1].body, {
      name: 'Thu quỹ ca tối',
      permissions: ['reconciliation.view', 'proposal.submit'],
    })
  })

  it('deletes a role, assigns actor role, and updates approval policy', async () => {
    const { fetchImpl, calls } = createCapturingFetch((call) => {
      if (call.method === 'DELETE') {
        return jsonResponse({ deleted: true, role_id: 'mch018_role_ab12cd34' })
      }
      if (call.url.endsWith('/policy')) {
        return jsonResponse({ merchant_id: 'MCH-018', policy: 'SOLE_OWNER_2STEP' })
      }
      return jsonResponse({
        actor_id: 'owner_01',
        role_id: 'mch018_role_owner',
        role_name: 'Chủ shop',
      })
    })
    const service = new HttpRoleService('/api', fetchImpl)

    await service.deleteRole('MCH-018', OWNER, 'mch018_role_ab12cd34')
    await service.assignActorRole('MCH-018', OWNER, 'owner_01', 'mch018_role_owner')
    const policy = await service.updatePolicy('MCH-018', OWNER, 'SOLE_OWNER_2STEP')

    assert.equal(calls[0].method, 'DELETE')
    assert.equal(calls[0].url, '/api/merchants/MCH-018/roles/mch018_role_ab12cd34')
    assert.equal(calls[1].method, 'PUT')
    assert.equal(calls[1].url, '/api/merchants/MCH-018/actors/owner_01/role')
    assert.deepEqual(calls[1].body, { role_id: 'mch018_role_owner' })
    assert.equal(calls[2].method, 'PUT')
    assert.equal(calls[2].url, '/api/merchants/MCH-018/policy')
    assert.deepEqual(calls[2].body, { policy: 'SOLE_OWNER_2STEP' })
    assert.equal(policy.policy, 'SOLE_OWNER_2STEP')
  })

  it('parses 409 ROLE_IN_USE detail envelope into ApiError with code', async () => {
    const { fetchImpl } = createCapturingFetch(() =>
      jsonResponse(
        {
          detail: {
            code: 'ROLE_IN_USE',
            message: 'Vai trò đang được gán cho actor, không thể xóa.',
          },
        },
        409,
      ),
    )
    const service = new HttpRoleService('/api', fetchImpl)

    await assert.rejects(
      () => service.deleteRole('MCH-018', OWNER, 'mch018_role_owner'),
      (err: unknown) =>
        err instanceof ApiError &&
        err.status === 409 &&
        err.code === 'ROLE_IN_USE' &&
        err.detail === 'Vai trò đang được gán cho actor, không thể xóa.',
    )
  })
})
