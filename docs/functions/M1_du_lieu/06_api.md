# M1. Dữ liệu – 06. Đặc tả API

Tài liệu mô tả endpoint của module M1 theo quy ước API mục 13 file `00_quy_uoc_va_danh_muc.md`: REST, JSON, tiền là số nguyên VND, ngày theo ISO 8601 giờ Việt Nam (`+07:00`), tiền tố `/api/v1`, nhóm đường dẫn `/imports`. Mọi API ghi kiểm quyền theo BR-33 và ghi nhật ký theo BR-22; phạm vi cửa hàng lấy từ phiên đăng nhập.

Quy ước chung:

- Định dạng lỗi: `{"error": {"code": "...", "message": "...", "details": {}}}`.
- Mã lỗi theo bộ mã chung mục 13 file `00_quy_uoc_va_danh_muc.md`: `UNAUTHENTICATED` (401); `PERMISSION_DENIED` (403, `details.required` ghi quyền cần); `CROSS_TENANT_DENIED` (403, khác cửa hàng); `NOT_FOUND` (404); `INVALID_STATE` (409, ghi trong chế độ mô phỏng); `VALIDATION_ERROR` (400); `BUSINESS_RULE_VIOLATION` (422). Mã HTTP tương ứng: 400 dữ liệu sai; 401 chưa đăng nhập; 403 thiếu quyền; 404 không tìm thấy; 409 xung đột trạng thái; 422 vi phạm quy tắc nghiệp vụ; 503 chỉ ở API AI. Module M1 không có API AI.
- Chi tiết nghiệp vụ giữ trong `details.reason` (ví dụ `FILE_EMPTY`, `HEADER_MISMATCH`, `TABLE_UNSUPPORTED`); `details.resource` ghi loại đối tượng khi trả `NOT_FOUND`.
- Lỗi từng dòng của tệp không trả về bằng HTTP lỗi; chúng nằm trong `errors[]` của kết quả lần nạp (mục 2.5).
- Mọi giá trị trong ví dụ JSON là minh họa cấu trúc, trừ giá trị có nguồn: ngày đánh giá `2026-12-02T23:59:59+07:00` theo P-01, số dòng lỗi 3 theo BR-28, tên cột theo `docs/data-dictionary.md`. Cần xác nhận: mã lần nạp, các bộ đếm, số dòng, tài khoản trong ví dụ — Backend.

## 1. Tổng hợp endpoint

| # | Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|---|
| 1 | POST | `/api/v1/imports` | Q2 | Nạp tệp CSV (`commit`) hoặc kiểm tra trước (`validate`) |
| 2 | GET | `/api/v1/imports` | Q1, Q2 (Q1 chỉ đọc) | Danh sách lần nạp của cửa hàng |
| 3 | GET | `/api/v1/imports/{import_id}` | Q1, Q2 (Q1 chỉ đọc) | Chi tiết một lần nạp, gồm cảnh báo toàn vẹn |
| 4 | GET | `/api/v1/imports/{import_id}/errors` | Q1, Q2 (Q1 chỉ đọc) | Danh sách dòng lỗi của một lần nạp |
| 5 | GET | `/api/v1/imports/templates/{table_code}` | Q2 | Tải tệp CSV mẫu của một bảng |

Không có endpoint PUT, PATCH, DELETE (R-M1-20).

## 2. POST /api/v1/imports

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | POST |
| Đường dẫn | `/api/v1/imports` |
| Quyền | Q2 (bộ mẫu: Kế toán, Chủ cửa hàng); thiếu Q2 trả 403 và ghi nhật ký |
| Mô tả | Nhận một tệp CSV cho một bảng, kiểm tra cấu trúc và từng dòng; ở `mode = commit` ghi các dòng hợp lệ vào bảng đích; trả báo cáo lần nạp |

### 2.1 Tham số vào

`Content-Type: multipart/form-data`.

| Trường | Kiểu | Bắt buộc | Quy tắc |
|---|---|---|---|
| `file` | Tệp | Có | Tệp CSV theo mẫu của bảng; UTF-8, phân tách dấu phẩy, RFC 4180 |
| `table_code` | Chuỗi | Có | Một trong 18 bảng tại R-M1-07, ví dụ `sales_orders` |
| `mode` | Chuỗi | Có | `validate` hoặc `commit` |
| `note` | Chuỗi | Không | Ghi chú của người nạp |

Không nhận `merchant_id` từ client; mã cửa hàng lấy từ phiên.

### 2.2 Ví dụ yêu cầu

