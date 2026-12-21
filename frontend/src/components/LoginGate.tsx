import { useEffect, useRef, useState, type FormEvent } from 'react'
import {
  Building2,
  Calculator,
  CircleAlert,
  KeyRound,
  Landmark,
  Languages,
  LoaderCircle,
  ShieldCheck,
  Sparkles,
  Store,
  type LucideIcon,
} from 'lucide-react'
import { useAuthService } from '@/di/context'
import { t, type MessageKey } from '@/domain/i18n'
import type { AuthProfile, AuthSession, Locale } from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

interface ProfileOption {
  id: AuthProfile
  titleKey: MessageKey
  descKey: MessageKey
  badge: string
  icon: LucideIcon
}

const PROFILE_OPTIONS: readonly ProfileOption[] = [
  {
    id: 'merchant_owner',
    titleKey: 'login.profile.merchant_owner.title',
    descKey: 'login.profile.merchant_owner.desc',
    badge: 'HKD · MCH-018',
    icon: Store,
  },
  {
    id: 'sme_owner',
    titleKey: 'login.profile.sme_owner.title',
    descKey: 'login.profile.sme_owner.desc',
    badge: 'SME · MCH-011',
    icon: Building2,
  },
  {
    id: 'accountant',
    titleKey: 'login.profile.accountant.title',
    descKey: 'login.profile.accountant.desc',
    badge: 'Finance Ops',
    icon: Calculator,
  },
  {
    id: 'rm_vpbank',
    titleKey: 'login.profile.rm_vpbank.title',
    descKey: 'login.profile.rm_vpbank.desc',
    badge: 'SC-7 Only',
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

export interface LoginGateProps {
  locale: Locale
  onLocaleChange: (locale: Locale) => void
  onAuthenticated: (session: AuthSession) => void
}

export function LoginGate({
  locale,
  onLocaleChange,
  onAuthenticated,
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
  const [error, setError] = useState<string | null>(null)

  const googleBtnRef = useRef<HTMLDivElement | null>(null)
  const selectedProfileRef = useRef<AuthProfile>(selectedProfile)
  const onAuthenticatedRef = useRef(onAuthenticated)
  const localeRef = useRef<Locale>(locale)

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
          setBusyMode('google')
          setError(null)
          authService
            .loginGoogle(credential, selectedProfileRef.current)
            .then((session) => {
              onAuthenticatedRef.current(session)
            })
            .catch((err: unknown) => {
              setError(
                err instanceof Error
                  ? err.message
                  : t(localeRef.current, 'login.errGoogleFailed'),
              )
            })
            .finally(() => {
              setBusyMode(null)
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
      script = document.createElement('script')
      script.id = GIS_SCRIPT_ID
      script.src = GIS_SCRIPT_SRC
      script.async = true
      script.defer = true
      document.head.appendChild(script)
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
    setBusyMode('demo')
    setError(null)
    try {
      const session = await authService.loginDemo(selectedProfile)
      onAuthenticated(session)
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : t(locale, 'login.errDemoFailed'),
      )
    } finally {
      setBusyMode(null)
    }
  }

  const handleGoogleLogin = async (e: FormEvent) => {
    e.preventDefault()
    const trimmed = googleToken.trim()
    if (!trimmed) {
      setError(t(locale, 'login.errMissingToken'))
      return
    }
    setBusyMode('google')
    setError(null)
    try {
      const session = await authService.loginGoogle(trimmed, selectedProfile)
      onAuthenticated(session)
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : t(locale, 'login.errGoogleFailed'),
      )
    } finally {
      setBusyMode(null)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4 sm:p-6 print:hidden">
      <div className="w-full max-w-3xl space-y-5">
        {/* Top Brand + Language Bar */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <span
              aria-hidden="true"
              className="inline-flex size-10 items-center justify-center rounded-xl bg-brand text-white shadow-xs"
            >
              <svg viewBox="0 0 28 28" className="size-6" aria-hidden="true">
                <path
                  fill="currentColor"
                  d="M5 4.5h9.2c5.3 0 9.3 3.9 9.3 9.5s-4 9.5-9.3 9.5H5v-4.2h9c2.9 0 5-2.1 5-5.3s-2.1-5.3-5-5.3H9.3v4.4H5V4.5Zm0 10.6h6.4l-2.4 3.4H5v-3.4Z"
                />
              </svg>
            </span>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-lg font-bold tracking-[0.06em] text-ink">
                  DOSANA
                </span>
                <Badge
                  variant="outline"
                  className="border-surface-border bg-card text-[11px] font-semibold text-brand-dark"
                >
                  {t(locale, 'login.ecosystemBadge')}
                </Badge>
              </div>
              <p className="text-xs text-ink-muted">{t(locale, 'login.badge')}</p>
            </div>
          </div>

          <div
            role="group"
            aria-label="Language"
            className="inline-flex items-center rounded-full border border-surface-border bg-card p-0.5 shadow-xs"
          >
            <Languages
              className="mx-2 size-3.5 text-ink-muted"
              aria-hidden="true"
            />
            {(['vi', 'en'] as const).map((lang) => (
              <button
                key={lang}
                type="button"
                aria-pressed={locale === lang}
                onClick={() => onLocaleChange(lang)}
                className={`rounded-full px-2.5 py-1 text-xs font-semibold uppercase transition-colors ${
                  locale === lang
                    ? 'bg-brand text-white'
                    : 'text-ink-secondary hover:bg-surface-hover'
                }`}
              >
                {lang}
              </button>
            ))}
          </div>
        </div>

        {/* Main Card */}
        <Card className="dosana-card overflow-hidden rounded-[22px] border border-surface-border bg-card">
          <CardContent className="space-y-6 p-5 sm:p-7">
            <div className="space-y-1.5">
              <h1 className="text-[22px] font-bold tracking-tight text-ink sm:text-[24px]">
                {t(locale, 'login.title')}
              </h1>
              <p className="text-[13.5px] leading-relaxed text-ink-muted">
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

            {/* Role Picker */}
            <fieldset className="space-y-2.5">
              <legend className="text-xs font-semibold tracking-wide text-ink-secondary uppercase">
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
                      className={`flex flex-col items-start gap-2 rounded-[14px] border p-3.5 text-left transition-all focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand ${
                        isSelected
                          ? 'border-brand bg-status-success-bg/60 shadow-xs'
                          : 'border-surface-border bg-surface-subtle hover:bg-surface-hover'
                      }`}
                    >
                      <div className="flex w-full items-center justify-between gap-2">
                        <span
                          aria-hidden="true"
                          className={`inline-flex size-8 items-center justify-center rounded-lg ${
                            isSelected
                              ? 'bg-brand text-white'
                              : 'bg-card text-brand-dark'
                          }`}
                        >
                          <Icon className="size-4" strokeWidth={1.9} />
                        </span>
                        <span className="rounded-full bg-card px-2 py-0.5 font-mono text-[10.5px] font-semibold text-ink-secondary tabular-nums">
                          {opt.badge}
                        </span>
                      </div>
                      <div className="space-y-1">
                        <p className="text-[13.5px] font-semibold text-ink">
                          {t(locale, opt.titleKey)}
                        </p>
                        <p className="text-xs leading-relaxed text-ink-muted">
                          {t(locale, opt.descKey)}
                        </p>
                      </div>
                    </button>
                  )
                })}
              </div>
            </fieldset>

            {/* Primary 1-Click Demo Entry */}
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
              <Button
                type="button"
                size="lg"
                disabled={busyMode !== null}
                onClick={() => void handleDemoLogin()}
                className="w-full rounded-full bg-brand px-6 text-white hover:bg-brand-dark sm:w-auto"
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
                    <Sparkles className="size-4" aria-hidden="true" />
                    <span>{t(locale, 'login.demoBtn')}</span>
                  </>
                )}
              </Button>
              <span className="text-xs text-ink-muted">
                {authService.isLiveMode()
                  ? t(locale, 'login.modeLive')
                  : t(locale, 'login.modeOffline')}
              </span>
            </div>

            {/* Google Sign-In (Google Identity Services Popup + Optional Advanced Fallback) */}
            <div className="space-y-3 border-t border-surface-border-subtle pt-4">
              <div className="space-y-1">
                <p className="flex items-center gap-1.5 text-xs font-semibold text-ink-secondary">
                  <KeyRound className="size-3.5 text-brand" aria-hidden="true" />
                  <span>{t(locale, 'login.googleDivider')}</span>
                </p>
                <p className="text-[11.5px] text-ink-muted">
                  {t(locale, 'login.googleRoleHint')}
                </p>
              </div>

              {googleClientId ? (
                <div className="flex flex-wrap items-center gap-3">
                  <div
                    ref={googleBtnRef}
                    className="min-h-[42px]"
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
              ) : (
                <p className="rounded-lg border border-surface-border-subtle bg-surface-subtle px-3 py-2 text-xs text-ink-muted">
                  {t(locale, 'login.googleNotConfigured')}
                </p>
              )}

              {demoEnabled && (
                <details className="rounded-lg border border-surface-border-subtle bg-surface-subtle/60 px-3 py-2">
                  <summary className="cursor-pointer text-[11.5px] font-medium text-ink-muted hover:text-ink">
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

            {/* Advisory-Only Footer */}
            <div className="flex items-start gap-2 rounded-xl border border-surface-border-subtle bg-surface-tint px-3.5 py-2.5 text-xs text-ink-secondary">
              <ShieldCheck
                className="mt-0.5 size-4 shrink-0 text-brand"
                aria-hidden="true"
              />
              <span>{t(locale, 'login.advisoryNote')}</span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
