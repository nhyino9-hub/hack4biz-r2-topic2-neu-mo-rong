import { useEffect, useState } from 'react'
import {
  AlertTriangle,
  ChevronDown,
  CircleAlert,
  Compass,
  Landmark,
  TrendingUp,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import {
  ADVISORY_CRITERION_ORDER,
  criterionLabel,
  formatAdvisoryHeadline,
  formatCurrentFee,
  formatFeeChangeNote,
  formatFlowReason,
  formatTerminalRuleNote,
  formatVpbankAlternative,
  methodDisplayName,
  providerDisplayName,
  sortAdvisoryFlows,
  verdictLabel,
} from '@/domain/channelAdvisory'
import { formatVnd } from '@/domain/rootCauses'
import type {
  ActorRole,
  ChannelAdvisoryVerdict,
  Locale,
  Merchant,
  MerchantChannelAdvisory,
} from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { ChannelTag } from '@/components/ui/channel-badge'

const FALLBACK_ERROR = 'Không thể tải đề xuất kênh thu tiền.'

const COPY = {
  vi: {
    sectionAria: 'Đề xuất kênh thu tiền',
    title: 'Đề xuất kênh thu tiền',
    flowsBadge: (n: number) => `${n} luồng phi tiền mặt`,
    loading: (merchantId: string) =>
      `Đang chấm điểm các kênh thu tiền của ${merchantId}...`,
    empty: 'Chưa có luồng thanh toán phi tiền mặt để chấm điểm.',
    errorFallback: FALLBACK_ERROR,
    retry: 'Thử lại',
    ordersMeta: (orders: number, gross: string) => `${orders} đơn · ${gross}`,
    feeNowLabel: 'Phí hiện tại:',
    vpbankLabel: 'Phương án VPBank:',
    vpbankFeeLabel: 'Biểu phí:',
    vpbankSlaLabel: 'SLA:',
    breakdownSummary: (missingCount: number) =>
      missingCount > 0
        ? `Xem 7 tiêu chí chấm điểm (${missingCount} thiếu bằng chứng)`
        : 'Xem 7 tiêu chí chấm điểm',
    missingEvidence: 'Chưa đủ bằng chứng',
    footer:
      'Biểu phí VPBank hiệu lực 01/08/2026, chưa gồm VAT. Chỉ mang tính đề xuất: quyết định thuộc về bạn.',
  },
  en: {
    sectionAria: 'Payment channel advisory',
    title: 'Payment channel advisory',
    flowsBadge: (n: number) =>
      `${n} non-cash ${n === 1 ? 'flow' : 'flows'}`,
    loading: (merchantId: string) =>
      `Scoring payment channels for ${merchantId}...`,
    empty: 'No non-cash payment flows available to score yet.',
    errorFallback: 'Unable to load payment channel advisory.',
    retry: 'Retry',
    ordersMeta: (orders: number, gross: string) =>
      `${orders} ${orders === 1 ? 'order' : 'orders'} · ${gross}`,
    feeNowLabel: 'Fee now:',
    vpbankLabel: 'VPBank option:',
    vpbankFeeLabel: 'Published fee:',
    vpbankSlaLabel: 'SLA:',
    breakdownSummary: (missingCount: number) =>
      missingCount > 0
        ? `7-criteria breakdown (${missingCount} missing)`
        : '7-criteria breakdown',
    missingEvidence: 'Missing evidence',
    footer:
      'VPBank fee schedule effective 01/08/2026, excl. VAT. Advisory only: you decide.',
  },
} as const

function verdictBadgeClass(verdict: ChannelAdvisoryVerdict): string {
  switch (verdict) {
    case 'switch_provider':
      return 'border-status-warning-fg/25 bg-status-warning-bg text-status-warning-fg'
    case 'add_channel':
      return 'border-status-info-fg/25 bg-status-info-bg text-status-info-fg'
    case 'drop_channel':
      return 'border-status-danger-fg/25 bg-status-danger-bg text-status-danger-fg'
    case 'keep':
      return 'border-status-success-fg/25 bg-status-success-bg text-status-success-fg'
  }
}

export interface ChannelAdvisoryProps {
  merchant: Merchant
  actorRole?: ActorRole
  locale?: Locale
  rmConsentBlocked?: boolean
}

export function ChannelAdvisory({
  merchant,
  actorRole = 'merchant_owner',
  locale = 'vi',
  rmConsentBlocked = false,
}: ChannelAdvisoryProps) {
  const revenueRepo = useRevenueRepository()
  const c = COPY[locale]
  const isRm = actorRole === 'rm_vpbank'

  const [data, setData] = useState<MerchantChannelAdvisory | null>(null)
  const [loading, setLoading] = useState<boolean>(!rmConsentBlocked)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  useEffect(() => {
    if (rmConsentBlocked) {
      return
    }
    const controller = new AbortController()

    revenueRepo
      .getChannelAdvisory(merchant.merchant_id, controller.signal)
      .then((result) => {
        if (controller.signal.aborted) return
        setData(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setData(null)
        if (err instanceof ApiError && err.status === 404) {
          setNotFound(true)
          setError(null)
          return
        }
        if (isRm && err instanceof ApiError && err.status === 403) {
          setNotFound(false)
          setError(null)
          return
        }
        setNotFound(false)
        setError(err instanceof Error ? err.message : FALLBACK_ERROR)
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, isRm, rmConsentBlocked, retryCount])

  if (rmConsentBlocked) {
    return null
  }

  const orderedFlows = data ? sortAdvisoryFlows(data.flows) : []
  const renderedError =
    error === null
      ? null
      : error === FALLBACK_ERROR
        ? c.errorFallback
        : errorText(error, locale)

  const handleRetry = () => {
    setLoading(true)
    setNotFound(false)
    setError(null)
    setRetryCount((n) => n + 1)
  }

  return (
    <section aria-label={c.sectionAria}>
      <Card className="dosana-card border-surface-border bg-card print:border-border print:shadow-none">
        <CardHeader className="gap-1 border-b border-surface-border-subtle pb-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="flex items-center gap-2 text-ink">
              <span
                className="inline-flex size-7 shrink-0 items-center justify-center rounded-lg bg-status-success-bg text-status-success-fg"
                aria-hidden="true"
              >
                <Compass className="size-4" strokeWidth={2} />
              </span>
              <h3 className="text-[1rem] font-semibold tracking-tight text-ink">
                {c.title}
              </h3>
            </CardTitle>
            {!loading && !error && data && orderedFlows.length > 0 && (
              <Badge
                variant="outline"
                className="border-surface-border bg-surface-subtle text-xs font-semibold text-ink-secondary tabular-nums"
              >
                {c.flowsBadge(orderedFlows.length)}
              </Badge>
            )}
          </div>
          {!loading && !error && data && (
            <p className="text-sm font-medium text-ink-secondary">
              {formatAdvisoryHeadline(data, locale)}
            </p>
          )}
        </CardHeader>

        <CardContent className="pt-3.5">
          {loading && (
            <p
              role="status"
              aria-live="polite"
              className="py-2 text-sm text-ink-muted"
            >
              {c.loading(merchant.merchant_id)}
            </p>
          )}

          {!loading && renderedError && (
            <Alert
              variant="destructive"
              className="border-destructive/40 bg-destructive/5"
            >
              <CircleAlert aria-hidden="true" />
              <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                <span>{renderedError}</span>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  className="print:hidden"
                  onClick={handleRetry}
                >
                  {c.retry}
                </Button>
              </AlertDescription>
            </Alert>
          )}

          {!loading && !renderedError && (notFound || !data || orderedFlows.length === 0) && (
            <p role="status" className="py-2 text-sm text-ink-muted">
              {c.empty}
            </p>
          )}

          {!loading && !renderedError && data && orderedFlows.length > 0 && (
            <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
              {orderedFlows.map((flow) => {
                const flowKey = `${flow.channel_code}-${flow.provider_code}-${flow.method_code}`
                const vpbank = flow.vpbank_alternative
                  ? formatVpbankAlternative(flow.vpbank_alternative, locale)
                  : null
                const feeChangeText = flow.fee_change
                  ? formatFeeChangeNote(flow.fee_change, locale)
                  : null
                const terminalWarn = flow.terminal_rule?.advise_against_rental
                  ? formatTerminalRuleNote(flow.terminal_rule, locale)
                  : null

                return (
                  <article
                    key={flowKey}
                    className="flex flex-col justify-between gap-2.5 rounded-xl border border-surface-border bg-surface-subtle/60 p-3"
                  >
                    <div className="space-y-2">
                      {/* Header: Channel + Provider + Verdict + Score */}
                      <div className="flex items-start justify-between gap-2">
                        <div className="min-w-0 space-y-1">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <ChannelTag channelCode={flow.channel_code} />
                            <span className="text-sm font-semibold text-ink">
                              {providerDisplayName(flow.provider_code, locale)}
                            </span>
                            <span className="text-xs text-ink-muted">
                              · {methodDisplayName(flow.method_code, locale)}
                            </span>
                          </div>
                          <p className="text-[0.71875rem] text-ink-muted tabular-nums">
                            {c.ordersMeta(
                              flow.orders,
                              formatVnd(flow.customer_payable_vnd),
                            )}
                          </p>
                        </div>

                        <div className="flex shrink-0 flex-col items-end gap-1">
                          <Badge
                            variant="outline"
                            className={`text-[0.6875rem] font-semibold ${verdictBadgeClass(flow.verdict)}`}
                          >
                            {verdictLabel(flow.verdict, locale)}
                          </Badge>
                          <span className="text-xs font-bold text-ink tabular-nums">
                            {flow.score !== null ? `${flow.score}/100` : '—/100'}
                          </span>
                        </div>
                      </div>

                      {/* One-sentence reason */}
                      <p className="text-xs leading-relaxed text-ink-secondary">
                        {formatFlowReason(flow, locale)}
                      </p>

                      {/* Fee now + optional fee change note */}
                      <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs">
                        <span className="text-ink-muted">{c.feeNowLabel}</span>
                        <span className="font-semibold text-ink tabular-nums">
                          {formatCurrentFee(flow, locale)}
                        </span>
                      </div>

                      {feeChangeText && (
                        <div className="flex items-start gap-1.5 rounded-lg border border-status-warning-fg/25 bg-status-warning-bg px-2.5 py-1.5 text-[0.71875rem] font-semibold text-status-warning-fg tabular-nums">
                          <TrendingUp
                            className="mt-0.5 size-3.5 shrink-0"
                            aria-hidden="true"
                          />
                          <span>{feeChangeText}</span>
                        </div>
                      )}

                      {terminalWarn && (
                        <div className="flex items-start gap-1.5 rounded-lg border border-status-warning-fg/25 bg-status-warning-bg px-2.5 py-1.5 text-[0.71875rem] font-medium text-status-warning-fg tabular-nums">
                          <AlertTriangle
                            className="mt-0.5 size-3.5 shrink-0"
                            aria-hidden="true"
                          />
                          <span>{terminalWarn}</span>
                        </div>
                      )}

                      {/* VPBank alternative */}
                      {vpbank && (
                        <div className="space-y-1 rounded-lg border border-surface-border bg-surface-tint p-2.5 text-[0.71875rem]">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <Landmark
                              className="size-3.5 shrink-0 text-brand"
                              aria-hidden="true"
                            />
                            <span className="font-semibold text-ink-muted">
                              {c.vpbankLabel}
                            </span>
                            <span className="rounded-full bg-brand px-2 py-0.5 text-[0.65625rem] font-semibold text-white">
                              {vpbank.serviceLabel}
                            </span>
                          </div>
                          <p className="text-ink tabular-nums">
                            <span className="text-ink-muted">
                              {c.vpbankFeeLabel}{' '}
                            </span>
                            <span className="font-medium">
                              {vpbank.publishedFeeText}
                            </span>
                            <span className="text-ink-muted">
                              {' · '}
                              {c.vpbankSlaLabel} {vpbank.settlementSlaText}
                            </span>
                          </p>
                          <p
                            className={
                              vpbank.costsMore
                                ? 'font-semibold text-status-warning-fg'
                                : 'text-ink-secondary'
                            }
                          >
                            {vpbank.comparisonText}
                          </p>
                          <p className="text-ink-muted">
                            {vpbank.betterChoiceText}
                          </p>
                        </div>
                      )}
                    </div>

                    {/* Compact expandable 7-criteria breakdown */}
                    <details className="rounded-lg border border-surface-border-subtle bg-card px-2.5 py-1.5 text-xs">
                      <summary className="flex cursor-pointer list-none items-center justify-between gap-2 font-medium text-ink-secondary hover:text-ink">
                        <span>
                          {c.breakdownSummary(flow.missing_criteria.length)}
                        </span>
                        <ChevronDown
                          className="size-3.5 shrink-0 text-ink-muted"
                          aria-hidden="true"
                        />
                      </summary>
                      <dl className="mt-2 space-y-1 border-t border-surface-border-subtle pt-2">
                        {ADVISORY_CRITERION_ORDER.map((key) => {
                          const val = flow.criteria[key]
                          const weight = data.weights[key]
                          return (
                            <div
                              key={key}
                              className="flex items-baseline justify-between gap-2 text-[0.71875rem]"
                            >
                              <dt className="text-ink-secondary">
                                {criterionLabel(key, locale)}{' '}
                                <span className="text-ink-muted tabular-nums">
                                  ({weight}%)
                                </span>
                              </dt>
                              <dd
                                className={`font-semibold tabular-nums ${
                                  val === null
                                    ? 'font-normal text-ink-muted'
                                    : 'text-ink'
                                }`}
                              >
                                {val !== null ? `${val}/100` : c.missingEvidence}
                              </dd>
                            </div>
                          )
                        })}
                      </dl>
                    </details>
                  </article>
                )
              })}
            </div>
          )}
        </CardContent>

        <CardFooter className="border-t border-surface-border-subtle bg-surface-subtle py-2">
          <p className="text-xs text-ink-muted">{c.footer}</p>
        </CardFooter>
      </Card>
    </section>
  )
}
