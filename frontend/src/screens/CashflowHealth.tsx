import { useEffect, useState } from 'react'
import {
  CircleAlert,
  CircleCheck,
  Clock,
  GitCompareArrows,
  Hourglass,
  RotateCcw,
  TrendingUp,
  type LucideIcon,
  Eye,
  EyeOff,
  Info,
  Lock,
  Send,
  ShieldCheck,
  Sparkles,
  TriangleAlert,
} from 'lucide-react'
import { ApiError } from '@/application/errors'
import { useConsentStorage, useRevenueRepository } from '@/di/context'
import type {
  Merchant,
  MerchantConsent,
  MerchantDashboard,
  OrderSummary,
} from '@/domain/types'
import {
  computeCashflowHealth,
  type HealthLevel,
} from '@/domain/cashflowHealth'
import { formatVnd } from '@/domain/rootCauses'
import { AiBanner } from '@/components/AiBanner'
import { DosaMascot, type DosaMood } from '@/components/DosaMascot'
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

const BRD_OVERPAID_FIXED_NOTE =
  'Shop đang có khoản thu thừa cần hoàn cho người mua. Đây là việc đối soát cần xử lý, tự nó không cho thấy shop mất khả năng thanh toán hay có nguy cơ phá sản.'

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

const LEVEL_META: Record<
  HealthLevel,
  { label: string; badgeClass: string; panelClass: string }
> = {
  stable: {
    label: 'Ổn định',
    badgeClass: 'bg-status-success-bg text-status-success-fg',
    panelClass: 'border-emerald-200 bg-[#f2fbf7]',
  },
  watch: {
    label: 'Cần theo dõi',
    badgeClass: 'bg-status-warning-bg text-status-warning-fg',
    panelClass: 'border-amber-200 bg-[#fffaf0]',
  },
  action: {
    label: 'Cần xử lý',
    badgeClass: 'bg-status-danger-bg text-status-danger-fg',
    panelClass: 'border-red-200 bg-[#fff3f3]',
  },
  insufficient: {
    label: 'Chưa đủ dữ liệu',
    badgeClass: 'bg-muted text-muted-foreground',
    panelClass: 'border-[#dce6e1] bg-[#f8fcfa]',
  },
}

const LEVEL_DOT: Record<HealthLevel, string> = {
  stable: 'bg-status-success-fg',
  watch: 'bg-amber-500',
  action: 'bg-status-danger-dot',
  insufficient: 'bg-muted-foreground',
}

