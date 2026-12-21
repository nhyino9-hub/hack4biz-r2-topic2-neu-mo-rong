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
import { ApiError } from '@/application/errors'
import { useConsentStorage, useRevenueRepository } from '@/di/context'
import type {
  ActorRole,
  Merchant,
  MerchantConsent,
  MerchantDashboard,
  OrderSummary,
} from '@/domain/types'
import { formatIsoDateToVn } from '@/domain/approval'
import { summarizePeriodOpenIssues } from '@/domain/periodReport'
import { formatVnd } from '@/domain/rootCauses'
import { AiBanner } from '@/components/AiBanner'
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

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

type PeriodKey = '2026-09' | '2026-10' | '2026-11' | 'all'

function buildPeriodOptions(asOfDate: string): readonly {
  value: PeriodKey
  label: string
  disabled?: boolean
}[] {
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

export function PeriodReport({
  merchant,
  actorRole = 'merchant_owner',
  asOfDate = '2026-12-02',
  onOpenConsent,
}: {
  merchant: Merchant
  actorRole?: ActorRole
  asOfDate?: string
  onOpenConsent?: () => void
}) {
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
              firstErr instanceof Error
                ? firstErr.message
                : 'Không thể tải dữ liệu báo cáo đối soát theo kỳ.',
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

  const periodOptions = buildPeriodOptions(asOfDate)
  const periodLabel =
    periodOptions.find((opt) => opt.value === period)?.label ??
    `Toàn bộ đến ${formatIsoDateToVn(asOfDate)}`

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
  const matchedVnd = Math.round(
    channels.reduce((sum, ch) => sum + ch.gross_vnd * ch.match_rate, 0),
  )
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
  } = summarizePeriodOpenIssues(orders)

  const topOpenCause = openIssuesByRootCause[0] ?? null

  const nonRevenueTotalVnd = dashboard
    ? dashboard.non_revenue_credits.reduce((sum, c) => sum + c.amount_vnd, 0)
    : 0

  // Template-driven 3-point simulated AI summary built strictly from computed numbers
  const summaryPoints: string[] = isRm
    ? [
        `Tổng quan kỳ (${periodLabel}, góc nhìn tổng hợp RM): ghi nhận ${intFormatter.format(totalOrders)} đơn hàng với tổng phải nhận ${formatVnd(totalRevenueVnd)}; đã khớp ${formatVnd(matchedVnd)} (${percentFormatter.format(matchedRate)}).`,
        totalChannelOpenDiscrepancies === 0
          ? 'Vấn đề còn tồn (tổng hợp kênh): hiện ghi nhận 0 đơn sai lệch mở trên các kênh.'
          : `Vấn đề còn tồn (tổng hợp kênh): hiện có ${intFormatter.format(totalChannelOpenDiscrepancies)} đơn sai lệch mở với sai lệch ròng ${formatVnd(totalChannelOpenExposureVnd)} (chi tiết từng đơn được ẩn theo quyền hạn RM).`,
        'Phạm vi RM: chỉ xem báo cáo tổng hợp đã đối soát khi cửa hàng bật vpbank_sharing; mọi xử lý hoàn tiền/khiếu nại do chủ cửa hàng phê duyệt.',
      ]
    : [
        `Tổng quan kỳ (${periodLabel}): ghi nhận ${intFormatter.format(totalOrders)} đơn hàng với tổng phải nhận ${formatVnd(totalRevenueVnd)}; đã khớp ${formatVnd(matchedVnd)} (${percentFormatter.format(matchedRate)}), ${intFormatter.format(inTransitOrders.length)} đơn đang về trong hạn (${formatVnd(inTransitVnd)}, không phải tiền mất) và ${intFormatter.format(resolvedOrders.length)} đơn sai lệch đã xử lý (${intFormatter.format(approvedOrders.length)} đã duyệt, ${intFormatter.format(rejectedOrders.length)} từ chối).`,
        openOrders.length === 0
          ? 'Vấn đề còn tồn: không còn đơn sai lệch nào đang mở trong danh sách theo dõi.'
          : `Vấn đề còn tồn: còn ${intFormatter.format(openOrders.length)} đơn sai lệch đang mở (tổng giá trị tuyệt đối ${formatVnd(totalOpenAbsVnd)}), trong đó có ${intFormatter.format(overpaidOpenOrders.length)} đơn thu thừa của khách (${formatVnd(overpaidOpenVnd)}) và ${intFormatter.format(underpaidOpenOrders.length)} đơn chưa nhận đủ (${formatVnd(underpaidOpenVnd)}). Nhóm nổi bật nhất: "${topOpenCause?.name ?? ''}" (${formatVnd(topOpenCause?.absExposureVnd ?? 0)}).`,
        overpaidOpenOrders.length > 0
          ? `Ưu tiên xử lý: ưu tiên #1 là hoàn trả ${formatVnd(overpaidOpenVnd)} tiền thu thừa cho khách (${intFormatter.format(overpaidOpenOrders.length)} đơn) theo quy trình phê duyệt; sau đó xử lý các khoản chưa nhận đủ và giữ nguyên theo dõi với ${intFormatter.format(inTransitOrders.length)} đơn đang về.`
          : underpaidOpenOrders.length > 0
            ? `Ưu tiên xử lý: tập trung rà soát bằng chứng nhóm "${topOpenCause?.name ?? ''}" (${formatVnd(topOpenCause?.absExposureVnd ?? 0)}) để trình duyệt theo cấp; không mở khiếu nại với các đơn đang trong hạn quyết toán (IN_TRANSIT).`
            : 'Ưu tiên xử lý: tiếp tục theo dõi lịch tiền về cho các đơn đang trong hạn quyết toán (IN_TRANSIT) và lưu trữ báo cáo kỳ này.',
      ]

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
          DOSANA · Báo cáo đối soát theo kỳ (Dữ liệu mock)
        </p>
        <h2 className="mt-1 text-xl font-bold text-[#12231d]">
          {merchant.trade_name} ({merchant.merchant_id}) — {periodLabel}
        </h2>
      </div>

      {/* Screen header + toolbar (interactive controls hidden on print) */}
      <div className="flex flex-wrap items-start justify-between gap-3 print:hidden">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-[#12231d]">
            Báo cáo đối soát theo kỳ
          </h2>
          <p className="mt-0.5 text-sm text-[#6b7a74]">
            Tổng hợp số liệu theo luật đối soát cho {merchant.trade_name} (
            <span className="font-mono">{merchant.merchant_id}</span>)
          </p>
          <div className="mt-1">
            <MockNotice />
          </div>
        </div>

        <div className="flex flex-wrap items-end gap-2.5">
          <div className="space-y-1">
            <Label
              htmlFor="report-period-select"
              className="text-xs font-semibold text-[#455650]"
            >
              Kỳ báo cáo
            </Label>
            <Select
              value={period}
              onValueChange={(val) => setPeriod(val as PeriodKey)}
            >
              <SelectTrigger
                id="report-period-select"
                className="h-9 min-w-[210px] rounded-full border-[#cfe0d8] bg-white px-3.5 text-[#12231d]"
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
            In / Lưu PDF
          </Button>
        </div>
      </div>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tổng hợp báo cáo đối soát theo kỳ cho {merchant.merchant_id}...
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {revenueRepo.isLiveMode()
              ? 'Chưa có dữ liệu báo cáo cho cửa hàng này.'
              : 'Chưa có dữ liệu mock cho cửa hàng này'}
          </CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{error}</span>
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="print:hidden"
              onClick={handleRetry}
            >
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing) && (
        <Alert className="border-status-warning-fg/30 bg-status-warning-bg text-status-warning-fg">
          <Lock className="size-4 shrink-0" aria-hidden="true" />
          <AlertDescription className="text-sm font-medium">
            Chặn truy cập (Fail-closed): Cửa hàng {merchant.trade_name} chưa bật quyền chia sẻ dòng tiền VPBank (vpbank_sharing).
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && !(isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing)) && (!dashboard || totalOrders === 0) && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            Cửa hàng này chưa có đơn hàng nào để lập báo cáo đối soát.
          </CardContent>
        </Card>
      )}

      {!loading && !notFound && !error && !(isRm && (rmConsentDenied || !resolvedConsent.vpbank_sharing)) && dashboard && totalOrders > 0 && (
        <>
          {/* KPI Summary Grid */}
          <section
            aria-label="Chỉ số tổng hợp trong kỳ"
            className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4"
          >
            <article className={`${CARD_SURFACE} p-4`}>
              <div className="flex items-center gap-2 text-xs font-semibold text-[#52635c]">
                <Wallet className="size-4 text-[#0e7a5a]" aria-hidden="true" />
                Tổng phải nhận
              </div>
              <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                {formatVnd(totalRevenueVnd)}
              </p>
              <p className="mt-1 text-xs text-[#6b7a74] tabular-nums">
                {intFormatter.format(totalOrders)} đơn trong kỳ {periodLabel}
              </p>
            </article>

            <article className={`${CARD_SURFACE} bg-[#f2fbf7] p-4`}>
              <div className="flex items-center gap-2 text-xs font-semibold text-[#0a5a43]">
                <CircleCheck
                  className="size-4 text-[#0e7a5a]"
                  aria-hidden="true"
                />
                Đã khớp
              </div>
              <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                {formatVnd(matchedVnd)}
              </p>
              <p className="mt-1 text-xs text-[#52635c] tabular-nums">
                {percentFormatter.format(matchedRate)} tổng phải nhận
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
                    Sai lệch mở (tổng hợp kênh)
                  </div>
                  <p className="mt-1.5 text-xl font-bold text-ink tabular-nums">
                    {formatVnd(totalChannelOpenExposureVnd)}
                  </p>
                  <p className="mt-1 text-xs text-ink-muted tabular-nums">
                    {intFormatter.format(totalChannelOpenDiscrepancies)} đơn lệch mở theo kênh
                  </p>
                </article>

                <article className={`${CARD_SURFACE} p-4`}>
                  <div className="flex items-center gap-2 text-xs font-semibold text-ink-secondary">
                    <FileText
                      className="size-4 text-brand"
                      aria-hidden="true"
                    />
                    Phạm vi RM
                  </div>
                  <p className="mt-1.5 text-base font-bold text-ink">
                    Chỉ số tổng hợp
                  </p>
                  <p className="mt-1 text-xs text-ink-muted">
                    Chi tiết cấp đơn &amp; phân tách thu thừa/đang về dành cho cửa hàng
                  </p>
                </article>
              </>
            ) : (
              <>
                <article className={`${CARD_SURFACE} bg-[#fff8ef] p-4`}>
                  <div className="flex items-center gap-2 text-xs font-semibold text-[#9a4a0c]">
                    <Clock className="size-4 text-[#c2620a]" aria-hidden="true" />
                    Đang về (trong hạn)
                  </div>
                  <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                    {formatVnd(inTransitVnd)}
                  </p>
                  <p className="mt-1 text-xs text-[#6b7a74] tabular-nums">
                    {intFormatter.format(inTransitOrders.length)} đơn IN_TRANSIT ·
                    không phải tiền mất
                  </p>
                </article>

                <article className={`${CARD_SURFACE} p-4`}>
                  <div className="flex items-center gap-2 text-xs font-semibold text-[#52635c]">
                    <CheckCircle2
                      className="size-4 text-[#0e7a5a]"
                      aria-hidden="true"
                    />
                    Đã xử lý (Duyệt / Từ chối)
                  </div>
                  <p className="mt-1.5 text-xl font-bold text-[#12231d] tabular-nums">
                    {intFormatter.format(resolvedOrders.length)} đơn
                  </p>
                  <p className="mt-1 text-xs text-[#6b7a74] tabular-nums">
                    {intFormatter.format(approvedOrders.length)} đã duyệt ·{' '}
                    {intFormatter.format(rejectedOrders.length)} từ chối (
                    {formatVnd(resolvedExposureVnd)})
                  </p>
                </article>
              </>
            )}
          </section>

          {/* Open Exposure Split: Thu thừa vs Chưa nhận đủ (non-RM order-level) */}
          {!isRm && (
            <>
          <section
            aria-label="Phân tách sai lệch còn tồn"
            className={`${CARD_SURFACE} space-y-3 p-4 sm:p-5`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-baseline gap-x-2.5 gap-y-1">
                <h3 className="text-base font-semibold text-[#12231d]">
                  Còn tồn cần xử lý trong danh sách theo dõi (
                  {intFormatter.format(openOrders.length)} đơn)
                </h3>
                <span className="text-xs font-medium text-[#52635c] tabular-nums">
                  Tổng sai lệch mở theo kênh:{' '}
                  {intFormatter.format(totalChannelOpenDiscrepancies)} đơn
                </span>
              </div>
              <span className="text-xs text-[#6b7a74]">
                Loại trừ đơn đã duyệt, đã từ chối và đơn đang về trong hạn
              </span>
            </div>

            <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
              <div
                className={`rounded-[12px] border p-4 ${
                  overpaidOpenOrders.length > 0
                    ? 'border-[#f5bcbc] bg-[#fff2f2]'
                    : 'border-[#e3ede8] bg-[#f8fcfa]'
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#b42318]">
                    <CircleAlert className="size-4 shrink-0" aria-hidden="true" />
                    Thu thừa của khách (Hoàn khách)
                  </span>
                  <Badge
                    variant="outline"
                    className="border-[#f2b8b5] bg-white text-[#b42318]"
                  >
                    Ưu tiên #1
                  </Badge>
                </div>
                <p className="mt-2 text-2xl font-bold text-[#12231d] tabular-nums">
                  {formatVnd(overpaidOpenVnd)}
                </p>
                <p className="mt-1 text-xs text-[#52635c] tabular-nums">
                  {intFormatter.format(overpaidOpenOrders.length)} đơn có sai
                  lệch âm (tiền thu thừa của người mua)
                </p>
              </div>

              <div className="rounded-[12px] border border-[#f5deb8] bg-[#fffaf0] p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#9a4a0c]">
                    <TriangleAlert
                      className="size-4 shrink-0"
                      aria-hidden="true"
                    />
                    Chưa nhận đủ (Cần truy thu / đối soát)
                  </span>
                  <Badge
                    variant="outline"
                    className="border-[#f3d19c] bg-white text-[#9a4a0c]"
                  >
                    Theo dõi &amp; xử lý
                  </Badge>
                </div>
                <p className="mt-2 text-2xl font-bold text-[#12231d] tabular-nums">
                  {formatVnd(underpaidOpenVnd)}
                </p>
                <p className="mt-1 text-xs text-[#52635c] tabular-nums">
                  {intFormatter.format(underpaidOpenOrders.length)} đơn có sai
                  lệch dương chưa đóng hồ sơ
                </p>
              </div>
            </div>
          </section>

          {/* Table of Open Issues by Root Cause */}
          <section
            aria-label="Bảng vấn đề còn tồn theo nguyên nhân"
            className={`${CARD_SURFACE} space-y-3 p-4 sm:p-5`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <FileText
                  className="size-4 shrink-0 text-[#0e7a5a]"
                  aria-hidden="true"
                />
                <h3 className="text-base font-semibold text-[#12231d]">
                  Vấn đề còn tồn theo nguyên nhân
                </h3>
              </div>
              <span className="text-xs text-[#6b7a74]">
                Thu thừa luôn xếp đầu danh sách
              </span>
            </div>

            {openIssuesByRootCause.length === 0 ? (
              <div className="flex items-center gap-2 rounded-lg border border-[#ccebd9] bg-[#f2fbf7] px-3.5 py-3 text-sm text-[#0a5a43]">
                <CircleCheck className="size-4 shrink-0" aria-hidden="true" />
                <span>Không còn vấn đề sai lệch nào đang mở trong kỳ này.</span>
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead scope="col">Nguyên nhân</TableHead>
                    <TableHead scope="col">Phân loại</TableHead>
                    <TableHead scope="col" className="text-right">
                      Số đơn
                    </TableHead>
                    <TableHead scope="col" className="text-right">
                      Thu thừa
                    </TableHead>
                    <TableHead scope="col" className="text-right">
                      Chưa nhận đủ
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
                            Thu thừa · Ưu tiên #1
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 rounded-full bg-[#fff3e0] px-2.5 py-0.5 text-xs font-semibold text-[#9a4a0c]">
                            <TriangleAlert
                              className="size-3 shrink-0"
                              aria-hidden="true"
                            />
                            Chưa nhận đủ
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
                      Tổng vấn đề còn tồn trong danh sách theo dõi{' '}
                      <span className="text-xs font-normal text-[#52635c] tabular-nums">
                        · Tổng sai lệch mở theo kênh:{' '}
                        {intFormatter.format(totalChannelOpenDiscrepancies)} đơn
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
            aria-label="Tóm tắt 3 ý mô phỏng AI"
            className={`${CARD_SURFACE} space-y-3 p-4 sm:p-5`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Sparkles
                  className="size-4 shrink-0 text-[#0e7a5a]"
                  aria-hidden="true"
                />
                <h3 className="text-base font-semibold text-[#12231d]">
                  Tóm tắt 3 ý
                </h3>
              </div>
              <Badge
                variant="outline"
                className="border-[#bfe3d4] bg-[#f2fbf7] font-semibold text-[#0a5a43]"
              >
                Mô phỏng AI
              </Badge>
            </div>

            <AiBanner />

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
                    {consentLoadFailed
                      ? 'Không thể xác minh trạng thái đồng ý từ hệ thống — tóm tắt AI tạm khóa.'
                      : 'Cần bật đồng ý "Cho phép AI tóm tắt giải thích" trong Hồ sơ & chứng từ để xem tóm tắt AI.'}
                  </span>
                  {onOpenConsent && (
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={onOpenConsent}
                      className="h-7 border-amber-400 bg-white text-xs text-amber-950 hover:bg-amber-100"
                    >
                      Mở Hồ sơ &amp; chứng từ
                    </Button>
                  )}
                </AlertDescription>
              </Alert>
            )}
          </section>

          {/* Dashboard Non-Revenue & Channel Reference Note */}
          <section
            aria-label="Ghi chú đối chiếu từ tổng quan"
            className={`${CARD_SURFACE} flex flex-wrap items-center justify-between gap-2 bg-[#f8fcfa] px-4 py-3 text-xs text-[#52635c]`}
          >
            <span>
              Đối chiếu tổng quan cửa hàng:{' '}
              <strong className="text-[#12231d]">
                {intFormatter.format(dashboard.channels.length)} kênh bán
              </strong>
              . Khoản báo có phi doanh thu toàn kỳ (tách riêng, không cộng vào
              tổng phải nhận):{' '}
              <strong className="text-[#12231d] tabular-nums">
                {formatVnd(nonRevenueTotalVnd)}
              </strong>
              .
            </span>
            <span className="text-[#6b7a74]">
              Không hiển thị thông tin cá nhân người mua
            </span>
          </section>
        </>
      )}
    </div>
  )
}
