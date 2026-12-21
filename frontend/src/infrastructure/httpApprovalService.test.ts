import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { ApiError } from '../application/errors.ts'
import type { DemoActor, ProposalView } from '../domain/types.ts'
import { HttpApprovalService } from './httpApprovalService.ts'

const SUBMITTER: DemoActor = {
  actor_id: 'acc_staff_01',
  display_name: 'Kế toán viên demo',
  role: 'SUBMITTER',
  merchant_id: 'MCH-018',
}

const APPROVER_L1: DemoActor = {
  actor_id: 'acc_lead_01',
  display_name: 'Kế toán trưởng demo',
  role: 'APPROVER_L1',
  merchant_id: 'MCH-018',
}

const SAMPLE_PROPOSAL: ProposalView = {
  action_id: 'ACT-00047-01',
  order_id: 'ORD-00047',
  amount_vnd: 2450000,
  approval_level: 2,
  changes_books: true,
  status: 'PENDING_APPROVAL',
  stale: false,
  version: 2,
  execution: 'advisory_only',
  submitted_by: { actor_id: 'acc_staff_01', display_name: 'Kế toán viên demo' },
  approvals: [],
  next_actions: ['approve', 'reject'],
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

describe('HttpApprovalService reads', () => {
  it('detects mock mode when base URL is empty', () => {
    const service = new HttpApprovalService('', (async () => {
      throw new Error('network should not be called')
    }) as typeof fetch)
    assert.equal(service.isLiveMode(), false)
    assert.equal(new HttpApprovalService('/api').isLiveMode(), true)
  })

  it('loads demo actors from /api/demo-actors', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse([SUBMITTER, APPROVER_L1]),
    )
    const service = new HttpApprovalService('/api', fetchImpl)
    const actors = await service.getDemoActors()
    assert.equal(actors.length, 2)
    assert.equal(calls[0].url, '/api/demo-actors')
    assert.equal(calls[0].method, 'GET')
  })

  it('fetches order detail with actor identity headers', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse({
        order_id: 'ORD-00047',
        merchant_id: 'MCH-018',
        proposal: SAMPLE_PROPOSAL,
        next_actions: ['approve', 'reject'],
      }),
    )
    const service = new HttpApprovalService('/api', fetchImpl)
    const detail = await service.getOrder('ORD-00047', APPROVER_L1)
    assert.equal(detail.order_id, 'ORD-00047')
    assert.equal(calls[0].url, '/api/orders/ORD-00047')
    assert.equal(calls[0].headers['X-Demo-Actor-Id'], 'acc_lead_01')
    assert.equal(calls[0].headers['X-Demo-Role'], 'APPROVER_L1')
  })
})

