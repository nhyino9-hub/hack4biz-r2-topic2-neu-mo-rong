import type {
  AiAdvisorService,
  ConsentStorage,
  RevenueRepository,
} from '../application/ports.ts'
import { BrowserConsentStorage } from '../infrastructure/browserConsentStorage.ts'
import { HttpRevenueRepository } from '../infrastructure/httpRevenueRepository.ts'
import { MockAiAdvisorService } from '../infrastructure/mockAiAdvisorService.ts'

export interface AppServices {
  readonly revenueRepository: RevenueRepository
  readonly aiAdvisor: AiAdvisorService
  readonly consentStorage: ConsentStorage
}

export function createDefaultAppServices(
  overrides: Partial<AppServices> = {},
): AppServices {
  return {
    revenueRepository:
      overrides.revenueRepository ?? new HttpRevenueRepository(),
    aiAdvisor: overrides.aiAdvisor ?? new MockAiAdvisorService(),
    consentStorage: overrides.consentStorage ?? new BrowserConsentStorage(),
  }
}
