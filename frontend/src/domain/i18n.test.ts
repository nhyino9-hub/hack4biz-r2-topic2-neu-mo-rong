import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  MESSAGES,
  normalizeLocale,
  screenLabelLocalized,
  t,
  type MessageKey,
} from './i18n.ts'

describe('i18n domain dictionary', () => {
  it('has 100% key parity between VI and EN with zero empty values', () => {
    const viKeys = Object.keys(MESSAGES.vi).sort()
    const enKeys = Object.keys(MESSAGES.en).sort()
    assert.deepEqual(enKeys, viKeys)

    for (const key of viKeys as MessageKey[]) {
      assert.ok(MESSAGES.vi[key].trim().length > 0, `Empty VI key: ${key}`)
      assert.ok(MESSAGES.en[key].trim().length > 0, `Empty EN key: ${key}`)
    }
  })

  it('interpolates parameters cleanly and leaves no unreplaced placeholders', () => {
    const viMsg = t('vi', 'tour.stepLabel', { step: 2, total: 4 })
    const enMsg = t('en', 'tour.stepLabel', { step: 2, total: 4 })
    assert.equal(viMsg, 'Bước 2 / 4')
    assert.equal(enMsg, 'Step 2 of 4')
    assert.equal(normalizeLocale('EN'), 'en')
    assert.equal(normalizeLocale('vi'), 'vi')
    assert.equal(normalizeLocale(null), 'vi')
    assert.equal(screenLabelLocalized('SC-7', 'en'), 'Cashflow Health')
    assert.equal(screenLabelLocalized('SC-7', 'vi'), 'Sức khỏe dòng tiền')
  })
})
