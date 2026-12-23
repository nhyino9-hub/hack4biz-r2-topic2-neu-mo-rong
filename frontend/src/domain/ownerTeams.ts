import type { Locale } from './types.ts'

const OWNER_TEAM_LABELS: Record<string, string> = {
  merchant_finance: 'Kế toán cửa hàng',
  payment_ops: 'Vận hành thanh toán',
  carrier_ops: 'Vận hành vận chuyển / COD',
  bank_recon: 'Đối soát ngân hàng',
  store_ops: 'Vận hành cửa hàng',
  marketplace_ops: 'Vận hành sàn TMĐT',
}

const OWNER_TEAM_LABELS_EN: Record<string, string> = {
  merchant_finance: 'Shop accounting',
  payment_ops: 'Payment operations',
  carrier_ops: 'Shipping / COD operations',
  bank_recon: 'Bank reconciliation',
  store_ops: 'Shop operations',
  marketplace_ops: 'Marketplace operations',
}

export function ownerTeamLabel(
  ownerTeam: string | null | undefined,
  locale: Locale = 'vi',
): string {
  const trimmed = ownerTeam?.trim() ?? ''
  if (!trimmed) return locale === 'en' ? 'Unassigned' : 'Chưa phân công'
  if (locale === 'en') {
    return OWNER_TEAM_LABELS_EN[trimmed] ?? trimmed
  }
  return OWNER_TEAM_LABELS[trimmed] ?? trimmed
}
