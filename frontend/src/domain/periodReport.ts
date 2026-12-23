import type { Locale, OrderSummary } from './types.ts'
import { isActionNeededOrder } from './overviewMetrics.ts'
import { rootCauseName } from './rootCauses.ts'

export interface RootCauseGroup {
  code: string
  name: string
  count: number
  overpaidCount: number
  overpaidVnd: number
  underpaidCount: number
  underpaidVnd: number
  absExposureVnd: number
}

export interface PeriodReportOpenIssues {
  openOrders: OrderSummary[]
  overpaidOpenOrders: OrderSummary[]
  underpaidOpenOrders: OrderSummary[]
  overpaidOpenVnd: number
  underpaidOpenVnd: number
  totalOpenAbsVnd: number
  openIssuesByRootCause: RootCauseGroup[]
}

export function summarizePeriodOpenIssues(
  orders: readonly OrderSummary[],
  locale: Locale = 'vi',
): PeriodReportOpenIssues {
  const openOrders = orders.filter(isActionNeededOrder)
  const overpaidOpenOrders = openOrders.filter((o) => o.open_exposure_vnd < 0)
  const underpaidOpenOrders = openOrders.filter((o) => o.open_exposure_vnd > 0)

  const overpaidOpenVnd = overpaidOpenOrders.reduce(
    (sum, o) => sum + Math.abs(o.open_exposure_vnd),
    0,
  )
  const underpaidOpenVnd = underpaidOpenOrders.reduce(
    (sum, o) => sum + o.open_exposure_vnd,
    0,
  )
  const totalOpenAbsVnd = overpaidOpenVnd + underpaidOpenVnd

  const rootCauseMap = new Map<string, RootCauseGroup>()
  for (const order of openOrders) {
    const existing = rootCauseMap.get(order.root_cause_code)
    const isOverpaid = order.open_exposure_vnd < 0
    const isUnderpaid = order.open_exposure_vnd > 0
    const absAmount = Math.abs(order.open_exposure_vnd)

    if (existing) {
      existing.count += 1
      existing.absExposureVnd += absAmount
      if (isOverpaid) {
        existing.overpaidCount += 1
        existing.overpaidVnd += absAmount
      } else if (isUnderpaid) {
        existing.underpaidCount += 1
        existing.underpaidVnd += absAmount
      }
    } else {
      rootCauseMap.set(order.root_cause_code, {
        code: order.root_cause_code,
        name: rootCauseName(order.root_cause_code, locale),
        count: 1,
        overpaidCount: isOverpaid ? 1 : 0,
        overpaidVnd: isOverpaid ? absAmount : 0,
        underpaidCount: isUnderpaid ? 1 : 0,
        underpaidVnd: isUnderpaid ? absAmount : 0,
        absExposureVnd: absAmount,
      })
    }
  }

  const openIssuesByRootCause = Array.from(rootCauseMap.values()).sort(
    (a, b) => {
      const aHasOverpaid = a.overpaidCount > 0 ? 1 : 0
      const bHasOverpaid = b.overpaidCount > 0 ? 1 : 0
      if (bHasOverpaid !== aHasOverpaid) return bHasOverpaid - aHasOverpaid
      if (b.absExposureVnd !== a.absExposureVnd) {
        return b.absExposureVnd - a.absExposureVnd
      }
      return b.count - a.count || a.code.localeCompare(b.code)
    },
  )

  return {
    openOrders,
    overpaidOpenOrders,
    underpaidOpenOrders,
    overpaidOpenVnd,
    underpaidOpenVnd,
    totalOpenAbsVnd,
    openIssuesByRootCause,
  }
}
