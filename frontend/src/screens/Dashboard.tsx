import { useEffect, useState } from 'react'
import {
  ApiError,
  getDashboard,
  type AgeingBucket,
  type BusinessType,
  type Merchant,
  type MerchantDashboard,
  type NonRevenueCreditKind,
} from '../apiClient.ts'

const BUSINESS_TYPE_LABEL: Record<BusinessType, string> = {
  company: 'Doanh nghiệp',
  household: 'Hộ kinh doanh',
}

const AGEING_BUCKET_LABEL: Record<AgeingBucket, string> = {
  '0-7': '0–7 ngày',
  '8-14': '8–14 ngày',
  '15-30': '15–30 ngày',
  '>30': '>30 ngày',
}

const NON_REVENUE_KIND_LABEL: Record<NonRevenueCreditKind, string> = {
  interest: 'Lãi tiền gửi',
  account_fee: 'Phí tài khoản',
  owner_capital: 'Vốn chủ sở hữu',
}

const intFormatter = new Intl.NumberFormat('vi-VN')
const percentFormatter = new Intl.NumberFormat('vi-VN', {
  style: 'percent',
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})
const daysFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
})

function formatVnd(amount: number): string {
  return `${intFormatter.format(amount)} ₫`
}

interface DashboardProps {
  merchant: Merchant
}

