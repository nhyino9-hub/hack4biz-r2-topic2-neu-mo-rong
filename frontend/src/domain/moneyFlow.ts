import type { EvidenceSource, OrderDetail, OrderEvidence } from './types.ts'

export type EvidenceKind =
  | 'order'
  | 'payment'
  | 'refund'
  | 'cod'
  | 'settlement_line'
  | 'settlement'
  | 'bank_credit'
  | 'bank_debit'
  | 'cash_drawer'
  | 'ticket'
  | 'gl'
  | 'ar'
  | 'unknown'

export interface ParsedEvidenceRecord {
  source: EvidenceSource
  recordId: string
  kind: EvidenceKind
  amountVnd: number | null
  summary: string
  isLiveSummary: boolean
}

export interface DuplicateBranch {
  recordId: string
  isDuplicate: boolean
  grossVnd: number
  feeVnd: number | null
  netVnd: number | null
}

export type MoneyFlowTone = 'danger' | 'warning' | 'info' | 'neutral'

export type GapStatus =
  | 'in_transit'
  | 'overpaid'
  | 'underpaid'
  | 'unmatched'
  | 'books_only'
  | 'balanced'

export interface MoneyFlowGap {
  amountVnd: number
  tone: MoneyFlowTone
  status: GapStatus
  expectedPayoutDateVn: string | null
}

export interface CodStep {
  amountVnd: number
  recordIds: string[]
}

export interface RefundedStep {
  amountVnd: number
  recordIds: string[]
}

export interface ChargebackStep {
  amountVnd: number
  recordIds: string[]
}

export interface CashDrawerStep {
  amountVnd: number
  recordIds: string[]
}

export interface MoneyFlowModel {
  orderId: string
  channelCode: string
  orderDateVn: string | null
  rootCauseCode: string
  layout: 'duplicate_branch' | 'vertical'
  orderValueVnd: number
  codStep: CodStep | null
  /** Paid on top of the order value (platform subsidy, buyer shipping); 0 when none. */
  addedVnd: number
  deductionsVnd: number
  refundedStep: RefundedStep | null
  chargebackStep: ChargebackStep | null
  cashDrawerStep: CashDrawerStep | null
  branches: DuplicateBranch[]
  receivedVnd: number | null
  receivedIsNoneYet: boolean
  receivedRecordIds: string[]
  batchNoteTotalVnd: number | null
  contractualNetVnd: number | null
  gap: MoneyFlowGap
  refundSuggestionVnd: number | null
  requiresTwoApprovers: boolean
  evidenceRecords: ParsedEvidenceRecord[]
}

const LIVE_SUMMARY_WITH_AMOUNT_RE =
  /^(order|payment|refund|cod|settlement_line|settlement|bank_credit|bank_debit|gl|ar|cash_drawer|ticket)\s*·\s*(-?(?:\d{1,3}(?:,\d{3})+|\d+))\s*VND$/

const LIVE_SUMMARY_KIND_ONLY_RE =
  /^(order|payment|refund|cod|settlement_line|settlement|bank_credit|bank_debit|gl|ar|cash_drawer|ticket)$/

const ZERO_RECEIVED_CAUSES: ReadonlySet<string> = new Set([
  'SETTLEMENT_LATE',
  'COD_NOT_REMITTED',
  'PROVIDER_HOLD',
  'FALSE_PAYMENT_SUCCESS',
  'IN_TRANSIT',
])

const CASH_CAUSES: ReadonlySet<string> = new Set(['CASH_DRAWER_SHORT'])

function formatDateVn(iso: string | null | undefined): string | null {
  if (!iso) return null
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso.trim())
  if (!match) return null
  const year = Number(match[1])
  const month = Number(match[2])
  const day = Number(match[3])
  const utcDate = new Date(Date.UTC(year, month - 1, day))
  if (
    utcDate.getUTCFullYear() !== year ||
    utcDate.getUTCMonth() !== month - 1 ||
    utcDate.getUTCDate() !== day
  ) {
    return null
  }
  return `${match[3]}/${match[2]}/${match[1]}`
}

function safeIntegerAmount(value: number | undefined): number | null {
  if (typeof value !== 'number' || !Number.isSafeInteger(value)) {
    return null
  }
  return value
}

