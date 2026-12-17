import type {
  AiAdvisorService,
  ConsentStorage,
  ConsultRequestStore,
  ProposalRepository,
  RevenueRepository,
} from '../application/ports.ts'
import { BrowserConsentStorage } from '../infrastructure/browserConsentStorage.ts'
import { BrowserConsultRequestStore } from '../infrastructure/browserConsultRequestStore.ts'
import { BrowserProposalRepository } from '../infrastructure/browserProposalRepository.ts'
import { HttpProposalRepository } from '../infrastructure/httpProposalRepository.ts'
import { HttpRevenueRepository } from '../infrastructure/httpRevenueRepository.ts'
import { MockAiAdvisorService } from '../infrastructure/mockAiAdvisorService.ts'

export interface AppServices {
  readonly revenueRepository: RevenueRepository
  readonly aiAdvisor: AiAdvisorService
  readonly consentStorage: ConsentStorage
  readonly proposalRepository: ProposalRepository
  readonly consultRequests: ConsultRequestStore
}

export function createDefaultAppServices(
  overrides: Partial<AppServices> = {},
): AppServices {
  const revenueRepository =
    overrides.revenueRepository ?? new HttpRevenueRepository()
  return {
    revenueRepository,
    aiAdvisor: overrides.aiAdvisor ?? new MockAiAdvisorService(),
    consentStorage: overrides.consentStorage ?? new BrowserConsentStorage(),
    // Có Backend thật thì ghi qua API B2; chế độ mock thì lưu trên trình duyệt.
    proposalRepository:
      overrides.proposalRepository ??
      (revenueRepository.isLiveMode()
        ? new HttpProposalRepository()
        : new BrowserProposalRepository(revenueRepository)),
    consultRequests: overrides.consultRequests ?? new BrowserConsultRequestStore(),
  }
}
