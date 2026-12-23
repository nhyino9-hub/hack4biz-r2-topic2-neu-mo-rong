import type { Locale } from './types.ts'

export interface CsvErrorRow {
  lineNumber: number
  recordId: string
  reason: string
}

export interface CsvCheckResult {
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

export interface CsvLineParseResult {
  fields: string[]
  error: string | null
}

export function parseCsvLine(
  line: string,
  locale: Locale = 'vi',
): CsvLineParseResult {
  const fields: string[] = []
  let current = ''
  let inQuotes = false
  let atFieldStart = true
  let afterClosingQuote = false

  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i]
    if (inQuotes) {
      if (ch === '"') {
        if (i + 1 < line.length && line[i + 1] === '"') {
          current += '"'
          i += 1
        } else {
          inQuotes = false
          afterClosingQuote = true
        }
      } else {
        current += ch
      }
    } else if (afterClosingQuote) {
      if (ch === ',') {
        fields.push(current)
        current = ''
        atFieldStart = true
        afterClosingQuote = false
      } else if (ch === ' ' || ch === '\t') {
        // tolerate trailing spaces after closing quote before comma
      } else {
        return {
          fields,
          error:
            locale === 'en'
              ? 'Invalid character right after closing quote'
              : 'Ký tự không hợp lệ ngay sau dấu ngoặc kép đóng',
        }
      }
    } else if (ch === '"' && atFieldStart) {
      inQuotes = true
      atFieldStart = false
    } else if (ch === ',') {
      fields.push(current)
      current = ''
      atFieldStart = true
    } else {
      current += ch
      atFieldStart = false
    }
  }

  if (inQuotes) {
    return {
      fields,
      error:
        locale === 'en' ? 'Unclosed quote' : 'Dấu ngoặc kép chưa được đóng',
    }
  }

  fields.push(current)
  return { fields, error: null }
}

export function parseCsvContent(
  rawText: string,
  fileName: string,
  fileSizeBytes: number,
  fileKindLabel: string,
  duplicateFileWarning: boolean,
  locale: Locale = 'vi',
): CsvCheckResult | { error: string } {
  const cleaned = rawText.replace(/^\uFEFF/, '')
  const rawLines = cleaned.split(/\r\n|\r|\n/)

  let headerIndex = -1
  for (let i = 0; i < rawLines.length; i += 1) {
    if (rawLines[i].trim().length > 0) {
      headerIndex = i
      break
    }
  }

  if (headerIndex === -1) {
    return {
      error:
        locale === 'en'
          ? 'CSV file is empty — no header or data rows.'
          : 'File CSV trống — không có dòng tiêu đề hay dữ liệu.',
    }
  }

  const parsedHeader = parseCsvLine(rawLines[headerIndex], locale)
  if (parsedHeader.error) {
    return {
      error:
        locale === 'en'
          ? `Header row syntax error: ${parsedHeader.error}.`
          : `Lỗi cú pháp dòng tiêu đề: ${parsedHeader.error}.`,
    }
  }
  const headerColumns = parsedHeader.fields.map((col) => col.trim())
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
    const parsed = parseCsvLine(line, locale)
    const lineNumber = i + 1

    if (parsed.error) {
      errorRows += 1
      if (firstErrors.length < 5) {
        firstErrors.push({
          lineNumber,
          recordId: '',
          reason: parsed.error,
        })
      }
      continue
    }

    const cols = parsed.fields
    const firstCol = (cols[0] ?? '').trim()
    const recordId =
      firstCol.length > 40 ? `${firstCol.slice(0, 39)}…` : firstCol

    if (cols.length !== expectedColCount) {
      errorRows += 1
      if (firstErrors.length < 5) {
        firstErrors.push({
          lineNumber,
          recordId,
          reason:
            locale === 'en'
              ? `Column count mismatch (found ${cols.length}, header has ${expectedColCount})`
              : `Sai số cột (có ${cols.length} cột, tiêu đề có ${expectedColCount} cột)`,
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
          reason:
            locale === 'en'
              ? `First column is empty (${cols.length}/${expectedColCount} columns)`
              : `Cột đầu tiên bị trống (${cols.length}/${expectedColCount} cột)`,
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
