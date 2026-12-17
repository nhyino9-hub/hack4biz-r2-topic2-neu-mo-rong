# N. Nền tảng và kiểm soát – 06. Đặc tả API

Tài liệu đặc tả endpoint nhóm `/auth`, `/roles`, `/accounts`, `/config`, `/consents`, `/audit-logs` theo mục 13 quy ước chung: REST, JSON, tiền là số nguyên VND, ngày ISO 8601 giờ Việt Nam, tiền tố `/api/v1`, phạm vi cửa hàng lấy từ phiên. Ví dụ dùng mã cửa hàng MCH-018, MCH-011, MCH-030 và mã đơn của bốn tình huống demo; giờ, mã vai trò và mã hành động trong ví dụ là giá trị kỹ thuật mẫu, giờ cụ thể của dữ liệu demo cần đối chiếu.

Quy ước chung: lỗi có dạng `{"error": {"code": "...", "message": "...", "details": {}}}`. Mọi API ghi kiểm quyền và ghi nhật ký kiểm toán. API đổi dữ liệu không nhận `merchant_id`, `actor_id` hay vai trò từ client. Không tồn tại endpoint sửa hoặc xóa nhật ký kiểm toán. Tài khoản dịch vụ AI không gọi được API ghi. Mã lỗi dùng bộ chung tại mục 13 tài liệu quy ước và mục 0 dưới đây. Trong chế độ mô phỏng (F-12, D-03), mọi thao tác ghi bị vô hiệu, API ghi trả 409 `INVALID_STATE`; bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không màn hình nào có ô chọn mô phỏng riêng.

## 0. Bộ mã lỗi dùng chung

| HTTP | Mã | Khi nào | `details` |
|---|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập hoặc phiên không hợp lệ | `reason` khi cần, ví dụ `INVALID_CREDENTIALS` |
| 403 | `PERMISSION_DENIED` | Thiếu quyền Q1–Q5 | `required` ghi quyền cần; `reason` khi cần |
| 403 | `HARD_RULE_VIOLATION` | Vi phạm luật cứng 1–5 | `rule` ghi số luật |
| 403 | `CROSS_TENANT_DENIED` | Truy cập dữ liệu cửa hàng khác | `reason` |
| 403 | `CONSENT_REQUIRED` | Chưa bật đồng ý cho mục đích được yêu cầu (MĐ1 hoặc MĐ2) | `purpose_code` |
| 404 | `NOT_FOUND` | Không tìm thấy đối tượng hoặc đối tượng ngoài phạm vi cửa hàng | – |
| 409 | `INVALID_STATE` | Sai trạng thái hồ sơ, xung đột phiên bản, tên trùng hoặc ghi trong chế độ mô phỏng | `reason` |
| 400 | `VALIDATION_ERROR` | Dữ liệu vào sai | `field`, `reason` |
| 422 | `BUSINESS_RULE_VIOLATION` | Vi phạm quy tắc nghiệp vụ, ví dụ cấu hình nới lỏng hơn mức sàn | `reason` |
| 503 | `AI_UNAVAILABLE` | AI lỗi hoặc quá thời gian chờ; chỉ ở API `/ai/*` | `reason` |

## 1. Nhóm `/auth`

### 1.1. `POST /api/v1/auth/login`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/auth/login` | Công khai | Xác thực và tạo phiên, trả danh tính, phạm vi cửa hàng, quyền hiệu lực |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Body | `username` | string | Có | Tên đăng nhập |
| Body | `password` | string | Có | Mật khẩu; không ghi log |

**Ví dụ trả về**

```json
{
  "session_id": "sess_...",
  "user": {
    "user_id": "<mã tài khoản>",
    "display_name": "<tên hiển thị>",
    "actor_type": "store_user",
    "merchant_id": "MCH-018",
    "role_ids": ["ke_toan"],
    "effective_permissions": ["Q1", "Q2"]
  },
  "expires_at": "2026-12-02T18:00:00+07:00"
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu tên đăng nhập hoặc mật khẩu |
| 401 | `UNAUTHENTICATED` | Sai thông tin đăng nhập; `details.reason = "INVALID_CREDENTIALS"` |

### 1.2. `POST /api/v1/auth/logout`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/auth/logout` | Phiên hợp lệ | Hủy phiên hiện tại |

