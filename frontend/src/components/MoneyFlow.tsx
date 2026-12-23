import { useId, useMemo } from 'react'
import {
  CircleAlert,
  CircleCheck,
  CirclePlus,
  Clock,
  FileText,
  Landmark,
  RotateCcw,
  ShieldCheck,
  ShoppingBag,
  TriangleAlert,
  Truck,
  Wallet,
} from 'lucide-react'
import {
  buildMoneyFlow,
  type DuplicateBranch,
  type GapStatus,
  type MoneyFlowTone,
} from '@/domain/moneyFlow'
import { channelDisplayName } from '@/domain/overviewMetrics'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import type { EvidenceSource, Locale, OrderDetail } from '@/domain/types'
import { ChannelBadge } from '@/components/ui/channel-badge'

export interface MoneyFlowProps {
  order: OrderDetail
  locale?: Locale
}

const SOURCE_LABELS: Record<Locale, Record<EvidenceSource, string>> = {
  vi: {
    OMS: 'Đơn hàng',
    Payment: 'Thanh toán',
    Refund: 'Hoàn tiền',
    COD: 'Thu hộ COD',
    Settlement: 'Quyết toán',
    BankStatement: 'Ngân hàng',
    GL: 'Sổ kế toán',
    Ticket: 'Phiếu hỗ trợ',
  },
  en: {
    OMS: 'Order (OMS)',
    Payment: 'Payment',
    Refund: 'Refund',
    COD: 'COD collection',
    Settlement: 'Settlement',
    BankStatement: 'Bank statement',
    GL: 'General ledger',
    Ticket: 'Support ticket',
  },
}

const COPY = {
  vi: {
    title: 'Đường đi của tiền',
    orderValue: 'Giá trị đơn hàng',
    validPayment: 'Giao dịch hợp lệ',
    duplicatePayment: 'Giao dịch trùng',
    feeLabel: 'Phí',
    netSettlement: 'Tiền quyết toán ròng',
    totalReceivedBank: 'Tổng tiền thực tế về ngân hàng',
    actuallyReceived: 'Thực tế đã nhận',
    leftAfterRefund: 'Còn lại sau khi hoàn',
    noFundsYet: 'Chưa có tiền về',
    batchNote: (total: string) =>
      `Nằm trong đợt chuyển ${total} gồm nhiều đơn`,
    contractualNet: 'Thực nhận theo hợp đồng',
    netDiscrepancy: 'Sai lệch đối soát ròng',
    added: 'Khoản cộng thêm trong bảng quyết toán',
    deductions: 'Phí và các khoản khấu trừ',
    refundedToCustomer: 'Đã hoàn cho khách',
    codCollected: 'Đơn vị vận chuyển đã thu hộ',
    chargebackDebit: 'Ghi nợ tranh chấp thẻ (chargeback)',
    cashDrawerShort: 'Quỹ cuối ca thiếu',
    refundTitle: 'Đề xuất hoàn lại khách',
    refundSub: 'Số tiền gộp · Chưa thực hiện',
    twoApproversNote:
      'Cần 2 người phê duyệt (hoặc xác nhận 2 bước với hộ kinh doanh) trước khi thực hiện.',
    supportingRecords: 'Xem bản ghi làm căn cứ',
    expectedDate: (date: string) => `Dự kiến về ngày ${date}`,
    refundBooksOnly: 'Đã hoàn khách, chỉ cần chỉnh sổ',
    gapStatus: {
      in_transit: 'Tiền đang về, chưa phải mất',
      overpaid: 'Thu thừa của khách',
      underpaid: 'Chưa nhận đủ',
      unmatched: 'Chưa gắn được tiền vào đơn này',
      books_only: 'Tiền đủ, chỉ cần chỉnh sổ',
      balanced: 'Không lệch tiền',
    } satisfies Record<GapStatus, string>,
  },
  en: {
    title: 'Where the money went',
    orderValue: 'Order value',
    validPayment: 'Valid payment',
    duplicatePayment: 'Duplicate payment',
    feeLabel: 'Fee',
    netSettlement: 'Net settlement',
    totalReceivedBank: 'Total actually received at bank',
    actuallyReceived: 'Actually received',
    leftAfterRefund: 'Left after the refund',
    noFundsYet: 'No funds received yet',
    batchNote: (total: string) =>
      `Part of a ${total} multi-order batch payout`,
    contractualNet: 'Contractual net payout',
    netDiscrepancy: 'Net reconciliation gap',
    added: 'Added in the settlement statement',
    deductions: 'Fees and deductions',
    refundedToCustomer: 'Refunded to customer',
    codCollected: 'Collected by carrier (COD)',
    chargebackDebit: 'Card chargeback debit',
    cashDrawerShort: 'Cash drawer short',
    refundTitle: 'Suggested customer refund',
    refundSub: 'Gross amount · Not yet executed',
    twoApproversNote:
      'Requires two approvers (or 2-step confirmation for household businesses) before execution.',
    supportingRecords: 'View supporting records',
    expectedDate: (date: string) => `Expected on ${date}`,
    refundBooksOnly: 'Customer refunded, only the books need adjusting',
    gapStatus: {
      in_transit: 'Funds in transit, not a loss',
      overpaid: 'Customer overpaid',
      underpaid: 'Not fully received',
      unmatched: 'No payment matched to this order yet',
      books_only: 'Cash matched, ledger adjustment only',
      balanced: 'No cash discrepancy',
    } satisfies Record<GapStatus, string>,
  },
} as const

