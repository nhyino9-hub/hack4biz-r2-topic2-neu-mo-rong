import { ApiError } from '../application/errors.ts'
import type { AssistantService } from '../application/ports.ts'
import { filterSafeUiActions } from '../domain/assistantActions.ts'
import type {
  AssistantQueryRequest,
  AssistantQueryResponse,
} from '../domain/types.ts'
import { apiUrl } from './apiUrl.ts'

function readApiBase(): string {
  const env = (import.meta as ImportMeta & { env?: Record<string, string | undefined> }).env
  return (env?.VITE_API_URL ?? '').trim()
}

const ADVISORY_DISCLAIMER =
  'Nội dung AI chỉ mang tính đề xuất tham khảo — cần con người kiểm tra và phê duyệt trước khi thực hiện.'

function buildOfflineAssistantResponse(
  request: AssistantQueryRequest,
): AssistantQueryResponse {
  const q = request.question.toLowerCase()
  const merchantId = request.page_context.merchant_id
  const matchedOrder =
    request.target_context?.order_id ??
    request.question.match(/\bORD-\d{5}\b/i)?.[0]?.toUpperCase() ??
    request.page_context.order_id ??
    null

  if (
    request.explicit_reinvestigate ||
    q.includes('kiểm tra lại') ||
    q.includes('điều tra') ||
    q.includes('tuyến thẻ')
  ) {
    const targetOrder = matchedOrder ?? 'ORD-00223'
    return {
      thread_id: request.thread_id,
      status: 'needs_review',
      answer: `Kết quả điều tra System 2 (chế độ ngoại tuyến) cho ${targetOrder} (2/2): Đã chạy đối chiếu độc lập xuôi/ngược dòng trên snapshot read-only; cần bổ sung chứng từ xác nhận từ nhà cung cấp trước khi điều chỉnh kết quả đối soát.`,
      facts: {
        order_id: targetOrder,
        consensus_ratio: '2/2',
        investigation_status: 'needs_review',
      },
      filters_used: { merchant_id: merchantId, order_id: targetOrder },
      evidence_refs: ['PAY-000219', 'CTR-0324', 'CTR-0325'],
      ui_actions: [
        {
          type: 'open_order',
          label: `Mở chi tiết đơn ${targetOrder}`,
          params: { screen_id: 'SC-3', merchant_id: merchantId, order_id: targetOrder },
          requires_confirm: false,
        },
        {
          type: 'highlight_evidence',
          label: 'Đánh dấu chứng từ đối chiếu',
          params: { order_id: targetOrder, evidence_ids: ['PAY-000219', 'CTR-0324', 'CTR-0325'] },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: '2026-12-02', rule_version: 'b1-v1' },
      investigation_id: 'inv-offline-demo',
      investigation_report: {
        investigation_id: 'inv-offline-demo',
        snapshot_id: 'snap-offline-demo',
        rule_version: 'b1-v1',
        as_of_date: '2026-12-02',
        order_id: targetOrder,
        status: 'needs_review',
        consensus_ratio: '2/2',
        summary:
          'Agent A (xuôi dòng) và Agent B (ngược dòng) đồng thuận 2/2 cần chứng từ xác nhận tuyến giao dịch.',
        proofs: [],
        evidence_refs: ['PAY-000219', 'CTR-0324', 'CTR-0325'],
        missing_evidence: [
          'Chứng từ xác nhận tuyến thẻ thực tế từ cổng thanh toán',
        ],
        recommended_next_step:
          'Bổ sung chứng từ xác nhận và trình người phụ trách duyệt trước khi chạy lại đối soát.',
        progress_events: [
          { step: 'step-1', stage: 'parallel_gather', detail: 'Tải song song dữ liệu đơn & hợp đồng', elapsed_ms: 15 },
          { step: 'step-2', stage: 'sandbox_verify', detail: 'Đối chiếu SQLite read-only sandbox', elapsed_ms: 30 },
          { step: 'step-3', stage: 'multi_agent_parallel', detail: 'Chạy độc lập Agent A & Agent B', elapsed_ms: 60 },
          { step: 'step-4', stage: 'verifier', detail: 'Verifier xác định kiểm chứng số nguyên VND', elapsed_ms: 85 },
        ],
        telemetry: {
          model_turns: 0,
          tool_calls: 4,
          parallel_batches: 2,
          compaction_count: 1,
          agents_run: 2,
          voting_outcome: 'needs_review:2/2',
          elapsed_ms: 85,
        },
      },
      progress_events: [],
      telemetry: {
        model_turns: 0,
        tool_calls: 4,
        parallel_batches: 2,
        compaction_count: 1,
        agents_run: 2,
        voting_outcome: 'needs_review:2/2',
        elapsed_ms: 85,
      },
      advisory_only: true,
      disclaimer: ADVISORY_DISCLAIMER,
      model: 'mock',
      fallback_used: false,
    }
  }

  if (q.includes('hồ sơ') || q.includes('tháng 11') || q.includes('đơn lệch')) {
    return {
      thread_id: request.thread_id,
      status: 'answered',
      answer: `Đang ở chế độ mock ngoại tuyến cho cửa hàng ${merchantId}. Bạn có thể bấm nút bên dưới để mở ngay Danh sách đơn lệch (SC-2) và áp bộ lọc kiểm tra.`,
      facts: { merchant_id: merchantId, mode: 'offline_mock' },
      filters_used: { merchant_id: merchantId, screen_id: 'SC-2' },
      evidence_refs: [],
      ui_actions: [
        {
          type: 'navigate',
          label: 'Mở Danh sách đơn lệch (SC-2)',
          params: { screen_id: 'SC-2', merchant_id: merchantId },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: '2026-12-02', rule_version: 'b1-v1' },
      investigation_id: null,
      investigation_report: null,
      progress_events: [],
      telemetry: {
        model_turns: 0,
        tool_calls: 1,
        parallel_batches: 0,
        compaction_count: 0,
        agents_run: 0,
        voting_outcome: 'not_applicable',
        elapsed_ms: 20,
      },
      advisory_only: true,
      disclaimer: ADVISORY_DISCLAIMER,
      model: 'mock',
      fallback_used: false,
    }
  }

  if (matchedOrder) {
    return {
      thread_id: request.thread_id,
      status: 'answered',
      answer: `Đang xem ngữ cảnh đơn ${matchedOrder} của cửa hàng ${merchantId} (chế độ ngoại tuyến — bật VITE_API_URL để nối Backend + AI Service thật). Bạn có thể mở chi tiết đơn để xem giải thích, chứng từ và soạn nháp.`,
      facts: { merchant_id: merchantId, order_id: matchedOrder },
      filters_used: { merchant_id: merchantId, order_id: matchedOrder },
      evidence_refs: [],
      ui_actions: [
        {
          type: 'open_order',
          label: `Mở chi tiết đơn ${matchedOrder}`,
          params: { screen_id: 'SC-3', merchant_id: merchantId, order_id: matchedOrder },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: '2026-12-02', rule_version: 'b1-v1' },
      investigation_id: null,
      investigation_report: null,
      progress_events: [],
      telemetry: {
        model_turns: 0,
        tool_calls: 1,
        parallel_batches: 0,
        compaction_count: 0,
        agents_run: 0,
        voting_outcome: 'not_applicable',
        elapsed_ms: 20,
      },
      advisory_only: true,
      disclaimer: ADVISORY_DISCLAIMER,
      model: 'mock',
      fallback_used: false,
    }
  }

  return {
    thread_id: request.thread_id,
    status: 'answered',
    answer: `Trợ lý DOSANA đang nhận ngữ cảnh cửa hàng ${merchantId} tại màn hình ${request.page_context.screen_id}. Hãy hỏi về một mã đơn (vd. ORD-00047, ORD-00373, ORD-00223), thống kê hồ sơ theo kỳ, hoặc biểu phí VPBank 01/08/2026.`,
    facts: { merchant_id: merchantId, screen_id: request.page_context.screen_id },
    filters_used: { merchant_id: merchantId, screen_id: request.page_context.screen_id },
    evidence_refs: [],
    ui_actions: [
      {
        type: 'navigate',
        label: 'Mở Đối soát giao dịch (SC-2)',
        params: { screen_id: 'SC-2', merchant_id: merchantId },
        requires_confirm: false,
      },
      {
        type: 'navigate',
        label: 'Mở Báo cáo & Kênh VPBank (SC-5)',
        params: { screen_id: 'SC-5', merchant_id: merchantId },
        requires_confirm: false,
      },
    ],
    data_version: { as_of_date: '2026-12-02', rule_version: 'b1-v1' },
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
      elapsed_ms: 10,
    },
    advisory_only: true,
    disclaimer: ADVISORY_DISCLAIMER,
    model: 'mock',
    fallback_used: false,
  }
}

export class HttpAssistantService implements AssistantService {
  private readonly baseUrl: string
  private readonly fetchImpl: typeof fetch

  constructor(
    baseUrl: string = readApiBase(),
    fetchImpl: typeof fetch = globalThis.fetch.bind(globalThis),
  ) {
    this.baseUrl = baseUrl.trim()
    this.fetchImpl = fetchImpl
  }

  isLiveMode(): boolean {
    return this.baseUrl.length > 0
  }

  async query(
    request: AssistantQueryRequest,
    signal?: AbortSignal,
  ): Promise<AssistantQueryResponse> {
    if (!this.baseUrl) {
      return buildOfflineAssistantResponse(request)
    }

    const url = apiUrl('assistant/query', this.baseUrl)
    const response = await this.fetchImpl(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
      signal,
    })

    if (!response.ok) {
      let detail = `Không thể kết nối trợ lý AI (HTTP ${response.status}).`
      try {
        const parsed = (await response.json()) as { detail?: unknown }
        if (typeof parsed.detail === 'string' && parsed.detail.trim()) {
          detail = parsed.detail
        }
      } catch {
        // ignore JSON parse errors
      }
      throw new ApiError(response.status, response.statusText, url, detail)
    }

    const raw = (await response.json()) as AssistantQueryResponse
    return {
      ...raw,
      ui_actions: filterSafeUiActions(raw.ui_actions ?? []),
    }
  }
}
