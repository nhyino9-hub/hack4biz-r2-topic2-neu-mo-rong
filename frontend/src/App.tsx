import { useEffect, useState } from 'react'
import { getMerchants, type BusinessType, type Merchant } from './apiClient.ts'

const PINNED_MERCHANT_IDS = ['MCH-018', 'MCH-011'] as const

const BUSINESS_TYPE_LABEL: Record<BusinessType, string> = {
  company: 'Doanh nghiệp',
  household: 'Hộ kinh doanh',
}

function App() {
  const [merchants, setMerchants] = useState<Merchant[]>([])
  const [selectedId, setSelectedId] = useState<string>('')
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  useEffect(() => {
    const controller = new AbortController()

    getMerchants(controller.signal)
      .then((data) => {
        setMerchants(data)
        setSelectedId((prev) => {
          if (prev && data.some((m) => m.merchant_id === prev)) {
            return prev
          }
          if (data.some((m) => m.merchant_id === PINNED_MERCHANT_IDS[0])) {
            return PINNED_MERCHANT_IDS[0]
          }
          return data[0]?.merchant_id ?? ''
        })
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setError(
          err instanceof Error
            ? err.message
            : 'Không thể tải danh sách cửa hàng.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [retryCount])

  const selectedMerchant =
    merchants.find((m) => m.merchant_id === selectedId) ?? null

  return (
    <main className="app-shell">
      <header className="app-header">
        <h1>Cổng đối soát cửa hàng</h1>
        <p className="subtitle">
          Chọn cửa hàng để xem thông tin định danh và các kênh bán hàng.
        </p>
      </header>

      {loading && (
        <section className="status-box" role="status" aria-live="polite">
          Đang tải danh sách cửa hàng...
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
              setError(null)
              setRetryCount((n) => n + 1)
            }}
          >
            Thử lại
          </button>
        </section>
      )}

      {!loading && !error && merchants.length === 0 && (
        <section className="status-box" role="status">
          Không có cửa hàng nào trong danh sách.
        </section>
      )}

      {!loading && !error && merchants.length > 0 && (
        <>
          <section className="controls-card" aria-label="Chọn cửa hàng">
            <div className="pinned-row">
              <span className="field-label">Cửa hàng ghim</span>
              <div className="pinned-group" role="group" aria-label="Cửa hàng ghim">
                {PINNED_MERCHANT_IDS.map((id) => {
                  const merchant = merchants.find((m) => m.merchant_id === id)
                  const isSelected = selectedId === id
                  return (
                    <button
                      key={id}
                      type="button"
                      className="pin-button"
                      aria-pressed={isSelected}
                      disabled={!merchant}
                      onClick={() => setSelectedId(id)}
                    >
                      <span className="pin-id">{id}</span>
                      {merchant && (
                        <span className="pin-name">{merchant.trade_name}</span>
                      )}
                    </button>
                  )
                })}
              </div>
            </div>

            <div className="select-row">
              <label htmlFor="merchant-select" className="field-label">
                Danh sách cửa hàng ({merchants.length})
              </label>
              <select
                id="merchant-select"
                className="merchant-select"
                value={selectedId}
                onChange={(e) => setSelectedId(e.target.value)}
              >
                {merchants.map((merchant) => (
                  <option key={merchant.merchant_id} value={merchant.merchant_id}>
                    {merchant.merchant_id} — {merchant.trade_name}
                  </option>
                ))}
              </select>
            </div>
          </section>

          {selectedMerchant && (
            <section className="detail-card" aria-label="Thông tin cửa hàng đã chọn">
              <div className="detail-top">
                <div>
                  <p className="merchant-id">{selectedMerchant.merchant_id}</p>
                  <h2 className="merchant-name">{selectedMerchant.trade_name}</h2>
                </div>
                <span
                  className={`badge badge-${selectedMerchant.business_type}`}
                >
                  {BUSINESS_TYPE_LABEL[selectedMerchant.business_type] ??
                    selectedMerchant.business_type}
                </span>
              </div>

              <div className="channels-block">
                <p className="field-label">Kênh bán hàng</p>
                <ul className="channel-list" aria-label="Danh sách mã kênh">
                  {selectedMerchant.channels.map((channel) => (
                    <li key={channel} className="channel-chip">
                      {channel}
                    </li>
                  ))}
                </ul>
              </div>
            </section>
          )}
        </>
      )}
    </main>
  )
}

export default App
