import { isLiveApiMode } from '../apiClient.ts'

export function MockNotice() {
  if (isLiveApiMode()) return null
  return (
    <p className="text-xs text-muted-foreground">
      Dữ liệu mock — chưa phải kết quả đối soát thật
    </p>
  )
}
