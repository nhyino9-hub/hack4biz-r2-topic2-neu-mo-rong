import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  Bell,
  Calendar,
  ChartColumn,
  CircleAlert,
  CircleDollarSign,
  ClipboardList,
  Compass,
  FileText,
  House,
  Languages,
  LogOut,
  Settings,
  Sparkles,
  SquareCheck,
  SquareCheckBig,
  type LucideIcon,
} from 'lucide-react'
import {
  ApiError,
  errorText,
  isNetworkError,
  NETWORK_ERROR_MESSAGE,
} from '@/application/errors'
import {
  useAppServices,
  useAuthService,
  useConsentStorage,
  useOperationsRepository,
  useRevenueRepository,
  useSessionStorage,
} from '@/di/context'
import { DEFAULT_AS_OF_DATE, formatIsoDateToVn } from '@/domain/approval'
import {
  isSafeUiAction,
  navIdToScreenId,
  parseOrderFilterAction,
  screenIdToNavId,
  type AppNavId,
  type OrderFilterPatch,
} from '@/domain/assistantActions'
import {
  canAccessNav,
  canOpenOrderDetail,
  defaultNavForRole,
  hasRequiredAiConsent,
  SESSION_STORAGE_KEY,
} from '@/domain/auth'
import { t, type MessageKey } from '@/domain/i18n'
import { parseOrderPeriodParams } from '@/domain/orderPeriodFilter'
import type {
  AuthSession,
  ConsentPurposeKey,
  Locale,
  Merchant,
  MerchantConsent,
  OrderDateRange,
  OrderSummary,
  UiAction,
} from '@/domain/types'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import { clearLocalAudits } from '@/lib/localAuditSession'
import {
  channelDisplayName,
  getOrderDisplayAmount,
  getOverviewOrderKind,
  getSortedOpenOrders,
  isActionNeededOrder,
} from '@/domain/overviewMetrics'
import { Overview } from './screens/Overview.tsx'
import { Landing } from './screens/Landing.tsx'
import { StatusPill } from '@/components/ui/status-pill'
import { Home } from './screens/Home.tsx'
import { Dashboard } from './screens/Dashboard.tsx'
import { Orders } from './screens/Orders.tsx'
import { AuditConsent } from './screens/AuditConsent.tsx'
import { AuditLogs } from './screens/AuditLogs.tsx'
import { CashflowHealth } from './screens/CashflowHealth.tsx'
import { ImportData } from './screens/ImportData.tsx'
import { PeriodReport } from './screens/PeriodReport.tsx'
import { AssistantPanel } from '@/components/AssistantPanel'
import { ConsentGateModal } from '@/components/ConsentGateModal'
import { LoginGate } from '@/components/LoginGate'
import { MockNotice } from '@/components/MockNotice'
import { OnboardingTour } from '@/components/OnboardingTour'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { BrandLogo } from '@/components/ui/brand-logo'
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

const PINNED_MERCHANT_IDS = ['MCH-018', 'MCH-011', 'MCH-028'] as const

interface NavItem {
  id: AppNavId
  labelKey: MessageKey
  icon: LucideIcon
}

