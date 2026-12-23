import type { AiAdvisorService } from '../application/ports.ts'
import { requiresSecondApprover } from '../domain/approval.ts'
import { ownerTeamLabel } from '../domain/ownerTeams.ts'
import { formatVnd, rootCauseName } from '../domain/rootCauses.ts'
import type {
  DraftOption,
  DraftType,
  Locale,
  OrderDetail,
  OrderExplanation,
  VpbankSuggestionData,
} from '../domain/types.ts'

export const SIMULATED_AI_DELAY_MS = 600

export const IN_TRANSIT_LOCK_REASON =
  'Đơn đang trong hạn quyết toán — chưa được khiếu nại'

export const VPBANK_SOURCE_FOOTER =
  'Nguồn: Biểu phí dịch vụ chấp nhận thanh toán VPBank, hiệu lực 01/08/2026 (chưa VAT).'

export const VPBANK_SOURCE_FOOTER_EN =
  'Source: VPBank merchant acquiring fee schedule effective 01/08/2026 (excl. VAT).'

export const VPBANK_CONFIRM_TEXT = 'Cần VPBank xác nhận'

export const VPBANK_CONFIRM_TEXT_EN = 'Needs VPBank confirmation'

// Published fees copied from ai/app/infrastructure/knowledge/vpbank_official_2026_08.json (effective 01/08/2026, excl. VAT)
export const VPBANK_PUBLISHED_FEES = {
  MerchantQR: {
    vi: 'VietQR Pay 0,3%; VietQR Global 0,6%; QR thẻ quốc tế 0,6%–2,2% (trong nước) / 1,5%–3,8% (nước ngoài) — chưa VAT; không phí thuê thiết bị POS.',
    en: 'VietQR Pay 0.3%; VietQR Global 0.6%; international card QR 0.6%–2.2% (domestic-issued) / 1.5%–3.8% (foreign-issued), excl. VAT; no POS rental fee.',
  },
  EcomPay: {
    vi: 'Thẻ nội địa 0,7% + 1.500 ₫/GD; thẻ quốc tế 1,4%–2,2% (trong nước) / 3,5%–3,8% (nước ngoài) + 2.500 ₫ (MPGS) hoặc 3.000 ₫ (CYBS)/GD; duy trì cổng quốc tế 700.000 ₫/MID/tháng (chưa VAT). Phí ví/QR: Cần VPBank xác nhận.',
    en: 'Domestic card 0.7% + 1,500 VND/txn; international card 1.4%–2.2% (domestic-issued) / 3.5%–3.8% (foreign-issued) + 2,500 VND (MPGS) or 3,000 VND (CYBS)/txn; intl. gateway 700,000 VND/MID/month (excl. VAT). E-wallet/QR: Needs VPBank confirmation.',
  },
  'POS/SmartPOS': {
    vi: 'Thẻ ghi nợ nội địa 0,7%; thẻ quốc tế 1,2%–2,2% (trong nước) / 3,5%–3,8% (nước ngoài); thuê POS 3G 160.000 ₫/tháng hoặc SmartPOS 200.000 ₫/tháng (miễn nếu doanh số >= 60.000.000 ₫/tháng) — chưa VAT.',
    en: 'Domestic debit card 0.7%; international card 1.2%–2.2% (domestic-issued) / 3.5%–3.8% (foreign-issued); POS 3G 160,000 VND/mo or SmartPOS 200,000 VND/mo (waived at >= 60,000,000 VND/mo), excl. VAT.',
  },
  SoftPOS: {
    vi: 'Thẻ ghi nợ nội địa 0,7%; thẻ quốc tế 1,2%–2,2% (trong nước) / 3,5%–3,8% (nước ngoài); phí duy trì 50.000 ₫/tháng (miễn nếu doanh số >= 100.000.000 ₫/tháng) — chưa VAT.',
    en: 'Domestic debit card 0.7%; international card 1.2%–2.2% (domestic-issued) / 3.5%–3.8% (foreign-issued); maintenance fee 50,000 VND/mo (waived at >= 100,000,000 VND/mo), excl. VAT.',
  },
} as const

const COD_CHANNELS = new Set([
  'COD',
  'GHTK',
  'JNT',
  'GHN',
  'VTP',
  'VIETTELPOST',
])

