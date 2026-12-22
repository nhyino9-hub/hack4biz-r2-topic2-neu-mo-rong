import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  Building2,
  Calculator,
  ChevronDown,
  CircleAlert,
  Clock,
  Landmark,
  Languages,
  Menu,
  ShieldCheck,
  Store,
  TriangleAlert,
  X,
  type LucideIcon,
} from 'lucide-react'
import { DosaMascot } from '@/components/DosaMascot'
import { Button } from '@/components/ui/button'
import { ChannelBadge } from '@/components/ui/channel-badge'
import {
  getLandingCopy,
  type LandingRoleIcon,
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
            className="inline-flex min-h-[44px] items-center gap-2.5 rounded-xl pr-1 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
          >
            <span
              aria-hidden="true"
              className="inline-flex size-8 shrink-0 items-center justify-center rounded-xl bg-brand text-white sm:size-9"
            >
              <svg viewBox="0 0 28 28" className="size-5" aria-hidden="true">
                <path
                  fill="currentColor"
                  d="M5 4.5h9.2c5.3 0 9.3 3.9 9.3 9.5s-4 9.5-9.3 9.5H5v-4.2h9c2.9 0 5-2.1 5-5.3s-2.1-5.3-5-5.3H9.3v4.4H5V4.5Zm0 10.6h6.4l-2.4 3.4H5v-3.4Z"
                />
              </svg>
            </span>
            <span className="flex flex-col leading-tight">
              <span className="text-[15px] font-bold tracking-[0.06em] text-ink sm:text-base">
                DOSANA
              </span>
              <span className="hidden text-[11px] font-medium text-ink-muted sm:inline">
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
                      {formatVnd(worked.discrepancyVnd)}
                    </span>
                  </div>
                </a>
              </div>
            </div>
          </div>
        </section>

        {/* Section 2: The Problem (Multi-Channel Settlement Ledger) */}
        <section
          id="van-de"
          aria-labelledby="problem-heading"
          className="scroll-mt-20 py-14 sm:py-20"
        >
          <div className="mx-auto max-w-6xl space-y-8 px-4 sm:px-6 lg:px-8">
            <div className="max-w-2xl space-y-3">
              <h2
                id="problem-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
              >
                {copy.problem.title}
              </h2>
              <p className="text-[15.5px] leading-relaxed text-ink-secondary">
                {copy.problem.lead}
              </p>
            </div>

            <div className="overflow-hidden rounded-[22px] border border-surface-border bg-card">
              <div className="hidden grid-cols-12 gap-4 border-b border-surface-border-subtle bg-surface-tint px-6 py-3.5 text-xs font-semibold text-ink-muted md:grid">
                <div className="col-span-3">{copy.problem.channelColHeading}</div>
                <div className="col-span-4">{copy.problem.cadenceColHeading}</div>
                <div className="col-span-5">{copy.problem.gapColHeading}</div>
              </div>

              <ul className="divide-y divide-surface-border-subtle">
                {copy.problem.channels.map((ch) => (
                  <li
                    key={ch.code}
                    className="grid grid-cols-1 gap-2 px-5 py-4 transition-colors hover:bg-surface-hover/60 sm:px-6 md:grid-cols-12 md:items-start md:gap-4"
                  >
                    <div className="flex items-center gap-2.5 md:col-span-3">
                      <ChannelBadge channelCode={ch.code} />
                      <span className="text-[14.5px] font-semibold text-ink">
                        {ch.name}
                      </span>
                    </div>
                    <p className="text-[14px] leading-relaxed text-ink-secondary md:col-span-4">
                      {ch.settlementPattern}
                    </p>
                    <p className="text-[14px] leading-relaxed text-ink-muted md:col-span-5">
                      {ch.commonGap}
                    </p>
                  </li>
                ))}
              </ul>

              <div className="border-t border-surface-border bg-surface-tint px-5 py-5 sm:px-6">
                <h3 className="text-[14px] font-semibold text-ink">
                  {copy.problem.statusesHeading}
                </h3>
                <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
                  {copy.problem.statuses.map((st) => (
                    <div key={st.kind} className="space-y-1.5">
                      <StatusTag kind={st.kind} label={st.label} />
                      <p className="text-[13.5px] leading-relaxed text-ink-secondary">
                        {st.detail}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Section 3: Worked Example in Integer VND */}
        <section
          id="vi-du"
          aria-labelledby="worked-example-heading"
          className="scroll-mt-20 border-y border-surface-border-subtle bg-surface-tint py-14 sm:py-20"
        >
          <div
            ref={workedReveal.ref}
            data-visible={workedReveal.visible}
            className="landing-reveal mx-auto max-w-6xl space-y-8 px-4 sm:px-6 lg:px-8"
          >
            <div className="max-w-2xl space-y-3">
              <h2
                id="worked-example-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
              >
                {worked.sectionTitle}
              </h2>
              <p className="text-[15.5px] leading-relaxed text-ink-secondary">
                {worked.sectionLead}
              </p>
            </div>

            <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
              {/* Left: Exact Integer-VND Reconciliation Sheet */}
              <div className="overflow-hidden rounded-[22px] border border-surface-border bg-card lg:col-span-7">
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

                <div className="divide-y divide-surface-border-subtle px-5 sm:px-6">
                  {/* Gross Customer Paid */}
                  <div className="flex items-baseline justify-between gap-4 py-4">
                    <span className="text-[15px] font-semibold text-ink">
                      {worked.grossLabel}
                    </span>
                    <span className="shrink-0 text-[16px] font-bold whitespace-nowrap text-ink tabular-nums">
                      {formatVnd(worked.grossVnd)}
                    </span>
                  </div>

                  {/* Contractual Deductions */}
                  <div className="space-y-2.5 py-4">
                    <p className="text-xs font-semibold text-ink-muted">
                      {worked.deductionsHeading}
                    </p>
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
                      <span className="font-medium text-ink-secondary">
                        {worked.totalDeductionsLabel}
                      </span>
                      <span className="shrink-0 font-semibold whitespace-nowrap text-ink tabular-nums">
                        {formatVnd(-worked.totalDeductionsVnd)}
                      </span>
                    </div>
                  </div>

                  {/* Expected vs Actual */}
                  <div className="space-y-2.5 py-4">
                    <div className="flex items-baseline justify-between gap-4">
                      <span className="text-[15px] font-semibold text-ink">
                        {worked.expectedNetLabel}
                      </span>
                      <span className="shrink-0 text-[16px] font-bold whitespace-nowrap text-brand-dark tabular-nums">
                        {formatVnd(worked.expectedNetVnd)}
                      </span>
                    </div>
                    <div className="flex items-baseline justify-between gap-4">
                      <span className="text-[14.5px] text-ink-secondary">
                        {worked.actualReceivedLabel}
                      </span>
                      <span className="shrink-0 text-[15px] font-semibold whitespace-nowrap text-ink tabular-nums">
                        {formatVnd(worked.actualReceivedVnd)}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Open Discrepancy Footer */}
                <div className="border-t border-surface-border bg-status-warning-bg px-5 py-4 sm:px-6">
                  <div className="flex items-baseline justify-between gap-4">
                    <span className="text-[15px] font-bold text-status-warning-fg">
                      {worked.discrepancyLabel}
                    </span>
                    <span className="shrink-0 text-lg font-bold whitespace-nowrap text-status-warning-fg tabular-nums">
                      +{formatVnd(worked.discrepancyVnd)}
                    </span>
                  </div>
                  <p className="mt-1.5 font-mono text-xs text-status-warning-fg/90 tabular-nums">
                    {worked.formulaNote}
                  </p>
                </div>
              </div>

              {/* Right: Finding & Decision Summary */}
              <div className="space-y-5 rounded-[22px] border border-surface-border bg-card p-5 sm:p-6 lg:col-span-5">
                <div className="flex items-center gap-3.5">
                  <DosaMascot mood="analyze" className="w-16" />
                  <h3 className="text-[17px] font-bold text-ink">
                    {worked.findingHeading}
                  </h3>
                </div>

                <dl className="space-y-4">
                  <div className="space-y-1">
                    <dt className="text-xs font-semibold text-ink-muted">
                      {worked.causeLabel}
                    </dt>
                    <dd className="text-[14px] leading-relaxed text-ink">
                      {worked.causeDetail}
                    </dd>
                  </div>

                  <div className="space-y-1 border-t border-surface-border-subtle pt-3.5">
                    <dt className="text-xs font-semibold text-ink-muted">
                      {worked.approvalLabel}
                    </dt>
                    <dd className="text-[14px] leading-relaxed text-ink">
                      {worked.approvalDetail}
                    </dd>
                  </div>

                  <div className="space-y-1 border-t border-surface-border-subtle pt-3.5">
                    <dt className="text-xs font-semibold text-ink-muted">
                      {worked.actionLabel}
                    </dt>
                    <dd className="text-[14px] leading-relaxed text-ink">
                      {worked.actionDetail}
                    </dd>
                  </div>
                </dl>

                <div className="rounded-xl border border-surface-border-subtle bg-status-info-bg px-4 py-3 text-[13px] leading-relaxed text-status-info-fg">
                  {worked.inTransitNote}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Section 4: How It Works (4 Connected Steps — No 01/02 Numbering, No Card Trio) */}
        <section
          id="cach-hoat-dong"
          aria-labelledby="how-heading"
          className="scroll-mt-20 py-14 sm:py-20"
        >
          <div
            ref={stepsReveal.ref}
            data-visible={stepsReveal.visible}
            className="landing-reveal mx-auto max-w-5xl space-y-10 px-4 sm:px-6 lg:px-8"
          >
            <div className="max-w-2xl space-y-3">
              <h2
                id="how-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
              >
                {copy.howItWorks.title}
              </h2>
              <p className="text-[15.5px] leading-relaxed text-ink-secondary">
                {copy.howItWorks.lead}
              </p>
            </div>

            <ol className="divide-y divide-surface-border rounded-[22px] border border-surface-border bg-card">
              {copy.howItWorks.steps.map((step) => (
                <li
                  key={step.title}
                  className="flex flex-col gap-4 px-5 py-6 sm:flex-row sm:items-center sm:gap-6 sm:px-7"
                >
                  <div className="flex shrink-0 items-center justify-center rounded-2xl bg-surface-tint p-2.5 sm:w-28">
                    <DosaMascot mood={step.mood} className="w-20" />
                  </div>
                  <div className="space-y-1.5">
                    <h3 className="text-[17px] font-bold text-ink">
                      {step.title}
                    </h3>
                    <p className="max-w-2xl text-[14.5px] leading-relaxed text-ink-secondary">
                      {step.body}
                    </p>
                  </div>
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
                  <p className="text-[14.5px] leading-relaxed text-ink">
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

        {/* Section 6: Who It Is For (2x2 Role Matrix — 4 Roles) */}
        <section
          id="doi-tuong"
          aria-labelledby="audiences-heading"
          className="scroll-mt-20 py-14 sm:py-20"
        >
          <div className="mx-auto max-w-6xl space-y-8 px-4 sm:px-6 lg:px-8">
            <div className="max-w-2xl space-y-3">
              <h2
                id="audiences-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
              >
                {copy.audiences.title}
              </h2>
              <p className="text-[15.5px] leading-relaxed text-ink-secondary">
                {copy.audiences.lead}
              </p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              {copy.audiences.roles.map((role) => {
                const Icon = ROLE_ICONS[role.icon]
                return (
                  <article
                    key={role.title}
                    className="flex flex-col gap-3 rounded-[20px] border border-surface-border bg-card p-5 sm:p-6"
                  >
                    <div className="flex items-center gap-3">
                      <span
                        aria-hidden="true"
                        className="inline-flex size-10 shrink-0 items-center justify-center rounded-xl bg-status-success-bg text-brand-dark"
                      >
                        <Icon className="size-5" strokeWidth={1.9} />
                      </span>
                      <div>
                        <h3 className="text-[16px] font-bold text-ink">
                          {role.title}
                        </h3>
                        <p className="text-xs font-medium text-brand-dark">
                          {role.scope}
                        </p>
                      </div>
                    </div>
                    <p className="text-[14.5px] leading-relaxed text-ink-secondary">
                      {role.body}
                    </p>
                  </article>
                )
              })}
            </div>
          </div>
        </section>

        {/* Section 7: Safety & Data Governance (Deep Emerald Band) */}
        <section
          id="an-toan"
          aria-labelledby="safety-heading"
          className="scroll-mt-20 bg-brand-deep py-14 text-white sm:py-20"
        >
          <div
            ref={safetyReveal.ref}
            data-visible={safetyReveal.visible}
            className="landing-reveal mx-auto grid max-w-6xl grid-cols-1 items-start gap-10 px-4 sm:px-6 lg:grid-cols-12 lg:px-8"
          >
            <div className="space-y-5 lg:col-span-5">
              <span
                role="img"
                aria-label={copy.safety.mascotAlt}
                className="inline-flex rounded-2xl bg-card p-3"
              >
                <DosaMascot mood="protect" className="w-20" />
              </span>
              <h2
                id="safety-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-white sm:text-[32px]"
              >
                {copy.safety.title}
              </h2>
              <p className="text-[15.5px] leading-relaxed text-white/85">
                {copy.safety.lead}
              </p>
            </div>

            <ul className="divide-y divide-white/15 lg:col-span-7">
              {copy.safety.points.map((point) => (
                <li
                  key={point.title}
                  className="py-5 first:pt-0 last:pb-0"
                >
                  <h3 className="text-[17px] font-bold text-white">
                    {point.title}
                  </h3>
                  <p className="mt-1.5 text-[14.5px] leading-relaxed text-white/85">
                    {point.body}
                  </p>
                </li>
              ))}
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
            <div className="space-y-2.5">
              <h2
                id="faq-heading"
                className="text-2xl leading-snug font-bold tracking-tight text-ink sm:text-[32px]"
              >
                {copy.faq.title}
              </h2>
              <p className="text-[15px] leading-relaxed text-ink-secondary">
                {copy.faq.lead}
              </p>
            </div>

            <div className="divide-y divide-surface-border rounded-[20px] border border-surface-border bg-card">
              {copy.faq.items.map((item) => (
                <details
                  key={item.question}
                  className="landing-faq-item"
                >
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
        <section
          aria-labelledby="closing-heading"
          className="pb-16 sm:pb-24"
        >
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
              <div className="flex items-center gap-2.5">
                <span
                  aria-hidden="true"
                  className="inline-flex size-8 items-center justify-center rounded-lg bg-brand text-white"
                >
                  <svg viewBox="0 0 28 28" className="size-4" aria-hidden="true">
                    <path
                      fill="currentColor"
                      d="M5 4.5h9.2c5.3 0 9.3 3.9 9.3 9.5s-4 9.5-9.3 9.5H5v-4.2h9c2.9 0 5-2.1 5-5.3s-2.1-5.3-5-5.3H9.3v4.4H5V4.5Zm0 10.6h6.4l-2.4 3.4H5v-3.4Z"
                    />
                  </svg>
                </span>
                <span className="text-base font-bold tracking-[0.06em] text-ink">
                  DOSANA
                </span>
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
