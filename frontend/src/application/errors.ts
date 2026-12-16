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
    const suffix = detail ? ` — ${detail}` : ''
    super(`Lỗi tải dữ liệu (${status} ${statusText}): ${url}${suffix}`)
    this.name = 'ApiError'
    this.status = status
    this.url = url
    this.detail = detail
  }
}
