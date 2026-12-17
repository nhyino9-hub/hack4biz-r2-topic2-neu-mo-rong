import { useEffect, useMemo, useRef, useState } from 'react'
import { CircleAlert, ExternalLink, Info, Sparkles } from 'lucide-react'
import { ApiError } from '@/application/errors'
import { useAiAdvisor, useConsentStorage, useRevenueRepository } from '@/di/context'
import type { Merchant, MerchantConsent, MerchantDashboard } from '@/domain/types'
import {
  CHANNEL_SCORING_CONFIG,
  CRITERION_LABEL,
  scoreChannels,
  VERDICT_LABEL,
  type ChannelAdvice as Advice,
  type ChannelVerdict,
} from '@/domain/channelScoring'
import { channelDisplayName } from '@/domain/overviewMetrics'
import { formatVnd } from '@/domain/rootCauses'
import { MockNotice } from '@/components/MockNotice'
import { AiBanner } from '@/components/AiBanner'
import { DosaMascot } from '@/components/DosaMascot'
import { ChannelBadge } from '@/components/ui/channel-badge'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

const VERDICT_STYLE: Record<ChannelVerdict, string> = {
  keep: 'bg-status-success-bg text-status-success-fg',
  switch: 'bg-status-info-bg text-status-info-fg',
  add: 'bg-status-info-bg text-status-info-fg',
  drop: 'bg-status-warning-bg text-status-warning-fg',
}

function ScoreBar({ score }: { score: number }) {
  return (
    <span className="block h-1.5 w-full overflow-hidden rounded-full bg-surface-border-subtle" aria-hidden="true">
      <span className="block h-full rounded-full bg-brand" style={{ width: `${score}%` }} />
    </span>
  )
}

