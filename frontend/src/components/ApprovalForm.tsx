import { useEffect, useId, useState } from 'react'
import {
  CheckCircle2,
  CircleAlert,
  CircleCheck,
  Lock,
  ShieldCheck,
  UserCheck,
  Users,
} from 'lucide-react'
import { useOperationsRepository } from '@/di/context'
import {
  MAKER_CHECKER_THRESHOLD_VND,
  canManualCloseOrder,
  defaultApprovalPolicy,
  requiresSecondApprover,
  sameApprover,
  validateManualCloseReason,
} from '@/domain/approval'
import { t } from '@/domain/i18n'
import { formatVnd } from '@/domain/rootCauses'
import type {
  ActorRole,
  ApprovalLevel,
  ApprovalPolicy,
  ApprovalStatus,
  BusinessType,
  Locale,
  MerchantApprover,
  OrderOpsState,
} from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

export interface ApprovalFormProps {
  orderId?: string
  merchantId?: string
  businessType?: BusinessType
  rootCauseCode?: string
  amount_vnd: number
  changes_books: boolean
  approval_level: ApprovalLevel
  actorRole?: ActorRole
  actorDisplayName?: string
  locale?: Locale
  onStateChanged?: () => void
}

const APPROVAL_STATUS_LABEL_VI: Record<ApprovalStatus, string> = {
  NONE: 'Không cần duyệt',
  PROPOSED: 'Đã đề xuất',
  PENDING_APPROVAL: 'Chờ phê duyệt',
  APPROVED: 'Đã duyệt',
  REJECTED: 'Từ chối',
}

const APPROVAL_STATUS_LABEL_EN: Record<ApprovalStatus, string> = {
  NONE: 'No approval required',
  PROPOSED: 'Proposed',
  PENDING_APPROVAL: 'Pending approval',
  APPROVED: 'Approved',
  REJECTED: 'Rejected',
}

function approvalStatusLabel(status: ApprovalStatus, locale: Locale): string {
  return locale === 'en'
    ? (APPROVAL_STATUS_LABEL_EN[status] ?? status)
    : (APPROVAL_STATUS_LABEL_VI[status] ?? status)
}

function makeIdempotencyKey(orderId: string, tag: string): string {
  return `idem-${orderId}-${tag}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`
}

function isForbiddenRmName(name: string): boolean {
  const norm = name.normalize('NFC').replace(/\s+/g, ' ').trim().toLowerCase()
  return /(?:^|[^a-z0-9])rm(?:$|[^a-z0-9])/.test(norm) || norm.includes('vpbank')
}

function buildDefaultApprovers(
  businessType: BusinessType,
  actorDisplayName: string,
  actorRole: ActorRole,
): MerchantApprover[] {
  const list: MerchantApprover[] = []
  const add = (
    displayName: string,
    roleLabel: string,
    isCurrentUser = false,
  ) => {
    const cleaned = displayName.trim()
    if (!cleaned || isForbiddenRmName(cleaned)) return
    if (list.some((item) => sameApprover(item.display_name, cleaned))) return
    list.push({
      id: `apr-default-${list.length + 1}`,
      display_name: cleaned,
      role_label: roleLabel,
      is_current_user: isCurrentUser,
    })
  }
  if (actorRole !== 'rm_vpbank') {
    add(
      actorDisplayName,
      actorRole === 'accountant'
        ? 'Kế toán'
        : businessType === 'company'
          ? 'Giám đốc SME'
          : 'Chủ hộ kinh doanh',
      true,
    )
  }
  if (businessType === 'company') {
    add('Giám đốc doanh nghiệp SME', 'Chủ doanh nghiệp')
    add('Kế toán trưởng', 'Kế toán')
    add('Kế toán viên', 'Kế toán')
  } else {
    add('Chủ hộ kinh doanh', 'Chủ cửa hàng')
    add('Quản lý cửa hàng', 'Quản lý')
    add('Kế toán viên', 'Kế toán')
  }
  return list
}

