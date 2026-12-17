# M4. Phê duyệt – 06. Đặc tả API

Tài liệu đặc tả API của module M4 theo quy ước API tại `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13. Nhóm đường dẫn `/api/v1/approvals`; phạm vi cửa hàng lấy từ phiên đăng nhập, không nhận `merchant_id` từ client. Mọi API ghi kiểm quyền và ghi nhật ký kiểm toán.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md). Số tiền, ngày, mã đơn trong ví dụ lấy từ bốn tình huống demo BRD v1.1 mục 8.4; mẫu SC-4 dùng MCH-011 với ORD-00373.

## 1. Danh sách endpoint

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/approvals` | Q1 | Danh sách hồ sơ chờ duyệt theo cấp |
| GET | `/api/v1/approvals/{case_id}` | Q1 | Chi tiết một hồ sơ chờ duyệt: nháp, ma trận áp dụng, lịch sử duyệt |
| POST | `/api/v1/approvals/{case_id}/decisions` | Q3 | Duyệt hoặc từ chối một cấp |
| POST | `/api/v1/approvals/{case_id}/send` | Q3 | Người duyệt cấp cuối gửi tới bên thứ ba giả lập |

Xác nhận "chờ" với khoản IN_TRANSIT không thuộc M4: thao tác trên SC-3 (M3) bởi người có Q3, gọi `POST /api/v1/orders/{order_id}/hold-confirmation` của module M2 (UC-06); không mở hồ sơ, không đi qua SC-4, không tính cấp duyệt.

Cần xác nhận: tên trường JSON, bộ mã trạng thái nội bộ, nhãn phiên bản C3 và phân trang do Backend chốt (bên xác nhận: Backend). Trong ví dụ, `matrix_version` "C3-v1" và giờ `09:15:00+07:00` ngày 02/12/2026 là minh họa; ngày lấy theo ngày đánh giá chuẩn P-01.

## 2. GET /api/v1/approvals

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/approvals` |
| Quyền | Q1 |
| Mô tả | Trả hàng chờ duyệt của cửa hàng trong phiên, gồm hồ sơ "Chờ duyệt" và hồ sơ "Đã duyệt" chờ gửi của chính người duyệt cấp cuối |

### Tham số vào

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Query | `level` | số nguyên | không | Lọc theo cấp kế tiếp: 1 hoặc 2 |
| Query | `status` | chuỗi | không | `CHO_DUYET` hoặc `DA_DUYET` |
| Query | `q` | chuỗi | không | Tìm theo mã hồ sơ hoặc mã nguyên nhân |
| Query | `page`, `page_size` | số nguyên | không | Phân trang. Cần xác nhận: giá trị mặc định (bên xác nhận: Backend) |

### Ví dụ trả về — MCH-011, ORD-00373 đã duyệt cấp 1, chờ duyệt cấp 2

```json
{
  "items": [
    {
      "case_id": "ORD-00373",
      "merchant_id": "MCH-011",
      "reason_code": "DUPLICATE_CAPTURE",
      "summary": "Hoàn tiền cho khách 931.000đ",
      "amount_vnd": 931000,
      "changes_books": true,
      "required_levels": 2,
      "approved_levels": 1,
      "next_level": 2,
      "next_role": "Chủ cửa hàng",
      "status": "CHO_DUYET",
      "status_label": "Chờ duyệt cấp 2",
      "matrix_version": "C3-v1"
    }
  ]
}
```

**Mẫu theo cửa hàng**

| Cửa hàng | Hồ sơ | Cấp / vai trò | Số tiền | Trạng thái | Ghi chú |
|---|---|---|---|---|---|
| MCH-018 | ORD-00047 | 1/1, Quản lý | 418.460đ | Chờ duyệt cấp 1 | Hồ sơ 1 cấp, người duyệt cấp 1 là người duyệt cấp cuối và gửi |
| MCH-030 | ORD-01646 | 2/2, Chủ cửa hàng | 2.483.020đ | Chờ duyệt cấp 2 | Cửa hàng chỉ có một tài khoản Q3, hồ sơ dừng ở cấp 2, vẫn thuộc danh sách việc |

Khoản IN_TRANSIT ORD-02186 (MCH-018) không nằm trong danh sách hàng chờ M4; xác nhận "chờ" thực hiện trên SC-3 qua `POST /api/v1/orders/ORD-02186/hold-confirmation` (M2).

### Mã lỗi

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Phiên không có Q1; `details.required = Q1` |
| 400 | `VALIDATION_ERROR` | Giá trị lọc sai kiểu hoặc ngoài miền |

## 3. GET /api/v1/approvals/{case_id}

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/approvals/{case_id}` |
| Quyền | Q1 |
| Mô tả | Chi tiết một hồ sơ chờ duyệt: nháp, số cấp yêu cầu, vai trò từng cấp, cấp đã duyệt, phiên bản ma trận |