function ChannelCard({ advice, gross }: { advice: Advice; gross: number }) {
  const name = channelDisplayName(advice.channelCode)
  return (
    <article aria-labelledby={`ch-${advice.channelCode}`} className="dosana-card space-y-4 rounded-[16px] border border-surface-border bg-white p-4 sm:p-5">
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div className="space-y-1">
          <h3 id={`ch-${advice.channelCode}`} className="flex items-center gap-2 text-[16px] font-semibold text-ink">
            <ChannelBadge channelCode={advice.channelCode} />
            {name}
          </h3>
          <p className="text-xs text-ink-muted tabular-nums">Doanh thu kênh {formatVnd(gross)}</p>
        </div>
        <div className="text-right">
          <p className="text-[28px] leading-none font-bold tabular-nums text-ink">
            {advice.totalScore}
            <span className="text-sm font-medium text-ink-muted">/100</span>
          </p>
          <p className="mt-1 text-[11px] text-ink-muted tabular-nums">trên {advice.evidenceWeight}/100 trọng số có bằng chứng</p>
        </div>
      </header>

      <div className="flex flex-wrap items-start gap-2">
        <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${VERDICT_STYLE[advice.verdict]}`}>
          Kết luận: {VERDICT_LABEL[advice.verdict]}
        </span>
        <p className="min-w-0 flex-1 text-sm text-ink-secondary">{advice.reason}</p>
      </div>

      <table className="w-full text-left text-[13px]" data-slot="table">
        <caption className="sr-only">Điểm theo 7 tiêu chí của kênh {name}</caption>
        <thead>
          <tr className="text-xs text-ink-muted">
            <th scope="col" className="pb-2 font-medium">Tiêu chí</th>
            <th scope="col" className="pb-2 text-right font-medium">Trọng số</th>
            <th scope="col" className="w-[28%] pb-2 pl-3 font-medium">Điểm</th>
            <th scope="col" className="pb-2 pl-3 font-medium max-sm:hidden">Bằng chứng</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-surface-border-subtle">
          {advice.criteria.map((c) => (
            <tr key={c.key} className="align-top">
              <th scope="row" className="py-2 font-medium text-ink">{CRITERION_LABEL[c.key]}</th>
              <td className="py-2 text-right tabular-nums text-ink-secondary">{c.weight}</td>
              <td className="py-2 pl-3">
                {c.score === null ? (
                  <span className="text-xs font-medium text-status-warning-fg">Chưa đủ bằng chứng</span>
                ) : (
                  <span className="flex items-center gap-2">
                    <span className="w-7 tabular-nums font-semibold text-ink">{c.score}</span>
                    <ScoreBar score={c.score} />
                  </span>
                )}
              </td>
              <td className="py-2 pl-3 text-xs text-ink-muted max-sm:hidden">{c.evidence}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {advice.vpbank && (
        <section aria-label={`Phương án VPBank cho ${name}`} className="space-y-2 rounded-[12px] border border-surface-border bg-surface-tint p-3.5">
          <p className="flex items-center gap-2 text-[13px] font-semibold text-brand-dark">
            <span className="size-2 rounded-full bg-brand-star" aria-hidden="true" />
            Phương án VPBank gần nhất: {advice.vpbank.quote.service}
          </p>
          <dl className="grid gap-x-4 gap-y-1.5 text-[13px] sm:grid-cols-[9rem_minmax(0,1fr)]">
            <dt className="text-ink-muted">Biểu phí</dt>
            <dd className="text-ink">{advice.vpbank.quote.feeText}</dd>
            <dt className="text-ink-muted">So sánh</dt>
            <dd className="text-ink">{advice.vpbank.comparisonText}</dd>
            <dt className="text-ink-muted">Thời gian tiền về</dt>
            <dd className="font-medium text-status-warning-fg">{advice.vpbank.quote.settlementText}</dd>
            <dt className="text-ink-muted">Điểm tốt hơn</dt>
            <dd className="text-ink">{advice.vpbank.quote.benefit}</dd>
            <dt className="text-ink-muted">Điều kiện</dt>
            <dd className="text-ink-secondary">{advice.vpbank.quote.condition}</dd>
          </dl>
          <p className="flex items-center gap-1.5 text-[11px] text-ink-muted">
            <ExternalLink className="size-3" aria-hidden="true" />
            Nguồn: {advice.vpbank.quote.source}
          </p>
        </section>
      )}

      {advice.orderLevelNote && (
        <p className="flex items-center gap-1.5 text-xs text-ink-muted">
          <Info className="size-3.5" aria-hidden="true" />
          {advice.orderLevelNote}
        </p>
      )}
    </article>
  )
}

export function ChannelAdvice({ merchant, onOpenConsent }: { merchant: Merchant; onOpenConsent?: () => void }) {
  const revenueRepo = useRevenueRepository()
  const aiAdvisor = useAiAdvisor()
  const consentStorage = useConsentStorage()
  const [dashboard, setDashboard] = useState<MerchantDashboard | null>(null)
  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
  const [consentFailed, setConsentFailed] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [reload, setReload] = useState(0)
  const [aiText, setAiText] = useState<string[] | null>(null)
  const [aiState, setAiState] = useState<'idle' | 'loading' | 'error'>('idle')
  const aiAbort = useRef<AbortController | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    revenueRepo
      .getDashboard(merchant.merchant_id, controller.signal)
      .then((d) => { if (!controller.signal.aborted) { setDashboard(d); setError(null) } })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setError(err instanceof ApiError && err.status === 404
          ? 'Chưa có dữ liệu chỉ số kênh cho cửa hàng này.'
          : err instanceof Error ? err.message : 'Không thể tải chỉ số kênh.')
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    revenueRepo
      .getConsent(merchant.merchant_id, controller.signal)
      .then((c) => { if (!controller.signal.aborted) setApiConsent(c) })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setApiConsent(null)
        setConsentFailed(!(err instanceof ApiError && err.status === 404))
      })
    return () => { controller.abort(); aiAbort.current?.abort() }
  }, [revenueRepo, merchant.merchant_id, reload])

  const advice = useMemo(() => (dashboard ? scoreChannels(dashboard.channels) : []), [dashboard])
  const aiAllowed = !consentFailed && consentStorage.resolve(merchant.merchant_id, apiConsent).ai_explanation

  async function askAi() {
    aiAbort.current?.abort()
    const controller = new AbortController()
    aiAbort.current = controller
    setAiState('loading')
    try {
      const text = await aiAdvisor.explainChannelAdvice(advice, controller.signal)
      if (!controller.signal.aborted) { setAiText(text); setAiState('idle') }
    } catch {
      if (!controller.signal.aborted) setAiState('error')
    }
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-ink">Đề xuất kênh thu tiền &amp; VPBank</h2>
          <p className="text-sm text-ink-muted">
            Luật chấm 7 tiêu chí theo trọng số cấu hình ({CHANNEL_SCORING_CONFIG.version}); chênh dưới {CHANNEL_SCORING_CONFIG.minSwitchGap} điểm thì giữ kênh cũ. AI chỉ giải thích.
          </p>
        </div>
        <MockNotice />
      </div>

      {loading && (
        <Card role="status" aria-live="polite"><CardContent className="text-ink-muted">Đang chấm điểm kênh...</CardContent></Card>
      )}

      {!loading && error && (
        <Alert variant="destructive" className="bg-white">
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{error}</span>
            <Button type="button" variant="outline" size="sm" onClick={() => { setLoading(true); setReload((n) => n + 1) }}>Thử lại</Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !error && advice.length === 0 && (
        <Card role="status"><CardContent className="text-ink-muted">Cửa hàng chưa có kênh thu tiền nào để chấm.</CardContent></Card>
      )}

      {!loading && !error && advice.length > 0 && dashboard && (
        <>
          <section aria-label="Hỏi AI về kết quả chấm kênh" className="dosana-card flex flex-wrap items-center gap-4 rounded-[16px] border border-surface-border bg-white p-4">
            <DosaMascot mood={aiState === 'loading' ? 'think' : 'suggest'} className="w-20" />
            <div className="min-w-[220px] flex-1 space-y-1">
              <p className="text-[15px] font-semibold text-ink">Hỏi DOSA vì sao có kết luận này</p>
              <p className="text-xs text-ink-muted">
                AI chỉ diễn giải số luật đã tính và biểu phí có nguồn; không tự chọn kênh, không bịa phí hay thời gian tiền về.
              </p>
            </div>
            {aiAllowed ? (
              <Button type="button" onClick={askAi} disabled={aiState === 'loading'}>
                <Sparkles aria-hidden="true" />
                {aiState === 'loading' ? 'Đang soạn...' : 'Hỏi AI giải thích'}
              </Button>
            ) : (
              <p className="max-w-xs text-xs text-status-warning-fg">
                Cần bật đồng ý “Giải thích bằng AI”.{' '}
                {onOpenConsent && (
                  <button type="button" className="font-semibold underline" onClick={onOpenConsent}>Mở màn đồng ý</button>
                )}
              </p>
            )}
          </section>

          {aiState === 'error' && (
            <Alert className="bg-white" role="status">
              <CircleAlert aria-hidden="true" />
              <AlertDescription>AI chưa phản hồi. Điểm và kết luận bên dưới vẫn là kết quả của luật.</AlertDescription>
            </Alert>
          )}

          {aiText && (
            <section aria-label="Giải thích của AI" className="space-y-2">
              <AiBanner />
              <ul className="list-disc space-y-1.5 rounded-[12px] border border-surface-border bg-white p-4 pl-8 text-sm text-ink">
                {aiText.map((t) => <li key={t}>{t}</li>)}
              </ul>
            </section>
          )}

          <div className="grid gap-4 xl:grid-cols-2">
            {advice.map((a) => (
              <ChannelCard key={a.channelCode} advice={a} gross={dashboard.channels.find((c) => c.channel_code === a.channelCode)?.gross_vnd ?? 0} />
            ))}
          </div>

          <p className="text-xs text-ink-muted">
            Đề xuất mang tính tham khảo. Không nói “tiết kiệm phí” khi chưa đủ biểu phí và điều kiện so sánh; phí VPBank chỉ lấy từ biểu phí công bố có ngày hiệu lực, không lấy phí trong dữ liệu giả.
          </p>
        </>
      )}
    </div>
  )
}
