import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  CircleAlert,
  Clock,
  FileText,
  TriangleAlert,
  Wallet,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import type { ActorRole, Locale, Merchant, OrderSummary } from '@/domain/types'
import { isActionNeededOrder } from '@/domain/overviewMetrics'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import { MockNotice } from '@/components/MockNotice'
import { OrderDetail } from './OrderDetail.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { ChannelTag } from '@/components/ui/channel-badge'

type Kind = 'refund' | 'chase' | 'check' | 'transit'

const FALLBACK_LOAD_ERROR = 'Không thể tải việc cần làm.'

const KIND_STYLE: Record<
  Kind,
  {
    pill: string
    amount: string
    row: string
    dot: string
    dotSelected: string
  }
> = {
  refund: {
    pill: 'bg-status-danger-bg text-status-danger-fg',
    amount: 'text-status-danger-fg',
    row: 'bg-status-danger-bg/25 hover:bg-status-danger-bg/45',
    dot: 'bg-status-danger-solid',
    dotSelected: 'bg-status-danger-dot ring-1 ring-white/90',
  },
  chase: {
    pill: 'bg-status-warning-bg text-status-warning-fg',
    amount: 'text-status-warning-fg',
    row: 'bg-status-warning-bg/25 hover:bg-status-warning-bg/45',
    dot: 'bg-status-warning-fg',
    dotSelected: 'bg-amber-300 ring-1 ring-white/90',
  },
  check: {
    pill: 'bg-status-info-bg text-status-info-fg',
    amount: 'text-status-info-fg',
    row: 'bg-status-info-bg/20 hover:bg-status-info-bg/35',
    dot: 'bg-status-info-fg',
    dotSelected: 'bg-sky-300 ring-1 ring-white/90',
  },
  transit: {
    pill: 'bg-status-info-bg text-status-info-fg',
    amount: 'text-status-info-fg',
    row: 'bg-card hover:bg-surface-hover',
    dot: 'bg-status-info-fg',
    dotSelected: 'bg-sky-300 ring-1 ring-white/90',
  },
}

const TOTAL_KINDS = ['refund', 'chase', 'transit'] as const

const SUMMARY_STYLE: Record<
  (typeof TOTAL_KINDS)[number],
  {
    cell: string
    iconBox: string
    label: string
    value: string
  }
> = {
  refund: {
    cell: 'bg-status-danger-bg',
    iconBox: 'bg-card text-status-danger-fg',
    label: 'text-status-danger-fg',
    value: 'text-status-danger-fg',
  },
  chase: {
    cell: 'bg-status-warning-bg',
    iconBox: 'bg-card text-status-warning-fg',
    label: 'text-status-warning-fg',
    value: 'text-status-warning-fg',
  },
  transit: {
    cell: 'bg-status-info-bg',
    iconBox: 'bg-card text-status-info-fg',
    label: 'text-status-info-fg',
    value: 'text-status-info-fg',
  },
}

function KindIcon({ kind, className }: { kind: Kind; className?: string }) {
  switch (kind) {
    case 'refund':
      return <CircleAlert className={className} aria-hidden="true" />
    case 'chase':
      return <TriangleAlert className={className} aria-hidden="true" />
    case 'check':
      return <FileText className={className} aria-hidden="true" />
    case 'transit':
      return <Clock className={className} aria-hidden="true" />
  }
}

