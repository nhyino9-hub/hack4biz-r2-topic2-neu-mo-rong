import { useEffect, useRef, useState } from 'react'
import { AlertCircle, ArrowRight } from 'lucide-react'
import {
  ApiError,
  getOrders,
  type Merchant,
  type OrderSummary,
} from '../apiClient.ts'
import { formatVnd, rootCauseName } from '../rootCauses.ts'
import { OrderDetail } from './OrderDetail.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

type Kind = 'refund' | 'chase' | 'check' | 'transit'

const KIND = {
  refund: { tag: 'Làm trước · tiền của khách', tone: 'bg-red-100 text-red-800', bar: 'bg-[#ff8a7a]', total: 'Hoàn khách', action: 'Xem và hoàn tiền' },
  chase: { tag: 'Cần truy thu', tone: 'bg-amber-100 text-amber-900', bar: 'bg-[#ffc457]', total: 'Truy thu', action: 'Xem và xử lý' },
  check: { tag: 'Cần sửa sổ', tone: 'bg-stone-200 text-stone-800', bar: '', total: '', action: 'Xem và xử lý' },
  transit: { tag: 'Không cần làm gì', tone: 'bg-blue-100 text-blue-800', bar: 'bg-[#8ab8ff]', total: 'Đang về', action: 'Xem' },
} as const

function kindOf(order: OrderSummary): Kind {
  if (order.root_cause_code === 'IN_TRANSIT') return 'transit'
  if (order.open_exposure_vnd < 0) return 'refund'
  return order.open_exposure_vnd > 0 ? 'chase' : 'check'
}

// Đơn đang về không có sai lệch, nên hiện số khách đã trả.
function amountOf(order: OrderSummary): number {
  return kindOf(order) === 'transit'
    ? order.customer_payable_vnd
    : Math.abs(order.open_exposure_vnd)
}

const RANK: Record<Kind, number> = { refund: 0, chase: 1, check: 2, transit: 3 }

export function Home({ merchant }: { merchant: Merchant }) {
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [notFound, setNotFound] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState(0)
  const [selectedOrderId, setSelectedOrderId] = useState<string | null>(null)
  const lastOpenedRef = useRef<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()

    getOrders(merchant.merchant_id, controller.signal)
      .then((result) => {
        setOrders(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setOrders([])
        if (err instanceof ApiError && err.status === 404) {
          setNotFound(true)
          return
        }
        setError(err instanceof Error ? err.message : 'Không thể tải việc cần làm.')
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [merchant.merchant_id, retryCount])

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
        onBack={() => setSelectedOrderId(null)}
      />
    )
  }

  const tasks = orders
    .filter(
      (o) =>
        o.root_cause_code === 'IN_TRANSIT' ||
        (o.approval_level > 0 && o.approval_status !== 'APPROVED' && o.approval_status !== 'REJECTED'),
    )
    .sort((a, b) => RANK[kindOf(a)] - RANK[kindOf(b)] || amountOf(b) - amountOf(a))

  const totals = (['refund', 'chase', 'transit'] as const).map((kind) => ({
    kind,
    amount: tasks.filter((o) => kindOf(o) === kind).reduce((sum, o) => sum + amountOf(o), 0),
  }))
  const grandTotal = totals.reduce((sum, t) => sum + t.amount, 0)

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <p className="text-xs text-muted-foreground">
        Dữ liệu mock — chưa phải kết quả đối soát thật
      </p>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-muted-foreground">Đang tải việc cần làm...</CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-muted-foreground">Chưa có dữ liệu mock cho cửa hàng này</CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert variant="destructive" className="bg-destructive/5">
          <AlertCircle aria-hidden="true" />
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
          <section className="rounded-3xl bg-primary p-6 text-primary-foreground sm:p-8" aria-labelledby="hero-title">
            <h2 id="hero-title" className="text-sm text-[#a8d5c2]">Tiền cần bạn để mắt · chốt 02/12</h2>
            <p className="text-4xl font-bold tracking-tight tabular-nums sm:text-5xl">{formatVnd(grandTotal)}</p>
            <div className="my-4 flex h-2.5 gap-0.5 overflow-hidden rounded-full" aria-hidden="true">
              {totals.map((t) => (
                <span key={t.kind} className={KIND[t.kind].bar} style={{ flex: t.amount }} />
              ))}
            </div>
            <ul className="flex flex-wrap gap-x-6 gap-y-1 text-sm">
              {totals.map((t) => (
                <li key={t.kind} className="flex items-center gap-2">
                  <span className={`size-2 rounded-full ${KIND[t.kind].bar}`} aria-hidden="true" />
                  {KIND[t.kind].total}
                  <span className="font-semibold tabular-nums">{formatVnd(t.amount)}</span>
                </li>
              ))}
            </ul>
          </section>

          <ul className="space-y-3">
            {tasks.map((order) => {
              const kind = kindOf(order)
              return (
                <li key={order.order_id}>
                  <Card>
                    <CardContent className="flex flex-wrap items-center justify-between gap-4">
                      <div className="space-y-1.5">
                        <span className={`inline-block rounded-md px-2 py-0.5 text-xs font-semibold ${KIND[kind].tone}`}>
                          {KIND[kind].tag}
                        </span>
                        <h3 className="text-base font-semibold">{rootCauseName(order.root_cause_code)}</h3>
                        <p className="text-sm text-muted-foreground">
                          <span className="font-mono text-xs">{order.order_id}</span> · {order.channel_code}
                        </p>
                      </div>
                      <div className="ml-auto space-y-2 text-right">
                        <p className="text-xl font-semibold tabular-nums">{formatVnd(amountOf(order))}</p>
                        <Button
                          id={`task-btn-${order.order_id}`}
                          type="button"
                          variant={kind === 'transit' ? 'secondary' : 'default'}
                          className="rounded-full px-4"
                          aria-label={`${KIND[kind].action} đơn ${order.order_id}`}
                          onClick={() => {
                            lastOpenedRef.current = order.order_id
                            setSelectedOrderId(order.order_id)
                          }}
                        >
                          {KIND[kind].action}
                          <ArrowRight aria-hidden="true" />
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                </li>
              )
            })}
          </ul>
        </>
      )}
    </div>
  )
}
