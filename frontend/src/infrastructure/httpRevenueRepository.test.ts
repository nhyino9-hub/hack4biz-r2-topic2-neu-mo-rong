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
        !err.message.includes('/api/'),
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

  it('caches getDashboard and getOrders hits within 30s in live mode only', async () => {
    let nowMs = 1_000
    let callCount = 0
    const fakeFetch = (async (url: string | URL | Request) => {
      callCount += 1
      const urlStr = String(url)
      const body = urlStr.endsWith('/dashboard')
        ? { merchant_id: 'MCH-018', call: callCount }
        : [{ order_id: `ORD-${callCount}` }]
      return new Response(JSON.stringify(body), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as typeof fetch

    const liveRepo = new HttpRevenueRepository(
      'https://api.example.com/api',
      fakeFetch,
      () => 'tok-1',
      { now: () => nowMs },
    )

    const dash1 = await liveRepo.getDashboard('MCH-018')
    nowMs += 15_000
    const dash2 = await liveRepo.getDashboard('MCH-018')
    assert.deepEqual(dash2, dash1)
    assert.equal(callCount, 1)

    const orders1 = await liveRepo.getOrders('MCH-018')
    nowMs += 10_000
    const orders2 = await liveRepo.getOrders('MCH-018')
    assert.deepEqual(orders2, orders1)
    assert.equal(callCount, 2)

    // Mock mode (empty baseUrl) is never cached
    const mockRepo = new HttpRevenueRepository('', fakeFetch, undefined, {
      now: () => nowMs,
    })
    await mockRepo.getOrders('MCH-018')
    await mockRepo.getOrders('MCH-018')
    assert.equal(callCount, 4)
  })

  it('refetches after the 30s cache TTL expires', async () => {
    let nowMs = 10_000
    let callCount = 0
    const fakeFetch = (async () => {
      callCount += 1
      return new Response(JSON.stringify([{ order_id: `ORD-${callCount}` }]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as typeof fetch

    const repo = new HttpRevenueRepository(
      'https://api.example.com/api',
      fakeFetch,
      () => 'tok-1',
      { now: () => nowMs },
    )

    const first = await repo.getOrders('MCH-018')
    nowMs += 29_999
    const hit = await repo.getOrders('MCH-018')
    assert.deepEqual(hit, first)
    assert.equal(callCount, 1)

    nowMs += 1
    const refreshed = await repo.getOrders('MCH-018')
    assert.equal(callCount, 2)
    assert.notDeepEqual(refreshed, first)
  })

  it('shares in-flight promises and isolates caller aborts without poisoning cache', async () => {
    let callCount = 0
    let resolveFetch!: (response: Response) => void
    const fakeFetch = (async () => {
      callCount += 1
      return new Promise<Response>((resolve) => {
        resolveFetch = resolve
      })
    }) as typeof fetch

    const repo = new HttpRevenueRepository(
      'https://api.example.com/api',
      fakeFetch,
      () => 'tok-1',
    )

    const ctrlA = new AbortController()
    const ctrlB = new AbortController()

    const promiseA = repo.getOrders('MCH-018', ctrlA.signal)
    const promiseB = repo.getOrders('MCH-018', ctrlB.signal)
    assert.equal(callCount, 1)

    ctrlA.abort()
    await assert.rejects(
      () => promiseA,
      (err: unknown) => err instanceof Error && err.name === 'AbortError',
    )

    resolveFetch(
      new Response(JSON.stringify([{ order_id: 'ORD-SHARED' }]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      }),
    )

    const resultB = await promiseB
    assert.deepEqual(resultB, [{ order_id: 'ORD-SHARED' }])

    // Subsequent caller hits cache without a second network request
    const resultC = await repo.getOrders('MCH-018')
    assert.deepEqual(resultC, [{ order_id: 'ORD-SHARED' }])
    assert.equal(callCount, 1)

    // Pre-aborted caller rejects with AbortError
    const preAborted = new AbortController()
    preAborted.abort()
    await assert.rejects(
      () => repo.getOrders('MCH-018', preAborted.signal),
      (err: unknown) => err instanceof Error && err.name === 'AbortError',
    )
  })

  it('never caches failed requests', async () => {
    let callCount = 0
    const fakeFetch = (async () => {
      callCount += 1
      if (callCount === 1) {
        return new Response(JSON.stringify({ detail: 'server error' }), {
          status: 500,
          statusText: 'Internal Server Error',
          headers: { 'content-type': 'application/json' },
        })
      }
      return new Response(JSON.stringify([{ order_id: 'ORD-OK' }]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as typeof fetch

    const repo = new HttpRevenueRepository(
      'https://api.example.com/api',
      fakeFetch,
      () => 'tok-1',
    )

    await assert.rejects(
      () => repo.getOrders('MCH-018'),
      (err: unknown) => err instanceof ApiError && err.status === 500,
    )

    const recovered = await repo.getOrders('MCH-018')
    assert.equal(callCount, 2)
    assert.deepEqual(recovered, [{ order_id: 'ORD-OK' }])
  })

  it('separates cache entries by session token', async () => {
    let currentToken: string | null = 'user-a-token'
    let callCount = 0
    const fakeFetch = (async () => {
      callCount += 1
      return new Response(
        JSON.stringify({ merchant_id: 'MCH-018', token: currentToken }),
        {
          status: 200,
          headers: { 'content-type': 'application/json' },
        },
      )
    }) as typeof fetch

    const repo = new HttpRevenueRepository(
      'https://api.example.com/api',
      fakeFetch,
      () => currentToken,
    )

    const dashA = await repo.getDashboard('MCH-018')
    assert.equal(callCount, 1)

    currentToken = 'user-b-token'
    const dashB = await repo.getDashboard('MCH-018')
    assert.equal(callCount, 2)
    assert.notDeepEqual(dashB, dashA)

    currentToken = 'user-a-token'
    const dashA2 = await repo.getDashboard('MCH-018')
    assert.equal(callCount, 2)
    assert.deepEqual(dashA2, dashA)
  })

  it('clearCache invalidates cached and in-flight entries', async () => {
    let callCount = 0
    let resolveFirst!: (response: Response) => void
    const fakeFetch = (async () => {
      callCount += 1
      if (callCount === 1) {
        return new Response(JSON.stringify([{ order_id: 'ORD-1' }]), {
          status: 200,
          headers: { 'content-type': 'application/json' },
        })
      }
      if (callCount === 2) {
        return new Promise<Response>((resolve) => {
          resolveFirst = resolve
        })
      }
      return new Response(JSON.stringify([{ order_id: 'ORD-FRESH' }]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as typeof fetch

    const repo = new HttpRevenueRepository(
      'https://api.example.com/api',
      fakeFetch,
      () => 'tok-1',
    )

    const first = await repo.getOrders('MCH-018')
    assert.deepEqual(first, [{ order_id: 'ORD-1' }])
    assert.equal(callCount, 1)

    repo.clearCache()

    // Start an in-flight request, then clearCache() before it finishes
    const staleInFlight = repo.getOrders('MCH-018')
    assert.equal(callCount, 2)
    repo.clearCache()

    // Fresh request should bypass the cleared in-flight promise
    const fresh = await repo.getOrders('MCH-018')
    assert.equal(callCount, 3)
    assert.deepEqual(fresh, [{ order_id: 'ORD-FRESH' }])

    // Even when the pre-clear in-flight request finishes, it must not overwrite the fresh cache
    resolveFirst(
      new Response(JSON.stringify([{ order_id: 'ORD-STALE' }]), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      }),
    )
    await staleInFlight

    const afterStale = await repo.getOrders('MCH-018')
    assert.equal(callCount, 3)
    assert.deepEqual(afterStale, [{ order_id: 'ORD-FRESH' }])
  })

  it('fetches and caches getChannelAdvisory in live mode and resolves mock fixture path offline', async () => {
    const urls: string[] = []
    const fakeFetch = (async (url: string | URL | Request) => {
      urls.push(String(url))
      return new Response(
        JSON.stringify({ merchant_id: 'MCH-018', flows: [] }),
        {
          status: 200,
          headers: { 'content-type': 'application/json' },
        },
      )
    }) as typeof fetch

    const liveRepo = new HttpRevenueRepository(
      'https://api.example.com/api',
      fakeFetch,
      () => 'tok-1',
    )
    await liveRepo.getChannelAdvisory('MCH-018')
    await liveRepo.getChannelAdvisory('MCH-018')
    assert.deepEqual(urls, [
      'https://api.example.com/api/merchants/MCH-018/channel-advisory',
    ])

    const mockRepo = new HttpRevenueRepository('', fakeFetch)
    await mockRepo.getChannelAdvisory('MCH-018')
    assert.equal(urls[1], '/mock/merchants/MCH-018/channel-advisory.json')
  })
})
