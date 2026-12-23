import type { DashboardChannelSummary, Locale, OrderSummary } from './types.ts'
import { isActionNeededOrder } from './overviewMetrics.ts'

export type HealthLevel = 'stable' | 'watch' | 'action' | 'insufficient'

export interface CashflowHealthMetrics {
  totalOrders: number
  totalRevenueVnd: number
  cs1MatchedVnd: number
  inTransitOrders: OrderSummary[]
  cs5InTransitVnd: number
  overdueExposureVnd: number
  cs2ExpectedVnd: number
  cs2NumeratorVnd: number
  cs2Ratio: number | null
  cs2Level: HealthLevel
  overpaidOrders: OrderSummary[]
  overpaidVnd: number
  cs3aRatio: number | null
  cs3aLevel: HealthLevel
  totalOpenDiscrepancies: number
  cs3bCount: number
  cs3bExposureVnd: number
  cs3bRatio: number | null
  cs3bLevel: HealthLevel
  topChannelCode: string
  topChannelShare: number
  codChannelShare: number | null
  overallLevel: HealthLevel
  overallReason: string
  openIssueCount: number
}

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

export function computeCashflowHealth(
  channels: readonly DashboardChannelSummary[],
  orders: readonly OrderSummary[],
  locale: Locale = 'vi',
): CashflowHealthMetrics {
  const totalOrders = channels.reduce((sum, ch) => sum + ch.orders, 0)
  const totalRevenueVnd = channels.reduce((sum, ch) => sum + ch.gross_vnd, 0)

  // CS1 (display-only): matched revenue M = Σ matched_vnd
  const cs1MatchedVnd = channels.reduce((sum, ch) => sum + ch.matched_vnd, 0)

  const inTransitOrders = orders.filter(
    (o) => o.root_cause_code === 'IN_TRANSIT',
  )
  const cs5InTransitVnd = inTransitOrders.reduce(
    (sum, o) => sum + o.customer_payable_vnd,
    0,
  )

  // CS3a: open overpaid orders (exclude IN_TRANSIT, APPROVED, REJECTED)
  const overpaidOrders = orders.filter(
    (o) =>
      o.open_exposure_vnd < 0 &&
      o.root_cause_code !== 'IN_TRANSIT' &&
      o.approval_status !== 'APPROVED' &&
      o.approval_status !== 'REJECTED',
  )
  const overpaidVnd = overpaidOrders.reduce(
    (sum, o) => sum + Math.abs(o.open_exposure_vnd),
    0,
  )

  // Positive overdue exposure:
  // Backend channel.open_exposure_vnd is a signed net sum (positive - overpaid).
  // Reconstruct positive exposure from open orders when available, falling back to channel net + overpaid.
  const openUnderpaidFromOrders = orders
    .filter(
      (o) =>
        o.open_exposure_vnd > 0 &&
        o.root_cause_code !== 'IN_TRANSIT' &&
        o.approval_status !== 'APPROVED' &&
        o.approval_status !== 'REJECTED',
    )
    .reduce((sum, o) => sum + o.open_exposure_vnd, 0)
  const signedChannelExposureVnd = channels.reduce(
    (sum, ch) => sum + ch.open_exposure_vnd,
    0,
  )
  const channelPositiveEstimate = Math.max(
    0,
    signedChannelExposureVnd + overpaidVnd,
  )
  const overdueExposureVnd = Math.max(
    openUnderpaidFromOrders,
    channelPositiveEstimate,
  )

  // CS2: expected collected ratio on due revenue = ((R - CS5) - overdueExposure) / (R - CS5)
  const cs2ExpectedVnd = Math.max(0, totalRevenueVnd - cs5InTransitVnd)
  const cs2NumeratorVnd = Math.max(0, cs2ExpectedVnd - overdueExposureVnd)
  const cs2Ratio: number | null =
    cs2ExpectedVnd > 0
      ? Math.min(1, cs2NumeratorVnd / cs2ExpectedVnd)
      : null
  const cs2Level: HealthLevel =
    cs2Ratio === null
      ? 'insufficient'
      : cs2Ratio >= 0.98
        ? 'stable'
        : cs2Ratio >= 0.95
          ? 'watch'
          : 'action'

  const cs3aRatio: number | null =
    totalOrders > 0 ? overpaidOrders.length / totalOrders : null
  const cs3aLevel: HealthLevel =
    cs3aRatio === null
      ? 'insufficient'
      : overpaidOrders.length > 0
        ? 'action'
        : 'stable'

  // CS3b: non-overpaid open discrepancies / N
  const totalOpenDiscrepancies = channels.reduce(
    (sum, ch) => sum + ch.open_discrepancies,
    0,
  )
  const cs3bCount = Math.max(0, totalOpenDiscrepancies - overpaidOrders.length)
  const cs3bExposureVnd = overdueExposureVnd
  const cs3bRatio: number | null =
    totalOrders > 0 ? cs3bCount / totalOrders : null
  const cs3bLevel: HealthLevel =
    cs3bRatio === null
      ? 'insufficient'
      : cs3bRatio <= 0.02
        ? 'stable'
        : cs3bRatio <= 0.05
          ? 'watch'
          : 'action'

  // CS4 (display-only): largest channel share of R
  let topChannelCode = '—'
  let topChannelShare = 0
  let codGrossVnd = 0
  let hasCodChannel = false
  for (const ch of channels) {
    const share = totalRevenueVnd > 0 ? ch.gross_vnd / totalRevenueVnd : 0
    if (share > topChannelShare) {
      topChannelShare = share
      topChannelCode = ch.channel_code
    }
    if (ch.channel_code.toUpperCase().includes('COD')) {
      hasCodChannel = true
      codGrossVnd += ch.gross_vnd
    }
  }
  const codChannelShare: number | null =
    hasCodChannel && totalRevenueVnd > 0 ? codGrossVnd / totalRevenueVnd : null

  // Overall rating: action > watch > insufficient > stable
  // (insufficient CS2 must NOT be silently promoted to stable)
  const scoredLevels: HealthLevel[] = [cs2Level, cs3aLevel, cs3bLevel]
  const overallLevel: HealthLevel = scoredLevels.includes('action')
    ? 'action'
    : scoredLevels.includes('watch')
      ? 'watch'
      : scoredLevels.includes('insufficient')
        ? 'insufficient'
        : 'stable'

  const reasons: string[] = []
  const orderUnitEn = totalOrders === 1 ? 'order' : 'orders'
  if (overallLevel === 'action') {
    if (cs3aLevel === 'action' && cs3aRatio !== null) {
      reasons.push(
        locale === 'en'
          ? `CS3a has ${intFormatter.format(overpaidOrders.length)}/${intFormatter.format(totalOrders)} customer overpaid ${orderUnitEn} (${percentFormatter.format(cs3aRatio)} > 0%) — priority #1`
          : `CS3a có ${intFormatter.format(overpaidOrders.length)}/${intFormatter.format(totalOrders)} đơn thu thừa của khách (${percentFormatter.format(cs3aRatio)} > 0%) — ưu tiên #1`,
      )
    }
    if (cs2Level === 'action' && cs2Ratio !== null) {
      reasons.push(
        locale === 'en'
          ? `CS2 received-to-expected ratio is ${percentFormatter.format(cs2Ratio)} (< 95%)`
          : `CS2 tỷ lệ thực thu/kỳ vọng đạt ${percentFormatter.format(cs2Ratio)} (< 95%)`,
      )
    }
    if (cs3bLevel === 'action' && cs3bRatio !== null) {
      reasons.push(
        locale === 'en'
          ? `CS3b other discrepancy rate is ${percentFormatter.format(cs3bRatio)} (${intFormatter.format(cs3bCount)}/${intFormatter.format(totalOrders)} ${orderUnitEn}, > 5%)`
          : `CS3b tỷ lệ đơn sai lệch khác ở mức ${percentFormatter.format(cs3bRatio)} (${intFormatter.format(cs3bCount)}/${intFormatter.format(totalOrders)} đơn, > 5%)`,
      )
    }
  } else if (overallLevel === 'watch') {
    if (cs2Level === 'watch' && cs2Ratio !== null) {
      reasons.push(
        locale === 'en'
          ? `CS2 received-to-expected ratio is ${percentFormatter.format(cs2Ratio)} (in the 95%–98% range)`
          : `CS2 tỷ lệ thực thu/kỳ vọng đạt ${percentFormatter.format(cs2Ratio)} (trong vùng 95%–98%)`,
      )
    }
    if (cs3bLevel === 'watch' && cs3bRatio !== null) {
      reasons.push(
        locale === 'en'
          ? `CS3b other discrepancy rate is ${percentFormatter.format(cs3bRatio)} (${intFormatter.format(cs3bCount)}/${intFormatter.format(totalOrders)} ${orderUnitEn}, in the >2% to 5% range)`
          : `CS3b tỷ lệ đơn sai lệch khác đạt ${percentFormatter.format(cs3bRatio)} (${intFormatter.format(cs3bCount)}/${intFormatter.format(totalOrders)} đơn, trong vùng >2% đến 5%)`,
      )
    }
  } else if (overallLevel === 'stable') {
    reasons.push(
      locale === 'en'
        ? 'All 3 rating metrics (CS2 ≥ 98%, CS3a = 0%, CS3b ≤ 2%) are at a stable level.'
        : 'Cả 3 chỉ số xếp hạng (CS2 ≥ 98%, CS3a = 0%, CS3b ≤ 2%) đều đạt mức ổn định.',
    )
  } else {
    reasons.push(
      locale === 'en'
        ? 'Not enough due revenue data to rate all 3 metrics (CS2, CS3a, CS3b).'
        : 'Chưa đủ dữ liệu doanh thu đã đến hạn quyết toán để xếp hạng đầy đủ cả 3 chỉ số (CS2, CS3a, CS3b).',
    )
  }

  const openIssueCount = orders.filter(isActionNeededOrder).length

  return {
    totalOrders,
    totalRevenueVnd,
    cs1MatchedVnd,
    inTransitOrders,
    cs5InTransitVnd,
    overdueExposureVnd,
    cs2ExpectedVnd,
    cs2NumeratorVnd,
    cs2Ratio,
    cs2Level,
    overpaidOrders,
    overpaidVnd,
    cs3aRatio,
    cs3aLevel,
    totalOpenDiscrepancies,
    cs3bCount,
    cs3bExposureVnd,
    cs3bRatio,
    cs3bLevel,
    topChannelCode,
    topChannelShare,
    codChannelShare,
    overallLevel,
    overallReason: reasons.join('; '),
    openIssueCount,
  }
}
