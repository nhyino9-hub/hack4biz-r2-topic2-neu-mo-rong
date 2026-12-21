import { ApiError } from '../application/errors.ts'
import type { AuthPublicConfig, AuthService } from '../application/ports.ts'
import { buildOfflineDemoSession } from '../domain/auth.ts'
import type { AuthProfile, AuthSession } from '../domain/types.ts'
import { apiUrl } from './apiUrl.ts'

function readApiBase(): string {
  const env = (
    import.meta as ImportMeta & { env?: Record<string, string | undefined> }
  ).env
  return (env?.VITE_API_URL ?? '').trim()
}

function readEnvGoogleClientId(): string {
  const env = (
    import.meta as ImportMeta & { env?: Record<string, string | undefined> }
  ).env
  return (env?.VITE_GOOGLE_CLIENT_ID ?? '').trim()
}

async function readErrorDetail(response: Response): Promise<string> {
  try {
    const parsed = (await response.json()) as { detail?: unknown }
    if (typeof parsed.detail === 'string' && parsed.detail.trim()) {
      return parsed.detail.trim()
    }
  } catch {
    // ignore malformed error body
  }
  return `Authentication failed (HTTP ${response.status}).`
}

export class HttpAuthService implements AuthService {
  private readonly baseUrl: string
  private readonly fetchImpl: typeof fetch

  constructor(
    baseUrl: string = readApiBase(),
    fetchImpl: typeof fetch = globalThis.fetch.bind(globalThis),
  ) {
    this.baseUrl = baseUrl.trim()
    this.fetchImpl = fetchImpl
  }

  isLiveMode(): boolean {
    return this.baseUrl.length > 0
  }

  async getAuthConfig(signal?: AbortSignal): Promise<AuthPublicConfig> {
    const envClientId = readEnvGoogleClientId()
    if (!this.baseUrl) {
      return { google_client_id: envClientId, demo_enabled: true }
    }
    try {
      const url = apiUrl('auth/config', this.baseUrl)
      const response = await this.fetchImpl(url, {
        method: 'GET',
        headers: { Accept: 'application/json' },
        signal,
      })
      if (!response.ok) {
        return { google_client_id: envClientId, demo_enabled: true }
      }
      const parsed = (await response.json()) as Partial<AuthPublicConfig>
      return {
        google_client_id:
          envClientId ||
          (typeof parsed.google_client_id === 'string'
            ? parsed.google_client_id.trim()
            : ''),
        demo_enabled:
          typeof parsed.demo_enabled === 'boolean' ? parsed.demo_enabled : true,
      }
    } catch {
      return { google_client_id: envClientId, demo_enabled: true }
    }
  }

  async loginDemo(
    profile: AuthProfile,
    signal?: AbortSignal,
  ): Promise<AuthSession> {
    if (!this.baseUrl) {
      return buildOfflineDemoSession(profile)
    }
    const url = apiUrl('auth/demo', this.baseUrl)
    const response = await this.fetchImpl(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profile }),
      signal,
    })
    if (!response.ok) {
      throw new ApiError(
        response.status,
        response.statusText,
        url,
        await readErrorDetail(response),
      )
    }
    return (await response.json()) as AuthSession
  }

  async loginGoogle(
    idToken: string,
    profile: AuthProfile,
    signal?: AbortSignal,
  ): Promise<AuthSession> {
    const trimmed = idToken.trim()
    if (!this.baseUrl) {
      if (!trimmed || trimmed.split('.').length !== 3) {
        throw new ApiError(
          401,
          'Unauthorized',
          '/mock/auth/google',
          'Invalid Google ID token format (expected 3-part JWT).',
        )
      }
      const demo = buildOfflineDemoSession(profile)
      return {
        ...demo,
        auth_provider: 'google',
        sub: `google:offline-${profile}`,
        display_name: `${demo.display_name.replace(' (Demo)', '')} (Google)`,
      }
    }

    const url = apiUrl('auth/google', this.baseUrl)
    const response = await this.fetchImpl(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id_token: trimmed, profile }),
      signal,
    })
    if (!response.ok) {
      throw new ApiError(
        response.status,
        response.statusText,
        url,
        await readErrorDetail(response),
      )
    }
    return (await response.json()) as AuthSession
  }

  async getMe(token: string, signal?: AbortSignal): Promise<AuthSession> {
    if (!this.baseUrl) {
      if (!token.startsWith('offline-demo.')) {
        throw new ApiError(
          401,
          'Unauthorized',
          '/mock/auth/me',
          'Invalid offline demo session token.',
        )
      }
      const profilePart = token.split('.')[1] as AuthProfile
      return buildOfflineDemoSession(profilePart || 'merchant_owner')
    }

    const url = apiUrl('auth/me', this.baseUrl)
    const response = await this.fetchImpl(url, {
      method: 'GET',
      headers: { 'X-Session-Token': token },
      signal,
    })
    if (!response.ok) {
      throw new ApiError(
        response.status,
        response.statusText,
        url,
        await readErrorDetail(response),
      )
    }
    const me = (await response.json()) as Omit<AuthSession, 'session_token'>
    return {
      ...me,
      session_token: token,
    }
  }
}
