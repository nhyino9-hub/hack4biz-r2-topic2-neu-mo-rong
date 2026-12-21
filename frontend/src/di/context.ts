import { createContext, useContext } from 'react'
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

export function useOperationsRepository(): OperationsRepository {
  return useAppServices().opsRepository
}

export function useAiAdvisor(): AiAdvisorService {
  return useAppServices().aiAdvisor
}

export function useAssistantService(): AssistantService {
  return useAppServices().assistantService
}

export function useChatHistoryStorage(): ChatHistoryStorage {
  return useAppServices().chatHistoryStorage
}

export function useConsentStorage(): ConsentStorage {
  return useAppServices().consentStorage
}

export function useConsentWriter(): ConsentWriter {
  return useAppServices().consentWriter
}

export function useAuthService(): AuthService {
  return useAppServices().authService
}

export function useSessionStorage(): SessionStorage {
  return useAppServices().sessionStorage
}
