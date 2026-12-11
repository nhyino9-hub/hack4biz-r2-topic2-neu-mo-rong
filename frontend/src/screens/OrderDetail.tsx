import { useEffect, useRef, useState } from 'react'
import {
  ApiError,
  getOrder,
  type EvidenceSource,
  type OrderDetail as OrderDetailData,
} from '../apiClient.ts'
import { AiBanner } from '../components/AiBanner.tsx'
import { ApprovalForm } from '../components/ApprovalForm.tsx'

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
    <div className="order-detail-screen">
      <div className="detail-nav-row">
        <button type="button" className="back-button" onClick={onBack}>
          ← Quay lại
        </button>
        <p className="mock-notice mock-notice-inline">
          Dữ liệu mock — chưa phải kết quả đối soát thật
        </p>
      </div>

      {loading && (
        <section className="status-box" role="status" aria-live="polite">
          Đang tải chi tiết đơn hàng {orderId}...
        </section>
      )}

      {!loading && notFound && (
        <section className="status-box" role="status">
          Chưa có dữ liệu mock cho đơn hàng {orderId}.
        </section>
      )}

      {!loading && error && (
        <section className="status-box status-error" role="alert">
          <p>{error}</p>
          <button
            type="button"
            className="retry-button"
            onClick={() => {
              setLoading(true)
              setNotFound(false)
              setError(null)
              setRetryCount((n) => n + 1)
            }}
          >
            Thử lại
          </button>
        </section>
      )}

      {!loading && !notFound && !error && order && (
        <>
          <section className="detail-card" aria-label="Thông tin chung đơn hàng">
            <div className="detail-top">
              <div>
                <p className="merchant-id">
                  {order.merchant_id} · {order.order_time}
                </p>
                <h2 ref={headingRef} tabIndex={-1} className="merchant-name">
                  {order.order_id}
                </h2>
              </div>
              <span className="channel-chip">{order.channel_code}</span>
            </div>

            <dl className="detail-meta-grid">
              <div className="detail-meta-item">
                <dt>Nguyên nhân đối soát</dt>
                <dd className="mono-text">{order.root_cause_code}</dd>
                {order.root_cause_code === 'IN_TRANSIT' && (
                  <dd className="in-transit-note">
                    Không cần hành động — chờ hết hạn
                  </dd>
                )}
              </div>
              <div className="detail-meta-item">
                <dt>Ngày dự kiến chi trả</dt>
                <dd>{order.expected_payout_date ?? 'Chưa xác định'}</dd>
              </div>
              <div className="detail-meta-item">
                <dt>Giá trị sai lệch mở</dt>
                <dd className="num-value">
                  {formatVnd(order.open_exposure_vnd)}
                </dd>
              </div>
              <div className="detail-meta-item">
                <dt>Cấp phê duyệt</dt>
                <dd>Cấp {order.approval_level}</dd>
              </div>
              <div className="detail-meta-item">
                <dt>Ảnh hưởng sổ kế toán</dt>
                <dd>{order.changes_books ? 'Có' : 'Không'}</dd>
              </div>
              <div className="detail-meta-item">
                <dt>Đơn vị phụ trách</dt>
                <dd>{order.owner_team}</dd>
              </div>
            </dl>
          </section>

          <section
            className="section-card"
            aria-label="Phân tích thực nhận và chi tiết phí"
          >
            <h3 className="section-title">
              Thực nhận theo hợp đồng &amp; chi tiết phí
            </h3>

            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th scope="col">Khoản mục</th>
                    <th scope="col" className="num-col">
                      Số tiền (VND)
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>GMV đơn hàng</td>
                    <td className="num-col">{formatVnd(order.gmv_vnd)}</td>
                  </tr>
                  <tr>
                    <td>Cơ sở tính phí người bán</td>
                    <td className="num-col">
                      {formatVnd(order.seller_basis_vnd)}
                    </td>
                  </tr>
                  <tr>
                    <td>Khách hàng phải trả</td>
                    <td className="num-col">
                      {formatVnd(order.customer_payable_vnd)}
                    </td>
                  </tr>
                  <tr>
                    <td>Phí xử lý thanh toán</td>
                    <td className="num-col">
                      {formatVnd(order.fees.processing_fee_vnd)}
                    </td>
                  </tr>
                  <tr>
                    <td>Phí hoa hồng sàn</td>
                    <td className="num-col">
                      {formatVnd(order.fees.commission_vnd)}
                    </td>
                  </tr>
                  <tr>
                    <td>Thuế khấu trừ tại nguồn</td>
                    <td className="num-col">
                      {formatVnd(order.fees.withholding_vnd)}
                    </td>
                  </tr>
                  <tr>
                    <td>Phí vận chuyển người bán chịu</td>
                    <td className="num-col">
                      {formatVnd(order.fees.shipping_merchant_vnd)}
                    </td>
                  </tr>
                  <tr>
                    <td>Tổng các khoản phí &amp; khấu trừ</td>
                    <td className="num-col">{formatVnd(totalFeesVnd)}</td>
                  </tr>
                </tbody>
                <tfoot>
                  <tr>
                    <th scope="row">Thực nhận theo hợp đồng</th>
                    <td className="num-col">
                      {formatVnd(order.contractual_net_vnd)}
                    </td>
                  </tr>
                  <tr>
                    <th scope="row">Giá trị sai lệch mở</th>
                    <td className="num-col">
                      {formatVnd(order.open_exposure_vnd)}
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </section>

          <section className="section-card" aria-label="Bảng bằng chứng đối soát">
            <h3 className="section-title">Bằng chứng đối soát theo nguồn</h3>

            {order.evidence.length === 0 ? (
              <p className="empty-text">
                Chưa có bản ghi bằng chứng cho đơn hàng này.
              </p>
            ) : (
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th scope="col">Nguồn</th>
                      <th scope="col">Mã bản ghi</th>
                      <th scope="col">Tóm tắt</th>
                    </tr>
                  </thead>
                  <tbody>
                    {order.evidence.map((item) => (
                      <tr key={`${item.source}-${item.record_id}`}>
                        <td>
                          <span className="channel-chip">
                            {EVIDENCE_SOURCE_LABEL[item.source] ?? item.source}
                          </span>
                        </td>
                        <td className="mono-text">{item.record_id}</td>
                        <td>{item.summary}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <section className="section-card" aria-label="Đề xuất xử lý">
            <h3 className="section-title">Đề xuất xử lý</h3>
            <AiBanner />
            <ApprovalForm
              key={order.order_id}
              amount_vnd={order.open_exposure_vnd}
              changes_books={order.changes_books}
              approval_level={order.approval_level}
            />
          </section>
        </>
      )}
    </div>
  )
}
