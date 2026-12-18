# M2. Đối soát – 06. Đặc tả API

Tài liệu ghi các endpoint của module M2 theo nhóm đường dẫn `/api/v1/reconciliation` và `/api/v1/orders` (mục 13 tài liệu quy ước chung). REST, JSON, tiền là số nguyên VND, ngày ISO 8601 giờ Việt Nam; xác thực và phạm vi cửa hàng lấy từ phiên đăng nhập, không nhận `merchant_id` từ client ở API ghi. API đọc kiểm Q1; API ghi kiểm quyền theo mục 5.1 (Q2 chạy lại đối soát, Q3 xác nhận "chờ") và ghi nhật ký kiểm toán; lỗi trả theo dạng `{"error": {"code": "...", "message": "...", "details": {}}}` theo bộ mã chung mục 13, chi tiết nghiệp vụ trong `details.reason` hoặc `details.required`. Tên trường đề xuất, đối chiếu Backend trước khi nộp.

## 1. POST /api/v1/reconciliation/evaluate

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | POST /api/v1/reconciliation/evaluate |
| Quyền | Q2 (mục 5.1: chạy lại đối soát); thiếu Q2 trả 403 `PERMISSION_DENIED` (`details.required = "Q2"`) |
| Mô tả | Chạy F-02a và F-02b tại ngày đánh giá chế độ chuẩn; lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; chạy lại không tạo cảnh báo trùng |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `eval_date` | date | Không | Ngày đánh giá; mặc định 02/12/2026 theo P-01 |
| `mode` | enum | Không | `standard` (mặc định); giá trị `simulation` bị từ chối ở endpoint này, dùng endpoint mô phỏng |

**Ví dụ yêu cầu**

```json
{
  "eval_date": "2026-12-02",
  "mode": "standard"
}
```

**Ví dụ trả về (200)**