function kindFromSource(
  source: EvidenceSource,
  amountVnd: number | null,
): EvidenceKind {
  switch (source) {
    case 'OMS':
      return 'order'
    case 'Payment':
      return 'payment'
    case 'Refund':
      return 'refund'
    case 'COD':
      return 'cod'
    case 'Settlement':
      return 'settlement'
    case 'BankStatement':
      return amountVnd !== null && amountVnd < 0 ? 'bank_debit' : 'bank_credit'
    case 'GL':
      return 'gl'
    case 'Ticket':
      return 'ticket'
    default:
      return 'unknown'
  }
}

export function parseEvidenceItem(item: OrderEvidence): ParsedEvidenceRecord {
  const trimmed = item.summary.trim()
  const liveMatch = LIVE_SUMMARY_WITH_AMOUNT_RE.exec(trimmed)
  if (liveMatch) {
    const parsedInt = Number.parseInt(liveMatch[2].replace(/,/g, ''), 10)
    const amountVnd = Number.isSafeInteger(parsedInt) ? parsedInt : null
    return {
      source: item.source,
      recordId: item.record_id,
      kind: liveMatch[1] as EvidenceKind,
      amountVnd,
      summary: item.summary,
      isLiveSummary: amountVnd !== null,
    }
  }

  const fallbackAmount = safeIntegerAmount(item.amount_vnd)
  const kindOnlyMatch = LIVE_SUMMARY_KIND_ONLY_RE.exec(trimmed)
  if (kindOnlyMatch) {
    return {
      source: item.source,
      recordId: item.record_id,
      kind: kindOnlyMatch[1] as EvidenceKind,
      amountVnd: fallbackAmount,
      summary: item.summary,
      isLiveSummary: false,
    }
  }

  return {
    source: item.source,
    recordId: item.record_id,
    kind: kindFromSource(item.source, fallbackAmount),
    amountVnd: fallbackAmount,
    summary: item.summary,
    isLiveSummary: false,
  }
}

function isGlRecord(record: ParsedEvidenceRecord): boolean {
  return (
    record.source === 'GL' || record.kind === 'gl' || record.kind === 'ar'
  )
}

function uniqueStrings(values: readonly string[]): string[] {
  return [...new Set(values)]
}

function sumAllAmounts(records: readonly ParsedEvidenceRecord[]): number | null {
  if (records.length === 0) return null
  let total = 0
  for (const record of records) {
    if (record.amountVnd === null) return null
    total += record.amountVnd
  }
  return total
}

