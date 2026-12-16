import { lazy, StrictMode, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { ErrorBoundary } from './components/ErrorBoundary.tsx'

const Hero = lazy(() => import('./components/ui/syntra-hero.tsx'))
const showHero = new URLSearchParams(window.location.search).get('demo') === 'hero'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ErrorBoundary>
      {showHero ? (
        <Suspense fallback={null}>
          <Hero />
        </Suspense>
      ) : (
        <App />
      )}
    </ErrorBoundary>
  </StrictMode>,
)
