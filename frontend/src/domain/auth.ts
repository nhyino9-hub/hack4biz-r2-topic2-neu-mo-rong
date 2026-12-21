import type { AppNavId } from './assistantActions.ts'
import type {
  ActorRole,
  AuthProfile,
  AuthSession,
  ConsentState,
} from './types.ts'

export const SESSION_STORAGE_KEY = 'dosana-auth-session-v1'
export const ONBOARDING_STORAGE_KEY = 'dosana-onboarding-seen-v1'
export const LOCALE_STORAGE_KEY = 'dosana-locale-v1'

const RM_ALLOWED_NAVS: ReadonlySet<AppNavId> = new Set<AppNavId>([
  'cashflow',
  'reports',
  'documents',
])

const ALL_NAVS: ReadonlySet<AppNavId> = new Set<AppNavId>([
  'overview',
  'orders',
  'cashflow',
  'reports',
  'tasks',
  'documents',
  'channels',
  'audit',
])

export function canAccessNav(role: ActorRole, nav: AppNavId): boolean {
  if (role === 'rm_vpbank') {
    return RM_ALLOWED_NAVS.has(nav)
  }
  return ALL_NAVS.has(nav)
}

export function canOpenOrderDetail(role: ActorRole): boolean {
  return role !== 'rm_vpbank'
}

export function defaultNavForRole(role: ActorRole): AppNavId {
  return role === 'rm_vpbank' ? 'cashflow' : 'overview'
}

export function hasRequiredAiConsent(
  role: ActorRole,
  consent: ConsentState,
): boolean {
  if (role === 'rm_vpbank') {
    return consent.ai_explanation && consent.vpbank_sharing
  }
  return consent.ai_explanation
}

export function isSessionExpired(
  session: AuthSession | null,
  nowSeconds: number = Math.floor(Date.now() / 1000),
): boolean {
  if (!session) return true
  if (typeof session.expires_at !== 'number' || !Number.isFinite(session.expires_at)) {
    return true
  }
  return session.expires_at <= nowSeconds
}

export function parseStoredSession(raw: string | null): AuthSession | null {
  if (!raw) return null
  try {
    const parsed: unknown = JSON.parse(raw)
    if (typeof parsed !== 'object' || parsed === null) return null
    const obj = parsed as Record<string, unknown>
    if (
      typeof obj.session_token !== 'string' ||
      !obj.session_token.trim() ||
      (obj.actor_role !== 'merchant_owner' &&
        obj.actor_role !== 'accountant' &&
        obj.actor_role !== 'rm_vpbank') ||
      (obj.auth_provider !== 'demo' && obj.auth_provider !== 'google') ||
      typeof obj.display_name !== 'string' ||
      typeof obj.expires_at !== 'number' ||
      !Array.isArray(obj.authorized_merchant_ids)
    ) {
      return null
    }
    const merchantIds = obj.authorized_merchant_ids.filter(
      (id): id is string => typeof id === 'string' && id.trim().length > 0,
    )
    return {
      session_token: obj.session_token,
      sub: typeof obj.sub === 'string' ? obj.sub : `stored:${obj.actor_role}`,
      profile: typeof obj.profile === 'string' ? obj.profile : obj.actor_role,
      actor_role: obj.actor_role,
      display_name: obj.display_name,
      business_segment:
        typeof obj.business_segment === 'string'
          ? obj.business_segment
          : 'household',
      auth_provider: obj.auth_provider,
      authorized_merchant_ids: merchantIds,
      issued_at: typeof obj.issued_at === 'number' ? obj.issued_at : 0,
      expires_at: obj.expires_at,
    }
  } catch {
    return null
  }
}

export function buildOfflineDemoSession(
  profile: AuthProfile,
  nowSeconds: number = Math.floor(Date.now() / 1000),
): AuthSession {
  const ttl = 8 * 3600
  switch (profile) {
    case 'sme_owner':
      return {
        session_token: `offline-demo.sme_owner.${nowSeconds}`,
        sub: 'demo:sme_owner',
        profile: 'sme_owner',
        actor_role: 'merchant_owner',
        display_name: 'Giám đốc SME (Demo)',
        business_segment: 'sme',
        auth_provider: 'demo',
        authorized_merchant_ids: ['MCH-011', 'MCH-018'],
        issued_at: nowSeconds,
        expires_at: nowSeconds + ttl,
      }
    case 'accountant':
      return {
        session_token: `offline-demo.accountant.${nowSeconds}`,
        sub: 'demo:accountant',
        profile: 'accountant',
        actor_role: 'accountant',
        display_name: 'Kế toán trưởng (Demo)',
        business_segment: 'sme',
        auth_provider: 'demo',
        authorized_merchant_ids: ['MCH-011', 'MCH-018'],
        issued_at: nowSeconds,
        expires_at: nowSeconds + ttl,
      }
    case 'rm_vpbank':
      return {
        session_token: `offline-demo.rm_vpbank.${nowSeconds}`,
        sub: 'demo:rm_vpbank',
        profile: 'rm_vpbank',
        actor_role: 'rm_vpbank',
        display_name: 'VPBank RM (Demo)',
        business_segment: 'bank_rm',
        auth_provider: 'demo',
        authorized_merchant_ids: ['MCH-011', 'MCH-018'],
        issued_at: nowSeconds,
        expires_at: nowSeconds + ttl,
      }
    case 'merchant_owner':
    default:
      return {
        session_token: `offline-demo.merchant_owner.${nowSeconds}`,
        sub: 'demo:merchant_owner',
        profile: 'merchant_owner',
        actor_role: 'merchant_owner',
        display_name: 'Chủ hộ kinh doanh (Demo)',
        business_segment: 'household',
        auth_provider: 'demo',
        authorized_merchant_ids: ['MCH-018', 'MCH-011'],
        issued_at: nowSeconds,
        expires_at: nowSeconds + ttl,
      }
  }
}
