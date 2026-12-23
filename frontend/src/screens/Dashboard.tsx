import { useEffect, useState } from 'react'
import {
  ArrowDownLeft,
  ArrowUpRight,
  ChartColumn,
  CircleAlert,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { ApiError, errorText } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import { formatVnd } from '@/domain/rootCauses'
import type {
  AgeingBucket,
  BusinessType,
  Locale,
  Merchant,
  MerchantDashboard,
  NonRevenueCreditKind,
} from '@/domain/types'
import { MockNotice } from '@/components/MockNotice'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ChannelTag } from '@/components/ui/channel-badge'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableFooter,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

const FALLBACK_LOAD_ERROR = 'Không thể tải dữ liệu tổng quan đối soát.'

const BUSINESS_TYPE_LABEL: Record<Locale, Record<BusinessType, string>> = {
  vi: {
    company: 'Doanh nghiệp',
    household: 'Hộ kinh doanh',
  },
  en: {
    company: 'Company',
    household: 'Household business',
  },
}

const AGEING_BUCKET_LABEL: Record<Locale, Record<AgeingBucket, string>> = {
  vi: {
    '0-7': '0–7 ngày',
    '8-14': '8–14 ngày',
    '15-30': '15–30 ngày',
    '>30': '>30 ngày',
  },
  en: {
    '0-7': '0–7 days',
    '8-14': '8–14 days',
    '15-30': '15–30 days',
    '>30': '>30 days',
  },
}

const NON_REVENUE_KIND_LABEL: Record<
  Locale,
  Record<NonRevenueCreditKind, string>
> = {
  vi: {
    interest: 'Lãi tiền gửi',
    account_fee: 'Phí tài khoản',
    owner_capital: 'Vốn chủ sở hữu',
  },
  en: {
    interest: 'Deposit interest',
    account_fee: 'Account fee',
    owner_capital: 'Owner capital',
  },
}

