import { useCallback, useEffect, useId, useState } from 'react'
import {
  CircleAlert,
  CircleCheck,
  LoaderCircle,
  Pencil,
  Plus,
  ShieldCheck,
  Trash2,
  TriangleAlert,
  Users,
} from 'lucide-react'
import { ApiError } from '@/application/errors'
import { useApprovalService, useRoleConfigService } from '@/di/context'
import type {
  ApprovalPolicy,
  DemoActor,
  Merchant,
  RoleView,
  RolesConfigResponse,
} from '@/domain/types'
import { filterDemoActorsByMerchant } from '@/domain/approval'
import {
  POLICY_CARDS,
  ROLE_CONFIGURE_PERMISSION,
  actorRoleLabel,
  permissionLabelVi,
  pickDefaultRoleActor,
  policyLabelVi,
  sortRoles,
  togglePermission,
} from '@/domain/roles'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

interface RoleConfigProps {
  merchant: Merchant
}

function roleErrorText(err: unknown): string {
  if (err instanceof ApiError) {
    switch (err.code) {
      case 'ROLE_NAME_CONFLICT':
        return 'Tên vai trò đã tồn tại trong cửa hàng.'
      case 'ROLE_IN_USE':
        return 'Vai trò đang được gán cho người trong cửa hàng nên không thể xóa.'
      case 'ROLE_FORBIDDEN':
        return (
          err.detail ??
          'Người đang thao tác không có quyền cấu hình vai trò và chính sách duyệt.'
        )
      case 'ACTOR_REQUIRED':
        return 'Không xác định được người thao tác. Vui lòng chọn lại người thao tác.'
      case 'NOT_FOUND':
        return 'Không tìm thấy dữ liệu phù hợp trong cửa hàng này.'
      case 'VALIDATION_ERROR':
        return err.detail ?? 'Thông tin nhập chưa hợp lệ. Vui lòng kiểm tra lại.'
      default:
        return err.detail ?? `Không thể thực hiện thao tác (HTTP ${err.status}).`
    }
  }
  if (err instanceof TypeError) {
    return 'Không kết nối được backend. Vui lòng kiểm tra kết nối và thử lại.'
  }
  if (err instanceof Error && err.message) return err.message
  return 'Không thể thực hiện thao tác. Vui lòng thử lại.'
}

function PermissionChecklist({
  idPrefix,
  permissions,
  selected,
  disabled,
  onChange,
}: {
  idPrefix: string
  permissions: RolesConfigResponse['permissions']
  selected: string[]
  disabled: boolean
  onChange: (next: string[]) => void
}) {
  return (
    <div className="grid gap-2 sm:grid-cols-2">
      {permissions.map((permission) => {
        const checked = selected.includes(permission.code)
        const inputId = `${idPrefix}-${permission.code.replace(/[^a-z0-9]+/gi, '-')}`
        return (
          <label
            key={permission.code}
            htmlFor={inputId}
            className="flex cursor-pointer items-start gap-2 rounded-lg border border-surface-border-subtle bg-surface-subtle px-3 py-2 text-[13px] text-ink transition-colors hover:bg-surface-hover"
          >
            <input
              id={inputId}
              type="checkbox"
              checked={checked}
              disabled={disabled}
              onChange={(event) =>
                onChange(
                  togglePermission(selected, permission.code, event.target.checked),
                )
              }
              className="mt-0.5 size-4 shrink-0 accent-brand"
            />
            <span>{permission.label}</span>
          </label>
        )
      })}
    </div>
  )
}

