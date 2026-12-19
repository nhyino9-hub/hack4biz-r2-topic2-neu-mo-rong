# M2. Đối soát – 06. API

Tài liệu đặc tả API của module M2 do BA biên soạn, đối chiếu mã nguồn Backend nhánh `develop` và hợp đồng API v0.2 (`backend/CONTRACT.md`) ngày 19/12/2026. Bản một trang: `docs/overview/05_api_mot_trang.md`. Trạng thái endpoint dùng bốn giá trị: Đã có code; Hợp đồng v0.2; Đề xuất v0.3; Lộ trình. Tại 19/12/2026, M2 có 2 endpoint Đã có code, 1 endpoint Hợp đồng v0.2, 4 endpoint Đề xuất v0.3 và 3 endpoint Lộ trình.

## 1. Quy ước chung

| Quy ước | Giá trị |
|---|---|
| Tiền tố | `/api/*`; không dùng tiền tố cũ |
| Danh tính demo | Header `X-Demo-Actor-Id`, `X-Demo-Role`; bắt buộc với API ghi và `GET /api/orders/{order_id}` theo hợp đồng v0.2 mục 14.1; actor và tài nguyên phải cùng cửa hàng |
| Chống ghi trùng | `Idempotency-Key` bắt buộc với `wait-confirmations` và API ghi theo hợp đồng; `expected_version` dùng cho `submit`, `approve`, `reject` (thuộc M4); `wait-confirmations` không có `expected_version` |
| Tiền | Số nguyên VND; `open_exposure_vnd` dương là cửa hàng đang thiếu tiền, âm là đang giữ thừa tiền của khách |
| Thời gian | ISO 8601 `+07:00`; ngày `YYYY-MM-DD` |
| Khung lỗi API ghi | `{"detail": {"code", "message"}}` |
| Khung lỗi API đọc | `{"detail": "..."}` dạng chuỗi, giữ nguyên theo hợp đồng v0.2 mục 14.7 |
| Danh sách | API đọc danh sách trả mảng JSON trần; đối tượng JSON với API chi tiết và API ghi |
| Vai trò | `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5); quyền đọc Q1 có ở cả ba vai trò demo |
| AI | Chỉ tư vấn (`advisory_only`), không tự thực thi; đầu ra lệch số liệu luật thì thay bằng mẫu theo luật, cờ `fallback_used` |
| Trạng thái đề xuất | `PROPOSED` ↔ Phát hiện; `PENDING_APPROVAL` ↔ Chờ duyệt cấp N; `APPROVED` ↔ Đã duyệt; `REJECTED` ↔ từ chối (engine tạo đề xuất mới); `SENT` (v0.3) ↔ Đã gửi; Đang theo dõi, Chờ xác nhận đóng, Đã đóng thuộc Lộ trình |

## 2. Danh sách endpoint

| Mã | Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Quy tắc nghiệp vụ (BR/R) | UC/US/SC |
|---|---|---|---|---|---|---|---|
| API-M2-01 | `GET` | `/api/merchants/{merchant_id}/orders` | Q1 | Danh sách đơn của cửa hàng, gồm ngoại lệ, ưu tiên và trạng thái phê duyệt | Đã có code | BR-03, BR-10, BR-11, BR-14, R-M2-01, R-M2-10, R-M2-12, R-M2-14, R-M2-16 | SC-2 |
| API-M2-02 | `GET` | `/api/orders/{order_id}` | Q1; header demo theo v0.2 | Chi tiết đơn: khối tiền, số tiền ròng, ngày tiền về dự kiến, bằng chứng, đề xuất hiện hành và `next_actions`; gộp dự báo cũ | Đã có code | BR-07, BR-08, BR-11, R-M2-04, R-M2-06 đến R-M2-08, R-M2-10, R-M2-12; CONTRACT 14.2 | SC-3 |
| API-M2-03 | `POST` | `/api/orders/{order_id}/wait-confirmations` | `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` cùng cửa hàng (v0.2); quyết định 19/12 chỉ vai trò duyệt | Xác nhận "chờ" cho đơn `IN_TRANSIT` còn trong hạn | Hợp đồng v0.2 | BR-19, BR-22, R-M2-15; DEV-08 | UC-06, SC-3 |
| API-M2-04 | `POST` | `/api/merchants/{merchant_id}/daily-runs` | `SUBMITTER` (Q2) với `mode = standard`; vai trò có Q1 với `mode = simulation` | Chạy hằng ngày F-28, gộp chạy chuẩn và mô phỏng | Đề xuất v0.3 | BR-10, BR-11, R-M2-16, AL-00 đến AL-04; DEV-09 | F-28, F-12 |
| API-M2-05 | `GET` | `/api/merchants/{merchant_id}/alerts` | Q1 | Danh sách cảnh báo của cửa hàng | Đề xuất v0.3 | BR-10, BR-14, AL-00 đến AL-04; DEV-09 | F-28 |
| API-M2-06 | `PATCH` | `/api/alerts/{alert_id}` | Q1 cho Mới → Đã xem; người phụ trách có Q1 hoặc người có Q2 cho Đã xem → Đã xử lý | Đổi trạng thái cảnh báo | Đề xuất v0.3 | BR-22, BR-33, AL-00 đến AL-04; DEV-09 | F-28 |
| API-M2-07 | `GET` | `/api/merchants/{merchant_id}/daily-report` | Q1 | Bản tin hằng ngày của cửa hàng | Đề xuất v0.3 | BR-10, BR-11, R-M2-12; DEV-09 | F-28 |
| API-M2-08 | `POST` | `/api/merchants/{merchant_id}/wait-confirmations` | `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` (dự kiến) | Xác nhận "chờ" cho nhiều đơn `IN_TRANSIT` | Lộ trình | BR-19, R-M2-15 | UC-06 |
| API-M2-09 | `GET` | `/api/merchants/{merchant_id}/daily-runs` | Q1 | Danh sách lần chạy đối soát theo ngày và chế độ | Lộ trình | BR-10, R-M2-16 | F-28 |
| API-M2-10 | `GET` | `/api/merchants/{merchant_id}/cash-variance` | Q1 | Chênh két tiền mặt theo ngày, nhãn "chưa đối soát" | Lộ trình | BR-04, R-M2-09 | – |

Endpoint dự báo cũ không còn là endpoint riêng: số tiền ròng (`contractual_net_vnd`) và ngày tiền về dự kiến (`expected_payout_date`) nằm trong chi tiết đơn `GET /api/orders/{order_id}`. Hai endpoint chạy đối soát cũ (`evaluate`, `simulate`) gộp vào `POST /api/merchants/{merchant_id}/daily-runs` với tham số `as_of_date` và `mode`.

## 3. Chi tiết endpoint MVP

### 3.1 `GET /api/merchants/{merchant_id}/orders`

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `GET /api/merchants/{merchant_id}/orders` |
| Trạng thái | Đã có code (`develop`, `docs/specs/API_SPEC.md` mục 1.4 nhóm A) |
| Vai trò | Q1 |
| Mô tả | Danh sách đơn của cửa hàng theo mô hình đọc B1; thay cho hai danh sách ngoại lệ và đơn cũ |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Query | – | – | – | Hợp đồng v0.2 và `API_SPEC` không khai báo tham số lọc. Bộ lọc của thiết kế cũ (`eval_date`, `mode`, `reconciliation_status`, `case_status`, `channel_code`, `holder`, `root_cause_code`, `qt`, `page`, `page_size`) chưa có trong hợp đồng, cần đội dev bổ sung |
| Header | – | – | – | API đọc danh sách; hợp đồng v0.2 chưa yêu cầu header demo cho endpoint này |
| Body | – | – | – | Không có |

**Trường phản hồi chính** (`OrderSummary[]`, mảng JSON trần)

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `order_id` | string | Mã đơn, ví dụ `ORD-00047` |
| `channel_code` | string | Kênh bán: `POS`, `WEB`, `SHOPEE`, `TIKTOK`, `LAZADA`, `SFOOD`, `GRAB` |
| `order_time` | string | Thời điểm đặt đơn, ISO 8601 `+07:00` |
| `customer_payable_vnd` | int | Số tiền khách phải trả, VND |
| `root_cause_code` | string | Mã nguyên nhân trong bộ 22 mã, hoặc `IN_TRANSIT`, `NONE` |
| `priority` | string | `P1`, `P2`, `P3`, `NONE` theo thứ hạng tại `CONTRACT.md` mục 9 |
| `open_exposure_vnd` | int | Tiền đang rủi ro; dương là thiếu, âm là giữ thừa; không gồm `IN_TRANSIT` |
| `approval_level` | int | `0`, `1` hoặc `2` |
| `approval_status` | string | `NONE`, `PROPOSED`, `PENDING_APPROVAL`, `APPROVED`, `REJECTED` |

**Quy tắc nghiệp vụ backend phải kiểm**

- Lọc theo `merchant_id` của cửa hàng; không trả dữ liệu cửa hàng khác (R-M2-01).
- Phân loại theo kết quả đối soát ngày chuẩn 2026-12-02 (P-01); không tự tính lại số tiền, ngày ở tầng API (R-M2-10, R-M2-16).
- Sắp xếp theo mức ưu tiên tại `CONTRACT.md` mục 9: `P1` đến `P3`, rồi `NONE`; trong cùng mức xếp theo trị tuyệt đối `open_exposure_vnd` giảm dần, `expected_payout_date` sớm hơn, `root_cause_code` theo thứ tự chữ cái (R-M2-14).
- Không trả dữ liệu người mua (F-11).

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 404 | `NOT_FOUND` | `merchant_id` không tồn tại hoặc khác phạm vi cửa hàng |
| 403 | `ROLE_FORBIDDEN` | Thiếu quyền đọc Q1 khi áp dụng phân quyền vai trò demo |
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` khi bật xác thực demo |