const MARKETPLACE_CHANNELS = new Set([
  'SHOPEE',
  'TIKTOK',
  'LAZADA',
  'TIKI',
  'SENDO',
  'GRAB',
  'SFOOD',
])

const MARKETPLACE_LABELS: Record<string, string> = {
  SHOPEE: 'Shopee',
  TIKTOK: 'TikTok Shop',
  LAZADA: 'Lazada',
  TIKI: 'Tiki',
  SENDO: 'Sendo',
  GRAB: 'GrabFood',
  SFOOD: 'ShopeeFood',
}

function delayWithAbort(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(new DOMException('Đã hủy yêu cầu mô phỏng AI.', 'AbortError'))
      return
    }

    const onAbort = () => {
      globalThis.clearTimeout(timerId)
      reject(new DOMException('Đã hủy yêu cầu mô phỏng AI.', 'AbortError'))
    }

    const timerId = globalThis.setTimeout(() => {
      signal?.removeEventListener('abort', onAbort)
      resolve()
    }, ms)

    signal?.addEventListener('abort', onAbort, { once: true })
  })
}

function getTotalFeesVnd(order: OrderDetail): number {
  return (
    order.fees.processing_fee_vnd +
    order.fees.commission_vnd +
    order.fees.withholding_vnd +
    order.fees.shipping_merchant_vnd
  )
}

function summarizeEvidence(order: OrderDetail): string {
  const mismatchItems = order.evidence.filter((item) => item.mismatch)
  const target =
    mismatchItems.length > 0 ? mismatchItems : order.evidence.slice(0, 2)

  if (target.length === 0) {
    return 'chưa có bản ghi bằng chứng chi tiết đi kèm'
  }

  return target
    .map((item) => `${item.record_id} (${item.summary})`)
    .join('; ')
}

function formatApprovalRequirement(order: OrderDetail): string {
  const needsTwo =
    order.approval_level === 2 ||
    requiresSecondApprover(order.open_exposure_vnd, order.changes_books)

  if (order.approval_level === 0 && !needsTwo) {
    return 'không cần phê duyệt'
  }
  if (needsTwo) {
    return 'cần phê duyệt 2 cấp độc lập (Maker–Checker)'
  }
  return 'cần phê duyệt 1 cấp'
}

export class MockAiAdvisorService implements AiAdvisorService {
  readonly inTransitLockReason = IN_TRANSIT_LOCK_REASON
  private readonly delayMs: number

  constructor(delayMs: number = SIMULATED_AI_DELAY_MS) {
    this.delayMs = delayMs
  }

  getDraftOptions(order: OrderDetail): DraftOption[] {
    const isInTransit = order.root_cause_code === 'IN_TRANSIT'

    if (isInTransit) {
      return [
        {
          type: 'claim',
          label: 'Nháp khiếu nại sàn/ĐVVC',
          enabled: false,
          disabledReason: IN_TRANSIT_LOCK_REASON,
        },
        {
          type: 'refund',
          label: 'Nháp hoàn tiền khách',
          enabled: false,
          disabledReason: IN_TRANSIT_LOCK_REASON,
        },
        {
          type: 'journal',
          label: 'Nháp bút toán chỉnh sổ',
          enabled: false,
          disabledReason: IN_TRANSIT_LOCK_REASON,
        },
      ]
    }

    return [
      {
        type: 'claim',
        label: 'Nháp khiếu nại sàn/ĐVVC',
        enabled: order.open_exposure_vnd > 0,
        disabledReason:
          order.open_exposure_vnd > 0
            ? null
            : 'Chỉ bật khi shop còn thiếu tiền phải thu (sai lệch mở > 0 ₫).',
      },
      {
        type: 'refund',
        label: 'Nháp hoàn tiền khách',
        enabled: order.open_exposure_vnd < 0,
        disabledReason:
          order.open_exposure_vnd < 0
            ? null
            : 'Chỉ bật khi shop đang giữ thừa tiền của khách (sai lệch mở < 0 ₫).',
      },
      {
        type: 'journal',
        label: 'Nháp bút toán chỉnh sổ',
        enabled: order.changes_books,
        disabledReason: order.changes_books
          ? null
          : 'Đơn hàng này không phát sinh điều chỉnh sổ kế toán.',
      },
    ]
  }

