import { useEffect, useRef, useState } from 'react'
import { ArrowLeft, CircleAlert, TriangleAlert } from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import { useRevenueRepository } from '@/di/context'
import type {
  ActorRole,
  BusinessType,
  EvidenceSource,
  Locale,
  OrderDetail as OrderDetailData,
} from '@/domain/types'
import { formatIsoDateTimeToVn } from '@/domain/approval'
import { ownerTeamLabel } from '@/domain/ownerTeams'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import { AiBanner } from '../components/AiBanner.tsx'
import { AiAssist } from '../components/AiAssist.tsx'
import { ApprovalForm } from '../components/ApprovalForm.tsx'
import { VpbankSuggestion } from '../components/VpbankSuggestion.tsx'
import { MockNotice } from '@/components/MockNotice'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableFooter,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

const EVIDENCE_SOURCE_LABEL: Record<EvidenceSource, string> = {
  OMS: 'Đơn hàng',
  Payment: 'Thanh toán',
  Refund: 'Hoàn tiền',
  COD: 'Thu hộ COD',
  Settlement: 'Quyết toán',
  BankStatement: 'Ngân hàng',
  GL: 'Sổ kế toán',
  Ticket: 'Phiếu hỗ trợ',
}

const EVIDENCE_SOURCE_LABEL_EN: Record<EvidenceSource, string> = {
  OMS: 'Order (OMS)',
  Payment: 'Payment',
  Refund: 'Refund',
  COD: 'COD collection',
  Settlement: 'Settlement',
  BankStatement: 'Bank statement',
  GL: 'General ledger',
  Ticket: 'Support ticket',
}

function evidenceSourceLabel(source: EvidenceSource, locale: Locale): string {
  return locale === 'en'
    ? (EVIDENCE_SOURCE_LABEL_EN[source] ?? source)
    : (EVIDENCE_SOURCE_LABEL[source] ?? source)
}

const LOAD_ERROR_FALLBACK = 'Không thể tải chi tiết đơn hàng.'

const COPY = {
  vi: {
    loadError: LOAD_ERROR_FALLBACK,
    back: 'Quay lại',
    loading: (orderId: string) => `Đang tải chi tiết đơn hàng ${orderId}...`,
    notFoundLive: (orderId: string) =>
      `Không tìm thấy dữ liệu đơn hàng ${orderId}.`,
    notFoundMock: (orderId: string) =>
      `Chưa có dữ liệu mock cho đơn hàng ${orderId}.`,
    retry: 'Thử lại',
    srOrderSuffix: (orderId: string) => ` — đơn ${orderId}`,
    inTransitSubtitle: 'Tiền đang về trong hạn quyết toán — chưa cần hành động',
    overpaidSubtitle: 'Shop đang giữ thừa tiền của khách',
    unreceivedSubtitle: 'Shop chưa nhận được',
    zeroExposureSubtitle: 'Không lệch tiền (điều chỉnh sổ / kiểm tra)',
    moneyFlowTitle: 'Đường đi của tiền',
    emptyEvidence: 'Chưa có bản ghi bằng chứng cho đơn hàng này.',
    mismatchBadge: 'Lệch',
    contractualNetLabel: 'Thực nhận theo hợp đồng',
    notDetermined: 'Chưa xác định',
    colLineItem: 'Khoản mục',
    colAmount: 'Số tiền (VND)',
    rowGmv: 'GMV đơn hàng',
    rowSellerBasis: 'Cơ sở tính phí người bán',
    rowCustomerPayable: 'Khách hàng phải trả',
    rowProcessingFee: 'Phí xử lý thanh toán',
    rowCommission: 'Phí hoa hồng sàn',
    rowWithholding: 'Thuế khấu trừ tại nguồn',
    rowShippingMerchant: 'Phí vận chuyển người bán chịu',
    rowTotalFees: 'Tổng các khoản phí & khấu trừ',
    rowOpenExposure: 'Giá trị sai lệch mở',
    proposalTitle: 'Đề xuất xử lý',
    metaApprovalLevel: 'Cấp duyệt',
    metaChangesBooks: 'Sửa sổ kế toán',
    yes: 'Có',
    no: 'Không',
    metaOwnerTeam: 'Phụ trách',
    metaExpectedPayout: 'Dự kiến chi trả',
    metaRootCauseCode: 'Mã lỗi',
  },
  en: {
    loadError: 'Unable to load order details.',
    back: 'Back',
    loading: (orderId: string) => `Loading order ${orderId}...`,
    notFoundLive: (orderId: string) => `Order ${orderId} was not found.`,
    notFoundMock: (orderId: string) =>
      `No sample data for order ${orderId} yet.`,
    retry: 'Retry',
    srOrderSuffix: (orderId: string) => ` — order ${orderId}`,
    inTransitSubtitle:
      'Funds in transit within the settlement window — no action needed',
    overpaidSubtitle: 'Shop is holding customer overpayment',
    unreceivedSubtitle: 'Not yet received by shop',
    zeroExposureSubtitle: 'No cash discrepancy (ledger adjustment / review)',
    moneyFlowTitle: 'Money flow',
    emptyEvidence: 'No evidence records for this order yet.',
    mismatchBadge: 'Mismatch',
    contractualNetLabel: 'Contractual net payout',
    notDetermined: 'Not determined',
    colLineItem: 'Line item',
    colAmount: 'Amount (VND)',
    rowGmv: 'Order GMV',
    rowSellerBasis: 'Seller fee basis',
    rowCustomerPayable: 'Customer payable',
    rowProcessingFee: 'Payment processing fee',
    rowCommission: 'Marketplace commission',
    rowWithholding: 'Withholding tax',
    rowShippingMerchant: 'Seller-paid shipping fee',
    rowTotalFees: 'Total fees & deductions',
    rowOpenExposure: 'Open discrepancy',
    proposalTitle: 'Recommended action',
    metaApprovalLevel: 'Approval level',
    metaChangesBooks: 'Affects accounting books',
    yes: 'Yes',
    no: 'No',
    metaOwnerTeam: 'Owner team',
    metaExpectedPayout: 'Expected payout date',
    metaRootCauseCode: 'Root cause code',
  },
} as const

