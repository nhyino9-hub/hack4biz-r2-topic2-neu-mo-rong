import { useId, useState } from 'react'
import { CheckCircleIcon, UsersThreeIcon } from '@phosphor-icons/react'
import type { ApprovalLevel } from '../apiClient.ts'
import {
  MAKER_CHECKER_THRESHOLD_VND,
  requiresSecondApprover,
  sameApprover,
} from '../approval.ts'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

export interface ApprovalFormProps {
  amount_vnd: number
  changes_books: boolean
  approval_level: ApprovalLevel
}

interface MockApprovalRecord {
  id: number
  approver1: string
  approver2: string | null
  submittedAt: string
}

const intFormatter = new Intl.NumberFormat('vi-VN')

function formatVnd(amount: number): string {
  return `${intFormatter.format(amount)} ₫`
}

export function ApprovalForm({
  amount_vnd,
  changes_books,
  approval_level,
}: ApprovalFormProps) {
  const idPrefix = useId()
  const [approver1, setApprover1] = useState<string>('')
  const [approver2, setApprover2] = useState<string>('')
  const [records, setRecords] = useState<MockApprovalRecord[]>([])
  const [justSubmitted, setJustSubmitted] = useState<boolean>(false)

  const policyRequiresSecond = requiresSecondApprover(amount_vnd, changes_books)

  if (approval_level === 0 && !policyRequiresSecond) {
    return (
      <Alert
        role="status"
        className="border-emerald-300 bg-emerald-50 px-4 py-3 text-emerald-900"
      >
        <CheckCircleIcon weight="bold" className="text-emerald-700" aria-hidden="true" />
        <AlertDescription className="font-semibold text-emerald-900">
          Không cần hành động — chờ hết hạn
        </AlertDescription>
      </Alert>
    )
  }

  const needsSecond = approval_level === 2 || policyRequiresSecond
  const trimmed1 = approver1.trim()
  const trimmed2 = approver2.trim()
  const isDuplicateApprover = needsSecond && sameApprover(approver1, approver2)

  const isValid =
    trimmed1.length > 0 &&
    (!needsSecond || (trimmed2.length > 0 && !isDuplicateApprover))

  const exceedsThreshold = Math.abs(amount_vnd) > MAKER_CHECKER_THRESHOLD_VND
  const makerCheckerReasons: string[] = []
  if (exceedsThreshold) {
    makerCheckerReasons.push('vượt ngưỡng 1.000.000 ₫')
  }
  if (changes_books) {
    makerCheckerReasons.push('có ảnh hưởng sổ kế toán')
  }
  const makerCheckerReasonText =
    makerCheckerReasons.length > 0
      ? makerCheckerReasons.join(' và ')
      : 'yêu cầu cấp 2'

  const missingRequirements: string[] = []
  if (trimmed1.length === 0) {
    missingRequirements.push('Tên người duyệt 1')
  }
  if (needsSecond && trimmed2.length === 0) {
    missingRequirements.push('Tên người duyệt 2')
  } else if (isDuplicateApprover) {
    missingRequirements.push('Tên người duyệt 2 khác Tên người duyệt 1')
  }

  const approver1Id = `${idPrefix}-approver-1`
  const approver2Id = `${idPrefix}-approver-2`
  const approver2ErrorId = `${idPrefix}-approver-2-error`
  const submitHintId = `${idPrefix}-submit-hint`

  return (
    <div className="space-y-4">
      {needsSecond && (
        <Alert
          role="note"
          className="border-amber-300 bg-amber-50 px-4 py-3 text-amber-900"
        >
          <UsersThreeIcon weight="duotone" className="text-amber-700" aria-hidden="true" />
          <AlertDescription className="text-sm text-amber-900">
            <span>
              <strong>Yêu cầu Maker–Checker (2 người duyệt độc lập):</strong> Lý
              do: {makerCheckerReasonText} (giá trị sai lệch{' '}
              {formatVnd(amount_vnd)}). Cần 2 người duyệt khác nhau xác nhận.
            </span>
          </AlertDescription>
        </Alert>
      )}

      <form
        className="flex max-w-lg flex-col gap-4"
        noValidate
        onSubmit={(e) => {
          e.preventDefault()
          if (!isValid) return

          const nextRecord: MockApprovalRecord = {
            id: records.length + 1,
            approver1: trimmed1,
            approver2: needsSecond ? trimmed2 : null,
            submittedAt: new Date().toISOString(),
          }
          setRecords((prev) => [nextRecord, ...prev])
          setJustSubmitted(true)
          setApprover1('')
          setApprover2('')
        }}
      >
        <div className="space-y-1.5">
          <Label
            htmlFor={approver1Id}
            className="text-xs font-semibold text-muted-foreground"
          >
            Tên người duyệt 1 <span aria-hidden="true">*</span>
          </Label>
          <Input
            id={approver1Id}
            type="text"
            className="h-11 bg-card px-4"
            required
            placeholder="Ví dụ: Nguyễn Văn A (mock)"
            value={approver1}
            onChange={(e) => {
              setApprover1(e.target.value)
              if (justSubmitted) setJustSubmitted(false)
            }}
          />
        </div>

        {needsSecond && (
          <div className="space-y-1.5">
            <Label
              htmlFor={approver2Id}
              className="text-xs font-semibold text-muted-foreground"
            >
              Tên người duyệt 2 <span aria-hidden="true">*</span>
            </Label>
            <Input
              id={approver2Id}
              type="text"
              className="h-11 bg-card px-4 aria-invalid:bg-destructive/5"
              required
              aria-invalid={isDuplicateApprover}
              aria-describedby={
                isDuplicateApprover ? approver2ErrorId : undefined
              }
              placeholder="Ví dụ: Trần Thị B (mock)"
              value={approver2}
              onChange={(e) => {
                setApprover2(e.target.value)
                if (justSubmitted) setJustSubmitted(false)
              }}
            />
            {isDuplicateApprover && (
              <p
                id={approver2ErrorId}
                className="text-xs font-medium text-destructive"
                role="alert"
              >
                Tên người duyệt 2 phải khác Tên người duyệt 1 (không phân biệt
                chữ hoa/thường).
              </p>
            )}
          </div>
        )}

        <div className="space-y-1.5 pt-1">
          <Button
            type="submit"
            disabled={!isValid}
            aria-describedby={!isValid ? submitHintId : undefined}
          >
            Ghi nhận phê duyệt (mock)
          </Button>
          {!isValid && missingRequirements.length > 0 && (
            <p id={submitHintId} className="text-xs text-muted-foreground">
              Còn thiếu: {missingRequirements.join(', ')}.
            </p>
          )}
        </div>
      </form>

      {justSubmitted && (
        <Alert
          role="status"
          aria-live="polite"
          className="border-emerald-300 bg-emerald-50 px-3.5 py-2.5 text-emerald-900"
        >
          <CheckCircleIcon weight="bold" className="text-emerald-700" aria-hidden="true" />
          <AlertDescription className="font-semibold text-emerald-900">
            Đã ghi nhận (mock) — chưa gửi backend
          </AlertDescription>
        </Alert>
      )}

      {records.length > 0 && (
        <div
          className="space-y-2.5 border-t border-border pt-4"
          aria-label="Danh sách phê duyệt đã ghi nhận cục bộ"
        >
          <h4 className="text-xs font-semibold text-muted-foreground">
            Đã ghi nhận trong phiên này ({records.length})
          </h4>
          <ul className="space-y-2">
            {records.map((record) => (
              <li
                key={record.id}
                className="flex flex-wrap items-baseline justify-between gap-2 rounded-lg border border-border bg-muted/40 px-3.5 py-2.5 text-sm"
              >
                <div>
                  <strong>Người duyệt 1:</strong> {record.approver1}
                  {record.approver2 && (
                    <>
                      {' · '}
                      <strong>Người duyệt 2:</strong> {record.approver2}
                    </>
                  )}
                </div>
                <span className="font-mono text-xs text-muted-foreground">
                  {record.submittedAt}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
