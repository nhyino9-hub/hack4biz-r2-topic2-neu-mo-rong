import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  Bell,
  Calendar,
  ChartColumn,
  CircleAlert,
  CircleDollarSign,
  FileText,
  House,
  Settings,
  Sparkles,
  SquareCheck,
  SquareCheckBig,
  type LucideIcon,
} from 'lucide-react'
import { useRevenueRepository } from '@/di/context'
import {
  isSafeUiAction,
  navIdToScreenId,
  parseOrderFilterAction,
  screenIdToNavId,
  type OrderFilterPatch,
} from '@/domain/assistantActions'
import type { Merchant, OrderSummary, UiAction } from '@/domain/types'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import {
  channelDisplayName,
  getOrderDisplayAmount,
  getOverviewOrderKind,
  getSortedOpenOrders,
  isActionNeededOrder,
} from '@/domain/overviewMetrics'
import { Overview } from './screens/Overview.tsx'
import { StatusPill } from '@/components/ui/status-pill'
import { Home } from './screens/Home.tsx'
import { Dashboard } from './screens/Dashboard.tsx'
import { Orders } from './screens/Orders.tsx'
import { AuditConsent } from './screens/AuditConsent.tsx'
import { CashflowHealth } from './screens/CashflowHealth.tsx'
import { ImportData } from './screens/ImportData.tsx'
import { PeriodReport } from './screens/PeriodReport.tsx'
import { AssistantPanel } from '@/components/AssistantPanel'
import { MockNotice } from '@/components/MockNotice'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

const PINNED_MERCHANT_IDS = ['MCH-018', 'MCH-011'] as const

type NavId =
  | 'overview'
  | 'orders'
  | 'cashflow'
  | 'reports'
  | 'tasks'
  | 'documents'
  | 'channels'

interface NavItem {
  id: NavId
  label: string
  icon: LucideIcon
}

const NAV_ITEMS: readonly NavItem[] = [
  { id: 'overview', label: 'Tổng quan', icon: House },
  { id: 'orders', label: 'Đối soát giao dịch', icon: SquareCheck },
  { id: 'cashflow', label: 'Dòng tiền', icon: CircleDollarSign },
  { id: 'reports', label: 'Báo cáo & phân tích', icon: ChartColumn },
  { id: 'tasks', label: 'Yêu cầu xử lý', icon: SquareCheckBig },
  { id: 'documents', label: 'Hồ sơ & chứng từ', icon: FileText },
  { id: 'channels', label: 'Nạp dữ liệu', icon: Settings },
]

const isPinned = (m: Merchant) =>
  (PINNED_MERCHANT_IDS as readonly string[]).includes(m.merchant_id)

function getMerchantInitials(tradeName: string): string {
  const words = tradeName.trim().split(/\s+/).filter(Boolean)
  if (words.length === 0) return 'CH'
  if (words.length === 1) {
    return Array.from(words[0]).slice(0, 2).join('').toLocaleUpperCase('vi-VN')
  }
  const first = Array.from(words[0])[0] ?? ''
  const second = Array.from(words[1])[0] ?? ''
  return `${first}${second}`.toLocaleUpperCase('vi-VN')
}

