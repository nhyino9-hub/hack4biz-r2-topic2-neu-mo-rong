import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  BellRing,
  CheckCircle2,
  CircleAlert,
  Clock,
  MessageSquare,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  TriangleAlert,
} from 'lucide-react'
import { errorText } from '@/application/errors'
import { useOperationsRepository } from '@/di/context'
import { formatIsoDateToVn } from '@/domain/approval'
import { t } from '@/domain/i18n'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import type {
  AlertChannel,
  AlertDispatchResult,
  DailySummary,
  Locale,
  Merchant,
  OrderSummary,
} from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

export interface DailySummaryCardProps {
  merchant: Merchant
  orders: OrderSummary[]
  locale?: Locale
  onOpenOrder: (orderId: string) => void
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
  },
  en: {
    loadError: 'Unable to load the proactive daily summary.',
    alertErrorFallback: 'Unable to send the alert right now.',
    ordersUnit: (count: number) => (count === 1 ? 'order' : 'orders'),
    alertFailed: 'Alert delivery failed — please retry.',
  },
} as const

const pctFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

export function DailySummaryCard({
  merchant,
  orders,
  locale = 'vi',
  onOpenOrder,
  onAsOfDateChange,
}: DailySummaryCardProps) {
  const c = COPY[locale]
  const opsRepo = useOperationsRepository()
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
      const res = await opsRepo.dispatchAlert(merchant.merchant_id, { channel })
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

  return (
    <section
      aria-label={t(locale, 'dailySummary.title')}
      className="dosana-card space-y-3 rounded-[1rem] border border-surface-border bg-card p-4"
    >
      {/* Header Row */}
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="min-w-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span
              aria-hidden="true"
              className="inline-flex size-7 items-center justify-center rounded-lg bg-status-success-bg text-status-success-fg"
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
          <p className="text-[0.78125rem] leading-relaxed text-ink-secondary">
            {locale === 'en'
              ? summary.headline_en || summary.headline_vi
              : summary.headline_vi}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <Button
            type="button"
            variant="ghost"
            size="xs"
            onClick={() => {
              setLoading(true)
              setRefreshTick((n) => n + 1)
            }}
            aria-label={t(locale, 'dailySummary.refresh')}
            className="rounded-full text-ink-muted hover:text-ink"
          >
            <RefreshCw
              className={`size-3.5 ${loading ? 'animate-spin' : ''}`}
              aria-hidden="true"
            />
          </Button>
        </div>
      </div>

      {/* 3 Separated Financial Summary Tiles */}
      <div className="grid grid-cols-1 gap-2.5 md:grid-cols-3">
        <div className="rounded-xl border border-surface-border-subtle bg-status-danger-bg/65 p-3">
          <div className="flex items-center gap-1.5 text-[0.71875rem] font-semibold text-status-danger-fg">
            <TriangleAlert className="size-3.5 shrink-0" aria-hidden="true" />
            <span>{t(locale, 'dailySummary.p1Overpaid')}</span>
          </div>
          <p className="mt-1 text-lg font-bold text-ink tabular-nums">
            {formatVnd(summary.p1_overpaid_vnd)}
          </p>
          <p className="text-[0.71875rem] text-status-danger-fg tabular-nums">
            {summary.p1_overpaid_count} {c.ordersUnit(summary.p1_overpaid_count)}
          </p>
        </div>

        <div className="rounded-xl border border-surface-border-subtle bg-status-warning-bg/70 p-3">
          <div className="flex items-center gap-1.5 text-[0.71875rem] font-semibold text-status-warning-fg">
            <BellRing className="size-3.5 shrink-0" aria-hidden="true" />
            <span>{t(locale, 'dailySummary.overdue')}</span>
          </div>
          <p className="mt-1 text-lg font-bold text-ink tabular-nums">
            {formatVnd(summary.overdue_discrepancy_vnd)}
          </p>
          <p className="text-[0.71875rem] text-status-warning-fg tabular-nums">
            {summary.overdue_discrepancy_count}{' '}
            {c.ordersUnit(summary.overdue_discrepancy_count)}
          </p>
        </div>

        <div className="rounded-xl border border-surface-border-subtle bg-status-info-bg/70 p-3">
          <div className="flex items-center gap-1.5 text-[0.71875rem] font-semibold text-status-info-fg">
            <Clock className="size-3.5 shrink-0" aria-hidden="true" />
            <span>{t(locale, 'dailySummary.inTransit')}</span>
          </div>
          <p className="mt-1 text-lg font-bold text-ink tabular-nums">
            {formatVnd(summary.in_transit_vnd)}
          </p>
          <p className="text-[0.71875rem] text-status-info-fg tabular-nums">
            {summary.in_transit_count} {c.ordersUnit(summary.in_transit_count)}{' '}
            · {t(locale, 'dailySummary.inTransitSub')}
          </p>
        </div>
      </div>

      {/* Top Priority Quick Open */}
      {summary.top_actions.length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5 border-t border-surface-border-subtle pt-2.5">
          <span className="text-[0.71875rem] font-semibold text-ink-muted">
            {t(locale, 'dailySummary.topActions')}
          </span>
          {summary.top_actions.map((item) => (
            <button
              key={item.order_id}
              type="button"
              onClick={() => onOpenOrder(item.order_id)}
              className="inline-flex items-center gap-1.5 rounded-full border border-surface-border bg-surface-subtle px-2.5 py-1 text-[0.71875rem] font-medium text-ink transition-colors hover:bg-surface-hover hover:text-brand-dark"
            >
              <span className="font-mono font-semibold tabular-nums">
                {item.order_id}
              </span>
              <span className="text-ink-muted">
                {rootCauseName(item.root_cause_code, locale)}
              </span>
              <span className="font-semibold tabular-nums">
                {formatVnd(item.open_exposure_vnd)}
              </span>
              <ArrowRight className="size-3 text-brand" aria-hidden="true" />
            </button>
          ))}
        </div>
      )}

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

      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-surface-border-subtle pt-2.5">
        <p className="flex items-center gap-1.5 text-[0.6875rem] text-ink-muted">
          <ShieldCheck className="size-3.5 shrink-0 text-brand" aria-hidden="true" />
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
