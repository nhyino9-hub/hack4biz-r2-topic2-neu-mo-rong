import { filterSafeUiActions } from './assistantActions.ts'
import type {
  AssistantQueryResponse,
  AssistantStatus,
  AssistantTurn,
  ChatHistoryEntry,
  ChatThread,
  InvestigationReport,
  ProgressEvent,
} from './types.ts'

export const CHAT_HISTORY_STORAGE_PREFIX = 'dosana-chat-history-v1'
export const MAX_CHAT_THREADS = 30
export const MAX_ENTRIES_PER_THREAD = 60
export const MAX_THREAD_TITLE_LENGTH = 60
export const MAX_HISTORY_TURNS = 20

const VALID_ASSISTANT_STATUSES = new Set<AssistantStatus>([
  'answered',
  'needs_review',
  'needs_clarification',
  'investigating',
  'denied',
])

export function maskChatPii(input: string): string {
  return input
    .replace(/(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){9}(?!\d)/g, '09******00')
    .replace(/(?<!\d)\d{10,}(?!\d)/g, '19******00')
    .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '***@***')
}

function sanitizeKeySegment(raw: string, fallback: string): string {
  const cleaned = raw.trim().replace(/[^a-zA-Z0-9_-]+/g, '_')
  return cleaned || fallback
}

export function chatHistoryStorageKey(
  userId: string,
  merchantId: string,
): string {
  const userPart = sanitizeKeySegment(userId, 'anonymous')
  const merchantPart = sanitizeKeySegment(merchantId, 'unknown')
  return `${CHAT_HISTORY_STORAGE_PREFIX}:${userPart}:${merchantPart}`
}

export function buildThreadTitle(firstQuestion: string): string {
  const normalized = maskChatPii(firstQuestion).trim().replace(/\s+/g, ' ')
  if (!normalized) return 'Hội thoại mới'
  if (normalized.length <= MAX_THREAD_TITLE_LENGTH) {
    return normalized
  }
  return `${normalized.slice(0, MAX_THREAD_TITLE_LENGTH - 1).trimEnd()}…`
}

function sanitizeStringArray(value: unknown, mask = false): string[] {
  if (!Array.isArray(value)) return []
  const seen = new Set<string>()
  const result: string[] = []
  for (const item of value) {
    if (typeof item !== 'string') continue
    const cleaned = (mask ? maskChatPii(item) : item).trim()
    if (!cleaned || seen.has(cleaned)) continue
    seen.add(cleaned)
    result.push(cleaned)
  }
  return result
}

function sanitizeProgressEvents(value: unknown): ProgressEvent[] {
  if (!Array.isArray(value)) return []
  const events: ProgressEvent[] = []
  for (const item of value) {
    if (typeof item !== 'object' || item === null) continue
    const obj = item as Record<string, unknown>
    if (
      typeof obj.step === 'string' &&
      typeof obj.stage === 'string' &&
      typeof obj.detail === 'string'
    ) {
      events.push({
        step: obj.step,
        stage: obj.stage,
        detail: maskChatPii(obj.detail),
        elapsed_ms:
          typeof obj.elapsed_ms === 'number' && Number.isFinite(obj.elapsed_ms)
            ? obj.elapsed_ms
            : 0,
      })
    }
  }
  return events
}

function sanitizeTelemetry(
  value: unknown,
): AssistantQueryResponse['telemetry'] {
  const obj =
    typeof value === 'object' && value !== null
      ? (value as Record<string, unknown>)
      : {}
  const num = (v: unknown) =>
    typeof v === 'number' && Number.isFinite(v) ? v : 0
  return {
    model_turns: num(obj.model_turns),
    tool_calls: num(obj.tool_calls),
    parallel_batches: num(obj.parallel_batches),
    compaction_count: num(obj.compaction_count),
    agents_run: num(obj.agents_run),
    voting_outcome:
      typeof obj.voting_outcome === 'string'
        ? obj.voting_outcome
        : 'not_applicable',
    elapsed_ms: num(obj.elapsed_ms),
  }
}

