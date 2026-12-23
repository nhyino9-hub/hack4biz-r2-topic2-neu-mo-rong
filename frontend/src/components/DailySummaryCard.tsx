import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  BellRing,
  CheckCircle2,
  CircleAlert,
  Clock,
  Info,
  MessageSquare,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  TriangleAlert,
} from 'lucide-react'
import { errorText } from '@/application/errors'
import { useOperationsRepository, useRevenueRepository } from '@/di/context'
import {
  buildDailySummaryHeadline,
  getActionBrief,
} from '@/domain/actionBrief'
import { formatIsoDateToVn } from '@/domain/approval'
import { t } from '@/domain/i18n'
import { channelDisplayName } from '@/domain/overviewMetrics'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import type {
  AlertChannel,
  AlertDispatchResult,
  DailySummary,
  Locale,
  Merchant,
  OrderPriority,
  OrderSummary,
} from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ChannelBadge } from '@/components/ui/channel-badge'

export interface DailySummaryCardProps {
  merchant: Merchant
  orders: OrderSummary[]
  locale?: Locale
  onOpenOrder: (orderId: string) => void
  onOpenTasks: () => void
  onAsOfDateChange?: (asOfDate: string) => void
}

const FALLBACK_LOAD_ERROR = 'Không thể tải tóm tắt đối soát chủ động.'
const FALLBACK_ALERT_ERROR = 'Không thể gửi cảnh báo lúc này.'

const COPY = {
  vi: {
    loadError: FALLBACK_LOAD_ERROR,
    alertErrorFallback: FALLBACK_ALERT_ERROR,
    ordersUnit: (count: number) => {
      void count
      return 'đơn'
    },
    alertFailed: 'Gửi cảnh báo thất bại — vui lòng thử lại.',
    risk: {
      P1: 'Rủi ro cao',
      P2: 'Rủi ro vừa',
      P3: 'Rủi ro thấp',
    },
    nextStepPrefix: 'Nên làm:',
    exposureOverpaid: 'Thu thừa của khách',
    exposureUnderpaid: 'Chưa nhận đủ',
    exposureNeutral: 'Cần kiểm tra sổ',
    openBtn: 'Xử lý',
    openOrderAria: (orderId: string) => `Xử lý đơn ${orderId}`,
    moreOpenOrders: (count: number) =>
      `Còn ${count} đơn khác trong mục Yêu cầu xử lý`,
  },
  en: {
    loadError: 'Unable to load the proactive daily summary.',
    alertErrorFallback: 'Unable to send the alert right now.',
    ordersUnit: (count: number) => (count === 1 ? 'order' : 'orders'),
    alertFailed: 'Alert delivery failed — please retry.',
    risk: {
      P1: 'High risk',
      P2: 'Medium risk',
      P3: 'Low risk',
    },
    nextStepPrefix: 'Next step:',
    exposureOverpaid: 'Customer overpaid',
    exposureUnderpaid: 'Not fully received',
    exposureNeutral: 'Needs ledger check',
    openBtn: 'Open',
    openOrderAria: (orderId: string) => `Open order ${orderId}`,
    moreOpenOrders: (count: number) =>
      `${count} more ${count === 1 ? 'order' : 'orders'} in Action Queue`,
  },
} as const

const pctFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

function renderRiskTag(priority: OrderPriority, locale: Locale) {
  const c = COPY[locale]
  if (priority === 'P1') {
    return (
      <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-status-danger-bg px-2 py-0.5 text-[0.6875rem] font-semibold whitespace-nowrap text-status-danger-fg">
        <CircleAlert
          className="size-3 shrink-0"
          strokeWidth={2.2}
          aria-hidden="true"
        />
        <span>{c.risk.P1}</span>
      </span>
    )
  }
  if (priority === 'P2') {
    return (
      <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-status-warning-bg px-2 py-0.5 text-[0.6875rem] font-semibold whitespace-nowrap text-status-warning-fg">
        <TriangleAlert
          className="size-3 shrink-0"
          strokeWidth={2.2}
          aria-hidden="true"
        />
        <span>{c.risk.P2}</span>
      </span>
    )
  }
  return (
    <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-status-info-bg px-2 py-0.5 text-[0.6875rem] font-semibold whitespace-nowrap text-status-info-fg">
      <Info
        className="size-3 shrink-0"
        strokeWidth={2.2}
        aria-hidden="true"
      />
      <span>{c.risk.P3}</span>
    </span>
  )
}