**Tham số vào:** không có body; phiên lấy từ cookie hoặc header phiên.

**Ví dụ trả về**

```json
{"status": "logged_out"}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Không có phiên hợp lệ |

### 1.3. `GET /api/v1/auth/session`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/auth/session` | Phiên hợp lệ | Trả danh tính, vai trò, quyền hiệu lực và cửa hàng của phiên |

**Tham số vào:** không có; dùng phiên hiện tại.

**Ví dụ trả về**

```json
{
  "user": {
    "user_id": "<mã tài khoản RM>",
    "actor_type": "bank_user",
    "bank_role": "RM",
    "merchant_id": "MCH-018",
    "effective_permissions": ["Q1"]
  },
  "merchant": {"merchant_id": "MCH-018", "access": "read_only"}
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Hết phiên |
| 403 | `CONSENT_REQUIRED` | RM yêu cầu cửa hàng đã thu hồi đồng ý MĐ1; `details.purpose_code = "share_with_vpbank"` |

### 1.4. `GET /api/v1/auth/merchants`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/auth/merchants` | Vai trò RM | Danh sách cửa hàng được phân công và đang bật đồng ý mục đích chia sẻ với VPBank |

**Tham số vào:** không có; danh sách lọc theo phân công của RM và trạng thái đồng ý.

**Ví dụ trả về**

```json
{
  "items": [
    {"merchant_id": "MCH-018", "consent": "on", "access": "read_only"}
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không phải vai trò RM |

## 2. Nhóm `/consents`

Hai mục đích đồng ý (D-16): MĐ1 `share_with_vpbank` "Chia sẻ bản tóm tắt với VPBank" (F-14, phạm vi RM); MĐ2 `verified_revenue_other_purpose` "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác". Mặc định tắt khi tạo cửa hàng. Trong MVP, MĐ2 chỉ là điểm ghi nhận đồng ý trong luồng (SC-6 và hộp thoại xác nhận khi lần đầu tạo bản tóm tắt); chưa có tính năng tín dụng. Backend chặn mọi việc gửi bản tóm tắt khi MĐ1 tắt và mọi việc dùng doanh thu đã xác minh cho mục đích chưa được đồng ý (`CONSENT_REQUIRED`, `details.purpose_code`).

### 2.1. `GET /api/v1/consents`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/consents` | Q1 hoặc Q5 (Cần xác nhận: quyền xem lịch sử; bên xác nhận: nhóm sản phẩm) | Trạng thái và lịch sử đồng ý theo mục đích của cửa hàng trong phiên |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Query | `purpose_code` | string | Không | Lọc theo mục đích; bỏ trống trả mọi mục đích |

**Ví dụ trả về**

