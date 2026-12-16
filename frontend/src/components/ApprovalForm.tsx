import { useId, useState } from 'react'
import type { ApprovalLevel } from '../apiClient.ts'
import {
  MAKER_CHECKER_THRESHOLD_VND,
  requiresSecondApprover,
  sameApprover,
} from '../approval.ts'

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
      <div className="approval-no-action-card" role="status">
        Không cần hành động — chờ hết hạn
      </div>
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
    <div className="approval-form-wrap">
      {needsSecond && (
        <div className="maker-checker-warning" role="note">
          <strong>Yêu cầu Maker–Checker (2 người duyệt độc lập):</strong> Lý do:{' '}
          {makerCheckerReasonText} (giá trị sai lệch {formatVnd(amount_vnd)}).
          Cần 2 người duyệt khác nhau xác nhận.
        </div>
      )}

      <form
        className="approval-form"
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
        <div className="form-field">
          <label htmlFor={approver1Id} className="field-label">
            Tên người duyệt 1 <span aria-hidden="true">*</span>
          </label>
          <input
            id={approver1Id}
            type="text"
            className="filter-input"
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
          <div className="form-field">
            <label htmlFor={approver2Id} className="field-label">
              Tên người duyệt 2 <span aria-hidden="true">*</span>
            </label>
            <input
              id={approver2Id}
              type="text"
              className={`filter-input${isDuplicateApprover ? ' input-invalid' : ''}`}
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
              <p id={approver2ErrorId} className="field-error" role="alert">
                Tên người duyệt 2 phải khác Tên người duyệt 1 (không phân biệt
                chữ hoa/thường).
              </p>
            )}
          </div>
        )}

        <div className="approval-actions">
          <button
            type="submit"
            className="submit-button"
            disabled={!isValid}
            aria-describedby={!isValid ? submitHintId : undefined}
          >
            Ghi nhận phê duyệt (mock)
          </button>
          {!isValid && missingRequirements.length > 0 && (
            <p id={submitHintId} className="section-note submit-hint">
              Còn thiếu: {missingRequirements.join(', ')}.
            </p>
          )}
        </div>
      </form>

      {justSubmitted && (
        <p className="approval-success" role="status" aria-live="polite">
          Đã ghi nhận (mock) — chưa gửi backend
        </p>
      )}

      {records.length > 0 && (
        <div
          className="approval-local-list"
          aria-label="Danh sách phê duyệt đã ghi nhận cục bộ"
        >
          <h4 className="approval-list-title">
            Đã ghi nhận trong phiên này ({records.length})
          </h4>
          <ul className="approval-records">
            {records.map((record) => (
              <li key={record.id} className="approval-record-item">
                <div>
                  <strong>Người duyệt 1:</strong> {record.approver1}
                  {record.approver2 && (
                    <>
                      {' · '}
                      <strong>Người duyệt 2:</strong> {record.approver2}
                    </>
                  )}
                </div>
                <span className="mono-text approval-record-time">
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
