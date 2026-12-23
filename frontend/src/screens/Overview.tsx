import { useEffect, useState } from 'react'
import {
  ArrowRight,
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
import { ApiError, errorText } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import { DEFAULT_AS_OF_DATE, formatIsoDateToVn } from '@/domain/approval'
import type {
  Locale,
  Merchant,
  MerchantDashboard,
  OrderSummary,
} from '@/domain/types'
import {
  buildWeeklyCashflow,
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
import {
  CASHFLOW_CHART_COLORS,
  RECONCILIATION_SLICE_COLORS,
  getChannelBarColor,
} from '@/lib/designTokens'
import { DailySummaryCard } from '@/components/DailySummaryCard'
import { ChannelBadge } from '@/components/ui/channel-badge'
import { StatusPill } from '@/components/ui/status-pill'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

export interface OverviewProps {
  merchant: Merchant
  locale?: Locale
  asOfDate?: string
  onAsOfDateChange?: (asOfDate: string) => void
  onNavigate: (target: 'orders' | 'reports' | 'tasks') => void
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
const FALLBACK_LOAD_ERROR = 'Không thể tải dữ liệu tổng quan.'

const CASHFLOW_RANGE_IDS: readonly CashflowRange[] = ['8w', '12w', 'all']

const COPY = {
  vi: {
    loading: 'Đang tải dữ liệu tổng quan...',
    notFound: 'Chưa có dữ liệu mock cho cửa hàng này',
    loadError: FALLBACK_LOAD_ERROR,
    retry: 'Thử lại',
    noDashboard: 'Chưa có dữ liệu tổng quan cho cửa hàng này.',
    millionUnit: 'triệu',
    axisMillion: 'tr',
    ranges: {
      '8w': '8 tuần',
      '12w': '12 tuần',
      all: 'Tất cả',
    },
    tooltip: {
      revenue: 'Doanh thu:',
      reconciled: 'Đã đối soát:',
      pending: 'Đang chờ về:',
    },
    series: {
      revenue: 'Doanh thu',
      reconciled: 'Đã đối soát',
      pending: 'Đang chờ về',
    },
    donut: {
      sectionAria: 'Tỷ lệ đối soát',
      title: 'Tỷ lệ đối soát',
      reconciled: 'Đã đối soát',
      pending: 'Đang chờ về',
      actionNeeded: 'Cần xử lý',
      other: 'Chưa đối soát / khác',
      empty: 'Trống',
      centerLabel: 'Đã đối soát',
      chartAria: (
        reconciledPct: string,
        inTransitPct: string,
        actionNeededPct: string,
      ) =>
        `Biểu đồ tỷ lệ đối soát: ${reconciledPct} đã đối soát, ${inTransitPct} đang chờ về, ${actionNeededPct} cần xử lý`,
    },
    kpi: {
      sectionAria: 'Chỉ số tổng quan',
      revenueTitle: 'Doanh thu ghi nhận',
      ordersWord: (count: number) => {
        void count
        return 'đơn hàng'
      },
      reconciledTitle: 'Đã đối soát',
      ofTotalRevenue: 'tổng doanh thu',
      inTransitTitle: 'Đang chờ về',
      shortOrdersUnit: (count: number) => `${intFormatter.format(count)} đơn`,
      inTransitNote: 'trong hạn, không phải tiền mất',
      actionNeededTitle: 'Cần xử lý',
    },
    cashflow: {
      sectionAria: 'Dòng tiền theo tuần',
      title: 'Dòng tiền theo tuần',
      rangeAria: 'Chọn khoảng thời gian',
      empty: 'Chưa có dữ liệu đơn hàng theo tuần.',
      chartAria: (rangeLabel: string, asOfFormatted: string, weeks: number) =>
        `Biểu đồ dòng tiền theo tuần (${rangeLabel}), tính đến ${asOfFormatted}, gồm ${weeks} tuần`,
    },
    table: {
      sectionAria: 'Danh sách giao dịch cần đối soát',
      title: 'Danh sách giao dịch cần đối soát',
      viewAll: 'Xem tất cả',
      filterAria: 'Lọc giao dịch theo trạng thái',
      filters: {
        all: 'Tất cả',
        overpaid: 'Thu thừa của khách',
        underpaid: 'Chưa nhận đủ',
        in_transit: 'Đang về',
      },
      empty: 'Không có đơn nào',
      colOrderId: 'Mã đơn',
      colChannel: 'Kênh',
      colAmount: 'Số tiền',
      colStatus: 'Trạng thái',
      colReason: 'Lý do',
      colAction: 'Hành động',
      noAmountSr: 'Không có số tiền lệch được ghi nhận',
      actionView: 'Xem',
      actionHandle: 'Xử lý',
      actionAria: (label: string, orderId: string) => `${label} đơn ${orderId}`,
    },
    channels: {
      sectionAria: 'Doanh thu theo kênh',
      title: 'Doanh thu theo kênh',
      viewDetails: 'Xem chi tiết',
      empty: 'Chưa có dữ liệu doanh thu theo kênh.',
    },
  },
  en: {
    loading: 'Loading overview data...',
    notFound: 'No sample data for this shop yet.',
    loadError: 'Unable to load overview data.',
    retry: 'Retry',
    noDashboard: 'No overview data for this shop yet.',
    millionUnit: 'million',
    axisMillion: 'M',
    ranges: {
      '8w': '8 weeks',
      '12w': '12 weeks',
      all: 'All',
    },
    tooltip: {
      revenue: 'Revenue:',
      reconciled: 'Matched:',
      pending: 'In transit:',
    },
    series: {
      revenue: 'Revenue',
      reconciled: 'Matched',
      pending: 'In transit',
    },
    donut: {
      sectionAria: 'Reconciliation rate',
      title: 'Reconciliation rate',
      reconciled: 'Matched',
      pending: 'In transit',
      actionNeeded: 'Needs action',
      other: 'Unmatched / other',
      empty: 'Empty',
      centerLabel: 'Matched',
      chartAria: (
        reconciledPct: string,
        inTransitPct: string,
        actionNeededPct: string,
      ) =>
        `Reconciliation rate chart: ${reconciledPct} matched, ${inTransitPct} in transit, ${actionNeededPct} needs action`,
    },
    kpi: {
      sectionAria: 'Overview metrics',
      revenueTitle: 'Recorded revenue',
      ordersWord: (count: number) => (count === 1 ? 'order' : 'orders'),
      reconciledTitle: 'Matched',
      ofTotalRevenue: 'of total revenue',
      inTransitTitle: 'In transit',
      shortOrdersUnit: (count: number) =>
        `${intFormatter.format(count)} ${count === 1 ? 'order' : 'orders'}`,
      inTransitNote: 'within SLA, not a loss',
      actionNeededTitle: 'Needs action',
    },
    cashflow: {
      sectionAria: 'Weekly cashflow',
      title: 'Weekly cashflow',
      rangeAria: 'Select time range',
      empty: 'No weekly order data yet.',
      chartAria: (rangeLabel: string, asOfFormatted: string, weeks: number) =>
        `Weekly cashflow chart (${rangeLabel}), as of ${asOfFormatted}, ${weeks} ${weeks === 1 ? 'week' : 'weeks'}`,
    },
    table: {
      sectionAria: 'Transactions to reconcile',
      title: 'Transactions to reconcile',
      viewAll: 'View all',
      filterAria: 'Filter transactions by status',
      filters: {
        all: 'All',
        overpaid: 'Customer overpaid',
        underpaid: 'Not fully received',
        in_transit: 'In transit',
      },
      empty: 'No orders',
      colOrderId: 'Order ID',
      colChannel: 'Channel',
      colAmount: 'Amount',
      colStatus: 'Status',
      colReason: 'Reason',
      colAction: 'Action',
      noAmountSr: 'No discrepancy amount recorded',
      actionView: 'View',
      actionHandle: 'Handle',
      actionAria: (label: string, orderId: string) =>
        `${label} order ${orderId}`,
    },
    channels: {
      sectionAria: 'Revenue by channel',
      title: 'Revenue by channel',
      viewDetails: 'View details',
      empty: 'No revenue by channel data yet.',
    },
  },
} as const

const intFormatter = new Intl.NumberFormat('vi-VN')
const oneDecimalFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

function formatCompactVndParts(
  amount: number,
  locale: Locale = 'vi',
): { main: string; unit: string } {
  const abs = Math.abs(amount)
  const sign = amount < 0 ? '-' : ''
  if (abs >= 1_000_000) {
    return {
      main: `${sign}${oneDecimalFormatter.format(abs / 1_000_000)}`,
      unit: COPY[locale].millionUnit,
    }
  }
  return {
    main: `${sign}${intFormatter.format(Math.round(abs))}`,
    unit: '₫',
  }
}

function formatCompactVnd(amount: number, locale: Locale = 'vi'): string {
  const { main, unit } = formatCompactVndParts(amount, locale)
  return `${main} ${unit}`
}

function formatPercent(percent: number, rawAmount: number): string {
  if (!Number.isFinite(percent) || rawAmount === 0) return '0,0%'
  if (percent > 0 && percent < 0.05) return '<0,1%'
  return `${oneDecimalFormatter.format(percent)}%`
}

function formatYAxisTick(value: unknown, locale: Locale = 'vi'): string {
  const num = Number(value ?? 0)
  if (!Number.isFinite(num) || num === 0) return '0'
  if (num >= 1_000_000) {
    const millions = num / 1_000_000
    const unit = COPY[locale].axisMillion
    return Number.isInteger(millions)
      ? `${millions}${unit}`
      : `${oneDecimalFormatter.format(millions)}${unit}`
  }
  if (num >= 1_000) {
    return `${Math.round(num / 1_000)}k`
  }
  return `${Math.round(num)}`
}

function renderCashflowTooltip(props: TooltipContentProps, locale: Locale) {
  if (!props.active || !props.payload || props.payload.length === 0) {
    return null
  }
  const firstEntry = props.payload[0]
  const point = firstEntry?.payload as WeeklyCashflowPoint | undefined
  if (!point) return null
  const c = COPY[locale]

  return (
    <div className="min-w-[12.25rem] rounded-xl border border-[#e3ede8] bg-white px-3.5 py-2.5 text-[0.75rem] shadow-[0_8px_24px_-6px_rgb(16_80_60/0.18)]">
      <div className="mb-1.5 font-semibold text-[#12231d] tabular-nums">
        {point.tooltipLabel}
      </div>
      <dl className="space-y-1">
        <div className="flex items-center justify-between gap-4">
          <dt className="flex items-center gap-1.5 text-[#52635c]">
            <span
              className="inline-block h-[0.1875rem] w-3 shrink-0 rounded-full"
              style={{ backgroundColor: CASHFLOW_CHART_COLORS.revenue }}
              aria-hidden="true"
            />
            {c.tooltip.revenue}
          </dt>
          <dd className="font-bold text-[#12231d] tabular-nums">
            {formatCompactVnd(point.revenue, locale)}
          </dd>
        </div>
        <div className="flex items-center justify-between gap-4">
          <dt className="flex items-center gap-1.5 text-[#52635c]">
            <span
              className="inline-block h-0.5 w-3 shrink-0 rounded-full"
              style={{ backgroundColor: CASHFLOW_CHART_COLORS.reconciled }}
              aria-hidden="true"
            />
            {c.tooltip.reconciled}
          </dt>
          <dd className="font-bold text-[#12231d] tabular-nums">
            {formatCompactVnd(point.reconciled, locale)}
          </dd>
        </div>
        <div className="flex items-center justify-between gap-4">
          <dt className="flex items-center gap-1.5 text-[#52635c]">
            <span
              className="inline-block w-3 shrink-0 border-t-2 border-dashed"
              style={{ borderColor: CASHFLOW_CHART_COLORS.pending }}
              aria-hidden="true"
            />
            {c.tooltip.pending}
          </dt>
          <dd className="font-bold text-[#12231d] tabular-nums">
            {formatCompactVnd(point.pending, locale)}
          </dd>
        </div>
      </dl>
    </div>
  )
}

export function Overview({
  merchant,
  locale = 'vi',
  asOfDate = DEFAULT_AS_OF_DATE,
  onAsOfDateChange,
  onNavigate,
  onOpenOrder,
}: OverviewProps) {
  const revenueRepo = useRevenueRepository()
  const c = COPY[locale]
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
        setError(err instanceof Error ? err.message : FALLBACK_LOAD_ERROR)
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
          {c.loading}
        </CardContent>
      </Card>
    )
  }

  if (notFound) {
    return (
      <Card role="status">
        <CardContent className="text-sm text-muted-foreground">
          {c.notFound}
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Alert variant="destructive" className="border-destructive/40 bg-white">
        <CircleAlert aria-hidden="true" />
        <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
          <span>
            {error === FALLBACK_LOAD_ERROR
              ? c.loadError
              : errorText(error, locale)}
          </span>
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
            {c.retry}
          </Button>
        </AlertDescription>
      </Alert>
    )
  }

  if (!dashboard) {
    return (
      <Card role="status">
        <CardContent className="text-sm text-muted-foreground">
          {c.noDashboard}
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
    (sum, ch) => sum + ch.matched_vnd,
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

  const revenueParts = formatCompactVndParts(totalRevenue, locale)
  const reconciledParts = formatCompactVndParts(reconciledVnd, locale)
  const inTransitParts = formatCompactVndParts(inTransitVnd, locale)
  const actionNeededParts = formatCompactVndParts(actionNeededVnd, locale)

  const donutLegend: ReconciliationSlice[] = [
    {
      id: 'reconciled',
      label: c.donut.reconciled,
      value: reconciledVnd,
      percentLabel: reconciledPctLabel,
      color: RECONCILIATION_SLICE_COLORS.reconciled,
    },
    {
      id: 'pending',
      label: c.donut.pending,
      value: inTransitVnd,
      percentLabel: inTransitPctLabel,
      color: RECONCILIATION_SLICE_COLORS.pending,
    },
    {
      id: 'action_needed',
      label: c.donut.actionNeeded,
      value: actionNeededVnd,
      percentLabel: actionNeededPctLabel,
      color: RECONCILIATION_SLICE_COLORS.action_needed,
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
            label: c.donut.other,
            value: otherRemainderVnd,
            percentLabel: formatPercent(otherPct, otherRemainderVnd),
            color: RECONCILIATION_SLICE_COLORS.other,
          },
        ]
      : []),
  ].filter((slice) => slice.value > 0)
  const hasDonutData = donutChartData.length > 0

  const weeklyCashflow = buildWeeklyCashflow(orders, range, locale)
  const rangeLabel = c.ranges[range]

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
    { id: 'all', label: c.table.filters.all, count: openOrders.length },
    { id: 'overpaid', label: c.table.filters.overpaid, count: overpaidCount },
    {
      id: 'underpaid',
      label: c.table.filters.underpaid,
      count: underpaidCount,
    },
    {
      id: 'in_transit',
      label: c.table.filters.in_transit,
      count: inTransitCount,
    },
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
    <div className="@container space-y-[0.875rem]">
      {/* Proactive Daily Summary & Zalo/Email Alerts */}
      <DailySummaryCard
        merchant={merchant}
        orders={orders}
        locale={locale}
        onOpenOrder={onOpenOrder}
        onOpenTasks={() => onNavigate('tasks')}
        onAsOfDateChange={onAsOfDateChange}
      />

      {/* Row 1: 4 KPI cards */}
      <section
        aria-label={c.kpi.sectionAria}
        className="grid grid-cols-1 gap-3 sm:grid-cols-2 @[52rem]:grid-cols-4 xl:gap-[0.875rem]"
      >
        <article
          className={`${CARD_BASE} flex items-start gap-2.5 bg-white p-3.5 min-[1380px]:gap-3 min-[1380px]:p-4`}
        >
          <div
            className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-[#e3f6ee] text-[#0e7a5a]"
            aria-hidden="true"
          >
            <Wallet className="size-[1.125rem]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[0.8125rem] font-medium text-[#2c3e37]">
              {c.kpi.revenueTitle}
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[1.375rem] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[1.5rem] min-[1380px]:text-[1.625rem]">
              <span>{revenueParts.main}</span>
              <span className="text-[0.9375rem] font-normal text-[#12231d] xl:text-[1rem] min-[1380px]:text-[1.125rem]">
                {revenueParts.unit}
              </span>
            </p>
            <p className="mt-1.5 text-[0.71875rem] leading-snug text-[#52635c] tabular-nums min-[1380px]:text-[0.75rem]">
              <span className="font-semibold text-[#0a664b]">
                {intFormatter.format(totalChannelOrders)}
              </span>{' '}
              {c.kpi.ordersWord(totalChannelOrders)}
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
            <CircleCheck className="size-[1.125rem]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[0.8125rem] font-medium text-[#2c3e37]">
              {c.kpi.reconciledTitle}
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[1.375rem] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[1.5rem] min-[1380px]:text-[1.625rem]">
              <span>{reconciledParts.main}</span>
              <span className="text-[0.9375rem] font-normal text-[#12231d] xl:text-[1rem] min-[1380px]:text-[1.125rem]">
                {reconciledParts.unit}
              </span>
            </p>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-1 text-[0.71875rem] leading-snug tabular-nums min-[1380px]:text-[0.75rem]">
              <span className="font-bold text-[#0a664b]">
                {reconciledPctLabel}
              </span>
              <span className="text-[#52635c]">{c.kpi.ofTotalRevenue}</span>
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
            <Clock className="size-[1.125rem]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[0.8125rem] font-medium text-[#2c3e37]">
              {c.kpi.inTransitTitle}
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[1.375rem] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[1.5rem] min-[1380px]:text-[1.625rem]">
              <span>{inTransitParts.main}</span>
              <span className="text-[0.9375rem] font-normal text-[#12231d] xl:text-[1rem] min-[1380px]:text-[1.125rem]">
                {inTransitParts.unit}
              </span>
            </p>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-1 text-[0.71875rem] leading-snug tabular-nums min-[1380px]:text-[0.75rem]">
              <span className="font-semibold text-[#9a4a0c]">
                {inTransitPctLabel}
              </span>
              <span className="text-[#6b7a74]" aria-hidden="true">
                •
              </span>
              <span className="text-[#455650]">
                {c.kpi.shortOrdersUnit(inTransitOrders.length)}
              </span>
            </p>
            <p className="mt-0.5 text-[0.6875rem] leading-snug text-[#5c6d67]">
              {c.kpi.inTransitNote}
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
            <TriangleAlert className="size-[1.125rem]" strokeWidth={1.9} />
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="text-[0.8125rem] font-medium text-[#2c3e37]">
              {c.kpi.actionNeededTitle}
            </h2>
            <p className="mt-1 flex items-baseline gap-1 text-[1.375rem] leading-tight font-bold tracking-tight whitespace-nowrap text-[#12231d] tabular-nums xl:text-[1.5rem] min-[1380px]:text-[1.625rem]">
              <span>{actionNeededParts.main}</span>
              <span className="text-[0.9375rem] font-normal text-[#12231d] xl:text-[1rem] min-[1380px]:text-[1.125rem]">
                {actionNeededParts.unit}
              </span>
            </p>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-1 text-[0.71875rem] leading-snug tabular-nums min-[1380px]:text-[0.75rem]">
              <span className="font-semibold text-[#b91c1c]">
                {actionNeededPctLabel}
              </span>
              <span className="text-[#6b7a74]" aria-hidden="true">
                •
              </span>
              <span className="text-[#455650]">
                {c.kpi.shortOrdersUnit(actionNeededOrders.length)}
              </span>
            </p>
          </div>
        </article>
      </section>

      {/* Row 2: Weekly Cashflow (2/3) + Reconciliation Rate Donut (1/3) */}
      <div className="grid grid-cols-1 items-stretch gap-3 @[52rem]:grid-cols-[minmax(0,1fr)_minmax(19rem,34%)] xl:gap-[0.875rem]">
        <section
          aria-label={c.cashflow.sectionAria}
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-[0.9375rem] font-semibold text-[#12231d]">
              {c.cashflow.title}
            </h2>
            <div
              role="group"
              aria-label={c.cashflow.rangeAria}
              className="inline-flex items-center rounded-full bg-[#f1f5f3] p-0.5"
            >
              {CASHFLOW_RANGE_IDS.map((rangeId) => {
                const isActive = range === rangeId
                return (
                  <button
                    key={rangeId}
                    type="button"
                    aria-pressed={isActive}
                    onClick={() => setRange(rangeId)}
                    className={`rounded-full px-3 py-1 text-[0.75rem] transition-colors ${
                      isActive
                        ? 'bg-[#0e7a5a] font-semibold text-white'
                        : 'font-medium text-[#52635c] hover:text-[#12231d]'
                    }`}
                  >
                    {c.ranges[rangeId]}
                  </button>
                )
              })}
            </div>
          </div>

          <div className="mt-2 flex flex-wrap items-center justify-center gap-x-5 gap-y-1 text-[0.75rem] text-[#52635c]">
            <span className="inline-flex items-center gap-1.5">
              <span
                className="inline-block h-[0.1875rem] w-3.5 rounded-full"
                style={{ backgroundColor: CASHFLOW_CHART_COLORS.revenue }}
                aria-hidden="true"
              />
              {c.series.revenue}
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span
                className="inline-block h-0.5 w-3.5 rounded-full"
                style={{ backgroundColor: CASHFLOW_CHART_COLORS.reconciled }}
                aria-hidden="true"
              />
              {c.series.reconciled}
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span
                className="inline-block w-4 border-t-2 border-dashed"
                style={{ borderColor: CASHFLOW_CHART_COLORS.pending }}
                aria-hidden="true"
              />
              {c.series.pending}
            </span>
          </div>

          {weeklyCashflow.length === 0 ? (
            <div className="mt-2 flex h-[11rem] items-center justify-center text-sm text-[#6b7a74]">
              {c.cashflow.empty}
            </div>
          ) : (
            <div
              className="mt-1.5 h-[11rem] w-full"
              role="img"
              aria-label={c.cashflow.chartAria(
                rangeLabel,
                formatIsoDateToVn(asOfDate),
                weeklyCashflow.length,
              )}
            >
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart
                  data={weeklyCashflow}
                  margin={{ top: 10, right: 12, left: 0, bottom: 0 }}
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
                        stopColor={CASHFLOW_CHART_COLORS.revenue}
                        stopOpacity={0.22}
                      />
                      <stop
                        offset="100%"
                        stopColor={CASHFLOW_CHART_COLORS.revenue}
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
                        stopColor={CASHFLOW_CHART_COLORS.reconciled}
                        stopOpacity={0.32}
                      />
                      <stop
                        offset="100%"
                        stopColor={CASHFLOW_CHART_COLORS.reconciled}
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
                        stopColor={CASHFLOW_CHART_COLORS.pending}
                        stopOpacity={0.24}
                      />
                      <stop
                        offset="100%"
                        stopColor={CASHFLOW_CHART_COLORS.pending}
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
                    tick={{ fontSize: '0.6875rem', fill: '#5c6d67' }}
                    tickLine={false}
                    axisLine={{ stroke: '#e5eeea' }}
                    interval="preserveStartEnd"
                    minTickGap={16}
                    dy={4}
                  />
                  <YAxis
                    domain={[0, 'auto']}
                    tickCount={5}
                    tickFormatter={(value) => formatYAxisTick(value, locale)}
                    tick={{ fontSize: '0.6875rem', fill: '#5c6d67' }}
                    tickLine={false}
                    axisLine={false}
                    width="auto"
                  />
                  <Tooltip
                    content={(tooltipProps) =>
                      renderCashflowTooltip(tooltipProps, locale)
                    }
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
                    name={c.series.revenue}
                    stroke={CASHFLOW_CHART_COLORS.revenue}
                    strokeWidth={2.5}
                    fill="url(#dosanaRevenueGrad)"
                    isAnimationActive={false}
                    activeDot={{
                      r: 5,
                      fill: '#ffffff',
                      stroke: CASHFLOW_CHART_COLORS.revenue,
                      strokeWidth: 2.5,
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="reconciled"
                    name={c.series.reconciled}
                    stroke={CASHFLOW_CHART_COLORS.reconciled}
                    strokeWidth={2}
                    fill="url(#dosanaReconciledGrad)"
                    isAnimationActive={false}
                    activeDot={{
                      r: 4,
                      fill: '#ffffff',
                      stroke: CASHFLOW_CHART_COLORS.reconciled,
                      strokeWidth: 2,
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="pending"
                    name={c.series.pending}
                    stroke={CASHFLOW_CHART_COLORS.pending}
                    strokeWidth={2}
                    strokeDasharray="5 4"
                    fill="url(#dosanaPendingGrad)"
                    isAnimationActive={false}
                    activeDot={{
                      r: 4,
                      fill: '#ffffff',
                      stroke: CASHFLOW_CHART_COLORS.pending,
                      strokeWidth: 2,
                    }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        <section
          aria-label={c.donut.sectionAria}
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <h2 className="text-[0.9375rem] font-semibold text-[#12231d]">
            {c.donut.title}
          </h2>

          <div className="mt-2 flex flex-1 flex-wrap items-center justify-center gap-3 sm:flex-nowrap sm:justify-between xl:gap-4">
            <div
              className="relative size-[8.125rem] shrink-0"
              role="img"
              aria-label={c.donut.chartAria(
                reconciledPctLabel,
                inTransitPctLabel,
                actionNeededPctLabel,
              )}
            >
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={
                      hasDonutData
                        ? donutChartData
                        : [
                            {
                              id: 'empty',
                              label: c.donut.empty,
                              value: 1,
                              color: '#e6f3ed',
                            },
                          ]
                    }
                    dataKey="value"
                    nameKey="label"
                    cx="50%"
                    cy="50%"
                    innerRadius="71%"
                    outerRadius="95%"
                    startAngle={90}
                    endAngle={-270}
                    minAngle={hasDonutData ? 3 : 0}
                    paddingAngle={
                      hasDonutData && donutChartData.length > 1 ? 1.5 : 0
                    }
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
                <span className="text-[1.25rem] leading-none font-bold tracking-tight text-[#12231d] tabular-nums">
                  {reconciledPctLabel}
                </span>
                <span className="mt-1 text-[0.6875rem] font-medium whitespace-nowrap text-[#5c6d67]">
                  {c.donut.centerLabel}
                </span>
              </div>
            </div>

            <ul className="min-w-0 flex-1 space-y-2.5 text-[0.75rem]">
              {donutLegend.map((item) => (
                <li
                  key={item.id}
                  className="flex items-center justify-between gap-2 whitespace-nowrap"
                >
                  <span className="flex items-center gap-1.5 whitespace-nowrap text-[#2c3e37]">
                    <span
                      className="size-2.5 shrink-0 rounded-[0.125rem]"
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

      {/* Row 3: Pending Reconciliation Table + Revenue by Channel (2 columns only when the page has room) */}
      <div className="grid grid-cols-1 items-stretch gap-3 @[66rem]:grid-cols-[minmax(0,1fr)_minmax(20rem,32%)] xl:gap-[0.875rem]">
        <section
          aria-label={c.table.sectionAria}
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-[0.9375rem] font-semibold text-[#12231d]">
              {c.table.title}{' '}
              <span className="font-semibold tabular-nums">
                ({intFormatter.format(openOrders.length)})
              </span>
            </h2>
            <button
              type="button"
              onClick={() => onNavigate('orders')}
              className="inline-flex items-center gap-1.5 rounded-full border border-[#bfe3d4] bg-[#f4fbf8] px-3 py-1 text-[0.75rem] font-semibold text-[#0a664b] transition-colors hover:bg-[#e5f5ee]"
            >
              {c.table.viewAll}
              <ArrowRight className="size-3.5" aria-hidden="true" />
            </button>
          </div>

          <div
            role="group"
            aria-label={c.table.filterAria}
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
                  className={`rounded-full px-3 py-1 text-[0.75rem] transition-colors tabular-nums ${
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
                {c.table.empty}
              </p>
            ) : (
              <table className="w-full min-w-[37.5rem] border-collapse text-left text-[0.75rem]">
                <thead>
                  <tr className="bg-[#f4f7f6] text-[0.75rem] font-semibold text-[#52635c]">
                    <th
                      scope="col"
                      className="rounded-l-lg py-2 pr-2 pl-2.5 whitespace-nowrap"
                    >
                      {c.table.colOrderId}
                    </th>
                    <th scope="col" className="px-2 py-2 whitespace-nowrap">
                      {c.table.colChannel}
                    </th>
                    <th
                      scope="col"
                      className="px-2 py-2 text-right whitespace-nowrap"
                    >
                      {c.table.colAmount}
                    </th>
                    <th scope="col" className="px-2 py-2 whitespace-nowrap">
                      {c.table.colStatus}
                    </th>
                    <th scope="col" className="px-2 py-2 whitespace-nowrap">
                      {c.table.colReason}
                    </th>
                    <th
                      scope="col"
                      className="rounded-r-lg py-2 pr-2.5 pl-2 text-right whitespace-nowrap"
                    >
                      {c.table.colAction}
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#edf2f0]">
                  {visibleOrders.map((order) => {
                    const kind = getOverviewOrderKind(order)!
                    const isBookFix =
                      kind === 'underpaid' && order.open_exposure_vnd === 0
                    const amount = getOrderDisplayAmount(order)
                    const reason = rootCauseName(order.root_cause_code, locale)
                    const actionLabel =
                      kind === 'in_transit'
                        ? c.table.actionView
                        : c.table.actionHandle

                    const rowToneClass =
                      kind === 'overpaid'
                        ? 'bg-status-danger-bg/25 hover:bg-status-danger-bg/45'
                        : isBookFix
                          ? 'bg-status-info-bg/20 hover:bg-status-info-bg/35'
                          : kind === 'underpaid'
                            ? 'bg-status-warning-bg/25 hover:bg-status-warning-bg/45'
                            : 'hover:bg-surface-hover'
                    const amountToneClass =
                      kind === 'overpaid'
                        ? 'text-status-danger-fg'
                        : kind === 'underpaid' && !isBookFix
                          ? 'text-status-warning-fg'
                          : 'text-status-info-fg'

                    return (
                      <tr
                        key={order.order_id}
                        className={`transition-colors ${rowToneClass}`}
                      >
                        <td className="py-2.5 pr-2 pl-2.5 font-mono text-[0.75rem] font-semibold whitespace-nowrap text-[#12231d] tabular-nums">
                          {order.order_id}
                        </td>
                        <td className="px-2 py-2.5 whitespace-nowrap text-[#12231d]">
                          <span className="inline-flex items-center gap-1.5">
                            <ChannelBadge channelCode={order.channel_code} />
                            <span>
                              {channelDisplayName(order.channel_code)}
                            </span>
                          </span>
                        </td>
                        <td
                          className={`px-2 py-2.5 text-right font-semibold whitespace-nowrap tabular-nums ${amountToneClass}`}
                        >
                          {isBookFix ? (
                            <>
                              <span aria-hidden="true">—</span>
                              <span className="sr-only">
                                {c.table.noAmountSr}
                              </span>
                            </>
                          ) : (
                            formatVnd(amount)
                          )}
                        </td>
                        <td className="px-2 py-2.5 whitespace-nowrap">
                          <StatusPill
                            kind={isBookFix ? 'book_fix' : kind}
                            locale={locale}
                          />
                        </td>
                        <td className="px-2 py-2.5 text-[#455650]">
                          <span
                            title={reason}
                            className="block max-w-[16.25rem] truncate @[66rem]:max-w-[10.625rem] @[72rem]:max-w-[13.125rem] @[80rem]:max-w-[16.875rem]"
                          >
                            {reason}
                          </span>
                        </td>
                        <td className="py-2.5 pr-2.5 pl-2 text-right whitespace-nowrap">
                          <button
                            type="button"
                            onClick={() => onOpenOrder(order.order_id)}
                            aria-label={c.table.actionAria(
                              actionLabel,
                              order.order_id,
                            )}
                            className="inline-flex h-7 min-w-[3.625rem] items-center justify-center rounded-full bg-[#e4f5ee] px-3 text-[0.75rem] font-semibold whitespace-nowrap text-[#0a5a43] transition-colors hover:bg-[#d2efe2]"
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
          aria-label={c.channels.sectionAria}
          className={`${CARD_BASE} flex flex-col bg-white p-4`}
        >
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-[0.9375rem] font-semibold text-[#12231d]">
              {c.channels.title}
            </h2>
            <button
              type="button"
              onClick={() => onNavigate('reports')}
              className="inline-flex items-center gap-1 text-[0.75rem] font-semibold whitespace-nowrap text-[#0a664b] hover:underline"
            >
              {c.channels.viewDetails}
              <ArrowRight className="size-3.5" aria-hidden="true" />
            </button>
          </div>

          {sortedChannels.length === 0 ? (
            <p className="mt-4 text-sm text-[#5c6d67]">{c.channels.empty}</p>
          ) : (
            <ul className="mt-3.5 flex flex-col gap-[0.875rem]">
              {sortedChannels.map((channel) => {
                const percent =
                  totalRevenue > 0
                    ? (channel.gross_vnd / totalRevenue) * 100
                    : 0
                const barWidth =
                  channel.gross_vnd > 0
                    ? Math.max(4, Math.min(100, percent))
                    : 0
                const barColor = getChannelBarColor(channel.channel_code)

                return (
                  <li
                    key={channel.channel_code}
                    className="flex items-center gap-2"
                  >
                    <span className="flex min-w-[6rem] shrink-0 items-center gap-2">
                      <ChannelBadge channelCode={channel.channel_code} />
                      <span className="text-[0.8125rem] font-medium whitespace-nowrap text-[#12231d]">
                        {channelDisplayName(channel.channel_code)}
                      </span>
                    </span>
                    <span className="w-[4.875rem] shrink-0 text-right text-[0.75rem] font-semibold whitespace-nowrap text-[#12231d] tabular-nums">
                      {formatCompactVnd(channel.gross_vnd, locale)}
                    </span>
                    <span className="w-[2.625rem] shrink-0 text-right text-[0.75rem] font-normal whitespace-nowrap text-[#5c6d67] tabular-nums">
                      {formatPercent(percent, channel.gross_vnd)}
                    </span>
                    <div
                      className="h-[0.375rem] min-w-[3rem] flex-1 overflow-hidden rounded-full bg-surface-border-subtle"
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
