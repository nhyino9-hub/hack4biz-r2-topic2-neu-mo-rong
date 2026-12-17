import { useCallback, useEffect, useId, useState } from 'react'
import { CircleAlert, CircleCheck, ShieldCheck, Users } from 'lucide-react'
import { ApiError } from '@/application/errors'
import { useProposalRepository, useRevenueRepository } from '@/di/context'
import type { ActionProposal, Merchant, OrderSummary, ProposalActionType } from '@/domain/types'
import { isActionNeededOrder } from '@/domain/overviewMetrics'
import {
  ACTION_TYPE_LABEL,
  approvalStepLabel,
  defaultActionType,
} from '@/domain/proposals'
import { MAKER_CHECKER_THRESHOLD_VND, requiresSecondApprover } from '@/domain/approval'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import { MockNotice } from '@/components/MockNotice'
import { DosaMascot } from '@/components/DosaMascot'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

function errorText(err: unknown): string {
  if (err instanceof ApiError) return err.detail ?? err.message
  return err instanceof Error ? err.message : 'Thao tác không thành công.'
}

const STATUS_STYLE: Record<ActionProposal['status'], string> = {
  PROPOSED: 'bg-status-warning-bg text-status-warning-fg',
  PENDING_APPROVAL: 'bg-status-info-bg text-status-info-fg',
  APPROVED: 'bg-status-success-bg text-status-success-fg',
  REJECTED: 'bg-status-danger-bg text-status-danger-fg',
}

