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
import {
  ApiError,
  getConsent,
  type MerchantConsent,
  type OrderDetail,
} from '../apiClient.ts'
import { consentStorageKey, resolveConsent } from '../consent.ts'
import {
  IN_TRANSIT_LOCK_REASON,
  explainOrder,
  generateOrderDraft,
  getDraftOptions,
  type DraftType,
  type OrderExplanation,
} from '../aiMock.ts'
import { AiBanner } from './AiBanner.tsx'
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
  onOpenConsent?: () => void
}

function isAbortError(err: unknown): boolean {
  return err instanceof DOMException && err.name === 'AbortError'
}

export function AiAssist({ order, onOpenConsent }: AiAssistProps) {
  const idPrefix = useId()
  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
  const [consentLoaded, setConsentLoaded] = useState<boolean>(false)
  const [consentLoadFailed, setConsentLoadFailed] = useState<boolean>(false)
  const [, setConsentTick] = useState<number>(0)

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

    getConsent(order.merchant_id, controller.signal)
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
  }, [order.merchant_id])

  useEffect(() => {
    const key = consentStorageKey(order.merchant_id)
    const onStorage = (event: StorageEvent) => {
      if (event.key !== null && event.key !== key) return
      setConsentTick((n) => n + 1)
    }
    window.addEventListener('storage', onStorage)
    return () => window.removeEventListener('storage', onStorage)
  }, [order.merchant_id])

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
    resolveConsent(order.merchant_id, apiConsent).ai_explanation
  const isInTransit = order.root_cause_code === 'IN_TRANSIT'
  const draftOptions = getDraftOptions(order)
  const disabledOptions = draftOptions.filter((option) => !option.enabled)
  const activeDraftOption = draftOptions.find(
    (option) => option.type === selectedDraftType,
  )

  const inTransitNoticeId = `${idPrefix}-in-transit-notice`
  const disabledReasonsId = `${idPrefix}-disabled-reasons`
  const draftTextareaId = `${idPrefix}-draft-textarea`

  const handleExplain = () => {
    if (!aiConsentAllowed) return
    explainAbortRef.current?.abort()
    const controller = new AbortController()
    explainAbortRef.current = controller

    setExplainLoading(true)
    setExplainError(null)

    explainOrder(order, controller.signal)
      .then((result) => {
        if (controller.signal.aborted) return
        setExplanation(result)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted || isAbortError(err)) return
        setExplainError(
          err instanceof Error
            ? err.message
            : 'Không thể tạo giải thích AI lúc này.',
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

    generateOrderDraft(order, draftType, controller.signal)
      .then((content) => {
        if (controller.signal.aborted) return
        setDraftText(content)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted || isAbortError(err)) return
        setDraftText(null)
        setDraftError(
          err instanceof Error
            ? err.message
            : 'Không thể soạn bản nháp lúc này.',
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
      setCopyError(
        'Trình duyệt không cho phép sao chép tự động. Vui lòng chọn nội dung trong ô nháp và nhấn Ctrl+C.',
      )
    }
  }

  return (
    <section aria-label="AI giải thích và soạn nháp">
      <Card className="rounded-[16px] shadow-[0_1px_2px_rgb(0_0_0/0.04),0_8px_24px_-12px_rgb(16_80_60/0.12)]">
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
                AI giải thích &amp; soạn nháp
              </h3>
            </CardTitle>
            <Badge
              variant="outline"
              className="border-[#cbe4d8] bg-[#f2fbf7] text-[#0a5a43]"
            >
              Mô phỏng AI — chưa nối dịch vụ AI
            </Badge>
          </div>
          <CardDescription className="text-xs text-[#6b7a74]">
            Luật đối soát cung cấp số liệu và phạm vi hành động; AI chỉ tóm tắt
            lời giải thích và tạo bản nháp để người phụ trách kiểm tra.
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
                    ? 'Đang kiểm tra trạng thái đồng ý sử dụng AI giải thích...'
                    : consentLoadFailed
                      ? 'Không thể xác minh trạng thái đồng ý từ hệ thống — AI giải thích tạm khóa.'
                      : apiConsent?.status === 'REVOKED'
                        ? 'Đồng ý dữ liệu đã bị thu hồi phía hệ thống — AI giải thích đang khóa.'
                        : 'Cần bật đồng ý "Cho phép AI tóm tắt giải thích" trong mục Hồ sơ & chứng từ trước khi chạy AI.'}
                </span>
                {onOpenConsent && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={onOpenConsent}
                    className="h-7 border-amber-400 bg-white text-xs text-amber-950 hover:bg-amber-100"
                  >
                    Mở Hồ sơ &amp; chứng từ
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
                disabled={explainLoading || !aiConsentAllowed}
                className="h-9 rounded-full bg-[#0e7a5a] px-4 text-sm font-semibold text-white hover:bg-[#0a5a43]"
              >
                {explainLoading ? (
                  <>
                    <LoaderCircle
                      className="size-4 animate-spin"
                      aria-hidden="true"
                    />
                    Đang giải thích...
                  </>
                ) : (
                  <>
                    <Sparkles className="size-4" aria-hidden="true" />
                    Giải thích đơn này
                  </>
                )}
              </Button>
              {explanation && !explainLoading && (
                <span className="text-xs text-[#6b7a74]">
                  Tổng hợp từ số liệu &amp; bằng chứng của đơn {order.order_id}
                </span>
              )}
            </div>

            <div aria-live="polite" className="space-y-3">
              {explainLoading && (
                <p
                  role="status"
                  className="rounded-xl border border-[#dceae3] bg-[#f7fcfa] px-3.5 py-2.5 text-sm text-[#455650]"
                >
                  Đang tạo giải thích ngắn gọn từ dữ liệu đối soát của đơn{' '}
                  {order.order_id}...
                </p>
              )}

              {!explainLoading && explainError && (
                <Alert
                  variant="destructive"
                  className="border-destructive/40 bg-destructive/5"
                >
                  <CircleAlert aria-hidden="true" />
                  <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                    <span>
                      {explainError} Số liệu đối soát trên trang vẫn giữ nguyên.
                    </span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={handleExplain}
                    >
                      Thử lại
                    </Button>
                  </AlertDescription>
                </Alert>
              )}

              {!explainLoading && !explainError && explanation && (
                <div className="space-y-3 rounded-xl border border-[#d8ece3] bg-[#f7fcfa] p-4">
                  <ul className="space-y-2 text-sm leading-relaxed text-[#12231d]">
                    <li className="flex gap-2">
                      <span
                        className="mt-2 size-1.5 shrink-0 rounded-full bg-[#0e7a5a]"
                        aria-hidden="true"
                      />
                      <span>
                        <strong className="font-semibold">
                          Chuyện gì xảy ra:
                        </strong>{' '}
                        {explanation.whatHappened}
                      </span>
                    </li>
                    <li className="flex gap-2">
                      <span
                        className="mt-2 size-1.5 shrink-0 rounded-full bg-[#0e7a5a]"
                        aria-hidden="true"
                      />
                      <span>
                        <strong className="font-semibold">Vì sao:</strong>{' '}
                        {explanation.why}
                      </span>
                    </li>
                    <li className="flex gap-2">
                      <span
                        className="mt-2 size-1.5 shrink-0 rounded-full bg-[#0e7a5a]"
                        aria-hidden="true"
                      />
                      <span>
                        <strong className="font-semibold">Nên làm gì:</strong>{' '}
                        {explanation.nextStep}
                      </span>
                    </li>
                  </ul>
                  {!draftText && <AiBanner />}
                </div>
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
                Soạn nháp xử lý
              </h4>
              <span className="text-xs text-[#6b7a74]">
                Không tự gửi — phê duyệt tại cột Đề xuất xử lý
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
                  {IN_TRANSIT_LOCK_REASON}
                </AlertDescription>
              </Alert>
            )}

            <div
              role="group"
              aria-label="Chọn loại bản nháp"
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
                    {option.label}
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
                      {option.label}:
                    </strong>{' '}
                    {option.disabledReason}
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
                    Đang tạo {activeDraftOption?.label.toLowerCase() ?? 'bản nháp'}{' '}
                    từ dữ liệu đơn {order.order_id}...
                  </span>
                </p>
              )}

              {!draftLoading && draftError && selectedDraftType && (
                <Alert
                  variant="destructive"
                  className="border-destructive/40 bg-destructive/5"
                >
                  <CircleAlert aria-hidden="true" />
                  <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                    <span>
                      {draftError} Số liệu đối soát trên trang vẫn giữ nguyên.
                    </span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleGenerateDraft(selectedDraftType)}
                    >
                      Thử lại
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
                      {activeDraftOption?.label ?? 'Nội dung bản nháp'} (chỉ đọc)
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
                          Đã sao chép
                        </>
                      ) : (
                        <>
                          <Copy className="size-3.5" aria-hidden="true" />
                          Sao chép
                        </>
                      )}
                    </Button>
                  </div>

                  {copyError && (
                    <p
                      role="alert"
                      className="text-xs font-medium text-destructive"
                    >
                      {copyError}
                    </p>
                  )}

                  <textarea
                    id={draftTextareaId}
                    readOnly
                    rows={10}
                    value={draftText}
                    className="w-full resize-y rounded-xl border border-[#d6e4dd] bg-[#f9fcfa] p-3 font-mono text-xs leading-relaxed text-[#12231d] focus-visible:border-[#0e7a5a] focus-visible:ring-3 focus-visible:ring-[#0e7a5a]/25 focus-visible:outline-none"
                  />

                  <AiBanner />
                </div>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
    </section>
  )
}
