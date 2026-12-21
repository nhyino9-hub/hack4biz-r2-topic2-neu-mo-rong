import { useEffect, useState } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  ShieldCheck,
  Sparkles,
  SquareCheckBig,
  X,
  type LucideIcon,
} from 'lucide-react'
import { t, type MessageKey } from '@/domain/i18n'
import type { Locale } from '@/domain/types'
import { Button } from '@/components/ui/button'

interface TourStep {
  titleKey: MessageKey
  bodyKey: MessageKey
  icon: LucideIcon
}

const TOUR_STEPS: readonly TourStep[] = [
  {
    titleKey: 'tour.step1.title',
    bodyKey: 'tour.step1.body',
    icon: BarChart3,
  },
  {
    titleKey: 'tour.step2.title',
    bodyKey: 'tour.step2.body',
    icon: SquareCheckBig,
  },
  {
    titleKey: 'tour.step3.title',
    bodyKey: 'tour.step3.body',
    icon: ShieldCheck,
  },
  {
    titleKey: 'tour.step4.title',
    bodyKey: 'tour.step4.body',
    icon: Sparkles,
  },
]

export interface OnboardingTourProps {
  open: boolean
  locale: Locale
  onFinish: () => void
  onSkip: () => void
}

export function OnboardingTour({
  open,
  locale,
  onFinish,
  onSkip,
}: OnboardingTourProps) {
  const [stepIndex, setStepIndex] = useState<number>(0)

  useEffect(() => {
    if (!open) return
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setStepIndex(0)
        onSkip()
      }
    }
    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [open, onSkip])

  if (!open) return null

  const step = TOUR_STEPS[stepIndex] ?? TOUR_STEPS[0]
  const Icon = step.icon
  const isFirst = stepIndex === 0
  const isLast = stepIndex === TOUR_STEPS.length - 1

  const handleCloseSkip = () => {
    setStepIndex(0)
    onSkip()
  }

  const handleComplete = () => {
    setStepIndex(0)
    onFinish()
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/35 p-4 backdrop-blur-[2px] print:hidden"
      role="dialog"
      aria-modal="true"
      aria-labelledby="dosana-onboarding-title"
    >
      <div className="dosana-card w-full max-w-lg overflow-hidden rounded-[22px] border border-surface-border bg-card shadow-xl">
        {/* Header */}
        <div className="flex items-center justify-between gap-2 border-b border-surface-border-subtle bg-surface-tint px-5 py-3.5">
          <span className="inline-flex items-center gap-2 text-xs font-semibold text-brand-dark tabular-nums">
            <span
              aria-hidden="true"
              className="inline-flex size-6 items-center justify-center rounded-full bg-status-success-bg text-status-success-fg"
            >
              <Icon className="size-3.5" strokeWidth={2} />
            </span>
            {t(locale, 'tour.stepLabel', {
              step: stepIndex + 1,
              total: TOUR_STEPS.length,
            })}
          </span>
          <button
            type="button"
            onClick={handleCloseSkip}
            aria-label={t(locale, 'tour.skip')}
            className="inline-flex size-8 items-center justify-center rounded-full border border-surface-border bg-card text-ink-secondary transition-colors hover:bg-surface-hover hover:text-ink"
          >
            <X className="size-4" aria-hidden="true" />
          </button>
        </div>

        {/* Body */}
        <div className="space-y-4 px-5 py-5">
          <div className="flex items-start gap-3.5">
            <span
              aria-hidden="true"
              className="inline-flex size-11 shrink-0 items-center justify-center rounded-2xl bg-status-success-bg text-brand"
            >
              <Icon className="size-5" strokeWidth={1.9} />
            </span>
            <div className="space-y-1.5">
              <h2
                id="dosana-onboarding-title"
                className="text-[16px] font-bold tracking-tight text-ink"
              >
                {t(locale, step.titleKey)}
              </h2>
              <p className="text-[13.5px] leading-relaxed text-ink-secondary">
                {t(locale, step.bodyKey)}
              </p>
            </div>
          </div>

          {/* Step Dots */}
          <div
            className="flex items-center justify-center gap-2 pt-1"
            aria-hidden="true"
          >
            {TOUR_STEPS.map((item, idx) => (
              <span
                key={item.titleKey}
                className={`h-2 rounded-full transition-all ${
                  idx === stepIndex
                    ? 'w-7 bg-brand'
                    : idx < stepIndex
                      ? 'w-2.5 bg-brand/45'
                      : 'w-2.5 bg-surface-border'
                }`}
              />
            ))}
          </div>
        </div>

        {/* Footer Actions */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-surface-border-subtle bg-surface-subtle px-5 py-3.5">
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={handleCloseSkip}
            className="text-xs font-medium text-ink-muted hover:text-ink"
          >
            {t(locale, 'tour.skip')}
          </Button>

          <div className="flex items-center gap-2">
            {!isFirst && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => setStepIndex((i) => Math.max(0, i - 1))}
                className="rounded-full border-surface-border text-xs"
              >
                <ArrowLeft className="size-3.5" aria-hidden="true" />
                <span>{t(locale, 'tour.back')}</span>
              </Button>
            )}

            {isLast ? (
              <Button
                type="button"
                size="sm"
                onClick={handleComplete}
                className="rounded-full bg-brand px-4 text-xs font-semibold text-white hover:bg-brand-dark"
              >
                <CheckCircle2 className="size-3.5" aria-hidden="true" />
                <span>{t(locale, 'tour.finish')}</span>
              </Button>
            ) : (
              <Button
                type="button"
                size="sm"
                onClick={() =>
                  setStepIndex((i) => Math.min(TOUR_STEPS.length - 1, i + 1))
                }
                className="rounded-full bg-brand px-4 text-xs font-semibold text-white hover:bg-brand-dark"
              >
                <span>{t(locale, 'tour.next')}</span>
                <ArrowRight className="size-3.5" aria-hidden="true" />
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
