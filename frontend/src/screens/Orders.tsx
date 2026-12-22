import { useEffect, useRef, useState } from 'react'
import { AlertTriangle, CircleAlert, X } from 'lucide-react'
import { ApiError } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import {
  isAnomalousOrder,
  parseOrderFilterAction,
  type OrderFilterPatch,
} from '@/domain/assistantActions'
import {
  formatOrderDateRange,
  isOrderInDateRange,
  parseOrderPeriodParams,
} from '@/domain/orderPeriodFilter'
import type {
  ActorRole,
  ApprovalStatus,
  Locale,
  Merchant,
  OrderDateRange,
  OrderPriority,
  OrderSummary,
} from '@/domain/types'
import { OrderDetail } from './OrderDetail.tsx'
import { formatIsoDateTimeToVn } from '@/domain/approval'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import { MockNotice } from '@/components/MockNotice'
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
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

const ALL_FILTER_VALUE = '__all__'

const intFormatter = new Intl.NumberFormat('vi-VN')

const PRIORITY_LABEL: Record<OrderPriority, string> = {
  P1: 'P1',
  P2: 'P2',
  P3: 'P3',
  NONE: 'Không',
}

const APPROVAL_STATUS_LABEL: Record<ApprovalStatus, string> = {
  NONE: 'Không cần duyệt',
  PROPOSED: 'Đã đề xuất',
  PENDING_APPROVAL: 'Chờ phê duyệt',
  APPROVED: 'Đã duyệt',
  REJECTED: 'Từ chối',
}

export interface OrderOpenRequest {
  orderId: string
  nonce: number
}

export interface OrderFilterRequest extends OrderFilterPatch {
  period?: OrderDateRange
  nonce: number
}

const PRIORITY_OPTIONS: readonly OrderPriority[] = ['P1', 'P2', 'P3', 'NONE']

interface OrdersProps {
  merchant: Merchant
  actorRole?: ActorRole
  actorDisplayName?: string
  locale?: Locale
  orderOpenRequest?: OrderOpenRequest | null
  orderFilterRequest?: OrderFilterRequest | null
  navResetNonce?: number
  onSelectedOrderChange?: (orderId: string | null) => void
  onClearOrderFilterRequest?: () => void
  onOpenConsent?: () => void
}

