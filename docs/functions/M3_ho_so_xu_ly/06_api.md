# M3. Hồ sơ xử lý – 06. API

Tài liệu đặc tả API của module Hồ sơ xử lý do BA biên soạn, đối chiếu mã nguồn Backend nhánh `develop` và hợp đồng API v0.2 (`backend/CONTRACT.md`) ngày 19/12/2026. Bản một trang: `docs/overview/05_api_mot_trang.md`. Trạng thái endpoint: **Đã có code**; **Hợp đồng v0.2**; **Đề xuất v0.3**; **Lộ trình**.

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
| AI | Chỉ tư vấn (`advisory_only`), không duyệt, không gửi, không ghi sổ; không nhận dữ liệu cá nhân người mua |

## 2. Danh sách endpoint

| Mã | Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Quy tắc nghiệp vụ (BR/R) | UC/US/SC |
|---|---|---|---|---|---|---|---|
| API-M3-01 | GET | `/api/orders/{order_id}` | Mọi actor cùng cửa hàng (Q1) | Chi tiết hồ sơ SC-3: đơn, khối tiền, nguyên nhân, bằng chứng, đề xuất hiện hành `action_id`, `next_actions` | Đã có code (v0.2 bổ sung `proposal`, `next_actions`) | BR-05, BR-15, BR-16; R-M3-01–R-M3-06, R-M3-15 | SC-3; US-06, US-09 |
| API-M3-02 | POST | `/api/orders/{order_id}/explain` | Mọi actor cùng cửa hàng (Q1) | Gọi AI luồng L1 giải thích nguyên nhân; AI service nội bộ `POST /v1/explain` | Hợp đồng v0.2 (AI service đã có code) | BR-17, BR-18; R-M3-10, R-M3-19 | SC-3; US-06 |
| API-M3-03 | POST | `/api/orders/{order_id}/draft` | Mọi actor cùng cửa hàng (Q1/Q2) | Gọi AI luồng L1 soạn nháp khiếu nại, hoàn tiền hoặc chỉnh sổ; AI service nội bộ `POST /v1/draft` | Hợp đồng v0.2 (AI service đã có code) | BR-17, BR-18; R-M3-10, R-M3-19 | SC-3; US-06 |
| API-M3-04 | PUT | `/api/proposals/{action_id}/draft` | `SUBMITTER` (Q2) | Sửa nháp đề xuất tùy chọn trước khi duyệt; mỗi lần sửa qua kiểm lại của luật | Lộ trình | BR-17; R-M3-11, R-M3-20 | SC-3; US-06, US-09 |
| API-M3-05 | POST | `/api/proposals/{action_id}/carrier-response` | `SUBMITTER` (Q2) | Ghi nhận "Hãng đã phản hồi": ngày, nội dung; không đổi trạng thái, không đổi số theo dõi | Lộ trình | BR-16; R-M3-07 | SC-3; US-09 |
| API-M3-06 | POST | `/api/proposals/{action_id}/close` | Người có Q4 (Quản lý, Chủ cửa hàng) | Xác nhận đóng hồ sơ tại "Chờ xác nhận đóng" khi đủ chứng từ C4 | Lộ trình | BR-16; R-M3-08, R-M3-09 | SC-3; US-09 |
| API-M3-07 | GET | `/api/proposals/{action_id}/documents` | Mọi actor cùng cửa hàng (Q1) | Danh sách chứng từ bắt buộc theo C4, trạng thái đã có hoặc thiếu, chứng từ còn thiếu | Lộ trình | BR-16; R-M3-08, R-M3-09 | SC-3; US-09 |

Ghi chú: duyệt, từ chối và gửi thuộc module M4 (`/api/proposals/{action_id}/approve|reject|send`). Xác nhận "chờ" với khoản `IN_TRANSIT` thuộc module M2: `POST /api/orders/{order_id}/wait-confirmations` (Hợp đồng v0.2); thao tác trên SC-3, không mở hồ sơ, không thuộc danh sách endpoint M3.

## 3. Chi tiết endpoint MVP

