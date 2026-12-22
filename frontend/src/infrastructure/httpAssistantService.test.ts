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

  it('localizes offline case_stats and matchedOrder branches cleanly in EN mode', async () => {
    const svc = new HttpAssistantService('')

    const caseRes = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      locale: 'en',
      question: 'How many new and resolved cases in November 2026?',
      page_context: { screen_id: 'SC-2', merchant_id: 'MCH-018' },
    })
    assert.equal(caseRes.status, 'answered')
    assert.match(caseRes.answer, /Offline mock mode/i)
    assert.match(caseRes.disclaimer, /advisory only/i)
    assert.equal(caseRes.ui_actions[0]?.label, 'Open Discrepancy Orders (SC-2)')

    const orderRes = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      locale: 'en',
      question: 'Explain ORD-00373',
      page_context: {
        screen_id: 'SC-3',
        merchant_id: 'MCH-011',
        order_id: 'ORD-00373',
      },
    })
    assert.equal(orderRes.status, 'answered')
    assert.match(orderRes.answer, /Viewing order context ORD-00373/i)
    assert.match(orderRes.disclaimer, /advisory only/i)
    assert.equal(orderRes.ui_actions[0]?.label, 'Open order detail ORD-00373')
  })

  it('preserves dynamic page_context.as_of_date across offline assistant responses', async () => {
    const svc = new HttpAssistantService('')
    const res = await svc.query({
      ...SAMPLE_REQ,
      page_context: {
        ...SAMPLE_REQ.page_context,
        as_of_date: '2026-12-05',
      },
    })
    assert.equal(res.data_version.as_of_date, '2026-12-05')
    assert.equal(res.investigation_report?.as_of_date, '2026-12-05')

    const anomalyRes = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      question: 'Có bao nhiêu giao dịch bất thường?',
      page_context: {
        screen_id: 'SC-1',
        merchant_id: 'MCH-011',
        as_of_date: '2026-12-07',
      },
    })
    assert.equal(anomalyRes.data_version.as_of_date, '2026-12-07')
  })

  it('normalizes, trims, and deduplicates suggested_questions in live mode', async () => {
    const fakeFetch: typeof fetch = async () =>
      new Response(
        JSON.stringify({
          thread_id: 'thread-sugg',
          status: 'answered',
          answer: 'OK',
          facts: {},
          filters_used: {},
          evidence_refs: [],
          ui_actions: [],
          data_version: {},
          investigation_id: null,
          investigation_report: null,
          progress_events: [],
          telemetry: {
            model_turns: 1,
            tool_calls: 0,
            parallel_batches: 0,
            compaction_count: 0,
            agents_run: 0,
            voting_outcome: 'not_applicable',
            elapsed_ms: 10,
          },
          suggested_questions: ['  Q1  ', '', 123, 'Q1', 'Q2'],
          advisory_only: true,
          disclaimer: 'Advisory',
          model: 'mock',
          fallback_used: false,
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      )
    const svc = new HttpAssistantService('http://127.0.0.1:8000/api', fakeFetch)
    const res = await svc.query(SAMPLE_REQ)
    assert.deepEqual(res.suggested_questions, ['Q1', 'Q2'])

    const badFetch: typeof fetch = async () =>
      new Response(
        JSON.stringify({
          thread_id: 'thread-sugg-2',
          status: 'answered',
          answer: 'OK',
          facts: {},
          filters_used: {},
          evidence_refs: [],
          ui_actions: [],
          data_version: {},
          investigation_id: null,
          investigation_report: null,
          progress_events: [],
          telemetry: {
            model_turns: 0,
            tool_calls: 0,
            parallel_batches: 0,
            compaction_count: 0,
            agents_run: 0,
            voting_outcome: 'not_applicable',
            elapsed_ms: 5,
          },
          suggested_questions: 'not-an-array',
          advisory_only: true,
          disclaimer: 'Advisory',
          model: 'mock',
          fallback_used: false,
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      )
    const svc2 = new HttpAssistantService('http://127.0.0.1:8000/api', badFetch)
    const res2 = await svc2.query(SAMPLE_REQ)
    assert.deepEqual(res2.suggested_questions, [])
  })

  it('declines off-topic queries in offline mode and suggests AI + system features without auto-navigating', async () => {
    const svc = new HttpAssistantService('')

    // Merchant on SC-3 asking off-topic weather question -> out_of_scope refusal (not order detail)
    const merchantRes = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      question: 'Hôm nay thời tiết Hà Nội thế nào?',
      page_context: {
        screen_id: 'SC-3',
        merchant_id: 'MCH-018',
        order_id: 'ORD-00223',
        as_of_date: '2026-12-02',
      },
    })
    assert.equal(merchantRes.status, 'answered')
    assert.equal(merchantRes.facts.out_of_scope, true)
    assert.match(merchantRes.answer, /ngoài phạm vi/i)
    assert.ok((merchantRes.suggested_questions?.length ?? 0) >= 4)
    assert.ok(merchantRes.ui_actions.length >= 4)
    assert.ok(
      merchantRes.ui_actions.every((a) => a.type === 'navigate' && a.requires_confirm === true),
    )

    // RM VPBank asking off-topic English question -> out_of_scope with RM-safe screens only
    const rmRes = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      actor_role: 'rm_vpbank',
      locale: 'en',
      question: 'Tell me a joke about football',
      page_context: {
        screen_id: 'SC-7',
        merchant_id: 'MCH-011',
        as_of_date: '2026-12-02',
      },
    })
    assert.equal(rmRes.status, 'answered')
    assert.equal(rmRes.facts.out_of_scope, true)
    assert.match(rmRes.answer, /outside DOSANA/i)
    assert.deepEqual(
      rmRes.ui_actions.map((a) => a.params.screen_id),
      ['SC-7', 'SC-5', 'SC-6'],
    )
    assert.ok(rmRes.ui_actions.every((a) => a.requires_confirm === true))
    assert.ok((rmRes.suggested_questions?.length ?? 0) >= 4)
    assert.equal(merchantRes.suggested_questions?.[0], 'Hướng dẫn sử dụng')
    assert.equal(rmRes.suggested_questions?.[0], 'User guide')
  })

  it('answers user guide requests in offline mode with role-safe actions and AI follow-ups', async () => {
    const svc = new HttpAssistantService('')
    const viGuide = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      question: 'Hướng dẫn sử dụng',
      page_context: {
        screen_id: 'SC-1',
        merchant_id: 'MCH-018',
        as_of_date: '2026-12-02',
      },
    })
    assert.equal(viGuide.status, 'answered')
    assert.equal(viGuide.facts.faq_id, 'faq-app-usage')
    assert.match(viGuide.answer, /SC-1/)
    assert.match(viGuide.answer, /SC-2/)
    assert.match(viGuide.answer, /Zalo/)
    assert.ok(viGuide.ui_actions.length >= 4)
    assert.ok(viGuide.ui_actions.every((a) => a.requires_confirm === true))
    assert.ok((viGuide.suggested_questions?.length ?? 0) >= 3)

    const rmGuide = await svc.query({
      ...SAMPLE_REQ,
      explicit_reinvestigate: false,
      actor_role: 'rm_vpbank',
      locale: 'en',
      question: 'User guide',
      page_context: {
        screen_id: 'SC-7',
        merchant_id: 'MCH-011',
        as_of_date: '2026-12-02',
      },
    })
    assert.equal(rmGuide.status, 'answered')
    assert.deepEqual(
      rmGuide.ui_actions.map((a) => a.params.screen_id),
      ['SC-7', 'SC-5', 'SC-6'],
    )
  })
})