function sanitizeInvestigationReport(
  value: unknown,
): InvestigationReport | null {
  if (typeof value !== 'object' || value === null) return null
  const obj = value as Record<string, unknown>
  if (
    typeof obj.investigation_id !== 'string' ||
    typeof obj.order_id !== 'string' ||
    typeof obj.summary !== 'string'
  ) {
    return null
  }
  const proofs = Array.isArray(obj.proofs)
    ? obj.proofs.filter(
        (p): p is InvestigationReport['proofs'][number] =>
          typeof p === 'object' &&
          p !== null &&
          typeof (p as Record<string, unknown>).claim === 'string' &&
          typeof (p as Record<string, unknown>).verdict === 'string',
      )
    : []
  return {
    investigation_id: obj.investigation_id,
    snapshot_id: typeof obj.snapshot_id === 'string' ? obj.snapshot_id : '',
    rule_version: typeof obj.rule_version === 'string' ? obj.rule_version : '',
    as_of_date: typeof obj.as_of_date === 'string' ? obj.as_of_date : '',
    order_id: obj.order_id,
    status:
      typeof obj.status === 'string' &&
      (obj.status === 'confirmed' ||
        obj.status === 'discrepancy_found' ||
        obj.status === 'needs_review')
        ? obj.status
        : 'needs_review',
    consensus_ratio:
      typeof obj.consensus_ratio === 'string' ? obj.consensus_ratio : '0/0',
    summary: maskChatPii(obj.summary),
    proofs,
    evidence_refs: sanitizeStringArray(obj.evidence_refs, true),
    missing_evidence: sanitizeStringArray(obj.missing_evidence, true),
    recommended_next_step:
      typeof obj.recommended_next_step === 'string'
        ? maskChatPii(obj.recommended_next_step)
        : '',
    progress_events: sanitizeProgressEvents(obj.progress_events),
    telemetry: sanitizeTelemetry(obj.telemetry),
  }
}

function sanitizeResponse(value: unknown): AssistantQueryResponse | undefined {
  if (typeof value !== 'object' || value === null) return undefined
  const obj = value as Record<string, unknown>
  if (
    typeof obj.thread_id !== 'string' ||
    typeof obj.answer !== 'string' ||
    typeof obj.status !== 'string' ||
    !VALID_ASSISTANT_STATUSES.has(obj.status as AssistantStatus)
  ) {
    return undefined
  }
  const dataVersion =
    typeof obj.data_version === 'object' && obj.data_version !== null
      ? (obj.data_version as Record<string, unknown>)
      : {}
  return {
    thread_id: obj.thread_id,
    status: obj.status as AssistantStatus,
    answer: maskChatPii(obj.answer),
    facts:
      typeof obj.facts === 'object' && obj.facts !== null && !Array.isArray(obj.facts)
        ? (obj.facts as Record<string, unknown>)
        : {},
    filters_used:
      typeof obj.filters_used === 'object' &&
      obj.filters_used !== null &&
      !Array.isArray(obj.filters_used)
        ? (obj.filters_used as Record<string, unknown>)
        : {},
    evidence_refs: sanitizeStringArray(obj.evidence_refs, true),
    ui_actions: filterSafeUiActions(
      Array.isArray(obj.ui_actions) ? obj.ui_actions : [],
    ),
    data_version: {
      as_of_date:
        typeof dataVersion.as_of_date === 'string'
          ? dataVersion.as_of_date
          : '',
      rule_version:
        typeof dataVersion.rule_version === 'string'
          ? dataVersion.rule_version
          : '',
    },
    investigation_id:
      typeof obj.investigation_id === 'string' ? obj.investigation_id : null,
    investigation_report: sanitizeInvestigationReport(obj.investigation_report),
    progress_events: sanitizeProgressEvents(obj.progress_events),
    telemetry: sanitizeTelemetry(obj.telemetry),
    suggested_questions: sanitizeStringArray(obj.suggested_questions, true),
    advisory_only: true,
    disclaimer:
      typeof obj.disclaimer === 'string' ? obj.disclaimer : '',
    model: typeof obj.model === 'string' ? obj.model : 'mock',
    fallback_used: Boolean(obj.fallback_used),
  }
}

