import type { ConsentStorage } from '../application/ports.ts'
import {
  consentStorageKey,
  parseStoredConsent,
  resolveConsentState,
} from '../domain/consent.ts'
import type {
  ConsentState,
  MerchantConsent,
  StoredConsentMap,
} from '../domain/types.ts'

export interface StorageLike {
  getItem(key: string): string | null
  setItem(key: string, value: string): void
}

function defaultBrowserStorage(): StorageLike | null {
  const g = globalThis as {
    localStorage?: StorageLike
    window?: { localStorage?: StorageLike }
  }
  return g.window?.localStorage ?? g.localStorage ?? null
}

interface StorageEventLike {
  key: string | null
}

interface EventTargetLike {
  addEventListener(
    type: 'storage',
    listener: (event: StorageEventLike) => void,
  ): void
  removeEventListener(
    type: 'storage',
    listener: (event: StorageEventLike) => void,
  ): void
}

function getBrowserEventTarget(): EventTargetLike | null {
  const g = globalThis as unknown as { window?: EventTargetLike }
  return g.window ?? null
}

export class BrowserConsentStorage implements ConsentStorage {
  private readonly storageProvider: () => StorageLike | null

  constructor(storageProvider: () => StorageLike | null = defaultBrowserStorage) {
    this.storageProvider = storageProvider
  }

  read(merchantId: string): StoredConsentMap {
    try {
      const raw = this.storageProvider()?.getItem(consentStorageKey(merchantId))
      return parseStoredConsent(raw ?? null)
    } catch {
      return {}
    }
  }

  write(merchantId: string, state: StoredConsentMap): void {
    try {
      this.storageProvider()?.setItem(
        consentStorageKey(merchantId),
        JSON.stringify(state),
      )
    } catch {
      // Ignore storage unavailability (e.g. private mode)
    }
  }

  resolve(
    merchantId: string,
    apiConsent: MerchantConsent | null,
    liveMode: boolean = false,
  ): ConsentState {
    return resolveConsentState(this.read(merchantId), apiConsent, liveMode)
  }

  subscribe(merchantId: string, onChange: () => void): () => void {
    const target = getBrowserEventTarget()
    if (!target) return () => {}
    const expectedKey = consentStorageKey(merchantId)
    const handleStorage = (event: StorageEventLike) => {
      if (event.key === expectedKey || event.key === null) {
        onChange()
      }
    }
    target.addEventListener('storage', handleStorage)
    return () => target.removeEventListener('storage', handleStorage)
  }
}
