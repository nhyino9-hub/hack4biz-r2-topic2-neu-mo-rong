import { useEffect, useRef, useState } from 'react'
import {
  CircleAlert,
  CircleCheck,
  Lock,
  ShieldCheck,
  ShieldOff,
  TriangleAlert,
} from 'lucide-react'
import { ApiError } from '@/application/errors'
import {
  useConsentStorage,
  useConsentWriter,
  useRevenueRepository,
} from '@/di/context'
import { t } from '@/domain/i18n'
import type {
  ActorRole,
  AuditLogEntry,
  ConsentPurposeKey,
  ConsentState,
  ConsentStatus,
  Locale,
  Merchant,
  MerchantConsent,
} from '@/domain/types'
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

interface ConsentPurposeConfig {
  key: ConsentPurposeKey
  label: string
  description: string
}

const CONSENT_PURPOSES: readonly ConsentPurposeConfig[] = [
  {
    key: 'data_processing',
    label: 'Xử lý & kiểm tra dữ liệu CSV đối soát (data_processing)',
    description:
      'Cho phép DOSANA đọc và kiểm tra cấu trúc file CSV (đơn hàng, sao kê, đối soát sàn, COD) cho cửa hàng — độc lập với AI và VPBank.',
  },
  {
    key: 'ai_explanation',
    label: 'Cho AI đọc số liệu đã đối soát để giải thích (ai_explanation)',
    description:
      'AI chỉ nhận số liệu tổng hợp đã ẩn danh PII để giải thích và soạn nháp — không tự thực thi hành động.',
  },
  {
    key: 'vpbank_sharing',
    label: 'Chia sẻ tóm tắt dòng tiền cho VPBank (vpbank_sharing)',
    description:
      'Chỉ chia sẻ báo cáo tổng hợp đã đối soát cho RM VPBank (SC-7), không gồm thông tin cá nhân người mua hay danh sách giao dịch chi tiết.',
  },
]

interface LocalAuditEntry extends AuditLogEntry {
  id: string
  isLocal: true
}

// Preserve local (unsaved) audit rows across screen switches in the current session.
const sessionLocalAuditByMerchant = new Map<string, LocalAuditEntry[]>()

function getLocalAudits(merchantId: string): LocalAuditEntry[] {
  return sessionLocalAuditByMerchant.get(merchantId) ?? []
}

function appendLocalAudit(
  merchantId: string,
  entry: LocalAuditEntry,
): LocalAuditEntry[] {
  const next = [entry, ...getLocalAudits(merchantId)]
  sessionLocalAuditByMerchant.set(merchantId, next)
  return next
}

interface AuditConsentProps {
  merchant: Merchant
  locale?: Locale
  actorRole?: ActorRole
  representativeName?: string
  onConsentChanged?: () => void
}