function pillClasses(tone: MoneyFlowTone, rootCauseCode: string): string {
  if (rootCauseCode === 'NONE') {
    return 'bg-status-success-bg text-status-success-fg'
  }
  switch (tone) {
    case 'danger':
      return 'bg-status-danger-bg text-status-danger-fg'
    case 'warning':
      return 'bg-status-warning-bg text-status-warning-fg'
    case 'info':
      return 'bg-status-info-bg text-status-info-fg'
    case 'neutral':
      return 'bg-surface-subtle text-ink-secondary'
  }
}

function gapBoxClasses(tone: MoneyFlowTone): string {
  switch (tone) {
    case 'danger':
      return 'border-status-danger-fg/30 bg-status-danger-bg/80 text-status-danger-fg'
    case 'warning':
      return 'border-status-warning-fg/30 bg-status-warning-bg/80 text-status-warning-fg'
    case 'info':
      return 'border-status-info-fg/30 bg-status-info-bg/80 text-status-info-fg'
    case 'neutral':
      return 'border-surface-border bg-surface-subtle text-ink'
  }
}

function ToneIcon({
  tone,
  className = 'size-4 shrink-0',
}: {
  tone: MoneyFlowTone
  className?: string
}) {
  switch (tone) {
    case 'danger':
      return <CircleAlert className={className} aria-hidden="true" />
    case 'warning':
      return <TriangleAlert className={className} aria-hidden="true" />
    case 'info':
      return <Clock className={className} aria-hidden="true" />
    case 'neutral':
      return <CircleCheck className={className} aria-hidden="true" />
  }
}

function VerticalConnector() {
  return (
    <div
      aria-hidden="true"
      className="mx-auto flex flex-col items-center py-0.5"
    >
      <div className="h-4 w-px bg-surface-border" />
    </div>
  )
}

function SplitConnector({ branchCount }: { branchCount: number }) {
  if (branchCount !== 2) {
    return <VerticalConnector />
  }
  return (
    <>
      <div aria-hidden="true" className="mx-auto flex flex-col items-center py-0.5 @md:hidden">
        <div className="h-4 w-px bg-surface-border" />
      </div>
      <div
        aria-hidden="true"
        className="hidden @md:flex @md:flex-col @md:items-center"
      >
        <div className="h-3.5 w-px bg-surface-border" />
        <div className="h-3.5 w-1/2 rounded-t-md border-x border-t border-surface-border" />
      </div>
    </>
  )
}

