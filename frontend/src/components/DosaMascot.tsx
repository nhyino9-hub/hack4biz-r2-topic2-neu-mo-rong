import { cn } from '@/lib/utils'

// Bộ biểu cảm 2D của DOSA (Brand Identity v1.0, mục 07), dùng như sprite 8 ô.
const MOODS = {
  greet: { index: 0, label: 'DOSA chào hỏi' },
  think: { index: 1, label: 'DOSA đang suy nghĩ' },
  analyze: { index: 2, label: 'DOSA đang phân tích' },
  warn: { index: 3, label: 'DOSA cảnh báo' },
  done: { index: 4, label: 'DOSA hoàn thành' },
  suggest: { index: 5, label: 'DOSA đề xuất' },
  protect: { index: 6, label: 'DOSA bảo vệ dữ liệu' },
  relax: { index: 7, label: 'DOSA đang chờ' },
} as const

export type DosaMood = keyof typeof MOODS

export function DosaMascot({
  mood,
  className,
  decorative = true,
}: {
  mood: DosaMood
  className?: string
  decorative?: boolean
}) {
  const { index, label } = MOODS[mood]
  return (
    <span
      role={decorative ? undefined : 'img'}
      aria-label={decorative ? undefined : label}
      aria-hidden={decorative ? true : undefined}
      className={cn('dosa-sprite inline-block shrink-0', className)}
      style={{ backgroundPositionX: `${(index / 7) * 100}%` }}
    />
  )
}
