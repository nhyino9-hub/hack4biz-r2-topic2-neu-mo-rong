import { useEffect, useState } from 'react'
import {
  ArrowRight,
  CalendarX,
  Upload,
  CircleAlert,
  CircleCheck,
  Clock,
  TriangleAlert,
  Wallet,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  type TooltipContentProps,
} from 'recharts'
import { ApiError } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import type {
  Merchant,
  MerchantDashboard,
  OrderSummary,
} from '@/domain/types'
import {
  buildMoneyMap,
  buildWeeklyCashflow,
  MONEY_HOLDER_LABEL,
  channelDisplayName,
  getOrderDisplayAmount,
  getOverviewOrderKind,
  getSortedOpenOrders,
  isActionNeededOrder,
  type CashflowRange,
  type OverviewOrderKind,
  type WeeklyCashflowPoint,
} from '@/domain/overviewMetrics'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import { CHART_COLORS } from '@/lib/designTokens'
import { ChannelBadge } from '@/components/ui/channel-badge'
import { StatusPill } from '@/components/ui/status-pill'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

export interface OverviewProps {
  merchant: Merchant
  onNavigate: (target: 'orders' | 'reports' | 'channels') => void
  onOpenOrder: (orderId: string) => void
}

type TransactionFilter = 'all' | OverviewOrderKind

interface ReconciliationSlice {
  id: 'reconciled' | 'pending' | 'action_needed' | 'other'
  label: string
  value: number
  percentLabel: string
  color: string
}

const CARD_BASE = 'dosana-card'

const CASHFLOW_RANGES: readonly { id: CashflowRange; label: string }[] = [
  { id: '8w', label: '8 tuần' },
  { id: '12w', label: '12 tuần' },
  { id: 'all', label: 'Tất cả' },
]

const CHANNEL_BAR_COLORS = CHART_COLORS

const intFormatter = new Intl.NumberFormat('vi-VN')
const oneDecimalFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

function formatCompactVndParts(amount: number): { main: string; unit: string } {
  const abs = Math.abs(amount)
  const sign = amount < 0 ? '-' : ''
  if (abs >= 1_000_000) {
    return {
      main: `${sign}${oneDecimalFormatter.format(abs / 1_000_000)}`,
      unit: 'triệu',
    }
  }
  return {
    main: `${sign}${intFormatter.format(Math.round(abs))}`,
    unit: '₫',
  }
}

function formatCompactVnd(amount: number): string {
  const { main, unit } = formatCompactVndParts(amount)
  return `${main} ${unit}`
}

function formatPercent(percent: number, rawAmount: number): string {
  if (!Number.isFinite(percent) || rawAmount === 0) return '0,0%'
  if (percent > 0 && percent < 0.05) return '<0,1%'
  return `${oneDecimalFormatter.format(percent)}%`
}

function formatYAxisTick(value: unknown): string {
  const num = Number(value ?? 0)
  if (!Number.isFinite(num) || num === 0) return '0'
  if (num >= 1_000_000) {
    const millions = num / 1_000_000
    return Number.isInteger(millions)
      ? `${millions}tr`
      : `${oneDecimalFormatter.format(millions)}tr`
  }
  if (num >= 1_000) {
    return `${Math.round(num / 1_000)}k`
  }
  return `${Math.round(num)}`
}

function renderCashflowTooltip(props: TooltipContentProps) {
  if (!props.active || !props.payload || props.payload.length === 0) {
    return null
  }
  const firstEntry = props.payload[0]
  const point = firstEntry?.payload as WeeklyCashflowPoint | undefined
  if (!point) return null

  return (
    <div className="min-w-[196px] rounded-xl border border-[#e3ede8] bg-white px-3.5 py-2.5 text-[12px] shadow-[0_8px_24px_-6px_rgb(16_80_60/0.18)]">
      <div className="mb-1.5 font-semibold text-[#12231d] tabular-nums">
        {point.tooltipLabel}
      </div>
      <dl className="space-y-1">
        <div className="flex items-center justify-between gap-4">
          <dt className="flex items-center gap-1.5 text-[#52635c]">
            <span
              className="size-2 shrink-0 rounded-full bg-[#0e7a5a]"
              aria-hidden="true"
            />
            Doanh thu:
          </dt>
          <dd className="font-bold text-[#12231d] tabular-nums">
            {formatCompactVnd(point.revenue)}
          </dd>
        </div>
        <div className="flex items-center justify-between gap-4">
          <dt className="flex items-center gap-1.5 text-[#52635c]">
            <span
              className="size-2 shrink-0 rounded-full bg-[#5ccf9f]"
              aria-hidden="true"
            />
            Đã đối soát:
          </dt>
          <dd className="font-bold text-[#12231d] tabular-nums">
            {formatCompactVnd(point.reconciled)}
          </dd>
        </div>
        <div className="flex items-center justify-between gap-4">
          <dt className="flex items-center gap-1.5 text-[#52635c]">
            <span
              className="size-2 shrink-0 rounded-full bg-[#a7e8cc]"
              aria-hidden="true"
            />
            Đang chờ về:
          </dt>
          <dd className="font-bold text-[#12231d] tabular-nums">
            {formatCompactVnd(point.pending)}
          </dd>
        </div>
      </dl>
    </div>
  )
}

