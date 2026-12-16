import { useEffect, useState } from 'react'
import {
  ArrowRight,
  CircleAlert,
  CircleCheck,
  Clock,
  Globe,
  LayoutGrid,
  ShoppingBag,
  Store,
  TriangleAlert,
  Truck,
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
import {
  ApiError,
  getDashboard,
  getOrders,
  type Merchant,
  type MerchantDashboard,
  type OrderSummary,
} from '../apiClient.ts'
import { formatVnd, rootCauseName } from '../rootCauses.ts'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

export interface OverviewProps {
  merchant: Merchant
  onNavigate: (target: 'orders' | 'reports') => void
  onOpenOrder: (orderId: string) => void
}

export type OverviewOrderKind = 'overpaid' | 'underpaid' | 'in_transit'

type CashflowRange = '8w' | '12w' | 'all'
type TransactionFilter = 'all' | OverviewOrderKind

interface WeeklyCashflowPoint {
  weekKey: string
  axisLabel: string
  tooltipLabel: string
  revenue: number
  reconciled: number
  pending: number
}

interface ReconciliationSlice {
  id: 'reconciled' | 'pending' | 'action_needed'
  label: string
  value: number
  percentLabel: string
  color: string
}

const CARD_BASE =
  'rounded-[16px] shadow-[0_1px_2px_rgb(0_0_0/0.04),0_8px_24px_-12px_rgb(16_80_60/0.12)]'

const CASHFLOW_RANGES: readonly { id: CashflowRange; label: string }[] = [
  { id: '8w', label: '8 tuần' },
  { id: '12w', label: '12 tuần' },
  { id: 'all', label: 'Tất cả' },
]

const CHANNEL_BAR_COLORS = [
  '#0e7a5a',
  '#25b482',
  '#6ad7ae',
  '#a4e6cb',
  '#ccefe0',
] as const

const CUTOFF_DATE_UTC = new Date(Date.UTC(2026, 11, 2)) // 02/12/2026
const DAY_MS = 86_400_000
const WEEK_MS = 7 * DAY_MS

const intFormatter = new Intl.NumberFormat('vi-VN')
const oneDecimalFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

const ORDER_KIND_RANK: Record<OverviewOrderKind, number> = {
  overpaid: 0,
  underpaid: 1,
  in_transit: 2,
}

export function isActionNeededOrder(order: OrderSummary): boolean {
  return (
    order.open_exposure_vnd !== 0 &&
    order.root_cause_code !== 'IN_TRANSIT' &&
    order.approval_status !== 'APPROVED' &&
    order.approval_status !== 'REJECTED'
  )
}

export function getOverviewOrderKind(
  order: OrderSummary,
): OverviewOrderKind | null {
  if (order.root_cause_code === 'IN_TRANSIT') return 'in_transit'
  if (!isActionNeededOrder(order)) return null
  return order.open_exposure_vnd < 0 ? 'overpaid' : 'underpaid'
}

export function getOrderDisplayAmount(order: OrderSummary): number {
  return order.root_cause_code === 'IN_TRANSIT'
    ? order.customer_payable_vnd
    : Math.abs(order.open_exposure_vnd)
}

export function getSortedOpenOrders(
  orders: readonly OrderSummary[],
): OrderSummary[] {
  return orders
    .filter((order) => getOverviewOrderKind(order) !== null)
    .sort((a, b) => {
      const kindA = getOverviewOrderKind(a)!
      const kindB = getOverviewOrderKind(b)!
      const rankDiff = ORDER_KIND_RANK[kindA] - ORDER_KIND_RANK[kindB]
      if (rankDiff !== 0) return rankDiff
      const amountDiff = getOrderDisplayAmount(b) - getOrderDisplayAmount(a)
      if (amountDiff !== 0) return amountDiff
      return a.order_id.localeCompare(b.order_id)
    })
}

export function channelDisplayName(channelCode: string): string {
  switch (channelCode.toUpperCase()) {
    case 'POS':
      return 'POS'
    case 'WEB':
      return 'Website'
    case 'SHOPEE':
      return 'Shopee'
    case 'TIKTOK':
      return 'TikTok Shop'
    case 'LAZADA':
      return 'Lazada'
    case 'GRAB':
      return 'GrabFood'
    case 'SFOOD':
      return 'ShopeeFood'
    default:
      return channelCode
  }
}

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

function parseOrderDateUtc(orderTime: string): Date | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(orderTime)
  if (!match) return null
  const year = Number(match[1])
  const month = Number(match[2])
  const day = Number(match[3])
  return new Date(Date.UTC(year, month - 1, day))
}

