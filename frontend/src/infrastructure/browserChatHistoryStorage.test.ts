import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  MAX_CHAT_THREADS,
  MAX_HISTORY_TURNS,
  MAX_THREAD_TITLE_LENGTH,
  buildThreadTitle,
  chatHistoryStorageKey,
  parseStoredChatThreads,
  selectMerchantHistoryTurns,
} from '../domain/chatHistory.ts'
import type { ChatHistoryEntry, ChatThread } from '../domain/types.ts'
import { BrowserChatHistoryStorage } from './browserChatHistoryStorage.ts'

function createMemoryStorage() {
  const map = new Map<string, string>()
  return {
    getItem: (key: string) => (map.has(key) ? map.get(key)! : null),
    setItem: (key: string, value: string) => {
      map.set(key, value)
    },
    removeItem: (key: string) => {
      map.delete(key)
    },
  }
}

function makeThread(
  id: string,
  title: string,
  updatedAt: string,
  merchantId = 'MCH-018',
): ChatThread {
  return {
    thread_id: id,
    title,
    updated_at: updatedAt,
    entries: [
      {
        id: `u-${id}`,
        role: 'user',
        text: title,
        merchantId,
        orderId: null,
      },
    ],
  }
}

describe('BrowserChatHistoryStorage & chatHistory domain rules', () => {
  it('isolates threads by user + merchant key and supports save, reopen, and delete', () => {
    const store = createMemoryStorage()
    const storage = new BrowserChatHistoryStorage(() => store)

    const longQuestion =
      'Vì sao đơn hàng ORD-00373 trên sàn Shopee bị lệch số tiền quyết toán nhiều đến như vậy?'
    const title = buildThreadTitle(longQuestion)
    assert.ok(title.length <= MAX_THREAD_TITLE_LENGTH)
    assert.ok(title.endsWith('…'))

    storage.saveThread(
      'demo:merchant_owner',
      'MCH-018',
      makeThread('t-1', longQuestion, '2026-12-22T01:00:00.000Z', 'MCH-018'),
    )
    storage.saveThread(
      'demo:merchant_owner',
      'MCH-011',
      makeThread('t-2', 'Doanh thu MCH-011', '2026-12-22T02:00:00.000Z', 'MCH-011'),
    )
    storage.saveThread(
      'demo:accountant',
      'MCH-018',
      makeThread('t-3', 'Kế toán hỏi', '2026-12-22T03:00:00.000Z', 'MCH-018'),
    )

    const ownerM18 = storage.listThreads('demo:merchant_owner', 'MCH-018')
    assert.equal(ownerM18.length, 1)
    assert.equal(ownerM18[0].thread_id, 't-1')
    assert.equal(ownerM18[0].title, title)

    // Saving a new thread (New chat) preserves the old thread
    storage.saveThread(
      'demo:merchant_owner',
      'MCH-018',
      makeThread('t-new', 'Câu hỏi mới', '2026-12-22T04:00:00.000Z', 'MCH-018'),
    )
    const afterNew = storage.listThreads('demo:merchant_owner', 'MCH-018')
    assert.equal(afterNew.length, 2)
    assert.equal(afterNew[0].thread_id, 't-new')
    assert.equal(afterNew[1].thread_id, 't-1')

    // Delete only removes the targeted thread
    const afterDelete = storage.deleteThread(
      'demo:merchant_owner',
      'MCH-018',
      't-new',
    )
    assert.equal(afterDelete.length, 1)
    assert.equal(afterDelete[0].thread_id, 't-1')
  })

  it('caps stored threads per user + merchant at 30 newest entries', () => {
    const store = createMemoryStorage()
    const storage = new BrowserChatHistoryStorage(() => store)

    for (let i = 1; i <= 35; i += 1) {
      const padded = String(i).padStart(2, '0')
      storage.saveThread(
        'user-1',
        'MCH-018',
        makeThread(
          `thread-${padded}`,
          `Hỏi lần ${padded}`,
          `2026-12-22T00:${padded}:00.000Z`,
        ),
      )
    }

    const listed = storage.listThreads('user-1', 'MCH-018')
    assert.equal(listed.length, MAX_CHAT_THREADS)
    assert.equal(listed[0].thread_id, 'thread-35')
    assert.equal(listed[listed.length - 1].thread_id, 'thread-06')
  })

  it('selects at most 20 recent turns for the active merchant and drops other merchants', () => {
    const entries: ChatHistoryEntry[] = []
    for (let i = 0; i < 5; i += 1) {
      entries.push({
        id: `other-${i}`,
        role: 'user',
        text: `Other ${i}`,
        merchantId: 'MCH-011',
        orderId: null,
      })
    }
    for (let i = 0; i < 25; i += 1) {
      entries.push({
        id: `m18-${i}`,
        role: i % 2 === 0 ? 'user' : 'assistant',
        text: `Msg ${i}`,
        merchantId: 'MCH-018',
        orderId: null,
      })
    }

    const turns = selectMerchantHistoryTurns(entries, 'MCH-018')
    assert.equal(turns.length, MAX_HISTORY_TURNS)
    assert.equal(turns[0].content, 'Msg 5')
    assert.equal(turns[turns.length - 1].content, 'Msg 24')
    assert.ok(turns.every((t) => t.merchant_id === 'MCH-018'))
  })

  it('deduplicates updated thread_id, isolates colon keys, masks PII, and sanitizes corrupted responses', () => {
    // 1. Colon-safe storage keys never collide
    assert.notEqual(
      chatHistoryStorageKey('user:a', 'm'),
      chatHistoryStorageKey('user', 'a:m'),
    )

    // 2. Updating existing thread_id replaces instead of duplicating and masks PII
    const store = createMemoryStorage()
    const storage = new BrowserChatHistoryStorage(() => store)
    storage.saveThread(
      'u1',
      'MCH-018',
      makeThread('t-dup', 'Gọi 0912345678 nhé', '2026-12-22T01:00:00.000Z'),
    )
    const updated = storage.saveThread('u1', 'MCH-018', {
      thread_id: 't-dup',
      title: 'Gọi 0912345678 hoặc test@shop.vn',
      updated_at: '2026-12-22T02:00:00.000Z',
      entries: [
        {
          id: 'u-1',
          role: 'user',
          text: 'Liên hệ 0987654321 và boss@shop.vn',
          merchantId: 'MCH-018',
          orderId: null,
        },
      ],
    })
    assert.equal(updated.length, 1)
    assert.ok(!updated[0].title.includes('0912345678'))
    assert.ok(!updated[0].title.includes('test@shop.vn'))
    assert.ok(!updated[0].entries[0].text.includes('0987654321'))
    assert.ok(!updated[0].entries[0].text.includes('boss@shop.vn'))

    // 3. Corrupted / tampered localStorage response is safely sanitized
    const tampered = JSON.stringify([
      {
        thread_id: 't-corrupt',
        title: 'Tampered',
        updated_at: '2026-12-22T03:00:00.000Z',
        entries: [
          {
            id: 'e-bad-resp',
            role: 'assistant',
            text: 'Hi',
            merchantId: 'MCH-018',
            orderId: null,
            response: { broken: true },
          },
          {
            id: 'e-unsafe-action',
            role: 'assistant',
            text: 'Safe reply',
            merchantId: 'MCH-018',
            orderId: null,
            response: {
              thread_id: 't-corrupt',
              status: 'answered',
              answer: 'Gọi 0912345678',
              ui_actions: [
                {
                  type: 'prefill_draft',
                  label: 'Bad',
                  params: { auto_approve: true },
                  requires_confirm: false,
                },
                {
                  type: 'open_order',
                  label: 'Good',
                  params: { order_id: 'ORD-00047' },
                  requires_confirm: false,
                },
              ],
            },
          },
        ],
      },
    ])
    const parsed = parseStoredChatThreads(tampered)
    assert.equal(parsed.length, 1)
    assert.equal(parsed[0].entries[0].response, undefined)
    const safeResp = parsed[0].entries[1].response
    assert.ok(safeResp)
    assert.ok(!safeResp.answer.includes('0912345678'))
    assert.equal(safeResp.ui_actions.length, 1)
    assert.equal(safeResp.ui_actions[0].type, 'open_order')
    assert.deepEqual(safeResp.evidence_refs, [])
    assert.equal(safeResp.telemetry.tool_calls, 0)
  })
})
