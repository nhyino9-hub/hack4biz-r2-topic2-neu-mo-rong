import type { UiAction, UiActionType } from './types.ts'

export type AppNavId =
  | 'overview'
  | 'orders'
  | 'cashflow'
  | 'reports'
  | 'tasks'
  | 'documents'
  | 'roles'
  | 'channels'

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
    case 'roles':
      return 'SC-8'
    case 'channels':
      return 'SC-1'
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
      return 'roles'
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
      return 'Phân quyền'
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
