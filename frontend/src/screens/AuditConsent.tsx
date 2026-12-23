import { useEffect, useRef, useState } from 'react'
import {
  CircleAlert,
  CircleCheck,
  Lock,
  ShieldCheck,
  ShieldOff,
  TriangleAlert,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import {
  useConsentStorage,
  useConsentWriter,
  useRevenueRepository,
} from '@/di/context'
import { t } from '@/domain/i18n'
import {
  formatActorDisplay,
  formatConsentPurposeDisplay,
} from '@/domain/storedTextDisplay'
import type {
  ActorRole,
  ConsentPurposeKey,
  ConsentState,
  ConsentStatus,
  Locale,
  Merchant,
  MerchantConsent,
} from '@/domain/types'
import { appendLocalAudit } from '@/lib/localAuditSession'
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

const CONSENT_STATUS_LABEL: Record<Locale, Record<ConsentStatus, string>> = {
  vi: {
    GRANTED: 'Đã cấp phép (GRANTED)',
    PENDING: 'Chờ xác nhận (PENDING)',
    REVOKED: 'Đã thu hồi (REVOKED)',
  },
  en: {
    GRANTED: 'Granted (GRANTED)',
    PENDING: 'Pending confirmation (PENDING)',
    REVOKED: 'Revoked (REVOKED)',
  },
}

const CONSENT_STATUS_BADGE_CLASS: Record<ConsentStatus, string> = {
  GRANTED: 'border-emerald-200 bg-emerald-100 text-emerald-900',
  PENDING: 'border-amber-200 bg-amber-100 text-amber-900',
  REVOKED: 'border-red-200 bg-red-100 text-red-900',
}

interface ConsentPurposeConfig {
  key: ConsentPurposeKey
  label: Record<Locale, string>
  description: Record<Locale, string>
}

const CONSENT_PURPOSES: readonly ConsentPurposeConfig[] = [
  {
    key: 'data_processing',
    label: {
      vi: 'Xử lý & kiểm tra dữ liệu CSV đối soát (data_processing)',
      en: 'CSV reconciliation data processing & validation (data_processing)',
    },
    description: {
      vi: 'Cho phép DOSANA đọc và kiểm tra cấu trúc file CSV (đơn hàng, sao kê, đối soát sàn, COD) cho cửa hàng — độc lập với AI và VPBank.',
      en: 'Allow DOSANA to read and validate CSV file structure (orders, bank statements, marketplace settlements, COD) for this shop — separate from AI and VPBank.',
    },
  },
  {
    key: 'ai_explanation',
    label: {
      vi: 'Cho AI đọc số liệu đã đối soát để giải thích (ai_explanation)',
      en: 'Allow AI to read reconciled metrics for explanations (ai_explanation)',
    },
    description: {
      vi: 'AI chỉ nhận số liệu tổng hợp đã ẩn danh PII để giải thích và soạn nháp — không tự thực thi hành động.',
      en: 'AI only receives PII-masked summary metrics to explain discrepancies and prepare drafts — it never executes actions automatically.',
    },
  },
  {
    key: 'vpbank_sharing',
    label: {
      vi: 'Chia sẻ tóm tắt dòng tiền cho VPBank (vpbank_sharing)',
      en: 'Share cashflow summary with VPBank (vpbank_sharing)',
    },
    description: {
      vi: 'Chỉ chia sẻ báo cáo tổng hợp đã đối soát cho RM VPBank (SC-7), không gồm thông tin cá nhân người mua hay danh sách giao dịch chi tiết.',
      en: 'Only shares reconciled aggregate reports with your VPBank RM (SC-7), excluding buyer personal data and order-level transaction lists.',
    },
  },
]

const LOCAL_ERROR_EN: Record<string, string> = {
  'Không thể tải thông tin đồng ý chia sẻ dữ liệu.':
    'Unable to load data sharing consent details.',
  'Không thể lưu trạng thái đồng ý xuống máy chủ.':
    'Unable to save consent status to the server.',
  'Không thể thu hồi đồng ý trên máy chủ.':
    'Unable to revoke consent on the server.',
}

function formatConsentError(message: string, locale: Locale): string {
  if (locale !== 'en') return message
  return LOCAL_ERROR_EN[message] ?? errorText(message, locale)
}

const COPY = {
  vi: {
    loading: (merchantId: string) =>
      `Đang tải trạng thái đồng ý chia sẻ dữ liệu của ${merchantId}...`,
    gateAria: 'Bật tắt đồng ý theo mục đích',
    gateTitle: 'Quản lý đồng ý theo mục đích (Consent Gate)',
    gateDesc:
      'Mặc định tắt cho đến khi cửa hàng xác nhận đồng ý theo từng mục đích cụ thể. Có thể thu hồi bất kỳ lúc nào.',
    revokedNote: 'Bản ghi đồng ý đã bị thu hồi phía hệ thống — cần ký lại.',
    errorLockedNote:
      'Không thể xác minh trạng thái đồng ý từ hệ thống — các công tắc tạm khóa để tránh vượt qua trạng thái thu hồi.',
    statusOn: 'Đang bật',
    statusOff: 'Đang tắt',
    revokeBtn: 'Thu hồi',
    confirmRegionAria: (label: string) => `Xác nhận bật đồng ý: ${label}`,
    confirmLead: 'Xác nhận bật đồng ý cho mục đích ',
    confirmMid: '? Thao tác này ',
    confirmLiveDetail:
      'sẽ được lưu vào Backend (merchant_consents) và ghi nhận vào nhật ký kiểm toán',
    confirmMockDetail:
      'sẽ được ghi nhận vào nhật ký kiểm toán (chế độ ngoại tuyến — chưa lưu Backend)',
    confirmRevokePrefix: ' và bạn có thể bấm ',
    confirmRevokeSuffix: ' bất cứ lúc nào.',
    confirmEnableBtn: 'Xác nhận bật đồng ý',
    cancelBtn: 'Hủy',
    recordAria: 'Đồng ý chia sẻ dữ liệu doanh thu',
    recordTitle: (merchantId: string) =>
      `Hồ sơ đồng ý từ hệ thống (${merchantId})`,
    notFound: 'Chưa có dữ liệu mock cho cửa hàng này',
    retryBtn: 'Thử lại',
    lendingGranted:
      'Lưu ý: Dữ liệu doanh thu chỉ được phép sử dụng cho mục đích cho vay khi trạng thái đồng ý là Đã cấp phép (GRANTED). Cửa hàng hiện đã cấp phép.',
    lendingNotGranted:
      'Dữ liệu doanh thu không được sử dụng cho mục đích cho vay cho đến khi trạng thái đồng ý là Đã cấp phép (GRANTED).',
    fieldStatus: 'Trạng thái đồng ý',
    fieldRepresentative: 'Người đại diện',
    fieldRecordedAt: 'Thời điểm ghi nhận',
    fieldPurpose: 'Mục đích sử dụng dữ liệu',
  },
  en: {
    loading: (merchantId: string) =>
      `Loading data sharing consent status for ${merchantId}...`,
    gateAria: 'Toggle consent by purpose',
    gateTitle: 'Manage consent by purpose (Consent Gate)',
    gateDesc:
      'Off by default until the shop confirms consent for each specific purpose. Can be revoked at any time.',
    revokedNote:
      'Consent record has been revoked at the system level — re-signing is required.',
    errorLockedNote:
      'Unable to verify consent status from the system — toggles are temporarily locked to prevent bypassing a revoked state.',
    statusOn: 'On',
    statusOff: 'Off',
    revokeBtn: 'Revoke',
    confirmRegionAria: (label: string) => `Confirm enabling consent: ${label}`,
    confirmLead: 'Confirm enabling consent for ',
    confirmMid: '? This action ',
    confirmLiveDetail:
      'will be saved to the Backend (merchant_consents) and recorded in the audit log',
    confirmMockDetail:
      'will be recorded in the audit log (offline mode — not saved to Backend)',
    confirmRevokePrefix: ', and you can click ',
    confirmRevokeSuffix: ' at any time.',
    confirmEnableBtn: 'Confirm and enable consent',
    cancelBtn: 'Cancel',
    recordAria: 'Revenue data sharing consent',
    recordTitle: (merchantId: string) => `System consent record (${merchantId})`,
    notFound: 'No sample data available for this shop yet',
    retryBtn: 'Retry',
    lendingGranted:
      'Note: Revenue data may only be used for lending purposes when consent status is Granted (GRANTED). This shop has currently granted consent.',
    lendingNotGranted:
      'Revenue data is not used for lending purposes until consent status is Granted (GRANTED).',
    fieldStatus: 'Consent status',
    fieldRepresentative: 'Representative',
    fieldRecordedAt: 'Recorded at',
    fieldPurpose: 'Data usage purpose',
  },
} as const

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

  const [loading, setLoading] = useState<boolean>(true)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [purposeState, setPurposeState] = useState<ConsentState>({
    data_processing: false,
    vpbank_sharing: false,
    ai_explanation: false,
  })
  const [pendingConfirmKey, setPendingConfirmKey] =
    useState<ConsentPurposeKey | null>(null)
  const confirmButtonRef = useRef<HTMLButtonElement | null>(null)

  useEffect(() => {
    if (pendingConfirmKey !== null) {
      confirmButtonRef.current?.focus()
    }
  }, [pendingConfirmKey])

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getConsent(merchant.merchant_id, controller.signal)
      .then((fetchedConsent) => {
        if (controller.signal.aborted) return
        setConsent(fetchedConsent)
        setConsentNotFound(false)
        setConsentError(null)
        setPurposeState(
          consentStorage.resolve(
            merchant.merchant_id,
            fetchedConsent,
            revenueRepo.isLiveMode(),
          ),
        )
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setConsent(null)
        const isMissing = err instanceof ApiError && err.status === 404
        if (isMissing) {
          setConsentNotFound(true)
          setConsentError(null)
          setPurposeState(
            consentStorage.resolve(
              merchant.merchant_id,
              null,
              revenueRepo.isLiveMode(),
            ),
          )
        } else {
          setConsentNotFound(false)
          setConsentError(
            err instanceof Error
              ? err.message
              : 'Không thể tải thông tin đồng ý chia sẻ dữ liệu.',
          )
          setPurposeState({
            data_processing: false,
            vpbank_sharing: false,
            ai_explanation: false,
          })
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, consentStorage, merchant.merchant_id, retryCount])

  const isApiConsentRevoked = consent?.status === 'REVOKED'
  const isRmReadOnly = actorRole === 'rm_vpbank'
  const isConsentForcedOff = isApiConsentRevoked || Boolean(consentError)
  const isToggleDisabled = isConsentForcedOff || isRmReadOnly
  const isVpbankSharingGranted =
    !isConsentForcedOff && purposeState.vpbank_sharing

  const handleRetry = () => {
    setLoading(true)
    setConsentNotFound(false)
    setConsentError(null)
    setRetryCount((n) => n + 1)
  }

  const recordConsentAudit = (action: string) => {
    const now = new Date()
    appendLocalAudit(merchant.merchant_id, {
      id: `local-${now.getTime()}-${Math.random().toString(36).slice(2, 7)}`,
      at: now.toISOString(),
      actor:
        consent?.representative_name?.trim() ||
        'Đại diện cửa hàng (phiên hiện tại)',
      action,
      order_id: 'CONSENT',
      source_record_ids: [],
      isLocal: true,
    })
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
        recordConsentAudit(`Bật đồng ý: ${purpose.label.vi}`)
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
        recordConsentAudit(`Thu hồi đồng ý: ${purpose.label.vi}`)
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

  const c = COPY[locale]

  return (
    <div className="space-y-4">
      <MockNotice locale={locale} />

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            {c.loading(merchant.merchant_id)}
          </CardContent>
        </Card>
      )}

      {!loading && (
        <>
          {/* Per-Purpose Consent Gate Controls (F-10) */}
          <section aria-label={c.gateAria}>
            <Card>
              <CardHeader>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <CardTitle className="flex items-center gap-2">
                    <ShieldCheck
                      className="size-4 shrink-0 text-[#0e7a5a]"
                      aria-hidden="true"
                    />
                    <h3 className="text-base font-semibold text-[#12231d]">
                      {c.gateTitle}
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
                <CardDescription>{c.gateDesc}</CardDescription>
              </CardHeader>

              <CardContent className="space-y-3">
                {writeError && (
                  <Alert
                    variant="destructive"
                    className="border-status-danger-fg/30 bg-status-danger-bg text-status-danger-fg"
                  >
                    <CircleAlert aria-hidden="true" />
                    <AlertDescription className="text-sm font-medium">
                      {formatConsentError(writeError, locale)}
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
                      {c.revokedNote}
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
                      {c.errorLockedNote}
                    </AlertDescription>
                  </Alert>
                )}

                {CONSENT_PURPOSES.map((purpose) => {
                  const isOn = !isConsentForcedOff && purposeState[purpose.key]
                  const isConfirming =
                    !isToggleDisabled && pendingConfirmKey === purpose.key
                  const labelId = `consent-purpose-label-${purpose.key}`
                  const descId = `consent-purpose-desc-${purpose.key}`
                  const purposeLabel = purpose.label[locale]
                  const purposeDescription = purpose.description[locale]

                  return (
                    <div
                      key={purpose.key}
                      className="space-y-3 rounded-[0.75rem] border border-[#e3ede8] bg-[#f9fcfb] p-4"
                    >
                      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                        <div className="min-w-0 flex-1 space-y-1">
                          <p
                            id={labelId}
                            className="text-sm font-semibold text-[#12231d]"
                          >
                            {purposeLabel}
                          </p>
                          <p
                            id={descId}
                            className="text-xs leading-relaxed text-[#6b7a74]"
                          >
                            {purposeDescription}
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
                            {isOn ? c.statusOn : c.statusOff}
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
                              {c.revokeBtn}
                            </Button>
                          )}
                        </div>
                      </div>

                      {isConfirming && (
                        <div
                          role="region"
                          aria-label={c.confirmRegionAria(purposeLabel)}
                          className="space-y-3 rounded-lg border border-[#bfe3d4] bg-white p-3.5"
                        >
                          <div className="flex items-start gap-2 text-sm text-[#12231d]">
                            <Lock
                              className="mt-0.5 size-4 shrink-0 text-[#0e7a5a]"
                              aria-hidden="true"
                            />
                            <p>
                              {c.confirmLead}
                              <strong className="font-semibold">
                                &ldquo;{purposeLabel}&rdquo;
                              </strong>
                              {c.confirmMid}
                              {consentWriter.isLiveMode()
                                ? c.confirmLiveDetail
                                : c.confirmMockDetail}
                              {c.confirmRevokePrefix}
                              <strong className="font-semibold">
                                {c.revokeBtn}
                              </strong>
                              {c.confirmRevokeSuffix}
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
                              {c.confirmEnableBtn}
                            </Button>
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              className="rounded-full"
                              onClick={() => handleCancelConfirm(purpose.key)}
                            >
                              {c.cancelBtn}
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
          <section aria-label={c.recordAria}>
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    {c.recordTitle(merchant.merchant_id)}
                  </h3>
                </CardTitle>
              </CardHeader>

              <CardContent className="space-y-4">
                {consentNotFound && (
                  <p className="text-sm text-muted-foreground">{c.notFound}</p>
                )}

                {consentError && (
                  <Alert
                    variant="destructive"
                    className="border-destructive/40 bg-destructive/5"
                  >
                    <CircleAlert aria-hidden="true" />
                    <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
                      <span>{formatConsentError(consentError, locale)}</span>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={handleRetry}
                      >
                        {c.retryBtn}
                      </Button>
                    </AlertDescription>
                  </Alert>
                )}

                {!consentNotFound && !consentError && consent && (
                  <>
                    <Alert
                      role="note"
                      className={
                        isVpbankSharingGranted
                          ? 'border-status-success-fg/30 bg-status-success-bg px-4 py-3 text-status-success-fg'
                          : 'border-status-warning-fg/30 bg-status-warning-bg px-4 py-3 text-status-warning-fg'
                      }
                    >
                      {isVpbankSharingGranted ? (
                        <CircleCheck
                          className="text-status-success-fg"
                          aria-hidden="true"
                        />
                      ) : (
                        <TriangleAlert
                          className="text-status-warning-fg"
                          aria-hidden="true"
                        />
                      )}
                      <AlertDescription
                        className={
                          isVpbankSharingGranted
                            ? 'text-sm font-medium text-status-success-fg'
                            : 'text-sm font-medium text-status-warning-fg'
                        }
                      >
                        {isVpbankSharingGranted
                          ? c.lendingGranted
                          : c.lendingNotGranted}
                      </AlertDescription>
                    </Alert>

                    <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                      <div className="space-y-1">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          {c.fieldStatus}
                        </dt>
                        <dd>
                          <Badge
                            variant="outline"
                            className={
                              CONSENT_STATUS_BADGE_CLASS[consent.status] ?? ''
                            }
                          >
                            {CONSENT_STATUS_LABEL[locale][consent.status] ??
                              consent.status}
                          </Badge>
                        </dd>
                      </div>
                      <div className="space-y-0.5">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          {c.fieldRepresentative}
                        </dt>
                        <dd className="text-sm font-semibold">
                          {formatActorDisplay(consent.representative_name, locale)}
                        </dd>
                      </div>
                      <div className="space-y-0.5">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          {c.fieldRecordedAt}
                        </dt>
                        <dd className="font-mono text-xs font-semibold">
                          {consent.at}
                        </dd>
                      </div>
                      <div className="space-y-0.5 sm:col-span-2 lg:col-span-3">
                        <dt className="text-xs font-semibold text-muted-foreground">
                          {c.fieldPurpose}
                        </dt>
                        <dd className="text-sm font-semibold">
                          {formatConsentPurposeDisplay(consent.purpose, locale)}
                        </dd>
                      </div>
                    </dl>
                  </>
                )}
              </CardContent>
            </Card>
          </section>
        </>
      )}
    </div>
  )
}
