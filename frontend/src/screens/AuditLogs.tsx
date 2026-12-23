import { useEffect, useState } from 'react'
import { CircleAlert, ClipboardList, RefreshCw, ShieldCheck } from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import {
  formatActorDisplay,
  formatAuditActionDisplay,
} from '@/domain/storedTextDisplay'
import type { ActorRole, AuditLogEntry, Locale, Merchant } from '@/domain/types'
import { getLocalAudits } from '@/lib/localAuditSession'
import { MockNotice } from '@/components/MockNotice'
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

export interface AuditLogsProps {
  merchant: Merchant
  locale?: Locale
  actorRole?: ActorRole
}

export function AuditLogs({
  merchant,
  locale = 'vi',
  actorRole = 'merchant_owner',
}: AuditLogsProps) {
  const revenueRepo = useRevenueRepository()
  const [auditLogs, setAuditLogs] = useState<AuditLogEntry[]>([])
  const [logsNotFound, setLogsNotFound] = useState<boolean>(false)
  const [logsError, setLogsError] = useState<string | null>(null)
  const [loading, setLoading] = useState<boolean>(actorRole !== 'rm_vpbank')
  const [retryCount, setRetryCount] = useState<number>(0)

  const isRmReadOnly = actorRole === 'rm_vpbank'
  const localAuditLogs = isRmReadOnly ? [] : getLocalAudits(merchant.merchant_id)

  useEffect(() => {
    if (isRmReadOnly) {
      return
    }
    const controller = new AbortController()

    revenueRepo
      .getAuditLogs(merchant.merchant_id, controller.signal)
      .then((rows) => {
        if (controller.signal.aborted) return
        setAuditLogs(rows)
        setLogsNotFound(false)
        setLogsError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setAuditLogs([])
        if (err instanceof ApiError && err.status === 404) {
          setLogsNotFound(true)
          setLogsError(null)
        } else {
          setLogsNotFound(false)
          setLogsError(
            err instanceof Error && err.message.trim()
              ? err.message
              : '__FALLBACK__',
          )
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, isRmReadOnly, retryCount])

  const handleRefresh = () => {
    setLoading(true)
    setLogsNotFound(false)
    setLogsError(null)
    setRetryCount((n) => n + 1)
  }

  const effectiveLoading = !isRmReadOnly && loading
  const totalAuditCount = localAuditLogs.length + (isRmReadOnly ? 0 : auditLogs.length)

  return (
    <div className="space-y-4">
      <MockNotice locale={locale} />

      <section aria-label={locale === 'en' ? 'Audit timeline' : 'Nhật ký kiểm toán'}>
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <CardTitle className="flex items-center gap-2">
                <ClipboardList
                  className="size-4 shrink-0 text-brand"
                  aria-hidden="true"
                />
                <h2 className="text-base font-semibold text-ink">
                  {locale === 'en'
                    ? `Audit Timeline (${merchant.merchant_id})`
                    : `Nhật ký kiểm toán (${merchant.merchant_id})`}
                </h2>
              </CardTitle>
              <div className="flex items-center gap-2">
                {!isRmReadOnly && !effectiveLoading && (
                  <Badge
                    variant="outline"
                    className="border-surface-border bg-surface-subtle font-mono text-xs font-semibold text-ink tabular-nums"
                  >
                    {totalAuditCount}{' '}
                    {locale === 'en'
                      ? totalAuditCount === 1
                        ? 'entry'
                        : 'entries'
                      : 'bản ghi'}
                  </Badge>
                )}
                {!isRmReadOnly && (
                  <Button
                    type="button"
                    variant="outline"
                    size="xs"
                    onClick={handleRefresh}
                    className="rounded-full border-surface-border bg-card text-ink-secondary hover:bg-surface-hover hover:text-ink"
                  >
                    <RefreshCw
                      className={`size-3.5 ${effectiveLoading ? 'animate-spin' : ''}`}
                      aria-hidden="true"
                    />
                    <span>{locale === 'en' ? 'Refresh' : 'Làm mới'}</span>
                  </Button>
                )}
              </div>
            </div>
            <CardDescription>
              {locale === 'en'
                ? 'Chronological trail of reconciliation actions, approvals, manual closures, consent grants/revocations, and linked source record IDs.'
                : 'Lịch sử thao tác đối soát, phê duyệt, đóng thủ công, bật/thu hồi đồng ý và mã bản ghi nguồn liên quan.'}
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-3">
            {effectiveLoading && (
              <p
                role="status"
                aria-live="polite"
                className="text-sm text-ink-muted"
              >
                {locale === 'en'
                  ? `Loading audit trail for ${merchant.merchant_id}...`
                  : `Đang tải nhật ký kiểm toán của ${merchant.merchant_id}...`}
              </p>
            )}

            {!effectiveLoading && isRmReadOnly && (
              <Alert className="border-surface-border bg-surface-subtle">
                <ShieldCheck className="size-4 text-brand" aria-hidden="true" />
                <AlertDescription className="text-xs text-ink-secondary">
                  {locale === 'en'
                    ? 'VPBank RM role operates in aggregate-only read mode; order-level audit entries are hidden for merchant data protection.'
                    : 'Vai trò RM VPBank hoạt động ở chế độ chỉ xem tổng hợp; nhật ký kiểm toán cấp từng đơn hàng được ẩn để bảo vệ dữ liệu chi tiết của cửa hàng.'}
                </AlertDescription>
              </Alert>
            )}

            {!effectiveLoading && logsError && !isRmReadOnly && (
              <Alert
                variant="destructive"
                className="border-destructive/40 bg-status-danger-bg/60"
              >
                <CircleAlert aria-hidden="true" />
                <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                  <span>
                    {logsError === '__FALLBACK__'
                      ? locale === 'en'
                        ? 'Unable to load audit logs.'
                        : 'Không thể tải nhật ký kiểm toán.'
                      : errorText(logsError, locale)}
                  </span>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleRefresh}
                  >
                    {locale === 'en' ? 'Retry' : 'Thử lại'}
                  </Button>
                </AlertDescription>
              </Alert>
            )}

            {!effectiveLoading && logsNotFound && localAuditLogs.length === 0 && (
              <p className="text-sm text-ink-muted">
                {locale === 'en'
                  ? 'No audit log data available for this merchant yet.'
                  : 'Chưa có dữ liệu nhật ký kiểm toán cho cửa hàng này.'}
              </p>
            )}

            {!effectiveLoading &&
              !isRmReadOnly &&
              !logsNotFound &&
              !logsError &&
              totalAuditCount === 0 && (
                <p className="text-sm text-ink-muted">
                  {locale === 'en'
                    ? 'No audit trail entries recorded for this merchant yet.'
                    : 'Chưa có bản ghi nhật ký kiểm toán nào cho cửa hàng này.'}
                </p>
              )}

            {!effectiveLoading && !isRmReadOnly && totalAuditCount > 0 && (
              <ol className="flex flex-col gap-3 border-l-2 border-surface-border pl-4">
                {localAuditLogs.map((entry) => (
                  <li
                    key={entry.id}
                    className="space-y-2 rounded-xl border border-surface-border bg-status-warning-bg/65 p-3.5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-mono text-xs text-ink-muted tabular-nums">
                        {entry.at}
                      </span>
                      <div className="flex flex-wrap items-center gap-1.5">
                        <Badge
                          variant="outline"
                          className="border-surface-border bg-status-warning-bg text-xs font-semibold text-status-warning-fg"
                        >
                          {locale === 'en' ? 'unsaved offline' : 'chưa lưu Backend'}
                        </Badge>
                        <Badge
                          variant="outline"
                          className="border-surface-border bg-card font-mono text-xs font-semibold text-ink tabular-nums"
                        >
                          {entry.order_id}
                        </Badge>
                      </div>
                    </div>
                    <p className="text-sm font-semibold text-ink">
                      {formatAuditActionDisplay(entry.action, locale)}
                    </p>
                    <p className="text-xs text-ink-muted">
                      {locale === 'en' ? 'Actor:' : 'Người thực hiện:'}{' '}
                      <strong className="font-semibold text-ink">
                        {formatActorDisplay(entry.actor, locale)}
                      </strong>
                    </p>
                  </li>
                ))}

                {!logsNotFound &&
                  !logsError &&
                  auditLogs.map((entry, idx) => (
                    <li
                      key={`${entry.at}-${entry.order_id}-${idx}`}
                      className="space-y-2 rounded-xl border border-surface-border bg-surface-subtle p-3.5"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-mono text-xs text-ink-muted tabular-nums">
                          {entry.at}
                        </span>
                        <Badge
                          variant="outline"
                          className="border-surface-border bg-card font-mono text-xs font-semibold text-ink tabular-nums"
                        >
                          {entry.order_id}
                        </Badge>
                      </div>
                      <p className="text-sm font-semibold text-ink">
                        {formatAuditActionDisplay(entry.action, locale)}
                      </p>
                      <p className="text-xs text-ink-muted">
                        {locale === 'en' ? 'Actor:' : 'Người thực hiện:'}{' '}
                        <strong className="font-semibold text-ink">
                          {formatActorDisplay(entry.actor, locale)}
                        </strong>
                      </p>
                      {entry.source_record_ids.length > 0 && (
                        <div className="flex flex-wrap items-center gap-2 pt-1">
                          <span className="text-xs font-semibold text-ink-muted">
                            {locale === 'en' ? 'Source records:' : 'Bản ghi nguồn:'}
                          </span>
                          <ul
                            className="flex flex-wrap gap-1.5"
                            aria-label={
                              locale === 'en'
                                ? `Source records for ${entry.order_id}`
                                : `Bản ghi nguồn của ${entry.order_id}`
                            }
                          >
                            {entry.source_record_ids.map((recordId) => (
                              <li key={recordId}>
                                <Badge
                                  variant="outline"
                                  className="border-surface-border bg-card font-mono text-xs font-semibold text-ink tabular-nums"
                                >
                                  {recordId}
                                </Badge>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </li>
                  ))}
              </ol>
            )}
          </CardContent>
        </Card>
      </section>
    </div>
  )
}
