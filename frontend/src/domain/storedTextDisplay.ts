import type { Locale, OrderExplanation } from './types.ts'

const ACTOR_NAME_EN: Record<string, string> = {
  'Chủ hộ kinh doanh': 'Household business owner',
  'Giám đốc doanh nghiệp SME': 'SME business director',
  'Kế toán trưởng': 'Chief accountant',
  'Kế toán viên': 'Accountant',
  'Quản lý cửa hàng': 'Store manager',
  'Chủ cửa hàng': 'Shop owner',
  'Chủ doanh nghiệp': 'Business owner',
  'Chuyên viên QHKH VPBank (RM)': 'VPBank Relationship Manager (RM)',
  'Chuyên viên VPBank': 'VPBank specialist',
  'Đại diện cửa hàng (phiên hiện tại)': 'Shop representative (current session)',
  'Đại diện cửa hàng (Demo)': 'Shop representative (Demo)',
}

const ROLE_PREFIX_RE = /^(merchant_owner|accountant|rm_vpbank|system):(.*)$/

const CONSENT_PURPOSE_EN: Record<string, string> = {
  'Chưa thu thập đồng ý chia sẻ dữ liệu trong B1':
    'Data sharing consent not yet collected',
  'Chưa bật mục đích đồng ý': 'No consent purpose enabled yet',
  'Xử lý & kiểm tra dữ liệu CSV đối soát (data_processing)':
    'CSV reconciliation data processing & validation (data_processing)',
  'Cho AI đọc số liệu đã đối soát để giải thích (ai_explanation)':
    'Allow AI to read reconciled metrics for explanations (ai_explanation)',
  'Chia sẻ tóm tắt dòng tiền cho VPBank (vpbank_sharing)':
    'Share cashflow summary with VPBank (vpbank_sharing)',
}

function translateBareActorName(name: string): string {
  const trimmed = name.trim()
  if (!trimmed) return name
  const exact = ACTOR_NAME_EN[trimmed]
  if (exact) return exact
  if (trimmed.startsWith('Chuyên viên ')) {
    const rest = trimmed.slice('Chuyên viên '.length).trim()
    if (/vpbank/i.test(rest) && /qhkh/i.test(rest)) {
      return 'VPBank Relationship Manager (RM)'
    }
    if (/vpbank/i.test(rest)) {
      return 'VPBank specialist'
    }
    return rest ? `Specialist ${rest}` : 'Specialist'
  }
  return name
}

/**
 * Translates default Vietnamese actor names for display only when locale is 'en'.
 * Never mutates stored values or values submitted back to the API.
 */
export function formatActorDisplay(raw: string, locale: Locale): string {
  if (locale !== 'en' || !raw) return raw
  const prefixed = ROLE_PREFIX_RE.exec(raw.trim())
  if (prefixed) {
    const [, rolePrefix, rest] = prefixed
    const translated = translateBareActorName(rest)
    return `${rolePrefix}:${translated}`
  }
  return translateBareActorName(raw)
}

/**
 * Translates default Vietnamese consent purpose strings for display only when locale is 'en'.
 */
export function formatConsentPurposeDisplay(
  raw: string,
  locale: Locale,
): string {
  if (locale !== 'en' || !raw) return raw
  const trimmed = raw.trim()
  return CONSENT_PURPOSE_EN[trimmed] ?? raw
}

/**
 * Translates stored Vietnamese consent audit action strings for display only when locale is 'en'.
 */
export function formatAuditActionDisplay(raw: string, locale: Locale): string {
  if (locale !== 'en' || !raw) return raw
  const trimmed = raw.trim()

  const parenEnable = /^Bật đồng ý\s*\(([^)]+)\)$/.exec(trimmed)
  if (parenEnable) {
    return `Enabled consent (${parenEnable[1].trim()})`
  }

  const parenDisable = /^Tắt đồng ý\s*\(([^)]+)\)$/.exec(trimmed)
  if (parenDisable) {
    return `Disabled consent (${parenDisable[1].trim()})`
  }

  const parenRevoke = /^Thu hồi đồng ý\s*\(([^)]+)\)$/.exec(trimmed)
  if (parenRevoke) {
    return `Revoked consent (${parenRevoke[1].trim()})`
  }

  const colonEnable = /^Bật đồng ý:\s*(.+)$/.exec(trimmed)
  if (colonEnable) {
    const detail = colonEnable[1].trim()
    return `Enabled consent: ${CONSENT_PURPOSE_EN[detail] ?? detail}`
  }

  const colonDisable = /^Tắt đồng ý:\s*(.+)$/.exec(trimmed)
  if (colonDisable) {
    const detail = colonDisable[1].trim()
    return `Disabled consent: ${CONSENT_PURPOSE_EN[detail] ?? detail}`
  }

  const colonRevoke = /^Thu hồi đồng ý:\s*(.+)$/.exec(trimmed)
  if (colonRevoke) {
    const detail = colonRevoke[1].trim()
    return `Revoked consent: ${CONSENT_PURPOSE_EN[detail] ?? detail}`
  }

  return raw
}

export type AiAssistBadgeMode = 'mock' | 'connected' | 'rule_based'

export function getAiAssistBadgeMode(
  isLiveMode: boolean,
  explanation: Pick<OrderExplanation, 'model' | 'fallbackUsed'> | null,
): AiAssistBadgeMode {
  if (!isLiveMode) return 'mock'
  if (
    explanation !== null &&
    (explanation.model === 'mock' || explanation.fallbackUsed === true)
  ) {
    return 'rule_based'
  }
  return 'connected'
}
