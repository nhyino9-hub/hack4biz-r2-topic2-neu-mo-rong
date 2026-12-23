import { useEffect, useState } from 'react'
import {
  CircleAlert,
  CircleCheck,
  Clock,
  Eye,
  EyeOff,
  Info,
  Lock,
  Send,
  ShieldCheck,
  Sparkles,
  TriangleAlert,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import { useConsentStorage, useRevenueRepository } from '@/di/context'
import type {
  ActorRole,
  Locale,
  Merchant,
  MerchantConsent,
  MerchantDashboard,
  OrderSummary,
} from '@/domain/types'
import {
  computeCashflowHealth,
  type HealthLevel,
} from '@/domain/cashflowHealth'
import { formatIsoDateToVn } from '@/domain/approval'
import { formatVnd } from '@/domain/rootCauses'
import { AiBanner } from '@/components/AiBanner'
import { MockNotice } from '@/components/MockNotice'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

const CARD_SURFACE = 'dosana-card border border-surface-border bg-card'

const FALLBACK_LOAD_ERROR = 'Không thể tải dữ liệu sức khỏe dòng tiền.'

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

const orderWordEn = (n: number) => (n === 1 ? 'order' : 'orders')

const LEVEL_META: Record<
  HealthLevel,
  {
    label: Record<Locale, string>
    badgeClass: string
    panelClass: string
  }
> = {
  stable: {
    label: { vi: 'Ổn định', en: 'Stable' },
    badgeClass: 'border-emerald-300 bg-emerald-100 text-emerald-950',
    panelClass: 'border-emerald-200 bg-[#f2fbf7]',
  },
  watch: {
    label: { vi: 'Cần theo dõi', en: 'To watch' },
    badgeClass: 'border-amber-300 bg-amber-100 text-amber-950',
    panelClass: 'border-amber-200 bg-[#fffaf0]',
  },
  action: {
    label: { vi: 'Cần xử lý', en: 'Needs action' },
    badgeClass: 'border-red-300 bg-red-100 text-red-950',
    panelClass: 'border-red-200 bg-[#fff3f3]',
  },
  insufficient: {
    label: { vi: 'Chưa đủ dữ liệu', en: 'Insufficient data' },
    badgeClass: 'border-[#cbd5d1] bg-[#f1f5f3] text-[#455650]',
    panelClass: 'border-[#dce6e1] bg-[#f8fcfa]',
  },
}

const COPY = {
  vi: {
    fallbackLoadError: FALLBACK_LOAD_ERROR,
    brdOverpaidNote:
      'Shop đang có khoản thu thừa cần hoàn cho người mua. Đây là việc đối soát cần xử lý, tự nó không cho thấy shop mất khả năng thanh toán hay có nguy cơ phá sản.',
    simBannerText: 'Bản xem trước mô phỏng sức khỏe dòng tiền & chia sẻ VPBank',
    simBadge: 'Mô phỏng',
    title: 'Sức khỏe Dòng tiền',
    subtitlePrefix: 'Đánh giá dòng tiền đã đối soát cho ',
    loading: (merchantId: string) =>
      `Đang tính chỉ số sức khỏe dòng tiền cho ${merchantId}...`,
    notFoundLive: 'Chưa có dữ liệu sức khỏe dòng tiền cho cửa hàng này.',
    notFoundMock: 'Chưa có dữ liệu mock cho cửa hàng này',
    retry: 'Thử lại',
    rmBlocked: (tradeName: string) =>
      `Chặn truy cập (Fail-closed): Cửa hàng ${tradeName} chưa bật quyền chia sẻ dòng tiền cho VPBank (vpbank_sharing). RM không thể xem chỉ số sức khỏe dòng tiền cho đến khi chủ cửa hàng cấp phép.`,
    viewConsentBtn: 'Xem trạng thái đồng ý',
    rmSectionAria: 'Tổng hợp sức khỏe dòng tiền dành cho VPBank RM',
    rmInfoBefore:
      'Góc nhìn tổng hợp dành cho VPBank RM (SC-7): chỉ hiển thị chỉ số tổng hợp theo kênh khi cửa hàng đã bật ',
    rmInfoAfter:
      '. Chi tiết đơn hàng lẻ và phân tách CS3a/CS5 cấp đơn được giới hạn cho vai trò cửa hàng.',
    rmTotalOrders: 'Tổng đơn đánh giá',
    rmGrossRevenue: 'Doanh thu phải nhận (Gross)',
    rmMatchedCs1: 'Doanh thu đã khớp (CS1)',
    rmOpenNet: 'Đơn sai lệch mở / Ròng',
    ordersCountInline: (n: number) => `${intFormatter.format(n)} đơn`,
    colChannel: 'Kênh',
    colOrders: 'Số đơn',
    colMatchRate: 'Tỷ lệ khớp',
    colRevenue: 'Doanh thu (VND)',
    colOpenDiscrepancies: 'Đơn lệch mở',
    colNetDiscrepancy: 'Sai lệch ròng (VND)',
    emptyOrders:
      'Chưa có đơn hàng nào cho cửa hàng này để đánh giá sức khỏe dòng tiền.',
    overallAria: 'Xếp hạng sức khỏe dòng tiền chung',
    overallHeading: 'Xếp hạng chung (mức xấu nhất trong CS2, CS3a, CS3b)',
    evaluatedOn: (n: number) => `Đánh giá trên ${intFormatter.format(n)} đơn`,
    previewBtn: 'Xem trước bản tóm tắt gửi VPBank',
    reasonLabel: 'Lý do:',
    thresholdDisclaimer:
      'Ngưỡng là tham số đề xuất, chờ VPBank xác nhận. Không phải điểm tín dụng.',
    overpaidFixedHeading:
      'Lưu ý cố định về khoản thu thừa (CS3a > 0 · Ưu tiên #1):',
    metricsAria: 'Các chỉ số sức khỏe dòng tiền',
    cs2Title: 'CS2 · Tỷ lệ thực thu / kỳ vọng',
    insufficientData: 'Chưa đủ dữ liệu',
    overdueInline: (vnd: string) => `Quá hạn: ${vnd}`,
    cs2ExpectedPrefix: 'Kỳ vọng đến hạn (không gồm IN_TRANSIT):',
    cs2OverdueMid: '· Sai lệch dương quá hạn:',
    cs2Thresholds:
      'Ngưỡng đề xuất: ≥ 98% Ổn định · 95%–98% Cần theo dõi · < 95% Cần xử lý',
    cs3aTitle: 'CS3a (R2) · Đơn thu thừa của khách',
    cs3aMid: 'đơn thu thừa · Tổng tiền cần hoàn khách:',
    cs3aThresholds: 'Ngưỡng đề xuất: 0% Ổn định · > 0% Cần xử lý (Ưu tiên #1)',
    cs3bTitle: 'CS3b (R3) · Đơn sai lệch khác',
    cs3bMid: 'đơn sai lệch mở (trừ thu thừa) · Giá trị sai lệch theo kênh:',
    cs3bThresholds:
      'Ngưỡng đề xuất: ≤ 2% Ổn định · > 2%–5% Cần theo dõi · > 5% Cần xử lý',
    cs5Title: 'CS5 · Tiền đang về trong hạn',
    displayOnly: 'Chỉ hiển thị',
    cs5BeforeCode: 'đơn ',
    cs5AfterCode:
      ' đang trong hạn quyết toán của kênh — không phải tiền mất và không bị tính là quá hạn.',
    cs5Additional: (
      cs1Vnd: string,
      topChannel: string,
      topShare: string,
      codShare: string | null,
    ) =>
      `Bổ sung: CS1 đã khớp ${cs1Vnd} · CS4 kênh lớn nhất ${topChannel} (${topShare}${codShare !== null ? ` · COD ${codShare}` : ''}, chỉ hiển thị)`,
    previewAria: 'Xem trước bản tóm tắt gửi VPBank',
    previewKicker: 'Bản tóm tắt gửi VPBank (Xem trước · Mô phỏng)',
    previewPeriodPrefix: (dateVn: string) =>
      `Kỳ báo cáo: Toàn bộ đến ${dateVn} · Ngày đánh giá: ${dateVn} · Số đơn đánh giá:`,
    previewGross: 'Tổng phải nhận',
    previewMatched: 'Đã khớp (CS1)',
    previewOverdue: 'Sai lệch dương / Quá hạn',
    previewInTransit: 'Đang về (CS5)',
    colMetric: 'Chỉ số',
    colValue: 'Giá trị',
    colRating: 'Đánh giá',
    rowCs1: 'CS1 · Quy mô doanh thu đã khớp',
    rowCs2Value: (pct: string, overdue: string) => `${pct} (quá hạn ${overdue})`,
    rowCs3bValue: (pct: string, count: number) =>
      `${pct} (${intFormatter.format(count)} đơn)`,
    rowCs4: (topChannel: string, hasCod: boolean) =>
      `CS4 · Tỷ trọng kênh lớn nhất (${topChannel})${hasCod ? ' & COD' : ''}`,
    rowCs4Rating: 'Chỉ hiển thị, không loại trừ shop',
    previewOpenHeading: 'Vấn đề còn tồn trong danh sách theo dõi:',
    previewOpenMid: (openCount: number) =>
      `${intFormatter.format(openCount)} đơn chưa đóng hồ sơ · Tổng sai lệch mở theo kênh:`,
    previewOpenUnit: 'đơn.',
    previewMissingHeading: 'Dữ liệu còn thiếu:',
    previewMissingText:
      'không có giá vốn, chi phí vận hành và dư nợ; không tính điểm tín dụng hay đề xuất hạn mức vay.',
    previewOverpaidFixed: 'Ghi chú cố định (R2 > 0):',
    previewAiTitle: 'Tóm tắt 3 ý cho bản gửi VPBank',
    simAiBadge: 'Mô phỏng AI',
    aiConsentFailed:
      'Không thể xác minh đồng ý AI từ hệ thống — tóm tắt AI tạm ẩn.',
    aiConsentNeeded:
      'Cần bật đồng ý "Cho phép AI tóm tắt giải thích" trong Hồ sơ & chứng từ để hiển thị tóm tắt AI.',
    openConsentBtn: 'Mở Hồ sơ & chứng từ',
    excludedHeading: 'Không có trong báo cáo:',
    excludedText:
      'thông tin cá nhân người mua, danh sách giao dịch chi tiết, điểm tín dụng, đề xuất số tiền vay, hay kết luận do AI tự suy diễn.',
    vpbankConsentLabel: 'Bản ghi đồng ý chia sẻ VPBank:',
    consentOn: 'Đang bật',
    consentOff: 'Đang tắt',
    sendSimBtn: 'Gửi (mô phỏng)',
    enableConsentHint: 'Bật đồng ý ở mục Hồ sơ & chứng từ',
    sentBeforeTime: 'Đã gửi bản tóm tắt (mô phỏng) cho VPBank lúc ',
    sentAfterTime:
      '. Đây là thao tác mô phỏng — chưa kết nối cổng ngân hàng thật.',
    aiBullet1: (
      tradeName: string,
      levelLabel: string,
      totalOrders: number,
      cs1Vnd: string,
      totalRevVnd: string,
      cs2Text: string,
    ) =>
      `Tình trạng chung: cửa hàng ${tradeName} xếp mức "${levelLabel}" trên ${intFormatter.format(totalOrders)} đơn đã đánh giá (đã khớp CS1 ${cs1Vnd} / tổng phải nhận ${totalRevVnd}; CS2 đạt ${cs2Text}).`,
    aiBullet1NoData: 'chưa đủ dữ liệu',
    aiBullet2: (reason: string, cs5Vnd: string, inTransitCount: number) =>
      `Lý do cần quan tâm: ${reason}. Ngoài ra có ${cs5Vnd} (${intFormatter.format(inTransitCount)} đơn) đang về trong hạn quyết toán — đây không phải tiền mất.`,
    aiBullet3Overpaid: (
      overpaidVnd: string,
      overpaidCount: number,
      cs3bCount: number,
    ) =>
      `Hành động trước tiên: xử lý hoàn trả ${overpaidVnd} cho ${intFormatter.format(overpaidCount)} đơn thu thừa của khách (ưu tiên #1), sau đó đối soát ${intFormatter.format(cs3bCount)} đơn sai lệch khác.`,
    aiBullet3Cs3b: (cs3bCount: number, overdueVnd: string) =>
      `Hành động trước tiên: rà soát ${intFormatter.format(cs3bCount)} đơn sai lệch khác (quá hạn mở ${overdueVnd}) để nâng tỷ lệ đối soát và chốt hồ sơ.`,
    aiBullet3Default:
      'Hành động trước tiên: tiếp tục theo dõi lịch quyết toán của các đơn đang về và duy trì quy trình đối soát định kỳ.',
  },
  en: {
    fallbackLoadError: 'Unable to load cashflow health data.',
    brdOverpaidNote:
      'This shop has overpaid amounts to refund to buyers. This is a reconciliation task to resolve and does not by itself indicate insolvency or bankruptcy risk.',
    simBannerText: 'Simulated preview of cashflow health & VPBank sharing',
    simBadge: 'Simulated',
    title: 'Cashflow Health',
    subtitlePrefix: 'Reconciled cashflow assessment for ',
    loading: (merchantId: string) =>
      `Calculating cashflow health metrics for ${merchantId}...`,
    notFoundLive: 'No cashflow health data for this shop yet.',
    notFoundMock: 'No sample data for this shop yet.',
    retry: 'Retry',
    rmBlocked: (tradeName: string) =>
      `Access blocked: ${tradeName} has not enabled VPBank cashflow sharing (vpbank_sharing). The RM cannot view cashflow health metrics until the shop owner grants permission.`,
    viewConsentBtn: 'View consent status',
    rmSectionAria: 'Aggregate cashflow health summary for VPBank RM',
    rmInfoBefore:
      'VPBank RM aggregate view (SC-7): shows channel-level totals only when the shop has enabled ',
    rmInfoAfter:
      '. Order-level details and CS3a/CS5 breakdowns are restricted to shop roles.',
    rmTotalOrders: 'Evaluated orders',
    rmGrossRevenue: 'Gross expected revenue',
    rmMatchedCs1: 'Matched revenue (CS1)',
    rmOpenNet: 'Open discrepancies / Net',
    ordersCountInline: (n: number) =>
      `${intFormatter.format(n)} ${orderWordEn(n)}`,
    colChannel: 'Channel',
    colOrders: 'Orders',
    colMatchRate: 'Match rate',
    colRevenue: 'Revenue (VND)',
    colOpenDiscrepancies: 'Open discrepancies',
    colNetDiscrepancy: 'Net discrepancy (VND)',
    emptyOrders: 'No orders for this shop yet to assess cashflow health.',
    overallAria: 'Overall cashflow health rating',
    overallHeading: 'Overall rating (worst level among CS2, CS3a, CS3b)',
    evaluatedOn: (n: number) =>
      `Evaluated across ${intFormatter.format(n)} ${orderWordEn(n)}`,
    previewBtn: 'Preview summary for VPBank',
    reasonLabel: 'Reason:',
    thresholdDisclaimer:
      'Thresholds are suggested values pending VPBank confirmation. Not a credit score.',
    overpaidFixedHeading:
      'Fixed note on customer overpayments (CS3a > 0 · Priority #1):',
    metricsAria: 'Cashflow health metrics',
    cs2Title: 'CS2 · Received / expected ratio',
    insufficientData: 'Insufficient data',
    overdueInline: (vnd: string) => `Overdue: ${vnd}`,
    cs2ExpectedPrefix: 'Expected due (excluding IN_TRANSIT):',
    cs2OverdueMid: '· Overdue positive exposure:',
    cs2Thresholds:
      'Suggested thresholds: ≥ 98% Stable · 95%–98% To watch · < 95% Needs action',
    cs3aTitle: 'CS3a (R2) · Customer overpaid orders',
    cs3aMid: 'overpaid orders · Total to refund customer:',
    cs3aThresholds:
      'Suggested thresholds: 0% Stable · > 0% Needs action (Priority #1)',
    cs3bTitle: 'CS3b (R3) · Other discrepancy orders',
    cs3bMid: 'open discrepancy orders (excl. overpaid) · Exposure by channel:',
    cs3bThresholds:
      'Suggested thresholds: ≤ 2% Stable · > 2%–5% To watch · > 5% Needs action',
    cs5Title: 'CS5 · Funds in transit within SLA',
    displayOnly: 'Display only',
    cs5BeforeCode: 'orders ',
    cs5AfterCode:
      ' within channel settlement SLA — not lost money and not counted as overdue.',
    cs5Additional: (
      cs1Vnd: string,
      topChannel: string,
      topShare: string,
      codShare: string | null,
    ) =>
      `Additional: CS1 matched ${cs1Vnd} · CS4 largest channel ${topChannel} (${topShare}${codShare !== null ? ` · COD ${codShare}` : ''}, display only)`,
    previewAria: 'Preview of summary for VPBank',
    previewKicker: 'Summary for VPBank (Preview · Simulated)',
    previewPeriodPrefix: (dateVn: string) =>
      `Report period: All through ${dateVn} · Assessment date: ${dateVn} · Evaluated orders:`,
    previewGross: 'Gross expected',
    previewMatched: 'Matched (CS1)',
    previewOverdue: 'Positive discrepancy / Overdue',
    previewInTransit: 'In transit (CS5)',
    colMetric: 'Metric',
    colValue: 'Value',
    colRating: 'Rating',
    rowCs1: 'CS1 · Matched revenue volume',
    rowCs2Value: (pct: string, overdue: string) => `${pct} (overdue ${overdue})`,
    rowCs3bValue: (pct: string, count: number) =>
      `${pct} (${intFormatter.format(count)} ${orderWordEn(count)})`,
    rowCs4: (topChannel: string, hasCod: boolean) =>
      `CS4 · Largest channel share (${topChannel})${hasCod ? ' & COD' : ''}`,
    rowCs4Rating: 'Display only, does not exclude shop',
    previewOpenHeading: 'Open issues in watchlist:',
    previewOpenMid: (openCount: number) =>
      `${intFormatter.format(openCount)} open ${orderWordEn(openCount)} · Total open discrepancies by channel:`,
    previewOpenUnit: 'orders.',
    previewMissingHeading: 'Missing data:',
    previewMissingText:
      'no cost of goods, operating expenses, or outstanding debt; no credit score or loan limit recommendation.',
    previewOverpaidFixed: 'Fixed note (R2 > 0):',
    previewAiTitle: '3-point summary for VPBank',
    simAiBadge: 'Simulated AI',
    aiConsentFailed:
      'Unable to verify AI consent from the system — AI summary hidden.',
    aiConsentNeeded:
      'Enable "AI explanation" consent in Consent & Privacy to view the AI summary.',
    openConsentBtn: 'Open Consent & Privacy',
    excludedHeading: 'Excluded from this report:',
    excludedText:
      'buyer personal data, detailed transaction lists, credit scores, loan amount proposals, or AI-inferred conclusions.',
    vpbankConsentLabel: 'VPBank sharing consent:',
    consentOn: 'Enabled',
    consentOff: 'Disabled',
    sendSimBtn: 'Send (simulated)',
    enableConsentHint: 'Enable consent in Consent & Privacy',
    sentBeforeTime: 'Sent summary (simulated) to VPBank at ',
    sentAfterTime:
      '. This is a simulation — not connected to a live bank gateway.',
    aiBullet1: (
      tradeName: string,
      levelLabel: string,
      totalOrders: number,
      cs1Vnd: string,
      totalRevVnd: string,
      cs2Text: string,
    ) =>
      `Overall status: ${tradeName} is rated "${levelLabel}" across ${intFormatter.format(totalOrders)} evaluated ${orderWordEn(totalOrders)} (CS1 matched ${cs1Vnd} / gross expected ${totalRevVnd}; CS2 at ${cs2Text}).`,
    aiBullet1NoData: 'insufficient data',
    aiBullet2: (reason: string, cs5Vnd: string, inTransitCount: number) =>
      `Key drivers: ${reason}. In addition, ${cs5Vnd} (${intFormatter.format(inTransitCount)} ${orderWordEn(inTransitCount)}) is in transit within settlement SLA — this is not lost money.`,
    aiBullet3Overpaid: (
      overpaidVnd: string,
      overpaidCount: number,
      cs3bCount: number,
    ) =>
      `First action: refund ${overpaidVnd} across ${intFormatter.format(overpaidCount)} customer overpaid ${orderWordEn(overpaidCount)} (priority #1), then reconcile ${intFormatter.format(cs3bCount)} other ${cs3bCount === 1 ? 'discrepancy' : 'discrepancies'}.`,
    aiBullet3Cs3b: (cs3bCount: number, overdueVnd: string) =>
      `First action: review ${intFormatter.format(cs3bCount)} other ${cs3bCount === 1 ? 'discrepancy' : 'discrepancies'} (open overdue ${overdueVnd}) to raise the match rate and close cases.`,
    aiBullet3Default:
      'First action: continue tracking settlement schedules for in-transit orders and maintain regular reconciliation.',
  },
} as const

function HealthLevelBadge({
  level,
  locale = 'vi',
}: {
  level: HealthLevel
  locale?: Locale
}) {
  const meta = LEVEL_META[level]
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap ${meta.badgeClass}`}
    >
      {level === 'stable' && (
        <CircleCheck className="size-3.5 shrink-0" aria-hidden="true" />
      )}
      {level === 'watch' && (
        <TriangleAlert className="size-3.5 shrink-0" aria-hidden="true" />
      )}
      {level === 'action' && (
        <CircleAlert className="size-3.5 shrink-0" aria-hidden="true" />
      )}
      {level === 'insufficient' && (
        <Info className="size-3.5 shrink-0" aria-hidden="true" />
      )}
      <span>{meta.label[locale]}</span>
    </span>
  )
}

function formatLocalTime(date: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())} ${pad(date.getDate())}/${pad(date.getMonth() + 1)}/${date.getFullYear()}`
}

export function CashflowHealth({
  merchant,
  actorRole = 'merchant_owner',
  asOfDate = '2026-12-02',
  locale = 'vi',
  onOpenConsent,
}: {
  merchant: Merchant
  actorRole?: ActorRole
  asOfDate?: string
  locale?: Locale
  onOpenConsent?: () => void
}) {
  const c = COPY[locale]
  const revenueRepo = useRevenueRepository()
  const consentStorage = useConsentStorage()
  const [dashboard, setDashboard] = useState<MerchantDashboard | null>(null)
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
  const [consentLoadFailed, setConsentLoadFailed] = useState<boolean>(false)
  const [, setConsentTick] = useState(0)

  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [previewMerchantId, setPreviewMerchantId] = useState<string | null>(
    null,
  )
  const [sentState, setSentState] = useState<{
    merchantId: string
    at: string
  } | null>(null)

  const showPreview = previewMerchantId === merchant.merchant_id
  const simulatedSentAt =
    sentState?.merchantId === merchant.merchant_id ? sentState.at : null

  const isRm = actorRole === 'rm_vpbank'
  const [rmConsentDenied, setRmConsentDenied] = useState<boolean>(false)

  const resolvedConsent = consentLoadFailed
    ? { data_processing: false, vpbank_sharing: false, ai_explanation: false }
    : consentStorage.resolve(
        merchant.merchant_id,
        apiConsent,
        revenueRepo.isLiveMode(),
      )
  const vpbankConsentOn = resolvedConsent.vpbank_sharing
  const aiConsentOn = resolvedConsent.ai_explanation

  useEffect(() => {
    const controller = new AbortController()

    Promise.allSettled([
      revenueRepo.getDashboard(merchant.merchant_id, controller.signal),
      isRm
        ? Promise.resolve<OrderSummary[]>([])
        : revenueRepo.getOrders(merchant.merchant_id, controller.signal),
      revenueRepo.getConsent(merchant.merchant_id, controller.signal),
    ])
      .then(([dashboardResult, ordersResult, consentResult]) => {
        if (controller.signal.aborted) return

        if (consentResult.status === 'fulfilled') {
          setApiConsent(consentResult.value)
          setConsentLoadFailed(false)
        } else {
          setApiConsent(null)
          const err: unknown = consentResult.reason
          setConsentLoadFailed(!(err instanceof ApiError && err.status === 404))
        }

        const dashboardForbidden =
          dashboardResult.status === 'rejected' &&
          dashboardResult.reason instanceof ApiError &&
          dashboardResult.reason.status === 403

        if (isRm && dashboardForbidden) {
          setDashboard(null)
          setOrders([])
          setRmConsentDenied(true)
          setNotFound(false)
          setError(null)
          return
        }
        setRmConsentDenied(false)

        const ordersForbidden =
          ordersResult.status === 'rejected' &&
          ordersResult.reason instanceof ApiError &&
          ordersResult.reason.status === 403

        if (
          dashboardResult.status === 'fulfilled' &&
          (ordersResult.status === 'fulfilled' || ordersForbidden)
        ) {
          setDashboard(dashboardResult.value)
          setOrders(
            ordersResult.status === 'fulfilled' ? ordersResult.value : [],
          )
          setNotFound(false)
          setError(null)
        } else {
          setDashboard(null)
          setOrders([])
          const rejectedReasons: unknown[] = []
          if (dashboardResult.status === 'rejected') {
            rejectedReasons.push(dashboardResult.reason)
          }
          if (ordersResult.status === 'rejected') {
            rejectedReasons.push(ordersResult.reason)
          }
          const is404 =
            rejectedReasons.length > 0 &&
            rejectedReasons.every(
              (reason) => reason instanceof ApiError && reason.status === 404,
            )
          if (is404) {
            setNotFound(true)
            setError(null)
          } else {
            const firstErr = rejectedReasons[0]
            setNotFound(false)
            setError(
              firstErr instanceof Error ? firstErr.message : FALLBACK_LOAD_ERROR,
            )
          }
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, isRm, retryCount])

  useEffect(() => {
    return consentStorage.subscribe(merchant.merchant_id, () =>
      setConsentTick((tick) => tick + 1),
    )
  }, [consentStorage, merchant.merchant_id])

  const channels = dashboard?.channels ?? []
  const {
    totalOrders,
    totalRevenueVnd,
    cs1MatchedVnd,
    inTransitOrders,
    cs5InTransitVnd,
    overdueExposureVnd,
    cs2ExpectedVnd,
    cs2Ratio,
    cs2Level,
    overpaidOrders,
    overpaidVnd,
    cs3aRatio,
    cs3aLevel,
    totalOpenDiscrepancies,
    cs3bCount,
    cs3bExposureVnd,
    cs3bRatio,
    cs3bLevel,
    topChannelCode,
    topChannelShare,
    codChannelShare,
    overallLevel,
    overallReason,
    openIssueCount,
  } = computeCashflowHealth(channels, orders, locale)

  const aiSummaryBullets: string[] = [
    c.aiBullet1(
      merchant.trade_name,
      LEVEL_META[overallLevel].label[locale],
      totalOrders,
      formatVnd(cs1MatchedVnd),
      formatVnd(totalRevenueVnd),
      cs2Ratio !== null ? percentFormatter.format(cs2Ratio) : c.aiBullet1NoData,
    ),
    c.aiBullet2(overallReason, formatVnd(cs5InTransitVnd), inTransitOrders.length),
    overpaidOrders.length > 0
      ? c.aiBullet3Overpaid(
          formatVnd(overpaidVnd),
          overpaidOrders.length,
          cs3bCount,
        )
      : cs3bCount > 0
        ? c.aiBullet3Cs3b(cs3bCount, formatVnd(overdueExposureVnd))
        : c.aiBullet3Default,
  ]

  const renderedError =
    error === null
      ? null
      : error === FALLBACK_LOAD_ERROR
        ? c.fallbackLoadError
        : errorText(error, locale)

  const handleRetry = () => {
    setLoading(true)
    setNotFound(false)
    setError(null)
    setRetryCount((n) => n + 1)
  }

  return (
    <div className="space-y-4">
      {!revenueRepo.isLiveMode() && (
        <Alert
          role="note"
          className="border-surface-border-hover bg-surface-hover text-brand-dark"
        >
          <Info className="text-brand" aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-2 text-sm font-semibold text-brand-dark">
            <span>{c.simBannerText}</span>
            <Badge
              variant="outline"
              className="border-brand/30 bg-card text-brand-dark"
            >
              {c.simBadge}
            </Badge>
          </AlertDescription>
        </Alert>
      )}

      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-ink">
            {c.title}
          </h2>
          <p className="mt-0.5 text-sm text-ink-muted">
            {c.subtitlePrefix}
            {merchant.trade_name} (
            <span className="font-mono">{merchant.merchant_id}</span>)
          </p>
        </div>
        <MockNotice locale={locale} />
      </div>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            {c.loading(merchant.merchant_id)}
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {revenueRepo.isLiveMode() ? c.notFoundLive : c.notFoundMock}
          </CardContent>
        </Card>
      )}

      {!loading && renderedError && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{renderedError}</span>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleRetry}
            >
              {c.retry}
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && isRm && (rmConsentDenied || !vpbankConsentOn) && (
        <Alert className="border-status-warning-fg/30 bg-status-warning-bg text-status-warning-fg">
          <Lock className="size-4 shrink-0" aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3 text-sm font-medium">
            <span>{c.rmBlocked(merchant.trade_name)}</span>
            {onOpenConsent && (
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={onOpenConsent}
                className="rounded-full border-surface-border bg-card text-ink"
              >
                {c.viewConsentBtn}
              </Button>
            )}
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && isRm && !rmConsentDenied && vpbankConsentOn && dashboard && totalOrders > 0 && (
        <section
          aria-label={c.rmSectionAria}
          className={`${CARD_SURFACE} space-y-4 p-4 sm:p-5`}
        >
          <Alert className="border-surface-border bg-status-info-bg text-status-info-fg">
            <Info className="size-4 shrink-0" aria-hidden="true" />
            <AlertDescription className="text-xs font-medium">
              {c.rmInfoBefore}
              <span className="font-mono">vpbank_sharing</span>
              {c.rmInfoAfter}
            </AlertDescription>
          </Alert>

          <dl className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-surface-border bg-surface-subtle p-3.5">
              <dt className="text-xs font-medium text-ink-muted">
                {c.rmTotalOrders}
              </dt>
              <dd className="mt-1 text-2xl font-bold text-ink tabular-nums">
                {intFormatter.format(totalOrders)}
              </dd>
            </div>
            <div className="rounded-xl border border-surface-border bg-surface-subtle p-3.5">
              <dt className="text-xs font-medium text-ink-muted">
                {c.rmGrossRevenue}
              </dt>
              <dd className="mt-1 text-2xl font-bold text-ink tabular-nums">
                {formatVnd(totalRevenueVnd)}
              </dd>
            </div>
            <div className="rounded-xl border border-surface-border bg-status-success-bg/60 p-3.5">
              <dt className="text-xs font-medium text-status-success-fg">
                {c.rmMatchedCs1}
              </dt>
              <dd className="mt-1 text-2xl font-bold text-status-success-fg tabular-nums">
                {formatVnd(cs1MatchedVnd)}
              </dd>
            </div>
            <div className="rounded-xl border border-surface-border bg-status-warning-bg/70 p-3.5">
              <dt className="text-xs font-medium text-status-warning-fg">
                {c.rmOpenNet}
              </dt>
              <dd className="mt-1 text-xl font-bold text-status-warning-fg tabular-nums">
                {c.ordersCountInline(totalOpenDiscrepancies)} ·{' '}
                {formatVnd(
                  channels.reduce((sum, ch) => sum + ch.open_exposure_vnd, 0),
                )}
              </dd>
            </div>
          </dl>

          <Table>
            <TableHeader>
              <TableRow>
                <TableHead scope="col">{c.colChannel}</TableHead>
                <TableHead scope="col" className="text-right">
                  {c.colOrders}
                </TableHead>
                <TableHead scope="col" className="text-right">
                  {c.colMatchRate}
                </TableHead>
                <TableHead scope="col" className="text-right">
                  {c.colRevenue}
                </TableHead>
                <TableHead scope="col" className="text-right">
                  {c.colOpenDiscrepancies}
                </TableHead>
                <TableHead scope="col" className="text-right">
                  {c.colNetDiscrepancy}
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {channels.map((ch) => (
                <TableRow key={ch.channel_code}>
                  <TableCell className="font-mono text-xs font-semibold text-ink">
                    {ch.channel_code}
                  </TableCell>
                  <TableCell className="text-right tabular-nums">
                    {intFormatter.format(ch.orders)}
                  </TableCell>
                  <TableCell className="text-right tabular-nums">
                    {percentFormatter.format(ch.match_rate)}
                  </TableCell>
                  <TableCell className="text-right tabular-nums">
                    {formatVnd(ch.gross_vnd)}
                  </TableCell>
                  <TableCell className="text-right tabular-nums">
                    {intFormatter.format(ch.open_discrepancies)}
                  </TableCell>
                  <TableCell className="text-right font-semibold tabular-nums">
                    {formatVnd(ch.open_exposure_vnd)}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </section>
      )}

      {!loading && !notFound && !error && !isRm && (!dashboard || totalOrders === 0) && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {c.emptyOrders}
          </CardContent>
        </Card>
      )}

      {!loading && !notFound && !error && !isRm && dashboard && totalOrders > 0 && (
        <>
          {/* Overall Rating Card */}
          <section
            aria-label={c.overallAria}
            className={`${CARD_SURFACE} border p-4 sm:p-5 ${LEVEL_META[overallLevel].panelClass}`}
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="space-y-1">
                <p className="text-xs font-semibold tracking-wide text-[#52635c] uppercase">
                  {c.overallHeading}
                </p>
                <div className="flex flex-wrap items-center gap-2.5">
                  <HealthLevelBadge level={overallLevel} locale={locale} />
                  <span className="text-sm font-semibold text-[#12231d] tabular-nums">
                    {c.evaluatedOn(totalOrders)}
                  </span>
                </div>
              </div>

              <Button
                type="button"
                aria-expanded={showPreview}
                aria-controls={
                  showPreview ? 'vpbank-summary-preview' : undefined
                }
                onClick={() =>
                  setPreviewMerchantId((prev) =>
                    prev === merchant.merchant_id ? null : merchant.merchant_id,
                  )
                }
                className="rounded-full bg-[#0e7a5a] px-4 text-white hover:bg-[#0a5a43]"
              >
                {showPreview ? (
                  <EyeOff className="size-4" aria-hidden="true" />
                ) : (
                  <Eye className="size-4" aria-hidden="true" />
                )}
                {c.previewBtn}
              </Button>
            </div>

            <p className="mt-3 text-sm leading-relaxed text-[#12231d]">
              <strong className="font-semibold">{c.reasonLabel}</strong>{' '}
              {overallReason}.
            </p>

            <p className="mt-2.5 flex items-center gap-1.5 text-xs font-medium text-[#455650]">
              <Info className="size-3.5 shrink-0" aria-hidden="true" />
              <span>{c.thresholdDisclaimer}</span>
            </p>
          </section>

          {/* Fixed BRD Note whenever CS3a > 0 */}
          {overpaidOrders.length > 0 && (
            <Alert
              role="note"
              className="border-red-300 bg-[#fff3f3] text-red-950"
            >
              <CircleAlert className="text-red-700" aria-hidden="true" />
              <AlertDescription className="space-y-1 text-sm text-red-950">
                <p className="font-semibold">{c.overpaidFixedHeading}</p>
                <p>{c.brdOverpaidNote}</p>
              </AlertDescription>
            </Alert>
          )}

          {/* Core CS Metric Cards: CS2, CS3a, CS3b, CS5 */}
          <section
            aria-label={c.metricsAria}
            className="grid grid-cols-1 gap-3 md:grid-cols-2"
          >
            {/* CS2 */}
            <article className={`${CARD_SURFACE} space-y-2.5 p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    {c.cs2Title}
                  </p>
                  <div className="mt-1 flex flex-wrap items-baseline gap-x-2.5 gap-y-0.5 tabular-nums">
                    <p className="text-2xl font-bold text-[#12231d]">
                      {cs2Ratio !== null
                        ? percentFormatter.format(cs2Ratio)
                        : c.insufficientData}
                    </p>
                    <span className="text-xs font-semibold text-[#9a4a0c]">
                      {c.overdueInline(formatVnd(overdueExposureVnd))}
                    </span>
                  </div>
                </div>
                <HealthLevelBadge level={cs2Level} locale={locale} />
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                {c.cs2ExpectedPrefix}{' '}
                <strong className="text-[#12231d]">
                  {formatVnd(cs2ExpectedVnd)}
                </strong>{' '}
                {c.cs2OverdueMid}{' '}
                <strong className="text-[#12231d]">
                  {formatVnd(overdueExposureVnd)}
                </strong>
                .
              </p>
              <p className="text-[0.6875rem] text-[#6b7a74]">{c.cs2Thresholds}</p>
            </article>

            {/* CS3a */}
            <article className={`${CARD_SURFACE} space-y-2.5 p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    {c.cs3aTitle}
                  </p>
                  <div className="mt-1 flex flex-wrap items-baseline gap-x-2.5 gap-y-0.5 tabular-nums">
                    <p className="text-2xl font-bold text-[#12231d]">
                      {cs3aRatio !== null
                        ? percentFormatter.format(cs3aRatio)
                        : c.insufficientData}
                    </p>
                    <span className="text-xs font-semibold text-[#b42318]">
                      {formatVnd(overpaidVnd)}
                    </span>
                  </div>
                </div>
                <HealthLevelBadge level={cs3aLevel} locale={locale} />
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                <strong className="text-[#12231d]">
                  {intFormatter.format(overpaidOrders.length)} /{' '}
                  {intFormatter.format(totalOrders)}
                </strong>{' '}
                {c.cs3aMid}{' '}
                <strong className="text-[#b42318]">
                  {formatVnd(overpaidVnd)}
                </strong>
                .
              </p>
              <p className="text-[0.6875rem] text-[#6b7a74]">{c.cs3aThresholds}</p>
            </article>

            {/* CS3b */}
            <article className={`${CARD_SURFACE} space-y-2.5 p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    {c.cs3bTitle}
                  </p>
                  <p className="mt-1 text-2xl font-bold text-[#12231d] tabular-nums">
                    {cs3bRatio !== null
                      ? percentFormatter.format(cs3bRatio)
                      : c.insufficientData}
                  </p>
                </div>
                <HealthLevelBadge level={cs3bLevel} locale={locale} />
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                <strong className="text-[#12231d]">
                  {intFormatter.format(cs3bCount)} /{' '}
                  {intFormatter.format(totalOrders)}
                </strong>{' '}
                {c.cs3bMid}{' '}
                <strong className="text-[#9a4a0c]">
                  {formatVnd(cs3bExposureVnd)}
                </strong>
                .
              </p>
              <p className="text-[0.6875rem] text-[#6b7a74]">{c.cs3bThresholds}</p>
            </article>

            {/* CS5 */}
            <article className={`${CARD_SURFACE} space-y-2.5 bg-[#fffdf8] p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    {c.cs5Title}
                  </p>
                  <p className="mt-1 text-2xl font-bold text-[#12231d] tabular-nums">
                    {formatVnd(cs5InTransitVnd)}
                  </p>
                </div>
                <span className="inline-flex items-center gap-1.5 rounded-full border border-[#f3d19c] bg-[#fff5e4] px-2.5 py-0.5 text-xs font-semibold text-[#9a4a0c]">
                  <Clock className="size-3.5 shrink-0" aria-hidden="true" />
                  {c.displayOnly}
                </span>
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                <strong className="text-[#12231d]">
                  {intFormatter.format(inTransitOrders.length)}
                </strong>{' '}
                {locale === 'en'
                  ? `${orderWordEn(inTransitOrders.length)} `
                  : c.cs5BeforeCode}
                <span className="font-mono">IN_TRANSIT</span>
                {c.cs5AfterCode}
              </p>
              <p className="text-[0.6875rem] text-[#6b7a74]">
                {c.cs5Additional(
                  formatVnd(cs1MatchedVnd),
                  topChannelCode,
                  percentFormatter.format(topChannelShare),
                  codChannelShare !== null
                    ? percentFormatter.format(codChannelShare)
                    : null,
                )}
              </p>
            </article>
          </section>

          {/* Preview Panel: Bản tóm tắt gửi VPBank (F-14) */}
          {showPreview && (
            <section
              id="vpbank-summary-preview"
              aria-label={c.previewAria}
              className={`${CARD_SURFACE} space-y-4 border-2 border-[#0e7a5a]/30 p-4 sm:p-5`}
            >
              <div className="flex flex-wrap items-start justify-between gap-2 border-b border-[#e3ede8] pb-3">
                <div>
                  <p className="text-xs font-semibold tracking-wide text-[#0e7a5a] uppercase">
                    {c.previewKicker}
                  </p>
                  <h3 className="mt-0.5 text-base font-bold text-[#12231d]">
                    {merchant.trade_name} ({merchant.merchant_id})
                  </h3>
                  <p className="mt-0.5 text-xs text-[#6b7a74]">
                    {c.previewPeriodPrefix(formatIsoDateToVn(asOfDate))}{' '}
                    <span className="tabular-nums">
                      {intFormatter.format(totalOrders)}
                    </span>
                  </p>
                </div>
                <HealthLevelBadge level={overallLevel} locale={locale} />
              </div>

              {/* Financial Overview in Preview */}
              <dl className="grid grid-cols-2 gap-3 lg:grid-cols-4">
                <div className="rounded-lg border border-[#e3ede8] bg-[#f8fcfa] p-3">
                  <dt className="text-xs text-[#52635c]">{c.previewGross}</dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(totalRevenueVnd)}
                  </dd>
                </div>
                <div className="rounded-lg border border-[#e3ede8] bg-[#f2fbf7] p-3">
                  <dt className="text-xs text-[#0a5a43]">{c.previewMatched}</dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(cs1MatchedVnd)}
                  </dd>
                </div>
                <div className="rounded-lg border border-[#e3ede8] bg-[#fff5f5] p-3">
                  <dt className="text-xs text-[#9a4a0c]">{c.previewOverdue}</dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(overdueExposureVnd)}
                  </dd>
                </div>
                <div className="rounded-lg border border-[#e3ede8] bg-[#fffaf0] p-3">
                  <dt className="text-xs text-[#9a4a0c]">
                    {c.previewInTransit}
                  </dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(cs5InTransitVnd)}
                  </dd>
                </div>
              </dl>

              {/* CS1-CS5 Table inside Preview */}
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead scope="col">{c.colMetric}</TableHead>
                    <TableHead scope="col" className="text-right">
                      {c.colValue}
                    </TableHead>
                    <TableHead scope="col">{c.colRating}</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      {c.rowCs1}
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {formatVnd(cs1MatchedVnd)}
                    </TableCell>
                    <TableCell className="text-xs text-[#6b7a74]">
                      {c.displayOnly}
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      {c.cs2Title}
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {cs2Ratio !== null
                        ? c.rowCs2Value(
                            percentFormatter.format(cs2Ratio),
                            formatVnd(overdueExposureVnd),
                          )
                        : '—'}
                    </TableCell>
                    <TableCell>
                      <HealthLevelBadge level={cs2Level} locale={locale} />
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      {c.cs3aTitle}
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {cs3aRatio !== null
                        ? `${percentFormatter.format(cs3aRatio)} (${formatVnd(overpaidVnd)})`
                        : '—'}
                    </TableCell>
                    <TableCell>
                      <HealthLevelBadge level={cs3aLevel} locale={locale} />
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      {c.cs3bTitle}
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {cs3bRatio !== null
                        ? c.rowCs3bValue(
                            percentFormatter.format(cs3bRatio),
                            cs3bCount,
                          )
                        : '—'}
                    </TableCell>
                    <TableCell>
                      <HealthLevelBadge level={cs3bLevel} locale={locale} />
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      {c.rowCs4(topChannelCode, codChannelShare !== null)}
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {percentFormatter.format(topChannelShare)}
                      {codChannelShare !== null
                        ? ` · COD ${percentFormatter.format(codChannelShare)}`
                        : ''}
                    </TableCell>
                    <TableCell className="text-xs text-[#6b7a74]">
                      {c.rowCs4Rating}
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      {c.cs5Title}
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {formatVnd(cs5InTransitVnd)}
                    </TableCell>
                    <TableCell className="text-xs text-[#6b7a74]">
                      {c.displayOnly}
                    </TableCell>
                  </TableRow>
                </TableBody>
              </Table>

              <p className="text-xs text-[#455650]">
                <strong className="font-semibold text-[#12231d]">
                  {c.previewOpenHeading}
                </strong>{' '}
                {c.previewOpenMid(openIssueCount)}{' '}
                <span className="tabular-nums">
                  {intFormatter.format(totalOpenDiscrepancies)}
                </span>{' '}
                {locale === 'en'
                  ? `${orderWordEn(totalOpenDiscrepancies)}.`
                  : c.previewOpenUnit}{' '}
                <strong className="font-semibold text-[#12231d]">
                  {c.previewMissingHeading}
                </strong>{' '}
                {c.previewMissingText}
              </p>

              {overpaidOrders.length > 0 && (
                <div className="rounded-lg border border-red-200 bg-[#fff5f5] px-3.5 py-2.5 text-xs text-red-950">
                  <strong className="font-semibold">
                    {c.previewOverpaidFixed}
                  </strong>{' '}
                  {c.brdOverpaidNote}
                </div>
              )}

              {/* Simulated AI 3-point summary inside preview */}
              <div className="space-y-2.5 rounded-[0.75rem] border border-[#dceae3] bg-[#f8fcfa] p-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#12231d]">
                    <Sparkles
                      className="size-4 text-[#0e7a5a]"
                      aria-hidden="true"
                    />
                    {c.previewAiTitle}
                  </span>
                  <Badge
                    variant="outline"
                    className="border-[#bfe3d4] bg-white text-[#0a5a43]"
                  >
                    {c.simAiBadge}
                  </Badge>
                </div>
                <AiBanner locale={locale} />
                {aiConsentOn ? (
                  <ol className="list-decimal space-y-1.5 pl-5 text-xs leading-relaxed text-[#12231d]">
                    {aiSummaryBullets.map((line, index) => (
                      <li key={index}>{line}</li>
                    ))}
                  </ol>
                ) : (
                  <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-amber-300 bg-amber-50 px-3 py-2 text-xs text-amber-950">
                    <span>
                      {consentLoadFailed
                        ? c.aiConsentFailed
                        : c.aiConsentNeeded}
                    </span>
                    {onOpenConsent && (
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={onOpenConsent}
                        className="h-7 border-amber-400 bg-white text-xs text-amber-950 hover:bg-amber-100"
                      >
                        {c.openConsentBtn}
                      </Button>
                    )}
                  </div>
                )}
              </div>

              {/* Privacy & Scope Exclusion */}
              <p className="text-xs text-[#6b7a74]">
                <strong className="font-semibold text-[#12231d]">
                  {c.excludedHeading}
                </strong>{' '}
                {c.excludedText}
              </p>

              {/* Consent Gate + Send (Simulated) */}
              <div className="space-y-3 border-t border-[#e3ede8] pt-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className="inline-flex items-center gap-1.5 font-semibold text-[#12231d]">
                    {vpbankConsentOn ? (
                      <ShieldCheck
                        className="size-4 text-[#0e7a5a]"
                        aria-hidden="true"
                      />
                    ) : (
                      <Lock
                        className="size-4 text-[#9a4a0c]"
                        aria-hidden="true"
                      />
                    )}
                    {c.vpbankConsentLabel}
                  </span>
                  <span
                    className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 font-semibold ${
                      vpbankConsentOn
                        ? 'bg-emerald-100 text-emerald-900'
                        : 'bg-amber-100 text-amber-950'
                    }`}
                  >
                    {vpbankConsentOn ? (
                      <>
                        <CircleCheck className="size-3.5" aria-hidden="true" />
                        {c.consentOn}
                      </>
                    ) : (
                      <>
                        <TriangleAlert className="size-3.5" aria-hidden="true" />
                        {c.consentOff}
                      </>
                    )}
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-3">
                  <Button
                    type="button"
                    disabled={!vpbankConsentOn}
                    aria-describedby={
                      !vpbankConsentOn ? 'vpbank-consent-off-reason' : undefined
                    }
                    onClick={() =>
                      setSentState({
                        merchantId: merchant.merchant_id,
                        at: formatLocalTime(new Date()),
                      })
                    }
                    className="rounded-full bg-[#0e7a5a] px-5 text-white hover:bg-[#0a5a43]"
                  >
                    <Send className="size-4" aria-hidden="true" />
                    {c.sendSimBtn}
                  </Button>

                  {!vpbankConsentOn && (
                    <span
                      id="vpbank-consent-off-reason"
                      className="inline-flex items-center gap-1.5 rounded-full border border-amber-300 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-950"
                    >
                      <Lock className="size-3.5 shrink-0" aria-hidden="true" />
                      {c.enableConsentHint}
                    </span>
                  )}
                </div>

                {simulatedSentAt && vpbankConsentOn && (
                  <Alert
                    role="status"
                    className="border-emerald-300 bg-emerald-50 text-emerald-950"
                  >
                    <CircleCheck
                      className="text-emerald-700"
                      aria-hidden="true"
                    />
                    <AlertDescription className="text-sm font-medium text-emerald-950">
                      {c.sentBeforeTime}
                      <span className="font-mono font-semibold">
                        {simulatedSentAt}
                      </span>
                      {c.sentAfterTime}
                    </AlertDescription>
                  </Alert>
                )}
              </div>
            </section>
          )}
        </>
      )}
    </div>
  )
}