function sanitizeEntry(value: unknown): ChatHistoryEntry | null {
  if (typeof value !== 'object' || value === null) return null
  const obj = value as Record<string, unknown>
  if (
    typeof obj.id !== 'string' ||
    !obj.id.trim() ||
    (obj.role !== 'user' && obj.role !== 'assistant') ||
    typeof obj.text !== 'string' ||
    typeof obj.merchantId !== 'string' ||
    (obj.orderId !== null && typeof obj.orderId !== 'string')
  ) {
    return null
  }
  const safeResponse =
    obj.response !== undefined ? sanitizeResponse(obj.response) : undefined
  return {
    id: obj.id,
    role: obj.role,
    text: maskChatPii(obj.text),
    merchantId: obj.merchantId,
    orderId: obj.orderId,
    ...(safeResponse ? { response: safeResponse } : {}),
  }
}

export function parseStoredChatThreads(raw: string | null): ChatThread[] {
  if (!raw) return []
  try {
    const parsed: unknown = JSON.parse(raw)
    if (!Array.isArray(parsed)) return []
    const valid: ChatThread[] = []
    for (const item of parsed) {
      if (typeof item !== 'object' || item === null) continue
      const obj = item as Record<string, unknown>
      if (
        typeof obj.thread_id !== 'string' ||
        !obj.thread_id.trim() ||
        typeof obj.title !== 'string' ||
        typeof obj.updated_at !== 'string' ||
        !Array.isArray(obj.entries)
      ) {
        continue
      }
      const entries = obj.entries
        .map(sanitizeEntry)
        .filter((entry): entry is ChatHistoryEntry => entry !== null)
        .slice(-MAX_ENTRIES_PER_THREAD)
      if (entries.length === 0) continue
      valid.push({
        thread_id: obj.thread_id,
        title: buildThreadTitle(obj.title),
        updated_at: obj.updated_at,
        entries,
      })
    }
    return sortAndCapThreads(valid)
  } catch {
    return []
  }
}

function sortAndCapThreads(threads: readonly ChatThread[]): ChatThread[] {
  return [...threads]
    .sort((a, b) => b.updated_at.localeCompare(a.updated_at))
    .slice(0, MAX_CHAT_THREADS)
}

export function upsertChatThread(
  existing: readonly ChatThread[],
  incoming: ChatThread,
): ChatThread[] {
  const safeEntries = incoming.entries
    .map(sanitizeEntry)
    .filter((entry): entry is ChatHistoryEntry => entry !== null)
    .slice(-MAX_ENTRIES_PER_THREAD)
  if (!incoming.thread_id.trim() || safeEntries.length === 0) {
    return sortAndCapThreads(existing)
  }
  const normalized: ChatThread = {
    ...incoming,
    title: buildThreadTitle(incoming.title),
    entries: safeEntries,
  }
  const filtered = existing.filter(
    (item) => item.thread_id !== normalized.thread_id,
  )
  return sortAndCapThreads([normalized, ...filtered])
}

export function removeChatThread(
  existing: readonly ChatThread[],
  threadId: string,
): ChatThread[] {
  return existing.filter((item) => item.thread_id !== threadId)
}

export function selectMerchantHistoryTurns(
  entries: readonly ChatHistoryEntry[],
  merchantId: string,
  limit: number = MAX_HISTORY_TURNS,
): AssistantTurn[] {
  const maxItems = Math.max(0, limit)
  if (maxItems === 0) return []
  return entries
    .filter((item) => item.merchantId === merchantId)
    .slice(-maxItems)
    .map((item) => ({
      role: item.role,
      content: maskChatPii(item.text),
      merchant_id: item.merchantId,
      order_id: item.orderId,
    }))
}
