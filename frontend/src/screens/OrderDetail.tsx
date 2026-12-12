import { useEffect, useRef, useState } from 'react'
import { AlertCircle, ArrowLeft } from 'lucide-react'
import {
  ApiError,
  getOrder,
  type EvidenceSource,
  type OrderDetail as OrderDetailData,
} from '../apiClient.ts'
import { AiBanner } from '../components/AiBanner.tsx'
import { ApprovalForm } from '../components/ApprovalForm.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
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

const intFormatter = new Intl.NumberFormat('vi-VN')

function formatVnd(amount: number): string {
  return `${intFormatter.format(amount)} ₫`
}

const EVIDENCE_SOURCE_LABEL: Record<EvidenceSource, string> = {
  OMS: 'OMS',
  Payment: 'Payment',
  Refund: 'Refund',
  COD: 'COD',
  Settlement: 'Settlement',
  BankStatement: 'BankStatement',
  GL: 'GL',
  Ticket: 'Ticket',
}

interface OrderDetailProps {
  orderId: string
  onBack: () => void
}

export function OrderDetail({ orderId, onBack }: OrderDetailProps) {
  const [order, setOrder] = useState<OrderDetailData | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)
  const headingRef = useRef<HTMLHeadingElement>(null)

  useEffect(() => {
    const controller = new AbortController()

    getOrder(orderId, controller.signal)
      .then((result) => {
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
          err instanceof Error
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
  }, [orderId, retryCount])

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
        <p className="text-xs text-muted-foreground">
          Dữ liệu mock — chưa phải kết quả đối soát thật
        </p>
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
            Chưa có dữ liệu mock cho đơn hàng {orderId}.
          </CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <AlertCircle aria-hidden="true" />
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
          <section aria-label="Thông tin chung đơn hàng">
            <Card>
              <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-3">
                <div className="space-y-1">
                  <p className="font-mono text-xs text-muted-foreground">
                    {order.merchant_id} · {order.order_time}
                  </p>
                  <h2
                    ref={headingRef}
                    tabIndex={-1}
                    className="rounded-sm text-xl font-semibold tracking-tight text-foreground outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                  >
                    {order.order_id}
                  </h2>
                </div>
                <Badge
                  variant="outline"
                  className="bg-muted/50 font-mono text-xs font-semibold"
                >
                  {order.channel_code}
                </Badge>
              </CardHeader>

              <CardContent>
                <dl className="grid grid-cols-1 gap-4 border-t border-border pt-4 sm:grid-cols-2 lg:grid-cols-3">
                  <div className="space-y-0.5">
                    <dt className="text-xs font-semibold text-muted-foreground">
                      Nguyên nhân đối soát
                    </dt>
                    <dd className="font-mono text-sm font-semibold">
                      {order.root_cause_code}
                    </dd>
                    {order.root_cause_code === 'IN_TRANSIT' && (
                      <dd className="text-xs font-normal text-muted-foreground">
                        Không cần hành động — chờ hết hạn
                      </dd>
                    )}
                  </div>
                  <div className="space-y-0.5">
                    <dt className="text-xs font-semibold text-muted-foreground">
                      Ngày dự kiến chi trả
                    </dt>
                    <dd className="text-sm font-semibold">
                      {order.expected_payout_date ?? 'Chưa xác định'}
                    </dd>
                  </div>
                  <div className="space-y-0.5">
                    <dt className="text-xs font-semibold text-muted-foreground">
                      Giá trị sai lệch mở
                    </dt>
                    <dd className="text-sm font-semibold tabular-nums">
                      {formatVnd(order.open_exposure_vnd)}
                    </dd>
                  </div>
                  <div className="space-y-0.5">
                    <dt className="text-xs font-semibold text-muted-foreground">
                      Cấp phê duyệt
                    </dt>
                    <dd className="text-sm font-semibold">
                      Cấp {order.approval_level}
                    </dd>
                  </div>
                  <div className="space-y-0.5">
                    <dt className="text-xs font-semibold text-muted-foreground">
                      Ảnh hưởng sổ kế toán
                    </dt>
                    <dd className="text-sm font-semibold">
                      {order.changes_books ? 'Có' : 'Không'}
                    </dd>
                  </div>
                  <div className="space-y-0.5">
                    <dt className="text-xs font-semibold text-muted-foreground">
                      Đơn vị phụ trách
                    </dt>
                    <dd className="text-sm font-semibold">{order.owner_team}</dd>
                  </div>
                </dl>
              </CardContent>
            </Card>
          </section>

          <section aria-label="Phân tích thực nhận và chi tiết phí">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Thực nhận theo hợp đồng &amp; chi tiết phí
                  </h3>
                </CardTitle>
              </CardHeader>

              <CardContent>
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
                        {formatVnd(order.contractual_net_vnd)}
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
              </CardContent>
            </Card>
          </section>

          <section aria-label="Bảng bằng chứng đối soát">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">
                    Bằng chứng đối soát theo nguồn
                  </h3>
                </CardTitle>
              </CardHeader>

              <CardContent>
                {order.evidence.length === 0 ? (
                  <p className="text-sm text-muted-foreground">
                    Chưa có bản ghi bằng chứng cho đơn hàng này.
                  </p>
                ) : (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead scope="col">Nguồn</TableHead>
                        <TableHead scope="col">Mã bản ghi</TableHead>
                        <TableHead scope="col" className="min-w-64">
                          Tóm tắt
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {order.evidence.map((item) => (
                        <TableRow key={`${item.source}-${item.record_id}`}>
                          <TableCell>
                            <Badge
                              variant="outline"
                              className="bg-muted/50 font-mono text-xs font-semibold"
                            >
                              {EVIDENCE_SOURCE_LABEL[item.source] ??
                                item.source}
                            </Badge>
                          </TableCell>
                          <TableCell className="font-mono text-xs">
                            {item.record_id}
                          </TableCell>
                          <TableCell className="min-w-64 whitespace-normal">
                            {item.summary}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                )}
              </CardContent>
            </Card>
          </section>

          <section aria-label="Đề xuất xử lý">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-base font-semibold">Đề xuất xử lý</h3>
                </CardTitle>
              </CardHeader>

              <CardContent className="space-y-4">
                <AiBanner />
                <ApprovalForm
                  key={order.order_id}
                  amount_vnd={order.open_exposure_vnd}
                  changes_books={order.changes_books}
                  approval_level={order.approval_level}
                />
              </CardContent>
            </Card>
          </section>
        </>
      )}
    </div>
  )
}
