import { useEffect, useId, useRef, useState } from 'react'
import {
  Check,
  CircleAlert,
  Copy,
  FileText,
  LoaderCircle,
  Lock,
  Sparkles,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import {
  useAiAdvisor,
  useConsentStorage,
  useRevenueRepository,
} from '@/di/context'
import { getAiAssistBadgeMode } from '@/domain/storedTextDisplay'
import type {
  DraftOption,
  DraftType,
  Locale,
  MerchantConsent,
  OrderDetail,
  OrderExplanation,
} from '@/domain/types'
import { AiBanner } from './AiBanner.tsx'
import { MoneyFlow } from './MoneyFlow.tsx'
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

export interface AiAssistProps {
  order: OrderDetail
  locale?: Locale
  onOpenConsent?: () => void
}

const EXPLAIN_ERROR_FALLBACK = 'Không thể tạo giải thích AI lúc này.'
const DRAFT_ERROR_FALLBACK = 'Không thể soạn bản nháp lúc này.'
const COPY_ERROR_FALLBACK =
  'Trình duyệt không cho phép sao chép tự động. Vui lòng chọn nội dung trong ô nháp và nhấn Ctrl+C.'

const DRAFT_LABEL_EN: Record<DraftType, string> = {
  claim: 'Claim draft (marketplace / carrier)',
  refund: 'Customer refund draft',
  journal: 'Ledger adjustment draft',
}

const KNOWN_DISABLED_REASON_EN: Record<string, string> = {
  'Đơn đang trong hạn quyết toán — chưa được khiếu nại':
    'Order is within the settlement window — claims are locked',
  'Chỉ bật khi shop còn thiếu tiền phải thu (sai lệch mở > 0 ₫).':
    'Only enabled when the shop is owed funds (open discrepancy > 0 ₫).',
  'Chỉ bật khi shop đang giữ thừa tiền của khách (sai lệch mở < 0 ₫).':
    'Only enabled when the shop is holding customer overpayment (open discrepancy < 0 ₫).',
  'Đơn hàng này không phát sinh điều chỉnh sổ kế toán.':
    'This order does not require an accounting ledger adjustment.',
}

function draftOptionLabel(option: DraftOption, locale: Locale): string {
  return locale === 'en'
    ? (DRAFT_LABEL_EN[option.type] ?? option.label)
    : option.label
}

function draftDisabledReason(
  reason: string | null,
  locale: Locale,
): string | null {
  if (!reason || locale !== 'en') return reason
  return KNOWN_DISABLED_REASON_EN[reason] ?? reason
}

const COPY = {
  vi: {
    sectionAria: 'AI giải thích và soạn nháp',
    title: 'AI giải thích & soạn nháp',
    simBadge: 'Mô phỏng AI — chưa nối dịch vụ AI',
    liveBadge: 'Đã kết nối dịch vụ AI',
    ruleBasedBadge: 'Mẫu theo quy tắc, không dùng LLM',
    description:
      'Luật đối soát cung cấp số liệu và phạm vi hành động; AI chỉ viết lời giải thích và bản nháp để người phụ trách kiểm tra. Sơ đồ đường đi của tiền không cần AI.',
    consentChecking: 'Đang kiểm tra trạng thái đồng ý sử dụng AI giải thích...',
    consentFailed:
      'Không thể xác minh trạng thái đồng ý từ hệ thống — AI giải thích tạm khóa.',
    consentRevoked:
      'Đồng ý dữ liệu đã bị thu hồi phía hệ thống — AI giải thích đang khóa.',
    consentNeeded:
      'Cần bật đồng ý "Cho phép AI tóm tắt giải thích" trong mục Hồ sơ & chứng từ trước khi chạy AI.',
    openConsentBtn: 'Mở Hồ sơ & chứng từ',
    explaining: 'Đang giải thích...',
    explainBtn: 'Giải thích đơn này',
    explainedCaption: (orderId: string) =>
      `Tổng hợp từ số liệu & bằng chứng của đơn ${orderId}`,
    explainLoading: (orderId: string) =>
      `Đang tạo giải thích ngắn gọn từ dữ liệu đối soát của đơn ${orderId}...`,
    explainError: EXPLAIN_ERROR_FALLBACK,
    readWrittenExplanation: 'Đọc giải thích bằng chữ',
    figuresUnchanged: 'Số liệu đối soát trên trang vẫn giữ nguyên.',
    retry: 'Thử lại',
    whatHappened: 'Chuyện gì xảy ra:',
    why: 'Vì sao:',
    nextStep: 'Nên làm gì:',
    draftSectionTitle: 'Soạn nháp xử lý',
    draftSectionHint: 'Không tự gửi — phê duyệt tại cột Đề xuất xử lý',
    draftGroupAria: 'Chọn loại bản nháp',
    draftLoading: (label: string, orderId: string) =>
      `Đang tạo ${label} từ dữ liệu đơn ${orderId}...`,
    draftFallbackName: 'bản nháp',
    draftError: DRAFT_ERROR_FALLBACK,
    draftTextareaLabel: (label: string) => `${label} (chỉ đọc)`,
    draftDefaultTitle: 'Nội dung bản nháp',
    copied: 'Đã sao chép',
    copy: 'Sao chép',
    copyError: COPY_ERROR_FALLBACK,
  },
  en: {
    sectionAria: 'AI explanation and draft',
    title: 'AI explanation & draft',
    simBadge: 'AI simulation — AI service not connected',
    liveBadge: 'AI service connected',
    ruleBasedBadge: 'Rule-based template, no LLM',
    description:
      'Reconciliation rules provide the figures and allowed actions; AI only writes the explanation and drafts for review. The money diagram does not need AI.',
    consentChecking: 'Checking AI explanation consent status...',
    consentFailed:
      'Unable to verify consent status from the server — AI explanation is locked.',
    consentRevoked:
      'Data consent was revoked on the server — AI explanation is locked.',
    consentNeeded:
      'Enable "Allow AI to read reconciled metrics for explanations (ai_explanation)" in Consent & Privacy before running AI.',
    openConsentBtn: 'Open Consent & Privacy',
    explaining: 'Explaining...',
    explainBtn: 'Explain this order',
    explainedCaption: (orderId: string) =>
      `Summarized from figures & evidence for order ${orderId}`,
    explainLoading: (orderId: string) =>
      `Generating a brief explanation from reconciliation data for order ${orderId}...`,
    explainError: 'Unable to generate an AI explanation right now.',
    readWrittenExplanation: 'Read the written explanation',
    figuresUnchanged: 'Reconciliation figures on this page remain unchanged.',
    retry: 'Retry',
    whatHappened: 'What happened:',
    why: 'Why:',
    nextStep: 'Recommended next step:',
    draftSectionTitle: 'Draft action message',
    draftSectionHint:
      'Never sent automatically — approve in the Recommended action panel',
    draftGroupAria: 'Choose draft type',
    draftLoading: (label: string, orderId: string) =>
      `Generating ${label} from data for order ${orderId}...`,
    draftFallbackName: 'draft',
    draftError: 'Unable to generate a draft right now.',
    draftTextareaLabel: (label: string) => `${label} (read-only)`,
    draftDefaultTitle: 'Draft content',
    copied: 'Copied',
    copy: 'Copy',
    copyError:
      'Your browser blocked automatic copying. Please select the draft text and press Ctrl+C.',
  },
} as const

function isAbortError(err: unknown): boolean {
  return err instanceof DOMException && err.name === 'AbortError'
}

export function AiAssist({
  order,
  locale = 'vi',
  onOpenConsent,
}: AiAssistProps) {
  const revenueRepo = useRevenueRepository()
  const aiAdvisor = useAiAdvisor()
  const consentStorage = useConsentStorage()
  const c = COPY[locale]
  const idPrefix = useId()
  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
  const [consentLoaded, setConsentLoaded] = useState<boolean>(false)
  const [consentLoadFailed, setConsentLoadFailed] = useState<boolean>(false)
  const [, setConsentTick] = useState<number>(0)

  const [showFlow, setShowFlow] = useState<boolean>(false)
  const [explanation, setExplanation] = useState<OrderExplanation | null>(null)
  const [explainLoading, setExplainLoading] = useState<boolean>(false)
  const [explainError, setExplainError] = useState<string | null>(null)

  const [selectedDraftType, setSelectedDraftType] = useState<DraftType | null>(
    null,
  )
  const [draftText, setDraftText] = useState<string | null>(null)
  const [draftLoading, setDraftLoading] = useState<boolean>(false)
  const [draftError, setDraftError] = useState<string | null>(null)

  const [copied, setCopied] = useState<boolean>(false)
  const [copyError, setCopyError] = useState<string | null>(null)

  const explainAbortRef = useRef<AbortController | null>(null)
  const draftAbortRef = useRef<AbortController | null>(null)
  const copyTimerRef = useRef<number | null>(null)

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getConsent(order.merchant_id, controller.signal)
      .then((data) => {
        if (controller.signal.aborted) return
        setApiConsent(data)
        setConsentLoadFailed(false)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setApiConsent(null)
        if (err instanceof ApiError && err.status === 404) {
          setConsentLoadFailed(false)
        } else {
          setConsentLoadFailed(true)
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setConsentLoaded(true)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, order.merchant_id])

  useEffect(() => {
    return consentStorage.subscribe(order.merchant_id, () =>
      setConsentTick((n) => n + 1),
    )
  }, [consentStorage, order.merchant_id])

  useEffect(() => {
    return () => {
      explainAbortRef.current?.abort()
      draftAbortRef.current?.abort()
      if (copyTimerRef.current !== null) {
        window.clearTimeout(copyTimerRef.current)
      }
    }
  }, [])

  const aiConsentAllowed =
    consentLoaded &&
    !consentLoadFailed &&
    consentStorage.resolve(order.merchant_id, apiConsent).ai_explanation
  const isInTransit = order.root_cause_code === 'IN_TRANSIT'
  const draftOptions = aiAdvisor.getDraftOptions(order)
  const disabledOptions = draftOptions.filter((option) => !option.enabled)
  const activeDraftOption = draftOptions.find(
    (option) => option.type === selectedDraftType,
  )

  const inTransitNoticeId = `${idPrefix}-in-transit-notice`
  const disabledReasonsId = `${idPrefix}-disabled-reasons`
  const draftTextareaId = `${idPrefix}-draft-textarea`

  const handleExplain = () => {
    setShowFlow(true)
    if (!aiConsentAllowed) return
    explainAbortRef.current?.abort()
    const controller = new AbortController()
    explainAbortRef.current = controller

    setExplainLoading(true)
    setExplainError(null)

    aiAdvisor
      .explainOrder(order, controller.signal, locale)
      .then((result) => {
        if (controller.signal.aborted) return
        setExplanation(result)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted || isAbortError(err)) return
        setExplainError(
          err instanceof Error ? err.message : EXPLAIN_ERROR_FALLBACK,
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setExplainLoading(false)
        }
      })
  }

  const handleGenerateDraft = (draftType: DraftType) => {
    if (!aiConsentAllowed) return
    draftAbortRef.current?.abort()
    const controller = new AbortController()
    draftAbortRef.current = controller

    setSelectedDraftType(draftType)
    setDraftLoading(true)
    setDraftError(null)
    setCopied(false)
    setCopyError(null)

    aiAdvisor
      .generateOrderDraft(order, draftType, controller.signal, locale)
      .then((content) => {
        if (controller.signal.aborted) return
        setDraftText(content)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted || isAbortError(err)) return
        setDraftText(null)
        setDraftError(
          err instanceof Error ? err.message : DRAFT_ERROR_FALLBACK,
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setDraftLoading(false)
        }
      })
  }

  const handleCopyDraft = async () => {
    if (!draftText) return
    setCopyError(null)

    try {
      await navigator.clipboard.writeText(draftText)
      setCopied(true)
      if (copyTimerRef.current !== null) {
        window.clearTimeout(copyTimerRef.current)
      }
      copyTimerRef.current = window.setTimeout(() => {
        setCopied(false)
        copyTimerRef.current = null
      }, 2500)
    } catch {
      setCopied(false)
      setCopyError(COPY_ERROR_FALLBACK)
    }
  }

  const displayExplainError = explainError
    ? explainError === EXPLAIN_ERROR_FALLBACK
      ? c.explainError
      : errorText(explainError, locale)
    : null

  const displayDraftError = draftError
    ? draftError === DRAFT_ERROR_FALLBACK
      ? c.draftError
      : errorText(draftError, locale)
    : null

  const displayCopyError = copyError
    ? copyError === COPY_ERROR_FALLBACK
      ? c.copyError
      : errorText(copyError, locale)
    : null

  const activeDraftLabel = activeDraftOption
    ? draftOptionLabel(activeDraftOption, locale)
    : null

  const badgeMode = getAiAssistBadgeMode(revenueRepo.isLiveMode(), explanation)
  const statusBadgeText =
    badgeMode === 'mock'
      ? c.simBadge
      : badgeMode === 'rule_based'
        ? c.ruleBasedBadge
        : c.liveBadge

  return (
    <section aria-label={c.sectionAria}>
      <Card className="rounded-[1rem] shadow-[0_1px_2px_rgb(0_0_0/0.04),0_8px_24px_-12px_rgb(16_80_60/0.12)]">
        <CardHeader className="gap-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="flex items-center gap-2 text-[#12231d]">
              <span
                className="inline-flex size-7 shrink-0 items-center justify-center rounded-lg bg-[#e3f6ee] text-[#0e7a5a]"
                aria-hidden="true"
              >
                <Sparkles className="size-4" strokeWidth={2} />
              </span>
              <h3 className="text-base font-semibold text-[#12231d]">
                {c.title}
              </h3>
            </CardTitle>
            <Badge
              variant="outline"
              className="border-[#cbe4d8] bg-[#f2fbf7] text-[#0a5a43]"
            >
              {statusBadgeText}
            </Badge>
          </div>
          <CardDescription className="text-xs text-[#6b7a74]">
            {c.description}
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-5">
          {!aiConsentAllowed && (
            <Alert
              role="status"
              className="border-amber-300 bg-amber-50 px-3.5 py-2.5 text-amber-950"
            >
              <Lock className="text-amber-800" aria-hidden="true" />
              <AlertDescription className="flex flex-wrap items-center justify-between gap-2 text-sm font-medium text-amber-950">
                <span>
                  {!consentLoaded
                    ? c.consentChecking
                    : consentLoadFailed
                      ? c.consentFailed
                      : apiConsent?.status === 'REVOKED'
                        ? c.consentRevoked
                        : c.consentNeeded}
                </span>
                {onOpenConsent && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={onOpenConsent}
                    className="h-7 border-amber-400 bg-white text-xs text-amber-950 hover:bg-amber-100"
                  >
                    {c.openConsentBtn}
                  </Button>
                )}
              </AlertDescription>
            </Alert>
          )}

          {/* Section 1: Explain Order */}
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <Button
                type="button"
                onClick={handleExplain}
                disabled={explainLoading || !consentLoaded}
                className="h-9 rounded-full bg-[#0e7a5a] px-4 text-sm font-semibold text-white hover:bg-[#0a5a43]"
              >
                {explainLoading ? (
                  <>
                    <LoaderCircle
                      className="size-4 animate-spin"
                      aria-hidden="true"
                    />
                    {c.explaining}
                  </>
                ) : (
                  <>
                    <Sparkles className="size-4" aria-hidden="true" />
                    {c.explainBtn}
                  </>
                )}
              </Button>
              {explanation && !explainLoading && (
                <span className="text-xs text-[#6b7a74]">
                  {c.explainedCaption(order.order_id)}
                </span>
              )}
            </div>

            {showFlow && <MoneyFlow order={order} locale={locale} />}

            <div aria-live="polite" className="space-y-3">
              {explainLoading && (
                <p
                  role="status"
                  className="rounded-xl border border-[#dceae3] bg-[#f7fcfa] px-3.5 py-2.5 text-sm text-[#455650]"
                >
                  {c.explainLoading(order.order_id)}
                </p>
              )}

              {!explainLoading && displayExplainError && (
                <Alert
                  variant="destructive"
                  className="border-destructive/40 bg-destructive/5"
                >
                  <CircleAlert aria-hidden="true" />
                  <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                    <span>
                      {displayExplainError} {c.figuresUnchanged}
                    </span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={handleExplain}
                    >
                      {c.retry}
                    </Button>
                  </AlertDescription>
                </Alert>
              )}

              {!explainLoading && !explainError && explanation && (
                <details className="rounded-xl border border-surface-border bg-surface-tint px-4 py-3">
                  <summary className="cursor-pointer text-sm font-semibold text-ink">
                    {c.readWrittenExplanation}
                  </summary>
                  <div className="mt-3 space-y-3 border-t border-surface-border-subtle pt-3">
                    <ul className="space-y-2 text-sm leading-relaxed text-ink">
                      <li className="flex gap-2">
                        <span
                          className="mt-2 size-1.5 shrink-0 rounded-full bg-brand"
                          aria-hidden="true"
                        />
                        <span>
                          <strong className="font-semibold">
                            {c.whatHappened}
                          </strong>{' '}
                          {explanation.whatHappened}
                        </span>
                      </li>
                      <li className="flex gap-2">
                        <span
                          className="mt-2 size-1.5 shrink-0 rounded-full bg-brand"
                          aria-hidden="true"
                        />
                        <span>
                          <strong className="font-semibold">{c.why}</strong>{' '}
                          {explanation.why}
                        </span>
                      </li>
                      <li className="flex gap-2">
                        <span
                          className="mt-2 size-1.5 shrink-0 rounded-full bg-brand"
                          aria-hidden="true"
                        />
                        <span>
                          <strong className="font-semibold">{c.nextStep}</strong>{' '}
                          {explanation.nextStep}
                        </span>
                      </li>
                    </ul>
                    {!draftText && <AiBanner locale={locale} />}
                  </div>
                </details>
              )}
            </div>
          </div>

          {/* Section 2: Segmented Draft Buttons & Read-only Draft Area */}
          <div className="space-y-3 border-t border-border pt-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h4 className="flex items-center gap-1.5 text-sm font-semibold text-[#12231d]">
                <FileText
                  className="size-4 text-[#0e7a5a]"
                  aria-hidden="true"
                />
                {c.draftSectionTitle}
              </h4>
              <span className="text-xs text-[#6b7a74]">
                {c.draftSectionHint}
              </span>
            </div>

            {isInTransit && (
              <Alert
                id={inTransitNoticeId}
                role="status"
                className="border-amber-300 bg-amber-50 px-3.5 py-2.5 text-amber-950"
              >
                <Lock className="text-amber-800" aria-hidden="true" />
                <AlertDescription className="text-sm font-medium text-amber-950">
                  {draftDisabledReason(aiAdvisor.inTransitLockReason, locale)}
                </AlertDescription>
              </Alert>
            )}

            <div
              role="group"
              aria-label={c.draftGroupAria}
              className="flex flex-wrap gap-1.5 rounded-xl bg-[#f1f5f3] p-1.5"
            >
              {draftOptions.map((option) => {
                const isSelected = selectedDraftType === option.type
                const describedBy = !option.enabled
                  ? isInTransit
                    ? inTransitNoticeId
                    : disabledReasonsId
                  : undefined

                return (
                  <button
                    key={option.type}
                    type="button"
                    disabled={!aiConsentAllowed || !option.enabled || draftLoading}
                    aria-pressed={option.enabled && aiConsentAllowed ? isSelected : undefined}
                    aria-describedby={describedBy}
                    onClick={() => handleGenerateDraft(option.type)}
                    className={`rounded-full px-3 py-1.5 text-xs font-semibold transition-colors ${
                      !aiConsentAllowed || !option.enabled
                        ? 'cursor-not-allowed bg-transparent text-[#6b7a74] opacity-60'
                        : isSelected
                          ? 'bg-[#0e7a5a] text-white shadow-xs'
                          : 'bg-white text-[#12231d] hover:bg-[#e3f6ee] hover:text-[#0a5a43]'
                    }`}
                  >
                    {draftOptionLabel(option, locale)}
                  </button>
                )
              })}
            </div>

            {!isInTransit && disabledOptions.length > 0 && (
              <div
                id={disabledReasonsId}
                className="space-y-1 rounded-lg bg-[#f6f8f7] px-3 py-2 text-xs text-[#52635c]"
              >
                {disabledOptions.map((option) => (
                  <p key={option.type}>
                    <strong className="font-semibold text-[#12231d]">
                      {draftOptionLabel(option, locale)}:
                    </strong>{' '}
                    {draftDisabledReason(option.disabledReason, locale)}
                  </p>
                ))}
              </div>
            )}

            <div aria-live="polite" className="space-y-3">
              {draftLoading && (
                <p
                  role="status"
                  className="flex items-center gap-2 rounded-xl border border-[#dceae3] bg-[#f7fcfa] px-3.5 py-2.5 text-sm text-[#455650]"
                >
                  <LoaderCircle
                    className="size-4 shrink-0 animate-spin text-[#0e7a5a]"
                    aria-hidden="true"
                  />
                  <span>
                    {c.draftLoading(
                      activeDraftLabel?.toLowerCase() ?? c.draftFallbackName,
                      order.order_id,
                    )}
                  </span>
                </p>
              )}

              {!draftLoading && displayDraftError && selectedDraftType && (
                <Alert
                  variant="destructive"
                  className="border-destructive/40 bg-destructive/5"
                >
                  <CircleAlert aria-hidden="true" />
                  <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                    <span>
                      {displayDraftError} {c.figuresUnchanged}
                    </span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleGenerateDraft(selectedDraftType)}
                    >
                      {c.retry}
                    </Button>
                  </AlertDescription>
                </Alert>
              )}

              {!draftLoading && !draftError && draftText && (
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <label
                      htmlFor={draftTextareaId}
                      className="text-xs font-semibold text-[#12231d]"
                    >
                      {c.draftTextareaLabel(
                        activeDraftLabel ?? c.draftDefaultTitle,
                      )}
                    </label>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={handleCopyDraft}
                      className="rounded-full border-[#bfe3d4] bg-[#f4fbf8] text-[#0a5a43] hover:bg-[#e5f5ee]"
                    >
                      {copied ? (
                        <>
                          <Check className="size-3.5" aria-hidden="true" />
                          {c.copied}
                        </>
                      ) : (
                        <>
                          <Copy className="size-3.5" aria-hidden="true" />
                          {c.copy}
                        </>
                      )}
                    </Button>
                  </div>

                  {displayCopyError && (
                    <p
                      role="alert"
                      className="text-xs font-medium text-destructive"
                    >
                      {displayCopyError}
                    </p>
                  )}

                  <textarea
                    id={draftTextareaId}
                    readOnly
                    rows={10}
                    value={draftText}
                    className="w-full resize-y rounded-xl border border-[#d6e4dd] bg-[#f9fcfa] p-3 font-mono text-xs leading-relaxed text-[#12231d] focus-visible:border-[#0e7a5a] focus-visible:ring-3 focus-visible:ring-[#0e7a5a]/25 focus-visible:outline-none"
                  />

                  <AiBanner locale={locale} />
                </div>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
    </section>
  )
}