### Tham số vào

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | có | Mã hồ sơ, ví dụ `ORD-00373` |

### Ví dụ trả về

ORD-00373 sau khi tài khoản A duyệt cấp 1; hồ sơ cần 2 cấp vì có thay đổi sổ sách:

```json
{
  "case_id": "ORD-00373",
  "merchant_id": "MCH-011",
  "order": {
    "order_id": "ORD-00373",
    "reason_code": "DUPLICATE_CAPTURE",
    "priority": 1
  },
  "proposal": {
    "summary": "Hoàn tiền cho khách 931.000đ",
    "amount_vnd": 931000,
    "changes_books": true,
    "customer_funds_held_vnd": 922807,
    "refund_due_vnd": 931000
  },
  "matrix": {
    "matrix_version": "C3-v1",
    "required_levels": 2,
    "levels": [
      {"level": 1, "role": "Quản lý"},
      {"level": 2, "role": "Chủ cửa hàng"}
    ]
  },
  "approvals": [
    {
      "level": 1,
      "account_id": "A",
      "decision": "APPROVE",
      "decided_at": "2026-12-02T09:15:00+07:00"
    }
  ],
  "next_level": 2,
  "next_role": "Chủ cửa hàng",
  "status": "CHO_DUYET",
  "status_label": "Chờ duyệt cấp 2",
  "stalled": false
}
```

Ghi chú: `customer_funds_held_vnd` = 922.807đ là "Tiền của khách đang giữ" (giữ thừa sau phí, khớp `open_exposure_vnd` âm); `refund_due_vnd` = 931.000đ là "Số phải hoàn khách" (phí cổng 8.193đ không được hoàn).

### Mã lỗi

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Phiên không có Q1; `details.required = Q1` |
| 403 | `CROSS_TENANT_DENIED` | Hồ sơ thuộc cửa hàng ngoài phạm vi phiên |
| 404 | `NOT_FOUND` | Không có hồ sơ với `case_id` |

## 4. POST /api/v1/approvals/{case_id}/decisions

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | POST |
| Đường dẫn | `/api/v1/approvals/{case_id}/decisions` |
| Quyền | Q3 và vai trò được chỉ định cho cấp hiện tại |
| Mô tả | Duyệt hoặc từ chối một cấp của hồ sơ "Chờ duyệt"; danh tính lấy từ phiên |

### Tham số vào

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | có | Mã hồ sơ |
| Body | `decision` | chuỗi | có | `APPROVE` hoặc `REJECT` |
| Body | `level` | số nguyên | có | Cấp người dùng đang duyệt; Backend đối chiếu với cấp kế tiếp |
| Body | `reason` | chuỗi | bắt buộc khi `REJECT` | Lý do từ chối, không rỗng. Cần xác nhận: độ dài tối đa (bên xác nhận: Backend) |

Không nhận `account_id`, `role`, `merchant_id` từ client.

### Ví dụ trả về

Duyệt cấp 1 của ORD-00373:

```json
{
  "case_id": "ORD-00373",
  "level": 1,
  "decision": "APPROVE",
  "account_id": "A",
  "status": "CHO_DUYET",
  "status_label": "Chờ duyệt cấp 2",
  "approved_levels": 1,
  "required_levels": 2,
  "next_level": 2,
  "next_role": "Chủ cửa hàng"
}
```

Duyệt cấp 1 của ORD-00047 (hồ sơ 1 cấp, người duyệt là người duyệt cấp cuối):

```json
{
  "case_id": "ORD-00047",
  "level": 1,
  "decision": "APPROVE",
  "account_id": "A",
  "status": "DA_DUYET",
  "status_label": "Đã duyệt",
  "approved_levels": 1,
  "required_levels": 1,
  "next_level": null,
  "next_role": null,
  "can_send": true
}
```

