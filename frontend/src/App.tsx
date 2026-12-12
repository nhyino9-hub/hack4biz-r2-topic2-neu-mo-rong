import { useEffect, useState } from 'react'
import {
  ChartDonutIcon,
  ListChecksIcon,
  PushPinIcon,
  ReceiptIcon,
  ShieldCheckIcon,
  StorefrontIcon,
  VaultIcon,
  WarningCircleIcon,
} from '@phosphor-icons/react'
import { IconTile } from './icons.tsx'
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

const TABS: readonly { id: TabId; label: string; icon: typeof ListChecksIcon }[] = [
  { id: 'home', label: 'Việc cần làm', icon: ListChecksIcon },
  { id: 'orders', label: 'Đơn hàng', icon: ReceiptIcon },
  { id: 'overview', label: 'Số liệu kênh', icon: ChartDonutIcon },
  { id: 'audit', label: 'Nhật ký & đồng ý', icon: ShieldCheckIcon },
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
      className="mx-auto min-h-screen max-w-[1200px] gap-4 px-4 pt-4 pb-28 sm:px-6 lg:pb-10"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <header className="flex items-center gap-3">
          <IconTile icon={VaultIcon} tone="blue" />
          <div>
            <h1 className="text-base font-extrabold">Cổng đối soát</h1>
            <p className="text-xs font-semibold text-muted-foreground">Kiểm soát doanh thu</p>
          </div>
        </header>
        <TabsList
          aria-label="Màn hình đối soát"
          className="glass rounded-full p-1.5 group-data-horizontal/tabs:h-auto max-lg:fixed max-lg:inset-x-3 max-lg:bottom-3 max-lg:z-20 max-lg:grid max-lg:w-auto max-lg:grid-cols-4 max-lg:rounded-[28px]"
        >
          {TABS.map((tab) => (
            <TabsTrigger
              key={tab.id}
              value={tab.id}
              className="h-auto gap-2 rounded-full px-4 py-2 font-bold whitespace-normal text-muted-foreground data-active:bg-[linear-gradient(180deg,#5b66f2,#4049d6)]! data-active:text-white! max-lg:flex-col max-lg:gap-1 max-lg:rounded-2xl max-lg:px-1 max-lg:text-[11px] max-lg:leading-tight [&_svg]:size-5"
            >
              <tab.icon weight={activeTab === tab.id ? 'fill' : 'duotone'} aria-hidden="true" />
              {tab.label}
            </TabsTrigger>
          ))}
        </TabsList>
      </div>

      <main className="min-w-0">
        {selectedMerchant && (
          <section
            className="surface float mb-5 flex flex-wrap items-center gap-2 p-2.5"
            aria-label="Chọn cửa hàng"
          >
            <StorefrontIcon weight="duotone" className="ml-2 size-6 shrink-0 text-primary" aria-hidden="true" />
            <Label htmlFor="merchant-select" className="sr-only">
              Danh sách cửa hàng ({merchants.length})
            </Label>
            <Select value={selectedId} onValueChange={setSelectedId}>
              <SelectTrigger id="merchant-select" className="h-11! min-w-0 flex-1 basis-56 border-0 bg-muted px-4 font-bold sm:max-w-96">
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
                  className="h-11 font-mono text-xs"
                >
                  <PushPinIcon weight="bold" aria-hidden="true" />
                  {id}
                </Button>
              ))}
            </div>
            <p className="px-2 text-xs font-semibold text-muted-foreground sm:ml-auto">
              {BUSINESS_TYPE_LABEL[selectedMerchant.business_type] ?? selectedMerchant.business_type}
              {' · Số liệu đến 02/12/2026 23:59'}
            </p>
          </section>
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
          <WarningCircleIcon weight="bold" aria-hidden="true" />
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