API đọc giữ lỗi `{"detail": "..."}` dạng chuỗi theo hợp đồng v0.2 mục 14.7.

**Ví dụ phản hồi (200) cho `MCH-018`**

```json
[
  {
    "order_id": "ORD-00047",
    "channel_code": "WEB",
    "order_time": "2026-09-02T11:05:28+07:00",
    "customer_payable_vnd": 436000,
    "root_cause_code": "COD_NOT_REMITTED",
    "priority": "P2",
    "open_exposure_vnd": 418460,
    "approval_level": 1,
    "approval_status": "PROPOSED"
  }
]
```

Ghi chú: `ORD-02186` của `MCH-018` có `root_cause_code = IN_TRANSIT`, `priority = NONE`, `open_exposure_vnd = 0`, `approval_level = 0`, `approval_status = NONE`. Các trường SC-2 của thiết kế cũ (`qt`, `holder`, `reconciliation_status`, `case_status`, `expected_payout_date`, `grace_until`, `is_overdue`, `label`) chưa có trong `OrderSummary` của hợp đồng v0.2; cần đội dev bổ sung khi hoàn thiện SC-2 (DEV-02).

### 3.2 `GET /api/orders/{order_id}`

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `GET /api/orders/{order_id}` |
| Trạng thái | Đã có code (`develop`); mở rộng theo hợp đồng v0.2 mục 14.2 |
| Vai trò | Q1; cần header `X-Demo-Actor-Id`, `X-Demo-Role` theo hợp đồng v0.2 mục 14.1 |
| Mô tả | Dữ liệu SC-3: thông tin đơn, khối tiền, mã nguyên nhân, bằng chứng, đề xuất hiện hành và hành động hợp lệ do server tính |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `order_id` | string | Có | Mã đơn trong phạm vi cửa hàng, ví dụ `ORD-00047` |
| Query | – | – | – | Hợp đồng v0.2 không có `eval_date`, `mode`; đọc theo mốc dữ liệu chuẩn 2026-12-02 (P-01) |
| Header | `X-Demo-Actor-Id` | string | Có | Actor trong roster demo |
| Header | `X-Demo-Role` | string | Có | `SUBMITTER`, `APPROVER_L1` hoặc `APPROVER_L2`; phải khớp roster |
| Body | – | – | – | Không có |

