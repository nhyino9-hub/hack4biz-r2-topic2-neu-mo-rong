import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  ApiError,
  isNetworkError,
  NETWORK_ERROR_MESSAGE,
  withNetworkErrorMessage,
} from './errors.ts'

describe('ApiError', () => {
  const sampleUrl = 'https://api.example.com/api/merchants/MCH-018/orders'

  it('preserves status, url, detail and never exposes url in message', () => {
    const err = new ApiError(
      403,
      'Forbidden',
      sampleUrl,
      'AI explanation consent is PENDING for MCH-018',
    )
    assert.equal(err.name, 'ApiError')
    assert.equal(err.status, 403)
    assert.equal(err.url, sampleUrl)
    assert.equal(err.detail, 'AI explanation consent is PENDING for MCH-018')
    assert.equal(err.message.includes('http'), false)
    assert.equal(err.message.includes(sampleUrl), false)
    assert.equal(err.message.includes('Hồ sơ & đồng ý'), true)
  })

  it('formats 401 as expired/invalid session in plain Vietnamese', () => {
    const err = new ApiError(401, 'Unauthorized', sampleUrl, 'Invalid token')
    assert.equal(err.message.includes(sampleUrl), false)
    assert.equal(err.message.includes('Phiên đăng nhập'), true)
    assert.equal(err.message.includes('đăng nhập lại'), true)
  })

  it('formats 403 RM role restriction as permission denied even when mentioning consent', () => {
    const err = new ApiError(
      403,
      'Forbidden',
      sampleUrl,
      'RM role cannot modify consent for MCH-018',
    )
    assert.equal(err.message.includes(sampleUrl), false)
    assert.equal(err.message.includes('không có quyền'), true)
    assert.equal(err.message.includes('Hồ sơ & đồng ý'), false)
  })

  it('formats 403 Vietnamese consent detail using Hồ sơ & đồng ý', () => {
    const err = new ApiError(
      403,
      'Forbidden',
      sampleUrl,
      'Cửa hàng chưa Đồng ý chia sẻ dữ liệu.',
    )
    assert.equal(err.message.includes('Hồ sơ & đồng ý'), true)
  })

  it('shows 403 Vietnamese detail directly when it explains a non-consent restriction', () => {
    const detail = 'Chỉ chủ cửa hàng mới được đóng hồ sơ thủ công.'
    const err = new ApiError(403, 'Forbidden', sampleUrl, detail)
    assert.equal(err.message, detail)
  })

  it('formats non-consent English 403 as permission denied', () => {
    const err = new ApiError(403, 'Forbidden', sampleUrl, 'Access denied')
    assert.equal(err.message.includes(sampleUrl), false)
    assert.equal(err.message.includes('không có quyền'), true)
    assert.equal(err.message.includes('Hồ sơ & đồng ý'), false)
  })

  it('formats 404 as not found', () => {
    const err = new ApiError(404, 'Not Found', sampleUrl, 'merchant not found')
    assert.equal(err.message.includes(sampleUrl), false)
    assert.equal(err.message.includes('Không tìm thấy dữ liệu'), true)
  })

  it('formats 5xx as server error', () => {
    for (const status of [500, 502, 503]) {
      const err = new ApiError(status, 'Server Error', sampleUrl, 'db down')
      assert.equal(err.message.includes(sampleUrl), false)
      assert.equal(err.message.includes('Máy chủ đang gặp sự cố'), true)
    }
  })

  it('keeps backend detail for 400/409/422 when present, otherwise uses general message', () => {
    const withDetail = new ApiError(
      422,
      'Unprocessable Entity',
      sampleUrl,
      'Lý do đóng hồ sơ phải từ 5 ký tự.',
    )
    assert.equal(withDetail.message, 'Lý do đóng hồ sơ phải từ 5 ký tự.')

    const withoutDetail = new ApiError(400, 'Bad Request', sampleUrl)
    assert.equal(withoutDetail.message.includes(sampleUrl), false)
    assert.equal(withoutDetail.message.includes('Không thể tải dữ liệu'), true)
  })
})

describe('withNetworkErrorMessage', () => {
  it('gives a lost connection the Vietnamese text and leaves other errors alone', async () => {
    const failWith = (err: unknown) =>
      withNetworkErrorMessage(() => Promise.reject(err))('/api/merchants')
    await assert.rejects(
      failWith(new TypeError('Failed to fetch')),
      (err: unknown) =>
        isNetworkError(err) && (err as Error).message === NETWORK_ERROR_MESSAGE,
    )
    const aborted = new DOMException('Aborted', 'AbortError')
    await assert.rejects(failWith(aborted), (err: unknown) => err === aborted)
  })
})

describe('isNetworkError', () => {
  it('detects browser and Node fetch TypeError failures', () => {
    assert.equal(isNetworkError(new TypeError('Failed to fetch')), true)
    assert.equal(
      isNetworkError(
        new TypeError('NetworkError when attempting to fetch resource.'),
      ),
      true,
    )
    assert.equal(isNetworkError(new TypeError('Load failed')), true)
    assert.equal(isNetworkError(new TypeError('fetch failed')), true)
    assert.equal(
      NETWORK_ERROR_MESSAGE,
      'Không kết nối được máy chủ. Kiểm tra mạng rồi thử lại.',
    )
  })

  it('does not treat programming TypeErrors as network failures', () => {
    assert.equal(
      isNetworkError(
        new TypeError("Cannot read properties of undefined (reading 'id')"),
      ),
      false,
    )
    assert.equal(isNetworkError(new TypeError('fn is not a function')), false)
    assert.equal(isNetworkError(new TypeError('Invalid URL')), false)
  })

  it('does not treat aborts, timeouts, ApiError, or non-TypeError values as network failures', () => {
    assert.equal(
      isNetworkError(new DOMException('Aborted', 'AbortError')),
      false,
    )
    assert.equal(
      isNetworkError(new DOMException('Timed out', 'TimeoutError')),
      false,
    )
    assert.equal(
      isNetworkError(new ApiError(503, 'Unavailable', '/api/merchants')),
      false,
    )
    assert.equal(isNetworkError(new Error('Generic error')), false)
    assert.equal(isNetworkError(null), false)
    assert.equal(isNetworkError('Failed to fetch'), false)
  })
})