const COPY = {
  vi: {
    fallbackLoadError: FALLBACK_LOAD_ERROR,
    merchantSectionAria: 'Thông tin cửa hàng đã chọn',
    salesChannels: 'Kênh bán hàng',
    channelListAria: 'Danh sách mã kênh',
    loading: 'Đang tải tổng quan đối soát...',
    notFoundLive: 'Chưa có dữ liệu tổng quan cho cửa hàng này.',
    notFoundMock: 'Chưa có dữ liệu mock cho cửa hàng này',
    retry: 'Thử lại',
    byChannelAria: 'Tổng quan theo kênh',
    byChannelTitle: 'Tổng quan theo kênh',
    noChannels: 'Chưa có dữ liệu kênh bán hàng cho cửa hàng này.',
    channelAria: (code: string) => `Kênh ${code}`,
    ordersCount: (n: number) => `${intFormatter.format(n)} đơn`,
    matchRate: 'Tỷ lệ khớp',
    grossRevenue: 'Doanh thu gộp',
    deductionsAndFees: 'Khấu trừ & phí',
    effectiveFeeRate: 'Tỷ lệ phí thực tế',
    avgSettlement: 'Đối soát trung bình',
    settlementDays: (days: number) => `${daysFormatter.format(days)} ngày`,
    openDiscrepancies: 'Sai lệch đang mở',
    openExposure: 'Giá trị sai lệch mở',
    totalOpenAria: 'Tổng sai lệch đang mở',
    totalOpenDiscrepancies: 'Tổng sai lệch đang mở',
    totalOpenExposure: 'Tổng giá trị sai lệch mở',
    ageingAria: 'Tuổi nợ',
    ageingTitle: 'Tuổi nợ',
    noAgeing: 'Chưa có dữ liệu tuổi nợ.',
    ageingChartAria: 'Biểu đồ giá trị sai lệch mở theo nhóm tuổi nợ',
    ageingBucketCol: 'Nhóm tuổi nợ',
    totalRow: 'Tổng cộng',
    nonRevenueAria: 'Báo có phi doanh thu',
    nonRevenueTitle: 'Báo có phi doanh thu',
    nonRevenueDesc:
      'Tách biệt khỏi doanh thu bán hàng — không cộng vào doanh thu gộp.',
    noNonRevenue: 'Không có khoản báo có phi doanh thu nào.',
    kindCol: 'Phân loại',
    descriptionCol: 'Diễn giải',
    amountCol: 'Số tiền',
    totalNonRevenue: 'Tổng báo có phi doanh thu',
    exposureOverpaidSr: 'Thu thừa của khách: ',
    exposureShortageSr: 'Chưa nhận đủ: ',
    exposureBalancedSr: 'Không lệch: ',
    nonRevFeeSr: 'Khoản phí: ',
    nonRevIncomeSr: 'Tiền vào: ',
  },
  en: {
    fallbackLoadError: 'Unable to load reconciliation overview data.',
    merchantSectionAria: 'Selected shop details',
    salesChannels: 'Sales channels',
    channelListAria: 'Channel code list',
    loading: 'Loading reconciliation overview...',
    notFoundLive: 'No overview data for this shop yet.',
    notFoundMock: 'No sample data for this shop yet.',
    retry: 'Retry',
    byChannelAria: 'Overview by channel',
    byChannelTitle: 'Overview by channel',
    noChannels: 'No sales channel data for this shop yet.',
    channelAria: (code: string) => `Channel ${code}`,
    ordersCount: (n: number) =>
      `${intFormatter.format(n)} ${n === 1 ? 'order' : 'orders'}`,
    matchRate: 'Match rate',
    grossRevenue: 'Gross revenue',
    deductionsAndFees: 'Deductions & fees',
    effectiveFeeRate: 'Effective fee rate',
    avgSettlement: 'Avg. settlement time',
    settlementDays: (days: number) =>
      `${daysFormatter.format(days)} ${days === 1 ? 'day' : 'days'}`,
    openDiscrepancies: 'Open discrepancies',
    openExposure: 'Open discrepancy value',
    totalOpenAria: 'Total open discrepancies',
    totalOpenDiscrepancies: 'Total open discrepancies',
    totalOpenExposure: 'Total open discrepancy value',
    ageingAria: 'Ageing',
    ageingTitle: 'Ageing',
    noAgeing: 'No ageing data yet.',
    ageingChartAria: 'Bar chart of open discrepancy by ageing bucket',
    ageingBucketCol: 'Ageing bucket',
    totalRow: 'Total',
    nonRevenueAria: 'Non-revenue credits',
    nonRevenueTitle: 'Non-revenue credits',
    nonRevenueDesc:
      'Separated from sales revenue — excluded from gross revenue.',
    noNonRevenue: 'No non-revenue credits.',
    kindCol: 'Type',
    descriptionCol: 'Description',
    amountCol: 'Amount',
    totalNonRevenue: 'Total non-revenue credits',
    exposureOverpaidSr: 'Customer overpaid: ',
    exposureShortageSr: 'Not fully received: ',
    exposureBalancedSr: 'Balanced: ',
    nonRevFeeSr: 'Fee: ',
    nonRevIncomeSr: 'Money in: ',
  },
} as const

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})
const daysFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

function channelCardTopBorderClass(channelCode: string): string {
  switch (channelCode.toUpperCase()) {
    case 'SHOPEE':
    case 'SFOOD':
      return 'border-t-2 border-t-channel-shopee'
    case 'TIKTOK':
      return 'border-t-2 border-t-channel-tiktok'
    case 'LAZADA':
      return 'border-t-2 border-t-channel-lazada'
    case 'GRAB':
      return 'border-t-2 border-t-channel-grab'
    case 'WEB':
      return 'border-t-2 border-t-sky-600'
    case 'POS':
      return 'border-t-2 border-t-brand'
    default:
      return 'border-t-2 border-t-surface-border'
  }
}

function matchRateStyles(rate: number): { text: string; bar: string } {
  if (rate >= 0.9) {
    return { text: 'text-status-success-fg', bar: 'bg-status-success-fg' }
  }
  if (rate >= 0.75) {
    return { text: 'text-status-warning-fg', bar: 'bg-status-warning-fg' }
  }
  return { text: 'text-status-danger-fg', bar: 'bg-status-danger-fg' }
}

function exposureSignTextClass(amountVnd: number): string {
  if (amountVnd < 0) return 'font-bold text-status-danger-fg'
  if (amountVnd > 0) return 'font-bold text-status-warning-fg'
  return 'font-normal text-ink-muted'
}

