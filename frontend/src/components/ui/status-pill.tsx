import { CircleAlert, Clock, FileText, TriangleAlert } from 'lucide-react'
import type { OverviewOrderKind } from '@/domain/overviewMetrics'
import type { Locale } from '@/domain/types'

const COPY = {
  vi: {
    overpaid: 'Thu thừa của khách',
    underpaid: 'Chưa nhận đủ',
    in_transit: 'Đang về',
    book_fix: 'Cần sửa sổ',
  },
  en: {
    overpaid: 'Customer overpaid',
    underpaid: 'Not fully received',
    in_transit: 'In transit',
    book_fix: 'Needs book fix',
  },
} as const

export function StatusPill({
  kind,
  locale = 'vi',
}: {
  kind: OverviewOrderKind | 'book_fix'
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
    case 'book_fix':
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-status-info-bg px-2 py-0.5 text-[0.6875rem] font-semibold whitespace-nowrap text-status-info-fg">
          <FileText
            className="size-3 shrink-0"
            strokeWidth={2.2}
            aria-hidden="true"
          />
          {c.book_fix}
        </span>
      )
  }
}
