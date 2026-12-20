import { useEffect, useId, useRef, useState } from 'react'
import {
  AlertTriangle,
  ArrowUpRight,
  Check,
  CheckCircle2,
  CircleAlert,
  Copy,
  FileText,
  Filter,
  LoaderCircle,
  Lock,
  RotateCcw,
  SearchCheck,
  Send,
  ShieldCheck,
  Sparkles,
  X,
} from 'lucide-react'
import { ApiError } from '@/application/errors'
import {
  useAssistantService,
  useConsentStorage,
  useRevenueRepository,
} from '@/di/context'
import {
  filterSafeUiActions,
  parseOrderFilterAction,
  screenLabel,
} from '@/domain/assistantActions'
import { formatVnd } from '@/domain/rootCauses'
import type {
  AssistantQueryResponse,
  AssistantStatus,
  AssistantTurn,
  Merchant,
  MerchantConsent,
  UiAction,
} from '@/domain/types'
import { AiBanner } from './AiBanner.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

export interface AssistantPanelProps {
  open: boolean
  onClose: () => void
  merchant: Merchant
  screenId: string
  activeOrderId: string | null
  onExecuteUiAction: (action: UiAction) => void
  onResetNotice?: () => void
  onOpenConsent: () => void
}

interface ChatEntry {
  id: string
  role: 'user' | 'assistant'
  text: string
  merchantId: string
  orderId: string | null
  response?: AssistantQueryResponse
}

function createThreadId(): string {
  return `thread-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`
}

const DOCKED_MEDIA_QUERY = '(min-width: 1280px)'

function readIsDocked(): boolean {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
    return false
  }
  return window.matchMedia(DOCKED_MEDIA_QUERY).matches
}

