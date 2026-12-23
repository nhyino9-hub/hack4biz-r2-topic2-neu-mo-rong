import { useEffect, useState } from 'react'
import {
  CircleAlert,
  LoaderCircle,
  Lock,
  ShieldCheck,
  ShieldOff,
  X,
} from 'lucide-react'
import { errorText } from '@/application/errors'
import { useConsentWriter } from '@/di/context'
import { t, type MessageKey } from '@/domain/i18n'
import type {
  ActorRole,
  ConsentPurposeKey,
  ConsentWriteResponse,
  Locale,
  Merchant,
} from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'

export interface ConsentGateModalProps {
  open: boolean
  purpose: ConsentPurposeKey
  merchant: Merchant
  locale: Locale
  actorRole: ActorRole
  representativeName?: string
  isRevoked?: boolean
  onGranted: (result: ConsentWriteResponse) => void
  onClose: () => void
}

function purposeKeys(purpose: ConsentPurposeKey): {
  titleKey: MessageKey
  descKey: MessageKey
  scopeKey: MessageKey
} {
  switch (purpose) {
    case 'data_processing':
      return {
        titleKey: 'consentModal.purpose.data_processing.title',
        descKey: 'consentModal.purpose.data_processing.desc',
        scopeKey: 'consentModal.purpose.data_processing.scope',
      }
    case 'vpbank_sharing':
      return {
        titleKey: 'consentModal.purpose.vpbank_sharing.title',
        descKey: 'consentModal.purpose.vpbank_sharing.desc',
        scopeKey: 'consentModal.purpose.vpbank_sharing.scope',
      }
    case 'ai_explanation':
    default:
      return {
        titleKey: 'consentModal.purpose.ai_explanation.title',
        descKey: 'consentModal.purpose.ai_explanation.desc',
        scopeKey: 'consentModal.purpose.ai_explanation.scope',
      }
  }
}

export function ConsentGateModal({
  open,
  purpose,
  merchant,
  locale,
  actorRole,
  representativeName,
  isRevoked = false,
  onGranted,
  onClose,
}: ConsentGateModalProps) {
  const consentWriter = useConsentWriter()
  const [saving, setSaving] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!open) return
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && !saving) {
        onClose()
      }
    }
    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [open, saving, onClose])

  if (!open) return null

  const keys = purposeKeys(purpose)
  const isRm = actorRole === 'rm_vpbank'
  const cannotGrant = isRevoked || isRm

  const handleConfirm = async () => {
    if (cannotGrant || saving) return
    setSaving(true)
    setError(null)
    try {
      const result = await consentWriter.recordConsent(
        merchant.merchant_id,
        purpose,
        true,
        representativeName,
      )
      onGranted(result)
    } catch (err: unknown) {
      setError(
        err instanceof Error
          ? err.message
          : t(locale, 'consentModal.errSaveFailed'),
      )
    } finally {
      setSaving(false)
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/35 p-4 backdrop-blur-[2px] print:hidden"
      role="dialog"
      aria-modal="true"
      aria-labelledby="dosana-consent-gate-title"
    >
      <div className="dosana-card w-full max-w-lg overflow-hidden rounded-[1.375rem] border border-surface-border bg-card shadow-xl">
        {/* Header */}
        <div className="flex items-center justify-between gap-2 border-b border-surface-border-subtle bg-surface-tint px-5 py-3.5">
          <span className="inline-flex items-center gap-2 text-xs font-semibold text-brand-dark">
            <ShieldCheck className="size-4 text-brand" aria-hidden="true" />
            <span>{t(locale, 'consentModal.badge')}</span>
            <span className="rounded-full bg-card px-2 py-0.5 font-mono text-[0.65625rem] font-semibold text-ink-secondary">
              {purpose}
            </span>
          </span>
          <button
            type="button"
            disabled={saving}
            onClick={onClose}
            aria-label={t(locale, 'consentModal.cancelBtn')}
            className="inline-flex size-8 items-center justify-center rounded-full border border-surface-border bg-card text-ink-secondary transition-colors hover:bg-surface-hover hover:text-ink disabled:opacity-50"
          >
            <X className="size-4" aria-hidden="true" />
          </button>
        </div>

        {/* Body */}
        <div className="space-y-4 px-5 py-5">
          <div className="space-y-1.5">
            <h2
              id="dosana-consent-gate-title"
              className="text-[1rem] font-bold tracking-tight text-ink"
            >
              {t(locale, keys.titleKey)}
            </h2>
            <p className="text-[0.84375rem] leading-relaxed text-ink-secondary">
              {t(locale, keys.descKey, {
                merchant: `${merchant.trade_name} (${merchant.merchant_id})`,
              })}
            </p>
          </div>

          <div className="rounded-xl border border-surface-border bg-surface-subtle p-3.5 text-xs leading-relaxed text-ink-secondary">
            <p>{t(locale, keys.scopeKey)}</p>
            <p className="mt-1.5 font-medium text-ink">
              {t(locale, 'consentModal.auditNotice')}
            </p>
          </div>

          {isRevoked && (
            <Alert
              variant="destructive"
              className="border-status-danger-fg/30 bg-status-danger-bg text-status-danger-fg"
            >
              <ShieldOff className="size-4" aria-hidden="true" />
              <AlertDescription className="space-y-1 text-xs">
                <p className="font-semibold">
                  {t(locale, 'consentModal.revokedTitle')}
                </p>
                <p>{t(locale, 'consentModal.revokedDesc')}</p>
              </AlertDescription>
            </Alert>
          )}

          {!isRevoked && isRm && (
            <Alert className="border-status-warning-fg/30 bg-status-warning-bg text-status-warning-fg">
              <Lock className="size-4" aria-hidden="true" />
              <AlertDescription className="text-xs font-medium">
                {t(locale, 'consentModal.rmCannotGrant')}
              </AlertDescription>
            </Alert>
          )}

          {error && (
            <Alert
              variant="destructive"
              className="border-status-danger-fg/30 bg-status-danger-bg text-status-danger-fg"
            >
              <CircleAlert className="size-4" aria-hidden="true" />
              <AlertDescription className="text-xs font-medium">
                {errorText(error, locale)}
              </AlertDescription>
            </Alert>
          )}
        </div>

        {/* Footer */}
        <div className="flex flex-wrap items-center justify-end gap-2 border-t border-surface-border-subtle bg-surface-subtle px-5 py-3.5">
          <Button
            type="button"
            variant="outline"
            size="sm"
            disabled={saving}
            onClick={onClose}
            className="rounded-full border-surface-border text-xs"
          >
            {t(locale, 'consentModal.cancelBtn')}
          </Button>
          <Button
            type="button"
            size="sm"
            disabled={cannotGrant || saving}
            onClick={() => void handleConfirm()}
            className="rounded-full bg-brand px-4 text-xs font-semibold text-white hover:bg-brand-dark disabled:opacity-50"
          >
            {saving ? (
              <>
                <LoaderCircle
                  className="size-3.5 animate-spin"
                  aria-hidden="true"
                />
                <span>{t(locale, 'consentModal.savingBtn')}</span>
              </>
            ) : (
              <>
                <ShieldCheck className="size-3.5" aria-hidden="true" />
                <span>{t(locale, 'consentModal.confirmBtn')}</span>
              </>
            )}
          </Button>
        </div>
      </div>
    </div>
  )
}
