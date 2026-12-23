import { useEffect, useRef, useState, type FormEvent } from 'react'
import {
  ArrowLeft,
  Building2,
  Calculator,
  CircleAlert,
  Landmark,
  LoaderCircle,
  Store,
  type LucideIcon,
} from 'lucide-react'
import { ApiError, isNetworkError } from '@/application/errors'
import { useAuthService } from '@/di/context'
import { t, type MessageKey } from '@/domain/i18n'
import { getLandingCopy } from '@/domain/landingCopy'
import { formatVnd } from '@/domain/rootCauses'
import type { AuthProfile, AuthSession, Locale } from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { BrandLogo } from '@/components/ui/brand-logo'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

interface ProfileOption {
  id: AuthProfile
  titleKey: MessageKey
  descKey: MessageKey
  icon: LucideIcon
}

const PROFILE_OPTIONS: readonly ProfileOption[] = [
  {
    id: 'merchant_owner',
    titleKey: 'login.profile.merchant_owner.title',
    descKey: 'login.profile.merchant_owner.desc',
    icon: Store,
  },
  {
    id: 'sme_owner',
    titleKey: 'login.profile.sme_owner.title',
    descKey: 'login.profile.sme_owner.desc',
    icon: Building2,
  },
  {
    id: 'accountant',
    titleKey: 'login.profile.accountant.title',
    descKey: 'login.profile.accountant.desc',
    icon: Calculator,
  },
  {
    id: 'rm_vpbank',
    titleKey: 'login.profile.rm_vpbank.title',
    descKey: 'login.profile.rm_vpbank.desc',
    icon: Landmark,
  },
]

interface GoogleCredentialResponse {
  credential?: string
}

interface GoogleIdentityAccountsId {
  initialize: (config: {
    client_id: string
    callback: (response: GoogleCredentialResponse) => void
  }) => void
  renderButton: (
    parent: HTMLElement,
    options: {
      theme?: 'outline' | 'filled_blue' | 'filled_black'
      size?: 'large' | 'medium' | 'small'
      shape?: 'rectangular' | 'pill' | 'circle' | 'square'
      text?: 'signin_with' | 'signup_with' | 'continue_with' | 'signin'
      locale?: string
      width?: number
    },
  ) => void
}

interface GoogleWindow extends Window {
  google?: {
    accounts?: {
      id?: GoogleIdentityAccountsId
    }
  }
}

const GIS_SCRIPT_ID = 'dosana-google-gsi-script'
const GIS_SCRIPT_SRC = 'https://accounts.google.com/gsi/client'
const SLOW_LOGIN_NOTICE_MS = 5_000
const GOOGLE_BUTTON_MAX_WIDTH = 400
const GOOGLE_BUTTON_FALLBACK_WIDTH = 280

function formatLoginError(
  err: unknown,
  currentLocale: Locale,
  fallbackKey: 'login.errDemoFailed' | 'login.errGoogleFailed',
): string {
  if (err instanceof ApiError) {
    if (err.status >= 500 && err.status <= 599) {
      return t(currentLocale, 'login.errServer')
    }
    return t(currentLocale, fallbackKey)
  }
  if (isNetworkError(err)) {
    return t(currentLocale, 'login.errNetwork')
  }
  if (err instanceof Error && err.name === 'TimeoutError') {
    return t(currentLocale, 'login.errTimeout')
  }
  return t(currentLocale, fallbackKey)
}

export interface LoginGateProps {
  locale: Locale
  onLocaleChange: (locale: Locale) => void
  onAuthenticated: (session: AuthSession) => void
  onBack?: () => void
  autoFocusHeading?: boolean
}