export function RoleConfig({ merchant }: RoleConfigProps) {
  const roleService = useRoleConfigService()
  const approvalService = useApprovalService()
  const idPrefix = useId()
  const liveMode = roleService.isLiveMode()

  const [actors, setActors] = useState<DemoActor[]>([])
  const [config, setConfig] = useState<RolesConfigResponse | null>(null)
  const [selectedActorId, setSelectedActorId] = useState<string>('')
  const [loading, setLoading] = useState<boolean>(liveMode)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState<number>(0)

  const [busy, setBusy] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)

  const [newRoleName, setNewRoleName] = useState<string>('')
  const [newRolePermissions, setNewRolePermissions] = useState<string[]>([])
  const [editingRoleId, setEditingRoleId] = useState<string | null>(null)
  const [editName, setEditName] = useState<string>('')
  const [editPermissions, setEditPermissions] = useState<string[]>([])

  const loadAll = useCallback(
    async (
      actingActorId: string | null,
      signal?: AbortSignal,
    ): Promise<{
      actors: DemoActor[]
      acting: DemoActor
      config: RolesConfigResponse
    }> => {
      const roster = await approvalService.getDemoActors(signal)
      const merchantActors = filterDemoActorsByMerchant(
        roster,
        merchant.merchant_id,
      )
      if (merchantActors.length === 0) {
        throw new Error(
          `Không tìm thấy người thao tác cho cửa hàng ${merchant.trade_name}.`,
        )
      }
      const acting =
        (actingActorId
          ? merchantActors.find((actor) => actor.actor_id === actingActorId)
          : undefined) ??
        pickDefaultRoleActor(merchantActors) ??
        merchantActors[0]
      const rolesConfig = await roleService.getRoles(
        merchant.merchant_id,
        acting,
        signal,
      )
      return { actors: merchantActors, acting, config: rolesConfig }
    },
    [
      approvalService,
      roleService,
      merchant.merchant_id,
      merchant.trade_name,
    ],
  )

  useEffect(() => {
    if (!liveMode) return
    const controller = new AbortController()
    loadAll(null, controller.signal)
      .then((data) => {
        if (controller.signal.aborted) return
        setActors(data.actors)
        setSelectedActorId(data.acting.actor_id)
        setConfig(data.config)
        setLoadError(null)
      })
      .catch((err: unknown) => {
        if (controller.signal.aborted) return
        setConfig(null)
        setLoadError(roleErrorText(err))
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })
    return () => controller.abort()
  }, [liveMode, loadAll, retryCount])

  const selectedActor =
    actors.find((actor) => actor.actor_id === selectedActorId) ?? null
  const canConfigure = selectedActor
    ? (selectedActor.permissions ?? []).includes(ROLE_CONFIGURE_PERMISSION)
    : false

  const reloadAfterAction = async (
    actingActorId: string,
    message: string,
  ) => {
    const data = await loadAll(actingActorId)
    setActors(data.actors)
    setSelectedActorId(data.acting.actor_id)
    setConfig(data.config)
    setLoadError(null)
    setNotice(message)
  }

  const runAction = async (
    actionKey: string,
    work: (actor: DemoActor) => Promise<string | void>,
  ): Promise<boolean> => {
    const actor = selectedActor
    if (!actor || busy !== null) return false
    setBusy(actionKey)
    setActionError(null)
    setNotice(null)
    try {
      const message = await work(actor)
      await reloadAfterAction(
        actor.actor_id,
        message ?? 'Đã cập nhật phân quyền.',
      )
      return true
    } catch (err) {
      setActionError(roleErrorText(err))
      return false
    } finally {
      setBusy(null)
    }
  }

  const handlePolicyChange = (policy: ApprovalPolicy) => {
    if (!config || busy !== null || config.policy === policy) return
    void runAction('policy', async (actor) => {
      await roleService.updatePolicy(merchant.merchant_id, actor, policy)
      return `Đã chuyển chế độ phê duyệt sang: ${policyLabelVi(policy)}.`
    })
  }

  const handleCreateRole = () => {
    const name = newRoleName.trim()
    if (!name || busy !== null || newRolePermissions.length === 0) return
    void (async () => {
      const ok = await runAction('create', async (actor) => {
        await roleService.createRole(
          merchant.merchant_id,
          actor,
          name,
          newRolePermissions,
        )
        return `Đã tạo vai trò "${name}".`
      })
      if (ok) {
        setNewRoleName('')
        setNewRolePermissions([])
      }
    })()
  }

  const startEditRole = (role: RoleView) => {
    setEditingRoleId(role.role_id)
    setEditName(role.name)
    setEditPermissions([...role.permissions])
    setActionError(null)
    setNotice(null)
  }

  const cancelEditRole = () => {
    setEditingRoleId(null)
    setEditName('')
    setEditPermissions([])
  }

  const handleSaveRole = (roleId: string) => {
    const name = editName.trim()
    if (!name || busy !== null) return
    void runAction(`edit:${roleId}`, async (actor) => {
      await roleService.updateRole(
        merchant.merchant_id,
        actor,
        roleId,
        name,
        editPermissions,
      )
      setEditingRoleId(null)
      return `Đã lưu vai trò "${name}".`
    })
  }

  const handleDeleteRole = (role: RoleView) => {
    if (busy !== null) return
    void runAction(`delete:${role.role_id}`, async (actor) => {
      await roleService.deleteRole(merchant.merchant_id, actor, role.role_id)
      if (editingRoleId === role.role_id) setEditingRoleId(null)
      return `Đã xóa vai trò "${role.name}".`
    })
  }

  const handleAssignActorRole = (target: DemoActor, roleId: string) => {
    if (busy !== null || target.role_id === roleId) return
    void runAction(`assign:${target.actor_id}`, async (actor) => {
      const result = await roleService.assignActorRole(
        merchant.merchant_id,
        actor,
        target.actor_id,
        roleId,
      )
      return `Đã gán ${target.display_name} vào vai trò ${result.role_name}.`
    })
  }

  const handleActorSwitch = (actorId: string) => {
    setSelectedActorId(actorId)
    setActionError(null)
    setNotice(null)
  }

  const screenHeader = (
    <header className="surface p-5 sm:p-6">
      <p className="text-xs font-medium text-ink-muted">{merchant.trade_name}</p>
      <h2 className="mt-1 text-[22px] font-bold tracking-tight text-ink sm:text-[24px]">
        Phân quyền
      </h2>
      <p className="mt-1 text-[13px] text-ink-secondary">
        Ai được làm gì trong cửa hàng
      </p>
    </header>
  )

  if (!liveMode) {
    return (
      <div className="space-y-4">
        {screenHeader}
        <Alert
          role="status"
          className="border-status-warning-fg/30 bg-status-warning-bg px-4 py-3 text-status-warning-fg"
        >
          <TriangleAlert aria-hidden="true" />
          <AlertDescription className="text-sm font-medium text-status-warning-fg">
            Màn Phân quyền cần kết nối backend. Vui lòng đặt VITE_API_URL để xem
            và cấu hình vai trò, chế độ phê duyệt của cửa hàng.
          </AlertDescription>
        </Alert>
      </div>
    )
  }

  const roles = config ? sortRoles(config.roles) : []
  const actorSelectId = `${idPrefix}-acting-actor`
  const newRoleNameId = `${idPrefix}-new-role-name`
  const editRoleNameId = `${idPrefix}-edit-role-name`

  return (
    <div className="space-y-4">
      {screenHeader}

      {loading && (
        <Card role="status" aria-live="polite">
          <CardContent className="text-sm text-muted-foreground">
            Đang tải phân quyền của {merchant.trade_name}...
          </CardContent>
        </Card>
      )}

      {!loading && loadError && (
        <Alert
          variant="destructive"
          className="border-destructive/40 bg-destructive/5"
        >
          <CircleAlert aria-hidden="true" />
          <AlertDescription className="flex flex-wrap items-center justify-between gap-3">
            <span>{loadError}</span>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => {
                setLoading(true)
                setLoadError(null)
                setRetryCount((n) => n + 1)
              }}
            >
              Thử lại
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {!loading && !loadError && config && (
        <>
          {notice && (
            <Alert
              role="status"
              className="border-status-success-fg/30 bg-status-success-bg px-4 py-2.5 text-status-success-fg"
            >
              <CircleCheck aria-hidden="true" />
              <AlertDescription className="text-sm font-medium text-status-success-fg">
                {notice}
              </AlertDescription>
            </Alert>
          )}

          {actionError && (
            <Alert
              variant="destructive"
              role="alert"
              className="border-destructive/40 bg-destructive/5"
            >
              <CircleAlert aria-hidden="true" />
              <AlertDescription className="text-sm">
                {actionError}
              </AlertDescription>
            </Alert>
          )}

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <ShieldCheck
                  className="size-4 shrink-0 text-brand"
                  aria-hidden="true"
                />
                <h3 className="text-[15px] font-semibold text-ink">
                  Người đang thao tác
                </h3>
              </CardTitle>
              <CardDescription>
                Chọn người thao tác để cho biết ai đang thay đổi phân quyền.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="space-y-1.5">
                <Label
                  htmlFor={actorSelectId}
                  className="text-xs font-semibold text-ink-secondary"
                >
                  Người đang thao tác
                </Label>
                <Select
                  value={selectedActor?.actor_id ?? ''}
                  onValueChange={handleActorSwitch}
                  disabled={busy !== null}
                >
                  <SelectTrigger id={actorSelectId} className="h-9 w-full bg-card">
                    <SelectValue placeholder="Chọn người thao tác" />
                  </SelectTrigger>
                  <SelectContent position="popper" className="max-h-72">
                    {actors.map((actor) => (
                      <SelectItem key={actor.actor_id} value={actor.actor_id}>
                        {actorRoleLabel(actor)} — {actor.display_name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              {selectedActor && !canConfigure && (
                <Alert
                  role="status"
                  className="border-status-warning-fg/30 bg-status-warning-bg px-3.5 py-2.5 text-status-warning-fg"
                >
                  <TriangleAlert aria-hidden="true" />
                  <AlertDescription className="text-sm font-medium text-status-warning-fg">
                    Người đang thao tác chưa có quyền cấu hình vai trò. Chọn Chủ
                    shop hoặc vai trò có quyền &ldquo;Cấu hình vai trò và chính
                    sách duyệt&rdquo; để lưu thay đổi.
                  </AlertDescription>
                </Alert>
              )}
            </CardContent>
          </Card>

          <section aria-label="Chế độ phê duyệt">
            <Card>
              <CardHeader>
                <CardTitle>
                  <h3 className="text-[15px] font-semibold text-ink">
                    Chế độ phê duyệt
                  </h3>
                </CardTitle>
                <CardDescription>
                  Ai phê duyệt đề xuất xử lý của cửa hàng.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid gap-3 sm:grid-cols-2">
                  {POLICY_CARDS.map((card) => {
                    const active = config.policy === card.policy
                    const busyPolicy = busy === 'policy'
                    return (
                      <button
                        key={card.policy}
                        type="button"
                        aria-pressed={active}
                        disabled={busy !== null}
                        onClick={() => handlePolicyChange(card.policy)}
                        className={`rounded-xl border p-4 text-left transition-colors disabled:cursor-not-allowed disabled:opacity-60 ${
                          active
                            ? 'border-brand bg-status-success-bg/60'
                            : 'border-surface-border bg-card hover:bg-surface-hover'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <span className="text-sm font-semibold text-ink">
                            {card.title}
                          </span>
                          {active && (
                            <Badge
                              variant="outline"
                              className="border-status-success-fg/30 bg-status-success-bg text-status-success-fg"
                            >
                              Đang dùng
                            </Badge>
                          )}
                        </div>
                        <p className="mt-1.5 text-xs leading-relaxed text-ink-muted">
                          {card.description}
                        </p>
                        {busyPolicy && (
                          <p
                            role="status"
                            className="mt-2 flex items-center gap-1.5 text-xs text-ink-muted"
                          >
                            <LoaderCircle
                              className="size-3.5 animate-spin"
                              aria-hidden="true"
                            />
                            Đang lưu chế độ...
                          </p>
                        )}
                      </button>
                    )
                  })}
                </div>
              </CardContent>
            </Card>
          </section>

          <section aria-label="Vai trò trong cửa hàng">
            <Card>
              <CardHeader>
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      <Users
                        className="size-4 shrink-0 text-brand"
                        aria-hidden="true"
                      />
                      <h3 className="text-[15px] font-semibold text-ink">
                        Vai trò trong cửa hàng
                      </h3>
                    </CardTitle>
                    <CardDescription>
                      Mỗi vai trò gồm các quyền được tick bên dưới.
                    </CardDescription>
                  </div>
                  <span className="text-xs font-medium text-ink-muted tabular-nums">
                    {roles.length} vai trò
                  </span>
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                {roles.length === 0 && (
                  <p className="text-sm text-ink-muted">
                    Cửa hàng chưa có vai trò nào.
                  </p>
                )}
                {roles.map((role) => {
                  const editing = editingRoleId === role.role_id
                  const roleBusyKey = `edit:${role.role_id}`
                  const deleteBusyKey = `delete:${role.role_id}`
                  return (
                    <div
                      key={role.role_id}
                      className="space-y-3 rounded-xl border border-surface-border bg-surface-tint p-4"
                    >
                      {editing ? (
                        <div className="space-y-3">
                          <div className="space-y-1.5">
                            <Label
                              htmlFor={`${editRoleNameId}-${role.role_id}`}
                              className="text-xs font-semibold text-ink-secondary"
                            >
                              Tên vai trò
                            </Label>
                            <Input
                              id={`${editRoleNameId}-${role.role_id}`}
                              type="text"
                              className="h-9 bg-card"
                              value={editName}
                              disabled={busy !== null}
                              onChange={(event) => setEditName(event.target.value)}
                            />
                          </div>
                          <PermissionChecklist
                            idPrefix={`${idPrefix}-edit-${role.role_id}`}
                            permissions={config.permissions}
                            selected={editPermissions}
                            disabled={busy !== null}
                            onChange={setEditPermissions}
                          />
                          <div className="flex flex-wrap gap-2">
                            <Button
                              type="button"
                              size="sm"
                              disabled={
                                busy !== null || editName.trim().length === 0
                              }
                              onClick={() => handleSaveRole(role.role_id)}
                            >
                              {busy === roleBusyKey && (
                                <LoaderCircle
                                  className="size-3.5 animate-spin"
                                  aria-hidden="true"
                                />
                              )}
                              Lưu vai trò
                            </Button>
                            <Button
                              type="button"
                              variant="ghost"
                              size="sm"
                              disabled={busy !== null}
                              onClick={cancelEditRole}
                            >
                              Hủy
                            </Button>
                          </div>
                        </div>
                      ) : (
                        <>
                          <div className="flex flex-wrap items-start justify-between gap-2">
                            <div className="flex flex-wrap items-center gap-2">
                              <h4 className="text-sm font-semibold text-ink">
                                {role.name}
                              </h4>
                              {role.is_template && (
                                <Badge
                                  variant="outline"
                                  className="border-surface-border bg-surface-subtle text-ink-secondary"
                                >
                                  Vai mẫu
                                </Badge>
                              )}
                            </div>
                            <span className="text-xs font-medium text-ink-muted tabular-nums">
                              {role.actor_count} người
                            </span>
                          </div>

                          {role.permissions.length === 0 ? (
                            <p className="text-xs text-ink-muted">
                              Vai trò chưa có quyền nào.
                            </p>
                          ) : (
                            <ul className="flex flex-wrap gap-1.5">
                              {role.permissions.map((code) => (
                                <li key={code}>
                                  <Badge
                                    variant="outline"
                                    className="border-surface-border-subtle bg-card text-[11px] font-medium text-ink-secondary"
                                  >
                                    {permissionLabelVi(code, config.permissions)}
                                  </Badge>
                                </li>
                              ))}
                            </ul>
                          )}

                          <div className="flex flex-wrap gap-2">
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              disabled={busy !== null}
                              onClick={() => startEditRole(role)}
                            >
                              <Pencil className="size-3.5" aria-hidden="true" />
                              Sửa
                            </Button>
                            <Button
                              type="button"
                              variant="destructive"
                              size="sm"
                              disabled={busy !== null}
                              onClick={() => handleDeleteRole(role)}
                            >
                              {busy === deleteBusyKey ? (
                                <LoaderCircle
                                  className="size-3.5 animate-spin"
                                  aria-hidden="true"
                                />
                              ) : (
                                <Trash2
                                  className="size-3.5"
                                  aria-hidden="true"
                                />
                              )}
                              Xóa
                            </Button>
                          </div>
                        </>
                      )}
                    </div>
                  )
                })}
              </CardContent>
            </Card>
          </section>

          <section aria-label="Tạo vai trò mới">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Plus className="size-4 shrink-0 text-brand" aria-hidden="true" />
                  <h3 className="text-[15px] font-semibold text-ink">
                    Tạo vai trò mới
                  </h3>
                </CardTitle>
                <CardDescription>
                  Đặt tên dễ hiểu và tick các quyền vai trò này được làm.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="space-y-1.5">
                  <Label
                    htmlFor={newRoleNameId}
                    className="text-xs font-semibold text-ink-secondary"
                  >
                    Tên vai trò
                  </Label>
                  <Input
                    id={newRoleNameId}
                    type="text"
                    className="h-9 bg-card"
                    placeholder="Ví dụ: Thu quỹ ca tối"
                    value={newRoleName}
                    disabled={busy !== null}
                    onChange={(event) => setNewRoleName(event.target.value)}
                  />
                </div>
                <PermissionChecklist
                  idPrefix={`${idPrefix}-new-role`}
                  permissions={config.permissions}
                  selected={newRolePermissions}
                  disabled={busy !== null}
                  onChange={setNewRolePermissions}
                />
                <div className="flex flex-wrap items-center gap-2">
                  <Button
                    type="button"
                    disabled={
                      busy !== null ||
                      newRoleName.trim().length === 0 ||
                      newRolePermissions.length === 0
                    }
                    onClick={handleCreateRole}
                  >
                    {busy === 'create' && (
                      <LoaderCircle
                        className="size-3.5 animate-spin"
                        aria-hidden="true"
                      />
                    )}
                    Tạo vai trò
                  </Button>
                  {newRolePermissions.length === 0 && (
                    <span className="text-xs text-ink-muted">
                      Tick ít nhất một quyền để tạo vai trò.
                    </span>
                  )}
                </div>
              </CardContent>
            </Card>
          </section>

          <section aria-label="Gán vai trò cho người thao tác">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Users
                    className="size-4 shrink-0 text-brand"
                    aria-hidden="true"
                  />
                  <h3 className="text-[15px] font-semibold text-ink">
                    Gán vai trò cho người thao tác
                  </h3>
                </CardTitle>
                <CardDescription>
                  Chọn vai trò cho từng người trong cửa hàng.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                {actors.map((target) => {
                  const assignSelectId = `${idPrefix}-assign-${target.actor_id}`
                  const assignBusyKey = `assign:${target.actor_id}`
                  return (
                    <div
                      key={target.actor_id}
                      className="flex flex-col gap-2 rounded-xl border border-surface-border bg-surface-tint p-3.5 sm:flex-row sm:items-center sm:justify-between"
                    >
                      <div className="min-w-0">
                        <p className="text-sm font-semibold text-ink">
                          {target.display_name}
                        </p>
                        <p className="text-xs text-ink-muted">
                          {target.actor_id}
                        </p>
                      </div>
                      <div className="flex items-center gap-2">
                        {busy === assignBusyKey && (
                          <LoaderCircle
                            className="size-3.5 animate-spin text-ink-muted"
                            aria-hidden="true"
                          />
                        )}
                        <Label htmlFor={assignSelectId} className="sr-only">
                          Vai trò của {target.display_name}
                        </Label>
                        <Select
                          value={target.role_id ?? ''}
                          onValueChange={(value) =>
                            handleAssignActorRole(target, value)
                          }
                          disabled={busy !== null}
                        >
                          <SelectTrigger
                            id={assignSelectId}
                            className="h-9 w-full min-w-48 bg-card sm:w-auto"
                          >
                            <SelectValue placeholder="Chọn vai trò" />
                          </SelectTrigger>
                          <SelectContent position="popper" className="max-h-72">
                            {roles.map((role) => (
                              <SelectItem
                                key={role.role_id}
                                value={role.role_id}
                              >
                                {role.name}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                  )
                })}
              </CardContent>
            </Card>
          </section>
        </>
      )}
    </div>
  )
}
