// Tên tiếng Việt lấy từ cột name_vi của reference/root_causes.csv (22 mã của đề).
const ROOT_CAUSE_NAMES: Record<string, string> = {
  NONE: 'Khớp',
  IN_TRANSIT: 'Tiền đang trong hạn quyết toán',
  FEE_NOT_ACCRUED: 'Chưa hạch toán phí cổng',
  FEE_OVERCHARGE: 'Phí cao hơn hợp đồng',
  STALE_FEE_SCHEDULE: 'Nội bộ đang dùng biểu phí cũ',
  SETTLEMENT_LATE: 'Payout quá hạn',
  REFUND_NOT_SYNCED: 'Đã hoàn tiền nhưng sổ chưa đảo',
  COD_NOT_REMITTED: 'COD đã thu nhưng chưa nộp về',
  TRANSFER_UNMATCHED: 'Báo có chưa gắn được vào đơn',
  DUPLICATE_CAPTURE: 'Bị trừ tiền hai lần',
  PARTIAL_PAYMENT: 'Khách thanh toán thiếu',
  PLATFORM_SUBSIDY_MISSING: 'Chưa ghi trợ giá sàn',
  COMMISSION_NOT_ACCRUED: 'Chưa hạch toán hoa hồng sàn',
  PROVIDER_HOLD: 'Nhà cung cấp đang giữ tiền',
  SHIPPING_OMITTED: 'Payout thiếu tiền ship',
  CHARGEBACK: 'Bị ghi nợ tranh chấp thẻ',
  CANCEL_NOT_REFUNDED: 'Đơn hủy nhưng chưa hoàn khách',
  ORDER_MAPPING_ERROR: 'Gắn nhầm mã đơn',
  FALSE_PAYMENT_SUCCESS: 'POS báo thành công nhưng không có tiền',
  CASH_DRAWER_SHORT: 'Tiền mặt cuối ca bị thiếu',
  WITHHOLDING_NOT_ACCRUED: 'Chưa ghi khoản khấu trừ trên payout',
  PAYOUT_NETTING: 'Bị phạt payout dù giao đúng hạn',
}

export const KNOWN_ROOT_CAUSE_CODES: ReadonlySet<string> = new Set(
  Object.keys(ROOT_CAUSE_NAMES),
)

export function rootCauseName(code: string): string {
  return ROOT_CAUSE_NAMES[code] ?? code
}

const intFormatter = new Intl.NumberFormat('vi-VN')

export function formatVnd(amount: number): string {
  return `${intFormatter.format(amount)} ₫`
}
