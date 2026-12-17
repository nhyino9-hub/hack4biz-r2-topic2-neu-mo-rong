# M5. Tổng quan và báo cáo – 06. Đặc tả API

File đặc tả endpoint module M5 theo quy ước API mục 13 tài liệu quy ước: REST, JSON, tiền là số nguyên VND, ngày ISO 8601 giờ Việt Nam, tiền tố `/api/v1`. Phạm vi cửa hàng lấy từ phiên đăng nhập; không nhận `merchant_id` từ client. Mọi API kiểm quyền (BR-33) và ghi nhật ký (BR-22); M5 không có API ghi nghiệp vụ.

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/dashboard` | Q1; RM chỉ xem khi được phân công và đang bật đồng ý | Tổng quan cửa hàng: 6 chỉ số, bản đồ tiền theo bên giữ, danh sách việc |
| GET | `/api/v1/reports` | Q1 | Báo cáo đối soát theo kỳ: tổng quan, vấn đề còn tồn, việc đã xử lý |
| GET | `/api/v1/cashflow-health` | Q1; RM chỉ xem khi được phân công và đang bật đồng ý | Sức khỏe dòng tiền CS1–CS5, xếp hạng kèm lý do |
| GET | `/api/v1/payout-calendar` | Q1 | Lịch tiền về dự kiến theo ngày hoặc tuần, quá hạn tách riêng |
| POST | `/api/v1/ai/summarize` | Q1 | Gọi AI luồng L2 tóm tắt 3 ý từ chỉ số đã tính (SC-9, SC-10, SC-6) |

## 1. GET /api/v1/dashboard

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/dashboard` |
| Quyền | Q1; RM chỉ xem (P1) trên cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank" |
| Mô tả | Trả 6 chỉ số theo cửa hàng và kênh, bản đồ tiền theo bên giữ, danh sách việc xếp theo QT |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `as_of` | query | ngày ISO 8601 | Không | Ngày đánh giá; mặc định P-01 (02/12/2026) |
| `mode` | query | chuỗi | Không | `standard` hoặc `simulation` (F-12, mốc T3 04/12/2026); mô phỏng không ghi đè chế độ chuẩn |
| `status` | query | chuỗi | Không | Lọc trạng thái hồ sơ |
| `channel` | query | chuỗi | Không | Lọc theo kênh |
| `holder` | query | chuỗi | Không | Lọc theo bên giữ tiền |
| `reason_code` | query | chuỗi | Không | Lọc theo mã nguyên nhân |

**Ví dụ trả về (MCH-018, ngày đánh giá 02/12/2026)**

```json
{
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-02",
  "is_simulation": false,
  "kpi": [
    {"code": "match_rate", "scope": "merchant", "value": null, "unit": "ratio"},
    {"code": "deduction_fee_effective", "scope": "merchant", "value": null, "unit": "vnd"},
    {"code": "cash_velocity", "scope": "merchant", "value": null, "unit": "days"},
    {"code": "unresolved_gap", "scope": "merchant", "value": 418460, "unit": "vnd"},
    {"code": "open_risk", "scope": "merchant", "value": 418460, "unit": "vnd"},
    {"code": "ageing", "scope": "merchant", "value": null, "unit": "days"},
    {"code": "open_risk", "scope": "channel:COD", "value": 418460, "unit": "vnd"}
  ],
  "non_sales_items_included": false,
  "money_map": {
    "holders": [
      {"type": "carrier", "name": "J&T", "in_term_vnd": 0, "overdue_vnd": 418460, "expected_date": "2026-09-14", "due_date": "2026-09-15"},
      {"type": "carrier", "name": "GHTK", "in_term_vnd": 120990, "overdue_vnd": 0, "expected_date": "2026-12-02", "due_date": "2026-12-03"}
    ],
    "total_in_term_vnd": 120990,
    "total_overdue_vnd": 418460,
    "customer_held_vnd": 0,
    "customer_refund_due_vnd": 0,
    "invariant_ok": true
  },
  "tasks": [
    {
      "order_id": "ORD-00047",
      "channel": "COD",
      "holder": "J&T",
      "reason_code": "COD_NOT_REMITTED",
      "amount_vnd": 418460,
      "ageing_bucket": "8-30",
      "status": "Đang theo dõi",
      "owner_role": "Kế toán",
      "label": null
    },
    {
      "order_id": "ORD-02186",
      "channel": "COD",
      "holder": "GHTK",
      "reason_code": "IN_TRANSIT",
      "amount_vnd": 120990,
      "ageing_bucket": "0-7",
      "status": "Chờ",
      "owner_role": "Kế toán",
      "label": "Chờ"
    }
  ]
}
```

