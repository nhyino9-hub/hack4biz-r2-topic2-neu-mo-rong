import { useEffect, useState } from 'react'
import {
  AlertCircle,
  ChartColumn,
  Landmark,
  ListChecks,
  ReceiptText,
  ShieldCheck,
} from 'lucide-react'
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

const TABS: readonly { id: TabId; label: string; icon: typeof ListChecks }[] = [
  { id: 'home', label: 'Việc cần làm', icon: ListChecks },
  { id: 'orders', label: 'Đơn hàng', icon: ReceiptText },
  { id: 'overview', label: 'Số liệu kênh', icon: ChartColumn },
  { id: 'audit', label: 'Nhật ký & đồng ý', icon: ShieldCheck },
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
    <Tabs
      value={activeTab}
      onValueChange={(value) => setActiveTab(value as TabId)}
      orientation="vertical"
      className="min-h-screen gap-0 max-lg:flex-col"
    >
      <div className="shrink-0 bg-[#0a1a33] text-white lg:w-60">
        <header className="flex items-center gap-3 border-b border-white/10 px-5 py-4">
          <span className="grid size-9 place-items-center rounded-md bg-primary">
            <Landmark className="size-5" aria-hidden="true" />
          </span>
          <div>
            <h1 className="text-sm font-semibold">Cổng đối soát</h1>
            <p className="text-xs text-[#9fb0cc]">Kiểm soát doanh thu</p>
          </div>
        </header>
        <TabsList
          aria-label="Màn hình đối soát"
          className="w-full items-stretch justify-start gap-0.5 rounded-none bg-transparent p-2 max-lg:flex-row! max-lg:overflow-x-auto"
        >
          {TABS.map((tab) => (
            <TabsTrigger
              key={tab.id}
              value={tab.id}
              className="h-10 flex-none justify-start gap-3 rounded-md border-l-[3px] border-transparent px-3 text-[#b8c6de] after:hidden hover:bg-white/5 hover:text-white data-active:border-l-[#4d9bff] data-active:bg-white/10 data-active:text-white max-lg:w-auto!"
            >
              <tab.icon aria-hidden="true" />
              {tab.label}
            </TabsTrigger>
          ))}
        </TabsList>
      </div>

      <main className="min-w-0 flex-1">
        {selectedMerchant && (
          <section
            className="flex flex-wrap items-center gap-2 border-b border-border bg-card px-4 py-3 sm:px-6"
            aria-label="Chọn cửa hàng"
          >
            <Label htmlFor="merchant-select" className="sr-only">
              Danh sách cửa hàng ({merchants.length})
            </Label>
            <Select value={selectedId} onValueChange={setSelectedId}>
              <SelectTrigger id="merchant-select" className="h-9 w-full bg-card font-medium sm:w-80">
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
            <div className="flex flex-wrap gap-1" role="group" aria-label="Cửa hàng ghim">
              {PINNED_MERCHANT_IDS.map((id) => (
                <Button
                  key={id}
                  type="button"
                  variant={selectedId === id ? 'default' : 'outline'}
                  aria-pressed={selectedId === id}
                  disabled={!merchants.some((m) => m.merchant_id === id)}
                  onClick={() => setSelectedId(id)}
                  className="h-9 font-mono text-xs"
                >
                  {id}
                </Button>
              ))}
            </div>
            <p className="text-xs text-muted-foreground sm:ml-auto">
              {BUSINESS_TYPE_LABEL[selectedMerchant.business_type] ?? selectedMerchant.business_type}
              {' · Số liệu đến 02/12/2026 23:59'}
            </p>
          </section>
        )}

        <div className="mx-auto max-w-6xl p-4 sm:p-6">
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


            {selectedMerchant && (
              <>
                <TabsContent
                  value="home"
                  className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <Home key={selectedMerchant.merchant_id} merchant={selectedMerchant} />
                </TabsContent>

                <TabsContent
                  value="overview"
                  className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <Dashboard
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                  />
                </TabsContent>

                <TabsContent
                  value="orders"
                  className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <Orders
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                  />
                </TabsContent>

                <TabsContent
                  value="audit"
                  className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                >
                  <AuditConsent
                    key={selectedMerchant.merchant_id}
                    merchant={selectedMerchant}
                  />
                </TabsContent>
              </>
            )}
        </div>
      </main>
    </Tabs>
  )
}

export default App