export function DailySummaryCard({
  merchant,
  orders,
  locale = 'vi',
  onOpenOrder,
  onOpenTasks,
  onAsOfDateChange,
}: DailySummaryCardProps) {
  const c = COPY[locale]
  const opsRepo = useOperationsRepository()
  const revenueRepo = useRevenueRepository()
  const [summary, setSummary] = useState<DailySummary | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)
  const [refreshTick, setRefreshTick] = useState<number>(0)

  const [dispatchingChannel, setDispatchingChannel] =
    useState<AlertChannel | null>(null)
  const [alertResult, setAlertResult] = useState<AlertDispatchResult | null>(
    null,
  )
  const [alertError, setAlertError] = useState<string | null>(null)
  const ordersRef = useRef<OrderSummary[]>(orders)
  const onAsOfDateChangeRef = useRef(onAsOfDateChange)

  useEffect(() => {
    ordersRef.current = orders
  }, [orders])

  useEffect(() => {
    onAsOfDateChangeRef.current = onAsOfDateChange
  }, [onAsOfDateChange])

  useEffect(() => {
    const controller = new AbortController()
    opsRepo
      .getDailySummary(merchant.merchant_id, {
        refresh: refreshTick > 0,
        fallbackOrders: ordersRef.current,
        signal: controller.signal,
      })
      .then((data) => {
        if (controller.signal.aborted) return
        setSummary(data)
        setError(null)
        onAsOfDateChangeRef.current?.(data.as_of_date)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setError(err instanceof Error ? err.message : FALLBACK_LOAD_ERROR)
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [opsRepo, merchant.merchant_id, orders.length, refreshTick])

  const handleDispatchAlert = async (channel: AlertChannel) => {
    if (dispatchingChannel !== null) return
    setDispatchingChannel(channel)
    setAlertError(null)
    try {
      const res = await opsRepo.dispatchAlert(merchant.merchant_id, {
        channel,
        locale,
      })
      setAlertResult(res)
    } catch (err: unknown) {
      setAlertError(err instanceof Error ? err.message : FALLBACK_ALERT_ERROR)
    } finally {
      setDispatchingChannel(null)
    }
  }

  if (loading && !summary) {
    return (
      <section
        aria-label={t(locale, 'dailySummary.title')}
        role="status"
        aria-live="polite"
        className="dosana-card rounded-[1rem] border border-surface-border bg-card p-4 text-sm text-ink-muted"
      >
        {t(locale, 'dailySummary.title')}...
      </section>
    )
  }

  if (error && !summary) {
    return (
      <Alert variant="destructive" className="border-destructive/40 bg-card">
        <CircleAlert aria-hidden="true" />
        <AlertDescription className="flex flex-wrap items-center justify-between gap-2">
          <span>
            {error === FALLBACK_LOAD_ERROR
              ? c.loadError
              : errorText(error, locale)}
          </span>
          <Button
            type="button"
            variant="outline"
            size="xs"
            onClick={() => {
              setLoading(true)
              setRefreshTick((n) => n + 1)
            }}
          >
            {t(locale, 'shell.retry')}
          </Button>
        </AlertDescription>
      </Alert>
    )
  }

  if (!summary) return null

  const matchRateText =
    summary.match_rate === null
      ? summary.total_orders === 0
        ? t(locale, 'dailySummary.noOrders')
        : null
      : `${t(locale, 'dailySummary.matchRate')}: ${pctFormatter.format(summary.match_rate * 100)}%`

  const headline = buildDailySummaryHeadline(summary, locale)
  const topActions = summary.top_actions.slice(0, 3)
  const totalOpenCount =
    summary.p1_overpaid_count + summary.overdue_discrepancy_count
  const remainingOpenCount =
    topActions.length > 0 ? Math.max(0, totalOpenCount - topActions.length) : 0

  return (
    <section
      aria-label={t(locale, 'dailySummary.title')}
      className="dosana-card @container space-y-2.5 rounded-[1rem] border border-surface-border bg-card p-3.5"
    >
      {/* Header Row & Plain Headline */}
      <div className="space-y-1">
        <div className="flex items-start justify-between gap-2">
          <div className="flex min-w-0 flex-1 flex-wrap items-center gap-x-2 gap-y-1.5">
            <span
              aria-hidden="true"
              className="inline-flex size-7 shrink-0 items-center justify-center rounded-lg bg-status-success-bg text-status-success-fg"
            >
              <Sparkles className="size-4" strokeWidth={2} />
            </span>
            <h2 className="text-[0.9375rem] font-semibold text-ink">
              {t(locale, 'dailySummary.title')}
            </h2>
            <Badge
              variant="outline"
              className="border-surface-border bg-surface-subtle font-mono text-[0.6875rem] font-semibold text-ink tabular-nums"
            >
              {formatIsoDateToVn(summary.as_of_date)}
            </Badge>
            {matchRateText !== null && (
              <Badge
                variant="outline"
                className="border-surface-border bg-status-success-bg text-[0.6875rem] font-semibold text-status-success-fg tabular-nums"
              >
                {matchRateText}
              </Badge>
            )}
            {summary.is_simulated && (
              <Badge
                variant="outline"
                className="border-status-info-fg/30 bg-status-info-bg text-[0.6875rem] font-semibold text-status-info-fg tabular-nums"
              >
                {t(locale, 'dailySummary.badgeSimulated')} (+
                {summary.simulated_order_count})
              </Badge>
            )}
          </div>

          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            onClick={() => {
              revenueRepo.clearCache?.()
              setLoading(true)
              setRefreshTick((n) => n + 1)
            }}
            aria-label={t(locale, 'dailySummary.refresh')}
            className="shrink-0 rounded-full text-ink-muted hover:text-ink"
          >
            <RefreshCw
              className={`size-3.5 ${loading ? 'animate-spin motion-reduce:animate-none' : ''}`}
              aria-hidden="true"
            />
          </Button>
        </div>

        <p className="text-[0.8125rem] leading-snug font-medium text-ink-secondary tabular-nums">
          {headline}
        </p>
      </div>

      {/* Priority Action Briefing List */}
      {topActions.length > 0 && (
        <div className="space-y-1.5">
          <ol
            aria-label={t(locale, 'dailySummary.topActions')}
            className="divide-y divide-surface-border-subtle overflow-hidden rounded-xl border border-surface-border bg-surface-subtle/60"
          >
            {topActions.map((item) => {
              const brief = getActionBrief(item.root_cause_code, locale)
              const isOverpaid = item.open_exposure_vnd < 0
              const isUnderpaid = item.open_exposure_vnd > 0
              const exposureLabel = isOverpaid
                ? c.exposureOverpaid
                : isUnderpaid
                  ? c.exposureUnderpaid
                  : c.exposureNeutral
              const exposureColor = isOverpaid
                ? 'text-status-danger-fg'
                : isUnderpaid
                  ? 'text-status-warning-fg'
                  : 'text-ink-muted'

              return (
                <li
                  key={item.order_id}
                  className="flex flex-col gap-2 px-3 py-2 @[36rem]:flex-row @[36rem]:items-center @[36rem]:justify-between @[36rem]:gap-4"
                >
                  <div className="min-w-0 flex-1 space-y-0.5">
                    <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                      {renderRiskTag(item.priority, locale)}
                      <span className="text-[0.8125rem] font-bold text-ink">
                        {rootCauseName(item.root_cause_code, locale)}
                      </span>
                      <span className="inline-flex items-center gap-1 text-[0.6875rem] text-ink-muted tabular-nums">
                        <span className="font-mono font-medium text-ink-secondary">
                          {item.order_id}
                        </span>
                        <span aria-hidden="true">·</span>
                        <ChannelBadge channelCode={item.channel_code} />
                        <span>{channelDisplayName(item.channel_code)}</span>
                      </span>
                    </div>

                    <p className="text-[0.75rem] leading-snug text-ink-secondary">
                      <span>{brief.reason}</span>{' '}
                      <span className="mt-0.5 block @[50rem]:mt-0 @[50rem]:inline">
                        <span className="font-semibold text-ink">
                          {c.nextStepPrefix}
                        </span>{' '}
                        {brief.nextStep}
                      </span>
                    </p>
                  </div>

                  <div className="flex items-center justify-between gap-3 pt-0.5 @[36rem]:shrink-0 @[36rem]:justify-end @[36rem]:pt-0">
                    <div className="text-left @[36rem]:text-right">
                      <p className="text-[0.875rem] leading-tight font-bold whitespace-nowrap text-ink tabular-nums">
                        {formatVnd(Math.abs(item.open_exposure_vnd))}
                      </p>
                      <p
                        className={`text-[0.6875rem] font-medium whitespace-nowrap ${exposureColor}`}
                      >
                        {exposureLabel}
                      </p>
                    </div>

                    <Button
                      type="button"
                      variant="outline"
                      size="xs"
                      onClick={() => onOpenOrder(item.order_id)}
                      aria-label={c.openOrderAria(item.order_id)}
                      className="shrink-0 rounded-lg border-surface-border bg-card font-semibold text-ink hover:bg-surface-hover hover:text-brand-dark"
                    >
                      <span>{c.openBtn}</span>
                      <ArrowRight
                        className="size-3.5 text-brand"
                        aria-hidden="true"
                      />
                    </Button>
                  </div>
                </li>
              )
            })}
          </ol>

          {remainingOpenCount > 0 && (
            <button
              type="button"
              onClick={onOpenTasks}
              className="inline-flex items-center gap-1 rounded px-0.5 text-[0.75rem] font-medium text-brand-dark tabular-nums hover:underline"
            >
              {c.moreOpenOrders(remainingOpenCount)}
              <ArrowRight className="size-3.5" aria-hidden="true" />
            </button>
          )}
        </div>
      )}

      {/* Compact Secondary Money Totals Strip */}
      <div className="grid grid-cols-1 divide-y divide-surface-border-subtle overflow-hidden rounded-xl border border-surface-border-subtle @[40rem]:grid-cols-3 @[40rem]:divide-x @[40rem]:divide-y-0">
        <div className="flex flex-wrap items-center justify-between gap-x-2 gap-y-0.5 @[40rem]:flex-col @[40rem]:items-start bg-status-danger-bg/50 px-3 py-1.5">
          <div className="flex items-center gap-1.5 text-[0.6875rem] font-semibold text-status-danger-fg">
            <TriangleAlert className="size-3.5 shrink-0" aria-hidden="true" />
            <span>{t(locale, 'dailySummary.p1Overpaid')}</span>
          </div>
          <div className="flex items-baseline gap-1.5 tabular-nums">
            <span className="text-[0.8125rem] font-bold whitespace-nowrap text-ink">
              {formatVnd(summary.p1_overpaid_vnd)}
            </span>
            <span className="text-[0.6875rem] font-medium whitespace-nowrap text-status-danger-fg">
              ({summary.p1_overpaid_count} {c.ordersUnit(summary.p1_overpaid_count)})
            </span>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-x-2 gap-y-0.5 @[40rem]:flex-col @[40rem]:items-start bg-status-warning-bg/55 px-3 py-1.5">
          <div className="flex items-center gap-1.5 text-[0.6875rem] font-semibold text-status-warning-fg">
            <BellRing className="size-3.5 shrink-0" aria-hidden="true" />
            <span>{t(locale, 'dailySummary.overdue')}</span>
          </div>
          <div className="flex items-baseline gap-1.5 tabular-nums">
            <span className="text-[0.8125rem] font-bold whitespace-nowrap text-ink">
              {formatVnd(summary.overdue_discrepancy_vnd)}
            </span>
            <span className="text-[0.6875rem] font-medium whitespace-nowrap text-status-warning-fg">
              ({summary.overdue_discrepancy_count}{' '}
              {c.ordersUnit(summary.overdue_discrepancy_count)})
            </span>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-x-2 gap-y-0.5 @[40rem]:flex-col @[40rem]:items-start bg-status-info-bg/55 px-3 py-1.5">
          <div className="flex items-center gap-1.5 text-[0.6875rem] font-semibold text-status-info-fg">
            <Clock className="size-3.5 shrink-0" aria-hidden="true" />
            <span>{t(locale, 'dailySummary.inTransit')}</span>
          </div>
          <div className="flex flex-wrap items-baseline gap-x-1.5 tabular-nums">
            <span className="text-[0.8125rem] font-bold whitespace-nowrap text-ink">
              {formatVnd(summary.in_transit_vnd)}
            </span>
            <span className="text-[0.6875rem] font-medium whitespace-nowrap text-status-info-fg">
              ({summary.in_transit_count} {c.ordersUnit(summary.in_transit_count)}{' '}
              · {t(locale, 'dailySummary.inTransitSub')})
            </span>
          </div>
        </div>
      </div>

      {/* Alert Dispatch Feedback */}
      {alertError && (
        <Alert variant="destructive" className="border-destructive/40 bg-card">
          <CircleAlert className="size-4" aria-hidden="true" />
          <AlertDescription className="text-xs">
            {alertError === FALLBACK_ALERT_ERROR
              ? c.alertErrorFallback
              : errorText(alertError, locale)}
          </AlertDescription>
        </Alert>
      )}
      {alertResult && (
        <div
          role={alertResult.status === 'FAILED' ? 'alert' : 'status'}
          aria-live="polite"
          className={`flex flex-wrap items-start gap-2 rounded-xl border px-3 py-2 text-xs text-ink ${
            alertResult.status === 'FAILED'
              ? 'border-destructive/40 bg-status-danger-bg/75'
              : 'border-surface-border bg-status-success-bg/60'
          }`}
        >
          {alertResult.status === 'FAILED' ? (
            <TriangleAlert
              className="mt-0.5 size-4 shrink-0 text-status-danger-fg"
              aria-hidden="true"
            />
          ) : (
            <CheckCircle2
              className="mt-0.5 size-4 shrink-0 text-status-success-fg"
              aria-hidden="true"
            />
          )}
          <div className="min-w-0 flex-1 space-y-0.5">
            <p
              className={`font-semibold ${
                alertResult.status === 'FAILED'
                  ? 'text-status-danger-fg'
                  : 'text-status-success-fg'
              }`}
            >
              {alertResult.status === 'FAILED'
                ? c.alertFailed
                : alertResult.deduplicated
                  ? t(locale, 'dailySummary.alertDeduped')
                  : t(locale, 'dailySummary.alertSent', {
                      status: alertResult.status,
                    })}{' '}
              <span className="font-mono text-[0.6875rem] font-normal text-ink-muted">
                ({alertResult.channel.toUpperCase()} · {alertResult.dispatch_id})
              </span>
            </p>
            <p className="text-[0.71875rem] text-ink-secondary">
              {alertResult.summary_text}
            </p>
          </div>
        </div>
      )}

      {/* Footer */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-surface-border-subtle pt-2">
        <p className="flex items-center gap-1.5 text-[0.6875rem] text-ink-muted">
          <ShieldCheck
            className="size-3.5 shrink-0 text-brand"
            aria-hidden="true"
          />
          <span>{t(locale, 'dailySummary.advisory')}</span>
        </p>
        <Button
          type="button"
          variant="outline"
          size="xs"
          disabled={dispatchingChannel !== null}
          onClick={() => void handleDispatchAlert('zalo')}
          className="rounded-full border-surface-border bg-surface-subtle text-ink hover:bg-surface-hover"
        >
          <MessageSquare className="size-3.5 text-brand" aria-hidden="true" />
          <span>
            {dispatchingChannel === 'zalo'
              ? t(locale, 'dailySummary.sending')
              : t(locale, 'dailySummary.sendZalo')}
          </span>
        </Button>
      </div>
    </section>
  )
}
