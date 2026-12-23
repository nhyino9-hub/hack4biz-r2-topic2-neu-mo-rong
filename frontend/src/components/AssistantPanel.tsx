import { useEffect, useId, useRef, useState } from 'react'
import {
  AlertTriangle,
  ArrowUpRight,
  BookOpen,
  Check,
  CheckCircle2,
  CircleAlert,
  Copy,
  FileText,
  Filter,
  History,
  LoaderCircle,
  Lock,
  MessageSquare,
  RotateCcw,
  SearchCheck,
  Send,
  ShieldCheck,
  Trash2,
  X,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import {
  useAssistantService,
  useChatHistoryStorage,
  useConsentStorage,
  useRevenueRepository,
} from '@/di/context'
import {
  buildFallbackSuggestions,
  filterSafeUiActions,
  isUserGuideSuggestion,
  parseOrderFilterAction,
} from '@/domain/assistantActions'
import { parseOrderPeriodParams } from '@/domain/orderPeriodFilter'
import {
  buildThreadTitle,
  selectMerchantHistoryTurns,
} from '@/domain/chatHistory'
import { hasRequiredAiConsent } from '@/domain/auth'
import { DEFAULT_AS_OF_DATE, formatIsoDateToVn } from '@/domain/approval'
import { screenLabelLocalized, t } from '@/domain/i18n'
import { formatVnd } from '@/domain/rootCauses'
import type {
  ActorRole,
  AssistantQueryResponse,
  AssistantStatus,
  ChatHistoryEntry,
  ChatThread,
  ConsentPurposeKey,
  Locale,
  Merchant,
  MerchantConsent,
  UiAction,
} from '@/domain/types'
import { AiBanner } from './AiBanner.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

const ASSISTANT_ERROR_FALLBACK = 'Không thể nhận phản hồi từ Trợ lý AI lúc này.'

export interface AssistantPanelProps {
  open: boolean
  onClose: () => void
  userId?: string
  merchant: Merchant
  screenId: string
  activeOrderId: string | null
  locale: Locale
  actorRole: ActorRole
  asOfDate?: string
  consentVersion?: number
  onExecuteUiAction: (action: UiAction) => void
  onResetNotice?: () => void
  onOpenConsent: () => void
  onRequestConsent?: (purpose: ConsentPurposeKey) => void
}

function createThreadId(): string {
  return `thread-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`
}

function formatThreadTimestamp(iso: string, locale: Locale): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return iso
  return new Intl.DateTimeFormat(locale === 'en' ? 'en-GB' : 'vi-VN', {
    day: '2-digit',
    month: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
}

const DOCKED_MEDIA_QUERY = '(min-width: 1280px)'

function readIsDocked(): boolean {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
    return false
  }
  return window.matchMedia(DOCKED_MEDIA_QUERY).matches
}

function statusPillMeta(
  status: AssistantStatus,
  locale: Locale,
): {
  label: string
  className: string
} {
  switch (status) {
    case 'answered':
      return {
        label: t(locale, 'ai.status.answered'),
        className: 'bg-status-success-bg text-status-success-fg',
      }
    case 'needs_review':
      return {
        label: t(locale, 'ai.status.needs_review'),
        className: 'bg-status-warning-bg text-status-warning-fg',
      }
    case 'needs_clarification':
      return {
        label: t(locale, 'ai.status.needs_clarification'),
        className: 'bg-status-info-bg text-status-info-fg',
      }
    case 'investigating':
      return {
        label: t(locale, 'ai.status.investigating'),
        className: 'bg-status-info-bg text-status-info-fg',
      }
    case 'denied':
      return {
        label: t(locale, 'ai.status.denied'),
        className: 'bg-status-danger-bg text-status-danger-fg',
      }
  }
}

function modelCaptionLabel(
  model: string,
  locale: Locale,
  isLiveMode: boolean,
): string {
  const normalized = model.trim().toLowerCase()
  if (normalized.startsWith('deterministic')) {
    return t(locale, 'ai.model.deterministic')
  }
  if (normalized === 'faq-fast-path') {
    return t(locale, 'ai.model.faq')
  }
  if (normalized === 'guardrail-fast-path') {
    return t(locale, 'ai.model.guardrail')
  }
  if (normalized.startsWith('mock')) {
    return t(locale, isLiveMode ? 'ai.model.deterministic' : 'ai.model.mock')
  }
  return t(locale, 'ai.model.ai', { model })
}

function actionIcon(type: UiAction['type']) {
  switch (type) {
    case 'navigate':
      return ArrowUpRight
    case 'apply_filter':
      return Filter
    case 'open_order':
      return SearchCheck
    case 'highlight_evidence':
      return ShieldCheck
    case 'prefill_draft':
      return FileText
  }
}

export function AssistantPanel({
  open,
  onClose,
  userId = 'anonymous',
  merchant,
  screenId,
  activeOrderId,
  locale,
  actorRole,
  asOfDate = DEFAULT_AS_OF_DATE,
  consentVersion = 0,
  onExecuteUiAction,
  onResetNotice,
  onOpenConsent,
  onRequestConsent,
}: AssistantPanelProps) {
  const assistantService = useAssistantService()
  const chatHistoryStorage = useChatHistoryStorage()
  const revenueRepo = useRevenueRepository()
  const consentStorage = useConsentStorage()
  const inputId = useId()

  const scopeKey = `${userId}::${merchant.merchant_id}`
  const [trackedScopeKey, setTrackedScopeKey] = useState<string>(scopeKey)
  const [threadId, setThreadId] = useState<string>(createThreadId)
  const [entries, setEntries] = useState<ChatHistoryEntry[]>([])
  const [savedThreads, setSavedThreads] = useState<ChatThread[]>(() =>
    chatHistoryStorage.listThreads(userId, merchant.merchant_id),
  )
  const [historyOpen, setHistoryOpen] = useState<boolean>(false)
  const [question, setQuestion] = useState<string>('')
  const [loading, setLoading] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [autoNavigate, setAutoNavigate] = useState<boolean>(true)
  const [copiedId, setCopiedId] = useState<string | null>(null)
  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
  const [consentLoadedFor, setConsentLoadedFor] = useState<string | null>(null)
  const [consentLoadFailed, setConsentLoadFailed] = useState<boolean>(false)
  const [, setConsentTick] = useState<number>(0)
  const [isDocked, setIsDocked] = useState<boolean>(readIsDocked)

  if (trackedScopeKey !== scopeKey) {
    setTrackedScopeKey(scopeKey)
    setConsentLoadedFor(null)
    setConsentLoadFailed(false)
    setApiConsent(null)
    setLoading(false)
    setEntries([])
    setSavedThreads(
      chatHistoryStorage.listThreads(userId, merchant.merchant_id),
    )
    setHistoryOpen(false)
    setQuestion('')
    setError(null)
    setCopiedId(null)
    setThreadId(createThreadId())
  }

  const abortRef = useRef<AbortController | null>(null)
  const prevScopeKeyRef = useRef<string>(scopeKey)
  const onCloseRef = useRef(onClose)
  const onResetNoticeRef = useRef(onResetNotice)
  const wasOpenRef = useRef<boolean>(false)
  const pendingFocusRef = useRef<boolean>(false)
  const scrollEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    onCloseRef.current = onClose
  }, [onClose])

  useEffect(() => {
    onResetNoticeRef.current = onResetNotice
  }, [onResetNotice])

  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
      return
    }
    const mq = window.matchMedia(DOCKED_MEDIA_QUERY)
    const update = () => setIsDocked(mq.matches)
    update()
    mq.addEventListener('change', update)
    return () => mq.removeEventListener('change', update)
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    if (prevScopeKeyRef.current !== scopeKey) {
      prevScopeKeyRef.current = scopeKey
      abortRef.current?.abort()
      abortRef.current = null
      onResetNoticeRef.current?.()
    }

    revenueRepo
      .getConsent(merchant.merchant_id, controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) {
          setApiConsent(data)
          setConsentLoadFailed(false)
          setConsentLoadedFor(merchant.merchant_id)
        }
      })
      .catch((err: unknown) => {
        if (!controller.signal.aborted) {
          setApiConsent(null)
          const isMissingRecord = err instanceof ApiError && err.status === 404
          setConsentLoadFailed(!isMissingRecord)
          setConsentLoadedFor(merchant.merchant_id)
        }
      })
    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, scopeKey, consentVersion])

  useEffect(() => {
    return consentStorage.subscribe(merchant.merchant_id, () =>
      setConsentTick((n) => n + 1),
    )
  }, [consentStorage, merchant.merchant_id])

  const consentLoaded = consentLoadedFor === merchant.merchant_id
  const resolvedConsent = consentStorage.resolve(
    merchant.merchant_id,
    apiConsent,
    revenueRepo.isLiveMode(),
  )
  const aiConsentAllowed =
    apiConsent?.status !== 'REVOKED' &&
    hasRequiredAiConsent(actorRole, resolvedConsent)
  const canSend = consentLoaded && !consentLoadFailed && aiConsentAllowed

  useEffect(() => {
    if ((!aiConsentAllowed || consentLoadFailed) && abortRef.current) {
      abortRef.current.abort()
      abortRef.current = null
      setLoading(false)
    }
  }, [aiConsentAllowed, consentLoadFailed])

  useEffect(() => {
    if (open && !wasOpenRef.current) {
      inputRef.current?.focus()
    }
    wasOpenRef.current = open
  }, [open])

  useEffect(() => {
    if (pendingFocusRef.current && open && !loading && canSend) {
      pendingFocusRef.current = false
      inputRef.current?.focus()
    }
  }, [open, loading, canSend])

  useEffect(() => {
    if (!open || isDocked) return
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onCloseRef.current()
    }
    document.addEventListener('keydown', onKeyDown)
    return () => document.removeEventListener('keydown', onKeyDown)
  }, [open, isDocked])

  useEffect(() => {
    scrollEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [entries, loading])

  useEffect(() => {
    return () => {
      abortRef.current?.abort()
      abortRef.current = null
    }
  }, [])

  const handleNewChat = () => {
    abortRef.current?.abort()
    abortRef.current = null
    pendingFocusRef.current = true
    setLoading(false)
    setEntries([])
    setQuestion('')
    setError(null)
    setCopiedId(null)
    setHistoryOpen(false)
    setThreadId(createThreadId())
    onResetNotice?.()
  }

  const handleOpenThread = (thread: ChatThread) => {
    abortRef.current?.abort()
    abortRef.current = null
    setLoading(false)
    setError(null)
    setCopiedId(null)
    setThreadId(thread.thread_id)
    setEntries(thread.entries)
    setHistoryOpen(false)
  }

  const handleDeleteThread = (targetThreadId: string) => {
    const updated = chatHistoryStorage.deleteThread(
      userId,
      merchant.merchant_id,
      targetThreadId,
    )
    setSavedThreads(updated)
    if (targetThreadId === threadId) {
      abortRef.current?.abort()
      abortRef.current = null
      setLoading(false)
      setEntries([])
      setError(null)
      setCopiedId(null)
      setThreadId(createThreadId())
    }
  }

  if (!open) return null

  const quickPrompts: {
    label: string
    prompt: string
    reinvestigate?: boolean
    isGuide?: boolean
  }[] =
    actorRole === 'rm_vpbank'
      ? [
          {
            label: t(locale, 'ai.quick.userGuide'),
            prompt: t(locale, 'ai.quick.userGuidePrompt'),
            isGuide: true,
          },
          {
            label: t(locale, 'ai.quick.rmPortfolio'),
            prompt: t(locale, 'ai.quick.rmPortfolioPrompt'),
          },
          {
            label: t(locale, 'ai.quick.vpbank'),
            prompt: t(locale, 'ai.quick.vpbankPrompt'),
          },
        ]
      : activeOrderId
        ? [
            {
              label: t(locale, 'ai.quick.userGuide'),
              prompt: t(locale, 'ai.quick.userGuidePrompt'),
              isGuide: true,
            },
            {
              label: t(locale, 'ai.quick.explainOrder', { orderId: activeOrderId }),
              prompt: t(locale, 'ai.quick.explainOrderPrompt', { orderId: activeOrderId }),
            },
            {
              label: t(locale, 'ai.quick.reinvestigate'),
              prompt: t(locale, 'ai.quick.reinvestigatePrompt', { orderId: activeOrderId }),
              reinvestigate: true,
            },
            {
              label: t(locale, 'ai.quick.prefillDraft'),
              prompt: t(locale, 'ai.quick.prefillDraftPrompt', { orderId: activeOrderId }),
            },
          ]
        : [
            {
              label: t(locale, 'ai.quick.userGuide'),
              prompt: t(locale, 'ai.quick.userGuidePrompt'),
              isGuide: true,
            },
            {
              label: t(locale, 'ai.quick.anomalies'),
              prompt: t(locale, 'ai.quick.anomaliesPrompt'),
            },
            {
              label: t(locale, 'ai.quick.highRisk'),
              prompt: t(locale, 'ai.quick.highRiskPrompt'),
            },
            {
              label: t(locale, 'ai.quick.novCases'),
              prompt: t(locale, 'ai.quick.novCasesPrompt'),
            },
            {
              label: t(locale, 'ai.quick.vpbank'),
              prompt: t(locale, 'ai.quick.vpbankPrompt'),
            },
          ]

  const errorFallbackSuggestions = buildFallbackSuggestions(
    undefined,
    locale,
    actorRole,
    actorRole === 'rm_vpbank' ? null : activeOrderId,
    4,
  )

  const sendQuestion = async (
    rawText: string,
    explicitReinvestigate: boolean = false,
  ) => {
    const trimmed = rawText.trim()
    if (!trimmed || loading || !canSend) return

    abortRef.current?.abort()
    const controller = new AbortController()
    abortRef.current = controller

    const turnMerchantId = merchant.merchant_id
    const turnOrderId = activeOrderId
    const turnThreadId = threadId

    const userEntry: ChatHistoryEntry = {
      id: `u-${Date.now().toString(36)}`,
      role: 'user',
      text: trimmed,
      merchantId: turnMerchantId,
      orderId: turnOrderId,
    }
    const history = selectMerchantHistoryTurns(entries, turnMerchantId)
    const entriesWithUser = [...entries, userEntry]
    const firstUserText =
      entriesWithUser.find((item) => item.role === 'user')?.text ?? trimmed

    setEntries(entriesWithUser)
    setSavedThreads(
      chatHistoryStorage.saveThread(userId, turnMerchantId, {
        thread_id: turnThreadId,
        title: buildThreadTitle(firstUserText),
        updated_at: new Date().toISOString(),
        entries: entriesWithUser,
      }),
    )
    setHistoryOpen(false)
    setQuestion('')
    setLoading(true)
    setError(null)

    try {
      const response = await assistantService.query(
        {
          thread_id: turnThreadId,
          question: trimmed,
          page_context: {
            screen_id: screenId,
            merchant_id: turnMerchantId,
            order_id: turnOrderId,
            as_of_date: asOfDate,
            mode: 'standard',
          },
          actor_role: actorRole,
          consent_ai_granted: resolvedConsent.ai_explanation,
          consent_vpbank_granted: resolvedConsent.vpbank_sharing,
          consent_status:
            apiConsent?.status === 'REVOKED' ? 'REVOKED' : 'GRANTED',
          consent_source: assistantService.isLiveMode() ? 'db' : 'client',
          locale,
          explicit_reinvestigate: explicitReinvestigate,
          history,
        },
        controller.signal,
      )
      if (controller.signal.aborted) return

      const safeActions = filterSafeUiActions(response.ui_actions ?? [])
      const safeResponse: AssistantQueryResponse = {
        ...response,
        ui_actions: safeActions,
      }
      const responseOrderId =
        typeof safeResponse.facts?.order_id === 'string'
          ? safeResponse.facts.order_id
          : turnOrderId

      const assistantEntry: ChatHistoryEntry = {
        id: `a-${Date.now().toString(36)}`,
        role: 'assistant',
        text: safeResponse.answer,
        merchantId: turnMerchantId,
        orderId: responseOrderId,
        response: safeResponse,
      }
      const completedEntries = [...entriesWithUser, assistantEntry]
      setEntries(completedEntries)
      setSavedThreads(
        chatHistoryStorage.saveThread(userId, turnMerchantId, {
          thread_id: turnThreadId,
          title: buildThreadTitle(firstUserText),
          updated_at: new Date().toISOString(),
          entries: completedEntries,
        }),
      )

      const isOutOfScope = safeResponse.facts?.out_of_scope === true
      if (autoNavigate && !isOutOfScope) {
        const autoAction =
          safeActions.find(
            (a) =>
              !a.requires_confirm &&
              (a.type === 'open_order' ||
                (a.type === 'apply_filter' &&
                  (Object.keys(parseOrderFilterAction(a.params)).length > 0 ||
                    parseOrderPeriodParams(a.params) !== null))),
          ) ??
          safeActions.find(
            (a) => !a.requires_confirm && a.type === 'navigate',
          )
        if (autoAction) {
          onExecuteUiAction(autoAction)
        }
      }
    } catch (err: unknown) {
      if (controller.signal.aborted) return
      setError(err instanceof Error ? err.message : ASSISTANT_ERROR_FALLBACK)
    } finally {
      if (abortRef.current === controller) {
        abortRef.current = null
        setLoading(false)
      }
    }
  }

  const handleCopyText = async (id: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text)
      setCopiedId(id)
      window.setTimeout(() => {
        setCopiedId((cur) => (cur === id ? null : cur))
      }, 2000)
    } catch {
      // ignore clipboard errors
    }
  }

  const displayError =
    error === null
      ? null
      : error === ASSISTANT_ERROR_FALLBACK && locale === 'en'
        ? 'Unable to get a response from the AI Assistant right now.'
        : errorText(error, locale)

  return (
    <>
      {!isDocked && (
        <div
          aria-hidden="true"
          onClick={onClose}
          className="fixed inset-0 z-40 bg-ink/25 backdrop-blur-[1px] xl:hidden print:hidden"
        />
      )}
      <aside
        id="dosana-assistant-panel"
        role={isDocked ? 'complementary' : 'dialog'}
        aria-modal={isDocked ? undefined : true}
        aria-label={
          locale === 'en'
            ? 'DOSANA context-aware AI assistant'
            : 'Trợ lý AI hiểu ngữ cảnh DOSANA'
        }
        className="fixed inset-y-2.5 right-2.5 z-50 flex w-[calc(100vw-1.25rem)] max-w-[25rem] flex-col overflow-hidden rounded-[1.375rem] border border-surface-border bg-card shadow-xl print:hidden xl:static xl:inset-auto xl:z-auto xl:h-full xl:w-[23.75rem] xl:max-w-none xl:shrink-0 xl:shadow-sm"
      >
        {/* Header */}
        <div className="flex shrink-0 items-start justify-between gap-2 border-b border-surface-border-subtle bg-surface-tint px-4 py-3">
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2">
              <span
                aria-hidden="true"
                className="relative inline-flex size-10 shrink-0 items-center justify-center rounded-full bg-card shadow-2xs ring-1 ring-surface-border-subtle"
              >
                <img
                  src="/brand/zalo-bot-avatar-dosa.png"
                  alt=""
                  width={512}
                  height={512}
                  draggable={false}
                  className="size-full rounded-full object-cover select-none"
                />
                <span className="absolute top-0 right-0 size-2 rounded-full bg-brand-accent-red ring-2 ring-surface-tint" />
              </span>
              <h2 className="truncate whitespace-nowrap text-[0.9375rem] font-semibold text-ink">
                {t(locale, 'ai.title')}
              </h2>
            </div>
            <p className="mt-1 truncate text-[0.71875rem] text-ink-muted tabular-nums">
              {t(locale, 'ai.contextPrefix')}{' '}
              <span className="font-mono font-medium text-ink">
                {merchant.merchant_id}
              </span>{' '}
              · {screenLabelLocalized(screenId, locale)}
              {activeOrderId ? (
                <>
                  {' '}
                  ·{' '}
                  <span className="font-mono font-semibold text-brand-dark">
                    {activeOrderId}
                  </span>
                </>
              ) : null}
            </p>
          </div>

          <div className="flex shrink-0 items-center gap-1">
            <Button
              type="button"
              variant={historyOpen ? 'secondary' : 'outline'}
              size={savedThreads.length > 0 ? 'xs' : 'icon'}
              onClick={() => setHistoryOpen((prev) => !prev)}
              aria-expanded={historyOpen}
              aria-label={
                savedThreads.length > 0
                  ? `${t(locale, 'ai.historyTitle')} (${savedThreads.length})`
                  : t(locale, 'ai.historyTitle')
              }
              title={t(locale, 'ai.historyTitle')}
              className={
                savedThreads.length > 0
                  ? 'h-8 rounded-full border-surface-border px-2 text-ink-secondary hover:bg-surface-hover hover:text-ink'
                  : 'size-8 rounded-full border-surface-border text-ink-secondary hover:bg-surface-hover hover:text-ink'
              }
            >
              <History className="size-3.5" aria-hidden="true" />
              {savedThreads.length > 0 && (
                <Badge
                  variant="outline"
                  className="h-4 border-surface-border bg-surface-subtle px-1 font-mono text-[0.625rem] font-semibold text-ink tabular-nums"
                >
                  {savedThreads.length}
                </Badge>
              )}
            </Button>
            <Button
              type="button"
              variant="outline"
              size="icon"
              onClick={handleNewChat}
              title={t(locale, 'ai.newChat')}
              aria-label={t(locale, 'ai.newChat')}
              className="size-8 rounded-full border-surface-border bg-card text-ink-secondary hover:bg-surface-hover hover:text-ink"
            >
              <RotateCcw className="size-3.5" aria-hidden="true" />
            </Button>
            <button
              type="button"
              onClick={onClose}
              aria-label={t(locale, 'ai.closeAria')}
              className="inline-flex size-8 shrink-0 items-center justify-center rounded-full border border-surface-border bg-card text-ink-secondary transition-colors outline-none hover:bg-surface-hover hover:text-ink focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
            >
              <X className="size-4" aria-hidden="true" />
            </button>
          </div>
        </div>

        {/* Saved Thread History Drawer */}
        {historyOpen && (
          <div
            role="region"
            aria-label={t(locale, 'ai.historyTitle')}
            className="max-h-60 shrink-0 space-y-2 overflow-y-auto border-b border-surface-border bg-surface-subtle px-3.5 py-2.5"
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-[0.71875rem] font-semibold text-ink">
                {t(locale, 'ai.historyTitle')} ({savedThreads.length}/30)
              </span>
              <button
                type="button"
                onClick={() => setHistoryOpen(false)}
                className="text-[0.6875rem] font-medium text-ink-muted hover:text-ink"
              >
                {t(locale, 'shell.hide')}
              </button>
            </div>
            {savedThreads.length === 0 ? (
              <p className="rounded-xl border border-surface-border-subtle bg-card px-3 py-2.5 text-[0.71875rem] text-ink-muted">
                {t(locale, 'ai.historyEmpty')}
              </p>
            ) : (
              <ul className="space-y-1.5">
                {savedThreads.map((item) => {
                  const isCurrent = item.thread_id === threadId
                  return (
                    <li
                      key={item.thread_id}
                      className={`flex items-center gap-1.5 rounded-xl border px-2.5 py-1.5 transition-colors ${
                        isCurrent
                          ? 'border-brand bg-status-success-bg/50'
                          : 'border-surface-border-subtle bg-card hover:bg-surface-hover'
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => handleOpenThread(item)}
                        className="min-w-0 flex-1 text-left"
                      >
                        <p className="flex items-center gap-1.5 truncate text-[0.75rem] font-medium text-ink">
                          <MessageSquare
                            className="size-3 shrink-0 text-brand"
                            aria-hidden="true"
                          />
                          <span className="truncate">{item.title}</span>
                        </p>
                        <p className="mt-0.5 font-mono text-[0.65625rem] text-ink-muted tabular-nums">
                          {formatThreadTimestamp(item.updated_at, locale)} ·{' '}
                          {item.entries.length}
                        </p>
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDeleteThread(item.thread_id)}
                        aria-label={t(locale, 'ai.historyDeleteAria', {
                          title: item.title,
                        })}
                        className="inline-flex size-7 shrink-0 items-center justify-center rounded-lg text-ink-muted transition-colors hover:bg-status-danger-bg hover:text-status-danger-fg"
                      >
                        <Trash2 className="size-3.5" aria-hidden="true" />
                      </button>
                    </li>
                  )
                })}
              </ul>
            )}
          </div>
        )}

        {/* Auto UI Action toggle bar */}
        <div className="flex shrink-0 items-center justify-between gap-2 border-b border-surface-border-subtle bg-surface-subtle px-4 py-2 text-[0.71875rem] text-ink-secondary">
          <label className="flex cursor-pointer items-center gap-2">
            <input
              type="checkbox"
              checked={autoNavigate}
              onChange={(e) => setAutoNavigate(e.target.checked)}
              className="size-3.5 accent-brand"
            />
            <span>{t(locale, 'ai.autoNav')}</span>
          </label>
          <span className="font-mono text-[0.65625rem] text-ink-muted tabular-nums">
            {formatIsoDateToVn(asOfDate)}
          </span>
        </div>

        {/* Consent Loading / Gate Notice */}
        {!consentLoaded && (
          <div
            role="status"
            aria-live="polite"
            className="shrink-0 border-b border-surface-border-subtle bg-surface-subtle px-4 py-2 text-xs text-ink-muted"
          >
            {t(locale, 'ai.syncingConsent', { merchant: merchant.merchant_id })}
          </div>
        )}
        {consentLoaded && consentLoadFailed && (
          <div
            role="alert"
            className="shrink-0 border-b border-surface-border-subtle bg-status-danger-bg px-4 py-2.5 text-xs font-medium text-status-danger-fg"
          >
            {t(locale, 'ai.consentLoadError')}
          </div>
        )}
        {consentLoaded && !consentLoadFailed && !aiConsentAllowed && (
          <div className="shrink-0 border-b border-surface-border-subtle bg-status-warning-bg px-4 py-2.5">
            <div className="flex items-center justify-between gap-2 text-xs text-status-warning-fg">
              <span className="flex items-center gap-1.5 font-medium">
                <Lock className="size-3.5 shrink-0" aria-hidden="true" />
                {actorRole === 'rm_vpbank'
                  ? t(locale, 'ai.consentLockedRm')
                  : t(locale, 'ai.consentLockedMerchant')}
              </span>
              {actorRole !== 'rm_vpbank' && onRequestConsent ? (
                <Button
                  type="button"
                  size="xs"
                  variant="outline"
                  onClick={() => onRequestConsent('ai_explanation')}
                >
                  {t(locale, 'ai.grantNowBtn')}
                </Button>
              ) : (
                <Button
                  type="button"
                  size="xs"
                  variant="outline"
                  onClick={onOpenConsent}
                >
                  {t(locale, 'ai.openConsentBtn')}
                </Button>
              )}
            </div>
          </div>
        )}

        {/* Conversation Body */}
        <div
          aria-live="polite"
          className="min-h-0 flex-1 space-y-3 overflow-y-auto bg-surface-tint/40 px-4 py-3"
        >
          {entries.length === 0 && (
            <div className="space-y-3 rounded-2xl border border-surface-border-subtle bg-card p-3.5">
              <p className="text-[0.8125rem] leading-relaxed text-ink">
                {t(locale, 'ai.welcomeIntro', {
                  screen: screenLabelLocalized(screenId, locale),
                  merchant: merchant.trade_name,
                })}
              </p>
              <div className="flex flex-wrap gap-1.5">
                {quickPrompts.map((item) => (
                  <button
                    key={item.label}
                    type="button"
                    disabled={!canSend || loading}
                    onClick={() =>
                      void sendQuestion(item.prompt, Boolean(item.reinvestigate))
                    }
                    className={
                      item.isGuide
                        ? 'inline-flex items-center gap-1 rounded-full border border-brand/35 bg-status-success-bg/75 px-2.5 py-1 text-[0.71875rem] font-semibold text-brand-dark transition-colors hover:bg-status-success-bg disabled:cursor-not-allowed disabled:opacity-50'
                        : 'rounded-full border border-surface-border bg-surface-subtle px-2.5 py-1 text-[0.71875rem] font-medium text-ink transition-colors hover:bg-surface-hover hover:text-brand-dark disabled:cursor-not-allowed disabled:opacity-50'
                    }
                  >
                    {item.isGuide && (
                      <BookOpen className="size-3 shrink-0" aria-hidden="true" />
                    )}
                    {item.label}
                  </button>
                ))}
              </div>
            </div>
          )}

        {entries.map((entry) => {
          if (entry.role === 'user') {
            return (
              <div key={entry.id} className="flex justify-end">
                <div className="max-w-[85%] rounded-2xl rounded-br-sm bg-brand px-3.5 py-2 text-[0.8125rem] leading-relaxed text-white">
                  {entry.text}
                </div>
              </div>
            )
          }

          const res = entry.response
          const isOutOfScope = res?.facts?.out_of_scope === true
          const isFallbackResponse = Boolean(
            res &&
              (res.fallback_used ||
                isOutOfScope ||
                res.status === 'needs_clarification'),
          )
          const renderedSuggestions = res
            ? isFallbackResponse
              ? buildFallbackSuggestions(
                  res.suggested_questions,
                  locale,
                  actorRole,
                  actorRole === 'rm_vpbank' ? null : (entry.orderId ?? activeOrderId),
                  5,
                )
              : Array.isArray(res.suggested_questions)
                ? res.suggested_questions.slice(0, 5)
                : []
            : []
          const pill = res
            ? isOutOfScope
              ? {
                  label: t(locale, 'ai.outOfScopeBadge'),
                  className: 'bg-status-info-bg text-status-info-fg',
                }
              : statusPillMeta(res.status, locale)
            : null
          const report = res?.investigation_report ?? null
          const draftContent =
            typeof res?.facts?.draft_content === 'string'
              ? res.facts.draft_content
              : null

          return (
            <div
              key={entry.id}
              className="space-y-2.5 rounded-2xl border border-surface-border bg-card p-3.5 shadow-xs"
            >
              {pill && res && (
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <span
                    className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[0.65625rem] font-semibold ${pill.className}`}
                  >
                    {res.status === 'answered' && !isOutOfScope ? (
                      <CheckCircle2 className="size-3" aria-hidden="true" />
                    ) : (
                      <AlertTriangle className="size-3" aria-hidden="true" />
                    )}
                    {pill.label}
                  </span>
                  <span
                    title={`${res.model} · ${res.telemetry.elapsed_ms}ms`}
                    className="text-[0.65625rem] text-ink-muted"
                  >
                    {modelCaptionLabel(
                      res.model,
                      locale,
                      assistantService.isLiveMode(),
                    )}
                  </span>
                </div>
              )}

              <p className="whitespace-pre-line text-[0.8125rem] leading-relaxed text-ink">
                {entry.text}
              </p>

              {/* Evidence IDs */}
              {res && res.evidence_refs.length > 0 && (
                <div className="flex flex-wrap items-center gap-1">
                  <span className="text-[0.6875rem] font-medium text-ink-muted">
                    {t(locale, 'ai.evidenceLabel')}
                  </span>
                  {res.evidence_refs.slice(0, 6).map((eid) => (
                    <span
                      key={eid}
                      className="rounded-md bg-surface-subtle px-1.5 py-0.5 font-mono text-[0.65625rem] font-medium text-ink-secondary tabular-nums"
                    >
                      {eid}
                    </span>
                  ))}
                </div>
              )}

              {/* Shadow-Ledger Proofs & Multi-Agent Report */}
              {report && (
                <div className="space-y-2 rounded-xl border border-surface-border-subtle bg-surface-subtle p-2.5 text-[0.75rem]">
                  <div className="flex flex-wrap items-center justify-between gap-1">
                    <span className="font-semibold text-ink">
                      System 2 Multi-Agent ({report.consensus_ratio})
                    </span>
                    <span className="font-mono text-[0.65625rem] text-ink-muted tabular-nums">
                      {report.snapshot_id}
                    </span>
                  </div>

                  {report.proofs.map((proof) => (
                    <div
                      key={`${proof.snapshot_id}-${proof.metric_name}`}
                      className="space-y-1 rounded-lg border border-surface-border bg-card p-2"
                    >
                      <div className="flex items-center justify-between gap-1">
                        <span className="text-[0.71875rem] font-semibold text-brand-dark">
                          Shadow-Ledger Proof
                        </span>
                        {proof.verified_by_code && (
                          <span className="rounded-full bg-status-success-bg px-1.5 py-0.5 text-[0.625rem] font-semibold text-status-success-fg">
                            Verifier OK
                          </span>
                        )}
                      </div>
                      <p className="text-[0.71875rem] text-ink-secondary">
                        {proof.note}
                      </p>
                      <div className="flex flex-wrap gap-2 font-mono text-[0.6875rem] text-ink tabular-nums">
                        {typeof proof.backend_value_vnd === 'number' && (
                          <span>
                            {locale === 'en' ? 'Observed:' : 'Quan sát:'}{' '}
                            {formatVnd(proof.backend_value_vnd)}
                          </span>
                        )}
                        {typeof proof.recomputed_value_vnd === 'number' && (
                          <span>
                            {locale === 'en' ? 'Recomputed:' : 'Tái tính:'}{' '}
                            {formatVnd(proof.recomputed_value_vnd)}
                          </span>
                        )}
                        {typeof proof.delta_vnd === 'number' && (
                          <span className="font-semibold text-status-warning-fg">
                            {locale === 'en' ? 'Difference:' : 'Lệch:'}{' '}
                            {formatVnd(proof.delta_vnd)}
                          </span>
                        )}
                      </div>
                    </div>
                  ))}

                  {report.missing_evidence.length > 0 && (
                    <div className="rounded-lg bg-status-warning-bg px-2.5 py-1.5 text-[0.71875rem] text-status-warning-fg">
                      <strong className="font-semibold">
                        {t(locale, 'ai.missingEvidence')}
                      </strong>{' '}
                      {report.missing_evidence.join('; ')}
                    </div>
                  )}
                </div>
              )}

              {/* Read-only Draft Preview if prefill_draft */}
              {draftContent && (
                <div className="space-y-1.5 rounded-xl border border-surface-border bg-surface-subtle p-2.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[0.71875rem] font-semibold text-ink">
                      {t(locale, 'ai.draftPreviewTitle')}
                    </span>
                    <Button
                      type="button"
                      variant="outline"
                      size="xs"
                      onClick={() => void handleCopyText(entry.id, draftContent)}
                    >
                      {copiedId === entry.id ? (
                        <>
                          <Check className="size-3" aria-hidden="true" />
                          {t(locale, 'ai.copied')}
                        </>
                      ) : (
                        <>
                          <Copy className="size-3" aria-hidden="true" />
                          {t(locale, 'ai.copy')}
                        </>
                      )}
                    </Button>
                  </div>
                  <pre className="max-h-36 overflow-auto whitespace-pre-wrap font-mono text-[0.6875rem] leading-relaxed text-ink-secondary">
                    {draftContent}
                  </pre>
                </div>
              )}

              {/* Safe UI Actions */}
              {res && res.ui_actions.length > 0 && (
                <div className="space-y-1.5 pt-1">
                  {isOutOfScope && (
                    <span className="block text-[0.65625rem] font-semibold text-ink-muted">
                      {t(locale, 'ai.systemFeaturesLabel')}
                    </span>
                  )}
                  <div className="flex flex-wrap gap-1.5">
                    {res.ui_actions.map((action, idx) => {
                      const Icon = actionIcon(action.type)
                      return (
                        <button
                          key={`${action.type}-${idx}`}
                          type="button"
                          onClick={() => onExecuteUiAction(action)}
                          className="inline-flex items-center gap-1.5 rounded-full border border-surface-border bg-status-success-bg/70 px-2.5 py-1 text-[0.71875rem] font-semibold text-brand-dark transition-colors hover:bg-status-success-bg"
                        >
                          <Icon className="size-3.5 shrink-0" aria-hidden="true" />
                          <span>{action.label}</span>
                        </button>
                      )
                    })}
                  </div>
                </div>
              )}

              {/* Suggested Follow-up Questions */}
              {res && renderedSuggestions.length > 0 && (
                  <div className="space-y-1.5 border-t border-surface-border-subtle pt-2">
                    <span className="block text-[0.65625rem] font-semibold text-ink-muted">
                      {isFallbackResponse
                        ? t(locale, 'ai.fallbackSuggestionsLabel')
                        : t(locale, 'ai.suggestedFollowups')}
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {renderedSuggestions.map((sq) => {
                        const isGuideChip = isUserGuideSuggestion(sq)
                        return (
                          <button
                            key={sq}
                            type="button"
                            disabled={!canSend || loading}
                            onClick={() => void sendQuestion(sq)}
                            className={
                              isGuideChip
                                ? 'inline-flex items-center gap-1 rounded-full border border-brand/35 bg-status-success-bg/75 px-2.5 py-1 text-left text-[0.6875rem] font-semibold text-brand-dark transition-colors hover:bg-status-success-bg disabled:cursor-not-allowed disabled:opacity-50'
                                : 'rounded-full border border-surface-border bg-surface-subtle px-2.5 py-1 text-left text-[0.6875rem] font-medium text-ink transition-colors hover:bg-surface-hover hover:text-brand-dark disabled:cursor-not-allowed disabled:opacity-50'
                            }
                          >
                            {isGuideChip && (
                              <BookOpen
                                className="size-3 shrink-0"
                                aria-hidden="true"
                              />
                            )}
                            <span>{sq}</span>
                          </button>
                        )
                      })}
                    </div>
                  </div>
                )}
            </div>
          )
        })}

        {loading && (
          <div
            role="status"
            className="flex items-center gap-2 rounded-xl border border-surface-border-subtle bg-card px-3.5 py-2.5 text-[0.78125rem] text-ink-secondary"
          >
            <LoaderCircle
              className="size-4 shrink-0 animate-spin text-brand"
              aria-hidden="true"
            />
            <span>{t(locale, 'ai.thinking')}</span>
          </div>
        )}

        {displayError && (
          <div className="space-y-2">
            <Alert variant="destructive">
              <CircleAlert aria-hidden="true" />
              <AlertDescription className="text-xs">
                {displayError}
              </AlertDescription>
            </Alert>
            <div className="space-y-1.5 rounded-2xl border border-surface-border bg-card p-3">
              <span className="block text-[0.65625rem] font-semibold text-ink-muted">
                {t(locale, 'ai.fallbackSuggestionsLabel')}
              </span>
              <div className="flex flex-wrap gap-1.5">
                {errorFallbackSuggestions.map((sq) => {
                  const isGuideChip = isUserGuideSuggestion(sq)
                  return (
                    <button
                      key={sq}
                      type="button"
                      disabled={!canSend || loading}
                      onClick={() => void sendQuestion(sq)}
                      className={
                        isGuideChip
                          ? 'inline-flex items-center gap-1 rounded-full border border-brand/35 bg-status-success-bg/75 px-2.5 py-1 text-left text-[0.6875rem] font-semibold text-brand-dark transition-colors hover:bg-status-success-bg disabled:cursor-not-allowed disabled:opacity-50'
                          : 'rounded-full border border-surface-border bg-surface-subtle px-2.5 py-1 text-left text-[0.6875rem] font-medium text-ink transition-colors hover:bg-surface-hover hover:text-brand-dark disabled:cursor-not-allowed disabled:opacity-50'
                      }
                    >
                      {isGuideChip && (
                        <BookOpen className="size-3 shrink-0" aria-hidden="true" />
                      )}
                      <span>{sq}</span>
                    </button>
                  )
                })}
              </div>
            </div>
          </div>
        )}

        <div ref={scrollEndRef} />
      </div>

      {/* Footer Input + Advisory Banner */}
      <div className="shrink-0 space-y-2 border-t border-surface-border-subtle bg-card px-3.5 py-3">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            void sendQuestion(question)
          }}
          className="flex items-center gap-2"
        >
          <label htmlFor={inputId} className="sr-only">
            {t(locale, 'ai.inputPlaceholder')}
          </label>
          <input
            ref={inputRef}
            id={inputId}
            type="text"
            value={question}
            disabled={!canSend || loading}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={
              canSend
                ? t(locale, 'ai.inputPlaceholder')
                : t(locale, 'ai.inputLockedPlaceholder')
            }
            className="h-9 min-w-0 flex-1 rounded-full border border-surface-border bg-surface-subtle px-3.5 text-[0.8125rem] text-ink placeholder:text-ink-muted focus-visible:border-brand focus-visible:ring-2 focus-visible:ring-brand/25 focus-visible:outline-none disabled:opacity-50"
          />
          <Button
            type="submit"
            size="sm"
            disabled={!canSend || loading || !question.trim()}
            aria-label={t(locale, 'ai.sendAria')}
            className="h-9 rounded-full bg-brand px-3.5 text-white hover:bg-brand-dark"
          >
            <Send className="size-3.5" aria-hidden="true" />
          </Button>
        </form>
        <AiBanner locale={locale} />
      </div>
    </aside>
    </>
  )
}