export function LoginGate({
  locale,
  onLocaleChange,
  onAuthenticated,
  onBack,
  autoFocusHeading = false,
}: LoginGateProps) {
  const authService = useAuthService()
  const [selectedProfile, setSelectedProfile] =
    useState<AuthProfile>('merchant_owner')
  const [googleClientId, setGoogleClientId] = useState<string>('')
  const [demoEnabled, setDemoEnabled] = useState<boolean>(true)
  const [gisReady, setGisReady] = useState<boolean>(false)
  const [gisFailed, setGisFailed] = useState<boolean>(false)
  const [googleToken, setGoogleToken] = useState<string>('')
  const [busyMode, setBusyMode] = useState<'demo' | 'google' | null>(null)
  const [showSlowNotice, setShowSlowNotice] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)

  const headingRef = useRef<HTMLHeadingElement>(null)
  const googleWrapRef = useRef<HTMLDivElement | null>(null)
  const googleBtnRef = useRef<HTMLDivElement | null>(null)
  const loginAbortRef = useRef<AbortController | null>(null)
  const selectedProfileRef = useRef<AuthProfile>(selectedProfile)
  const onAuthenticatedRef = useRef(onAuthenticated)
  const localeRef = useRef<Locale>(locale)

  useEffect(() => {
    return () => {
      loginAbortRef.current?.abort()
    }
  }, [])

  useEffect(() => {
    if (busyMode === null) return
    const timer = window.setTimeout(() => {
      setShowSlowNotice(true)
    }, SLOW_LOGIN_NOTICE_MS)
    return () => {
      window.clearTimeout(timer)
      setShowSlowNotice(false)
    }
  }, [busyMode])

  useEffect(() => {
    if (autoFocusHeading) {
      headingRef.current?.focus()
    }
  }, [autoFocusHeading])

  useEffect(() => {
    selectedProfileRef.current = selectedProfile
  }, [selectedProfile])

  useEffect(() => {
    onAuthenticatedRef.current = onAuthenticated
  }, [onAuthenticated])

  useEffect(() => {
    localeRef.current = locale
  }, [locale])

  useEffect(() => {
    const controller = new AbortController()
    const loadConfig = authService.getAuthConfig?.(controller.signal)
    if (!loadConfig) return () => controller.abort()

    loadConfig
      .then((cfg) => {
        if (controller.signal.aborted) return
        setGoogleClientId(cfg.google_client_id.trim())
        setDemoEnabled(cfg.demo_enabled)
      })
      .catch(() => {
        // Keep safe defaults on config fetch failure
      })
    return () => controller.abort()
  }, [authService])

  useEffect(() => {
    if (!googleClientId) return
    const win = window as GoogleWindow
    let cancelled = false
    let initialized = false
    let lastRenderedWidth = 0

    const measureButtonWidth = (container: HTMLElement): number => {
      const measured = Math.floor(
        (googleWrapRef.current ?? container).getBoundingClientRect().width,
      )
      if (measured <= 0) return GOOGLE_BUTTON_FALLBACK_WIDTH
      return Math.min(GOOGLE_BUTTON_MAX_WIDTH, measured)
    }

    const renderGoogleButton = () => {
      if (cancelled) return
      const gsi = win.google?.accounts?.id
      const container = googleBtnRef.current
      if (!gsi || !container) return

      if (!initialized) {
        gsi.initialize({
          client_id: googleClientId,
          callback: (response: GoogleCredentialResponse) => {
            const credential = response.credential?.trim()
            if (!credential) {
              setError(t(localeRef.current, 'login.errGoogleFailed'))
              return
            }
            loginAbortRef.current?.abort()
            const controller = new AbortController()
            loginAbortRef.current = controller
            setBusyMode('google')
            setError(null)
            authService
              .loginGoogle(
                credential,
                selectedProfileRef.current,
                controller.signal,
              )
              .then((session) => {
                if (controller.signal.aborted) return
                onAuthenticatedRef.current(session)
              })
              .catch((err: unknown) => {
                if (controller.signal.aborted) return
                setError(
                  formatLoginError(
                    err,
                    localeRef.current,
                    'login.errGoogleFailed',
                  ),
                )
              })
              .finally(() => {
                if (!controller.signal.aborted) {
                  setBusyMode(null)
                }
              })
          },
        })
        initialized = true
      }

      const nextWidth = measureButtonWidth(container)
      if (nextWidth === lastRenderedWidth) return
      lastRenderedWidth = nextWidth

      container.innerHTML = ''
      gsi.renderButton(container, {
        theme: 'outline',
        size: 'large',
        shape: 'pill',
        text: 'continue_with',
        locale: locale === 'en' ? 'en' : 'vi',
        width: nextWidth,
      })
      setGisReady(true)
      setGisFailed(false)
    }

    const wrapNode = googleWrapRef.current
    const resizeObserver =
      wrapNode && typeof ResizeObserver !== 'undefined'
        ? new ResizeObserver(() => {
            if (win.google?.accounts?.id) {
              renderGoogleButton()
            }
          })
        : null
    if (resizeObserver && wrapNode) {
      resizeObserver.observe(wrapNode)
    }

    if (win.google?.accounts?.id) {
      const timer = window.setTimeout(renderGoogleButton, 0)
      return () => {
        cancelled = true
        window.clearTimeout(timer)
        resizeObserver?.disconnect()
      }
    }

    let script = document.getElementById(
      GIS_SCRIPT_ID,
    ) as HTMLScriptElement | null
    const onLoad = () => renderGoogleButton()
    const onError = () => {
      if (!cancelled) {
        setGisFailed(true)
      }
    }

    if (!script) {
      const created = document.createElement('script')
      created.id = GIS_SCRIPT_ID
      created.src = GIS_SCRIPT_SRC
      created.async = true
      created.defer = true
      created.onerror = () => {
        created.remove()
      }
      document.head.appendChild(created)
      script = created
    }
    script.addEventListener('load', onLoad)
    script.addEventListener('error', onError)

    return () => {
      cancelled = true
      resizeObserver?.disconnect()
      script?.removeEventListener('load', onLoad)
      script?.removeEventListener('error', onError)
    }
  }, [authService, googleClientId, locale])

  const handleDemoLogin = async () => {
    loginAbortRef.current?.abort()
    const controller = new AbortController()
    loginAbortRef.current = controller
    setBusyMode('demo')
    setError(null)
    try {
      const session = await authService.loginDemo(
        selectedProfile,
        controller.signal,
      )
      if (controller.signal.aborted) return
      onAuthenticated(session)
    } catch (err: unknown) {
      if (controller.signal.aborted) return
      setError(formatLoginError(err, locale, 'login.errDemoFailed'))
    } finally {
      if (!controller.signal.aborted) {
        setBusyMode(null)
      }
    }
  }

  const handleGoogleLogin = async (e: FormEvent) => {
    e.preventDefault()
    const trimmed = googleToken.trim()
    if (!trimmed) {
      setError(t(locale, 'login.errMissingToken'))
      return
    }
    loginAbortRef.current?.abort()
    const controller = new AbortController()
    loginAbortRef.current = controller
    setBusyMode('google')
    setError(null)
    try {
      const session = await authService.loginGoogle(
        trimmed,
        selectedProfile,
        controller.signal,
      )
      if (controller.signal.aborted) return
      onAuthenticated(session)
    } catch (err: unknown) {
      if (controller.signal.aborted) return
      setError(formatLoginError(err, locale, 'login.errGoogleFailed'))
    } finally {
      if (!controller.signal.aborted) {
        setBusyMode(null)
      }
    }
  }

  const isBusy = busyMode !== null
  const showManualTokenForm = import.meta.env.DEV && demoEnabled
  const copy = getLandingCopy(locale)
  const worked = copy.workedExample

  return (
    <div className="min-h-screen overflow-x-clip bg-card text-ink min-[900px]:grid min-[900px]:grid-cols-2 print:hidden">
      {/* Left Column: Header + Login Form */}
      <div className="flex min-h-screen flex-col px-4 py-3 min-[900px]:min-h-0 min-[900px]:px-12 min-[900px]:py-6">
        <header className="flex items-center justify-between gap-2">
          <BrandLogo variant="light" className="h-6 min-[900px]:h-7" />

          <div className="flex shrink-0 items-center gap-1 min-[900px]:gap-2">
            {onBack && (
              <button
                type="button"
                onClick={onBack}
                aria-label={t(locale, 'login.backToLanding')}
                className="inline-flex min-h-[44px] min-w-[44px] items-center justify-center rounded-full px-2 text-sm font-semibold text-ink-secondary transition-colors hover:bg-surface-hover hover:text-ink min-[900px]:min-w-0 min-[900px]:px-3"
              >
                <ArrowLeft
                  className="size-4 shrink-0 min-[900px]:hidden"
                  aria-hidden="true"
                />
                <span className="hidden whitespace-nowrap min-[900px]:inline">
                  {t(locale, 'login.backToLanding')}
                </span>
              </button>
            )}

            <div
              role="group"
              aria-label={t(locale, 'login.languageAriaLabel')}
              className="inline-flex shrink-0 items-center gap-0.5"
            >
              {(['vi', 'en'] as const).map((lang) => {
                const isActive = locale === lang
                return (
                  <button
                    key={lang}
                    type="button"
                    aria-pressed={isActive}
                    onClick={() => onLocaleChange(lang)}
                    className={`inline-flex min-h-[44px] min-w-[44px] items-center justify-center rounded-full px-3 text-sm uppercase transition-colors ${
                      isActive
                        ? 'bg-status-success-bg font-bold text-brand-dark'
                        : 'font-semibold text-ink-secondary hover:bg-surface-hover hover:text-ink'
                    }`}
                  >
                    {lang}
                  </button>
                )
              })}
            </div>
          </div>
        </header>

        <main className="mx-auto w-full max-w-[416px] py-4 min-[900px]:my-auto min-[900px]:py-6">
          <div className="mb-3.5 flex items-center justify-between gap-3 min-[900px]:mb-5 min-[900px]:block">
            <div className="min-w-0">
              <h1
                ref={headingRef}
                tabIndex={-1}
                className="text-[26px] leading-[1.15] font-bold tracking-[-0.02em] text-ink outline-none focus:outline-none focus-visible:outline-none min-[900px]:text-[32px]"
              >
                {t(locale, 'login.title')}
              </h1>
              <p className="mt-1 text-sm leading-normal text-ink-secondary min-[900px]:mt-2 min-[900px]:text-[15px]">
                {t(locale, 'login.subtitle')}
              </p>
            </div>
            <img
              src="/brand/dosa-wave.png"
              alt=""
              aria-hidden="true"
              width={256}
              height={285}
              draggable={false}
              className="h-[72px] w-auto shrink-0 select-none object-contain min-[900px]:hidden"
            />
          </div>

          {error && (
            <Alert
              variant="destructive"
              className="mb-3.5 border-status-danger-fg/30 bg-status-danger-bg text-status-danger-fg"
            >
              <CircleAlert className="size-4" aria-hidden="true" />
              <AlertDescription className="text-xs font-medium">
                {error}
              </AlertDescription>
            </Alert>
          )}

          <div role="status" aria-live="polite" className="sr-only">
            {showSlowNotice ? t(locale, 'login.serverWaking') : ''}
          </div>

          {showSlowNotice && (
            <p
              aria-hidden="true"
              className="mb-3.5 flex items-center gap-2 rounded-xl border border-surface-border bg-surface-subtle px-3.5 py-2.5 text-xs font-medium text-ink-secondary"
            >
              <LoaderCircle className="size-3.5 shrink-0 animate-spin text-brand" />
              <span>{t(locale, 'login.serverWaking')}</span>
            </p>
          )}

          {/* Role Picker: Connected 4-Row Radio Group */}
          <fieldset disabled={isBusy} className="min-w-0">
            <legend className="sr-only">{t(locale, 'login.chooseRole')}</legend>
            <div>
              {PROFILE_OPTIONS.map((opt) => {
                const Icon = opt.icon
                const isSelected = selectedProfile === opt.id
                return (
                  <label
                    key={opt.id}
                    className={`relative flex min-h-[58px] items-center gap-3 border border-surface-border border-t-0 px-3 py-[9px] transition-colors first:rounded-t-[16px] first:border-t last:rounded-b-[16px] has-[:focus-visible]:z-20 has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-brand min-[900px]:min-h-[62px] min-[900px]:px-3.5 min-[900px]:py-[11px] ${
                      isBusy ? 'cursor-not-allowed opacity-70' : 'cursor-pointer'
                    } ${
                      isSelected
                        ? 'z-10 bg-status-success-bg ring-[1.5px] ring-inset ring-brand'
                        : `bg-card ${isBusy ? '' : 'hover:bg-surface-hover'}`
                    }`}
                  >
                    <input
                      type="radio"
                      name="dosana-login-role"
                      value={opt.id}
                      checked={isSelected}
                      disabled={isBusy}
                      onChange={() => {
                        setSelectedProfile(opt.id)
                        setError(null)
                      }}
                      className="sr-only"
                    />
                    <Icon
                      className="size-5 shrink-0 text-brand-dark"
                      strokeWidth={1.8}
                      aria-hidden="true"
                    />
                    <span className="min-w-0 flex-1">
                      <span className="block text-[15px] leading-snug font-bold text-ink">
                        {t(locale, opt.titleKey)}
                      </span>
                      <span className="mt-0.5 block text-[13px] leading-[1.35] text-ink-subtle">
                        {t(locale, opt.descKey)}
                      </span>
                    </span>
                    <span
                      aria-hidden="true"
                      className={`size-5 shrink-0 rounded-full bg-card transition-colors ${
                        isSelected
                          ? 'border-[6px] border-brand'
                          : 'border-[1.5px] border-ink-muted'
                      }`}
                    />
                  </label>
                )
              })}
            </div>
          </fieldset>

          {!demoEnabled && !googleClientId && (
            <Alert className="mt-4 border-surface-border bg-surface-subtle text-ink-secondary">
              <CircleAlert
                className="size-4 text-status-warning-fg"
                aria-hidden="true"
              />
              <AlertDescription className="text-xs font-medium text-ink">
                {t(locale, 'login.googleNotConfigured')}
              </AlertDescription>
            </Alert>
          )}

          {demoEnabled && (
            <Button
              type="button"
              size="lg"
              disabled={isBusy}
              onClick={() => void handleDemoLogin()}
              className="mt-4 h-[50px]! w-full rounded-full bg-brand px-6 text-base font-semibold text-white hover:bg-brand-dark"
            >
              {busyMode === 'demo' ? (
                <>
                  <LoaderCircle
                    className="size-4 animate-spin"
                    aria-hidden="true"
                  />
                  <span>{t(locale, 'login.demoBusy')}</span>
                </>
              ) : (
                <span>{t(locale, 'login.demoBtn')}</span>
              )}
            </Button>
          )}

          {googleClientId && (
            <div className={demoEnabled ? '' : 'mt-4'}>
              {demoEnabled && (
                <div className="my-3.5 flex items-center gap-3 text-[13px] text-ink-muted">
                  <span
                    aria-hidden="true"
                    className="h-px flex-1 bg-surface-border"
                  />
                  <span>{t(locale, 'login.googleDivider')}</span>
                  <span
                    aria-hidden="true"
                    className="h-px flex-1 bg-surface-border"
                  />
                </div>
              )}

              <div
                ref={googleWrapRef}
                className="flex min-h-[44px] w-full items-center justify-center"
              >
                <div
                  ref={googleBtnRef}
                  className={
                    gisFailed ? 'hidden' : 'flex max-w-full justify-center'
                  }
                  aria-label={t(locale, 'login.googleBtn')}
                />
                {!gisReady && !gisFailed && (
                  <span className="inline-flex items-center gap-1.5 text-xs text-ink-muted">
                    <LoaderCircle
                      className="size-3.5 animate-spin"
                      aria-hidden="true"
                    />
                    <span>{t(locale, 'login.googleLoadingSdk')}</span>
                  </span>
                )}
                {gisFailed && (
                  <span className="inline-flex items-center gap-1.5 text-xs font-medium text-status-danger-fg">
                    <CircleAlert
                      className="size-3.5 shrink-0"
                      aria-hidden="true"
                    />
                    <span>{t(locale, 'login.googleNotConfigured')}</span>
                  </span>
                )}
              </div>

              {busyMode === 'google' && (
                <p className="mt-2 flex items-center justify-center gap-1.5 text-xs font-medium text-brand">
                  <LoaderCircle
                    className="size-3.5 animate-spin"
                    aria-hidden="true"
                  />
                  <span>{t(locale, 'login.demoBusy')}</span>
                </p>
              )}

              <p className="mt-2 text-center text-xs leading-relaxed text-ink-muted">
                {t(locale, 'login.googleRoleHint')}
              </p>

              {showManualTokenForm && (
                <details className="mt-3 rounded-xl border border-surface-border-subtle bg-surface-subtle/60 px-3 py-2">
                  <summary className="cursor-pointer text-xs font-medium text-ink-muted hover:text-ink">
                    {t(locale, 'login.googleManualToggle')}
                  </summary>
                  <form
                    onSubmit={(e) => void handleGoogleLogin(e)}
                    className="mt-2.5 flex flex-col gap-2 sm:flex-row"
                  >
                    <Label htmlFor="google-id-token-input" className="sr-only">
                      {t(locale, 'login.googleBtn')}
                    </Label>
                    <Input
                      id="google-id-token-input"
                      type="password"
                      value={googleToken}
                      onChange={(e) => setGoogleToken(e.target.value)}
                      placeholder={t(locale, 'login.googlePlaceholder')}
                      disabled={isBusy}
                      className="h-9 flex-1 rounded-lg border-surface-border bg-card font-mono text-xs"
                    />
                    <Button
                      type="submit"
                      variant="outline"
                      disabled={isBusy}
                      className="h-9 shrink-0 rounded-lg border-surface-border text-xs font-semibold text-ink hover:bg-surface-hover"
                    >
                      {busyMode === 'google' ? (
                        <LoaderCircle
                          className="size-3.5 animate-spin"
                          aria-hidden="true"
                        />
                      ) : null}
                      <span>{t(locale, 'login.googleBtn')}</span>
                    </Button>
                  </form>
                </details>
              )}
            </div>
          )}

          <p className="mt-[18px] text-[13px] leading-normal text-ink-muted">
            {t(locale, 'login.advisoryNote')}
          </p>

          {!authService.isLiveMode() && (
            <p className="mt-2 text-xs text-ink-muted">
              {t(locale, 'login.modeOffline')}
            </p>
          )}
        </main>
      </div>

      {/* Right Column (Desktop >= 900px): Deep Emerald Panel + Worked Example Card */}
      <aside
        aria-label={t(locale, 'login.example.title')}
        className="relative m-3 hidden flex-col justify-center overflow-hidden rounded-[28px] bg-brand-deep p-10 text-white min-[900px]:flex xl:p-12"
      >
        <h2 className="mx-auto w-full max-w-[460px] text-balance text-[clamp(32px,3.2vw,46px)] leading-[1.12] font-bold tracking-[-0.025em] text-white">
          {copy.hero.headlinePrefix}
          {copy.hero.headlineEmphasis}
          {copy.hero.headlineSuffix}
        </h2>

        <div className="relative mx-auto mt-[130px] w-full max-w-[460px] rounded-[22px] bg-card px-6 py-[22px] text-ink">
          <img
            src="/brand/dosa-wave.png"
            alt=""
            aria-hidden="true"
            width={256}
            height={285}
            draggable={false}
            className="pointer-events-none absolute right-[18px] bottom-[calc(100%-14px)] h-[148px] w-auto select-none object-contain"
          />

          <p className="mb-2.5 text-sm text-ink-subtle">
            {t(locale, 'login.example.title')}
          </p>

          <dl>
            <div className="flex items-baseline justify-between gap-4 py-2 text-[15px] tabular-nums">
              <dt>{t(locale, 'login.example.gross')}</dt>
              <dd className="shrink-0 whitespace-nowrap">
                {formatVnd(worked.grossVnd)}
              </dd>
            </div>
            <div className="flex items-baseline justify-between gap-4 py-2 text-[15px] tabular-nums">
              <dt>{t(locale, 'login.example.fees')}</dt>
              <dd className="shrink-0 whitespace-nowrap">
                {formatVnd(-worked.totalDeductionsVnd)}
              </dd>
            </div>
            <div className="flex items-baseline justify-between gap-4 border-t border-surface-border py-2 text-[15px] font-semibold tabular-nums">
              <dt>{t(locale, 'login.example.expected')}</dt>
              <dd className="shrink-0 whitespace-nowrap">
                {formatVnd(worked.expectedNetVnd)}
              </dd>
            </div>
            <div className="flex items-baseline justify-between gap-4 py-2 text-[15px] tabular-nums">
              <dt>{t(locale, 'login.example.received')}</dt>
              <dd className="shrink-0 whitespace-nowrap">
                {formatVnd(worked.actualReceivedVnd)}
              </dd>
            </div>
            <div className="mt-2.5 -mx-2.5 -mb-2 flex items-baseline justify-between gap-4 rounded-[14px] bg-status-warning-bg px-3.5 py-[13px] text-[17px] font-bold text-status-warning-fg tabular-nums">
              <dt>{t(locale, 'login.example.shortfall')}</dt>
              <dd className="shrink-0 whitespace-nowrap">
                {formatVnd(worked.discrepancyVnd)}
              </dd>
            </div>
          </dl>
        </div>
      </aside>
    </div>
  )
}
