import { createContext, useContext } from 'react'
import type {
  AiAdvisorService,
  ConsentStorage,
  ConsultRequestStore,
  ProposalRepository,
  RevenueRepository,
} from '../application/ports.ts'
import { createDefaultAppServices, type AppServices } from './container.ts'

export const AppServicesContext = createContext<AppServices>(
  createDefaultAppServices(),
)

export function useAppServices(): AppServices {
  return useContext(AppServicesContext)
}

export function useRevenueRepository(): RevenueRepository {
  return useAppServices().revenueRepository
}

export function useAiAdvisor(): AiAdvisorService {
  return useAppServices().aiAdvisor
}

export function useConsentStorage(): ConsentStorage {
  return useAppServices().consentStorage
}

export function useProposalRepository(): ProposalRepository {
  return useAppServices().proposalRepository
}

export function useConsultRequests(): ConsultRequestStore {
  return useAppServices().consultRequests
}
