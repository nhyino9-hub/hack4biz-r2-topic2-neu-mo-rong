import { useEffect, useRef, useState } from 'react'
import {
  ArrowDown,
  ArrowRight,
  Building2,
  Calculator,
  ChevronDown,
  CircleAlert,
  Clock,
  EyeOff,
  Landmark,
  Languages,
  Lock,
  Menu,
  ShieldCheck,
  Store,
  TriangleAlert,
  UserCheck,
  X,
  type LucideIcon,
} from 'lucide-react'
import { DosaMascot } from '@/components/DosaMascot'
import { BrandLogo } from '@/components/ui/brand-logo'
import { Button } from '@/components/ui/button'
import { ChannelBadge } from '@/components/ui/channel-badge'
import {
  getLandingCopy,
  WORKED_EXAMPLE_NUMBERS,
  type LandingFeatureTone,
  type LandingRoleIcon,
  type LandingSafetyIcon,
  type LandingStatusKind,
} from '@/domain/landingCopy'
import { formatVnd } from '@/domain/rootCauses'
import type { Locale } from '@/domain/types'

export interface LandingProps {
  locale: Locale
  onLocaleChange: (locale: Locale) => void
  onEnterLogin: () => void
  autoFocusHeading?: boolean
}

const ROLE_ICONS: Record<LandingRoleIcon, LucideIcon> = {
  store: Store,
  building: Building2,
  calculator: Calculator,
  landmark: Landmark,
}

const SAFETY_ICONS: Record<LandingSafetyIcon, LucideIcon> = {
  advisory: ShieldCheck,
  approval: UserCheck,
  privacy: EyeOff,
  consent: Lock,
}

function StatusTag({
  kind,
  label,
}: {
  kind: LandingStatusKind
  label: string
}) {
  switch (kind) {
    case 'overpaid':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full bg-status-danger-bg px-2.5 py-1 text-xs font-semibold whitespace-nowrap text-status-danger-fg">
          <CircleAlert
            className="size-3.5 shrink-0"
            strokeWidth={2.1}
            aria-hidden="true"
          />
          {label}
        </span>
      )
    case 'underpaid':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full bg-status-warning-bg px-2.5 py-1 text-xs font-semibold whitespace-nowrap text-status-warning-fg">
          <TriangleAlert
            className="size-3.5 shrink-0"
            strokeWidth={2.1}
            aria-hidden="true"
          />
          {label}
        </span>
      )
    case 'in_transit':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full bg-status-info-bg px-2.5 py-1 text-xs font-semibold whitespace-nowrap text-status-info-fg">
          <Clock
            className="size-3.5 shrink-0"
            strokeWidth={2.1}
            aria-hidden="true"
          />
          {label}
        </span>
      )
  }
}

function statusCardBorderClass(kind: LandingStatusKind): string {
  switch (kind) {
    case 'overpaid':
      return 'border-status-danger-fg/20 bg-status-danger-bg/40'
    case 'underpaid':
      return 'border-status-warning-fg/20 bg-status-warning-bg/50'
    case 'in_transit':
      return 'border-status-info-fg/20 bg-status-info-bg/50'
  }
}

function featureTileBackdropClass(tone: LandingFeatureTone): string {
  switch (tone) {
    case 'mint':
      return 'border-surface-border bg-surface-mint'
    case 'danger':
      return 'border-status-danger-fg/15 bg-status-danger-bg'
    case 'warning':
      return 'border-status-warning-fg/15 bg-status-warning-bg'
  }
}

function useRevealOnScroll() {
  const ref = useRef<HTMLDivElement>(null)
  const [visible, setVisible] = useState<boolean>(() => {
    if (typeof window === 'undefined') return true
    if (typeof IntersectionObserver === 'undefined') return true
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches
  })

  useEffect(() => {
    if (visible) return
    const node = ref.current
    if (!node) return

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setVisible(true)
          observer.disconnect()
        }
      },
      { threshold: 0.08, rootMargin: '0px 0px -32px 0px' },
    )

    observer.observe(node)
    return () => observer.disconnect()
  }, [visible])

  return { ref, visible }
}

