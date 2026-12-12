import { useEffect, useState } from 'react'
import { ChartColumn, CircleAlert, ListChecks, ReceiptText, ShieldCheck } from 'lucide-react'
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

const isPinned = (m: Merchant) => (PINNED_MERCHANT_IDS as readonly string[]).includes(m.merchant_id)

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
      className="min-h-screen gap-0 pb-20 md:pb-10"
    >
      <div className="border-b border-border bg-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-x-6 gap-y-2 px-4 pt-3 sm:px-6">
          <header className="flex items-baseline gap-2 pb-3">
            <span className="size-2 rounded-full bg-[#ff7a2f]" aria-hidden="true" />
            <h1 className="text-base font-semibold tracking-tight">Cổng đối soát</h1>
          </header>
          {selectedMerchant && (
            <section className="ml-auto flex min-w-0 items-center gap-2 pb-3 max-sm:w-full" aria-label="Chọn cửa hàng">
              <Label htmlFor="merchant-select" className="sr-only">
                Danh sách cửa hàng ({merchants.length})
              </Label>
              <Select value={selectedId} onValueChange={setSelectedId}>
                <SelectTrigger id="merchant-select" className="h-10! w-64 bg-white max-sm:w-full">
                  <SelectValue placeholder="Chọn cửa hàng" />
                </SelectTrigger>
                <SelectContent position="popper" className="max-h-72">
                  {[...merchants]
                    .sort((x, y) => Number(isPinned(y)) - Number(isPinned(x)))
                    .map((merchant) => (
                      <SelectItem key={merchant.merchant_id} value={merchant.merchant_id}>
                        {merchant.merchant_id} — {merchant.trade_name}
                      </SelectItem>
                    ))}
                </SelectContent>
              </Select>
            </section>
          )}
          <TabsList
            variant="line"
            aria-label="Màn hình đối soát"
            className="w-full justify-start gap-6 p-0 group-data-horizontal/tabs:h-11 max-md:fixed max-md:inset-x-0 max-md:bottom-0 max-md:z-20 max-md:grid max-md:grid-cols-4 max-md:gap-0 max-md:border-t max-md:border-border max-md:bg-white max-md:group-data-horizontal/tabs:h-16"
          >
            {TABS.map((tab) => (
              <TabsTrigger
                key={tab.id}
                value={tab.id}
                className="h-full flex-none gap-2 rounded-none px-0 text-sm whitespace-normal text-muted-foreground after:bg-[#ff7a2f] group-data-horizontal/tabs:after:bottom-0 data-active:text-foreground max-md:flex-col max-md:gap-1 max-md:text-[11px] max-md:leading-tight"
              >
                <tab.icon strokeWidth={1.5} aria-hidden="true" />
                {tab.label}
              </TabsTrigger>
            ))}
          </TabsList>
        </div>
      </div>

      <main className="mx-auto w-full min-w-0 max-w-5xl px-4 py-6 sm:px-6">
        {selectedMerchant && (
          <p className="mb-4 text-xs text-muted-foreground">
            {BUSINESS_TYPE_LABEL[selectedMerchant.business_type] ?? selectedMerchant.business_type}
            {' · Số liệu đến 02/12/2026 23:59'}
          </p>
        )}

        <div>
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
          <CircleAlert aria-hidden="true" />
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
