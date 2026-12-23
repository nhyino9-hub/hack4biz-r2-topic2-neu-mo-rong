import assert from 'node:assert/strict'
import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, it } from 'node:test'
import { fileURLToPath } from 'node:url'
import type { RevenueRepository } from '../application/ports.ts'
import { createDefaultAppServices } from './container.ts'

const SRC_ROOT = fileURLToPath(new URL('..', import.meta.url))

function listSourceFiles(dir: string): string[] {
  const files: string[] = []
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name)
    if (entry.isDirectory()) {
      files.push(...listSourceFiles(full))
    } else if (
      (entry.name.endsWith('.ts') || entry.name.endsWith('.tsx')) &&
      !entry.name.endsWith('.test.ts')
    ) {
      files.push(full)
    }
  }
  return files
}

describe('Frontend Layered Architecture guardrails', () => {
  it('keeps domain layer pure (no React, infrastructure, DI, fetch, or localStorage)', () => {
    const forbidden = [
      /from ['"]react['"]/,
      /from ['"].*infrastructure\//,
      /from ['"].*application\//,
      /from ['"].*di\//,
      /from ['"].*screens\//,
      /from ['"].*components\//,
      /\blocalStorage\b/,
      /\bfetch\(/,
    ]
    for (const file of listSourceFiles(join(SRC_ROOT, 'domain'))) {
      const content = readFileSync(file, 'utf8')
      for (const pattern of forbidden) {
        assert.doesNotMatch(content, pattern, `${file} violates domain purity`)
      }
    }
  })

  it('keeps application layer free of React and concrete infrastructure imports', () => {
    const forbidden = [
      /from ['"]react['"]/,
      /from ['"].*infrastructure\//,
      /from ['"].*di\//,
      /from ['"].*screens\//,
      /from ['"].*components\//,
    ]
    for (const file of listSourceFiles(join(SRC_ROOT, 'application'))) {
      const content = readFileSync(file, 'utf8')
      for (const pattern of forbidden) {
        assert.doesNotMatch(content, pattern, `${file} violates application boundary`)
      }
    }
  })

  it('prevents screens and components from importing infrastructure directly', () => {
    const dirs = [join(SRC_ROOT, 'screens'), join(SRC_ROOT, 'components')]
    for (const dir of dirs) {
      for (const file of listSourceFiles(dir)) {
        const content = readFileSync(file, 'utf8')
        assert.doesNotMatch(
          content,
          /from ['"].*infrastructure\//,
          `${file} must depend on @/di/context instead of infrastructure/`,
        )
        assert.doesNotMatch(
          content,
          /\bfetch\(/,
          `${file} must not call fetch() directly`,
        )
      }
    }
  })
})

describe('Frontend DI container', () => {
  it('allows overriding RevenueRepository without touching UI or network', async () => {
    const fakeRepo: RevenueRepository = {
      isLiveMode: () => true,
      getMerchants: async () => [
        {
          merchant_id: 'MCH-DI',
          trade_name: 'Shop DI',
          business_type: 'company',
          channels: ['WEB'],
        },
      ],
      getDashboard: async () => ({
        merchant_id: 'MCH-DI',
        channels: [],
        ageing: [],
        non_revenue_credits: [],
      }),
      getChannelAdvisory: async () => {
        throw new Error('not implemented')
      },
      getOrders: async () => [],
      getOrder: async () => {
        throw new Error('not implemented')
      },
      getAuditLogs: async () => [],
      getConsent: async () => ({
        representative_name: '',
        purpose: '',
        status: 'PENDING',
        at: '',
      }),
    }

    const services = createDefaultAppServices({ revenueRepository: fakeRepo })
    const merchants = await services.revenueRepository.getMerchants()
    assert.equal(merchants.length, 1)
    assert.equal(merchants[0].merchant_id, 'MCH-DI')
  })

  it('wires auth, sessionStorage, consentWriter, and propagates X-Session-Token in live mode', async () => {
    const { BrowserConsentStorage } = await import(
      '../infrastructure/browserConsentStorage.ts'
    )
    const { BrowserSessionStorage } = await import(
      '../infrastructure/browserSessionStorage.ts'
    )
    const { HttpAuthService } = await import(
      '../infrastructure/httpAuthService.ts'
    )
    const { HttpConsentWriter } = await import(
      '../infrastructure/httpConsentWriter.ts'
    )
    const { HttpRevenueRepository } = await import(
      '../infrastructure/httpRevenueRepository.ts'
    )

    const mem = new Map<string, string>()
    const store = {
      getItem: (k: string) => (mem.has(k) ? mem.get(k)! : null),
      setItem: (k: string, v: string) => {
        mem.set(k, v)
      },
      removeItem: (k: string) => {
        mem.delete(k)
      },
    }
    const sessionStorage = new BrowserSessionStorage(() => store)
    const consentStorage = new BrowserConsentStorage(() => store)

    // Offline auth fallback returns a signed-shape demo session
    const offlineAuth = new HttpAuthService('')
    const demoSession = await offlineAuth.loginDemo('rm_vpbank')
    assert.equal(demoSession.actor_role, 'rm_vpbank')
    sessionStorage.writeSession(demoSession)
    assert.equal(sessionStorage.getToken(), demoSession.session_token)

    // Live repo & consentWriter forward X-Session-Token
    const seenHeaders: Record<string, string | undefined>[] = []
    const fakeFetch: typeof fetch = async (_input, init) => {
      const hdrs = (init?.headers ?? {}) as Record<string, string | undefined>
      seenHeaders.push(hdrs)
      return new Response(
        JSON.stringify({
          merchant_id: 'MCH-011',
          consent_id: 'CNS-1',
          audit_id: 'AUD-1',
          purpose: 'data_processing',
          status: 'GRANTED',
          representative_name: 'Owner',
          at: '2026-12-21T00:00:00Z',
          purposes: {
            data_processing: true,
            ai_explanation: false,
            vpbank_sharing: false,
          },
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      )
    }

    const liveRepo = new HttpRevenueRepository(
      'https://api.example.test/api',
      fakeFetch,
      () => sessionStorage.getToken(),
    )
    await liveRepo.getConsent('MCH-011')
    assert.equal(seenHeaders[0]['X-Session-Token'], demoSession.session_token)

    const liveConsentWriter = new HttpConsentWriter(
      'https://api.example.test/api',
      fakeFetch,
      () => sessionStorage.getToken(),
      consentStorage,
    )
    const written = await liveConsentWriter.recordConsent(
      'MCH-011',
      'data_processing',
      true,
    )
    assert.equal(written.purposes.data_processing, true)
    assert.equal(seenHeaders[1]['X-Session-Token'], demoSession.session_token)
    assert.equal(consentStorage.read('MCH-011').data_processing, true)

    // Offline consentWriter only updates the toggled key, preserving untouched API-granted purposes
    const offlineConsentWriter = new HttpConsentWriter(
      '',
      fakeFetch,
      () => null,
      consentStorage,
    )
    await offlineConsentWriter.recordConsent('MCH-018', 'ai_explanation', true)
    const rawStored = consentStorage.read('MCH-018')
    assert.equal(rawStored.ai_explanation, true)
    assert.equal(rawStored.vpbank_sharing, undefined)
    assert.equal(rawStored.data_processing, undefined)
    const resolvedWithApi = consentStorage.resolve(
      'MCH-018',
      {
        representative_name: 'Rep',
        purpose: 'Chia sẻ dòng tiền VPBank',
        status: 'GRANTED',
        at: '2026-12-01T00:00:00Z',
      },
      false,
    )
    assert.equal(resolvedWithApi.vpbank_sharing, true)
    assert.equal(resolvedWithApi.ai_explanation, true)
  })

  it('wires OperationsRepository with offline fallback and live X-Session-Token propagation', async () => {
    const { HttpOpsRepository } = await import(
      '../infrastructure/httpOpsRepository.ts'
    )

    // Offline mode supports MCP sync/reset, sole-owner 2-step approval, manual close & alert dedupe
    const offlineOps = new HttpOpsRepository('')
    const syncRes = await offlineOps.runMcpSync('MCH-018')
    assert.equal(syncRes.is_simulated, true)
    assert.equal(syncRes.added_count, 3)
    assert.equal(syncRes.as_of_date, '2026-12-03')

    const summary = await offlineOps.getDailySummary('MCH-018', {
      fallbackOrders: [],
    })
    assert.equal(summary.as_of_date, '2026-12-03')
    assert.equal(summary.match_rate, null)

    const summaryWithOrders = await offlineOps.getDailySummary('MCH-018', {
      fallbackOrders: [
        {
          order_id: 'ORD-OFF-TEST-1',
          channel_code: 'SHOPEE',
          order_time: '2026-12-02T09:00:00+07:00',
          customer_payable_vnd: 500_000,
          root_cause_code: 'SETTLEMENT_LATE',
          priority: 'P2',
          open_exposure_vnd: 500_000,
          approval_level: 1,
          approval_status: 'NONE',
        },
      ],
    })
    assert.equal(summaryWithOrders.match_rate, null)

    const resetRes = await offlineOps.resetMcpSync('MCH-018')
    assert.equal(resetRes.as_of_date, '2026-12-02')
    assert.equal(resetRes.total_simulated_count, 0)

    const alert1 = await offlineOps.dispatchAlert('MCH-018', {
      channel: 'zalo',
      dedupe_key: 'offline-key-1',
      custom_note: 'Gọi 0912345678',
    })
    assert.equal(alert1.deduplicated, false)
    assert.equal(alert1.summary_text.includes('0912345678'), false)

    const alert2 = await offlineOps.dispatchAlert('MCH-018', {
      channel: 'zalo',
      dedupe_key: 'offline-key-1',
    })
    assert.equal(alert2.deduplicated, true)

    // Offline dispatchAlert uses dynamic simulated as_of_date & merchant-scoped dedupe
    await offlineOps.runMcpSync('MCH-018')
    const dynAlert = await offlineOps.dispatchAlert('MCH-018', {
      channel: 'email',
    })
    assert.equal(dynAlert.dedupe_key.endsWith(':2026-12-03'), true)

    // Offline SOLE_OWNER_2STEP rejects duplicate step 1 (409) & clears stale step 1 after REJECT
    const step1 = await offlineOps.submitApproval(
      'ORD-OFF-1',
      { step: 1, expected_exposure_vnd: 1_500_000, approver_1: 'Chủ tiệm' },
      {
        merchant_id: 'MCH-018',
        business_type: 'household',
        changes_books: false,
        approval_level: 2,
        root_cause_code: 'SETTLEMENT_LATE',
      },
    )
    assert.equal(step1.status, 'PENDING_APPROVAL')

    await assert.rejects(
      offlineOps.submitApproval(
        'ORD-OFF-1',
        { step: 1, expected_exposure_vnd: 1_500_000, approver_1: 'Chủ tiệm' },
        {
          merchant_id: 'MCH-018',
          business_type: 'household',
          changes_books: false,
          approval_level: 2,
          root_cause_code: 'SETTLEMENT_LATE',
        },
      ),
      (err: unknown) =>
        err instanceof Error && 'status' in err && (err as { status: number }).status === 409,
    )

    await offlineOps.submitApproval(
      'ORD-OFF-1',
      { action: 'REJECT', expected_exposure_vnd: 1_500_000, approver_1: 'Chủ tiệm' },
      {
        merchant_id: 'MCH-018',
        business_type: 'household',
        changes_books: false,
        approval_level: 2,
        root_cause_code: 'SETTLEMENT_LATE',
      },
    )
    await assert.rejects(
      offlineOps.submitApproval(
        'ORD-OFF-1',
        { step: 2, expected_exposure_vnd: 1_500_000, approver_1: 'Chủ tiệm' },
        {
          merchant_id: 'MCH-018',
          business_type: 'household',
          changes_books: false,
          approval_level: 2,
          root_cause_code: 'SETTLEMENT_LATE',
        },
      ),
      (err: unknown) =>
        err instanceof Error && 'status' in err && (err as { status: number }).status === 409,
    )

    // Live mode forwards X-Session-Token header
    let capturedToken: string | undefined
    const fakeFetch: typeof fetch = async (_input, init) => {
      const hdrs = (init?.headers ?? {}) as Record<string, string | undefined>
      capturedToken = hdrs['X-Session-Token']
      return new Response(
        JSON.stringify({
          merchant_id: 'MCH-018',
          business_type: 'household',
          approval_policy: 'SOLE_OWNER_2STEP',
          updated_at: '',
          updated_by: 'system_default',
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      )
    }
    const liveOps = new HttpOpsRepository(
      'https://api.example.test/api',
      fakeFetch,
      () => 'signed-token-p3',
    )
    const pol = await liveOps.getPolicy('MCH-018')
    assert.equal(pol.approval_policy, 'SOLE_OWNER_2STEP')
    assert.equal(capturedToken, 'signed-token-p3')

    // Offline listApprovers enforces merchant isolation, PII masking, excludes RM names, and blocks rm_vpbank
    await offlineOps.submitApproval(
      'ORD-OFF-M11',
      { expected_exposure_vnd: 500_000, approver_1: 'Kế toán M11 0912345678' },
      {
        merchant_id: 'MCH-011',
        business_type: 'company',
        changes_books: false,
        approval_level: 1,
        root_cause_code: 'FEE_OVERCHARGE',
      },
    )
    const m11Approvers = await offlineOps.listApprovers('MCH-011', {
      businessType: 'company',
      currentUserName: 'Giám đốc SME',
      currentUserRole: 'merchant_owner',
    })
    const m11Names = m11Approvers.map((a) => a.display_name)
    assert.ok(m11Names.some((n) => n.includes('Kế toán M11')))
    assert.ok(m11Names.every((n) => !n.includes('0912345678')))

    const m18Approvers = await offlineOps.listApprovers('MCH-018', {
      businessType: 'household',
      currentUserName: 'Chủ hộ kinh doanh',
      currentUserRole: 'merchant_owner',
    })
    assert.ok(m18Approvers.every((a) => !a.display_name.includes('Kế toán M11')))

    await assert.rejects(
      offlineOps.listApprovers('MCH-018', { currentUserRole: 'rm_vpbank' }),
      (err: unknown) =>
        err instanceof Error && 'status' in err && (err as { status: number }).status === 403,
    )

    // Live listApprovers hits GET /api/merchants/{id}/approvers with X-Session-Token
    let approversUrl = ''
    let approversToken: string | undefined
    const approversFetch: typeof fetch = async (input, init) => {
      approversUrl = String(input)
      const hdrs = (init?.headers ?? {}) as Record<string, string | undefined>
      approversToken = hdrs['X-Session-Token']
      return new Response(
        JSON.stringify([
          {
            id: 'apr-1',
            display_name: 'Chủ cửa hàng',
            role_label: 'Chủ hộ kinh doanh',
            is_current_user: true,
          },
        ]),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      )
    }
    const liveApproversOps = new HttpOpsRepository(
      'https://api.example.test/api',
      approversFetch,
      () => 'token-approvers',
    )
    const liveList = await liveApproversOps.listApprovers('MCH-018')
    assert.equal(approversUrl, 'https://api.example.test/api/merchants/MCH-018/approvers')
    assert.equal(approversToken, 'token-approvers')
    assert.equal(liveList.length, 1)
  })
})
