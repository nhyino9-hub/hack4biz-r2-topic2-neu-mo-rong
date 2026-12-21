# M4. Phê duyệt – 06. API

Tài liệu đặc tả API của module Phê duyệt do BA biên soạn, đối chiếu mã nguồn Backend nhánh `develop` và hợp đồng API v0.2 (`backend/CONTRACT.md`) ngày 19/12/2026. Bản một trang: `docs/overview/05_api_mot_trang.md`. Trạng thái endpoint: **Đã có code**; **Hợp đồng v0.2**; **Đề xuất v0.3**; **Lộ trình**.

## 1. Quy ước chung

| Hạng mục | Quy định |
|---|---|
| Tiền tố | `/api/*`; đường dẫn theo bảng ánh xạ `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13, không dùng tiền tố cũ |
| Danh tính demo | Header `X-Demo-Actor-Id`, `X-Demo-Role`; roster `GET /api/demo-actors`; actor và tài nguyên phải cùng `merchant_id`; thiếu/sai actor trả `401 ACTOR_REQUIRED`; sai vai trò trả `403 ROLE_FORBIDDEN` |
| Vai trò | `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5); Q1 đọc dùng cho cả ba vai trò; Q4 thuộc vai trò đóng hồ sơ |
| API ghi | `Idempotency-Key` bắt buộc với `submit`, `approve`, `reject`, `wait-confirmations`; `expected_version` dùng cho API ghi theo hợp đồng v0.2; lệch phiên bản trả `409 PROPOSAL_STALE` |
| Tiền | Số nguyên VND, không dùng số thực |
| Thời gian | ISO 8601 múi giờ `+07:00`; ngày dạng `YYYY-MM-DD` |
| Khung lỗi | API ghi trả `{"detail": {"code", "message"}}`; API đọc giữ `{"detail": "..."}` theo hợp đồng v0.2 mục 14.7 |
| Phạm vi cửa hàng | Tài nguyên thuộc `merchant_id` khác trả `404 NOT_FOUND`, không tiết lộ tài nguyên có tồn tại |
| AI | Chỉ tư vấn (`advisory_only`), không duyệt, không gửi, không ghi sổ; không tính là một cấp duyệt |

## 2. Danh sách endpoint

| Mã | Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Quy tắc nghiệp vụ (BR/R) | UC/US/SC |
|---|---|---|---|---|---|---|---|
| API-M4-01 | GET | `/api/merchants/{merchant_id}/proposals` | Mọi actor cùng cửa hàng (Q1) | Hàng chờ duyệt SC-4: đề xuất `PENDING_APPROVAL` gồm dừng ở "Chờ duyệt cấp N", `APPROVED` chờ gửi | Hợp đồng v0.2 | BR-21; R-M4-16, R-M4-17 | SC-4; US-07 |
| API-M4-02 | GET | `/api/orders/{order_id}/proposals` | Mọi actor cùng cửa hàng (Q1) | Lịch sử đề xuất của một đơn trên SC-3/SC-4 | Hợp đồng v0.2 | BR-21; R-M4-16 | SC-3, SC-4; US-07 |
| API-M4-03 | POST | `/api/proposals/{action_id}/approve` | `APPROVER_L1` cấp 1 hoặc cấp 2 lần đầu; `APPROVER_L2` cấp 2 lần hai | Duyệt một cấp của đề xuất đang chờ | Hợp đồng v0.2 | BR-21; R-M4-05–R-M4-11, R-M4-16, R-M4-19–R-M4-22 | SC-4; US-07 |
| API-M4-04 | POST | `/api/proposals/{action_id}/reject` | `APPROVER_L1` hoặc `APPROVER_L2`, khác người nộp | Từ chối đề xuất kèm lý do; đề xuất về `REJECTED` | Hợp đồng v0.2 | BR-21; R-M4-05, R-M4-12 | SC-4; US-07 |
| API-M4-05 | POST | `/api/proposals/{action_id}/submit` | `SUBMITTER` (Q2) | Gửi đề xuất vào luồng duyệt; chỉ dùng khi người có Q2 sửa nháp | Hợp đồng v0.2 | BR-17, BR-21; R-M3-20, R-M4-05 | SC-3, SC-4; US-06, US-07 |
| API-M4-06 | POST | `/api/proposals/{action_id}/send` | Người duyệt cấp cuối: `APPROVER_L1` với hồ sơ 1 cấp, `APPROVER_L2` với hồ sơ 2 cấp | Gửi yêu cầu tới bên thứ ba giả lập; trạng thái `SENT` | Đề xuất v0.3 | BR-21; R-M4-13, R-M4-22 | SC-4; US-07 |

