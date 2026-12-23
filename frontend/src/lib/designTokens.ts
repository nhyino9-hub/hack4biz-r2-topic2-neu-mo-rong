/**
 * Canonical JS-side design tokens synced with frontend/src/index.css.
 * Use these constants for Recharts / SVG props where Tailwind classes cannot apply.
 */

export const CASHFLOW_CHART_COLORS = {
  revenue: 'var(--chart-1)',
  reconciled: 'var(--chart-3)',
  pending: '#c2620a',
  grid: 'var(--surface-border-subtle)',
  axis: 'var(--ink-muted)',
} as const

export const RECONCILIATION_SLICE_COLORS = {
  reconciled: 'var(--chart-1)',
  pending: '#c2620a',
  action_needed: 'var(--status-danger-fg)',
  overpaid: 'var(--status-danger-fg)',
  other: '#e5ece8',
} as const

export const CHANNEL_BAR_COLOR_BY_CODE = {
  SHOPEE: 'var(--channel-shopee)',
  SFOOD: 'var(--channel-shopee)',
  TIKTOK: 'var(--channel-tiktok)',
  LAZADA: 'var(--channel-lazada)',
  GRAB: 'var(--channel-grab)',
  WEB: '#0284c7',
} as const

export function getChannelBarColor(channelCode: string): string {
  const key = channelCode.toUpperCase()
  if (key in CHANNEL_BAR_COLOR_BY_CODE) {
    return CHANNEL_BAR_COLOR_BY_CODE[
      key as keyof typeof CHANNEL_BAR_COLOR_BY_CODE
    ]
  }
  return 'var(--brand)'
}
