import type { AuditLogEntry } from '@/domain/types'

export interface LocalAuditEntry extends AuditLogEntry {
  id: string
  isLocal: true
}

// Preserve local (unsaved) offline audit rows across screen switches in the current session.
const sessionLocalAuditByMerchant = new Map<string, LocalAuditEntry[]>()

export function getLocalAudits(merchantId: string): LocalAuditEntry[] {
  return sessionLocalAuditByMerchant.get(merchantId) ?? []
}

export function appendLocalAudit(
  merchantId: string,
  entry: LocalAuditEntry,
): LocalAuditEntry[] {
  const next = [entry, ...getLocalAudits(merchantId)]
  sessionLocalAuditByMerchant.set(merchantId, next)
  return next
}

export function clearLocalAudits(): void {
  sessionLocalAuditByMerchant.clear()
}
