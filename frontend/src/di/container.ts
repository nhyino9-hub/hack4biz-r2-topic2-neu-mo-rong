import type {
  AiAdvisorService,
  ApprovalService,
  AssistantService,
  ConsentStorage,
  RevenueRepository,
  RoleConfigService,
} from '../application/ports.ts'
import { BrowserConsentStorage } from '../infrastructure/browserConsentStorage.ts'
import { HttpAiAdvisorService } from '../infrastructure/httpAiAdvisorService.ts'
import { HttpApprovalService } from '../infrastructure/httpApprovalService.ts'
import { HttpAssistantService } from '../infrastructure/httpAssistantService.ts'
import { HttpRevenueRepository } from '../infrastructure/httpRevenueRepository.ts'
import { HttpRoleService } from '../infrastructure/httpRoleService.ts'

export interface AppServices {
  readonly revenueRepository: RevenueRepository
  readonly aiAdvisor: AiAdvisorService
  readonly assistantService: AssistantService
  readonly consentStorage: ConsentStorage
  readonly approvalService: ApprovalService
  readonly roleConfigService: RoleConfigService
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
    approvalService: overrides.approvalService ?? new HttpApprovalService(),
    roleConfigService: overrides.roleConfigService ?? new HttpRoleService(),
  }
}
