import { KNOWN_ROOT_CAUSE_CODES } from './rootCauses.ts'
import type {
  ApprovalStatus,
  OrderPriority,
  OrderSummary,
  UiAction,
  UiActionType,
} from './types.ts'

export type AppNavId =
  | 'overview'
  | 'orders'
  | 'cashflow'
  | 'reports'
  | 'tasks'
  | 'documents'
  | 'channels'
  | 'audit'

const SAFE_UI_ACTIONS: ReadonlySet<UiActionType> = new Set<UiActionType>([
  'navigate',
  'apply_filter',
  'open_order',
  'highlight_evidence',
  'prefill_draft',
])

const FORBIDDEN_PARAM_KEYS: ReadonlySet<string> = new Set([
  'auto_approve',
  'auto_send',
  'execute_refund',
  'post_journal',
])

export function navIdToScreenId(
  nav: AppNavId,
  activeOrderId?: string | null,
): string {
  if (nav === 'orders' && activeOrderId) return 'SC-3'
  switch (nav) {
    case 'overview':
      return 'SC-1'
    case 'orders':
      return 'SC-2'
    case 'tasks':
      return 'SC-4'
    case 'reports':
      return 'SC-5'
    case 'documents':
      return 'SC-6'
    case 'cashflow':
      return 'SC-7'
    case 'channels':
      return 'SC-1'
    case 'audit':
      return 'SC-8'
  }
}

export function screenIdToNavId(screenId: string): AppNavId | null {
  switch (screenId.trim().toUpperCase()) {
    case 'SC-1':
      return 'overview'
    case 'SC-2':
    case 'SC-3':
      return 'orders'
    case 'SC-4':
      return 'tasks'
    case 'SC-5':
      return 'reports'
    case 'SC-6':
      return 'documents'
    case 'SC-7':
      return 'cashflow'
    case 'SC-8':
      return 'audit'
    default:
      return null
  }
}

export function screenLabel(screenId: string): string {
  switch (screenId.trim().toUpperCase()) {
    case 'SC-1':
      return 'Tổng quan'
    case 'SC-2':
      return 'Danh sách đơn lệch'
    case 'SC-3':
      return 'Chi tiết đơn'
    case 'SC-4':
      return 'Yêu cầu xử lý & duyệt'
    case 'SC-5':
      return 'Báo cáo & đề xuất kênh'
    case 'SC-6':
      return 'Hồ sơ & đồng ý'
    case 'SC-7':
      return 'Sức khỏe dòng tiền'
    case 'SC-8':
      return 'Nhật ký kiểm toán'
    default:
      return 'DOSANA'
  }
}

export function isSafeUiAction(action: UiAction): boolean {
  if (!SAFE_UI_ACTIONS.has(action.type)) return false
  for (const key of Object.keys(action.params ?? {})) {
    if (FORBIDDEN_PARAM_KEYS.has(key)) return false
  }
  return true
}

export function filterSafeUiActions(actions: readonly UiAction[]): UiAction[] {
  return actions.filter(isSafeUiAction)
}

export interface OrderFilterPatch {
  channelCode?: string
  rootCauseCode?: string
  priority?: OrderPriority
  approvalStatus?: ApprovalStatus
  onlyAnomalies?: boolean
}

export interface OrderFilterAvailableOptions {
  channels?: readonly string[]
  rootCauses?: readonly string[]
}

const VALID_PRIORITIES: ReadonlySet<OrderPriority> = new Set<OrderPriority>([
  'P1',
  'P2',
  'P3',
  'NONE',
])

const VALID_APPROVAL_STATUSES: ReadonlySet<ApprovalStatus> =
  new Set<ApprovalStatus>([
    'NONE',
    'PROPOSED',
    'PENDING_APPROVAL',
    'APPROVED',
    'REJECTED',
  ])

const CHANNEL_CODE_RE = /^[A-Z0-9_-]{2,24}$/

function readStringParam(
  params: Record<string, unknown>,
  snakeKey: string,
  camelKey: string,
): string | null {
  const raw = params[snakeKey] ?? params[camelKey]
  if (typeof raw !== 'string') return null
  const trimmed = raw.trim()
  return trimmed.length > 0 ? trimmed : null
}

function readBooleanParam(
  params: Record<string, unknown>,
  snakeKey: string,
  camelKey: string,
): boolean | undefined {
  const raw = params[snakeKey] ?? params[camelKey]
  if (typeof raw === 'boolean') return raw
  if (typeof raw === 'string') {
    const normalized = raw.trim().toLowerCase()
    if (normalized === 'true') return true
    if (normalized === 'false') return false
  }
  return undefined
}

function matchCaseInsensitive(
  candidate: string,
  available: readonly string[],
): string | undefined {
  const upper = candidate.toUpperCase()
  return available.find((opt) => opt.toUpperCase() === upper)
}

export function isAnomalousOrder(
  order: Pick<OrderSummary, 'root_cause_code'>,
): boolean {
  return order.root_cause_code !== 'NONE' && order.root_cause_code !== 'IN_TRANSIT'
}

export function parseOrderFilterAction(
  params: Record<string, unknown> | null | undefined,
  options?: OrderFilterAvailableOptions,
): OrderFilterPatch {
  if (!params || typeof params !== 'object') return {}

  const patch: OrderFilterPatch = {}

  const rawChannel = readStringParam(params, 'channel_code', 'channelCode')
  if (rawChannel) {
    const upper = rawChannel.toUpperCase()
    if (CHANNEL_CODE_RE.test(upper)) {
      if (options?.channels) {
        const matched = matchCaseInsensitive(upper, options.channels)
        if (matched) patch.channelCode = matched
      } else {
        patch.channelCode = upper
      }
    }
  }

  const rawRootCause = readStringParam(
    params,
    'root_cause_code',
    'rootCauseCode',
  )
  if (rawRootCause) {
    const upper = rawRootCause.toUpperCase()
    if (options?.rootCauses) {
      const matched = matchCaseInsensitive(upper, options.rootCauses)
      if (matched) patch.rootCauseCode = matched
    } else if (KNOWN_ROOT_CAUSE_CODES.has(upper)) {
      patch.rootCauseCode = upper
    }
  }

  const rawPriority = readStringParam(params, 'priority', 'priority')
  if (rawPriority) {
    const upper = rawPriority.toUpperCase() as OrderPriority
    if (VALID_PRIORITIES.has(upper)) {
      patch.priority = upper
    }
  }

  const rawApproval = readStringParam(
    params,
    'approval_status',
    'approvalStatus',
  )
  if (rawApproval) {
    const upper = rawApproval.toUpperCase() as ApprovalStatus
    if (VALID_APPROVAL_STATUSES.has(upper)) {
      patch.approvalStatus = upper
    }
  }

  const onlyAnomalies = readBooleanParam(
    params,
    'only_anomalies',
    'onlyAnomalies',
  )
  if (onlyAnomalies !== undefined) {
    patch.onlyAnomalies = onlyAnomalies
  }

  return patch
}
