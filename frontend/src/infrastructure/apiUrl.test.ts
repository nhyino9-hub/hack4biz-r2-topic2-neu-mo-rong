import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { apiUrl } from './apiUrl.ts'

describe('apiUrl', () => {
  it('returns mock JSON path when base is omitted, empty, or whitespace', () => {
    assert.equal(apiUrl('merchants'), '/mock/merchants.json')
    assert.equal(apiUrl('merchants', undefined), '/mock/merchants.json')
    assert.equal(apiUrl('merchants', ''), '/mock/merchants.json')
    assert.equal(apiUrl('merchants', '   '), '/mock/merchants.json')
  })

  it('joins base and path without double slashes', () => {
    assert.equal(apiUrl('merchants', '/api'), '/api/merchants')
    assert.equal(apiUrl('merchants', '/api/'), '/api/merchants')
    assert.equal(
      apiUrl('merchants', 'http://localhost:8000/api///'),
      'http://localhost:8000/api/merchants',
    )
    assert.equal(apiUrl('/merchants', '/api/'), '/api/merchants')
    assert.equal(apiUrl('merchants', '/'), '/merchants')
  })

  it('strips trailing slash and query string in mock mode', () => {
    assert.equal(apiUrl('merchants/'), '/mock/merchants.json')
    assert.equal(apiUrl('merchants?page=1'), '/mock/merchants.json')
  })
})
