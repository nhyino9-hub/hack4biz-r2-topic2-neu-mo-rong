import { lazy, StrictMode, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { ErrorBoundary } from './components/ErrorBoundary.tsx'
import { AppServicesProvider } from './di/AppServicesProvider.tsx'

const Hero = lazy(() => import('./components/ui/syntra-hero.tsx'))
const showHero = new URLSearchParams(window.location.search).get('demo') === 'hero'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ErrorBoundary>
      <AppServicesProvider>
        {showHero ? (
          <Suspense fallback={null}>
            <Hero />
          </Suspense>
        ) : (
          <App />
        )}
      </AppServicesProvider>
    </ErrorBoundary>
  </StrictMode>,
)