function JoinConnector({ branchCount }: { branchCount: number }) {
  if (branchCount !== 2) {
    return <VerticalConnector />
  }
  return (
    <>
      <div aria-hidden="true" className="mx-auto flex flex-col items-center py-0.5 @md:hidden">
        <div className="h-4 w-px bg-surface-border" />
      </div>
      <div
        aria-hidden="true"
        className="hidden @md:flex @md:flex-col @md:items-center"
      >
        <div className="h-3.5 w-1/2 rounded-b-md border-x border-b border-surface-border" />
        <div className="h-3.5 w-px bg-surface-border" />
      </div>
    </>
  )
}

function BranchCard({
  branch,
  locale,
}: {
  branch: DuplicateBranch
  locale: Locale
}) {
  const c = COPY[locale]
  const isDup = branch.isDuplicate

  return (
    <div
      className={`min-w-0 rounded-xl border p-3.5 ${
        isDup
          ? 'border-status-danger-fg/30 bg-status-danger-bg/75'
          : 'border-status-success-fg/25 bg-status-success-bg/65'
      }`}
    >
      <div className="flex items-start justify-between gap-2">
        <div className="flex min-w-0 items-center gap-1.5">
          {isDup ? (
            <CircleAlert
              className="size-4 shrink-0 text-status-danger-fg"
              aria-hidden="true"
            />
          ) : (
            <CircleCheck
              className="size-4 shrink-0 text-status-success-fg"
              aria-hidden="true"
            />
          )}
          <span
            className={`text-xs font-semibold ${
              isDup ? 'text-status-danger-fg' : 'text-status-success-fg'
            }`}
          >
            {isDup ? c.duplicatePayment : c.validPayment}
          </span>
        </div>
        <span
          className={`shrink-0 text-sm font-bold tabular-nums ${
            isDup ? 'text-status-danger-fg' : 'text-ink'
          }`}
        >
          {formatVnd(branch.grossVnd)}
        </span>
      </div>

      <p className="mt-1 font-mono text-xs break-all text-ink-muted tabular-nums">
        {branch.recordId}
      </p>

      {branch.feeVnd !== null && branch.netVnd !== null && (
        <dl
          className={`mt-2.5 space-y-1 border-t pt-2 text-xs ${
            isDup
              ? 'border-status-danger-fg/15'
              : 'border-status-success-fg/15'
          }`}
        >
          <div className="flex items-baseline justify-between gap-2">
            <dt className="text-ink-secondary">{c.feeLabel}</dt>
            <dd className="font-medium text-ink-secondary tabular-nums">
              {formatVnd(branch.feeVnd)}
            </dd>
          </div>
          <div className="flex items-baseline justify-between gap-2">
            <dt className="font-medium text-ink">{c.netSettlement}</dt>
            <dd
              className={`font-semibold tabular-nums ${
                isDup ? 'text-status-danger-fg' : 'text-ink'
              }`}
            >
              {formatVnd(branch.netVnd)}
            </dd>
          </div>
        </dl>
      )}
    </div>
  )
}

