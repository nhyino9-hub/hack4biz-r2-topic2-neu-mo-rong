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
import {
  ApiError,
  getConsent,
  getDashboard,
  getOrders,
  type Merchant,
  type MerchantConsent,
  type MerchantDashboard,
  type OrderSummary,
} from '../apiClient.ts'
import { consentStorageKey, resolveConsent } from '../consent.ts'
import { formatVnd } from '../rootCauses.ts'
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

const CARD_SURFACE =
  'rounded-[16px] border border-[#e3ede8] bg-white shadow-[0_1px_2px_rgb(0_0_0/0.04),0_8px_24px_-12px_rgb(16_80_60/0.12)]'

const BRD_OVERPAID_FIXED_NOTE =
  'Shop đang có khoản thu thừa cần hoàn cho người mua. Đây là việc đối soát cần xử lý, tự nó không cho thấy shop mất khả năng thanh toán hay có nguy cơ phá sản.'

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

type HealthLevel = 'stable' | 'watch' | 'action' | 'insufficient'

const LEVEL_RANK: Record<HealthLevel, number> = {
  insufficient: 0,
  stable: 1,
  watch: 2,
  action: 3,
}

const LEVEL_META: Record<
  HealthLevel,
  { label: string; badgeClass: string; panelClass: string }
> = {
  stable: {
    label: 'Ổn định',
    badgeClass: 'border-emerald-300 bg-emerald-100 text-emerald-950',
    panelClass: 'border-emerald-200 bg-[#f2fbf7]',
  },
  watch: {
    label: 'Cần theo dõi',
    badgeClass: 'border-amber-300 bg-amber-100 text-amber-950',
    panelClass: 'border-amber-200 bg-[#fffaf0]',
  },
  action: {
    label: 'Cần xử lý',
    badgeClass: 'border-red-300 bg-red-100 text-red-950',
    panelClass: 'border-red-200 bg-[#fff3f3]',
  },
  insufficient: {
    label: 'Chưa đủ dữ liệu',
    badgeClass: 'border-[#cbd5d1] bg-[#f1f5f3] text-[#455650]',
    panelClass: 'border-[#dce6e1] bg-[#f8fcfa]',
  },
}

function HealthLevelBadge({ level }: { level: HealthLevel }) {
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
      <span>{meta.label}</span>
    </span>
  )
}

