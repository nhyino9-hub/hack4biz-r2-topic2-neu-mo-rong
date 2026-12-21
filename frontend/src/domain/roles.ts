import type {
  ApprovalPolicy,
  DemoActor,
  PermissionItem,
  RoleView,
} from './types.ts'
import { demoRoleLabelVi } from './approval.ts'

export const ROLE_CONFIGURE_PERMISSION = 'roles.configure'

export interface PolicyCard {
  policy: ApprovalPolicy
  title: string
  description: string
}

export const POLICY_CARDS: readonly PolicyCard[] = [
  {
    policy: 'DUAL_CONTROL',
    title: 'Doanh nghiệp nhiều người: hai người duyệt khác nhau',
    description:
      'Người lập đề xuất không tự duyệt. Việc cần duyệt cấp 2 phải có hai người khác nhau xác nhận.',
  },
  {
    policy: 'SOLE_OWNER_2STEP',
    title: 'Hộ một chủ: chủ duyệt rồi xác nhận lại',
    description:
      'Chủ cửa hàng có thể tự nộp, duyệt bước 1 và xác nhận bước 2 trên cùng một đề xuất.',
  },
]

const PERMISSION_FALLBACK_LABELS: Record<string, string> = {
  'reconciliation.view': 'Xem đối soát và chi tiết đơn',
  'proposal.submit': 'Gửi đề xuất xử lý',
  'proposal.approve_l1': 'Duyệt đề xuất cấp 1',
  'proposal.approve_l2': 'Duyệt đề xuất cấp 2',
  'consent.manage': 'Quản lý đồng ý chia sẻ và AI',
  'roles.configure': 'Cấu hình vai trò và chính sách duyệt',
  'vpbank_summary.view': 'Xem tóm tắt VPBank',
}

export function permissionLabelVi(
  code: string,
  permissionItems: readonly PermissionItem[] = [],
): string {
  return (
    permissionItems.find((item) => item.code === code)?.label ??
    PERMISSION_FALLBACK_LABELS[code] ??
    code
  )
}

export function policyLabelVi(policy: ApprovalPolicy): string {
  return policy === 'SOLE_OWNER_2STEP'
    ? 'Hộ một chủ: chủ duyệt rồi xác nhận lại'
    : 'Doanh nghiệp nhiều người: hai người duyệt khác nhau'
}

export function actorRoleLabel(actor: DemoActor): string {
  const roleName = actor.role_name?.trim()
  return roleName ? roleName : demoRoleLabelVi(actor.role)
}

export function actorRoleHeaderValue(actor: DemoActor): string {
  const roleId = actor.role_id?.trim()
  return roleId ? roleId : actor.role
}

export function pickDefaultRoleActor(actors: readonly DemoActor[]): DemoActor | null {
  if (actors.length === 0) return null
  const withConfigure = actors.find((actor) =>
    (actor.permissions ?? []).includes(ROLE_CONFIGURE_PERMISSION),
  )
  if (withConfigure) return withConfigure
  const namedOwner = actors.find((actor) => actor.role_name?.trim() === 'Chủ shop')
  if (namedOwner) return namedOwner
  const legacyOwner = actors.find((actor) => actor.role === 'APPROVER_L2')
  if (legacyOwner) return legacyOwner
  return actors[0]
}

export function togglePermission(
  permissions: readonly string[],
  code: string,
  enabled: boolean,
): string[] {
  const has = permissions.includes(code)
  if (enabled && !has) return [...permissions, code]
  if (!enabled && has) return permissions.filter((item) => item !== code)
  return [...permissions]
}

export function sortRoles(roles: readonly RoleView[]): RoleView[] {
  return [...roles].sort((a, b) => {
    if (a.is_template !== b.is_template) return a.is_template ? -1 : 1
    return a.name.localeCompare(b.name, 'vi')
  })
}