```http
POST /api/v1/imports
Content-Type: multipart/form-data; boundary=----dosana
Authorization: Bearer <token phiên>

------dosana
Content-Disposition: form-data; name="table_code"

sales_orders
------dosana
Content-Disposition: form-data; name="mode"

commit
------dosana
Content-Disposition: form-data; name="file"; filename="sales_orders.csv"
Content-Type: text/csv

order_id,merchant_id,channel_code,...
------dosana--
```

### 2.3 Ví dụ trả về

HTTP 201 khi `mode = commit`; HTTP 200 khi `mode = validate`.

```json
{
  "import_id": "IMP-0001",
  "table_code": "sales_orders",
  "file_name": "sales_orders.csv",
  "mode": "commit",
  "status": "COMPLETED_WITH_ERRORS",
  "total_rows": 24,
  "valid_rows": 21,
  "duplicate_rows": 0,
  "error_rows": 3,
  "missing_rows": 1,
  "errors": [
    {"row_number": 12, "column": "order_id", "error_code": "E_MISSING", "message": "Thiếu trường bắt buộc"},
    {"row_number": 18, "column": "gmv_vnd", "error_code": "E_FORMAT", "message": "Sai định dạng số nguyên VND"},
    {"row_number": 19, "column": "fulfillment_status", "error_code": "E_DOMAIN", "message": "Giá trị ngoài miền cho phép"}
  ],
  "warnings": [],
  "evaluated_date": "2026-12-02T23:59:59+07:00",
  "created_by": "ke_toan_mch018",
  "created_at": "2026-12-16T09:15:00+07:00",
  "finished_at": "2026-12-16T09:15:02+07:00"
}
```

Cần xác nhận: các bộ đếm `total_rows`, `valid_rows`, `duplicate_rows`, `missing_rows`, số dòng 12/18/19 và tài khoản trong ví dụ — Ban tổ chức (tệp kiểm thử 3 dòng lỗi) và Backend.

### 2.4 Tham số và kết quả

| Trường | Nguồn | Ghi chú |
|---|---|---|
| `import_id`, `status`, `total_rows`, `valid_rows`, `duplicate_rows`, `error_rows`, `missing_rows` | Hệ thống tính | Định nghĩa tại `01_yeu_cau_chi_tiet.md` mục 5 |
| `errors[]` | Bộ luật | Phân trang khi đọc lại qua endpoint 4; trong phản hồi POST trả tối đa theo giới hạn cần xác nhận với Backend |
| `warnings[]` | Bộ luật | Cảnh báo `W_ORDER_TOTAL_MISMATCH`, `W_SETTLEMENT_TOTAL_MISMATCH`, `W_GL_UNBALANCED` |
| `evaluated_date` | P-01 | `2026-12-02T23:59:59+07:00` ở chế độ chuẩn |
| `created_by` | Phiên | Tài khoản thực hiện |
| `created_at`, `finished_at` | Hệ thống | ISO 8601 `+07:00` |

### 2.5 Mã lỗi dòng trong `errors[]`

| `error_code` | Nghĩa | Nhóm đếm |
|---|---|---|
| `E_SCOPE` | `merchant_id` khác cửa hàng của phiên | `error_rows` |
| `E_MISSING` | Thiếu trường bắt buộc | `error_rows`, `missing_rows` |
| `E_FORMAT` | Sai định dạng; sai số cột so với tiêu đề | `error_rows` |
| `E_DOMAIN` | Giá trị ngoài miền cho phép | `error_rows` |
| `E_REF` | Khóa ngoài chưa tồn tại | `error_rows` |
| `E_CONFLICT` | Khóa đã tồn tại, nội dung khác | `error_rows` |
| `E_DUP_FILE` | Khóa tự nhiên lặp trong cùng tệp | `duplicate_rows` |
| `E_DUP_EXISTING` | Khóa đã tồn tại, nội dung giống hệt | `duplicate_rows` |