function discrepancyCountClass(count: number, exposureVnd: number): string {
  if (count === 0) return 'font-normal text-ink-muted'
  if (exposureVnd < 0) return 'font-bold text-status-danger-fg'
  return 'font-bold text-status-warning-fg'
}

const AGEING_BUCKET_STYLE: Record<
  AgeingBucket,
  { chartFill: string; dot: string; pill: string }
> = {
  '0-7': {
    chartFill: 'var(--status-info-fg)',
    dot: 'bg-status-info-fg',
    pill: 'bg-status-info-bg text-status-info-fg',
  },
  '8-14': {
    chartFill: 'var(--status-warning-fg)',
    dot: 'bg-status-warning-fg',
    pill: 'bg-status-warning-bg text-status-warning-fg',
  },
  '15-30': {
    chartFill: 'var(--channel-shopee)',
    dot: 'bg-channel-shopee',
    pill: 'bg-orange-100 text-orange-900',
  },
  '>30': {
    chartFill: 'var(--status-danger-fg)',
    dot: 'bg-status-danger-fg',
    pill: 'bg-status-danger-bg text-status-danger-fg',
  },
}

const NON_REVENUE_KIND_PILL: Record<NonRevenueCreditKind, string> = {
  interest: 'bg-status-success-bg text-status-success-fg',
  account_fee: 'bg-status-danger-bg text-status-danger-fg',
  owner_capital: 'bg-status-info-bg text-status-info-fg',
}

function formatVndAxis(amount: number, locale: Locale = 'vi'): string {
  if (Math.abs(amount) >= 1_000_000) {
    return locale === 'en'
      ? `${daysFormatter.format(amount / 1_000_000)}M ₫`
      : `${daysFormatter.format(amount / 1_000_000)} tr ₫`
  }
  if (Math.abs(amount) >= 1_000) {
    return `${intFormatter.format(Math.round(amount / 1_000))}k ₫`
  }
  return `${intFormatter.format(amount)} ₫`
}

interface DashboardProps {
  merchant: Merchant
  locale?: Locale
}

