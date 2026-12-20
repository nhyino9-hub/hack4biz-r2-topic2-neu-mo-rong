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
})