interface OrderDetailProps {
  orderId: string
  businessType?: BusinessType
  actorRole?: ActorRole
  actorDisplayName?: string
  locale?: Locale
  onBack: () => void
  onOpenConsent?: () => void
  onOrderMutated?: () => void
}

export function OrderDetail({
  orderId,
  businessType = 'household',
  actorRole = 'merchant_owner',
  actorDisplayName = 'Chủ cửa hàng',
  locale = 'vi',
  onBack,
  onOpenConsent,
  onOrderMutated,
}: OrderDetailProps) {
  const revenueRepo = useRevenueRepository()
  const c = COPY[locale]
  const [order, setOrder] = useState<OrderDetailData | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)
  const headingRef = useRef<HTMLHeadingElement>(null)

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getOrder(orderId, controller.signal)
      .then((result) => {
        if (controller.signal.aborted) return
        setOrder(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        if (err instanceof ApiError && err.status === 404) {
          setOrder(null)
          setNotFound(true)
          setError(null)
          return
        }
        setOrder(null)
        setNotFound(false)
        setError(
          err instanceof Error ? err.message : LOAD_ERROR_FALLBACK,
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, orderId, retryCount])

  useEffect(() => {
    if (!loading && !notFound && !error && order) {
      headingRef.current?.focus()
    }
  }, [loading, notFound, error, order])

  const totalFeesVnd = order
    ? order.fees.processing_fee_vnd +
      order.fees.commission_vnd +
      order.fees.withholding_vnd +
      order.fees.shipping_merchant_vnd
    : 0

  const displayError = error
    ? error === LOAD_ERROR_FALLBACK
      ? c.loadError
      : errorText(error, locale)
    : null

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Button type="button" variant="outline" size="sm" onClick={onBack}>
          <ArrowLeft className="size-4" aria-hidden="true" />
          {c.back}
        </Button>
        <MockNotice locale={locale} />
      </div>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            {c.loading(orderId)}
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {revenueRepo.isLiveMode()
              ? c.notFoundLive(orderId)
              : c.notFoundMock(orderId)}
          </CardContent>
        </Card>
      )}

      {!loading && displayError && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{displayError}</span>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => {
                setLoading(true)
                setNotFound(false)
                setError(null)
                setRetryCount((n) => n + 1)
              }}
            >
              {c.retry}
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && order && (
        <>
          <header className="surface p-5 sm:p-6">
            <div className="min-w-0 flex-1">
            <p className="font-mono text-xs text-muted-foreground tabular-nums">
              {order.order_id} · {order.channel_code} ·{' '}
              {formatIsoDateTimeToVn(order.order_time)}
            </p>
            <h2
              ref={headingRef}
              tabIndex={-1}
              className="mt-1 rounded-sm text-xl font-semibold sm:text-2xl"
            >
              {rootCauseName(order.root_cause_code, locale)}
              <span className="sr-only">{c.srOrderSuffix(order.order_id)}</span>
            </h2>
            <p className="mt-2 text-3xl font-semibold tracking-tight whitespace-nowrap tabular-nums">
              {order.root_cause_code === 'IN_TRANSIT'
                ? formatVnd(order.customer_payable_vnd)
                : formatVnd(Math.abs(order.open_exposure_vnd))}
            </p>
            <p className="text-sm text-muted-foreground">
              {order.root_cause_code === 'IN_TRANSIT'
                ? c.inTransitSubtitle
                : order.open_exposure_vnd < 0
                  ? c.overpaidSubtitle
                  : order.open_exposure_vnd > 0
                    ? c.unreceivedSubtitle
                    : c.zeroExposureSubtitle}
            </p>
            </div>
          </header>

          <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_20rem]">
            <div className="min-w-0 space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>
                    <h3 className="text-base font-semibold">{c.moneyFlowTitle}</h3>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {order.evidence.length === 0 ? (
                    <p className="text-muted-foreground">{c.emptyEvidence}</p>
                  ) : (
                    <ol>
                      {order.evidence.map((item) => (
                        <li
                          key={`${item.source}-${item.record_id}`}
                          className="relative pb-3 pl-9 before:absolute before:top-4 before:-bottom-1 before:left-[0.8125rem] before:w-px before:bg-border last:pb-0 last:before:hidden"
                        >
                          <span
                            aria-hidden="true"
                            className={`absolute top-4 left-[0.5625rem] size-2.5 rounded-full ${item.mismatch ? 'bg-destructive' : 'bg-[#b8b3a9]'}`}
                          />
                          <div className={`rounded-lg border p-3 ${item.mismatch ? 'border-destructive/50 bg-[#fdf3f2]' : 'border-border'}`}>
                            <div className="flex flex-wrap items-baseline justify-between gap-x-3">
                              <p className="font-semibold">
                                {evidenceSourceLabel(item.source, locale)}
                                {item.mismatch && (
                                  <span className="ml-2 inline-flex items-center gap-1 rounded-full bg-destructive px-2 py-0.5 text-xs text-white">
                                    <TriangleAlert className="size-3" aria-hidden="true" />
                                    {c.mismatchBadge}
                                  </span>
                                )}
                              </p>
                              {typeof item.amount_vnd === 'number' && (
                                <p className="font-semibold tabular-nums">{formatVnd(item.amount_vnd)}</p>
                              )}
                            </div>
                            <p className="font-mono text-xs break-all text-muted-foreground">{item.record_id}</p>
                            <p className="mt-1 text-sm">{item.summary}</p>
                          </div>
                        </li>
                      ))}
                    </ol>
                  )}
                </CardContent>
              </Card>

              <details className="surface p-4">
                <summary className="cursor-pointer font-semibold">
                  {c.contractualNetLabel}:{' '}
                  {typeof order.contractual_net_vnd === 'number'
                    ? formatVnd(order.contractual_net_vnd)
                    : c.notDetermined}
                </summary>
                <div className="mt-3">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead scope="col">{c.colLineItem}</TableHead>
                      <TableHead scope="col" className="text-right">
                        {c.colAmount}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowGmv}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.gmv_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowSellerBasis}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.seller_basis_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowCustomerPayable}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.customer_payable_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowProcessingFee}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.processing_fee_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowCommission}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.commission_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowWithholding}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.withholding_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowShippingMerchant}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.shipping_merchant_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        {c.rowTotalFees}
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(totalFeesVnd)}
                      </TableCell>
                    </TableRow>
                  </TableBody>
                  <TableFooter>
                    <TableRow>
                      <th scope="row" className="p-2 text-left font-semibold">
                        {c.contractualNetLabel}
                      </th>
                      <TableCell className="text-right font-semibold tabular-nums">
                        {typeof order.contractual_net_vnd === 'number'
                          ? formatVnd(order.contractual_net_vnd)
                          : c.notDetermined}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <th scope="row" className="p-2 text-left font-semibold">
                        {c.rowOpenExposure}
                      </th>
                      <TableCell className="text-right font-semibold tabular-nums">
                        {formatVnd(order.open_exposure_vnd)}
                      </TableCell>
                    </TableRow>
                  </TableFooter>
                </Table>
                </div>
              </details>

              <AiAssist
                key={order.order_id}
                order={order}
                locale={locale}
                onOpenConsent={onOpenConsent}
              />
              <VpbankSuggestion locale={locale} key={order.order_id} order={order} />
            </div>

            <section aria-label={c.proposalTitle} className="min-w-0 space-y-4 lg:sticky lg:top-4">
              <Card>
                <CardHeader>
                  <CardTitle>
                    <h3 className="text-base font-semibold">{c.proposalTitle}</h3>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
                    <dt className="text-muted-foreground">{c.metaApprovalLevel}</dt>
                    <dd className="text-right font-semibold">{order.approval_level}</dd>
                    <dt className="text-muted-foreground">{c.metaChangesBooks}</dt>
                    <dd className="text-right font-semibold">{order.changes_books ? c.yes : c.no}</dd>
                    <dt className="text-muted-foreground">{c.metaOwnerTeam}</dt>
                    <dd className="text-right font-semibold break-words">
                      {ownerTeamLabel(order.owner_team, locale)}
                    </dd>
                    <dt className="text-muted-foreground">{c.metaExpectedPayout}</dt>
                    <dd className="text-right font-semibold">{order.expected_payout_date ?? c.notDetermined}</dd>
                    <dt className="text-muted-foreground">{c.metaRootCauseCode}</dt>
                    <dd className="text-right font-mono text-xs break-all">{order.root_cause_code}</dd>
                  </dl>
                  <AiBanner locale={locale} />
                  <ApprovalForm
                    key={order.order_id}
                    orderId={order.order_id}
                    merchantId={order.merchant_id}
                    businessType={businessType}
                    rootCauseCode={order.root_cause_code}
                    amount_vnd={order.open_exposure_vnd}
                    changes_books={order.changes_books}
                    approval_level={order.approval_level}
                    actorRole={actorRole}
                    actorDisplayName={actorDisplayName}
                    locale={locale}
                    onStateChanged={onOrderMutated}
                  />
                </CardContent>
              </Card>
            </section>
          </div>
        </>
      )}
    </div>
  )
}
