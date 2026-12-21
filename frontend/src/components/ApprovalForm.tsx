import { useId, useMemo, useRef, useState } from 'react'
import {
  CircleAlert,
  CircleCheck,
  LoaderCircle,
  Lock,
  TriangleAlert,
} from 'lucide-react'
import { ApiError } from '@/application/errors'
import { useApprovalService } from '@/di/context'
import type { DemoActor, OrderDetail } from '@/domain/types'
import {
  approvalDecisionLabelVi,
  createIdempotencyKey,
  filterDemoActorsByMerchant,
  hasProposalAction,
  nextPendingApprovalLevel,
  proposalStatusLabelVi,
  uniqueDemoActorChoices,
} from '@/domain/approval'
import { actorRoleLabel } from '@/domain/roles'
import { formatVnd } from '@/domain/rootCauses'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

export interface ApprovalFormProps {
  order: OrderDetail
  actors: DemoActor[]
  initialActor?: DemoActor | null
  onOrderUpdated: (order: OrderDetail) => void
}

const CONFLICT_CODES = new Set([
  'PROPOSAL_STALE',
  'STATE_CONFLICT',
  'ORDER_IN_TRANSIT_LOCKED',
])

function formatDateTime(iso: string): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return iso
  return date.toLocaleString('vi-VN', {
    dateStyle: 'short',
    timeStyle: 'short',
    timeZone: 'Asia/Ho_Chi_Minh',
  })
}

function errorText(err: unknown): string {
  if (err instanceof ApiError) {
    return err.detail ?? `Không thể thực hiện thao tác (HTTP ${err.status}).`
  }
  if (err instanceof TypeError) {
    return 'Không kết nối được backend. Vui lòng kiểm tra kết nối và thử lại.'
  }
  if (err instanceof Error && err.message) return err.message
  return 'Không thể thực hiện thao tác. Vui lòng thử lại.'
}

