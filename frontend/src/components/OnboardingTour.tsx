import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Popover as PopoverPrimitive } from 'radix-ui'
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
  target: 'nav-overview' | 'nav-tasks' | 'nav-documents' | 'ask-ai'
  placement: 'nav' | 'ask-ai'
}

interface HighlightRect {
  top: number
  left: number
  width: number
  height: number
}

interface Measurable {
  getBoundingClientRect(): DOMRect
}

const DESKTOP_MEDIA_QUERY = '(min-width: 1024px)'
const REDUCED_MOTION_QUERY = '(prefers-reduced-motion: reduce)'
const HIGHLIGHT_PADDING = 4
const TITLE_ID = 'dosana-onboarding-title'
const BODY_ID = 'dosana-onboarding-body'

const TOUR_STEPS: readonly TourStep[] = [
  {
    titleKey: 'tour.step1.title',
    bodyKey: 'tour.step1.body',
    icon: BarChart3,
    target: 'nav-overview',
    placement: 'nav',
  },
  {
    titleKey: 'tour.step2.title',
    bodyKey: 'tour.step2.body',
    icon: SquareCheckBig,
    target: 'nav-tasks',
    placement: 'nav',
  },
  {
    titleKey: 'tour.step3.title',
    bodyKey: 'tour.step3.body',
    icon: ShieldCheck,
    target: 'nav-documents',
    placement: 'nav',
  },
  {
    titleKey: 'tour.step4.title',
    bodyKey: 'tour.step4.body',
    icon: Sparkles,
    target: 'ask-ai',
    placement: 'ask-ai',
  },
]

function findStepTarget(step: TourStep): HTMLElement | null {
  const el = document.querySelector<HTMLElement>(`[data-tour="${step.target}"]`)
  if (!el) return null
  const rect = el.getBoundingClientRect()
  return rect.width > 0 && rect.height > 0 ? el : null
}

function measureHighlightRect(el: HTMLElement): HighlightRect {
  const rect = el.getBoundingClientRect()
  return {
    top: rect.top - HIGHLIGHT_PADDING,
    left: rect.left - HIGHLIGHT_PADDING,
    width: rect.width + HIGHLIGHT_PADDING * 2,
    height: rect.height + HIGHLIGHT_PADDING * 2,
  }
}

