import { useEffect, useRef, useState } from 'react'
import { ArrowLeft, CircleAlert, TriangleAlert } from 'lucide-react'
import { ApiError } from '@/application/errors'
import { useApprovalService, useRevenueRepository } from '@/di/context'
import type {
  DemoActor,
  EvidenceSource,
  OrderDetail as OrderDetailData,
} from '@/domain/types'
import { filterDemoActorsByMerchant, pickDefaultActor } from '@/domain/approval'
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

interface OrderDetailProps {
  orderId: string
  merchantId: string
  onBack: () => void
  onOpenConsent?: () => void
}

export function OrderDetail({
  orderId,
  merchantId,
  onBack,
  onOpenConsent,
}: OrderDetailProps) {
  const revenueRepo = useRevenueRepository()
  const approvalService = useApprovalService()
  const [order, setOrder] = useState<OrderDetailData | null>(null)
  const [actors, setActors] = useState<DemoActor[]>([])
  const [initialActor, setInitialActor] = useState<DemoActor | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)
  const headingRef = useRef<HTMLHeadingElement>(null)

  useEffect(() => {
    const controller = new AbortController()

    const load = async () => {
      if (!approvalService.isLiveMode()) {
        const result = await revenueRepo.getOrder(orderId, controller.signal)
        if (controller.signal.aborted) return
        setActors([])
        setInitialActor(null)
        setOrder(result)
        setNotFound(false)
        setError(null)
        return
      }

      const roster = await approvalService.getDemoActors(controller.signal)
      if (controller.signal.aborted) return

      const merchantActors = filterDemoActorsByMerchant(roster, merchantId)
      if (merchantActors.length === 0) {
        throw new Error(
          `Không tìm thấy người thao tác demo cho cửa hàng ${merchantId}.`,
        )
      }

      const firstActor =
        merchantActors.find((actor) => actor.role === 'SUBMITTER') ??
        merchantActors[0]
      let detail = await approvalService.getOrder(
        orderId,
        firstActor,
        controller.signal,
      )
      if (controller.signal.aborted) return

      const preferredActor =
        pickDefaultActor(detail, merchantActors) ?? firstActor
      if (preferredActor.actor_id !== firstActor.actor_id) {
        detail = await approvalService.getOrder(
          orderId,
          preferredActor,
          controller.signal,
        )
        if (controller.signal.aborted) return
      }

      setActors(roster)
      setInitialActor(preferredActor)
      setOrder(detail)
      setNotFound(false)
      setError(null)
    }

    load()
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
          err instanceof ApiError
            ? (err.detail ?? err.message)
            : err instanceof Error
              ? err.message
              : 'Không thể tải chi tiết đơn hàng.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, approvalService, orderId, merchantId, retryCount])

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

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Button type="button" variant="outline" size="sm" onClick={onBack}>
          <ArrowLeft className="size-4" aria-hidden="true" />
          Quay lại
        </Button>
        <MockNotice />
      </div>

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tải chi tiết đơn hàng {orderId}...
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {revenueRepo.isLiveMode()
              ? `Không tìm thấy dữ liệu đơn hàng ${orderId}.`
              : `Chưa có dữ liệu mock cho đơn hàng ${orderId}.`}
          </CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{error}</span>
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
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !error && order && (
        <>
          <header className="surface p-5 sm:p-6">
            <div className="min-w-0 flex-1">
            <p className="font-mono text-xs text-muted-foreground">
              {order.order_id} · {order.channel_code} · {order.order_time.slice(0, 10)}
            </p>
            <h2
              ref={headingRef}
              tabIndex={-1}
              className="mt-1 rounded-sm text-xl font-semibold sm:text-2xl"
            >
              {rootCauseName(order.root_cause_code)}
              <span className="sr-only"> — đơn {order.order_id}</span>
            </h2>
            <p className="mt-2 text-3xl font-semibold tracking-tight whitespace-nowrap tabular-nums">
              {order.root_cause_code === 'IN_TRANSIT'
                ? formatVnd(order.customer_payable_vnd)
                : formatVnd(Math.abs(order.open_exposure_vnd))}
            </p>
            <p className="text-sm text-muted-foreground">
              {order.root_cause_code === 'IN_TRANSIT'
                ? 'Tiền đang về trong hạn quyết toán — chưa cần hành động'
                : order.open_exposure_vnd < 0
                  ? 'Shop đang giữ thừa tiền của khách'
                  : order.open_exposure_vnd > 0
                    ? 'Shop chưa nhận được'
                    : 'Không lệch tiền (điều chỉnh sổ / kiểm tra)'}
            </p>
            </div>
          </header>

          <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_20rem]">
            <div className="min-w-0 space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>
                    <h3 className="text-base font-semibold">Đường đi của tiền</h3>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {order.evidence.length === 0 ? (
                    <p className="text-muted-foreground">Chưa có bản ghi bằng chứng cho đơn hàng này.</p>
                  ) : (
                    <ol>
                      {order.evidence.map((item) => (
                        <li
                          key={`${item.source}-${item.record_id}`}
                          className="relative pb-3 pl-9 before:absolute before:top-4 before:-bottom-1 before:left-[13px] before:w-px before:bg-border last:pb-0 last:before:hidden"
                        >
                          <span
                            aria-hidden="true"
                            className={`absolute top-4 left-[9px] size-2.5 rounded-full ${item.mismatch ? 'bg-destructive' : 'bg-[#b8b3a9]'}`}
                          />
                          <div className={`rounded-lg border p-3 ${item.mismatch ? 'border-destructive/50 bg-[#fdf3f2]' : 'border-border'}`}>
                            <div className="flex flex-wrap items-baseline justify-between gap-x-3">
                              <p className="font-semibold">
                                {EVIDENCE_SOURCE_LABEL[item.source] ?? item.source}
                                {item.mismatch && (
                                  <span className="ml-2 inline-flex items-center gap-1 rounded-full bg-destructive px-2 py-0.5 text-xs text-white">
                                    <TriangleAlert className="size-3" aria-hidden="true" />
                                    Lệch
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
                  Thực nhận theo hợp đồng:{' '}
                  {typeof order.contractual_net_vnd === 'number'
                    ? formatVnd(order.contractual_net_vnd)
                    : 'Chưa xác định'}
                </summary>
                <div className="mt-3">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead scope="col">Khoản mục</TableHead>
                      <TableHead scope="col" className="text-right">
                        Số tiền (VND)
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        GMV đơn hàng
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.gmv_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        Cơ sở tính phí người bán
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.seller_basis_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        Khách hàng phải trả
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.customer_payable_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        Phí xử lý thanh toán
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.processing_fee_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        Phí hoa hồng sàn
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.commission_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        Thuế khấu trừ tại nguồn
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.withholding_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        Phí vận chuyển người bán chịu
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(order.fees.shipping_merchant_vnd)}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="whitespace-normal">
                        Tổng các khoản phí &amp; khấu trừ
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatVnd(totalFeesVnd)}
                      </TableCell>
                    </TableRow>
                  </TableBody>
                  <TableFooter>
                    <TableRow>
                      <th scope="row" className="p-2 text-left font-semibold">
                        Thực nhận theo hợp đồng
                      </th>
                      <TableCell className="text-right font-semibold tabular-nums">
                        {typeof order.contractual_net_vnd === 'number'
                          ? formatVnd(order.contractual_net_vnd)
                          : 'Chưa xác định'}
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <th scope="row" className="p-2 text-left font-semibold">
                        Giá trị sai lệch mở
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
                onOpenConsent={onOpenConsent}
              />
              <VpbankSuggestion key={order.order_id} order={order} />
            </div>

            <section aria-label="Đề xuất xử lý" className="min-w-0 space-y-4 lg:sticky lg:top-4">
              <Card>
                <CardHeader>
                  <CardTitle>
                    <h3 className="text-base font-semibold">Đề xuất xử lý</h3>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
                    <dt className="text-muted-foreground">Cấp duyệt</dt>
                    <dd className="text-right font-semibold">{order.approval_level}</dd>
                    <dt className="text-muted-foreground">Sửa sổ kế toán</dt>
                    <dd className="text-right font-semibold">{order.changes_books ? 'Có' : 'Không'}</dd>
                    <dt className="text-muted-foreground">Phụ trách</dt>
                    <dd className="text-right font-semibold break-words">
                      {ownerTeamLabel(order.owner_team)}
                    </dd>
                    <dt className="text-muted-foreground">Dự kiến chi trả</dt>
                    <dd className="text-right font-semibold">{order.expected_payout_date ?? 'Chưa xác định'}</dd>
                    <dt className="text-muted-foreground">Mã lỗi</dt>
                    <dd className="text-right font-mono text-xs break-all">{order.root_cause_code}</dd>
                  </dl>
                  <AiBanner />
                  <ApprovalForm
                    key={order.order_id}
                    order={order}
                    actors={actors}
                    initialActor={initialActor}
                    onOrderUpdated={setOrder}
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
