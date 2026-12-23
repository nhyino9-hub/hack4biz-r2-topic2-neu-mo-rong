import type { ActorRole, ApprovalPolicy, BusinessType, Locale } from './types.ts'

export const MAKER_CHECKER_THRESHOLD_VND = 1_000_000
export const MANUAL_CLOSE_MIN_REASON_LENGTH = 5
export const MANUAL_CLOSE_MAX_REASON_LENGTH = 500
export const DEFAULT_AS_OF_DATE = '2026-12-02'

export const MANUAL_CLOSE_FORBIDDEN_ROOT_CAUSES = [
  'IN_TRANSIT',
  'NONE',
  'DUPLICATE_CAPTURE',
  'CANCEL_NOT_REFUNDED',
] as const

export function requiresSecondApprover(
  amount: number,
  changesBooks: boolean,
): boolean {
  if (!Number.isFinite(amount)) return true
  return Math.abs(amount) > MAKER_CHECKER_THRESHOLD_VND || changesBooks
}

function normalizeApproverName(name: string): string {
  return name
    .normalize('NFC')
    .replace(/\p{Cf}+/gu, '')
    .trim()
    .replace(/\s+/g, ' ')
    .toLocaleLowerCase('vi')
}

export function sameApprover(a: string, b: string): boolean {
  const normA = normalizeApproverName(a)
  const normB = normalizeApproverName(b)
  return normA.length > 0 && normA === normB
}

export function defaultApprovalPolicy(
  businessType: BusinessType,
): ApprovalPolicy {
  return businessType === 'household' ? 'SOLE_OWNER_2STEP' : 'DUAL_CONTROL'
}

export interface ManualCloseEligibility {
  allowed: boolean
  reason: string | null
  requiresStep2: boolean
}

export function canManualCloseOrder(
  order: { root_cause_code: string; open_exposure_vnd: number },
  actorRole: ActorRole,
  alreadyClosed: boolean,
  locale: Locale = 'vi',
): ManualCloseEligibility {
  const requiresStep2 =
    Math.abs(order.open_exposure_vnd) > MAKER_CHECKER_THRESHOLD_VND

  if (actorRole !== 'merchant_owner') {
    return {
      allowed: false,
      reason:
        locale === 'en'
          ? 'Only the shop owner can close an exception case manually.'
          : 'Chỉ Chủ cửa hàng mới có quyền đóng thủ công hồ sơ ngoại lệ.',
      requiresStep2,
    }
  }
  if (alreadyClosed) {
    return {
      allowed: false,
      reason:
        locale === 'en'
          ? 'This order was already closed manually.'
          : 'Đơn hàng đã được đóng thủ công trước đó.',
      requiresStep2,
    }
  }
  if (
    (MANUAL_CLOSE_FORBIDDEN_ROOT_CAUSES as readonly string[]).includes(
      order.root_cause_code,
    )
  ) {
    return {
      allowed: false,
      reason:
        locale === 'en'
          ? 'Cannot close manually when the order is in transit, matched, or customer overpaid (charged twice / cancelled order not refunded).'
          : 'Không được đóng thủ công đơn đang về trong hạn, đơn đã khớp hoặc đơn thu thừa của khách (bị trừ tiền hai lần / đơn hủy chưa hoàn khách).',
      requiresStep2,
    }
  }
  return {
    allowed: true,
    reason: null,
    requiresStep2,
  }
}

export function validateManualCloseReason(
  reason: string,
  locale: Locale = 'vi',
): string | null {
  const trimmed = reason.trim()
  if (trimmed.length < MANUAL_CLOSE_MIN_REASON_LENGTH) {
    return locale === 'en'
      ? `Manual close reason must be at least ${MANUAL_CLOSE_MIN_REASON_LENGTH} characters.`
      : `Lý do đóng thủ công cần tối thiểu ${MANUAL_CLOSE_MIN_REASON_LENGTH} ký tự.`
  }
  if (trimmed.length > MANUAL_CLOSE_MAX_REASON_LENGTH) {
    return locale === 'en'
      ? `Manual close reason cannot exceed ${MANUAL_CLOSE_MAX_REASON_LENGTH} characters.`
      : `Lý do đóng thủ công không được vượt quá ${MANUAL_CLOSE_MAX_REASON_LENGTH} ký tự.`
  }
  return null
}

export function formatIsoDateToVn(isoDate: string | null | undefined): string {
  const raw = (isoDate ?? '').trim().slice(0, 10)
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(raw)
  if (!match) return '02/12/2026'
  return `${match[3]}/${match[2]}/${match[1]}`
}

export function formatIsoDateTimeToVn(isoDateTime: string): string {
  const match =
    /^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?$/.exec(
      isoDateTime.trim(),
    )
  if (!match) return isoDateTime
  return `${match[3]}/${match[2]}/${match[1]} ${match[4]}:${match[5]}`
}
