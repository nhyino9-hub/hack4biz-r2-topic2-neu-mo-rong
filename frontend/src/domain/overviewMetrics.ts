import type { Locale, OrderSummary } from './types.ts'

export type CashflowRange = '8w' | '12w' | 'all'

export type OverviewOrderKind = 'overpaid' | 'underpaid' | 'in_transit'

export interface WeeklyCashflowPoint {
  weekKey: string
  axisLabel: string
  tooltipLabel: string
  revenue: number
  reconciled: number
  pending: number
}

export const CUTOFF_DATE_UTC = new Date(Date.UTC(2026, 11, 2))
const DAY_MS = 24 * 60 * 60 * 1000
const WEEK_MS = 7 * DAY_MS
const MAX_ALL_WEEKS = 260

const ORDER_KIND_RANK: Record<OverviewOrderKind, number> = {
  overpaid: 0,
  underpaid: 1,
  in_transit: 2,
}

export function isActionNeededOrder(order: OrderSummary): boolean {
  return (
    (order.open_exposure_vnd !== 0 || order.approval_level > 0) &&
    order.root_cause_code !== 'IN_TRANSIT' &&
    order.approval_status !== 'APPROVED' &&
    order.approval_status !== 'REJECTED'
  )
}

export function getOverviewOrderKind(
  order: OrderSummary,
): OverviewOrderKind | null {
  if (order.root_cause_code === 'IN_TRANSIT') return 'in_transit'
  if (!isActionNeededOrder(order)) return null
  return order.open_exposure_vnd < 0 ? 'overpaid' : 'underpaid'
}

export function getOrderDisplayAmount(order: OrderSummary): number {
  return order.root_cause_code === 'IN_TRANSIT'
    ? order.customer_payable_vnd
    : Math.abs(order.open_exposure_vnd)
}

export function getSortedOpenOrders(
  orders: readonly OrderSummary[],
): OrderSummary[] {
  return orders
    .filter((order) => getOverviewOrderKind(order) !== null)
    .sort((a, b) => {
      const kindA = getOverviewOrderKind(a)!
      const kindB = getOverviewOrderKind(b)!
      const rankDiff = ORDER_KIND_RANK[kindA] - ORDER_KIND_RANK[kindB]
      if (rankDiff !== 0) return rankDiff
      const amountDiff = getOrderDisplayAmount(b) - getOrderDisplayAmount(a)
      if (amountDiff !== 0) return amountDiff
      return a.order_id.localeCompare(b.order_id)
    })
}

export function channelDisplayName(channelCode: string): string {
  switch (channelCode.toUpperCase()) {
    case 'POS':
      return 'POS'
    case 'WEB':
      return 'Website'
    case 'SHOPEE':
      return 'Shopee'
    case 'TIKTOK':
      return 'TikTok Shop'
    case 'LAZADA':
      return 'Lazada'
    case 'GRAB':
      return 'GrabFood'
    case 'SFOOD':
      return 'ShopeeFood'
    default:
      return channelCode
  }
}

export function parseOrderDateUtc(orderTime: string): Date | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(orderTime)
  if (!match) return null
  const year = Number(match[1])
  const month = Number(match[2])
  const day = Number(match[3])
  const d = new Date(Date.UTC(year, month - 1, day))
  if (
    d.getUTCFullYear() !== year ||
    d.getUTCMonth() !== month - 1 ||
    d.getUTCDate() !== day
  ) {
    return null
  }
  return d
}

export function getIsoWeekMondayUtc(dateUtc: Date): Date {
  const day = dateUtc.getUTCDay()
  const diffToMonday = day === 0 ? -6 : 1 - day
  return new Date(
    Date.UTC(
      dateUtc.getUTCFullYear(),
      dateUtc.getUTCMonth(),
      dateUtc.getUTCDate() + diffToMonday,
    ),
  )
}