Ghi chú: xác nhận "chờ" với khoản `IN_TRANSIT` không thuộc M4: thao tác trên SC-3 bởi người có Q3, gọi `POST /api/orders/{order_id}/wait-confirmations` của module M2 (UC-06, Hợp đồng v0.2); không mở hồ sơ, không đi qua SC-4, không tính cấp duyệt.

## 3. Chi tiết endpoint MVP

### 3.1 API-M4-01 `GET /api/merchants/{merchant_id}/proposals` — Hợp đồng v0.2

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `merchant_id` | chuỗi | Có | Mã cửa hàng, ví dụ `MCH-011` |
| Query | `status` | chuỗi | Không | Lọc theo `PROPOSED`, `PENDING_APPROVAL`, `APPROVED`, `REJECTED` |
| Query | `order_id` | chuỗi | Không | Lọc theo mã đơn, ví dụ `ORD-00373` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Danh tính và vai trò demo |

**Trường phản hồi chính (mảng `ProposalView`)**

| Trường | Kiểu | Mô tả |
|---|---|---|
| `action_id` | chuỗi | Mã đề xuất do engine tạo |
| `order_id` | chuỗi | Mã đơn |
| `amount_vnd` | số nguyên VND | Số tiền đề xuất do engine/server gán |
| `approval_level` | số nguyên `0`, `1`, `2` | Số cấp duyệt server suy ra |
| `changes_books` | đúng/sai | Đề xuất có chạm sổ sách |
| `status` | chuỗi | `PROPOSED`, `PENDING_APPROVAL`, `APPROVED`, `REJECTED` |
| `stale` | đúng/sai | `true` khi bị rerun supersede hoặc hết hiệu lực |
| `version` | số nguyên | Phiên bản đề xuất, bắt đầu `1` |
| `execution` | chuỗi | Luôn `advisory_only` |
| `submitted_by` | đối tượng hoặc `null` | `actor_id`, `display_name`; `null` khi còn `PROPOSED` |
| `approvals` | mảng | `level`, `actor_id`, `display_name`, `decision` (`APPROVED`/`REJECTED`), `created_at` |
| `next_actions` | mảng chuỗi | Hành động hợp lệ do server tính cho actor |

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ trả đề xuất của cửa hàng trong phiên; actor khác `merchant_id` trả `404 NOT_FOUND`.
- Hàng chờ SC-4 gồm đề xuất `PENDING_APPROVAL` (kể cả hồ sơ dừng ở "Chờ duyệt cấp 2") và `APPROVED` chờ người duyệt cấp cuối gửi; khoản `IN_TRANSIT` không nằm trong hàng chờ.
- `next_actions` do server tính theo `(actor, role, order, proposal)`; client không tự suy diễn.
- `status`, `version`, `approval_level`, `changes_books`, `amount_vnd` lấy từ engine/DB, không nhận từ client.
- `execution` luôn `advisory_only`; duyệt không kích hoạt thực thi tự động.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | Thiếu `X-Demo-Role` hoặc vai trò không khớp roster |
| 404 | `NOT_FOUND` | Không có cửa hàng hoặc cửa hàng khác phạm vi actor |
| 422 | `VALIDATION_ERROR` | Giá trị lọc sai kiểu hoặc ngoài enum |

**Ví dụ phản hồi — MCH-011, ORD-00373 đã duyệt cấp 1, chờ duyệt cấp 2**

