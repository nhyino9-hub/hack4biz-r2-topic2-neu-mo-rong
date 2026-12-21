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
}

export function createDefaultAppServices(
  overrides: Partial<AppServices> = {},
): AppServices {
  const sessionStorage =
    overrides.sessionStorage ?? new BrowserSessionStorage()
  const consentStorage =
    overrides.consentStorage ?? new BrowserConsentStorage()
  const tokenProvider = () => sessionStorage.getToken()

  return {
    revenueRepository:
      overrides.revenueRepository ??
      new HttpRevenueRepository(undefined, undefined, tokenProvider),
    opsRepository:
      overrides.opsRepository ??
      new HttpOpsRepository(undefined, undefined, tokenProvider),
    aiAdvisor:
      overrides.aiAdvisor ??
      new HttpAiAdvisorService(undefined, undefined, undefined, tokenProvider),
    assistantService:
      overrides.assistantService ??
      new HttpAssistantService(undefined, undefined, undefined, tokenProvider),
    chatHistoryStorage:
      overrides.chatHistoryStorage ?? new BrowserChatHistoryStorage(),
    consentStorage,
    consentWriter:
      overrides.consentWriter ??
      new HttpConsentWriter(
        undefined,
        undefined,
        tokenProvider,
        consentStorage,
      ),
    authService: overrides.authService ?? new HttpAuthService(),
    sessionStorage,
  }
}
