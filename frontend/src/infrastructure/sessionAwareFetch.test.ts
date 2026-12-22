import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { createSessionAwareFetch } from './sessionAwareFetch.ts'

describe('createSessionAwareFetch', () => {
  it('notifies once on 401 when the request token matches getToken() and returns the response unchanged', async () => {
    let notified = 0
    const expected = new Response(JSON.stringify({ detail: 'expired' }), {
      status: 401,
      headers: { 'content-type': 'application/json' },
    })
    const fakeFetch = (async () => expected) as typeof fetch
    const wrapped = createSessionAwareFetch(
      () => 'tok-current',
      () => {
        notified += 1
      },
      fakeFetch,
    )

    const res = await wrapped('/api/merchants', {
      headers: { 'X-Session-Token': 'tok-current' },
    })

    assert.equal(notified, 1)
    assert.equal(res, expected)
    assert.equal(res.status, 401)
  })

  it('matches X-Session-Token case-insensitively on Headers instances', async () => {
    let notified = 0
    const expected = new Response(null, { status: 401 })
    const fakeFetch = (async () => expected) as typeof fetch
    const wrapped = createSessionAwareFetch(
      () => 'tok-current',
      () => {
        notified += 1
      },
      fakeFetch,
    )

    const res = await wrapped('/api/merchants', {
      headers: new Headers({ 'x-session-token': 'tok-current' }),
    })

    assert.equal(notified, 1)
    assert.equal(res, expected)
  })

  it('notifies on 401 with no token header while getToken() is null and returns the response unchanged', async () => {
    let notified = 0
    const expected = new Response(null, { status: 401 })
    const fakeFetch = (async () => expected) as typeof fetch
    const wrapped = createSessionAwareFetch(
      () => null,
      () => {
        notified += 1
      },
      fakeFetch,
    )

    const res = await wrapped('/api/merchants')

    assert.equal(notified, 1)
    assert.equal(res, expected)
  })

  it('does not notify on a late 401 from an old token when a new token is active', async () => {
    let notified = 0
    let currentToken: string | null = 'tok-old'
    const expected = new Response(null, { status: 401 })
    const fakeFetch = (async () => {
      currentToken = 'tok-new'
      return expected
    }) as typeof fetch
    const wrapped = createSessionAwareFetch(
      () => currentToken,
      () => {
        notified += 1
      },
      fakeFetch,
    )

    const res = await wrapped('/api/merchants', {
      headers: { 'X-Session-Token': 'tok-old' },
    })

    assert.equal(notified, 0)
    assert.equal(res, expected)
  })

  it('does not notify on 200 or 403 responses and returns them unchanged', async () => {
    let notified = 0
    for (const status of [200, 403]) {
      const expected = new Response(JSON.stringify({ ok: status === 200 }), {
        status,
        headers: { 'content-type': 'application/json' },
      })
      const fakeFetch = (async () => expected) as typeof fetch
      const wrapped = createSessionAwareFetch(
        () => 'tok-current',
        () => {
          notified += 1
        },
        fakeFetch,
      )

      const res = await wrapped('/api/merchants', {
        headers: { 'X-Session-Token': 'tok-current' },
      })

      assert.equal(notified, 0)
      assert.equal(res, expected)
      assert.equal(res.status, status)
    }
  })

  it('never swallows errors from fetchImpl', async () => {
    let notified = 0
    const networkError = new TypeError('Failed to fetch')
    const fakeFetch = (async () => {
      throw networkError
    }) as typeof fetch
    const wrapped = createSessionAwareFetch(
      () => 'tok-current',
      () => {
        notified += 1
      },
      fakeFetch,
    )

    await assert.rejects(
      () =>
        wrapped('/api/merchants', {
          headers: { 'X-Session-Token': 'tok-current' },
        }),
      (err: unknown) => err === networkError,
    )
    assert.equal(notified, 0)
  })
})
