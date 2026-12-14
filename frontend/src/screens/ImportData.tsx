import { useEffect, useRef, useState, type ChangeEvent, type DragEvent, type KeyboardEvent } from 'react'
import {
  CircleAlert,
  CircleCheck,
  Copy,
  FileSpreadsheet,
  Info,
  Trash2,
  TriangleAlert,
  Upload,
} from 'lucide-react'
import { ApiError, getOrders, type Merchant } from '../apiClient.ts'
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

const CARD_SURFACE =
  'rounded-[16px] border border-[#e3ede8] bg-white shadow-[0_1px_2px_rgb(0_0_0/0.04),0_8px_24px_-12px_rgb(16_80_60/0.12)]'

const intFormatter = new Intl.NumberFormat('vi-VN')

type FileKind = 'oms_orders' | 'bank_statement' | 'platform_settlement' | 'cod'

const FILE_KIND_OPTIONS: readonly { value: FileKind; label: string }[] = [
  { value: 'oms_orders', label: 'Đơn hàng OMS' },
  { value: 'bank_statement', label: 'Sao kê ngân hàng' },
  { value: 'platform_settlement', label: 'Đối soát sàn' },
  { value: 'cod', label: 'COD' },
]

interface CsvErrorRow {
  lineNumber: number
  recordId: string
  reason: string
}

interface CsvCheckResult {
  fileName: string
  fileSizeBytes: number
  fileKindLabel: string
  headerColumns: string[]
  totalRows: number
  validRows: number
  errorRows: number
  duplicateRows: number
  firstErrors: CsvErrorRow[]
  duplicateFileWarning: boolean
}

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

function parseCsvLine(line: string): string[] {
  const fields: string[] = []
  let current = ''
  let inQuotes = false

  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i]
    if (inQuotes) {
      if (ch === '"') {
        if (i + 1 < line.length && line[i + 1] === '"') {
          current += '"'
          i += 1
        } else {
          inQuotes = false
        }
      } else {
        current += ch
      }
    } else if (ch === '"') {
      inQuotes = true
    } else if (ch === ',') {
      fields.push(current)
      current = ''
    } else {
      current += ch
    }
  }

  fields.push(current)
  return fields
}

