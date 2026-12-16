import { useEffect, useState } from 'react'
import { getMerchants, type Merchant } from './apiClient.ts'
import { Dashboard } from './screens/Dashboard.tsx'
import { Orders } from './screens/Orders.tsx'
import { AuditConsent } from './screens/AuditConsent.tsx'

const PINNED_MERCHANT_IDS = ['MCH-018', 'MCH-011'] as const

type TabId = 'overview' | 'orders' | 'audit'

const TABS: readonly { id: TabId; label: string }[] = [
  { id: 'overview', label: 'Tổng quan' },
  { id: 'orders', label: 'Đơn hàng' },
  { id: 'audit', label: 'Nhật ký & đồng ý' },
]

function App() {
  const [merchants, setMerchants] = useState<Merchant[]>([])
  const [selectedId, setSelectedId] = useState<string>('')
  const [activeTab, setActiveTab] = useState<TabId>('overview')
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
          Chọn cửa hàng để xem thông tin định danh và theo dõi kết quả đối soát.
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

          <nav className="tab-bar" role="tablist" aria-label="Màn hình đối soát">
            {TABS.map((tab) => (
              <button
                key={tab.id}
                id={`tab-${tab.id}`}
                type="button"
                role="tab"
                className="tab-button"
                aria-selected={activeTab === tab.id}
                aria-controls={`panel-${tab.id}`}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.label}
              </button>
            ))}
          </nav>

          {selectedMerchant && activeTab === 'overview' && (
            <div
              id="panel-overview"
              role="tabpanel"
              aria-labelledby="tab-overview"
            >
              <Dashboard
                key={selectedMerchant.merchant_id}
                merchant={selectedMerchant}
              />
            </div>
          )}

          {selectedMerchant && activeTab === 'orders' && (
            <div
              id="panel-orders"
              role="tabpanel"
              aria-labelledby="tab-orders"
            >
              <Orders
                key={selectedMerchant.merchant_id}
                merchant={selectedMerchant}
              />
            </div>
          )}

          {selectedMerchant && activeTab === 'audit' && (
            <div
              id="panel-audit"
              role="tabpanel"
              aria-labelledby="tab-audit"
            >
              <AuditConsent
                key={selectedMerchant.merchant_id}
                merchant={selectedMerchant}
              />
            </div>
          )}
        </>
      )}
    </main>
  )
}

export default App
