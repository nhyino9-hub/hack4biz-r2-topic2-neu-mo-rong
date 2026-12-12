import { useEffect, useRef, useState } from 'react'
import {
  ArrowRightIcon, ArrowUUpLeftIcon, HandCoinsIcon, HourglassMediumIcon,
  WalletIcon, WarningCircleIcon, XIcon,
} from '@phosphor-icons/react'
import { ApiError, getOrders, type Merchant, type OrderSummary } from '../apiClient.ts'
import { formatVnd, rootCauseName } from '../rootCauses.ts'
import { IconTile, MockNotice, issueLook } from '../icons.tsx'
import { OrderDetail } from './OrderDetail.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

type Kind = 'refund' | 'chase' | 'check' | 'transit'

const KIND = {
  refund: { tag: 'Làm trước · tiền của khách', chip: 'bg-[#fff1f3] text-[#be123c]', caption: 'Hoàn khách', action: 'Xem và hoàn tiền' },
  chase: { tag: 'Cần truy thu', chip: 'bg-[#fff4e5] text-[#b54708]', caption: 'Truy thu', action: 'Xem và xử lý' },
  check: { tag: 'Cần sửa sổ', chip: 'bg-[#f4efff] text-[#6d28d9]', caption: 'Cần sửa sổ', action: 'Xem và xử lý' },
  transit: { tag: 'Không cần làm gì', chip: 'bg-[#e6f8fc] text-[#0e7490]', caption: 'Đang về', action: 'Xem' },
} as const

const TOTALS = [
  { kind: 'refund', label: 'Hoàn khách', tone: 'rose', icon: ArrowUUpLeftIcon, bar: 'bg-[#e11d48]' },
  { kind: 'chase', label: 'Truy thu', tone: 'orange', icon: HandCoinsIcon, bar: 'bg-[#e8590c]' },
  { kind: 'transit', label: 'Đang về', tone: 'cyan', icon: HourglassMediumIcon, bar: 'bg-[#0891b2]' },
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

export function Home({ merchant }: { merchant: Merchant }) {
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
      <OrderDetail key={selectedOrderId} orderId={selectedOrderId} onBack={() => setSelectedOrderId(null)} />
    )
  }

  const tasks = orders
    .filter(
      (o) =>
        o.root_cause_code === 'IN_TRANSIT' ||
        (o.approval_level > 0 && o.approval_status !== 'APPROVED' && o.approval_status !== 'REJECTED'),
    )
    .sort((a, b) => RANK[kindOf(a)] - RANK[kindOf(b)] || amountOf(b) - amountOf(a))

  const totals = TOTALS.map((t) => ({
    ...t,
    amount: tasks.filter((o) => kindOf(o) === t.kind).reduce((sum, o) => sum + amountOf(o), 0),
  }))
  const grandTotal = totals.reduce((sum, t) => sum + t.amount, 0)
  const codes = [...new Set(tasks.map((o) => o.root_cause_code))]
  const shown = filter ? tasks.filter((o) => o.root_cause_code === filter) : tasks

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-2xl font-extrabold tracking-tight">Việc cần làm</h2>
        <MockNotice />
      </div>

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
        <Alert variant="destructive" className="bg-[#fff1f3]">
          <WarningCircleIcon weight="bold" aria-hidden="true" />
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
          <section aria-label="Tổng tiền cần theo dõi" className="surface float p-5 sm:p-6">
            <div className="grid gap-5 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,2fr)] lg:items-center">
              <div className="flex items-center gap-4">
                <IconTile icon={WalletIcon} tone="blue" size="lg" />
                <div>
                  <p className="text-sm font-semibold text-muted-foreground">Tổng cần theo dõi</p>
                  <p className="text-3xl font-extrabold tracking-tight whitespace-nowrap tabular-nums sm:text-4xl">
                    {formatVnd(grandTotal)}
                  </p>
                </div>
              </div>
              <dl className="grid gap-4 sm:grid-cols-3">
                {totals.map((t) => (
                  <div key={t.kind} className="flex items-center gap-3 border-border sm:border-l sm:pl-4">
                    <IconTile icon={t.icon} tone={t.tone} />
                    <div>
                      <dt className="text-xs font-semibold text-muted-foreground">{t.label}</dt>
                      <dd className="text-lg font-extrabold whitespace-nowrap tabular-nums">{formatVnd(t.amount)}</dd>
                      {t.kind === 'transit' && <dd className="text-xs text-muted-foreground">Số khách đã trả</dd>}
                    </div>
                  </div>
                ))}
              </dl>
            </div>
            {grandTotal > 0 && (
              <div className="mt-5 flex h-2.5 gap-0.5 overflow-hidden rounded-full" aria-hidden="true">
                {totals.filter((t) => t.amount > 0).map((t) => (
                  <span key={t.kind} className={t.bar} style={{ flex: t.amount }} />
                ))}
              </div>
            )}
          </section>

          <section aria-labelledby="issue-types">
            <div className="mb-2 flex items-center justify-between gap-2">
              <h3 id="issue-types" className="font-bold">Theo loại vấn đề</h3>
              {filter && (
                <Button type="button" variant="outline" size="sm" onClick={() => setFilter(null)}>
                  <XIcon weight="bold" aria-hidden="true" />
                  Xóa lọc
                </Button>
              )}
            </div>
            <ul className="grid grid-cols-4 gap-2 lg:grid-cols-8">
              {codes.map((code) => (
                <li key={code}>
                  <button
                    type="button"
                    aria-pressed={filter === code}
                    onClick={() => setFilter(filter === code ? null : code)}
                    className="lift flex size-full flex-col items-center gap-2 rounded-2xl p-2 text-center aria-pressed:bg-accent aria-pressed:ring-2 aria-pressed:ring-primary"
                  >
                    <span className="relative">
                      <IconTile {...issueLook(code)} size="lg" />
                      <span className="absolute -top-1.5 -right-1.5 grid size-5 place-items-center rounded-full bg-foreground text-[11px] font-bold text-white">
                        {tasks.filter((o) => o.root_cause_code === code).length}
                      </span>
                    </span>
                    <span className="text-xs font-semibold">{rootCauseName(code)}</span>
                  </button>
                </li>
              ))}
            </ul>
            <p className="sr-only" aria-live="polite">Hiển thị {shown.length}/{tasks.length} việc</p>
          </section>

          <ul className="grid gap-3 xl:grid-cols-2">
            {shown.map((order) => {
              const kind = kindOf(order)
              return (
                <li key={order.order_id} className="surface lift flex flex-wrap items-center gap-4 p-4">
                  <IconTile {...issueLook(order.root_cause_code)} />
                  <div className="min-w-0 flex-1 basis-40 space-y-1">
                    <h3 className="font-bold">{rootCauseName(order.root_cause_code)}</h3>
                    <p className="text-xs text-muted-foreground">
                      <span className="font-mono">{order.order_id}</span> · {order.channel_code}
                    </p>
                    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-semibold ${KIND[kind].chip}`}>
                      {KIND[kind].tag}
                    </span>
                  </div>
                  <div className="ml-auto flex flex-col items-end gap-1">
                    <p className="text-lg font-extrabold whitespace-nowrap tabular-nums">{formatVnd(amountOf(order))}</p>
                    <p className="text-xs text-muted-foreground">{KIND[kind].caption}</p>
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
                      <ArrowRightIcon weight="bold" aria-hidden="true" />
                    </Button>
                  </div>
                </li>
              )
            })}
          </ul>
        </>
      )}
    </div>
  )
}