  async explainOrder(
    order: OrderDetail,
    signal?: AbortSignal,
  ): Promise<OrderExplanation> {
    await delayWithAbort(this.delayMs, signal)

    const totalFees = getTotalFeesVnd(order)
    const causeLabel = rootCauseName(order.root_cause_code)
    const evidenceText = summarizeEvidence(order)
    const approvalText = formatApprovalRequirement(order)
    const netText =
      typeof order.contractual_net_vnd === 'number'
        ? formatVnd(order.contractual_net_vnd)
        : 'Chưa xác định'
    const ownerLabel = ownerTeamLabel(order.owner_team)

    if (order.root_cause_code === 'IN_TRANSIT') {
      const payoutClause = order.expected_payout_date
        ? ` với ngày dự kiến chi trả ${order.expected_payout_date}`
        : ''
      return {
        whatHappened: `Đơn ${order.order_id} (${order.channel_code}) có thực nhận theo hợp đồng ${netText} (khách phải trả ${formatVnd(order.customer_payable_vnd)}, tổng phí & khấu trừ ${formatVnd(totalFees)}) và giá trị sai lệch mở hiện bằng ${formatVnd(order.open_exposure_vnd)}.`,
        why: `Đơn đang ở trạng thái "${causeLabel}" (${order.root_cause_code})${payoutClause} — đây là tiền đang về trong hạn, không phải tiền mất. Bằng chứng ghi nhận: ${evidenceText}.`,
        nextStep: `Không cần khiếu nại hay lập bút toán lúc này (phụ trách: ${ownerLabel}). Chỉ theo dõi cho đến hết hạn quyết toán${order.expected_payout_date ? ` (${order.expected_payout_date})` : ''}.`,
      }
    }

    if (order.open_exposure_vnd < 0) {
      const overpaidAmount = formatVnd(Math.abs(order.open_exposure_vnd))
      return {
        whatHappened: `Đơn ${order.order_id} (${order.channel_code}) phát sinh khoản shop đang giữ thừa của khách ${overpaidAmount} (sai lệch mở ${formatVnd(order.open_exposure_vnd)} so với thực nhận hợp đồng ${netText}).`,
        why: `Nguyên nhân đối soát là "${causeLabel}" (${order.root_cause_code}). Bằng chứng lệch ghi nhận tại ${evidenceText}.`,
        nextStep: `Ưu tiên số 1: soạn nháp hoàn tiền ${overpaidAmount} cho khách${order.changes_books ? ' kèm nháp bút toán điều chỉnh sổ kế toán' : ''}, sau đó trình qua biểu mẫu phê duyệt (${approvalText}, phụ trách: ${ownerLabel}).`,
      }
    }

    if (order.open_exposure_vnd > 0) {
      const shortageAmount = formatVnd(order.open_exposure_vnd)
      const payoutClause = order.expected_payout_date
        ? `, hạn dự kiến chi trả là ${order.expected_payout_date}`
        : ''
      return {
        whatHappened: `Đơn ${order.order_id} (${order.channel_code}) đang thiếu ${shortageAmount} chưa về so với thực nhận theo hợp đồng ${netText} (GMV ${formatVnd(order.gmv_vnd)}, tổng phí & khấu trừ ${formatVnd(totalFees)}).`,
        why: `Nguyên nhân đối soát là "${causeLabel}" (${order.root_cause_code})${payoutClause}. Bằng chứng lệch: ${evidenceText}.`,
        nextStep: `Soạn nháp khiếu nại sàn/ĐVVC cho khoản thiếu ${shortageAmount}${order.changes_books ? ' và chuẩn bị nháp bút toán chỉnh sổ' : ''}, rồi gửi qua biểu mẫu phê duyệt (${approvalText}, phụ trách: ${ownerLabel}).`,
      }
    }

    return {
      whatHappened: `Đơn ${order.order_id} (${order.channel_code}) có thực nhận theo hợp đồng ${netText} và giá trị sai lệch mở hiện là ${formatVnd(order.open_exposure_vnd)}.`,
      why: `Phân loại hiện tại là "${causeLabel}" (${order.root_cause_code}). Bằng chứng ghi nhận: ${evidenceText}.`,
      nextStep: order.changes_books
        ? `Kiểm tra nhu cầu điều chỉnh sổ kế toán và thực hiện quy trình duyệt (${approvalText}, phụ trách: ${ownerLabel}).`
        : `Không có khoản tiền lệch mở cần khiếu nại hay hoàn trả.`,
    }
  }

