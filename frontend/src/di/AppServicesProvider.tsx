import { useMemo, type ReactNode } from 'react'
import { createDefaultAppServices, type AppServices } from './container.ts'
import { AppServicesContext } from './context.ts'

export interface AppServicesProviderProps {
  services?: Partial<AppServices>
  children: ReactNode
}

export function AppServicesProvider({
  services,
  children,
}: AppServicesProviderProps) {
  const resolved = useMemo(
    () => createDefaultAppServices(services),
    [services],
  )

  return (
    <AppServicesContext.Provider value={resolved}>
      {children}
    </AppServicesContext.Provider>
  )
}
