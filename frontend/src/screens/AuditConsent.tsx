import { useEffect, useState } from 'react'
import {
  ApiError,
  getAuditLogs,
  getConsent,
  type AuditLogEntry,
  type ConsentStatus,
  type Merchant,
  type MerchantConsent,
} from '../apiClient.ts'

const CONSENT_STATUS_LABEL: Record<ConsentStatus, string> = {
  GRANTED: 'Đã cấp phép (GRANTED)',
  PENDING: 'Chờ xác nhận (PENDING)',
  REVOKED: 'Đã thu hồi (REVOKED)',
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
    <div className="audit-consent-screen">
      <p className="mock-notice">
        Dữ liệu mock — chưa phải kết quả đối soát thật
      </p>

      {loading && (
        <section className="status-box" role="status" aria-live="polite">
          Đang tải nhật ký kiểm toán và trạng thái đồng ý của{' '}
          {merchant.merchant_id}...
        </section>
      )}

      {!loading && bothNotFound && (
        <section className="status-box" role="status">
          Chưa có dữ liệu mock cho cửa hàng này
        </section>
      )}

      {!loading && !bothNotFound && (
        <>
          <section
            className="section-card"
            aria-label="Đồng ý chia sẻ dữ liệu doanh thu"
          >
            <div className="section-head">
              <h3 className="section-title">
                Đồng ý chia sẻ dữ liệu ({merchant.merchant_id})
              </h3>
            </div>

            {consentNotFound && (
              <p className="empty-text">
                Chưa có dữ liệu mock cho cửa hàng này
              </p>
            )}

            {consentError && (
              <div className="status-box status-error" role="alert">
                <p>{consentError}</p>
                <button
                  type="button"
                  className="retry-button"
                  onClick={handleRetry}
                >
                  Thử lại
                </button>
              </div>
            )}

            {!consentNotFound && !consentError && consent && (
              <>
                <div
                  className={`consent-lending-notice${
                    consent.status === 'GRANTED'
                      ? ' consent-lending-notice-granted'
                      : ''
                  }`}
                  role="note"
                >
                  {consent.status === 'GRANTED'
                    ? 'Lưu ý: Dữ liệu doanh thu chỉ được phép sử dụng cho mục đích cho vay khi trạng thái đồng ý là Đã cấp phép (GRANTED). Cửa hàng hiện đã cấp phép.'
                    : 'Dữ liệu doanh thu không được sử dụng cho mục đích cho vay cho đến khi trạng thái đồng ý là Đã cấp phép (GRANTED).'}
                </div>

                <dl className="detail-meta-grid consent-meta-grid">
                  <div className="detail-meta-item">
                    <dt>Trạng thái đồng ý</dt>
                    <dd>
                      <span
                        className={`consent-badge consent-badge-${consent.status.toLowerCase()}`}
                      >
                        {CONSENT_STATUS_LABEL[consent.status] ?? consent.status}
                      </span>
                    </dd>
                  </div>
                  <div className="detail-meta-item">
                    <dt>Người đại diện</dt>
                    <dd>{consent.representative_name}</dd>
                  </div>
                  <div className="detail-meta-item">
                    <dt>Thời điểm ghi nhận</dt>
                    <dd className="mono-text">{consent.at}</dd>
                  </div>
                  <div className="detail-meta-item consent-purpose-item">
                    <dt>Mục đích sử dụng dữ liệu</dt>
                    <dd>{consent.purpose}</dd>
                  </div>
                </dl>
              </>
            )}
          </section>

          <section className="section-card" aria-label="Nhật ký kiểm toán">
            <div className="section-head">
              <h3 className="section-title">Nhật ký kiểm toán (Audit timeline)</h3>
              <p className="section-note">
                Lịch sử thao tác đối soát, phê duyệt và mã bản ghi nguồn liên
                quan.
              </p>
            </div>

            {logsNotFound && (
              <p className="empty-text">
                Chưa có dữ liệu mock cho cửa hàng này
              </p>
            )}

            {logsError && (
              <div className="status-box status-error" role="alert">
                <p>{logsError}</p>
                <button
                  type="button"
                  className="retry-button"
                  onClick={handleRetry}
                >
                  Thử lại
                </button>
              </div>
            )}

            {!logsNotFound && !logsError && auditLogs.length === 0 && (
              <p className="empty-text">
                Chưa có bản ghi nhật ký kiểm toán nào cho cửa hàng này.
              </p>
            )}

            {!logsNotFound && !logsError && auditLogs.length > 0 && (
              <ol className="audit-timeline">
                {auditLogs.map((entry, idx) => (
                  <li
                    key={`${entry.at}-${entry.order_id}-${idx}`}
                    className="audit-timeline-item"
                  >
                    <div className="audit-timeline-header">
                      <span className="mono-text audit-time">{entry.at}</span>
                      <span className="channel-chip">{entry.order_id}</span>
                    </div>
                    <p className="audit-action">{entry.action}</p>
                    <p className="audit-actor">
                      Người thực hiện: <strong>{entry.actor}</strong>
                    </p>
                    {entry.source_record_ids.length > 0 && (
                      <div className="audit-sources">
                        <span className="audit-sources-label">
                          Bản ghi nguồn:
                        </span>
                        <ul
                          className="channel-list"
                          aria-label={`Bản ghi nguồn của ${entry.order_id}`}
                        >
                          {entry.source_record_ids.map((recordId) => (
                            <li key={recordId} className="channel-chip">
                              {recordId}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </li>
                ))}
              </ol>
            )}
          </section>
        </>
      )}
    </div>
  )
}
