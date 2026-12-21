import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { ApiError } from '../application/errors.ts'
import { HttpRevenueRepository, fetchJson } from './httpRevenueRepository.ts'

describe('fetchJson & HttpRevenueRepository', () => {
  it('parses JSON response on HTTP 200', async () => {
    let seenUrl = ''
    const fakeFetch = (async (url: string | URL | Request) => {
      seenUrl = String(url)
      return new Response(JSON.stringify([{ merchant_id: 'MCH-1' }]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as typeof fetch

    const res = await fetchJson<Array<{ merchant_id: string }>>(
      'merchants',
      undefined,
      '/api',
      fakeFetch,
    )
    assert.equal(seenUrl, '/api/merchants')
    assert.deepEqual(res, [{ merchant_id: 'MCH-1' }])
  })

  it('converts HTTP 200 text/html SPA fallback into ApiError 404 (case-insensitive)', async () => {
    const fakeFetch = (async () =>
      new Response('<!doctype html>', {
        status: 200,
        headers: { 'content-type': 'Text/HTML; charset=utf-8' },
      })) as typeof fetch

    await assert.rejects(
      () => fetchJson('merchants/MCH-999/orders', undefined, '', fakeFetch),
      (err: unknown) => err instanceof ApiError && err.status === 404,
    )
  })

  it('extracts FastAPI detail message on non-OK JSON errors', async () => {
    const fakeFetch = (async () =>
      new Response(JSON.stringify({ detail: 'merchant not found' }), {
        status: 404,
        statusText: 'Not Found',
        headers: { 'content-type': 'application/json' },
      })) as typeof fetch

    await assert.rejects(
      () => fetchJson('merchants/MCH-999/dashboard', undefined, '/api', fakeFetch),
      (err: unknown) =>
        err instanceof ApiError &&
        err.status === 404 &&
        err.detail === 'merchant not found' &&
        err.message.includes('merchant not found'),
    )
  })

  it('throws ApiError instead of SyntaxError on non-JSON 200 bodies', async () => {
    const fakeFetch = (async () =>
      new Response('plain text', {
        status: 200,
        headers: { 'content-type': 'text/plain' },
      })) as typeof fetch

    await assert.rejects(
      () => fetchJson('merchants', undefined, '/api', fakeFetch),
      (err: unknown) => err instanceof ApiError,
    )
  })

  it('supports constructor DI for baseUrl and fetchImpl on HttpRevenueRepository', async () => {
    const urls: string[] = []
    const fakeFetch = (async (url: string | URL | Request) => {
      urls.push(String(url))
      return new Response(JSON.stringify([]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as typeof fetch

    const liveRepo = new HttpRevenueRepository('https://api.example.com/api', fakeFetch)
    assert.equal(liveRepo.isLiveMode(), true)
    await liveRepo.getOrders('MCH-018')
    assert.deepEqual(urls, ['https://api.example.com/api/merchants/MCH-018/orders'])

    const mockRepo = new HttpRevenueRepository('', fakeFetch)
    assert.equal(mockRepo.isLiveMode(), false)
  })
})