```json
[
  {
    "action_id": "ACT-00373-01",
    "order_id": "ORD-00373",
    "amount_vnd": 931000,
    "approval_level": 2,
    "changes_books": true,
    "status": "PENDING_APPROVAL",
    "stale": false,
    "version": 2,
    "execution": "advisory_only",
    "submitted_by": {
      "actor_id": "acc_staff_01",
      "display_name": "Kế toán viên demo"
    },
    "approvals": [
      {
        "level": 1,
        "actor_id": "acc_lead_01",
        "display_name": "Kế toán trưởng demo",
        "decision": "APPROVED",
        "created_at": "2026-12-02T09:15:00+07:00"
      }
    ],
    "next_actions": ["approve", "reject", "explain", "draft"]
  }
]
```

Ghi chú: trường `status_label` và `next_role` của đặc tả cũ không có trong `ProposalView`; giao diện suy ra nhãn "Chờ duyệt cấp 2" từ `approval_level` và `approvals`. Mẫu theo cửa hàng: ORD-00047/MCH-018 cấp 1/1, `APPROVER_L1`; ORD-00373/MCH-011 cấp 2/2, cấp 2 `APPROVER_L2`; ORD-01646/MCH-030 dừng ở cấp 2 nếu chỉ có một tài khoản Q3, vẫn trong danh sách việc.

### 3.2 API-M4-02 `GET /api/orders/{order_id}/proposals` — Hợp đồng v0.2

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `order_id` | chuỗi | Có | Mã đơn, ví dụ `ORD-00373` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Danh tính và vai trò demo |

**Trường phản hồi chính**

Mảng `ProposalView` (các trường như bảng API-M4-01): `action_id`, `order_id`, `amount_vnd`, `approval_level`, `changes_books`, `status`, `stale`, `version`, `execution`, `submitted_by`, `approvals`, `next_actions`.

**Quy tắc nghiệp vụ backend phải kiểm**

- Kiểm actor cùng cửa hàng với đơn; khác cửa hàng trả `404 NOT_FOUND`.
- Trả toàn bộ lịch sử đề xuất của đơn, gồm đề xuất đã `APPROVED`/`REJECTED` (append-only); không sửa hoặc xóa bản ghi cũ.
- `next_actions` do server tính cho actor hiện tại; client không tự suy diễn.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu hoặc sai `X-Demo-Role` |
| 404 | `NOT_FOUND` | Không có đơn hoặc đơn thuộc cửa hàng khác |

**Ví dụ phản hồi — ORD-00373 / MCH-011**

```json
[
  {
    "action_id": "ACT-00373-01",
    "order_id": "ORD-00373",
    "amount_vnd": 931000,
    "approval_level": 2,
    "changes_books": true,
    "status": "PENDING_APPROVAL",
    "stale": false,
    "version": 2,
    "execution": "advisory_only",
    "submitted_by": {
      "actor_id": "acc_staff_01",
      "display_name": "Kế toán viên demo"
    },
    "approvals": [
      {
        "level": 1,
        "actor_id": "acc_lead_01",
        "display_name": "Kế toán trưởng demo",
        "decision": "APPROVED",
        "created_at": "2026-12-02T09:15:00+07:00"
      }
    ],
    "next_actions": ["approve", "reject", "explain", "draft"]
  }
]
```

### 3.3 API-M4-03 `POST /api/proposals/{action_id}/approve` — Hợp đồng v0.2

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `action_id` | chuỗi | Có | Mã đề xuất, ví dụ `ACT-00373-01` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Danh tính và vai trò demo |
| Header | `Idempotency-Key` | chuỗi | Có | Khóa chống ghi trùng, tối đa 255 ký tự |
| Body | `expected_version` | số nguyên | Có | Phiên bản đề xuất client đang thấy |
| Body | `note` | chuỗi | Không | Ghi chú, Backend chạy `mask_text()` trước khi lưu |

**Trường phản hồi chính**

`ProposalView` như API-M4-01, sau khi ghi decision cấp kế tiếp: `status` chuyển `APPROVED` ở cấp cuối, giữ `PENDING_APPROVAL` nếu còn cấp; `approvals` thêm bản ghi `decision = "APPROVED"`; `version` tăng.

**Quy tắc nghiệp vụ backend phải kiểm**

