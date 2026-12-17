import type { ConsultStatus } from './types.ts'

// SC-7: phân công RM demo. shortcut: gắn cứng cho demo, thay bằng phân quyền từ phiên đăng nhập (Task 3.1).
export const RM_DEMO = {
  name: 'RM VPBank (demo)',
  assignedMerchantIds: ['MCH-018', 'MCH-011', 'MCH-005', 'MCH-022'],
} as const

export const CONSULT_STEPS: readonly { status: ConsultStatus; label: string }[] = [
  { status: 'SENT', label: 'Đã gửi' },
  { status: 'RECEIVED', label: 'Đã tiếp nhận' },
  { status: 'CONTACTED', label: 'Đã liên hệ' },
]

export function nextConsultStatus(current: ConsultStatus | null): ConsultStatus | null {
  if (current === null) return 'SENT'
  if (current === 'SENT') return 'RECEIVED'
  if (current === 'RECEIVED') return 'CONTACTED'
  return null
}