const COPY = {
  vi: {
    heading: 'Việc cần làm',
    loading: 'Đang tải việc cần làm...',
    notFoundLive: 'Chưa có dữ liệu đơn hàng cho cửa hàng này.',
    notFoundMock: 'Chưa có dữ liệu mock cho cửa hàng này',
    loadError: FALLBACK_LOAD_ERROR,
    retry: 'Thử lại',
    empty: 'Hôm nay không có việc cần xử lý.',
    totalsAria: 'Tổng tiền cần theo dõi',
    grandTotalLabel: 'Tổng cần theo dõi',
    filterAria: 'Lọc theo loại vấn đề',
    allFilter: 'Tất cả',
    showingStatus: (shown: number, total: number) =>
      `Hiển thị ${shown}/${total} việc`,
    viewBtn: 'Xem',
    handleBtn: 'Xử lý',
    noMoneyGapSr: 'Không có số tiền lệch được ghi nhận',
    actionAria: (action: string, orderId: string) =>
      `${action} đơn ${orderId}`,
    totals: {
      refund: 'Hoàn khách',
      chase: 'Truy thu',
      transit: 'Đang về · số khách đã trả',
    },
    kind: {
      refund: {
        tag: 'Làm trước · tiền của khách',
        caption: 'Hoàn khách',
        action: 'Xem và hoàn tiền',
      },
      chase: {
        tag: 'Cần truy thu',
        caption: 'Truy thu',
        action: 'Xem và xử lý',
      },
      check: {
        tag: 'Cần sửa sổ',
        caption: 'Cần sửa sổ',
        action: 'Xem và xử lý',
      },
      transit: {
        tag: 'Không cần làm gì',
        caption: 'Đang về',
        action: 'Xem',
      },
    },
  },
  en: {
    heading: 'Action queue',
    loading: 'Loading action queue...',
    notFoundLive: 'No order data for this shop yet.',
    notFoundMock: 'No sample data for this shop yet.',
    loadError: 'Unable to load the action queue.',
    retry: 'Retry',
    empty: 'No items need action today.',
    totalsAria: 'Total amount to watch',
    grandTotalLabel: 'Total to watch',
    filterAria: 'Filter by issue type',
    allFilter: 'All',
    showingStatus: (shown: number, total: number) =>
      `Showing ${shown} of ${total} ${total === 1 ? 'item' : 'items'}`,
    viewBtn: 'View',
    handleBtn: 'Handle',
    noMoneyGapSr: 'No discrepancy amount recorded',
    actionAria: (action: string, orderId: string) =>
      `${action} order ${orderId}`,
    totals: {
      refund: 'Refund customer',
      chase: 'Recover',
      transit: 'In transit · customer paid',
    },
    kind: {
      refund: {
        tag: 'Do first · customer funds',
        caption: 'Refund customer',
        action: 'Review and refund',
      },
      chase: {
        tag: 'Needs recovery',
        caption: 'Recover',
        action: 'Review and handle',
      },
      check: {
        tag: 'Needs ledger fix',
        caption: 'Ledger fix',
        action: 'Review and handle',
      },
      transit: {
        tag: 'No action needed',
        caption: 'In transit',
        action: 'View',
      },
    },
  },
} as const

function kindOf(order: OrderSummary): Kind {
  if (order.root_cause_code === 'IN_TRANSIT') return 'transit'
  if (order.open_exposure_vnd < 0) return 'refund'
  return order.open_exposure_vnd > 0 ? 'chase' : 'check'
}

// Đơn đang về không có sai lệch, nên hiện số khách đã trả.
function amountOf(order: OrderSummary): number {
  return kindOf(order) === 'transit' ? order.customer_payable_vnd : Math.abs(order.open_exposure_vnd)
}

const RANK: Record<Kind, number> = { refund: 0, chase: 1, check: 2, transit: 3 }

