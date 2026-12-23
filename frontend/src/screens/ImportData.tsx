import { useEffect, useRef, useState, type ChangeEvent, type DragEvent, type KeyboardEvent } from 'react'
import {
  CircleAlert,
  CircleCheck,
  Copy,
  DatabaseZap,
  FileSpreadsheet,
  Info,
  Lock,
  RotateCcw,
  ShieldCheck,
  Trash2,
  TriangleAlert,
  Upload,
} from 'lucide-react'
import { ApiError, errorText } from '@/application/errors'
import {
  useConsentStorage,
  useOperationsRepository,
  useRevenueRepository,
} from '@/di/context'
import { DEFAULT_AS_OF_DATE, formatIsoDateToVn } from '@/domain/approval'
import { t } from '@/domain/i18n'
import { formatVnd, rootCauseName } from '@/domain/rootCauses'
import type {
  Locale,
  Merchant,
  MerchantConsent,
  SimulatedOrder,
} from '@/domain/types'
import { parseCsvContent, type CsvCheckResult } from '@/domain/csvCheck'
import { MockNotice } from '@/components/MockNotice'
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024

const CARD_SURFACE = 'dosana-card border border-surface-border bg-card'

const intFormatter = new Intl.NumberFormat('vi-VN')

type FileKind = 'oms_orders' | 'bank_statement' | 'platform_settlement' | 'cod'

const FILE_KIND_OPTIONS: readonly {
  value: FileKind
  label: Record<Locale, string>
}[] = [
  { value: 'oms_orders', label: { vi: 'Đơn hàng OMS', en: 'OMS orders' } },
  {
    value: 'bank_statement',
    label: { vi: 'Sao kê ngân hàng', en: 'Bank statement' },
  },
  {
    value: 'platform_settlement',
    label: { vi: 'Đối soát sàn', en: 'Marketplace settlement' },
  },
  { value: 'cod', label: { vi: 'COD', en: 'COD' } },
]

const LOCAL_ERROR_EN: Record<string, string> = {
  'Không thể kiểm tra dữ liệu hiện có của cửa hàng.':
    'Unable to check existing shop data.',
  'Không thể chạy đồng bộ MCP giả lập.':
    'Unable to run simulated MCP sync.',
  'Không thể khôi phục dữ liệu MCP giả lập.':
    'Unable to reset simulated MCP data.',
  'Không thể đọc nội dung file CSV trên trình duyệt.':
    'Unable to read the CSV file in the browser.',
}

function formatImportError(message: string, locale: Locale): string {
  if (locale !== 'en') return message
  return LOCAL_ERROR_EN[message] ?? errorText(message, locale)
}

interface McpNoticeState {
  kind: 'sync' | 'reset'
  count: number
  asOfDate: string
}

