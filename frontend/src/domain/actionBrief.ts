import { formatVnd } from './rootCauses.ts'
import type { DailySummary, Locale } from './types.ts'

export interface ActionBrief {
  readonly reason: string
  readonly nextStep: string
}

export type LocalizedActionBrief = Readonly<Record<Locale, ActionBrief>>

export const FALLBACK_ACTION_BRIEF: LocalizedActionBrief = {
  vi: {
    reason: 'Phát hiện chênh lệch đối soát cần kiểm tra thêm chứng từ.',
    nextStep: 'Mở chi tiết đơn để kiểm tra chứng từ và quyết định.',
  },
  en: {
    reason: 'Reconciliation discrepancy detected; supporting records need review.',
    nextStep: 'Open the order to review evidence and decide next steps.',
  },
}

export const ACTION_BRIEFS: Readonly<Record<string, LocalizedActionBrief>> = {
  IN_TRANSIT: {
    vi: {
      reason: 'Đơn vẫn trong chu kỳ chi trả chuẩn, chưa phải thất thoát.',
      nextStep: 'Chưa cần khiếu nại; theo dõi và đối chiếu sau ngày dự kiến.',
    },
    en: {
      reason: 'Payout is still within normal settlement schedule, not a loss.',
      nextStep: 'No claim needed yet; recheck after the expected payout date.',
    },
  },
  FEE_NOT_ACCRUED: {
    vi: {
      reason: 'Cổng thanh toán đã trừ phí nhưng sổ chưa hạch toán.',
      nextStep: 'Đối chiếu chứng từ phí và cân nhắc bút toán điều chỉnh.',
    },
    en: {
      reason: 'Gateway deducted processing fees not yet recorded in your books.',
      nextStep: 'Verify fee evidence and consider preparing an adjusting journal entry.',
    },
  },
  FEE_OVERCHARGE: {
    vi: {
      reason: 'Mức phí bị thu cao hơn biểu phí đã ký hợp đồng.',
      nextStep: 'Đối chiếu hợp đồng, soạn yêu cầu tra soát phí với đối tác.',
    },
    en: {
      reason: 'Charged fee exceeds the rate agreed in your provider contract.',
      nextStep: 'Check contract terms and prepare a fee dispute draft.',
    },
  },
  STALE_FEE_SCHEDULE: {
    vi: {
      reason: 'Hệ thống nội bộ đang áp dụng biểu phí cũ chưa cập nhật.',
      nextStep: 'Kiểm tra biểu phí mới và cân nhắc cập nhật sổ sách.',
    },
    en: {
      reason: 'Internal records still calculate fees using an outdated schedule.',
      nextStep: 'Verify the current fee schedule and review books for adjustment.',
    },
  },
  SETTLEMENT_LATE: {
    vi: {
      reason: 'Tiền thanh toán đã quá hạn dự kiến nhưng chưa về tài khoản.',
      nextStep: 'Kiểm tra sao kê và chuẩn bị yêu cầu tra soát đối tác.',
    },
    en: {
      reason: 'Expected payout date passed without funds reaching your bank account.',
      nextStep: 'Check bank statements and prepare a late-payout inquiry draft.',
    },
  },
  REFUND_NOT_SYNCED: {
    vi: {
      reason: 'Đã hoàn tiền cho khách nhưng sổ kế toán chưa ghi đảo.',
      nextStep: 'Đối chiếu phiếu hoàn và lập đề xuất bút toán đảo doanh thu.',
    },
    en: {
      reason: 'Customer refund completed, but accounting books have not reversed revenue.',
      nextStep: 'Verify refund records and prepare a revenue reversal entry.',
    },
  },
  COD_NOT_REMITTED: {
    vi: {
      reason: 'Đơn vị vận chuyển đã thu tiền COD nhưng chưa chuyển về.',
      nextStep: 'Đối chiếu vận đơn và soạn đề nghị đối soát COD.',
    },
    en: {
      reason: 'Carrier collected cash on delivery but has not remitted funds.',
      nextStep: 'Check delivery proof and prepare a COD remittance inquiry.',
    },
  },
  TRANSFER_UNMATCHED: {
    vi: {
      reason: 'Ngân hàng có giao dịch báo có nhưng chưa khớp được mã đơn.',
      nextStep: 'Kiểm tra nội dung chuyển khoản để xác nhận đơn hàng tương ứng.',
    },
    en: {
      reason: 'Bank credit received without a matching order reference.',
      nextStep: 'Check transfer memo and verify which order it belongs to.',
    },
  },
  DUPLICATE_CAPTURE: {
    vi: {
      reason: 'Khách bị trừ tiền hai lần cho cùng một đơn hàng.',
      nextStep: 'Rà soát giao dịch gốc, soạn đề xuất hoàn/hủy khoản thu trùng.',
    },
    en: {
      reason: 'Customer was charged twice for the same order.',
      nextStep: 'Review original charges and prepare a duplicate-charge refund proposal.',
    },
  },
  PARTIAL_PAYMENT: {
    vi: {
      reason: 'Số tiền khách đã thanh toán thấp hơn giá trị đơn hàng.',
      nextStep: 'Kiểm tra lịch sử thanh toán để xác nhận khoản còn thiếu.',
    },
    en: {
      reason: 'Customer payment received is less than the order total.',
      nextStep: 'Review payment history and confirm the remaining balance due.',
    },
  },
  PLATFORM_SUBSIDY_MISSING: {
    vi: {
      reason: 'Khoản trợ giá từ sàn chưa được ghi nhận đủ khi đối soát.',
      nextStep: 'Đối chiếu bảng kê sàn và cân nhắc bút toán điều chỉnh.',
    },
    en: {
      reason: 'Marketplace promotional subsidy is missing from your accounting records.',
      nextStep: 'Check marketplace settlement statements and prepare a subsidy adjustment.',
    },
  },
  COMMISSION_NOT_ACCRUED: {
    vi: {
      reason: 'Sàn đã trừ hoa hồng nhưng sổ kế toán chưa hạch toán.',
      nextStep: 'Đối chiếu sao kê sàn và cân nhắc ghi nhận chi phí.',
    },
    en: {
      reason: 'Marketplace deducted commission not yet booked in your ledger.',
      nextStep: 'Check marketplace statements and prepare a commission booking entry.',
    },
  },
  PROVIDER_HOLD: {
    vi: {
      reason: 'Nhà cung cấp thanh toán đang tạm giữ khoản tiền quyết toán.',
      nextStep: 'Xem chứng từ giữ tiền và chuẩn bị yêu cầu giải tỏa.',
    },
    en: {
      reason: 'Payment provider is temporarily holding funds from this payout.',
      nextStep: 'Review hold notice and prepare a release inquiry draft.',
    },
  },
  SHIPPING_OMITTED: {
    vi: {
      reason: 'Bảng kê quyết toán thiếu khoản phí vận chuyển cần thanh toán.',
      nextStep: 'Đối chiếu bảng kê và soạn yêu cầu bổ sung tiền ship.',
    },
    en: {
      reason: 'Settlement payout omitted the shipping fee owed for this order.',
      nextStep: 'Verify shipping records and prepare a payout claim draft.',
    },
  },
  CHARGEBACK: {
    vi: {
      reason: 'Đơn bị ghi nợ do chủ thẻ gửi yêu cầu tranh chấp.',
      nextStep: 'Tập hợp chứng từ giao hàng để xem xét phản hồi tranh chấp.',
    },
    en: {
      reason: 'Order was debited due to a cardholder chargeback dispute.',
      nextStep: 'Gather delivery proof and decide whether to contest the chargeback.',
    },
  },
  CANCEL_NOT_REFUNDED: {
    vi: {
      reason: 'Đơn đã hủy nhưng chưa hoàn lại tiền đã thu của khách.',
      nextStep: 'Kiểm tra giao dịch gốc, soạn đề xuất hoàn tiền cho khách.',
    },
    en: {
      reason: 'Order was cancelled after payment without a completed customer refund.',
      nextStep: 'Review original payment details and prepare a customer refund proposal.',
    },
  },
  ORDER_MAPPING_ERROR: {
    vi: {
      reason: 'Khoản thanh toán đang bị gắn nhầm sang mã đơn hàng khác.',
      nextStep: 'Đối chiếu mã giao dịch để điều chỉnh lại phân bổ đơn.',
    },
    en: {
      reason: 'Payment record was linked to the wrong order reference.',
      nextStep: 'Check transaction IDs and review how to remap the payment.',
    },
  },
  FALSE_PAYMENT_SUCCESS: {
    vi: {
      reason: 'Máy POS báo thành công nhưng không có tiền thực nhận.',
      nextStep: 'Kiểm tra biên lai POS và soạn yêu cầu tra soát cổng.',
    },
    en: {
      reason: 'POS showed payment succeeded, but no funds were actually settled.',
      nextStep: 'Verify POS receipt and prepare a payment gateway inquiry.',
    },
  },
  CASH_DRAWER_SHORT: {
    vi: {
      reason: 'Tiền mặt kiểm kê cuối ca thấp hơn doanh thu ghi nhận.',
      nextStep: 'Kiểm tra biên bản giao ca và xác minh khoản chênh lệch.',
    },
    en: {
      reason: 'End-of-shift cash count is lower than recorded cash sales.',
      nextStep: 'Review shift handover logs and verify the cash shortfall.',
    },
  },
  WITHHOLDING_NOT_ACCRUED: {
    vi: {
      reason: 'Khoản thuế hoặc khấu trừ trên payout chưa ghi nhận vào sổ.',
      nextStep: 'Đối chiếu chứng từ khấu trừ và cân nhắc hạch toán bổ sung.',
    },
    en: {
      reason: 'Tax or payout withholding has not been recorded in your books.',
      nextStep: 'Review withholding statements and prepare a ledger entry proposal.',
    },
  },
  PAYOUT_NETTING: {
    vi: {
      reason: 'Sàn trừ khoản phạt trên payout dù đơn giao đúng hạn.',
      nextStep: 'Kiểm tra mốc giao hàng và soạn khiếu nại khoản phạt sàn.',
    },
    en: {
      reason: 'Marketplace deducted a payout penalty despite on-time delivery.',
      nextStep: 'Check delivery timestamps and prepare a penalty dispute draft.',
    },
  },
}