**Trường phản hồi chính** (`OrderDetail` mở rộng)

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `order_id`, `merchant_id`, `channel_code`, `order_time` | string | Định danh đơn, cửa hàng, kênh, thời điểm đặt |
| `gmv_vnd`, `seller_basis_vnd`, `customer_payable_vnd` | int | Doanh số, cơ sở người bán, số khách phải trả |
| `fees` | object | `processing_fee_vnd`, `commission_vnd`, `withholding_vnd`, `shipping_merchant_vnd` |
| `contractual_net_vnd` | int hoặc null | Số thực nhận theo hợp đồng; null khi chưa capture hoặc chưa xác định rail thẻ |
| `expected_payout_date` | date hoặc null | Ngày tiền về dự kiến |
| `root_cause_code` | string | Mã nguyên nhân |
| `open_exposure_vnd` | int | Tiền đang rủi ro |
| `approval_level` | int | `0`, `1` hoặc `2` |
| `changes_books` | boolean | Đề xuất có chạm sổ sách không |
| `owner_team` | string | Nhóm việc phụ trách |
| `evidence[]` | array | `source`, `record_id`, `summary`; tùy chọn `amount_vnd`, `mismatch`; không PII |
| `proposal` | object hoặc null | `ProposalView` của đề xuất mở hiện tại: `action_id`, `order_id`, `amount_vnd`, `approval_level`, `changes_books`, `status`, `stale`, `version`, `execution` (luôn `advisory_only`), `submitted_by`, `approvals[]`, `next_actions` |
| `next_actions` | array | Hành động hợp lệ do server tính cho actor đang gọi: `submit`, `approve`, `reject`, `wait_confirmation`, `explain`, `draft` |

**Quy tắc nghiệp vụ backend phải kiểm**