- Vai trò đúng cấp kế tiếp: cấp 1 do `APPROVER_L1`; cấp 2 lần hai do `APPROVER_L2`; hồ sơ 1 cấp (≤ 1.000.000đ, không đổi sổ sách) do một `APPROVER_L1` duyệt và chuyển thẳng `APPROVED`.
- Hồ sơ hoàn tiền cho khách, chỉnh sổ, xóa nợ, ghép khoản báo có chưa gắn đơn, chargeback: 2 cấp, hai `actor_id` khác nhau; người đã sửa nháp không duyệt cấp cuối; người nộp không duyệt.
- `expected_version` phải khớp `version`; `stale = true` hoặc lệch phiên bản trả `409 PROPOSAL_STALE`.
- Chỉ ghi khi đề xuất đang `PENDING_APPROVAL`; trạng thái khác trả `409 STATE_CONFLICT`; `note` đi qua `mask_text()`, không chứa dữ liệu cá nhân.
- Mỗi lần duyệt ghi decision và audit trong cùng giao dịch; `version` tăng sau mỗi lần trạng thái đổi; `execution` giữ `advisory_only`.
- Kiểm lại của luật phải khớp và đủ bằng chứng bắt buộc trước khi ghi duyệt (R-M4-22); nếu chưa khớp trả `422 VALIDATION_ERROR` theo hợp đồng v0.2.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Sai `X-Demo-Role` hoặc không có vai trò của cấp kế tiếp |
| 403 | `SELF_APPROVAL_FORBIDDEN` | Người nộp hoặc người đã sửa nháp cố duyệt cấp không hợp lệ |
| 403 | `DUPLICATE_APPROVER` | Cùng `actor_id` duyệt cấp 2 sau khi đã duyệt cấp 1 |
| 404 | `NOT_FOUND` | Không có đề xuất hoặc khác cửa hàng |
| 409 | `STATE_CONFLICT` | Đề xuất đã `APPROVED`/`REJECTED` hoặc không ở `PENDING_APPROVAL` |
| 409 | `PROPOSAL_STALE` | `expected_version` lệch hoặc đề xuất `stale = true` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng request khác |
| 422 | `VALIDATION_ERROR` | Thiếu `expected_version`, sai kiểu, thiếu `Idempotency-Key` hoặc kiểm lại luật chưa khớp |

**Ví dụ — duyệt cấp 2 của ORD-00373 / MCH-011**

Request (`X-Demo-Actor-Id: owner_01`, `X-Demo-Role: APPROVER_L2`, kèm `Idempotency-Key`):

```json
{
  "expected_version": 2,
  "note": "Đã đối chiếu chứng từ hoàn tiền, đồng ý duyệt cấp 2"
}
```

Phản hồi:

```json
{
  "action_id": "ACT-00373-01",
  "order_id": "ORD-00373",
  "amount_vnd": 931000,
  "approval_level": 2,
  "changes_books": true,
  "status": "APPROVED",
  "stale": false,
  "version": 3,
  "execution": "advisory_only",
  "submitted_by": {
    "actor_id": "acc_staff_01",
    "display_name": "Kế toán viên demo"
  },
  "approvals": [
    {
      "level": 1,
      "actor_id": "acc_lead_01",
      "display_name": "Kế toán trưởng demo",
      "decision": "APPROVED",
      "created_at": "2026-12-02T09:15:00+07:00"
    },
    {
      "level": 2,
      "actor_id": "owner_01",
      "display_name": "Chủ cửa hàng demo",
      "decision": "APPROVED",
      "created_at": "2026-12-02T10:05:00+07:00"
    }
  ],
  "next_actions": ["explain", "draft"]
}
```

### 3.4 API-M4-04 `POST /api/proposals/{action_id}/reject` — Hợp đồng v0.2

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `action_id` | chuỗi | Có | Mã đề xuất |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Danh tính và vai trò demo |
| Header | `Idempotency-Key` | chuỗi | Có | Khóa chống ghi trùng |
| Body | `expected_version` | số nguyên | Có | Phiên bản đề xuất client đang thấy |
| Body | `reason` | chuỗi | Có | Lý do từ chối, không rỗng sau khi cắt khoảng trắng; Backend chạy `mask_text()` |

