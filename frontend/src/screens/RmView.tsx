import { useEffect, useMemo, useRef, useState } from 'react'
import { CircleAlert, ExternalLink, EyeOff, Lock, Sparkles } from 'lucide-react'
import { ApiError } from '@/application/errors'
import {
  useAiAdvisor,
  useConsentStorage,
  useConsultRequests,
  useRevenueRepository,
} from '@/di/context'
import type { ConsultRequest, Merchant } from '@/domain/types'
import { computeCashflowHealth, type CashflowHealthMetrics } from '@/domain/cashflowHealth'
import { scoreChannels, type ChannelAdvice } from '@/domain/channelScoring'
import { channelDisplayName } from '@/domain/overviewMetrics'
import { CONSULT_STEPS, nextConsultStatus, RM_DEMO } from '@/domain/rmPortfolio'
import { formatVnd } from '@/domain/rootCauses'
import { HealthLevelBadge } from './CashflowHealth.tsx'
import { MockNotice } from '@/components/MockNotice'
import { AiBanner } from '@/components/AiBanner'
import { DosaMascot } from '@/components/DosaMascot'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

const pct = (n: number | null) =>
  n === null ? 'Chưa đủ dữ liệu' : `${(n * 100).toLocaleString('vi-VN', { maximumFractionDigits: 1 })}%`

interface ShopDetail {
  metrics: CashflowHealthMetrics
  advice: ChannelAdvice[]
}