export function buildMoneyFlow(order: OrderDetail): MoneyFlowModel {
  const parsed = order.evidence.map(parseEvidenceItem)
  const evidenceRecords = parsed.filter((record) => !isGlRecord(record))

  const settlementLineRecords = evidenceRecords.filter(
    (record) => record.kind === 'settlement_line',
  )
  const linesSum = sumAllAmounts(settlementLineRecords)
  const hasCompleteLines = linesSum !== null
  const lineAmounts = hasCompleteLines
    ? settlementLineRecords.map((record) => record.amountVnd as number)
    : []

  const settlementRecords = evidenceRecords.filter(
    (record) => record.kind === 'settlement',
  )

  const bankCreditRecords = evidenceRecords.filter(
    (record) => record.kind === 'bank_credit',
  )
  const bankCreditTotal = sumAllAmounts(bankCreditRecords)

  const bankDebitRecords = evidenceRecords.filter(
    (record) => record.kind === 'bank_debit',
  )
  const bankDebitTotal = sumAllAmounts(bankDebitRecords)
  const hasUnknownBankDebit =
    bankDebitRecords.length > 0 && bankDebitTotal === null

  let receivedVnd: number | null = null
  let receivedIsNoneYet = false

  if (hasUnknownBankDebit) {
    receivedVnd = null
  } else if (hasCompleteLines) {
    receivedVnd = linesSum + (bankDebitTotal ?? 0)
  } else if (
    settlementLineRecords.length === 0 &&
    bankCreditTotal !== null
  ) {
    receivedVnd = bankCreditTotal + (bankDebitTotal ?? 0)
  } else if (
    settlementLineRecords.length === 0 &&
    bankCreditRecords.length === 0 &&
    bankDebitTotal !== null
  ) {
    receivedVnd = bankDebitTotal
  } else if (
    settlementLineRecords.length === 0 &&
    bankCreditRecords.length === 0 &&
    bankDebitRecords.length === 0 &&
    ZERO_RECEIVED_CAUSES.has(order.root_cause_code)
  ) {
    receivedVnd = 0
    receivedIsNoneYet = true
  }

  let batchNoteTotalVnd: number | null = null
  if (hasCompleteLines) {
    if (settlementRecords.length === 1) {
      const singleSettlement = settlementRecords[0].amountVnd
      if (singleSettlement !== null && singleSettlement !== linesSum) {
        batchNoteTotalVnd = singleSettlement
      }
    } else if (
      settlementRecords.length === 0 &&
      bankCreditRecords.length === 1
    ) {
      const singleBankCredit = bankCreditRecords[0].amountVnd
      if (singleBankCredit !== null && singleBankCredit !== linesSum) {
        batchNoteTotalVnd = singleBankCredit
      }
    }
  }

  const receivedRecordIds = uniqueStrings([
    ...bankCreditRecords
      .filter((record) => record.amountVnd !== null)
      .map((record) => record.recordId),
    ...settlementRecords
      .filter((record) => record.amountVnd !== null)
      .map((record) => record.recordId),
  ])

  const refundRecords = evidenceRecords.filter(
    (record) =>
      record.kind === 'refund' &&
      record.amountVnd !== null &&
      record.amountVnd !== 0,
  )

  const matchedRefundLineIndices = new Set<number>()
  if (hasCompleteLines && refundRecords.length > 0) {
    for (const refund of refundRecords) {
      const targetLineAmount = -Math.abs(refund.amountVnd as number)
      const matchedIndex = settlementLineRecords.findIndex(
        (line, index) =>
          !matchedRefundLineIndices.has(index) &&
          line.amountVnd === targetLineAmount,
      )
      if (matchedIndex !== -1) {
        matchedRefundLineIndices.add(matchedIndex)
      }
    }
  }

  const refundedStep: RefundedStep | null =
    refundRecords.length > 0
      ? {
          amountVnd: refundRecords.reduce(
            (sum, record) => sum - Math.abs(record.amountVnd as number),
            0,
          ),
          recordIds: uniqueStrings(
            refundRecords.map((record) => record.recordId),
          ),
        }
      : null

  let deductionsVnd: number
  if (hasCompleteLines) {
    deductionsVnd = lineAmounts
      .filter(
        (amount, index) => amount < 0 && !matchedRefundLineIndices.has(index),
      )
      .reduce((sum, amount) => sum + amount, 0)
  } else {
    const orderFeesSum =
      order.fees.processing_fee_vnd +
      order.fees.commission_vnd +
      order.fees.withholding_vnd +
      order.fees.shipping_merchant_vnd
    deductionsVnd = orderFeesSum > 0 ? -orderFeesSum : 0
  }

  const codRecords = evidenceRecords.filter(
    (record) => record.kind === 'cod' && record.amountVnd !== null,
  )
  const codStep: CodStep | null =
    codRecords.length > 0
      ? {
          amountVnd: codRecords.reduce(
            (sum, record) => sum + (record.amountVnd as number),
            0,
          ),
          recordIds: uniqueStrings(codRecords.map((record) => record.recordId)),
        }
      : null

  const chargebackStep: ChargebackStep | null =
    bankDebitTotal !== null
      ? {
          amountVnd: bankDebitTotal,
          recordIds: uniqueStrings(
            bankDebitRecords.map((record) => record.recordId),
          ),
        }
      : null

  const cashDrawerRecords = evidenceRecords.filter(
    (record) => record.kind === 'cash_drawer' && record.amountVnd !== null,
  )
  const cashDrawerStep: CashDrawerStep | null =
    order.root_cause_code === 'CASH_DRAWER_SHORT' &&
    cashDrawerRecords.length > 0
      ? {
          amountVnd: cashDrawerRecords.reduce(
            (sum, record) => sum + (record.amountVnd as number),
            0,
          ),
          recordIds: uniqueStrings(
            cashDrawerRecords.map((record) => record.recordId),
          ),
        }
      : null

  const paymentRecords = evidenceRecords.filter(
    (record) => record.kind === 'payment',
  )
  const hasPositivePayment = paymentRecords.some(
    (record) => record.amountVnd !== null && record.amountVnd > 0,
  )
  const isDuplicateBranch =
    order.root_cause_code === 'DUPLICATE_CAPTURE' &&
    paymentRecords.length >= 2

  const branches: DuplicateBranch[] = []
  if (isDuplicateBranch) {
    const positiveLines = hasCompleteLines
      ? lineAmounts.filter((amount) => amount > 0)
      : []
    const negativeLines = hasCompleteLines
      ? lineAmounts.filter((amount) => amount < 0)
      : []
    const canPairGross = positiveLines.length === paymentRecords.length
    const canPairFees = negativeLines.length === paymentRecords.length

    paymentRecords.forEach((payment, index) => {
      const grossVnd = canPairGross
        ? positiveLines[index]
        : order.customer_payable_vnd
      const feeVnd = canPairFees ? negativeLines[index] : null
      const netVnd = feeVnd !== null ? grossVnd + feeVnd : null
      branches.push({
        recordId: payment.recordId,
        isDuplicate: index > 0,
        grossVnd,
        feeVnd,
        netVnd,
      })
    })
  }

  let refundSuggestionVnd: number | null = null
  if (isDuplicateBranch) {
    const duplicatedGross = branches
      .filter((branch) => branch.isDuplicate)
      .reduce((sum, branch) => sum + branch.grossVnd, 0)
    refundSuggestionVnd = duplicatedGross > 0 ? duplicatedGross : null
  } else if (order.root_cause_code === 'CANCEL_NOT_REFUNDED') {
    refundSuggestionVnd =
      order.customer_payable_vnd > 0 ? order.customer_payable_vnd : null
  }

  const isUnmatched =
    order.open_exposure_vnd === 0 &&
    receivedVnd === null &&
    order.root_cause_code !== 'NONE' &&
    order.root_cause_code !== 'IN_TRANSIT' &&
    !CASH_CAUSES.has(order.root_cause_code) &&
    order.root_cause_code !== 'REFUND_NOT_SYNCED' &&
    (order.root_cause_code === 'TRANSFER_UNMATCHED' || !hasPositivePayment)

  const expectedPayoutDateVn = formatDateVn(order.expected_payout_date)
  let gap: MoneyFlowGap
  if (order.root_cause_code === 'IN_TRANSIT') {
    gap = {
      amountVnd: order.open_exposure_vnd,
      tone: 'info',
      status: 'in_transit',
      expectedPayoutDateVn,
    }
  } else if (order.open_exposure_vnd < 0) {
    gap = {
      amountVnd: order.open_exposure_vnd,
      tone: 'danger',
      status: 'overpaid',
      expectedPayoutDateVn,
    }
  } else if (order.open_exposure_vnd > 0) {
    gap = {
      amountVnd: order.open_exposure_vnd,
      tone: 'warning',
      status: 'underpaid',
      expectedPayoutDateVn,
    }
  } else if (isUnmatched) {
    gap = {
      amountVnd: 0,
      tone: 'warning',
      status: 'unmatched',
      expectedPayoutDateVn,
    }
  } else if (order.changes_books) {
    gap = {
      amountVnd: 0,
      tone: 'neutral',
      status: 'books_only',
      expectedPayoutDateVn,
    }
  } else {
    gap = {
      amountVnd: 0,
      tone: 'neutral',
      status: 'balanced',
      expectedPayoutDateVn,
    }
  }

  const addedVnd =
    !isDuplicateBranch && hasCompleteLines
      ? Math.max(
          0,
          lineAmounts
            .filter((amount) => amount > 0)
            .reduce((sum, amount) => sum + amount, 0) -
            order.customer_payable_vnd,
        )
      : 0

  // Cancelled and already-refunded orders no longer entitle the shop to the original contract payout.
  const contractualNetVnd =
    order.root_cause_code !== 'CANCEL_NOT_REFUNDED' &&
    order.root_cause_code !== 'REFUND_NOT_SYNCED' &&
    typeof order.contractual_net_vnd === 'number' &&
    Number.isSafeInteger(order.contractual_net_vnd)
      ? order.contractual_net_vnd
      : null

  return {
    orderId: order.order_id,
    channelCode: order.channel_code,
    orderDateVn: formatDateVn(order.order_time),
    rootCauseCode: order.root_cause_code,
    layout: isDuplicateBranch ? 'duplicate_branch' : 'vertical',
    orderValueVnd: order.customer_payable_vnd,
    codStep,
    addedVnd,
    deductionsVnd,
    refundedStep,
    chargebackStep,
    cashDrawerStep,
    branches,
    receivedVnd,
    receivedIsNoneYet,
    receivedRecordIds,
    batchNoteTotalVnd,
    contractualNetVnd,
    gap,
    refundSuggestionVnd,
    requiresTwoApprovers: order.approval_level === 2,
    evidenceRecords,
  }
}