**Trường phản hồi chính**

`ProposalView` với `status = "REJECTED"`, `version` tăng, `approvals` thêm bản ghi `decision = "REJECTED"`; lưu `rejection_reason` theo trường của `ActionProposalResponse` trong `docs/specs/API_SPEC.md` (hợp đồng v0.2 mục 14.6 ghi nhận lưu lý do từ chối, chưa liệt kê trong `ProposalView`).

**Quy tắc nghiệp vụ backend phải kiểm**

- `APPROVER_L1` hoặc `APPROVER_L2` cùng cửa hàng, khác người nộp; `reason` bắt buộc, không rỗng sau khi cắt khoảng trắng.
- Chỉ từ chối đề xuất đang `PENDING_APPROVAL`; `APPROVED`/`REJECTED` là trạng thái kết thúc, gọi lại trả `409 STATE_CONFLICT`.
- `expected_version` phải khớp `version`; `stale = true` hoặc lệch trả `409 PROPOSAL_STALE`.
- `reason` đi qua `mask_text()`; ghi audit trong cùng giao dịch; đề xuất `REJECTED` không mở lại, muốn xử lý lại phải chờ engine tạo đề xuất mới.
- Theo quyết định 19/12/2026, từ chối ở bất kỳ cấp nào đưa hồ sơ về "Phát hiện"; hợp đồng v0.2 dùng `REJECTED` là trạng thái kết thúc trên `action_id`, tương đương về nghiệp vụ (xem mục 5).

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Sai `X-Demo-Role` hoặc không phải vai trò duyệt |
| 403 | `SELF_APPROVAL_FORBIDDEN` | Người nộp cố từ chối đề xuất của chính mình |
| 404 | `NOT_FOUND` | Không có đề xuất hoặc khác cửa hàng |
| 409 | `STATE_CONFLICT` | Đề xuất đã `APPROVED`/`REJECTED` hoặc không ở `PENDING_APPROVAL` |
| 409 | `PROPOSAL_STALE` | `expected_version` lệch hoặc đề xuất `stale = true` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng request khác |
| 422 | `VALIDATION_ERROR` | Thiếu `reason`, `reason` rỗng sau trim, thiếu `expected_version` hoặc thiếu `Idempotency-Key` |

**Ví dụ — từ chối ORD-00373 / MCH-011**

Request:

```json
{
  "expected_version": 2,
  "reason": "Đã đối chiếu lại, cần bổ sung mã giao dịch VNPAY thứ hai"
}
```

Phản hồi:

```json
{
  "action_id": "ACT-00373-01",
  "order_id": "ORD-00373",
  "amount_vnd": 931000,
  "approval_level": 2,
  "changes_books": true,
  "status": "REJECTED",
  "stale": false,
  "version": 3,
  "execution": "advisory_only",
  "submitted_by": {
    "actor_id": "acc_staff_01",
    "display_name": "Kế toán viên demo"
  },
  "approvals": [
    {
      "level": 2,
      "actor_id": "owner_01",
      "display_name": "Chủ cửa hàng demo",
      "decision": "REJECTED",
      "created_at": "2026-12-02T10:05:00+07:00"
    }
  ],
  "rejection_reason": "Đã đối chiếu lại, cần bổ sung mã giao dịch VNPAY thứ hai",
  "next_actions": ["explain", "draft"]
}
```

### 3.5 API-M4-05 `POST /api/proposals/{action_id}/submit` — Hợp đồng v0.2

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `action_id` | chuỗi | Có | Mã đề xuất, ví dụ `ACT-00047-01` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Phải là `SUBMITTER` cùng cửa hàng |
| Header | `Idempotency-Key` | chuỗi | Có | Khóa chống ghi trùng |
| Body | `expected_version` | số nguyên | Có | Phiên bản đề xuất client đang thấy |
| Body | `note` | chuỗi | Không | Ghi chú, Backend chạy `mask_text()` |

**Trường phản hồi chính**

