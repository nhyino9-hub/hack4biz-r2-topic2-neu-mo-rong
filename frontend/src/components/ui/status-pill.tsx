import { CircleAlert, Clock, TriangleAlert } from 'lucide-react'
import type { OverviewOrderKind } from '@/domain/overviewMetrics'

export function StatusPill({ kind }: { kind: OverviewOrderKind }) {
  switch (kind) {
    case 'overpaid':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-status-danger-bg px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-status-danger-fg">
          <CircleAlert
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          Thu thừa của khách
        </span>
      )
    case 'underpaid':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-status-warning-bg px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-status-warning-fg">
          <TriangleAlert
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          Chưa nhận đủ
        </span>
      )
    case 'in_transit':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-status-info-bg px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-status-info-fg">
          <Clock
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          Đang về
        </span>
      )
  }
}