export function Overview({ merchant, onNavigate, onOpenOrder }: OverviewProps) {
  const revenueRepo = useRevenueRepository()
  const [dashboard, setDashboard] = useState<MerchantDashboard | null>(null)
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [range, setRange] = useState<CashflowRange>('12w')
  const [txFilter, setTxFilter] = useState<TransactionFilter>('all')

  useEffect(() => {
    const controller = new AbortController()

    Promise.all([
      revenueRepo.getDashboard(merchant.merchant_id, controller.signal),
      revenueRepo.getOrders(merchant.merchant_id, controller.signal),
    ])
      .then(([dashData, ordersData]) => {
        if (controller.signal.aborted) return
        setDashboard(dashData)
        setOrders(ordersData)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setDashboard(null)
        setOrders([])
        if (err instanceof ApiError && err.status === 404) {
          setNotFound(true)
          setError(null)
          return
        }
        setNotFound(false)
        setError(
          err instanceof Error
            ? err.message
            : 'Không thể tải dữ liệu tổng quan.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, retryCount])

  if (loading) {
    return (
      <Card role="status" aria-live="polite">
        <CardContent className="text-sm text-muted-foreground">
          Đang tải dữ liệu tổng quan...
        </CardContent>
      </Card>
    )
  }

  if (notFound) {
    return (
      <Card role="status">
        <CardContent className="text-sm text-muted-foreground">
          Chưa có dữ liệu mock cho cửa hàng này
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Alert
        variant="destructive"
        className="border-destructive/40 bg-white"
      >
        <CircleAlert aria-hidden="true" />
        <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
          <span>{error}</span>
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => {
              setLoading(true)
              setNotFound(false)
              setError(null)
              setRetryCount((n) => n + 1)
            }}
          >
            Thử lại
          </Button>
        </AlertDescription>
      </Alert>
    )
  }

  if (!dashboard) {
    return (
      <Card role="status">
        <CardContent className="text-sm text-muted-foreground">
          Chưa có dữ liệu tổng quan cho cửa hàng này.
        </CardContent>
      </Card>
    )
  }

  const totalRevenue = dashboard.channels.reduce(
    (sum, ch) => sum + ch.gross_vnd,
    0,
  )
  const totalChannelOrders = dashboard.channels.reduce(
    (sum, ch) => sum + ch.orders,
    0,
  )
  const reconciledVnd = dashboard.channels.reduce(
    (sum, ch) => sum + ch.gross_vnd * ch.match_rate,
    0,
  )

  const inTransitOrders = orders.filter(
    (order) => order.root_cause_code === 'IN_TRANSIT',
  )
  const inTransitVnd = inTransitOrders.reduce(
    (sum, order) => sum + order.customer_payable_vnd,
    0,
  )

  const actionNeededOrders = orders.filter(isActionNeededOrder)
  const actionNeededVnd = actionNeededOrders.reduce(
    (sum, order) => sum + Math.abs(order.open_exposure_vnd),
    0,
  )

  const reconciledPct =
    totalRevenue > 0 ? (reconciledVnd / totalRevenue) * 100 : 0
  const inTransitPct =
    totalRevenue > 0 ? (inTransitVnd / totalRevenue) * 100 : 0
  const actionNeededPct =
    totalRevenue > 0 ? (actionNeededVnd / totalRevenue) * 100 : 0

  const reconciledPctLabel = formatPercent(reconciledPct, reconciledVnd)
  const inTransitPctLabel = formatPercent(inTransitPct, inTransitVnd)
  const actionNeededPctLabel = formatPercent(actionNeededPct, actionNeededVnd)

  const revenueParts = formatCompactVndParts(totalRevenue)
  const reconciledParts = formatCompactVndParts(reconciledVnd)
  const inTransitParts = formatCompactVndParts(inTransitVnd)
  const actionNeededParts = formatCompactVndParts(actionNeededVnd)

  const donutLegend: ReconciliationSlice[] = [
    {
      id: 'reconciled',
      label: 'Đã đối soát',
      value: reconciledVnd,
      percentLabel: reconciledPctLabel,
      color: '#0e7a5a',
    },
    {
      id: 'pending',
      label: 'Đang chờ về',
      value: inTransitVnd,
      percentLabel: inTransitPctLabel,
      color: '#7fdcc0',
    },
    {
      id: 'action_needed',
      label: 'Cần xử lý',
      value: actionNeededVnd,
      percentLabel: actionNeededPctLabel,
      color: '#f4a3a3',
    },
  ]

  const otherRemainderVnd = Math.max(
    0,
    totalRevenue - reconciledVnd - inTransitVnd - actionNeededVnd,
  )
  const otherPct =
    totalRevenue > 0 ? (otherRemainderVnd / totalRevenue) * 100 : 0

  const donutChartData = [
    ...donutLegend,
    ...(otherRemainderVnd > 0
      ? [
          {
            id: 'other' as const,
            label: 'Chưa đối soát / khác',
            value: otherRemainderVnd,
            percentLabel: formatPercent(otherPct, otherRemainderVnd),
            color: '#e5ece8',
          },
        ]
      : []),
  ].filter((slice) => slice.value > 0)
  const hasDonutData = donutChartData.length > 0

  const weeklyCashflow = buildWeeklyCashflow(orders, range)
  const rangeLabel =
    CASHFLOW_RANGES.find((item) => item.id === range)?.label ?? ''

  const openOrders = getSortedOpenOrders(orders)
  const overpaidCount = openOrders.filter(
    (order) => getOverviewOrderKind(order) === 'overpaid',
  ).length
  const underpaidCount = openOrders.filter(
    (order) => getOverviewOrderKind(order) === 'underpaid',
  ).length
  const inTransitCount = openOrders.filter(
    (order) => getOverviewOrderKind(order) === 'in_transit',
  ).length

  const filterOptions: readonly {
    id: TransactionFilter
    label: string
    count: number
  }[] = [
    { id: 'all', label: 'Tất cả', count: openOrders.length },
    { id: 'overpaid', label: 'Thu thừa của khách', count: overpaidCount },
    { id: 'underpaid', label: 'Chưa nhận đủ', count: underpaidCount },
    { id: 'in_transit', label: 'Đang về', count: inTransitCount },
  ]

  const filteredOrders =
    txFilter === 'all'
      ? openOrders
      : openOrders.filter((order) => getOverviewOrderKind(order) === txFilter)
  const visibleOrders = filteredOrders.slice(0, 6)

  const moneyMap = buildMoneyMap(orders)
  const overdueParts = formatCompactVndParts(moneyMap.overdueVnd)
  const overdueOrders = underpaidCount
  const moneyMapTotal = moneyMap.inGraceVnd + moneyMap.overdueVnd

  const sortedChannels = [...dashboard.channels].sort(
    (a, b) => b.gross_vnd - a.gross_vnd,
  )

  return (
    <div className="space-y-[14px]">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-[12.5px] text-muted-foreground">
          Số liệu lấy từ kết quả đối soát của hệ thống. Nạp file mới để cập nhật.
        </p>
        <Button variant="outline" size="sm" onClick={() => onNavigate('channels')}>
          <Upload className="size-3.5" aria-hidden="true" />
          Nạp file CSV
        </Button>
      </div>

      {/* Row 1: 5 thẻ tiền theo BRD SC-1 */}
      <section
        aria-label="Chỉ số tổng quan"
        className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 xl:gap-[14px]"
      >
        <article
          className={`${CARD_BASE} flex items-start gap-2.5 bg-white p-3.5 min-[1380px]:gap-3 min-[1380px]:p-4`}
        >
          <div
            className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-[#e3f6ee] text-[#0e7a5a]"
            aria-hidden="true"
          >
            <Wallet className="size-[18px]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[13px] font-medium text-[#2c3e37]">
              Phải nhận
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[22px] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[24px] min-[1380px]:text-[26px]">
              <span>{revenueParts.main}</span>
              <span className="text-[15px] font-normal text-[#12231d] xl:text-[16px] min-[1380px]:text-[18px]">
                {revenueParts.unit}
              </span>
            </p>
            <p className="mt-1.5 text-[11.5px] leading-snug text-[#52635c] tabular-nums min-[1380px]:text-[12px]">
              <span className="font-semibold text-[#0a664b]">
                {intFormatter.format(totalChannelOrders)}
              </span>{' '}
              đơn hàng
            </p>
          </div>
        </article>

        <article
          className={`${CARD_BASE} flex items-start gap-2.5 bg-[#f2fbf7] p-3.5 min-[1380px]:gap-3 min-[1380px]:p-4`}
        >
          <div
            className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-[#dcf4ea] text-[#0e7a5a]"
            aria-hidden="true"
          >
            <CircleCheck className="size-[18px]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[13px] font-medium text-[#2c3e37]">
              Đã nhận
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[22px] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[24px] min-[1380px]:text-[26px]">
              <span>{reconciledParts.main}</span>
              <span className="text-[15px] font-normal text-[#12231d] xl:text-[16px] min-[1380px]:text-[18px]">
                {reconciledParts.unit}
              </span>
            </p>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-1 text-[11.5px] leading-snug tabular-nums min-[1380px]:text-[12px]">
              <span className="font-bold text-[#0a664b]">
                {reconciledPctLabel}
              </span>
              <span className="text-[#52635c]">đã khớp với phải nhận</span>
            </p>
          </div>
        </article>

        <article
          className={`${CARD_BASE} flex items-start gap-2.5 bg-[#fff0f0] p-3.5 min-[1380px]:gap-3 min-[1380px]:p-4`}
        >
          <div
            className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-[#fcdede] text-[#b91c1c]"
            aria-hidden="true"
          >
            <TriangleAlert className="size-[18px]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[13px] font-medium text-[#2c3e37]">
              Chênh lệch
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[22px] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[24px] min-[1380px]:text-[26px]">
              <span>{actionNeededParts.main}</span>
              <span className="text-[15px] font-normal text-[#12231d] xl:text-[16px] min-[1380px]:text-[18px]">
                {actionNeededParts.unit}
              </span>
            </p>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-1 text-[11.5px] leading-snug tabular-nums min-[1380px]:text-[12px]">
              <span className="font-semibold text-[#b91c1c]">
                {actionNeededPctLabel}
              </span>
              <span className="text-[#6b7a74]" aria-hidden="true">
                •
              </span>
              <span className="text-[#455650]">
                {intFormatter.format(actionNeededOrders.length)} đơn
              </span>
            </p>
          </div>
        </article>

        <article
          className={`${CARD_BASE} flex items-start gap-2.5 bg-[#fff4ea] p-3.5 min-[1380px]:gap-3 min-[1380px]:p-4`}
        >
          <div
            className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-[#fde6cf] text-[#c2620a]"
            aria-hidden="true"
          >
            <Clock className="size-[18px]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[13px] font-medium text-[#2c3e37]">
              Đang chờ về
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[22px] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[24px] min-[1380px]:text-[26px]">
              <span>{inTransitParts.main}</span>
              <span className="text-[15px] font-normal text-[#12231d] xl:text-[16px] min-[1380px]:text-[18px]">
                {inTransitParts.unit}
              </span>
            </p>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-1 text-[11.5px] leading-snug tabular-nums min-[1380px]:text-[12px]">
              <span className="font-semibold text-[#9a4a0c]">
                {inTransitPctLabel}
              </span>
              <span className="text-[#6b7a74]" aria-hidden="true">
                •
              </span>
              <span className="text-[#455650]">
                {intFormatter.format(inTransitOrders.length)} đơn
              </span>
            </p>
            <p className="mt-0.5 text-[11px] leading-snug text-[#5c6d67]">
              trong hạn, không phải tiền mất
            </p>
          </div>
        </article>

        <article
          className={`${CARD_BASE} flex items-start gap-2.5 bg-status-danger-bg p-3.5 min-[1380px]:gap-3 min-[1380px]:p-4`}
        >
          <div
            className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-white/70 text-status-danger-fg"
            aria-hidden="true"
          >
            <CalendarX className="size-[18px]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[13px] font-medium text-foreground">Quá hạn</h2>
            <p className="mt-1 flex items-baseline gap-1 text-[22px] leading-tight font-bold tracking-tight whitespace-nowrap text-foreground tabular-nums xl:text-[24px] min-[1380px]:text-[26px]">
              <span>{overdueParts.main}</span>
              <span className="text-[15px] font-normal xl:text-[16px] min-[1380px]:text-[18px]">
                {overdueParts.unit}
              </span>
            </p>
            <p className="mt-1.5 text-[11.5px] leading-snug text-muted-foreground tabular-nums min-[1380px]:text-[12px]">
              <span className="font-semibold text-status-danger-fg">
                {intFormatter.format(overdueOrders)} đơn
              </span>{' '}
              bên thứ ba chưa trả, đã qua hạn
            </p>
          </div>
        </article>
      </section>

      {/* Bản đồ tiền theo bên giữ (BRD BR-02) */}
      <section
        aria-label="Bản đồ tiền theo bên giữ"
        className={`${CARD_BASE} bg-white p-4`}
      >
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h2 className="text-[15px] font-semibold text-foreground">Bản đồ tiền</h2>
          <p className="text-[12px] text-muted-foreground tabular-nums">
            Tiền chưa về: {formatVnd(moneyMapTotal)} = đang về {formatVnd(moneyMap.inGraceVnd)} + quá hạn{' '}
            {formatVnd(moneyMap.overdueVnd)}
          </p>
        </div>
        {moneyMap.rows.length === 0 ? (
          <p className="mt-3 text-sm text-muted-foreground">
            Không có khoản nào đang nằm ở bên thứ ba.
          </p>
        ) : (
          <table className="mt-3 w-full text-[13px]">
            <thead>
              <tr className="text-left text-[12px] text-muted-foreground">
                <th scope="col" className="py-1.5 font-medium">Bên đang giữ tiền</th>
                <th scope="col" className="py-1.5 text-right font-medium">Trong hạn (đang về)</th>
                <th scope="col" className="py-1.5 text-right font-medium">Quá hạn (cần nhắc)</th>
                <th scope="col" className="py-1.5 text-right font-medium">Số đơn</th>
              </tr>
            </thead>
            <tbody className="tabular-nums">
              {moneyMap.rows.map((row) => (
                <tr key={row.holder} className="border-t border-border">
                  <th scope="row" className="py-2 text-left font-medium text-foreground">
                    {MONEY_HOLDER_LABEL[row.holder]}
                  </th>
                  <td className="py-2 text-right">{formatVnd(row.inGraceVnd)}</td>
                  <td
                    className={`py-2 text-right ${row.overdueVnd > 0 ? 'font-semibold text-status-danger-fg' : ''}`}
                  >
                    {formatVnd(row.overdueVnd)}
                  </td>
                  <td className="py-2 text-right">{intFormatter.format(row.orders)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {moneyMap.customerHeldVnd > 0 && (
          <p className="mt-3 rounded-lg bg-status-warning-bg px-3 py-2 text-[12.5px] text-status-warning-fg">
            Tiền của khách cửa hàng đang giữ (thu thừa, chưa hoàn):{' '}
            <span className="font-semibold tabular-nums">{formatVnd(moneyMap.customerHeldVnd)}</span> ·{' '}
            {intFormatter.format(moneyMap.customerHeldOrders)} đơn. Khoản này cần trả lại khách, không tính
            vào tiền chưa về.
          </p>
        )}
      </section>

      {/* Row 2: Weekly Cashflow (2/3) + Reconciliation Rate Donut (1/3) */}
      <div className="grid grid-cols-1 items-stretch gap-3 min-[1120px]:grid-cols-[minmax(0,1fr)_minmax(304px,33%)] xl:grid-cols-[minmax(0,1fr)_minmax(310px,34%)] xl:gap-[14px]">
        <section
          aria-label="Dòng tiền theo tuần"
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-[15px] font-semibold text-[#12231d]">
              Dòng tiền theo tuần
            </h2>
            <div
              role="group"
              aria-label="Chọn khoảng thời gian"
              className="inline-flex items-center rounded-full bg-[#f1f5f3] p-0.5"
            >
              {CASHFLOW_RANGES.map((opt) => {
                const isActive = range === opt.id
                return (
                  <button
                    key={opt.id}
                    type="button"
                    aria-pressed={isActive}
                    onClick={() => setRange(opt.id)}
                    className={`rounded-full px-3 py-1 text-[12px] transition-colors ${
                      isActive
                        ? 'bg-[#0e7a5a] font-semibold text-white'
                        : 'font-medium text-[#52635c] hover:text-[#12231d]'
                    }`}
                  >
                    {opt.label}
                  </button>
                )
              })}
            </div>
          </div>

          <div className="mt-2 flex flex-wrap items-center justify-center gap-x-5 gap-y-1 text-[12px] text-[#52635c]">
            <span className="inline-flex items-center gap-1.5">
              <span
                className="size-2 rounded-full bg-[#0e7a5a]"
                aria-hidden="true"
              />
              Doanh thu
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span
                className="size-2 rounded-full bg-[#5ccf9f]"
                aria-hidden="true"
              />
              Đã đối soát
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span
                className="size-2 rounded-full bg-[#a7e8cc]"
                aria-hidden="true"
              />
              Đang chờ về
            </span>
          </div>

          {weeklyCashflow.length === 0 ? (
            <div className="mt-2 flex h-[176px] items-center justify-center text-sm text-[#6b7a74]">
              Chưa có dữ liệu đơn hàng theo tuần.
            </div>
          ) : (
            <div
              className="mt-1.5 h-[176px] w-full"
              role="img"
              aria-label={`Biểu đồ dòng tiền theo tuần (${rangeLabel}), tính đến 02/12/2026, gồm ${weeklyCashflow.length} tuần`}
            >
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart
                  data={weeklyCashflow}
                  margin={{ top: 10, right: 12, left: -8, bottom: 0 }}
                >
                  <defs>
                    <linearGradient
                      id="dosanaRevenueGrad"
                      x1="0"
                      y1="0"
                      x2="0"
                      y2="1"
                    >
                      <stop
                        offset="0%"
                        stopColor="#0e7a5a"
                        stopOpacity={0.22}
                      />
                      <stop
                        offset="100%"
                        stopColor="#0e7a5a"
                        stopOpacity={0.02}
                      />
                    </linearGradient>
                    <linearGradient
                      id="dosanaReconciledGrad"
                      x1="0"
                      y1="0"
                      x2="0"
                      y2="1"
                    >
                      <stop
                        offset="0%"
                        stopColor="#5ccf9f"
                        stopOpacity={0.32}
                      />
                      <stop
                        offset="100%"
                        stopColor="#5ccf9f"
                        stopOpacity={0.04}
                      />
                    </linearGradient>
                    <linearGradient
                      id="dosanaPendingGrad"
                      x1="0"
                      y1="0"
                      x2="0"
                      y2="1"
                    >
                      <stop
                        offset="0%"
                        stopColor="#a7e8cc"
                        stopOpacity={0.35}
                      />
                      <stop
                        offset="100%"
                        stopColor="#a7e8cc"
                        stopOpacity={0.02}
                      />
                    </linearGradient>
                  </defs>
                  <CartesianGrid
                    vertical={false}
                    stroke="#ebf1ee"
                    strokeDasharray="0"
                  />
                  <XAxis
                    dataKey="axisLabel"
                    tick={{ fontSize: 11, fill: '#5c6d67' }}
                    tickLine={false}
                    axisLine={{ stroke: '#e5eeea' }}
                    interval="preserveStartEnd"
                    minTickGap={16}
                    dy={4}
                  />
                  <YAxis
                    domain={[0, 'auto']}
                    tickCount={5}
                    tickFormatter={formatYAxisTick}
                    tick={{ fontSize: 11, fill: '#5c6d67' }}
                    tickLine={false}
                    axisLine={false}
                    width={52}
                  />
                  <Tooltip
                    content={renderCashflowTooltip}
                    cursor={{
                      stroke: '#c7dfd5',
                      strokeWidth: 1,
                      strokeDasharray: '3 3',
                    }}
                    wrapperStyle={{ zIndex: 20 }}
                    isAnimationActive={false}
                  />
                  <Area
                    type="monotone"
                    dataKey="revenue"
                    name="Doanh thu"
                    stroke="#0e7a5a"
                    strokeWidth={2.5}
                    fill="url(#dosanaRevenueGrad)"
                    isAnimationActive={false}
                    activeDot={{
                      r: 5,
                      fill: '#ffffff',
                      stroke: '#0e7a5a',
                      strokeWidth: 2.5,
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="reconciled"
                    name="Đã đối soát"
                    stroke="#5ccf9f"
                    strokeWidth={2}
                    fill="url(#dosanaReconciledGrad)"
                    isAnimationActive={false}
                    activeDot={{
                      r: 4,
                      fill: '#ffffff',
                      stroke: '#5ccf9f',
                      strokeWidth: 2,
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="pending"
                    name="Đang chờ về"
                    stroke="#a7e8cc"
                    strokeWidth={1.75}
                    fill="url(#dosanaPendingGrad)"
                    isAnimationActive={false}
                    activeDot={{
                      r: 3.5,
                      fill: '#ffffff',
                      stroke: '#a7e8cc',
                      strokeWidth: 2,
                    }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        <section
          aria-label="Tỷ lệ đối soát"
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <h2 className="text-[15px] font-semibold text-[#12231d]">
            Tỷ lệ đối soát
          </h2>

          <div className="mt-2 flex flex-1 flex-wrap items-center justify-center gap-3 sm:flex-nowrap sm:justify-between xl:gap-4">
            <div
              className="relative size-[130px] shrink-0"
              role="img"
              aria-label={`Biểu đồ tỷ lệ đối soát: ${reconciledPctLabel} đã đối soát, ${inTransitPctLabel} đang chờ về, ${actionNeededPctLabel} cần xử lý`}
            >
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={
                      hasDonutData
                        ? donutChartData
                        : [{ id: 'empty', label: 'Trống', value: 1, color: '#e6f3ed' }]
                    }
                    dataKey="value"
                    nameKey="label"
                    cx="50%"
                    cy="50%"
                    innerRadius={46}
                    outerRadius={62}
                    startAngle={90}
                    endAngle={-270}
                    minAngle={hasDonutData ? 3 : 0}
                    paddingAngle={hasDonutData && donutChartData.length > 1 ? 1.5 : 0}
                    stroke="#ffffff"
                    strokeWidth={1.5}
                    isAnimationActive={false}
                  >
                    {(hasDonutData
                      ? donutChartData
                      : [{ id: 'empty', color: '#e6f3ed' }]
                    ).map((slice) => (
                      <Cell key={slice.id} fill={slice.color} />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
              <div
                className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center"
                aria-hidden="true"
              >
                <span className="text-[20px] leading-none font-bold tracking-tight text-[#12231d] tabular-nums">
                  {reconciledPctLabel}
                </span>
                <span className="mt-1 text-[11px] font-medium whitespace-nowrap text-[#5c6d67]">
                  Đã đối soát
                </span>
              </div>
            </div>

            <ul className="min-w-0 flex-1 space-y-2.5 text-[12px]">
              {donutLegend.map((item) => (
                <li
                  key={item.id}
                  className="flex items-center justify-between gap-2 whitespace-nowrap"
                >
                  <span className="flex items-center gap-1.5 whitespace-nowrap text-[#2c3e37]">
                    <span
                      className="size-2.5 shrink-0 rounded-[2px]"
                      style={{ backgroundColor: item.color }}
                      aria-hidden="true"
                    />
                    <span className="whitespace-nowrap">{item.label}</span>
                  </span>
                  <span className="shrink-0 font-semibold whitespace-nowrap text-[#12231d] tabular-nums">
                    {item.percentLabel}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        </section>
      </div>

      {/* Row 3: Pending Reconciliation Table + Revenue by Channel (2 columns only from 1360px) */}
      <div className="grid grid-cols-1 items-stretch gap-3 min-[1360px]:grid-cols-[minmax(0,1fr)_minmax(320px,32%)] xl:gap-[14px]">
        <section
          aria-label="Danh sách giao dịch cần đối soát"
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-[15px] font-semibold text-[#12231d]">
              Danh sách giao dịch cần đối soát{' '}
              <span className="font-semibold tabular-nums">
                ({intFormatter.format(openOrders.length)})
              </span>
            </h2>
            <button
              type="button"
              onClick={() => onNavigate('orders')}
              className="inline-flex items-center gap-1.5 rounded-full border border-[#bfe3d4] bg-[#f4fbf8] px-3 py-1 text-[12px] font-semibold text-[#0a664b] transition-colors hover:bg-[#e5f5ee]"
            >
              Xem tất cả
              <ArrowRight className="size-3.5" aria-hidden="true" />
            </button>
          </div>

          <div
            role="group"
            aria-label="Lọc giao dịch theo trạng thái"
            className="mt-2.5 flex flex-wrap gap-1.5"
          >
            {filterOptions.map((filter) => {
              const isActive = txFilter === filter.id
              return (
                <button
                  key={filter.id}
                  type="button"
                  aria-pressed={isActive}
                  onClick={() => setTxFilter(filter.id)}
                  className={`rounded-full px-3 py-1 text-[12px] transition-colors tabular-nums ${
                    isActive
                      ? 'bg-[#0e7a5a] font-semibold text-white'
                      : 'bg-[#f2f5f4] font-medium text-[#455650] hover:bg-[#e7efec]'
                  }`}
                >
                  {filter.label} ({intFormatter.format(filter.count)})
                </button>
              )
            })}
          </div>

          <div className="mt-3 overflow-x-auto">
            {visibleOrders.length === 0 ? (
              <p
                role="status"
                className="rounded-xl bg-[#f7faf9] px-4 py-6 text-center text-sm text-[#5c6d67]"
              >
                Không có đơn nào
              </p>
            ) : (
              <table className="w-full min-w-[600px] border-collapse text-left text-[12px]">
                <thead>
                  <tr className="bg-[#f4f7f6] text-[12px] font-semibold text-[#52635c]">
                    <th
                      scope="col"
                      className="rounded-l-lg py-2 pr-2 pl-2.5 whitespace-nowrap"
                    >
                      Mã đơn
                    </th>
                    <th scope="col" className="px-2 py-2 whitespace-nowrap">
                      Kênh
                    </th>
                    <th
                      scope="col"
                      className="px-2 py-2 text-right whitespace-nowrap"
                    >
                      Số tiền
                    </th>
                    <th scope="col" className="px-2 py-2 whitespace-nowrap">
                      Trạng thái
                    </th>
                    <th scope="col" className="px-2 py-2 whitespace-nowrap">
                      Lý do
                    </th>
                    <th
                      scope="col"
                      className="rounded-r-lg py-2 pr-2.5 pl-2 text-right whitespace-nowrap"
                    >
                      Hành động
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#edf2f0]">
                  {visibleOrders.map((order) => {
                    const kind = getOverviewOrderKind(order)!
                    const amount = getOrderDisplayAmount(order)
                    const reason = rootCauseName(order.root_cause_code)
                    const actionLabel = kind === 'in_transit' ? 'Xem' : 'Xử lý'

                    return (
                      <tr
                        key={order.order_id}
                        className="transition-colors hover:bg-[#f8fcfb]"
                      >
                        <td className="py-2.5 pr-2 pl-2.5 font-mono text-[12px] font-semibold whitespace-nowrap text-[#12231d] tabular-nums">
                          {order.order_id}
                        </td>
                        <td className="px-2 py-2.5 whitespace-nowrap text-[#12231d]">
                          <span className="inline-flex items-center gap-1.5">
                            <ChannelBadge channelCode={order.channel_code} />
                            <span>{channelDisplayName(order.channel_code)}</span>
                          </span>
                        </td>
                        <td className="px-2 py-2.5 text-right font-semibold whitespace-nowrap text-[#12231d] tabular-nums">
                          {formatVnd(amount)}
                        </td>
                        <td className="px-2 py-2.5 whitespace-nowrap">
                          <StatusPill kind={kind} />
                        </td>
                        <td className="px-2 py-2.5 text-[#455650]">
                          <span
                            title={reason}
                            className="block max-w-[260px] truncate min-[1360px]:max-w-[170px] min-[1440px]:max-w-[210px] min-[1600px]:max-w-[270px]"
                          >
                            {reason}
                          </span>
                        </td>
                        <td className="py-2.5 pr-2.5 pl-2 text-right whitespace-nowrap">
                          <button
                            type="button"
                            onClick={() => onOpenOrder(order.order_id)}
                            aria-label={`${actionLabel} đơn ${order.order_id}`}
                            className="inline-flex h-7 min-w-[58px] items-center justify-center rounded-full bg-[#e4f5ee] px-3 text-[12px] font-semibold whitespace-nowrap text-[#0a5a43] transition-colors hover:bg-[#d2efe2]"
                          >
                            {actionLabel}
                          </button>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            )}
          </div>
        </section>

        <section
          aria-label="Doanh thu theo kênh"
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-[15px] font-semibold text-[#12231d]">
              Chỉ số theo kênh
            </h2>
            <button
              type="button"
              onClick={() => onNavigate('reports')}
              className="inline-flex items-center gap-1 text-[12px] font-semibold whitespace-nowrap text-[#0a664b] hover:underline"
            >
              Xem chi tiết
              <ArrowRight className="size-3.5" aria-hidden="true" />
            </button>
          </div>

          {sortedChannels.length === 0 ? (
            <p className="mt-4 text-sm text-[#5c6d67]">
              Chưa có dữ liệu doanh thu theo kênh.
            </p>
          ) : (
            <ul className="mt-3.5 flex flex-col gap-[14px]">
              {sortedChannels.map((channel, index) => {
                const percent =
                  totalRevenue > 0
                    ? (channel.gross_vnd / totalRevenue) * 100
                    : 0
                const barWidth =
                  channel.gross_vnd > 0 ? Math.max(4, Math.min(100, percent)) : 0
                const barColor =
                  CHANNEL_BAR_COLORS[index % CHANNEL_BAR_COLORS.length]
                const channelActionCount = actionNeededOrders.filter(
                  (order) => order.channel_code === channel.channel_code,
                ).length

                return (
                  <li key={channel.channel_code} className="flex flex-col gap-1">
                    <div className="flex items-center gap-2">
                    <span className="flex min-w-[96px] shrink-0 items-center gap-2">
                      <ChannelBadge channelCode={channel.channel_code} />
                      <span className="text-[13px] font-medium whitespace-nowrap text-[#12231d]">
                        {channelDisplayName(channel.channel_code)}
                      </span>
                    </span>
                    <span className="w-[78px] shrink-0 text-right text-[12px] font-semibold whitespace-nowrap text-[#12231d] tabular-nums">
                      {formatCompactVnd(channel.gross_vnd)}
                    </span>
                    <span className="w-[42px] shrink-0 text-right text-[12px] font-normal whitespace-nowrap text-[#5c6d67] tabular-nums">
                      {formatPercent(percent, channel.gross_vnd)}
                    </span>
                    <div
                      className="h-[6px] min-w-[48px] flex-1 overflow-hidden rounded-full bg-[#e6f3ed]"
                      aria-hidden="true"
                    >
                      <div
                        className="h-full rounded-full"
                        style={{
                          width: `${barWidth}%`,
                          backgroundColor: barColor,
                        }}
                      />
                    </div>
                    </div>
                    <p className="pl-[104px] text-[11.5px] text-muted-foreground tabular-nums">
                      Khớp {formatPercent(channel.match_rate * 100, channel.orders)}
                      {' · '}Phí thực{' '}
                      {channel.effective_fee_rate === null
                        ? 'chưa đủ dữ liệu'
                        : formatPercent(channel.effective_fee_rate * 100, 1)}
                      {' · '}Tiền về{' '}
                      {channel.avg_settlement_days === null
                        ? 'chưa đủ dữ liệu'
                        : `sau ${oneDecimalFormatter.format(channel.avg_settlement_days)} ngày`}
                      {' · '}
                      <span className={channelActionCount > 0 ? 'font-semibold text-status-danger-fg' : ''}>
                        {intFormatter.format(channelActionCount)} đơn cần xử lý
                      </span>
                    </p>
                  </li>
                )
              })}
            </ul>
          )}
        </section>
      </div>
    </div>
  )
}