`ProposalView` sau khi ghi `submitted_by`, `submitted_at`, `version` tăng; `status` chuyển `APPROVED` nếu `approval_level = 0`, chuyển `PENDING_APPROVAL` nếu `approval_level` là `1` hoặc `2`.

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ `SUBMITTER` cùng cửa hàng; chỉ hợp lệ khi `status = "PROPOSED"` và `version = expected_version`.
- `stale = true` hoặc lệch phiên bản trả `409 PROPOSAL_STALE`; đơn `root_cause_code = "IN_TRANSIT"` trả `409 ORDER_IN_TRANSIT_LOCKED`.
- `approval_level = 0` chuyển thẳng `APPROVED`; `approval_level` 1 hoặc 2 chuyển `PENDING_APPROVAL`; `execution` luôn `advisory_only`.
- `note` đi qua `mask_text()`; ghi `submitted_by`, `submitted_at` và audit trong cùng giao dịch.
- Theo quyết định 19/12/2026, đề xuất do engine tạo và qua kiểm lại thì vào thẳng chờ duyệt; `submit` chỉ dùng khi người có Q2 đã sửa nháp (xem mục 5, DEV-03, DEV-04).

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Không phải `SUBMITTER` hoặc khác cửa hàng |
| 404 | `NOT_FOUND` | Không có đề xuất hoặc khác cửa hàng |
| 409 | `STATE_CONFLICT` | Đề xuất không ở `PROPOSED` (đã gửi, đã duyệt, đã từ chối) |
| 409 | `PROPOSAL_STALE` | `expected_version` lệch hoặc đề xuất `stale = true` |
| 409 | `ORDER_IN_TRANSIT_LOCKED` | Đơn có `root_cause_code = "IN_TRANSIT"` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng request khác |
| 422 | `VALIDATION_ERROR` | Thiếu `expected_version`, sai kiểu hoặc thiếu `Idempotency-Key` |

**Ví dụ — gửi đề xuất ORD-00047 / MCH-018**

Request (`X-Demo-Actor-Id: acc_staff_01`, `X-Demo-Role: SUBMITTER`, kèm `Idempotency-Key`):

```json
{
  "expected_version": 1,
  "note": "Đã sửa nháp theo kiểm lại của luật, gửi duyệt cấp 1"
}
```

Phản hồi:

```json
{
  "action_id": "ACT-00047-01",
  "order_id": "ORD-00047",
  "amount_vnd": 418460,
  "approval_level": 1,
  "changes_books": false,
  "status": "PENDING_APPROVAL",
  "stale": false,
  "version": 2,
  "execution": "advisory_only",
  "submitted_by": {
    "actor_id": "acc_staff_01",
    "display_name": "Kế toán viên demo"
  },
  "approvals": [],
  "next_actions": ["explain", "draft"]
}
```

### 3.6 API-M4-06 `POST /api/proposals/{action_id}/send` — Đề xuất v0.3

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `action_id` | chuỗi | Có | Mã đề xuất đang ở `APPROVED` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Người duyệt cấp cuối cùng cửa hàng |
| Header | `Idempotency-Key` | chuỗi | Đề xuất | Khóa chống gửi trùng; v0.2 bắt buộc với API ghi, v0.3 đề xuất giữ cho `send` |
| Body | `{}` | đối tượng | Có | Không có trường; danh tính lấy từ phiên |

**Trường phản hồi chính**

