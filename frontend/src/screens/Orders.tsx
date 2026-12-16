import { useEffect, useRef, useState } from 'react'
import {
  ApiError,
  getOrders,
  type ApprovalStatus,
  type Merchant,
  type OrderPriority,
  type OrderSummary,
} from '../apiClient.ts'
import { OrderDetail } from './OrderDetail.tsx'

const intFormatter = new Intl.NumberFormat('vi-VN')

function formatVnd(amount: number): string {
  return `${intFormatter.format(amount)} ₫`
}

const PRIORITY_LABEL: Record<OrderPriority, string> = {
  P1: 'P1',
  P2: 'P2',
  P3: 'P3',
  NONE: 'Không',
}

const APPROVAL_STATUS_LABEL: Record<ApprovalStatus, string> = {
  NONE: 'Không cần duyệt',
  PROPOSED: 'Đã đề xuất',
  PENDING_APPROVAL: 'Chờ phê duyệt',
  APPROVED: 'Đã duyệt',
  REJECTED: 'Từ chối',
}

interface OrdersProps {
  merchant: Merchant
}

export function Orders({ merchant }: OrdersProps) {
  const [orders, setOrders] = useState<OrderSummary[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [searchQuery, setSearchQuery] = useState<string>('')
  const [channelFilter, setChannelFilter] = useState<string>('')
  const [rootCauseFilter, setRootCauseFilter] = useState<string>('')
  const [approvalStatusFilter, setApprovalStatusFilter] = useState<string>('')
  const [selectedOrderId, setSelectedOrderId] = useState<string | null>(null)
  const lastOpenedOrderIdRef = useRef<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()

    getOrders(merchant.merchant_id, controller.signal)
      .then((result) => {
        setOrders(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        if (err instanceof ApiError && err.status === 404) {
          setOrders([])
          setNotFound(true)
          setError(null)
          return
        }
        setOrders([])
        setNotFound(false)
        setError(
          err instanceof Error
            ? err.message
            : 'Không thể tải danh sách đơn hàng.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [merchant.merchant_id, retryCount])

  useEffect(() => {
    if (selectedOrderId !== null) return
    const lastId = lastOpenedOrderIdRef.current
    if (!lastId) return
    lastOpenedOrderIdRef.current = null
    document.getElementById(`order-btn-${lastId}`)?.focus()
  }, [selectedOrderId])

  const openOrder = (orderId: string) => {
    lastOpenedOrderIdRef.current = orderId
    setSelectedOrderId(orderId)
  }

  if (selectedOrderId !== null) {
    return (
      <OrderDetail
        key={selectedOrderId}
        orderId={selectedOrderId}
        onBack={() => setSelectedOrderId(null)}
      />
    )
  }

  const channelOptions = Array.from(
    new Set(orders.map((order) => order.channel_code)),
  ).sort()

  const rootCauseOptions = Array.from(
    new Set(orders.map((order) => order.root_cause_code)),
  ).sort()

  const approvalStatusOptions = Array.from(
    new Set(orders.map((order) => order.approval_status)),
  ).sort()

  const normalizedQuery = searchQuery.trim().toLowerCase()

  const filteredOrders = orders.filter((order) => {
    if (
      normalizedQuery &&
      !order.order_id.toLowerCase().includes(normalizedQuery)
    ) {
      return false
    }
    if (channelFilter && order.channel_code !== channelFilter) {
      return false
    }
    if (rootCauseFilter && order.root_cause_code !== rootCauseFilter) {
      return false
    }
    if (
      approvalStatusFilter &&
      order.approval_status !== approvalStatusFilter
    ) {
      return false
    }
    return true
  })

  const hasActiveFilters =
    normalizedQuery.length > 0 ||
    channelFilter.length > 0 ||
    rootCauseFilter.length > 0 ||
    approvalStatusFilter.length > 0

  return (
    <div className="orders-screen">
      <p className="mock-notice">
        Dữ liệu mock — chưa phải kết quả đối soát thật
      </p>

      {loading && (
        <section className="status-box" role="status" aria-live="polite">
          Đang tải danh sách đơn hàng...
        </section>
      )}

      {!loading && notFound && (
        <section className="status-box" role="status">
          Chưa có dữ liệu mock cho cửa hàng này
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

      {!loading && !notFound && !error && (
        <>
          <section className="section-card" aria-label="Bộ lọc đơn hàng">
            <div className="filters-grid">
              <div className="filter-field">
                <label htmlFor="order-search" className="field-label">
                  Tìm mã đơn hàng
                </label>
                <input
                  id="order-search"
                  type="search"
                  className="filter-input"
                  placeholder="Ví dụ: ORD-00047"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>

              <div className="filter-field">
                <label htmlFor="filter-channel" className="field-label">
                  Kênh bán hàng
                </label>
                <select
                  id="filter-channel"
                  className="filter-select"
                  value={channelFilter}
                  onChange={(e) => setChannelFilter(e.target.value)}
                >
                  <option value="">Tất cả kênh</option>
                  {channelOptions.map((channel) => (
                    <option key={channel} value={channel}>
                      {channel}
                    </option>
                  ))}
                </select>
              </div>

              <div className="filter-field">
                <label htmlFor="filter-root-cause" className="field-label">
                  Nguyên nhân
                </label>
                <select
                  id="filter-root-cause"
                  className="filter-select"
                  value={rootCauseFilter}
                  onChange={(e) => setRootCauseFilter(e.target.value)}
                >
                  <option value="">Tất cả nguyên nhân</option>
                  {rootCauseOptions.map((code) => (
                    <option key={code} value={code}>
                      {code}
                    </option>
                  ))}
                </select>
              </div>

              <div className="filter-field">
                <label htmlFor="filter-approval-status" className="field-label">
                  Trạng thái duyệt
                </label>
                <select
                  id="filter-approval-status"
                  className="filter-select"
                  value={approvalStatusFilter}
                  onChange={(e) => setApprovalStatusFilter(e.target.value)}
                >
                  <option value="">Tất cả trạng thái</option>
                  {approvalStatusOptions.map((status) => (
                    <option key={status} value={status}>
                      {APPROVAL_STATUS_LABEL[status] ?? status} ({status})
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="filters-footer">
              <span className="section-note">
                Hiển thị {intFormatter.format(filteredOrders.length)} /{' '}
                {intFormatter.format(orders.length)} đơn hàng của{' '}
                {merchant.merchant_id}
              </span>
              {hasActiveFilters && (
                <button
                  type="button"
                  className="retry-button"
                  onClick={() => {
                    setSearchQuery('')
                    setChannelFilter('')
                    setRootCauseFilter('')
                    setApprovalStatusFilter('')
                  }}
                >
                  Xóa bộ lọc
                </button>
              )}
            </div>
          </section>

          <section className="section-card" aria-label="Danh sách đơn hàng">
            <div className="section-head">
              <h3 className="section-title">Hàng đợi đơn hàng</h3>
              <p className="section-note">
                Nhấn vào một dòng để xem chi tiết đối soát và bằng chứng đơn
                hàng.
              </p>
            </div>

            {orders.length === 0 ? (
              <p className="empty-text">
                Cửa hàng này hiện chưa có đơn hàng nào trong hàng đợi.
              </p>
            ) : filteredOrders.length === 0 ? (
              <p className="empty-text">
                Không có đơn hàng nào khớp với điều kiện lọc hiện tại.
              </p>
            ) : (
              <div className="table-wrap">
                <table className="data-table orders-table">
                  <thead>
                    <tr>
                      <th scope="col">Mã đơn</th>
                      <th scope="col">Kênh</th>
                      <th scope="col">Thời gian đặt</th>
                      <th scope="col" className="num-col">
                        Khách phải trả
                      </th>
                      <th scope="col">Nguyên nhân</th>
                      <th scope="col">Ưu tiên</th>
                      <th scope="col" className="num-col">
                        Sai lệch mở
                      </th>
                      <th scope="col">Cấp duyệt</th>
                      <th scope="col">Trạng thái duyệt</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredOrders.map((order) => (
                      <tr
                        key={order.order_id}
                        className="clickable-row"
                        onClick={() => openOrder(order.order_id)}
                      >
                        <td>
                          <button
                            id={`order-btn-${order.order_id}`}
                            type="button"
                            className="order-id-button"
                            onClick={(e) => {
                              e.stopPropagation()
                              openOrder(order.order_id)
                            }}
                          >
                            {order.order_id}
                          </button>
                        </td>
                        <td>
                          <span className="channel-chip">
                            {order.channel_code}
                          </span>
                        </td>
                        <td className="nowrap-cell">{order.order_time}</td>
                        <td className="num-col">
                          {formatVnd(order.customer_payable_vnd)}
                        </td>
                        <td>
                          <span className="mono-text">
                            {order.root_cause_code}
                          </span>
                          {order.root_cause_code === 'IN_TRANSIT' && (
                            <div className="in-transit-note">
                              Không cần hành động — chờ hết hạn
                            </div>
                          )}
                        </td>
                        <td>
                          {PRIORITY_LABEL[order.priority] ?? order.priority}
                        </td>
                        <td className="num-col">
                          {formatVnd(order.open_exposure_vnd)}
                        </td>
                        <td className="nowrap-cell">
                          Cấp {order.approval_level}
                        </td>
                        <td>
                          {APPROVAL_STATUS_LABEL[order.approval_status] ??
                            order.approval_status}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  )
}
