import { useState } from 'react'
import { Bookmark, Check, CircleCheck, Landmark } from 'lucide-react'
import type { OrderDetail } from '../apiClient.ts'
import { getVpbankSuggestion } from '../aiMock.ts'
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

export interface VpbankSuggestionProps {
  order: OrderDetail
}

export function VpbankSuggestion({ order }: VpbankSuggestionProps) {
  const [interested, setInterested] = useState<boolean>(false)

  const suggestion = getVpbankSuggestion(order)
  if (!suggestion) {
    return null
  }

  return (
    <section aria-label="Gợi ý dịch vụ VPBank">
      <Card className="rounded-[16px] shadow-[0_1px_2px_rgb(0_0_0/0.04),0_8px_24px_-12px_rgb(16_80_60/0.12)]">
        <CardHeader className="gap-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="flex items-center gap-2 text-[#12231d]">
              <span
                className="inline-flex size-7 shrink-0 items-center justify-center rounded-lg bg-[#e3f6ee] text-[#0e7a5a]"
                aria-hidden="true"
              >
                <Landmark className="size-4" strokeWidth={2} />
              </span>
              <h3 className="text-base font-semibold text-[#12231d]">
                Gợi ý dịch vụ VPBank
              </h3>
            </CardTitle>
            <Badge
              variant="outline"
              className="border-[#cbe4d8] bg-[#f2fbf7] font-mono text-xs text-[#0a5a43]"
            >
              {order.channel_code}
            </Badge>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="rounded-xl border border-[#d8ece3] bg-[#f7fcfa] p-3.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-medium text-[#52635c]">
                Dịch vụ gần nhất:
              </span>
              <span className="inline-flex items-center rounded-full bg-[#0e7a5a] px-2.5 py-0.5 text-xs font-semibold text-white">
                {suggestion.service}
              </span>
            </div>
            <p className="mt-2 text-sm leading-relaxed text-[#12231d]">
              {suggestion.reason}
            </p>
            {suggestion.scopeNote && (
              <p className="mt-1.5 text-xs text-[#52635c]">
                {suggestion.scopeNote}
              </p>
            )}
          </div>

          <dl className="grid grid-cols-1 gap-2 rounded-xl border border-border bg-white px-3.5 py-3 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-xs text-[#6b7a74]">Biểu phí dịch vụ</dt>
              <dd className="mt-0.5 font-semibold text-[#12231d]">
                {suggestion.feeText}
              </dd>
            </div>
            <div>
              <dt className="text-xs text-[#6b7a74]">
                Thời gian tiền về (SLA)
              </dt>
              <dd className="mt-0.5 font-semibold text-[#12231d]">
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
                    ? 'h-9 rounded-full border-[#0e7a5a] bg-[#f2fbf7] px-4 text-sm font-semibold text-[#0a5a43] hover:bg-[#e3f6ee]'
                    : 'h-9 rounded-full bg-[#0e7a5a] px-4 text-sm font-semibold text-white hover:bg-[#0a5a43]'
                }
              >
                {interested ? (
                  <>
                    <Check className="size-4" aria-hidden="true" />
                    Quan tâm dịch vụ này
                  </>
                ) : (
                  <>
                    <Bookmark className="size-4" aria-hidden="true" />
                    Quan tâm dịch vụ này
                  </>
                )}
              </Button>
              <span className="text-xs text-[#6b7a74]">
                Không tự đăng ký, không tự chuyển thông tin cho ngân hàng.
              </span>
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
                    Đã ghi nhận, chưa gửi cho VPBank
                  </AlertDescription>
                </Alert>
              )}
            </div>
          </div>
        </CardContent>

        <CardFooter className="border-t border-border bg-[#f9fbfa] py-2.5">
          <p className="text-xs text-[#6b7a74]">{suggestion.sourceText}</p>
        </CardFooter>
      </Card>
    </section>
  )
}
