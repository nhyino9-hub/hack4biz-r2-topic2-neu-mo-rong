import { CircleAlert, Clock, TriangleAlert } from 'lucide-react'
import type { OverviewOrderKind } from '@/domain/overviewMetrics'
import type { Locale } from '@/domain/types'

const COPY = {
  vi: {
    overpaid: 'Thu thừa của khách',
    underpaid: 'Chưa nhận đủ',
    in_transit: 'Đang về',
  },
  en: {
    overpaid: 'Customer overpaid',
    underpaid: 'Not fully received',
    in_transit: 'In transit',
  },
} as const

export function StatusPill({
  kind,
  locale = 'vi',
}: {
  kind: OverviewOrderKind
  locale?: Locale
}) {
  const c = COPY[locale]
  switch (kind) {
    case 'overpaid':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-status-danger-bg px-2 py-0.5 text-[0.6875rem] font-semibold whitespace-nowrap text-status-danger-fg">
          <CircleAlert
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          {c.overpaid}
        </span>
      )
    case 'underpaid':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-status-warning-bg px-2 py-0.5 text-[0.6875rem] font-semibold whitespace-nowrap text-status-warning-fg">
          <TriangleAlert
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          {c.underpaid}
        </span>
      )
    case 'in_transit':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-status-info-bg px-2 py-0.5 text-[0.6875rem] font-semibold whitespace-nowrap text-status-info-fg">
          <Clock
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          {c.in_transit}
        </span>
      )
  }
}
