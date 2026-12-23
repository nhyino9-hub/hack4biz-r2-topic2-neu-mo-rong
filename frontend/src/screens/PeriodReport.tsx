import { useEffect, useState } from 'react'
import {
  CheckCircle2,
  CircleAlert,
  CircleCheck,
  Clock,
  FileText,
  Lock,
  Printer,
  Sparkles,
  TriangleAlert,
  Wallet,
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
import { formatIsoDateToVn } from '@/domain/approval'
import { summarizePeriodOpenIssues } from '@/domain/periodReport'
import { formatVnd } from '@/domain/rootCauses'
import { AiBanner } from '@/components/AiBanner'
import { ChannelAdvisory } from '@/components/ChannelAdvisory'
import { MockNotice } from '@/components/MockNotice'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableFooter,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

const CARD_SURFACE =
  'dosana-card border border-surface-border bg-card print:border-border print:shadow-none'

const FALLBACK_LOAD_ERROR = 'Không thể tải dữ liệu báo cáo đối soát theo kỳ.'

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

const orderWordEn = (n: number) => (n === 1 ? 'order' : 'orders')
const discrepancyWordEn = (n: number) =>
  n === 1 ? 'discrepancy' : 'discrepancies'

type PeriodKey = '2026-09' | '2026-10' | '2026-11' | 'all'

function buildPeriodOptions(
  asOfDate: string,
  locale: Locale = 'vi',
): readonly {
  value: PeriodKey
  label: string
  disabled?: boolean
}[] {
  if (locale === 'en') {
    return [
      { value: 'all', label: `All through ${formatIsoDateToVn(asOfDate)}` },
      {
        value: '2026-09',
        label: 'Sep 2026 — Waiting for period data from backend',
        disabled: true,
      },
      {
        value: '2026-10',
        label: 'Oct 2026 — Waiting for period data from backend',
        disabled: true,
      },
      {
        value: '2026-11',
        label: 'Nov 2026 — Waiting for period data from backend',
        disabled: true,
      },
    ]
  }
  return [
    { value: 'all', label: `Toàn bộ đến ${formatIsoDateToVn(asOfDate)}` },
    {
      value: '2026-09',
      label: 'Tháng 9/2026 — Chờ Backend có số liệu theo kỳ',
      disabled: true,
    },
    {
      value: '2026-10',
      label: 'Tháng 10/2026 — Chờ Backend có số liệu theo kỳ',
      disabled: true,
    },
    {
      value: '2026-11',
      label: 'Tháng 11/2026 — Chờ Backend có số liệu theo kỳ',
      disabled: true,
    },
  ]
}

const COPY = {
  vi: {
    fallbackLoadError: FALLBACK_LOAD_ERROR,
    allThrough: (dateVn: string) => `Toàn bộ đến ${dateVn}`,
    printHeader: 'DOSANA · Báo cáo đối soát theo kỳ (Dữ liệu mock)',
    title: 'Báo cáo đối soát theo kỳ',
    subtitlePrefix: 'Tổng hợp số liệu theo luật đối soát cho ',
    periodLabel: 'Kỳ báo cáo',
    printBtn: 'In / Lưu PDF',
    loading: (merchantId: string) =>
      `Đang tổng hợp báo cáo đối soát theo kỳ cho ${merchantId}...`,
    notFoundLive: 'Chưa có dữ liệu báo cáo cho cửa hàng này.',
    notFoundMock: 'Chưa có dữ liệu mock cho cửa hàng này',
    retry: 'Thử lại',
    rmBlocked: (tradeName: string) =>
      `Chặn truy cập (Fail-closed): Cửa hàng ${tradeName} chưa bật quyền chia sẻ dòng tiền VPBank (vpbank_sharing).`,
    emptyOrders: 'Cửa hàng này chưa có đơn hàng nào để lập báo cáo đối soát.',
    kpiSectionAria: 'Chỉ số tổng hợp trong kỳ',
    grossExpected: 'Tổng phải nhận',
    ordersInPeriod: (n: number, periodLabel: string) =>
      `${intFormatter.format(n)} đơn trong kỳ ${periodLabel}`,
    matched: 'Đã khớp',
    ofGrossExpected: (pct: string) => `${pct} tổng phải nhận`,
    rmOpenTitle: 'Sai lệch mở (tổng hợp kênh)',
    rmOpenSub: (n: number) => `${intFormatter.format(n)} đơn lệch mở theo kênh`,
    rmScopeTitle: 'Phạm vi RM',
    rmScopeValue: 'Chỉ số tổng hợp',
    rmScopeSub:
      'Chi tiết cấp đơn & phân tách thu thừa/đang về dành cho cửa hàng',
    inTransitTitle: 'Đang về (trong hạn)',
    inTransitSub: (n: number) =>
      `${intFormatter.format(n)} đơn IN_TRANSIT · không phải tiền mất`,
    resolvedTitle: 'Đã xử lý (Duyệt / Từ chối)',
    resolvedValue: (n: number) => `${intFormatter.format(n)} đơn`,
    resolvedSub: (approved: number, rejected: number, vnd: string) =>
      `${intFormatter.format(approved)} đã duyệt · ${intFormatter.format(rejected)} từ chối (${vnd})`,
    openSplitAria: 'Phân tách sai lệch còn tồn',
    openWatchlistHeading: (n: number) =>
      `Còn tồn cần xử lý trong danh sách theo dõi (${intFormatter.format(n)} đơn)`,
    totalChannelOpen: (n: number) =>
      `Tổng sai lệch mở theo kênh: ${intFormatter.format(n)} đơn`,
    openExcludesNote:
      'Loại trừ đơn đã duyệt, đã từ chối và đơn đang về trong hạn',
    overpaidCardTitle: 'Thu thừa của khách (Hoàn khách)',
    priority1Badge: 'Ưu tiên #1',
    overpaidCardSub: (n: number) =>
      `${intFormatter.format(n)} đơn có sai lệch âm (tiền thu thừa của người mua)`,
    underpaidCardTitle: 'Chưa nhận đủ (Cần truy thu / đối soát)',
    watchResolveBadge: 'Theo dõi & xử lý',
    underpaidCardSub: (n: number) =>
      `${intFormatter.format(n)} đơn có sai lệch dương chưa đóng hồ sơ`,
    rootCauseSectionAria: 'Bảng vấn đề còn tồn theo nguyên nhân',
    rootCauseHeading: 'Vấn đề còn tồn theo nguyên nhân',
    overpaidFirstNote: 'Thu thừa luôn xếp đầu danh sách',
    noOpenIssues: 'Không còn vấn đề sai lệch nào đang mở trong kỳ này.',
    colRootCause: 'Nguyên nhân',
    colCategory: 'Phân loại',
    colOrders: 'Số đơn',
    colOverpaid: 'Thu thừa',
    colUnderpaid: 'Chưa nhận đủ',
    pillOverpaid: 'Thu thừa · Ưu tiên #1',
    pillUnderpaid: 'Chưa nhận đủ',
    footerWatchlistTotal: 'Tổng vấn đề còn tồn trong danh sách theo dõi',
    footerChannelOpen: (n: number) =>
      `· Tổng sai lệch mở theo kênh: ${intFormatter.format(n)} đơn`,
    aiSectionAria: 'Tóm tắt 3 ý mô phỏng AI',
    aiHeading: 'Tóm tắt 3 ý',
    simAiBadge: 'Mô phỏng AI',
    aiConsentFailed:
      'Không thể xác minh trạng thái đồng ý từ hệ thống — tóm tắt AI tạm khóa.',
    aiConsentNeeded:
      'Cần bật đồng ý "Cho phép AI tóm tắt giải thích" trong Hồ sơ & chứng từ để xem tóm tắt AI.',
    openConsentBtn: 'Mở Hồ sơ & chứng từ',
    refNoteAria: 'Ghi chú đối chiếu từ tổng quan',
    refOverviewPrefix: 'Đối chiếu tổng quan cửa hàng:',
    refChannelsCount: (n: number) => `${intFormatter.format(n)} kênh bán`,
    refNonRevPrefix:
      '. Khoản báo có phi doanh thu toàn kỳ (tách riêng, không cộng vào tổng phải nhận):',
    noBuyerPii: 'Không hiển thị thông tin cá nhân người mua',
    rmSummary1: (
      periodLabel: string,
      totalOrders: number,
      totalRevVnd: string,
      matchedVnd: string,
      matchedPct: string,
    ) =>
      `Tổng quan kỳ (${periodLabel}, góc nhìn tổng hợp RM): ghi nhận ${intFormatter.format(totalOrders)} đơn hàng với tổng phải nhận ${totalRevVnd}; đã khớp ${matchedVnd} (${matchedPct}).`,
    rmSummary2Zero:
      'Vấn đề còn tồn (tổng hợp kênh): hiện ghi nhận 0 đơn sai lệch mở trên các kênh.',
    rmSummary2Open: (count: number, netVnd: string) =>
      `Vấn đề còn tồn (tổng hợp kênh): hiện có ${intFormatter.format(count)} đơn sai lệch mở với sai lệch ròng ${netVnd} (chi tiết từng đơn được ẩn theo quyền hạn RM).`,
    rmSummary3:
      'Phạm vi RM: chỉ xem báo cáo tổng hợp đã đối soát khi cửa hàng bật vpbank_sharing; mọi xử lý hoàn tiền/khiếu nại do chủ cửa hàng phê duyệt.',
    merchantSummary1: (
      periodLabel: string,
      totalOrders: number,
      totalRevVnd: string,
      matchedVnd: string,
      matchedPct: string,
      inTransitCount: number,
      inTransitVnd: string,
      resolvedCount: number,
      approvedCount: number,
      rejectedCount: number,
    ) =>
      `Tổng quan kỳ (${periodLabel}): ghi nhận ${intFormatter.format(totalOrders)} đơn hàng với tổng phải nhận ${totalRevVnd}; đã khớp ${matchedVnd} (${matchedPct}), ${intFormatter.format(inTransitCount)} đơn đang về trong hạn (${inTransitVnd}, không phải tiền mất) và ${intFormatter.format(resolvedCount)} đơn sai lệch đã xử lý (${intFormatter.format(approvedCount)} đã duyệt, ${intFormatter.format(rejectedCount)} từ chối).`,
    merchantSummary2Zero:
      'Vấn đề còn tồn: không còn đơn sai lệch nào đang mở trong danh sách theo dõi.',
    merchantSummary2Open: (
      openCount: number,
      absVnd: string,
      overpaidCount: number,
      overpaidVnd: string,
      underpaidCount: number,
      underpaidVnd: string,
      topName: string,
      topVnd: string,
    ) =>
      `Vấn đề còn tồn: còn ${intFormatter.format(openCount)} đơn sai lệch đang mở (tổng giá trị tuyệt đối ${absVnd}), trong đó có ${intFormatter.format(overpaidCount)} đơn thu thừa của khách (${overpaidVnd}) và ${intFormatter.format(underpaidCount)} đơn chưa nhận đủ (${underpaidVnd}). Nhóm nổi bật nhất: "${topName}" (${topVnd}).`,
    merchantSummary3Overpaid: (
      overpaidVnd: string,
      overpaidCount: number,
      inTransitCount: number,
    ) =>
      `Ưu tiên xử lý: ưu tiên #1 là hoàn trả ${overpaidVnd} tiền thu thừa cho khách (${intFormatter.format(overpaidCount)} đơn) theo quy trình phê duyệt; sau đó xử lý các khoản chưa nhận đủ và giữ nguyên theo dõi với ${intFormatter.format(inTransitCount)} đơn đang về.`,
    merchantSummary3Underpaid: (topName: string, topVnd: string) =>
      `Ưu tiên xử lý: tập trung rà soát bằng chứng nhóm "${topName}" (${topVnd}) để trình duyệt theo cấp; không mở khiếu nại với các đơn đang trong hạn quyết toán (IN_TRANSIT).`,
    merchantSummary3Default:
      'Ưu tiên xử lý: tiếp tục theo dõi lịch tiền về cho các đơn đang trong hạn quyết toán (IN_TRANSIT) và lưu trữ báo cáo kỳ này.',
  },
  en: {
    fallbackLoadError: 'Unable to load period reconciliation report data.',
    allThrough: (dateVn: string) => `All through ${dateVn}`,
    printHeader: 'DOSANA · Period reconciliation report (Sample data)',
    title: 'Period reconciliation report',
    subtitlePrefix: 'Reconciliation summary by rules for ',
    periodLabel: 'Report period',
    printBtn: 'Print / Save PDF',
    loading: (merchantId: string) =>
      `Preparing period reconciliation report for ${merchantId}...`,
    notFoundLive: 'No report data for this shop yet.',
    notFoundMock: 'No sample data for this shop yet.',
    retry: 'Retry',
    rmBlocked: (tradeName: string) =>
      `Access blocked: ${tradeName} has not enabled VPBank cashflow sharing (vpbank_sharing).`,
    emptyOrders:
      'This shop has no orders yet to generate a reconciliation report.',
    kpiSectionAria: 'Period summary metrics',
    grossExpected: 'Gross expected',
    ordersInPeriod: (n: number, periodLabel: string) =>
      `${intFormatter.format(n)} ${orderWordEn(n)} in period ${periodLabel}`,
    matched: 'Matched',
    ofGrossExpected: (pct: string) => `${pct} of gross expected`,
    rmOpenTitle: 'Open discrepancies (channel totals)',
    rmOpenSub: (n: number) =>
      `${intFormatter.format(n)} open ${discrepancyWordEn(n)} by channel`,
    rmScopeTitle: 'RM scope',
    rmScopeValue: 'Aggregate metrics',
    rmScopeSub:
      'Order-level details & overpaid/in-transit splits are for shop roles',
    inTransitTitle: 'In transit (within SLA)',
    inTransitSub: (n: number) =>
      `${intFormatter.format(n)} IN_TRANSIT ${orderWordEn(n)} · not lost money`,
    resolvedTitle: 'Resolved (Approved / Rejected)',
    resolvedValue: (n: number) =>
      `${intFormatter.format(n)} ${orderWordEn(n)}`,
    resolvedSub: (approved: number, rejected: number, vnd: string) =>
      `${intFormatter.format(approved)} approved · ${intFormatter.format(rejected)} rejected (${vnd})`,
    openSplitAria: 'Open discrepancy breakdown',
    openWatchlistHeading: (n: number) =>
      `Open items needing action in watchlist (${intFormatter.format(n)} ${orderWordEn(n)})`,
    totalChannelOpen: (n: number) =>
      `Total open discrepancies by channel: ${intFormatter.format(n)} ${orderWordEn(n)}`,
    openExcludesNote:
      'Excludes approved, rejected, and in-transit orders within SLA',
    overpaidCardTitle: 'Customer overpaid (Refund customer)',
    priority1Badge: 'Priority #1',
    overpaidCardSub: (n: number) =>
      `${intFormatter.format(n)} ${orderWordEn(n)} with negative discrepancy (customer overpaid)`,
    underpaidCardTitle: 'Not fully received (Recover / reconcile)',
    watchResolveBadge: 'Watch & resolve',
    underpaidCardSub: (n: number) =>
      `${intFormatter.format(n)} open ${orderWordEn(n)} with positive discrepancy`,
    rootCauseSectionAria: 'Open issues by root cause',
    rootCauseHeading: 'Open issues by root cause',
    overpaidFirstNote: 'Customer overpayments always listed first',
    noOpenIssues: 'No open discrepancies remaining in this period.',
    colRootCause: 'Root cause',
    colCategory: 'Category',
    colOrders: 'Orders',
    colOverpaid: 'Overpaid',
    colUnderpaid: 'Not fully received',
    pillOverpaid: 'Overpaid · Priority #1',
    pillUnderpaid: 'Not fully received',
    footerWatchlistTotal: 'Total open issues in watchlist',
    footerChannelOpen: (n: number) =>
      `· Total open discrepancies by channel: ${intFormatter.format(n)} ${orderWordEn(n)}`,
    aiSectionAria: 'Simulated AI 3-point summary',
    aiHeading: '3-point summary',
    simAiBadge: 'Simulated AI',
    aiConsentFailed:
      'Unable to verify consent status from the system — AI summary locked.',
    aiConsentNeeded:
      'Enable "AI explanation" consent in Consent & Privacy to view the AI summary.',
    openConsentBtn: 'Open Consent & Privacy',
    refNoteAria: 'Overview reference note',
    refOverviewPrefix: 'Shop overview reference:',
    refChannelsCount: (n: number) =>
      `${intFormatter.format(n)} ${n === 1 ? 'sales channel' : 'sales channels'}`,
    refNonRevPrefix:
      '. Period non-revenue credits (excluded from gross expected):',
    noBuyerPii: 'No buyer personal data displayed',
    rmSummary1: (
      periodLabel: string,
      totalOrders: number,
      totalRevVnd: string,
      matchedVnd: string,
      matchedPct: string,
    ) =>
      `Period overview (${periodLabel}, RM aggregate view): ${intFormatter.format(totalOrders)} ${orderWordEn(totalOrders)} totaling ${totalRevVnd} gross expected; ${matchedVnd} matched (${matchedPct}).`,
    rmSummary2Zero:
      'Open issues (channel totals): 0 open discrepancies across channels.',
    rmSummary2Open: (count: number, netVnd: string) =>
      `Open issues (channel totals): ${intFormatter.format(count)} open ${discrepancyWordEn(count)} with net exposure of ${netVnd} (order-level details hidden for RM role).`,
    rmSummary3:
      'RM scope: aggregate reconciled report only when the shop enables vpbank_sharing; all refunds and claims require shop owner approval.',
    merchantSummary1: (
      periodLabel: string,
      totalOrders: number,
      totalRevVnd: string,
      matchedVnd: string,
      matchedPct: string,
      inTransitCount: number,
      inTransitVnd: string,
      resolvedCount: number,
      approvedCount: number,
      rejectedCount: number,
    ) =>
      `Period overview (${periodLabel}): ${intFormatter.format(totalOrders)} ${orderWordEn(totalOrders)} totaling ${totalRevVnd} gross expected; ${matchedVnd} matched (${matchedPct}), ${intFormatter.format(inTransitCount)} ${orderWordEn(inTransitCount)} in transit within SLA (${inTransitVnd}, not lost money), and ${intFormatter.format(resolvedCount)} resolved ${discrepancyWordEn(resolvedCount)} (${intFormatter.format(approvedCount)} approved, ${intFormatter.format(rejectedCount)} rejected).`,
    merchantSummary2Zero:
      'Open issues: no open discrepancies remaining in the watchlist.',
    merchantSummary2Open: (
      openCount: number,
      absVnd: string,
      overpaidCount: number,
      overpaidVnd: string,
      underpaidCount: number,
      underpaidVnd: string,
      topName: string,
      topVnd: string,
    ) =>
      `Open issues: ${intFormatter.format(openCount)} open ${discrepancyWordEn(openCount)} (total absolute value ${absVnd}), including ${intFormatter.format(overpaidCount)} customer overpaid ${orderWordEn(overpaidCount)} (${overpaidVnd}) and ${intFormatter.format(underpaidCount)} not fully received ${orderWordEn(underpaidCount)} (${underpaidVnd}). Top group: "${topName}" (${topVnd}).`,
    merchantSummary3Overpaid: (
      overpaidVnd: string,
      overpaidCount: number,
      inTransitCount: number,
    ) =>
      `Priority actions: priority #1 is refunding ${overpaidVnd} in customer overpayments (${intFormatter.format(overpaidCount)} ${orderWordEn(overpaidCount)}) through the approval workflow; then resolve underpaid items and continue monitoring ${intFormatter.format(inTransitCount)} in-transit ${orderWordEn(inTransitCount)}.`,
    merchantSummary3Underpaid: (topName: string, topVnd: string) =>
      `Priority actions: review evidence for "${topName}" (${topVnd}) for tiered approval; do not open claims for orders still within settlement SLA (IN_TRANSIT).`,
    merchantSummary3Default:
      'Priority actions: continue tracking payout schedules for in-transit orders (IN_TRANSIT) and archive this period report.',
  },
} as const

export function PeriodReport({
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
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [dashboard, setDashboard] = useState<MerchantDashboard | null>(null)
  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
  const [consentLoadFailed, setConsentLoadFailed] = useState<boolean>(false)
  const [, setConsentTick] = useState<number>(0)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)
  const [period, setPeriod] = useState<PeriodKey>('all')

  const isRm = actorRole === 'rm_vpbank'
  const [rmConsentDenied, setRmConsentDenied] = useState<boolean>(false)
  const resolvedConsent = consentLoadFailed
    ? { data_processing: false, vpbank_sharing: false, ai_explanation: false }
    : consentStorage.resolve(
        merchant.merchant_id,
        apiConsent,
        revenueRepo.isLiveMode(),
      )
  const aiConsentOn = isRm
    ? resolvedConsent.ai_explanation && resolvedConsent.vpbank_sharing
    : resolvedConsent.ai_explanation

  useEffect(() => {
    const controller = new AbortController()

    Promise.allSettled([
      revenueRepo.getDashboard(merchant.merchant_id, controller.signal),
      isRm
        ? Promise.resolve<OrderSummary[]>([])
        : revenueRepo.getOrders(merchant.merchant_id, controller.signal),
      revenueRepo.getConsent(merchant.merchant_id, controller.signal),
    ])
      .then(([dashResult, ordersResult, consentResult]) => {
        if (controller.signal.aborted) return

        if (consentResult.status === 'fulfilled') {
          setApiConsent(consentResult.value)
          setConsentLoadFailed(false)
        } else {
          setApiConsent(null)
          const err: unknown = consentResult.reason
          setConsentLoadFailed(!(err instanceof ApiError && err.status === 404))
        }

        const dashForbidden =
          dashResult.status === 'rejected' &&
          dashResult.reason instanceof ApiError &&
          dashResult.reason.status === 403
        if (isRm && dashForbidden) {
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
          dashResult.status === 'fulfilled' &&
          (ordersResult.status === 'fulfilled' || ordersForbidden)
        ) {
          setDashboard(dashResult.value)
          setOrders(
            ordersResult.status === 'fulfilled' ? ordersResult.value : [],
          )
          setNotFound(false)
          setError(null)
        } else {
          setDashboard(null)
          setOrders([])
          const rejected: unknown[] = []
          if (dashResult.status === 'rejected') rejected.push(dashResult.reason)
          if (ordersResult.status === 'rejected') rejected.push(ordersResult.reason)
          const all404 =
            rejected.length > 0 &&
            rejected.every((r) => r instanceof ApiError && r.status === 404)
          if (all404) {
            setNotFound(true)
            setError(null)
          } else {
            const firstErr = rejected[0]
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
      setConsentTick((n) => n + 1),
    )
  }, [consentStorage, merchant.merchant_id])

  const periodOptions = buildPeriodOptions(asOfDate, locale)
  const periodLabel =
    periodOptions.find((opt) => opt.value === period)?.label ??
    c.allThrough(formatIsoDateToVn(asOfDate))

  const channels = dashboard?.channels ?? []
  const totalRevenueVnd = channels.reduce((sum, ch) => sum + ch.gross_vnd, 0)
  const totalOrders = channels.reduce((sum, ch) => sum + ch.orders, 0)
  const totalChannelOpenDiscrepancies = channels.reduce(
    (sum, ch) => sum + ch.open_discrepancies,
    0,
  )
  const totalChannelOpenExposureVnd = channels.reduce(
    (sum, ch) => sum + ch.open_exposure_vnd,
    0,
  )
  const matchedVnd = channels.reduce((sum, ch) => sum + ch.matched_vnd, 0)
  const matchedRate = totalRevenueVnd > 0 ? matchedVnd / totalRevenueVnd : 0

  const inTransitOrders = orders.filter(
    (o) => o.root_cause_code === 'IN_TRANSIT',
  )
  const inTransitVnd = inTransitOrders.reduce(
    (sum, o) => sum + o.customer_payable_vnd,
    0,
  )

  const resolvedOrders = orders.filter(
    (o) =>
      o.approval_status === 'APPROVED' || o.approval_status === 'REJECTED',
  )
  const approvedOrders = resolvedOrders.filter(
    (o) => o.approval_status === 'APPROVED',
  )
  const rejectedOrders = resolvedOrders.filter(
    (o) => o.approval_status === 'REJECTED',
  )
  const resolvedExposureVnd = resolvedOrders.reduce(
    (sum, o) => sum + Math.abs(o.open_exposure_vnd),
    0,
  )

  const {
    openOrders,
    overpaidOpenOrders,
    underpaidOpenOrders,
    overpaidOpenVnd,
    underpaidOpenVnd,
    totalOpenAbsVnd,
    openIssuesByRootCause,
  } = summarizePeriodOpenIssues(orders, locale)

  const topOpenCause = openIssuesByRootCause[0] ?? null

  const nonRevenueTotalVnd = dashboard
    ? dashboard.non_revenue_credits.reduce((sum, c) => sum + c.amount_vnd, 0)
    : 0

  // Template-driven 3-point simulated AI summary built strictly from computed numbers
  const summaryPoints: string[] = isRm
    ? [
        c.rmSummary1(
          periodLabel,
          totalOrders,
          formatVnd(totalRevenueVnd),
          formatVnd(matchedVnd),
          percentFormatter.format(matchedRate),
        ),
        totalChannelOpenDiscrepancies === 0
          ? c.rmSummary2Zero
          : c.rmSummary2Open(
              totalChannelOpenDiscrepancies,
              formatVnd(totalChannelOpenExposureVnd),
            ),
        c.rmSummary3,
      ]
    : [
        c.merchantSummary1(
          periodLabel,
          totalOrders,
          formatVnd(totalRevenueVnd),
          formatVnd(matchedVnd),
          percentFormatter.format(matchedRate),
          inTransitOrders.length,
          formatVnd(inTransitVnd),
          resolvedOrders.length,
          approvedOrders.length,
          rejectedOrders.length,
        ),
        openOrders.length === 0
          ? c.merchantSummary2Zero
          : c.merchantSummary2Open(
              openOrders.length,
              formatVnd(totalOpenAbsVnd),
              overpaidOpenOrders.length,
              formatVnd(overpaidOpenVnd),
              underpaidOpenOrders.length,
              formatVnd(underpaidOpenVnd),
              topOpenCause?.name ?? '',
              formatVnd(topOpenCause?.absExposureVnd ?? 0),
            ),
        overpaidOpenOrders.length > 0
          ? c.merchantSummary3Overpaid(
              formatVnd(overpaidOpenVnd),
              overpaidOpenOrders.length,
              inTransitOrders.length,
            )
          : underpaidOpenOrders.length > 0
            ? c.merchantSummary3Underpaid(
                topOpenCause?.name ?? '',
                formatVnd(topOpenCause?.absExposureVnd ?? 0),
              )
            : c.merchantSummary3Default,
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
      {/* Print-only document header */}
      <div className="hidden border-b border-[#cbd5d1] pb-3 print:block">
        <p className="text-xs font-semibold tracking-wide text-[#0a5a43] uppercase">
          {c.printHeader}
        </p>
        <h2 className="mt-1 text-xl font-bold text-[#12231d]">
          {merchant.trade_name} ({merchant.merchant_id}) — {periodLabel}
        </h2>
      </div>

      {/* Screen header + toolbar (interactive controls hidden on print) */}
      <div className="flex flex-wrap items-start justify-between gap-3 print:hidden">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-[#12231d]">
            {c.title}
          </h2>
          <p className="mt-0.5 text-sm text-[#6b7a74]">
            {c.subtitlePrefix}
            {merchant.trade_name} (
            <span className="font-mono">{merchant.merchant_id}</span>)
          </p>
          <div className="mt-1">
            <MockNotice locale={locale} />
          </div>
        </div>

        <div className="flex flex-wrap items-end gap-2.5">
          <div className="space-y-1">
            <Label
              htmlFor="report-period-select"
              className="text-xs font-semibold text-[#455650]"
            >
              {c.periodLabel}
            </Label>
            <Select
              value={period}
              onValueChange={(val) => setPeriod(val as PeriodKey)}
            >
              <SelectTrigger
                id="report-period-select"
                className="h-9 min-w-[13.125rem] rounded-full border-[#cfe0d8] bg-white px-3.5 text-[#12231d]"
              >
                <SelectValue />
              </SelectTrigger>
              <SelectContent position="popper">
                {periodOptions.map((opt) => (
                  <SelectItem
                    key={opt.value}
                    value={opt.value}
                    disabled={opt.disabled}
                  >
                    {opt.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <Button
            type="button"
            onClick={() => window.print()}
            className="h-9 rounded-full bg-[#0e7a5a] px-4 text-white hover:bg-[#0a5a43]"
          >
            <Printer className="size-4" aria-hidden="true" />
            {c.printBtn}
          </Button>
        </div>
      </div>

      {/* Payment Channel Advisory (first section under page header, above period report tables) */}
      <ChannelAdvisory
        key={`${merchant.merchant_id}-${isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing) ? 'blocked' : 'open'}`}
        merchant={merchant}
        actorRole={actorRole}
        locale={locale}
        rmConsentBlocked={
          isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing)
        }
      />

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
              className="print:hidden"
              onClick={handleRetry}
            >
              {c.retry}
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing) && (
        <Alert className="border-status-warning-fg/30 bg-status-warning-bg text-status-warning-fg">
          <Lock className="size-4 shrink-0" aria-hidden="true" />
          <AlertDescription className="text-sm font-medium">
            {c.rmBlocked(merchant.trade_name)}
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && !(isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing)) && (!dashboard || totalOrders === 0) && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {c.emptyOrders}
          </CardContent>
        </Card>
      )}

      {!loading && !notFound && !error && !(isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing)) && dashboard && totalOrders > 0 && (
        <>
          {/* KPI Summary Grid */}
          <section
            aria-label={c.kpiSectionAria}
            className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4"
          >
            <article className={`${CARD_SURFACE} p-4`}>
              <div className="flex items-center gap-2 text-xs font-semibold text-[#52635c]">
                <Wallet className="size-4 text-[#0e7a5a]" aria-hidden="true" />
                {c.grossExpected}
              </div>
              <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                {formatVnd(totalRevenueVnd)}
              </p>
              <p className="mt-1 text-xs text-[#6b7a74] tabular-nums">
                {c.ordersInPeriod(totalOrders, periodLabel)}
              </p>
            </article>

            <article className={`${CARD_SURFACE} bg-[#f2fbf7] p-4`}>
              <div className="flex items-center gap-2 text-xs font-semibold text-[#0a5a43]">
                <CircleCheck
                  className="size-4 text-[#0e7a5a]"
                  aria-hidden="true"
                />
                {c.matched}
              </div>
              <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                {formatVnd(matchedVnd)}
              </p>
              <p className="mt-1 text-xs text-[#52635c] tabular-nums">
                {c.ofGrossExpected(percentFormatter.format(matchedRate))}
              </p>
            </article>

            {isRm ? (
              <>
                <article className={`${CARD_SURFACE} p-4`}>
                  <div className="flex items-center gap-2 text-xs font-semibold text-ink-secondary">
                    <TriangleAlert
                      className="size-4 text-status-warning-fg"
                      aria-hidden="true"
                    />
                    {c.rmOpenTitle}
                  </div>
                  <p className="mt-1.5 text-xl font-bold text-ink tabular-nums">
                    {formatVnd(totalChannelOpenExposureVnd)}
                  </p>
                  <p className="mt-1 text-xs text-ink-muted tabular-nums">
                    {c.rmOpenSub(totalChannelOpenDiscrepancies)}
                  </p>
                </article>

                <article className={`${CARD_SURFACE} p-4`}>
                  <div className="flex items-center gap-2 text-xs font-semibold text-ink-secondary">
                    <FileText
                      className="size-4 text-brand"
                      aria-hidden="true"
                    />
                    {c.rmScopeTitle}
                  </div>
                  <p className="mt-1.5 text-base font-bold text-ink">
                    {c.rmScopeValue}
                  </p>
                  <p className="mt-1 text-xs text-ink-muted">{c.rmScopeSub}</p>
                </article>
              </>
            ) : (
              <>
                <article className={`${CARD_SURFACE} bg-[#fff8ef] p-4`}>
                  <div className="flex items-center gap-2 text-xs font-semibold text-[#9a4a0c]">
                    <Clock className="size-4 text-[#c2620a]" aria-hidden="true" />
                    {c.inTransitTitle}
                  </div>
                  <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                    {formatVnd(inTransitVnd)}
                  </p>
                  <p className="mt-1 text-xs text-[#6b7a74] tabular-nums">
                    {c.inTransitSub(inTransitOrders.length)}
                  </p>
                </article>

                <article className={`${CARD_SURFACE} p-4`}>
                  <div className="flex items-center gap-2 text-xs font-semibold text-[#52635c]">
                    <CheckCircle2
                      className="size-4 text-[#0e7a5a]"
                      aria-hidden="true"
                    />
                    {c.resolvedTitle}
                  </div>
                  <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                    {c.resolvedValue(resolvedOrders.length)}
                  </p>
                  <p className="mt-1 text-xs text-[#6b7a74] tabular-nums">
                    {c.resolvedSub(
                      approvedOrders.length,
                      rejectedOrders.length,
                      formatVnd(resolvedExposureVnd),
                    )}
                  </p>
                </article>
              </>
            )}
          </section>

          {/* Open Exposure Split: Thu thừa vs Chưa nhận đủ (non-RM order-level) */}
          {!isRm && (
            <>
          <section
            aria-label={c.openSplitAria}
            className={`${CARD_SURFACE} space-y-3 p-4 sm:p-5`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-baseline gap-x-2.5 gap-y-1">
                <h3 className="text-base font-semibold text-[#12231d]">
                  {c.openWatchlistHeading(openOrders.length)}
                </h3>
                <span className="text-xs font-medium text-[#52635c] tabular-nums">
                  {c.totalChannelOpen(totalChannelOpenDiscrepancies)}
                </span>
              </div>
              <span className="text-xs text-[#6b7a74]">
                {c.openExcludesNote}
              </span>
            </div>

            <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
              <div
                className={`rounded-[0.75rem] border p-4 ${
                  overpaidOpenOrders.length > 0
                    ? 'border-[#f5bcbc] bg-[#fff2f2]'
                    : 'border-[#e3ede8] bg-[#f8fcfa]'
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#b42318]">
                    <CircleAlert className="size-4 shrink-0" aria-hidden="true" />
                    {c.overpaidCardTitle}
                  </span>
                  <Badge
                    variant="outline"
                    className="border-[#f2b8b5] bg-white text-[#b42318]"
                  >
                    {c.priority1Badge}
                  </Badge>
                </div>
                <p className="mt-2 text-2xl font-bold text-[#12231d] tabular-nums">
                  {formatVnd(overpaidOpenVnd)}
                </p>
                <p className="mt-1 text-xs text-[#52635c] tabular-nums">
                  {c.overpaidCardSub(overpaidOpenOrders.length)}
                </p>
              </div>

              <div className="rounded-[0.75rem] border border-[#f5deb8] bg-[#fffaf0] p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#9a4a0c]">
                    <TriangleAlert
                      className="size-4 shrink-0"
                      aria-hidden="true"
                    />
                    {c.underpaidCardTitle}
                  </span>
                  <Badge
                    variant="outline"
                    className="border-[#f3d19c] bg-white text-[#9a4a0c]"
                  >
                    {c.watchResolveBadge}
                  </Badge>
                </div>
                <p className="mt-2 text-2xl font-bold text-[#12231d] tabular-nums">
                  {formatVnd(underpaidOpenVnd)}
                </p>
                <p className="mt-1 text-xs text-[#52635c] tabular-nums">
                  {c.underpaidCardSub(underpaidOpenOrders.length)}
                </p>
              </div>
            </div>
          </section>

          {/* Table of Open Issues by Root Cause */}
          <section
            aria-label={c.rootCauseSectionAria}
            className={`${CARD_SURFACE} space-y-3 p-4 sm:p-5`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <FileText
                  className="size-4 shrink-0 text-[#0e7a5a]"
                  aria-hidden="true"
                />
                <h3 className="text-base font-semibold text-[#12231d]">
                  {c.rootCauseHeading}
                </h3>
              </div>
              <span className="text-xs text-[#6b7a74]">
                {c.overpaidFirstNote}
              </span>
            </div>

            {openIssuesByRootCause.length === 0 ? (
              <div className="flex items-center gap-2 rounded-lg border border-[#ccebd9] bg-[#f2fbf7] px-3.5 py-3 text-sm text-[#0a5a43]">
                <CircleCheck className="size-4 shrink-0" aria-hidden="true" />
                <span>{c.noOpenIssues}</span>
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead scope="col">{c.colRootCause}</TableHead>
                    <TableHead scope="col">{c.colCategory}</TableHead>
                    <TableHead scope="col" className="text-right">
                      {c.colOrders}
                    </TableHead>
                    <TableHead scope="col" className="text-right">
                      {c.colOverpaid}
                    </TableHead>
                    <TableHead scope="col" className="text-right">
                      {c.colUnderpaid}
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {openIssuesByRootCause.map((group) => (
                    <TableRow key={group.code}>
                      <TableCell className="whitespace-normal">
                        <span className="block font-medium text-[#12231d]">
                          {group.name}
                        </span>
                        <span className="font-mono text-xs text-[#6b7a74]">
                          {group.code}
                        </span>
                      </TableCell>
                      <TableCell>
                        {group.overpaidCount > 0 ? (
                          <span className="inline-flex items-center gap-1 rounded-full bg-[#feeceb] px-2.5 py-0.5 text-xs font-semibold text-[#b42318]">
                            <CircleAlert
                              className="size-3 shrink-0"
                              aria-hidden="true"
                            />
                            {c.pillOverpaid}
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 rounded-full bg-[#fff3e0] px-2.5 py-0.5 text-xs font-semibold text-[#9a4a0c]">
                            <TriangleAlert
                              className="size-3 shrink-0"
                              aria-hidden="true"
                            />
                            {c.pillUnderpaid}
                          </span>
                        )}
                      </TableCell>
                      <TableCell className="text-right font-semibold tabular-nums">
                        {intFormatter.format(group.count)}
                      </TableCell>
                      <TableCell className="text-right font-semibold text-[#b42318] tabular-nums">
                        {group.overpaidVnd > 0
                          ? formatVnd(group.overpaidVnd)
                          : '—'}
                      </TableCell>
                      <TableCell className="text-right font-semibold text-[#9a4a0c] tabular-nums">
                        {group.underpaidVnd > 0
                          ? formatVnd(group.underpaidVnd)
                          : '—'}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
                <TableFooter>
                  <TableRow>
                    <th
                      scope="row"
                      colSpan={2}
                      className="p-2 text-left font-semibold text-[#12231d]"
                    >
                      {c.footerWatchlistTotal}{' '}
                      <span className="text-xs font-normal text-[#52635c] tabular-nums">
                        {c.footerChannelOpen(totalChannelOpenDiscrepancies)}
                      </span>
                    </th>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {intFormatter.format(openOrders.length)}
                    </TableCell>
                    <TableCell className="text-right font-semibold text-[#b42318] tabular-nums">
                      {formatVnd(overpaidOpenVnd)}
                    </TableCell>
                    <TableCell className="text-right font-semibold text-[#9a4a0c] tabular-nums">
                      {formatVnd(underpaidOpenVnd)}
                    </TableCell>
                  </TableRow>
                </TableFooter>
              </Table>
            )}
          </section>
            </>
          )}

          {/* Simulated AI 3-Point Summary + AiBanner */}
          <section
            aria-label={c.aiSectionAria}
            className={`${CARD_SURFACE} space-y-3 p-4 sm:p-5`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Sparkles
                  className="size-4 shrink-0 text-[#0e7a5a]"
                  aria-hidden="true"
                />
                <h3 className="text-base font-semibold text-[#12231d]">
                  {c.aiHeading}
                </h3>
              </div>
              <Badge
                variant="outline"
                className="border-[#bfe3d4] bg-[#f2fbf7] font-semibold text-[#0a5a43]"
              >
                {c.simAiBadge}
              </Badge>
            </div>

            <AiBanner locale={locale} />

            {aiConsentOn ? (
              <ol className="list-decimal space-y-2 pl-5 text-sm leading-relaxed text-[#12231d]">
                {summaryPoints.map((point, index) => (
                  <li key={index}>{point}</li>
                ))}
              </ol>
            ) : (
              <Alert
                role="status"
                className="border-amber-300 bg-amber-50 px-3.5 py-2.5 text-amber-950"
              >
                <Lock className="text-amber-800" aria-hidden="true" />
                <AlertDescription className="flex flex-wrap items-center justify-between gap-2 text-sm font-medium text-amber-950">
                  <span>
                    {consentLoadFailed ? c.aiConsentFailed : c.aiConsentNeeded}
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
                </AlertDescription>
              </Alert>
            )}
          </section>

          {/* Dashboard Non-Revenue & Channel Reference Note */}
          <section
            aria-label={c.refNoteAria}
            className={`${CARD_SURFACE} flex flex-wrap items-center justify-between gap-2 bg-[#f8fcfa] px-4 py-3 text-xs text-[#52635c]`}
          >
            <span>
              {c.refOverviewPrefix}{' '}
              <strong className="text-[#12231d]">
                {c.refChannelsCount(dashboard.channels.length)}
              </strong>
              {c.refNonRevPrefix}{' '}
              <strong className="text-[#12231d] tabular-nums">
                {formatVnd(nonRevenueTotalVnd)}
              </strong>
              .
            </span>
            <span className="text-[#6b7a74]">{c.noBuyerPii}</span>
          </section>
        </>
      )}
    </div>
  )
}
