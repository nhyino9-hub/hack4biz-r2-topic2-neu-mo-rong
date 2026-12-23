import { useEffect, useRef, useState } from 'react'
import {
  AlertTriangle,
  ArrowDownLeft,
  ArrowUpRight,
  CircleAlert,
  CircleCheck,
  Clock,
  FileText,
  TriangleAlert,
  X,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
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
import { Button } from '@/components/ui/button'
import { ChannelTag } from '@/components/ui/channel-badge'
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

const PRIORITY_LABEL_EN: Record<OrderPriority, string> = {
  P1: 'P1',
  P2: 'P2',
  P3: 'P3',
  NONE: 'None',
}

function priorityLabel(priority: OrderPriority, locale: Locale): string {
  return locale === 'en'
    ? (PRIORITY_LABEL_EN[priority] ?? priority)
    : (PRIORITY_LABEL[priority] ?? priority)
}

const APPROVAL_STATUS_LABEL: Record<ApprovalStatus, string> = {
  NONE: 'Không cần duyệt',
  PROPOSED: 'Đã đề xuất',
  PENDING_APPROVAL: 'Chờ phê duyệt',
  APPROVED: 'Đã duyệt',
  REJECTED: 'Từ chối',
}

const APPROVAL_STATUS_LABEL_EN: Record<ApprovalStatus, string> = {
  NONE: 'No approval required',
  PROPOSED: 'Proposed',
  PENDING_APPROVAL: 'Pending approval',
  APPROVED: 'Approved',
  REJECTED: 'Rejected',
}

function approvalStatusLabel(status: ApprovalStatus, locale: Locale): string {
  return locale === 'en'
    ? (APPROVAL_STATUS_LABEL_EN[status] ?? status)
    : (APPROVAL_STATUS_LABEL[status] ?? status)
}

const LOAD_ERROR_FALLBACK = 'Không thể tải danh sách đơn hàng.'

const COPY = {
  vi: {
    loadError: LOAD_ERROR_FALLBACK,
    onlyAnomalies: 'Chỉ đơn bất thường',
    chipChannel: (channel: string) => `Kênh: ${channel}`,
    chipRootCause: (name: string) => `Nguyên nhân: ${name}`,
    chipPriority: (label: string) => `Ưu tiên: ${label}`,
    chipApproval: (label: string) => `Duyệt: ${label}`,
    chipPeriod: (range: string) => `Khoảng ngày: ${range}`,
    chipSearch: (query: string) => `Mã đơn: "${query}"`,
    loading: 'Đang tải danh sách đơn hàng...',
    notFoundLive: 'Chưa có dữ liệu đơn hàng cho cửa hàng này.',
    notFoundMock: 'Chưa có dữ liệu mock cho cửa hàng này',
    retry: 'Thử lại',
    filterSectionAria: 'Bộ lọc đơn hàng',
    searchLabel: 'Tìm mã đơn hàng',
    searchPlaceholder: 'Ví dụ: ORD-00047',
    channelLabel: 'Kênh bán hàng',
    allChannels: 'Tất cả kênh',
    rootCauseLabel: 'Nguyên nhân',
    allRootCauses: 'Tất cả nguyên nhân',
    priorityLabel: 'Mức ưu tiên',
    allPriorities: 'Tất cả mức ưu tiên',
    approvalStatusLabel: 'Trạng thái duyệt',
    allStatuses: 'Tất cả trạng thái',
    showingCount: (filtered: number, total: number, merchantId: string) =>
      `Hiển thị ${intFormatter.format(filtered)} / ${intFormatter.format(total)} đơn hàng của ${merchantId}`,
    clearFilters: 'Xóa bộ lọc',
    activeFiltersAria: 'Bộ lọc đang áp dụng',
    listSectionAria: 'Danh sách đơn hàng',
    queueTitle: 'Hàng đợi đơn hàng',
    queueDesc:
      'Nhấn vào một dòng để xem chi tiết đối soát và bằng chứng đơn hàng.',
    emptyQueue: 'Cửa hàng này hiện chưa có đơn hàng nào trong hàng đợi.',
    emptyFiltered: 'Không có đơn hàng nào khớp với điều kiện lọc hiện tại.',
    colOrderId: 'Mã đơn',
    colChannel: 'Kênh',
    colOrderTime: 'Thời gian đặt',
    colCustomerPayable: 'Khách phải trả',
    colRootCause: 'Nguyên nhân',
    colPriority: 'Ưu tiên',
    colOpenExposure: 'Sai lệch mở',
    colApprovalLevel: 'Cấp duyệt',
    colApprovalStatus: 'Trạng thái duyệt',
    inTransitHint: 'Không cần hành động — chờ hết hạn',
    approvalLevel: (level: number) => `Cấp ${level}`,
    exposureOverpaidSr: 'Thu thừa của khách: ',
    exposureShortageSr: 'Chưa nhận đủ: ',
    exposureBalancedSr: 'Không lệch: ',
    exposureMatchedSr: 'Không có sai lệch, đã khớp',
    priorityNoneSr: 'Không có mức ưu tiên',
  },
  en: {
    loadError: 'Unable to load the order list.',
    onlyAnomalies: 'Anomalous orders only',
    chipChannel: (channel: string) => `Channel: ${channel}`,
    chipRootCause: (name: string) => `Root cause: ${name}`,
    chipPriority: (label: string) => `Priority: ${label}`,
    chipApproval: (label: string) => `Approval: ${label}`,
    chipPeriod: (range: string) => `Date range: ${range}`,
    chipSearch: (query: string) => `Order ID: "${query}"`,
    loading: 'Loading orders...',
    notFoundLive: 'No order data for this shop yet.',
    notFoundMock: 'No sample data for this shop yet',
    retry: 'Retry',
    filterSectionAria: 'Order filters',
    searchLabel: 'Search order ID',
    searchPlaceholder: 'e.g. ORD-00047',
    channelLabel: 'Sales channel',
    allChannels: 'All channels',
    rootCauseLabel: 'Root cause',
    allRootCauses: 'All root causes',
    priorityLabel: 'Priority',
    allPriorities: 'All priorities',
    approvalStatusLabel: 'Approval status',
    allStatuses: 'All statuses',
    showingCount: (filtered: number, total: number, merchantId: string) =>
      `Showing ${intFormatter.format(filtered)} of ${intFormatter.format(total)} ${total === 1 ? 'order' : 'orders'} for ${merchantId}`,
    clearFilters: 'Clear filters',
    activeFiltersAria: 'Active filters',
    listSectionAria: 'Order list',
    queueTitle: 'Order queue',
    queueDesc: 'Click a row to view reconciliation details and order evidence.',
    emptyQueue: 'This shop has no orders in the queue yet.',
    emptyFiltered: 'No orders match the current filters.',
    colOrderId: 'Order ID',
    colChannel: 'Channel',
    colOrderTime: 'Order time',
    colCustomerPayable: 'Customer payable',
    colRootCause: 'Root cause',
    colPriority: 'Priority',
    colOpenExposure: 'Open discrepancy',
    colApprovalLevel: 'Approval level',
    colApprovalStatus: 'Approval status',
    inTransitHint: 'No action needed — awaiting payout window',
    approvalLevel: (level: number) => `Level ${level}`,
    exposureOverpaidSr: 'Customer overpaid: ',
    exposureShortageSr: 'Not fully received: ',
    exposureBalancedSr: 'Balanced: ',
    exposureMatchedSr: 'No discrepancy, matched',
    priorityNoneSr: 'No priority',
  },
} as const

type RootCauseTone = 'matched' | 'in_transit' | 'book_fix' | 'overpaid' | 'shortage'

function getRootCauseTone(order: OrderSummary): RootCauseTone {
  if (order.root_cause_code === 'NONE' && order.open_exposure_vnd === 0) {
    return 'matched'
  }
  if (order.root_cause_code === 'IN_TRANSIT') {
    return 'in_transit'
  }
  if (order.open_exposure_vnd < 0) {
    return 'overpaid'
  }
  if (order.open_exposure_vnd > 0) {
    return 'shortage'
  }
  return 'book_fix'
}

function priorityPillClasses(priority: OrderPriority): string | null {
  switch (priority) {
    case 'P1':
      return 'bg-status-danger-bg text-status-danger-fg'
    case 'P2':
      return 'bg-status-warning-bg text-status-warning-fg'
    case 'P3':
      return 'bg-status-info-bg text-status-info-fg'
    case 'NONE':
      return null
  }
}

function approvalStatusPillClasses(status: ApprovalStatus): string {
  switch (status) {
    case 'APPROVED':
      return 'bg-status-success-bg text-status-success-fg font-semibold'
    case 'REJECTED':
      return 'bg-status-danger-bg text-status-danger-fg font-semibold'
    case 'PENDING_APPROVAL':
      return 'bg-status-warning-bg text-status-warning-fg font-semibold'
    case 'PROPOSED':
      return 'bg-status-info-bg text-status-info-fg font-semibold'
    case 'NONE':
      return 'bg-surface-subtle text-ink-muted font-medium'
  }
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
  const c = COPY[locale]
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
          err instanceof Error ? err.message : LOAD_ERROR_FALLBACK,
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
      label: c.onlyAnomalies,
      onClear: () => setOnlyAnomaliesFilter(false),
    })
  }
  if (channelFilter) {
    activeFilterChips.push({
      key: 'channel',
      label: c.chipChannel(channelFilter),
      onClear: () => setChannelFilter(''),
    })
  }
  if (rootCauseFilter) {
    activeFilterChips.push({
      key: 'root_cause',
      label: c.chipRootCause(rootCauseName(rootCauseFilter, locale)),
      onClear: () => setRootCauseFilter(''),
    })
  }
  if (priorityFilter) {
    activeFilterChips.push({
      key: 'priority',
      label: c.chipPriority(
        priorityLabel(priorityFilter as OrderPriority, locale),
      ),
      onClear: () => setPriorityFilter(''),
    })
  }
  if (approvalStatusFilter) {
    activeFilterChips.push({
      key: 'approval',
      label: c.chipApproval(
        approvalStatusLabel(approvalStatusFilter as ApprovalStatus, locale),
      ),
      onClear: () => setApprovalStatusFilter(''),
    })
  }
  if (periodFilter) {
    activeFilterChips.push({
      key: 'period',
      label: c.chipPeriod(formatOrderDateRange(periodFilter)),
      onClear: () => setPeriodFilter(null),
    })
  }
  if (normalizedQuery) {
    activeFilterChips.push({
      key: 'search',
      label: c.chipSearch(searchQuery.trim()),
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

  const displayError = error
    ? error === LOAD_ERROR_FALLBACK
      ? c.loadError
      : errorText(error, locale)
    : null

  return (
    <div className="space-y-4">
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

      {!loading && displayError && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{displayError}</span>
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

      {!loading && !notFound && !error && (
        <>
          <section aria-label={c.filterSectionAria}>
            <Card>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
                  <div className="space-y-1.5">
                    <Label
                      htmlFor="order-search"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      {c.searchLabel}
                    </Label>
                    <Input
                      id="order-search"
                      type="search"
                      className="h-9 bg-card"
                      placeholder={c.searchPlaceholder}
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                    />
                  </div>

                  <div className="space-y-1.5">
                    <Label
                      htmlFor="filter-channel"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      {c.channelLabel}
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
                          {c.allChannels}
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
                      {c.rootCauseLabel}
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
                          {c.allRootCauses}
                        </SelectItem>
                        {rootCauseOptions
                          .filter((v) => v.length > 0 && v !== ALL_FILTER_VALUE)
                          .map((code) => (
                          <SelectItem key={code} value={code}>
                            {rootCauseName(code, locale)}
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
                      {c.priorityLabel}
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
                          {c.allPriorities}
                        </SelectItem>
                        {priorityOptions.map((priority) => (
                          <SelectItem key={priority} value={priority}>
                            {priorityLabel(priority, locale)}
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
                      {c.approvalStatusLabel}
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
                          {c.allStatuses}
                        </SelectItem>
                        {approvalStatusOptions
                          .filter(
                            (v) =>
                              v.length > 0 &&
                              (v as string) !== ALL_FILTER_VALUE,
                          )
                          .map((status) => (
                          <SelectItem key={status} value={status}>
                            {approvalStatusLabel(status, locale)} ({status})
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
                      <span>{c.onlyAnomalies}</span>
                    </button>
                    <span className="text-xs text-muted-foreground tabular-nums">
                      {c.showingCount(
                        filteredOrders.length,
                        orders.length,
                        merchant.merchant_id,
                      )}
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
                      {c.clearFilters}
                    </Button>
                  )}
                </div>

                {activeFilterChips.length > 0 && (
                  <div
                    aria-label={c.activeFiltersAria}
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
                        className="inline-flex items-center gap-1 rounded-full border border-surface-border bg-status-success-bg/70 px-2.5 py-1 text-[0.71875rem] font-medium text-brand-dark tabular-nums transition-colors hover:bg-status-success-bg"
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

          <section aria-label={c.listSectionAria}>
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">{c.queueTitle}</h3>
                </CardTitle>
                <CardDescription>{c.queueDesc}</CardDescription>
              </CardHeader>

              <CardContent>
                {orders.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    {c.emptyQueue}
                  </p>
                ) : filteredOrders.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    {c.emptyFiltered}
                  </p>
                ) : (
                  <Table className="text-xs">
                    <TableHeader>
                      <TableRow>
                        <TableHead scope="col" className="px-1.5">
                          {c.colOrderId}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5">
                          {c.colChannel}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5">
                          {c.colOrderTime}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5 text-right">
                          {c.colCustomerPayable}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5">
                          {c.colRootCause}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5">
                          {c.colPriority}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5 text-right">
                          {c.colOpenExposure}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5">
                          {c.colApprovalLevel}
                        </TableHead>
                        <TableHead scope="col" className="px-1.5">
                          {c.colApprovalStatus}
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {filteredOrders.map((order) => {
                        const rootTone = getRootCauseTone(order)
                        const isMatched = rootTone === 'matched'
                        const isResolved =
                          order.approval_status === 'APPROVED' ||
                          order.approval_status === 'REJECTED'
                        const needsWork =
                          !isResolved &&
                          order.root_cause_code !== 'IN_TRANSIT' &&
                          order.open_exposure_vnd !== 0
                        const rowToneClass = needsWork
                          ? order.open_exposure_vnd < 0
                            ? 'bg-status-danger-bg/25 hover:bg-status-danger-bg/45'
                            : 'bg-status-warning-bg/25 hover:bg-status-warning-bg/45'
                          : rootTone === 'book_fix' && !isResolved
                            ? 'bg-status-info-bg/20 hover:bg-status-info-bg/35'
                            : 'hover:bg-surface-hover'
                        const priorityClasses = priorityPillClasses(
                          order.priority,
                        )
                        const exposureClass =
                          order.open_exposure_vnd < 0
                            ? 'font-bold text-status-danger-fg'
                            : order.open_exposure_vnd > 0
                              ? 'font-bold text-status-warning-fg'
                              : 'font-normal text-ink-muted'

                        return (
                          <TableRow
                            key={order.order_id}
                            className={`cursor-pointer ${rowToneClass}`}
                            onClick={() => openOrder(order.order_id)}
                          >
                            <TableCell className="px-1.5 py-2">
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
                            <TableCell className="px-1.5 py-2">
                              <ChannelTag channelCode={order.channel_code} />
                            </TableCell>
                            <TableCell className="px-1.5 py-2 whitespace-nowrap text-ink-secondary tabular-nums">
                              {formatIsoDateTimeToVn(order.order_time)}
                            </TableCell>
                            <TableCell className="px-1.5 py-2 text-right text-ink tabular-nums">
                              {formatVnd(order.customer_payable_vnd)}
                            </TableCell>
                            <TableCell className="max-w-[14rem] px-1.5 py-2 whitespace-normal">
                              <span
                                title={order.root_cause_code}
                                className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[0.71875rem] leading-tight font-semibold ${
                                  rootTone === 'overpaid'
                                    ? 'bg-status-danger-bg text-status-danger-fg'
                                    : rootTone === 'shortage'
                                      ? 'bg-status-warning-bg text-status-warning-fg'
                                      : rootTone === 'in_transit' ||
                                          rootTone === 'book_fix'
                                        ? 'bg-status-info-bg text-status-info-fg'
                                        : 'bg-status-success-bg/70 font-medium text-status-success-fg'
                                }`}
                              >
                                {rootTone === 'overpaid' && (
                                  <CircleAlert
                                    className="size-3 shrink-0"
                                    aria-hidden="true"
                                  />
                                )}
                                {rootTone === 'shortage' && (
                                  <TriangleAlert
                                    className="size-3 shrink-0"
                                    aria-hidden="true"
                                  />
                                )}
                                {rootTone === 'in_transit' && (
                                  <Clock
                                    className="size-3 shrink-0"
                                    aria-hidden="true"
                                  />
                                )}
                                {rootTone === 'book_fix' && (
                                  <FileText
                                    className="size-3 shrink-0"
                                    aria-hidden="true"
                                  />
                                )}
                                {rootTone === 'matched' && (
                                  <CircleCheck
                                    className="size-3 shrink-0"
                                    aria-hidden="true"
                                  />
                                )}
                                <span>
                                  {rootCauseName(order.root_cause_code, locale)}
                                </span>
                              </span>
                              {order.root_cause_code === 'IN_TRANSIT' && (
                                <div className="mt-0.5 text-[0.6875rem] text-ink-muted">
                                  {c.inTransitHint}
                                </div>
                              )}
                            </TableCell>
                            <TableCell className="px-1.5 py-2">
                              {priorityClasses ? (
                                <span
                                  className={`inline-flex items-center rounded-full px-2 py-0.5 text-[0.71875rem] font-semibold whitespace-nowrap ${priorityClasses}`}
                                >
                                  {priorityLabel(order.priority, locale)}
                                </span>
                              ) : isMatched ? (
                                <span className="text-xs text-ink-muted">
                                  <span aria-hidden="true">—</span>
                                  <span className="sr-only">
                                    {c.priorityNoneSr}
                                  </span>
                                </span>
                              ) : (
                                <span className="text-xs text-ink-muted">
                                  {priorityLabel(order.priority, locale)}
                                </span>
                              )}
                            </TableCell>
                            <TableCell
                              className={`px-1.5 py-2 text-right whitespace-nowrap tabular-nums ${exposureClass}`}
                            >
                              {isMatched ? (
                                <>
                                  <span aria-hidden="true">—</span>
                                  <span className="sr-only">
                                    {c.exposureMatchedSr}
                                  </span>
                                </>
                              ) : (
                                <span className="inline-flex items-center justify-end gap-1">
                                  {order.open_exposure_vnd < 0 && (
                                    <>
                                      <ArrowDownLeft
                                        className="size-3 shrink-0"
                                        aria-hidden="true"
                                      />
                                      <span className="sr-only">
                                        {c.exposureOverpaidSr}
                                      </span>
                                    </>
                                  )}
                                  {order.open_exposure_vnd > 0 && (
                                    <>
                                      <ArrowUpRight
                                        className="size-3 shrink-0"
                                        aria-hidden="true"
                                      />
                                      <span className="sr-only">
                                        {c.exposureShortageSr}
                                      </span>
                                    </>
                                  )}
                                  {order.open_exposure_vnd === 0 && (
                                    <span className="sr-only">
                                      {c.exposureBalancedSr}
                                    </span>
                                  )}
                                  <span>{formatVnd(order.open_exposure_vnd)}</span>
                                </span>
                              )}
                            </TableCell>
                            <TableCell className="px-1.5 py-2 whitespace-nowrap text-ink-secondary">
                              {c.approvalLevel(order.approval_level)}
                            </TableCell>
                            <TableCell className="px-1.5 py-2 whitespace-nowrap">
                              <span
                                className={`inline-flex items-center rounded-full px-2 py-0.5 text-[0.71875rem] whitespace-nowrap ${approvalStatusPillClasses(order.approval_status)}`}
                              >
                                {approvalStatusLabel(
                                  order.approval_status,
                                  locale,
                                )}
                              </span>
                            </TableCell>
                          </TableRow>
                        )
                      })}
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
