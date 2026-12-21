/**
 * Canonical JS-side design tokens synced with frontend/src/index.css.
 * Use these constants for Recharts / SVG props where Tailwind classes cannot apply.
 */

export const CHART_COLORS = [
  'var(--chart-1)',
  'var(--chart-2)',
  'var(--chart-3)',
  'var(--chart-4)',
  'var(--chart-5)',
] as const

export const CASHFLOW_CHART_COLORS = {
  revenue: 'var(--chart-1)',
  reconciled: 'var(--chart-3)',
  pending: 'var(--chart-4)',
  grid: 'var(--surface-border-subtle)',
  axis: 'var(--ink-muted)',
} as const

export const RECONCILIATION_SLICE_COLORS = {
  reconciled: 'var(--chart-1)',
  pending: 'var(--status-info-fg)',
  action_needed: 'var(--status-warning-fg)',
  overpaid: 'var(--status-danger-fg)',
  other: 'var(--chart-4)',
} as const
