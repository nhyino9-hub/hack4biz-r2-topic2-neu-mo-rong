import { useEffect, useState } from 'react'
import { AlertCircle, Pin, Store } from 'lucide-react'
import {
  getMerchants,
  type BusinessType,
  type Merchant,
} from './apiClient.ts'
import { Dashboard } from './screens/Dashboard.tsx'
import { Orders } from './screens/Orders.tsx'
import { AuditConsent } from './screens/AuditConsent.tsx'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

const PINNED_MERCHANT_IDS = ['MCH-018', 'MCH-011'] as const

type TabId = 'overview' | 'orders' | 'audit'

const TABS: readonly { id: TabId; label: string }[] = [
  { id: 'overview', label: 'Tổng quan' },
  { id: 'orders', label: 'Đơn hàng' },
  { id: 'audit', label: 'Nhật ký & đồng ý' },
]

const BUSINESS_TYPE_LABEL: Record<BusinessType, string> = {
  company: 'Doanh nghiệp',
  household: 'Hộ kinh doanh',
}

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
    <main className="mx-auto max-w-5xl px-4 py-6 sm:px-6 sm:py-8">
      <header className="mb-6 space-y-1">
        <div className="flex items-center gap-2">
          <Store
            className="size-6 shrink-0 text-primary"
            aria-hidden="true"
          />
          <h1 className="text-2xl font-semibold tracking-tight text-foreground">
            Cổng đối soát cửa hàng
          </h1>
        </div>
        <p className="text-sm text-muted-foreground">
          Chọn cửa hàng để xem thông tin định danh và theo dõi kết quả đối soát.
        </p>
      </header>

      {loading && (
        <Card className="mb-4" role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tải danh sách cửa hàng...
          </CardContent>
        </Card>
      )}

      {!loading && error && (
        <Alert
          variant="destructive"
          className="mb-4 border-destructive/40 bg-destructive/5"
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
                setError(null)
                setRetryCount((n) => n + 1)
              }}
            >
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !error && merchants.length === 0 && (
        <Card className="mb-4" role="status">
          <CardContent className="text-sm text-muted-foreground">
            Không có cửa hàng nào trong danh sách.
          </CardContent>
        </Card>
      )}

      {!loading && !error && merchants.length > 0 && (
        <>
          <section className="mb-5" aria-label="Chọn cửa hàng">
            <Card>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-muted-foreground">
                    <Pin className="size-3.5 shrink-0" aria-hidden="true" />
                    <span>Cửa hàng ghim</span>
                  </div>
                  <div
                    className="flex flex-wrap gap-2"
                    role="group"
                    aria-label="Cửa hàng ghim"
                  >
                    {PINNED_MERCHANT_IDS.map((id) => {
                      const merchant = merchants.find(
                        (m) => m.merchant_id === id,
                      )
                      const isSelected = selectedId === id
                      return (
                        <Button
                          key={id}
                          type="button"
                          variant={isSelected ? 'default' : 'outline'}
                          size="sm"
                          aria-pressed={isSelected}
                          disabled={!merchant}
                          onClick={() => setSelectedId(id)}
                          className="h-auto max-w-full flex-wrap justify-start gap-2 py-1.5 text-left"
                        >
                          <span className="font-mono text-xs font-semibold">
                            {id}
                          </span>
                          {merchant && (
                            <span className="truncate text-xs sm:text-sm">
                              {merchant.trade_name}
                            </span>
                          )}
                        </Button>
                      )
                    })}
                  </div>
                </div>

                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <Label
                      htmlFor="merchant-select"
                      className="text-xs font-semibold text-muted-foreground"
                    >
                      Danh sách cửa hàng ({merchants.length})
                    </Label>
                    {selectedMerchant && (
                      <Badge
                        variant="secondary"
                        className={
                          selectedMerchant.business_type === 'company'
                            ? 'bg-blue-100 text-blue-800'
                            : 'bg-amber-100 text-amber-900'
                        }
                      >
                        {BUSINESS_TYPE_LABEL[selectedMerchant.business_type] ??
                          selectedMerchant.business_type}
                      </Badge>
                    )}
                  </div>
                  <Select value={selectedId} onValueChange={setSelectedId}>
                    <SelectTrigger
                      id="merchant-select"
                      className="h-9 w-full bg-card"
                    >
                      <SelectValue placeholder="Chọn cửa hàng" />
                    </SelectTrigger>
                    <SelectContent position="popper" className="max-h-72">
                      {merchants.map((merchant) => (
                        <SelectItem
                          key={merchant.merchant_id}
                          value={merchant.merchant_id}
                        >
                          {merchant.merchant_id} — {merchant.trade_name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </CardContent>
            </Card>
          </section>

          <Tabs
            value={activeTab}
            onValueChange={(value) => setActiveTab(value as TabId)}
            className="w-full"
          >
            <TabsList
              aria-label="Màn hình đối soát"
              className="mb-4 w-full flex-wrap justify-start gap-1 bg-muted p-1 group-data-horizontal/tabs:h-auto sm:w-fit"
            >
              {TABS.map((tab) => (
                <TabsTrigger
                  key={tab.id}
                  value={tab.id}
                  className="h-auto px-3 py-1.5 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
                >
                  {tab.label}
                </TabsTrigger>
              ))}
            </TabsList>

            {selectedMerchant && (
              <>
                <TabsContent
                  value="overview"
                  className="rounded-md focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <Dashboard
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                  />
                </TabsContent>

                <TabsContent
                  value="orders"
                  className="rounded-md focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <Orders
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                  />
                </TabsContent>

                <TabsContent
                  value="audit"
                  className="rounded-md focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <AuditConsent
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                  />
                </TabsContent>
              </>
            )}
          </Tabs>
        </>
      )}
    </main>
  )
}

export default App
