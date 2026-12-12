import { useEffect, useState } from 'react'
import { ChartDonutIcon, StorefrontIcon, WarningCircleIcon } from '@phosphor-icons/react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  ApiError,
  getDashboard,
  type AgeingBucket,
  type BusinessType,
  type Merchant,
  type MerchantDashboard,
  type NonRevenueCreditKind,
} from '../apiClient.ts'
import { IconTile, MockNotice } from '../icons.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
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

const BUSINESS_TYPE_LABEL: Record<BusinessType, string> = {
  company: 'Doanh nghiệp',
  household: 'Hộ kinh doanh',
}

const AGEING_BUCKET_LABEL: Record<AgeingBucket, string> = {
  '0-7': '0–7 ngày',
  '8-14': '8–14 ngày',
  '15-30': '15–30 ngày',
  '>30': '>30 ngày',
}

const NON_REVENUE_KIND_LABEL: Record<NonRevenueCreditKind, string> = {
  interest: 'Lãi tiền gửi',
  account_fee: 'Phí tài khoản',
  owner_capital: 'Vốn chủ sở hữu',
}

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

function formatVnd(amount: number): string {
  return `${intFormatter.format(amount)} ₫`
}

function formatVndAxis(amount: number): string {
  if (Math.abs(amount) >= 1_000_000) {
    return `${daysFormatter.format(amount / 1_000_000)} tr ₫`
  }
  if (Math.abs(amount) >= 1_000) {
    return `${intFormatter.format(Math.round(amount / 1_000))}k ₫`
  }
  return `${intFormatter.format(amount)} ₫`
}

interface DashboardProps {
  merchant: Merchant
}

