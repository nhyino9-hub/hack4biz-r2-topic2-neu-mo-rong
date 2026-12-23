import { useEffect, useRef, useState } from 'react'
import { ArrowRight, CircleAlert } from 'lucide-react'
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

type Kind = 'refund' | 'chase' | 'check' | 'transit'

const FALLBACK_LOAD_ERROR = 'Không thể tải việc cần làm.'

const KIND_COLOR: Record<Kind, string> = {
  refund: 'text-destructive',
  chase: 'text-status-warning-fg',
  check: 'text-foreground',
  transit: 'text-muted-foreground',
}

const TOTAL_KINDS = ['refund', 'chase', 'transit'] as const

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
          <dl aria-label={c.totalsAria} className="surface grid grid-cols-2 gap-px overflow-hidden bg-border! lg:grid-cols-4">
            <div className="bg-white p-4">
              <dt className="text-xs text-muted-foreground">{c.grandTotalLabel}</dt>
              <dd className="mt-1 text-xl sm:text-2xl font-semibold whitespace-nowrap tabular-nums">{formatVnd(grandTotal)}</dd>
            </div>
            {totals.map((t) => (
              <div key={t.kind} className="bg-white p-4">
                <dt className="text-xs text-muted-foreground">{t.label}</dt>
                <dd className="mt-1 text-xl sm:text-2xl font-normal whitespace-nowrap tabular-nums">{formatVnd(t.amount)}</dd>
              </div>
            ))}
          </dl>

          <section aria-label={c.filterAria} className="flex flex-wrap gap-2">
            {[null, ...codes].map((code) => (
              <button
                key={code ?? 'all'}
                type="button"
                aria-pressed={filter === code}
                onClick={() => setFilter(code)}
                className="min-h-10 rounded-full border border-border bg-white px-4 text-sm aria-pressed:border-foreground aria-pressed:bg-foreground aria-pressed:text-white"
              >
                {code ? rootCauseName(code, locale) : c.allFilter}{' '}
                <span className="tabular-nums opacity-60">
                  {code ? tasks.filter((o) => o.root_cause_code === code).length : tasks.length}
                </span>
              </button>
            ))}
            <p className="sr-only" aria-live="polite">{c.showingStatus(shown.length, tasks.length)}</p>
          </section>

          <ul className="surface divide-y divide-border overflow-hidden">
            {shown.map((order) => {
              const kind = kindOf(order)
              const kindCopy = c.kind[kind]
              return (
                <li
                  key={order.order_id}
                  className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-2 p-4 md:grid-cols-[minmax(0,1fr)_14rem_10rem_6.5rem]"
                >
                  <div className="min-w-0">
                    <h3 className="font-medium">{rootCauseName(order.root_cause_code, locale)}</h3>
                    <p className="text-xs text-muted-foreground">
                      <span className="font-mono">{order.order_id}</span> · {order.channel_code}
                    </p>
                  </div>
                  <p className={`text-sm max-md:order-3 ${KIND_COLOR[kind]}`}>{kindCopy.tag}</p>
                  <div className="text-right max-md:col-start-2 max-md:row-start-1">
                    <p className="font-semibold whitespace-nowrap tabular-nums">{formatVnd(amountOf(order))}</p>
                    <p className="text-xs text-muted-foreground">{kindCopy.caption}</p>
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