export function ApprovalForm({
  order,
  actors,
  initialActor,
  onOrderUpdated,
}: ApprovalFormProps) {
  const approvalService = useApprovalService()
  const idPrefix = useId()
  const liveMode = approvalService.isLiveMode()

  const merchantActors = useMemo(
    () => filterDemoActorsByMerchant(actors, order.merchant_id),
    [actors, order.merchant_id],
  )
  const actorChoices = useMemo(
    () => uniqueDemoActorChoices(merchantActors),
    [merchantActors],
  )

  const [selectedActorId, setSelectedActorId] = useState<string>(
    initialActor?.actor_id ?? '',
  )
  const [busyAction, setBusyAction] = useState<
    'submit' | 'approve' | 'reject' | 'actor' | null
  >(null)
  const [error, setError] = useState<string | null>(null)
  const [rejecting, setRejecting] = useState<boolean>(false)
  const [rejectReason, setRejectReason] = useState<string>('')
  const [approveNote, setApproveNote] = useState<string>('')
  const [lastRejectedReason, setLastRejectedReason] = useState<string | null>(
    null,
  )
  const writeKeyRef = useRef<{ signature: string; key: string } | null>(null)

  const proposal = order.proposal ?? null
  const isInTransit = order.root_cause_code === 'IN_TRANSIT'
  const isBusy = busyAction !== null

  const selectedActor =
    merchantActors.find((actor) => actor.actor_id === selectedActorId) ??
    initialActor ??
    actorChoices[0] ??
    null

  if (!liveMode) {
    return (
      <Alert
        role="status"
        className="border-surface-border bg-surface-subtle px-3.5 py-2.5 text-ink-secondary"
      >
        <CircleAlert className="text-ink-muted" aria-hidden="true" />
        <AlertDescription className="text-sm text-ink-secondary">
          Chưa kết nối backend. Đặt VITE_API_URL để gửi và duyệt đề xuất thật.
        </AlertDescription>
      </Alert>
    )
  }

  const refreshWithActor = async (actor: DemoActor, signal?: AbortSignal) => {
    const fresh = await approvalService.getOrder(order.order_id, actor, signal)
    onOrderUpdated(fresh)
    return fresh
  }

  const handleActorChange = async (actorId: string) => {
    if (isBusy) return
    const nextActor = merchantActors.find(
      (actor) => actor.actor_id === actorId,
    )
    if (!nextActor) return
    const previousId = selectedActor?.actor_id ?? ''
    setSelectedActorId(actorId)
    setError(null)
    setBusyAction('actor')
    try {
      await refreshWithActor(nextActor)
    } catch (err) {
      setSelectedActorId(previousId)
      setError(errorText(err))
    } finally {
      setBusyAction(null)
    }
  }

  const runWrite = async (
    kind: 'submit' | 'approve' | 'reject',
    execute: (
      actor: DemoActor,
      expectedVersion: number,
      idempotencyKey: string,
      note: string,
    ) => Promise<unknown>,
  ) => {
    const actor = selectedActor
    if (!actor || !proposal || isBusy) return
    const reason = kind === 'reject' ? rejectReason.trim() : ''
    const note = kind === 'approve' ? approveNote.trim() : ''
    const signature = `${kind}|${proposal.action_id}|${actor.actor_id}|${proposal.version}|${kind === 'reject' ? reason : note}`
    if (writeKeyRef.current?.signature !== signature) {
      writeKeyRef.current = {
        signature,
        key: createIdempotencyKey(),
      }
    }
    const idempotencyKey = writeKeyRef.current.key
    setBusyAction(kind)
    setError(null)
    try {
      await execute(actor, proposal.version, idempotencyKey, note)
      if (kind === 'reject') {
        setLastRejectedReason(rejectReason.trim())
        setRejecting(false)
        setRejectReason('')
      }
      if (kind === 'approve') {
        setApproveNote('')
      }
      await refreshWithActor(actor)
    } catch (err) {
      setError(errorText(err))
      if (err instanceof ApiError && err.code && CONFLICT_CODES.has(err.code)) {
        await refreshWithActor(actor).catch(() => undefined)
      }
    } finally {
      setBusyAction(null)
    }
  }

  const handleSubmit = () => {
    void runWrite('submit', (actor, expectedVersion, idempotencyKey) => {
      if (!proposal) return Promise.resolve()
      return approvalService.submitProposal(
        proposal.action_id,
        actor,
        expectedVersion,
        undefined,
        idempotencyKey,
      )
    })
  }

  const handleApprove = () => {
    void runWrite(
      'approve',
      (actor, expectedVersion, idempotencyKey, note) => {
        if (!proposal) return Promise.resolve()
        return approvalService.approveProposal(
          proposal.action_id,
          actor,
          expectedVersion,
          undefined,
          idempotencyKey,
          note,
        )
      },
    )
  }

  const handleReject = () => {
    const reason = rejectReason.trim()
    if (!reason) return
    void runWrite('reject', (actor, expectedVersion, idempotencyKey) => {
      if (!proposal) return Promise.resolve()
      return approvalService.rejectProposal(
        proposal.action_id,
        actor,
        expectedVersion,
        reason,
        undefined,
        idempotencyKey,
      )
    })
  }

  const actorSelectId = `${idPrefix}-actor`
  const rejectReasonId = `${idPrefix}-reject-reason`
  const approveNoteId = `${idPrefix}-approve-note`

  const canSubmit = hasProposalAction(order, 'submit')
  const canApprove = hasProposalAction(order, 'approve')
  const canReject = hasProposalAction(order, 'reject')
  const stepActionDenied =
    !isInTransit &&
    proposal !== null &&
    ((proposal.status === 'PROPOSED' && !canSubmit) ||
      (proposal.status === 'PENDING_APPROVAL' && !canApprove && !canReject))
  const nextLevel = nextPendingApprovalLevel(proposal)

  return (
    <div className="space-y-4">
      {merchantActors.length === 0 ? (
        <Alert
          role="status"
          className="border-status-warning-fg/30 bg-status-warning-bg px-3.5 py-2.5 text-status-warning-fg"
        >
          <TriangleAlert aria-hidden="true" />
          <AlertDescription className="text-sm font-medium text-status-warning-fg">
            Không tìm thấy người thao tác demo cho cửa hàng{' '}
            {order.merchant_id}.
          </AlertDescription>
        </Alert>
      ) : (
        <div className="space-y-1.5">
          <Label
            htmlFor={actorSelectId}
            className="text-xs font-semibold text-muted-foreground"
          >
            Vai đang thao tác
          </Label>
          <Select
            value={selectedActor?.actor_id ?? ''}
            onValueChange={(value) => {
              void handleActorChange(value)
            }}
            disabled={isBusy}
          >
            <SelectTrigger id={actorSelectId} className="h-9 w-full bg-card">
              <SelectValue placeholder="Chọn vai thao tác" />
            </SelectTrigger>
            <SelectContent position="popper" className="max-h-72">
              {actorChoices.map((actor) => (
                <SelectItem key={actor.actor_id} value={actor.actor_id}>
                  {actorRoleLabel(actor)} — {actor.display_name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          {busyAction === 'actor' && (
            <p
              role="status"
              className="flex items-center gap-1.5 text-xs text-muted-foreground"
            >
              <LoaderCircle
                className="size-3.5 animate-spin"
                aria-hidden="true"
              />
              Đang tải trạng thái theo vai...
            </p>
          )}
        </div>
      )}

      {isInTransit && (
        <Alert
          role="status"
          className="border-status-warning-fg/30 bg-status-warning-bg px-3.5 py-2.5 text-status-warning-fg"
        >
          <Lock aria-hidden="true" />
          <AlertDescription className="text-sm font-medium text-status-warning-fg">
            Đơn đang trong trạng thái IN_TRANSIT — khóa gửi đề xuất và duyệt.
            Chỉ được ghi nhận chờ xác nhận.
          </AlertDescription>
        </Alert>
      )}

      {!isInTransit && proposal === null && (
        <Alert
          role="status"
          className="border-surface-border bg-surface-subtle px-3.5 py-2.5 text-ink-secondary"
        >
          <AlertDescription className="text-sm text-ink-secondary">
            Hệ thống chưa có đề xuất xử lý cho đơn này.
          </AlertDescription>
        </Alert>
      )}

      {proposal && (
        <div className="space-y-3">
          <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
            <dt className="text-muted-foreground">Trạng thái</dt>
            <dd className="text-right font-semibold">
              {proposalStatusLabelVi(proposal.status)}
            </dd>
            <dt className="text-muted-foreground">Số tiền đề xuất</dt>
            <dd className="text-right font-semibold tabular-nums">
              {formatVnd(proposal.amount_vnd)}
            </dd>
            <dt className="text-muted-foreground">Cấp duyệt</dt>
            <dd className="text-right font-semibold tabular-nums">
              Cấp {proposal.approval_level}
            </dd>
            <dt className="text-muted-foreground">Sửa sổ kế toán</dt>
            <dd className="text-right font-semibold">
              {proposal.changes_books ? 'Có' : 'Không'}
            </dd>
            {proposal.submitted_by && (
              <>
                <dt className="text-muted-foreground">Người nộp</dt>
                <dd className="text-right font-semibold">
                  {proposal.submitted_by.display_name}
                </dd>
              </>
            )}
          </dl>

          {proposal.stale && (
            <Alert
              role="status"
              className="border-status-warning-fg/30 bg-status-warning-bg px-3.5 py-2.5 text-status-warning-fg"
            >
              <TriangleAlert aria-hidden="true" />
              <AlertDescription className="text-sm font-medium text-status-warning-fg">
                Đề xuất đã hết hiệu lực. Vui lòng tải lại đơn.
              </AlertDescription>
            </Alert>
          )}

          {!isInTransit && !proposal.stale && proposal.status === 'PROPOSED' && (
            <Button
              type="button"
              className="w-full"
              disabled={!canSubmit || isBusy}
              onClick={handleSubmit}
            >
              {busyAction === 'submit' ? (
                <>
                  <LoaderCircle
                    className="animate-spin"
                    aria-hidden="true"
                  />
                  Đang gửi...
                </>
              ) : (
                'Gửi đề xuất xử lý'
              )}
            </Button>
          )}

          {!isInTransit &&
            !proposal.stale &&
            proposal.status === 'PENDING_APPROVAL' && (
              <div className="space-y-2">
                <Button
                  type="button"
                  className="w-full"
                  disabled={!canApprove || isBusy}
                  onClick={handleApprove}
                >
                  {busyAction === 'approve' ? (
                    <>
                      <LoaderCircle
                        className="animate-spin"
                        aria-hidden="true"
                      />
                      Đang duyệt...
                    </>
                  ) : (
                    `Duyệt cấp ${nextLevel}`
                  )}
                </Button>
                <div className="space-y-1.5">
                  <Label
                    htmlFor={approveNoteId}
                    className="text-xs font-semibold text-muted-foreground"
                  >
                    Lý do xác nhận (bắt buộc ở bước 2 khi hộ một chủ)
                  </Label>
                  <Input
                    id={approveNoteId}
                    type="text"
                    className="h-9 bg-card"
                    placeholder="Nhập lý do duyệt nếu cần"
                    value={approveNote}
                    disabled={isBusy}
                    onChange={(event) => setApproveNote(event.target.value)}
                  />
                </div>
                <Button
                  type="button"
                  variant="outline"
                  className="w-full"
                  disabled={!canReject || isBusy}
                  onClick={() => setRejecting((value) => !value)}
                >
                  Không duyệt
                </Button>
                {rejecting && (
                  <div className="space-y-2">
                    <Label
                      htmlFor={rejectReasonId}
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      Lý do không duyệt <span aria-hidden="true">*</span>
                    </Label>
                    <Input
                      id={rejectReasonId}
                      type="text"
                      className="h-9 bg-card"
                      placeholder="Nhập lý do để gửi người lập"
                      value={rejectReason}
                      disabled={isBusy}
                      onChange={(event) => setRejectReason(event.target.value)}
                    />
                    <div className="flex flex-wrap gap-2">
                      <Button
                        type="button"
                        variant="destructive"
                        disabled={rejectReason.trim().length === 0 || isBusy}
                        onClick={handleReject}
                      >
                        {busyAction === 'reject'
                          ? 'Đang gửi...'
                          : 'Gửi từ chối'}
                      </Button>
                      <Button
                        type="button"
                        variant="ghost"
                        disabled={isBusy}
                        onClick={() => {
                          setRejecting(false)
                          setRejectReason('')
                        }}
                      >
                        Hủy
                      </Button>
                    </div>
                  </div>
                )}
              </div>
            )}

          {stepActionDenied && (
            <p className="text-xs text-muted-foreground">
              Vai trò hiện tại không thực hiện được bước này. Chọn vai phù hợp ở
              trên để tiếp tục.
            </p>
          )}

          {!isInTransit && proposal.status === 'APPROVED' && (
            <Alert
              role="status"
              className="border-status-success-fg/30 bg-status-success-bg px-3.5 py-2.5 text-status-success-fg"
            >
              <CircleCheck aria-hidden="true" />
              <AlertDescription className="font-semibold text-status-success-fg">
                Đã duyệt — đề xuất chỉ mang tính tư vấn, không tự thực thi.
              </AlertDescription>
            </Alert>
          )}

          {!isInTransit && proposal.status === 'REJECTED' && (
            <Alert
              role="status"
              className="border-status-danger-fg/30 bg-status-danger-bg px-3.5 py-2.5 text-status-danger-fg"
            >
              <CircleAlert aria-hidden="true" />
              <AlertDescription className="font-semibold text-status-danger-fg">
                Không duyệt
                {lastRejectedReason ? ` — Lý do: ${lastRejectedReason}` : ''}
              </AlertDescription>
            </Alert>
          )}

          {proposal.approvals.length > 0 && (
            <div className="space-y-2 border-t border-border pt-3">
              <h4 className="text-xs font-semibold text-muted-foreground">
                Lịch sử quyết định
              </h4>
              <ul className="space-y-1.5">
                {proposal.approvals.map((approval) => (
                  <li
                    key={`${approval.level}-${approval.actor_id}-${approval.created_at}`}
                    className="rounded-lg border border-border bg-muted/40 px-3 py-2 text-xs"
                  >
                    <div className="flex flex-wrap items-baseline justify-between gap-2">
                      <span className="font-semibold text-ink">
                        Cấp {approval.level} · {approval.display_name}
                      </span>
                      <span className="text-muted-foreground tabular-nums">
                        {formatDateTime(approval.created_at)}
                      </span>
                    </div>
                    <p className="mt-0.5 text-muted-foreground">
                      {approvalDecisionLabelVi(approval.decision)}
                    </p>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {error && (
        <Alert
          variant="destructive"
          role="alert"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="text-sm">{error}</AlertDescription>
        </Alert>
      )}
    </div>
  )
}