function App() {
  const revenueRepo = useRevenueRepository()
  const [merchants, setMerchants] = useState<Merchant[]>([])
  const [selectedId, setSelectedId] = useState<string>('')
  const [activeNav, setActiveNav] = useState<NavId>('overview')
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [shellOrders, setShellOrders] = useState<OrderSummary[]>([])
  const [bellOpen, setBellOpen] = useState<boolean>(false)
  const [orderOpenRequest, setOrderOpenRequest] = useState<{
    orderId: string
    nonce: number
  } | null>(null)
  const [navResetNonce, setNavResetNonce] = useState<number>(0)
  const [assistantOpen, setAssistantOpen] = useState<boolean>(false)
  const [activeOrderId, setActiveOrderId] = useState<string | null>(null)
  const [orderFilterRequest, setOrderFilterRequest] = useState<
    (OrderFilterPatch & { nonce: number }) | null
  >(null)
  const [assistantActionNotice, setAssistantActionNotice] = useState<
    string | null
  >(null)

  const bellButtonRef = useRef<HTMLButtonElement>(null)
  const bellPopoverRef = useRef<HTMLDivElement>(null)
  const mainRef = useRef<HTMLElement>(null)
  const orderOpenSeqRef = useRef<number>(0)
  const orderFilterSeqRef = useRef<number>(0)

  useEffect(() => {
    mainRef.current?.scrollTo({ top: 0 })
    if (typeof window !== 'undefined' && window.scrollY > 0) {
      window.scrollTo({ top: 0 })
    }
  }, [activeNav, activeOrderId, selectedId])

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getMerchants(controller.signal)
      .then((data) => {
        setMerchants(data)
        setSelectedId((prev) => {
          if (prev && data.some((m) => m.merchant_id === prev)) {
            return prev
          }
          if (data.some((m) => m.merchant_id === PINNED_MERCHANT_IDS[0])) {
            return PINNED_MERCHANT_IDS[0]
          }
          return data[0]?.merchant_id ?? ''
        })
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setError(
          err instanceof Error
            ? err.message
            : 'Không thể tải danh sách cửa hàng.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, retryCount])

  useEffect(() => {
    if (!selectedId) return
    const controller = new AbortController()

    revenueRepo
      .getOrders(selectedId, controller.signal)
      .then((data) => {
        if (controller.signal.aborted) return
        setShellOrders(data)
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setShellOrders([])
        }
      })

    return () => controller.abort()
  }, [revenueRepo, selectedId, retryCount])

  useEffect(() => {
    if (!bellOpen) return

    const firstItem = bellPopoverRef.current?.querySelector<HTMLElement>(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])',
    )
    ;(firstItem ?? bellPopoverRef.current)?.focus()

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setBellOpen(false)
        bellButtonRef.current?.focus()
      }
    }

    const handleMouseDown = (event: MouseEvent) => {
      const target = event.target as Node | null
      if (!target) return
      if (
        bellButtonRef.current?.contains(target) ||
        bellPopoverRef.current?.contains(target)
      ) {
        return
      }
      setBellOpen(false)
    }

    document.addEventListener('keydown', handleKeyDown)
    document.addEventListener('mousedown', handleMouseDown)
    return () => {
      document.removeEventListener('keydown', handleKeyDown)
      document.removeEventListener('mousedown', handleMouseDown)
    }
  }, [bellOpen])

  const selectedMerchant =
    merchants.find((m) => m.merchant_id === selectedId) ?? null

  const activeShellOrders = selectedId ? shellOrders : []
  const actionNeededCount = activeShellOrders.filter(isActionNeededOrder).length
  const openOrders = getSortedOpenOrders(activeShellOrders)
  const urgentOrders = openOrders.slice(0, 3)

  const handleOpenOrder = (orderId: string) => {
    setBellOpen(false)
    setOrderFilterRequest(null)
    setActiveOrderId(orderId)
    const nextNonce = ++orderOpenSeqRef.current
    setOrderOpenRequest({
      orderId,
      nonce: nextNonce,
    })
    setActiveNav('orders')
  }

  const handleNavigate = (target: NavId) => {
    setBellOpen(false)
    if (target === 'orders') {
      setOrderOpenRequest(null)
      setOrderFilterRequest(null)
      setActiveOrderId(null)
      setNavResetNonce((n) => n + 1)
    } else {
      setActiveOrderId(null)
      if (target === activeNav && target === 'tasks') {
        setNavResetNonce((n) => n + 1)
      }
    }
    setActiveNav(target)
  }

  const handleMerchantChange = (nextId: string) => {
    setSelectedId(nextId)
    setShellOrders([])
    setOrderOpenRequest(null)
    setActiveOrderId(null)
    setOrderFilterRequest(null)
    setAssistantActionNotice(null)
    setBellOpen(false)
  }

  const handleExecuteUiAction = (action: UiAction) => {
    if (!isSafeUiAction(action)) return

    if (action.type === 'navigate') {
      const targetScreen = String(action.params.screen_id ?? '')
      const targetNav = screenIdToNavId(targetScreen)
      if (targetNav) {
        handleNavigate(targetNav)
        setAssistantActionNotice(`Trợ lý AI đã chuyển màn hình: ${action.label}`)
      }
      return
    }

    if (action.type === 'open_order') {
      const targetOrder = String(action.params.order_id ?? '').trim()
      if (targetOrder) {
        handleOpenOrder(targetOrder)
        setAssistantActionNotice(`Trợ lý AI đã mở chi tiết đơn ${targetOrder}`)
      }
      return
    }

    if (action.type === 'apply_filter') {
      const parsed = parseOrderFilterAction(action.params)
      setOrderOpenRequest(null)
      setActiveOrderId(null)
      if (Object.keys(parsed).length === 0) {
        setActiveNav('orders')
        setAssistantActionNotice('Trợ lý AI đã chuyển sang Danh sách đơn hàng.')
        return
      }
      const nextNonce = ++orderFilterSeqRef.current
      setOrderFilterRequest({
        ...parsed,
        nonce: nextNonce,
      })
      setActiveNav('orders')
      setAssistantActionNotice(`Trợ lý AI đã áp bộ lọc: ${action.label}`)
      return
    }

    if (action.type === 'highlight_evidence') {
      const targetOrder = String(action.params.order_id ?? '').trim()
      const ids = Array.isArray(action.params.evidence_ids)
        ? action.params.evidence_ids.map(String).join(', ')
        : ''
      if (targetOrder) {
        handleOpenOrder(targetOrder)
      }
      setAssistantActionNotice(
        ids
          ? `Chứng từ AI đánh dấu cần đối chiếu: ${ids}`
          : `Trợ lý AI đã đánh dấu chứng từ cho ${targetOrder}`,
      )
      return
    }

    if (action.type === 'prefill_draft') {
      const targetOrder = String(action.params.order_id ?? '').trim()
      if (targetOrder) {
        handleOpenOrder(targetOrder)
      }
      setAssistantActionNotice(
        `Đã chuẩn bị bản nháp cho ${targetOrder || 'đơn hiện tại'} trong bảng Hỏi AI — vui lòng kiểm tra và phê duyệt thủ công.`,
      )
    }
  }

  return (
    <div className="min-h-screen bg-background p-2.5 lg:h-screen lg:overflow-hidden print:h-auto print:min-h-0 print:overflow-visible print:bg-white print:p-0">
      <div className="mx-auto flex min-h-[calc(100vh-1.25rem)] w-full max-w-[1680px] flex-col gap-2.5 lg:h-full lg:min-h-0 lg:flex-row lg:items-stretch lg:gap-2.5 print:block print:h-auto print:min-h-0">
        {/* Left Sidebar (Desktop) / Scrollable Top Bar (Mobile & Tablet) */}
        <aside
          aria-label="Thanh điều hướng DOSANA"
          className="dosana-sidebar relative overflow-hidden rounded-[20px] text-white print:hidden lg:flex lg:w-[188px] lg:shrink-0 lg:flex-col lg:self-stretch"
        >
          {/* Decorative soft lighter-green concentric arcs + radial glow in bottom ~40% */}
          <div
            aria-hidden="true"
            className="dosana-sidebar-glow pointer-events-none absolute inset-x-0 bottom-0 hidden h-[44%] lg:block"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -bottom-[60px] -left-[150px] hidden size-[380px] rounded-full bg-brand-accent/55 ring-1 ring-white/20 lg:block"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -bottom-[110px] -left-[40px] hidden size-[300px] rounded-full bg-white/[0.10] ring-1 ring-white/20 lg:block"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -bottom-[150px] left-[40px] hidden size-[240px] rounded-full bg-chart-3/40 ring-1 ring-white/15 lg:block"
          />

          {/* Brand Logo */}
          <div className="relative z-10 flex shrink-0 items-center gap-2.5 px-4 pt-3.5 pb-2.5 lg:px-4 lg:pt-5 lg:pb-5">
            <svg
              viewBox="0 0 28 28"
              className="size-7 shrink-0 text-white"
              aria-hidden="true"
            >
              <path
                fill="currentColor"
                d="M5 4.5h9.2c5.3 0 9.3 3.9 9.3 9.5s-4 9.5-9.3 9.5H5v-4.2h9c2.9 0 5-2.1 5-5.3s-2.1-5.3-5-5.3H9.3v4.4H5V4.5Zm0 10.6h6.4l-2.4 3.4H5v-3.4Z"
              />
            </svg>
            <span className="text-[18px] font-bold tracking-[0.07em] text-white">
              DOSANA
            </span>
          </div>

          {/* Navigation Items */}
          <nav
            aria-label="Màn hình chính"
            className="no-scrollbar relative z-10 flex items-center gap-1 overflow-x-auto px-3 pt-1 pb-3 lg:min-h-0 lg:flex-1 lg:flex-col lg:items-stretch lg:gap-1 lg:overflow-y-auto lg:px-2 lg:pt-0 lg:pb-4"
          >
            {NAV_ITEMS.map((item) => {
              const isActive = activeNav === item.id
              const Icon = item.icon
              const badgeCount =
                item.id === 'tasks' && actionNeededCount > 0
                  ? actionNeededCount
                  : null
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-current={isActive ? 'page' : undefined}
                  onClick={() => handleNavigate(item.id)}
                  className={`flex h-9 shrink-0 items-center gap-2 rounded-[10px] px-2.5 text-[13px] whitespace-nowrap transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white lg:w-full lg:text-[13.5px] ${
                    isActive
                      ? 'bg-white/15 font-semibold text-white'
                      : 'font-normal text-white/85 hover:bg-white/10 hover:text-white'
                  }`}
                >
                  <Icon
                    className="size-[17px] shrink-0"
                    strokeWidth={isActive ? 2 : 1.75}
                    aria-hidden="true"
                  />
                  <span>{item.label}</span>
                  {badgeCount !== null && (
                    <span className="ml-1 inline-flex h-[18px] min-w-[22px] items-center justify-center rounded-full bg-status-danger-solid px-1.5 text-[11px] leading-none font-semibold text-white tabular-nums lg:ml-auto">
                      {badgeCount}
                    </span>
                  )}
                </button>
              )
            })}
          </nav>

          {/* Bottom Ecosystem Attribution (Desktop) */}
          <div className="relative z-10 mx-4 mt-auto hidden shrink-0 border-t border-white/25 pt-3.5 pb-16 lg:block xl:pb-24">
            <div className="flex items-center gap-1.5">
              <svg
                viewBox="0 0 20 16"
                className="size-4 shrink-0 text-white"
                aria-hidden="true"
              >
                <path
                  fill="currentColor"
                  d="M2.5 3.5L8.2 13.5h2.2L4.7 3.5H2.5Zm6.2 0L12.6 10.4 16.5 3.5h-2.3l-1.6 3.1-1.6-3.1H8.7Z"
                />
              </svg>
              <span className="text-[15px] font-bold tracking-tight text-white">
                VPBank
              </span>
            </div>
            <p className="mt-1.5 text-[11px] leading-snug text-white/90">
              Một sản phẩm trong hệ sinh thái VPBank
            </p>
          </div>
        </aside>

        {/* Main White-to-Mint Rounded Panel */}
        <div className="dosana-shell relative flex min-w-0 flex-1 flex-col self-stretch rounded-[24px] px-3.5 pt-3.5 pb-0 lg:h-full lg:min-h-0 print:h-auto print:overflow-visible print:rounded-none print:bg-white print:bg-none print:p-0 print:shadow-none xl:px-5 xl:pt-4">
          {/* Subtle diagonal mint light accent in top-right (clipped independently so popovers are never clipped) */}
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 overflow-hidden rounded-[24px] print:hidden"
          >
            <div className="absolute -top-12 right-20 hidden h-56 w-72 -skew-x-24 bg-gradient-to-b from-status-success-bg/60 to-transparent lg:block" />
          </div>

          {/* Persistent Header Row */}
          <header className="relative z-40 mb-3.5 flex shrink-0 flex-wrap items-start justify-between gap-3 print:hidden">
            <div className="min-w-0">
              <h1 className="text-[22px] leading-tight font-bold tracking-tight text-ink sm:text-[24px]">
                {selectedMerchant
                  ? `Chào bạn, ${selectedMerchant.trade_name} 👋`
                  : 'Chào bạn 👋'}
              </h1>
              <p className="mt-1 text-[13px] text-ink-muted">
                Dưới đây là bức tranh dòng tiền và đối soát của cửa hàng.
              </p>
              {activeNav === 'overview' && (
                <div className="mt-0.5 [&_p]:text-[11px] [&_p]:text-ink-muted">
                  <MockNotice />
                </div>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-2.5">
              {/* Static Data Cut-off Label (non-interactive) */}
              <span className="inline-flex items-center gap-1.5 text-[12.5px] font-medium text-ink-subtle tabular-nums">
                <Calendar
                  className="size-3.5 shrink-0 text-ink-muted"
                  aria-hidden="true"
                />
                <span className="whitespace-nowrap">
                  Số liệu đến 02/12/2026
                </span>
              </span>

              {/* Notifications Button */}
              <button
                ref={bellButtonRef}
                type="button"
                aria-label={
                  urgentOrders.length > 0
                    ? `Thông báo: ${openOrders.length} giao dịch cần chú ý`
                    : 'Thông báo'
                }
                aria-expanded={bellOpen}
                aria-haspopup="dialog"
                aria-controls={bellOpen ? 'notifications-popover' : undefined}
                onClick={() => setBellOpen((prev) => !prev)}
                className="relative inline-flex size-9 shrink-0 items-center justify-center rounded-full border border-surface-border bg-card text-ink shadow-[0_1px_2px_rgb(0_0_0/0.03)] transition-colors hover:bg-surface-hover"
              >
                <Bell className="size-4" aria-hidden="true" />
                {urgentOrders.length > 0 && (
                  <span
                    className="absolute top-2 right-2 size-2 rounded-full bg-status-danger-dot ring-2 ring-white"
                    aria-hidden="true"
                  />
                )}
              </button>

              {/* Merchant Picker styled as Avatar + ChevronDown */}
              {selectedMerchant && (
                <div className="flex items-center">
                  <Label htmlFor="merchant-select" className="sr-only">
                    Danh sách cửa hàng ({merchants.length})
                  </Label>
                  <Select
                    value={selectedId}
                    onValueChange={handleMerchantChange}
                  >
                    <SelectTrigger
                      id="merchant-select"
                      aria-label={`Chọn cửa hàng, hiện tại: ${selectedMerchant.trade_name}`}
                      className="h-9! gap-1 rounded-full border-0! bg-transparent py-0! pr-1! pl-0! shadow-none hover:bg-status-success-bg/70"
                    >
                      <span
                        aria-hidden="true"
                        className="inline-flex size-9 items-center justify-center rounded-full bg-brand-dark text-[13px] font-semibold tracking-wide text-white"
                      >
                        {getMerchantInitials(selectedMerchant.trade_name)}
                      </span>
                      <span className="sr-only">
                        <SelectValue placeholder="Chọn cửa hàng" />
                      </span>
                    </SelectTrigger>
                    <SelectContent
                      position="popper"
                      align="end"
                      className="max-h-72 min-w-64"
                    >
                      {[...merchants]
                        .sort((x, y) => Number(isPinned(y)) - Number(isPinned(x)))
                        .map((merchant) => (
                          <SelectItem
                            key={merchant.merchant_id}
                            value={merchant.merchant_id}
                          >
                            {merchant.merchant_id} — {merchant.trade_name}
                          </SelectItem>
                        ))}
                    </SelectContent>
                  </Select>
                </div>
              )}
            </div>

            {/* Notifications Popover */}
            {bellOpen && (
              <div
                ref={bellPopoverRef}
                id="notifications-popover"
                role="dialog"
                tabIndex={-1}
                aria-label="Giao dịch cần chú ý"
                className="dosana-popover absolute top-full right-0 z-40 mt-2 max-h-[calc(100vh-5.5rem)] w-full max-w-[340px] overflow-y-auto rounded-2xl p-3 focus:outline-none"
              >
                <div className="mb-2 flex items-center justify-between gap-2 px-1">
                  <h2 className="text-[13px] font-semibold text-ink">
                    Giao dịch ưu tiên xử lý
                  </h2>
                  {openOrders.length > 0 && (
                    <span className="text-[11.5px] font-medium text-ink-muted tabular-nums">
                      Top {urgentOrders.length}/{openOrders.length}
                    </span>
                  )}
                </div>

                {urgentOrders.length === 0 ? (
                  <p className="rounded-xl bg-surface-subtle px-3 py-4 text-center text-[12.5px] text-ink-muted">
                    Không có giao dịch cần chú ý.
                  </p>
                ) : (
                  <ul className="space-y-1.5">
                    {urgentOrders.map((order) => {
                      const kind = getOverviewOrderKind(order)!
                      const amount = getOrderDisplayAmount(order)
                      return (
                        <li key={order.order_id}>
                          <button
                            type="button"
                            onClick={() => handleOpenOrder(order.order_id)}
                            className="w-full rounded-xl border border-transparent bg-surface-subtle p-2.5 text-left transition-colors hover:border-surface-border-hover hover:bg-surface-hover"
                          >
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-mono text-[12px] font-semibold text-ink tabular-nums">
                                {order.order_id}
                                <span className="ml-1.5 font-sans font-normal text-ink-muted">
                                  · {channelDisplayName(order.channel_code)}
                                </span>
                              </span>
                              <span className="shrink-0 text-[12px] font-semibold text-ink tabular-nums">
                                {formatVnd(amount)}
                              </span>
                            </div>
                            <div className="mt-1.5 flex items-center justify-between gap-2">
                              <span className="min-w-0 truncate text-[11.5px] text-ink-secondary">
                                {rootCauseName(order.root_cause_code)}
                              </span>
                              <StatusPill kind={kind} />
                            </div>
                          </button>
                        </li>
                      )
                    })}
                  </ul>
                )}

                {selectedMerchant && openOrders.length > 0 && (
                  <div className="mt-2.5 border-t border-surface-border-subtle pt-2">
                    <button
                      type="button"
                      onClick={() => handleNavigate('orders')}
                      className="inline-flex w-full items-center justify-center gap-1 rounded-lg py-1.5 text-[12px] font-semibold text-brand-dark transition-colors hover:bg-surface-hover"
                    >
                      Xem tất cả giao dịch
                      <ArrowRight className="size-3.5" aria-hidden="true" />
                    </button>
                  </div>
                )}
              </div>
            )}
          </header>

          {/* Main Content Area (independent scroll on desktop, full flow on print) */}
          <main
            ref={mainRef}
            className="relative z-10 min-w-0 flex-1 pb-20 lg:min-h-0 lg:overflow-y-auto print:h-auto print:overflow-visible print:pb-0"
          >
            {loading && (
              <Card className="mb-4" role="status" aria-live="polite">
                <CardContent className="text-sm text-muted-foreground">
                  Đang tải danh sách cửa hàng...
                </CardContent>
              </Card>
            )}

            {!loading && error && (
              <Alert
                variant="destructive"
                className="mb-4 border-destructive/40 bg-destructive/5"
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
                      setError(null)
                      setRetryCount((n) => n + 1)
                    }}
                  >
                    Thử lại
                  </Button>
                </AlertDescription>
              </Alert>
            )}

            {!loading && !error && merchants.length === 0 && (
              <Card className="mb-4" role="status">
                <CardContent className="text-sm text-muted-foreground">
                  Không có cửa hàng nào trong danh sách.
                </CardContent>
              </Card>
            )}

            {selectedMerchant && (
              <>
                {assistantActionNotice && (
                  <Alert
                    role="status"
                    className="mb-3 border-surface-border bg-status-success-bg/50 print:hidden"
                  >
                    <Sparkles
                      className="size-4 text-brand-dark"
                      aria-hidden="true"
                    />
                    <AlertDescription className="flex flex-wrap items-center justify-between gap-2 text-xs font-medium text-ink">
                      <span>{assistantActionNotice}</span>
                      <Button
                        type="button"
                        variant="ghost"
                        size="xs"
                        onClick={() => setAssistantActionNotice(null)}
                      >
                        Ẩn
                      </Button>
                    </AlertDescription>
                  </Alert>
                )}
                {activeNav === 'overview' && (
                  <Overview
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                    onNavigate={handleNavigate}
                    onOpenOrder={handleOpenOrder}
                  />
                )}
                {activeNav === 'orders' && (
                  <Orders
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                    orderOpenRequest={orderOpenRequest}
                    orderFilterRequest={orderFilterRequest}
                    navResetNonce={navResetNonce}
                    onSelectedOrderChange={setActiveOrderId}
                    onClearOrderFilterRequest={() => setOrderFilterRequest(null)}
                    onOpenConsent={() => handleNavigate('documents')}
                  />
                )}
                {activeNav === 'cashflow' && (
                  <CashflowHealth
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                    onOpenConsent={() => handleNavigate('documents')}
                  />
                )}
                {activeNav === 'reports' && (
                  <div className="space-y-4">
                    <PeriodReport
                      key={`${selectedMerchant.merchant_id}-report`}
                      merchant={selectedMerchant}
                      onOpenConsent={() => handleNavigate('documents')}
                    />
                    <div className="print:hidden">
                      <Dashboard key={selectedMerchant.merchant_id} merchant={selectedMerchant} />
                    </div>
                  </div>
                )}
                {activeNav === 'tasks' && (
                  <Home
                    key={`${selectedMerchant.merchant_id}-${navResetNonce}`}
                    merchant={selectedMerchant}
                    onOpenConsent={() => handleNavigate('documents')}
                  />
                )}
                {activeNav === 'documents' && (
                  <AuditConsent
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                  />
                )}
                {activeNav === 'channels' && (
                  <ImportData key={selectedMerchant.merchant_id} merchant={selectedMerchant} />
                )}
              </>
            )}
          </main>
        </div>

        {/* Docked Contextual AI Assistant at xl+ (slide-over overlay at <xl) */}
        {selectedMerchant && (
          <AssistantPanel
            open={assistantOpen}
            onClose={() => setAssistantOpen(false)}
            merchant={selectedMerchant}
            screenId={navIdToScreenId(activeNav, activeOrderId)}
            activeOrderId={activeOrderId}
            onExecuteUiAction={handleExecuteUiAction}
            onResetNotice={() => setAssistantActionNotice(null)}
            onOpenConsent={() => {
              setAssistantOpen(false)
              handleNavigate('documents')
            }}
          />
        )}
      </div>

      {/* Bottom-right VPBank-branded AI Assistant FAB (hidden when panel is open or printing) */}
      {selectedMerchant && !assistantOpen && (
        <button
          type="button"
          onClick={() => setAssistantOpen(true)}
          aria-expanded={assistantOpen}
          aria-controls="dosana-assistant-panel"
          aria-label="Mở Trợ lý Hỏi AI VPBank DOSANA"
          className="dosana-vpbank-fab fixed right-5 bottom-5 z-30 inline-flex h-12 items-center gap-2.5 rounded-full pr-4 pl-2.5 text-white transition-transform hover:scale-[1.02] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand print:hidden"
        >
          <span
            aria-hidden="true"
            className="relative inline-flex size-8 shrink-0 items-center justify-center rounded-full bg-card text-brand-dark shadow-xs"
          >
            <svg viewBox="0 0 24 24" className="size-4.5" aria-hidden="true">
              <path
                fill="currentColor"
                d="M3.5 6.5L9.8 18h2.6L6.1 6.5H3.5Zm7.2 0L15 14.3l4.3-7.8h-2.7l-1.6 3.2-1.6-3.2h-2.7Z"
              />
              <circle cx="17.8" cy="6.2" r="2.1" className="fill-brand-accent-red" />
            </svg>
          </span>
          <span className="flex flex-col items-start leading-tight">
            <span className="flex items-center gap-1 text-[13px] font-semibold tracking-tight">
              <Sparkles className="size-3.5 shrink-0" aria-hidden="true" />
              Hỏi AI
            </span>
            <span className="text-[10px] font-medium text-white/85">
              VPBank Assistant
            </span>
          </span>
        </button>
      )}
    </div>
  )
}

export default App
