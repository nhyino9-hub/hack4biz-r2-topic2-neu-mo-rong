import type { Locale } from '../domain/types.ts'

export const NETWORK_ERROR_MESSAGE =
  'Không kết nối được máy chủ. Kiểm tra mạng rồi thử lại.'

const NO_PERMISSION_MESSAGE = 'Bạn không có quyền thực hiện thao tác này.'
const CONSENT_REQUIRED_MESSAGE =
  'Cửa hàng chưa đồng ý (hoặc đã thu hồi) quyền này. Chủ cửa hàng có thể cấp lại ở mục Hồ sơ & đồng ý.'

const VIETNAMESE_DIACRITIC_RE =
  /[ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúýĂăĐđĨĩŨũƠơƯư\u1EA0-\u1EF9]/

const FETCH_NETWORK_ERROR_MESSAGES = [
  'failed to fetch',
  'networkerror when attempting to fetch resource',
  'load failed',
  'fetch failed',
  'network connection was lost',
  'internet connection appears to be offline',
  NETWORK_ERROR_MESSAGE.toLowerCase(),
] as const

function formatApiErrorMessage(status: number, detail?: string): string {
  if (status === 401) {
    return 'Phiên đăng nhập không hợp lệ hoặc đã hết hạn. Vui lòng đăng nhập lại.'
  }
  if (status === 403) {
    const trimmedDetail = detail?.trim()
    if (trimmedDetail) {
      const lower = trimmedDetail.toLowerCase()
      if (lower.includes('rm role cannot')) {
        return NO_PERMISSION_MESSAGE
      }
      if (lower.includes('consent') || lower.includes('đồng ý')) {
        return CONSENT_REQUIRED_MESSAGE
      }
      if (VIETNAMESE_DIACRITIC_RE.test(trimmedDetail)) {
        return trimmedDetail
      }
    }
    return NO_PERMISSION_MESSAGE
  }
  if (status === 404) {
    return 'Không tìm thấy dữ liệu yêu cầu.'
  }
  if (status >= 500 && status <= 599) {
    return 'Máy chủ đang gặp sự cố. Vui lòng thử lại sau.'
  }
  const trimmed = detail?.trim()
  if (trimmed) {
    return trimmed
  }
  return 'Không thể tải dữ liệu. Vui lòng thử lại.'
}

export class ApiError extends Error {
  readonly status: number
  readonly url: string
  readonly detail?: string

  constructor(
    status: number,
    statusText: string,
    url: string,
    detail?: string,
  ) {
    void statusText
    super(formatApiErrorMessage(status, detail))
    this.name = 'ApiError'
    this.status = status
    this.url = url
    this.detail = detail
  }
}

export function isNetworkError(err: unknown): boolean {
  if (err instanceof ApiError) return false
  if (!(err instanceof TypeError)) return false
  const message = err.message.trim().toLowerCase()
  return FETCH_NETWORK_ERROR_MESSAGES.some((pattern) =>
    message.includes(pattern),
  )
}

/** Screens print `err.message`, so a lost connection must already carry the Vietnamese text. */
export function withNetworkErrorMessage(fetchImpl: typeof fetch): typeof fetch {
  return async (input, init) => {
    try {
      return await fetchImpl(input, init)
    } catch (err) {
      if (!isNetworkError(err)) throw err
      throw new TypeError(NETWORK_ERROR_MESSAGE, { cause: err })
    }
  }
}

const KNOWN_ERROR_TEXT_EN: Record<string, string> = {
  [NETWORK_ERROR_MESSAGE]:
    'Unable to reach the server. Check your connection and try again.',
  [NO_PERMISSION_MESSAGE]: 'You do not have permission to perform this action.',
  [CONSENT_REQUIRED_MESSAGE]:
    'This shop has not granted (or has revoked) this consent. The shop owner can re-enable it under Consent & Privacy.',
  'Phiên đăng nhập không hợp lệ hoặc đã hết hạn. Vui lòng đăng nhập lại.':
    'Your session is invalid or has expired. Please sign in again.',
  'Không tìm thấy dữ liệu yêu cầu.': 'Requested data was not found.',
  'Máy chủ đang gặp sự cố. Vui lòng thử lại sau.':
    'The server is having problems. Please try again later.',
  'Không thể tải dữ liệu. Vui lòng thử lại.':
    'Unable to load data. Please try again.',
  'Không thể tải danh sách cửa hàng.': 'Unable to load the shop list.',
  'Doanh nghiệp SME (company) bắt buộc áp dụng DUAL_CONTROL.':
    'SME businesses (company) must use DUAL_CONTROL.',
  'Vai trò RM VPBank không được xem danh sách người phê duyệt của cửa hàng.':
    'VPBank RM role cannot view the shop approver list.',
  'Đơn hàng đã đóng thủ công, không thể phê duyệt.':
    'This order was closed manually and cannot be approved.',
  'Đơn hàng đã được phê duyệt hoàn tất.':
    'This order has already been fully approved.',
  'Cần hoàn tất Bước 1 trước khi xác nhận Bước 2.':
    'Complete Step 1 before confirming Step 2.',
  'Bước 1 đã hoàn tất; vui lòng xác nhận Bước 2.':
    'Step 1 is already complete; please confirm Step 2.',
  'Người duyệt 2 phải khác Người duyệt 1 trong chính sách DUAL_CONTROL.':
    'Approver 2 must be different from Approver 1 under DUAL_CONTROL.',
  'Đơn hàng đã được đóng thủ công trước đó.':
    'This order was already closed manually.',
  'Đơn lệch vượt 1.000.000 ₫ yêu cầu xác nhận bước 2.':
    'Discrepancies over 1.000.000 ₫ require Step 2 confirmation.',
}

const ERROR_TEXT_PATTERNS_EN: ReadonlyArray<{
  pattern: RegExp
  format: (match: RegExpExecArray) => string
}> = [
  {
    pattern: /^Yêu cầu vận hành thất bại \(HTTP (\d+)\)\.$/,
    format: (m) => `Operations request failed (HTTP ${m[1]}).`,
  },
  {
    pattern: /^Không thể lưu trạng thái đồng ý \(HTTP (\d+)\)\.$/,
    format: (m) => `Unable to save consent status (HTTP ${m[1]}).`,
  },
  {
    pattern: /^Không thể gọi dịch vụ AI \(HTTP (\d+)\)\.$/,
    format: (m) => `Unable to reach the AI service (HTTP ${m[1]}).`,
  },
  {
    pattern: /^Lý do đóng thủ công cần tối thiểu (\d+) ký tự\.$/,
    format: (m) => `Manual close reason must be at least ${m[1]} characters.`,
  },
  {
    pattern: /^Lý do đóng thủ công không được vượt quá (\d+) ký tự\.$/,
    format: (m) => `Manual close reason cannot exceed ${m[1]} characters.`,
  },
  {
    pattern: /^Không được đóng thủ công đơn thuộc nhóm ([A-Z0-9_]+)\.$/,
    format: (m) => `Cannot close manually for root cause ${m[1]}.`,
  },
]

export function errorText(message: string, locale: Locale = 'vi'): string {
  if (locale !== 'en') return message
  const exact = KNOWN_ERROR_TEXT_EN[message]
  if (exact) return exact
  for (const { pattern, format } of ERROR_TEXT_PATTERNS_EN) {
    const match = pattern.exec(message)
    if (match) return format(match)
  }
  return message
}