export function getActionBrief(
  rootCauseCode: string,
  locale: Locale = 'vi',
): ActionBrief {
  const entry = Object.prototype.hasOwnProperty.call(
    ACTION_BRIEFS,
    rootCauseCode,
  )
    ? ACTION_BRIEFS[rootCauseCode]
    : undefined
  return (entry ?? FALLBACK_ACTION_BRIEF)[locale]
}

export type DailySummaryHeadlineInput = Pick<
  DailySummary,
  | 'total_orders'
  | 'p1_overpaid_count'
  | 'p1_overpaid_vnd'
  | 'overdue_discrepancy_count'
  | 'overdue_discrepancy_vnd'
  | 'in_transit_count'
  | 'in_transit_vnd'
>

export function buildDailySummaryHeadline(
  summary: DailySummaryHeadlineInput,
  locale: Locale = 'vi',
): string {
  const overpaidCount = Math.max(0, summary.p1_overpaid_count)
  const overpaidVnd = Math.abs(summary.p1_overpaid_vnd)
  const overdueCount = Math.max(0, summary.overdue_discrepancy_count)
  const overdueVnd = Math.abs(summary.overdue_discrepancy_vnd)
  const inTransitCount = Math.max(0, summary.in_transit_count)
  const inTransitVnd = Math.abs(summary.in_transit_vnd)
  const openCount = overpaidCount + overdueCount

  if (locale === 'en') {
    const orderWord = (n: number) => (n === 1 ? 'order' : 'orders')
    if (openCount > 0) {
      if (overpaidCount > 0) {
        if (overdueCount === 0) {
          return `${overpaidCount} customer-overpaid ${orderWord(overpaidCount)} to review first, totaling ${formatVnd(overpaidVnd)}.`
        }
        return `${openCount} ${orderWord(openCount)} need attention. Prioritize ${overpaidCount} customer-overpaid ${orderWord(overpaidCount)}, totaling ${formatVnd(overpaidVnd)}.`
      }
      return `${overdueCount} open ${overdueCount === 1 ? 'discrepancy needs' : 'discrepancies need'} review totaling ${formatVnd(overdueVnd)}, with no customer overpayments.`
    }
    if (inTransitCount > 0) {
      return `No discrepancies need action; ${inTransitCount} ${orderWord(inTransitCount)} (${formatVnd(inTransitVnd)}) ${inTransitCount === 1 ? 'is' : 'are'} in transit within SLA, not a loss.`
    }
    if (summary.total_orders === 0) {
      return 'No orders to reconcile yet for this period.'
    }
    return 'All orders are matched; nothing needs action today.'
  }

  if (openCount > 0) {
    if (overpaidCount > 0) {
      if (overdueCount === 0) {
        return `Có ${overpaidCount} đơn thu thừa của khách cần ưu tiên xử lý trước, tổng ${formatVnd(overpaidVnd)}.`
      }
      return `Có ${openCount} đơn cần xử lý. Ưu tiên xử lý ${overpaidCount} đơn thu thừa của khách, tổng ${formatVnd(overpaidVnd)}.`
    }
    return `Có ${overdueCount} đơn lệch cần xử lý, tổng ${formatVnd(overdueVnd)}, không có đơn thu thừa của khách.`
  }
  if (inTransitCount > 0) {
    return `Chưa có đơn lệch cần xử lý; hiện còn ${inTransitCount} đơn đang về trong hạn (${formatVnd(inTransitVnd)}), không phải thất thoát.`
  }
  if (summary.total_orders === 0) {
    return 'Chưa có đơn hàng cần đối soát trong kỳ này.'
  }
  return 'Mọi đơn đã khớp, hôm nay không có việc cần xử lý.'
}