const COPY = {
  vi: {
    pageTitle: 'Nạp dữ liệu',
    pageSubtitle: 'Định dạng file mẫu: chờ Backend chốt',
    loadingBaseline: (merchantId: string) =>
      `Đang kiểm tra dữ liệu hiện có của ${merchantId}...`,
    notFoundBaseline: 'Chưa có dữ liệu mock cho cửa hàng này',
    retryBtn: 'Thử lại',
    shopPrefix: 'Cửa hàng ',
    baselineZero: 'hiện chưa có đơn hàng nào trong hệ thống.',
    baselineCount: (count: number) =>
      `hiện có ${intFormatter.format(count)} đơn hàng mock đã đối soát.`,
    browserOnlyNote:
      'Kiểm tra file chạy trực tiếp trên trình duyệt — chưa gửi lên máy chủ',
    uploadSectionAria: 'Chọn và kiểm tra file CSV',
    fileKindLabel: 'Loại file',
    fileKindHintBefore: 'Hỗ trợ file ',
    fileKindHintMid: ' tối đa ',
    fileKindHintAfter:
      '. Dòng lỗi khi khác số cột tiêu đề hoặc trống cột đầu tiên; dòng trùng khi cột đầu tiên lặp lại.',
    fileInputAria: 'Chọn file CSV để kiểm tra',
    dropzoneAria:
      'Kéo thả file CSV vào đây hoặc nhấn Enter để chọn file từ máy tính',
    dropzoneTitle: 'Kéo thả file CSV vào đây hoặc bấm để chọn file',
    dropzoneSelectedPrefix: 'Loại đang chọn: ',
    dropzoneSelectedSuffix: ' · Định dạng .csv · Tối đa 5 MB',
    chooseFileBtn: 'Chọn file .csv',
    submitBtn: 'Nạp vào hệ thống',
    submitPendingReason: 'Chờ Backend mở API nhận file',
    clearResultBtn: 'Xóa kết quả kiểm tra',
    emptySectionAria: 'Trạng thái kiểm tra file',
    emptyPrompt:
      'Chưa có file nào được kiểm tra. Chọn một file CSV ở trên để xem thống kê số dòng hợp lệ, dòng lỗi và dòng trùng ngay trên trình duyệt.',
    resultSectionAria: 'Kết quả kiểm tra file CSV',
    resultHeadingPrefix: 'Kết quả kiểm tra: ',
    metaFileKind: 'Loại file: ',
    metaSize: ' · Dung lượng: ',
    metaHeaders: ' · Số cột tiêu đề: ',
    checkedBadge: 'Đã kiểm tra trên trình duyệt',
    duplicateFileWarning: 'File này đã nạp trong phiên — không cộng đúp',
    metricsAria: 'Thống kê dòng dữ liệu',
    metricTotal: 'Tổng dòng',
    metricValid: 'Hợp lệ',
    metricErrors: 'Lỗi',
    metricDuplicates: 'Trùng',
    headerOnlyNote:
      'File chỉ có dòng tiêu đề, không có dòng dữ liệu nào bên dưới.',
    errorDetailsTitle: 'Chi tiết dòng lỗi ',
    errorDetailsCount: (shown: number, total: number) =>
      `(hiển thị ${shown} / ${intFormatter.format(total)} dòng lỗi đầu tiên)`,
    colLineNumber: 'Dòng số',
    colRecordId: 'Mã bản ghi (cột đầu)',
    colErrorReason: 'Nguyên nhân lỗi',
    rowLabel: (lineNumber: number) => `Dòng ${lineNumber}`,
    noStructuralErrors:
      'Không phát hiện dòng lỗi cấu trúc nào trong file này.',
    mcpNoticeSync: (count: number, dateStr: string) =>
      `Đã đồng bộ thêm ${count} đơn giả lập cách ly (mốc dữ liệu mới: ${dateStr}).`,
    mcpNoticeReset: (count: number, dateStr: string) =>
      `Đã khôi phục sạch ${count} đơn giả lập và đưa mốc dữ liệu về ${dateStr}.`,
    mcpColOrderId: 'Mã đơn giả lập',
    mcpColChannel: 'Kênh',
    mcpColAsOfDate: 'Mốc ngày',
    mcpColRootCause: 'Nguyên nhân',
    mcpColExposure: 'Sai lệch mở',
    sessionFilesAria: 'Các file đã kiểm tra trong phiên',
    sessionFilesTitle: (count: number) =>
      `Các file đã kiểm tra trong phiên (${count})`,
    errWrongFormat: (fileName: string) =>
      `File "${fileName}" không đúng định dạng. Chỉ hỗ trợ file .csv (tối đa 5 MB).`,
    errTooLarge: (fileName: string, sizeLabel: string) =>
      `File "${fileName}" có dung lượng ${sizeLabel}, vượt quá giới hạn 5 MB.`,
    errEmptyFile: (fileName: string) =>
      `File "${fileName}" đang trống (0 byte).`,
    errReadFailed: 'Không thể đọc nội dung file CSV trên trình duyệt.',
  },
  en: {
    pageTitle: 'Import Data',
    pageSubtitle: 'Sample file format: pending Backend specification',
    loadingBaseline: (merchantId: string) =>
      `Checking existing data for ${merchantId}...`,
    notFoundBaseline: 'No sample data available for this shop yet',
    retryBtn: 'Retry',
    shopPrefix: 'Shop ',
    baselineZero: 'currently has no orders in the system.',
    baselineCount: (count: number) =>
      `currently has ${intFormatter.format(count)} reconciled sample ${count === 1 ? 'order' : 'orders'}.`,
    browserOnlyNote:
      'File validation runs directly in your browser — nothing is uploaded to the server',
    uploadSectionAria: 'Select and validate CSV file',
    fileKindLabel: 'File type',
    fileKindHintBefore: 'Supports ',
    fileKindHintMid: ' files up to ',
    fileKindHintAfter:
      '. A row is flagged as an error if its column count differs from the header or the first column is empty; a row is a duplicate if the first column repeats.',
    fileInputAria: 'Choose a CSV file to validate',
    dropzoneAria:
      'Drag and drop a CSV file here or press Enter to choose a file from your computer',
    dropzoneTitle: 'Drag and drop a CSV file here or click to browse',
    dropzoneSelectedPrefix: 'Selected type: ',
    dropzoneSelectedSuffix: ' · .csv format · Up to 5 MB',
    chooseFileBtn: 'Choose .csv file',
    submitBtn: 'Import into system',
    submitPendingReason: 'Waiting for Backend file upload API',
    clearResultBtn: 'Clear validation result',
    emptySectionAria: 'File validation status',
    emptyPrompt:
      'No file checked yet. Choose a CSV file above to preview valid, error, and duplicate row counts directly in your browser.',
    resultSectionAria: 'CSV file validation result',
    resultHeadingPrefix: 'Validation result: ',
    metaFileKind: 'File type: ',
    metaSize: ' · Size: ',
    metaHeaders: ' · Header columns: ',
    checkedBadge: 'Checked in browser',
    duplicateFileWarning:
      'This file was already checked in this session — not double-counted',
    metricsAria: 'Row count summary',
    metricTotal: 'Total rows',
    metricValid: 'Valid',
    metricErrors: 'Errors',
    metricDuplicates: 'Duplicates',
    headerOnlyNote:
      'The file only contains a header row with no data rows below it.',
    errorDetailsTitle: 'Error row details ',
    errorDetailsCount: (shown: number, total: number) =>
      `(showing first ${shown} of ${intFormatter.format(total)} error ${total === 1 ? 'row' : 'rows'})`,
    colLineNumber: 'Row',
    colRecordId: 'Record ID (first column)',
    colErrorReason: 'Error reason',
    rowLabel: (lineNumber: number) => `Row ${lineNumber}`,
    noStructuralErrors: 'No structural row errors detected in this file.',
    mcpNoticeSync: (count: number, dateStr: string) =>
      `Added ${count} isolated simulated ${count === 1 ? 'order' : 'orders'} (as_of_date: ${dateStr}).`,
    mcpNoticeReset: (count: number, dateStr: string) =>
      `Reset complete: removed ${count} simulated ${count === 1 ? 'order' : 'orders'} and restored as_of_date to ${dateStr}.`,
    mcpColOrderId: 'Simulated order ID',
    mcpColChannel: 'Channel',
    mcpColAsOfDate: 'As-of date',
    mcpColRootCause: 'Root cause',
    mcpColExposure: 'Open discrepancy',
    sessionFilesAria: 'Files checked in this session',
    sessionFilesTitle: (count: number) =>
      `Files checked in this session (${count})`,
    errWrongFormat: (fileName: string) =>
      `File "${fileName}" has an unsupported format. Only .csv files (up to 5 MB) are supported.`,
    errTooLarge: (fileName: string, sizeLabel: string) =>
      `File "${fileName}" is ${sizeLabel}, exceeding the 5 MB limit.`,
    errEmptyFile: (fileName: string) => `File "${fileName}" is empty (0 bytes).`,
    errReadFailed: 'Unable to read the CSV file in the browser.',
  },
} as const

