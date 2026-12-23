import assert from 'node:assert/strict'
import test from 'node:test'
import type { RevenueRepository } from '../application/ports.ts'
import { HttpOpsRepository } from '../infrastructure/httpOpsRepository.ts'
import { createDefaultAppServices } from './container.ts'

test('a write clears the cached orders, a read does not', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response('{}'))
  let cleared = 0
  const { opsRepository } = createDefaultAppServices({
    revenueRepository: {
      clearCache: () => (cleared += 1),
    } as unknown as RevenueRepository,
  })
  const send = (opsRepository as unknown as { fetchImpl: typeof fetch })
    .fetchImpl
  assert.ok(opsRepository instanceof HttpOpsRepository)

  await send('http://x/a', { method: 'GET' })
  assert.equal(cleared, 0)
  await send('http://x/a', { method: 'POST' })
  assert.equal(cleared, 1)
})