function getIsoWeekMondayUtc(dateUtc: Date): Date {
  const day = dateUtc.getUTCDay()
  const diffToMonday = day === 0 ? -6 : 1 - day
  return new Date(
    Date.UTC(
      dateUtc.getUTCFullYear(),
      dateUtc.getUTCMonth(),
      dateUtc.getUTCDate() + diffToMonday,
    ),
  )
}

function getIsoWeekInfo(mondayUtc: Date): { year: number; week: number } {
  const thursday = new Date(mondayUtc.getTime() + 3 * DAY_MS)
  const isoYear = thursday.getUTCFullYear()
  const jan4 = new Date(Date.UTC(isoYear, 0, 4))
  const week1Monday = getIsoWeekMondayUtc(jan4)
  const week =
    Math.round((mondayUtc.getTime() - week1Monday.getTime()) / WEEK_MS) + 1
  return { year: isoYear, week }
}

function formatDayMonthUtc(dateUtc: Date): string {
  const dd = String(dateUtc.getUTCDate()).padStart(2, '0')
  const mm = String(dateUtc.getUTCMonth() + 1).padStart(2, '0')
  return `${dd}/${mm}`
}

function buildWeeklyCashflow(
  orders: readonly OrderSummary[],
  range: CashflowRange,
): WeeklyCashflowPoint[] {
  if (orders.length === 0) return []

  const cutoffMonday = getIsoWeekMondayUtc(CUTOFF_DATE_UTC)
  const bucketMap = new Map<
    number,
    { revenue: number; reconciled: number; pending: number }
  >()

  let earliestMondayMs = cutoffMonday.getTime()
  let latestMondayMs = cutoffMonday.getTime()

  for (const order of orders) {
    const parsed = parseOrderDateUtc(order.order_time)
    if (!parsed) continue
    const mondayMs = getIsoWeekMondayUtc(parsed).getTime()
    if (mondayMs < earliestMondayMs) earliestMondayMs = mondayMs
    if (mondayMs > latestMondayMs) latestMondayMs = mondayMs

    const existing = bucketMap.get(mondayMs) ?? {
      revenue: 0,
      reconciled: 0,
      pending: 0,
    }

    existing.revenue += order.customer_payable_vnd
    if (order.root_cause_code === 'IN_TRANSIT') {
      existing.pending += order.customer_payable_vnd
    } else if (order.open_exposure_vnd === 0) {
      existing.reconciled += order.customer_payable_vnd
    }

    bucketMap.set(mondayMs, existing)
  }

  const endMondayMs =
    range === 'all'
      ? Math.max(cutoffMonday.getTime(), latestMondayMs)
      : cutoffMonday.getTime()

  let startMondayMs: number
  if (range === '8w') {
    startMondayMs = endMondayMs - 7 * WEEK_MS
  } else if (range === '12w') {
    startMondayMs = endMondayMs - 11 * WEEK_MS
  } else {
    startMondayMs = earliestMondayMs
  }

  const points: WeeklyCashflowPoint[] = []
  for (let ms = startMondayMs; ms <= endMondayMs; ms += WEEK_MS) {
    const mondayUtc = new Date(ms)
    const sundayUtc = new Date(ms + 6 * DAY_MS)
    const { year, week } = getIsoWeekInfo(mondayUtc)
    const totals = bucketMap.get(ms) ?? {
      revenue: 0,
      reconciled: 0,
      pending: 0,
    }
    const startLabel = formatDayMonthUtc(mondayUtc)
    const endLabel = formatDayMonthUtc(sundayUtc)

    points.push({
      weekKey: `${year}-W${String(week).padStart(2, '0')}`,
      axisLabel: startLabel,
      tooltipLabel: `Tuần ${week} (${startLabel} – ${endLabel})`,
      revenue: totals.revenue,
      reconciled: totals.reconciled,
      pending: totals.pending,
    })
  }

  return points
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

function ChannelIcon({ channelCode }: { channelCode: string }) {
  switch (channelCode.toUpperCase()) {
    case 'SHOPEE':
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#ee4d2d] text-white"
          aria-hidden="true"
        >
          <ShoppingBag className="size-3" strokeWidth={2.2} />
        </span>
      )
    case 'TIKTOK':
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#111827] text-white"
          aria-hidden="true"
        >
          <svg viewBox="0 0 16 16" className="size-3 fill-current">
            <path d="M10.8 2.5c.3 1.4 1.3 2.4 2.7 2.6v1.9a4.7 4.7 0 0 1-2.7-.9v4.1a3.8 3.8 0 1 1-3.3-3.8v2a1.9 1.9 0 1 0 1.4 1.8V2.5h1.9Z" />
          </svg>
        </span>
      )
    case 'LAZADA':
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#0f146d] text-white"
          aria-hidden="true"
        >
          <ShoppingBag className="size-3" strokeWidth={2.2} />
        </span>
      )
    case 'GRAB':
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#00b14f] text-white"
          aria-hidden="true"
        >
          <Truck className="size-3" strokeWidth={2} />
        </span>
      )
    case 'SFOOD':
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#ee4d2d] text-white"
          aria-hidden="true"
        >
          <Truck className="size-3" strokeWidth={2} />
        </span>
      )
    case 'WEB':
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#e3f6ee] text-[#0e7a5a]"
          aria-hidden="true"
        >
          <Globe className="size-3" strokeWidth={2} />
        </span>
      )
    case 'POS':
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#e3f6ee] text-[#0e7a5a]"
          aria-hidden="true"
        >
          <Store className="size-3" strokeWidth={2} />
        </span>
      )
    default:
      return (
        <span
          className="inline-flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-[#e3f6ee] text-[#0e7a5a]"
          aria-hidden="true"
        >
          <LayoutGrid className="size-3" strokeWidth={2} />
        </span>
      )
  }
}