export function Orders({
  merchant,
  actorRole = 'merchant_owner',
  actorDisplayName = 'Chủ cửa hàng',
  locale = 'vi',
  orderOpenRequest,
  orderFilterRequest,
  navResetNonce,
  onSelectedOrderChange,
  onClearOrderFilterRequest,
  onOpenConsent,
}: OrdersProps) {
  const revenueRepo = useRevenueRepository()
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [searchQuery, setSearchQuery] = useState<string>('')
  const [channelFilter, setChannelFilter] = useState<string>('')
  const [rootCauseFilter, setRootCauseFilter] = useState<string>('')
  const [priorityFilter, setPriorityFilter] = useState<string>('')
  const [approvalStatusFilter, setApprovalStatusFilter] = useState<string>('')
  const [onlyAnomaliesFilter, setOnlyAnomaliesFilter] = useState<boolean>(false)
  const [periodFilter, setPeriodFilter] = useState<OrderDateRange | null>(null)
  const [selectedOrderId, setSelectedOrderId] = useState<string | null>(
    orderOpenRequest?.orderId ?? null,
  )
  const lastOpenedOrderIdRef = useRef<string | null>(
    orderOpenRequest?.orderId ?? null,
  )
  const lastAppliedOrderNonceRef = useRef<number>(orderOpenRequest?.nonce ?? 0)
  const lastAppliedFilterNonceRef = useRef<number>(0)
  const lastNavResetNonceRef = useRef<number>(navResetNonce ?? 0)

  useEffect(() => {
    onSelectedOrderChange?.(selectedOrderId)
  }, [selectedOrderId, onSelectedOrderChange])

  useEffect(() => {
    if (!orderOpenRequest) return
    if (orderOpenRequest.nonce === lastAppliedOrderNonceRef.current) return
    lastAppliedOrderNonceRef.current = orderOpenRequest.nonce
    lastOpenedOrderIdRef.current = orderOpenRequest.orderId
    setSelectedOrderId(orderOpenRequest.orderId)
  }, [orderOpenRequest])

  useEffect(() => {
    const nextNonce = navResetNonce ?? 0
    if (nextNonce === lastNavResetNonceRef.current) return
    lastNavResetNonceRef.current = nextNonce
    setSelectedOrderId(null)
    setSearchQuery('')
    setChannelFilter('')
    setRootCauseFilter('')
    setPriorityFilter('')
    setApprovalStatusFilter('')
    setOnlyAnomaliesFilter(false)
    setPeriodFilter(null)
  }, [navResetNonce])

  useEffect(() => {
    if (loading || error || notFound || !orderFilterRequest) return
    if (orderFilterRequest.nonce === lastAppliedFilterNonceRef.current) return
    lastAppliedFilterNonceRef.current = orderFilterRequest.nonce

    const availableChannels = Array.from(
      new Set(orders.map((order) => order.channel_code)),
    )
    const availableRootCauses = Array.from(
      new Set(orders.map((order) => order.root_cause_code)),
    )

    const normalized = parseOrderFilterAction(
      {
        channelCode: orderFilterRequest.channelCode,
        rootCauseCode: orderFilterRequest.rootCauseCode,
        priority: orderFilterRequest.priority,
        approvalStatus: orderFilterRequest.approvalStatus,
        onlyAnomalies: orderFilterRequest.onlyAnomalies,
      },
      {
        channels: availableChannels,
        rootCauses: availableRootCauses,
      },
    )

    setSearchQuery('')
    setChannelFilter(normalized.channelCode ?? '')
    setRootCauseFilter(normalized.rootCauseCode ?? '')
    setPriorityFilter(normalized.priority ?? '')
    setApprovalStatusFilter(normalized.approvalStatus ?? '')
    setOnlyAnomaliesFilter(Boolean(normalized.onlyAnomalies))
    setPeriodFilter(
      orderFilterRequest.period
        ? parseOrderPeriodParams({
            periodFrom: orderFilterRequest.period.periodFrom,
            periodTo: orderFilterRequest.period.periodTo,
          })
        : null,
    )
    setSelectedOrderId(null)
  }, [loading, error, notFound, orders, orderFilterRequest])

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getOrders(merchant.merchant_id, controller.signal)
      .then((result) => {
        setOrders(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        if (err instanceof ApiError && err.status === 404) {
          setOrders([])
          setNotFound(true)
          setError(null)
          return
        }
        setOrders([])
        setNotFound(false)
        setError(
          err instanceof Error
            ? err.message
            : 'Không thể tải danh sách đơn hàng.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, retryCount])

  useEffect(() => {
    if (selectedOrderId !== null || loading) return
    const lastId = lastOpenedOrderIdRef.current
    if (!lastId) return
    lastOpenedOrderIdRef.current = null
    document.getElementById(`order-btn-${lastId}`)?.focus()
  }, [selectedOrderId, loading])

  const openOrder = (orderId: string) => {
    lastOpenedOrderIdRef.current = orderId
    setSelectedOrderId(orderId)
  }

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

  const channelOptions = Array.from(
    new Set(orders.map((order) => order.channel_code)),
  ).sort()

  const rootCauseOptions = Array.from(
    new Set(orders.map((order) => order.root_cause_code)),
  ).sort()

  const approvalStatusSet = new Set<ApprovalStatus>(
    orders.map((order) => order.approval_status),
  )
  if (
    approvalStatusFilter &&
    approvalStatusFilter in APPROVAL_STATUS_LABEL
  ) {
    approvalStatusSet.add(approvalStatusFilter as ApprovalStatus)
  }
  const approvalStatusOptions = Array.from(approvalStatusSet).sort()

  const priorityOptions = PRIORITY_OPTIONS.filter(
    (p) => p === priorityFilter || orders.some((order) => order.priority === p),
  )

  const normalizedQuery = searchQuery.trim().toLowerCase()

  const filteredOrders = orders.filter((order) => {
    if (
      normalizedQuery &&
      !order.order_id.toLowerCase().includes(normalizedQuery)
    ) {
      return false
    }
    if (onlyAnomaliesFilter && !isAnomalousOrder(order)) {
      return false
    }
    if (channelFilter && order.channel_code !== channelFilter) {
      return false
    }
    if (rootCauseFilter && order.root_cause_code !== rootCauseFilter) {
      return false
    }
    if (priorityFilter && order.priority !== priorityFilter) {
      return false
    }
    if (
      approvalStatusFilter &&
      order.approval_status !== approvalStatusFilter
    ) {
      return false
    }
    if (periodFilter && !isOrderInDateRange(order.order_time, periodFilter)) {
      return false
    }
    return true
  })

  const activeFilterChips: { key: string; label: string; onClear: () => void }[] = []
  if (onlyAnomaliesFilter) {
    activeFilterChips.push({
      key: 'only_anomalies',
      label: 'Chỉ đơn bất thường',
      onClear: () => setOnlyAnomaliesFilter(false),
    })
  }
  if (channelFilter) {
    activeFilterChips.push({
      key: 'channel',
      label: `Kênh: ${channelFilter}`,
      onClear: () => setChannelFilter(''),
    })
  }
  if (rootCauseFilter) {
    activeFilterChips.push({
      key: 'root_cause',
      label: `Nguyên nhân: ${rootCauseName(rootCauseFilter)}`,
      onClear: () => setRootCauseFilter(''),
    })
  }
  if (priorityFilter) {
    activeFilterChips.push({
      key: 'priority',
      label: `Ưu tiên: ${PRIORITY_LABEL[priorityFilter as OrderPriority] ?? priorityFilter}`,
      onClear: () => setPriorityFilter(''),
    })
  }
  if (approvalStatusFilter) {
    activeFilterChips.push({
      key: 'approval',
      label: `Duyệt: ${APPROVAL_STATUS_LABEL[approvalStatusFilter as ApprovalStatus] ?? approvalStatusFilter}`,
      onClear: () => setApprovalStatusFilter(''),
    })
  }
  if (periodFilter) {
    activeFilterChips.push({
      key: 'period',
      label: `Khoảng ngày: ${formatOrderDateRange(periodFilter)}`,
      onClear: () => setPeriodFilter(null),
    })
  }
  if (normalizedQuery) {
    activeFilterChips.push({
      key: 'search',
      label: `Mã đơn: "${searchQuery.trim()}"`,
      onClear: () => setSearchQuery(''),
    })
  }

  const hasActiveFilters = activeFilterChips.length > 0

  const resetAllFilters = () => {
    setSearchQuery('')
    setChannelFilter('')
    setRootCauseFilter('')
    setPriorityFilter('')
    setApprovalStatusFilter('')
    setOnlyAnomaliesFilter(false)
    setPeriodFilter(null)
    onClearOrderFilterRequest?.()
  }

  return (
    <div className="space-y-4">
      <MockNotice />

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tải danh sách đơn hàng...
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {revenueRepo.isLiveMode()
              ? 'Chưa có dữ liệu đơn hàng cho cửa hàng này.'
              : 'Chưa có dữ liệu mock cho cửa hàng này'}
          </CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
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
      )}

      {!loading && !notFound && !error && (
        <>
          <section aria-label="Bộ lọc đơn hàng">
            <Card>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
                  <div className="space-y-1.5">
                    <Label
                      htmlFor="order-search"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      Tìm mã đơn hàng
                    </Label>
                    <Input
                      id="order-search"
                      type="search"
                      className="h-9 bg-card"
                      placeholder="Ví dụ: ORD-00047"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                    />
                  </div>

                  <div className="space-y-1.5">
                    <Label
                      htmlFor="filter-channel"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      Kênh bán hàng
                    </Label>
                    <Select
                      value={channelFilter || ALL_FILTER_VALUE}
                      onValueChange={(value) =>
                        setChannelFilter(
                          value === ALL_FILTER_VALUE ? '' : value,
                        )
                      }
                    >
                      <SelectTrigger
                        id="filter-channel"
                        className="h-9 w-full bg-card"
                      >
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent position="popper" className="max-h-72">
                        <SelectItem value={ALL_FILTER_VALUE}>
                          Tất cả kênh
                        </SelectItem>
                        {channelOptions
                          .filter((v) => v.length > 0 && v !== ALL_FILTER_VALUE)
                          .map((channel) => (
                          <SelectItem key={channel} value={channel}>
                            {channel}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-1.5">
                    <Label
                      htmlFor="filter-root-cause"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      Nguyên nhân
                    </Label>
                    <Select
                      value={rootCauseFilter || ALL_FILTER_VALUE}
                      onValueChange={(value) =>
                        setRootCauseFilter(
                          value === ALL_FILTER_VALUE ? '' : value,
                        )
                      }
                    >
                      <SelectTrigger
                        id="filter-root-cause"
                        className="h-9 w-full bg-card"
                      >
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent position="popper" className="max-h-72">
                        <SelectItem value={ALL_FILTER_VALUE}>
                          Tất cả nguyên nhân
                        </SelectItem>
                        {rootCauseOptions
                          .filter((v) => v.length > 0 && v !== ALL_FILTER_VALUE)
                          .map((code) => (
                          <SelectItem key={code} value={code}>
                            {rootCauseName(code)}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-1.5">
                    <Label
                      htmlFor="filter-priority"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      Mức ưu tiên
                    </Label>
                    <Select
                      value={priorityFilter || ALL_FILTER_VALUE}
                      onValueChange={(value) =>
                        setPriorityFilter(
                          value === ALL_FILTER_VALUE ? '' : value,
                        )
                      }
                    >
                      <SelectTrigger
                        id="filter-priority"
                        className="h-9 w-full bg-card"
                      >
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent position="popper" className="max-h-72">
                        <SelectItem value={ALL_FILTER_VALUE}>
                          Tất cả mức ưu tiên
                        </SelectItem>
                        {priorityOptions.map((priority) => (
                          <SelectItem key={priority} value={priority}>
                            {PRIORITY_LABEL[priority] ?? priority}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-1.5">
                    <Label
                      htmlFor="filter-approval-status"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      Trạng thái duyệt
                    </Label>
                    <Select
                      value={approvalStatusFilter || ALL_FILTER_VALUE}
                      onValueChange={(value) =>
                        setApprovalStatusFilter(
                          value === ALL_FILTER_VALUE ? '' : value,
                        )
                      }
                    >
                      <SelectTrigger
                        id="filter-approval-status"
                        className="h-9 w-full bg-card"
                      >
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent position="popper" className="max-h-72">
                        <SelectItem value={ALL_FILTER_VALUE}>
                          Tất cả trạng thái
                        </SelectItem>
                        {approvalStatusOptions
                          .filter(
                            (v) =>
                              v.length > 0 &&
                              (v as string) !== ALL_FILTER_VALUE,
                          )
                          .map((status) => (
                          <SelectItem key={status} value={status}>
                            {APPROVAL_STATUS_LABEL[status] ?? status} ({status})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      aria-pressed={onlyAnomaliesFilter}
                      onClick={() => setOnlyAnomaliesFilter((prev) => !prev)}
                      className={`inline-flex h-8 items-center gap-1.5 rounded-full border px-3 text-xs font-semibold transition-colors ${
                        onlyAnomaliesFilter
                          ? 'border-brand bg-status-success-bg text-brand-dark'
                          : 'border-surface-border bg-card text-ink-secondary hover:bg-surface-hover hover:text-ink'
                      }`}
                    >
                      <AlertTriangle className="size-3.5 shrink-0" aria-hidden="true" />
                      <span>Chỉ đơn bất thường</span>
                    </button>
                    <span className="text-xs text-muted-foreground tabular-nums">
                      Hiển thị {intFormatter.format(filteredOrders.length)} /{' '}
                      {intFormatter.format(orders.length)} đơn hàng của{' '}
                      {merchant.merchant_id}
                    </span>
                  </div>
                  {hasActiveFilters && (
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={resetAllFilters}
                    >
                      <X className="size-3.5" aria-hidden="true" />
                      Xóa bộ lọc
                    </Button>
                  )}
                </div>

                {activeFilterChips.length > 0 && (
                  <div
                    aria-label="Bộ lọc đang áp dụng"
                    className="flex flex-wrap items-center gap-1.5"
                  >
                    {activeFilterChips.map((chip) => (
                      <button
                        key={chip.key}
                        type="button"
                        onClick={() => {
                          chip.onClear()
                          if (activeFilterChips.length === 1) {
                            onClearOrderFilterRequest?.()
                          }
                        }}
                        className="inline-flex items-center gap-1 rounded-full border border-surface-border bg-status-success-bg/70 px-2.5 py-1 text-[11.5px] font-medium text-brand-dark tabular-nums transition-colors hover:bg-status-success-bg"
                      >
                        <span>{chip.label}</span>
                        <X className="size-3 shrink-0" aria-hidden="true" />
                      </button>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </section>

          <section aria-label="Danh sách đơn hàng">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">Hàng đợi đơn hàng</h3>
                </CardTitle>
                <CardDescription>
                  Nhấn vào một dòng để xem chi tiết đối soát và bằng chứng đơn
                  hàng.
                </CardDescription>
              </CardHeader>

              <CardContent>
                {orders.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    Cửa hàng này hiện chưa có đơn hàng nào trong hàng đợi.
                  </p>
                ) : filteredOrders.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    Không có đơn hàng nào khớp với điều kiện lọc hiện tại.
                  </p>
                ) : (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead scope="col">Mã đơn</TableHead>
                        <TableHead scope="col">Kênh</TableHead>
                        <TableHead scope="col">Thời gian đặt</TableHead>
                        <TableHead scope="col" className="text-right">
                          Khách phải trả
                        </TableHead>
                        <TableHead scope="col">Nguyên nhân</TableHead>
                        <TableHead scope="col">Ưu tiên</TableHead>
                        <TableHead scope="col" className="text-right">
                          Sai lệch mở
                        </TableHead>
                        <TableHead scope="col">Cấp duyệt</TableHead>
                        <TableHead scope="col">Trạng thái duyệt</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {filteredOrders.map((order) => (
                        <TableRow
                          key={order.order_id}
                          className="cursor-pointer hover:bg-primary/5"
                          onClick={() => openOrder(order.order_id)}
                        >
                          <TableCell>
                            <Button
                              id={`order-btn-${order.order_id}`}
                              type="button"
                              variant="link"
                              size="sm"
                              className="h-auto p-0 font-mono text-xs font-semibold underline"
                              onClick={(e) => {
                                e.stopPropagation()
                                openOrder(order.order_id)
                              }}
                            >
                              {order.order_id}
                            </Button>
                          </TableCell>
                          <TableCell>
                            <Badge
                              variant="outline"
                              className="bg-muted/50 font-mono text-xs font-semibold"
                            >
                              {order.channel_code}
                            </Badge>
                          </TableCell>
                          <TableCell className="whitespace-nowrap tabular-nums">
                            {formatIsoDateTimeToVn(order.order_time)}
                          </TableCell>
                          <TableCell className="text-right tabular-nums">
                            {formatVnd(order.customer_payable_vnd)}
                          </TableCell>
                          <TableCell className="whitespace-normal">
                            <span className="font-mono text-xs">
                              <span className="block font-sans text-sm">
                                {rootCauseName(order.root_cause_code)}
                              </span>
                              {order.root_cause_code}
                            </span>
                            {order.root_cause_code === 'IN_TRANSIT' && (
                              <div className="mt-0.5 text-xs text-muted-foreground">
                                Không cần hành động — chờ hết hạn
                              </div>
                            )}
                          </TableCell>
                          <TableCell>
                            {PRIORITY_LABEL[order.priority] ?? order.priority}
                          </TableCell>
                          <TableCell className="text-right tabular-nums">
                            {formatVnd(order.open_exposure_vnd)}
                          </TableCell>
                          <TableCell className="whitespace-nowrap">
                            Cấp {order.approval_level}
                          </TableCell>
                          <TableCell>
                            {APPROVAL_STATUS_LABEL[order.approval_status] ??
                              order.approval_status}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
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
