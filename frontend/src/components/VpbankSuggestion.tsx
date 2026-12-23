import { useState } from 'react'
import { Bookmark, Check, CircleCheck, Landmark } from 'lucide-react'
import { useAiAdvisor } from '@/di/context'
import type { Locale, OrderDetail } from '@/domain/types'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'

const COPY = {
  vi: {
    sectionAria: 'Gợi ý dịch vụ VPBank',
    title: 'Gợi ý dịch vụ VPBank',
    closestService: 'Dịch vụ gần nhất:',
    feeSchedule: 'Biểu phí dịch vụ',
    settlementSla: 'Thời gian tiền về (SLA)',
    interestedBtn: 'Quan tâm dịch vụ này',
    noAutoEnroll: 'Không tự đăng ký, không tự chuyển thông tin cho ngân hàng.',
    notedStatus: 'Đã ghi nhận, chưa gửi cho VPBank',
  },
  en: {
    sectionAria: 'VPBank service suggestion',
    title: 'VPBank service suggestion',
    closestService: 'Closest service:',
    feeSchedule: 'Service fee schedule',
    settlementSla: 'Settlement time (SLA)',
    interestedBtn: 'Interested in this service',
    noAutoEnroll: 'Does not auto-enroll or share information with the bank.',
    notedStatus: 'Noted — not sent to VPBank',
  },
} as const

export interface VpbankSuggestionProps {
  order: OrderDetail
  locale?: Locale
}

export function VpbankSuggestion({
  order,
  locale = 'vi',
}: VpbankSuggestionProps) {
  const aiAdvisor = useAiAdvisor()
  const [interested, setInterested] = useState<boolean>(false)
  const c = COPY[locale]

  const suggestion = aiAdvisor.getVpbankSuggestion(order, locale)
  if (!suggestion) {
    return null
  }

  return (
    <section aria-label={c.sectionAria}>
      <Card className="dosana-card">
        <CardHeader className="gap-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="flex items-center gap-2 text-ink">
              <span
                className="inline-flex size-7 shrink-0 items-center justify-center rounded-lg bg-status-success-bg text-status-success-fg"
                aria-hidden="true"
              >
                <Landmark className="size-4" strokeWidth={2} />
              </span>
              <h3 className="text-base font-semibold text-ink">{c.title}</h3>
            </CardTitle>
            <Badge
              variant="outline"
              className="border-surface-border bg-surface-tint font-mono text-xs text-brand-dark"
            >
              {order.channel_code}
            </Badge>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="rounded-xl border border-surface-border bg-surface-tint p-3.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-medium text-ink-subtle">
                {c.closestService}
              </span>
              <span className="inline-flex items-center rounded-full bg-brand px-2.5 py-0.5 text-xs font-semibold text-white">
                {suggestion.service}
              </span>
            </div>
            <p className="mt-2 text-sm leading-relaxed text-ink">
              {suggestion.reason}
            </p>
            {suggestion.scopeNote && (
              <p className="mt-1.5 text-xs text-ink-subtle">
                {suggestion.scopeNote}
              </p>
            )}
          </div>

          <dl className="grid grid-cols-1 gap-2 rounded-xl border border-border bg-card px-3.5 py-3 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-xs text-ink-muted">{c.feeSchedule}</dt>
              <dd className="mt-0.5 font-semibold text-ink">
                {suggestion.feeText}
              </dd>
            </div>
            <div>
              <dt className="text-xs text-ink-muted">{c.settlementSla}</dt>
              <dd className="mt-0.5 font-semibold text-ink">
                {suggestion.settlementTimeText}
              </dd>
            </div>
          </dl>

          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center gap-2.5">
              <Button
                type="button"
                variant={interested ? 'outline' : 'default'}
                aria-pressed={interested}
                onClick={() => setInterested((prev) => !prev)}
                className={
                  interested
                    ? 'h-9 rounded-full border-brand bg-surface-tint px-4 text-sm font-semibold text-brand-dark hover:bg-status-success-bg'
                    : 'h-9 rounded-full bg-brand px-4 text-sm font-semibold text-white hover:bg-brand-dark'
                }
              >
                {interested ? (
                  <>
                    <Check className="size-4" aria-hidden="true" />
                    {c.interestedBtn}
                  </>
                ) : (
                  <>
                    <Bookmark className="size-4" aria-hidden="true" />
                    {c.interestedBtn}
                  </>
                )}
              </Button>
              <span className="text-xs text-ink-muted">{c.noAutoEnroll}</span>
            </div>

            <div aria-live="polite">
              {interested && (
                <Alert
                  role="status"
                  className="border-emerald-300 bg-emerald-50 px-3.5 py-2.5 text-emerald-950"
                >
                  <CircleCheck
                    className="text-emerald-700"
                    aria-hidden="true"
                  />
                  <AlertDescription className="text-sm font-medium text-emerald-950">
                    {c.notedStatus}
                  </AlertDescription>
                </Alert>
              )}
            </div>
          </div>
        </CardContent>

        <CardFooter className="border-t border-border bg-surface-subtle py-2.5">
          <p className="text-xs text-ink-muted">{suggestion.sourceText}</p>
        </CardFooter>
      </Card>
    </section>
  )
}