export function HealthLevelBadge({ level }: { level: HealthLevel }) {
  const meta = LEVEL_META[level]
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold whitespace-nowrap ${meta.badgeClass}`}
    >
      <span className={`size-1.5 rounded-full ${LEVEL_DOT[level]}`} aria-hidden="true" />
      {meta.label}
    </span>
  )
}

const LEVEL_MOOD: Record<HealthLevel, DosaMood> = {
  stable: 'done',
  watch: 'analyze',
  action: 'warn',
  insufficient: 'think',
}

const LEVEL_ACCENT: Record<HealthLevel, string> = {
  stable: 'before:bg-status-success-fg',
  watch: 'before:bg-amber-400',
  action: 'before:bg-status-danger-dot',
  insufficient: 'before:bg-muted-foreground',
}

const ZONE_CLASS: Record<'stable' | 'watch' | 'action', string> = {
  stable: 'bg-brand-mint',
  watch: 'bg-amber-200',
  action: 'bg-red-200',
}

// Thanh ngưỡng: vùng màu theo ngưỡng đề xuất, chấm là giá trị hiện tại (ngoài thang thì kẹp ở mép).
function ThresholdMeter({
  value,
  min,
  max,
  zones,
  format,
}: {
  value: number
  min: number
  max: number
  zones: { to: number; tone: 'stable' | 'watch' | 'action' }[]
  format: (n: number) => string
}) {
  const span = max - min
  const at = (n: number) => Math.max(0, Math.min(1, (n - min) / span)) * 100
  let from = min
  return (
    <div aria-hidden="true">
      <div className="relative h-1.5">
        <div className="flex h-full gap-[2px] overflow-hidden rounded-full">
          {zones.map((zone) => {
            const width = ((zone.to - from) / span) * 100
            from = zone.to
            return <div key={zone.to} className={ZONE_CLASS[zone.tone]} style={{ width: `${width}%` }} />
          })}
        </div>
        <span
          className="absolute top-1/2 size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-card bg-brand-deep shadow"
          style={{ left: `${at(value)}%` }}
        />
      </div>
      <div className="relative mt-1.5 h-3 text-[10px] text-muted-foreground tabular-nums">
        {[min, ...zones.map((z) => z.to)].map((t, i, all) => (
          <span
            key={t}
            className={`absolute ${i === 0 ? '' : i === all.length - 1 ? '-translate-x-full' : '-translate-x-1/2'}`}
            style={{ left: `${at(t)}%` }}
          >
            {format(t)}
          </span>
        ))}
      </div>
    </div>
  )
}

function MetricCard({
  icon: Icon,
  code,
  title,
  value,
  level,
  tag,
  meter,
  rows,
  footnote,
}: {
  icon: LucideIcon
  code: string
  title: string
  value: string
  level?: HealthLevel
  tag?: React.ReactNode
  meter?: React.ReactNode
  rows: [label: string, value: string, emphasis?: boolean][]
  footnote: string
}) {
  return (
    <article className={`${CARD_SURFACE} flex flex-col gap-3 p-4`}>
      <div className="flex items-center gap-2.5">
        <span
          className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-status-success-bg text-brand"
          aria-hidden="true"
        >
          <Icon className="size-[18px]" strokeWidth={2} />
        </span>
        <div className="min-w-0">
          <h3 className="text-sm leading-tight font-semibold text-foreground">{title}</h3>
          <p className="text-[11px] text-muted-foreground">Chỉ số {code}</p>
        </div>
      </div>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-[26px] leading-none font-bold tracking-tight text-foreground tabular-nums">
          {value}
        </p>
        {level ? <HealthLevelBadge level={level} /> : tag}
      </div>
      {meter}
      <dl className="space-y-1.5 border-t border-dashed border-border pt-3 text-[12.5px]">
        {rows.map(([label, val, emphasis]) => (
          <div key={label} className="flex items-baseline justify-between gap-3">
            <dt className="text-muted-foreground">{label}</dt>
            <dd
              className={`text-right font-semibold tabular-nums ${emphasis ? 'text-status-danger-fg' : 'text-foreground'}`}
            >
              {val}
            </dd>
          </div>
        ))}
      </dl>
      <p className="mt-auto text-[11px] leading-snug text-muted-foreground">{footnote}</p>
    </article>
  )
}

function formatLocalTime(date: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())} ${pad(date.getDate())}/${pad(date.getMonth() + 1)}/${date.getFullYear()}`
}