```json
{
  "data": {
    "run_id": "RUN-20261202-T2",
    "merchant_id": "MCH-018",
    "eval_date": "2026-12-02",
    "mode": "standard",
    "label": "Chuẩn",
    "exceptions_endpoint": "/api/v1/orders/exceptions?eval_date=2026-12-02&mode=standard"
  }
}
```

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `eval_date` sai định dạng hoặc `mode` không hợp lệ (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q2 (`details.required = "Q2"`) |
| 409 | `INVALID_STATE` | Gọi `mode = simulation` tại endpoint chạy chuẩn (`details.reason = "SIMULATION_NOT_ALLOWED"`) |

## 2. POST /api/v1/reconciliation/simulate

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | POST /api/v1/reconciliation/simulate |
| Quyền | Q1 (xem kết quả mô phỏng tại ngày đánh giá; F-12 thuộc M2 theo D-03); thiếu Q1 trả 403 `PERMISSION_DENIED` (`details.required = "Q1"`) |
| Mô tả | Chạy F-12 tại mốc T3 04/12/2026 hoặc mốc khác; gắn nhãn "Mô phỏng"; lưu kết quả riêng, không ghi đè chế độ chuẩn; trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả `INVALID_STATE` |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `eval_date` | date | Có | Ngày đánh giá mô phỏng; mốc T3 là 04/12/2026 |
| `mode` | enum | Có | `simulation` |
| `overwrite_standard` | bool | Không | Mặc định `false`; `true` bị từ chối |

**Ví dụ yêu cầu**

```json
{
  "eval_date": "2026-12-04",
  "mode": "simulation",
  "overwrite_standard": false
}
```

**Ví dụ trả về (200)**

```json
{
  "data": {
    "run_id": "RUN-20261204-T3-SIM",
    "merchant_id": "MCH-018",
    "eval_date": "2026-12-04",
    "mode": "simulation",
    "label": "Mô phỏng",
    "overwrites_standard": false,
    "standard_eval_date": "2026-12-02",
    "changed_items": [
      {
        "order_id": "ORD-02186",
        "before": {
          "eval_date": "2026-12-02",
          "root_cause_code": "IN_TRANSIT",
          "is_exception": false,
          "label": "Trong hạn"
        },
        "after": {
          "eval_date": "2026-12-04",
          "root_cause_code": "COD_NOT_REMITTED",
          "is_exception": true,
          "label": "Quá hạn"
        }
      }
    ]
  }
}
```

Cần xác nhận: mã nguyên nhân của ORD-02186 sau khi vượt ân hạn tại T3 (đề xuất COD_NOT_REMITTED theo bảng 22 mã) — BA xác nhận.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Ngày sai định dạng hoặc `mode` khác `simulation` (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1 (`details.required = "Q1"`) |
| 409 | `INVALID_STATE` | `overwrite_standard = true` (`details.reason = "OVERWRITE_STANDARD_FORBIDDEN"`) |

## 3. GET /api/v1/reconciliation/runs

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | GET /api/v1/reconciliation/runs |
| Quyền | Q1 |
| Mô tả | Danh sách lần chạy theo cửa hàng, kèm ngày đánh giá, chế độ, nhãn và phiên bản |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `mode` | enum | Không | Lọc `standard` hoặc `simulation` |
| `eval_date` | date | Không | Lọc theo ngày đánh giá |

**Ví dụ trả về (200)**

```json
{
  "data": {
    "merchant_id": "MCH-018",
    "items": [
      {
        "run_id": "RUN-20261204-T3-SIM",
        "eval_date": "2026-12-04",
        "mode": "simulation",
        "label": "Mô phỏng",
        "overwrites_standard": false
      },
      {
        "run_id": "RUN-20261202-T2",
        "eval_date": "2026-12-02",
        "mode": "standard",
        "label": "Chuẩn"
      }
    ]
  }
}
```

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `mode` hoặc `eval_date` sai (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1 (`details.required = "Q1"`) |

## 4. GET /api/v1/orders/exceptions

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | GET /api/v1/orders/exceptions |
| Quyền | Q1; RM không có phạm vi SC-2 |
| Mô tả | Danh sách đơn lệch và khoản còn trong hạn của cửa hàng phiên; lọc theo trạng thái đối soát, trạng thái hồ sơ, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT-01 đến QT-05 rồi hạn chót, tuổi nợ, số tiền, mã đơn |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `eval_date` | date | Không | Mặc định 02/12/2026 (P-01) |
| `mode` | enum | Không | `standard` (mặc định) hoặc `simulation` |
| `reconciliation_status` | enum | Không | `matched` (Khớp), `in_time` (Trong hạn), `overdue` (Quá hạn), `amount_mismatch` (Lệch tiền), `book_error` (Lỗi sổ) |
| `case_status` | enum | Không | Một trong 7 trạng thái vòng đời (Phát hiện, Chờ duyệt, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng) hoặc `none` (–) |
| `channel_code` | enum | Không | POS, WEB, SHOPEE, TIKTOK, LAZADA, SFOOD, GRAB |
| `holder` | string | Không | Mã bên giữ tiền: hãng, nhà cung cấp, sàn (ví dụ JNT, GHTK) |
| `root_cause_code` | enum | Không | Một trong 22 mã nguyên nhân |
| `qt` | enum | Không | QT-01 đến QT-05 |
| `page`, `page_size` | int | Không | Phân trang |

**Ví dụ trả về (200) cho MCH-018 tại ngày đánh giá 02/12/2026**

```json
{
  "data": {
    "merchant_id": "MCH-018",
    "eval_date": "2026-12-02",
    "mode": "standard",
    "items": [
      {
        "qt": "QT-03",
        "order_id": "ORD-00047",
        "channel_code": "WEB",
        "holder": "JNT",
        "root_cause_code": "COD_NOT_REMITTED",
        "loss_stage": "at_risk",
        "amount_to_collect_vnd": 418460,
        "open_exposure_vnd": 418460,
        "expected_payout_date": "2026-09-14",
        "grace_until": "2026-09-15",
        "is_overdue": true,
        "is_exception": true,
        "reconciliation_status": "Quá hạn",
        "case_status": "Đang theo dõi",
        "label": "Quá hạn",
        "owner_team": "carrier_ops",
        "owner_role": "Kế toán",
        "appeal_locked": false,
        "detail_screen": "SC-3"
      },
      {
        "qt": "QT-05",
        "order_id": "ORD-02186",
        "channel_code": "WEB",
        "holder": "GHTK",
        "root_cause_code": "IN_TRANSIT",
        "loss_stage": "in_transit",
        "amount_to_collect_vnd": 120990,
        "open_exposure_vnd": 0,
        "expected_payout_date": "2026-12-02",
        "grace_until": "2026-12-03",
        "is_overdue": false,
        "is_exception": false,
        "reconciliation_status": "Trong hạn",
        "case_status": "–",
        "label": "Trong hạn – Chưa tới hạn, không đòi",
        "owner_team": null,
        "owner_role": null,
        "appeal_locked": true,
        "detail_screen": "SC-3"
      }
    ],
    "summary": {
      "total": 2,
      "remaining_shortfall_vnd": 418460,
      "open_exposure_vnd": 418460,
      "excludes_in_transit": true
    }
  }
}
```

Ghi chú: `holder` dùng mã hãng theo từ điển dữ liệu (JNT, GHTK); giao diện hiển thị "J&T", "GHTK". Hai cột trạng thái trên SC-2 theo D-04: `reconciliation_status` là Trạng thái đối soát (Khớp, Trong hạn, Quá hạn, Lệch tiền, Lỗi sổ), `case_status` là Trạng thái hồ sơ (7 trạng thái vòng đời hoặc "–"); khoản IN_TRANSIT hiển thị "Trong hạn – Chưa tới hạn, không đòi". Với MCH-011, ORD-00373 trả `qt = QT-01`, `root_cause_code = DUPLICATE_CAPTURE`, `loss_stage = excess`, `open_exposure_vnd = -922807` (giữ thừa 922.807đ sau phí) và đứng đầu danh sách.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `reconciliation_status`, `case_status`, `mode`, `root_cause_code`, `qt` không thuộc danh mục; mã nguyên nhân ngoài 22 mã; `page_size` vượt giới hạn (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1 (`details.required = "Q1"`) |
| 404 | `NOT_FOUND` | Chưa có kết quả đối soát tại ngày đánh giá (`details.resource = "reconciliation_run"`); Cần xác nhận: BA/Backend |

## 5. GET /api/v1/orders/{order_id}/forecast

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | GET /api/v1/orders/{order_id}/forecast |
| Quyền | Q1 |
| Mô tả | Khối tiền của một đơn: số thực nhận theo hợp đồng, ngày tiền về dự kiến, hạn (ân hạn P-03), quá hạn, mã nguyên nhân và vai trò phụ trách; dùng nội bộ cho `GET /api/v1/orders/{order_id}` (D-06) và lịch tiền về (M5) |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `order_id` | path | Có | Mã đơn trong phạm vi cửa hàng phiên |
| `eval_date` | query | Không | Mặc định 02/12/2026 (P-01) |
| `mode` | query | Không | `standard` (mặc định) hoặc `simulation` |

**Ví dụ trả về (200) – ORD-00047, MCH-018**

```json
{
  "data": {
    "order_id": "ORD-00047",
    "merchant_id": "MCH-018",
    "channel_code": "WEB",
    "method_code": "COD",
    "carrier": "JNT",
    "cod_collected_vnd": 436000,
    "carrier_fee_vnd": 17540,
    "carrier_fee_formula": "436.000 x 1,5% + 11.000",
    "contract_net_vnd": 418460,
    "order_date": "2026-09-02",
    "payout_base_date": "2026-09-03",
    "sla_business_days": 7,
    "expected_payout_date": "2026-09-14",
    "grace_until": "2026-09-15",
    "overdue_from": "2026-09-16",
    "eval_date": "2026-12-02",
    "is_overdue": true,
    "root_cause_code": "COD_NOT_REMITTED",
    "loss_stage": "at_risk",
    "is_exception": true,
    "open_exposure_vnd": 418460,
    "qt": "QT-03",
    "owner_team": "carrier_ops",
    "owner_role": "Kế toán",
    "label": "Quá hạn",
    "appeal_locked": false
  }
}
```

**Ví dụ trả về (200) – ORD-02186, MCH-018**

```json
{
  "data": {
    "order_id": "ORD-02186",
    "merchant_id": "MCH-018",
    "channel_code": "WEB",
    "method_code": "COD",
    "carrier": "GHTK",
    "cod_collected_vnd": 134000,
    "carrier_fee_vnd": 13010,
    "contract_net_vnd": 120990,
    "expected_payout_date": "2026-12-02",
    "grace_until": "2026-12-03",
    "eval_date": "2026-12-02",
    "is_overdue": false,
    "root_cause_code": "IN_TRANSIT",
    "loss_stage": "in_transit",
    "is_exception": false,
    "open_exposure_vnd": 0,
    "qt": "QT-05",
    "label": "Chưa tới hạn, không đòi",
    "appeal_locked": true,
    "recheck_after": "2026-12-03"
  }
}
```

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `eval_date` hoặc `mode` sai (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1 (`details.required = "Q1"`) |
| 404 | `NOT_FOUND` | Đơn không tồn tại hoặc khác cửa hàng phiên (`details.resource = "order"`) |
| 404 | `NOT_FOUND` | Chưa có kết quả đối soát tại ngày đánh giá (`details.resource = "reconciliation_run"`); Cần xác nhận: BA/Backend |

## 6. GET /api/v1/orders/{order_id}

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | GET /api/v1/orders/{order_id} |
| Quyền | Q1; thiếu Q1 trả 403 `PERMISSION_DENIED` (`details.required = "Q1"`) |
| Mô tả | Dữ liệu của SC-3 (D-06): thông tin đơn, khối tiền theo F-02a, mã nguyên nhân, dòng gốc làm bằng chứng; hồ sơ nếu có lấy từ `GET /api/v1/cases/{case_id}` của M3 |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `order_id` | path | Có | Mã đơn trong phạm vi cửa hàng phiên |
| `eval_date` | query | Không | Mặc định 02/12/2026 (P-01) |
| `mode` | query | Không | `standard` (mặc định) hoặc `simulation` |

**Ví dụ trả về (200) – ORD-00047, MCH-018**

```json
{
  "data": {
    "order_id": "ORD-00047",
    "merchant_id": "MCH-018",
    "channel_code": "WEB",
    "method_code": "COD",
    "carrier": "JNT",
    "order_date": "2026-09-02",
    "contract_net_vnd": 418460,
    "expected_payout_date": "2026-09-14",
    "grace_until": "2026-09-15",
    "overdue_from": "2026-09-16",
    "eval_date": "2026-12-02",
    "is_overdue": true,
    "root_cause_code": "COD_NOT_REMITTED",
    "loss_stage": "at_risk",
    "is_exception": true,
    "reconciliation_status": "Quá hạn",
    "case_status": "Đang theo dõi",
    "open_exposure_vnd": 418460,
    "qt": "QT-03",
    "owner_team": "carrier_ops",
    "owner_role": "Kế toán",
    "label": "Quá hạn",
    "appeal_locked": false,
    "source_rows": [
      {"table": "sales_orders", "order_id": "ORD-00047"},
      {"table": "cod_shipments", "order_id": "ORD-00047"},
      {"table": "payments", "order_id": "ORD-00047"}
    ]
  }
}
```

Ghi chú: `source_rows` là danh sách dòng gốc làm bằng chứng theo bảng và khóa đơn; không trả dữ liệu người mua. Hồ sơ của đơn (nếu có) trả qua `GET /api/v1/cases/{case_id}` của M3. Ngày tiền về dự kiến, hạn và ngày quá hạn theo D-01: ORD-00047 có dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `eval_date` hoặc `mode` sai (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1 (`details.required = "Q1"`) |
| 404 | `NOT_FOUND` | Đơn không tồn tại hoặc khác cửa hàng phiên (`details.resource = "order"`) |

## 7. POST /api/v1/orders/{order_id}/hold-confirmation

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | POST /api/v1/orders/{order_id}/hold-confirmation |
| Quyền | Q3; thiếu Q3 trả 403 `PERMISSION_DENIED` (`details.required = "Q3"`) |
| Mô tả | Người có Q3 xác nhận "chờ đến ngày X" với khoản IN_TRANSIT còn trong hạn (D-05, UC-06); không phải cấp duyệt, không cần cấp thứ hai, không mở hồ sơ, không đi qua SC-4; ghi nhật ký tên tài khoản, thời điểm và ngày kiểm lại |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `order_id` | path | Có | Mã đơn IN_TRANSIT còn trong hạn |
| `eval_date` | body, date | Có | Ngày đánh giá đang xem, ví dụ 02/12/2026 |
| `confirm_until` | body, date | Có | Ngày xác nhận chờ đến, ví dụ 03/12/2026 |

**Ví dụ yêu cầu**

```json
{
  "eval_date": "2026-12-02",
  "confirm_until": "2026-12-03"
}
```

**Ví dụ trả về (200)**

```json
{
  "data": {
    "order_id": "ORD-02186",
    "merchant_id": "MCH-018",
    "root_cause_code": "IN_TRANSIT",
    "confirmed_by": "tài khoản theo phiên đăng nhập",
    "confirmed_at": "2026-12-02",
    "confirm_until": "2026-12-03",
    "recheck_after": "2026-12-03",
    "requires_second_approval": false,
    "audit_logged": true,
    "label": "Trong hạn – Chưa tới hạn, không đòi"
  }
}
```

Ghi chú: trường `confirmed_by` và `confirmed_at` lấy từ phiên và đồng hồ Backend; ví dụ ghi ngày để tránh số liệu giờ không có trong nguồn.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `confirm_until` sai định dạng hoặc trước ngày đánh giá (`details.field = "confirm_until"`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q3 (`details.required = "Q3"`) |
| 404 | `NOT_FOUND` | Đơn không tồn tại hoặc khác cửa hàng phiên (`details.resource = "order"`) |
| 409 | `INVALID_STATE` | Gọi trong chế độ mô phỏng (F-12, D-03); thao tác ghi bị vô hiệu |
| 422 | `BUSINESS_RULE_VIOLATION` | Đơn đã quá hạn hoặc không còn là khoản chờ (`details.reason = "NOT_IN_TRANSIT"`) |
| 422 | `BUSINESS_RULE_VIOLATION` | Gọi API tạo hồ sơ khiếu nại với đơn đang khóa khiếu nại (`details.reason = "APPEAL_LOCKED"`) |

## 8. GET /api/v1/reconciliation/cash-variance

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | GET /api/v1/reconciliation/cash-variance |
| Quyền | Q1 |
| Mô tả | Chênh két tiền mặt theo cửa hàng và ngày; nhãn "chưa đối soát"; không mở hồ sơ trong MVP |

**Tham số vào**

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `from`, `to` | date | Không | Khoảng ngày bán; mặc định ngày đánh giá |

**Ví dụ trả về (200)**

```json
{
  "data": {
    "merchant_id": "MCH-018",
    "from": "2026-12-02",
    "to": "2026-12-02",
    "note": "Chỉ hiện chênh két theo ngày, nhãn chưa đối soát; không mở hồ sơ trong MVP",
    "items": [
      {
        "business_date": "2026-12-02",
        "expected_cash_vnd": null,
        "counted_cash_vnd": null,
        "variance_vnd": null,
        "label": "chưa đối soát"
      }
    ]
  }
}
```

Cần xác nhận: số liệu dòng chênh két mẫu từ `cash_drawer_daily.csv` chưa có trong 4 tình huống demo — BA/Ban tổ chức cung cấp trước khi chốt ví dụ.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `from` lớn hơn `to` hoặc sai định dạng (`details.field`) |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1 (`details.required = "Q1"`) |

## 9. Ghi chú chung

- F-25 Tín hiệu gian lận ở P2, không phát triển trong Vòng 2; không có endpoint.
- M2 không có endpoint AI; AI L1 tại M3 chỉ đọc kết quả đã che dữ liệu qua API đọc của M3 (F-07, F-11).
- Mọi API ghi ghi nhật ký kiểm toán, chỉ ghi thêm; AI không có quyền gọi API ghi.
- Mã lỗi dùng bộ mã chung mục 13; `details.reason` giữ mã nghiệp vụ chi tiết; thống nhất với Backend trước khi nộp.

Cần đối chiếu với Backend trước khi nộp.
