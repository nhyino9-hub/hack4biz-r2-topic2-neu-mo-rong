import { useEffect, useState } from 'react'
import { AlertCircle, Store } from 'lucide-react'
import {
  getMerchants,
  type BusinessType,
  type Merchant,
} from './apiClient.ts'
import { Home } from './screens/Home.tsx'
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

type TabId = 'home' | 'overview' | 'orders' | 'audit'

const TABS: readonly { id: TabId; label: string }[] = [
  { id: 'home', label: 'Việc cần làm' },
  { id: 'orders', label: 'Đơn hàng' },
  { id: 'overview', label: 'Số liệu kênh' },
  { id: 'audit', label: 'Nhật ký & đồng ý' },
]

const BUSINESS_TYPE_LABEL: Record<BusinessType, string> = {
  company: 'Doanh nghiệp',
  household: 'Hộ kinh doanh',
}

function App() {
  const [merchants, setMerchants] = useState<Merchant[]>([])
  const [selectedId, setSelectedId] = useState<string>('')
  const [activeTab, setActiveTab] = useState<TabId>('home')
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
      <header className="mb-4 flex items-center gap-2">
        <Store className="size-6 shrink-0 text-primary" aria-hidden="true" />
        <h1 className="text-xl font-bold tracking-tight">Cổng đối soát cửa hàng</h1>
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
          <section className="mb-5 flex flex-wrap items-center gap-2" aria-label="Chọn cửa hàng">
            <Label htmlFor="merchant-select" className="sr-only">
              Danh sách cửa hàng ({merchants.length})
            </Label>
            <Select value={selectedId} onValueChange={setSelectedId}>
              <SelectTrigger id="merchant-select" className="h-10 w-full rounded-full bg-card px-4 sm:w-80">
                <SelectValue placeholder="Chọn cửa hàng" />
              </SelectTrigger>
              <SelectContent position="popper" className="max-h-72">
                {merchants.map((merchant) => (
                  <SelectItem key={merchant.merchant_id} value={merchant.merchant_id}>
                    {merchant.merchant_id} — {merchant.trade_name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <div className="flex flex-wrap gap-2" role="group" aria-label="Cửa hàng ghim">
              {PINNED_MERCHANT_IDS.map((id) => (
                <Button
                  key={id}
                  type="button"
                  variant={selectedId === id ? 'default' : 'outline'}
                  aria-pressed={selectedId === id}
                  disabled={!merchants.some((m) => m.merchant_id === id)}
                  onClick={() => setSelectedId(id)}
                  className="h-10 rounded-full px-4 font-mono text-xs"
                >
                  {id}
                </Button>
              ))}
            </div>
            {selectedMerchant && (
              <Badge variant="secondary" className="sm:ml-auto">
                {BUSINESS_TYPE_LABEL[selectedMerchant.business_type] ?? selectedMerchant.business_type}
              </Badge>
            )}
          </section>

          <Tabs
            value={activeTab}
            onValueChange={(value) => setActiveTab(value as TabId)}
            className="w-full"
          >
            <TabsList
              aria-label="Màn hình đối soát"
              className="mb-5 w-full flex-wrap justify-start gap-1 rounded-full bg-muted p-1 max-sm:rounded-2xl group-data-horizontal/tabs:h-auto sm:w-fit"
            >
              {TABS.map((tab) => (
                <TabsTrigger
                  key={tab.id}
                  value={tab.id}
                  className="h-auto rounded-full px-4 py-1.5 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
                >
                  {tab.label}
                </TabsTrigger>
              ))}
            </TabsList>

            {selectedMerchant && (
              <>
                <TabsContent
                  value="home"
                  className="rounded-md focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <Home key={selectedMerchant.merchant_id} merchant={selectedMerchant} />
                </TabsContent>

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
