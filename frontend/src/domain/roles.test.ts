import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import type { DemoActor, PermissionItem, RoleView } from './types.ts'
import {
  actorRoleHeaderValue,
  actorRoleLabel,
  permissionLabelVi,
  pickDefaultRoleActor,
  sortRoles,
  togglePermission,
} from './roles.ts'

const PERMISSION_ITEMS: PermissionItem[] = [
  { code: 'reconciliation.view', label: 'Xem đối soát và chi tiết đơn' },
  { code: 'roles.configure', label: 'Cấu hình vai trò và chính sách duyệt' },
]

const ACTORS: DemoActor[] = [
  {
    actor_id: 'mch018_role_accountant_actor',
    display_name: 'Kế toán viên demo',
    role: 'SUBMITTER',
    merchant_id: 'MCH-018',
    role_id: 'mch018_role_accountant',
    role_name: 'Kế toán',
    permissions: ['reconciliation.view', 'proposal.submit'],
  },
  {
    actor_id: 'owner_01',
    display_name: 'Chủ cửa hàng demo',
    role: 'APPROVER_L2',
    merchant_id: 'MCH-018',
    role_id: 'mch018_role_owner',
    role_name: 'Chủ shop',
    permissions: ['roles.configure', 'reconciliation.view'],
  },
]

describe('actor role labels and headers', () => {
  it('prefers role_name for display and role_id for the demo role header', () => {
    assert.equal(actorRoleLabel(ACTORS[0]), 'Kế toán')
    assert.equal(actorRoleHeaderValue(ACTORS[0]), 'mch018_role_accountant')
  })

  it('falls back to legacy role label and role alias when role fields are missing', () => {
    const legacy: DemoActor = {
      actor_id: 'acc_staff_01',
      display_name: 'Kế toán viên demo',
      role: 'SUBMITTER',
      merchant_id: 'MCH-018',
    }
    assert.equal(actorRoleLabel(legacy), 'Người lập')
    assert.equal(actorRoleHeaderValue(legacy), 'SUBMITTER')
  })
})

describe('pickDefaultRoleActor', () => {
  it('picks the shop owner as the default operator', () => {
    const picked = pickDefaultRoleActor(ACTORS)
    assert.equal(picked?.actor_id, 'owner_01')
  })

  it('prefers the actor holding roles.configure even without a role_name', () => {
    const picked = pickDefaultRoleActor([
      ACTORS[0],
      {
        actor_id: 'custom_admin',
        display_name: 'Quản trị',
        role: 'SUBMITTER',
        merchant_id: 'MCH-018',
        permissions: ['roles.configure'],
      },
    ])
    assert.equal(picked?.actor_id, 'custom_admin')
  })

  it('returns null for an empty roster', () => {
    assert.equal(pickDefaultRoleActor([]), null)
  })
})

describe('role permission editing helpers', () => {
  it('toggles a permission on and off without mutating input', () => {
    const initial = ['reconciliation.view']
    const added = togglePermission(initial, 'roles.configure', true)
    assert.deepEqual(added, ['reconciliation.view', 'roles.configure'])
    assert.deepEqual(initial, ['reconciliation.view'])

    const removed = togglePermission(added, 'reconciliation.view', false)
    assert.deepEqual(removed, ['roles.configure'])
  })

  it('keeps the list unchanged when toggling to the current state', () => {
    assert.deepEqual(togglePermission(['proposal.submit'], 'proposal.submit', true), [
      'proposal.submit',
    ])
    assert.deepEqual(togglePermission(['proposal.submit'], 'proposal.approve_l1', false), [
      'proposal.submit',
    ])
  })

  it('resolves Vietnamese permission labels with fallback', () => {
    assert.equal(
      permissionLabelVi('reconciliation.view', PERMISSION_ITEMS),
      'Xem đối soát và chi tiết đơn',
    )
    assert.equal(
      permissionLabelVi('proposal.submit', PERMISSION_ITEMS),
      'Gửi đề xuất xử lý',
    )
    assert.equal(permissionLabelVi('unknown.permission', PERMISSION_ITEMS), 'unknown.permission')
  })

  it('sorts template roles before custom roles', () => {
    const roles: RoleView[] = [
      {
        role_id: 'z_custom',
        name: 'Thu quỹ',
        is_template: false,
        permissions: [],
        actor_count: 0,
      },
      {
        role_id: 'a_template',
        name: 'Chủ shop',
        is_template: true,
        permissions: [],
        actor_count: 1,
      },
    ]
    assert.deepEqual(
      sortRoles(roles).map((role) => role.role_id),
      ['a_template', 'z_custom'],
    )
  })
})
