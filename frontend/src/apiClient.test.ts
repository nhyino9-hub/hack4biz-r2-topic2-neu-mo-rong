import assert from 'node:assert/strict'
import { afterEach, describe, it } from 'node:test'
import { ApiError, fetchJson } from './apiClient.ts'

const originalFetch = globalThis.fetch

afterEach(() => {
  globalThis.fetch = originalFetch
})

describe('fetchJson', () => {
  it('parses JSON response on HTTP 200', async () => {
    let seenUrl = ''
    globalThis.fetch = (async (url: string | URL | Request) => {
      seenUrl = String(url)
      return new Response(JSON.stringify([{ merchant_id: 'MCH-1' }]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as typeof fetch

    const res = await fetchJson<Array<{ merchant_id: string }>>('merchants', undefined, '/api')
    assert.equal(seenUrl, '/api/merchants')
    assert.deepEqual(res, [{ merchant_id: 'MCH-1' }])
  })

  it('converts HTTP 200 text/html SPA fallback into ApiError 404 (case-insensitive)', async () => {
    globalThis.fetch = (async () =>
      new Response('<!doctype html>', {
        status: 200,
        headers: { 'content-type': 'Text/HTML; charset=utf-8' },
      })) as typeof fetch

    await assert.rejects(
      () => fetchJson('merchants/MCH-999/orders', undefined, ''),
      (err: unknown) => err instanceof ApiError && err.status === 404,
    )
  })

  it('extracts FastAPI detail message on non-OK JSON errors', async () => {
    globalThis.fetch = (async () =>
      new Response(JSON.stringify({ detail: 'merchant not found' }), {
        status: 404,
        statusText: 'Not Found',
        headers: { 'content-type': 'application/json' },
      })) as typeof fetch

    await assert.rejects(
      () => fetchJson('merchants/MCH-999/dashboard', undefined, '/api'),
      (err: unknown) =>
        err instanceof ApiError &&
        err.status === 404 &&
        err.detail === 'merchant not found' &&
        err.message.includes('merchant not found'),
    )
  })

  it('throws ApiError instead of SyntaxError on non-JSON 200 bodies', async () => {
    globalThis.fetch = (async () =>
      new Response('plain text', {
        status: 200,
        headers: { 'content-type': 'text/plain' },
      })) as typeof fetch

    await assert.rejects(
      () => fetchJson('merchants', undefined, '/api'),
      (err: unknown) => err instanceof ApiError,
    )
  })
})