function ShopPanel({ merchant }: { merchant: Merchant }) {
  const revenueRepo = useRevenueRepository()
  const aiAdvisor = useAiAdvisor()
  const consults = useConsultRequests()
  const [detail, setDetail] = useState<ShopDetail | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [summary, setSummary] = useState<string[] | null>(null)
  const [aiState, setAiState] = useState<'idle' | 'loading' | 'error'>('idle')
  const [consult, setConsult] = useState<ConsultRequest | null>(() => consults.get(merchant.merchant_id))
  const aiAbort = useRef<AbortController | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    Promise.all([
      revenueRepo.getDashboard(merchant.merchant_id, controller.signal),
      revenueRepo.getOrders(merchant.merchant_id, controller.signal),
    ])
      .then(([d, o]) => {
        if (controller.signal.aborted) return
        setDetail({ metrics: computeCashflowHealth(d.channels, o), advice: scoreChannels(d.channels) })
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setError(err instanceof ApiError && err.status === 404
          ? 'Chưa có số liệu tổng hợp cho cửa hàng này.'
          : 'Không thể tải số liệu tổng hợp.')
      })
    return () => { controller.abort(); aiAbort.current?.abort() }
  }, [revenueRepo, merchant.merchant_id])

  if (error) {
    return <Alert className="bg-white"><CircleAlert aria-hidden="true" /><AlertDescription>{error}</AlertDescription></Alert>
  }
  if (!detail) {
    return <Card role="status" aria-live="polite"><CardContent className="text-ink-muted">Đang tải sức khỏe dòng tiền...</CardContent></Card>
  }

  const m = detail.metrics
  const indicators = [
    { code: 'CS1', label: 'Tiền thực nhận đã xác minh', value: formatVnd(m.cs1MatchedVnd) },
    { code: 'CS2', label: 'Thực thu so với phải nhận đến hạn', value: pct(m.cs2Ratio), level: m.cs2Level },
    { code: 'CS3a', label: 'Đơn thu thừa', value: pct(m.cs3aRatio), level: m.cs3aLevel },
    { code: 'CS3b', label: 'Sai lệch khác', value: pct(m.cs3bRatio), level: m.cs3bLevel },
    { code: 'CS4', label: 'Phụ thuộc kênh lớn nhất', value: `${channelDisplayName(m.topChannelCode)} · ${pct(m.topChannelShare)}` },
    { code: 'CS5', label: 'Tiền đang về trong hạn', value: formatVnd(m.cs5InTransitVnd) },
  ]
  const products = detail.advice.filter((a) => a.vpbank)
  const next = nextConsultStatus(consult?.status ?? null)
  const nextLabel = next === 'SENT' ? 'Đề xuất liên hệ tư vấn' : next === 'RECEIVED' ? 'Tiếp nhận yêu cầu' : 'Đánh dấu đã liên hệ'

  async function summarize() {
    aiAbort.current?.abort()
    const controller = new AbortController()
    aiAbort.current = controller
    setAiState('loading')
    try {
      const text = await aiAdvisor.summarizeCashflow(m, controller.signal)
      if (!controller.signal.aborted) { setSummary(text); setAiState('idle') }
    } catch {
      if (!controller.signal.aborted) setAiState('error')
    }
  }

  return (
    <div className="space-y-4">
      <section aria-labelledby="rm-health" className="dosana-card space-y-3 rounded-[16px] border border-surface-border bg-white p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 id="rm-health" className="text-[16px] font-semibold text-ink">Sức khỏe dòng tiền · {merchant.trade_name}</h3>
          <HealthLevelBadge level={m.overallLevel} />
        </div>
        <p className="text-sm text-ink-secondary">{m.overallReason}</p>
        <dl className="grid gap-px overflow-hidden rounded-[12px] border border-surface-border bg-surface-border sm:grid-cols-2 xl:grid-cols-3">
          {indicators.map((i) => (
            <div key={i.code} className="bg-white p-3">
              <dt className="flex items-center gap-1.5 text-xs text-ink-muted">
                <span className="rounded bg-surface-subtle px-1 font-mono text-[10px] text-ink-secondary">{i.code}</span>
                {i.label}
              </dt>
              <dd className="mt-1 flex flex-wrap items-center gap-2 text-[15px] font-semibold tabular-nums text-ink">
                {i.value}
                {i.level && i.level !== 'stable' && <HealthLevelBadge level={i.level} />}
              </dd>
            </div>
          ))}
        </dl>
        <p className="flex items-center gap-1.5 text-xs text-ink-muted">
          <Lock className="size-3.5" aria-hidden="true" />
          Chỉ số tổng hợp — không có giao dịch chi tiết hay dữ liệu người mua. Đây không phải điểm tín dụng.
        </p>
      </section>

      <section aria-labelledby="rm-ai" className="dosana-card space-y-3 rounded-[16px] border border-surface-border bg-white p-4 sm:p-5">
        <div className="flex flex-wrap items-center gap-3">
          <DosaMascot mood={aiState === 'loading' ? 'analyze' : 'greet'} className="w-16" />
          <h3 id="rm-ai" className="flex-1 text-[16px] font-semibold text-ink">Tóm tắt ba ý cho RM</h3>
          <Button type="button" variant="outline" onClick={summarize} disabled={aiState === 'loading'}>
            <Sparkles aria-hidden="true" />
            {aiState === 'loading' ? 'Đang tóm tắt...' : summary ? 'Tóm tắt lại' : 'Tạo tóm tắt AI'}
          </Button>
        </div>
        {aiState === 'error' && <p className="text-sm text-status-warning-fg">AI chưa phản hồi; số liệu phía trên vẫn đầy đủ.</p>}
        {summary && (
          <>
            <AiBanner />
            <ol className="list-decimal space-y-1 pl-5 text-sm text-ink">
              {summary.map((s) => <li key={s}>{s}</li>)}
            </ol>
          </>
        )}
      </section>

      <section aria-labelledby="rm-products" className="dosana-card space-y-3 rounded-[16px] border border-surface-border bg-white p-4 sm:p-5">
        <h3 id="rm-products" className="text-[16px] font-semibold text-ink">Gợi ý dịch vụ VPBank</h3>
        {products.length === 0 ? (
          <p className="text-sm text-ink-muted">Chưa có dòng tiền đủ điều kiện để gợi ý (sàn và COD: ngân hàng chỉ hỗ trợ bằng chứng).</p>
        ) : (
          <ul className="space-y-2.5">
            {products.map((a) => (
              <li key={a.channelCode} className="rounded-[12px] border border-surface-border-subtle bg-surface-tint p-3 text-[13px]">
                <p className="font-semibold text-brand-dark">{a.vpbank?.quote.service} · cho kênh {channelDisplayName(a.channelCode)}</p>
                <p className="text-ink-secondary">Chỉ số kích hoạt: {a.criteria.filter((c) => c.score !== null && c.score < 60).map((c) => c.evidence).join('; ') || 'Không có chỉ số yếu; gợi ý để so sánh'}</p>
                <p className="text-ink">{a.vpbank?.quote.feeText} · Tiền về: <span className="font-medium text-status-warning-fg">{a.vpbank?.quote.settlementText}</span></p>
                <p className="mt-1 flex items-center gap-1 text-[11px] text-ink-muted"><ExternalLink className="size-3" aria-hidden="true" />{a.vpbank?.quote.source}</p>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section aria-labelledby="rm-consult" className="dosana-card space-y-3 rounded-[16px] border border-surface-border bg-white p-4 sm:p-5">
        <h3 id="rm-consult" className="text-[16px] font-semibold text-ink">Kết nối nhu cầu tư vấn <span className="text-xs font-normal text-ink-muted">(mô phỏng)</span></h3>
        <ol className="flex flex-wrap items-center gap-2" aria-label="Trạng thái yêu cầu">
          {CONSULT_STEPS.map((s, i) => {
            const reached = consult !== null && CONSULT_STEPS.findIndex((x) => x.status === consult.status) >= i
            return (
              <li key={s.status} className={`rounded-full px-3 py-1 text-xs font-semibold ${reached ? 'bg-status-success-bg text-status-success-fg' : 'bg-surface-subtle text-ink-muted'}`}>
                {i + 1}. {s.label}
              </li>
            )
          })}
        </ol>
        {next && (
          <Button type="button" onClick={() => setConsult(consults.advance(merchant.merchant_id, next, RM_DEMO.name))}>
            {nextLabel}
          </Button>
        )}
        {consult && (
          <ul className="space-y-0.5 text-xs text-ink-muted">
            {consult.history.map((h) => (
              <li key={`${h.status}-${h.at}`} className="tabular-nums">
                {new Date(h.at).toLocaleString('vi-VN')} · {h.actor} · {CONSULT_STEPS.find((s) => s.status === h.status)?.label}
              </li>
            ))}
          </ul>
        )}
        <p className="text-xs text-ink-muted">Không đề xuất số tiền vay, không chấm điểm tín dụng. Thông báo và liên hệ là mô phỏng.</p>
      </section>
    </div>
  )
}

export function RmView({ merchants }: { merchants: Merchant[] }) {
  const revenueRepo = useRevenueRepository()
  const consentStorage = useConsentStorage()
  const [visible, setVisible] = useState<Merchant[] | null>(null)
  const [hiddenCount, setHiddenCount] = useState(0)
  const [selected, setSelected] = useState<string | null>(null)

  const assigned = useMemo(
    () => merchants.filter((m) => (RM_DEMO.assignedMerchantIds as readonly string[]).includes(m.merchant_id)),
    [merchants],
  )

  useEffect(() => {
    const controller = new AbortController()
    Promise.all(
      assigned.map((m) =>
        revenueRepo
          .getConsent(m.merchant_id, controller.signal)
          .then((c) => consentStorage.resolve(m.merchant_id, c).vpbank_sharing)
          // 404 = chưa có bản ghi đồng ý: chỉ tin lựa chọn đã lưu; lỗi khác thì khóa (fail-closed).
          .catch((err: unknown) =>
            err instanceof ApiError && err.status === 404
              ? consentStorage.resolve(m.merchant_id, null).vpbank_sharing
              : false,
          ),
      ),
    ).then((flags) => {
      if (controller.signal.aborted) return
      const shown = assigned.filter((_, i) => flags[i])
      setVisible(shown)
      setHiddenCount(assigned.length - shown.length)
      setSelected((prev) => (prev && shown.some((m) => m.merchant_id === prev) ? prev : shown[0]?.merchant_id ?? null))
    })
    return () => controller.abort()
  }, [assigned, revenueRepo, consentStorage])

  const current = visible?.find((m) => m.merchant_id === selected) ?? null

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-ink">Góc nhìn nhân viên VPBank (RM)</h2>
          <p className="text-sm text-ink-muted">Đang xem với vai trò {RM_DEMO.name}. Chỉ hiện cửa hàng được phân công và đã bật đồng ý chia sẻ dữ liệu với VPBank.</p>
        </div>
        <MockNotice />
      </div>

      {visible === null && (
        <Card role="status" aria-live="polite"><CardContent className="text-ink-muted">Đang kiểm tra đồng ý của các cửa hàng...</CardContent></Card>
      )}

      {visible !== null && (
        <div className="grid gap-4 lg:grid-cols-[260px_minmax(0,1fr)]">
          <nav aria-label="Cửa hàng được phân công" className="space-y-2">
            {visible.length === 0 && (
              <Card className="dosana-card">
                <CardContent className="flex flex-col items-center gap-2 text-center">
                  <DosaMascot mood="protect" className="w-24" />
                  <p className="text-sm text-ink-muted">Chưa có cửa hàng nào đồng ý chia sẻ dữ liệu.</p>
                </CardContent>
              </Card>
            )}
            {visible.map((m) => (
              <button
                key={m.merchant_id}
                type="button"
                aria-current={m.merchant_id === selected ? 'true' : undefined}
                onClick={() => setSelected(m.merchant_id)}
                className="w-full rounded-[12px] border border-surface-border bg-white p-3 text-left transition-colors hover:bg-surface-hover aria-[current=true]:border-brand aria-[current=true]:bg-surface-tint"
              >
                <span className="block text-sm font-semibold text-ink">{m.trade_name}</span>
                <span className="font-mono text-xs text-ink-muted">{m.merchant_id}</span>
              </button>
            ))}
            {hiddenCount > 0 && (
              <p className="flex items-start gap-1.5 px-1 text-xs text-ink-muted">
                <EyeOff className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />
                {hiddenCount} cửa hàng được phân công nhưng chưa đồng ý hoặc đã thu hồi — không hiển thị.
              </p>
            )}
          </nav>
          {current ? <ShopPanel key={current.merchant_id} merchant={current} /> : <div />}
        </div>
      )}
    </div>
  )
}