function statusPillMeta(status: AssistantStatus): {
  label: string
  className: string
} {
  switch (status) {
    case 'answered':
      return {
        label: 'Đã xác minh',
        className: 'bg-status-success-bg text-status-success-fg',
      }
    case 'needs_review':
      return {
        label: 'Cần xem xét',
        className: 'bg-status-warning-bg text-status-warning-fg',
      }
    case 'needs_clarification':
      return {
        label: 'Cần làm rõ',
        className: 'bg-status-info-bg text-status-info-fg',
      }
    case 'investigating':
      return {
        label: 'Đang điều tra',
        className: 'bg-status-info-bg text-status-info-fg',
      }
    case 'denied':
      return {
        label: 'Bị chặn quyền',
        className: 'bg-status-danger-bg text-status-danger-fg',
      }
  }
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
  merchant,
  screenId,
  activeOrderId,
  onExecuteUiAction,
  onResetNotice,
  onOpenConsent,
}: AssistantPanelProps) {
  const assistantService = useAssistantService()
  const revenueRepo = useRevenueRepository()
  const consentStorage = useConsentStorage()
  const inputId = useId()

  const [trackedMerchantId, setTrackedMerchantId] = useState<string>(
    merchant.merchant_id,
  )
  const [threadId, setThreadId] = useState<string>(createThreadId)
  const [entries, setEntries] = useState<ChatEntry[]>([])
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

  if (trackedMerchantId !== merchant.merchant_id) {
    setTrackedMerchantId(merchant.merchant_id)
    setConsentLoadedFor(null)
    setConsentLoadFailed(false)
    setApiConsent(null)
    setLoading(false)
    setEntries([])
    setQuestion('')
    setError(null)
    setCopiedId(null)
    setThreadId(createThreadId())
  }

  const abortRef = useRef<AbortController | null>(null)
  const prevMerchantIdRef = useRef<string>(merchant.merchant_id)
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

    if (prevMerchantIdRef.current !== merchant.merchant_id) {
      prevMerchantIdRef.current = merchant.merchant_id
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
  }, [revenueRepo, merchant.merchant_id])

  useEffect(() => {
    return consentStorage.subscribe(merchant.merchant_id, () =>
      setConsentTick((n) => n + 1),
    )
  }, [consentStorage, merchant.merchant_id])

  const consentLoaded = consentLoadedFor === merchant.merchant_id
  const resolvedConsent = consentStorage.resolve(
    merchant.merchant_id,
    apiConsent,
  )
  const aiConsentAllowed = resolvedConsent.ai_explanation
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
    setThreadId(createThreadId())
    onResetNotice?.()
  }

  if (!open) return null

  const quickPrompts: { label: string; prompt: string; reinvestigate?: boolean }[] =
    activeOrderId
      ? [
          {
            label: `Giải thích ${activeOrderId}`,
            prompt: `Vì sao đơn ${activeOrderId} bị lệch tiền?`,
          },
          {
            label: 'Kiểm tra lại (System 2)',
            prompt: `Kiểm tra lại giúp anh đơn ${activeOrderId} xem chứng từ và phí có khớp không?`,
            reinvestigate: true,
          },
          {
            label: 'Điền sẵn nháp xử lý',
            prompt: `Điền sẵn bản nháp xử lý cho đơn ${activeOrderId}`,
          },
        ]
      : [
          {
            label: 'Giao dịch bất thường',
            prompt: 'Có bao nhiêu giao dịch bất thường?',
          },
          {
            label: 'Đơn rủi ro cao (P1)',
            prompt: 'Lọc các đơn rủi ro cao P1 giúp anh',
          },
          {
            label: 'Hồ sơ tháng 11',
            prompt: 'Từ 01/11 đến 30/11/2026 có bao nhiêu hồ sơ mới và đã giải quyết?',
          },
          {
            label: 'Tư vấn kênh VPBank',
            prompt: 'Đề xuất kênh thu và biểu phí VPBank 01/08/2026 cho cửa hàng này',
          },
        ]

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

    const userEntry: ChatEntry = {
      id: `u-${Date.now().toString(36)}`,
      role: 'user',
      text: trimmed,
      merchantId: turnMerchantId,
      orderId: turnOrderId,
    }
    const history: AssistantTurn[] = entries
      .filter((item) => item.merchantId === turnMerchantId)
      .slice(-6)
      .map((item) => ({
        role: item.role,
        content: item.text,
        merchant_id: item.merchantId,
        order_id: item.orderId,
      }))

    setEntries((prev) => [...prev, userEntry])
    setQuestion('')
    setLoading(true)
    setError(null)

    try {
      const response = await assistantService.query(
        {
          thread_id: threadId,
          question: trimmed,
          page_context: {
            screen_id: screenId,
            merchant_id: turnMerchantId,
            order_id: turnOrderId,
            as_of_date: '2026-12-02',
            mode: 'standard',
          },
          consent_ai_granted: resolvedConsent.ai_explanation,
          consent_vpbank_granted: resolvedConsent.vpbank_sharing,
          consent_status:
            apiConsent?.status === 'REVOKED' ? 'REVOKED' : 'GRANTED',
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

      setEntries((prev) => [
        ...prev,
        {
          id: `a-${Date.now().toString(36)}`,
          role: 'assistant',
          text: safeResponse.answer,
          merchantId: turnMerchantId,
          orderId: responseOrderId,
          response: safeResponse,
        },
      ])

      if (autoNavigate) {
        const autoAction =
          safeActions.find(
            (a) =>
              !a.requires_confirm &&
              (a.type === 'open_order' ||
                (a.type === 'apply_filter' &&
                  Object.keys(parseOrderFilterAction(a.params)).length > 0)),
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
      setError(
        err instanceof Error
          ? err.message
          : 'Không thể nhận phản hồi từ Trợ lý AI lúc này.',
      )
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
        aria-label="Trợ lý AI hiểu ngữ cảnh DOSANA"
        className="fixed inset-y-2.5 right-2.5 z-50 flex w-[calc(100vw-1.25rem)] max-w-[400px] flex-col overflow-hidden rounded-[22px] border border-surface-border bg-card shadow-xl print:hidden xl:static xl:inset-auto xl:z-auto xl:h-full xl:w-[380px] xl:max-w-none xl:shrink-0 xl:shadow-sm"
      >
        {/* Header */}
        <div className="flex shrink-0 items-start justify-between gap-2 border-b border-surface-border-subtle bg-surface-tint px-4 py-3">
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span
                aria-hidden="true"
                className="relative inline-flex size-7 shrink-0 items-center justify-center rounded-lg bg-status-success-bg text-status-success-fg"
              >
                <Sparkles className="size-4" strokeWidth={2} />
                <span className="absolute -top-0.5 -right-0.5 size-2 rounded-full bg-brand-accent-red ring-2 ring-surface-tint" />
              </span>
              <h2 className="text-[15px] font-semibold text-ink">
                Hỏi AI DOSANA
              </h2>
              <Badge
                variant="outline"
                className="border-surface-border bg-card text-[10.5px] font-semibold text-brand-dark"
              >
                {assistantService.isLiveMode() ? 'Live V2' : 'Mock V2'}
              </Badge>
            </div>
            <p className="mt-1 truncate text-[11.5px] text-ink-muted tabular-nums">
              Ngữ cảnh:{' '}
              <span className="font-mono font-medium text-ink">
                {merchant.merchant_id}
              </span>{' '}
              · {screenLabel(screenId)}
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

          <div className="flex shrink-0 items-center gap-1.5">
            <button
              type="button"
              onClick={handleNewChat}
              title="Đoạn chat mới"
              aria-label="Bắt đầu đoạn chat mới"
              className="inline-flex h-8 shrink-0 items-center gap-1 rounded-full border border-surface-border bg-card px-2.5 text-[11.5px] font-medium text-ink-secondary transition-colors hover:bg-surface-hover hover:text-ink"
            >
              <RotateCcw className="size-3.5" aria-hidden="true" />
              <span>Chat mới</span>
            </button>
            <button
              type="button"
              onClick={onClose}
              aria-label="Đóng bảng Hỏi AI"
              className="inline-flex size-8 shrink-0 items-center justify-center rounded-full border border-surface-border bg-card text-ink-secondary transition-colors hover:bg-surface-hover hover:text-ink"
            >
              <X className="size-4" aria-hidden="true" />
            </button>
          </div>
        </div>

        {/* Auto UI Action toggle bar */}
        <div className="flex shrink-0 items-center justify-between gap-2 border-b border-surface-border-subtle bg-surface-subtle px-4 py-2 text-[11.5px] text-ink-secondary">
          <label className="flex cursor-pointer items-center gap-2">
            <input
              type="checkbox"
              checked={autoNavigate}
              onChange={(e) => setAutoNavigate(e.target.checked)}
              className="size-3.5 accent-brand"
            />
            <span>Tự điều hướng / lọc trang khi AI gợi ý</span>
          </label>
          <span className="font-mono text-[10.5px] text-ink-muted tabular-nums">
            02/12/2026
          </span>
        </div>

        {/* Consent Loading / Gate Notice */}
        {!consentLoaded && (
          <div
            role="status"
            aria-live="polite"
            className="shrink-0 border-b border-surface-border-subtle bg-surface-subtle px-4 py-2 text-xs text-ink-muted"
          >
            Đang đồng bộ trạng thái đồng ý AI cho {merchant.merchant_id}...
          </div>
        )}
        {consentLoaded && consentLoadFailed && (
          <div
            role="alert"
            className="shrink-0 border-b border-surface-border-subtle bg-status-danger-bg px-4 py-2.5 text-xs font-medium text-status-danger-fg"
          >
            Không thể xác minh trạng thái đồng ý AI từ máy chủ — tạm khóa gửi
            câu hỏi để đảm bảo an toàn.
          </div>
        )}
        {consentLoaded && !consentLoadFailed && !aiConsentAllowed && (
          <div className="shrink-0 border-b border-surface-border-subtle bg-status-warning-bg px-4 py-2.5">
            <div className="flex items-center justify-between gap-2 text-xs text-status-warning-fg">
              <span className="flex items-center gap-1.5 font-medium">
                <Lock className="size-3.5 shrink-0" aria-hidden="true" />
                Cần bật đồng ý AI để trò chuyện.
              </span>
              <Button
                type="button"
                size="xs"
                variant="outline"
                onClick={onOpenConsent}
              >
                Mở Đồng ý
              </Button>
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
              <p className="text-[13px] leading-relaxed text-ink">
                Mình đang theo dõi trang{' '}
                <strong className="font-semibold text-brand-dark">
                  {screenLabel(screenId)}
                </strong>{' '}
                của <strong className="font-semibold">{merchant.trade_name}</strong>
                . Bạn có thể hỏi số liệu xuyên màn hình, yêu cầu{' '}
                <strong className="font-semibold">System 2 kiểm tra lại</strong>{' '}
                bằng sandbox, hoặc nhờ mình mở đơn &amp; điền sẵn bản nháp.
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
                    className="rounded-full border border-surface-border bg-surface-subtle px-2.5 py-1 text-[11.5px] font-medium text-ink transition-colors hover:bg-surface-hover hover:text-brand-dark disabled:cursor-not-allowed disabled:opacity-50"
                  >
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
                <div className="max-w-[85%] rounded-2xl rounded-br-sm bg-brand px-3.5 py-2 text-[13px] leading-relaxed text-white">
                  {entry.text}
                </div>
              </div>
            )
          }

          const res = entry.response
          const pill = res ? statusPillMeta(res.status) : null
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
                    className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10.5px] font-semibold ${pill.className}`}
                  >
                    {res.status === 'answered' ? (
                      <CheckCircle2 className="size-3" aria-hidden="true" />
                    ) : (
                      <AlertTriangle className="size-3" aria-hidden="true" />
                    )}
                    {pill.label}
                  </span>
                  <span className="font-mono text-[10.5px] text-ink-muted tabular-nums">
                    {res.model} · {res.telemetry.elapsed_ms}ms
                  </span>
                </div>
              )}

              <p className="text-[13px] leading-relaxed text-ink">
                {entry.text}
              </p>

              {/* Evidence IDs */}
              {res && res.evidence_refs.length > 0 && (
                <div className="flex flex-wrap items-center gap-1">
                  <span className="text-[11px] font-medium text-ink-muted">
                    Chứng từ:
                  </span>
                  {res.evidence_refs.slice(0, 6).map((eid) => (
                    <span
                      key={eid}
                      className="rounded-md bg-surface-subtle px-1.5 py-0.5 font-mono text-[10.5px] font-medium text-ink-secondary tabular-nums"
                    >
                      {eid}
                    </span>
                  ))}
                </div>
              )}

              {/* Shadow-Ledger Proofs & Multi-Agent Report */}
              {report && (
                <div className="space-y-2 rounded-xl border border-surface-border-subtle bg-surface-subtle p-2.5 text-[12px]">
                  <div className="flex flex-wrap items-center justify-between gap-1">
                    <span className="font-semibold text-ink">
                      System 2 Multi-Agent ({report.consensus_ratio})
                    </span>
                    <span className="font-mono text-[10.5px] text-ink-muted tabular-nums">
                      {report.snapshot_id}
                    </span>
                  </div>

                  {report.proofs.map((proof) => (
                    <div
                      key={`${proof.snapshot_id}-${proof.metric_name}`}
                      className="space-y-1 rounded-lg border border-surface-border bg-card p-2"
                    >
                      <div className="flex items-center justify-between gap-1">
                        <span className="text-[11.5px] font-semibold text-brand-dark">
                          Shadow-Ledger Proof
                        </span>
                        {proof.verified_by_code && (
                          <span className="rounded-full bg-status-success-bg px-1.5 py-0.5 text-[10px] font-semibold text-status-success-fg">
                            Verifier OK
                          </span>
                        )}
                      </div>
                      <p className="text-[11.5px] text-ink-secondary">
                        {proof.note}
                      </p>
                      <div className="flex flex-wrap gap-2 font-mono text-[11px] text-ink tabular-nums">
                        {typeof proof.backend_value_vnd === 'number' && (
                          <span>
                            Quan sát: {formatVnd(proof.backend_value_vnd)}
                          </span>
                        )}
                        {typeof proof.recomputed_value_vnd === 'number' && (
                          <span>
                            Tái tính: {formatVnd(proof.recomputed_value_vnd)}
                          </span>
                        )}
                        {typeof proof.delta_vnd === 'number' && (
                          <span className="font-semibold text-status-warning-fg">
                            Lệch: {formatVnd(proof.delta_vnd)}
                          </span>
                        )}
                      </div>
                    </div>
                  ))}

                  {report.missing_evidence.length > 0 && (
                    <div className="rounded-lg bg-status-warning-bg px-2.5 py-1.5 text-[11.5px] text-status-warning-fg">
                      <strong className="font-semibold">Thiếu chứng từ:</strong>{' '}
                      {report.missing_evidence.join('; ')}
                    </div>
                  )}
                </div>
              )}

              {/* Read-only Draft Preview if prefill_draft */}
              {draftContent && (
                <div className="space-y-1.5 rounded-xl border border-surface-border bg-surface-subtle p-2.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[11.5px] font-semibold text-ink">
                      Bản nháp chuẩn bị sẵn (chờ bạn duyệt)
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
                          Đã chép
                        </>
                      ) : (
                        <>
                          <Copy className="size-3" aria-hidden="true" />
                          Chép
                        </>
                      )}
                    </Button>
                  </div>
                  <pre className="max-h-36 overflow-auto whitespace-pre-wrap font-mono text-[11px] leading-relaxed text-ink-secondary">
                    {draftContent}
                  </pre>
                </div>
              )}

              {/* Safe UI Actions */}
              {res && res.ui_actions.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {res.ui_actions.map((action, idx) => {
                    const Icon = actionIcon(action.type)
                    return (
                      <button
                        key={`${action.type}-${idx}`}
                        type="button"
                        onClick={() => onExecuteUiAction(action)}
                        className="inline-flex items-center gap-1.5 rounded-full border border-surface-border bg-status-success-bg/70 px-2.5 py-1 text-[11.5px] font-semibold text-brand-dark transition-colors hover:bg-status-success-bg"
                      >
                        <Icon className="size-3.5 shrink-0" aria-hidden="true" />
                        <span>{action.label}</span>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>
          )
        })}

        {loading && (
          <div
            role="status"
            className="flex items-center gap-2 rounded-xl border border-surface-border-subtle bg-card px-3.5 py-2.5 text-[12.5px] text-ink-secondary"
          >
            <LoaderCircle
              className="size-4 shrink-0 animate-spin text-brand"
              aria-hidden="true"
            />
            <span>Đang phân tích ngữ cảnh &amp; kiểm chứng bằng chứng...</span>
          </div>
        )}

        {error && (
          <Alert variant="destructive">
            <CircleAlert aria-hidden="true" />
            <AlertDescription className="text-xs">{error}</AlertDescription>
          </Alert>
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
            Nhập câu hỏi cho Trợ lý AI DOSANA
          </label>
          <input
            ref={inputRef}
            id={inputId}
            type="text"
            value={question}
            disabled={!canSend || loading}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Hỏi về đơn bất thường, mã đơn, thống kê kỳ..."
            className="h-9 min-w-0 flex-1 rounded-full border border-surface-border bg-surface-subtle px-3.5 text-[13px] text-ink placeholder:text-ink-muted focus-visible:border-brand focus-visible:ring-2 focus-visible:ring-brand/25 focus-visible:outline-none disabled:opacity-50"
          />
          <Button
            type="submit"
            size="sm"
            disabled={!canSend || loading || !question.trim()}
            aria-label="Gửi câu hỏi"
            className="h-9 rounded-full bg-brand px-3.5 text-white hover:bg-brand-dark"
          >
            <Send className="size-3.5" aria-hidden="true" />
          </Button>
        </form>
        <AiBanner />
      </div>
    </aside>
    </>
  )
}