export function Dashboard({ merchant }: DashboardProps) {
  const [data, setData] = useState<MerchantDashboard | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  useEffect(() => {
    const controller = new AbortController()

    getDashboard(merchant.merchant_id, controller.signal)
      .then((result) => {
        setData(result)
        setNotFound(false)
        setError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        if (err instanceof ApiError && err.status === 404) {
          setData(null)
          setNotFound(true)
          setError(null)
          return
        }
        setData(null)
        setNotFound(false)
        setError(
          err instanceof Error
            ? err.message
            : 'Không thể tải dữ liệu tổng quan đối soát.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [merchant.merchant_id, retryCount])

  const totalOpenDiscrepancies = data
    ? data.channels.reduce((sum, ch) => sum + ch.open_discrepancies, 0)
    : 0
  const totalOpenExposureVnd = data
    ? data.channels.reduce((sum, ch) => sum + ch.open_exposure_vnd, 0)
    : 0
  const totalAgeingExposureVnd = data
    ? data.ageing.reduce((sum, row) => sum + row.exposure_vnd, 0)
    : 0
  const totalNonRevenueVnd = data
    ? data.non_revenue_credits.reduce((sum, item) => sum + item.amount_vnd, 0)
    : 0

  return (
    <div className="dashboard-screen">
      <section className="detail-card" aria-label="Thông tin cửa hàng đã chọn">
        <div className="detail-top">
          <div>
            <p className="merchant-id">{merchant.merchant_id}</p>
            <h2 className="merchant-name">{merchant.trade_name}</h2>
          </div>
          <span className={`badge badge-${merchant.business_type}`}>
            {BUSINESS_TYPE_LABEL[merchant.business_type] ??
              merchant.business_type}
          </span>
        </div>

        <div className="channels-block">
          <p className="field-label">Kênh bán hàng</p>
          <ul className="channel-list" aria-label="Danh sách mã kênh">
            {merchant.channels.map((channel) => (
              <li key={channel} className="channel-chip">
                {channel}
              </li>
            ))}
          </ul>
        </div>
      </section>

      <p className="mock-notice">
        Dữ liệu mock — chưa phải kết quả đối soát thật
      </p>

      {loading && (
        <section className="status-box" role="status" aria-live="polite">
          Đang tải tổng quan đối soát...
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

      {!loading && !notFound && !error && data && (
        <>
          <section className="section-card" aria-label="Tổng quan theo kênh">
            <h3 className="section-title">Tổng quan theo kênh</h3>

            {data.channels.length === 0 ? (
              <p className="empty-text">
                Chưa có dữ liệu kênh bán hàng cho cửa hàng này.
              </p>
            ) : (
              <>
                <div className="channel-grid">
                  {data.channels.map((ch) => (
                    <article
                      key={ch.channel_code}
                      className="channel-kpi-card"
                      aria-label={`Kênh ${ch.channel_code}`}
                    >
                      <header className="channel-kpi-header">
                        <span className="channel-chip">{ch.channel_code}</span>
                        <span className="channel-orders">
                          {intFormatter.format(ch.orders)} đơn
                        </span>
                      </header>

                      <dl className="kpi-list">
                        <div className="kpi-row">
                          <dt>Tỷ lệ khớp</dt>
                          <dd>{percentFormatter.format(ch.match_rate)}</dd>
                        </div>
                        <div className="kpi-row">
                          <dt>Doanh thu gộp</dt>
                          <dd>{formatVnd(ch.gross_vnd)}</dd>
                        </div>
                        <div className="kpi-row">
                          <dt>Khấu trừ &amp; phí</dt>
                          <dd>{formatVnd(ch.deductions_vnd)}</dd>
                        </div>
                        <div className="kpi-row">
                          <dt>Tỷ lệ phí thực tế</dt>
                          <dd>
                            {percentFormatter.format(ch.effective_fee_rate)}
                          </dd>
                        </div>
                        <div className="kpi-row">
                          <dt>Đối soát trung bình</dt>
                          <dd>
                            {daysFormatter.format(ch.avg_settlement_days)} ngày
                          </dd>
                        </div>
                        <div className="kpi-row kpi-row-divider">
                          <dt>Sai lệch đang mở</dt>
                          <dd>{intFormatter.format(ch.open_discrepancies)}</dd>
                        </div>
                        <div className="kpi-row">
                          <dt>Giá trị sai lệch mở</dt>
                          <dd>{formatVnd(ch.open_exposure_vnd)}</dd>
                        </div>
                      </dl>
                    </article>
                  ))}
                </div>

                <div className="totals-row" aria-label="Tổng sai lệch đang mở">
                  <div className="totals-item">
                    <span className="totals-label">Tổng sai lệch đang mở</span>
                    <strong className="totals-value">
                      {intFormatter.format(totalOpenDiscrepancies)}
                    </strong>
                  </div>
                  <div className="totals-item">
                    <span className="totals-label">
                      Tổng giá trị sai lệch mở
                    </span>
                    <strong className="totals-value">
                      {formatVnd(totalOpenExposureVnd)}
                    </strong>
                  </div>
                </div>
              </>
            )}
          </section>

          <section className="section-card" aria-label="Tuổi nợ">
            <h3 className="section-title">Tuổi nợ</h3>

            {data.ageing.length === 0 ? (
              <p className="empty-text">Chưa có dữ liệu tuổi nợ.</p>
            ) : (
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th scope="col">Nhóm tuổi nợ</th>
                      <th scope="col" className="num-col">
                        Giá trị sai lệch mở
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.ageing.map((row) => (
                      <tr key={row.bucket}>
                        <td>{AGEING_BUCKET_LABEL[row.bucket] ?? row.bucket}</td>
                        <td className="num-col">
                          {formatVnd(row.exposure_vnd)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr>
                      <th scope="row">Tổng cộng</th>
                      <td className="num-col">
                        {formatVnd(totalAgeingExposureVnd)}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            )}

            <div className="chart-placeholder" role="note">
              Biểu đồ tuổi nợ: chờ wireframe
            </div>
          </section>

          <section
            className="section-card non-revenue-card"
            aria-label="Báo có phi doanh thu"
          >
            <div className="section-head">
              <h3 className="section-title">Báo có phi doanh thu</h3>
              <p className="section-note">
                Tách biệt khỏi doanh thu bán hàng — không cộng vào doanh thu gộp.
              </p>
            </div>

            {data.non_revenue_credits.length === 0 ? (
              <p className="empty-text">
                Không có khoản báo có phi doanh thu nào.
              </p>
            ) : (
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th scope="col">Phân loại</th>
                      <th scope="col">Diễn giải</th>
                      <th scope="col" className="num-col">
                        Số tiền
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.non_revenue_credits.map((item, idx) => (
                      <tr key={`${item.kind}-${idx}`}>
                        <td>
                          {NON_REVENUE_KIND_LABEL[item.kind] ?? item.kind}
                        </td>
                        <td>{item.label}</td>
                        <td className="num-col">{formatVnd(item.amount_vnd)}</td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr>
                      <th scope="row" colSpan={2}>
                        Tổng báo có phi doanh thu
                      </th>
                      <td className="num-col">
                        {formatVnd(totalNonRevenueVnd)}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  )
}