  async generateOrderDraft(
    order: OrderDetail,
    draftType: DraftType,
    signal?: AbortSignal,
  ): Promise<string> {
    await delayWithAbort(this.delayMs, signal)

    const option = this.getDraftOptions(order).find(
      (item) => item.type === draftType,
    )
    if (!option || !option.enabled) {
      throw new Error(
        option?.disabledReason ??
          'Loại bản nháp này không áp dụng cho đơn hàng hiện tại.',
      )
    }

    const totalFees = getTotalFeesVnd(order)
    const causeLabel = rootCauseName(order.root_cause_code)
    const orderDate = order.order_time.slice(0, 10)
    const absExposure = formatVnd(Math.abs(order.open_exposure_vnd))
    const approvalText = formatApprovalRequirement(order)
    const netText =
      typeof order.contractual_net_vnd === 'number'
        ? formatVnd(order.contractual_net_vnd)
        : 'Chưa xác định'
    const ownerLabel = ownerTeamLabel(order.owner_team)
    const evidenceLines =
      order.evidence.length > 0
        ? order.evidence
            .map(
              (item) =>
                `- [${item.source}] ${item.record_id}: ${item.summary}${typeof item.amount_vnd === 'number' ? ` (${formatVnd(item.amount_vnd)})` : ''}`,
            )
            .join('\n')
        : '- Chưa có mã bản ghi bằng chứng.'

    switch (draftType) {
      case 'claim':
        return [
          `Tiêu đề: [Khiếu nại đối soát] Đơn ${order.order_id} — ${causeLabel} (${order.channel_code})`,
          '',
          `Kính gửi: Bộ phận hỗ trợ đối soát đối tác kênh ${order.channel_code},`,
          '',
          `Cửa hàng ${order.merchant_id} đề nghị kiểm tra và đối soát chênh lệch tiền về của đơn hàng ${order.order_id} (ngày đặt ${orderDate}):`,
          `- Nguyên nhân ghi nhận: ${causeLabel} (${order.root_cause_code})`,
          `- GMV đơn hàng: ${formatVnd(order.gmv_vnd)}`,
          `- Khách hàng phải trả: ${formatVnd(order.customer_payable_vnd)}`,
          `- Tổng phí & khấu trừ theo hợp đồng: ${formatVnd(totalFees)}`,
          `- Thực nhận theo hợp đồng: ${netText}`,
          `- Hạn dự kiến chi trả: ${order.expected_payout_date ?? 'Chưa xác định'}`,
          `- Số tiền còn thiếu đề nghị bổ sung: ${absExposure}`,
          '',
          'Bằng chứng đối soát đính kèm (mã bản ghi hệ thống):',
          evidenceLines,
          '',
          `Đề nghị đối tác kiểm tra chứng từ và hoàn tất thanh toán khoản còn thiếu ${absExposure}.`,
          `[Bản nháp mô phỏng AI — ${approvalText} tại biểu mẫu Phê duyệt trước khi gửi.]`,
        ].join('\n')

      case 'refund':
        return [
          `Tiêu đề: [Đề xuất hoàn tiền thu thừa — Ưu tiên #1] Đơn ${order.order_id} (${order.channel_code})`,
          '',
          `Đơn vị phụ trách: ${ownerLabel} · Cửa hàng: ${order.merchant_id}`,
          `Thông tin đơn hàng: ${order.order_id} · Ngày đặt: ${orderDate} · Nguyên nhân: ${causeLabel} (${order.root_cause_code})`,
          '',
          'Số liệu đối soát:',
          `- Khách hàng phải trả theo đơn: ${formatVnd(order.customer_payable_vnd)}`,
          `- Thực nhận theo hợp đồng: ${netText}`,
          `- Khoản cửa hàng đang giữ thừa cần hoàn trả khách: ${absExposure}`,
          '',
          'Bằng chứng đối soát (không chứa thông tin cá nhân người mua):',
          evidenceLines,
          '',
          `Đề xuất xử lý: Thực hiện hoàn trả đúng khoản thu thừa ${absExposure} về phương thức thanh toán gốc của giao dịch${order.changes_books ? ' và ghi nhận bút toán điều chỉnh sổ kế toán tương ứng' : ''}.`,
          `[Bản nháp mô phỏng AI — ${approvalText} tại biểu mẫu Phê duyệt trước khi thực hiện.]`,
        ].join('\n')

      case 'journal':
        return [
          `Tiêu đề: [Nháp bút toán điều chỉnh sổ kế toán] Đơn ${order.order_id} — ${order.root_cause_code}`,
          '',
          `Cửa hàng: ${order.merchant_id} · Kênh: ${order.channel_code} · Ngày đơn: ${orderDate}`,
          `Nguyên nhân: ${causeLabel} (${order.root_cause_code}) · Phụ trách: ${ownerLabel}`,
          '',
          'Giá trị tham chiếu từ bộ luật đối soát:',
          `- Thực nhận theo hợp đồng: ${netText}`,
          `- Tổng phí & khấu trừ: ${formatVnd(totalFees)}`,
          `- Giá trị sai lệch mở cần điều chỉnh: ${formatVnd(order.open_exposure_vnd)} (tuyệt đối: ${absExposure})`,
          `- Hướng điều chỉnh đề xuất: ${order.open_exposure_vnd < 0 ? 'Ghi nhận khoản phải trả hoàn tiền thu thừa cho khách hàng' : 'Điều chỉnh công nợ phải thu / chi phí theo chứng từ đối soát'}`,
          '',
          'Chứng từ tham chiếu:',
          evidenceLines,
          '',
          `Yêu cầu kiểm soát: Bút toán có sửa sổ kế toán — ${approvalText} tại biểu mẫu Phê duyệt trước khi ghi sổ chính thức.`,
          '[Bản nháp mô phỏng AI — không tự hạch toán.]',
        ].join('\n')
    }
  }

