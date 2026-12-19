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
        merchant_id: 'MCH-DI',
        vpbank_sharing: false,
        ai_explanation: false,
        updated_at: null,
        updated_by: null,
      }),
    }

    const services = createDefaultAppServices({ revenueRepository: fakeRepo })
    const merchants = await services.revenueRepository.getMerchants()
    assert.equal(merchants.length, 1)
    assert.equal(merchants[0].merchant_id, 'MCH-DI')
  })
})
