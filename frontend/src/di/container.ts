import type {
  AiAdvisorService,
  AssistantService,
  ConsentStorage,
  RevenueRepository,
} from '../application/ports.ts'
import { BrowserConsentStorage } from '../infrastructure/browserConsentStorage.ts'
import { HttpAiAdvisorService } from '../infrastructure/httpAiAdvisorService.ts'
import { HttpAssistantService } from '../infrastructure/httpAssistantService.ts'
import { HttpRevenueRepository } from '../infrastructure/httpRevenueRepository.ts'

export interface AppServices {
  readonly revenueRepository: RevenueRepository
  readonly aiAdvisor: AiAdvisorService
  readonly assistantService: AssistantService
  readonly consentStorage: ConsentStorage
}

export function createDefaultAppServices(
  overrides: Partial<AppServices> = {},
): AppServices {
  return {
    revenueRepository:
      overrides.revenueRepository ?? new HttpRevenueRepository(),
    aiAdvisor: overrides.aiAdvisor ?? new HttpAiAdvisorService(),
    assistantService: overrides.assistantService ?? new HttpAssistantService(),
    consentStorage: overrides.consentStorage ?? new BrowserConsentStorage(),
  }
}