### 3.1 API-M3-01 `GET /api/orders/{order_id}` — Đã có code

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `order_id` | chuỗi | Có | Mã đơn, ví dụ `ORD-00047` |
| Header | `X-Demo-Actor-Id` | chuỗi | Có | Actor trong roster demo, cùng cửa hàng với đơn |
| Header | `X-Demo-Role` | chuỗi | Có | `SUBMITTER`, `APPROVER_L1` hoặc `APPROVER_L2` |

**Trường phản hồi chính**

| Trường | Kiểu | Mô tả |
|---|---|---|
| `order_id`, `merchant_id`, `channel_code` | chuỗi | Mã đơn, cửa hàng, kênh |
| `order_time` | chuỗi ISO 8601 | Thời điểm đặt đơn |
| `gmv_vnd`, `seller_basis_vnd`, `customer_payable_vnd` | số nguyên VND | Giá trị đơn, cơ sở người bán, khách phải trả |
| `fees` | đối tượng | `processing_fee_vnd`, `commission_vnd`, `withholding_vnd`, `shipping_merchant_vnd` |
| `contractual_net_vnd` | số nguyên VND hoặc `null` | Số thực nhận theo hợp đồng; rỗng khi chưa chứng minh capture hoặc chưa nhận diện rail thẻ |
| `expected_payout_date` | ngày `YYYY-MM-DD` hoặc `null` | Ngày tiền về dự kiến |
| `root_cause_code` | chuỗi | Mã nguyên nhân, ví dụ `COD_NOT_REMITTED` |
| `open_exposure_vnd` | số nguyên VND | Chênh lệch còn mở; dương là còn thiếu, âm là giữ thừa của khách |
| `approval_level` | số nguyên `0`, `1`, `2` | Số cấp phê duyệt do engine/server suy ra |
| `changes_books` | đúng/sai | Hành động có thay đổi sổ sách |
| `owner_team` | chuỗi | Nhóm việc, ví dụ `carrier_ops` |
| `evidence` | mảng | `source`, `record_id`, `summary`, `amount_vnd` (tùy chọn), `mismatch` (tùy chọn); `summary` đã che dữ liệu cá nhân |
| `proposal` | đối tượng hoặc `null` | `ProposalView` của đề xuất mở hiện tại; bổ sung theo hợp đồng v0.2 mục 14.2 |
| `next_actions` | mảng chuỗi | Hành động hợp lệ do server tính cho actor: `submit`, `approve`, `reject`, `wait_confirmation`, `explain`, `draft` |

**Quy tắc nghiệp vụ backend phải kiểm**

- Kiểm actor cùng `merchant_id` với đơn; khác cửa hàng trả `404 NOT_FOUND`.
- Trả số liệu theo bộ luật và ngày đánh giá P-01 (02/12/2026); `open_exposure_vnd` và `approval_level` lấy từ kết quả engine, không nhận từ client.
- `next_actions` do server tính theo `(actor, role, order, proposal)`; client không tự suy diễn.
- `execution` trong `proposal` luôn là `advisory_only`; duyệt không kích hoạt thực thi tự động.
- `evidence[].summary` và mọi chuỗi trả về không chứa tên, số điện thoại, số tài khoản người mua.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | Thiếu `X-Demo-Role` hoặc vai trò không khớp roster |
| 404 | `NOT_FOUND` | Không có đơn hoặc đơn thuộc cửa hàng khác |