export function StatusPill({ kind }: { kind: OverviewOrderKind }) {
  switch (kind) {
    case 'overpaid':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-[#feeceb] px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-[#b91c1c]">
          <CircleAlert
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          Thu thừa của khách
        </span>
      )
    case 'underpaid':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-[#fff3e0] px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-[#9a4a0c]">
          <TriangleAlert
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          Chưa nhận đủ
        </span>
      )
    case 'in_transit':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-[#e7f1ff] px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-[#1d4ed8]">
          <Clock
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          Đang về
        </span>
      )
  }
}

export function Overview({ merchant, onNavigate, onOpenOrder }: OverviewProps) {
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
      getDashboard(merchant.merchant_id, controller.signal),
      getOrders(merchant.merchant_id, controller.signal),
    ])
      .then(([dashData, ordersData]) => {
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
  }, [merchant.merchant_id, retryCount])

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

  const donutChartData = donutLegend.filter((slice) => slice.value > 0)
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

  const sortedChannels = [...dashboard.channels].sort(
    (a, b) => b.gross_vnd - a.gross_vnd,
  )

  return (
    <div className="space-y-[14px]">
      {/* Row 1: 4 KPI cards */}
      <section
        aria-label="Chỉ số tổng quan"
        className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4 xl:gap-[14px]"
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
              Doanh thu ghi nhận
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
              Đã đối soát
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
              <span className="text-[#52635c]">tổng doanh thu</span>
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
              Cần xử lý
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
                            <ChannelIcon channelCode={order.channel_code} />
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
              Doanh thu theo kênh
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

                return (
                  <li
                    key={channel.channel_code}
                    className="flex items-center gap-2"
                  >
                    <span className="flex min-w-[96px] shrink-0 items-center gap-2">
                      <ChannelIcon channelCode={channel.channel_code} />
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