export function Dashboard({ merchant, locale = 'vi' }: DashboardProps) {
  const c = COPY[locale]
  const revenueRepo = useRevenueRepository()
  const [data, setData] = useState<MerchantDashboard | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getDashboard(merchant.merchant_id, controller.signal)
      .then((result) => {
        setData(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        if (err instanceof ApiError && err.status === 404) {
          setData(null)
          setNotFound(true)
          setError(null)
          return
        }
        setData(null)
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

  const totalOpenDiscrepancies = data
    ? data.channels.reduce((sum, ch) => sum + ch.open_discrepancies, 0)
    : 0
  const totalOpenExposureVnd = data
    ? data.channels.reduce((sum, ch) => sum + ch.open_exposure_vnd, 0)
    : 0
  const totalAgeingExposureVnd = data
    ? data.ageing.reduce((sum, row) => sum + row.exposure_vnd, 0)
    : 0
  const totalNonRevenueVnd = data
    ? data.non_revenue_credits.reduce((sum, item) => sum + item.amount_vnd, 0)
    : 0

  const ageingChartData = data
    ? data.ageing.map((row) => ({
        bucket: row.bucket,
        label: AGEING_BUCKET_LABEL[locale][row.bucket] ?? row.bucket,
        exposure_vnd: row.exposure_vnd,
      }))
    : []

  const renderedError =
    error === null
      ? null
      : error === FALLBACK_LOAD_ERROR
        ? c.fallbackLoadError
        : errorText(error, locale)

  return (
    <div className="space-y-4">
      <section aria-label={c.merchantSectionAria}>
        <Card>
          <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-3">
            <div className="space-y-1">
              <p className="font-mono text-xs text-muted-foreground">
                {merchant.merchant_id}
              </p>
              <h2 className="text-xl font-semibold tracking-tight text-foreground">
                {merchant.trade_name}
              </h2>
            </div>
            <Badge
              variant="secondary"
              className={
                merchant.business_type === 'company'
                  ? 'bg-blue-100 text-blue-800'
                  : 'bg-amber-100 text-amber-900'
              }
            >
              {BUSINESS_TYPE_LABEL[locale][merchant.business_type] ??
                merchant.business_type}
            </Badge>
          </CardHeader>

          <CardContent className="space-y-2">
            <p className="text-xs font-semibold text-muted-foreground">
              {c.salesChannels}
            </p>
            <ul
              className="flex flex-wrap gap-2"
              aria-label={c.channelListAria}
            >
              {merchant.channels.map((channel) => (
                <li key={channel}>
                  <ChannelTag channelCode={channel} />
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </section>

      <MockNotice locale={locale} />

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            {c.loading}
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
      )}

      {!loading && !notFound && !error && data && (
        <>
          <section aria-label={c.byChannelAria}>
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    {c.byChannelTitle}
                  </h3>
                </CardTitle>
              </CardHeader>

              <CardContent className="space-y-4">
                {data.channels.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    {c.noChannels}
                  </p>
                ) : (
                  <>
                    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                      {data.channels.map((ch) => {
                        const rateStyle = matchRateStyles(ch.match_rate)
                        const barWidthPct = Math.max(
                          0,
                          Math.min(100, ch.match_rate * 100),
                        )

                        return (
                          <article
                            key={ch.channel_code}
                            aria-label={c.channelAria(ch.channel_code)}
                          >
                            <Card
                              size="sm"
                              className={`h-full bg-surface-subtle/70 ${channelCardTopBorderClass(ch.channel_code)}`}
                            >
                              <CardHeader className="flex flex-row items-center justify-between gap-2 pb-1">
                                <ChannelTag channelCode={ch.channel_code} />
                                <span className="text-xs font-semibold text-ink-muted tabular-nums">
                                  {c.ordersCount(ch.orders)}
                                </span>
                              </CardHeader>

                              <CardContent>
                                <dl className="space-y-1.5 text-sm">
                                  <div className="flex items-baseline justify-between gap-3">
                                    <dt className="text-ink-muted">
                                      {c.matchRate}
                                    </dt>
                                    <dd
                                      className={`text-right font-semibold tabular-nums ${rateStyle.text}`}
                                    >
                                      {percentFormatter.format(ch.match_rate)}
                                    </dd>
                                  </div>
                                  <div
                                    className="h-1.5 overflow-hidden rounded-full bg-surface-border-subtle"
                                    aria-hidden="true"
                                  >
                                    <div
                                      className={`h-full rounded-full ${rateStyle.bar}`}
                                      style={{ width: `${barWidthPct}%` }}
                                    />
                                  </div>
                                  <div className="flex items-baseline justify-between gap-3">
                                    <dt className="text-ink-muted">
                                      {c.grossRevenue}
                                    </dt>
                                    <dd className="text-right font-semibold text-ink tabular-nums">
                                      {formatVnd(ch.gross_vnd)}
                                    </dd>
                                  </div>
                                  <div className="flex items-baseline justify-between gap-3">
                                    <dt className="text-ink-muted">
                                      {c.deductionsAndFees}
                                    </dt>
                                    <dd className="text-right font-semibold text-ink tabular-nums">
                                      {formatVnd(ch.deductions_vnd)}
                                    </dd>
                                  </div>
                                  <div className="flex items-baseline justify-between gap-3">
                                    <dt className="text-ink-muted">
                                      {c.effectiveFeeRate}
                                    </dt>
                                    <dd className="text-right font-semibold text-ink tabular-nums">
                                      {typeof ch.effective_fee_rate === 'number'
                                        ? percentFormatter.format(
                                            ch.effective_fee_rate,
                                          )
                                        : '—'}
                                    </dd>
                                  </div>
                                  <div className="flex items-baseline justify-between gap-3">
                                    <dt className="text-ink-muted">
                                      {c.avgSettlement}
                                    </dt>
                                    <dd className="text-right font-semibold text-ink tabular-nums">
                                      {typeof ch.avg_settlement_days ===
                                      'number'
                                        ? c.settlementDays(
                                            ch.avg_settlement_days,
                                          )
                                        : '—'}
                                    </dd>
                                  </div>
                                  <div className="mt-2 flex items-baseline justify-between gap-3 border-t border-dashed border-surface-border pt-2">
                                    <dt className="text-ink-muted">
                                      {c.openDiscrepancies}
                                    </dt>
                                    <dd
                                      className={`text-right tabular-nums ${discrepancyCountClass(ch.open_discrepancies, ch.open_exposure_vnd)}`}
                                    >
                                      {intFormatter.format(
                                        ch.open_discrepancies,
                                      )}
                                    </dd>
                                  </div>
                                  <div className="flex items-baseline justify-between gap-3">
                                    <dt className="text-ink-muted">
                                      {c.openExposure}
                                    </dt>
                                    <dd
                                      className={`text-right tabular-nums ${exposureSignTextClass(ch.open_exposure_vnd)}`}
                                    >
                                      <span className="inline-flex items-center justify-end gap-1">
                                        {ch.open_exposure_vnd < 0 && (
                                          <>
                                            <ArrowDownLeft
                                              className="size-3.5 shrink-0"
                                              aria-hidden="true"
                                            />
                                            <span className="sr-only">
                                              {c.exposureOverpaidSr}
                                            </span>
                                          </>
                                        )}
                                        {ch.open_exposure_vnd > 0 && (
                                          <>
                                            <ArrowUpRight
                                              className="size-3.5 shrink-0"
                                              aria-hidden="true"
                                            />
                                            <span className="sr-only">
                                              {c.exposureShortageSr}
                                            </span>
                                          </>
                                        )}
                                        {ch.open_exposure_vnd === 0 && (
                                          <span className="sr-only">
                                            {c.exposureBalancedSr}
                                          </span>
                                        )}
                                        <span>
                                          {formatVnd(ch.open_exposure_vnd)}
                                        </span>
                                      </span>
                                    </dd>
                                  </div>
                                </dl>
                              </CardContent>
                            </Card>
                          </article>
                        )
                      })}
                    </div>

                    <div
                      className={`flex flex-wrap items-center justify-between gap-4 rounded-lg border px-4 py-3 ${
                        totalOpenExposureVnd < 0
                          ? 'border-status-danger-fg/25 bg-status-danger-bg/50'
                          : totalOpenExposureVnd > 0 ||
                              totalOpenDiscrepancies > 0
                            ? 'border-status-warning-fg/25 bg-status-warning-bg/60'
                            : 'border-surface-border bg-surface-subtle'
                      }`}
                      aria-label={c.totalOpenAria}
                    >
                      <div className="flex flex-col gap-0.5">
                        <span className="text-xs font-semibold text-ink-secondary">
                          {c.totalOpenDiscrepancies}
                        </span>
                        <strong
                          className={`text-lg tabular-nums ${discrepancyCountClass(totalOpenDiscrepancies, totalOpenExposureVnd)}`}
                        >
                          {intFormatter.format(totalOpenDiscrepancies)}
                        </strong>
                      </div>
                      <div className="flex flex-col gap-0.5">
                        <span className="text-xs font-semibold text-ink-secondary">
                          {c.totalOpenExposure}
                        </span>
                        <strong
                          className={`inline-flex items-center gap-1 text-lg tabular-nums ${exposureSignTextClass(totalOpenExposureVnd)}`}
                        >
                          {totalOpenExposureVnd < 0 && (
                            <>
                              <ArrowDownLeft
                                className="size-4 shrink-0"
                                aria-hidden="true"
                              />
                              <span className="sr-only">
                                {c.exposureOverpaidSr}
                              </span>
                            </>
                          )}
                          {totalOpenExposureVnd > 0 && (
                            <>
                              <ArrowUpRight
                                className="size-4 shrink-0"
                                aria-hidden="true"
                              />
                              <span className="sr-only">
                                {c.exposureShortageSr}
                              </span>
                            </>
                          )}
                          {totalOpenExposureVnd === 0 && (
                            <span className="sr-only">
                              {c.exposureBalancedSr}
                            </span>
                          )}
                          <span>{formatVnd(totalOpenExposureVnd)}</span>
                        </strong>
                      </div>
                    </div>
                  </>
                )}
              </CardContent>
            </Card>
          </section>

          <section aria-label={c.ageingAria}>
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <ChartColumn className="size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
                  <h3 className="text-base font-semibold">{c.ageingTitle}</h3>
                </CardTitle>
              </CardHeader>

              <CardContent className="space-y-4">
                {data.ageing.length === 0 ? (
                  <p className="text-sm text-muted-foreground">{c.noAgeing}</p>
                ) : (
                  <>
                    <div
                      className="h-64 w-full"
                      role="img"
                      aria-label={c.ageingChartAria}
                    >
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={ageingChartData}
                          margin={{ top: 8, right: 12, left: 4, bottom: 4 }}
                        >
                          <CartesianGrid
                            strokeDasharray="3 3"
                            vertical={false}
                            stroke="var(--border)"
                          />
                          <XAxis
                            dataKey="label"
                            tick={{ fontSize: '0.75rem', fill: 'var(--muted-foreground)' }}
                            tickLine={false}
                            axisLine={{ stroke: 'var(--border)' }}
                          />
                          <YAxis
                            tickFormatter={(value: unknown) =>
                              formatVndAxis(Number(value ?? 0), locale)
                            }
                            tick={{ fontSize: '0.75rem', fill: 'var(--muted-foreground)' }}
                            tickLine={false}
                            axisLine={false}
                            width="auto"
                          />
                          <Tooltip
                            formatter={(value) => [
                              formatVnd(
                                typeof value === 'number'
                                  ? value
                                  : Number(value ?? 0),
                              ),
                              c.openExposure,
                            ]}
                            contentStyle={{
                              borderRadius: '8px',
                              border: '1px solid var(--border)',
                              fontSize: '0.875rem',
                            }}
                          />
                          <Bar
                            dataKey="exposure_vnd"
                            name={c.openExposure}
                            radius={[3, 3, 0, 0]}
                            maxBarSize={56}
                            isAnimationActive={false}
                          >
                            {ageingChartData.map((entry) => (
                              <Cell
                                key={entry.bucket}
                                fill={
                                  AGEING_BUCKET_STYLE[entry.bucket]
                                    ?.chartFill ?? 'var(--status-warning-fg)'
                                }
                              />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>

                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead scope="col">{c.ageingBucketCol}</TableHead>
                          <TableHead scope="col" className="text-right">
                            {c.openExposure}
                          </TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {data.ageing.map((row) => {
                          const bucketStyle = AGEING_BUCKET_STYLE[row.bucket]
                          return (
                            <TableRow key={row.bucket}>
                              <TableCell>
                                <span
                                  className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap ${
                                    bucketStyle?.pill ??
                                    'bg-surface-subtle text-ink-secondary'
                                  }`}
                                >
                                  <span
                                    className={`size-2 shrink-0 rounded-full ${
                                      bucketStyle?.dot ?? 'bg-ink-muted'
                                    }`}
                                    aria-hidden="true"
                                  />
                                  <span>
                                    {AGEING_BUCKET_LABEL[locale][row.bucket] ??
                                      row.bucket}
                                  </span>
                                </span>
                              </TableCell>
                              <TableCell
                                className={`text-right tabular-nums ${exposureSignTextClass(row.exposure_vnd)}`}
                              >
                                <span className="inline-flex items-center justify-end gap-1">
                                  {row.exposure_vnd < 0 && (
                                    <>
                                      <ArrowDownLeft
                                        className="size-3.5 shrink-0"
                                        aria-hidden="true"
                                      />
                                      <span className="sr-only">
                                        {c.exposureOverpaidSr}
                                      </span>
                                    </>
                                  )}
                                  {row.exposure_vnd > 0 && (
                                    <>
                                      <ArrowUpRight
                                        className="size-3.5 shrink-0"
                                        aria-hidden="true"
                                      />
                                      <span className="sr-only">
                                        {c.exposureShortageSr}
                                      </span>
                                    </>
                                  )}
                                  {row.exposure_vnd === 0 && (
                                    <span className="sr-only">
                                      {c.exposureBalancedSr}
                                    </span>
                                  )}
                                  <span>{formatVnd(row.exposure_vnd)}</span>
                                </span>
                              </TableCell>
                            </TableRow>
                          )
                        })}
                      </TableBody>
                      <TableFooter>
                        <TableRow>
                          <th
                            scope="row"
                            className="p-2 text-left font-semibold text-ink"
                          >
                            {c.totalRow}
                          </th>
                          <TableCell
                            className={`text-right tabular-nums ${exposureSignTextClass(totalAgeingExposureVnd)}`}
                          >
                            <span className="inline-flex items-center justify-end gap-1">
                              {totalAgeingExposureVnd < 0 && (
                                <>
                                  <ArrowDownLeft
                                    className="size-3.5 shrink-0"
                                    aria-hidden="true"
                                  />
                                  <span className="sr-only">
                                    {c.exposureOverpaidSr}
                                  </span>
                                </>
                              )}
                              {totalAgeingExposureVnd > 0 && (
                                <>
                                  <ArrowUpRight
                                    className="size-3.5 shrink-0"
                                    aria-hidden="true"
                                  />
                                  <span className="sr-only">
                                    {c.exposureShortageSr}
                                  </span>
                                </>
                              )}
                              {totalAgeingExposureVnd === 0 && (
                                <span className="sr-only">
                                  {c.exposureBalancedSr}
                                </span>
                              )}
                              <span>{formatVnd(totalAgeingExposureVnd)}</span>
                            </span>
                          </TableCell>
                        </TableRow>
                      </TableFooter>
                    </Table>
                  </>
                )}
              </CardContent>
            </Card>
          </section>

          <section aria-label={c.nonRevenueAria}>
            <Card className="border border-dashed border-border ring-0">
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    {c.nonRevenueTitle}
                  </h3>
                </CardTitle>
                <CardDescription>{c.nonRevenueDesc}</CardDescription>
              </CardHeader>

              <CardContent>
                {data.non_revenue_credits.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    {c.noNonRevenue}
                  </p>
                ) : (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead scope="col">{c.kindCol}</TableHead>
                        <TableHead scope="col">{c.descriptionCol}</TableHead>
                        <TableHead scope="col" className="text-right">
                          {c.amountCol}
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {data.non_revenue_credits.map((item, idx) => {
                        const amountClass =
                          item.amount_vnd < 0
                            ? 'font-semibold text-status-danger-fg'
                            : item.amount_vnd > 0
                              ? 'font-semibold text-status-success-fg'
                              : 'text-ink-muted'

                        return (
                          <TableRow key={`${item.kind}-${idx}`}>
                            <TableCell>
                              <span
                                className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold whitespace-nowrap ${
                                  NON_REVENUE_KIND_PILL[item.kind] ??
                                  'bg-surface-subtle text-ink-secondary'
                                }`}
                              >
                                {NON_REVENUE_KIND_LABEL[locale][item.kind] ??
                                  item.kind}
                              </span>
                            </TableCell>
                            <TableCell className="whitespace-normal text-ink">
                              {item.label}
                            </TableCell>
                            <TableCell
                              className={`text-right tabular-nums ${amountClass}`}
                            >
                              <span className="inline-flex items-center justify-end gap-1">
                                {item.amount_vnd < 0 && (
                                  <>
                                    <ArrowDownLeft
                                      className="size-3.5 shrink-0"
                                      aria-hidden="true"
                                    />
                                    <span className="sr-only">
                                      {c.nonRevFeeSr}
                                    </span>
                                  </>
                                )}
                                {item.amount_vnd > 0 && (
                                  <>
                                    <ArrowUpRight
                                      className="size-3.5 shrink-0"
                                      aria-hidden="true"
                                    />
                                    <span className="sr-only">
                                      {c.nonRevIncomeSr}
                                    </span>
                                  </>
                                )}
                                <span>{formatVnd(item.amount_vnd)}</span>
                              </span>
                            </TableCell>
                          </TableRow>
                        )
                      })}
                    </TableBody>
                    <TableFooter>
                      <TableRow>
                        <th
                          scope="row"
                          colSpan={2}
                          className="p-2 text-left font-semibold text-ink"
                        >
                          {c.totalNonRevenue}
                        </th>
                        <TableCell
                          className={`text-right font-semibold tabular-nums ${
                            totalNonRevenueVnd < 0
                              ? 'text-status-danger-fg'
                              : totalNonRevenueVnd > 0
                                ? 'text-status-success-fg'
                                : 'text-ink-muted'
                          }`}
                        >
                          {formatVnd(totalNonRevenueVnd)}
                        </TableCell>
                      </TableRow>
                    </TableFooter>
                  </Table>
                )}
              </CardContent>
            </Card>
          </section>
        </>
      )}
    </div>
  )
}
