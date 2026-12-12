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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

type Kind = 'refund' | 'chase' | 'check' | 'transit'

const KIND = {
  refund: { tag: 'Làm trước · tiền của khách', tone: 'bg-red-100 text-red-800', bar: 'bg-[#d92d20]', total: 'Hoàn khách', action: 'Xem và hoàn tiền' },
  chase: { tag: 'Cần truy thu', tone: 'bg-amber-100 text-amber-900', bar: 'bg-[#dc8a00]', total: 'Truy thu', action: 'Xem và xử lý' },
  check: { tag: 'Cần sửa sổ', tone: 'bg-stone-200 text-stone-800', bar: '', total: '', action: 'Xem và xử lý' },
  transit: { tag: 'Không cần làm gì', tone: 'bg-blue-100 text-blue-800', bar: 'bg-[#1f6feb]', total: 'Đang về', action: 'Xem' },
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
    <div className="space-y-4">
      <h2 className="text-lg font-semibold">Việc cần làm</h2>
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
          <dl className="grid overflow-hidden rounded-lg border border-border bg-card sm:grid-cols-2 lg:grid-cols-4">
            {[{ label: 'Tổng cần theo dõi', amount: grandTotal, bar: 'bg-primary' }, ...totals.map((t) => ({ label: KIND[t.kind].total, amount: t.amount, bar: KIND[t.kind].bar }))].map((cell) => (
              <div key={cell.label} className="border-border px-5 py-4 not-first:border-t sm:not-first:border-l lg:not-first:border-t-0">
                <dt className="flex items-center gap-2 text-[11px] font-semibold tracking-wider text-muted-foreground uppercase">
                  <span className={`h-3 w-1 rounded-sm ${cell.bar}`} aria-hidden="true" />
                  {cell.label}
                </dt>
                <dd className="mt-1 font-mono text-2xl font-semibold tracking-tight tabular-nums">{formatVnd(cell.amount)}</dd>
              </div>
            ))}
          </dl>

          <Card className="gap-0 py-0">
            <CardContent className="px-0">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead scope="col" className="pl-5">Ưu tiên / Vấn đề</TableHead>
                    <TableHead scope="col">Đơn</TableHead>
                    <TableHead scope="col">Kênh</TableHead>
                    <TableHead scope="col" className="text-right">Số tiền</TableHead>
                    <TableHead scope="col" className="pr-5 text-right">Thao tác</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {tasks.map((order) => {
                    const kind = kindOf(order)
                    return (
                      <TableRow key={order.order_id}>
                        <TableCell className="min-w-64 py-3 pl-5 whitespace-normal">
                          <p className="font-semibold">{rootCauseName(order.root_cause_code)}</p>
                          <span className={`mt-1 inline-block rounded-sm px-1.5 py-0.5 text-[11px] font-semibold ${KIND[kind].tone}`}>
                            {KIND[kind].tag}
                          </span>
                        </TableCell>
                        <TableCell className="font-mono text-xs">{order.order_id}</TableCell>
                        <TableCell className="text-xs">{order.channel_code}</TableCell>
                        <TableCell className="text-right font-mono text-sm font-semibold tabular-nums">
                          {formatVnd(amountOf(order))}
                        </TableCell>
                        <TableCell className="pr-5 text-right">
                          <Button
                            id={`task-btn-${order.order_id}`}
                            type="button"
                            variant={kind === 'transit' ? 'outline' : 'default'}
                            size="sm"
                            aria-label={`${KIND[kind].action} đơn ${order.order_id}`}
                            onClick={() => {
                              lastOpenedRef.current = order.order_id
                              setSelectedOrderId(order.order_id)
                            }}
                          >
                            {kind === 'transit' ? 'Xem' : 'Xử lý'}
                            <ArrowRight aria-hidden="true" />
                          </Button>
                        </TableCell>
                      </TableRow>
                    )
                  })}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  )
}