- Actor và đơn phải cùng `merchant_id`; khác cửa hàng trả `404 NOT_FOUND` (R-M2-01, hợp đồng v0.2 mục 14.1).
- `next_actions` do server tính theo `(actor, role, order, proposal)`; client không tự suy diễn (hợp đồng v0.2 mục 14.2).
- Đề xuất do engine tạo là nguồn duy nhất; client không tự tạo đề xuất; mọi giao dịch ghi là `advisory_only` (hợp đồng v0.2 mục 14.4, 14.5).
- Không trả dữ liệu người mua; `evidence[].summary` đã qua `mask_text()` (F-11, BR-03).
- `API_SPEC` ghi trường tùy chọn `active_proposal`; hợp đồng v0.2 dùng `proposal` là nguồn thay thế chính thức.
- Các trường dự báo cũ (`method_code`, `carrier`, `grace_until`, `overdue_from`, `loss_stage`, `qt`, `owner_role`, `reconciliation_status`, `case_status`, `label`, `source_rows`) chưa có trong `OrderDetail` của hợp đồng v0.2; phần tiền ròng và ngày tiền về dự kiến đã có trong chi tiết đơn.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id`, actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | `X-Demo-Role` thiếu, không khớp roster hoặc không đủ quyền |
| 404 | `NOT_FOUND` | Đơn không tồn tại hoặc thuộc cửa hàng khác |

**Ví dụ phản hồi (200) – `ORD-00047`, `MCH-018`**

```json
{
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "channel_code": "WEB",
  "order_time": "2026-09-02T11:05:28+07:00",
  "gmv_vnd": 411000,
  "seller_basis_vnd": 411000,
  "customer_payable_vnd": 436000,
  "fees": {
    "processing_fee_vnd": 17540,
    "commission_vnd": 0,
    "withholding_vnd": 0,
    "shipping_merchant_vnd": 0
  },
  "contractual_net_vnd": 418460,
  "expected_payout_date": "2026-09-14",
  "root_cause_code": "COD_NOT_REMITTED",
  "open_exposure_vnd": 418460,
  "approval_level": 1,
  "changes_books": false,
  "owner_team": "carrier_ops",
  "evidence": [
    {
      "source": "COD",
      "record_id": "SHP-000003",
      "summary": "Vận đơn JNT00000002, hạn nộp 2026-09-14, vẫn pending.",
      "amount_vnd": 418460,
      "mismatch": true
    }
  ],
  "proposal": null,
  "next_actions": ["explain", "draft"]
}
```

### 3.3 `POST /api/orders/{order_id}/wait-confirmations`

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `POST /api/orders/{order_id}/wait-confirmations` |
| Trạng thái | Hợp đồng v0.2 (`backend/CONTRACT.md` mục 14.3), chưa có code trên `develop` |
| Vai trò | Theo v0.2: `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` cùng cửa hàng. Quyết định 19/12/2026: chỉ vai trò duyệt (`APPROVER_L1`, `APPROVER_L2`); yêu cầu dev cập nhật DEV-08 |
| Mô tả | Người có quyền xác nhận "chờ đến ngày X" với khoản `IN_TRANSIT` còn trong hạn; là ghi nhận, không phải cấp duyệt, không mở hồ sơ, không đổi trạng thái đề xuất |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `order_id` | string | Có | Mã đơn `IN_TRANSIT`, ví dụ `ORD-02186` |
| Header | `X-Demo-Actor-Id` | string | Có | Actor trong roster demo |
| Header | `X-Demo-Role` | string | Có | Vai trò của actor, khớp roster |
| Header | `Idempotency-Key` | string | Có | Khóa chống ghi trùng, tối đa 255 ký tự |
| Body | `note` | string | Không | Ghi chú; qua `mask_text()` trước khi lưu, ghi nhật ký và trả về |

Body không có `expected_version` theo hợp đồng v0.2; không nhận `merchant_id`, `eval_date`, `confirm_until` từ client (ngày kiểm lại do server tính từ ngày đánh giá và ân hạn).

**Trường phản hồi chính** (`WaitConfirmationResponse`)

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `order_id` | string | Mã đơn được ghi nhận chờ |
| `note` | string hoặc null | Ghi chú đã che dữ liệu |
| `recorded_by` | object | `actor_id`, `display_name` của người ghi nhận |
| `recorded_at` | string | Thời điểm ghi nhận, ISO 8601 `+07:00` |

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ hợp lệ khi đơn đang `IN_TRANSIT`; đơn khác trả `409 STATE_CONFLICT`.
- Không đổi trạng thái đề xuất; ghi nhận chờ xác nhận cho đơn; ngày kiểm lại sau ngày ân hạn (R-M2-15, ví dụ `ORD-02186` hạn 2026-12-03, kiểm lại sau 2026-12-03).
- `note` qua `mask_text()`; không lưu PII (BR-03, hợp đồng v0.2 mục 14.3).
- Thứ tự kiểm tra: replay idempotency trước, rồi kiểm trạng thái đơn; cùng key và cùng yêu cầu trả lại phản hồi cũ; cùng key khác yêu cầu trả `409 IDEMPOTENCY_CONFLICT` (hợp đồng v0.2 mục 14.6).
- Ghi trạng thái, bản ghi idempotency và nhật ký `WAIT_CONFIRMATION_RECORDED` trong cùng giao dịch; mọi giao dịch ghi là `advisory_only` (hợp đồng v0.2 mục 14.11).

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id`, actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | `X-Demo-Role` thiếu, không khớp roster hoặc không đúng vai trò (theo quyết định 19/12: cả `SUBMITTER`); yêu cầu dev cập nhật DEV-08 |
| 404 | `NOT_FOUND` | Đơn không tồn tại hoặc thuộc cửa hàng khác |
| 409 | `STATE_CONFLICT` | Đơn không ở trạng thái `IN_TRANSIT` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng yêu cầu khác |
| 422 | `VALIDATION_ERROR` | Thiếu `Idempotency-Key`, body sai schema, `note` sai kiểu |

**Ví dụ yêu cầu**

```json
{
  "note": "Đang chờ GHTK xác nhận"
}
```

**Ví dụ phản hồi (200)**

```json
{
  "order_id": "ORD-02186",
  "note": "Đang chờ GHTK xác nhận",
  "recorded_by": {
    "actor_id": "acc_lead_01",
    "display_name": "Kế toán trưởng demo"
  },
  "recorded_at": "2026-12-17T10:05:00+07:00"
}
```

### 3.4 `POST /api/merchants/{merchant_id}/daily-runs`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `POST /api/merchants/{merchant_id}/daily-runs` |
| Trạng thái | Đề xuất v0.3, cần đội dev thêm vào hợp đồng |
| Vai trò | `SUBMITTER` (Q2) với `mode = standard`; vai trò có Q1 với `mode = simulation` (D-03) |
| Mô tả | Chạy đủ luồng F-28 tại ngày đánh giá: kéo dữ liệu, kiểm tra F-01, đối soát F-02a và F-02b, mở hồ sơ và gán người phụ trách M3, AI L1, đánh giá AL-00 đến AL-04, lưu cảnh báo, cập nhật chuông, tạo bản tin. Gộp hai endpoint `evaluate` và `simulate` cũ qua `mode` |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | string | Có | Định danh demo theo hợp đồng v0.2 |
| Header | `Idempotency-Key` | string | Không theo v0.2; đề xuất bắt buộc cho lần chạy | Khóa chống ghi trùng |
| Body | `as_of_date` | date | Không | Ngày đánh giá, mặc định 2026-12-02 theo P-01; mốc T3 là 2026-12-04 |
| Body | `mode` | enum | Không | `standard` (mặc định) hoặc `simulation`; `simulation` lưu riêng, không ghi đè chế độ chuẩn |
| Body | `overwrite_standard` | boolean | Không | Mặc định `false`; `true` bị từ chối |