// Remember checked file names across navigation switches within the browser session.
const sessionCheckedFilesByMerchant = new Map<string, Set<string>>()

function getSessionSet(merchantId: string): Set<string> {
  let set = sessionCheckedFilesByMerchant.get(merchantId)
  if (!set) {
    set = new Set<string>()
    sessionCheckedFilesByMerchant.set(merchantId, set)
  }
  return set
}

function formatFileSize(bytes: number): string {
  if (bytes >= 1024 * 1024) {
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
  }
  if (bytes >= 1024) {
    return `${Math.round(bytes / 1024)} KB`
  }
  return `${bytes} B`
}

export interface ImportDataProps {
  merchant: Merchant
  locale?: Locale
  asOfDate?: string
  consentVersion?: number
  onAsOfDateChange?: (asOfDate: string) => void
  onRequestDataConsent?: (onGranted?: () => void) => void
}

export function ImportData({
  merchant,
  locale = 'vi',
  asOfDate = DEFAULT_AS_OF_DATE,
  consentVersion = 0,
  onAsOfDateChange,
  onRequestDataConsent,
}: ImportDataProps) {
  const revenueRepo = useRevenueRepository()
  const opsRepo = useOperationsRepository()
  const consentStorage = useConsentStorage()
  const [existingOrderCount, setExistingOrderCount] = useState<number | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [apiConsent, setApiConsent] = useState<MerchantConsent | null>(null)
  const [consentLoaded, setConsentLoaded] = useState<boolean>(false)
  const [consentLoadFailed, setConsentLoadFailed] = useState<boolean>(false)
  const [, setConsentTick] = useState<number>(0)

  const [fileKind, setFileKind] = useState<FileKind>('oms_orders')
  const [isDragging, setIsDragging] = useState<boolean>(false)
  const [fileError, setFileError] = useState<string | null>(null)
  const [checkResult, setCheckResult] = useState<CsvCheckResult | null>(null)
  const [sessionFiles, setSessionFiles] = useState<string[]>(() =>
    Array.from(getSessionSet(merchant.merchant_id)),
  )

  const [simOrders, setSimOrders] = useState<SimulatedOrder[]>([])
  const [mcpBusy, setMcpBusy] = useState<'sync' | 'reset' | null>(null)
  const [mcpNotice, setMcpNotice] = useState<McpNoticeState | null>(null)
  const [mcpError, setMcpError] = useState<string | null>(null)

  const fileInputRef = useRef<HTMLInputElement | null>(null)
  const fileReadSeqRef = useRef<number>(0)

  useEffect(() => {
    const controller = new AbortController()
    revenueRepo
      .getConsent(merchant.merchant_id, controller.signal)
      .then((data) => {
        if (controller.signal.aborted) return
        setApiConsent(data)
        setConsentLoadFailed(false)
        setConsentLoaded(true)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setApiConsent(null)
        const isMissing = err instanceof ApiError && err.status === 404
        setConsentLoadFailed(!isMissing)
        setConsentLoaded(true)
      })
    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, consentVersion, retryCount])

  useEffect(() => {
    return consentStorage.subscribe(merchant.merchant_id, () =>
      setConsentTick((n) => n + 1),
    )
  }, [consentStorage, merchant.merchant_id])

  const resolvedConsent = consentStorage.resolve(
    merchant.merchant_id,
    apiConsent,
    revenueRepo.isLiveMode(),
  )
  const dataConsentAllowed =
    consentLoaded &&
    !consentLoadFailed &&
    apiConsent?.status !== 'REVOKED' &&
    resolvedConsent.data_processing

  useEffect(() => {
    return () => {
      fileReadSeqRef.current += 1
    }
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    revenueRepo
      .getOrders(merchant.merchant_id, controller.signal)
      .then((orders) => {
        setExistingOrderCount(orders.length)
        setNotFound(false)
        setLoadError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setExistingOrderCount(null)
        if (err instanceof ApiError && err.status === 404) {
          setNotFound(true)
          setLoadError(null)
          return
        }
        setNotFound(false)
        setLoadError(
          err instanceof Error
            ? err.message
            : 'Không thể kiểm tra dữ liệu hiện có của cửa hàng.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [revenueRepo, merchant.merchant_id, retryCount])

  useEffect(() => {
    const controller = new AbortController()
    opsRepo
      .listSimulatedOrders(merchant.merchant_id, controller.signal)
      .then((rows) => {
        if (!controller.signal.aborted) {
          setSimOrders(rows)
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setSimOrders([])
        }
      })
    return () => controller.abort()
  }, [opsRepo, merchant.merchant_id])

  const handleMcpSync = async () => {
    if (mcpBusy !== null) return
    setMcpBusy('sync')
    setMcpError(null)
    setMcpNotice(null)
    try {
      const result = await opsRepo.runMcpSync(merchant.merchant_id, {
        channel_code: merchant.channels[0],
      })
      setSimOrders(result.orders)
      onAsOfDateChange?.(result.as_of_date)
      setMcpNotice({
        kind: 'sync',
        count: result.added_count,
        asOfDate: result.as_of_date,
      })
    } catch (err: unknown) {
      setMcpError(
        err instanceof Error
          ? err.message
          : 'Không thể chạy đồng bộ MCP giả lập.',
      )
    } finally {
      setMcpBusy(null)
    }
  }

  const handleMcpReset = async () => {
    if (mcpBusy !== null) return
    setMcpBusy('reset')
    setMcpError(null)
    setMcpNotice(null)
    try {
      const result = await opsRepo.resetMcpSync(merchant.merchant_id)
      setSimOrders([])
      onAsOfDateChange?.(result.as_of_date)
      setMcpNotice({
        kind: 'reset',
        count: result.removed_count,
        asOfDate: result.as_of_date,
      })
    } catch (err: unknown) {
      setMcpError(
        err instanceof Error
          ? err.message
          : 'Không thể khôi phục dữ liệu MCP giả lập.',
      )
    } finally {
      setMcpBusy(null)
    }
  }

  const c = COPY[locale]

  const selectedKindLabel =
    FILE_KIND_OPTIONS.find((opt) => opt.value === fileKind)?.label[locale] ??
    FILE_KIND_OPTIONS[0].label[locale]

  const processFile = (file: File) => {
    const requestId = ++fileReadSeqRef.current
    setFileError(null)

    const lowerName = file.name.toLowerCase()
    const isCsvName = lowerName.endsWith('.csv')
    if (!isCsvName) {
      setCheckResult(null)
      setFileError(c.errWrongFormat(file.name))
      return
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
      setCheckResult(null)
      setFileError(c.errTooLarge(file.name, formatFileSize(file.size)))
      return
    }

    if (file.size === 0) {
      setCheckResult(null)
      setFileError(c.errEmptyFile(file.name))
      return
    }

    const sessionSet = getSessionSet(merchant.merchant_id)
    const alreadyChecked = sessionSet.has(file.name)

    file
      .text()
      .then((text) => {
        if (requestId !== fileReadSeqRef.current) return
        const parsed = parseCsvContent(
          text,
          file.name,
          file.size,
          selectedKindLabel,
          alreadyChecked,
          locale,
        )
        if ('error' in parsed) {
          setCheckResult(null)
          setFileError(parsed.error)
          return
        }
        if (!alreadyChecked) {
          sessionSet.add(file.name)
          setSessionFiles(Array.from(sessionSet))
        }
        setCheckResult(parsed)
      })
      .catch(() => {
        if (requestId !== fileReadSeqRef.current) return
        setCheckResult(null)
        setFileError(c.errReadFailed)
      })
  }

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    if (!dataConsentAllowed) {
      onRequestDataConsent?.(() => processFile(file))
      return
    }
    processFile(file)
  }

  const handleDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    if (!isDragging) setIsDragging(true)
  }

  const handleDragLeave = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.currentTarget.contains(e.relatedTarget as Node | null)) return
    setIsDragging(false)
  }

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)
    const file = e.dataTransfer.files?.[0]
    if (!file) return
    if (!dataConsentAllowed) {
      onRequestDataConsent?.(() => processFile(file))
      return
    }
    processFile(file)
  }

  const handleDropzoneActivate = () => {
    if (!dataConsentAllowed) {
      onRequestDataConsent?.(() => {
        fileInputRef.current?.click()
      })
      return
    }
    fileInputRef.current?.click()
  }

  const handleDropzoneKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      handleDropzoneActivate()
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-[#12231d]">
            {c.pageTitle}
          </h2>
          <p className="mt-0.5 text-sm text-[#6b7a74]">{c.pageSubtitle}</p>
        </div>
        <MockNotice locale={locale} />
      </div>

      {/* Merchant current baseline status (loading / 404 / error / empty / count) */}
      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            {c.loadingBaseline(merchant.merchant_id)}
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            {c.notFoundBaseline}
          </CardContent>
        </Card>
      )}

      {!loading && loadError && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{formatImportError(loadError, locale)}</span>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => {
                setLoading(true)
                setNotFound(false)
                setLoadError(null)
                setRetryCount((n) => n + 1)
              }}
            >
              {c.retryBtn}
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !loadError && existingOrderCount !== null && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-[0.875rem] border border-[#dceae3] bg-[#f4fbf8] px-4 py-2.5 text-xs text-[#2c3e37]">
          <span className="inline-flex items-center gap-2">
            <Info className="size-4 shrink-0 text-[#0e7a5a]" aria-hidden="true" />
            <span>
              {c.shopPrefix}
              <strong className="font-semibold text-[#12231d]">
                {merchant.trade_name} ({merchant.merchant_id})
              </strong>{' '}
              {existingOrderCount === 0
                ? c.baselineZero
                : c.baselineCount(existingOrderCount)}
            </span>
          </span>
          <span className="text-[#6b7a74]">{c.browserOnlyNote}</span>
        </div>
      )}

      {/* Purpose-Separated Consent Gate Banner (data_processing) */}
      {consentLoaded && !dataConsentAllowed && (
        <Alert className="border-status-warning-fg/30 bg-status-warning-bg text-status-warning-fg">
          <Lock className="size-4 shrink-0" aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-2 text-xs font-medium">
            <span>{t(locale, 'import.consentBanner')}</span>
            {onRequestDataConsent && (
              <Button
                type="button"
                size="xs"
                variant="outline"
                onClick={() => onRequestDataConsent()}
                className="rounded-full border-surface-border bg-card text-ink hover:bg-surface-hover"
              >
                {t(locale, 'import.consentGrantBtn')}
              </Button>
            )}
          </AlertDescription>
        </Alert>
      )}
      {consentLoaded && dataConsentAllowed && (
        <div className="inline-flex items-center gap-1.5 rounded-full border border-surface-border bg-status-success-bg px-3 py-1 text-xs font-semibold text-status-success-fg">
          <ShieldCheck className="size-3.5 shrink-0" aria-hidden="true" />
          <span>{t(locale, 'import.consentGrantedBadge')}</span>
        </div>
      )}

      {/* Upload & File Kind Card */}
      <section
        aria-label={c.uploadSectionAria}
        className={`${CARD_SURFACE} space-y-4 p-4 sm:p-5`}
      >
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-[minmax(0,16.25rem)_1fr] sm:items-end">
          <div className="space-y-1.5">
            <Label
              htmlFor="import-file-kind"
              className="text-xs font-semibold text-[#455650]"
            >
              {c.fileKindLabel}
            </Label>
            <Select
              value={fileKind}
              onValueChange={(val) => setFileKind(val as FileKind)}
            >
              <SelectTrigger
                id="import-file-kind"
                className="h-9 w-full rounded-lg border-[#cfe0d8] bg-white text-[#12231d]"
              >
                <SelectValue />
              </SelectTrigger>
              <SelectContent position="popper">
                {FILE_KIND_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label[locale]}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <p className="text-xs text-[#6b7a74]">
            {c.fileKindHintBefore}
            <span className="font-mono font-semibold text-[#12231d]">.csv</span>
            {c.fileKindHintMid}
            <strong className="font-semibold text-[#12231d]">5 MB</strong>
            {c.fileKindHintAfter}
          </p>
        </div>

        <input
          ref={fileInputRef}
          id="import-csv-input"
          type="file"
          accept=".csv,text/csv"
          tabIndex={-1}
          onChange={handleFileChange}
          className="sr-only"
          aria-label={c.fileInputAria}
        />

        <div
          role="button"
          tabIndex={0}
          aria-label={c.dropzoneAria}
          onClick={handleDropzoneActivate}
          onKeyDown={handleDropzoneKeyDown}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-[0.875rem] border-2 border-dashed px-4 py-8 text-center transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#0e7a5a] ${
            isDragging
              ? 'border-[#0e7a5a] bg-[#e6f6ef]'
              : 'border-[#c5dcd2] bg-[#f8fcfa] hover:border-[#0e7a5a] hover:bg-[#eff9f4]'
          }`}
        >
          <span
            className="flex size-11 items-center justify-center rounded-full bg-[#dcf4ea] text-[#0e7a5a]"
            aria-hidden="true"
          >
            <Upload className="size-5" strokeWidth={1.9} />
          </span>
          <p className="mt-3 text-sm font-semibold text-[#12231d]">
            {c.dropzoneTitle}
          </p>
          <p className="mt-1 text-xs text-[#6b7a74]">
            {c.dropzoneSelectedPrefix}
            <strong className="font-semibold text-[#0a5a43]">
              {selectedKindLabel}
            </strong>
            {c.dropzoneSelectedSuffix}
          </p>
          <span className="mt-3 inline-flex items-center gap-1.5 rounded-full bg-[#0e7a5a] px-4 py-1.5 text-xs font-semibold text-white">
            <FileSpreadsheet className="size-3.5" aria-hidden="true" />
            {c.chooseFileBtn}
          </span>
        </div>

        {fileError && (
          <Alert
            variant="destructive"
            className="border-destructive/40 bg-destructive/5"
          >
            <CircleAlert aria-hidden="true" />
            <AlertDescription>
              {formatImportError(fileError, locale)}
            </AlertDescription>
          </Alert>
        )}

        {/* Action bar: disabled submit button with visible reason */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#edf2f0] pt-4">
          <div className="flex flex-wrap items-center gap-2.5">
            <Button
              type="button"
              disabled
              aria-describedby="import-api-pending-reason"
              className="rounded-full bg-[#0e7a5a] px-5 text-white hover:bg-[#0a5a43]"
            >
              {c.submitBtn}
            </Button>
            <span
              id="import-api-pending-reason"
              className="inline-flex items-center gap-1.5 rounded-full border border-[#e3e7e5] bg-[#f4f7f6] px-3 py-1 text-xs font-medium text-[#455650]"
            >
              <Info className="size-3.5 shrink-0 text-[#6b7a74]" aria-hidden="true" />
              {c.submitPendingReason}
            </span>
          </div>

          {checkResult && (
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="rounded-full"
              onClick={() => {
                fileReadSeqRef.current += 1
                setCheckResult(null)
                setFileError(null)
              }}
            >
              <Trash2 className="size-3.5" aria-hidden="true" />
              {c.clearResultBtn}
            </Button>
          )}
        </div>
      </section>

      {/* Empty state before any file is picked */}
      {!checkResult && !fileError && (
        <section
          aria-label={c.emptySectionAria}
          className={`${CARD_SURFACE} p-5 text-sm text-[#6b7a74]`}
        >
          {c.emptyPrompt}
        </section>
      )}

      {/* Parsed CSV Result */}
      {checkResult && (
        <section
          aria-label={c.resultSectionAria}
          className={`${CARD_SURFACE} space-y-4 p-4 sm:p-5`}
        >
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div className="min-w-0">
              <h3 className="text-base font-semibold text-[#12231d]">
                {c.resultHeadingPrefix}
                <span className="font-mono">{checkResult.fileName}</span>
              </h3>
              <p className="mt-0.5 text-xs text-[#6b7a74]">
                {c.metaFileKind}
                <strong className="text-[#12231d]">
                  {checkResult.fileKindLabel}
                </strong>
                {c.metaSize}
                <span className="tabular-nums">
                  {formatFileSize(checkResult.fileSizeBytes)}
                </span>
                {c.metaHeaders}
                <span className="tabular-nums">
                  {checkResult.headerColumns.length}
                </span>
              </p>
            </div>
            <Badge
              variant="outline"
              className="border-[#bfe3d4] bg-[#f2fbf7] text-[#0a5a43]"
            >
              {c.checkedBadge}
            </Badge>
          </div>

          {checkResult.duplicateFileWarning && (
            <Alert className="border-amber-300 bg-amber-50 text-amber-950">
              <TriangleAlert className="text-amber-700" aria-hidden="true" />
              <AlertDescription className="text-sm font-semibold text-amber-950">
                {c.duplicateFileWarning}
              </AlertDescription>
            </Alert>
          )}

          {/* 4 Summary Metric Cards */}
          <dl
            aria-label={c.metricsAria}
            className="grid grid-cols-2 gap-3 lg:grid-cols-4"
          >
            <div className="rounded-[0.75rem] border border-[#e3ede8] bg-[#f8fcfa] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#52635c]">
                <FileSpreadsheet className="size-3.5 text-[#0e7a5a]" aria-hidden="true" />
                {c.metricTotal}
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#12231d] tabular-nums">
                {intFormatter.format(checkResult.totalRows)}
              </dd>
            </div>

            <div className="rounded-[0.75rem] border border-[#ccebd9] bg-[#f2fbf7] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#0a5a43]">
                <CircleCheck className="size-3.5 text-[#0e7a5a]" aria-hidden="true" />
                {c.metricValid}
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#0a5a43] tabular-nums">
                {intFormatter.format(checkResult.validRows)}
              </dd>
            </div>

            <div className="rounded-[0.75rem] border border-[#f8d0d0] bg-[#fff5f5] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#b42318]">
                <CircleAlert className="size-3.5 text-[#b42318]" aria-hidden="true" />
                {c.metricErrors}
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#b42318] tabular-nums">
                {intFormatter.format(checkResult.errorRows)}
              </dd>
            </div>

            <div className="rounded-[0.75rem] border border-[#f5deb8] bg-[#fffaf0] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#9a4a0c]">
                <Copy className="size-3.5 text-[#b45309]" aria-hidden="true" />
                {c.metricDuplicates}
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#9a4a0c] tabular-nums">
                {intFormatter.format(checkResult.duplicateRows)}
              </dd>
            </div>
          </dl>

          {checkResult.totalRows === 0 && (
            <p className="text-sm text-[#6b7a74]">{c.headerOnlyNote}</p>
          )}

          {/* First 5 Error Rows */}
          {checkResult.errorRows > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-[#12231d]">
                {c.errorDetailsTitle}
                <span className="font-normal text-[#6b7a74]">
                  {c.errorDetailsCount(
                    checkResult.firstErrors.length,
                    checkResult.errorRows,
                  )}
                </span>
              </h4>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead scope="col" className="w-24">
                      {c.colLineNumber}
                    </TableHead>
                    <TableHead scope="col">{c.colRecordId}</TableHead>
                    <TableHead scope="col">{c.colErrorReason}</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {checkResult.firstErrors.map((errRow) => (
                    <TableRow key={errRow.lineNumber}>
                      <TableCell className="font-mono font-semibold text-[#b42318] tabular-nums">
                        {c.rowLabel(errRow.lineNumber)}
                      </TableCell>
                      <TableCell className="font-mono text-xs text-[#12231d]">
                        {errRow.recordId || '—'}
                      </TableCell>
                      <TableCell className="whitespace-normal text-[#12231d]">
                        {errRow.reason}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}

          {checkResult.totalRows > 0 && checkResult.errorRows === 0 && (
            <div className="flex items-center gap-2 rounded-lg border border-[#ccebd9] bg-[#f2fbf7] px-3.5 py-2.5 text-sm text-[#0a5a43]">
              <CircleCheck className="size-4 shrink-0" aria-hidden="true" />
              <span>{c.noStructuralErrors}</span>
            </div>
          )}
        </section>
      )}

      {/* Isolated MCP Mock Sync & Reset Panel */}
      <section
        aria-label={t(locale, 'mcp.title')}
        className={`${CARD_SURFACE} space-y-3.5 p-4 sm:p-5`}
      >
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0 space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <span
                aria-hidden="true"
                className="inline-flex size-8 items-center justify-center rounded-xl bg-status-info-bg text-status-info-fg"
              >
                <DatabaseZap className="size-4" strokeWidth={2} />
              </span>
              <h3 className="text-[0.9375rem] font-semibold text-ink">
                {t(locale, 'mcp.title')}
              </h3>
              <Badge
                variant="outline"
                className="border-surface-border bg-status-info-bg text-[0.6875rem] font-semibold text-status-info-fg"
              >
                {t(locale, 'mcp.isolatedBadge')}
              </Badge>
            </div>
            <p className="text-xs text-ink-muted">{t(locale, 'mcp.subtitle')}</p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button
              type="button"
              size="sm"
              disabled={mcpBusy !== null}
              onClick={() => void handleMcpSync()}
              className="rounded-full"
            >
              <DatabaseZap className="size-3.5" aria-hidden="true" />
              <span>
                {mcpBusy === 'sync'
                  ? t(locale, 'mcp.syncingBtn')
                  : t(locale, 'mcp.syncBtn')}
              </span>
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={mcpBusy !== null || simOrders.length === 0}
              onClick={() => void handleMcpReset()}
              className="rounded-full border-surface-border"
            >
              <RotateCcw className="size-3.5" aria-hidden="true" />
              <span>
                {mcpBusy === 'reset'
                  ? t(locale, 'mcp.resettingBtn')
                  : t(locale, 'mcp.resetBtn')}
              </span>
            </Button>
          </div>
        </div>

        <dl className="grid grid-cols-2 gap-3 sm:max-w-md">
          <div className="rounded-xl border border-surface-border-subtle bg-surface-subtle p-3">
            <dt className="text-[0.71875rem] font-medium text-ink-muted">
              {t(locale, 'mcp.currentAsOf')}
            </dt>
            <dd className="mt-0.5 font-mono text-base font-bold text-ink tabular-nums">
              {formatIsoDateToVn(asOfDate)}
            </dd>
          </div>
          <div className="rounded-xl border border-surface-border-subtle bg-surface-subtle p-3">
            <dt className="text-[0.71875rem] font-medium text-ink-muted">
              {t(locale, 'mcp.simulatedCount')}
            </dt>
            <dd className="mt-0.5 text-base font-bold text-brand-dark tabular-nums">
              {intFormatter.format(simOrders.length)}
            </dd>
          </div>
        </dl>

        {mcpError && (
          <Alert variant="destructive" className="border-destructive/40 bg-card">
            <CircleAlert aria-hidden="true" />
            <AlertDescription className="text-xs">
              {formatImportError(mcpError, locale)}
            </AlertDescription>
          </Alert>
        )}
        {mcpNotice && (
          <Alert
            role="status"
            aria-live="polite"
            className="border-surface-border bg-status-success-bg text-status-success-fg"
          >
            <CircleCheck className="size-4" aria-hidden="true" />
            <AlertDescription className="text-xs font-medium">
              {mcpNotice.kind === 'sync'
                ? c.mcpNoticeSync(
                    mcpNotice.count,
                    formatIsoDateToVn(mcpNotice.asOfDate),
                  )
                : c.mcpNoticeReset(
                    mcpNotice.count,
                    formatIsoDateToVn(mcpNotice.asOfDate),
                  )}
            </AlertDescription>
          </Alert>
        )}

        {simOrders.length === 0 ? (
          <p className="text-xs text-ink-muted">{t(locale, 'mcp.emptySim')}</p>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead scope="col">{c.mcpColOrderId}</TableHead>
                <TableHead scope="col">{c.mcpColChannel}</TableHead>
                <TableHead scope="col">{c.mcpColAsOfDate}</TableHead>
                <TableHead scope="col">{c.mcpColRootCause}</TableHead>
                <TableHead scope="col" className="text-right">
                  {c.mcpColExposure}
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {simOrders.slice(-6).map((sim) => (
                <TableRow key={sim.order_id}>
                  <TableCell className="font-mono text-xs font-semibold text-ink tabular-nums">
                    {sim.order_id}
                  </TableCell>
                  <TableCell className="font-mono text-xs">{sim.channel_code}</TableCell>
                  <TableCell className="font-mono text-xs tabular-nums">
                    {formatIsoDateToVn(sim.as_of_date)}
                  </TableCell>
                  <TableCell className="text-xs">
                    {rootCauseName(sim.root_cause_code, locale)}
                  </TableCell>
                  <TableCell className="text-right text-xs font-semibold tabular-nums">
                    {formatVnd(sim.open_exposure_vnd)}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </section>

      {/* Checked Files in Session */}
      {sessionFiles.length > 0 && (
        <section
          aria-label={c.sessionFilesAria}
          className={`${CARD_SURFACE} space-y-2 p-4`}
        >
          <h3 className="text-xs font-semibold tracking-wide text-[#52635c] uppercase">
            {c.sessionFilesTitle(sessionFiles.length)}
          </h3>
          <ul className="flex flex-wrap gap-2">
            {sessionFiles.map((name) => (
              <li key={name}>
                <Badge
                  variant="outline"
                  className="border-[#d3e5dd] bg-[#f6fbf9] font-mono text-xs text-[#12231d]"
                >
                  {name}
                </Badge>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  )
}
