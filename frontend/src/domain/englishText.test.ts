import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  ApiError,
  errorText,
  NETWORK_ERROR_MESSAGE,
} from '../application/errors.ts'
import {
  MockAiAdvisorService,
  VPBANK_CONFIRM_TEXT,
  VPBANK_CONFIRM_TEXT_EN,
  VPBANK_PUBLISHED_FEES,
  VPBANK_SOURCE_FOOTER,
  VPBANK_SOURCE_FOOTER_EN,
} from '../infrastructure/mockAiAdvisorService.ts'
import { KNOWN_ROOT_CAUSE_CODES, rootCauseName } from './rootCauses.ts'
import {
  formatActorDisplay,
  formatAuditActionDisplay,
  formatConsentPurposeDisplay,
  getAiAssistBadgeMode,
} from './storedTextDisplay.ts'
import type { OrderDetail } from './types.ts'

const VIETNAMESE_LETTER_RE =
  /[ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúýĂăĐđĨĩŨũƠơƯư\u1EA0-\u1EF9]/

describe('shared English text helpers', () => {
  it('provides an English name without Vietnamese letters for every known root cause code', () => {
    assert.equal(KNOWN_ROOT_CAUSE_CODES.size, 22)
    for (const code of KNOWN_ROOT_CAUSE_CODES) {
      const en = rootCauseName(code, 'en')
      assert.ok(en.trim().length > 0, `Empty EN name for ${code}`)
      assert.notEqual(en, code, `Missing EN mapping for ${code}`)
      assert.equal(
        VIETNAMESE_LETTER_RE.test(en),
        false,
        `Vietnamese letter found in EN name for ${code}: ${en}`,
      )
    }
  })

  it('translates known API and network error messages in English and preserves Vietnamese and unknown messages', () => {
    const netEn = errorText(NETWORK_ERROR_MESSAGE, 'en')
    assert.notEqual(netEn, NETWORK_ERROR_MESSAGE)
    assert.equal(VIETNAMESE_LETTER_RE.test(netEn), false)

    const authErr = new ApiError(401, 'Unauthorized', '/api/orders')
    const authEn = errorText(authErr.message, 'en')
    assert.notEqual(authEn, authErr.message)
    assert.equal(VIETNAMESE_LETTER_RE.test(authEn), false)

    const consentErr = new ApiError(
      403,
      'Forbidden',
      '/api/ai',
      'Missing consent for ai_explanation',
    )
    const consentEn = errorText(consentErr.message, 'en')
    assert.notEqual(consentEn, consentErr.message)
    assert.equal(VIETNAMESE_LETTER_RE.test(consentEn), false)

    assert.equal(
      errorText('Yêu cầu vận hành thất bại (HTTP 500).', 'en'),
      'Operations request failed (HTTP 500).',
    )
    assert.equal(
      errorText('Không thể lưu trạng thái đồng ý (HTTP 503).', 'en'),
      'Unable to save consent status (HTTP 503).',
    )
    assert.equal(
      errorText('Không thể gọi dịch vụ AI (HTTP 502).', 'en'),
      'Unable to reach the AI service (HTTP 502).',
    )

    const unknown = 'Unexpected custom server message'
    assert.equal(errorText(unknown, 'en'), unknown)
    assert.equal(errorText(NETWORK_ERROR_MESSAGE, 'vi'), NETWORK_ERROR_MESSAGE)
  })

  it('returns English VPBank suggestions without Vietnamese letters for COD and marketplace orders and preserves Vietnamese by default', () => {
    const advisor = new MockAiAdvisorService(0)
    const makeOrder = (overrides: Partial<OrderDetail>): OrderDetail => ({
      order_id: 'ORD-TEST-001',
      merchant_id: 'MCH-018',
      channel_code: 'SHOPEE',
      order_time: '2026-11-15T10:00:00Z',
      gmv_vnd: 500_000,
      seller_basis_vnd: 500_000,
      customer_payable_vnd: 500_000,
      fees: {
        processing_fee_vnd: 10_000,
        commission_vnd: 20_000,
        withholding_vnd: 0,
        shipping_merchant_vnd: 0,
      },
      contractual_net_vnd: 470_000,
      expected_payout_date: '2026-11-22',
      root_cause_code: 'SETTLEMENT_LATE',
      open_exposure_vnd: 470_000,
      approval_level: 1,
      changes_books: false,
      owner_team: 'FINANCE_OPS',
      evidence: [],
      ...overrides,
    })

    const codOrder = makeOrder({
      order_id: 'ORD-COD-001',
      channel_code: 'GHTK',
      root_cause_code: 'COD_NOT_REMITTED',
    })
    const marketplaceOrder = makeOrder({
      order_id: 'ORD-SHP-001',
      channel_code: 'SHOPEE',
    })

    for (const order of [codOrder, marketplaceOrder]) {
      const en = advisor.getVpbankSuggestion(order, 'en')
      assert.ok(en, `Expected EN suggestion for ${order.channel_code}`)
      assert.equal(en.feeText, VPBANK_PUBLISHED_FEES.MerchantQR.en)
      assert.equal(en.settlementTimeText, VPBANK_CONFIRM_TEXT_EN)
      assert.equal(en.sourceText, VPBANK_SOURCE_FOOTER_EN)
      assert.equal(en.sourceText.includes('pending RAG import'), false)
      for (const field of [
        en.reason,
        en.scopeNote ?? '',
        en.feeText,
        en.settlementTimeText,
        en.sourceText,
      ]) {
        assert.equal(
          VIETNAMESE_LETTER_RE.test(field),
          false,
          `Vietnamese letter found in EN VPBank suggestion for ${order.channel_code}: ${field}`,
        )
      }

      const viDefault = advisor.getVpbankSuggestion(order)
      assert.ok(
        viDefault,
        `Expected default VI suggestion for ${order.channel_code}`,
      )
      assert.equal(viDefault.feeText, VPBANK_PUBLISHED_FEES.MerchantQR.vi)
      assert.equal(viDefault.settlementTimeText, VPBANK_CONFIRM_TEXT)
      assert.equal(viDefault.sourceText, VPBANK_SOURCE_FOOTER)
      assert.equal(viDefault.sourceText.includes('chờ nạp RAG'), false)
      assert.equal(VIETNAMESE_LETTER_RE.test(viDefault.reason), true)
    }
  })

  it('translates stored default Vietnamese actor names, consent purpose, and audit actions only in English', () => {
    const actors = [
      'Chủ hộ kinh doanh',
      'Giám đốc doanh nghiệp SME',
      'Kế toán trưởng',
      'Kế toán viên',
      'Chuyên viên QHKH VPBank (RM)',
      'merchant_owner:Chủ hộ kinh doanh',
      'accountant:Kế toán trưởng',
    ]
    for (const actor of actors) {
      const en = formatActorDisplay(actor, 'en')
      assert.notEqual(en, actor)
      assert.equal(
        VIETNAMESE_LETTER_RE.test(en),
        false,
        `Vietnamese letter left in EN actor: ${en}`,
      )
      assert.equal(formatActorDisplay(actor, 'vi'), actor)
    }

    const b1Purpose = 'Chưa thu thập đồng ý chia sẻ dữ liệu trong B1'
    const b1En = formatConsentPurposeDisplay(b1Purpose, 'en')
    assert.notEqual(b1En, b1Purpose)
    assert.equal(VIETNAMESE_LETTER_RE.test(b1En), false)
    assert.equal(formatConsentPurposeDisplay(b1Purpose, 'vi'), b1Purpose)

    const auditEnable = 'Bật đồng ý (vpbank_sharing)'
    const auditDisable = 'Tắt đồng ý (ai_explanation)'
    const auditRevoke = 'Thu hồi đồng ý (data_processing)'
    assert.equal(
      formatAuditActionDisplay(auditEnable, 'en'),
      'Enabled consent (vpbank_sharing)',
    )
    assert.equal(
      formatAuditActionDisplay(auditDisable, 'en'),
      'Disabled consent (ai_explanation)',
    )
    assert.equal(
      formatAuditActionDisplay(auditRevoke, 'en'),
      'Revoked consent (data_processing)',
    )
    assert.equal(formatAuditActionDisplay(auditEnable, 'vi'), auditEnable)
  })

  it('selects the right AiAssist badge mode for mock, live connected, and rule-based fallback', () => {
    assert.equal(getAiAssistBadgeMode(false, null), 'mock')
    assert.equal(getAiAssistBadgeMode(true, null), 'connected')
    assert.equal(
      getAiAssistBadgeMode(true, { model: 'gemini-2.5-flash', fallbackUsed: false }),
      'connected',
    )
    assert.equal(
      getAiAssistBadgeMode(true, { model: 'mock', fallbackUsed: false }),
      'rule_based',
    )
    assert.equal(
      getAiAssistBadgeMode(true, { model: 'gemini-2.5-flash', fallbackUsed: true }),
      'rule_based',
    )
  })
})