**Trường phản hồi chính**

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `run_id` | string | Mã lần chạy, ví dụ `RUN-20261204-T3-SIM` |
| `merchant_id`, `as_of_date`, `mode`, `label` | string | Cửa hàng, ngày đánh giá, chế độ và nhãn "Chuẩn"/"Mô phỏng" |
| `status` | string | `completed` hoặc `failed_source` |
| `failed_sources[]` | array | Mã nguồn kéo lỗi, ví dụ `GHTK`; rỗng khi thành công |
| `overwrites_standard` | boolean | Luôn `false` |
| `alerts_created` | object | Số cảnh báo theo mức: `high`, `medium` |
| `alert_ids[]` | array | Mã cảnh báo đã tạo hoặc đã có |
| `bulletin_id` | string | Mã bản tin hằng ngày |
| `previous_result_kept` | boolean | `true` khi lỗi nguồn và giữ kết quả lần chạy trước |
| `buyer_data_masked` | boolean | Luôn `true` |

**Quy tắc nghiệp vụ backend phải kiểm**

- Lỗi một hoặc nhiều nguồn: sinh cảnh báo AL-00, giữ nguyên kết quả đối soát, cảnh báo và bản tin lần chạy trước; không đối soát trên dữ liệu thiếu; trả HTTP 200 kèm `status = "failed_source"` (`08_chay_tu_dong_va_canh_bao.md` mục 4).
- Chạy lại cùng ngày đánh giá, cùng phiên bản dữ liệu: không tạo cảnh báo trùng; trả lại `run_id` và số cảnh báo đã có (R-M2-16, AL-00 đến AL-04).
- Chế độ mô phỏng gắn nhãn "Mô phỏng", lưu riêng, không ghi đè chế độ chuẩn; `overwrite_standard = true` trả `409 STATE_CONFLICT`.
- Cảnh báo chỉ đọc kết quả luật; không tự kết luận thất thoát; khoản `IN_TRANSIT` còn trong hạn không sinh cảnh báo (R-M2-07, R-M2-10, R-M2-12).
- Không trả dữ liệu người mua (F-11, DEV-06).
- Các trường `eval_date`, `label`, `bulletin_id`, `alerts_created` lấy từ `08_chay_tu_dong_va_canh_bao.md`; `eval_date` đổi thành `as_of_date` theo bảng ánh xạ.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id`, actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | Thiếu Q2 với `mode = standard`; thiếu Q1 với `mode = simulation` |
| 404 | `NOT_FOUND` | `merchant_id` không tồn tại hoặc khác phạm vi cửa hàng |
| 409 | `STATE_CONFLICT` | `overwrite_standard = true` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng yêu cầu khác |
| 422 | `VALIDATION_ERROR` | `as_of_date` sai định dạng, `mode` ngoài enum, body sai schema |

**Ví dụ yêu cầu**

```json
{
  "as_of_date": "2026-12-04",
  "mode": "simulation",
  "overwrite_standard": false
}
```

**Ví dụ phản hồi (200)**

```json
{
  "run_id": "RUN-20261204-T3-SIM",
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-04",
  "mode": "simulation",
  "label": "Mô phỏng",
  "status": "completed",
  "failed_sources": [],
  "overwrites_standard": false,
  "alerts_created": {"high": 0, "medium": 1},
  "alert_ids": ["ALT-20261204-MCH018-001"],
  "bulletin_id": "BUL-20261204-MCH018-SIM",
  "buyer_data_masked": true
}
```

### 3.5 `GET /api/merchants/{merchant_id}/alerts`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `GET /api/merchants/{merchant_id}/alerts` |
| Trạng thái | Đề xuất v0.3, cần đội dev thêm vào hợp đồng |
| Vai trò | Q1 |
| Mô tả | Danh sách cảnh báo của cửa hàng; thứ tự mức Cao trước, rồi ngày đánh giá mới nhất, rồi mã đơn |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Query | `status` | enum | Không | `new` (Mới), `seen` (Đã xem), `resolved` (Đã xử lý) |
| Query | `severity` | enum | Không | `high` (Cao), `medium` (Trung bình) |
| Query | `rule_code` | enum | Không | `AL-00` đến `AL-04` |
| Query | `as_of_date` | date | Không | Lọc theo ngày đánh giá |
| Query | `mode` | enum | Không | `standard` (mặc định) hoặc `simulation` |
| Query | `page`, `page_size` | int | Không | Phân trang |
| Body | – | – | – | Không có |

**Trường phản hồi chính**

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `merchant_id` | string | Mã cửa hàng |
| `as_of_date` | date | Ngày đánh giá đang xem |
| `mode`, `label` | string | `standard`/`simulation` và nhãn "Chuẩn"/"Mô phỏng" |
| `unseen_count` | int | Số cảnh báo chưa xem |
| `items[]` | array | `alert_id`, `merchant_id`, `rule_code`, `case_id`, `order_id`, `severity`, `as_of_date`, `message`, `status`, `assignee_account_id`, `created_at`; kèm `mode` và `label` để tách cảnh báo mô phỏng |

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ trả cảnh báo của cửa hàng `merchant_id`; khác cửa hàng trả `404 NOT_FOUND` (R-M2-01, F-11).
- Cảnh báo mô phỏng chỉ đọc; tách khỏi chế độ chuẩn bằng `mode` (R-M2-16).
- `message` đã che dữ liệu người mua; không trả tên, số điện thoại, địa chỉ, số tài khoản của người mua (F-11).
- Bộ lọc sai hoặc ngoài danh mục trả `422 VALIDATION_ERROR`; không tự tính lại số tiền, ngày (AL-00 đến AL-04).
- Bỏ lớp bọc `data` của bản đặc tả cũ để trả JSON trực tiếp theo quy ước hợp đồng v0.2.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu Q1 |
| 404 | `NOT_FOUND` | `merchant_id` không tồn tại hoặc khác phạm vi cửa hàng |
| 422 | `VALIDATION_ERROR` | `status`, `severity`, `rule_code`, `mode` ngoài danh mục hoặc `as_of_date` sai định dạng |

**Ví dụ phản hồi (200) cho `MCH-018`, ngày đánh giá 2026-12-04, chế độ mô phỏng**

```json
{
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-04",
  "mode": "simulation",
  "label": "Mô phỏng",
  "unseen_count": 1,
  "items": [
    {
      "alert_id": "ALT-20261204-MCH018-001",
      "merchant_id": "MCH-018",
      "rule_code": "AL-02",
      "case_id": "CASE-000128",
      "order_id": "ORD-02186",
      "severity": "medium",
      "as_of_date": "2026-12-04",
      "message": "Đơn ORD-02186 (GHTK) quá hạn từ 04/12/2026, chậm về 120.990đ; ngày dự kiến 02/12/2026, hạn 03/12/2026.",
      "status": "new",
      "assignee_account_id": "acc_lead_01",
      "created_at": "2026-12-04T06:00:00+07:00"
    }
  ]
}
```

### 3.6 `PATCH /api/alerts/{alert_id}`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `PATCH /api/alerts/{alert_id}` |
| Trạng thái | Đề xuất v0.3, cần đội dev thêm vào hợp đồng |
| Vai trò | Q1 cho Mới → Đã xem; người phụ trách (`assignee_account_id`) có Q1 hoặc người có Q2 cho Đã xem → Đã xử lý |
| Mô tả | Đổi trạng thái cảnh báo; ghi nhật ký kiểm toán; cảnh báo mô phỏng chỉ đọc; cảnh báo cửa hàng khác trả `404 NOT_FOUND` |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `alert_id` | string | Có | Mã cảnh báo trong phạm vi cửa hàng, ví dụ `ALT-20261204-MCH018-001` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | string | Có (đề xuất) | Định danh actor để kiểm quyền và ghi nhật ký |
| Body | `status` | enum | Có | `seen` (Đã xem) hoặc `resolved` (Đã xử lý) |

**Trường phản hồi chính**

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `alert_id`, `merchant_id` | string | Mã cảnh báo và cửa hàng |
| `status` | string | Trạng thái sau cập nhật |
| `updated_by` | string | `actor_id` người cập nhật |
| `updated_at` | string | Thời điểm cập nhật, ISO 8601 `+07:00` |
| `audit_logged` | boolean | Luôn `true` |

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ cảnh báo của cửa hàng actor; cảnh báo cửa hàng khác trả `404 NOT_FOUND` (R-M2-01).
- Chuyển trạng thái hợp lệ: Mới → Đã xem → Đã xử lý; chuyển khác trả `409 STATE_CONFLICT` (mã cũ `INVALID_TRANSITION`).
- Cảnh báo mô phỏng hoặc thao tác ghi trong chế độ mô phỏng trả `409 STATE_CONFLICT` (mã cũ `STATE_CONFLICT`).
- "Đã xử lý" chỉ là đánh dấu đọc, không đóng hồ sơ; hồ sơ chỉ đóng theo M3, M4.
- Ghi nhật ký kiểm toán tài khoản, thời điểm, trạng thái trước và sau (BR-22).
- Hợp đồng v0.2 mục 14.12 chỉ mở CORS `GET`, `POST`, `PUT`; cần đội dev bổ sung `PATCH` khi hiện thực.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu quyền; không phải người phụ trách khi chuyển "Đã xử lý" và không có Q2 |
| 404 | `NOT_FOUND` | Cảnh báo không tồn tại hoặc khác cửa hàng |
| 409 | `STATE_CONFLICT` | Chuyển trạng thái không hợp lệ hoặc cảnh báo mô phỏng |
| 422 | `VALIDATION_ERROR` | `status` ngoài enum hoặc body sai schema |

**Ví dụ yêu cầu**

```json
{
  "status": "seen"
}
```

**Ví dụ phản hồi (200)**

```json
{
  "alert_id": "ALT-20261204-MCH018-001",
  "merchant_id": "MCH-018",
  "status": "seen",
  "updated_by": "acc_lead_01",
  "updated_at": "2026-12-04T08:15:00+07:00",
  "audit_logged": true
}
```

### 3.7 `GET /api/merchants/{merchant_id}/daily-report`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `GET /api/merchants/{merchant_id}/daily-report` |
| Trạng thái | Đề xuất v0.3, cần đội dev thêm vào hợp đồng |
| Vai trò | Q1 |
| Mô tả | Bản tin hằng ngày của cửa hàng tại ngày đánh giá; mỗi bản tin chỉ một cửa hàng, một ngày, một chế độ; không trả dữ liệu người mua |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Query | `as_of_date` | date | Không | Ngày đánh giá; mặc định 2026-12-02 theo P-01 |
| Query | `mode` | enum | Không | `standard` (mặc định) hoặc `simulation` |
| Body | – | – | – | Không có |

**Trường phản hồi chính**

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `bulletin_id` | string | Mã bản tin, ví dụ `BUL-20261202-MCH018` |
| `merchant_id`, `as_of_date`, `mode`, `label` | string | Cửa hàng, ngày đánh giá, chế độ và nhãn |
| `new_exceptions_count` | int | Số ngoại lệ mới so với lần chạy trước cùng chế độ |
| `alerts_by_severity` | object | Số cảnh báo theo mức: `high`, `medium` |
| `top_actions[]` | array | Tối đa 3 việc ưu tiên: `rank`, `order_id`, `case_id`, `root_cause_code`, `label`, `amount_vnd`, `holder` |
| `in_time_items[]` | array | Khoản `IN_TRANSIT` còn trong hạn: `order_id`, `holder`, `expected_payout_date`, `grace_until`, `label`, `alert` (luôn null) |
| `total_at_risk_vnd` | int | Tổng `open_exposure_vnd` dương; không gồm `IN_TRANSIT` |
| `excludes_in_transit` | boolean | Luôn `true` |
| `ai_summary` | object | `label`, `text`, `grounded`; bản tóm tắt AI L2, số liệu đã được luật kiểm lại |
| `ai_unavailable_note` | string | Thông báo "AI không phản hồi: số liệu của luật vẫn hiển thị" khi cần |
| `buyer_data_masked` | boolean | Luôn `true` |

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ bản tin của cửa hàng `merchant_id`; khác cửa hàng trả `404 NOT_FOUND`; chưa có bản tin tại ngày đánh giá trả `404 NOT_FOUND` (R-M2-01).
- `top_actions` xếp theo QT-01 đến QT-05, rồi hạn chót, tuổi nợ, số tiền, mã đơn; tối đa 3 phần tử (R-M2-14).
- `total_at_risk_vnd` không gồm `IN_TRANSIT`; khoản `IN_TRANSIT` còn trong hạn hiển thị "Đang về – trong hạn", không có cảnh báo (R-M2-07, R-M2-12).
- Đầu ra AI L2 lệch số liệu luật thì thay bằng mẫu theo luật, `grounded` phản ánh kết quả kiểm; AI không phản hồi thì bản tin vẫn hiện số liệu luật kèm `ai_unavailable_note` (F-07, DEV-04).
- Không chứa tên, số điện thoại, địa chỉ, số tài khoản của người mua (F-11, DEV-06).
- Bỏ lớp bọc `data` của bản đặc tả cũ để trả JSON trực tiếp theo quy ước hợp đồng v0.2.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu Q1 |
| 404 | `NOT_FOUND` | Cửa hàng không tồn tại, khác phạm vi hoặc chưa có bản tin tại ngày đánh giá |
| 422 | `VALIDATION_ERROR` | `as_of_date` sai định dạng hoặc `mode` ngoài enum |

**Ví dụ phản hồi (200) cho `MCH-018`, ngày đánh giá 2026-12-02, chế độ chuẩn**

```json
{
  "bulletin_id": "BUL-20261202-MCH018",
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-02",
  "mode": "standard",
  "label": "Chuẩn",
  "new_exceptions_count": 1,
  "alerts_by_severity": {"high": 0, "medium": 0},
  "top_actions": [
    {
      "rank": 1,
      "order_id": "ORD-00047",
      "case_id": "CASE-000101",
      "root_cause_code": "COD_NOT_REMITTED",
      "label": "Quá hạn",
      "amount_vnd": 418460,
      "holder": "JNT"
    }
  ],
  "in_time_items": [
    {
      "order_id": "ORD-02186",
      "holder": "GHTK",
      "expected_payout_date": "2026-12-02",
      "grace_until": "2026-12-03",
      "label": "Đang về – trong hạn",
      "alert": null
    }
  ],
  "total_at_risk_vnd": 418460,
  "excludes_in_transit": true,
  "ai_summary": {
    "label": "Do AI tóm tắt từ số liệu của luật",
    "text": "Bản tóm tắt theo số liệu của luật; luật đã kiểm lại số tiền, ngày và mã.",
    "grounded": true
  },
  "buyer_data_masked": true
}
```

## 4. Endpoint lộ trình

| Đường dẫn mới | Mục đích | Quy tắc nghiệp vụ giữ từ thiết kế cũ | Lý do chưa có trong MVP |
|---|---|---|---|
| `POST /api/merchants/{merchant_id}/wait-confirmations` | Xác nhận "chờ" cho nhiều đơn `IN_TRANSIT` cùng lúc | Chỉ đơn còn trong hạn; một người có quyền xác nhận, không phải cấp duyệt, không mở hồ sơ; ghi nhật ký tài khoản, thời điểm, ngày kiểm lại (R-M2-15, BR-19) | MVP chỉ làm xác nhận cho một đơn theo hợp đồng v0.2 |
| `GET /api/merchants/{merchant_id}/daily-runs` | Danh sách lần chạy đối soát theo cửa hàng, ngày đánh giá và chế độ | Lần chạy lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; chạy lại không tạo cảnh báo trùng; nhãn "Chuẩn"/"Mô phỏng" (BR-10, R-M2-16) | Mới có một lần chạy theo ngày; lịch sử lần chạy chưa có trong MVP |
| `GET /api/merchants/{merchant_id}/cash-variance` | Chênh két tiền mặt theo cửa hàng và ngày; nhãn "chưa đối soát" | So `cash_drawer_daily` với tổng thanh toán `CASH` cùng cửa hàng, cùng ngày; `variance_vnd` âm là thiếu quỹ; không mở hồ sơ trong MVP (R-M2-09, BR-04) | Chưa có số liệu chênh két trong bốn tình huống demo; hiển thị ngoài phạm vi MVP |

## 5. Luật nghiệp vụ theo quyết định 19/12/2026

Chỉ nêu các luật liên quan module M2.

| Luật | Áp dụng cho M2 | Chỗ hợp đồng v0.2 còn khác và yêu cầu dev |
|---|---|---|
| Đề xuất do engine tạo và qua kiểm lại thì vào thẳng chờ duyệt; `submit` chỉ dùng khi người có Q2 sửa nháp | Đề xuất của ngoại lệ do engine tạo từ kết quả đối soát; `GET /api/orders/{order_id}` trả `proposal` và `next_actions` do server tính; M2 không tự tạo đề xuất | v0.2 vẫn bắt buộc `submit` để chuyển `PROPOSED` → `PENDING_APPROVAL` (mục 14.5); yêu cầu dev cập nhật theo DEV-02 (bảng hành động) |
| Hồ sơ ≤ 1.000.000đ không đổi sổ: một `APPROVER_L1` duyệt; hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback: 2 cấp, hai người khác nhau; người đã sửa nháp không duyệt cấp cuối | `approval_level`, `approval_status` trong `OrderSummary`/`OrderDetail` theo số tiền và `changes_books`; `open_exposure_vnd` âm là khoản phải hoàn (QT-01) | v0.2 đã có ngưỡng 1.000.000đ, `changes_books = true`, cấm submitter duyệt và cấp 2 cần hai `actor_id` khác nhau; chưa có luật người sửa nháp không duyệt cấp cuối và luồng duyệt một người sau kiểm lại; yêu cầu dev cập nhật DEV-01 |
| AI tự chạy khi mở chi tiết đơn; đầu ra AI lệch số liệu luật thì thay bằng mẫu theo luật (`fallback_used`) | `GET /api/orders/{order_id}` là điểm mở chi tiết đơn; bản tin dùng `ai_summary.grounded` và `ai_unavailable_note` | v0.2 gọi `POST /api/orders/{order_id}/explain` và `POST /api/orders/{order_id}/draft` thủ công; response camelCase mục 14.9 chưa có `fallback_used`; yêu cầu dev cập nhật DEV-04 |
| Xác nhận "chờ" chỉ vai trò duyệt | `POST /api/orders/{order_id}/wait-confirmations` chỉ cho `APPROVER_L1`, `APPROVER_L2` (Q3) | v0.2 cho cả `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` (mục 14.3); yêu cầu dev cập nhật DEV-08 |
| Cảnh báo và bản tin F-28 theo ngày đánh giá | `POST /api/merchants/{merchant_id}/daily-runs`, `GET /api/merchants/{merchant_id}/alerts`, `PATCH /api/alerts/{alert_id}`, `GET /api/merchants/{merchant_id}/daily-report` | Chưa có trong hợp đồng v0.2; đề xuất v0.3, cần đội dev thêm vào hợp đồng (DEV-09); CORS mục 14.12 chưa mở `PATCH` |
| Che dữ liệu người mua và kiểm ngày đánh giá | Cảnh báo, bản tin, chi tiết đơn không chứa PII; `as_of_date` kiểm định dạng ngày ISO | Hợp đồng v0.2 đã có nguyên tắc không PII; yêu cầu dev kiểm ở cảnh báo và bản tin theo DEV-06; thống nhất kiểm ngày `as_of_date` theo DEV-05 |
| Gửi đề xuất sau khi duyệt | M2 không có endpoint gửi; việc gửi thuộc M4 với trạng thái `SENT` | v0.2 chưa có `POST /api/proposals/{action_id}/send` và trạng thái `SENT`; đề xuất v0.3, cần dev cập nhật DEV-03 |

## 6. Ánh xạ mã lỗi

| Mã đặc tả cũ | Mã triển khai |
|---|---|
| `UNAUTHENTICATED` (401) | `ACTOR_REQUIRED` (401) |
| `PERMISSION_DENIED` (403) | `ROLE_FORBIDDEN` (403) |
| `CROSS_TENANT_DENIED` (403) | `NOT_FOUND` (404) |
| `INVALID_STATE` (409) | `STATE_CONFLICT` (409) |
| `VALIDATION_ERROR` (400) | `VALIDATION_ERROR` (422) |
| `BUSINESS_RULE_VIOLATION` (422: `NOT_IN_TRANSIT`, `INVALID_TRANSITION`, `OVERWRITE_STANDARD_FORBIDDEN`, `APPEAL_LOCKED`) | `STATE_CONFLICT` (409) |
| `BUSINESS_RULE_VIOLATION` (422: đầu ra AI lệch số liệu luật) | Không trả lỗi; thay bằng mẫu theo luật, cờ `fallback_used` |
| `NOT_FOUND` (404) | `NOT_FOUND` (404) |
| – (mới theo hợp đồng v0.2) | `IDEMPOTENCY_CONFLICT` (409) |

## Lịch sử thay đổi

| Ngày | Nội dung |
|---|---|
| 19/12/2026 | Viết lại theo mã nguồn Backend và hợp đồng v0.2; đổi đường dẫn cũ theo bảng ánh xạ; thêm trạng thái triển khai |
