import { useEffect, useRef, useState, type FormEvent } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  Building2,
  Calculator,
  CircleAlert,
  KeyRound,
  Landmark,
  Languages,
  LoaderCircle,
  ShieldCheck,
  Store,
  type LucideIcon,
} from 'lucide-react'
import { ApiError, isNetworkError } from '@/application/errors'
import { useAuthService } from '@/di/context'
import { t, type MessageKey } from '@/domain/i18n'
import type { AuthProfile, AuthSession, Locale } from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

interface ProfileOption {
  id: AuthProfile
  titleKey: MessageKey
  descKey: MessageKey
  badgeKey: MessageKey
  icon: LucideIcon
}

const PROFILE_OPTIONS: readonly ProfileOption[] = [
  {
    id: 'merchant_owner',
    titleKey: 'login.profile.merchant_owner.title',
    descKey: 'login.profile.merchant_owner.desc',
    badgeKey: 'login.profile.merchant_owner.badge',
    icon: Store,
  },
  {
    id: 'sme_owner',
    titleKey: 'login.profile.sme_owner.title',
    descKey: 'login.profile.sme_owner.desc',
    badgeKey: 'login.profile.sme_owner.badge',
    icon: Building2,
  },
  {
    id: 'accountant',
    titleKey: 'login.profile.accountant.title',
    descKey: 'login.profile.accountant.desc',
    badgeKey: 'login.profile.accountant.badge',
    icon: Calculator,
  },
  {
    id: 'rm_vpbank',
    titleKey: 'login.profile.rm_vpbank.title',
    descKey: 'login.profile.rm_vpbank.desc',
    badgeKey: 'login.profile.rm_vpbank.badge',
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

    const renderGoogleButton = () => {
      if (cancelled) return
      const gsi = win.google?.accounts?.id
      const container = googleBtnRef.current
      if (!gsi || !container) return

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
                formatLoginError(err, localeRef.current, 'login.errGoogleFailed'),
              )
            })
            .finally(() => {
              if (!controller.signal.aborted) {
                setBusyMode(null)
              }
            })
        },
      })

      container.innerHTML = ''
      gsi.renderButton(container, {
        theme: 'outline',
        size: 'large',
        shape: 'pill',
        text: 'continue_with',
        locale: locale === 'en' ? 'en' : 'vi',
        width: 280,
      })
      setGisReady(true)
      setGisFailed(false)
    }

    if (win.google?.accounts?.id) {
      const timer = window.setTimeout(renderGoogleButton, 0)
      return () => {
        cancelled = true
        window.clearTimeout(timer)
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

  const showManualTokenForm = import.meta.env.DEV && demoEnabled

  return (
    <div className="landing-hero-surface flex min-h-screen flex-col overflow-x-clip text-ink print:hidden">
      {/* Top Bar matching Landing */}
      <header className="border-b border-surface-border bg-surface-tint/95 backdrop-blur-sm">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-3 py-2 sm:px-6 lg:px-8">
          <div className="flex items-center gap-2.5">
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
              <span className="text-[11px] font-medium text-ink-muted">
                {t(locale, 'login.ecosystemBadge')}
              </span>
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-1.5 sm:gap-2.5">
            {onBack && (
              <Button
                type="button"
                variant="ghost"
                size="sm"
                onClick={onBack}
                className="min-h-[44px] rounded-full px-3 text-xs font-semibold text-ink-secondary hover:bg-surface-hover hover:text-ink sm:text-sm"
              >
                <ArrowLeft className="size-3.5 shrink-0" aria-hidden="true" />
                <span>{t(locale, 'login.backToLanding')}</span>
              </Button>
            )}
            <div
              role="group"
              aria-label={t(locale, 'login.languageAriaLabel')}
              className="inline-flex items-center rounded-full border border-surface-border bg-card p-0.5"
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
        </div>
      </header>

      {/* Main Content */}
      <main className="flex flex-1 items-start justify-center px-4 py-6 sm:items-center sm:px-6 sm:py-8">
        <div className="w-full max-w-3xl">
          <Card className="dosana-card overflow-hidden rounded-[22px] border border-surface-border bg-card">
            <CardContent className="space-y-5 p-5 sm:p-7">
              <div className="space-y-1.5">
                <p className="text-xs font-semibold text-brand-dark">
                  {t(locale, 'login.badge')}
                </p>
                <h1
                  ref={headingRef}
                  tabIndex={-1}
                  className="text-[24px] leading-tight font-bold tracking-tight text-ink outline-none focus:outline-none focus-visible:outline-none sm:text-[28px]"
                >
                  {t(locale, 'login.title')}
                </h1>
                <p className="text-[14px] leading-relaxed text-ink-secondary">
                  {t(locale, 'login.subtitle')}
                </p>
              </div>

              {error && (
                <Alert
                  variant="destructive"
                  className="border-status-danger-fg/30 bg-status-danger-bg text-status-danger-fg"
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
                  className="flex items-center gap-2 rounded-xl border border-surface-border bg-surface-subtle px-3.5 py-2.5 text-xs font-medium text-ink-secondary"
                >
                  <LoaderCircle className="size-3.5 shrink-0 animate-spin text-brand" />
                  <span>{t(locale, 'login.serverWaking')}</span>
                </p>
              )}

              {/* Role Picker */}
              <fieldset className="space-y-2.5">
                <legend className="text-xs font-semibold text-ink-muted">
                  {t(locale, 'login.chooseRole')}
                </legend>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  {PROFILE_OPTIONS.map((opt) => {
                    const Icon = opt.icon
                    const isSelected = selectedProfile === opt.id
                    return (
                      <button
                        key={opt.id}
                        type="button"
                        aria-pressed={isSelected}
                        onClick={() => {
                          setSelectedProfile(opt.id)
                          setError(null)
                        }}
                        className={`flex min-w-0 flex-col items-start gap-2 rounded-[16px] border p-3.5 text-left transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand ${
                          isSelected
                            ? 'border-brand bg-status-success-bg/60'
                            : 'border-surface-border bg-surface-subtle hover:border-surface-border-hover hover:bg-surface-hover'
                        }`}
                      >
                        <div className="flex w-full items-center justify-between gap-2">
                          <span
                            aria-hidden="true"
                            className={`inline-flex size-9 shrink-0 items-center justify-center rounded-xl ${
                              isSelected
                                ? 'bg-brand text-white'
                                : 'bg-status-success-bg text-brand-dark'
                            }`}
                          >
                            <Icon className="size-4" strokeWidth={1.9} />
                          </span>
                          <span className="truncate rounded-full border border-surface-border-subtle bg-card px-2.5 py-0.5 text-[11px] font-semibold text-ink-secondary tabular-nums">
                            {t(locale, opt.badgeKey)}
                          </span>
                        </div>
                        <div className="space-y-0.5">
                          <p className="text-[14px] font-bold text-ink">
                            {t(locale, opt.titleKey)}
                          </p>
                          <p className="text-xs leading-relaxed text-ink-secondary">
                            {t(locale, opt.descKey)}
                          </p>
                        </div>
                      </button>
                    )
                  })}
                </div>
              </fieldset>

              {/* Primary 1-Click Demo Entry */}
              {!demoEnabled && !googleClientId && (
                <Alert className="border-surface-border bg-surface-subtle text-ink-secondary">
                  <CircleAlert
                    className="size-4 text-status-warning-fg"
                    aria-hidden="true"
                  />
                  <AlertDescription className="text-xs font-medium text-ink">
                    {t(locale, 'login.googleNotConfigured')}
                  </AlertDescription>
                </Alert>
              )}

              <div className="flex flex-col gap-3 pt-1 sm:flex-row sm:items-center sm:justify-between">
                {demoEnabled && (
                  <Button
                    type="button"
                    size="lg"
                    disabled={busyMode !== null}
                    onClick={() => void handleDemoLogin()}
                    className="min-h-[48px] w-full rounded-full bg-brand px-7 text-[15px] font-semibold text-white hover:bg-brand-dark sm:w-auto"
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
                      <>
                        <span>{t(locale, 'login.demoBtn')}</span>
                        <ArrowRight className="size-4" aria-hidden="true" />
                      </>
                    )}
                  </Button>
                )}
                <span className="text-xs text-ink-muted">
                  {authService.isLiveMode()
                    ? t(locale, 'login.modeLive')
                    : t(locale, 'login.modeOffline')}
                </span>
              </div>

              {/* Google Sign-In (shown only when Google is configured) */}
              {googleClientId && (
                <div className="space-y-3 border-t border-surface-border-subtle pt-4">
                  <div className="space-y-1">
                    <p className="flex items-center gap-1.5 text-xs font-semibold text-ink-secondary">
                      <KeyRound
                        className="size-3.5 text-brand"
                        aria-hidden="true"
                      />
                      <span>{t(locale, 'login.googleDivider')}</span>
                    </p>
                    <p className="text-xs text-ink-muted">
                      {t(locale, 'login.googleRoleHint')}
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-3">
                    <div
                      ref={googleBtnRef}
                      className={gisFailed ? 'hidden' : 'min-h-[42px]'}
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
                    {busyMode === 'google' && (
                      <span className="inline-flex items-center gap-1.5 text-xs font-medium text-brand">
                        <LoaderCircle
                          className="size-3.5 animate-spin"
                          aria-hidden="true"
                        />
                        <span>{t(locale, 'login.demoBusy')}</span>
                      </span>
                    )}
                  </div>

                  {showManualTokenForm && (
                    <details className="rounded-xl border border-surface-border-subtle bg-surface-subtle/60 px-3 py-2">
                      <summary className="cursor-pointer text-xs font-medium text-ink-muted hover:text-ink">
                        {t(locale, 'login.googleManualToggle')}
                      </summary>
                      <form
                        onSubmit={(e) => void handleGoogleLogin(e)}
                        className="mt-2.5 flex flex-col gap-2 sm:flex-row"
                      >
                        <Label
                          htmlFor="google-id-token-input"
                          className="sr-only"
                        >
                          {t(locale, 'login.googleBtn')}
                        </Label>
                        <Input
                          id="google-id-token-input"
                          type="password"
                          value={googleToken}
                          onChange={(e) => setGoogleToken(e.target.value)}
                          placeholder={t(locale, 'login.googlePlaceholder')}
                          disabled={busyMode !== null}
                          className="h-9 flex-1 rounded-lg border-surface-border bg-card font-mono text-xs"
                        />
                        <Button
                          type="submit"
                          variant="outline"
                          disabled={busyMode !== null}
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

              {/* Advisory-Only Footer */}
              <div className="flex items-start gap-2 rounded-xl border border-surface-border-subtle bg-surface-tint px-3.5 py-2.5 text-xs leading-relaxed text-ink-secondary">
                <ShieldCheck
                  className="mt-0.5 size-4 shrink-0 text-brand"
                  aria-hidden="true"
                />
                <span>{t(locale, 'login.advisoryNote')}</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  )
}