export function Landing({
  locale,
  onLocaleChange,
  onEnterLogin,
  autoFocusHeading = false,
}: LandingProps) {
  const copy = getLandingCopy(locale)
  const [mobileMenuOpen, setMobileMenuOpen] = useState<boolean>(false)
  const [selectedSampleId, setSelectedSampleId] = useState<string>(
    copy.assistant.samples[0].id,
  )

  const headingRef = useRef<HTMLHeadingElement>(null)
  const menuButtonRef = useRef<HTMLButtonElement>(null)

  const workedReveal = useRevealOnScroll()
  const stepsReveal = useRevealOnScroll()
  const safetyReveal = useRevealOnScroll()

  useEffect(() => {
    if (autoFocusHeading) {
      headingRef.current?.focus()
    }
  }, [autoFocusHeading])

  useEffect(() => {
    if (autoFocusHeading) return
    const rawHash = window.location.hash.replace(/^#/, '')
    if (!rawHash || rawHash === 'dang-nhap') return
    let sectionId: string
    try {
      sectionId = decodeURIComponent(rawHash)
    } catch {
      sectionId = rawHash
    }
    const target = document.getElementById(sectionId)
    if (!target) return
    const prefersReducedMotion =
      typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const frameId = window.requestAnimationFrame(() => {
      target.scrollIntoView({
        behavior: prefersReducedMotion ? 'auto' : 'smooth',
      })
    })
    return () => {
      window.cancelAnimationFrame(frameId)
    }
  }, [autoFocusHeading])

  useEffect(() => {
    if (!mobileMenuOpen) return
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setMobileMenuOpen(false)
        menuButtonRef.current?.focus()
      }
    }
    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [mobileMenuOpen])

  const worked = copy.workedExample

  const activeSample =
    copy.assistant.samples.find((s) => s.id === selectedSampleId) ??
    copy.assistant.samples[0]

  const grossBase = WORKED_EXAMPLE_NUMBERS.grossVnd
  const pctOfGross = (amount: number): string =>
    `${(amount / grossBase) * 100}%`

  const moneyFlowSteps = [
    {
      key: 'gross',
      label: worked.grossLabel,
      amountText: formatVnd(WORKED_EXAMPLE_NUMBERS.grossVnd),
      offsetPct: '0%',
      barPct: pctOfGross(WORKED_EXAMPLE_NUMBERS.grossVnd),
      barClass: 'bg-brand-deep',
      amountClass: 'text-ink',
      rowClass: 'bg-card',
    },
    {
      key: 'fees',
      label: worked.totalDeductionsLabel,
      amountText: formatVnd(-WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd),
      offsetPct: pctOfGross(WORKED_EXAMPLE_NUMBERS.expectedNetVnd),
      barPct: pctOfGross(WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd),
      barClass: 'bg-ink-muted/45',
      amountClass: 'text-ink-secondary',
      rowClass: 'bg-card',
    },
    {
      key: 'expected',
      label: worked.expectedNetLabel,
      amountText: formatVnd(WORKED_EXAMPLE_NUMBERS.expectedNetVnd),
      offsetPct: '0%',
      barPct: pctOfGross(WORKED_EXAMPLE_NUMBERS.expectedNetVnd),
      barClass: 'bg-brand',
      amountClass: 'text-brand-dark',
      rowClass: 'bg-card',
    },
    {
      key: 'actual',
      label: worked.actualReceivedLabel,
      amountText: formatVnd(WORKED_EXAMPLE_NUMBERS.actualReceivedVnd),
      offsetPct: '0%',
      barPct: pctOfGross(WORKED_EXAMPLE_NUMBERS.actualReceivedVnd),
      barClass: 'bg-chart-3',
      amountClass: 'text-ink',
      rowClass: 'bg-card',
    },
    {
      key: 'gap',
      label: worked.discrepancyLabel,
      amountText: formatVnd(WORKED_EXAMPLE_NUMBERS.discrepancyVnd),
      offsetPct: pctOfGross(WORKED_EXAMPLE_NUMBERS.actualReceivedVnd),
      barPct: pctOfGross(WORKED_EXAMPLE_NUMBERS.discrepancyVnd),
      barClass: 'min-w-3 bg-status-warning-fg',
      amountClass: 'text-status-warning-fg',
      rowClass: 'bg-status-warning-bg/75',
    },
  ] as const

  return (
    <div className="min-h-screen overflow-x-clip bg-background text-ink">
      <a
        href="#main-content"
        className="landing-skip-link inline-flex min-h-[44px] items-center rounded-full bg-brand px-4 py-2.5 text-sm font-semibold text-white shadow-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand-deep"
      >
        {copy.skipToContent}
      </a>

      {/* Sticky Header Navigation */}
      <header className="sticky top-0 z-40 border-b border-surface-border bg-surface-tint/95 backdrop-blur-sm">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-2 px-3 py-2 sm:px-6 lg:px-8">
          <a
            href="#top"
            className="inline-flex min-h-[44px] items-center rounded-xl pr-1 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
          >
            <span className="flex flex-col leading-tight">
              <BrandLogo variant="light" className="h-6 sm:h-7" />
              <span className="mt-0.5 hidden text-[11px] font-medium text-ink-muted sm:inline">
                {copy.brandSubtitle}
              </span>
            </span>
          </a>

          <nav
            aria-label={copy.navAriaLabel}
            className="hidden items-center gap-1 lg:flex"
          >
            {copy.navLinks.map((link) => (
              <a
                key={link.id}
                href={`#${link.id}`}
                className="inline-flex min-h-[44px] items-center rounded-lg px-3 text-[14px] font-medium text-ink-secondary transition-colors hover:bg-surface-hover hover:text-ink"
              >
                {link.label}
              </a>
            ))}
          </nav>

          <div className="flex shrink-0 items-center gap-1.5 sm:gap-2.5">
            <div
              role="group"
              aria-label={copy.languageAriaLabel}
              className="hidden items-center rounded-full border border-surface-border bg-card p-0.5 min-[400px]:inline-flex"
            >
              <Languages
                className="mx-1.5 hidden size-3.5 text-ink-muted sm:block"
                aria-hidden="true"
              />
              {(['vi', 'en'] as const).map((lang) => (
                <button
                  key={lang}
                  type="button"
                  aria-pressed={locale === lang}
                  onClick={() => onLocaleChange(lang)}
                  className={`inline-flex min-h-[44px] min-w-[40px] items-center justify-center rounded-full px-2.5 text-xs font-semibold uppercase transition-colors sm:min-w-[44px] ${
                    locale === lang
                      ? 'bg-brand text-white'
                      : 'text-ink-secondary hover:bg-surface-hover hover:text-ink'
                  }`}
                >
                  {lang}
                </button>
              ))}
            </div>

            <Button
              type="button"
              onClick={onEnterLogin}
              className="min-h-[44px] rounded-full bg-brand px-3.5 text-xs font-semibold text-white hover:bg-brand-dark sm:px-5 sm:text-sm"
            >
              {copy.loginButton}
            </Button>

            <button
              ref={menuButtonRef}
              type="button"
              aria-expanded={mobileMenuOpen}
              aria-controls="landing-mobile-nav"
              aria-label={
                mobileMenuOpen
                  ? copy.mobileMenuCloseLabel
                  : copy.mobileMenuOpenLabel
              }
              onClick={() => setMobileMenuOpen((prev) => !prev)}
              className="inline-flex size-11 items-center justify-center rounded-xl border border-surface-border bg-card text-ink transition-colors hover:bg-surface-hover lg:hidden"
            >
              {mobileMenuOpen ? (
                <X className="size-5" aria-hidden="true" />
              ) : (
                <Menu className="size-5" aria-hidden="true" />
              )}
            </button>
          </div>
        </div>

        {/* Collapsible Mobile / Tablet Navigation */}
        {mobileMenuOpen && (
          <nav
            id="landing-mobile-nav"
            aria-label={copy.navAriaLabel}
            className="border-t border-surface-border-subtle bg-card px-4 py-3 lg:hidden"
          >
            <ul className="flex flex-col gap-1">
              {copy.navLinks.map((link) => (
                <li key={link.id}>
                  <a
                    href={`#${link.id}`}
                    onClick={() => setMobileMenuOpen(false)}
                    className="flex min-h-[44px] items-center rounded-xl px-3 text-[15px] font-medium text-ink transition-colors hover:bg-surface-hover"
                  >
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>

            <div className="mt-3 flex items-center justify-between gap-3 border-t border-surface-border-subtle pt-3 min-[400px]:hidden">
              <span className="flex items-center gap-2 text-sm font-medium text-ink-secondary">
                <Languages
                  className="size-4 text-ink-muted"
                  aria-hidden="true"
                />
                <span>{copy.languageAriaLabel}</span>
              </span>
              <div
                role="group"
                aria-label={copy.languageAriaLabel}
                className="inline-flex items-center rounded-full border border-surface-border bg-surface-subtle p-0.5"
              >
                {(['vi', 'en'] as const).map((lang) => (
                  <button
                    key={lang}
                    type="button"
                    aria-pressed={locale === lang}
                    onClick={() => onLocaleChange(lang)}
                    className={`inline-flex min-h-[44px] min-w-[44px] items-center justify-center rounded-full px-2.5 text-xs font-semibold uppercase transition-colors ${
                      locale === lang
                        ? 'bg-brand text-white'
                        : 'text-ink-secondary hover:bg-surface-hover hover:text-ink'
                    }`}
                  >
                    {lang}
                  </button>
                ))}
              </div>
            </div>
          </nav>
        )}
      </header>

      <main
        id="main-content"
        tabIndex={-1}
        className="outline-none focus:outline-none focus-visible:outline-none"
      >
        {/* Hero Section */}
        <section
          id="top"
          aria-labelledby="hero-heading"
          className="landing-hero-surface border-b border-surface-border-subtle"
        >
          <div className="mx-auto grid max-w-6xl grid-cols-1 items-center gap-10 px-4 py-12 sm:px-6 sm:py-16 lg:grid-cols-12 lg:gap-10 lg:px-8 lg:py-20">
            <div className="space-y-6 lg:col-span-7">
              <h1
                id="hero-heading"
                ref={headingRef}
                tabIndex={-1}
                className="max-w-2xl text-[34px] leading-[1.14] font-bold tracking-[-0.025em] text-ink outline-none focus:outline-none focus-visible:outline-none sm:text-[46px] lg:text-[54px] xl:text-[60px]"
              >
                {copy.hero.headlinePrefix}
                <span className="relative inline-block whitespace-nowrap text-brand">
                  {copy.hero.headlineEmphasis}
                  <svg
                    aria-hidden="true"
                    viewBox="0 0 220 14"
                    fill="none"
                    preserveAspectRatio="none"
                    className="pointer-events-none absolute -bottom-[0.1em] left-0 h-[0.16em] w-full text-brand-accent"
                  >
                    <path
                      d="M3 10.5C60 3.5 158 3 217 9.5"
                      stroke="currentColor"
                      strokeWidth="4.5"
                      strokeLinecap="round"
                    />
                  </svg>
                </span>
                {copy.hero.headlineSuffix}
              </h1>

              <p className="max-w-xl text-base leading-relaxed text-ink-secondary sm:text-[17px]">
                {copy.hero.description}
              </p>

              <div className="flex flex-col gap-3 pt-1 sm:flex-row sm:flex-wrap sm:items-center">
                <Button
                  type="button"
                  size="lg"
                  onClick={onEnterLogin}
                  className="min-h-[48px] w-full rounded-full bg-brand px-7 text-[15px] font-semibold text-white hover:bg-brand-dark sm:w-auto"
                >
                  <span>{copy.hero.primaryCta}</span>
                  <ArrowRight className="size-4" aria-hidden="true" />
                </Button>

                <a
                  href="#vi-du"
                  className="inline-flex min-h-[48px] w-full items-center justify-center rounded-full border border-surface-border bg-card px-6 text-[15px] font-semibold text-ink transition-colors hover:bg-surface-hover sm:w-auto"
                >
                  {copy.hero.secondaryCta}
                </a>
              </div>

              <p className="max-w-lg text-[13px] leading-relaxed text-ink-muted">
                {copy.hero.advisoryLine}
              </p>
            </div>

            <div className="lg:col-span-5">
              <div className="relative mx-auto flex w-full max-w-[440px] flex-col items-center gap-4 sm:block sm:min-h-[448px] lg:min-h-[468px]">
                {/* Speech bubble: above mascot on phones, overlapping upper-left of circle on sm+ */}
                <div className="dosana-card relative z-20 w-full rounded-2xl border border-surface-border bg-card px-4 py-3 sm:absolute sm:top-0 sm:left-0 sm:w-[244px]">
                  <p className="text-[13.5px] leading-snug font-medium text-ink">
                    {copy.hero.speechBubble}
                  </p>
                  <span
                    aria-hidden="true"
                    className="absolute -bottom-[6px] left-1/2 size-3 -translate-x-1/2 rotate-45 border-r border-b border-surface-border bg-card sm:right-12 sm:left-auto sm:translate-x-0"
                  />
                </div>

                {/* Soft mint circle + transparent Dosa mascot */}
                <div className="relative flex items-center justify-center sm:absolute sm:inset-x-0 sm:top-[74px]">
                  <div
                    aria-hidden="true"
                    className="landing-mascot-circle size-[236px] rounded-full sm:size-[312px] lg:size-[332px]"
                  />
                  <img
                    src="/brand/dosa-wave.png"
                    alt={copy.hero.mascotAlt}
                    width={256}
                    height={285}
                    className="pointer-events-none absolute top-1/2 left-1/2 h-auto w-[224px] -translate-x-1/2 -translate-y-[48%] object-contain select-none sm:w-[276px] lg:w-[292px]"
                  />
                </div>

                {/* Sample order result card: below mascot on phones, lower-right of circle on sm+ */}
                <a
                  href="#vi-du"
                  className="dosana-card relative z-20 block w-full rounded-2xl border border-surface-border bg-card px-4 py-3 transition-colors hover:border-surface-border-hover hover:bg-surface-tint sm:absolute sm:right-0 sm:bottom-0 sm:w-[236px]"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded-md bg-status-success-bg px-2 py-0.5 text-[11px] font-semibold text-status-success-fg">
                      {worked.sampleLabel}
                    </span>
                    <ChannelBadge channelCode={worked.channelCode} />
                  </div>
                  <p className="mt-2 font-mono text-[13px] font-semibold text-ink tabular-nums">
                    {copy.hero.sampleCardOrderPrefix} {worked.orderCode}
                  </p>
                  <div className="mt-1.5 inline-flex items-center gap-1.5 rounded-full bg-status-warning-bg px-2.5 py-0.5 text-xs font-semibold text-status-warning-fg tabular-nums">
                    <TriangleAlert
                      className="size-3 shrink-0"
                      strokeWidth={2.2}
                      aria-hidden="true"
                    />
                    <span>
                      {copy.hero.sampleCardGapPrefix}{' '}
                      {formatVnd(WORKED_EXAMPLE_NUMBERS.discrepancyVnd)}
                    </span>
                  </div>
                </a>
              </div>
            </div>
          </div>
        </section>

        {/* Section 2: Product Feature Showcase */}
        <section
          id="tinh-nang"
          aria-labelledby="features-heading"
          className="scroll-mt-20 border-b border-surface-border-subtle bg-card py-14 sm:py-20"
        >
          <div className="mx-auto max-w-6xl space-y-8 px-4 sm:px-6 lg:px-8">
            <h2
              id="features-heading"
              className="max-w-2xl text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
            >
              {copy.features.title}
            </h2>

            <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
              {copy.features.tiles.map((tile) => (
                <article
                  key={tile.id}
                  className={`flex flex-col justify-between gap-5 rounded-[24px] border p-5 sm:p-7 ${featureTileBackdropClass(tile.tone)} ${
                    tile.span === 'full' ? 'md:col-span-2' : ''
                  }`}
                >
                  <div className="max-w-xl space-y-1.5">
                    <h3 className="text-lg leading-snug font-bold text-ink sm:text-[20px]">
                      {tile.title}
                    </h3>
                    <p className="text-[14.5px] leading-relaxed text-ink-secondary sm:text-[15px]">
                      {tile.body}
                    </p>
                  </div>

                  <div className="dosana-card mt-auto overflow-hidden border border-ink/10 bg-card">
                    <img
                      src={tile.imageSrc}
                      alt={tile.imageAlt}
                      width={tile.width}
                      height={tile.height}
                      loading="lazy"
                      decoding="async"
                      className="block h-auto w-full"
                    />
                  </div>
                </article>
              ))}
            </div>

            <p className="text-[13px] text-ink-muted">
              {copy.features.sampleNote}
            </p>
          </div>
        </section>

        {/* Section 3: Multi-Channel Visual Flow -> DOSANA Hub -> 3 Status Chips */}
        <section
          id="van-de"
          aria-labelledby="problem-heading"
          className="scroll-mt-20 py-14 sm:py-20"
        >
          <div className="mx-auto max-w-6xl space-y-8 px-4 sm:px-6 lg:px-8">
            <h2
              id="problem-heading"
              className="max-w-2xl text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
            >
              {copy.problem.title}
            </h2>

            <div className="rounded-[24px] border border-surface-border bg-card p-4 sm:p-7">
              {/* Stage 1: 7 Channel Tiles (2-col grid on mobile, centered 4+3 funnel on desktop) */}
              <ul className="grid grid-cols-2 gap-2.5 sm:flex sm:flex-wrap sm:justify-center sm:gap-3">
                {copy.problem.channels.map((ch, idx) => (
                  <li
                    key={ch.code}
                    className={`flex flex-col gap-2 rounded-2xl border border-surface-border-subtle bg-surface-tint p-3.5 transition-colors hover:border-surface-border-hover hover:bg-surface-hover/70 sm:w-[calc(33.333%-0.5rem)] sm:p-4 lg:w-[calc(25%-0.6rem)] ${
                      idx === copy.problem.channels.length - 1
                        ? 'col-span-2 sm:col-span-1'
                        : ''
                    }`}
                  >
                    <div className="flex flex-col items-start gap-2 sm:flex-row sm:items-center sm:gap-2.5">
                      <span className="inline-flex shrink-0 [&>span]:size-9 [&>span]:rounded-xl [&>span>svg]:size-5">
                        <ChannelBadge channelCode={ch.code} />
                      </span>
                      <h3 className="min-w-0 text-[13.5px] leading-tight font-bold text-ink sm:text-[14px]">
                        {ch.name}
                      </h3>
                    </div>
                    <p className="text-[12.5px] leading-snug text-ink-secondary sm:text-[13px]">
                      {ch.painPoint}
                    </p>
                  </li>
                ))}
              </ul>

              {/* Flow Connector into DOSANA Hub */}
              <div
                aria-hidden="true"
                className="flex flex-col items-center py-2.5"
              >
                <div className="h-5 w-px bg-brand/35" />
                <ArrowDown
                  className="size-4 text-brand"
                  strokeWidth={2.2}
                />
              </div>

              {/* Stage 2: One Central DOSANA Hub Block */}
              <div className="mx-auto flex max-w-md flex-col items-center justify-center gap-2 rounded-2xl bg-brand-deep px-6 py-4 text-center text-white shadow-sm sm:flex-row sm:gap-4 sm:py-3.5">
                <BrandLogo
                  variant="dark"
                  decorative
                  className="h-6 sm:h-6"
                />
                <span
                  aria-hidden="true"
                  className="hidden h-5 w-px bg-white/25 sm:block"
                />
                <p className="text-[13.5px] font-medium text-white/90">
                  {copy.problem.hubSubtitle}
                </p>
              </div>

              {/* Flow Connector out to Three Statuses */}
              <div
                aria-hidden="true"
                className="flex flex-col items-center py-2.5"
              >
                <div className="h-5 w-px bg-brand/35" />
                <ArrowDown
                  className="size-4 text-brand"
                  strokeWidth={2.2}
                />
              </div>

              {/* Stage 3: Three Coloured Status Chips */}
              <ul className="grid grid-cols-1 gap-3 md:grid-cols-3">
                {copy.problem.statuses.map((st) => (
                  <li
                    key={st.kind}
                    className={`flex flex-col items-start gap-2 rounded-2xl border p-4 ${statusCardBorderClass(st.kind)}`}
                  >
                    <StatusTag kind={st.kind} label={st.label} />
                    <p className="text-[13.5px] leading-snug text-ink">
                      {st.detail}
                    </p>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </section>

        {/* Section 3: Worked Example Money Flow Picture */}
        <section
          id="vi-du"
          aria-labelledby="worked-example-heading"
          className="scroll-mt-20 border-y border-surface-border-subtle bg-surface-tint py-14 sm:py-20"
        >
          <div
            ref={workedReveal.ref}
            data-visible={workedReveal.visible}
            className="landing-reveal mx-auto max-w-5xl space-y-8 px-4 sm:px-6 lg:px-8"
          >
            <h2
              id="worked-example-heading"
              className="max-w-2xl text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
            >
              {worked.sectionTitle}
            </h2>

            <div className="overflow-hidden rounded-[24px] border border-surface-border bg-card">
              {/* Order Header Bar */}
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-surface-border-subtle bg-surface-subtle px-5 py-4 sm:px-6">
                <div className="flex flex-wrap items-center gap-2.5">
                  <span className="rounded-md bg-status-success-bg px-2.5 py-1 text-xs font-semibold text-status-success-fg">
                    {worked.sampleLabel}
                  </span>
                  <span className="font-mono text-sm font-semibold text-ink tabular-nums">
                    {worked.orderCode}
                  </span>
                  <span className="inline-flex items-center gap-1.5 text-xs font-medium text-ink-secondary">
                    <ChannelBadge channelCode={worked.channelCode} />
                    {worked.channelName}
                  </span>
                  <span className="text-xs text-ink-muted tabular-nums">
                    {worked.orderDate}
                  </span>
                </div>
                <StatusTag kind="underpaid" label={worked.statusLabel} />
              </div>

              {/* Proportional Waterfall Bars */}
              <div className="divide-y divide-surface-border-subtle">
                {moneyFlowSteps.map((step, index) => (
                  <div
                    key={step.key}
                    className={`grid grid-cols-1 gap-2 px-5 py-3.5 sm:grid-cols-12 sm:items-center sm:gap-4 sm:px-6 ${step.rowClass}`}
                  >
                    <div className="flex items-center justify-between gap-3 sm:col-span-5">
                      <div className="flex min-w-0 items-center gap-2.5">
                        <span
                          aria-hidden="true"
                          className={`inline-flex size-6 shrink-0 items-center justify-center rounded-full text-xs font-bold tabular-nums ${
                            step.key === 'gap'
                              ? 'bg-status-warning-fg text-white'
                              : 'bg-surface-mint text-brand-dark'
                          }`}
                        >
                          {index + 1}
                        </span>
                        <span
                          className={`text-[14.5px] ${
                            step.key === 'gap' || step.key === 'expected'
                              ? 'font-bold text-ink'
                              : 'font-medium text-ink'
                          }`}
                        >
                          {step.label}
                        </span>
                      </div>
                      <span
                        className={`shrink-0 text-[15px] font-bold whitespace-nowrap tabular-nums ${step.amountClass}`}
                      >
                        {step.amountText}
                      </span>
                    </div>

                    <div
                      aria-hidden="true"
                      className="flex h-3.5 w-full overflow-hidden rounded-full bg-surface-subtle sm:col-span-7"
                    >
                      <div style={{ width: step.offsetPct }} />
                      <div
                        className={`h-full rounded-full ${step.barClass}`}
                        style={{ width: step.barPct }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              {/* One-Sentence Cause Highlight */}
              <div className="flex flex-col items-start gap-3 border-t border-surface-border bg-surface-tint px-5 py-4 sm:flex-row sm:items-center sm:gap-4 sm:px-6">
                <DosaMascot mood="analyze" className="w-14 shrink-0" />
                <p className="text-[14.5px] leading-relaxed font-medium text-ink tabular-nums">
                  {worked.causeSentence}
                </p>
              </div>

              {/* Closed <details>: Full Contractual Fee Breakdown */}
              <details className="landing-faq-item border-t border-surface-border">
                <summary className="flex min-h-[52px] cursor-pointer items-center justify-between gap-4 px-5 py-3.5 text-left text-[14px] font-semibold text-brand-dark transition-colors hover:bg-surface-hover/70 focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-brand sm:px-6">
                  <span>{worked.breakdownSummaryLabel}</span>
                  <ChevronDown
                    className="landing-faq-chevron size-4 shrink-0 text-brand-dark"
                    aria-hidden="true"
                  />
                </summary>
                <div className="space-y-3 border-t border-surface-border-subtle bg-surface-subtle/60 px-5 py-4 sm:px-6">
                  <dl className="space-y-2">
                    {worked.deductions.map((item) => (
                      <div
                        key={item.label}
                        className="flex items-baseline justify-between gap-4 text-[14px]"
                      >
                        <dt className="text-ink-secondary">{item.label}</dt>
                        <dd className="shrink-0 font-medium whitespace-nowrap text-ink tabular-nums">
                          {formatVnd(-item.amountVnd)}
                        </dd>
                      </div>
                    ))}
                  </dl>
                  <div className="flex items-baseline justify-between gap-4 border-t border-surface-border-subtle pt-2.5 text-[14px]">
                    <span className="font-semibold text-ink">
                      {worked.totalDeductionsLabel}
                    </span>
                    <span className="shrink-0 font-bold whitespace-nowrap text-ink tabular-nums">
                      {formatVnd(-WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd)}
                    </span>
                  </div>
                  <p className="font-mono text-xs text-ink-muted tabular-nums">
                    {worked.formulaNote}
                  </p>
                </div>
              </details>
            </div>
          </div>
        </section>

        {/* Section 4: How It Works (4 Cards in a Row, 2x2 Tablet, 1 Col Phone) */}
        <section
          id="cach-hoat-dong"
          aria-labelledby="how-heading"
          className="scroll-mt-20 py-14 sm:py-20"
        >
          <div
            ref={stepsReveal.ref}
            data-visible={stepsReveal.visible}
            className="landing-reveal mx-auto max-w-6xl space-y-8 px-4 sm:px-6 lg:px-8"
          >
            <h2
              id="how-heading"
              className="max-w-2xl text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
            >
              {copy.howItWorks.title}
            </h2>

            <ol className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {copy.howItWorks.steps.map((step, index) => (
                <li
                  key={step.title}
                  className="flex flex-col rounded-[22px] border border-surface-border bg-card p-5"
                >
                  <div className="relative flex items-center justify-center rounded-2xl bg-surface-tint px-4 py-5">
                    <span className="absolute top-2.5 left-2.5 inline-flex size-7 items-center justify-center rounded-full bg-brand text-xs font-bold text-white tabular-nums">
                      {index + 1}
                    </span>
                    <DosaMascot mood={step.mood} className="w-32" />
                  </div>
                  <h3 className="mt-4 text-[16px] font-bold text-ink">
                    {step.title}
                  </h3>
                  <p className="mt-1.5 text-[14px] leading-relaxed text-ink-secondary">
                    {step.body}
                  </p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        {/* Section 5: Ask the Assistant (Interactive Sample Q&A Split) */}
        <section
          id="tro-ly-ai"
          aria-labelledby="assistant-heading"
          className="scroll-mt-20 border-y border-surface-border-subtle bg-surface-tint py-14 sm:py-20"
        >
          <div className="mx-auto grid max-w-6xl grid-cols-1 items-start gap-8 px-4 sm:px-6 lg:grid-cols-12 lg:gap-10 lg:px-8">
            <div className="space-y-5 lg:col-span-5">
              <h2
                id="assistant-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
              >
                {copy.assistant.title}
              </h2>
              <p className="text-[15px] leading-relaxed text-ink-secondary">
                {copy.assistant.lead}
              </p>

              <fieldset className="space-y-2.5 pt-1">
                <legend className="text-xs font-semibold text-ink-muted">
                  {copy.assistant.promptGroupLabel}
                </legend>
                <div className="flex flex-col gap-2">
                  {copy.assistant.samples.map((sample) => {
                    const isActive = sample.id === activeSample.id
                    return (
                      <button
                        key={sample.id}
                        type="button"
                        aria-pressed={isActive}
                        onClick={() => setSelectedSampleId(sample.id)}
                        className={`flex min-h-[44px] w-full items-center justify-between gap-3 rounded-xl border px-4 py-2.5 text-left text-[14px] font-semibold transition-colors ${
                          isActive
                            ? 'border-brand bg-status-success-bg text-brand-dark'
                            : 'border-surface-border bg-card text-ink hover:bg-surface-hover'
                        }`}
                      >
                        <span>{sample.buttonLabel}</span>
                        <ArrowRight
                          className={`size-4 shrink-0 ${
                            isActive ? 'text-brand-dark' : 'text-ink-muted'
                          }`}
                          aria-hidden="true"
                        />
                      </button>
                    )
                  })}
                </div>
              </fieldset>
            </div>

            <div className="rounded-[22px] border border-surface-border bg-card p-5 sm:p-6 lg:col-span-7">
              <div className="flex items-center justify-between gap-3 border-b border-surface-border-subtle pb-4">
                <div className="flex items-center gap-3">
                  <DosaMascot mood="think" className="w-12" />
                  <div>
                    <p className="text-sm font-bold text-ink">
                      {copy.assistant.assistantLabel}
                    </p>
                    <p className="text-xs font-medium text-brand-dark">
                      {copy.assistant.sampleLabel}
                    </p>
                  </div>
                </div>
              </div>

              <div className="mt-5 space-y-4">
                {/* Sample User Question */}
                <div className="space-y-1">
                  <p className="text-xs font-medium text-ink-muted">
                    {copy.assistant.userLabel}
                  </p>
                  <div className="rounded-2xl rounded-tl-sm bg-surface-mint px-4 py-3 text-[14.5px] font-medium text-ink">
                    {activeSample.question}
                  </div>
                </div>

                {/* Sample Assistant Reply */}
                <div className="space-y-3 rounded-2xl border border-surface-border-subtle bg-surface-subtle p-4 sm:p-5">
                  <p className="text-[14.5px] leading-relaxed text-ink tabular-nums">
                    {activeSample.answer}
                  </p>

                  <div className="flex flex-wrap items-center gap-2 pt-1">
                    <span className="text-xs font-medium text-ink-muted">
                      {activeSample.evidenceLabel}:
                    </span>
                    {activeSample.evidenceIds.map((refId) => (
                      <span
                        key={refId}
                        className="rounded-md border border-surface-border bg-card px-2 py-0.5 text-xs font-medium text-ink tabular-nums"
                      >
                        {refId}
                      </span>
                    ))}
                  </div>

                  <p className="border-t border-surface-border-subtle pt-3 text-[13.5px] font-medium text-brand-dark">
                    {activeSample.nextStep}
                  </p>
                </div>

                <p className="flex items-start gap-2 text-xs leading-relaxed text-ink-muted">
                  <ShieldCheck
                    className="mt-0.5 size-4 shrink-0 text-brand"
                    aria-hidden="true"
                  />
                  <span>{copy.assistant.advisoryDisclaimer}</span>
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* Section 6: Roles (4 Compact Cards with Permission Chips) */}
        <section
          id="doi-tuong"
          aria-labelledby="audiences-heading"
          className="scroll-mt-20 py-14 sm:py-20"
        >
          <div className="mx-auto max-w-6xl space-y-8 px-4 sm:px-6 lg:px-8">
            <h2
              id="audiences-heading"
              className="max-w-2xl text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
            >
              {copy.audiences.title}
            </h2>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {copy.audiences.roles.map((role) => {
                const Icon = ROLE_ICONS[role.icon]
                const isRestricted = Boolean(role.restricted)
                return (
                  <article
                    key={role.title}
                    className={`flex flex-col justify-between gap-4 rounded-[20px] border border-surface-border p-5 ${
                      isRestricted ? 'bg-surface-tint' : 'bg-card'
                    }`}
                  >
                    <div className="flex items-start gap-3.5">
                      <span
                        aria-hidden="true"
                        className={`inline-flex size-10 shrink-0 items-center justify-center rounded-xl ${
                          isRestricted
                            ? 'bg-status-info-bg text-status-info-fg'
                            : 'bg-status-success-bg text-brand-dark'
                        }`}
                      >
                        <Icon className="size-5" strokeWidth={1.9} />
                      </span>
                      <div className="min-w-0 space-y-1">
                        <h3 className="text-[16px] font-bold text-ink">
                          {role.title}
                        </h3>
                        <p className="text-[14px] leading-snug text-ink-secondary tabular-nums">
                          {role.body}
                        </p>
                      </div>
                    </div>

                    <ul className="flex flex-wrap gap-1.5 border-t border-surface-border-subtle pt-3">
                      {role.permissions.map((perm) => (
                        <li
                          key={perm}
                          className={`rounded-full px-2.5 py-1 text-[11.5px] font-semibold whitespace-nowrap ${
                            isRestricted
                              ? 'bg-status-info-bg text-status-info-fg'
                              : 'bg-status-success-bg text-status-success-fg'
                          }`}
                        >
                          {perm}
                        </li>
                      ))}
                    </ul>
                  </article>
                )
              })}
            </div>
          </div>
        </section>

        {/* Section 7: Safety & Data Governance (Deep Emerald Band + 2x2 Grid) */}
        <section
          id="an-toan"
          aria-labelledby="safety-heading"
          className="scroll-mt-20 bg-brand-deep py-14 text-white sm:py-20"
        >
          <div
            ref={safetyReveal.ref}
            data-visible={safetyReveal.visible}
            className="landing-reveal mx-auto grid max-w-6xl grid-cols-1 items-start gap-8 px-4 sm:px-6 lg:grid-cols-12 lg:gap-10 lg:px-8"
          >
            <div className="space-y-4 lg:col-span-4">
              <span
                role="img"
                aria-label={copy.safety.mascotAlt}
                className="inline-flex rounded-2xl bg-card p-3"
              >
                <DosaMascot mood="protect" className="w-24" />
              </span>
              <h2
                id="safety-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-white sm:text-[32px]"
              >
                {copy.safety.title}
              </h2>
              <p className="text-[15px] leading-relaxed text-white/85">
                {copy.safety.lead}
              </p>
            </div>

            <ul className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:col-span-8">
              {copy.safety.points.map((point) => {
                const Icon = SAFETY_ICONS[point.icon]
                return (
                  <li
                    key={point.title}
                    className="flex flex-col gap-2.5 rounded-2xl border border-white/15 bg-white/10 p-5"
                  >
                    <span
                      aria-hidden="true"
                      className="inline-flex size-9 items-center justify-center rounded-xl bg-white/15 text-white"
                    >
                      <Icon className="size-5" strokeWidth={2} />
                    </span>
                    <h3 className="text-[16px] font-bold text-white">
                      {point.title}
                    </h3>
                    <p className="text-[14px] leading-snug text-white/85 tabular-nums">
                      {point.body}
                    </p>
                  </li>
                )
              })}
            </ul>
          </div>
        </section>

        {/* Section 8: FAQ (Reading-Width Native <details>) */}
        <section
          id="cau-hoi"
          aria-labelledby="faq-heading"
          className="scroll-mt-20 py-14 sm:py-20"
        >
          <div className="mx-auto max-w-3xl space-y-8 px-4 sm:px-6">
            <h2
              id="faq-heading"
              className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
            >
              {copy.faq.title}
            </h2>

            <div className="divide-y divide-surface-border rounded-[20px] border border-surface-border bg-card">
              {copy.faq.items.map((item) => (
                <details key={item.question} className="landing-faq-item">
                  <summary className="flex min-h-[56px] cursor-pointer items-center justify-between gap-4 px-5 py-4 text-left text-[15.5px] font-semibold text-ink transition-colors hover:bg-surface-hover/70 focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-brand sm:px-6">
                    <span>{item.question}</span>
                    <ChevronDown
                      className="landing-faq-chevron size-5 shrink-0 text-ink-muted"
                      aria-hidden="true"
                    />
                  </summary>
                  <div className="px-5 pb-5 text-[14.5px] leading-relaxed text-ink-secondary sm:px-6">
                    {item.answer}
                  </div>
                </details>
              ))}
            </div>
          </div>
        </section>

        {/* Section 9: Closing Call to Action */}
        <section aria-labelledby="closing-heading" className="pb-16 sm:pb-24">
          <div className="mx-auto max-w-4xl px-4 sm:px-6">
            <div className="flex flex-col items-start justify-between gap-6 rounded-[24px] border border-surface-border bg-card p-6 sm:flex-row sm:items-center sm:p-10">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:gap-5">
                <DosaMascot mood="greet" className="w-20" />
                <div className="space-y-2">
                  <h2
                    id="closing-heading"
                    className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[26px]"
                  >
                    {copy.closing.title}
                  </h2>
                  <p className="max-w-lg text-[15px] leading-relaxed text-ink-secondary">
                    {copy.closing.body}
                  </p>
                </div>
              </div>

              <Button
                type="button"
                size="lg"
                onClick={onEnterLogin}
                className="min-h-[48px] w-full shrink-0 rounded-full bg-brand px-7 text-[15px] font-semibold text-white hover:bg-brand-dark sm:w-auto"
              >
                <span>{copy.closing.cta}</span>
                <ArrowRight className="size-4" aria-hidden="true" />
              </Button>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-surface-border bg-surface-subtle">
        <div className="mx-auto max-w-6xl space-y-8 px-4 py-10 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 gap-8 sm:grid-cols-12">
            <div className="space-y-2.5 sm:col-span-5">
              <div className="flex items-center">
                <BrandLogo variant="light" className="h-7" />
              </div>
              <p className="text-sm font-medium text-ink-secondary">
                {copy.footer.ecosystemNote}
              </p>
              <p className="max-w-sm text-xs leading-relaxed text-ink-muted">
                {copy.footer.disclosure}
              </p>
            </div>

            <div className="space-y-2.5 sm:col-span-4">
              <p className="text-xs font-semibold text-ink-muted">
                {copy.footer.navHeading}
              </p>
              <ul className="grid grid-cols-2 gap-x-4 gap-y-1">
                {copy.navLinks.map((link) => (
                  <li key={link.id}>
                    <a
                      href={`#${link.id}`}
                      className="inline-flex min-h-[44px] items-center text-sm text-ink-secondary transition-colors hover:text-ink"
                    >
                      {link.label}
                    </a>
                  </li>
                ))}
              </ul>
            </div>

            <div className="space-y-3 sm:col-span-3">
              <p className="text-xs font-semibold text-ink-muted">
                {copy.footer.accessHeading}
              </p>
              <Button
                type="button"
                variant="outline"
                onClick={onEnterLogin}
                className="min-h-[44px] rounded-full border-surface-border bg-card px-5 text-sm font-semibold text-ink hover:bg-surface-hover"
              >
                {copy.loginButton}
              </Button>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}
