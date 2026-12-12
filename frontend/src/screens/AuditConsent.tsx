import { useEffect, useState } from 'react'
import { CheckCircleIcon, WarningCircleIcon, WarningIcon } from '@phosphor-icons/react'
import {
  ApiError,
  getAuditLogs,
  getConsent,
  type AuditLogEntry,
  type ConsentStatus,
  type Merchant,
  type MerchantConsent,
} from '../apiClient.ts'
import { MockNotice } from '../icons.tsx'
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

const CONSENT_STATUS_LABEL: Record<ConsentStatus, string> = {
  GRANTED: 'Đã cấp phép (GRANTED)',
  PENDING: 'Chờ xác nhận (PENDING)',
  REVOKED: 'Đã thu hồi (REVOKED)',
}

const CONSENT_STATUS_BADGE_CLASS: Record<ConsentStatus, string> = {
  GRANTED: 'border-emerald-200 bg-emerald-100 text-emerald-900',
  PENDING: 'border-amber-200 bg-amber-100 text-amber-900',
  REVOKED: 'border-red-200 bg-red-100 text-red-900',
}

interface AuditConsentProps {
  merchant: Merchant
}

export function AuditConsent({ merchant }: AuditConsentProps) {
  const [consent, setConsent] = useState<MerchantConsent | null>(null)
  const [consentNotFound, setConsentNotFound] = useState<boolean>(false)
  const [consentError, setConsentError] = useState<string | null>(null)

  const [auditLogs, setAuditLogs] = useState<AuditLogEntry[]>([])
  const [logsNotFound, setLogsNotFound] = useState<boolean>(false)
  const [logsError, setLogsError] = useState<string | null>(null)

  const [loading, setLoading] = useState<boolean>(true)
  const [retryCount, setRetryCount] = useState<number>(0)

  useEffect(() => {
    const controller = new AbortController()

    Promise.allSettled([
      getConsent(merchant.merchant_id, controller.signal),
      getAuditLogs(merchant.merchant_id, controller.signal),
    ])
      .then(([consentResult, logsResult]) => {
        if (controller.signal.aborted) return

        if (consentResult.status === 'fulfilled') {
          setConsent(consentResult.value)
          setConsentNotFound(false)
          setConsentError(null)
        } else {
          const err: unknown = consentResult.reason
          setConsent(null)
          if (err instanceof ApiError && err.status === 404) {
            setConsentNotFound(true)
            setConsentError(null)
          } else {
            setConsentNotFound(false)
            setConsentError(
              err instanceof Error
                ? err.message
                : 'Không thể tải thông tin đồng ý chia sẻ dữ liệu.',
            )
          }
        }

        if (logsResult.status === 'fulfilled') {
          setAuditLogs(logsResult.value)
          setLogsNotFound(false)
          setLogsError(null)
        } else {
          const err: unknown = logsResult.reason
          setAuditLogs([])
          if (err instanceof ApiError && err.status === 404) {
            setLogsNotFound(true)
            setLogsError(null)
          } else {
            setLogsNotFound(false)
            setLogsError(
              err instanceof Error
                ? err.message
                : 'Không thể tải nhật ký kiểm toán.',
            )
          }
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [merchant.merchant_id, retryCount])

  const bothNotFound = consentNotFound && logsNotFound

  const handleRetry = () => {
    setLoading(true)
    setConsentNotFound(false)
    setConsentError(null)
    setLogsNotFound(false)
    setLogsError(null)
    setRetryCount((n) => n + 1)
  }

  return (
    <div className="space-y-4">
      <MockNotice />

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tải nhật ký kiểm toán và trạng thái đồng ý của{' '}
            {merchant.merchant_id}...
          </CardContent>
        </Card>
      )}

      {!loading && bothNotFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            Chưa có dữ liệu mock cho cửa hàng này
          </CardContent>
        </Card>
      )}

      {!loading && !bothNotFound && (
        <>
          <section aria-label="Đồng ý chia sẻ dữ liệu doanh thu">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Đồng ý chia sẻ dữ liệu ({merchant.merchant_id})
                  </h3>
                </CardTitle>
              </CardHeader>

              <CardContent className="space-y-4">
                {consentNotFound && (
                  <p className="text-sm text-muted-foreground">
                    Chưa có dữ liệu mock cho cửa hàng này
                  </p>
                )}

                {consentError && (
                  <Alert
                    variant="destructive"
                    className="border-destructive/40 bg-destructive/5"
                  >
                    <WarningCircleIcon weight="bold" aria-hidden="true" />
                    <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                      <span>{consentError}</span>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={handleRetry}
                      >
                        Thử lại
                      </Button>
                    </AlertDescription>
                  </Alert>
                )}

                {!consentNotFound && !consentError && consent && (
                  <>
                    <Alert
                      role="note"
                      className={
                        consent.status === 'GRANTED'
                          ? 'border-emerald-300 bg-emerald-50 px-4 py-3 text-emerald-900'
                          : 'border-amber-300 bg-amber-50 px-4 py-3 text-amber-900'
                      }
                    >
                      {consent.status === 'GRANTED' ? (
                        <CheckCircleIcon weight="bold"
                          className="text-emerald-700"
                          aria-hidden="true"
                        />
                      ) : (
                        <WarningIcon weight="bold"
                          className="text-amber-700"
                          aria-hidden="true"
                        />
                      )}
                      <AlertDescription
                        className={
                          consent.status === 'GRANTED'
                            ? 'text-sm font-medium text-emerald-900'
                            : 'text-sm font-medium text-amber-900'
                        }
                      >
                        {consent.status === 'GRANTED'
                          ? 'Lưu ý: Dữ liệu doanh thu chỉ được phép sử dụng cho mục đích cho vay khi trạng thái đồng ý là Đã cấp phép (GRANTED). Cửa hàng hiện đã cấp phép.'
                          : 'Dữ liệu doanh thu không được sử dụng cho mục đích cho vay cho đến khi trạng thái đồng ý là Đã cấp phép (GRANTED).'}
                      </AlertDescription>
                    </Alert>

                    <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                      <div className="space-y-1">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          Trạng thái đồng ý
                        </dt>
                        <dd>
                          <Badge
                            variant="outline"
                            className={
                              CONSENT_STATUS_BADGE_CLASS[consent.status] ?? ''
                            }
                          >
                            {CONSENT_STATUS_LABEL[consent.status] ??
                              consent.status}
                          </Badge>
                        </dd>
                      </div>
                      <div className="space-y-0.5">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          Người đại diện
                        </dt>
                        <dd className="text-sm font-semibold">
                          {consent.representative_name}
                        </dd>
                      </div>
                      <div className="space-y-0.5">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          Thời điểm ghi nhận
                        </dt>
                        <dd className="font-mono text-xs font-semibold">
                          {consent.at}
                        </dd>
                      </div>
                      <div className="space-y-0.5 sm:col-span-2 lg:col-span-3">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          Mục đích sử dụng dữ liệu
                        </dt>
                        <dd className="text-sm font-semibold">
                          {consent.purpose}
                        </dd>
                      </div>
                    </dl>
                  </>
                )}
              </CardContent>
            </Card>
          </section>

          <section aria-label="Nhật ký kiểm toán">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Nhật ký kiểm toán (Audit timeline)
                  </h3>
                </CardTitle>
                <CardDescription>
                  Lịch sử thao tác đối soát, phê duyệt và mã bản ghi nguồn liên
                  quan.
                </CardDescription>
              </CardHeader>

              <CardContent>
                {logsNotFound && (
                  <p className="text-sm text-muted-foreground">
                    Chưa có dữ liệu mock cho cửa hàng này
                  </p>
                )}

                {logsError && (
                  <Alert
                    variant="destructive"
                    className="border-destructive/40 bg-destructive/5"
                  >
                    <WarningCircleIcon weight="bold" aria-hidden="true" />
                    <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                      <span>{logsError}</span>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={handleRetry}
                      >
                        Thử lại
                      </Button>
                    </AlertDescription>
                  </Alert>
                )}

                {!logsNotFound && !logsError && auditLogs.length === 0 && (
                  <p className="text-sm text-muted-foreground">
                    Chưa có bản ghi nhật ký kiểm toán nào cho cửa hàng này.
                  </p>
                )}

                {!logsNotFound && !logsError && auditLogs.length > 0 && (
                  <ol className="flex flex-col gap-3 border-l-2 border-border pl-4">
                    {auditLogs.map((entry, idx) => (
                      <li
                        key={`${entry.at}-${entry.order_id}-${idx}`}
                        className="space-y-2 rounded-lg border border-border bg-muted/40 p-3.5"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="font-mono text-xs text-muted-foreground">
                            {entry.at}
                          </span>
                          <Badge
                            variant="outline"
                            className="bg-card font-mono text-xs font-semibold"
                          >
                            {entry.order_id}
                          </Badge>
                        </div>
                        <p className="text-sm font-semibold text-foreground">
                          {entry.action}
                        </p>
                        <p className="text-xs text-muted-foreground">
                          Người thực hiện:{' '}
                          <strong className="font-semibold text-foreground">
                            {entry.actor}
                          </strong>
                        </p>
                        {entry.source_record_ids.length > 0 && (
                          <div className="flex flex-wrap items-center gap-2 pt-1">
                            <span className="text-xs font-semibold text-muted-foreground">
                              Bản ghi nguồn:
                            </span>
                            <ul
                              className="flex flex-wrap gap-1.5"
                              aria-label={`Bản ghi nguồn của ${entry.order_id}`}
                            >
                              {entry.source_record_ids.map((recordId) => (
                                <li key={recordId}>
                                  <Badge
                                    variant="outline"
                                    className="bg-card font-mono text-xs font-semibold"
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
        </>
      )}
    </div>
  )
}
