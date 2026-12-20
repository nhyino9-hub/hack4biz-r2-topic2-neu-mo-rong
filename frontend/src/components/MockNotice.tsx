import { useRevenueRepository } from '@/di/context'

export function MockNotice() {
  const revenueRepo = useRevenueRepository()
  if (revenueRepo.isLiveMode()) return null
  return (
    <p className="text-xs text-muted-foreground">
      Dữ liệu mock — chưa phải kết quả đối soát thật
    </p>
  )
}