| Trường | Kiểu | Mô tả |
|---|---|---|
| `action_id` | chuỗi | Mã đề xuất |
| `order_id`, `merchant_id` | chuỗi | Mã đơn, mã cửa hàng |
| `sent_to` | chuỗi | Bên nhận giả lập, ví dụ "Bên thứ ba giả lập" |
| `status` | chuỗi | `SENT` (Đã gửi) |
| `send_result` | đối tượng | `accepted` (đúng/sai), `reference` (mã tham chiếu hệ thống giả lập) |
| `sent_by` | đối tượng | `actor_id`, `display_name` của người duyệt cấp cuối |
| `sent_at` | chuỗi ISO 8601 | Thời điểm gửi |

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ người duyệt cấp cuối (tài khoản vừa thực hiện lần duyệt cuối) được gửi: `APPROVER_L1` với hồ sơ 1 cấp, `APPROVER_L2` với hồ sơ 2 cấp; tài khoản khác trả `403 ROLE_FORBIDDEN`.
- Chỉ gửi khi đề xuất ở `APPROVED`; chưa duyệt đủ hoặc đã gửi trả `409 STATE_CONFLICT`; `stale = true` trả `409 PROPOSAL_STALE`.
- Gửi là thao tác riêng của người duyệt cấp cuối, hệ thống chỉ chuẩn bị gói gửi, không tự gửi; nội dung gửi theo hướng dòng tiền: Thu về gửi yêu cầu cho bên giữ tiền, Hoàn trả gửi lệnh hoàn cho cổng thanh toán, Chỉnh sổ chuyển bút toán đề xuất cho người ghi sổ.
- Ghi nhật ký tên người gửi, thời điểm; sau `SENT` chuyển theo dõi số theo dõi của hướng dòng tiền.
- Hợp đồng v0.2 chưa có endpoint gửi và trạng thái `SENT`; cần đội dev bổ sung theo DEV-03.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Không phải người duyệt cấp cuối |
| 404 | `NOT_FOUND` | Không có đề xuất hoặc khác cửa hàng |
| 409 | `STATE_CONFLICT` | Đề xuất chưa `APPROVED` hoặc đã gửi |
| 409 | `PROPOSAL_STALE` | Đề xuất `stale = true` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng request khác |
| 422 | `VALIDATION_ERROR` | Body sai định dạng |
| – | Chưa có mã | Hệ thống giả lập không phản hồi; cần đội dev chốt mã lỗi và trạng thái hồ sơ khi thử lại |

**Ví dụ — gửi đề xuất ORD-00047 / MCH-018**

Request (`X-Demo-Actor-Id: acc_lead_01`, `X-Demo-Role: APPROVER_L1`, kèm `Idempotency-Key`):

```json
{}
```

Phản hồi:

```json
{
  "action_id": "ACT-00047-01",
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "sent_to": "Bên thứ ba giả lập",
  "status": "SENT",
  "send_result": {
    "accepted": true,
    "reference": "SIM-ORD-00047-01"
  },
  "sent_by": {
    "actor_id": "acc_lead_01",
    "display_name": "Kế toán trưởng demo"
  },
  "sent_at": "2026-12-02T10:30:00+07:00"
}
```

## 4. Endpoint lộ trình

| Đường dẫn mới | Mục đích | Quy tắc nghiệp vụ giữ từ thiết kế cũ | Lý do chưa có trong MVP |
|---|---|---|---|
| – | Module M4 không có endpoint lộ trình riêng | Xác nhận "chờ" với khoản `IN_TRANSIT` do một người có Q3 thực hiện trên SC-3, ngoài ma trận, không mở hồ sơ; gọi `POST /api/orders/{order_id}/wait-confirmations` của module M2 (Hợp đồng v0.2) | Thuộc module M2; M4 không có endpoint xác nhận "chờ" |

## 5. Luật nghiệp vụ theo quyết định 19/12/2026