  getVpbankSuggestion(
    order: OrderDetail,
    locale: Locale = 'vi',
  ): VpbankSuggestionData | null {
    const channel = order.channel_code.trim().toUpperCase()
    if (!channel) {
      return null
    }

    const isEn = locale === 'en'
    const confirmText = isEn ? VPBANK_CONFIRM_TEXT_EN : VPBANK_CONFIRM_TEXT
    const sourceText = isEn ? VPBANK_SOURCE_FOOTER_EN : VPBANK_SOURCE_FOOTER

    const isCodOrder =
      COD_CHANNELS.has(channel) ||
      order.root_cause_code === 'COD_NOT_REMITTED' ||
      order.evidence.some((item) => item.source === 'COD')

    if (isCodOrder) {
      return {
        service: 'MerchantQR',
        reason: isEn
          ? 'This order uses carrier COD collection; consider MerchantQR for your shop website, in-store, and bank transfer revenue so funds settle directly into your account with automatic order-code reconciliation.'
          : 'Đơn này thu hộ COD qua ĐVVC; gợi ý dùng MerchantQR cho phần doanh thu website, tại quầy và chuyển khoản của cửa hàng để tiền về thẳng tài khoản và đối soát tự động theo mã đơn.',
        scopeNote: isEn
          ? 'Applies to your shop website, in-store, and bank transfer revenue (does not directly replace carrier COD flows).'
          : 'Áp dụng cho doanh thu web, tại quầy và chuyển khoản của cửa hàng (không thay thế trực tiếp luồng COD của ĐVVC).',
        feeText: VPBANK_PUBLISHED_FEES.MerchantQR[locale],
        settlementTimeText: confirmText,
        sourceText,
      }
    }

    if (MARKETPLACE_CHANNELS.has(channel)) {
      const channelLabel = MARKETPLACE_LABELS[channel] ?? channel
      return {
        service: 'MerchantQR',
        reason: isEn
          ? `${channelLabel} orders follow the marketplace settlement flow; consider MerchantQR for your shop website, in-store, and bank transfer revenue to match bank credits centrally.`
          : `Đơn kênh ${channelLabel} đi theo quy trình quyết toán của sàn; gợi ý dùng MerchantQR cho phần doanh thu website, tại quầy và chuyển khoản của cửa hàng để khớp báo có tập trung.`,
        scopeNote: isEn
          ? 'Applies to your shop website, in-store, and bank transfer revenue (does not replace marketplace settlement flows).'
          : 'Áp dụng cho doanh thu web, tại quầy và chuyển khoản của cửa hàng (không thay luồng quyết toán trên sàn TMĐT).',
        feeText: VPBANK_PUBLISHED_FEES.MerchantQR[locale],
        settlementTimeText: confirmText,
        sourceText,
      }
    }

    if (
      channel === 'WEB' ||
      channel === 'ECOM' ||
      channel === 'ECOMMERCE' ||
      channel === 'ONLINE'
    ) {
      return {
        service: 'EcomPay',
        reason: isEn
          ? 'Online website payments fit EcomPay for centralized card and QR transaction management with order-by-order reconciliation.'
          : 'Đơn thanh toán trực tuyến trên kênh website phù hợp dùng EcomPay để quản lý tập trung giao dịch thẻ, QR và đối soát khớp từng đơn hàng.',
        scopeNote: null,
        feeText: VPBANK_PUBLISHED_FEES.EcomPay[locale],
        settlementTimeText: confirmText,
        sourceText,
      }
    }

    if (
      channel === 'QR' ||
      channel === 'VIETQR' ||
      channel === 'BANK' ||
      channel === 'TRANSFER' ||
      channel === 'BANK_TRANSFER'
    ) {
      return {
        service: 'MerchantQR',
        reason: isEn
          ? 'Bank transfer and QR orders fit MerchantQR to generate order-linked QR codes and match bank credits automatically.'
          : 'Đơn thanh toán chuyển khoản/QR phù hợp dùng MerchantQR để tạo mã QR gắn mã đơn, hỗ trợ khớp báo có ngân hàng tự động.',
        scopeNote: null,
        feeText: VPBANK_PUBLISHED_FEES.MerchantQR[locale],
        settlementTimeText: confirmText,
        sourceText,
      }
    }

    if (channel === 'SOFTPOS' || channel === 'MOBILE' || channel === 'KIOSK') {
      return {
        service: 'SoftPOS',
        reason: isEn
          ? 'Mobile and flexible sales channels fit SoftPOS to accept contactless card payments directly on a phone without buying a separate POS terminal.'
          : 'Kênh bán linh hoạt/di động phù hợp dùng SoftPOS để nhận thanh toán thẻ không tiếp xúc ngay trên điện thoại mà không cần đầu tư thiết bị POS rời.',
        scopeNote: null,
        feeText: VPBANK_PUBLISHED_FEES.SoftPOS[locale],
        settlementTimeText: confirmText,
        sourceText,
      }
    }

    if (
      channel === 'POS' ||
      channel === 'STORE' ||
      channel === 'COUNTER' ||
      channel === 'OFFLINE'
    ) {
      return {
        service: 'POS/SmartPOS',
        reason: isEn
          ? 'In-store counter payments fit POS/SmartPOS to accept cards and QR at the point of sale with clear transaction history and reconciliation evidence.'
          : 'Đơn thanh toán tại quầy phù hợp dùng POS/SmartPOS để chấp nhận thẻ và QR tại điểm bán với lịch sử giao dịch và chứng từ đối soát rõ ràng.',
        scopeNote: null,
        feeText: VPBANK_PUBLISHED_FEES['POS/SmartPOS'][locale],
        settlementTimeText: confirmText,
        sourceText,
      }
    }

    return {
      service: 'MerchantQR',
      reason: isEn
        ? `Consider MerchantQR for your shop website, in-store, and bank transfer revenue (current order channel: ${channel}) to automatically tag order codes on incoming payments.`
        : `Gợi ý dùng MerchantQR cho phần doanh thu website, tại quầy và chuyển khoản của cửa hàng (kênh đơn hiện tại: ${channel}) để tự động gắn mã đơn khi nhận tiền.`,
      scopeNote: isEn
        ? 'Applies to your shop website, in-store, and bank transfer revenue.'
        : 'Áp dụng cho doanh thu web, tại quầy và chuyển khoản của cửa hàng.',
      feeText: VPBANK_PUBLISHED_FEES.MerchantQR[locale],
      settlementTimeText: confirmText,
      sourceText,
    }
  }
}