export function MoneyFlow({ order, locale = 'vi' }: MoneyFlowProps) {
  const headingId = useId()
  const flow = useMemo(() => buildMoneyFlow(order), [order])
  const c = COPY[locale]
  const sourceLabels = SOURCE_LABELS[locale]

  const gapStatusText =
    flow.gap.status === 'books_only' &&
    flow.rootCauseCode === 'REFUND_NOT_SYNCED'
      ? c.refundBooksOnly
      : c.gapStatus[flow.gap.status]

  const receivedBoxToneClass = flow.receivedIsNoneYet
    ? flow.gap.status === 'in_transit'
      ? 'border-status-info-fg/25 bg-status-info-bg/70'
      : 'border-status-warning-fg/25 bg-status-warning-bg/70'
    : flow.receivedVnd !== null && flow.receivedVnd < 0
      ? 'border-status-danger-fg/25 bg-status-danger-bg/70'
      : 'border-status-success-fg/25 bg-status-success-bg/65'

  const receivedIconToneClass = flow.receivedIsNoneYet
    ? flow.gap.status === 'in_transit'
      ? 'text-status-info-fg'
      : 'text-status-warning-fg'
    : flow.receivedVnd !== null && flow.receivedVnd < 0
      ? 'text-status-danger-fg'
      : 'text-status-success-fg'

  return (
    <section
      aria-labelledby={headingId}
      className="@container mx-auto w-full max-w-[40rem] rounded-2xl border border-surface-border bg-card p-4 shadow-xs animate-in fade-in slide-in-from-bottom-2 duration-300 motion-reduce:animate-none sm:p-5"
    >
      {/* Header */}
      <header className="flex flex-wrap items-start justify-between gap-2.5 border-b border-surface-border-subtle pb-3.5">
        <div className="min-w-0">
          <h4 id={headingId} className="text-sm font-semibold text-ink sm:text-base">
            {c.title}
          </h4>
          <p className="mt-1 flex flex-wrap items-center gap-1.5 text-xs text-ink-muted tabular-nums">
            <span className="font-mono font-medium text-ink-secondary">
              {flow.orderId}
            </span>
            <span aria-hidden="true">·</span>
            <span className="inline-flex items-center gap-1 text-ink-secondary">
              <ChannelBadge channelCode={flow.channelCode} />
              <span>{channelDisplayName(flow.channelCode)}</span>
            </span>
            {flow.orderDateVn && (
              <>
                <span aria-hidden="true">·</span>
                <span>{flow.orderDateVn}</span>
              </>
            )}
          </p>
        </div>

        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${pillClasses(
            flow.gap.tone,
            flow.rootCauseCode,
          )}`}
        >
          <ToneIcon tone={flow.gap.tone} className="size-3.5 shrink-0" />
          <span>{rootCauseName(flow.rootCauseCode, locale)}</span>
        </span>
      </header>

      {/* Flow diagram */}
      <div className="mt-4">
        {/* Step 1: Order value */}
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-surface-border bg-surface-subtle p-3.5">
          <div className="flex items-center gap-2 text-ink-secondary">
            <ShoppingBag className="size-4 shrink-0 text-brand" aria-hidden="true" />
            <span className="text-sm font-medium text-ink">{c.orderValue}</span>
          </div>
          <span className="text-base font-bold text-ink tabular-nums sm:text-lg">
            {formatVnd(flow.orderValueVnd)}
          </span>
        </div>

        {flow.layout === 'duplicate_branch' ? (
          <>
            <SplitConnector branchCount={flow.branches.length} />

            <div className="grid grid-cols-1 gap-3 @md:grid-cols-2">
              {flow.branches.map((branch, index) => (
                <BranchCard
                  key={`${branch.recordId}-${index}`}
                  branch={branch}
                  locale={locale}
                />
              ))}
            </div>

            {flow.receivedVnd !== null && (
              <>
                <JoinConnector branchCount={flow.branches.length} />

                <div className={`rounded-xl border p-3.5 ${receivedBoxToneClass}`}>
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Landmark
                        className={`size-4 shrink-0 ${receivedIconToneClass}`}
                        aria-hidden="true"
                      />
                      <span className="text-sm font-semibold text-ink">
                        {c.totalReceivedBank}
                      </span>
                    </div>
                    <span className="text-base font-bold text-ink tabular-nums sm:text-lg">
                      {formatVnd(flow.receivedVnd)}
                    </span>
                  </div>
                  {flow.receivedRecordIds.length > 0 && (
                    <p className="mt-1 font-mono text-xs break-all text-ink-muted tabular-nums">
                      {flow.receivedRecordIds.join(' · ')}
                    </p>
                  )}
                  {flow.batchNoteTotalVnd !== null && (
                    <p className="mt-1.5 text-xs text-ink-secondary tabular-nums">
                      {c.batchNote(formatVnd(flow.batchNoteTotalVnd))}
                    </p>
                  )}
                </div>
              </>
            )}

            <VerticalConnector />

            {/* Contractual net vs net discrepancy */}
            <div
              className={`grid grid-cols-1 gap-3 ${
                flow.contractualNetVnd !== null ? '@sm:grid-cols-2' : ''
              }`}
            >
              {flow.contractualNetVnd !== null && (
                <div className="rounded-xl border border-surface-border bg-surface-subtle p-3.5">
                  <div className="flex items-center gap-1.5 text-xs font-medium text-ink-secondary">
                    <FileText className="size-3.5 shrink-0 text-ink-muted" aria-hidden="true" />
                    <span>{c.contractualNet}</span>
                  </div>
                  <p className="mt-1.5 text-base font-bold text-ink tabular-nums">
                    {formatVnd(flow.contractualNetVnd)}
                  </p>
                </div>
              )}

              <div
                className={`rounded-xl border p-3.5 ${gapBoxClasses(flow.gap.tone)}`}
              >
                <div className="flex items-center gap-1.5 text-xs font-semibold">
                  <ToneIcon tone={flow.gap.tone} className="size-3.5 shrink-0" />
                  <span>{c.netDiscrepancy}</span>
                </div>
                {flow.gap.status !== 'in_transit' &&
                  flow.gap.status !== 'unmatched' && (
                    <p className="mt-1.5 text-base font-bold tabular-nums">
                      {formatVnd(flow.gap.amountVnd)}
                    </p>
                  )}
                <p className="mt-0.5 text-xs">{gapStatusText}</p>
              </div>
            </div>
          </>
        ) : (
          <>
            {/* COD carrier step */}
            {flow.codStep !== null && (
              <>
                <VerticalConnector />
                <div className="rounded-xl border border-surface-border bg-surface-subtle p-3.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Truck
                        className="size-4 shrink-0 text-brand"
                        aria-hidden="true"
                      />
                      <span className="text-sm font-medium text-ink">
                        {c.codCollected}
                      </span>
                    </div>
                    <span className="text-base font-bold text-ink tabular-nums">
                      {formatVnd(flow.codStep.amountVnd)}
                    </span>
                  </div>
                  {flow.codStep.recordIds.length > 0 && (
                    <p className="mt-1 font-mono text-xs break-all text-ink-muted tabular-nums">
                      {flow.codStep.recordIds.join(' · ')}
                    </p>
                  )}
                </div>
              </>
            )}

            {flow.addedVnd > 0 && (
              <>
                <VerticalConnector />
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-surface-border bg-surface-subtle p-3.5">
                  <div className="flex items-center gap-2">
                    <CirclePlus
                      className="size-4 shrink-0 text-ink-secondary"
                      aria-hidden="true"
                    />
                    <span className="text-sm font-medium text-ink">
                      {c.added}
                    </span>
                  </div>
                  <span className="text-base font-semibold text-ink-secondary tabular-nums">
                    +{formatVnd(flow.addedVnd)}
                  </span>
                </div>
              </>
            )}

            {/* Deductions (hidden when 0) */}
            {flow.deductionsVnd !== 0 && (
              <>
                <VerticalConnector />
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-surface-border bg-surface-subtle p-3.5">
                  <div className="flex items-center gap-2">
                    <FileText
                      className="size-4 shrink-0 text-ink-secondary"
                      aria-hidden="true"
                    />
                    <span className="text-sm font-medium text-ink">
                      {c.deductions}
                    </span>
                  </div>
                  <span className="text-base font-semibold text-ink-secondary tabular-nums">
                    {formatVnd(flow.deductionsVnd)}
                  </span>
                </div>
              </>
            )}

            {/* Refunded to customer step */}
            {flow.refundedStep !== null && (
              <>
                <VerticalConnector />
                <div className="rounded-xl border border-surface-border bg-surface-subtle p-3.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <RotateCcw
                        className="size-4 shrink-0 text-ink-secondary"
                        aria-hidden="true"
                      />
                      <span className="text-sm font-medium text-ink">
                        {c.refundedToCustomer}
                      </span>
                    </div>
                    <span className="text-base font-semibold text-ink tabular-nums">
                      {formatVnd(flow.refundedStep.amountVnd)}
                    </span>
                  </div>
                  {flow.refundedStep.recordIds.length > 0 && (
                    <p className="mt-1 font-mono text-xs break-all text-ink-muted tabular-nums">
                      {flow.refundedStep.recordIds.join(' · ')}
                    </p>
                  )}
                </div>
              </>
            )}

            {/* Chargeback debit box */}
            {flow.chargebackStep !== null && (
              <>
                <VerticalConnector />
                <div className="rounded-xl border border-status-danger-fg/30 bg-status-danger-bg/80 p-3.5 text-status-danger-fg">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <CircleAlert className="size-4 shrink-0" aria-hidden="true" />
                      <span className="text-sm font-semibold">
                        {c.chargebackDebit}
                      </span>
                    </div>
                    <span className="text-base font-bold tabular-nums">
                      {formatVnd(flow.chargebackStep.amountVnd)}
                    </span>
                  </div>
                  {flow.chargebackStep.recordIds.length > 0 && (
                    <p className="mt-1 font-mono text-xs break-all text-status-danger-fg tabular-nums">
                      {flow.chargebackStep.recordIds.join(' · ')}
                    </p>
                  )}
                </div>
              </>
            )}

            {/* Cash drawer short step */}
            {flow.cashDrawerStep !== null && (
              <>
                <VerticalConnector />
                <div className="rounded-xl border border-status-warning-fg/30 bg-status-warning-bg/80 p-3.5 text-status-warning-fg">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <TriangleAlert className="size-4 shrink-0" aria-hidden="true" />
                      <span className="text-sm font-semibold">
                        {c.cashDrawerShort}
                      </span>
                    </div>
                    <span className="text-base font-bold tabular-nums">
                      {formatVnd(flow.cashDrawerStep.amountVnd)}
                    </span>
                  </div>
                  {flow.cashDrawerStep.recordIds.length > 0 && (
                    <p className="mt-1 font-mono text-xs break-all text-status-warning-fg tabular-nums">
                      {flow.cashDrawerStep.recordIds.join(' · ')}
                    </p>
                  )}
                </div>
              </>
            )}

            {/* Should receive vs Actually received */}
            {(flow.contractualNetVnd !== null || flow.receivedVnd !== null) && (
              <>
                <VerticalConnector />
                <div
                  className={`grid grid-cols-1 gap-3 ${
                    flow.contractualNetVnd !== null && flow.receivedVnd !== null
                      ? '@sm:grid-cols-2'
                      : ''
                  }`}
                >
                  {flow.contractualNetVnd !== null && (
                    <div className="rounded-xl border border-surface-border bg-surface-subtle p-3.5">
                      <div className="flex items-center gap-1.5 text-xs font-medium text-ink-secondary">
                        <FileText
                          className="size-3.5 shrink-0 text-ink-muted"
                          aria-hidden="true"
                        />
                        <span>{c.contractualNet}</span>
                      </div>
                      <p className="mt-1.5 text-base font-bold text-ink tabular-nums">
                        {formatVnd(flow.contractualNetVnd)}
                      </p>
                    </div>
                  )}

                  {flow.receivedVnd !== null && (
                    <div
                      className={`rounded-xl border p-3.5 ${receivedBoxToneClass}`}
                    >
                      <div className="flex items-center gap-1.5 text-xs font-semibold text-ink">
                        <Landmark
                          className={`size-3.5 shrink-0 ${receivedIconToneClass}`}
                          aria-hidden="true"
                        />
                        <span>
                          {flow.rootCauseCode === 'REFUND_NOT_SYNCED'
                            ? c.leftAfterRefund
                            : c.actuallyReceived}
                        </span>
                      </div>
                      <p className="mt-1.5 text-base font-bold text-ink tabular-nums">
                        {formatVnd(flow.receivedVnd)}
                      </p>
                      {flow.receivedIsNoneYet && (
                        <p className="mt-0.5 text-xs text-ink-secondary">
                          {c.noFundsYet}
                        </p>
                      )}
                      {flow.receivedRecordIds.length > 0 && (
                        <p className="mt-1 font-mono text-xs break-all text-ink-muted tabular-nums">
                          {flow.receivedRecordIds.join(' · ')}
                        </p>
                      )}
                      {flow.batchNoteTotalVnd !== null && (
                        <p className="mt-1 text-xs text-ink-secondary tabular-nums">
                          {c.batchNote(formatVnd(flow.batchNoteTotalVnd))}
                        </p>
                      )}
                    </div>
                  )}
                </div>
              </>
            )}

            {/* Gap box */}
            <VerticalConnector />
            <div
              className={`rounded-xl border p-3.5 ${gapBoxClasses(flow.gap.tone)}`}
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <ToneIcon tone={flow.gap.tone} />
                  <div>
                    <p className="text-sm font-semibold">{gapStatusText}</p>
                    {flow.gap.status === 'in_transit' ? (
                      flow.gap.expectedPayoutDateVn && (
                        <p className="text-xs tabular-nums">
                          {c.expectedDate(flow.gap.expectedPayoutDateVn)}
                        </p>
                      )
                    ) : flow.gap.status !== 'unmatched' ? (
                      <p className="text-xs">{c.netDiscrepancy}</p>
                    ) : null}
                  </div>
                </div>
                {flow.gap.status !== 'in_transit' &&
                  flow.gap.status !== 'unmatched' && (
                    <span className="text-base font-bold tabular-nums sm:text-lg">
                      {formatVnd(flow.gap.amountVnd)}
                    </span>
                  )}
              </div>
            </div>
          </>
        )}

        {/* Red refund suggestion band (DUPLICATE_CAPTURE & CANCEL_NOT_REFUNDED only) */}
        {flow.refundSuggestionVnd !== null && (
          <div className="mt-3.5 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-status-danger-fg/35 bg-status-danger-bg p-3.5 text-status-danger-fg">
            <div className="flex items-start gap-2">
              <Wallet className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
              <div>
                <p className="text-sm font-semibold">{c.refundTitle}</p>
                <p className="text-xs">{c.refundSub}</p>
              </div>
            </div>
            <span className="text-base font-bold tabular-nums sm:text-lg">
              {formatVnd(flow.refundSuggestionVnd)}
            </span>
          </div>
        )}

        {/* Two approvers note when approval_level === 2 */}
        {flow.requiresTwoApprovers && (
          <p className="mt-3 flex items-start gap-2 rounded-lg bg-surface-subtle px-3 py-2 text-xs text-ink-secondary">
            <ShieldCheck
              className="mt-0.5 size-3.5 shrink-0 text-brand"
              aria-hidden="true"
            />
            <span>{c.twoApproversNote}</span>
          </p>
        )}

        {/* Supporting evidence records */}
        {flow.evidenceRecords.length > 0 && (
          <details className="mt-3 rounded-xl border border-surface-border bg-surface-subtle/60 px-3.5 py-2.5 text-xs">
            <summary className="cursor-pointer font-medium text-ink-secondary hover:text-ink">
              {c.supportingRecords} ({flow.evidenceRecords.length})
            </summary>
            <ul className="mt-2.5 space-y-2 border-t border-surface-border-subtle pt-2.5">
              {flow.evidenceRecords.map((record, index) => (
                <li
                  key={`${record.source}-${record.recordId}-${record.kind}-${index}`}
                  className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-0.5"
                >
                  <div className="min-w-0">
                    <span className="font-semibold text-ink">
                      {sourceLabels[record.source] ?? record.source}
                    </span>{' '}
                    <span className="font-mono break-all text-ink-muted tabular-nums">
                      {record.recordId}
                    </span>
                    {!record.isLiveSummary && record.summary.trim() !== '' && (
                      <p className="text-ink-secondary">{record.summary}</p>
                    )}
                  </div>
                  {record.amountVnd !== null && (
                    <span className="shrink-0 font-semibold text-ink tabular-nums">
                      {formatVnd(record.amountVnd)}
                    </span>
                  )}
                </li>
              ))}
            </ul>
          </details>
        )}
      </div>
    </section>
  )
}