function parseCsvContent(
  rawText: string,
  fileName: string,
  fileSizeBytes: number,
  fileKindLabel: string,
  duplicateFileWarning: boolean,
): CsvCheckResult | { error: string } {
  const cleaned = rawText.replace(/^\uFEFF/, '')
  // shortcut: no multi-line quoted fields; upgrade when backend fixes the file template
  const rawLines = cleaned.split(/\r\n|\r|\n/)

  let headerIndex = -1
  for (let i = 0; i < rawLines.length; i += 1) {
    if (rawLines[i].trim().length > 0) {
      headerIndex = i
      break
    }
  }

  if (headerIndex === -1) {
    return { error: 'File CSV trống — không có dòng tiêu đề hay dữ liệu.' }
  }

  const headerColumns = parseCsvLine(rawLines[headerIndex]).map((col) => col.trim())
  const expectedColCount = headerColumns.length

  let totalRows = 0
  let validRows = 0
  let errorRows = 0
  let duplicateRows = 0
  const firstErrors: CsvErrorRow[] = []
  const seenFirstCols = new Set<string>()

  for (let i = headerIndex + 1; i < rawLines.length; i += 1) {
    const line = rawLines[i]
    if (line.trim().length === 0) continue

    totalRows += 1
    const cols = parseCsvLine(line)
    const firstCol = (cols[0] ?? '').trim()
    const recordId =
      firstCol.length > 40 ? `${firstCol.slice(0, 39)}…` : firstCol
    const lineNumber = i + 1

    if (cols.length !== expectedColCount) {
      errorRows += 1
      if (firstErrors.length < 5) {
        firstErrors.push({
          lineNumber,
          recordId,
          reason: `Sai số cột (có ${cols.length} cột, tiêu đề có ${expectedColCount} cột)`,
        })
      }
      continue
    }

    if (firstCol.length === 0) {
      errorRows += 1
      if (firstErrors.length < 5) {
        firstErrors.push({
          lineNumber,
          recordId: '',
          reason: `Cột đầu tiên bị trống (${cols.length}/${expectedColCount} cột)`,
        })
      }
      continue
    }

    if (seenFirstCols.has(firstCol)) {
      duplicateRows += 1
      continue
    }

    seenFirstCols.add(firstCol)
    validRows += 1
  }

  return {
    fileName,
    fileSizeBytes,
    fileKindLabel,
    headerColumns,
    totalRows,
    validRows,
    errorRows,
    duplicateRows,
    firstErrors,
    duplicateFileWarning,
  }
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

export function ImportData({ merchant }: { merchant: Merchant }) {
  const [existingOrderCount, setExistingOrderCount] = useState<number | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [notFound, setNotFound] = useState<boolean>(false)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [fileKind, setFileKind] = useState<FileKind>('oms_orders')
  const [isDragging, setIsDragging] = useState<boolean>(false)
  const [fileError, setFileError] = useState<string | null>(null)
  const [checkResult, setCheckResult] = useState<CsvCheckResult | null>(null)
  const [sessionFiles, setSessionFiles] = useState<string[]>(() =>
    Array.from(getSessionSet(merchant.merchant_id)),
  )

  const fileInputRef = useRef<HTMLInputElement | null>(null)
  const fileReadSeqRef = useRef<number>(0)

  useEffect(() => {
    return () => {
      fileReadSeqRef.current += 1
    }
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    getOrders(merchant.merchant_id, controller.signal)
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
  }, [merchant.merchant_id, retryCount])

  const selectedKindLabel =
    FILE_KIND_OPTIONS.find((opt) => opt.value === fileKind)?.label ??
    'Đơn hàng OMS'

  const processFile = (file: File) => {
    const requestId = ++fileReadSeqRef.current
    setFileError(null)

    const lowerName = file.name.toLowerCase()
    const isCsvName = lowerName.endsWith('.csv')
    if (!isCsvName) {
      setCheckResult(null)
      setFileError(
        `File "${file.name}" không đúng định dạng. Chỉ hỗ trợ file .csv (tối đa 5 MB).`,
      )
      return
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
      setCheckResult(null)
      setFileError(
        `File "${file.name}" có dung lượng ${formatFileSize(file.size)}, vượt quá giới hạn 5 MB.`,
      )
      return
    }

    if (file.size === 0) {
      setCheckResult(null)
      setFileError(`File "${file.name}" đang trống (0 byte).`)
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
        setFileError('Không thể đọc nội dung file CSV trên trình duyệt.')
      })
  }

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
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
    processFile(file)
  }

  const handleDropzoneKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      fileInputRef.current?.click()
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-[#12231d]">
            Nạp dữ liệu
          </h2>
          <p className="mt-0.5 text-sm text-[#6b7a74]">
            Định dạng file mẫu: chờ Backend chốt
          </p>
        </div>
        <MockNotice />
      </div>

      {/* Merchant current baseline status (loading / 404 / error / empty / count) */}
      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang kiểm tra dữ liệu hiện có của {merchant.merchant_id}...
          </CardContent>
        </Card>
      )}

      {!loading && notFound && (
        <Card role="status">
          <CardContent className="text-sm text-muted-foreground">
            Chưa có dữ liệu mock cho cửa hàng này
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
            <span>{loadError}</span>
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
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !notFound && !loadError && existingOrderCount !== null && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-[14px] border border-[#dceae3] bg-[#f4fbf8] px-4 py-2.5 text-xs text-[#2c3e37]">
          <span className="inline-flex items-center gap-2">
            <Info className="size-4 shrink-0 text-[#0e7a5a]" aria-hidden="true" />
            <span>
              Cửa hàng{' '}
              <strong className="font-semibold text-[#12231d]">
                {merchant.trade_name} ({merchant.merchant_id})
              </strong>{' '}
              {existingOrderCount === 0
                ? 'hiện chưa có đơn hàng nào trong hệ thống.'
                : `hiện có ${intFormatter.format(existingOrderCount)} đơn hàng mock đã đối soát.`}
            </span>
          </span>
          <span className="text-[#6b7a74]">
            Kiểm tra file chạy trực tiếp trên trình duyệt — chưa gửi lên máy chủ
          </span>
        </div>
      )}

      {/* Upload & File Kind Card */}
      <section
        aria-label="Chọn và kiểm tra file CSV"
        className={`${CARD_SURFACE} space-y-4 p-4 sm:p-5`}
      >
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-[minmax(0,260px)_1fr] sm:items-end">
          <div className="space-y-1.5">
            <Label
              htmlFor="import-file-kind"
              className="text-xs font-semibold text-[#455650]"
            >
              Loại file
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
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <p className="text-xs text-[#6b7a74]">
            Hỗ trợ file <span className="font-mono font-semibold text-[#12231d]">.csv</span>{' '}
            tối đa <strong className="font-semibold text-[#12231d]">5 MB</strong>. Dòng lỗi khi
            khác số cột tiêu đề hoặc trống cột đầu tiên; dòng trùng khi cột đầu tiên lặp lại.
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
          aria-label="Chọn file CSV để kiểm tra"
        />

        <div
          role="button"
          tabIndex={0}
          aria-label="Kéo thả file CSV vào đây hoặc nhấn Enter để chọn file từ máy tính"
          onClick={() => fileInputRef.current?.click()}
          onKeyDown={handleDropzoneKeyDown}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-[14px] border-2 border-dashed px-4 py-8 text-center transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#0e7a5a] ${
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
            Kéo thả file CSV vào đây hoặc bấm để chọn file
          </p>
          <p className="mt-1 text-xs text-[#6b7a74]">
            Loại đang chọn:{' '}
            <strong className="font-semibold text-[#0a5a43]">
              {selectedKindLabel}
            </strong>{' '}
            · Định dạng .csv · Tối đa 5 MB
          </p>
          <span className="mt-3 inline-flex items-center gap-1.5 rounded-full bg-[#0e7a5a] px-4 py-1.5 text-xs font-semibold text-white">
            <FileSpreadsheet className="size-3.5" aria-hidden="true" />
            Chọn file .csv
          </span>
        </div>

        {fileError && (
          <Alert
            variant="destructive"
            className="border-destructive/40 bg-destructive/5"
          >
            <CircleAlert aria-hidden="true" />
            <AlertDescription>{fileError}</AlertDescription>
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
              Nạp vào hệ thống
            </Button>
            <span
              id="import-api-pending-reason"
              className="inline-flex items-center gap-1.5 rounded-full border border-[#e3e7e5] bg-[#f4f7f6] px-3 py-1 text-xs font-medium text-[#455650]"
            >
              <Info className="size-3.5 shrink-0 text-[#6b7a74]" aria-hidden="true" />
              Chờ Backend mở API nhận file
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
              Xóa kết quả kiểm tra
            </Button>
          )}
        </div>
      </section>

      {/* Empty state before any file is picked */}
      {!checkResult && !fileError && (
        <section
          aria-label="Trạng thái kiểm tra file"
          className={`${CARD_SURFACE} p-5 text-sm text-[#6b7a74]`}
        >
          Chưa có file nào được kiểm tra. Chọn một file CSV ở trên để xem thống kê số dòng hợp lệ,
          dòng lỗi và dòng trùng ngay trên trình duyệt.
        </section>
      )}

      {/* Parsed CSV Result */}
      {checkResult && (
        <section
          aria-label="Kết quả kiểm tra file CSV"
          className={`${CARD_SURFACE} space-y-4 p-4 sm:p-5`}
        >
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div className="min-w-0">
              <h3 className="text-base font-semibold text-[#12231d]">
                Kết quả kiểm tra: <span className="font-mono">{checkResult.fileName}</span>
              </h3>
              <p className="mt-0.5 text-xs text-[#6b7a74]">
                Loại file: <strong className="text-[#12231d]">{checkResult.fileKindLabel}</strong> ·
                Dung lượng: <span className="tabular-nums">{formatFileSize(checkResult.fileSizeBytes)}</span> ·
                Số cột tiêu đề:{' '}
                <span className="tabular-nums">{checkResult.headerColumns.length}</span>
              </p>
            </div>
            <Badge
              variant="outline"
              className="border-[#bfe3d4] bg-[#f2fbf7] text-[#0a5a43]"
            >
              Đã kiểm tra trên trình duyệt
            </Badge>
          </div>

          {checkResult.duplicateFileWarning && (
            <Alert className="border-amber-300 bg-amber-50 text-amber-950">
              <TriangleAlert className="text-amber-700" aria-hidden="true" />
              <AlertDescription className="text-sm font-semibold text-amber-950">
                File này đã nạp trong phiên — không cộng đúp
              </AlertDescription>
            </Alert>
          )}

          {/* 4 Summary Metric Cards */}
          <dl
            aria-label="Thống kê dòng dữ liệu"
            className="grid grid-cols-2 gap-3 lg:grid-cols-4"
          >
            <div className="rounded-[12px] border border-[#e3ede8] bg-[#f8fcfa] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#52635c]">
                <FileSpreadsheet className="size-3.5 text-[#0e7a5a]" aria-hidden="true" />
                Tổng dòng
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#12231d] tabular-nums">
                {intFormatter.format(checkResult.totalRows)}
              </dd>
            </div>

            <div className="rounded-[12px] border border-[#ccebd9] bg-[#f2fbf7] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#0a5a43]">
                <CircleCheck className="size-3.5 text-[#0e7a5a]" aria-hidden="true" />
                Hợp lệ
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#0a5a43] tabular-nums">
                {intFormatter.format(checkResult.validRows)}
              </dd>
            </div>

            <div className="rounded-[12px] border border-[#f8d0d0] bg-[#fff5f5] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#b42318]">
                <CircleAlert className="size-3.5 text-[#b42318]" aria-hidden="true" />
                Lỗi
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#b42318] tabular-nums">
                {intFormatter.format(checkResult.errorRows)}
              </dd>
            </div>

            <div className="rounded-[12px] border border-[#f5deb8] bg-[#fffaf0] p-3.5">
              <dt className="flex items-center gap-1.5 text-xs font-medium text-[#9a4a0c]">
                <Copy className="size-3.5 text-[#b45309]" aria-hidden="true" />
                Trùng
              </dt>
              <dd className="mt-1 text-2xl font-bold text-[#9a4a0c] tabular-nums">
                {intFormatter.format(checkResult.duplicateRows)}
              </dd>
            </div>
          </dl>

          {checkResult.totalRows === 0 && (
            <p className="text-sm text-[#6b7a74]">
              File chỉ có dòng tiêu đề, không có dòng dữ liệu nào bên dưới.
            </p>
          )}

          {/* First 5 Error Rows */}
          {checkResult.errorRows > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-[#12231d]">
                Chi tiết dòng lỗi{' '}
                <span className="font-normal text-[#6b7a74]">
                  (hiển thị {checkResult.firstErrors.length} /{' '}
                  {intFormatter.format(checkResult.errorRows)} dòng lỗi đầu tiên)
                </span>
              </h4>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead scope="col" className="w-24">
                      Dòng số
                    </TableHead>
                    <TableHead scope="col">Mã bản ghi (cột đầu)</TableHead>
                    <TableHead scope="col">Nguyên nhân lỗi</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {checkResult.firstErrors.map((errRow) => (
                    <TableRow key={errRow.lineNumber}>
                      <TableCell className="font-mono font-semibold text-[#b42318] tabular-nums">
                        Dòng {errRow.lineNumber}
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
              <span>Không phát hiện dòng lỗi cấu trúc nào trong file này.</span>
            </div>
          )}
        </section>
      )}

      {/* Checked Files in Session */}
      {sessionFiles.length > 0 && (
        <section
          aria-label="Các file đã kiểm tra trong phiên"
          className={`${CARD_SURFACE} space-y-2 p-4`}
        >
          <h3 className="text-xs font-semibold tracking-wide text-[#52635c] uppercase">
            Các file đã kiểm tra trong phiên ({sessionFiles.length})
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