export function AuditConsent({
  merchant,
  locale = 'vi',
  actorRole = 'merchant_owner',
  representativeName,
  onConsentChanged,
}: AuditConsentProps) {
  const revenueRepo = useRevenueRepository()
  const consentStorage = useConsentStorage()
  const consentWriter = useConsentWriter()
  const [consent, setConsent] = useState<MerchantConsent | null>(null)
  const [consentNotFound, setConsentNotFound] = useState<boolean>(false)
  const [consentError, setConsentError] = useState<string | null>(null)
  const [writeError, setWriteError] = useState<string | null>(null)
  const [savingKey, setSavingKey] = useState<ConsentPurposeKey | null>(null)

  const [auditLogs, setAuditLogs] = useState<AuditLogEntry[]>([])
  const [logsNotFound, setLogsNotFound] = useState<boolean>(false)
  const [logsError, setLogsError] = useState<string | null>(null)

  const [loading, setLoading] = useState<boolean>(true)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [purposeState, setPurposeState] = useState<ConsentState>({
    data_processing: false,
    vpbank_sharing: false,
    ai_explanation: false,
  })
  const [pendingConfirmKey, setPendingConfirmKey] =
    useState<ConsentPurposeKey | null>(null)
  const [localAuditLogs, setLocalAuditLogs] = useState<LocalAuditEntry[]>(() =>
    getLocalAudits(merchant.merchant_id),
  )
  const confirmButtonRef = useRef<HTMLButtonElement | null>(null)

  useEffect(() => {
    if (pendingConfirmKey !== null) {
      confirmButtonRef.current?.focus()
    }
  }, [pendingConfirmKey])

  useEffect(() => {
    const controller = new AbortController()
    const skipAuditLogs = actorRole === 'rm_vpbank'

    Promise.allSettled([
      revenueRepo.getConsent(merchant.merchant_id, controller.signal),
      skipAuditLogs
        ? Promise.resolve<AuditLogEntry[]>([])
        : revenueRepo.getAuditLogs(merchant.merchant_id, controller.signal),
    ])
      .then(([consentResult, logsResult]) => {
        if (controller.signal.aborted) return

        let fetchedConsent: MerchantConsent | null = null
        let consentLoadFailed = false

        if (consentResult.status === 'fulfilled') {
          fetchedConsent = consentResult.value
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
            consentLoadFailed = true
            setConsentNotFound(false)
            setConsentError(
              err instanceof Error
                ? err.message
                : 'Không thể tải thông tin đồng ý chia sẻ dữ liệu.',
            )
          }
        }

        setPurposeState(
          consentLoadFailed
            ? {
                data_processing: false,
                vpbank_sharing: false,
                ai_explanation: false,
              }
            : consentStorage.resolve(
                merchant.merchant_id,
                fetchedConsent,
                revenueRepo.isLiveMode(),
              ),
        )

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
  }, [revenueRepo, consentStorage, merchant.merchant_id, actorRole, retryCount])

  const isApiConsentRevoked = consent?.status === 'REVOKED'
  const isRmReadOnly = actorRole === 'rm_vpbank'
  const isConsentForcedOff = isApiConsentRevoked || Boolean(consentError)
  const isToggleDisabled = isConsentForcedOff || isRmReadOnly

  const handleRetry = () => {
    setLoading(true)
    setConsentNotFound(false)
    setConsentError(null)
    setLogsNotFound(false)
    setLogsError(null)
    setRetryCount((n) => n + 1)
  }

  const recordConsentAudit = (action: string) => {
    const now = new Date()
    const entry: LocalAuditEntry = {
      id: `local-${now.getTime()}-${Math.random().toString(36).slice(2, 7)}`,
      at: now.toISOString(),
      actor:
        consent?.representative_name?.trim() ||
        'Đại diện cửa hàng (phiên hiện tại)',
      action,
      order_id: 'CONSENT',
      source_record_ids: [],
      isLocal: true,
    }
    setLocalAuditLogs(appendLocalAudit(merchant.merchant_id, entry))
  }

  const focusConsentSwitch = (purposeKey: ConsentPurposeKey) => {
    document.getElementById(`consent-switch-${purposeKey}`)?.focus()
  }

  const handleToggleRequest = (purposeKey: ConsentPurposeKey) => {
    if (isToggleDisabled) return
    const currentlyOn = purposeState[purposeKey]
    if (!currentlyOn) {
      if (pendingConfirmKey === purposeKey) {
        confirmButtonRef.current?.focus()
      } else {
        setPendingConfirmKey(purposeKey)
      }
      return
    }
    void handleRevoke(purposeKey)
  }

  const handleConfirmEnable = async (purposeKey: ConsentPurposeKey) => {
    if (isToggleDisabled || savingKey !== null) return
    const purpose = CONSENT_PURPOSES.find((p) => p.key === purposeKey)
    if (!purpose) return
    setSavingKey(purposeKey)
    setWriteError(null)
    try {
      const result = await consentWriter.recordConsent(
        merchant.merchant_id,
        purposeKey,
        true,
        representativeName || consent?.representative_name || '',
      )
      if (consentWriter.isLiveMode()) {
        setPurposeState(result.purposes)
        consentStorage.write(merchant.merchant_id, result.purposes)
        setRetryCount((n) => n + 1)
      } else {
        setPurposeState(
          consentStorage.resolve(merchant.merchant_id, consent, false),
        )
        recordConsentAudit(`Bật đồng ý: ${purpose.label}`)
      }
      setPendingConfirmKey(null)
      onConsentChanged?.()
      focusConsentSwitch(purposeKey)
    } catch (err: unknown) {
      setWriteError(
        err instanceof Error
          ? err.message
          : 'Không thể lưu trạng thái đồng ý xuống máy chủ.',
      )
    } finally {
      setSavingKey(null)
    }
  }

  const handleCancelConfirm = (purposeKey: ConsentPurposeKey) => {
    setPendingConfirmKey(null)
    focusConsentSwitch(purposeKey)
  }

  const handleRevoke = async (purposeKey: ConsentPurposeKey) => {
    if (isToggleDisabled || savingKey !== null) return
    const purpose = CONSENT_PURPOSES.find((p) => p.key === purposeKey)
    if (!purpose) return
    setSavingKey(purposeKey)
    setWriteError(null)
    try {
      const result = await consentWriter.recordConsent(
        merchant.merchant_id,
        purposeKey,
        false,
        representativeName || consent?.representative_name || '',
      )
      if (consentWriter.isLiveMode()) {
        setPurposeState(result.purposes)
        consentStorage.write(merchant.merchant_id, result.purposes)
        setRetryCount((n) => n + 1)
      } else {
        setPurposeState(
          consentStorage.resolve(merchant.merchant_id, consent, false),
        )
        recordConsentAudit(`Thu hồi đồng ý: ${purpose.label}`)
      }
      setPendingConfirmKey((prev) => (prev === purposeKey ? null : prev))
      onConsentChanged?.()
      focusConsentSwitch(purposeKey)
    } catch (err: unknown) {
      setWriteError(
        err instanceof Error
          ? err.message
          : 'Không thể thu hồi đồng ý trên máy chủ.',
      )
    } finally {
      setSavingKey(null)
    }
  }

  const totalAuditCount = localAuditLogs.length + auditLogs.length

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

      {!loading && (
        <>
          {/* Per-Purpose Consent Gate Controls (F-10) */}
          <section aria-label="Bật tắt đồng ý theo mục đích">
            <Card>
              <CardHeader>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <CardTitle className="flex items-center gap-2">
                    <ShieldCheck
                      className="size-4 shrink-0 text-[#0e7a5a]"
                      aria-hidden="true"
                    />
                    <h3 className="text-base font-semibold text-[#12231d]">
                      Quản lý đồng ý theo mục đích (Consent Gate)
                    </h3>
                  </CardTitle>
                  <Badge
                    variant="outline"
                    className={
                      consentWriter.isLiveMode()
                        ? 'border-surface-border bg-status-success-bg text-status-success-fg'
                        : 'border-amber-200 bg-amber-50 text-amber-900'
                    }
                  >
                    {t(
                      locale,
                      consentWriter.isLiveMode()
                        ? 'consent.persistedLiveBadge'
                        : 'consent.persistedMockBadge',
                    )}
                  </Badge>
                </div>
                <CardDescription>
                  Mặc định tắt cho đến khi cửa hàng xác nhận đồng ý theo từng mục
                  đích cụ thể. Có thể thu hồi bất kỳ lúc nào.
                </CardDescription>
              </CardHeader>

              <CardContent className="space-y-3">
                {writeError && (
                  <Alert
                    variant="destructive"
                    className="border-status-danger-fg/30 bg-status-danger-bg text-status-danger-fg"
                  >
                    <CircleAlert aria-hidden="true" />
                    <AlertDescription className="text-sm font-medium">
                      {writeError}
                    </AlertDescription>
                  </Alert>
                )}

                {isRmReadOnly && (
                  <Alert
                    role="note"
                    className="border-status-warning-fg/30 bg-status-warning-bg text-status-warning-fg"
                  >
                    <Lock className="size-4" aria-hidden="true" />
                    <AlertDescription className="text-sm font-medium">
                      {t(locale, 'consentModal.rmCannotGrant')}
                    </AlertDescription>
                  </Alert>
                )}
                {isApiConsentRevoked && (
                  <Alert
                    role="note"
                    className="border-red-300 bg-red-50 px-4 py-3 text-red-900"
                  >
                    <ShieldOff className="text-red-700" aria-hidden="true" />
                    <AlertDescription
                      id="consent-revoked-note"
                      className="text-sm font-medium text-red-900"
                    >
                      Bản ghi đồng ý đã bị thu hồi phía hệ thống — cần ký lại.
                    </AlertDescription>
                  </Alert>
                )}

                {!isApiConsentRevoked && consentError && (
                  <Alert
                    role="note"
                    className="border-amber-300 bg-amber-50 px-4 py-3 text-amber-950"
                  >
                    <ShieldOff className="text-amber-800" aria-hidden="true" />
                    <AlertDescription className="text-sm font-medium text-amber-950">
                      Không thể xác minh trạng thái đồng ý từ hệ thống — các công
                      tắc tạm khóa để tránh vượt qua trạng thái thu hồi.
                    </AlertDescription>
                  </Alert>
                )}

                {CONSENT_PURPOSES.map((purpose) => {
                  const isOn = !isConsentForcedOff && purposeState[purpose.key]
                  const isConfirming =
                    !isToggleDisabled && pendingConfirmKey === purpose.key
                  const labelId = `consent-purpose-label-${purpose.key}`
                  const descId = `consent-purpose-desc-${purpose.key}`

                  return (
                    <div
                      key={purpose.key}
                      className="space-y-3 rounded-[12px] border border-[#e3ede8] bg-[#f9fcfb] p-4"
                    >
                      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                        <div className="min-w-0 flex-1 space-y-1">
                          <p
                            id={labelId}
                            className="text-sm font-semibold text-[#12231d]"
                          >
                            {purpose.label}
                          </p>
                          <p
                            id={descId}
                            className="text-xs leading-relaxed text-[#6b7a74]"
                          >
                            {purpose.description}
                          </p>
                        </div>

                        <div className="flex shrink-0 flex-wrap items-center gap-2.5">
                          <span
                            className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                              isOn
                                ? 'bg-emerald-100 text-emerald-900'
                                : 'bg-[#eef2f0] text-[#455650]'
                            }`}
                          >
                            {isOn ? (
                              <CircleCheck
                                className="size-3.5 shrink-0"
                                aria-hidden="true"
                              />
                            ) : (
                              <ShieldOff
                                className="size-3.5 shrink-0"
                                aria-hidden="true"
                              />
                            )}
                            {isOn ? 'Đang bật' : 'Đang tắt'}
                          </span>

                          <button
                            id={`consent-switch-${purpose.key}`}
                            type="button"
                            role="switch"
                            aria-checked={isOn}
                            aria-labelledby={labelId}
                            aria-describedby={
                              isConsentForcedOff
                                ? `${descId} consent-revoked-note`
                                : descId
                            }
                            disabled={isToggleDisabled}
                            aria-disabled={isToggleDisabled || undefined}
                            onClick={() => handleToggleRequest(purpose.key)}
                            className={`relative inline-flex h-6 w-11 shrink-0 items-center rounded-full border-2 border-transparent transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#0e7a5a] ${
                              isToggleDisabled
                                ? 'cursor-not-allowed bg-[#c8d2ce] opacity-60'
                                : isOn
                                  ? 'cursor-pointer bg-[#0e7a5a]'
                                  : 'cursor-pointer bg-[#8a9a94]'
                            }`}
                          >
                            <span
                              aria-hidden="true"
                              className={`pointer-events-none inline-block size-5 rounded-full bg-white shadow transition-transform ${
                                isOn ? 'translate-x-5' : 'translate-x-0'
                              }`}
                            />
                          </button>

                          {isOn && !isRmReadOnly && (
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              disabled={savingKey !== null}
                              className="rounded-full border-red-200 text-red-800 hover:bg-red-50 hover:text-red-900"
                              onClick={() => void handleRevoke(purpose.key)}
                            >
                              Thu hồi
                            </Button>
                          )}
                        </div>
                      </div>

                      {isConfirming && (
                        <div
                          role="region"
                          aria-label={`Xác nhận bật đồng ý: ${purpose.label}`}
                          className="space-y-3 rounded-lg border border-[#bfe3d4] bg-white p-3.5"
                        >
                          <div className="flex items-start gap-2 text-sm text-[#12231d]">
                            <Lock
                              className="mt-0.5 size-4 shrink-0 text-[#0e7a5a]"
                              aria-hidden="true"
                            />
                            <p>
                              Xác nhận bật đồng ý cho mục đích{' '}
                              <strong className="font-semibold">
                                &ldquo;{purpose.label}&rdquo;
                              </strong>
                              ? Thao tác này{' '}
                              {consentWriter.isLiveMode()
                                ? 'sẽ được lưu vào Backend (merchant_consents) và ghi nhận vào nhật ký kiểm toán'
                                : 'sẽ được ghi nhận vào nhật ký kiểm toán (chế độ ngoại tuyến — chưa lưu Backend)'}{' '}
                              và bạn có thể bấm{' '}
                              <strong className="font-semibold">Thu hồi</strong>{' '}
                              bất cứ lúc nào.
                            </p>
                          </div>
                          <div className="flex flex-wrap items-center gap-2">
                            <Button
                              ref={confirmButtonRef}
                              type="button"
                              size="sm"
                              disabled={savingKey !== null}
                              className="rounded-full bg-[#0e7a5a] px-4 text-white hover:bg-[#0a5a43]"
                              onClick={() => void handleConfirmEnable(purpose.key)}
                            >
                              Xác nhận bật đồng ý
                            </Button>
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              className="rounded-full"
                              onClick={() => handleCancelConfirm(purpose.key)}
                            >
                              Hủy
                            </Button>
                          </div>
                        </div>
                      )}
                    </div>
                  )
                })}
              </CardContent>
            </Card>
          </section>

          {/* Existing Read-Only API Consent Record */}
          <section aria-label="Đồng ý chia sẻ dữ liệu doanh thu">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Hồ sơ đồng ý từ hệ thống ({merchant.merchant_id})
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
                    <CircleAlert aria-hidden="true" />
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
                        <CircleCheck
                          className="text-emerald-700"
                          aria-hidden="true"
                        />
                      ) : (
                        <TriangleAlert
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

          {/* Audit Timeline (Local Consent Rows on Top + Existing Read-Only API Rows) */}
          <section aria-label="Nhật ký kiểm toán">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Nhật ký kiểm toán (Audit timeline)
                  </h3>
                </CardTitle>
                <CardDescription>
                  Lịch sử thao tác đối soát, phê duyệt, bật/thu hồi đồng ý và mã
                  bản ghi nguồn liên quan.
                </CardDescription>
              </CardHeader>

              <CardContent className="space-y-3">
                {isRmReadOnly && (
                  <Alert className="border-surface-border bg-surface-subtle">
                    <ShieldCheck className="size-4 text-brand" aria-hidden="true" />
                    <AlertDescription className="text-xs text-ink-secondary">
                      {locale === 'en'
                        ? 'VPBank RM role operates in aggregate-only read mode; order-level audit entries are hidden for merchant data protection.'
                        : 'Vai trò RM VPBank hoạt động ở chế độ chỉ xem tổng hợp; nhật ký kiểm toán cấp từng đơn hàng được ẩn để bảo vệ dữ liệu chi tiết của cửa hàng.'}
                    </AlertDescription>
                  </Alert>
                )}

                {logsError && !isRmReadOnly && (
                  <Alert
                    variant="destructive"
                    className="border-destructive/40 bg-destructive/5"
                  >
                    <CircleAlert aria-hidden="true" />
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

                {logsNotFound && localAuditLogs.length === 0 && (
                  <p className="text-sm text-muted-foreground">
                    Chưa có dữ liệu mock cho cửa hàng này
                  </p>
                )}

                {!isRmReadOnly && !logsNotFound && !logsError && totalAuditCount === 0 && (
                  <p className="text-sm text-muted-foreground">
                    Chưa có bản ghi nhật ký kiểm toán nào cho cửa hàng này.
                  </p>
                )}

                {!isRmReadOnly && totalAuditCount > 0 && (
                  <ol className="flex flex-col gap-3 border-l-2 border-border pl-4">
                    {localAuditLogs.map((entry) => (
                      <li
                        key={entry.id}
                        className="space-y-2 rounded-lg border border-amber-300 bg-amber-50/70 p-3.5"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="font-mono text-xs text-muted-foreground">
                            {entry.at}
                          </span>
                          <div className="flex flex-wrap items-center gap-1.5">
                            <Badge
                              variant="outline"
                              className="border-amber-300 bg-amber-100 text-xs font-semibold text-amber-950"
                            >
                              chưa lưu Backend
                            </Badge>
                            <Badge
                              variant="outline"
                              className="bg-card font-mono text-xs font-semibold"
                            >
                              {entry.order_id}
                            </Badge>
                          </div>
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
                      </li>
                    ))}

                    {!logsNotFound &&
                      !logsError &&
                      auditLogs.map((entry, idx) => (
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
