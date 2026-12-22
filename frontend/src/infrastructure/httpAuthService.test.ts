import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { ApiError, isNetworkError } from '../application/errors.ts'
import { HttpAuthService, LOGIN_TIMEOUT_MS } from './httpAuthService.ts'

function createHangingFetch(): typeof fetch {
  return ((_url: string | URL | Request, init?: RequestInit) =>
    new Promise<Response>((_resolve, reject) => {
      const sig = init?.signal
      if (!sig) return
      if (sig.aborted) {
        reject(sig.reason)
        return
      }
      sig.addEventListener(
        'abort',
        () => {
          reject(sig.reason)
        },
        { once: true },
      )
    })) as typeof fetch
}

describe('HttpAuthService', () => {
  it('uses a 90-second default timeout for login requests', () => {
    assert.equal(LOGIN_TIMEOUT_MS, 90_000)
  })

  it('times out loginDemo with TimeoutError when the server never responds', async () => {
    const service = new HttpAuthService(
      'https://api.example.com/api',
      createHangingFetch(),
      25,
    )

    await assert.rejects(
      () => service.loginDemo('merchant_owner'),
      (err: unknown) =>
        err instanceof Error &&
        err.name === 'TimeoutError' &&
        !isNetworkError(err),
    )
  })

  it('times out loginGoogle with TimeoutError when the server never responds', async () => {
    const service = new HttpAuthService(
      'https://api.example.com/api',
      createHangingFetch(),
      25,
    )

    await assert.rejects(
      () => service.loginGoogle('a.b.c', 'merchant_owner'),
      (err: unknown) =>
        err instanceof DOMException &&
        err.name === 'TimeoutError' &&
        !isNetworkError(err),
    )
  })

  it('times out with TimeoutError when the response body never finishes', async () => {
    const hangingBodyFetch = (async () =>
      ({
        ok: true,
        status: 200,
        statusText: 'OK',
        json: () => new Promise<unknown>(() => {}),
      }) as Response) as typeof fetch
    const service = new HttpAuthService(
      'https://api.example.com/api',
      hangingBodyFetch,
      25,
    )

    await assert.rejects(
      () => service.loginDemo('merchant_owner'),
      (err: unknown) =>
        err instanceof DOMException &&
        err.name === 'TimeoutError' &&
        !isNetworkError(err),
    )
  })

  it('combines caller AbortSignal with timeout so caller abort wins immediately', async () => {
    const service = new HttpAuthService(
      'https://api.example.com/api',
      createHangingFetch(),
      500,
    )
    const controller = new AbortController()
    const promise = service.loginDemo('merchant_owner', controller.signal)
    controller.abort()

    await assert.rejects(
      () => promise,
      (err: unknown) =>
        err instanceof DOMException &&
        err.name === 'AbortError' &&
        !isNetworkError(err),
    )
  })

  it('rejects immediately with AbortError when signal is already aborted before the call', async () => {
    let fetchCalled = false
    const spyFetch = (async () => {
      fetchCalled = true
      return new Response('{}', { status: 200 })
    }) as typeof fetch
    const service = new HttpAuthService(
      'https://api.example.com/api',
      spyFetch,
      500,
    )
    const controller = new AbortController()
    controller.abort()

    await assert.rejects(
      () => service.loginDemo('merchant_owner', controller.signal),
      (err: unknown) =>
        err instanceof DOMException &&
        err.name === 'AbortError' &&
        !isNetworkError(err),
    )
    assert.equal(fetchCalled, false)
  })

  it('propagates fetch network failures for detection by isNetworkError', async () => {
    const failingFetch = (async () => {
      throw new TypeError('Failed to fetch')
    }) as typeof fetch
    const service = new HttpAuthService(
      'https://api.example.com/api',
      failingFetch,
    )

    await assert.rejects(
      () => service.loginDemo('merchant_owner'),
      (err: unknown) => isNetworkError(err),
    )
  })

  it('throws ApiError without leaking URL on non-OK login responses', async () => {
    const errorFetch = (async () =>
      new Response(JSON.stringify({ detail: 'Demo login disabled' }), {
        status: 403,
        statusText: 'Forbidden',
        headers: { 'content-type': 'application/json' },
      })) as typeof fetch
    const service = new HttpAuthService(
      'https://api.example.com/api',
      errorFetch,
    )

    await assert.rejects(
      () => service.loginDemo('merchant_owner'),
      (err: unknown) =>
        err instanceof ApiError &&
        err.status === 403 &&
        err.detail === 'Demo login disabled' &&
        !err.message.includes('https://api.example.com'),
    )
  })
})
