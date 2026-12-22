import { cn } from '@/lib/utils'

// Bộ biểu cảm 2D của DOSA (Brand Identity v1.0, mục 07), dùng như sprite 8 ô.
const MOOD_INDEX = {
  greet: 0,
  think: 1,
  analyze: 2,
  warn: 3,
  done: 4,
  suggest: 5,
  protect: 6,
  relax: 7,
} as const

export type DosaMood = keyof typeof MOOD_INDEX

export function DosaMascot({
  mood,
  className,
}: {
  mood: DosaMood
  className?: string
}) {
  const index = MOOD_INDEX[mood]
  return (
    <span
      aria-hidden="true"
      className={cn('dosa-sprite inline-block shrink-0', className)}
      style={{ backgroundPositionX: `${(index / 7) * 100}%` }}
    />
  )
}