function StatusChip({ p }: { p: ActionProposal }) {
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-[11px] font-semibold whitespace-nowrap ${STATUS_STYLE[p.status]}`}>
      {approvalStepLabel(p)}
    </span>
  )
}

function levelReason(amount: number, changesBooks: boolean): string {
  const reasons: string[] = []
  if (Math.abs(amount) > MAKER_CHECKER_THRESHOLD_VND) reasons.push(`trên ${formatVnd(MAKER_CHECKER_THRESHOLD_VND)}`)
  if (changesBooks) reasons.push('có sửa sổ')
  return reasons.length ? `Cần 2 người duyệt khác tên (${reasons.join(', ')})` : 'Cần 1 người duyệt có tên'
}

export function ApprovalQueue({ merchant }: { merchant: Merchant }) {
  const revenueRepo = useRevenueRepository()
  const proposalRepo = useProposalRepository()
  const nameId = useId()
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [proposals, setProposals] = useState<ActionProposal[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [reload, setReload] = useState(0)
  const [actor, setActor] = useState('')
  const [busy, setBusy] = useState<string | null>(null)
  const [message, setMessage] = useState<{ kind: 'ok' | 'error'; text: string } | null>(null)
  const [rejecting, setRejecting] = useState<string | null>(null)
  const [reason, setReason] = useState('')
  const [types, setTypes] = useState<Record<string, ProposalActionType>>({})

  useEffect(() => {
    const controller = new AbortController()
    Promise.all([
      revenueRepo.getOrders(merchant.merchant_id, controller.signal),
      proposalRepo.list(merchant.merchant_id, controller.signal),
    ])
      .then(([o, p]) => {
        if (controller.signal.aborted) return
        setOrders(o)
        setProposals(p)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setError(errorText(err))
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })
    return () => controller.abort()
  }, [revenueRepo, proposalRepo, merchant.merchant_id, reload])

  const run = useCallback(
    async (key: string, okText: string, fn: () => Promise<ActionProposal>) => {
      setBusy(key)
      setMessage(null)
      try {
        const updated = await fn()
        setProposals((prev) => {
          const rest = prev.filter((p) => p.action_id !== updated.action_id)
          return [...rest, updated]
        })
        setMessage({ kind: 'ok', text: `${okText} · ${updated.order_id} · ${approvalStepLabel(updated)}` })
        return true
      } catch (err) {
        setMessage({ kind: 'error', text: errorText(err) })
        return false
      } finally {
        setBusy(null)
      }
    },
    [],
  )

  const activeOrderIds = new Set(proposals.filter((p) => p.status !== 'REJECTED').map((p) => p.order_id))
  const candidates = orders
    .filter((o) => isActionNeededOrder(o) && o.root_cause_code !== 'IN_TRANSIT' && !activeOrderIds.has(o.order_id))
    .sort((a, b) => Number(b.open_exposure_vnd < 0) - Number(a.open_exposure_vnd < 0) || Math.abs(b.open_exposure_vnd) - Math.abs(a.open_exposure_vnd))
  const waiting = proposals
    .filter((p) => p.status === 'PROPOSED' || p.status === 'PENDING_APPROVAL')
    .sort((a, b) => Number(b.amount_vnd < 0) - Number(a.amount_vnd < 0) || a.created_at.localeCompare(b.created_at))
  const done = proposals.filter((p) => p.status === 'APPROVED' || p.status === 'REJECTED')
  const actorReady = actor.trim().length > 0

  const counts = [
    { label: 'Chờ duyệt cấp 1', value: proposals.filter((p) => p.status === 'PROPOSED').length },
    { label: 'Chờ người duyệt thứ hai', value: proposals.filter((p) => p.status === 'PENDING_APPROVAL').length },
    { label: 'Đã duyệt', value: proposals.filter((p) => p.status === 'APPROVED').length },
    { label: 'Đã từ chối', value: proposals.filter((p) => p.status === 'REJECTED').length },
  ]

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-ink">Hàng chờ phê duyệt</h2>
          <p className="text-sm text-ink-muted">
            Khoản từ {formatVnd(MAKER_CHECKER_THRESHOLD_VND)} trở xuống và không sửa sổ: 1 người duyệt. Trên ngưỡng hoặc có sửa sổ: 2 người khác tên. Người lập không tự duyệt.
          </p>
        </div>
        <MockNotice />
      </div>

      <Card className="dosana-card">
        <CardContent className="flex flex-wrap items-end gap-3">
          <div className="min-w-[240px] flex-1 space-y-1.5">
            <Label htmlFor={nameId}>Tên người thao tác</Label>
            <Input
              id={nameId}
              value={actor}
              onChange={(e) => setActor(e.target.value)}
              placeholder="VD: Kế toán A (demo)"
              autoComplete="off"
            />
          </div>
          <p className="flex items-center gap-1.5 pb-2 text-xs text-ink-muted">
            <ShieldCheck className="size-4 text-brand" aria-hidden="true" />
            Mọi lần gửi, duyệt, từ chối đều ghi tên và thời điểm. Chưa có đăng nhập nên tên do người dùng nhập.
          </p>
        </CardContent>
      </Card>

      {message && (
        <Alert
          role={message.kind === 'error' ? 'alert' : 'status'}
          variant={message.kind === 'error' ? 'destructive' : 'default'}
          className={message.kind === 'ok' ? 'border-surface-border bg-status-success-bg text-status-success-fg' : 'bg-white'}
        >
          {message.kind === 'ok' ? <CircleCheck aria-hidden="true" /> : <CircleAlert aria-hidden="true" />}
          <AlertDescription className={message.kind === 'ok' ? 'text-status-success-fg' : undefined}>{message.text}</AlertDescription>
        </Alert>
      )}

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-ink-muted">Đang tải hàng chờ duyệt...</CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert variant="destructive" className="bg-white">
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{error}</span>
            <Button type="button" variant="outline" size="sm" onClick={() => { setLoading(true); setReload((n) => n + 1) }}>
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !error && (
        <>
          <dl aria-label="Tình trạng đề xuất" className="grid grid-cols-2 gap-px overflow-hidden rounded-[16px] border border-surface-border bg-surface-border lg:grid-cols-4">
            {counts.map((c) => (
              <div key={c.label} className="bg-white p-4">
                <dt className="text-xs text-ink-muted">{c.label}</dt>
                <dd className="mt-1 text-2xl font-bold tabular-nums text-ink">{c.value}</dd>
              </div>
            ))}
          </dl>

          <section aria-labelledby="waiting-title" className="space-y-3">
            <h3 id="waiting-title" className="text-[15px] font-semibold text-ink">Đề xuất chờ duyệt</h3>
            {waiting.length === 0 ? (
              <Card role="status" className="dosana-card">
                <CardContent className="flex items-center gap-4">
                  <DosaMascot mood="done" className="size-16" />
                  <p className="text-sm text-ink-muted">Không có đề xuất nào đang chờ duyệt.</p>
                </CardContent>
              </Card>
            ) : (
              <ul className="space-y-3">
                {waiting.map((p) => {
                  const isRejecting = rejecting === p.action_id
                  return (
                    <li key={p.action_id} className="dosana-card rounded-[16px] border border-surface-border bg-white p-4">
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="min-w-0 space-y-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="font-mono text-sm font-semibold text-ink">{p.order_id}</span>
                            <StatusChip p={p} />
                            {p.amount_vnd < 0 && (
                              <span className="rounded-full bg-status-danger-bg px-2 py-0.5 text-[11px] font-semibold text-status-danger-fg">Tiền của khách · làm trước</span>
                            )}
                          </div>
                          <p className="text-sm text-ink-secondary">
                            {rootCauseName(p.root_cause_code)} · {ACTION_TYPE_LABEL[p.action_type]}
                          </p>
                          <p className="flex items-center gap-1.5 text-xs text-ink-muted">
                            <Users className="size-3.5" aria-hidden="true" />
                            {levelReason(p.amount_vnd, p.changes_books)} · Lập bởi {p.maker_name}
                            {p.approver_1_name && <> · Cấp 1: {p.approver_1_name}</>}
                          </p>
                        </div>
                        <p className="text-right text-xl font-bold whitespace-nowrap tabular-nums text-ink">{formatVnd(Math.abs(p.amount_vnd))}</p>
                      </div>

                      <div className="mt-3 flex flex-wrap items-center gap-1.5" aria-label="Bằng chứng gốc">
                        <span className="text-xs text-ink-muted">Bằng chứng:</span>
                        {p.source_record_ids.map((id) => (
                          <span key={id} className="rounded-md bg-surface-subtle px-1.5 py-0.5 font-mono text-[11px] text-ink-secondary">{id}</span>
                        ))}
                        {p.note && <span className="text-xs text-ink-muted">· Ghi chú: {p.note}</span>}
                      </div>

                      {isRejecting ? (
                        <form
                          className="mt-3 flex flex-wrap items-end gap-2"
                          onSubmit={async (e) => {
                            e.preventDefault()
                            const ok = await run(p.action_id, 'Đã từ chối', () =>
                              proposalRepo.reject(p.action_id, { approver_name: actor, reason }),
                            )
                            if (ok) { setRejecting(null); setReason('') }
                          }}
                        >
                          <div className="min-w-[240px] flex-1 space-y-1">
                            <Label htmlFor={`reason-${p.action_id}`}>Lý do từ chối (bắt buộc)</Label>
                            <Input id={`reason-${p.action_id}`} value={reason} onChange={(e) => setReason(e.target.value)} required />
                          </div>
                          <Button type="submit" variant="destructive" disabled={!actorReady || !reason.trim() || busy !== null}>Xác nhận từ chối</Button>
                          <Button type="button" variant="ghost" onClick={() => { setRejecting(null); setReason('') }}>Hủy</Button>
                        </form>
                      ) : (
                        <div className="mt-3 flex flex-wrap items-center gap-2">
                          <Button
                            type="button"
                            disabled={!actorReady || busy !== null}
                            onClick={() => run(p.action_id, 'Đã ghi nhận duyệt', () => proposalRepo.approve(p.action_id, { approver_name: actor, note: null }))}
                          >
                            {p.status === 'PENDING_APPROVAL' ? 'Duyệt cấp 2' : 'Duyệt'}
                          </Button>
                          <Button type="button" variant="outline" disabled={!actorReady || busy !== null} onClick={() => setRejecting(p.action_id)}>
                            Từ chối
                          </Button>
                          {!actorReady && <span className="text-xs text-ink-muted">Nhập tên người thao tác để duyệt.</span>}
                        </div>
                      )}
                    </li>
                  )
                })}
              </ul>
            )}
          </section>

          <section aria-labelledby="candidates-title" className="space-y-3">
            <div>
              <h3 id="candidates-title" className="text-[15px] font-semibold text-ink">Khoản lệch chưa lập đề xuất</h3>
              <p className="text-xs text-ink-muted">Khoản còn trong hạn (đang về) không có ở đây vì chưa được đòi.</p>
            </div>
            {candidates.length === 0 ? (
              <Card role="status"><CardContent className="text-sm text-ink-muted">Mọi khoản lệch đã có đề xuất.</CardContent></Card>
            ) : (
              <ul className="divide-y divide-surface-border-subtle overflow-hidden rounded-[16px] border border-surface-border bg-white">
                {candidates.map((o) => {
                  const type = types[o.order_id] ?? defaultActionType(o.open_exposure_vnd, false)
                  const twoLevels = o.approval_level === 2 || requiresSecondApprover(o.open_exposure_vnd, false)
                  return (
                    <li key={o.order_id} className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-2 p-4 md:grid-cols-[minmax(0,1fr)_9rem_11rem_auto]">
                      <div className="min-w-0">
                        <p className="font-medium text-ink">{rootCauseName(o.root_cause_code)}</p>
                        <p className="text-xs text-ink-muted"><span className="font-mono">{o.order_id}</span> · {o.channel_code} · {twoLevels ? '2 cấp duyệt' : '1 cấp duyệt'}</p>
                      </div>
                      <p className="text-right font-semibold whitespace-nowrap tabular-nums text-ink">
                        {formatVnd(Math.abs(o.open_exposure_vnd))}
                        <span className="block text-xs font-normal text-ink-muted">{o.open_exposure_vnd < 0 ? 'Hoàn khách' : 'Truy thu'}</span>
                      </p>
                      <select
                        aria-label={`Loại hành động cho ${o.order_id}`}
                        value={type}
                        onChange={(e) => setTypes((t) => ({ ...t, [o.order_id]: e.target.value as ProposalActionType }))}
                        className="h-9 rounded-lg border border-surface-border bg-white px-2 text-sm"
                      >
                        {(Object.keys(ACTION_TYPE_LABEL) as ProposalActionType[]).map((k) => (
                          <option key={k} value={k}>{ACTION_TYPE_LABEL[k]}</option>
                        ))}
                      </select>
                      <Button
                        type="button"
                        variant="outline"
                        disabled={!actorReady || busy !== null}
                        onClick={() => run(o.order_id, 'Đã gửi duyệt', () => proposalRepo.create(o.order_id, { maker_name: actor, action_type: type, note: null, draft_content: null }))}
                      >
                        Gửi duyệt
                      </Button>
                    </li>
                  )
                })}
              </ul>
            )}
          </section>

          {done.length > 0 && (
            <section aria-labelledby="done-title" className="space-y-3">
              <h3 id="done-title" className="text-[15px] font-semibold text-ink">Đã xử lý</h3>
              <ul className="divide-y divide-surface-border-subtle overflow-hidden rounded-[16px] border border-surface-border bg-white">
                {done.map((p) => (
                  <li key={p.action_id} className="flex flex-wrap items-center justify-between gap-2 p-4 text-sm">
                    <div className="min-w-0">
                      <span className="font-mono font-semibold text-ink">{p.order_id}</span>{' '}
                      <StatusChip p={p} />
                      <p className="text-xs text-ink-muted">
                        Lập: {p.maker_name}
                        {p.approver_1_name && <> · Cấp 1: {p.approver_1_name}</>}
                        {p.approver_2_name && <> · Cấp 2: {p.approver_2_name}</>}
                        {p.rejected_by && <> · Từ chối: {p.rejected_by} — {p.rejection_reason}</>}
                      </p>
                    </div>
                    <span className="font-semibold tabular-nums text-ink">{formatVnd(Math.abs(p.amount_vnd))}</span>
                  </li>
                ))}
              </ul>
              <p className="text-xs text-ink-muted">Đã duyệt nghĩa là được phép gửi; hồ sơ chỉ đóng khi người có thẩm quyền xác nhận tiền đã về hoặc có phản hồi.</p>
            </section>
          )}
        </>
      )}
    </div>
  )
}