function rectsEqual(a: HighlightRect | null, b: HighlightRect | null): boolean {
  if (a === b) return true
  if (!a || !b) return false
  return (
    a.top === b.top &&
    a.left === b.left &&
    a.width === b.width &&
    a.height === b.height
  )
}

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
  const [resolvedSteps, setResolvedSteps] = useState<
    readonly TourStep[] | null
  >(null)
  const [targetRect, setTargetRect] = useState<HighlightRect | null>(null)
  const [isDesktop, setIsDesktop] = useState<boolean>(
    () => window.matchMedia(DESKTOP_MEDIA_QUERY).matches,
  )

  const anchorRef = useRef<Measurable | null>(null)
  const primaryButtonRef = useRef<HTMLButtonElement | null>(null)
  const previousFocusRef = useRef<HTMLElement | null>(null)

  // Track lg (1024px) breakpoint for desktop vs mobile/tablet placement
  useEffect(() => {
    const mediaQuery = window.matchMedia(DESKTOP_MEDIA_QUERY)
    const handleChange = (event: MediaQueryListEvent) => {
      setIsDesktop(event.matches)
    }
    setIsDesktop(mediaQuery.matches)
    mediaQuery.addEventListener('change', handleChange)
    return () => mediaQuery.removeEventListener('change', handleChange)
  }, [])

  // Resolve available steps when tour opens; reset to step 1 when closed
  useLayoutEffect(() => {
    if (!open) {
      setStepIndex(0)
      setResolvedSteps(null)
      setTargetRect(null)
      anchorRef.current = null
      return
    }
    previousFocusRef.current =
      document.activeElement instanceof HTMLElement
        ? document.activeElement
        : null
    const available = TOUR_STEPS.filter((item) => findStepTarget(item) !== null)
    setResolvedSteps(available)
    setStepIndex(0)
  }, [open])

  const hasTargets = resolvedSteps !== null && resolvedSteps.length > 0
  const activeSteps = hasTargets ? resolvedSteps : []
  const safeStepIndex = Math.min(stepIndex, Math.max(0, activeSteps.length - 1))
  const step = activeSteps[safeStepIndex] ?? null

  // Re-measure when parent re-renders (e.g., async badge widens a nav tab)
  useLayoutEffect(() => {
    if (!open || !hasTargets || !step) return
    const currentTarget = findStepTarget(step)
    anchorRef.current = currentTarget
    const nextRect = currentTarget ? measureHighlightRect(currentTarget) : null
    setTargetRect((prev) => (rectsEqual(prev, nextRect) ? prev : nextRect))
  })

  // Scroll target into view, measure highlight rect, and re-measure on resize/scroll
  useLayoutEffect(() => {
    if (!open || !hasTargets || !step) {
      anchorRef.current = null
      setTargetRect(null)
      return
    }

    const target = findStepTarget(step)
    anchorRef.current = target
    if (!target) {
      setTargetRect(null)
      return
    }

    const prefersReducedMotion = window.matchMedia(REDUCED_MOTION_QUERY).matches

    target.scrollIntoView({
      behavior: prefersReducedMotion ? 'auto' : 'smooth',
      block: 'nearest',
      inline: 'center',
    })

    const updateRect = () => {
      const currentTarget = findStepTarget(step)
      anchorRef.current = currentTarget
      const nextRect = currentTarget
        ? measureHighlightRect(currentTarget)
        : null
      setTargetRect((prev) => (rectsEqual(prev, nextRect) ? prev : nextRect))
    }

    const handleResize = () => {
      const currentTarget = findStepTarget(step)
      anchorRef.current = currentTarget
      if (!currentTarget) {
        setTargetRect(null)
        return
      }
      currentTarget.scrollIntoView({
        behavior: 'auto',
        block: 'nearest',
        inline: 'center',
      })
      updateRect()
    }

    updateRect()

    window.addEventListener('resize', handleResize, { passive: true })
    window.addEventListener('scroll', updateRect, {
      capture: true,
      passive: true,
    })

    return () => {
      window.removeEventListener('resize', handleResize)
      window.removeEventListener('scroll', updateRect, true)
    }
  }, [open, hasTargets, step])

  // Move focus to the primary button on each step
  useEffect(() => {
    if (!open || !hasTargets) return
    const rafId = window.requestAnimationFrame(() => {
      primaryButtonRef.current?.focus({ preventScroll: true })
    })
    return () => window.cancelAnimationFrame(rafId)
  }, [open, hasTargets, safeStepIndex])

  if (!open || !hasTargets || !step) return null

  const Icon = step.icon
  const isFirst = safeStepIndex === 0
  const isLast = safeStepIndex === activeSteps.length - 1
  const isAskAi = step.placement === 'ask-ai'

  const popoverSide = isAskAi ? 'top' : isDesktop ? 'right' : 'bottom'
  const popoverAlign = isAskAi ? 'end' : isDesktop ? 'start' : 'center'

  return (
    <>
      {/* Target highlight box with solid ring and light dim shadow (no backdrop blur) */}
      {targetRect && (
        <div
          aria-hidden="true"
          className={`pointer-events-none fixed z-[45] transition-[top,left,width,height] duration-200 motion-reduce:transition-none print:hidden ${
            isAskAi ? 'rounded-full' : 'rounded-xl'
          }`}
          style={{
            top: targetRect.top,
            left: targetRect.left,
            width: targetRect.width,
            height: targetRect.height,
            boxShadow:
              '0 0 0 3px var(--card), 0 0 0 9999px color-mix(in srgb, var(--ink) 35%, transparent)',
          }}
        />
      )}

      <PopoverPrimitive.Root open={open} modal>
        <PopoverPrimitive.Anchor virtualRef={anchorRef} />
        <PopoverPrimitive.Portal>
          <PopoverPrimitive.Content
            role="dialog"
            aria-labelledby={TITLE_ID}
            aria-describedby={BODY_ID}
            side={popoverSide}
            align={popoverAlign}
            sideOffset={14}
            collisionPadding={12}
            arrowPadding={14}
            onOpenAutoFocus={(event) => {
              event.preventDefault()
            }}
            onCloseAutoFocus={(event) => {
              event.preventDefault()
              const previous = previousFocusRef.current
              if (previous?.isConnected) {
                previous.focus()
              }
            }}
            onEscapeKeyDown={(event) => {
              event.preventDefault()
              onSkip()
            }}
            className="dosana-popover z-50 w-[min(22.5rem,calc(100vw-1.5rem))] rounded-[1.125rem] outline-none print:hidden"
          >
            <div className="max-h-(--radix-popover-content-available-height) overflow-y-auto rounded-[1.125rem] bg-card">
              {/* Header */}
              <div className="flex items-center justify-between gap-2 border-b border-surface-border-subtle bg-card px-3.5 py-2.5">
                <span className="inline-flex items-center gap-2 text-xs font-semibold text-brand-dark tabular-nums">
                  <span
                    aria-hidden="true"
                    className="inline-flex size-6 items-center justify-center rounded-full bg-status-success-bg text-status-success-fg"
                  >
                    <Icon className="size-3.5" strokeWidth={2} />
                  </span>
                  {t(locale, 'tour.stepLabel', {
                    step: safeStepIndex + 1,
                    total: activeSteps.length,
                  })}
                </span>
                <button
                  type="button"
                  onClick={onSkip}
                  aria-label={t(locale, 'tour.skip')}
                  className="inline-flex size-7 items-center justify-center rounded-full border border-surface-border bg-card text-ink-secondary transition-colors hover:bg-surface-hover hover:text-ink"
                >
                  <X className="size-3.5" aria-hidden="true" />
                </button>
              </div>

              {/* Body */}
              <div className="space-y-3 px-3.5 py-3">
                <div className="flex items-start gap-2.5">
                  <span
                    aria-hidden="true"
                    className="inline-flex size-9 shrink-0 items-center justify-center rounded-xl bg-status-success-bg text-brand"
                  >
                    <Icon className="size-4" strokeWidth={1.9} />
                  </span>
                  <div className="min-w-0 space-y-1" aria-live="polite">
                    <h2
                      id={TITLE_ID}
                      className="text-[0.90625rem] leading-snug font-bold tracking-tight text-ink"
                    >
                      {t(locale, step.titleKey)}
                    </h2>
                    <p
                      id={BODY_ID}
                      className="text-[0.78125rem] leading-relaxed text-ink-secondary"
                    >
                      {t(locale, step.bodyKey)}
                    </p>
                  </div>
                </div>

                {/* Step Dots */}
                <div
                  className="flex items-center justify-center gap-1.5 pt-0.5"
                  aria-hidden="true"
                >
                  {activeSteps.map((item, idx) => (
                    <span
                      key={item.titleKey}
                      className={`h-1.5 rounded-full transition-all motion-reduce:transition-none ${
                        idx === safeStepIndex
                          ? 'w-6 bg-brand'
                          : idx < safeStepIndex
                            ? 'w-2 bg-brand/45'
                            : 'w-2 bg-surface-border'
                      }`}
                    />
                  ))}
                </div>
              </div>

              {/* Footer Actions */}
              <div
                className={`flex flex-wrap items-center gap-2 border-t border-surface-border-subtle bg-surface-subtle px-3.5 py-2.5 ${
                  isLast ? 'justify-end' : 'justify-between'
                }`}
              >
                {!isLast && (
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={onSkip}
                    className="h-8 px-2 text-xs font-medium text-ink-muted hover:text-ink"
                  >
                    {t(locale, 'tour.skip')}
                  </Button>
                )}

                <div className="flex items-center gap-1.5">
                  {!isFirst && (
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => setStepIndex((i) => Math.max(0, i - 1))}
                      className="h-8 rounded-full border-surface-border px-2.5 text-xs"
                    >
                      <ArrowLeft className="size-3.5" aria-hidden="true" />
                      <span>{t(locale, 'tour.back')}</span>
                    </Button>
                  )}

                  {isLast ? (
                    <Button
                      ref={primaryButtonRef}
                      type="button"
                      size="sm"
                      onClick={onFinish}
                      className="h-8 rounded-full bg-brand px-3.5 text-xs font-semibold text-white hover:bg-brand-dark"
                    >
                      <CheckCircle2 className="size-3.5" aria-hidden="true" />
                      <span>{t(locale, 'tour.finish')}</span>
                    </Button>
                  ) : (
                    <Button
                      ref={primaryButtonRef}
                      type="button"
                      size="sm"
                      onClick={() =>
                        setStepIndex((i) =>
                          Math.min(activeSteps.length - 1, i + 1),
                        )
                      }
                      className="h-8 rounded-full bg-brand px-3.5 text-xs font-semibold text-white hover:bg-brand-dark"
                    >
                      <span>{t(locale, 'tour.next')}</span>
                      <ArrowRight className="size-3.5" aria-hidden="true" />
                    </Button>
                  )}
                </div>
              </div>
            </div>
            <PopoverPrimitive.Arrow
              width={20}
              height={10}
              className="fill-card"
            />
          </PopoverPrimitive.Content>
        </PopoverPrimitive.Portal>
      </PopoverPrimitive.Root>
    </>
  )
}