| Luật | Nội dung áp dụng cho M4 | Chỗ hợp đồng v0.2 còn khác và việc cần cập nhật |
|---|---|---|
| Đề xuất do engine tạo | Đề xuất do engine tạo và qua kiểm lại của luật thì vào thẳng "Chờ duyệt" (`PENDING_APPROVAL`); `submit` chỉ dùng khi người có Q2 đã sửa nháp | Hợp đồng v0.2 mục 14.5 bắt buộc mọi đề xuất bắt đầu ở `PROPOSED` và phải gọi `submit`; cần cập nhật theo DEV-03, DEV-04 |
| Mức phê duyệt | Hồ sơ không đổi sổ sách ≤ 1.000.000đ: một `APPROVER_L1` duyệt; hoàn tiền cho khách, chỉnh sổ, xóa nợ, ghép khoản báo có chưa gắn đơn, chargeback: 2 cấp, hai người khác nhau; ngưỡng 1.000.000đ áp trên tổng hành động cùng hồ sơ và tổng hành động gửi cùng bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá; CHARGEBACK giữ 2 cấp | Hợp đồng v0.2 mục 9 chỉ tính `approval_level = 2` khi `abs(open_exposure_vnd) > 1.000.000` hoặc `changes_books = true`, chưa có bảng hành động, tổng theo bên giữ tiền và quy tắc chargeback; cần cập nhật theo DEV-01, DEV-02 |
| Người duyệt | Người đã sửa nháp không duyệt cấp cuối của hồ sơ từ 2 cấp; một tài khoản không duyệt hai cấp; người nộp không duyệt; AI không phải người duyệt, không tính cấp, `advisory_only` | Hợp đồng v0.2 đã có `SELF_APPROVAL_FORBIDDEN` cho người nộp và `DUPLICATE_APPROVER` cho cấp 2, nhưng chưa có kiểm người đã sửa nháp; cần cập nhật theo DEV-01 |
| Thao tác gửi | Gửi là thao tác riêng của người duyệt cấp cuối, có thể ngay sau khi duyệt trên cùng màn hình SC-4; hệ thống chỉ chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi; trạng thái `SENT` | Hợp đồng v0.2 chưa có endpoint `send`, trạng thái `SENT` và trường nhật ký người gửi; cần bổ sung theo V0.3 và DEV-03 |
| Xác nhận "chờ" với khoản `IN_TRANSIT` | Chỉ vai trò duyệt (Q3) xác nhận "chờ"; ngoài ma trận, không mở hồ sơ; một người được xác nhận nhiều đơn một lần, nhật ký ghi tên từng đơn | Hợp đồng v0.2 mục 14.3 cho cả `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` gọi `wait-confirmations`; cần siết còn vai trò duyệt theo DEV-08 |
| Hạng mục F-28 | Ràng buộc F-28 theo quyết định 19/12/2026 chưa có trong hợp đồng v0.2 | Cần đội dev bổ sung theo DEV-09 |

## 6. Ánh xạ mã lỗi

| Mã đặc tả cũ | Mã triển khai | Ghi chú |
|---|---|---|
| `UNAUTHENTICATED` (401) | `ACTOR_REQUIRED` (401) | Thiếu hoặc sai `X-Demo-Actor-Id` |
| `PERMISSION_DENIED` (403) | `ROLE_FORBIDDEN` (403) | Sai `X-Demo-Role` hoặc không phải vai trò của cấp duyệt |
| `HARD_RULE_VIOLATION` luật cứng 1 (403) | `ROLE_FORBIDDEN` (403) | AI service không có actor trong roster |
| `HARD_RULE_VIOLATION` luật cứng 2 (403) | `DUPLICATE_APPROVER` (403) | Cùng tài khoản duyệt hai cấp |
| `HARD_RULE_VIOLATION` luật cứng 3 (403) | `SELF_APPROVAL_FORBIDDEN` (403) | Người đã sửa nháp duyệt cấp cuối |
| `CROSS_TENANT_DENIED` (403) | `NOT_FOUND` (404) | Không tiết lộ tài nguyên khác cửa hàng |
| `VALIDATION_ERROR` (400) | `VALIDATION_ERROR` (422) | Sai schema, thiếu `reason`, `reason` rỗng, thiếu `Idempotency-Key` |
| `NOT_FOUND` (404) | `NOT_FOUND` (404) | Không có đề xuất hoặc đơn |
| `INVALID_STATE` (409) | `STATE_CONFLICT`, `PROPOSAL_STALE`, `ORDER_IN_TRANSIT_LOCKED` (409) | Sai trạng thái, lệch `expected_version`/stale, đơn `IN_TRANSIT` |
| `BUSINESS_RULE_VIOLATION` (422) | `VALIDATION_ERROR` (422) | Kiểm lại luật chưa khớp hoặc thiếu bằng chứng bắt buộc theo hợp đồng v0.2 |
| – | `IDEMPOTENCY_CONFLICT` (409) | Cùng `Idempotency-Key` nhưng request khác |

## Lịch sử thay đổi

| Ngày | Nội dung |
|---|---|
| 19/12/2026 | Viết lại theo mã nguồn Backend và hợp đồng v0.2; đổi đường dẫn theo bảng ánh xạ; thêm trạng thái triển khai |