export function Home({
  merchant,
  actorRole = 'merchant_owner',
  actorDisplayName = 'Chủ cửa hàng',
  locale = 'vi',
  onOpenConsent,
}: {
  merchant: Merchant
  actorRole?: ActorRole
  actorDisplayName?: string
  locale?: Locale
  onOpenConsent?: () => void
}) {
  const revenueRepo = useRevenueRepository()
  const c = COPY[locale]
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [notFound, setNotFound] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState(0)
  const [filter, setFilter] = useState<string | null>(null)
  const [selectedOrderId, setSelectedOrderId] = useState<string | null>(null)
  const lastOpenedRef = useRef<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getOrders(merchant.merchant_id, controller.signal)
      .then((result) => {
        if (controller.signal.aborted) return
        setOrders(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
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
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, retryCount])

  useEffect(() => {
    if (selectedOrderId !== null || !lastOpenedRef.current) return
    document.getElementById(`task-btn-${lastOpenedRef.current}`)?.focus()
    lastOpenedRef.current = null
  }, [selectedOrderId])

  if (selectedOrderId !== null) {
    return (
      <OrderDetail
        key={selectedOrderId}
        orderId={selectedOrderId}
        businessType={merchant.business_type}
        actorRole={actorRole}
        actorDisplayName={actorDisplayName}
        locale={locale}
        onBack={() => setSelectedOrderId(null)}
        onOpenConsent={onOpenConsent}
        onOrderMutated={() => setRetryCount((n) => n + 1)}
      />
    )
  }

  const tasks = orders
    .filter(
      (o) => o.root_cause_code === 'IN_TRANSIT' || isActionNeededOrder(o),
    )
    .sort((a, b) => RANK[kindOf(a)] - RANK[kindOf(b)] || amountOf(b) - amountOf(a))

  const totals = TOTAL_KINDS.map((kind) => ({
    kind,
    label: c.totals[kind],
    amount: tasks.filter((o) => kindOf(o) === kind).reduce((sum, o) => sum + amountOf(o), 0),
  }))
  const grandTotal = totals.reduce((sum, t) => sum + t.amount, 0)
  const codes = [...new Set(tasks.map((o) => o.root_cause_code))]
  const shown = filter !== null ? tasks.filter((o) => o.root_cause_code === filter) : tasks

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-2xl font-semibold tracking-tight">{c.heading}</h2>
        <MockNotice locale={locale} />
      </div>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-muted-foreground">{c.loading}</CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-muted-foreground">
            {revenueRepo.isLiveMode() ? c.notFoundLive : c.notFoundMock}
          </CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert variant="destructive" className="bg-white">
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
                setError(null)
                setRetryCount((n) => n + 1)
              }}
            >
              {c.retry}
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && tasks.length === 0 && (
        <Card role="status">
          <CardContent className="text-muted-foreground">{c.empty}</CardContent>
        </Card>
      )}

      {!loading && !notFound && !error && tasks.length > 0 && (
        <>
          <dl
            aria-label={c.totalsAria}
            className="surface grid grid-cols-2 gap-px overflow-hidden bg-surface-border! lg:grid-cols-4"
          >
            <div className="bg-surface-subtle p-4">
              <dt className="flex items-center gap-2 text-xs font-medium text-ink-secondary">
                <span
                  className="flex size-7 shrink-0 items-center justify-center rounded-lg bg-surface-border/70 text-ink"
                  aria-hidden="true"
                >
                  <Wallet className="size-4" />
                </span>
                {c.grandTotalLabel}
              </dt>
              <dd className="mt-2 text-xl font-semibold whitespace-nowrap text-ink tabular-nums sm:text-2xl">
                {formatVnd(grandTotal)}
              </dd>
            </div>
            {totals.map((t) => {
              const style = SUMMARY_STYLE[t.kind]
              return (
                <div key={t.kind} className={`${style.cell} p-4`}>
                  <dt
                    className={`flex items-center gap-2 text-xs font-medium ${style.label}`}
                  >
                    <span
                      className={`flex size-7 shrink-0 items-center justify-center rounded-lg ${style.iconBox}`}
                      aria-hidden="true"
                    >
                      <KindIcon kind={t.kind} className="size-4" />
                    </span>
                    {t.label}
                  </dt>
                  <dd
                    className={`mt-2 text-xl font-semibold whitespace-nowrap tabular-nums sm:text-2xl ${style.value}`}
                  >
                    {formatVnd(t.amount)}
                  </dd>
                </div>
              )
            })}
          </dl>

          <section aria-label={c.filterAria} className="flex flex-wrap gap-2">
            {[null, ...codes].map((code) => {
              const isSelected = filter === code
              const sampleOrder = code
                ? tasks.find((o) => o.root_cause_code === code)
                : undefined
              const dotKind = sampleOrder ? kindOf(sampleOrder) : null
              const count = code
                ? tasks.filter((o) => o.root_cause_code === code).length
                : tasks.length
              return (
                <button
                  key={code ?? 'all'}
                  type="button"
                  aria-pressed={isSelected}
                  onClick={() => setFilter(code)}
                  className={`inline-flex min-h-10 items-center gap-2 rounded-full border px-4 text-sm font-medium transition-colors ${
                    isSelected
                      ? 'border-brand bg-brand text-white'
                      : 'border-surface-border bg-card text-ink hover:bg-surface-hover'
                  }`}
                >
                  {dotKind && (
                    <span
                      className={`size-2 shrink-0 rounded-full ${
                        isSelected
                          ? KIND_STYLE[dotKind].dotSelected
                          : KIND_STYLE[dotKind].dot
                      }`}
                      aria-hidden="true"
                    />
                  )}
                  <span>{code ? rootCauseName(code, locale) : c.allFilter}</span>
                  <span
                    className={`tabular-nums ${
                      isSelected ? 'text-white' : 'text-ink-muted'
                    }`}
                  >
                    {count}
                  </span>
                </button>
              )
            })}
            <p className="sr-only" aria-live="polite">
              {c.showingStatus(shown.length, tasks.length)}
            </p>
          </section>

          <ul className="surface divide-y divide-surface-border-subtle overflow-hidden">
            {shown.map((order) => {
              const kind = kindOf(order)
              const kindCopy = c.kind[kind]
              const style = KIND_STYLE[kind]
              return (
                <li
                  key={order.order_id}
                  className={`grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-2 p-4 transition-colors md:grid-cols-[minmax(0,1fr)_14rem_10rem_6.5rem] ${style.row}`}
                >
                  <div className="min-w-0">
                    <h3 className="font-semibold text-ink">
                      {rootCauseName(order.root_cause_code, locale)}
                    </h3>
                    <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-ink-muted">
                      <span className="font-mono font-medium text-ink-secondary tabular-nums">
                        {order.order_id}
                      </span>
                      <ChannelTag channelCode={order.channel_code} />
                    </div>
                  </div>
                  <div className="max-md:order-3">
                    <span
                      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs leading-tight font-semibold ${style.pill}`}
                    >
                      <KindIcon kind={kind} className="size-3.5 shrink-0" />
                      <span>{kindCopy.tag}</span>
                    </span>
                  </div>
                  <div className="text-right max-md:col-start-2 max-md:row-start-1">
                    <p
                      className={`font-semibold whitespace-nowrap tabular-nums ${style.amount}`}
                    >
                      {kind === 'check' ? (
                        <>
                          <span aria-hidden="true">—</span>
                          <span className="sr-only">{c.noMoneyGapSr}</span>
                        </>
                      ) : (
                        formatVnd(amountOf(order))
                      )}
                    </p>
                    <p className="text-xs text-ink-muted">{kindCopy.caption}</p>
                  </div>
                  <Button
                    id={`task-btn-${order.order_id}`}
                    type="button"
                    variant="outline"
                    className="justify-self-end max-md:order-4"
                    aria-label={c.actionAria(kindCopy.action, order.order_id)}
                    onClick={() => {
                      lastOpenedRef.current = order.order_id
                      setSelectedOrderId(order.order_id)
                    }}
                  >
                    {kind === 'transit' ? c.viewBtn : c.handleBtn}
                    <ArrowRight aria-hidden="true" />
                  </Button>
                </li>
              )
            })}
          </ul>
        </>
      )}
    </div>
  )
}
