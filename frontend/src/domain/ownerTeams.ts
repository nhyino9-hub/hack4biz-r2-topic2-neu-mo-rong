const OWNER_TEAM_LABELS: Record<string, string> = {
  merchant_finance: 'Kế toán cửa hàng',
  payment_ops: 'Vận hành thanh toán',
  carrier_ops: 'Vận hành vận chuyển / COD',
  bank_recon: 'Đối soát ngân hàng',
  store_ops: 'Vận hành cửa hàng',
  marketplace_ops: 'Vận hành sàn TMĐT',
}

export function ownerTeamLabel(ownerTeam: string | null | undefined): string {
  const trimmed = ownerTeam?.trim() ?? ''
  if (!trimmed) return 'Chưa phân công'
  return OWNER_TEAM_LABELS[trimmed] ?? trimmed
}
