import { useEffect, useRef, useState } from 'react'
import { ArrowRight, CircleAlert } from 'lucide-react'
import { ApiError } from '@/application/errors'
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

const KIND = {
  refund: { tag: 'Làm trước · tiền của khách', color: 'text-destructive', caption: 'Hoàn khách', action: 'Xem và hoàn tiền' },
  chase: { tag: 'Cần truy thu', color: 'text-status-warning-fg', caption: 'Truy thu', action: 'Xem và xử lý' },
  check: { tag: 'Cần sửa sổ', color: 'text-foreground', caption: 'Cần sửa sổ', action: 'Xem và xử lý' },
  transit: { tag: 'Không cần làm gì', color: 'text-muted-foreground', caption: 'Đang về', action: 'Xem' },
} as const

const TOTALS = [
  { kind: 'refund', label: 'Hoàn khách' },
  { kind: 'chase', label: 'Truy thu' },
  { kind: 'transit', label: 'Đang về · số khách đã trả' },
] as const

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
        setError(err instanceof Error ? err.message : 'Không thể tải việc cần làm.')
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

  const totals = TOTALS.map((t) => ({
    ...t,
    amount: tasks.filter((o) => kindOf(o) === t.kind).reduce((sum, o) => sum + amountOf(o), 0),
  }))
  const grandTotal = totals.reduce((sum, t) => sum + t.amount, 0)
  const codes = [...new Set(tasks.map((o) => o.root_cause_code))]
  const shown = filter !== null ? tasks.filter((o) => o.root_cause_code === filter) : tasks

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-2xl font-semibold tracking-tight">Việc cần làm</h2>
        <MockNotice />
      </div>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-muted-foreground">Đang tải việc cần làm...</CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-muted-foreground">
            {revenueRepo.isLiveMode()
              ? 'Chưa có dữ liệu đơn hàng cho cửa hàng này.'
              : 'Chưa có dữ liệu mock cho cửa hàng này'}
          </CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert variant="destructive" className="bg-white">
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{error}</span>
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
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && tasks.length === 0 && (
        <Card role="status">
          <CardContent className="text-muted-foreground">Hôm nay không có việc cần xử lý.</CardContent>
        </Card>
      )}

      {!loading && !notFound && !error && tasks.length > 0 && (
        <>
          <dl aria-label="Tổng tiền cần theo dõi" className="surface grid grid-cols-2 gap-px overflow-hidden bg-border! lg:grid-cols-4">
            <div className="bg-white p-4">
              <dt className="text-xs text-muted-foreground">Tổng cần theo dõi</dt>
              <dd className="mt-1 text-xl sm:text-2xl font-semibold whitespace-nowrap tabular-nums">{formatVnd(grandTotal)}</dd>
            </div>
            {totals.map((t) => (
              <div key={t.kind} className="bg-white p-4">
                <dt className="text-xs text-muted-foreground">{t.label}</dt>
                <dd className="mt-1 text-xl sm:text-2xl font-normal whitespace-nowrap tabular-nums">{formatVnd(t.amount)}</dd>
              </div>
            ))}
          </dl>

          <section aria-label="Lọc theo loại vấn đề" className="flex flex-wrap gap-2">
            {[null, ...codes].map((code) => (
              <button
                key={code ?? 'all'}
                type="button"
                aria-pressed={filter === code}
                onClick={() => setFilter(code)}
                className="min-h-10 rounded-full border border-border bg-white px-4 text-sm aria-pressed:border-foreground aria-pressed:bg-foreground aria-pressed:text-white"
              >
                {code ? rootCauseName(code) : 'Tất cả'}{' '}
                <span className="tabular-nums opacity-60">
                  {code ? tasks.filter((o) => o.root_cause_code === code).length : tasks.length}
                </span>
              </button>
            ))}
            <p className="sr-only" aria-live="polite">Hiển thị {shown.length}/{tasks.length} việc</p>
          </section>

          <ul className="surface divide-y divide-border overflow-hidden">
            {shown.map((order) => {
              const kind = kindOf(order)
              return (
                <li
                  key={order.order_id}
                  className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-2 p-4 md:grid-cols-[minmax(0,1fr)_14rem_10rem_6.5rem]"
                >
                  <div className="min-w-0">
                    <h3 className="font-medium">{rootCauseName(order.root_cause_code)}</h3>
                    <p className="text-xs text-muted-foreground">
                      <span className="font-mono">{order.order_id}</span> · {order.channel_code}
                    </p>
                  </div>
                  <p className={`text-sm max-md:order-3 ${KIND[kind].color}`}>{KIND[kind].tag}</p>
                  <div className="text-right max-md:col-start-2 max-md:row-start-1">
                    <p className="font-semibold whitespace-nowrap tabular-nums">{formatVnd(amountOf(order))}</p>
                    <p className="text-xs text-muted-foreground">{KIND[kind].caption}</p>
                  </div>
                  <Button
                    id={`task-btn-${order.order_id}`}
                    type="button"
                    variant="outline"
                    className="justify-self-end max-md:order-4"
                    aria-label={`${KIND[kind].action} đơn ${order.order_id}`}
                    onClick={() => {
                      lastOpenedRef.current = order.order_id
                      setSelectedOrderId(order.order_id)
                    }}
                  >
                    {kind === 'transit' ? 'Xem' : 'Xử lý'}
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