export function CashflowHealth({
  merchant,
  onOpenConsent,
}: {
  merchant: Merchant
  onOpenConsent?: () => void
}) {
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

  const resolvedConsent = consentLoadFailed
    ? { vpbank_sharing: false, ai_explanation: false }
    : consentStorage.resolve(merchant.merchant_id, apiConsent)
  const vpbankConsentOn = resolvedConsent.vpbank_sharing
  const aiConsentOn = resolvedConsent.ai_explanation

  useEffect(() => {
    const controller = new AbortController()

    Promise.allSettled([
      revenueRepo.getDashboard(merchant.merchant_id, controller.signal),
      revenueRepo.getOrders(merchant.merchant_id, controller.signal),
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

        if (
          dashboardResult.status === 'fulfilled' &&
          ordersResult.status === 'fulfilled'
        ) {
          setDashboard(dashboardResult.value)
          setOrders(ordersResult.value)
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
              firstErr instanceof Error
                ? firstErr.message
                : 'Không thể tải dữ liệu sức khỏe dòng tiền.',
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
  }, [revenueRepo, merchant.merchant_id, retryCount])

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
  } = computeCashflowHealth(channels, orders)

  const aiSummaryBullets: string[] = [
    `Tình trạng chung: cửa hàng ${merchant.trade_name} xếp mức "${LEVEL_META[overallLevel].label}" trên ${intFormatter.format(totalOrders)} đơn đã đánh giá (đã khớp CS1 ${formatVnd(cs1MatchedVnd)} / tổng phải nhận ${formatVnd(totalRevenueVnd)}; CS2 đạt ${cs2Ratio !== null ? percentFormatter.format(cs2Ratio) : 'chưa đủ dữ liệu'}).`,
    `Lý do cần quan tâm: ${overallReason}. Ngoài ra có ${formatVnd(cs5InTransitVnd)} (${intFormatter.format(inTransitOrders.length)} đơn) đang về trong hạn quyết toán — đây không phải tiền mất.`,
    overpaidOrders.length > 0
      ? `Hành động trước tiên: xử lý hoàn trả ${formatVnd(overpaidVnd)} cho ${intFormatter.format(overpaidOrders.length)} đơn thu thừa của khách (ưu tiên #1), sau đó đối soát ${intFormatter.format(cs3bCount)} đơn sai lệch khác.`
      : cs3bCount > 0
        ? `Hành động trước tiên: rà soát ${intFormatter.format(cs3bCount)} đơn sai lệch khác (quá hạn mở ${formatVnd(overdueExposureVnd)}) để nâng tỷ lệ đối soát và chốt hồ sơ.`
        : 'Hành động trước tiên: tiếp tục theo dõi lịch quyết toán của các đơn đang về và duy trì quy trình đối soát định kỳ.',
  ]

  const handleRetry = () => {
    setLoading(true)
    setNotFound(false)
    setError(null)
    setRetryCount((n) => n + 1)
  }

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="flex items-center gap-2 text-xl font-bold tracking-tight text-ink">
            Sức khỏe Dòng tiền
            {!revenueRepo.isLiveMode() && (
              <Badge
                variant="outline"
                className="border-brand/30 bg-card text-brand-dark"
              >
                Mô phỏng
              </Badge>
            )}
          </h2>
          <p className="mt-0.5 text-sm text-ink-muted">
            Đánh giá dòng tiền đã đối soát cho {merchant.trade_name} (
            <span className="font-mono">{merchant.merchant_id}</span>)
          </p>
        </div>
        <MockNotice />
      </div>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tính chỉ số sức khỏe dòng tiền cho {merchant.merchant_id}...
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {revenueRepo.isLiveMode()
              ? 'Chưa có dữ liệu sức khỏe dòng tiền cho cửa hàng này.'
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
              onClick={handleRetry}
            >
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && (!dashboard || totalOrders === 0) && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            Chưa có đơn hàng nào cho cửa hàng này để đánh giá sức khỏe dòng
            tiền.
          </CardContent>
        </Card>
      )}

      {!loading && !notFound && !error && dashboard && totalOrders > 0 && (
        <>
          {/* Xếp hạng chung */}
          <section
            aria-label="Xếp hạng sức khỏe dòng tiền chung"
            className={`${CARD_SURFACE} relative flex flex-col gap-4 overflow-hidden p-4 pl-5 before:absolute before:inset-y-0 before:left-0 before:w-1 sm:flex-row sm:items-start sm:p-5 sm:pl-6 ${LEVEL_ACCENT[overallLevel]}`}
          >
            <div className="flex min-w-0 flex-1 gap-3.5">
              <DosaMascot mood={LEVEL_MOOD[overallLevel]} className="hidden aspect-[166/92] w-[84px] sm:inline-block" />
              <div className="min-w-0 flex-1">
                <p className="text-[11px] font-semibold tracking-wide text-muted-foreground uppercase">
                  Xếp hạng chung
                </p>
                <p className="mt-1 flex flex-wrap items-center gap-x-2.5 gap-y-1">
                  <HealthLevelBadge level={overallLevel} />
                  <span className="text-sm text-muted-foreground tabular-nums">
                    trên {intFormatter.format(totalOrders)} đơn · lấy mức xấu nhất của 3 chỉ số
                    chính
                  </span>
                </p>
                <ul className="mt-2.5 space-y-1 text-sm text-foreground">
                  {overallReason
                    .split(';')
                    .map((part) => part.trim())
                    .filter(Boolean)
                    .map((part) => (
                      <li key={part} className="flex gap-2">
                        <span
                          className="mt-[7px] size-1.5 shrink-0 rounded-full bg-brand"
                          aria-hidden="true"
                        />
                        <span>{part}</span>
                      </li>
                    ))}
                </ul>
                <p className="mt-2.5 flex items-center gap-1.5 text-xs text-muted-foreground">
                  <Info className="size-3.5 shrink-0" aria-hidden="true" />
                  Ngưỡng là tham số đề xuất, chờ VPBank xác nhận. Không phải điểm tín dụng.
                </p>
              </div>
            </div>
            <Button
              type="button"
              aria-expanded={showPreview}
              aria-controls={showPreview ? 'vpbank-summary-preview' : undefined}
              onClick={() =>
                setPreviewMerchantId((prev) =>
                  prev === merchant.merchant_id ? null : merchant.merchant_id,
                )
              }
              className="shrink-0 rounded-full bg-brand px-4 text-white hover:bg-brand-dark"
            >
              {showPreview ? (
                <EyeOff className="size-4" aria-hidden="true" />
              ) : (
                <Eye className="size-4" aria-hidden="true" />
              )}
              Xem trước bản gửi VPBank
            </Button>
          </section>

          {overpaidOrders.length > 0 && (
            <Alert role="note" className="border-red-200 bg-status-danger-bg text-red-950">
              <CircleAlert className="text-status-danger-fg" aria-hidden="true" />
              <AlertDescription className="text-sm text-red-950">
                <p>
                  <span className="font-semibold">Ưu tiên #1 · Có khoản thu thừa:</span>{' '}
                  {BRD_OVERPAID_FIXED_NOTE}
                </p>
              </AlertDescription>
            </Alert>
          )}

          <section
            aria-label="Các chỉ số sức khỏe dòng tiền"
            className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4"
          >
            <MetricCard
              icon={TrendingUp}
              code="CS2"
              title="Thực thu so với kỳ vọng"
              value={cs2Ratio !== null ? percentFormatter.format(cs2Ratio) : 'Chưa đủ dữ liệu'}
              level={cs2Level}
              meter={
                cs2Ratio !== null ? (
                  <ThresholdMeter
                    value={cs2Ratio}
                    min={0.9}
                    max={1}
                    zones={[
                      { to: 0.95, tone: 'action' },
                      { to: 0.98, tone: 'watch' },
                      { to: 1, tone: 'stable' },
                    ]}
                    format={(n) => `${Math.round(n * 100)}%`}
                  />
                ) : null
              }
              rows={[
                ['Kỳ vọng đến hạn', formatVnd(cs2ExpectedVnd)],
                ['Quá hạn chưa về', formatVnd(overdueExposureVnd), overdueExposureVnd > 0],
              ]}
              footnote="Ổn định từ 98% · dưới 95% là cần xử lý. Không tính tiền đang về trong hạn."
            />
            <MetricCard
              icon={RotateCcw}
              code="CS3a"
              title="Tiền thu thừa của khách"
              value={cs3aRatio !== null ? percentFormatter.format(cs3aRatio) : 'Chưa đủ dữ liệu'}
              level={cs3aLevel}
              rows={[
                ['Số đơn thu thừa', `${intFormatter.format(overpaidOrders.length)} / ${intFormatter.format(totalOrders)}`],
                ['Cần hoàn khách', formatVnd(overpaidVnd), overpaidVnd > 0],
              ]}
              footnote="Ổn định khi bằng 0%. Có bất kỳ khoản nào là ưu tiên #1."
            />
            <MetricCard
              icon={GitCompareArrows}
              code="CS3b"
              title="Đơn sai lệch khác"
              value={cs3bRatio !== null ? percentFormatter.format(cs3bRatio) : 'Chưa đủ dữ liệu'}
              level={cs3bLevel}
              meter={
                cs3bRatio !== null ? (
                  <ThresholdMeter
                    value={cs3bRatio}
                    min={0}
                    max={0.1}
                    zones={[
                      { to: 0.02, tone: 'stable' },
                      { to: 0.05, tone: 'watch' },
                      { to: 0.1, tone: 'action' },
                    ]}
                    format={(n) => (n >= 0.1 ? '10%+' : `${Math.round(n * 100)}%`)}
                  />
                ) : null
              }
              rows={[
                ['Số đơn sai lệch', `${intFormatter.format(cs3bCount)} / ${intFormatter.format(totalOrders)}`],
                ['Giá trị sai lệch', formatVnd(cs3bExposureVnd), cs3bExposureVnd > 0],
              ]}
              footnote="Ổn định đến 2% · trên 5% là cần xử lý. Không gồm đơn thu thừa."
            />
            <MetricCard
              icon={Hourglass}
              code="CS5"
              title="Tiền đang về trong hạn"
              value={formatVnd(cs5InTransitVnd)}
              tag={
                <span className="inline-flex items-center gap-1 rounded-full bg-status-info-bg px-2.5 py-1 text-xs font-semibold whitespace-nowrap text-status-info-fg">
                  <Clock className="size-3" aria-hidden="true" />
                  Chỉ để theo dõi
                </span>
              }
              rows={[
                ['Số đơn đang về', intFormatter.format(inTransitOrders.length)],
                ['Đã khớp (CS1)', formatVnd(cs1MatchedVnd)],
                [
                  'Kênh lớn nhất (CS4)',
                  `${topChannelCode} ${percentFormatter.format(topChannelShare)}${codChannelShare !== null ? ` · COD ${percentFormatter.format(codChannelShare)}` : ''}`,
                ],
              ]}
              footnote="Tiền còn trong hạn quyết toán: không phải tiền mất, không tính là quá hạn."
            />
          </section>

          {/* Preview Panel: Bản tóm tắt gửi VPBank (F-14) */}
          {showPreview && (
            <section
              id="vpbank-summary-preview"
              aria-label="Xem trước bản tóm tắt gửi VPBank"
              className={`${CARD_SURFACE} space-y-4 border-2 border-[#0e7a5a]/30 p-4 sm:p-5`}
            >
              <div className="flex flex-wrap items-start justify-between gap-2 border-b border-[#e3ede8] pb-3">
                <div>
                  <p className="text-xs font-semibold tracking-wide text-[#0e7a5a] uppercase">
                    Bản tóm tắt gửi VPBank (Xem trước · Mô phỏng)
                  </p>
                  <h3 className="mt-0.5 text-base font-bold text-[#12231d]">
                    {merchant.trade_name} ({merchant.merchant_id})
                  </h3>
                  {/* shortcut: evaluation date hard-coded for the mock, use the data cut-off from the API later */}
                  <p className="mt-0.5 text-xs text-[#6b7a74]">
                    Kỳ báo cáo: Toàn bộ đến 02/12/2026 · Ngày đánh giá:
                    12/12/2026 · Số đơn đánh giá:{' '}
                    <span className="tabular-nums">
                      {intFormatter.format(totalOrders)}
                    </span>
                  </p>
                </div>
                <HealthLevelBadge level={overallLevel} />
              </div>

              {/* Financial Overview in Preview */}
              <dl className="grid grid-cols-2 gap-3 lg:grid-cols-4">
                <div className="rounded-lg border border-[#e3ede8] bg-[#f8fcfa] p-3">
                  <dt className="text-xs text-[#52635c]">Tổng phải nhận</dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(totalRevenueVnd)}
                  </dd>
                </div>
                <div className="rounded-lg border border-[#e3ede8] bg-[#f2fbf7] p-3">
                  <dt className="text-xs text-[#0a5a43]">Đã khớp (CS1)</dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(cs1MatchedVnd)}
                  </dd>
                </div>
                <div className="rounded-lg border border-[#e3ede8] bg-[#fff5f5] p-3">
                  <dt className="text-xs text-[#9a4a0c]">
                    Sai lệch dương / Quá hạn
                  </dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(overdueExposureVnd)}
                  </dd>
                </div>
                <div className="rounded-lg border border-[#e3ede8] bg-[#fffaf0] p-3">
                  <dt className="text-xs text-[#9a4a0c]">Đang về (CS5)</dt>
                  <dd className="mt-1 text-base font-bold text-[#12231d] tabular-nums">
                    {formatVnd(cs5InTransitVnd)}
                  </dd>
                </div>
              </dl>

              {/* CS1-CS5 Table inside Preview */}
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead scope="col">Chỉ số</TableHead>
                    <TableHead scope="col" className="text-right">
                      Giá trị
                    </TableHead>
                    <TableHead scope="col">Đánh giá</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      CS1 · Quy mô doanh thu đã khớp
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {formatVnd(cs1MatchedVnd)}
                    </TableCell>
                    <TableCell className="text-xs text-[#6b7a74]">
                      Chỉ hiển thị
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      CS2 · Tỷ lệ thực thu / kỳ vọng
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {cs2Ratio !== null
                        ? `${percentFormatter.format(cs2Ratio)} (quá hạn ${formatVnd(overdueExposureVnd)})`
                        : '—'}
                    </TableCell>
                    <TableCell>
                      <HealthLevelBadge level={cs2Level} />
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      CS3a (R2) · Đơn thu thừa của khách
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {cs3aRatio !== null
                        ? `${percentFormatter.format(cs3aRatio)} (${formatVnd(overpaidVnd)})`
                        : '—'}
                    </TableCell>
                    <TableCell>
                      <HealthLevelBadge level={cs3aLevel} />
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      CS3b (R3) · Đơn sai lệch khác
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {cs3bRatio !== null
                        ? `${percentFormatter.format(cs3bRatio)} (${intFormatter.format(cs3bCount)} đơn)`
                        : '—'}
                    </TableCell>
                    <TableCell>
                      <HealthLevelBadge level={cs3bLevel} />
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      CS4 · Tỷ trọng kênh lớn nhất ({topChannelCode})
                      {codChannelShare !== null ? ' & COD' : ''}
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {percentFormatter.format(topChannelShare)}
                      {codChannelShare !== null
                        ? ` · COD ${percentFormatter.format(codChannelShare)}`
                        : ''}
                    </TableCell>
                    <TableCell className="text-xs text-[#6b7a74]">
                      Chỉ hiển thị, không loại trừ shop
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="whitespace-normal">
                      CS5 · Tiền đang về trong hạn
                    </TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">
                      {formatVnd(cs5InTransitVnd)}
                    </TableCell>
                    <TableCell className="text-xs text-[#6b7a74]">
                      Chỉ hiển thị
                    </TableCell>
                  </TableRow>
                </TableBody>
              </Table>

              <p className="text-xs text-[#455650]">
                <strong className="font-semibold text-[#12231d]">
                  Vấn đề còn tồn trong danh sách theo dõi:
                </strong>{' '}
                {intFormatter.format(openIssueCount)} đơn chưa đóng hồ sơ · Tổng
                sai lệch mở theo kênh:{' '}
                <span className="tabular-nums">
                  {intFormatter.format(totalOpenDiscrepancies)}
                </span>{' '}
                đơn.{' '}
                <strong className="font-semibold text-[#12231d]">
                  Dữ liệu còn thiếu:
                </strong>{' '}
                không có giá vốn, chi phí vận hành và dư nợ; không tính điểm tín
                dụng hay đề xuất hạn mức vay.
              </p>

              {overpaidOrders.length > 0 && (
                <div className="rounded-lg border border-red-200 bg-[#fff5f5] px-3.5 py-2.5 text-xs text-red-950">
                  <strong className="font-semibold">
                    Ghi chú cố định (R2 &gt; 0):
                  </strong>{' '}
                  {BRD_OVERPAID_FIXED_NOTE}
                </div>
              )}

              {/* Simulated AI 3-point summary inside preview */}
              <div className="space-y-2.5 rounded-[12px] border border-[#dceae3] bg-[#f8fcfa] p-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#12231d]">
                    <Sparkles
                      className="size-4 text-[#0e7a5a]"
                      aria-hidden="true"
                    />
                    Tóm tắt 3 ý cho bản gửi VPBank
                  </span>
                  <Badge
                    variant="outline"
                    className="border-[#bfe3d4] bg-white text-[#0a5a43]"
                  >
                    Mô phỏng AI
                  </Badge>
                </div>
                <AiBanner />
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
                        ? 'Không thể xác minh đồng ý AI từ hệ thống — tóm tắt AI tạm ẩn.'
                        : 'Cần bật đồng ý "Cho phép AI tóm tắt giải thích" trong Hồ sơ & chứng từ để hiển thị tóm tắt AI.'}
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
                  </div>
                )}
              </div>

              {/* Privacy & Scope Exclusion */}
              <p className="text-xs text-[#6b7a74]">
                <strong className="font-semibold text-[#12231d]">
                  Không có trong báo cáo:
                </strong>{' '}
                thông tin cá nhân người mua, danh sách giao dịch chi tiết, điểm
                tín dụng, đề xuất số tiền vay, hay kết luận do AI tự suy diễn.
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
                    Bản ghi đồng ý chia sẻ VPBank:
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
                        Đang bật
                      </>
                    ) : (
                      <>
                        <TriangleAlert className="size-3.5" aria-hidden="true" />
                        Đang tắt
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
                    Gửi (mô phỏng)
                  </Button>

                  {!vpbankConsentOn && (
                    <span
                      id="vpbank-consent-off-reason"
                      className="inline-flex items-center gap-1.5 rounded-full border border-amber-300 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-950"
                    >
                      <Lock className="size-3.5 shrink-0" aria-hidden="true" />
                      Bật đồng ý ở mục Hồ sơ &amp; chứng từ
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
                      Đã gửi bản tóm tắt (mô phỏng) cho VPBank lúc{' '}
                      <span className="font-mono font-semibold">
                        {simulatedSentAt}
                      </span>
                      . Đây là thao tác mô phỏng — chưa kết nối cổng ngân hàng
                      thật.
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