function formatLocalTime(date: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())} ${pad(date.getDate())}/${pad(date.getMonth() + 1)}/${date.getFullYear()}`
}

export function CashflowHealth({ merchant }: { merchant: Merchant }) {
  const [dashboard, setDashboard] = useState<MerchantDashboard | null>(null)
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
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

  const vpbankConsentOn = resolveConsent(
    merchant.merchant_id,
    apiConsent,
  ).vpbank_sharing

  useEffect(() => {
    const controller = new AbortController()

    Promise.allSettled([
      getDashboard(merchant.merchant_id, controller.signal),
      getOrders(merchant.merchant_id, controller.signal),
      getConsent(merchant.merchant_id, controller.signal),
    ])
      .then(([dashboardResult, ordersResult, consentResult]) => {
        if (controller.signal.aborted) return

        const fetchedConsent =
          consentResult.status === 'fulfilled' ? consentResult.value : null
        setApiConsent(fetchedConsent)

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
          const is404 = rejectedReasons.some(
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
  }, [merchant.merchant_id, retryCount])

  useEffect(() => {
    const key = consentStorageKey(merchant.merchant_id)
    const onStorage = (event: StorageEvent) => {
      if (event.key !== key) return
      setConsentTick((tick) => tick + 1)
    }
    window.addEventListener('storage', onStorage)
    return () => window.removeEventListener('storage', onStorage)
  }, [merchant.merchant_id])

  const channels = dashboard?.channels ?? []
  const totalOrders = channels.reduce((sum, ch) => sum + ch.orders, 0)
  const totalRevenueVnd = channels.reduce((sum, ch) => sum + ch.gross_vnd, 0)

  // CS1 (display-only): matched revenue M = Σ gross_vnd × match_rate
  const cs1MatchedVnd = Math.round(
    channels.reduce((sum, ch) => sum + ch.gross_vnd * ch.match_rate, 0),
  )

  const inTransitOrders = orders.filter(
    (o) => o.root_cause_code === 'IN_TRANSIT',
  )

  // CS5: Σ customer_payable_vnd of IN_TRANSIT orders
  const cs5InTransitVnd = inTransitOrders.reduce(
    (sum, o) => sum + o.customer_payable_vnd,
    0,
  )

  // CS2: (R − Σ max(0, ch.open_exposure_vnd) over dashboard.channels) / (R − CS5)
  const overdueExposureVnd = channels.reduce(
    (sum, ch) => sum + Math.max(0, ch.open_exposure_vnd),
    0,
  )
  const cs2ExpectedVnd = Math.max(0, totalRevenueVnd - cs5InTransitVnd)
  const cs2NumeratorVnd = Math.max(0, totalRevenueVnd - overdueExposureVnd)
  const cs2Ratio: number | null =
    cs2ExpectedVnd > 0
      ? Math.min(1, cs2NumeratorVnd / cs2ExpectedVnd)
      : null
  const cs2Level: HealthLevel =
    cs2Ratio === null
      ? 'insufficient'
      : cs2Ratio >= 0.98
        ? 'stable'
        : cs2Ratio >= 0.95
          ? 'watch'
          : 'action'

  // CS3a: count(orders with open_exposure_vnd < 0) / N, any > 0 = "Cần xử lý"
  const overpaidOrders = orders.filter((o) => o.open_exposure_vnd < 0)
  const overpaidVnd = overpaidOrders.reduce(
    (sum, o) => sum + Math.abs(o.open_exposure_vnd),
    0,
  )
  const cs3aRatio: number | null =
    totalOrders > 0 ? overpaidOrders.length / totalOrders : null
  const cs3aLevel: HealthLevel =
    cs3aRatio === null
      ? 'insufficient'
      : overpaidOrders.length > 0
        ? 'action'
        : 'stable'

  // CS3b: (Σ channels.open_discrepancies − CS3a count) / N
  const totalOpenDiscrepancies = channels.reduce(
    (sum, ch) => sum + ch.open_discrepancies,
    0,
  )
  const cs3bCount = Math.max(0, totalOpenDiscrepancies - overpaidOrders.length)
  const totalChannelExposureVnd = channels.reduce(
    (sum, ch) => sum + ch.open_exposure_vnd,
    0,
  )
  // Assumption: channel open_exposure_vnd includes overpaid amounts as positive values.
  const cs3bExposureVnd = Math.max(0, totalChannelExposureVnd - overpaidVnd)
  const cs3bRatio: number | null =
    totalOrders > 0 ? cs3bCount / totalOrders : null
  const cs3bLevel: HealthLevel =
    cs3bRatio === null
      ? 'insufficient'
      : cs3bRatio <= 0.02
        ? 'stable'
        : cs3bRatio <= 0.05
          ? 'watch'
          : 'action'

  // CS4 (display-only): largest channel share of R, plus COD share if a channel code contains "COD"
  let topChannelCode = '—'
  let topChannelShare = 0
  let codGrossVnd = 0
  let hasCodChannel = false
  for (const ch of channels) {
    const share = totalRevenueVnd > 0 ? ch.gross_vnd / totalRevenueVnd : 0
    if (share > topChannelShare) {
      topChannelShare = share
      topChannelCode = ch.channel_code
    }
    if (ch.channel_code.toUpperCase().includes('COD')) {
      hasCodChannel = true
      codGrossVnd += ch.gross_vnd
    }
  }
  const codChannelShare: number | null =
    hasCodChannel && totalRevenueVnd > 0 ? codGrossVnd / totalRevenueVnd : null

  // Overall rating = worst of CS2, CS3a, CS3b with explicit reason
  const scoredLevels: HealthLevel[] = [cs2Level, cs3aLevel, cs3bLevel]
  const overallLevel: HealthLevel = scoredLevels.reduce(
    (worst, current) =>
      LEVEL_RANK[current] > LEVEL_RANK[worst] ? current : worst,
    'insufficient' as HealthLevel,
  )

  const reasons: string[] = []
  if (overallLevel === 'action') {
    if (cs3aLevel === 'action' && cs3aRatio !== null) {
      reasons.push(
        `CS3a có ${intFormatter.format(overpaidOrders.length)}/${intFormatter.format(totalOrders)} đơn thu thừa của khách (${percentFormatter.format(cs3aRatio)} > 0%) — ưu tiên #1`,
      )
    }
    if (cs2Level === 'action' && cs2Ratio !== null) {
      reasons.push(
        `CS2 tỷ lệ thực thu/kỳ vọng đạt ${percentFormatter.format(cs2Ratio)} (< 95%)`,
      )
    }
    if (cs3bLevel === 'action' && cs3bRatio !== null) {
      reasons.push(
        `CS3b tỷ lệ đơn sai lệch khác ở mức ${percentFormatter.format(cs3bRatio)} (${intFormatter.format(cs3bCount)}/${intFormatter.format(totalOrders)} đơn, > 5%)`,
      )
    }
  } else if (overallLevel === 'watch') {
    if (cs2Level === 'watch' && cs2Ratio !== null) {
      reasons.push(
        `CS2 tỷ lệ thực thu/kỳ vọng đạt ${percentFormatter.format(cs2Ratio)} (trong vùng 95%–98%)`,
      )
    }
    if (cs3bLevel === 'watch' && cs3bRatio !== null) {
      reasons.push(
        `CS3b tỷ lệ đơn sai lệch khác đạt ${percentFormatter.format(cs3bRatio)} (${intFormatter.format(cs3bCount)}/${intFormatter.format(totalOrders)} đơn, trong vùng >2% đến 5%)`,
      )
    }
  } else if (overallLevel === 'stable') {
    reasons.push(
      'Cả 3 chỉ số xếp hạng (CS2 ≥ 98%, CS3a = 0%, CS3b ≤ 2%) đều đạt mức ổn định.',
    )
  } else {
    reasons.push('Chưa đủ dữ liệu đơn hàng để tính xếp hạng sức khỏe dòng tiền.')
  }

  const overallReason = reasons.join('; ')

  const openIssueCount = orders.filter(
    (o) =>
      o.open_exposure_vnd !== 0 &&
      o.root_cause_code !== 'IN_TRANSIT' &&
      o.approval_status !== 'APPROVED' &&
      o.approval_status !== 'REJECTED',
  ).length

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
    <div className="space-y-4">
      {/* P1 Banner */}
      <Alert
        role="note"
        className="border-[#bfe3d4] bg-[#eef9f4] text-[#0a5a43]"
      >
        <Info className="text-[#0e7a5a]" aria-hidden="true" />
        <AlertDescription className="flex flex-wrap items-center justify-between gap-2 text-sm font-semibold text-[#0a5a43]">
          <span>Tính năng P1 — làm 19–20/12, đang dùng số liệu mock</span>
          <Badge
            variant="outline"
            className="border-[#0e7a5a]/30 bg-white text-[#0a5a43]"
          >
            F-13 / F-14 · Mô phỏng
          </Badge>
        </AlertDescription>
      </Alert>

      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-[#12231d]">
            Sức khỏe Dòng tiền
          </h2>
          <p className="mt-0.5 text-sm text-[#6b7a74]">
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
            Chưa có dữ liệu mock cho cửa hàng này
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
          {/* Overall Rating Card */}
          <section
            aria-label="Xếp hạng sức khỏe dòng tiền chung"
            className={`${CARD_SURFACE} border p-4 sm:p-5 ${LEVEL_META[overallLevel].panelClass}`}
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="space-y-1">
                <p className="text-xs font-semibold tracking-wide text-[#52635c] uppercase">
                  Xếp hạng chung (mức xấu nhất trong CS2, CS3a, CS3b)
                </p>
                <div className="flex flex-wrap items-center gap-2.5">
                  <HealthLevelBadge level={overallLevel} />
                  <span className="text-sm font-semibold text-[#12231d] tabular-nums">
                    Đánh giá trên {intFormatter.format(totalOrders)} đơn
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
                Xem trước bản tóm tắt gửi VPBank
              </Button>
            </div>

            <p className="mt-3 text-sm leading-relaxed text-[#12231d]">
              <strong className="font-semibold">Lý do:</strong> {overallReason}.
            </p>

            <p className="mt-2.5 flex items-center gap-1.5 text-xs font-medium text-[#455650]">
              <Info className="size-3.5 shrink-0" aria-hidden="true" />
              <span>
                Ngưỡng là tham số đề xuất, chờ VPBank xác nhận. Không phải điểm
                tín dụng.
              </span>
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
                <p className="font-semibold">
                  Lưu ý cố định về khoản thu thừa (CS3a &gt; 0 · Ưu tiên #1):
                </p>
                <p>{BRD_OVERPAID_FIXED_NOTE}</p>
              </AlertDescription>
            </Alert>
          )}

          {/* Core CS Metric Cards: CS2, CS3a, CS3b, CS5 */}
          <section
            aria-label="Các chỉ số sức khỏe dòng tiền"
            className="grid grid-cols-1 gap-3 md:grid-cols-2"
          >
            {/* CS2 */}
            <article className={`${CARD_SURFACE} space-y-2.5 p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    CS2 · Tỷ lệ thực thu / kỳ vọng
                  </p>
                  <div className="mt-1 flex flex-wrap items-baseline gap-x-2.5 gap-y-0.5 tabular-nums">
                    <p className="text-2xl font-bold text-[#12231d]">
                      {cs2Ratio !== null
                        ? percentFormatter.format(cs2Ratio)
                        : 'Chưa đủ dữ liệu'}
                    </p>
                    <span className="text-xs font-semibold text-[#9a4a0c]">
                      Quá hạn: {formatVnd(overdueExposureVnd)}
                    </span>
                  </div>
                </div>
                <HealthLevelBadge level={cs2Level} />
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                Kỳ vọng đến hạn (không gồm IN_TRANSIT):{' '}
                <strong className="text-[#12231d]">
                  {formatVnd(cs2ExpectedVnd)}
                </strong>{' '}
                · Sai lệch dương quá hạn:{' '}
                <strong className="text-[#12231d]">
                  {formatVnd(overdueExposureVnd)}
                </strong>
                .
              </p>
              <p className="text-[11px] text-[#6b7a74]">
                Ngưỡng đề xuất: ≥ 98% Ổn định · 95%–98% Cần theo dõi · &lt; 95%
                Cần xử lý
              </p>
            </article>

            {/* CS3a */}
            <article className={`${CARD_SURFACE} space-y-2.5 p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    CS3a (R2) · Đơn thu thừa của khách
                  </p>
                  <div className="mt-1 flex flex-wrap items-baseline gap-x-2.5 gap-y-0.5 tabular-nums">
                    <p className="text-2xl font-bold text-[#12231d]">
                      {cs3aRatio !== null
                        ? percentFormatter.format(cs3aRatio)
                        : 'Chưa đủ dữ liệu'}
                    </p>
                    <span className="text-xs font-semibold text-[#b42318]">
                      {formatVnd(overpaidVnd)}
                    </span>
                  </div>
                </div>
                <HealthLevelBadge level={cs3aLevel} />
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                <strong className="text-[#12231d]">
                  {intFormatter.format(overpaidOrders.length)} /{' '}
                  {intFormatter.format(totalOrders)}
                </strong>{' '}
                đơn thu thừa · Tổng tiền cần hoàn khách:{' '}
                <strong className="text-[#b42318]">
                  {formatVnd(overpaidVnd)}
                </strong>
                .
              </p>
              <p className="text-[11px] text-[#6b7a74]">
                Ngưỡng đề xuất: 0% Ổn định · &gt; 0% Cần xử lý (Ưu tiên #1)
              </p>
            </article>

            {/* CS3b */}
            <article className={`${CARD_SURFACE} space-y-2.5 p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    CS3b (R3) · Đơn sai lệch khác
                  </p>
                  <p className="mt-1 text-2xl font-bold text-[#12231d] tabular-nums">
                    {cs3bRatio !== null
                      ? percentFormatter.format(cs3bRatio)
                      : 'Chưa đủ dữ liệu'}
                  </p>
                </div>
                <HealthLevelBadge level={cs3bLevel} />
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                <strong className="text-[#12231d]">
                  {intFormatter.format(cs3bCount)} /{' '}
                  {intFormatter.format(totalOrders)}
                </strong>{' '}
                đơn sai lệch mở (trừ thu thừa) · Giá trị sai lệch theo kênh:{' '}
                <strong className="text-[#9a4a0c]">
                  {formatVnd(cs3bExposureVnd)}
                </strong>
                .
              </p>
              <p className="text-[11px] text-[#6b7a74]">
                Ngưỡng đề xuất: ≤ 2% Ổn định · &gt; 2%–5% Cần theo dõi · &gt; 5%
                Cần xử lý
              </p>
            </article>

            {/* CS5 */}
            <article className={`${CARD_SURFACE} space-y-2.5 bg-[#fffdf8] p-4`}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-semibold text-[#52635c]">
                    CS5 · Tiền đang về trong hạn
                  </p>
                  <p className="mt-1 text-2xl font-bold text-[#12231d] tabular-nums">
                    {formatVnd(cs5InTransitVnd)}
                  </p>
                </div>
                <span className="inline-flex items-center gap-1.5 rounded-full border border-[#f3d19c] bg-[#fff5e4] px-2.5 py-0.5 text-xs font-semibold text-[#9a4a0c]">
                  <Clock className="size-3.5 shrink-0" aria-hidden="true" />
                  Chỉ hiển thị
                </span>
              </div>
              <p className="text-xs text-[#52635c] tabular-nums">
                <strong className="text-[#12231d]">
                  {intFormatter.format(inTransitOrders.length)}
                </strong>{' '}
                đơn <span className="font-mono">IN_TRANSIT</span> đang trong hạn
                quyết toán của kênh — không phải tiền mất và không bị tính là
                quá hạn.
              </p>
              <p className="text-[11px] text-[#6b7a74]">
                Bổ sung: CS1 đã khớp {formatVnd(cs1MatchedVnd)} · CS4 kênh lớn
                nhất {topChannelCode} ({percentFormatter.format(topChannelShare)}
                {codChannelShare !== null
                  ? ` · COD ${percentFormatter.format(codChannelShare)}`
                  : ''}
                , chỉ hiển thị)
              </p>
            </article>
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
                <ol className="list-decimal space-y-1.5 pl-5 text-xs leading-relaxed text-[#12231d]">
                  {aiSummaryBullets.map((line, index) => (
                    <li key={index}>{line}</li>
                  ))}
                </ol>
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