describe('HttpApprovalService writes', () => {
  it('submits with expected_version, actor headers, and a fresh Idempotency-Key per call', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse(SAMPLE_PROPOSAL),
    )
    const service = new HttpApprovalService('/api', fetchImpl)

    await service.submitProposal('ACT-00047-01', SUBMITTER, 1)
    await service.submitProposal('ACT-00047-01', SUBMITTER, 1)

    assert.equal(calls[0].url, '/api/proposals/ACT-00047-01/submit')
    assert.equal(calls[0].method, 'POST')
    assert.equal(calls[0].headers['X-Demo-Actor-Id'], 'acc_staff_01')
    assert.equal(calls[0].headers['X-Demo-Role'], 'SUBMITTER')
    assert.deepEqual(calls[0].body, { expected_version: 1 })
    assert.match(
      calls[0].headers['Idempotency-Key'],
      /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i,
    )
    assert.notEqual(
      calls[0].headers['Idempotency-Key'],
      calls[1].headers['Idempotency-Key'],
    )
  })

  it('reuses a supplied Idempotency-Key for a retried request', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse(SAMPLE_PROPOSAL),
    )
    const service = new HttpApprovalService('/api', fetchImpl)

    await service.submitProposal('ACT-00047-01', SUBMITTER, 1, undefined, 'retry-key-1')
    await service.submitProposal('ACT-00047-01', SUBMITTER, 1, undefined, 'retry-key-1')

    assert.equal(calls[0].headers['Idempotency-Key'], 'retry-key-1')
    assert.equal(calls[1].headers['Idempotency-Key'], 'retry-key-1')
  })

  it('approves with expected_version and never sends amount or approver names', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse(SAMPLE_PROPOSAL),
    )
    const service = new HttpApprovalService('/api', fetchImpl)
    await service.approveProposal('ACT-00047-01', APPROVER_L1, 2)

    assert.equal(calls[0].url, '/api/proposals/ACT-00047-01/approve')
    assert.deepEqual(calls[0].body, { expected_version: 2 })
    assert.equal(calls[0].headers['X-Demo-Role'], 'APPROVER_L1')
    assert.ok(calls[0].headers['Idempotency-Key'])
  })

  it('prefers the assigned role_id as X-Demo-Role when present', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse(SAMPLE_PROPOSAL),
    )
    const service = new HttpApprovalService('/api', fetchImpl)
    const ROLE_ACTOR: DemoActor = {
      ...APPROVER_L1,
      role_id: 'mch018_role_ops_lead',
      role_name: 'Trưởng vận hành',
      permissions: ['proposal.approve_l1'],
    }
    await service.getOrder('ORD-00047', ROLE_ACTOR)
    assert.equal(calls[0].headers['X-Demo-Role'], 'mch018_role_ops_lead')
  })

  it('rejects with required reason and expected_version', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse({ ...SAMPLE_PROPOSAL, status: 'REJECTED' }),
    )
    const service = new HttpApprovalService('/api', fetchImpl)
    await service.rejectProposal(
      'ACT-00047-01',
      APPROVER_L1,
      2,
      'Số tiền chưa khớp chứng từ',
    )

    assert.equal(calls[0].url, '/api/proposals/ACT-00047-01/reject')
    assert.deepEqual(calls[0].body, {
      expected_version: 2,
      reason: 'Số tiền chưa khớp chứng từ',
    })
  })

  it('forwards the approve note when provided and omits it when blank', async () => {
    const { fetchImpl, calls } = createCapturingFetch(() =>
      jsonResponse(SAMPLE_PROPOSAL),
    )
    const service = new HttpApprovalService('/api', fetchImpl)

    await service.approveProposal(
      'ACT-00047-01',
      APPROVER_L1,
      2,
      undefined,
      undefined,
      '  Chủ hộ xác nhận lại  ',
    )
    await service.approveProposal('ACT-00047-01', APPROVER_L1, 2, undefined, undefined, '   ')

    assert.deepEqual(calls[0].body, {
      expected_version: 2,
      note: 'Chủ hộ xác nhận lại',
    })
    assert.deepEqual(calls[1].body, { expected_version: 2 })
  })
})

describe('HttpApprovalService error envelopes', () => {
  it('parses CONTRACT 14.7 detail {code, message} into ApiError', async () => {
    const { fetchImpl } = createCapturingFetch(() =>
      jsonResponse(
        {
          detail: {
            code: 'ORDER_IN_TRANSIT_LOCKED',
            message: 'Đơn đang IN_TRANSIT; chỉ cho phép ghi nhận chờ xác nhận.',
          },
        },
        409,
      ),
    )
    const service = new HttpApprovalService('/api', fetchImpl)

    await assert.rejects(
      () => service.submitProposal('ACT-02186-01', SUBMITTER, 1),
      (err: unknown) =>
        err instanceof ApiError &&
        err.status === 409 &&
        err.code === 'ORDER_IN_TRANSIT_LOCKED' &&
        err.detail ===
          'Đơn đang IN_TRANSIT; chỉ cho phép ghi nhận chờ xác nhận.',
    )
  })

  it('also parses error {code, message} envelope', async () => {
    const { fetchImpl } = createCapturingFetch(() =>
      jsonResponse(
        {
          error: {
            code: 'PROPOSAL_STALE',
            message: 'Đề xuất đã đổi phiên bản. Vui lòng tải lại.',
          },
        },
        409,
      ),
    )
    const service = new HttpApprovalService('/api', fetchImpl)

    await assert.rejects(
      () => service.approveProposal('ACT-00047-01', APPROVER_L1, 2),
      (err: unknown) =>
        err instanceof ApiError &&
        err.status === 409 &&
        err.code === 'PROPOSAL_STALE' &&
        err.detail === 'Đề xuất đã đổi phiên bản. Vui lòng tải lại.',
    )
  })
})