export function ApprovalForm({
  orderId = 'ORD-DEMO',
  merchantId = 'MCH-018',
  businessType = 'household',
  rootCauseCode = 'SETTLEMENT_LATE',
  amount_vnd,
  changes_books,
  approval_level,
  actorRole = 'merchant_owner',
  actorDisplayName = 'Chủ cửa hàng',
  locale = 'vi',
  onStateChanged,
}: ApprovalFormProps) {
  const opsRepo = useOperationsRepository()
  const idPrefix = useId()

  const [opsState, setOpsState] = useState<OrderOpsState | null>(null)
  const [loadingState, setLoadingState] = useState<boolean>(true)
  const [policyBusy, setPolicyBusy] = useState<boolean>(false)
  const [submitBusy, setSubmitBusy] = useState<boolean>(false)
  const [submitError, setSubmitError] = useState<string | null>(null)
  const [statusMessage, setStatusMessage] = useState<string | null>(null)

  const tenantScopeKey = `${merchantId}::${businessType}::${actorDisplayName}::${actorRole}`
  const [trackedTenantKey, setTrackedTenantKey] = useState<string>(tenantScopeKey)
  const [approverOptions, setApproverOptions] = useState<MerchantApprover[]>(
    () => buildDefaultApprovers(businessType, actorDisplayName, actorRole),
  )
  const [approver1, setApprover1] = useState<string>(
    () =>
      buildDefaultApprovers(businessType, actorDisplayName, actorRole)[0]
        ?.display_name ?? '',
  )
  const [approver2, setApprover2] = useState<string>('')

  if (trackedTenantKey !== tenantScopeKey) {
    const defaults = buildDefaultApprovers(
      businessType,
      actorDisplayName,
      actorRole,
    )
    setTrackedTenantKey(tenantScopeKey)
    setApproverOptions(defaults)
    setApprover1(defaults[0]?.display_name ?? '')
    setApprover2('')
  }

  const [closeReason, setCloseReason] = useState<string>('')
  const [closeStep2Confirmed, setCloseStep2Confirmed] = useState<boolean>(false)
  const [closeBusy, setCloseBusy] = useState<boolean>(false)
  const [closeError, setCloseError] = useState<string | null>(null)

  const [reloadNonce, setReloadNonce] = useState<number>(0)

  useEffect(() => {
    const controller = new AbortController()
    opsRepo
      .getOrderOpsState(
        orderId,
        {
          merchant_id: merchantId,
          business_type: businessType,
          open_exposure_vnd: amount_vnd,
          approval_level,
          changes_books,
          root_cause_code: rootCauseCode,
        },
        controller.signal,
      )
      .then((state) => {
        if (!controller.signal.aborted) {
          setOpsState(state)
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setOpsState(null)
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoadingState(false)
        }
      })
    return () => controller.abort()
  }, [
    opsRepo,
    orderId,
    merchantId,
    businessType,
    amount_vnd,
    approval_level,
    changes_books,
    rootCauseCode,
    reloadNonce,
  ])

  useEffect(() => {
    const controller = new AbortController()
    opsRepo
      .listApprovers(merchantId, {
        businessType,
        currentUserName: actorDisplayName,
        currentUserRole: actorRole,
        signal: controller.signal,
      })
      .then((rawList) => {
        if (controller.signal.aborted) return
        const validList = rawList.filter(
          (item) =>
            item.display_name.trim().length > 0 &&
            !isForbiddenRmName(item.display_name),
        )
        const resolved =
          validList.length > 0
            ? validList
            : buildDefaultApprovers(businessType, actorDisplayName, actorRole)
        setApproverOptions(resolved)
        const nextDefault1 =
          resolved.find((item) => item.is_current_user)?.display_name ??
          resolved[0]?.display_name ??
          ''
        setApprover1((prev) =>
          prev && resolved.some((item) => item.display_name === prev)
            ? prev
            : nextDefault1,
        )
        setApprover2((prev) =>
          prev && resolved.some((item) => item.display_name === prev)
            ? prev
            : '',
        )
      })
      .catch(() => {
        // Keep tenant fallback options on transient error
      })
    return () => controller.abort()
  }, [opsRepo, merchantId, businessType, actorDisplayName, actorRole, reloadNonce])

  const effectivePolicy: ApprovalPolicy =
    opsState?.approval_policy ?? defaultApprovalPolicy(businessType)
  const effectiveStatus =
    opsState?.approval_status ?? (approval_level === 0 ? 'NONE' : 'PROPOSED')
  const isManuallyClosed = Boolean(opsState?.manually_closed)
  const isApproved = effectiveStatus === 'APPROVED'
  const priorStep1Record =
    effectiveStatus === 'PENDING_APPROVAL'
      ? ([...(opsState?.approvals ?? [])]
          .reverse()
          .find((item) => item.status === 'PENDING_APPROVAL' && item.step === 1) ??
        null)
      : null
  const priorStep1 = priorStep1Record !== null

  const policyRequiresSecond = requiresSecondApprover(amount_vnd, changes_books)
  const needsSecond = approval_level === 2 || policyRequiresSecond

  const lockedDualMaker =
    effectivePolicy === 'DUAL_CONTROL' &&
    needsSecond &&
    priorStep1Record?.approver_1?.trim()
      ? priorStep1Record.approver_1.trim()
      : null
  const effectiveApprover1 = lockedDualMaker ?? approver1
  const safeApproverOptions = approverOptions.filter(
    (item) => item.display_name.trim().length > 0,
  )
  const approver1Options: MerchantApprover[] =
    lockedDualMaker &&
    !safeApproverOptions.some((item) =>
      sameApprover(item.display_name, lockedDualMaker),
    )
      ? [
          {
            id: 'apr-locked-maker',
            display_name: lockedDualMaker,
            role_label: 'Maker (Bước 1)',
            is_current_user: false,
          },
          ...safeApproverOptions,
        ]
      : safeApproverOptions

  const manualCloseEligibility = canManualCloseOrder(
    { root_cause_code: rootCauseCode, open_exposure_vnd: amount_vnd },
    actorRole,
    isManuallyClosed,
  )

  if (approval_level === 0 && !policyRequiresSecond) {
    return (
      <Alert
        role="status"
        className="border-surface-border bg-status-success-bg px-4 py-3 text-status-success-fg"
      >
        <CircleCheck className="size-4 text-status-success-fg" aria-hidden="true" />
        <AlertDescription className="font-semibold text-status-success-fg">
          Không cần hành động — chờ hết hạn
        </AlertDescription>
      </Alert>
    )
  }

  const trimmed1 = effectiveApprover1.trim()
  const trimmed2 = approver2.trim()
  const isDuplicateApprover =
    effectivePolicy === 'DUAL_CONTROL' &&
    needsSecond &&
    sameApprover(effectiveApprover1, approver2)

  const canSubmitDualControl =
    trimmed1.length > 0 &&
    (!needsSecond || (trimmed2.length > 0 && !isDuplicateApprover))

  const canToggleHouseholdPolicy =
    actorRole === 'merchant_owner' &&
    (opsState?.business_type ?? businessType) === 'household'

  const handleTogglePolicy = async () => {
    if (!canToggleHouseholdPolicy || policyBusy) return
    const nextPolicy: ApprovalPolicy =
      effectivePolicy === 'SOLE_OWNER_2STEP'
        ? 'DUAL_CONTROL'
        : 'SOLE_OWNER_2STEP'
    setPolicyBusy(true)
    setSubmitError(null)
    try {
      await opsRepo.updatePolicy(merchantId, nextPolicy)
      setReloadNonce((n) => n + 1)
    } catch (err: unknown) {
      setSubmitError(
        err instanceof Error
          ? err.message
          : 'Không thể thay đổi chính sách phê duyệt.',
      )
    } finally {
      setPolicyBusy(false)
    }
  }

  const handleSubmitSoleOwner = async (step: 1 | 2) => {
    if (submitBusy || isApproved || isManuallyClosed) return
    setSubmitBusy(true)
    setSubmitError(null)
    setStatusMessage(null)
    try {
      const record = await opsRepo.submitApproval(
        orderId,
        {
          action: 'APPROVE',
          approver_1: trimmed1 || actorDisplayName,
          step,
          expected_exposure_vnd: amount_vnd,
          idempotency_key: makeIdempotencyKey(orderId, `sole-step${step}`),
        },
        {
          merchant_id: merchantId,
          business_type: businessType,
          changes_books,
          approval_level,
          root_cause_code: rootCauseCode,
        },
      )
      setStatusMessage(
        record.status === 'APPROVED'
          ? t(locale, 'ops.approvedBanner')
          : t(locale, 'ops.step1DoneNotice'),
      )
      setReloadNonce((n) => n + 1)
      onStateChanged?.()
    } catch (err: unknown) {
      setSubmitError(
        err instanceof Error ? err.message : 'Không thể ghi nhận phê duyệt.',
      )
    } finally {
      setSubmitBusy(false)
    }
  }

  const handleSubmitDualControl = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!canSubmitDualControl || submitBusy || isApproved || isManuallyClosed) {
      return
    }
    setSubmitBusy(true)
    setSubmitError(null)
    setStatusMessage(null)
    try {
      const record = await opsRepo.submitApproval(
        orderId,
        {
          action: 'APPROVE',
          approver_1: trimmed1,
          approver_2: needsSecond ? trimmed2 : null,
          expected_exposure_vnd: amount_vnd,
          idempotency_key: makeIdempotencyKey(orderId, 'dual'),
        },
        {
          merchant_id: merchantId,
          business_type: businessType,
          changes_books,
          approval_level,
          root_cause_code: rootCauseCode,
        },
      )
      setStatusMessage(
        record.status === 'APPROVED'
          ? t(locale, 'ops.approvedBanner')
          : 'Đã ghi nhận bước 1, chờ người duyệt 2.',
      )
      setApprover2('')
      setReloadNonce((n) => n + 1)
      onStateChanged?.()
    } catch (err: unknown) {
      setSubmitError(
        err instanceof Error ? err.message : 'Không thể ghi nhận phê duyệt.',
      )
    } finally {
      setSubmitBusy(false)
    }
  }

  const handleManualClose = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!manualCloseEligibility.allowed || closeBusy) return
    const validationErr = validateManualCloseReason(closeReason)
    if (validationErr) {
      setCloseError(validationErr)
      return
    }
    if (manualCloseEligibility.requiresStep2 && !closeStep2Confirmed) {
      setCloseError(
        'Vui lòng tích xác nhận bước 2 cho đơn lệch vượt 1.000.000 ₫.',
      )
      return
    }
    setCloseBusy(true)
    setCloseError(null)
    try {
      await opsRepo.manualCloseOrder(
        orderId,
        {
          reason: closeReason.trim(),
          confirmed_step2: closeStep2Confirmed,
          expected_exposure_vnd: amount_vnd,
        },
        {
          merchant_id: merchantId,
          root_cause_code: rootCauseCode,
          open_exposure_vnd: amount_vnd,
          actor_label: `${actorRole}:${actorDisplayName}`,
        },
      )
      setCloseReason('')
      setCloseStep2Confirmed(false)
      setReloadNonce((n) => n + 1)
      onStateChanged?.()
    } catch (err: unknown) {
      setCloseError(
        err instanceof Error ? err.message : 'Không thể đóng thủ công hồ sơ.',
      )
    } finally {
      setCloseBusy(false)
    }
  }

  const exceedsThreshold = Math.abs(amount_vnd) > MAKER_CHECKER_THRESHOLD_VND
  const approver1Id = `${idPrefix}-approver-1`
  const approver2Id = `${idPrefix}-approver-2`
  const approver2ErrorId = `${idPrefix}-approver-2-error`
  const closeReasonId = `${idPrefix}-manual-close-reason`

  return (
    <div className="space-y-4">
      {/* Server-governed Policy Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-surface-border bg-surface-subtle px-3 py-2 text-xs">
        <div className="flex items-center gap-1.5 text-ink">
          <ShieldCheck className="size-3.5 text-brand" aria-hidden="true" />
          <span className="font-medium text-ink-muted">
            {t(locale, 'ops.policyLabel')}:
          </span>
          <Badge
            variant="outline"
            className="border-surface-border bg-card text-[11px] font-semibold text-brand-dark"
          >
            {effectivePolicy === 'SOLE_OWNER_2STEP'
              ? t(locale, 'ops.policySoleOwner')
              : t(locale, 'ops.policyDualControl')}
          </Badge>
        </div>
        {canToggleHouseholdPolicy && !isApproved && !isManuallyClosed && (
          <Button
            type="button"
            variant="ghost"
            size="xs"
            disabled={policyBusy}
            onClick={() => void handleTogglePolicy()}
            className="text-brand-dark hover:bg-surface-hover"
          >
            {t(locale, 'ops.switchPolicy')}
          </Button>
        )}
      </div>

      {/* Closed or Approved Banner */}
      {isManuallyClosed && opsState?.closure && (
        <Alert
          role="status"
          className="border-surface-border bg-status-info-bg text-status-info-fg"
        >
          <Lock className="size-4 shrink-0" aria-hidden="true" />
          <AlertDescription className="space-y-1 text-xs">
            <p className="font-semibold">{t(locale, 'ops.manualClosedBanner')}</p>
            <p className="text-ink-secondary">
              Lý do: {opsState.closure.reason} ·{' '}
              <span className="font-mono tabular-nums">
                {opsState.closure.closed_at}
              </span>
            </p>
          </AlertDescription>
        </Alert>
      )}

      {!isManuallyClosed && isApproved && (
        <Alert
          role="status"
          className="border-surface-border bg-status-success-bg text-status-success-fg"
        >
          <CheckCircle2 className="size-4 shrink-0" aria-hidden="true" />
          <AlertDescription className="text-xs font-semibold">
            {t(locale, 'ops.approvedBanner')}
          </AlertDescription>
        </Alert>
      )}

      {submitError && (
        <Alert variant="destructive" className="border-destructive/40 bg-card">
          <CircleAlert className="size-4" aria-hidden="true" />
          <AlertDescription className="text-xs">{submitError}</AlertDescription>
        </Alert>
      )}

      {statusMessage && !isApproved && (
        <Alert
          role="status"
          aria-live="polite"
          className="border-surface-border bg-status-warning-bg text-status-warning-fg"
        >
          <UserCheck className="size-4 shrink-0" aria-hidden="true" />
          <AlertDescription className="text-xs font-medium">
            {statusMessage}
          </AlertDescription>
        </Alert>
      )}

      {/* Approval Form (hidden when already approved or manually closed) */}
      {!loadingState && !isApproved && !isManuallyClosed && (
        <>
          {effectivePolicy === 'SOLE_OWNER_2STEP' ? (
            <div className="space-y-3 rounded-xl border border-surface-border bg-card p-3.5">
              <div className="flex items-start gap-2 text-xs text-ink-secondary">
                <UserCheck
                  className="mt-0.5 size-4 shrink-0 text-brand"
                  aria-hidden="true"
                />
                <p>
                  {needsSecond ? (
                    <>
                      <strong>Chủ hộ xác nhận 2 bước:</strong> Sai lệch{' '}
                      <span className="font-semibold text-ink tabular-nums">
                        {formatVnd(amount_vnd)}
                      </span>{' '}
                      {exceedsThreshold ? '(> 1.000.000 ₫)' : ''}{' '}
                      {changes_books ? 'có ảnh hưởng sổ sách' : ''} yêu cầu xác
                      nhận 2 bước riêng biệt (Bước 1 → Bước 2) kèm Audit Log.
                    </>
                  ) : (
                    <>
                      Xác nhận duyệt cấp 1 cho sai lệch{' '}
                      <span className="font-semibold text-ink tabular-nums">
                        {formatVnd(amount_vnd)}
                      </span>
                      .
                    </>
                  )}
                </p>
              </div>

              <div className="space-y-1.5">
                <Label
                  htmlFor={approver1Id}
                  className="text-xs font-semibold text-ink-secondary"
                >
                  {locale === 'en'
                    ? 'Approver (Store Owner)'
                    : 'Người xác nhận (Chủ cửa hàng)'}
                </Label>
                <Select value={approver1} onValueChange={setApprover1}>
                  <SelectTrigger
                    id={approver1Id}
                    className="h-9 w-full bg-card text-xs"
                  >
                    <SelectValue
                      placeholder={
                        locale === 'en'
                          ? 'Select approver'
                          : 'Chọn người xác nhận'
                      }
                    />
                  </SelectTrigger>
                  <SelectContent>
                    {safeApproverOptions.map((item) => (
                      <SelectItem key={item.id} value={item.display_name}>
                        <span>{item.display_name}</span>
                        <span className="ml-1.5 text-[11px] text-ink-muted">
                          ({item.role_label})
                        </span>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {actorRole !== 'merchant_owner' ? (
                <p className="text-xs font-medium text-status-warning-fg">
                  Chế độ chủ hộ xác nhận 2 bước yêu cầu tài khoản Chủ cửa hàng
                  xác nhận.
                </p>
              ) : needsSecond ? (
                <div className="flex flex-wrap gap-2">
                  {!priorStep1 ? (
                    <Button
                      type="button"
                      size="sm"
                      disabled={submitBusy || !trimmed1}
                      onClick={() => void handleSubmitSoleOwner(1)}
                    >
                      {t(locale, 'ops.step1Btn')}
                    </Button>
                  ) : (
                    <Button
                      type="button"
                      size="sm"
                      disabled={submitBusy || !trimmed1}
                      onClick={() => void handleSubmitSoleOwner(2)}
                    >
                      {t(locale, 'ops.step2Btn')}
                    </Button>
                  )}
                </div>
              ) : (
                <Button
                  type="button"
                  size="sm"
                  disabled={submitBusy || !trimmed1}
                  onClick={() => void handleSubmitSoleOwner(1)}
                >
                  Xác nhận phê duyệt
                </Button>
              )}
            </div>
          ) : (
            <div className="space-y-3">
              {needsSecond && (
                <Alert
                  role="note"
                  className="border-surface-border bg-status-warning-bg px-3.5 py-2.5 text-status-warning-fg"
                >
                  <Users className="size-4 shrink-0" aria-hidden="true" />
                  <AlertDescription className="text-xs">
                    <strong>Maker–Checker (2 người duyệt độc lập):</strong> Sai
                    lệch{' '}
                    <span className="font-semibold tabular-nums">
                      {formatVnd(amount_vnd)}
                    </span>{' '}
                    yêu cầu 2 người duyệt khác nhau xác nhận.
                  </AlertDescription>
                </Alert>
              )}

              <form
                className="flex flex-col gap-3"
                noValidate
                onSubmit={(e) => void handleSubmitDualControl(e)}
              >
                <div className="space-y-1.5">
                  <Label
                    htmlFor={approver1Id}
                    className="text-xs font-semibold text-ink-secondary"
                  >
                    {locale === 'en'
                      ? 'Approver 1 (Maker)'
                      : 'Người duyệt 1 (Maker)'}{' '}
                    <span aria-hidden="true">*</span>
                  </Label>
                  <Select
                    value={effectiveApprover1}
                    disabled={Boolean(lockedDualMaker)}
                    onValueChange={(next) => {
                      setApprover1(next)
                      if (sameApprover(next, approver2)) {
                        setApprover2('')
                      }
                    }}
                  >
                    <SelectTrigger
                      id={approver1Id}
                      className="h-9 w-full bg-card text-xs"
                    >
                      <SelectValue
                        placeholder={
                          locale === 'en'
                            ? 'Select Maker from tenant'
                            : 'Chọn người duyệt 1 cùng cửa hàng'
                        }
                      />
                    </SelectTrigger>
                    <SelectContent>
                      {approver1Options.map((item) => (
                        <SelectItem key={item.id} value={item.display_name}>
                          <span>{item.display_name}</span>
                          <span className="ml-1.5 text-[11px] text-ink-muted">
                            ({item.role_label})
                          </span>
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {needsSecond && (
                  <div className="space-y-1.5">
                    <Label
                      htmlFor={approver2Id}
                      className="text-xs font-semibold text-ink-secondary"
                    >
                      {locale === 'en'
                        ? 'Approver 2 (Checker)'
                        : 'Người duyệt 2 (Checker)'}{' '}
                      <span aria-hidden="true">*</span>
                    </Label>
                    <Select
                      value={approver2}
                      onValueChange={setApprover2}
                    >
                      <SelectTrigger
                        id={approver2Id}
                        aria-invalid={isDuplicateApprover}
                        aria-describedby={
                          isDuplicateApprover ? approver2ErrorId : undefined
                        }
                        className="h-9 w-full bg-card text-xs"
                      >
                        <SelectValue
                          placeholder={
                            locale === 'en'
                              ? 'Select a different Checker'
                              : 'Chọn người duyệt 2 khác Maker'
                          }
                        />
                      </SelectTrigger>
                      <SelectContent>
                        {safeApproverOptions
                          .filter(
                            (item) =>
                              !sameApprover(item.display_name, effectiveApprover1),
                          )
                          .map((item) => (
                            <SelectItem key={item.id} value={item.display_name}>
                              <span>{item.display_name}</span>
                              <span className="ml-1.5 text-[11px] text-ink-muted">
                                ({item.role_label})
                              </span>
                            </SelectItem>
                          ))}
                      </SelectContent>
                    </Select>
                    {isDuplicateApprover && (
                      <p
                        id={approver2ErrorId}
                        className="text-xs font-medium text-status-danger-fg"
                        role="alert"
                      >
                        Tên người duyệt 2 phải khác Tên người duyệt 1.
                      </p>
                    )}
                  </div>
                )}

                <Button
                  type="submit"
                  size="sm"
                  disabled={!canSubmitDualControl || submitBusy}
                >
                  {submitBusy
                    ? 'Đang lưu phê duyệt...'
                    : opsRepo.isLiveMode()
                      ? 'Ghi nhận phê duyệt (Backend)'
                      : 'Ghi nhận phê duyệt (Demo)'}
                </Button>
              </form>
            </div>
          )}
        </>
      )}

      {/* Persisted Approvals History */}
      {opsState && opsState.approvals.length > 0 && (
        <div
          className="space-y-2 border-t border-surface-border-subtle pt-3"
          aria-label="Lịch sử phê duyệt đơn hàng"
        >
          <h4 className="text-xs font-semibold text-ink-muted">
            Lịch sử phê duyệt ({opsState.approvals.length})
          </h4>
          <ul className="space-y-1.5">
            {opsState.approvals.map((record) => (
              <li
                key={record.approval_id}
                className="flex flex-wrap items-baseline justify-between gap-2 rounded-lg border border-surface-border-subtle bg-surface-subtle px-3 py-2 text-xs"
              >
                <div className="space-y-0.5">
                  <span className="font-semibold text-ink">
                    Bước {record.step} · {approvalStatusLabel(record.status, locale)}
                  </span>
                  <p className="text-ink-secondary">
                    Người duyệt 1: <strong>{record.approver_1}</strong>
                    {record.approver_2 ? (
                      <>
                        {' · '}Người duyệt 2:{' '}
                        <strong>{record.approver_2}</strong>
                      </>
                    ) : null}
                  </p>
                </div>
                <span className="font-mono text-[11px] text-ink-muted tabular-nums">
                  {record.created_at}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Guarded Manual Case Closure Section */}
      {!isManuallyClosed && (
        <div className="space-y-2.5 border-t border-surface-border-subtle pt-3">
          <h4 className="text-xs font-semibold text-ink">
            {t(locale, 'ops.manualCloseTitle')}
          </h4>
          {!manualCloseEligibility.allowed ? (
            <p className="rounded-lg border border-surface-border-subtle bg-surface-subtle px-3 py-2 text-xs text-ink-muted">
              {manualCloseEligibility.reason}
            </p>
          ) : (
            <form
              className="space-y-2.5"
              onSubmit={(e) => void handleManualClose(e)}
            >
              <p className="text-[11.5px] text-ink-muted">
                {t(locale, 'ops.manualCloseNotice')}
              </p>
              <div className="space-y-1">
                <Label
                  htmlFor={closeReasonId}
                  className="text-xs font-medium text-ink-secondary"
                >
                  {t(locale, 'ops.manualCloseReasonLabel')}
                </Label>
                <Input
                  id={closeReasonId}
                  type="text"
                  className="h-9 bg-card text-xs"
                  placeholder={t(locale, 'ops.manualCloseReasonPlaceholder')}
                  value={closeReason}
                  onChange={(e) => {
                    setCloseReason(e.target.value)
                    if (closeError) setCloseError(null)
                  }}
                />
              </div>

              {manualCloseEligibility.requiresStep2 && (
                <label className="flex cursor-pointer items-start gap-2 rounded-lg border border-surface-border bg-status-warning-bg/60 p-2 text-xs text-status-warning-fg">
                  <input
                    type="checkbox"
                    checked={closeStep2Confirmed}
                    onChange={(e) => setCloseStep2Confirmed(e.target.checked)}
                    className="mt-0.5 size-3.5 accent-brand"
                  />
                  <span>{t(locale, 'ops.manualCloseStep2Check')}</span>
                </label>
              )}

              {closeError && (
                <p role="alert" className="text-xs font-medium text-status-danger-fg">
                  {closeError}
                </p>
              )}

              <Button
                type="submit"
                variant="outline"
                size="sm"
                disabled={closeBusy || closeReason.trim().length < 5}
                className="border-surface-border text-ink hover:bg-surface-hover"
              >
                {closeBusy
                  ? 'Đang đóng hồ sơ...'
                  : t(locale, 'ops.manualCloseBtn')}
              </Button>
            </form>
          )}
        </div>
      )}
    </div>
  )
}
