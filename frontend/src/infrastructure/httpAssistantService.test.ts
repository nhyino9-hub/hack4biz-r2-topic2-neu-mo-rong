import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { ApiError } from '../application/errors.ts'
import type { AssistantQueryRequest } from '../domain/types.ts'
import { HttpAssistantService } from './httpAssistantService.ts'

const SAMPLE_REQ: AssistantQueryRequest = {
  thread_id: 'thread-test-1',
  question: 'Kiểm tra lại giúp anh đơn ORD-00223',
  page_context: {
    screen_id: 'SC-3',
    merchant_id: 'MCH-028',
    order_id: 'ORD-00223',
    as_of_date: '2026-12-02',
  },
  consent_ai_granted: true,
  explicit_reinvestigate: true,
}

describe('HttpAssistantService', () => {
  it('returns offline structured response when baseUrl is empty', async () => {
    const svc = new HttpAssistantService('')
    assert.equal(svc.isLiveMode(), false)
    const res = await svc.query(SAMPLE_REQ)
    assert.equal(res.status, 'needs_review')
    assert.equal(res.advisory_only, true)
    assert.ok(res.ui_actions.some((a) => a.type === 'open_order'))
  })

  it('calls POST /api/assistant/query and filters unsafe UI actions in live mode', async () => {
    let calledUrl = ''
    let calledMethod = ''
    const fakeFetch: typeof fetch = async (input, init) => {
      calledUrl = String(input)
      calledMethod = init?.method ?? 'GET'
      return new Response(
        JSON.stringify({
          thread_id: 'thread-test-1',
          status: 'answered',
          answer: 'Đã kiểm tra đơn ORD-00223.',
          facts: {},
          filters_used: {},
          evidence_refs: ['PAY-000219'],
          ui_actions: [
            {
              type: 'open_order',
              label: 'Mở đơn',
              params: { order_id: 'ORD-00223' },
              requires_confirm: false,
            },
            {
              type: 'prefill_draft',
              label: 'Unsafe',
              params: { auto_approve: true },
              requires_confirm: false,
            },
          ],
          data_version: {},
          investigation_id: null,
          investigation_report: null,
          progress_events: [],
          telemetry: {
            model_turns: 1,
            tool_calls: 2,
            parallel_batches: 1,
            compaction_count: 0,
            agents_run: 0,
            voting_outcome: 'not_applicable',
            elapsed_ms: 420,
          },
          advisory_only: true,
          disclaimer: 'Advisory',
          model: 'gemini-2.5-flash',
          fallback_used: false,
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      )
    }

    const svc = new HttpAssistantService('http://127.0.0.1:8000/api', fakeFetch)
    assert.equal(svc.isLiveMode(), true)
    const res = await svc.query(SAMPLE_REQ)
    assert.equal(calledUrl, 'http://127.0.0.1:8000/api/assistant/query')
    assert.equal(calledMethod, 'POST')
    assert.equal(res.ui_actions.length, 1)
    assert.equal(res.ui_actions[0].type, 'open_order')
  })

  it('throws ApiError with Vietnamese detail on HTTP 403/503', async () => {
    const fakeFetch: typeof fetch = async () =>
      new Response(JSON.stringify({ detail: 'Cần bật đồng ý AI.' }), {
        status: 403,
        headers: { 'Content-Type': 'application/json' },
      })
    const svc = new HttpAssistantService('/api', fakeFetch)
    await assert.rejects(
      () => svc.query(SAMPLE_REQ),
      (err: unknown) => err instanceof ApiError && err.status === 403,
    )
  })

  it('throws ApiError 408 when live request exceeds bounded timeout', async () => {
    const slowFetch: typeof fetch = (_input, init) =>
      new Promise((_resolve, reject) => {
        init?.signal?.addEventListener('abort', () => {
          reject(new DOMException('Aborted', 'AbortError'))
        })
      })
    const svc = new HttpAssistantService('/api', slowFetch, 100)
    await assert.rejects(
      () => svc.query(SAMPLE_REQ),
      (err: unknown) =>
        err instanceof ApiError &&
        err.status === 408 &&
        err.message.includes('quá thời gian'),
    )
  })

  it('emits apply_filter with only_anomalies in offline mode for anomaly queries', async () => {
    const svc = new HttpAssistantService('')
    const res = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      question: 'Có bao nhiêu giao dịch bất thường rủi ro cao kênh Shopee?',
      page_context: { screen_id: 'SC-7', merchant_id: 'MCH-018' },
    })
    assert.equal(res.status, 'answered')
    const filterAction = res.ui_actions.find((a) => a.type === 'apply_filter')
    assert.ok(filterAction)
    assert.equal(filterAction.params.only_anomalies, true)
    assert.equal(filterAction.params.priority, 'P1')
    assert.equal(filterAction.params.channel_code, 'SHOPEE')
  })

  it('handles offline anomaly queries from SC-3 and classifies ShopeeFood as SFOOD', async () => {
    const svc = new HttpAssistantService('')
    const res = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      question: 'Có bao nhiêu giao dịch bất thường trên ShopeeFood?',
      page_context: {
        screen_id: 'SC-3',
        merchant_id: 'MCH-011',
        order_id: 'ORD-00373',
      },
    })
    assert.equal(res.status, 'answered')
    const filterAction = res.ui_actions.find((a) => a.type === 'apply_filter')
    assert.ok(filterAction)
    assert.equal(filterAction.params.only_anomalies, true)
    assert.equal(filterAction.params.channel_code, 'SFOOD')
  })
})
