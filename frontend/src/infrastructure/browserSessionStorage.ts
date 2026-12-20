import type { SessionStorage } from '../application/ports.ts'
import {
  LOCALE_STORAGE_KEY,
  ONBOARDING_STORAGE_KEY,
  SESSION_STORAGE_KEY,
  isSessionExpired,
  parseStoredSession,
} from '../domain/auth.ts'
import { normalizeLocale } from '../domain/i18n.ts'
import type { AuthSession, Locale } from '../domain/types.ts'

export interface SessionStorageLike {
  getItem(key: string): string | null
  setItem(key: string, value: string): void
  removeItem?(key: string): void
}

function defaultBrowserStorage(): SessionStorageLike | null {
  const g = globalThis as {
    localStorage?: SessionStorageLike
    window?: { localStorage?: SessionStorageLike }
  }
  return g.window?.localStorage ?? g.localStorage ?? null
}

export class BrowserSessionStorage implements SessionStorage {
  private readonly storageProvider: () => SessionStorageLike | null
  private memorySession: AuthSession | null = null

  constructor(
    storageProvider: () => SessionStorageLike | null = defaultBrowserStorage,
  ) {
    this.storageProvider = storageProvider
  }

  readSession(): AuthSession | null {
    try {
      const raw = this.storageProvider()?.getItem(SESSION_STORAGE_KEY) ?? null
      const parsed = parseStoredSession(raw)
      if (!parsed) {
        return this.memorySession && !isSessionExpired(this.memorySession)
          ? this.memorySession
          : null
      }
      if (isSessionExpired(parsed)) {
        this.writeSession(null)
        return null
      }
      this.memorySession = parsed
      return parsed
    } catch {
      return this.memorySession && !isSessionExpired(this.memorySession)
        ? this.memorySession
        : null
    }
  }

  writeSession(session: AuthSession | null): void {
    this.memorySession = session
    try {
      const store = this.storageProvider()
      if (!store) return
      if (session === null) {
        if (typeof store.removeItem === 'function') {
          store.removeItem(SESSION_STORAGE_KEY)
        } else {
          store.setItem(SESSION_STORAGE_KEY, '')
        }
      } else {
        store.setItem(SESSION_STORAGE_KEY, JSON.stringify(session))
      }
    } catch {
      // Ignore storage errors (private browsing)
    }
  }

  getToken(): string | null {
    return this.readSession()?.session_token ?? null
  }

  readLocale(): Locale {
    try {
      const raw = this.storageProvider()?.getItem(LOCALE_STORAGE_KEY)
      return normalizeLocale(raw)
    } catch {
      return 'vi'
    }
  }

  writeLocale(locale: Locale): void {
    try {
      this.storageProvider()?.setItem(LOCALE_STORAGE_KEY, locale)
    } catch {
      // Ignore storage errors
    }
  }

  hasSeenOnboarding(): boolean {
    try {
      return this.storageProvider()?.getItem(ONBOARDING_STORAGE_KEY) === '1'
    } catch {
      return false
    }
  }

  markOnboardingSeen(): void {
    try {
      this.storageProvider()?.setItem(ONBOARDING_STORAGE_KEY, '1')
    } catch {
      // Ignore storage errors
    }
  }
}
