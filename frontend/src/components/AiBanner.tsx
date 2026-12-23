import { Alert, AlertDescription } from '@/components/ui/alert'
import type { Locale } from '@/domain/types'
import { Info } from 'lucide-react'

const COPY = {
  vi: {
    ariaLabel: 'Thông báo giới hạn AI',
    text: 'AI chỉ đề xuất — không tự thực thi',
  },
  en: {
    ariaLabel: 'AI advisory notice',
    text: 'AI only suggests — never executes automatically',
  },
} as const

export function AiBanner({ locale = 'vi' }: { locale?: Locale }) {
  const c = COPY[locale]
  return (
    <Alert
      role="note"
      aria-label={c.ariaLabel}
      className="border-primary/20 bg-primary/5 px-3.5 py-2.5"
    >
      <AlertDescription className="flex items-center gap-2.5 text-foreground">
        <Info className="size-4 shrink-0 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
        <p className="text-sm font-semibold text-foreground">
          {c.text}
        </p>
      </AlertDescription>
    </Alert>
  )
}