Từ chối ORD-00373 kèm lý do:

```json
{
  "case_id": "ORD-00373",
  "level": 1,
  "decision": "REJECT",
  "account_id": "A",
  "reason": "Đã đối chiếu lại, cần bổ sung mã giao dịch VNPAY thứ hai",
  "status": "PHAT_HIEN",
  "status_label": "Phát hiện"
}
```

### Mã lỗi

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu trường bắt buộc hoặc sai kiểu |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Phiên không có Q3 (`details.required = Q3`) hoặc tài khoản không có vai trò của cấp hiện tại (`details.role`) |
| 403 | `HARD_RULE_VIOLATION` | Luật cứng 2: tài khoản đã duyệt cấp trước (`details.rule = 2`); luật cứng 3: tài khoản đã lập hoặc sửa nháp duyệt cấp cuối của hồ sơ từ 2 cấp (`details.rule = 3`); luật cứng 1: tài khoản dịch vụ AI gọi API ghi (`details.rule = 1`) |
| 403 | `CROSS_TENANT_DENIED` | Hồ sơ thuộc cửa hàng ngoài phạm vi phiên |
| 404 | `NOT_FOUND` | Không có hồ sơ với `case_id` |
| 409 | `INVALID_STATE` | Hồ sơ không ở "Chờ duyệt", hoặc `level` khác cấp kế tiếp chưa duyệt |
| 400 | `VALIDATION_ERROR` | `REJECT` không kèm lý do hoặc lý do rỗng |
| 422 | `BUSINESS_RULE_VIOLATION` | Cấu hình C3, C2 của hồ sơ không hợp lệ |

## 5. POST /api/v1/approvals/{case_id}/send

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | POST |
| Đường dẫn | `/api/v1/approvals/{case_id}/send` |
| Quyền | Q3; tài khoản là người duyệt cấp cuối của hồ sơ |
| Mô tả | Gửi yêu cầu tới bên thứ ba giả lập; hồ sơ chuyển "Đã gửi" rồi tự động "Đang theo dõi" |

### Tham số vào

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | có | Mã hồ sơ đang ở "Đã duyệt" |
| Body | – | – | – | Không có; danh tính và phạm vi lấy từ phiên |

### Ví dụ trả về

Gửi hồ sơ ORD-00047 (1 cấp, người duyệt cấp 1 là người duyệt cấp cuối):

```json
{
  "case_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "sent_to": "Bên thứ ba giả lập",
  "status": "DANG_THEO_DOI",
  "status_label": "Đang theo dõi",
  "send_result": {
    "accepted": true,
    "reference": "SIM-ORD-00047-01"
  }
}
```

Cần xác nhận: cấu trúc `send_result`, mã tham chiếu do hệ thống giả lập trả về (bên xác nhận: Backend).

### Mã lỗi

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Phiên không có Q3 (`details.required = Q3`) hoặc tài khoản không phải người duyệt cấp cuối |
| 403 | `HARD_RULE_VIOLATION` | Tài khoản dịch vụ AI gọi API ghi (luật cứng 1); `details.rule = 1` |
| 403 | `CROSS_TENANT_DENIED` | Hồ sơ thuộc cửa hàng ngoài phạm vi phiên |
| 404 | `NOT_FOUND` | Không có hồ sơ |
| 409 | `INVALID_STATE` | Hồ sơ chưa ở "Đã duyệt" hoặc đã gửi |
| – | Cần xác nhận | Hệ thống giả lập không phản hồi; trạng thái hồ sơ khi thử lại (bên xác nhận: Backend) |

## 6. Xác nhận "chờ" với khoản IN_TRANSIT (thuộc module M2)

M4 không có endpoint xác nhận "chờ". Theo D-05, thao tác này thực hiện trên SC-3 (M3) bởi người có Q3, gọi `POST /api/v1/orders/{order_id}/hold-confirmation` của module M2 (UC-06); quyền Q3, không mở hồ sơ, không đi qua SC-4, không phải duyệt và không tính cấp. Yêu cầu, ví dụ và mã lỗi theo đặc tả API của M2.

Cần đối chiếu với Backend trước khi nộp.