Ghi chú: các giá trị `null` là chỉ số chưa có số cụ thể trong nguồn trích; Cần xác nhận: giá trị chỉ số cho từng cửa hàng — nhóm Backend. Quy ước trường tiền của khách (D-12): `customer_held_vnd` là "Tiền của khách đang giữ", tức số cửa hàng đang giữ thừa sau phí, khớp `open_exposure_vnd` âm của ORD-00373 (MCH-011: 922.807đ); `customer_refund_due_vnd` là "Số phải hoàn khách" (MCH-011: 931.000đ, vì phí cổng 8.193đ không được hoàn). Mẫu MCH-018 trong ví dụ có hai trường bằng 0. Trường `expected_date` là ngày tiền về dự kiến, `due_date` là hạn = ngày tiền về dự kiến + ân hạn P-03 (D-01). Nguồn: bảng `payments` của dữ liệu BTC, BRD v1.1 mục 8.4.

**Mã lỗi**

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `as_of` sai định dạng hoặc `mode` không hợp lệ |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 403 | `CROSS_TENANT_DENIED` | RM chưa được phân công cửa hàng |
| 403 | `CONSENT_REQUIRED` | RM mở cửa hàng đã tắt đồng ý mục đích "chia sẻ với VPBank" |
| 404 | `NOT_FOUND` | Cửa hàng từ phiên không tồn tại |
| 422 | `BUSINESS_RULE_VIOLATION` | Tổng bên giữ khác tổng đang về cộng quá hạn |

## 2. GET /api/v1/reports

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/reports` |
| Quyền | Q1 |
| Mô tả | Báo cáo đối soát theo kỳ gồm tổng quan, vấn đề còn tồn, việc đã xử lý; tổng khớp màn tổng quan cùng kỳ (KPI-08) |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `from` | query | ngày ISO 8601 | Có | Ngày đầu kỳ |
| `to` | query | ngày ISO 8601 | Có | Ngày cuối kỳ |
| `as_of` | query | ngày ISO 8601 | Không | Ngày đánh giá; mặc định P-01 |

**Ví dụ trả về (MCH-018, kỳ 01/12/2026 – 02/12/2026)**

```json
{
  "merchant_id": "MCH-018",
  "period": {"from": "2026-12-01", "to": "2026-12-02"},
  "as_of_date": "2026-12-02",
  "summary": {
    "open_risk_vnd": 418460,
    "in_term_vnd": 120990,
    "matches_overview": true
  },
  "open_issues": [
    {"order_id": "ORD-00047", "reason_code": "COD_NOT_REMITTED", "amount_vnd": 418460, "status": "Đang theo dõi"},
    {"order_id": "ORD-02186", "reason_code": "IN_TRANSIT", "amount_vnd": 120990, "status": "Chờ"}
  ],
  "resolved": [
    {"order_id": "ORD-00047", "action": "Gửi yêu cầu đối soát J&T", "status": "Đã gửi", "amount_vnd": 418460}
  ],
  "ai_summary": {"status": "ok", "bullets": ["—", "—", "—"], "data_version": null, "rules_version": null}
}
```

Ghi chú: giá trị `bullets` và phiên bản là chỗ điền sau khi gọi `/api/v1/ai/summarize`. Khoản IN_TRANSIT đã xác nhận "chờ" trong `resolved` ghi hành động "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)" (D-14). Cần xác nhận: quy ước kỳ báo cáo (dải ngày hay tháng lịch) — BA M5 và Backend.

**Mã lỗi**

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu `from`, `to`; ngày sai định dạng hoặc `from` sau `to` |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 422 | `BUSINESS_RULE_VIOLATION` | Tổng báo cáo khác màn tổng quan cùng kỳ |

## 3. GET /api/v1/cashflow-health

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/cashflow-health` |
| Quyền | Q1; RM chỉ xem (P1) khi được phân công và đang bật đồng ý |
| Mô tả | Trả CS1–CS5, xếp hạng Ổn định / Cần theo dõi / Cần xử lý theo P-10 kèm lý do; thiếu dữ liệu ghi "Chưa đủ dữ liệu" |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `as_of` | query | ngày ISO 8601 | Không | Ngày đánh giá; mặc định P-01 |

**Ví dụ trả về (MCH-018; CS2 dùng ví dụ kiểm P-10: phải nhận 100 triệu, thu 96,8 triệu)**

```json
{
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-02",
  "groups": [
    {"code": "CS1", "name": "Quy mô tiền thực nhận đã xác minh", "value": null, "unit": "vnd", "rating": null, "reason": "Chưa đủ dữ liệu"},
    {"code": "CS2", "name": "Tỷ lệ thực thu so với kỳ vọng", "value": 96.8, "unit": "percent", "rating": "Cần theo dõi", "reason": "96,8% dưới ngưỡng 98% của P-10"},
    {"code": "CS3a", "name": "Đơn thu thừa của khách", "value": 0, "unit": "percent", "rating": "Ổn định", "reason": "0% theo ngưỡng P-10"},
    {"code": "CS3b", "name": "Sai lệch khác", "value": null, "unit": "percent", "rating": null, "reason": "Chưa đủ dữ liệu"},
    {"code": "CS4", "name": "Phụ thuộc kênh và COD", "value": null, "unit": "ratio", "rating": null, "reason": "Chưa đủ dữ liệu"},
    {"code": "CS5", "name": "Tiền đang về trong hạn", "value": 120990, "unit": "vnd", "rating": null, "reason": null}
  ],
  "not_credit_score": true,
  "thresholds_ref": "P-10"
}
```