export function getIsoWeekInfo(mondayUtc: Date): { year: number; week: number } {
  const thursday = new Date(mondayUtc.getTime() + 3 * DAY_MS)
  const isoYear = thursday.getUTCFullYear()
  const jan4 = new Date(Date.UTC(isoYear, 0, 4))
  const week1Monday = getIsoWeekMondayUtc(jan4)
  const week =
    Math.round((mondayUtc.getTime() - week1Monday.getTime()) / WEEK_MS) + 1
  return { year: isoYear, week }
}

function formatDayMonthUtc(dateUtc: Date): string {
  const dd = String(dateUtc.getUTCDate()).padStart(2, '0')
  const mm = String(dateUtc.getUTCMonth() + 1).padStart(2, '0')
  return `${dd}/${mm}`
}

export function buildWeeklyCashflow(
  orders: readonly OrderSummary[],
  range: CashflowRange,
  locale: Locale = 'vi',
): WeeklyCashflowPoint[] {
  if (orders.length === 0) return []

  const cutoffMonday = getIsoWeekMondayUtc(CUTOFF_DATE_UTC)
  const bucketMap = new Map<
    number,
    { revenue: number; reconciled: number; pending: number }
  >()

  let earliestMondayMs = Number.POSITIVE_INFINITY
  let latestMondayMs = Number.NEGATIVE_INFINITY

  for (const order of orders) {
    const parsed = parseOrderDateUtc(order.order_time)
    if (!parsed) continue
    const mondayMs = getIsoWeekMondayUtc(parsed).getTime()
    if (mondayMs < earliestMondayMs) earliestMondayMs = mondayMs
    if (mondayMs > latestMondayMs) latestMondayMs = mondayMs

    const existing = bucketMap.get(mondayMs) ?? {
      revenue: 0,
      reconciled: 0,
      pending: 0,
    }

    existing.revenue += order.customer_payable_vnd
    if (order.root_cause_code === 'IN_TRANSIT') {
      existing.pending += order.customer_payable_vnd
    } else if (
      (order.root_cause_code === 'NONE' && order.open_exposure_vnd === 0) ||
      order.approval_status === 'APPROVED' ||
      order.approval_status === 'REJECTED'
    ) {
      existing.reconciled += order.customer_payable_vnd
    }

    bucketMap.set(mondayMs, existing)
  }

  if (!Number.isFinite(earliestMondayMs)) {
    earliestMondayMs = cutoffMonday.getTime()
    latestMondayMs = cutoffMonday.getTime()
  }

  const endMondayMs =
    range === 'all'
      ? Math.max(cutoffMonday.getTime(), latestMondayMs)
      : Math.max(cutoffMonday.getTime(), latestMondayMs)

  let startMondayMs: number
  if (range === '8w') {
    startMondayMs = endMondayMs - 7 * WEEK_MS
  } else if (range === '12w') {
    startMondayMs = endMondayMs - 11 * WEEK_MS
  } else {
    startMondayMs = Math.max(
      earliestMondayMs,
      endMondayMs - (MAX_ALL_WEEKS - 1) * WEEK_MS,
    )
  }

  const points: WeeklyCashflowPoint[] = []
  for (let ms = startMondayMs; ms <= endMondayMs; ms += WEEK_MS) {
    const mondayUtc = new Date(ms)
    const sundayUtc = new Date(ms + 6 * DAY_MS)
    const { year, week } = getIsoWeekInfo(mondayUtc)
    const totals = bucketMap.get(ms) ?? {
      revenue: 0,
      reconciled: 0,
      pending: 0,
    }
    const startLabel = formatDayMonthUtc(mondayUtc)
    const endLabel = formatDayMonthUtc(sundayUtc)

    points.push({
      weekKey: `${year}-W${String(week).padStart(2, '0')}`,
      axisLabel: startLabel,
      tooltipLabel:
        locale === 'en'
          ? `Week ${week} (${startLabel} – ${endLabel})`
          : `Tuần ${week} (${startLabel} – ${endLabel})`,
      revenue: totals.revenue,
      reconciled: totals.reconciled,
      pending: totals.pending,
    })
  }

  return points
}