```json
{
  "merchant_id": "MCH-018",
  "items": [
    {
      "purpose_code": "share_with_vpbank",
      "purpose_name": "Chia sẻ bản tóm tắt với VPBank",
      "status": "on",
      "version": 2,
      "changed_at": "2026-12-02T00:00:00+07:00",
      "changed_by": "<mã tài khoản Q5>"
    },
    {
      "purpose_code": "verified_revenue_other_purpose",
      "purpose_name": "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác",
      "status": "off",
      "version": 1,
      "changed_at": null,
      "changed_by": null
    }
  ],
  "history": []
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q1 hoặc Q5 |
| 403 | `CROSS_TENANT_DENIED` | Tài khoản cửa hàng khác truy cập |

### 2.2. `PUT /api/v1/consents/{purpose_code}`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PUT | `/api/v1/consents/{purpose_code}` | Q5 | Bật hoặc thu hồi đồng ý theo mục đích (MĐ1, MĐ2); ghi bản ghi và nhật ký |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `purpose_code` | string | Có | `share_with_vpbank` (MĐ1) hoặc `verified_revenue_other_purpose` (MĐ2) |
| Body | `status` | string | Có | `on` hoặc `off` |
| Body | `reason` | string | Không | Lý do; không đưa vào AI |
| Body | `expected_version` | integer | Có | Phiên bản đồng ý đang xem để tránh ghi đè |

Ghi chú: hộp thoại xác nhận khi lần đầu tạo bản tóm tắt (P1) gọi API này cho MĐ2; trạng thái MĐ2 mặc định `off`; trong MVP chỉ ghi nhận đồng ý, chưa có tính năng tín dụng.

**Ví dụ trả về**

```json
{
  "merchant_id": "MCH-018",
  "purpose_code": "share_with_vpbank",
  "status": "off",
  "version": 2,
  "changed_by": "<mã tài khoản Q5>",
  "changed_at": "2026-12-02T00:00:00+07:00",
  "revoked_at": "2026-12-02T00:00:00+07:00",
  "invalidated_ai_results": 1,
  "audit_id": "<uuid>"
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |
| 403 | `CONSENT_REQUIRED` | Gửi bản tóm tắt khi MĐ1 đang tắt (`details.purpose_code = "share_with_vpbank"`) hoặc dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác khi MĐ2 đang tắt (`details.purpose_code = "verified_revenue_other_purpose"`) |
| 409 | `INVALID_STATE` | `expected_version` khác phiên bản hiện tại; `details.reason = "CONSENT_VERSION_CONFLICT"` |
| 400 | `VALIDATION_ERROR` | `status` hoặc `purpose_code` không hợp lệ (ngoài MĐ1, MĐ2) |

## 3. Nhóm `/roles` và `/accounts`

### 3.1. `GET /api/v1/roles`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/roles` | Q5 | Danh sách vai trò cửa hàng và vai trò ngân hàng chỉ đọc |

**Tham số vào:** không có; phạm vi cửa hàng lấy từ phiên.

**Ví dụ trả về**

```json
{
  "items": [
    {"role_id": "ke_toan", "name": "Kế toán", "role_type": "store", "permission_codes": ["Q1", "Q2"], "editable": true, "version": 1},
    {"role_id": "quan_ly", "name": "Quản lý", "role_type": "store", "permission_codes": ["Q1", "Q3", "Q4"], "editable": true, "version": 1},
    {"role_id": "chu_cua_hang", "name": "Chủ cửa hàng", "role_type": "store", "permission_codes": ["Q1", "Q2", "Q3", "Q4", "Q5"], "editable": true, "version": 1},
    {"role_id": "rm", "name": "RM", "role_type": "bank", "permission_codes": [], "editable": false, "version": 1},
    {"role_id": "tuan_thu", "name": "Tuân thủ", "role_type": "bank", "permission_codes": [], "editable": false, "version": 1}
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |

### 3.2. `POST /api/v1/roles`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/roles` | Q5 | Tạo vai trò cửa hàng từ Q1–Q5 |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Body | `name` | string | Có | Tên vai trò, duy nhất trong cửa hàng |
| Body | `permission_codes` | array | Có | Tập con khác rỗng của Q1–Q5 |

**Ví dụ trả về**

```json
{
  "role_id": "thu_ngan",
  "name": "Thu ngân",
  "role_type": "store",
  "permission_codes": ["Q1"],
  "version": 1,
  "audit_id": "<uuid>"
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `PERMISSION_DENIED` | Không có Q5 |
| 409 | `INVALID_STATE` | Tên vai trò trùng trong cửa hàng; `details.reason = "ROLE_NAME_EXISTS"` |
| 400 | `VALIDATION_ERROR` | Tập quyền rỗng hoặc có mã ngoài Q1–Q5 |

### 3.3. `PATCH /api/v1/roles/{role_id}`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PATCH | `/api/v1/roles/{role_id}` | Q5 | Sửa tên hoặc tập quyền vai trò cửa hàng; tạo phiên bản mới |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `role_id` | string | Có | Mã vai trò cửa hàng |
| Body | `name` | string | Không | Tên mới |
| Body | `permission_codes` | array | Không | Tập quyền mới |
| Body | `expected_version` | integer | Có | Phiên bản đang sửa |

**Ví dụ trả về**

```json
{
  "role_id": "thu_ngan",
  "name": "Thu ngân",
  "permission_codes": ["Q1", "Q2"],
  "version": 2,
  "audit_id": "<uuid>"
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `PERMISSION_DENIED` | Sửa vai trò RM hoặc Tuân thủ; `details.reason = "BANK_ROLE_IMMUTABLE"` |
| 403 | `PERMISSION_DENIED` | Không có Q5; `details.required = "Q5"` |
| 409 | `INVALID_STATE` | Tên trùng; `details.reason = "ROLE_NAME_EXISTS"` |
| 409 | `INVALID_STATE` | `expected_version` khác phiên bản hiện tại; `details.reason = "VERSION_CONFLICT"` |
| 400 | `VALIDATION_ERROR` | Tập quyền rỗng hoặc mã quyền không hợp lệ |

### 3.4. `GET /api/v1/roles/permissions`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/roles/permissions` | Q5 | Danh mục C1, quyền Q1–Q5 cố định |

**Tham số vào:** không có.

**Ví dụ trả về**

```json
{
  "items": [
    {"permission_code": "Q1", "name": "Xem"},
    {"permission_code": "Q2", "name": "Sửa nháp và nhập liệu"},
    {"permission_code": "Q3", "name": "Duyệt và gửi"},
    {"permission_code": "Q4", "name": "Đóng hồ sơ"},
    {"permission_code": "Q5", "name": "Quản trị"}
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |

### 3.5. `GET /api/v1/accounts`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/accounts` | Q5 | Danh sách tài khoản cửa hàng và vai trò được gán |

**Tham số vào:** không có; phạm vi cửa hàng lấy từ phiên.

**Ví dụ trả về**

```json
{
  "items": [
    {
      "account_id": "<mã tài khoản>",
      "role_ids": ["ke_toan", "quan_ly"],
      "effective_permissions": ["Q1", "Q2", "Q3", "Q4"],
      "version": 1
    }
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |

### 3.6. `PUT /api/v1/accounts/{account_id}/roles`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PUT | `/api/v1/accounts/{account_id}/roles` | Q5 | Gán danh sách vai trò cửa hàng cho tài khoản |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `account_id` | string | Có | Mã tài khoản thuộc cửa hàng |
| Body | `role_ids` | array | Có | Vai trò cửa hàng thuộc cùng cửa hàng |
| Body | `expected_version` | integer | Có | Phiên bản đang sửa |

**Ví dụ trả về**

```json
{
  "account_id": "<mã tài khoản>",
  "role_ids": ["ke_toan", "quan_ly"],
  "effective_permissions": ["Q1", "Q2", "Q3", "Q4"],
  "version": 2,
  "audit_id": "<uuid>"
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `PERMISSION_DENIED` | Không có Q5 |
| 409 | `INVALID_STATE` | `expected_version` khác phiên bản hiện tại; `details.reason = "VERSION_CONFLICT"` |
| 422 | `BUSINESS_RULE_VIOLATION` | Vai trò không thuộc cửa hàng; `details.reason = "ROLE_OUT_OF_MERCHANT"` |
| 422 | `BUSINESS_RULE_VIOLATION` | Gán vai trò ngân hàng cho tài khoản cửa hàng; `details.reason = "BANK_ROLE_NOT_ASSIGNABLE"` |
| 404 | `NOT_FOUND` | Tài khoản không thuộc cửa hàng |

## 4. Nhóm `/config`

### 4.1. `GET /api/v1/config/approval-matrix`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/config/approval-matrix` | Q5 | Trả C3: tầng sàn chỉ đọc và tầng cửa hàng |

**Tham số vào:** không có.

**Ví dụ trả về**

```json
{
  "version": 1,
  "floor": {
    "read_only": true,
    "param_code": "P-05",
    "rows": [
      {"action_type": "collect_claim", "threshold_vnd": 1000000, "changes_books": false, "levels": 1},
      {"action_type": "collect_claim", "threshold_vnd": null, "changes_books": false, "levels": 2},
      {"action_type": "refund_customer", "threshold_vnd": null, "changes_books": true, "levels": 2},
      {"action_type": "adjust_books", "threshold_vnd": null, "changes_books": true, "levels": 2},
      {"action_type": "write_off", "threshold_vnd": null, "changes_books": true, "levels": 2}
    ],
    "outside_matrix": [
      {"action_type": "confirm_wait", "rule": "1 tài khoản có Q3 xác nhận"},
      {"action_type": "send_vpbank_summary", "rule": "người có Q5, đồng ý đang bật; xem trước: Q1"}
    ]
  },
  "store": {
    "read_only": false,
    "rows": [
      {"action_type": "collect_claim", "threshold_vnd": 1000000, "changes_books": false, "levels": 1, "level_roles": ["quan_ly"]},
      {"action_type": "collect_claim", "threshold_vnd": null, "changes_books": false, "levels": 2, "level_roles": ["quan_ly", "chu_cua_hang"]},
      {"action_type": "refund_customer", "threshold_vnd": null, "changes_books": true, "levels": 2, "level_roles": ["quan_ly", "chu_cua_hang"]},
      {"action_type": "adjust_books", "threshold_vnd": null, "changes_books": true, "levels": 2, "level_roles": ["quan_ly", "chu_cua_hang"]},
      {"action_type": "write_off", "threshold_vnd": null, "changes_books": true, "levels": 2, "level_roles": ["quan_ly", "chu_cua_hang"]}
    ]
  }
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |

### 4.2. `PUT /api/v1/config/approval-matrix`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PUT | `/api/v1/config/approval-matrix` | Q5 | Lưu tầng cửa hàng của C3 sau khi kiểm hợp lệ; tạo phiên bản mới |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Body | `expected_version` | integer | Có | Phiên bản C3 đang sửa |
| Body | `rows` | array | Có | Các dòng tầng cửa hàng |
| Body | `rows[].action_type` | string | Có | Mã loại hành động (Cần xác nhận: dùng chung với M3, M4) |
| Body | `rows[].threshold_vnd` | integer hoặc null | Có | Ngưỡng tiền; `null` là mọi mức |
| Body | `rows[].changes_books` | boolean | Có | Có thay đổi sổ sách |
| Body | `rows[].levels` | integer | Có | Số cấp |
| Body | `rows[].level_roles` | array | Có | Vai trò từng cấp, phải có Q3 |

**Ví dụ trả về** (hạ ngưỡng hai cấp từ 1.000.000đ xuống 500.000đ)

```json
{
  "version": 2,
  "store": {
    "rows": [
      {"action_type": "collect_claim", "threshold_vnd": 500000, "changes_books": false, "levels": 2, "level_roles": ["quan_ly", "chu_cua_hang"]}
    ]
  },
  "effect_note": "Hồ sơ 600.000đ không thay đổi sổ sách mở sau thời điểm lưu cần 2 cấp",
  "audit_id": "<uuid>"
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `PERMISSION_DENIED` | Không có Q5 hoặc ghi tầng sàn |
| 409 | `INVALID_STATE` | `expected_version` khác phiên bản hiện tại; `details.reason = "VERSION_CONFLICT"` |
| 422 | `BUSINESS_RULE_VIOLATION` | Nâng ngưỡng hai cấp lên 2.000.000đ hoặc giảm số cấp dòng thay đổi sổ sách xuống 1; `details.reason = "MATRIX_LOOSER_THAN_FLOOR"` |
| 422 | `BUSINESS_RULE_VIOLATION` | Vai trò được chỉ định cho một cấp không có Q3; `details.reason = "ROLE_WITHOUT_Q3"` |

### 4.3. `GET /api/v1/config/close-documents`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/config/close-documents` | Q5 | Trả C4: chứng từ bắt buộc theo cách xử lý |

**Tham số vào:** không có.

**Ví dụ trả về**

```json
{
  "version": 1,
  "items": [
    {"handling_type": "paid_in_full", "required_documents": ["dòng sao kê khớp"], "system_attached": true},
    {"handling_type": "write_off", "required_documents": ["quyết định đã duyệt", "phản hồi của bên giữ tiền"], "system_attached": false},
    {"handling_type": "refund_customer", "required_documents": ["chứng từ hoàn tiền", "quyết định đã duyệt"], "system_attached": false},
    {"handling_type": "adjust_books", "required_documents": ["bút toán đã ghi khớp (dòng gl_journal mới)", "quyết định đã duyệt"], "system_attached": false}
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |

### 4.4. `PUT /api/v1/config/close-documents`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PUT | `/api/v1/config/close-documents` | Q5 | Thêm yêu cầu chứng từ cho C4; không được bớt chứng từ bộ mẫu |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Body | `expected_version` | integer | Có | Phiên bản C4 đang sửa |
| Body | `handling_type` | string | Có | `paid_in_full`, `write_off`, `refund_customer`, `adjust_books` |
| Body | `required_documents` | array | Có | Danh sách chứng từ, gồm đủ chứng từ bộ mẫu và phần thêm |

**Ví dụ trả về**

```json
{
  "version": 2,
  "handling_type": "write_off",
  "required_documents": ["quyết định đã duyệt", "phản hồi của bên giữ tiền", "<chứng từ bổ sung>"],
  "audit_id": "<uuid>"
}
```

Ghi chú: `handling_type = adjust_books` (chỉnh sổ, D-15) có bộ mẫu gồm bút toán đã ghi khớp (dòng `gl_journal` mới) và quyết định đã duyệt. `<chứng từ bổ sung>` là chỗ giữ cho loại chứng từ thực tế; Cần xác nhận: danh mục loại chứng từ bổ sung (bên xác nhận: nhóm sản phẩm).

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `PERMISSION_DENIED` | Không có Q5 |
| 409 | `INVALID_STATE` | `expected_version` khác phiên bản hiện tại; `details.reason = "VERSION_CONFLICT"` |
| 422 | `BUSINESS_RULE_VIOLATION` | Bớt chứng từ của bộ mẫu; `details.reason = "EVIDENCE_RULE_RELAXED"` |

### 4.5. `GET /api/v1/config/reason-owners`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/config/reason-owners` | Q5 | Trả C5: mã nguyên nhân, nhóm việc, vai trò phụ trách |

**Tham số vào:** không có.

**Ví dụ trả về**

```json
{
  "version": 1,
  "total": 22,
  "groups": [
    {"default_owner": "carrier_ops", "responsible_role_id": "ke_toan"},
    {"default_owner": "payment_ops", "responsible_role_id": "ke_toan"},
    {"default_owner": "marketplace_ops", "responsible_role_id": "ke_toan"},
    {"default_owner": "bank_recon", "responsible_role_id": "ke_toan"},
    {"default_owner": "merchant_finance", "responsible_role_id": "ke_toan"},
    {"default_owner": "store_ops", "responsible_role_id": "quan_ly"}
  ],
  "items": [
    {"reason_code": "DUPLICATE_CAPTURE", "reason_name": "Cần xác nhận", "default_owner": "payment_ops", "responsible_role_id": "ke_toan"},
    {"reason_code": "IN_TRANSIT", "reason_name": "Cần xác nhận", "default_owner": null, "responsible_role_id": null}
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |

### 4.6. `PUT /api/v1/config/reason-owners`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PUT | `/api/v1/config/reason-owners` | Q5 | Sửa vai trò phụ trách của một mã nguyên nhân trong C5 |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Body | `expected_version` | integer | Có | Phiên bản C5 đang sửa |
| Body | `reason_code` | string | Có | Mã nguyên nhân thuộc C5 |
| Body | `default_owner` | string | Có | Một trong sáu nhóm việc |
| Body | `responsible_role_id` | string | Có | Vai trò cửa hàng trong C2 |

**Ví dụ trả về**

```json
{
  "version": 2,
  "reason_code": "<mã nguyên nhân trong C5>",
  "default_owner": "store_ops",
  "responsible_role_id": "quan_ly",
  "audit_id": "<uuid>"
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `PERMISSION_DENIED` | Không có Q5 |
| 404 | `NOT_FOUND` | `reason_code` không có trong C5 |
| 409 | `INVALID_STATE` | `expected_version` khác phiên bản hiện tại; `details.reason = "VERSION_CONFLICT"` |
| 400 | `VALIDATION_ERROR` | Nhóm việc hoặc vai trò phụ trách không hợp lệ |

### 4.7. `GET /api/v1/config/parameters`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/config/parameters` | Q5 | Trả C6: tham số, đơn vị, nguồn, cờ chỉ đọc |

**Tham số vào:** không có.

**Ví dụ trả về**

```json
{
  "version": 1,
  "items": [
    {"param_code": "P-01", "value": "02/12/2026 23:59:59 (giờ Việt Nam); chế độ chuẩn chạy tại mốc này; chế độ mô phỏng (F-12) dùng mốc khác và không ghi đè chế độ chuẩn", "unit": "ngày", "source": "Phụ lục A của đề bài", "editable": true},
    {"param_code": "P-05", "value": "Mức sàn: hành động thực thi trên 1.000.000đ cần 2 cấp; mọi thay đổi sổ sách (kể cả xóa nợ) cần 2 cấp ở mọi mức tiền; còn lại tối thiểu 1 cấp. Ngân hàng đặt; cửa hàng không sửa", "unit": "VND", "source": "Đề bài mục 6.4; A1", "editable": false},
    {"param_code": "P-12", "value": "Ma trận phê duyệt hai tầng theo mục 10.5: mức sàn P-05; mức của cửa hàng chỉ được chặt hơn (hạ ngưỡng, thêm cấp, thu hẹp vai trò được duyệt); mỗi cấp chỉ định vai trò; người duyệt cấp cuối gửi; luật cứng 1–5 không cấu hình", "unit": "-", "source": "Đề bài mục 6.4; GY-1; A1; bảng C3", "editable": true}
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q5 |

### 4.8. `PUT /api/v1/config/parameters`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PUT | `/api/v1/config/parameters` | Q5 | Sửa giá trị tham số C6 được phép sửa; tạo phiên bản mới |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Body | `expected_version` | integer | Có | Phiên bản C6 đang sửa |
| Body | `param_code` | string | Có | `P-01` đến `P-18` |
| Body | `value` | string | Có | Giá trị mới |
| Body | `unit` | string | Có | Đơn vị |
| Body | `effective_from` | date | Có | Ngày hiệu lực ISO 8601 |

**Ví dụ trả về**

```json
{
  "version": 2,
  "param_code": "P-01",
  "value": "<giá trị mới theo BRD 10.2>",
  "unit": "<đơn vị>",
  "effective_from": "2026-12-04",
  "audit_id": "<uuid>"
}
```

Ghi chú: giá trị, đơn vị, nguồn của `P-01` đến `P-18` theo BRD v1.1 mục 10.2. `P-05` là mức sàn do ngân hàng đặt; `P-12` theo ma trận hai tầng tại mục 10.5.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `PERMISSION_DENIED` | Không có Q5 |
| 403 | `PERMISSION_DENIED` | Sửa `P-05` hoặc tham số lấy từ đề bài; `details.reason = "PARAMETER_READ_ONLY"` |
| 409 | `INVALID_STATE` | `expected_version` khác phiên bản hiện tại; `details.reason = "VERSION_CONFLICT"` |
| 400 | `VALIDATION_ERROR` | Mã tham số hoặc giá trị không hợp lệ |

## 5. Nhóm `/audit-logs`

### 5.1. `GET /api/v1/audit-logs`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/audit-logs` | Tuân thủ hoặc Q1 | Tra cứu nhật ký kiểm toán chỉ ghi thêm trong phạm vi cửa hàng |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Query | `case_id` | string | Không | Lọc theo hồ sơ hoặc mã đơn |
| Query | `actor_id` | string | Không | Lọc theo tài khoản thực hiện |
| Query | `action` | string | Không | Lọc theo hành động |
| Query | `from` | datetime | Không | Từ thời điểm, ISO 8601 |
| Query | `to` | datetime | Không | Đến thời điểm, ISO 8601 |
| Query | `page`, `size` | integer | Không | Phân trang; mặc định 1 và 50 |

**Ví dụ trả về**

```json
{
  "merchant_id": "MCH-018",
  "items": [
    {
      "audit_id": "<uuid>",
      "occurred_at": "2026-12-02T00:00:00+07:00",
      "actor_id": "<mã tài khoản Quản lý>",
      "actor_type": "store_user",
      "role_ids": ["quan_ly"],
      "action": "duyệt cấp 1",
      "object_type": "case",
      "object_id": "ORD-00047",
      "case_id": "ORD-00047",
      "source_row_ref": "ORD-00047",
      "decision": "approved",
      "rule_version": "Cần xác nhận",
      "config_version": {"C3": 1, "C4": 1, "C5": 1, "C6": 1}
    },
    {
      "audit_id": "<uuid>",
      "occurred_at": "2026-12-02T00:00:00+07:00",
      "actor_id": "<mã tài khoản Quản lý>",
      "actor_type": "store_user",
      "role_ids": ["quan_ly"],
      "action": "xác nhận chờ",
      "object_type": "order",
      "object_id": "ORD-02186",
      "case_id": null,
      "source_row_ref": "ORD-02186",
      "decision": "wait",
      "rule_version": "Cần xác nhận",
      "config_version": {"C3": 1, "C4": 1, "C5": 1, "C6": 1}
    }
  ],
  "page": 1,
  "size": 50
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `from` lớn hơn `to`; `details.reason = "INVALID_TIME_RANGE"` |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q1 và không phải Tuân thủ, hoặc là RM |
| 403 | `CROSS_TENANT_DENIED` | Lọc dữ liệu cửa hàng khác |

### 5.2. `GET /api/v1/audit-logs/{audit_id}`

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/audit-logs/{audit_id}` | Tuân thủ hoặc Q1 | Xem chi tiết một bản ghi, gồm dòng gốc, phiên bản luật và cấu hình |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `audit_id` | string | Có | Mã bản ghi nhật ký |

**Ví dụ trả về**

```json
{
  "audit_id": "<uuid>",
  "occurred_at": "2026-12-02T00:00:00+07:00",
  "actor_id": "<mã tài khoản Quản lý>",
  "actor_type": "store_user",
  "merchant_id": "MCH-018",
  "action": "duyệt cấp 1",
  "case_id": "ORD-00047",
  "source_row_ref": "ORD-00047",
  "decision": "approved",
  "detail": {
    "collect_vnd": 418460,
    "statement_vnd": 300000,
    "shortfall_vnd": 118460,
    "state": "Đang theo dõi"
  },
  "rule_version": "Cần xác nhận",
  "config_version": {"C3": 1, "C4": 1, "C5": 1, "C6": 1},
  "read_only": true
}
```

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có quyền xem |
| 404 | `NOT_FOUND` | Bản ghi không tồn tại hoặc không thuộc phạm vi cửa hàng |

## 6. Ghi chú tích hợp AI

Ba endpoint AI `/api/v1/ai/explain-draft` (L1), `/api/v1/ai/summarize` (L2), `/api/v1/ai/vpbank-advice` (L3) do M3, M5, M6 đặc tả prompt; module N áp dụng bộ quy tắc chung tại `07_quy_tac_ai.md`:

1. Chỉ tài khoản dịch vụ AI gọi các endpoint đọc dữ liệu đã che; tài khoản này gọi API ghi nhận 403 `HARD_RULE_VIOLATION`, `details.rule = 1`.
2. AI không phản hồi: API AI trả 503 `AI_UNAVAILABLE`; API nghiệp vụ vẫn trả số liệu luật.
3. Đầu ra lệch số tiền, ngày hoặc mã: bản nháp bị chặn, trả giá trị luật.
4. Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; yêu cầu trùng khóa trả bản lưu kèm cờ `cached`.

Cần đối chiếu với Backend trước khi nộp.