export function Dashboard({ merchant }: DashboardProps) {
  const [data, setData] = useState<MerchantDashboard | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  useEffect(() => {
    const controller = new AbortController()

    getDashboard(merchant.merchant_id, controller.signal)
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
        setError(
          err instanceof Error
            ? err.message
            : 'Không thể tải dữ liệu tổng quan đối soát.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [merchant.merchant_id, retryCount])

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
        label: AGEING_BUCKET_LABEL[row.bucket] ?? row.bucket,
        exposure_vnd: row.exposure_vnd,
      }))
    : []

  return (
    <div className="space-y-4">
      <section aria-label="Thông tin cửa hàng đã chọn">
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
              {BUSINESS_TYPE_LABEL[merchant.business_type] ??
                merchant.business_type}
            </Badge>
          </CardHeader>

          <CardContent className="space-y-2">
            <p className="text-xs font-semibold text-muted-foreground">
              Kênh bán hàng
            </p>
            <ul
              className="flex flex-wrap gap-2"
              aria-label="Danh sách mã kênh"
            >
              {merchant.channels.map((channel) => (
                <li key={channel}>
                  <Badge
                    variant="outline"
                    className="bg-muted/50 font-mono text-xs font-semibold"
                  >
                    {channel}
                  </Badge>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </section>

      <MockNotice />

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tải tổng quan đối soát...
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
          <WarningCircleIcon weight="bold" aria-hidden="true" />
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
      )}

      {!loading && !notFound && !error && data && (
        <>
          <section aria-label="Tổng quan theo kênh">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Tổng quan theo kênh
                  </h3>
                </CardTitle>
              </CardHeader>

              <CardContent className="space-y-4">
                {data.channels.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    Chưa có dữ liệu kênh bán hàng cho cửa hàng này.
                  </p>
                ) : (
                  <>
                    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                      {data.channels.map((ch) => (
                        <article
                          key={ch.channel_code}
                          aria-label={`Kênh ${ch.channel_code}`}
                        >
                          <Card size="sm" className="h-full bg-muted/40">
                            <CardHeader className="flex flex-row items-center justify-between gap-2 pb-1">
                              <span className="flex items-center gap-2 font-bold">
                                <IconTile icon={StorefrontIcon} tone="blue" size="sm" />
                                {ch.channel_code}
                              </span>
                              <span className="text-xs font-semibold text-muted-foreground tabular-nums">
                                {intFormatter.format(ch.orders)} đơn
                              </span>
                            </CardHeader>

                            <CardContent>
                              <dl className="space-y-1.5 text-sm">
                                <div className="flex items-baseline justify-between gap-3">
                                  <dt className="text-muted-foreground">
                                    Tỷ lệ khớp
                                  </dt>
                                  <dd className="text-right font-semibold tabular-nums">
                                    {percentFormatter.format(ch.match_rate)}
                                  </dd>
                                </div>
                                <div className="h-2.5 overflow-hidden rounded-full bg-secondary" aria-hidden="true">
                                  <div className="h-full rounded-full bg-[linear-gradient(90deg,#34d399,#059669)]" style={{ width: `${ch.match_rate * 100}%` }} />
                                </div>
                                <div className="flex items-baseline justify-between gap-3">
                                  <dt className="text-muted-foreground">
                                    Doanh thu gộp
                                  </dt>
                                  <dd className="text-right font-semibold tabular-nums">
                                    {formatVnd(ch.gross_vnd)}
                                  </dd>
                                </div>
                                <div className="flex items-baseline justify-between gap-3">
                                  <dt className="text-muted-foreground">
                                    Khấu trừ &amp; phí
                                  </dt>
                                  <dd className="text-right font-semibold tabular-nums">
                                    {formatVnd(ch.deductions_vnd)}
                                  </dd>
                                </div>
                                <div className="flex items-baseline justify-between gap-3">
                                  <dt className="text-muted-foreground">
                                    Tỷ lệ phí thực tế
                                  </dt>
                                  <dd className="text-right font-semibold tabular-nums">
                                    {percentFormatter.format(
                                      ch.effective_fee_rate,
                                    )}
                                  </dd>
                                </div>
                                <div className="flex items-baseline justify-between gap-3">
                                  <dt className="text-muted-foreground">
                                    Đối soát trung bình
                                  </dt>
                                  <dd className="text-right font-semibold tabular-nums">
                                    {daysFormatter.format(
                                      ch.avg_settlement_days,
                                    )}{' '}
                                    ngày
                                  </dd>
                                </div>
                                <div className="mt-2 flex items-baseline justify-between gap-3 border-t border-dashed border-border pt-2">
                                  <dt className="text-muted-foreground">
                                    Sai lệch đang mở
                                  </dt>
                                  <dd className="text-right font-semibold tabular-nums">
                                    {intFormatter.format(ch.open_discrepancies)}
                                  </dd>
                                </div>
                                <div className="flex items-baseline justify-between gap-3">
                                  <dt className="text-muted-foreground">
                                    Giá trị sai lệch mở
                                  </dt>
                                  <dd className="text-right font-semibold tabular-nums">
                                    {formatVnd(ch.open_exposure_vnd)}
                                  </dd>
                                </div>
                              </dl>
                            </CardContent>
                          </Card>
                        </article>
                      ))}
                    </div>

                    <div
                      className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-primary/20 bg-primary/5 px-4 py-3"
                      aria-label="Tổng sai lệch đang mở"
                    >
                      <div className="flex flex-col gap-0.5">
                        <span className="text-xs font-semibold text-muted-foreground">
                          Tổng sai lệch đang mở
                        </span>
                        <strong className="text-lg font-bold tabular-nums">
                          {intFormatter.format(totalOpenDiscrepancies)}
                        </strong>
                      </div>
                      <div className="flex flex-col gap-0.5">
                        <span className="text-xs font-semibold text-muted-foreground">
                          Tổng giá trị sai lệch mở
                        </span>
                        <strong className="text-lg font-bold tabular-nums">
                          {formatVnd(totalOpenExposureVnd)}
                        </strong>
                      </div>
                    </div>
                  </>
                )}
              </CardContent>
            </Card>
          </section>

          <section aria-label="Tuổi nợ">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <ChartDonutIcon weight="duotone" className="size-6 shrink-0 text-primary" aria-hidden="true" />
                  <h3 className="text-base font-semibold">Tuổi nợ</h3>
                </CardTitle>
              </CardHeader>

              <CardContent className="space-y-4">
                {data.ageing.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    Chưa có dữ liệu tuổi nợ.
                  </p>
                ) : (
                  <>
                    <div
                      className="h-64 w-full"
                      role="img"
                      aria-label="Biểu đồ giá trị sai lệch mở theo nhóm tuổi nợ"
                    >
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={ageingChartData}
                          margin={{ top: 8, right: 12, left: 4, bottom: 4 }}
                        >
                          <defs>
                            <linearGradient id="ageing-fill" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="0%" stopColor="#60a5fa" />
                              <stop offset="100%" stopColor="#4a55e8" />
                            </linearGradient>
                          </defs>
                          <CartesianGrid
                            strokeDasharray="3 3"
                            vertical={false}
                            stroke="var(--border)"
                          />
                          <XAxis
                            dataKey="label"
                            tick={{ fontSize: 12, fill: 'var(--muted-foreground)' }}
                            tickLine={false}
                            axisLine={{ stroke: 'var(--border)' }}
                          />
                          <YAxis
                            tickFormatter={(value: unknown) =>
                              formatVndAxis(Number(value ?? 0))
                            }
                            tick={{ fontSize: 12, fill: 'var(--muted-foreground)' }}
                            tickLine={false}
                            axisLine={false}
                            width={76}
                          />
                          <Tooltip
                            formatter={(value) => [
                              formatVnd(
                                typeof value === 'number'
                                  ? value
                                  : Number(value ?? 0),
                              ),
                              'Giá trị sai lệch mở',
                            ]}
                            contentStyle={{
                              borderRadius: '8px',
                              border: '1px solid var(--border)',
                              fontSize: '0.875rem',
                            }}
                          />
                          <Bar
                            dataKey="exposure_vnd"
                            name="Giá trị sai lệch mở"
                            fill="url(#ageing-fill)"
                            radius={[10, 10, 4, 4]}
                            maxBarSize={56}
                            isAnimationActive={false}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>

                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead scope="col">Nhóm tuổi nợ</TableHead>
                          <TableHead scope="col" className="text-right">
                            Giá trị sai lệch mở
                          </TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {data.ageing.map((row) => (
                          <TableRow key={row.bucket}>
                            <TableCell>
                              {AGEING_BUCKET_LABEL[row.bucket] ?? row.bucket}
                            </TableCell>
                            <TableCell className="text-right tabular-nums">
                              {formatVnd(row.exposure_vnd)}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                      <TableFooter>
                        <TableRow>
                          <th
                            scope="row"
                            className="p-2 text-left font-semibold"
                          >
                            Tổng cộng
                          </th>
                          <TableCell className="text-right font-semibold tabular-nums">
                            {formatVnd(totalAgeingExposureVnd)}
                          </TableCell>
                        </TableRow>
                      </TableFooter>
                    </Table>
                  </>
                )}
              </CardContent>
            </Card>
          </section>

          <section aria-label="Báo có phi doanh thu">
            <Card className="border border-dashed border-border ring-0">
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Báo có phi doanh thu
                  </h3>
                </CardTitle>
                <CardDescription>
                  Tách biệt khỏi doanh thu bán hàng — không cộng vào doanh thu
                  gộp.
                </CardDescription>
              </CardHeader>

              <CardContent>
                {data.non_revenue_credits.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    Không có khoản báo có phi doanh thu nào.
                  </p>
                ) : (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead scope="col">Phân loại</TableHead>
                        <TableHead scope="col">Diễn giải</TableHead>
                        <TableHead scope="col" className="text-right">
                          Số tiền
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {data.non_revenue_credits.map((item, idx) => (
                        <TableRow key={`${item.kind}-${idx}`}>
                          <TableCell>
                            {NON_REVENUE_KIND_LABEL[item.kind] ?? item.kind}
                          </TableCell>
                          <TableCell className="whitespace-normal">
                            {item.label}
                          </TableCell>
                          <TableCell className="text-right tabular-nums">
                            {formatVnd(item.amount_vnd)}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                    <TableFooter>
                      <TableRow>
                        <th
                          scope="row"
                          colSpan={2}
                          className="p-2 text-left font-semibold"
                        >
                          Tổng báo có phi doanh thu
                        </th>
                        <TableCell className="text-right font-semibold tabular-nums">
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