Ghi chú: các giá trị `null` chưa có số cụ thể trong nguồn trích; Cần xác nhận: công thức và giá trị CS1, CS3b, CS4, CS5 — BA M5 và Backend.

**Mã lỗi**

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `as_of` sai định dạng |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 403 | `CROSS_TENANT_DENIED` | RM chưa được phân công cửa hàng |
| 403 | `CONSENT_REQUIRED` | RM mở cửa hàng đã tắt đồng ý mục đích "chia sẻ với VPBank" |
| 404 | `NOT_FOUND` | Cửa hàng từ phiên không tồn tại |

## 4. GET /api/v1/payout-calendar

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | GET |
| Đường dẫn | `/api/v1/payout-calendar` |
| Quyền | Q1 |
| Mô tả | Lịch tiền về dự kiến theo ngày hoặc tuần bằng công thức F-02a; đơn quá hạn tách riêng; đơn đã có dòng tiền không còn là "dự kiến" |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `from` | query | ngày ISO 8601 | Có | Ngày đầu dải |
| `to` | query | ngày ISO 8601 | Có | Ngày cuối dải |
| `group` | query | chuỗi | Không | `day` hoặc `week`; mặc định `day` |

**Ví dụ trả về (MCH-018, dải 01/12/2026 – 07/12/2026, theo ngày)**

```json
{
  "merchant_id": "MCH-018",
  "from": "2026-12-01",
  "to": "2026-12-07",
  "group": "day",
  "expected": [
    {"date": "2026-12-02", "expected_date": "2026-12-02", "due_date": "2026-12-03", "order_id": "ORD-02186", "channel": "COD", "holder": "GHTK", "amount_vnd": 120990, "state": "in_term"}
  ],
  "overdue": [
    {"expected_date": "2026-09-14", "due_date": "2026-09-15", "overdue_since": "2026-09-16", "order_id": "ORD-00047", "channel": "COD", "holder": "J&T", "amount_vnd": 418460, "state": "overdue"}
  ]
}
```

**Mã lỗi**

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu `from`, `to`; ngày sai định dạng; `group` không hợp lệ |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 404 | `NOT_FOUND` | Cửa hàng từ phiên không tồn tại |

## 5. POST /api/v1/ai/summarize

| Thuộc tính | Giá trị |
|---|---|
| Phương thức | POST |
| Đường dẫn | `/api/v1/ai/summarize` |
| Quyền | Q1 |
| Mô tả | Gọi AI luồng L2 tóm tắt 3 ý từ chỉ số đã tính cho SC-9 (báo cáo kỳ), SC-10 (sức khỏe dòng tiền), SC-6 (bản tóm tắt gửi VPBank); backend kiểm lại đầu ra bằng luật |

**Tham số vào (body JSON)**

| Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `type` | chuỗi | Có | `report`, `cashflow_health` hoặc `vpbank_summary` |
| `period_from`, `period_to` | ngày ISO 8601 | Có với `report` | Kỳ báo cáo |
| `as_of` | ngày ISO 8601 | Không | Ngày đánh giá; mặc định P-01 |
| `data_version` | chuỗi | Không | Phiên bản dữ liệu; trùng thì dùng lại kết quả đã lưu |
| `rules_version` | chuỗi | Không | Phiên bản luật; trùng thì dùng lại kết quả đã lưu |

**Ví dụ trả về (MCH-018, type `cashflow_health`)**

```json
{
  "merchant_id": "MCH-018",
  "type": "cashflow_health",
  "as_of_date": "2026-12-02",
  "status": "ok",
  "bullets": [
    "Tỷ lệ thực thu so với kỳ vọng đạt 96,8%, mức Cần theo dõi theo ngưỡng 98%.",
    "Đơn thu thừa của khách ở mức 0%, mức Ổn định.",
    "Còn 120.990đ tiền đang về trong hạn, chưa quá hạn."
  ],
  "evidence": ["P-10", "CS2", "CS3a", "CS5"],
  "data_version": "2026-12-02",
  "rules_version": "v1.1",
  "checked_by_rules": true
}
```

Ghi chú: nội dung 3 ý là ví dụ theo chỉ số đã tính; kết quả thật do AI sinh và luật kiểm lại. Không chấm điểm tín dụng, không đề xuất số tiền vay. Khung AI L2 ghi nhãn "Do AI tóm tắt từ số liệu của luật"; khi AI không phản hồi, khối tóm tắt ghi "AI không phản hồi: số liệu của luật vẫn hiển thị".

**Mã lỗi**

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `type` không hợp lệ; thiếu kỳ với `report`; ngày sai định dạng |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 403 | `CONSENT_REQUIRED` | Gọi `type = vpbank_summary` khi đồng ý mục đích "chia sẻ với VPBank" đang tắt |
| 422 | `BUSINESS_RULE_VIOLATION` | Đầu ra AI chứa số tiền, ngày hoặc mã khác chỉ số của luật; phần tóm tắt bị chặn |
| 503 | `AI_UNAVAILABLE` | AI không phản hồi; màn hình vẫn dùng số liệu của luật |

Cần đối chiếu với Backend trước khi nộp.
