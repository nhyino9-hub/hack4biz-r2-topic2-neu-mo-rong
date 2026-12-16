import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { parseCsvContent, parseCsvLine } from './csvCheck.ts'

describe('csvCheck', () => {
  it('parses quoted commas, escaped quotes, and mid-field quotes in unquoted text', () => {
    const res = parseCsvLine('"ORD-1","Cửa hàng A, Q1","Ghi chú ""gấp"""')
    assert.equal(res.error, null)
    assert.deepEqual(res.fields, ['ORD-1', 'Cửa hàng A, Q1', 'Ghi chú "gấp"'])

    const midQuote = parseCsvLine('ORD-2,12" pizza,100000')
    assert.equal(midQuote.error, null)
    assert.deepEqual(midQuote.fields, ['ORD-2', '12" pizza', '100000'])
  })

  it('flags unclosed quotes as parse errors', () => {
    const res = parseCsvLine('ORD-1,"unclosed field')
    assert.ok(res.error)
  })

  it('strips UTF-8 BOM, handles CRLF, tracks exact 1-based lines, errors, and duplicates', () => {
    const csv =
      '\uFEFForder_id,shop,amount\r\n' +
      '\r\n' +
      'ORD-1,"Shop A, Q1",100000\r\n' +
      'ORD-1,Shop A,100000\r\n' +
      ',Shop B,50000\r\n' +
      'ORD-2,"unclosed\r\n' +
      'ORD-3,OnlyTwoCols\r\n'
    const result = parseCsvContent(csv, 'orders.csv', 200, 'Đơn hàng', false)
    assert.ok(!('error' in result))
    assert.deepEqual(result.headerColumns, ['order_id', 'shop', 'amount'])
    assert.equal(result.totalRows, 5)
    assert.equal(result.validRows, 1)
    assert.equal(result.duplicateRows, 1)
    assert.equal(result.errorRows, 3)
    assert.equal(result.totalRows, result.validRows + result.duplicateRows + result.errorRows)
    assert.deepEqual(
      result.firstErrors.map((e) => e.lineNumber),
      [5, 6, 7],
    )
  })
})
