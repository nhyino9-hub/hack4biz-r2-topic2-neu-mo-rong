import type {
  AiAdvisorService,
  AssistantService,
  AuthService,
  ChatHistoryStorage,
  ConsentStorage,
  ConsentWriter,
  OperationsRepository,
  RevenueRepository,
  SessionStorage,
} from '../application/ports.ts'
import { BrowserChatHistoryStorage } from '../infrastructure/browserChatHistoryStorage.ts'
import { BrowserConsentStorage } from '../infrastructure/browserConsentStorage.ts'
import { BrowserSessionStorage } from '../infrastructure/browserSessionStorage.ts'
import { HttpAiAdvisorService } from '../infrastructure/httpAiAdvisorService.ts'
import { HttpAssistantService } from '../infrastructure/httpAssistantService.ts'
import { HttpAuthService } from '../infrastructure/httpAuthService.ts'
import { HttpConsentWriter } from '../infrastructure/httpConsentWriter.ts'
import { HttpOpsRepository } from '../infrastructure/httpOpsRepository.ts'
import { HttpRevenueRepository } from '../infrastructure/httpRevenueRepository.ts'
import { createSessionAwareFetch } from '../infrastructure/sessionAwareFetch.ts'

export interface AppServices {
  readonly revenueRepository: RevenueRepository
  readonly opsRepository: OperationsRepository
  readonly aiAdvisor: AiAdvisorService
  readonly assistantService: AssistantService
  readonly chatHistoryStorage: ChatHistoryStorage
  readonly consentStorage: ConsentStorage
  readonly consentWriter: ConsentWriter
  readonly authService: AuthService
  readonly sessionStorage: SessionStorage
  readonly onSessionExpired: (listener: () => void) => () => void
}

export function createDefaultAppServices(
  overrides: Partial<AppServices> = {},
): AppServices {
  const sessionStorage =
    overrides.sessionStorage ?? new BrowserSessionStorage()
  const consentStorage =
    overrides.consentStorage ?? new BrowserConsentStorage()
  const tokenProvider = () => sessionStorage.getToken()

  const sessionExpiredListeners = new Set<() => void>()
  const notifySessionExpired = () => {
    for (const listener of Array.from(sessionExpiredListeners)) {
      listener()
    }
  }
  const defaultOnSessionExpired = (listener: () => void): (() => void) => {
    sessionExpiredListeners.add(listener)
    return () => {
      sessionExpiredListeners.delete(listener)
    }
  }
  const sessionAwareFetch = createSessionAwareFetch(
    tokenProvider,
    notifySessionExpired,
  )

  const revenueRepository =
    overrides.revenueRepository ??
    new HttpRevenueRepository(undefined, sessionAwareFetch, tokenProvider)
  // Any write (approval, manual close, consent) makes cached orders and totals stale.
  const writeAwareFetch: typeof fetch = async (input, init) => {
    try {
      return await sessionAwareFetch(input, init)
    } finally {
      if (init?.method && init.method !== 'GET') revenueRepository.clearCache?.()
    }
  }

  return {
    revenueRepository,
    opsRepository:
      overrides.opsRepository ??
      new HttpOpsRepository(undefined, writeAwareFetch, tokenProvider),
    aiAdvisor:
      overrides.aiAdvisor ??
      new HttpAiAdvisorService(
        undefined,
        sessionAwareFetch,
        undefined,
        tokenProvider,
      ),
    assistantService:
      overrides.assistantService ??
      new HttpAssistantService(
        undefined,
        sessionAwareFetch,
        undefined,
        tokenProvider,
      ),
    chatHistoryStorage:
      overrides.chatHistoryStorage ?? new BrowserChatHistoryStorage(),
    consentStorage,
    consentWriter:
      overrides.consentWriter ??
      new HttpConsentWriter(
        undefined,
        writeAwareFetch,
        tokenProvider,
        consentStorage,
      ),
    authService: overrides.authService ?? new HttpAuthService(),
    sessionStorage,
    onSessionExpired: overrides.onSessionExpired ?? defaultOnSessionExpired,
  }
}