**Ví dụ phản hồi — ORD-00047 / MCH-018**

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
      "source": "OMS",
      "record_id": "ORD-00047",
      "summary": "Đơn WEB đặt ngày lễ 2026-09-02, giao ngày 2026-09-03; khách phải trả 436.000 ₫ (hàng 411.000 ₫, phí giao 25.000 ₫)."
    },
    {
      "source": "COD",
      "record_id": "SHP-000003",
      "summary": "Vận đơn JNT00000002, phí hãng 17.540 ₫, hạn nộp 2026-09-14, vẫn pending.",
      "amount_vnd": 418460,
      "mismatch": true
    }
  ],
  "proposal": {
    "action_id": "ACT-00047-01",
    "order_id": "ORD-00047",
    "amount_vnd": 418460,
    "approval_level": 1,
    "changes_books": false,
    "status": "PENDING_APPROVAL",
    "stale": false,
    "version": 1,
    "execution": "advisory_only",
    "submitted_by": {
      "actor_id": "acc_staff_01",
      "display_name": "Kế toán viên demo"
    },
    "approvals": [],
    "next_actions": ["approve", "reject", "explain", "draft"]
  },
  "next_actions": ["approve", "reject", "explain", "draft"]
}
```

Ghi chú: số 300.000đ theo sao kê và còn thiếu 118.460đ thuộc kịch bản kiểm thử của thiết kế cũ; code hiện trả `open_exposure_vnd` = 418.460đ cho ORD-00047. `proposal` và `next_actions` là phần mở rộng hợp đồng v0.2; phần đã có code là các trường `OrderDetail` mục 12 của `backend/CONTRACT.md` v0.2.

### 3.2 API-M3-02 `POST /api/orders/{order_id}/explain` — Hợp đồng v0.2

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `order_id` | chuỗi | Có | Mã đơn, ví dụ `ORD-00047` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Danh tính và vai trò demo |
| Body | `{}` | đối tượng | Có | Body rỗng theo hợp đồng v0.2 |

**Trường phản hồi chính**

| Trường | Kiểu | Mô tả |
|---|---|---|
| `orderId` | chuỗi | Mã đơn |
| `whatHappened` | chuỗi | Diễn giải điều đã xảy ra |
| `why` | chuỗi | Nguyên nhân theo luật và bằng chứng |
| `nextStep` | chuỗi | Bước đề xuất tiếp theo |
| `advisoryOnly` | đúng/sai | Luôn `true` |
| `disclaimer` | chuỗi | Miễn trừ tư vấn |
| `generatedAt` | chuỗi ISO 8601 | Thời điểm sinh kết quả, do Backend sinh |

**Quy tắc nghiệp vụ backend phải kiểm**

- Kiểm actor cùng cửa hàng với đơn; kiểm consent `ai_explanation = true` trước khi gọi AI và kiểm lại sau khi AI trả về.
- Đơn `IN_TRANSIT` vẫn được giải thích; payload gửi AI chỉ gồm whitelist trường đã che, không có dữ liệu cá nhân.
- Kết quả thành công lưu vào `ai_analyses`; nếu consent bị thu hồi giữa lúc gọi thì hủy kết quả, không lưu và trả `403 CONSENT_REVOKED`.
- AI là bên soạn, không duyệt, không gửi; kết quả luôn kèm `advisoryOnly = true` và `disclaimer`.
- Đầu ra AI lệch số liệu luật thì thay bằng mẫu theo luật, cờ `fallback_used` (DEV-05, DEV-06); hợp đồng v0.2 chưa trả cờ này trong response camelCase.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu hoặc sai `X-Demo-Role` so với roster |
| 403 | `CONSENT_REQUIRED` | `ai_explanation = false` hoặc không đọc được consent (fail-closed) |
| 403 | `CONSENT_REVOKED` | Consent bị thu hồi trước hoặc trong lúc gọi AI |
| 404 | `NOT_FOUND` | Không có đơn hoặc đơn thuộc cửa hàng khác |
| 503 | `AI_UNAVAILABLE` | AI timeout, lỗi mạng, 5xx hoặc response AI không hợp lệ |

**Ví dụ phản hồi — ORD-00047 / MCH-018**

```json
{
  "orderId": "ORD-00047",
  "whatHappened": "Đơn ORD-00047 (kênh WEB) đang thiếu 418.460 ₫ chưa về so với số thực nhận theo hợp đồng 418.460 ₫ (khách trả 436.000 ₫, trừ phí hãng JNT 17.540 ₫).",
  "why": "Nguyên nhân đối soát là COD_NOT_REMITTED: JNT đã thu hộ COD 436.000 ₫ (PAY-000045), vận đơn SHP-000003 có hạn nộp 2026-09-14 (qua ân hạn 1 ngày làm việc) nhưng trạng thái vẫn pending và sổ công nợ JNL-00047 chưa ghi nhận tiền về.",
  "nextStep": "Soạn bản nháp khiếu nại đòi 418.460 ₫ gửi hãng vận chuyển JNT (đội phụ trách: carrier_ops), đính kèm chứng từ PAY-000045, SHP-000003, JNL-00047 và trình duyệt cấp 1 (giá trị ≤ 1.000.000 ₫ và không sửa sổ).",
  "advisoryOnly": true,
  "disclaimer": "Nội dung AI chỉ mang tính đề xuất tham khảo — cần con người kiểm tra và phê duyệt trước khi thực hiện.",
  "generatedAt": "2026-12-02T09:15:00+07:00"
}
```

### 3.3 API-M3-03 `POST /api/orders/{order_id}/draft` — Hợp đồng v0.2

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `order_id` | chuỗi | Có | Mã đơn |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | chuỗi | Có | Danh tính và vai trò demo |
| Body | `draft_type` | chuỗi | Không | `claim` (khiếu nại), `refund` (hoàn tiền), `journal` (chỉnh sổ); mặc định `claim` |

**Trường phản hồi chính**

| Trường | Kiểu | Mô tả |
|---|---|---|
| `orderId` | chuỗi | Mã đơn |
| `draftType` | chuỗi | `claim`, `refund` hoặc `journal` |
| `text` | chuỗi | Nội dung nháp do AI soạn, đã che dữ liệu cá nhân |
| `advisoryOnly` | đúng/sai | Luôn `true` |
| `disclaimer` | chuỗi | Miễn trừ tư vấn |
| `generatedAt` | chuỗi ISO 8601 | Thời điểm sinh kết quả |

**Quy tắc nghiệp vụ backend phải kiểm**

- Kiểm actor cùng cửa hàng; kiểm consent `ai_explanation = true` trước và sau lời gọi AI.
- Đơn `IN_TRANSIT` bị khóa: trả `409 ORDER_IN_TRANSIT_LOCKED`, không gọi AI. Ví dụ `ORD-02186`.
- `draft_type` ngoài enum trả `422 VALIDATION_ERROR`; giá trị rỗng mặc định `claim`.
- Nháp chỉ được lưu và trả về, không được gửi; không chứa tên, số điện thoại người mua.
- Kết quả thành công lưu vào `ai_analyses`; thu hồi consent giữa lúc gọi thì hủy kết quả và trả `403 CONSENT_REVOKED`.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu hoặc sai `X-Demo-Role` so với roster |
| 403 | `CONSENT_REQUIRED` | `ai_explanation = false` hoặc không đọc được consent |
| 403 | `CONSENT_REVOKED` | Consent bị thu hồi trong lúc gọi AI |
| 404 | `NOT_FOUND` | Không có đơn hoặc đơn thuộc cửa hàng khác |
| 409 | `ORDER_IN_TRANSIT_LOCKED` | Đơn `root_cause_code = IN_TRANSIT` |
| 422 | `VALIDATION_ERROR` | `draft_type` ngoài enum hoặc body sai kiểu |
| 503 | `AI_UNAVAILABLE` | AI timeout, lỗi mạng, 5xx hoặc response không hợp lệ |

**Ví dụ — ORD-00047 / MCH-018**

Request:

```json
{
  "draft_type": "claim"
}
```

Phản hồi:

```json
{
  "orderId": "ORD-00047",
  "draftType": "claim",
  "text": "Tiêu đề: [Khiếu nại đối soát] Đơn ORD-00047 — ĐVVC chưa chuyển tiền COD (WEB)\n\nCửa hàng MCH-018 đề nghị J&T kiểm tra và chuyển bổ sung khoản COD quá hạn của đơn ORD-00047: khách đã trả 436.000 ₫, phí hãng 17.540 ₫, thực nhận theo hợp đồng 418.460 ₫, hạn nộp 2026-09-14. Chứng từ: [OMS] ORD-00047, [Payment] PAY-000045, [COD] SHP-000003, [GL] JNL-00047.",
  "advisoryOnly": true,
  "disclaimer": "Bản nháp chỉ mang tính tư vấn, cần người có thẩm quyền xem xét trước khi gửi.",
  "generatedAt": "2026-12-02T09:15:00+07:00"
}
```

Ghi chú: với ORD-00373 dùng `draft_type = "refund"`; với hồ sơ chỉnh sổ dùng `draft_type = "journal"`. AI service nội bộ đã có code `POST /v1/explain`, `POST /v1/draft`; Backend chưa triển khai hai endpoint bridge này.

## 4. Endpoint lộ trình

| Đường dẫn mới | Mục đích | Quy tắc nghiệp vụ giữ từ thiết kế cũ | Lý do chưa có trong MVP |
|---|---|---|---|
| `PUT /api/proposals/{action_id}/draft` | Sửa nháp đề xuất tùy chọn trước khi duyệt | Người có Q2 sửa `tieu_de`, `noi_dung`, `so_tien`; mỗi lần sửa qua kiểm lại số tiền, ngày, mã; lệch giá trị luật thì chặn, hồ sơ không chuyển duyệt; nháp AI khớp kiểm lại thì vào thẳng "Chờ duyệt cấp 1" (R-M3-11, R-M3-20) | Hợp đồng v0.2 mới có AI soạn nháp theo đơn, chưa có lưu/sửa nháp theo đề xuất và chưa chốt luồng ghi P1 |
| `POST /api/proposals/{action_id}/carrier-response` | Ghi nhận "Hãng đã phản hồi" | Người có Q2 ghi `ngay_phan_hoi`, `noi_dung_phan_hoi`; không đổi trạng thái, không đổi số theo dõi; không ghi khi hồ sơ "Đã đóng"; là chứng từ bắt buộc khi đóng theo nhánh xóa nợ (R-M3-07, C4) | Chưa có trường phản hồi hãng và vòng đời sau gửi trong hợp đồng v0.2 |
| `POST /api/proposals/{action_id}/close` | Xác nhận đóng hồ sơ | Người có Q4 xác nhận tại "Chờ xác nhận đóng" khi đủ chứng từ C4; thiếu chứng từ trả 422 kèm danh sách còn thiếu; không có đường tự đóng; hồ sơ giữ "Chờ xác nhận đóng" vô thời hạn nếu chưa có người xác nhận (R-M3-08, R-M3-09) | Hợp đồng v0.2 dừng ở trạng thái `APPROVED` (tư vấn), chưa có vòng đời đang theo dõi, chờ xác nhận đóng và chứng từ C4 |
| `GET /api/proposals/{action_id}/documents` | Danh sách chứng từ C4 và chứng từ còn thiếu | Trả loại chứng từ, bắt buộc, trạng thái đã có hoặc thiếu, nguồn, tham chiếu; bộ mẫu C4 gồm tiền về đủ, xóa nợ, hoàn tiền cho khách, chỉnh sổ (R-M3-08, R-M3-09) | Bảng chứng từ C4 và vòng đời sau gửi chưa có trong hợp đồng v0.2 |

## 5. Luật nghiệp vụ theo quyết định 19/12/2026

| Luật | Nội dung áp dụng cho M3 | Chỗ hợp đồng v0.2 còn khác và việc cần cập nhật |
|---|---|---|
| Đề xuất do engine tạo | Đề xuất do engine tạo và qua kiểm lại của luật thì vào thẳng "Chờ duyệt" (`PENDING_APPROVAL`); `submit` chỉ dùng khi người có Q2 đã sửa nháp | Hợp đồng v0.2 mục 14.5 bắt buộc mọi đề xuất bắt đầu ở `PROPOSED` và phải gọi `submit`; cần cập nhật theo DEV-03, DEV-04 |
| Mức phê duyệt | Hồ sơ không đổi sổ sách ≤ 1.000.000đ: một cấp, một `APPROVER_L1` duyệt; hoàn tiền cho khách, chỉnh sổ, xóa nợ, ghép khoản báo có chưa gắn đơn, chargeback: 2 cấp, hai người khác nhau; ngưỡng 1.000.000đ áp trên tổng hành động cùng hồ sơ và tổng hành động gửi cùng bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá; CHARGEBACK giữ 2 cấp (R-M4-19, R-M4-20) | Hợp đồng v0.2 mục 9 chỉ tính `approval_level = 2` khi `abs(open_exposure_vnd) > 1.000.000` hoặc `changes_books = true`, chưa có bảng hành động, tổng theo bên giữ tiền và quy tắc chargeback; cần cập nhật theo DEV-01, DEV-02 |
| Người duyệt | Người đã sửa nháp không duyệt cấp cuối của hồ sơ từ 2 cấp; một tài khoản không duyệt hai cấp; hồ sơ 1 cấp do một người có Q3 theo C3 duyệt (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng); AI không phải người duyệt, không tính cấp, `advisory_only` | Hợp đồng v0.2 đã có `SELF_APPROVAL_FORBIDDEN` cho người nộp và `DUPLICATE_APPROVER` cho cấp 2, nhưng chưa có kiểm người đã sửa nháp; cần cập nhật theo DEV-01 |
| AI tự chạy khi mở chi tiết đơn | AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn đổi; không cần bấm `explain`/`draft`; đầu ra AI lệch số liệu luật thì thay bằng mẫu theo luật, cờ `fallback_used`; kiểm lại số tiền, ngày, mã; che dữ liệu cá nhân người mua | Hợp đồng v0.2 chỉ có `POST /api/orders/{order_id}/explain` và `/draft` gọi thủ công, chưa có tự chạy, chưa trả `fallback_used` trong response camelCase; cần cập nhật theo DEV-04 (tự chạy), DEV-05 (kiểm ngày), DEV-06 (che dữ liệu) |
| Xác nhận "chờ" với khoản `IN_TRANSIT` | Chỉ vai trò duyệt (Q3) xác nhận "chờ"; ngoài ma trận, không mở hồ sơ; một người được xác nhận nhiều đơn một lần, nhật ký ghi tên từng đơn | Hợp đồng v0.2 mục 14.3 cho cả `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` gọi `wait-confirmations`; cần siết còn vai trò duyệt theo DEV-08 |
| Hạng mục F-28 | Ràng buộc F-28 theo quyết định 19/12/2026 chưa có trong hợp đồng v0.2 | Cần đội dev bổ sung theo DEV-09 |

## 6. Ánh xạ mã lỗi

| Mã đặc tả cũ | Mã triển khai | Ghi chú |
|---|---|---|
| `UNAUTHENTICATED` (401) | `ACTOR_REQUIRED` (401) | Thiếu hoặc sai `X-Demo-Actor-Id` |
| `PERMISSION_DENIED` (403) | `ROLE_FORBIDDEN` (403) | Thiếu hoặc sai `X-Demo-Role` |
| `HARD_RULE_VIOLATION` luật cứng 1 (403) | `ROLE_FORBIDDEN` (403) | AI service không có actor trong roster |
| `CROSS_TENANT_DENIED` (403) | `NOT_FOUND` (404) | Không tiết lộ tài nguyên khác cửa hàng |
| `CONSENT_REQUIRED` (403) | `CONSENT_REQUIRED` (403) | Consent AI chưa bật hoặc không đọc được |
| – | `CONSENT_REVOKED` (403) | Consent bị thu hồi trước hoặc giữa lúc gọi AI |
| `VALIDATION_ERROR` (400) | `VALIDATION_ERROR` (422) | Sai schema, enum hoặc giá trị rỗng |
| `NOT_FOUND` (404) | `NOT_FOUND` (404) | Không có đơn hoặc hồ sơ |
| `INVALID_STATE` (409) | `STATE_CONFLICT`, `PROPOSAL_STALE`, `ORDER_IN_TRANSIT_LOCKED` (409) | Sai trạng thái, lệch `expected_version`/stale, đơn `IN_TRANSIT` |
| `BUSINESS_RULE_VIOLATION` (422) | Không còn mã riêng | Đầu ra AI lệch số liệu luật được thay bằng mẫu theo luật, cờ `fallback_used`; dữ liệu vào sai trả `VALIDATION_ERROR` |
| `AI_UNAVAILABLE` (503) | `AI_UNAVAILABLE` (503) | AI timeout, lỗi mạng, 5xx |
| – | `IDEMPOTENCY_CONFLICT` (409) | Cùng `Idempotency-Key` nhưng request khác |

## Lịch sử thay đổi

| Ngày | Nội dung |
|---|---|
| 19/12/2026 | Viết lại theo mã nguồn Backend và hợp đồng v0.2; đổi đường dẫn theo bảng ánh xạ; thêm trạng thái triển khai |
