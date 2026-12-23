import { useRevenueRepository } from '@/di/context'
import type { Locale } from '@/domain/types'

export function MockNotice({ locale = 'vi' }: { locale?: Locale }) {
  const revenueRepo = useRevenueRepository()
  if (revenueRepo.isLiveMode()) return null
  return (
    <p className="text-xs text-muted-foreground">
      {locale === 'en'
        ? 'Sample data — not live reconciliation results'
        : 'Dữ liệu mock — chưa phải kết quả đối soát thật'}
    </p>
  )
}
