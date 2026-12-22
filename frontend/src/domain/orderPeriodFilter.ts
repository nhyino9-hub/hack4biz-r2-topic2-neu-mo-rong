import type { OrderDateRange } from './types.ts'

const ISO_DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/
const ORDER_TIME_DATE_PREFIX_RE = /^(\d{4}-\d{2}-\d{2})(?:$|[T\s])/

function parseValidIsoDate(value: unknown): string | null {
  if (typeof value !== 'string') return null
  const trimmed = value.trim()
  const match = ISO_DATE_RE.exec(trimmed)
  if (!match) return null

  const year = Number(match[1])
  const month = Number(match[2])
  const day = Number(match[3])
  if (month < 1 || month > 12 || day < 1 || day > 31) return null

  const dt = new Date(Date.UTC(year, month - 1, day))
  if (
    dt.getUTCFullYear() !== year ||
    dt.getUTCMonth() !== month - 1 ||
    dt.getUTCDate() !== day
  ) {
    return null
  }
  return trimmed
}

export function extractOrderIsoDate(
  orderTime: string | null | undefined,
): string | null {
  if (typeof orderTime !== 'string') return null
  const match = ORDER_TIME_DATE_PREFIX_RE.exec(orderTime.trim())
  if (!match) return null
  return parseValidIsoDate(match[1])
}

export function parseOrderPeriodParams(
  params: Record<string, unknown> | null | undefined,
): OrderDateRange | null {
  if (!params || typeof params !== 'object') return null

  const periodFrom = parseValidIsoDate(params.period_from ?? params.periodFrom)
  const periodTo = parseValidIsoDate(params.period_to ?? params.periodTo)
  if (!periodFrom || !periodTo) return null
  if (periodFrom > periodTo) return null

  return { periodFrom, periodTo }
}

export function isOrderInDateRange(
  orderTime: string | null | undefined,
  range: OrderDateRange | null | undefined,
): boolean {
  if (!range) return true

  const validFrom = parseValidIsoDate(range.periodFrom)
  const validTo = parseValidIsoDate(range.periodTo)
  if (!validFrom || !validTo || validFrom > validTo) return true

  const orderDate = extractOrderIsoDate(orderTime)
  if (!orderDate) return false

  return orderDate >= validFrom && orderDate <= validTo
}

function formatIsoDateDdMmYyyy(isoDate: string): string {
  const match = ISO_DATE_RE.exec(isoDate.trim())
  if (!match) return isoDate
  return `${match[3]}/${match[2]}/${match[1]}`
}

export function formatOrderDateRange(range: OrderDateRange): string {
  return `${formatIsoDateDdMmYyyy(range.periodFrom)} - ${formatIsoDateDdMmYyyy(range.periodTo)}`
}
