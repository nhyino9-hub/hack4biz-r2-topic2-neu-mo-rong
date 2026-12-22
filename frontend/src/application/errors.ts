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
