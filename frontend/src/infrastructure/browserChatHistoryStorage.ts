import type { ChatHistoryStorage } from '../application/ports.ts'
import {
  chatHistoryStorageKey,
  parseStoredChatThreads,
  removeChatThread,
  upsertChatThread,
} from '../domain/chatHistory.ts'
import type { ChatThread } from '../domain/types.ts'

export interface ChatStorageLike {
  getItem(key: string): string | null
  setItem(key: string, value: string): void
  removeItem(key: string): void
}

function defaultBrowserStorage(): ChatStorageLike | null {
  const g = globalThis as {
    localStorage?: ChatStorageLike
    window?: { localStorage?: ChatStorageLike }
  }
  return g.window?.localStorage ?? g.localStorage ?? null
}

export class BrowserChatHistoryStorage implements ChatHistoryStorage {
  private readonly storageProvider: () => ChatStorageLike | null

  constructor(
    storageProvider: () => ChatStorageLike | null = defaultBrowserStorage,
  ) {
    this.storageProvider = storageProvider
  }

  listThreads(userId: string, merchantId: string): ChatThread[] {
    try {
      const key = chatHistoryStorageKey(userId, merchantId)
      const raw = this.storageProvider()?.getItem(key)
      return parseStoredChatThreads(raw ?? null)
    } catch {
      return []
    }
  }

  saveThread(
    userId: string,
    merchantId: string,
    thread: ChatThread,
  ): ChatThread[] {
    const current = this.listThreads(userId, merchantId)
    const next = upsertChatThread(current, thread)
    this.persist(userId, merchantId, next)
    return next
  }

  deleteThread(
    userId: string,
    merchantId: string,
    threadId: string,
  ): ChatThread[] {
    const current = this.listThreads(userId, merchantId)
    const next = removeChatThread(current, threadId)
    this.persist(userId, merchantId, next)
    return next
  }

  private compactThreads(threads: readonly ChatThread[]): ChatThread[] {
    return threads.map((thread) => ({
      ...thread,
      entries: thread.entries.map((entry) =>
        entry.response
          ? {
              ...entry,
              response: {
                ...entry.response,
                investigation_report: null,
                progress_events: [],
              },
            }
          : entry,
      ),
    }))
  }

  private persist(
    userId: string,
    merchantId: string,
    threads: readonly ChatThread[],
  ): void {
    const storage = this.storageProvider()
    if (!storage) return
    const key = chatHistoryStorageKey(userId, merchantId)
    if (threads.length === 0) {
      try {
        storage.removeItem(key)
      } catch {
        // Ignore private-mode storage errors
      }
      return
    }
    try {
      storage.setItem(key, JSON.stringify(threads))
      return
    } catch {
      // Retry with compacted payloads and fewer oldest threads on quota errors
    }
    const compacted = this.compactThreads(threads)
    for (let keep = compacted.length; keep >= 1; keep -= 1) {
      try {
        storage.setItem(key, JSON.stringify(compacted.slice(0, keep)))
        return
      } catch {
        // Continue trimming oldest threads
      }
    }
  }
}