### 2.6 Mã lỗi HTTP

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu trường `file` (`details.field = "file"`) |
| 400 | `VALIDATION_ERROR` | `table_code` không thuộc 18 bảng tại R-M1-07 (`details.field = "table_code"`, `details.reason = "TABLE_UNSUPPORTED"`) |
| 400 | `VALIDATION_ERROR` | `mode` khác `validate`, `commit` (`details.field = "mode"`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập hoặc phiên hết hạn |
| 403 | `PERMISSION_DENIED` | Tài khoản không có Q2 (`details.required = "Q2"`); ghi nhật ký lần bị chặn |
| 409 | `INVALID_STATE` | Gọi API ghi khi thanh trên chung đang ở chế độ mô phỏng (F-12, D-03); thao tác nạp bị vô hiệu |
| 422 | `BUSINESS_RULE_VIOLATION` | Tệp không giải mã được UTF-8 hoặc không tách được trường CSV (`details.reason = "FILE_UNREADABLE"`) |
| 422 | `BUSINESS_RULE_VIOLATION` | Tệp 0 byte (`details.reason = "FILE_EMPTY"`) |
| 422 | `BUSINESS_RULE_VIOLATION` | Tệp chỉ có tiêu đề, không có dòng dữ liệu (`details.reason = "TABLE_EMPTY"`) |
| 422 | `BUSINESS_RULE_VIOLATION` | Tiêu đề thiếu cột, thừa cột hoặc sai tên cột so với mẫu (`details.reason = "HEADER_MISMATCH"`) |
| 422 | `BUSINESS_RULE_VIOLATION` | Vượt giới hạn số dòng mỗi lần nạp (`details.reason = "ROW_LIMIT_EXCEEDED"`); Cần xác nhận: ngưỡng giới hạn — Backend |

Ví dụ lỗi:

```json
{
  "error": {
    "code": "BUSINESS_RULE_VIOLATION",
    "message": "Tiêu đề tệp không khớp tệp mẫu của bảng sales_orders",
    "details": {"table_code": "sales_orders", "reason": "HEADER_MISMATCH"}
  }
}
```

## 3. GET /api/v1/imports

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/imports` |
| Quyền | Q1, Q2 (Q1 xem lịch sử nạp, chỉ đọc); thiếu quyền trả 403 `PERMISSION_DENIED` (`details.required = "Q1 hoặc Q2"`) |
| Mô tả | Danh sách lần nạp của cửa hàng trong phiên, sắp xếp theo `created_at` giảm dần |

### 3.1 Tham số vào

| Tham số | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `table_code` | Chuỗi | Không | Lọc theo bảng |
| `status` | Chuỗi | Không | `COMPLETED`, `COMPLETED_WITH_ERRORS`, `REJECTED` |
| `from`, `to` | Chuỗi ISO 8601 | Không | Lọc theo `created_at` |
| `page` | Số nguyên | Không | Mặc định 1 |
| `page_size` | Số nguyên | Không | Mặc định và trần: Cần xác nhận — Backend (đề xuất 20, trần 100) |

### 3.2 Ví dụ trả về

```json
{
  "items": [
    {
      "import_id": "IMP-0001",
      "table_code": "sales_orders",
      "file_name": "sales_orders.csv",
      "mode": "commit",
      "status": "COMPLETED_WITH_ERRORS",
      "total_rows": 24,
      "valid_rows": 21,
      "duplicate_rows": 0,
      "error_rows": 3,
      "missing_rows": 1,
      "evaluated_date": "2026-12-02T23:59:59+07:00",
      "created_by": "ke_toan_mch018",
      "created_at": "2026-12-16T09:15:00+07:00",
      "finished_at": "2026-12-16T09:15:02+07:00"
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

Cần xác nhận: tên trường phân trang và giá trị mặc định — Backend.

### 3.3 Mã lỗi HTTP

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `page`, `page_size`, `status` hoặc khoảng thời gian sai (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q1 hoặc Q2 (`details.required = "Q1 hoặc Q2"`) |

## 4. GET /api/v1/imports/{import_id}

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/imports/{import_id}` |
| Quyền | Q1, Q2 (Q1 xem lịch sử nạp, chỉ đọc); thiếu quyền trả 403 `PERMISSION_DENIED` (`details.required = "Q1 hoặc Q2"`) |
| Mô tả | Chi tiết một lần nạp thuộc cửa hàng trong phiên, gồm cảnh báo toàn vẹn |

### 4.1 Tham số vào

| Tham số | Vị trí | Kiểu | Mô tả |
|---|---|---|---|
| `import_id` | Đường dẫn | Chuỗi | Mã lần nạp; không thuộc cửa hàng phiên trả 404 |

### 4.2 Ví dụ trả về

```json
{
  "import_id": "IMP-0001",
  "table_code": "sales_orders",
  "file_name": "sales_orders.csv",
  "mode": "commit",
  "status": "COMPLETED_WITH_ERRORS",
  "total_rows": 24,
  "valid_rows": 21,
  "duplicate_rows": 0,
  "error_rows": 3,
  "missing_rows": 1,
  "warnings": [],
  "evaluated_date": "2026-12-02T23:59:59+07:00",
  "created_by": "ke_toan_mch018",
  "created_at": "2026-12-16T09:15:00+07:00",
  "finished_at": "2026-12-16T09:15:02+07:00"
}
```

Phần tử `warnings[]` khi có: `{"warning_code": "W_GL_UNBALANCED", "ref_id": "<journal_id>", "message": "Tổng Nợ khác tổng Có"}`.

### 4.3 Mã lỗi HTTP

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q1 hoặc Q2 (`details.required = "Q1 hoặc Q2"`) |
| 404 | `NOT_FOUND` | `import_id` không tồn tại hoặc thuộc cửa hàng khác (`details.resource = "import"`) |

## 5. GET /api/v1/imports/{import_id}/errors

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/imports/{import_id}/errors` |
| Quyền | Q1, Q2 (Q1 xem lịch sử nạp, chỉ đọc); thiếu quyền trả 403 `PERMISSION_DENIED` (`details.required = "Q1 hoặc Q2"`) |
| Mô tả | Danh sách dòng lỗi, dòng trùng của một lần nạp; chỉ trả số dòng, tên cột, mã lỗi, thông điệp; không trả giá trị ô |

### 5.1 Tham số vào

| Tham số | Vị trí | Kiểu | Mô tả |
|---|---|---|---|
| `import_id` | Đường dẫn | Chuỗi | Mã lần nạp |
| `error_code` | Truy vấn | Chuỗi | Lọc theo một mã trong mục 2.5 |
| `page`, `page_size` | Truy vấn | Số nguyên | Phân trang |

### 5.2 Ví dụ trả về

```json
{
  "import_id": "IMP-0001",
  "items": [
    {"row_number": 12, "column": "order_id", "error_code": "E_MISSING", "message": "Thiếu trường bắt buộc"},
    {"row_number": 18, "column": "gmv_vnd", "error_code": "E_FORMAT", "message": "Sai định dạng số nguyên VND"},
    {"row_number": 19, "column": "fulfillment_status", "error_code": "E_DOMAIN", "message": "Giá trị ngoài miền cho phép"}
  ],
  "page": 1,
  "page_size": 50,
  "total": 3
}
```

Cần xác nhận: số dòng và bộ đếm trong ví dụ — Ban tổ chức và Backend.

### 5.3 Mã lỗi HTTP

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `error_code`, `page`, `page_size` sai (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q1 hoặc Q2 (`details.required = "Q1 hoặc Q2"`) |
| 404 | `NOT_FOUND` | `import_id` không tồn tại hoặc thuộc cửa hàng khác (`details.resource = "import"`) |

## 6. GET /api/v1/imports/templates/{table_code}

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/imports/templates/{table_code}` |
| Quyền | Q2; thiếu Q2 trả 403 `PERMISSION_DENIED` (`details.required = "Q2"`) |
| Mô tả | Trả tệp CSV mẫu gồm đúng dòng tiêu đề của bảng, không có dòng dữ liệu |

### 6.1 Tham số vào

| Tham số | Vị trí | Kiểu | Mô tả |
|---|---|---|---|
| `table_code` | Đường dẫn | Chuỗi | Một trong 18 bảng tại R-M1-07 |

### 6.2 Ví dụ trả về

`Content-Type: text/csv; charset=utf-8`; `Content-Disposition: attachment; filename="sales_orders_template.csv"`.

```csv
order_id,merchant_id,channel_code,channel_order_ref,order_time,fulfillment_status,promise_deliver_by,delivered_at,cancelled_at,oms_payment_status,oms_settlement_status,oms_paid_amount_vnd,currency,gmv_vnd,discount_merchant_vnd,discount_platform_vnd,shipping_customer_vnd,shipping_merchant_vnd,seller_basis_vnd,customer_payable_vnd,vat_rate_bps,vat_base_vnd,vat_amount_vnd,einvoice_status,einvoice_form,einvoice_series,einvoice_number,einvoice_issued_at,customer_name,customer_phone_masked,ship_city,note
```

Tên cột và thứ tự lấy từ `docs/data-dictionary.md` của bộ dữ liệu. Mỗi bảng trong 18 bảng có một tệp mẫu tương ứng theo cùng quy tắc.

### 6.3 Mã lỗi HTTP

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `table_code` không thuộc 18 bảng tại R-M1-07 (`details.reason = "TABLE_UNSUPPORTED"`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Không có Q2 (`details.required = "Q2"`) |

Cần đối chiếu với Backend trước khi nộp.
