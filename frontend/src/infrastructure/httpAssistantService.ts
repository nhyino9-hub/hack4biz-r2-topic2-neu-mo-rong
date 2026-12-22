import { ApiError, withNetworkErrorMessage } from '../application/errors.ts'
import type { AssistantService } from '../application/ports.ts'
import {
  buildFallbackSuggestions,
  filterSafeUiActions,
} from '../domain/assistantActions.ts'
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

const ADVISORY_DISCLAIMER_EN =
  'AI content is advisory only — human review and approval are required before taking any action.'

const DEFAULT_ASSISTANT_TIMEOUT_MS = 25_000

function isEnglishOffline(request: AssistantQueryRequest): boolean {
  const hasViDiacritics =
    /[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i.test(
      request.question,
    )
  if (hasViDiacritics) return false
  if (request.locale === 'en') return true
  return /\b(?:why|what|how|show|filter|anomal|discrepan|orders?|high[- ]risk|vpbank|portfolio|reinvestigate)\b/i.test(
    request.question,
  )
}

const OFFLINE_CREDIT_OR_LOAN_OOS_RE =
  /(?:chấm\s*điểm\s*tín\s*dụng|điểm\s*tín\s*dụng|duyệt\s*vay|vay\s*tiền|vay\s*vốn|hạn\s*mức\s*vay|credit\s+score|credit\s+rating|loan\s+approval|approve\s+(?:my|a)\s+loan|personal\s+loan)/i

const OFFLINE_EXPLICIT_OOS_RE =
  /(?:thời\s*tiết|dự\s*báo\s*thời\s*tiết|trời\s*(?:mưa|nắng)|hôm\s*nay\s*ăn\s*gì|tối\s*nay\s*ăn\s*gì|nấu\s*ăn|công\s*thức\s*nấu|kể\s*chuyện\s*cười|truyện\s*cười|làm\s*thơ|viết\s*thơ|viết\s*code|lập\s*trình|bóng\s*đá|xem\s*phim|tử\s*vi|xổ\s*số|bitcoin|crypto|weather|recipe|what\s+to\s+eat|tell\s+(?:me\s+)?a\s+joke|write\s+a\s+poem|write\s+(?:python|java|javascript|code)|football|soccer|movie\s+recommend|stock\s+price)/i

const OFFLINE_RM_DOMAIN_RE =
  /(?:danh mục|cửa hàng|dòng tiền|tổng quan|doanh thu|rủi ro|sai lệch|bất thường|phân công|vpbank|biểu phí|đồng ý|chia sẻ|consent|sc-5|sc-6|sc-7|mch-|portfolio|cashflow|merchant|overview|revenue|summary|assigned|discrepan|health|fee schedule)/i

const OFFLINE_ORDER_CUE_RE =
  /(?:đơn này|đơn hàng|giao dịch|vì sao|tại sao|giải thích|chi tiết|lệch|thiếu tiền|thu thừa|hoàn|phí|chứng từ|bản nháp|nháp|cấp duyệt|phê duyệt|this order|explain|why|detail|fee|refund|draft|approval|discrepan|status)/i

const OFFLINE_USER_GUIDE_RE =
  /(?:hướng\s*dẫn\s*(?:sử\s*dụng|cách\s*dùng|dùng|đối\s*soát|nạp|báo\s*cáo|zalo|chatbot|trợ\s*lý)|cách\s*(?:sử\s*dụng|dùng)\s*dosana|dosana\s*làm\s*được\s*gì|các\s*chức\s*năng\s*của\s*(?:dosana|dự\s*án)|user\s+guide|how\s+(?:to|do\s+i)\s+use\s+(?:dosana|order|import|reports|zalo|system\s*2)|what\s+can\s+dosana\s+do)/i

function buildOfflineUserGuideResponse(
  request: AssistantQueryRequest,
  isEn: boolean,
): AssistantQueryResponse {
  const disclaimer = isEn ? ADVISORY_DISCLAIMER_EN : ADVISORY_DISCLAIMER
  const merchantId = request.page_context.merchant_id
  const asOfDate = request.page_context.as_of_date?.trim() || '2026-12-02'
  const isRm = request.actor_role === 'rm_vpbank'

  const answer = isRm
    ? isEn
      ? 'DOSANA User Guide for VPBank RM View (aggregate-only metrics — no individual order details or PII):\n1. RM Cashflow Health (SC-7): Track CS1–CS5 aggregate health across assigned merchants with dual consent.\n2. Reports & VPBank Advisory (SC-5): Review 7-criteria channel scoring and the official 01/08/2026 VPBank fee schedule (excl. VAT).\n3. Consent & Sharing (SC-6): Verify vpbank_sharing consent status (fail-closed when revoked/pending).\n4. AI Assistant: Ask for portfolio summaries, aggregate merchant metrics, or VPBank channel recommendations.'
      : 'Hướng dẫn sử dụng DOSANA cho góc nhìn RM VPBank (chỉ xem chỉ số tổng hợp, không lộ chi tiết đơn & PII):\n1. Sức khỏe dòng tiền RM (SC-7): Xem chỉ số tổng hợp CS1–CS5 của các cửa hàng được phân công đã bật đồng ý kép.\n2. Báo cáo & Đề xuất kênh VPBank (SC-5): Xem đánh giá 7 tiêu chí và biểu phí VPBank 01/08/2026 (chưa VAT).\n3. Hồ sơ & Đồng ý chia sẻ (SC-6): Kiểm tra trạng thái đồng ý vpbank_sharing (tự khóa khi chưa bật hoặc đã thu hồi).\n4. Trợ lý AI DOSANA: Hỏi tóm tắt danh mục cửa hàng, tổng quan doanh thu tổng hợp hoặc tư vấn kênh VPBank.'
    : isEn
      ? 'DOSANA User Guide (Advisory-only Multi-Channel Revenue Reconciliation):\n1. Cashflow Overview (SC-1): Track GMV, match rate, in-transit funds (IN_TRANSIT), open exposure, and Daily Summary.\n2. Reconciliation & Order Detail (SC-2 / SC-3): Filter anomalies (P1 customer overpayments first), inspect 5-source evidence, run System 2 reinvestigation, or prepare advisory drafts.\n3. Action Queue & 2-Level Approval (SC-4): Manage Maker–Checker / Sole-Owner 2-Step approvals and manual closures.\n4. Reports & VPBank Advisory (SC-5): Review period reports and compare channels with the 01/08/2026 VPBank fee schedule.\n5. Import CSV & Consent (SC-6) & Audit Log (SC-8): Enable data_processing to validate CSV files, manage consents, and inspect audit history.\n6. AI Assistant & Zalo Bot: Ask cross-screen questions in chat or use Zalo commands (/help, /shops, /switch, /summary).'
      : 'Hướng dẫn sử dụng DOSANA (Trợ lý đối soát doanh thu & dòng tiền đa kênh — chỉ tư vấn):\n1. Tổng quan dòng tiền (SC-1): Xem doanh thu (GMV), tỷ lệ khớp, tiền đang về (IN_TRANSIT), sai lệch mở và Tóm tắt chủ động.\n2. Đối soát giao dịch & Chi tiết đơn (SC-2 / SC-3): Lọc đơn lệch theo kênh/ưu tiên P1-P3, xem chứng từ 5 nguồn, bấm Kiểm tra lại (System 2) hoặc điền sẵn bản nháp xử lý.\n3. Yêu cầu xử lý & Duyệt 2 cấp (SC-4): Duyệt Maker–Checker (SME) hoặc Chủ hộ xác nhận 2 bước và đóng thủ công có lý do.\n4. Báo cáo & Kênh VPBank (SC-5): Xem/in báo cáo theo kỳ và tham khảo biểu phí VPBank 01/08/2026 (chưa VAT).\n5. Nạp dữ liệu CSV, Đồng ý (SC-6) & Nhật ký kiểm toán (SC-8): Bật quyền data_processing để nạp CSV, quản lý 3 quyền đồng ý độc lập và xem lịch sử kiểm toán.\n6. Trợ lý AI & Zalo Bot: Chat theo ngữ cảnh màn hình hoặc dùng lệnh Zalo (/help, /shops, /switch, /summary).'

  const uiActions = isRm
    ? [
        {
          type: 'navigate' as const,
          label: isEn ? 'RM Cashflow Health (SC-7)' : 'Sức khỏe dòng tiền RM (SC-7)',
          params: { screen_id: 'SC-7', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Reports & VPBank Advisory (SC-5)' : 'Báo cáo & Kênh VPBank (SC-5)',
          params: { screen_id: 'SC-5', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Consent & Sharing (SC-6)' : 'Hồ sơ & Đồng ý chia sẻ (SC-6)',
          params: { screen_id: 'SC-6', merchant_id: merchantId },
          requires_confirm: true,
        },
      ]
    : [
        {
          type: 'navigate' as const,
          label: isEn ? 'Cashflow Overview (SC-1)' : 'Tổng quan dòng tiền (SC-1)',
          params: { screen_id: 'SC-1', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Discrepancy Orders (SC-2)' : 'Đối soát giao dịch (SC-2)',
          params: { screen_id: 'SC-2', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Action & Approval Queue (SC-4)' : 'Yêu cầu xử lý & duyệt (SC-4)',
          params: { screen_id: 'SC-4', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Reports & VPBank Advisory (SC-5)' : 'Báo cáo & Kênh VPBank (SC-5)',
          params: { screen_id: 'SC-5', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Consent & Privacy (SC-6)' : 'Hồ sơ & Đồng ý (SC-6)',
          params: { screen_id: 'SC-6', merchant_id: merchantId },
          requires_confirm: true,
        },
      ]

  const suggestedQuestions = isRm
    ? isEn
      ? [
          'Show aggregate cashflow summary for my assigned merchants',
          'Recommend VPBank channels and 01/08/2026 fee schedule',
          'How does vpbank_sharing consent work?',
        ]
      : [
          'Tóm tắt danh mục cửa hàng được phân công',
          'Đề xuất kênh thu và biểu phí VPBank 01/08/2026',
          'Cơ chế đồng ý chia sẻ dữ liệu hoạt động ra sao?',
        ]
    : isEn
      ? [
          'How many anomalous transactions are there?',
          'Show revenue overview for this merchant',
          'Recommend VPBank channels and 01/08/2026 fee schedule',
        ]
      : [
          'Có bao nhiêu giao dịch bất thường?',
          'Tóm tắt tổng quan doanh thu cửa hàng này',
          'Đề xuất kênh thu và biểu phí VPBank 01/08/2026',
        ]

  return {
    thread_id: request.thread_id,
    status: 'answered',
    answer,
    facts: { merchant_id: merchantId, faq_id: 'faq-app-usage', category: 'app_guide' },
    filters_used: { merchant_id: merchantId, route: 'offline_user_guide' },
    evidence_refs: [],
    ui_actions: uiActions,
    data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
    suggested_questions: suggestedQuestions,
    advisory_only: true,
    disclaimer,
    model: 'faq-fast-path',
    fallback_used: false,
  }
}

function buildOfflineOutOfScopeResponse(
  request: AssistantQueryRequest,
  isEn: boolean,
): AssistantQueryResponse {
  const disclaimer = isEn ? ADVISORY_DISCLAIMER_EN : ADVISORY_DISCLAIMER
  const merchantId = request.page_context.merchant_id
  const asOfDate = request.page_context.as_of_date?.trim() || '2026-12-02'
  const isRm = request.actor_role === 'rm_vpbank'
  const activeOrder = isRm ? null : (request.page_context.order_id ?? null)

  const answer = isRm
    ? isEn
      ? "Sorry, this request is outside DOSANA's scope for the VPBank RM view. I only assist with aggregate cashflow summaries for assigned merchants, VPBank channel & fee schedule advisory, and data-sharing consent guidance. Please choose an AI option or system screen below:"
      : 'Xin lỗi, nội dung này nằm ngoài phạm vi hỗ trợ của Trợ lý DOSANA (góc nhìn RM VPBank). Mình chỉ hỗ trợ tổng hợp dòng tiền danh mục cửa hàng được phân công, tư vấn kênh & biểu phí VPBank và hướng dẫn cơ chế đồng ý chia sẻ dữ liệu. Bạn hãy chọn một chức năng AI hoặc màn hình hệ thống bên dưới:'
    : isEn
      ? "Sorry, this request is outside DOSANA's scope. I only assist with revenue reconciliation, cashflow monitoring, discrepancy investigation, advisory drafts, and VPBank payment channel recommendations. Please choose an AI capability or system screen below:"
      : 'Xin lỗi, nội dung này nằm ngoài phạm vi hỗ trợ của Trợ lý DOSANA. Mình chỉ hỗ trợ đối soát doanh thu, theo dõi dòng tiền, phân tích đơn lệch, soạn bản nháp xử lý (chỉ tư vấn) và tư vấn kênh thanh toán VPBank. Bạn hãy chọn một chức năng AI hoặc màn hình hệ thống bên dưới:'

  const uiActions = isRm
    ? [
        {
          type: 'navigate' as const,
          label: isEn ? 'RM Cashflow Health (SC-7)' : 'Sức khỏe dòng tiền RM (SC-7)',
          params: { screen_id: 'SC-7', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Reports & VPBank Advisory (SC-5)' : 'Báo cáo & Kênh VPBank (SC-5)',
          params: { screen_id: 'SC-5', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Consent & Sharing (SC-6)' : 'Hồ sơ & Đồng ý chia sẻ (SC-6)',
          params: { screen_id: 'SC-6', merchant_id: merchantId },
          requires_confirm: true,
        },
      ]
    : [
        {
          type: 'navigate' as const,
          label: isEn ? 'Cashflow Overview (SC-1)' : 'Tổng quan dòng tiền (SC-1)',
          params: { screen_id: 'SC-1', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Discrepancy Orders (SC-2)' : 'Đối soát giao dịch (SC-2)',
          params: { screen_id: 'SC-2', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Action & Approval Queue (SC-4)' : 'Yêu cầu xử lý & duyệt (SC-4)',
          params: { screen_id: 'SC-4', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Reports & VPBank Advisory (SC-5)' : 'Báo cáo & Kênh VPBank (SC-5)',
          params: { screen_id: 'SC-5', merchant_id: merchantId },
          requires_confirm: true,
        },
        {
          type: 'navigate' as const,
          label: isEn ? 'Consent & Privacy (SC-6)' : 'Hồ sơ & Đồng ý (SC-6)',
          params: { screen_id: 'SC-6', merchant_id: merchantId },
          requires_confirm: true,
        },
      ]

  const suggestedQuestions = buildFallbackSuggestions(
    undefined,
    isEn ? 'en' : 'vi',
    request.actor_role ?? 'merchant_owner',
    activeOrder,
    5,
  )

  return {
    thread_id: request.thread_id,
    status: 'answered',
    answer,
    facts: { merchant_id: merchantId, out_of_scope: true },
    filters_used: { merchant_id: merchantId, route: 'offline_out_of_scope' },
    evidence_refs: [],
    ui_actions: uiActions,
    data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
    suggested_questions: suggestedQuestions,
    advisory_only: true,
    disclaimer,
    model: 'mock',
    fallback_used: false,
  }
}

function buildOfflineAssistantResponse(
  request: AssistantQueryRequest,
): AssistantQueryResponse {
  const isEn = isEnglishOffline(request)
  const disclaimer = isEn ? ADVISORY_DISCLAIMER_EN : ADVISORY_DISCLAIMER
  const q = request.question.toLowerCase()
  const merchantId = request.page_context.merchant_id
  const asOfDate = request.page_context.as_of_date?.trim() || '2026-12-02'
  const explicitOrderInQuestion =
    request.target_context?.order_id ??
    request.question.match(/\bORD-\d{5}\b/i)?.[0]?.toUpperCase() ??
    null
  const matchedOrder =
    explicitOrderInQuestion ?? request.page_context.order_id ?? null

  if (
    !request.explicit_reinvestigate &&
    !explicitOrderInQuestion &&
    OFFLINE_USER_GUIDE_RE.test(request.question)
  ) {
    return buildOfflineUserGuideResponse(request, isEn)
  }

  if (
    !request.explicit_reinvestigate &&
    (OFFLINE_CREDIT_OR_LOAN_OOS_RE.test(request.question) ||
      (!explicitOrderInQuestion && OFFLINE_EXPLICIT_OOS_RE.test(request.question)))
  ) {
    return buildOfflineOutOfScopeResponse(request, isEn)
  }

  if (request.actor_role === 'rm_vpbank') {
    if (explicitOrderInQuestion) {
      return {
        thread_id: request.thread_id,
        status: 'denied',
        answer: isEn
          ? 'The RM perspective (SC-7) only exposes aggregate cashflow metrics for assigned merchants with vpbank_sharing enabled and blocks order-level details.'
          : 'Góc nhìn RM (SC-7) chỉ được xem chỉ số tổng hợp của các cửa hàng được phân công đã bật vpbank_sharing, không truy xuất chi tiết từng đơn hàng.',
        facts: { actor_role: 'rm_vpbank' },
        filters_used: { actor_role: 'rm_vpbank', screen_id: 'SC-7' },
        evidence_refs: [],
        ui_actions: [],
        data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
        disclaimer,
        model: 'mock',
        fallback_used: false,
      }
    }
    if (!OFFLINE_RM_DOMAIN_RE.test(request.question)) {
      return buildOfflineOutOfScopeResponse(request, isEn)
    }
    return {
      thread_id: request.thread_id,
      status: 'answered',
      answer: isEn
        ? `Offline RM portfolio view for ${merchantId}: aggregate cashflow health summary is ready on SC-7 (dual consent verified).`
        : `Chế độ mock ngoại tuyến góc nhìn RM cho ${merchantId}: báo cáo sức khỏe dòng tiền tổng hợp sẵn sàng tại SC-7 (đã xác minh đồng ý kép).`,
      facts: { merchant_id: merchantId, actor_role: 'rm_vpbank' },
      filters_used: { actor_role: 'rm_vpbank', screen_id: 'SC-7' },
      evidence_refs: [],
      ui_actions: [
        {
          type: 'navigate',
          label: isEn ? 'Open Cashflow Health (SC-7)' : 'Mở Sức khỏe dòng tiền (SC-7)',
          params: { screen_id: 'SC-7', merchant_id: merchantId },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
        elapsed_ms: 15,
      },
      advisory_only: true,
      disclaimer,
      model: 'mock',
      fallback_used: false,
    }
  }

  if (
    request.explicit_reinvestigate ||
    q.includes('kiểm tra lại') ||
    q.includes('điều tra') ||
    q.includes('tuyến thẻ') ||
    q.includes('reinvestigate')
  ) {
    const targetOrder = matchedOrder ?? 'ORD-00223'
    return {
      thread_id: request.thread_id,
      status: 'needs_review',
      answer: isEn
        ? `System 2 reinvestigation result (offline mock) for ${targetOrder} (2/2): independent forward/backward checks completed on read-only snapshot; provider confirmation is needed before human approval.`
        : `Kết quả điều tra System 2 (chế độ ngoại tuyến) cho ${targetOrder} (2/2): Đã chạy đối chiếu độc lập xuôi/ngược dòng trên snapshot read-only; cần bổ sung chứng từ xác nhận từ nhà cung cấp trước khi điều chỉnh kết quả đối soát.`,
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
          label: isEn ? `Open order ${targetOrder}` : `Mở chi tiết đơn ${targetOrder}`,
          params: { screen_id: 'SC-3', merchant_id: merchantId, order_id: targetOrder },
          requires_confirm: false,
        },
        {
          type: 'highlight_evidence',
          label: isEn ? 'Highlight evidence' : 'Đánh dấu chứng từ đối chiếu',
          params: { order_id: targetOrder, evidence_ids: ['PAY-000219', 'CTR-0324', 'CTR-0325'] },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
      investigation_id: 'inv-offline-demo',
      investigation_report: {
        investigation_id: 'inv-offline-demo',
        snapshot_id: 'snap-offline-demo',
        rule_version: 'b1-v1',
        as_of_date: asOfDate,
        order_id: targetOrder,
        status: 'needs_review',
        consensus_ratio: '2/2',
        summary: isEn
          ? 'Agent A (forward) and Agent B (backward) reached 2/2 consensus requiring provider rail confirmation.'
          : 'Agent A (xuôi dòng) và Agent B (ngược dòng) đồng thuận 2/2 cần chứng từ xác nhận tuyến giao dịch.',
        proofs: [],
        evidence_refs: ['PAY-000219', 'CTR-0324', 'CTR-0325'],
        missing_evidence: [
          isEn
            ? 'Provider confirmation of actual payment card rail'
            : 'Chứng từ xác nhận tuyến thẻ thực tế từ cổng thanh toán',
        ],
        recommended_next_step: isEn
          ? 'Attach confirmation evidence and submit for human approval before re-running reconciliation.'
          : 'Bổ sung chứng từ xác nhận và trình người phụ trách duyệt trước khi chạy lại đối soát.',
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
      disclaimer,
      model: 'mock',
      fallback_used: false,
    }
  }

  if (
    !explicitOrderInQuestion &&
    !q.includes('đơn này') &&
    !q.includes('this order') &&
    (q.includes('bất thường') ||
      q.includes('rủi ro cao') ||
      q.includes('đơn lệch') ||
      q.includes('sai lệch') ||
      q.includes('anomal') ||
      q.includes('high risk') ||
      q.includes('high-risk') ||
      q.includes('discrepan'))
  ) {
    const priority =
      q.includes('rủi ro cao') || q.includes('high risk') || q.includes('high-risk') || /\bp1\b/.test(q)
        ? 'P1'
        : /\bp2\b/.test(q)
          ? 'P2'
          : /\bp3\b/.test(q)
            ? 'P3'
            : undefined
    const channelCode =
      q.includes('shopeefood') || q.includes('shopee food') || /\bsfood\b/.test(q)
        ? 'SFOOD'
        : q.includes('shopee')
          ? 'SHOPEE'
          : q.includes('tiktok')
            ? 'TIKTOK'
            : q.includes('lazada')
              ? 'LAZADA'
              : q.includes('grab')
                ? 'GRAB'
                : /\bweb\b/.test(q)
                  ? 'WEB'
                  : /\bpos\b/.test(q)
                    ? 'POS'
                    : undefined
    const filterParams: Record<string, unknown> = {
      screen_id: 'SC-2',
      merchant_id: merchantId,
      only_anomalies: true,
      ...(priority ? { priority } : {}),
      ...(channelCode ? { channel_code: channelCode } : {}),
    }
    const labelParts = [isEn ? 'Anomalies only' : 'Chỉ đơn bất thường']
    if (priority) labelParts.push(priority)
    if (channelCode) labelParts.push(channelCode)

    return {
      thread_id: request.thread_id,
      status: 'answered',
      answer: isEn
        ? `Offline mock mode for ${merchantId}. Prepared an anomaly filter (excluding NONE matched and IN_TRANSIT orders) so you can inspect exceptions directly on the Orders list.`
        : `Đang ở chế độ mock ngoại tuyến cho cửa hàng ${merchantId}. Hệ thống đã chuẩn bị bộ lọc giao dịch bất thường (loại trừ đơn khớp NONE và đang về IN_TRANSIT) để bạn kiểm tra ngay trên danh sách đơn.`,
      facts: { merchant_id: merchantId, mode: 'offline_mock', only_anomalies: true },
      filters_used: filterParams,
      evidence_refs: [],
      ui_actions: [
        {
          type: 'apply_filter',
          label: isEn
            ? `Filter orders: ${labelParts.join(' · ')}`
            : `Lọc đơn: ${labelParts.join(' · ')}`,
          params: filterParams,
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
      disclaimer,
      model: 'mock',
      fallback_used: false,
    }
  }

  if (
    q.includes('hồ sơ') ||
    q.includes('tháng 11') ||
    q.includes('case') ||
    q.includes('november') ||
    q.includes('resolved')
  ) {
    return {
      thread_id: request.thread_id,
      status: 'answered',
      answer: isEn
        ? `Offline mock mode for merchant ${merchantId}. Click below to open Discrepancy Orders (SC-2) and apply period filters.`
        : `Đang ở chế độ mock ngoại tuyến cho cửa hàng ${merchantId}. Bạn có thể bấm nút bên dưới để mở ngay Danh sách đơn lệch (SC-2) và áp bộ lọc kiểm tra.`,
      facts: { merchant_id: merchantId, mode: 'offline_mock' },
      filters_used: { merchant_id: merchantId, screen_id: 'SC-2' },
      evidence_refs: [],
      ui_actions: [
        {
          type: 'navigate',
          label: isEn
            ? 'Open Discrepancy Orders (SC-2)'
            : 'Mở Danh sách đơn lệch (SC-2)',
          params: { screen_id: 'SC-2', merchant_id: merchantId },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
      disclaimer,
      model: 'mock',
      fallback_used: false,
    }
  }

  if (
    matchedOrder &&
    (explicitOrderInQuestion !== null || OFFLINE_ORDER_CUE_RE.test(request.question))
  ) {
    return {
      thread_id: request.thread_id,
      status: 'answered',
      answer: isEn
        ? `Viewing order context ${matchedOrder} for merchant ${merchantId} (offline mock mode — configure VITE_API_URL to connect live Backend + AI Service). Open Order Detail to review explanation, evidence, and advisory drafts.`
        : `Đang xem ngữ cảnh đơn ${matchedOrder} của cửa hàng ${merchantId} (chế độ ngoại tuyến — bật VITE_API_URL để nối Backend + AI Service thật). Bạn có thể mở chi tiết đơn để xem giải thích, chứng từ và soạn nháp.`,
      facts: { merchant_id: merchantId, order_id: matchedOrder },
      filters_used: { merchant_id: merchantId, order_id: matchedOrder },
      evidence_refs: [],
      ui_actions: [
        {
          type: 'open_order',
          label: isEn
            ? `Open order detail ${matchedOrder}`
            : `Mở chi tiết đơn ${matchedOrder}`,
          params: { screen_id: 'SC-3', merchant_id: merchantId, order_id: matchedOrder },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
      disclaimer,
      model: 'mock',
      fallback_used: false,
    }
  }

  if (
    /(?:vpbank|biểu phí|kênh|tổng quan|doanh thu|dòng tiền|đồng ý|consent|đối soát|sc-1|sc-2|sc-4|sc-5|sc-6|overview|revenue|cashflow|fee schedule|channel|reconcil)/i.test(
      request.question,
    )
  ) {
    return {
      thread_id: request.thread_id,
      status: 'answered',
      answer: isEn
        ? `DOSANA Assistant is tracking merchant ${merchantId} on ${request.page_context.screen_id}. Ask about an order ID (e.g. ORD-00047, ORD-00373, ORD-00223), period case metrics, or the VPBank 01/08/2026 fee schedule.`
        : `Trợ lý DOSANA đang nhận ngữ cảnh cửa hàng ${merchantId} tại màn hình ${request.page_context.screen_id}. Hãy hỏi về một mã đơn (vd. ORD-00047, ORD-00373, ORD-00223), thống kê hồ sơ theo kỳ, hoặc biểu phí VPBank 01/08/2026.`,
      facts: { merchant_id: merchantId, screen_id: request.page_context.screen_id },
      filters_used: { merchant_id: merchantId, screen_id: request.page_context.screen_id },
      evidence_refs: [],
      ui_actions: [
        {
          type: 'navigate',
          label: isEn ? 'Open Discrepancy Orders (SC-2)' : 'Mở Đối soát giao dịch (SC-2)',
          params: { screen_id: 'SC-2', merchant_id: merchantId },
          requires_confirm: false,
        },
        {
          type: 'navigate',
          label: isEn ? 'Open Reports & VPBank Advisory (SC-5)' : 'Mở Báo cáo & Kênh VPBank (SC-5)',
          params: { screen_id: 'SC-5', merchant_id: merchantId },
          requires_confirm: false,
        },
      ],
      data_version: { as_of_date: asOfDate, rule_version: 'b1-v1' },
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
      disclaimer,
      model: 'mock',
      fallback_used: false,
    }
  }

  return buildOfflineOutOfScopeResponse(request, isEn)
}

export class HttpAssistantService implements AssistantService {
  private readonly baseUrl: string
  private readonly fetchImpl: typeof fetch
  private readonly timeoutMs: number
  private readonly tokenProvider?: () => string | null

  constructor(
    baseUrl: string = readApiBase(),
    fetchImpl: typeof fetch = globalThis.fetch.bind(globalThis),
    timeoutMs: number = DEFAULT_ASSISTANT_TIMEOUT_MS,
    tokenProvider?: () => string | null,
  ) {
    this.baseUrl = baseUrl.trim()
    this.fetchImpl = withNetworkErrorMessage(fetchImpl)
    this.timeoutMs = Math.max(100, timeoutMs)
    this.tokenProvider = tokenProvider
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
    const timeoutController = new AbortController()
    let timedOut = false

    const onCallerAbort = () => {
      timeoutController.abort()
    }
    if (signal?.aborted) {
      timeoutController.abort()
    } else if (signal) {
      signal.addEventListener('abort', onCallerAbort, { once: true })
    }

    const timer = globalThis.setTimeout(() => {
      timedOut = true
      timeoutController.abort()
    }, this.timeoutMs)

    let response: Response
    try {
      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      }
      const token = this.tokenProvider?.()
      if (token) {
        headers['X-Session-Token'] = token
      }
      response = await this.fetchImpl(url, {
        method: 'POST',
        headers,
        body: JSON.stringify(request),
        signal: timeoutController.signal,
      })
    } catch (err: unknown) {
      if (timedOut && !signal?.aborted) {
        const seconds = Math.max(1, Math.round(this.timeoutMs / 1000))
        throw new ApiError(
          408,
          'Request Timeout',
          url,
          `Trợ lý AI phản hồi quá thời gian cho phép (${seconds} giây). Vui lòng thử lại hoặc thu gọn câu hỏi.`,
        )
      }
      throw err
    } finally {
      globalThis.clearTimeout(timer)
      signal?.removeEventListener('abort', onCallerAbort)
    }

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
    const seenSuggestions = new Set<string>()
    const normalizedSuggestions: string[] = []
    if (Array.isArray(raw.suggested_questions)) {
      for (const item of raw.suggested_questions) {
        if (typeof item !== 'string') continue
        const trimmed = item.trim()
        if (!trimmed || seenSuggestions.has(trimmed)) continue
        seenSuggestions.add(trimmed)
        normalizedSuggestions.push(trimmed)
      }
    }
    return {
      ...raw,
      ui_actions: filterSafeUiActions(raw.ui_actions ?? []),
      suggested_questions: normalizedSuggestions,
    }
  }
}