const NAV_ITEMS: readonly NavItem[] = [
  { id: 'overview', labelKey: 'nav.overview', icon: House },
  { id: 'orders', labelKey: 'nav.orders', icon: SquareCheck },
  { id: 'cashflow', labelKey: 'nav.cashflow', icon: CircleDollarSign },
  { id: 'reports', labelKey: 'nav.reports', icon: ChartColumn },
  { id: 'tasks', labelKey: 'nav.tasks', icon: SquareCheckBig },
  { id: 'documents', labelKey: 'nav.documents', icon: FileText },
  { id: 'channels', labelKey: 'nav.channels', icon: Settings },
  { id: 'audit', labelKey: 'nav.audit', icon: ClipboardList },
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

function roleBadgeKey(session: AuthSession): MessageKey {
  if (session.profile === 'sme_owner') return 'role.sme_owner'
  if (session.actor_role === 'accountant') return 'role.accountant'
  if (session.actor_role === 'rm_vpbank') return 'role.rm_vpbank'
  return 'role.merchant_owner'
}

interface ConsentModalRequest {
  purpose: ConsentPurposeKey
  onGranted?: () => void
}

function App() {
  const { onSessionExpired } = useAppServices()
  const revenueRepo = useRevenueRepository()
  const opsRepo = useOperationsRepository()
  const authService = useAuthService()
  const sessionStorage = useSessionStorage()
  const consentStorage = useConsentStorage()

  const [locale, setLocale] = useState<Locale>(() => sessionStorage.readLocale())
  const [session, setSession] = useState<AuthSession | null>(() =>
    sessionStorage.readSession(),
  )
  const [showLogin, setShowLogin] = useState<boolean>(
    () => typeof window !== 'undefined' && window.location.hash === '#dang-nhap',
  )
  const [shouldFocusGateHeading, setShouldFocusGateHeading] =
    useState<boolean>(false)
  const [merchants, setMerchants] = useState<Merchant[]>([])
  const [selectedId, setSelectedId] = useState<string>('')
  const [activeNav, setActiveNav] = useState<AppNavId>(() =>
    session ? defaultNavForRole(session.actor_role) : 'overview',
  )
  const [loading, setLoading] = useState<boolean>(Boolean(session))
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [shellOrders, setShellOrders] = useState<OrderSummary[]>([])
  const [merchantApiConsent, setMerchantApiConsent] =
    useState<MerchantConsent | null>(null)
  const [consentLoadedFor, setConsentLoadedFor] = useState<string | null>(null)
  const [consentLoadFailed, setConsentLoadFailed] = useState<boolean>(false)
  const [consentVersion, setConsentVersion] = useState<number>(0)

  const [bellOpen, setBellOpen] = useState<boolean>(false)
  const [orderOpenRequest, setOrderOpenRequest] = useState<{
    orderId: string
    nonce: number
  } | null>(null)
  const [navResetNonce, setNavResetNonce] = useState<number>(0)
  const [assistantOpen, setAssistantOpen] = useState<boolean>(false)
  const [activeOrderId, setActiveOrderId] = useState<string | null>(null)
  const [orderFilterRequest, setOrderFilterRequest] = useState<
    (OrderFilterPatch & { period?: OrderDateRange; nonce: number }) | null
  >(null)
  const [assistantActionNotice, setAssistantActionNotice] = useState<
    string | null
  >(null)
  const [asOfDate, setAsOfDate] = useState<string>(DEFAULT_AS_OF_DATE)

  // Sequential single-overlay gate state (never stack Login, Consent, and Onboarding)
  const [tourMode, setTourMode] = useState<'auto' | 'manual' | 'closed'>(() =>
    session && !sessionStorage.hasSeenOnboarding() ? 'auto' : 'closed',
  )
  const [consentModal, setConsentModal] =
    useState<ConsentModalRequest | null>(null)

  const bellButtonRef = useRef<HTMLButtonElement>(null)
  const bellPopoverRef = useRef<HTMLDivElement>(null)
  const mainRef = useRef<HTMLElement>(null)
  const orderOpenSeqRef = useRef<number>(0)
  const orderFilterSeqRef = useRef<number>(0)

  const handleLocaleChange = (nextLocale: Locale) => {
    setLocale(nextLocale)
    sessionStorage.writeLocale(nextLocale)
  }

  useEffect(() => {
    document.documentElement.lang = locale
  }, [locale])

  const showLoginRef = useRef<boolean>(showLogin)

  useEffect(() => {
    showLoginRef.current = showLogin
  }, [showLogin])

  useEffect(() => {
    const handlePopState = () => {
      const nextShowLogin = window.location.hash === '#dang-nhap'
      if (nextShowLogin !== showLoginRef.current) {
        showLoginRef.current = nextShowLogin
        setShouldFocusGateHeading(true)
        setShowLogin(nextShowLogin)
      }
    }
    window.addEventListener('popstate', handlePopState)
    return () => window.removeEventListener('popstate', handlePopState)
  }, [])

  useEffect(() => {
    const handleStorage = (event: StorageEvent) => {
      // Tab khác đã đăng xuất hoặc đổi tài khoản
      if (event.key === SESSION_STORAGE_KEY || event.key === null) {
        window.location.reload()
      }
    }
    window.addEventListener('storage', handleStorage)
    return () => window.removeEventListener('storage', handleStorage)
  }, [])

  useEffect(() => {
    mainRef.current?.scrollTo({ top: 0 })
    if (typeof window !== 'undefined' && window.scrollY > 0) {
      window.scrollTo({ top: 0 })
    }
  }, [activeNav, activeOrderId, selectedId])

  const clearExpiredSession = () => {
    revenueRepo.clearCache?.()
    clearLocalAudits()
    sessionStorage.writeSession(null)
    setSession(null)
    setShouldFocusGateHeading(false)
    setShowLogin(true)
    if (
      typeof window !== 'undefined' &&
      window.location.hash !== '#dang-nhap'
    ) {
      window.history.replaceState(
        null,
        '',
        `${window.location.pathname}${window.location.search}#dang-nhap`,
      )
    }
    setMerchants([])
    setSelectedId('')
    setShellOrders([])
    setMerchantApiConsent(null)
    setConsentLoadedFor(null)
    setConsentLoadFailed(false)
    setActiveNav('overview')
    setActiveOrderId(null)
    setOrderOpenRequest(null)
    setOrderFilterRequest(null)
    setAssistantOpen(false)
    setAssistantActionNotice(null)
    setBellOpen(false)
    setConsentModal(null)
    setTourMode('closed')
    setAsOfDate(DEFAULT_AS_OF_DATE)
    setLoading(false)
    setError(null)
  }

  // Subscribe to 401 session expiration from any authenticated API call
  useEffect(() => {
    if (!session) return
    return onSessionExpired(() => {
      clearExpiredSession()
    })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [onSessionExpired, session])

  // Validate cached session via /api/auth/me in live mode; clear back to LoginGate on 401
  useEffect(() => {
    if (!session || !authService.isLiveMode()) return
    const controller = new AbortController()
    authService
      .getMe(session.session_token, controller.signal)
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        if (err instanceof ApiError && err.status === 401) {
          clearExpiredSession()
        }
      })
    return () => controller.abort()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authService, session?.session_token])

  // Fetch merchants ONLY when authenticated (never before session exists)
  useEffect(() => {
    if (!session) return
    const controller = new AbortController()
    const authorizedIds = session.authorized_merchant_ids

    revenueRepo
      .getMerchants(controller.signal)
      .then((rawData) => {
        if (controller.signal.aborted) return
        const data =
          authorizedIds.length > 0
            ? rawData.filter((m) => authorizedIds.includes(m.merchant_id))
            : rawData
        setMerchants(data)
        setError(null)
        setSelectedId((prev) => {
          if (prev && data.some((m) => m.merchant_id === prev)) {
            return prev
          }
          const preferredFirst = authorizedIds[0] ?? PINNED_MERCHANT_IDS[0]
          if (preferredFirst && data.some((m) => m.merchant_id === preferredFirst)) {
            return preferredFirst
          }
          if (data.some((m) => m.merchant_id === PINNED_MERCHANT_IDS[0])) {
            return PINNED_MERCHANT_IDS[0]
          }
          return data[0]?.merchant_id ?? ''
        })
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        if (err instanceof ApiError && err.status === 401) {
          clearExpiredSession()
          return
        }
        setError(
          isNetworkError(err)
            ? NETWORK_ERROR_MESSAGE
            : err instanceof Error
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
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [revenueRepo, session, retryCount])

  // Fetch shell orders ONLY for non-RM roles
  useEffect(() => {
    if (!session || !selectedId || !canOpenOrderDetail(session.actor_role)) {
      return
    }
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
  }, [revenueRepo, session, selectedId, retryCount])

  // Track merchant consent record for on-demand ConsentGateModal checks
  useEffect(() => {
    if (!session || !selectedId) return
    const controller = new AbortController()
    revenueRepo
      .getConsent(selectedId, controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) {
          setMerchantApiConsent(data)
          setConsentLoadFailed(false)
          setConsentLoadedFor(selectedId)
        }
      })
      .catch((err: unknown) => {
        if (!controller.signal.aborted) {
          setMerchantApiConsent(null)
          const isMissing = err instanceof ApiError && err.status === 404
          setConsentLoadFailed(!isMissing)
          setConsentLoadedFor(selectedId)
        }
      })
    return () => controller.abort()
  }, [revenueRepo, session, selectedId, consentVersion, retryCount])

  // Sync dynamic as_of_date from OperationsRepository on merchant selection
  // Gate RM calls on active vpbank_sharing consent so unconsented RM never fires 403 noise
  useEffect(() => {
    if (!session || !selectedId) return
    if (session.actor_role === 'rm_vpbank') {
      if (consentLoadedFor !== selectedId || consentLoadFailed) return
      const resolved = consentStorage.resolve(
        selectedId,
        merchantApiConsent,
        revenueRepo.isLiveMode(),
      )
      if (merchantApiConsent?.status === 'REVOKED' || !resolved.vpbank_sharing) {
        return
      }
    }
    const controller = new AbortController()
    opsRepo
      .getDailySummary(selectedId, { signal: controller.signal })
      .then((summary) => {
        if (!controller.signal.aborted && summary.as_of_date) {
          setAsOfDate(summary.as_of_date)
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setAsOfDate(DEFAULT_AS_OF_DATE)
        }
      })
    return () => controller.abort()
  }, [
    opsRepo,
    consentStorage,
    revenueRepo,
    session,
    selectedId,
    consentLoadedFor,
    consentLoadFailed,
    merchantApiConsent,
  ])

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

  const handleAuthenticated = (nextSession: AuthSession) => {
    revenueRepo.clearCache?.()
    clearLocalAudits()
    sessionStorage.writeSession(nextSession)
    if (
      typeof window !== 'undefined' &&
      window.location.hash === '#dang-nhap'
    ) {
      window.history.replaceState(
        null,
        '',
        `${window.location.pathname}${window.location.search}`,
      )
    }
    setShouldFocusGateHeading(false)
    setSession(nextSession)
    setMerchants([])
    setSelectedId('')
    setShellOrders([])
    setMerchantApiConsent(null)
    setConsentLoadedFor(null)
    setConsentLoadFailed(false)
    setActiveNav(defaultNavForRole(nextSession.actor_role))
    setActiveOrderId(null)
    setOrderOpenRequest(null)
    setOrderFilterRequest(null)
    setAssistantOpen(false)
    setAssistantActionNotice(null)
    setBellOpen(false)
    setConsentModal(null)
    setLoading(true)
    setError(null)
    setTourMode(sessionStorage.hasSeenOnboarding() ? 'closed' : 'auto')
  }

  const handleSignOut = () => {
    clearExpiredSession()
    // Tải lại để xóa dữ liệu còn trong bộ nhớ trang (như tên file CSV đã kiểm tra)
    window.location.reload()
  }

  // Gate 1: Landing -> LoginGate (blocks all data fetches & dashboard until signed in)
  if (!session) {
    if (!showLogin) {
      return (
        <Landing
          locale={locale}
          onLocaleChange={handleLocaleChange}
          autoFocusHeading={shouldFocusGateHeading}
          onEnterLogin={() => {
            if (
              typeof window !== 'undefined' &&
              window.location.hash !== '#dang-nhap'
            ) {
              window.history.pushState(
                { fromLanding: true },
                '',
                '#dang-nhap',
              )
            }
            setShouldFocusGateHeading(true)
            setShowLogin(true)
            if (typeof window !== 'undefined') {
              window.scrollTo({ top: 0 })
            }
          }}
        />
      )
    }
    return (
      <LoginGate
        locale={locale}
        onLocaleChange={handleLocaleChange}
        onAuthenticated={handleAuthenticated}
        autoFocusHeading={shouldFocusGateHeading}
        onBack={() => {
          setShouldFocusGateHeading(true)
          if (typeof window !== 'undefined') {
            const state = window.history.state as {
              fromLanding?: boolean
            } | null
            if (state?.fromLanding) {
              window.history.back()
              return
            }
            window.history.replaceState(
              null,
              '',
              `${window.location.pathname}${window.location.search}`,
            )
            window.scrollTo({ top: 0 })
          }
          setShowLogin(false)
        }}
      />
    )
  }

  const actorRole = session.actor_role
  const isRm = actorRole === 'rm_vpbank'
  const visibleNavItems = NAV_ITEMS.filter((item) =>
    canAccessNav(actorRole, item.id),
  )
  const effectiveNav: AppNavId = canAccessNav(actorRole, activeNav)
    ? activeNav
    : defaultNavForRole(actorRole)

  const selectedMerchant =
    merchants.find((m) => m.merchant_id === selectedId) ?? null

  const activeShellOrders = selectedId && !isRm ? shellOrders : []
  const actionNeededCount = activeShellOrders.filter(isActionNeededOrder).length
  const openOrders = getSortedOpenOrders(activeShellOrders)
  const urgentOrders = openOrders.slice(0, 3)

  const openConsentGate = (
    purpose: ConsentPurposeKey,
    onGranted?: () => void,
  ) => {
    setTourMode('closed')
    setConsentModal({ purpose, onGranted })
  }

  const handleReplayTour = () => {
    setConsentModal(null)
    setBellOpen(false)
    setAssistantOpen(false)
    setTourMode('manual')
  }

  const handleCloseTour = () => {
    sessionStorage.markOnboardingSeen()
    setTourMode('closed')
  }

  const isTourOpen =
    Boolean(selectedMerchant) &&
    !loading &&
    consentModal === null &&
    tourMode !== 'closed'

  const handleOpenOrder = (orderId: string) => {
    setBellOpen(false)
    if (!canOpenOrderDetail(actorRole)) {
      setActiveNav(defaultNavForRole(actorRole))
      setAssistantActionNotice(t(locale, 'shell.rmOrderBlocked'))
      return
    }
    setOrderFilterRequest(null)
    setActiveOrderId(orderId)
    const nextNonce = ++orderOpenSeqRef.current
    setOrderOpenRequest({
      orderId,
      nonce: nextNonce,
    })
    setActiveNav('orders')
  }

  const handleNavigate = (target: AppNavId) => {
    setBellOpen(false)
    if (!canAccessNav(actorRole, target)) {
      setActiveNav(defaultNavForRole(actorRole))
      setAssistantActionNotice(t(locale, 'shell.rmOrderBlocked'))
      return
    }
    if (target === 'orders') {
      setOrderOpenRequest(null)
      setOrderFilterRequest(null)
      setActiveOrderId(null)
      setNavResetNonce((n) => n + 1)
    } else {
      setActiveOrderId(null)
      if (target === effectiveNav && target === 'tasks') {
        setNavResetNonce((n) => n + 1)
      }
    }
    setActiveNav(target)
  }

  const handleMerchantChange = (nextId: string) => {
    setSelectedId(nextId)
    setShellOrders([])
    setMerchantApiConsent(null)
    setConsentLoadedFor(null)
    setConsentLoadFailed(false)
    setOrderOpenRequest(null)
    setActiveOrderId(null)
    setOrderFilterRequest(null)
    setAssistantActionNotice(null)
    setConsentModal(null)
    setBellOpen(false)
    setAsOfDate(DEFAULT_AS_OF_DATE)
  }

  const handleOpenAssistant = () => {
    if (!selectedMerchant) return
    const consentReady = consentLoadedFor === selectedMerchant.merchant_id
    if (!consentReady) {
      setAssistantActionNotice(
        t(locale, 'ai.syncingConsent', {
          merchant: selectedMerchant.merchant_id,
        }),
      )
      return
    }
    if (consentLoadFailed) {
      setAssistantActionNotice(t(locale, 'ai.consentLoadError'))
      return
    }
    const resolved = consentStorage.resolve(
      selectedMerchant.merchant_id,
      merchantApiConsent,
      revenueRepo.isLiveMode(),
    )
    const isRevoked = merchantApiConsent?.status === 'REVOKED'
    if (isRm) {
      if (isRevoked || !hasRequiredAiConsent('rm_vpbank', resolved)) {
        openConsentGate('vpbank_sharing')
        return
      }
      setAssistantOpen(true)
      return
    }
    if (isRevoked || !resolved.ai_explanation) {
      openConsentGate('ai_explanation', () => setAssistantOpen(true))
      return
    }
    setAssistantOpen(true)
  }

  const handleExecuteUiAction = (action: UiAction) => {
    if (!isSafeUiAction(action)) return

    if (action.type === 'navigate') {
      const targetScreen = String(action.params.screen_id ?? '')
      const targetNav = screenIdToNavId(targetScreen)
      if (targetNav) {
        if (!canAccessNav(actorRole, targetNav)) {
          setAssistantActionNotice(t(locale, 'shell.rmOrderBlocked'))
          return
        }
        handleNavigate(targetNav)
        setAssistantActionNotice(
          locale === 'en'
            ? `AI Assistant navigated to: ${action.label}`
            : `Trợ lý AI đã chuyển màn hình: ${action.label}`,
        )
      }
      return
    }

    if (!canOpenOrderDetail(actorRole)) {
      setAssistantActionNotice(t(locale, 'shell.rmOrderBlocked'))
      return
    }

    if (action.type === 'open_order') {
      const targetOrder = String(action.params.order_id ?? '').trim()
      if (targetOrder) {
        handleOpenOrder(targetOrder)
        setAssistantActionNotice(
          locale === 'en'
            ? `AI Assistant opened order ${targetOrder}`
            : `Trợ lý AI đã mở chi tiết đơn ${targetOrder}`,
        )
      }
      return
    }

    if (action.type === 'apply_filter') {
      const parsed = parseOrderFilterAction(action.params)
      const period = parseOrderPeriodParams(action.params)
      setOrderOpenRequest(null)
      setActiveOrderId(null)
      if (Object.keys(parsed).length === 0 && !period) {
        setActiveNav('orders')
        setAssistantActionNotice(
          locale === 'en'
            ? 'AI Assistant switched to Orders list.'
            : 'Trợ lý AI đã chuyển sang Danh sách đơn hàng.',
        )
        return
      }
      const nextNonce = ++orderFilterSeqRef.current
      setOrderFilterRequest({
        ...parsed,
        ...(period ? { period } : {}),
        nonce: nextNonce,
      })
      setActiveNav('orders')
      setAssistantActionNotice(
        locale === 'en'
          ? `AI Assistant applied filter: ${action.label}`
          : `Trợ lý AI đã áp bộ lọc: ${action.label}`,
      )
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
          ? locale === 'en'
            ? `AI highlighted evidence records: ${ids}`
            : `Chứng từ AI đánh dấu cần đối chiếu: ${ids}`
          : locale === 'en'
            ? `AI highlighted evidence for ${targetOrder}`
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
        locale === 'en'
          ? `Prepared advisory draft for ${targetOrder || 'current order'} in AI Assistant — please review and approve manually.`
          : `Đã chuẩn bị bản nháp cho ${targetOrder || 'đơn hiện tại'} trong bảng Hỏi AI — vui lòng kiểm tra và phê duyệt thủ công.`,
      )
    }
  }

  return (
    <div className="min-h-screen bg-background p-2.5 lg:h-screen lg:overflow-hidden print:h-auto print:min-h-0 print:overflow-visible print:bg-white print:p-0">
      <div className="flex min-h-[calc(100vh-1.25rem)] w-full flex-col gap-2.5 lg:h-full lg:min-h-0 lg:flex-row lg:items-stretch lg:gap-2.5 print:block print:h-auto print:min-h-0">
        {/* Left Sidebar (Desktop) / Scrollable Top Bar (Mobile & Tablet) */}
        <aside
          aria-label={
            locale === 'en' ? 'DOSANA navigation' : 'Thanh điều hướng DOSANA'
          }
          className="dosana-sidebar relative overflow-hidden rounded-[1.25rem] text-white print:hidden lg:flex lg:w-[12.25rem] lg:shrink-0 lg:flex-col lg:self-stretch"
        >
          {/* Decorative soft lighter-green concentric arcs + radial glow */}
          <div
            aria-hidden="true"
            className="dosana-sidebar-glow pointer-events-none absolute inset-x-0 bottom-0 hidden h-[44%] lg:block"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -bottom-[3.75rem] -left-[9.375rem] hidden size-[23.75rem] rounded-full bg-brand-accent/55 ring-1 ring-white/20 lg:block"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -bottom-[6.875rem] -left-[2.5rem] hidden size-[18.75rem] rounded-full bg-white/[0.10] ring-1 ring-white/20 lg:block"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -bottom-[9.375rem] left-[2.5rem] hidden size-[15rem] rounded-full bg-chart-3/40 ring-1 ring-white/15 lg:block"
          />

          {/* Brand Logo */}
          <div className="relative z-10 flex shrink-0 items-center px-4 pt-3.5 pb-2.5 lg:px-4 lg:pt-5 lg:pb-5">
            <BrandLogo variant="dark" className="h-7 lg:h-[1.875rem]" />
          </div>

          {/* Navigation Items (Role-filtered) */}
          <nav
            aria-label={locale === 'en' ? 'Main navigation' : 'Màn hình chính'}
            className="no-scrollbar relative z-10 flex items-center gap-1 overflow-x-auto px-3 pt-1 pb-3 lg:min-h-0 lg:flex-1 lg:flex-col lg:items-stretch lg:gap-1 lg:overflow-y-auto lg:px-2 lg:pt-0 lg:pb-4"
          >
            {visibleNavItems.map((item) => {
              const isActive = effectiveNav === item.id
              const Icon = item.icon
              const badgeCount =
                !isRm && item.id === 'tasks' && actionNeededCount > 0
                  ? actionNeededCount
                  : null
              return (
                <button
                  key={item.id}
                  type="button"
                  data-tour={`nav-${item.id}`}
                  aria-current={isActive ? 'page' : undefined}
                  onClick={() => handleNavigate(item.id)}
                  className={`flex h-9 shrink-0 items-center gap-2 rounded-[0.625rem] px-2.5 text-[0.8125rem] whitespace-nowrap transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white lg:w-full lg:text-[0.84375rem] ${
                    isActive
                      ? 'bg-white/15 font-semibold text-white'
                      : 'font-normal text-white/85 hover:bg-white/10 hover:text-white'
                  }`}
                >
                  <Icon
                    className="size-[1.0625rem] shrink-0"
                    strokeWidth={isActive ? 2 : 1.75}
                    aria-hidden="true"
                  />
                  <span>{t(locale, item.labelKey)}</span>
                  {badgeCount !== null && (
                    <span className="ml-1 inline-flex h-[1.125rem] min-w-[1.375rem] items-center justify-center rounded-full bg-status-danger-solid px-1.5 text-[0.6875rem] leading-none font-semibold text-white tabular-nums lg:ml-auto">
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
              <span className="text-[0.9375rem] font-bold tracking-tight text-white">
                VPBank
              </span>
            </div>
            <p className="mt-1.5 text-[0.6875rem] leading-snug text-white/90">
              {t(locale, 'shell.vpbankTagline')}
            </p>
          </div>
        </aside>

        {/* Main White-to-Mint Rounded Panel */}
        <div className="dosana-shell relative flex min-w-0 flex-1 flex-col self-stretch rounded-[1.5rem] px-3.5 pt-3.5 pb-0 lg:h-full lg:min-h-0 print:h-auto print:overflow-visible print:rounded-none print:bg-white print:bg-none print:p-0 print:shadow-none xl:px-5 xl:pt-4">
          {/* Subtle diagonal mint light accent in top-right */}
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 overflow-hidden rounded-[1.5rem] print:hidden"
          >
            <div className="absolute -top-12 right-20 hidden h-56 w-72 -skew-x-24 bg-gradient-to-b from-status-success-bg/60 to-transparent lg:block" />
          </div>

          {/* Persistent Header Row */}
          <header className="relative z-40 mb-3.5 flex shrink-0 flex-wrap items-start justify-between gap-x-3 gap-y-2 print:hidden">
            <div className="min-w-0 basis-full min-[90rem]:flex-1 min-[90rem]:basis-[14rem]">
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="min-w-0 break-words text-[1.375rem] leading-tight font-bold tracking-tight text-ink sm:text-[1.5rem]">
                  {selectedMerchant
                    ? t(locale, 'shell.greetingMerchant', {
                        name: selectedMerchant.trade_name,
                      })
                    : t(locale, 'shell.greetingDefault')}
                </h1>
                <Badge
                  variant="outline"
                  className="shrink-0 border-surface-border bg-status-success-bg text-[0.6875rem] font-semibold text-status-success-fg"
                >
                  {t(locale, roleBadgeKey(session))}
                </Badge>
              </div>
              <p className="mt-1 text-[0.8125rem] text-ink-muted">
                {isRm
                  ? t(locale, 'shell.subtitleRm')
                  : t(locale, 'shell.subtitleMerchant')}
              </p>
              {effectiveNav === 'overview' && (
                <div className="mt-0.5 [&_p]:text-[0.6875rem] [&_p]:text-ink-muted">
                  <MockNotice locale={locale} />
                </div>
              )}
            </div>

            <div
              className={`flex max-w-full flex-wrap items-center gap-1.5 min-[90rem]:shrink-0 ${
                assistantOpen ? '' : 'min-[90rem]:flex-nowrap'
              }`}
            >
              {/* Dynamic Data Cut-off Label */}
              <span className="inline-flex items-center gap-1.5 text-[0.75rem] font-medium text-ink-subtle tabular-nums">
                <Calendar
                  className="size-3.5 shrink-0 text-ink-muted"
                  aria-hidden="true"
                />
                <span className="whitespace-nowrap">
                  {t(locale, 'shell.cutoffDateDynamic', {
                    date: formatIsoDateToVn(asOfDate),
                  })}
                </span>
              </span>

              {/* VI / EN Toggle */}
              <div
                role="group"
                aria-label="Language"
                className="inline-flex h-8 shrink-0 items-center rounded-full border border-surface-border bg-card p-0.5 shadow-xs"
              >
                <Languages
                  className="mx-1.5 size-3.5 text-ink-muted"
                  aria-hidden="true"
                />
                {(['vi', 'en'] as const).map((lang) => (
                  <button
                    key={lang}
                    type="button"
                    aria-pressed={locale === lang}
                    onClick={() => handleLocaleChange(lang)}
                    className={`rounded-full px-2 py-0.5 text-[0.6875rem] font-semibold uppercase transition-colors ${
                      locale === lang
                        ? 'bg-brand text-white'
                        : 'text-ink-secondary hover:bg-surface-hover'
                    }`}
                  >
                    {lang}
                  </button>
                ))}
              </div>

              {/* Replay 4-Step Onboarding Tour Button */}
              <button
                type="button"
                onClick={handleReplayTour}
                aria-label={t(locale, 'shell.replayTourAria')}
                className="inline-flex h-8 shrink-0 items-center gap-1.5 rounded-full border border-surface-border bg-card px-2.5 text-[0.75rem] font-medium whitespace-nowrap text-ink-secondary shadow-xs transition-colors hover:bg-surface-hover hover:text-ink"
              >
                <Compass className="size-3.5 text-brand" aria-hidden="true" />
                <span>{t(locale, 'shell.replayTour')}</span>
              </button>

              {/* Sign Out Button */}
              <button
                type="button"
                onClick={handleSignOut}
                aria-label={t(locale, 'shell.signOut')}
                title={t(locale, 'shell.signOut')}
                className="inline-flex h-8 shrink-0 items-center gap-1.5 rounded-full border border-surface-border bg-card px-2.5 text-[0.75rem] font-medium whitespace-nowrap text-ink-secondary shadow-xs transition-colors hover:bg-surface-hover hover:text-ink"
              >
                <LogOut className="size-3.5 text-ink-muted" aria-hidden="true" />
                <span>{t(locale, 'shell.signOut')}</span>
              </button>

              {/* Notifications Button (non-RM only) */}
              {!isRm && (
                <button
                  ref={bellButtonRef}
                  type="button"
                  aria-label={
                    urgentOrders.length > 0
                      ? `${t(locale, 'shell.notifications')}: ${openOrders.length}`
                      : t(locale, 'shell.notifications')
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
              )}

              {/* Merchant Picker styled as Avatar + ChevronDown */}
              {selectedMerchant && (
                <div className="flex items-center">
                  <Label htmlFor="merchant-select" className="sr-only">
                    {locale === 'en'
                      ? `Shop list (${merchants.length})`
                      : `Danh sách cửa hàng (${merchants.length})`}
                  </Label>
                  <Select
                    value={selectedId}
                    onValueChange={handleMerchantChange}
                  >
                    <SelectTrigger
                      id="merchant-select"
                      aria-label={
                        locale === 'en'
                          ? `Select shop, current: ${selectedMerchant.trade_name}`
                          : `Chọn cửa hàng, hiện tại: ${selectedMerchant.trade_name}`
                      }
                      className="h-9! gap-1 rounded-full border-0! bg-transparent py-0! pr-1! pl-0! shadow-none hover:bg-status-success-bg/70"
                    >
                      <span
                        aria-hidden="true"
                        className="inline-flex size-9 items-center justify-center rounded-full bg-brand-dark text-[0.8125rem] font-semibold tracking-wide text-white"
                      >
                        {getMerchantInitials(selectedMerchant.trade_name)}
                      </span>
                      <span className="sr-only">
                        <SelectValue
                          placeholder={
                            locale === 'en' ? 'Select shop' : 'Chọn cửa hàng'
                          }
                        />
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
            {bellOpen && !isRm && (
              <div
                ref={bellPopoverRef}
                id="notifications-popover"
                role="dialog"
                tabIndex={-1}
                aria-label={t(locale, 'shell.priorityAlerts')}
                className="dosana-popover absolute top-full right-0 z-40 mt-2 max-h-[calc(100vh-5.5rem)] w-full max-w-[21.25rem] overflow-y-auto rounded-2xl p-3 focus:outline-none"
              >
                <div className="mb-2 flex items-center justify-between gap-2 px-1">
                  <h2 className="text-[0.8125rem] font-semibold text-ink">
                    {t(locale, 'shell.priorityAlerts')}
                  </h2>
                  {openOrders.length > 0 && (
                    <span className="text-[0.71875rem] font-medium text-ink-muted tabular-nums">
                      Top {urgentOrders.length}/{openOrders.length}
                    </span>
                  )}
                </div>

                {urgentOrders.length === 0 ? (
                  <p className="rounded-xl bg-surface-subtle px-3 py-4 text-center text-[0.78125rem] text-ink-muted">
                    {t(locale, 'shell.noAlerts')}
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
                              <span className="font-mono text-[0.75rem] font-semibold text-ink tabular-nums">
                                {order.order_id}
                                <span className="ml-1.5 font-sans font-normal text-ink-muted">
                                  · {channelDisplayName(order.channel_code)}
                                </span>
                              </span>
                              <span className="shrink-0 text-[0.75rem] font-semibold text-ink tabular-nums">
                                {formatVnd(amount)}
                              </span>
                            </div>
                            <div className="mt-1.5 flex items-center justify-between gap-2">
                              <span className="min-w-0 truncate text-[0.71875rem] text-ink-secondary">
                                {rootCauseName(order.root_cause_code, locale)}
                              </span>
                              <StatusPill kind={kind} locale={locale} />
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
                      className="inline-flex w-full items-center justify-center gap-1 rounded-lg py-1.5 text-[0.75rem] font-semibold text-brand-dark transition-colors hover:bg-surface-hover"
                    >
                      {t(locale, 'shell.viewAllOrders')}
                      <ArrowRight className="size-3.5" aria-hidden="true" />
                    </button>
                  </div>
                )}
              </div>
            )}
          </header>

          {/* Main Content Area */}
          <main
            ref={mainRef}
            className="relative z-10 min-w-0 flex-1 pb-20 lg:min-h-0 lg:overflow-y-auto print:h-auto print:overflow-visible print:pb-0"
          >
            {loading && (
              <Card className="mb-4" role="status" aria-live="polite">
                <CardContent className="text-sm text-muted-foreground">
                  {t(locale, 'shell.loadingMerchants')}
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
                  <span>{errorText(error, locale)}</span>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      revenueRepo.clearCache?.()
                      setLoading(true)
                      setError(null)
                      setRetryCount((n) => n + 1)
                    }}
                  >
                    {t(locale, 'shell.retry')}
                  </Button>
                </AlertDescription>
              </Alert>
            )}

            {!loading && !error && merchants.length === 0 && (
              <Card className="mb-4" role="status">
                <CardContent className="text-sm text-muted-foreground">
                  {t(locale, 'shell.emptyMerchants')}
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
                        {t(locale, 'shell.hide')}
                      </Button>
                    </AlertDescription>
                  </Alert>
                )}
                {effectiveNav === 'overview' && !isRm && (
                  <div className="dosana-tab-enter">
                    <Overview
                      key={selectedMerchant.merchant_id}
                      merchant={selectedMerchant}
                      locale={locale}
                      asOfDate={asOfDate}
                      onAsOfDateChange={setAsOfDate}
                      onNavigate={handleNavigate}
                      onOpenOrder={handleOpenOrder}
                    />
                  </div>
                )}
                {effectiveNav === 'orders' && !isRm && (
                  <div className="dosana-tab-enter">
                    <Orders
                      key={selectedMerchant.merchant_id}
                      merchant={selectedMerchant}
                      actorRole={actorRole}
                      actorDisplayName={session.display_name}
                      locale={locale}
                      orderOpenRequest={orderOpenRequest}
                      orderFilterRequest={orderFilterRequest}
                      navResetNonce={navResetNonce}
                      onSelectedOrderChange={setActiveOrderId}
                      onClearOrderFilterRequest={() => setOrderFilterRequest(null)}
                      onOpenConsent={() => handleNavigate('documents')}
                    />
                  </div>
                )}
                {effectiveNav === 'cashflow' && (
                  <div className="dosana-tab-enter">
                    <CashflowHealth
                      key={selectedMerchant.merchant_id}
                      merchant={selectedMerchant}
                      actorRole={actorRole}
                      asOfDate={asOfDate}
                      locale={locale}
                      onOpenConsent={() => handleNavigate('documents')}
                    />
                  </div>
                )}
                {effectiveNav === 'reports' && (
                  <div className="dosana-tab-enter space-y-4">
                    <PeriodReport
                      key={`${selectedMerchant.merchant_id}-report`}
                      merchant={selectedMerchant}
                      actorRole={actorRole}
                      asOfDate={asOfDate}
                      locale={locale}
                      onOpenConsent={() => handleNavigate('documents')}
                    />
                    <div className="print:hidden">
                      <Dashboard
                        key={selectedMerchant.merchant_id}
                        merchant={selectedMerchant}
                        locale={locale}
                      />
                    </div>
                  </div>
                )}
                {effectiveNav === 'tasks' && !isRm && (
                  <div className="dosana-tab-enter">
                    <Home
                      key={`${selectedMerchant.merchant_id}-${navResetNonce}`}
                      merchant={selectedMerchant}
                      actorRole={actorRole}
                      actorDisplayName={session.display_name}
                      locale={locale}
                      onOpenConsent={() => handleNavigate('documents')}
                    />
                  </div>
                )}
                {effectiveNav === 'documents' && (
                  <div className="dosana-tab-enter">
                    <AuditConsent
                      key={selectedMerchant.merchant_id}
                      merchant={selectedMerchant}
                      locale={locale}
                      actorRole={actorRole}
                      representativeName={session.display_name}
                      onConsentChanged={() => {
                        setConsentVersion((v) => v + 1)
                      }}
                    />
                  </div>
                )}
                {effectiveNav === 'channels' && !isRm && (
                  <div className="dosana-tab-enter">
                    <ImportData
                      key={selectedMerchant.merchant_id}
                      merchant={selectedMerchant}
                      locale={locale}
                      asOfDate={asOfDate}
                      consentVersion={consentVersion}
                      onAsOfDateChange={setAsOfDate}
                      onRequestDataConsent={(onUnlocked) =>
                        openConsentGate('data_processing', onUnlocked)
                      }
                    />
                  </div>
                )}
                {effectiveNav === 'audit' && !isRm && (
                  <div className="dosana-tab-enter">
                    <AuditLogs
                      key={`${selectedMerchant.merchant_id}-${actorRole}`}
                      merchant={selectedMerchant}
                      locale={locale}
                      actorRole={actorRole}
                    />
                  </div>
                )}
              </>
            )}
          </main>
        </div>

        {/* Docked Contextual AI Assistant */}
        {selectedMerchant && (
          <AssistantPanel
            open={assistantOpen}
            onClose={() => setAssistantOpen(false)}
            userId={session.sub}
            merchant={selectedMerchant}
            screenId={navIdToScreenId(effectiveNav, activeOrderId)}
            activeOrderId={isRm ? null : activeOrderId}
            locale={locale}
            actorRole={actorRole}
            asOfDate={asOfDate}
            consentVersion={consentVersion}
            onExecuteUiAction={handleExecuteUiAction}
            onResetNotice={() => setAssistantActionNotice(null)}
            onRequestConsent={(purpose) =>
              openConsentGate(purpose, () => setAssistantOpen(true))
            }
            onOpenConsent={() => {
              setAssistantOpen(false)
              handleNavigate('documents')
            }}
          />
        )}
      </div>

      {/* Bottom-right VPBank-branded AI Assistant FAB */}
      {selectedMerchant && !assistantOpen && (
        <button
          type="button"
          data-tour="ask-ai"
          onClick={handleOpenAssistant}
          aria-expanded={assistantOpen}
          aria-controls="dosana-assistant-panel"
          aria-label={t(locale, 'shell.askAiAria')}
          className="dosana-vpbank-fab fixed right-5 bottom-5 z-30 inline-flex h-12 items-center gap-2.5 rounded-full pr-4 pl-2.5 text-white transition-transform hover:scale-[1.02] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand print:hidden"
        >
          <img src="/brand/dosa-wave.png" alt="" aria-hidden="true" width={256} height={285} draggable={false} className="pointer-events-none -mt-5 mb-0.5 h-16 w-auto shrink-0 select-none self-end object-contain" />
          <span className="flex flex-col items-start leading-tight">
            <span className="flex items-center gap-1 text-[0.8125rem] font-semibold tracking-tight">
              <Sparkles className="size-3.5 shrink-0" aria-hidden="true" />
              {t(locale, 'shell.askAiTitle')}
            </span>
            <span className="text-[0.625rem] font-medium text-white/85">
              {t(locale, 'shell.askAiSubtitle')}
            </span>
          </span>
        </button>
      )}

      {/* Single Non-Overlapping Overlay: ConsentGateModal OR OnboardingTour */}
      {selectedMerchant && consentModal !== null && (
        <ConsentGateModal
          open
          purpose={consentModal.purpose}
          merchant={selectedMerchant}
          locale={locale}
          actorRole={actorRole}
          representativeName={session.display_name}
          isRevoked={merchantApiConsent?.status === 'REVOKED'}
          onClose={() => setConsentModal(null)}
          onGranted={() => {
            const callback = consentModal.onGranted
            setConsentModal(null)
            setConsentVersion((v) => v + 1)
            callback?.()
          }}
        />
      )}

      {selectedMerchant && consentModal === null && (
        <OnboardingTour
          open={isTourOpen}
          locale={locale}
          onFinish={handleCloseTour}
          onSkip={handleCloseTour}
        />
      )}
    </div>
  )
}

export default App
