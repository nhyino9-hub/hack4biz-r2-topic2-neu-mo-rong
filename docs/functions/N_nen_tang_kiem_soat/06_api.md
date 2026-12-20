# N. Nền tảng và kiểm soát – 06. API

Tài liệu đặc tả API của module N. Nền tảng và kiểm soát do BA biên soạn, đối chiếu mã nguồn Backend nhánh `develop` và hợp đồng API v0.2 (`backend/CONTRACT.md`) ngày 19/12/2026. Bản một trang: `docs/overview/05_api_mot_trang.md`.

Trạng thái endpoint: **Đã có code** (bản đọc đã triển khai trên `develop`); **Hợp đồng v0.2** (đã chốt trong hợp đồng, chưa có code); **Đề xuất v0.3** (đề xuất theo quyết định 19/12/2026, cần đội dev thêm vào hợp đồng); **Lộ trình** (thiết kế nghiệp vụ, chưa có trong MVP). Nguồn ánh xạ: `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13. Chênh lệch và việc cần đội dev cập nhật: `docs/review/doi_chieu_nhanh_2026-12-19.md`.

## 1. Quy ước chung

| Mục | Quy ước |
|---|---|
| Tiền tố đường dẫn | Mọi đường dẫn bắt đầu `/api/*`; không dùng tiền tố phiên bản. |
| Danh tính demo | Header `X-Demo-Actor-Id` (slug ASCII) và `X-Demo-Role` (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`). Actor và tài nguyên phải cùng `merchant_id`; truy cập tài nguyên cửa hàng khác trả `404 NOT_FOUND`. |
| Chống ghi trùng | `Idempotency-Key` bắt buộc với `submit`, `approve`, `reject`, `wait-confirmations`; `expected_version` dùng cho `submit`, `approve`, `reject`. Phát lại theo khóa được kiểm trước `expected_version`. |
| Tiền | Số nguyên VND, không dùng số thực; `null` khi chưa xác định. |
| Thời gian | ISO 8601 múi giờ `+07:00`; ngày dạng `YYYY-MM-DD`. |
| Khung lỗi | API ghi trả `{"detail": {"code", "message"}}`. API đọc hiện giữ `{"detail": "..."}` theo hợp đồng v0.2 mục 14.7. |
| Vai trò | `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5). Ánh xạ theo quyết định 19/12/2026. |
| Quyền cửa hàng | Q1 Xem; Q2 Sửa nháp và nhập liệu; Q3 Duyệt và gửi; Q4 Đóng hồ sơ; Q5 Quản trị. Quyền hiệu lực là hợp quyền các vai trò được gán (R-N-02). |
| AI | AI chỉ tư vấn (`advisory_only`), không gọi được API ghi; dữ liệu gửi AI đã che dữ liệu cá nhân (BR-20, BR-30). |
| Đồng ý | Ba mục đích lưu riêng theo từng mục đích: `ai_explanation` là mục đích bắt buộc để vận hành (xử lý dữ liệu đối soát, gồm AI trên dữ liệu đã che); `vpbank_sharing` ứng MĐ1 `share_with_vpbank` (tùy chọn, mặc định tắt); MĐ2 `verified_revenue_other_purpose` (tín dụng) là lộ trình. Nút "Đồng ý tất cả" gửi một yêu cầu cho hai trường đang có trong hợp đồng nhưng backend lưu và ghi nhật ký theo từng mục đích. |

## 2. Danh sách endpoint

| Mã | Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Quy tắc nghiệp vụ (BR/R) | UC/US/SC |
|---|---|---|---|---|---|---|---|
| API-N-01 | POST | `/api/auth/login` | Công khai | Xác thực, tạo phiên, trả danh tính, phạm vi cửa hàng, quyền hiệu lực | Lộ trình | R-N-01, R-N-02, BR-30, BR-33 | SC-0 |
| API-N-02 | POST | `/api/auth/logout` | Phiên hợp lệ | Hủy phiên hiện tại | Lộ trình | R-N-01, E-N-01 | SC-0 |
| API-N-03 | GET | `/api/auth/session` | Phiên hợp lệ | Danh tính, vai trò, quyền hiệu lực, cửa hàng của phiên | Lộ trình | R-N-01, R-N-02, R-N-04, R-N-17 | SC-0 |
| API-N-04 | GET | `/api/demo-actors` | Demo mode; không yêu cầu vai trò nghiệp vụ | Danh sách actor demo gồm `actor_id`, `display_name`, `role`, `merchant_id` | Hợp đồng v0.2 | R-N-01, BR-33 | SC-0 |
| API-N-05 | POST | `/api/demo/reset` | Demo mode; mọi actor hợp lệ trong roster | Khởi tạo lại dữ liệu ghi demo, ghi audit `DEMO_RESET` | Hợp đồng v0.2 (P1) | R-N-13, BR-22 | — |
| API-N-06 | GET | `/api/merchants` | Mọi actor hợp lệ; RM lọc theo R-N-17 | Danh sách cửa hàng | Đã có code | R-N-01, R-N-17, BR-30, BR-33 | SC-1, SC-5 |
| API-N-07 | GET | `/api/merchants/{merchant_id}/consent` | Q1 hoặc Q5; RM chỉ đọc khi `vpbank_sharing` đang bật | Trạng thái đồng ý theo mục đích của cửa hàng | Đã có code | R-N-14, R-N-15, R-N-17, BR-29 | SC-6, UC-11 |
| API-N-08 | PUT | `/api/merchants/{merchant_id}/consent` | `APPROVER_L2` (Chủ cửa hàng, Q3, Q5) | Bật hoặc thu hồi đồng ý theo từng mục đích | Hợp đồng v0.2 | R-N-14, R-N-15, R-N-16, BR-29 | SC-6, UC-11 |
| API-N-09 | GET | `/api/roles` | Q5 | Danh sách vai trò cửa hàng và vai trò ngân hàng chỉ đọc | Lộ trình | R-N-04, R-N-21, BR-33 | SC-12 |
| API-N-10 | POST | `/api/roles` | Q5 | Tạo vai trò cửa hàng từ Q1–Q5 | Lộ trình | R-N-21, BR-33, BR-34 | SC-12 |
| API-N-11 | GET | `/api/roles/permissions` | Q5 | Danh mục C1, quyền Q1–Q5 cố định | Lộ trình | R-N-18, C1 | SC-12, SC-13 |
| API-N-12 | PATCH | `/api/roles/{role_id}` | Q5 | Sửa tên hoặc tập quyền vai trò cửa hàng, tạo phiên bản mới | Lộ trình | R-N-20, R-N-21, V-03 | SC-12 |
| API-N-13 | GET | `/api/accounts` | Q5 | Danh sách tài khoản cửa hàng và vai trò được gán | Lộ trình | R-N-02, BR-33 | SC-12 |
| API-N-14 | PUT | `/api/accounts/{account_id}/roles` | Q5 | Gán danh sách vai trò cửa hàng cho tài khoản | Lộ trình | R-N-20, R-N-21, E-N-20 | SC-12 |
| API-N-15 | GET | `/api/config/approval-matrix` | Q5 | Trả C3: tầng sàn chỉ đọc và tầng cửa hàng | Lộ trình | R-N-18, R-N-26, C3, P-05 | SC-13 |
| API-N-16 | PUT | `/api/config/approval-matrix` | Q5 | Lưu tầng cửa hàng của C3 sau kiểm hợp lệ, tạo phiên bản mới | Lộ trình | R-N-19, R-N-20, V-01, V-02, V-05 | SC-13 |
| API-N-17 | GET | `/api/config/close-documents` | Q5 | Trả C4: chứng từ bắt buộc theo cách xử lý | Lộ trình | R-N-23, C4 | SC-13 |
| API-N-18 | PUT | `/api/config/close-documents` | Q5 | Thêm yêu cầu chứng từ cho C4, không bớt chứng từ bộ mẫu | Lộ trình | R-N-19, V-06 | SC-13 |
| API-N-19 | GET | `/api/config/reason-owners` | Q5 | Trả C5: mã nguyên nhân, nhóm việc, vai trò phụ trách | Lộ trình | R-N-22, C5 | SC-13 |
| API-N-20 | PUT | `/api/config/reason-owners` | Q5 | Sửa vai trò phụ trách của một mã nguyên nhân trong C5 | Lộ trình | R-N-19, R-N-22 | SC-13 |
| API-N-21 | GET | `/api/config/parameters` | Q5 | Trả C6: tham số, đơn vị, nguồn, cờ chỉ đọc | Lộ trình | R-N-26, C6 | SC-13 |
| API-N-22 | PUT | `/api/config/parameters` | Q5 | Sửa tham số C6 được phép sửa, tạo phiên bản mới | Lộ trình | R-N-19, R-N-26, V-07 | SC-13 |
| API-N-23 | GET | `/api/merchants/{merchant_id}/audit-logs` | Tuân thủ hoặc Q1 | Tra cứu nhật ký kiểm toán chỉ ghi thêm trong phạm vi cửa hàng | Đã có code | R-N-12, R-N-13, BR-22 | SC-14 |
| API-N-24 | GET | `/api/audit-logs/{audit_id}` | Tuân thủ hoặc Q1 | Xem chi tiết một bản ghi, gồm dòng gốc, phiên bản luật và cấu hình | Lộ trình | R-N-12, R-N-13, BR-22 | SC-14 |

Tổng theo trạng thái: Đã có code 3 endpoint; Hợp đồng v0.2 3 endpoint; Đề xuất v0.3 0 endpoint; Lộ trình 18 endpoint.

Các endpoint AI `POST /api/orders/{order_id}/explain`, `POST /api/orders/{order_id}/draft`, `POST /api/orders/{order_id}/vpbank-suggestion` và `POST /api/merchants/{merchant_id}/summaries` thuộc M3, M5, M6. Module N áp dụng quy tắc đồng ý, che dữ liệu và AI chỉ tư vấn tại mục 5.

## 3. Chi tiết endpoint MVP

### 3.1. `GET /api/merchants` (API-N-06, Đã có code)

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Header | `X-Demo-Actor-Id` | string | Có với yêu cầu cần phạm vi theo actor | Định danh actor demo |
| Header | `X-Demo-Role` | string | Có với yêu cầu cần phạm vi theo vai trò | `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` |

Không có tham số query theo hợp đồng v0.2.

| Trường phản hồi | Kiểu | Mô tả |
|---|---|---|
| `merchant_id` | string | Mã cửa hàng, ví dụ `MCH-018` |
| `trade_name` | string | Tên giao dịch của cửa hàng |
| `business_type` | `"company"` \| `"household"` | Loại hình cửa hàng |
| `channels` | array | Danh sách mã kênh của cửa hàng |

Quy tắc backend phải kiểm:

- R-N-17: RM chỉ thấy cửa hàng được phân công và đang bật đồng ý `vpbank_sharing`; thu hồi đồng ý thì cửa hàng rời danh sách ở yêu cầu kế tiếp.
- R-N-01, R-N-27: phạm vi lấy từ danh tính demo, không nhận `merchant_id` do client tự khai.
- Không trả dữ liệu cá nhân người mua (BR-30).

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` khi endpoint kiểm danh tính demo |
| 403 | `ROLE_FORBIDDEN` | `X-Demo-Role` không khớp roster hoặc không đủ quyền |
| 404 | `NOT_FOUND` | Cửa hàng yêu cầu ngoài phạm vi actor |

Lưu ý: endpoint đọc hiện trả mảng JSON trần; lỗi đọc giữ khung `{"detail": "..."}` và trả 503 khi dữ liệu chưa khởi tạo hoặc lỗi đọc.

**Ví dụ JSON**

```json
[
  {
    "merchant_id": "MCH-018",
    "trade_name": "Cửa hàng MCH-018",
    "business_type": "household",
    "channels": ["WEB", "ONEPAY"]
  },
  {
    "merchant_id": "MCH-011",
    "trade_name": "Cửa hàng MCH-011",
    "business_type": "company",
    "channels": ["WEB"]
  }
]
```

### 3.2. `GET /api/merchants/{merchant_id}/consent` (API-N-07, Đã có code)

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018`, `MCH-011` |

| Trường phản hồi | Kiểu | Mô tả |
|---|---|---|
| `merchant_id` | string | Mã cửa hàng |
| `vpbank_sharing` | boolean | Đồng ý MĐ1 `share_with_vpbank` (ứng `vpbank_sharing`) |
| `ai_explanation` | boolean | Đồng ý xử lý dữ liệu và AI trên dữ liệu đã che |
| `updated_at` | string \| null | Thời điểm cập nhật gần nhất, ISO 8601 `+07:00` |
| `updated_by` | string \| null | `actor_id` người cập nhật gần nhất |

Quy tắc backend phải kiểm:

- R-N-14: mỗi cặp `(merchant_id, purpose_code)` mặc định `off`; bật và thu hồi do người có Q5; mọi thay đổi ghi nhật ký.
- Bản ghi chưa có trả cả hai mục đích `false`, `updated_at` và `updated_by` bằng `null`, không trả 404 (hợp đồng v0.2 mục 14.8).
- Đọc đồng ý từ DB ở mỗi lần gọi, không cache; lỗi đọc coi như tắt cả hai mục đích (fail-closed).
- R-N-16: thu hồi MĐ1 ẩn cửa hàng khỏi RM và vô hiệu hóa kết quả AI đã lưu cho RM.
- MĐ2 `verified_revenue_other_purpose` chưa có trong `ConsentRecord` v0.2; là lộ trình.

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ định danh demo |
| 403 | `ROLE_FORBIDDEN` | Không có Q1 hoặc Q5, hoặc RM yêu cầu cửa hàng đã thu hồi `vpbank_sharing` |
| 404 | `NOT_FOUND` | Cửa hàng không tồn tại hoặc ngoài phạm vi actor |

Lưu ý: API đọc giữ khung lỗi chuỗi; trả 503 khi dữ liệu chưa khởi tạo hoặc lỗi đọc.

**Ví dụ JSON**

```json
{
  "merchant_id": "MCH-018",
  "vpbank_sharing": true,
  "ai_explanation": false,
  "updated_at": "2026-12-17T10:20:00+07:00",
  "updated_by": "owner_01"
}
```

Với `MCH-011` chưa có bản ghi: `{"merchant_id": "MCH-011", "vpbank_sharing": false, "ai_explanation": false, "updated_at": null, "updated_by": null}`.

### 3.3. `PUT /api/merchants/{merchant_id}/consent` (API-N-08, Hợp đồng v0.2)

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Header | `X-Demo-Actor-Id` | string | Có | Actor trong roster demo, phải là `APPROVER_L2` |
| Header | `X-Demo-Role` | string | Có | Phải là `APPROVER_L2` |
| Body | `vpbank_sharing` | boolean | Không | Bật hoặc thu hồi MĐ1; bỏ trống giữ nguyên giá trị hiện tại |
| Body | `ai_explanation` | boolean | Không | Bật hoặc thu hồi mục đích AI; bỏ trống giữ nguyên giá trị hiện tại |

Body phải có ít nhất một trong hai trường. Không bắt buộc `Idempotency-Key` (cập nhật theo giá trị). Hợp đồng v0.2 không yêu cầu `expected_version` cho endpoint này.

| Trường phản hồi | Kiểu | Mô tả |
|---|---|---|
| `merchant_id` | string | Mã cửa hàng |
| `vpbank_sharing` | boolean | Trạng thái sau cập nhật của MĐ1 |
| `ai_explanation` | boolean | Trạng thái sau cập nhật của mục đích AI |
| `updated_at` | string \| null | Thời điểm cập nhật, ISO 8601 `+07:00` |
| `updated_by` | string \| null | `actor_id` người cập nhật |

Quy tắc backend phải kiểm:

- R-N-14, R-N-15, R-N-16, BR-29: cập nhật từng phần theo từng mục đích; mỗi mục đích đổi trạng thái tạo audit `CONSENT_GRANTED` hoặc `CONSENT_REVOKED` trong cùng giao dịch với cập nhật.
- Nút "Đồng ý tất cả" gửi cả `vpbank_sharing` và `ai_explanation` bằng `true` trong một yêu cầu; backend vẫn lưu và ghi nhật ký riêng cho từng mục đích.
- Thu hồi `vpbank_sharing`: chặn lần gửi bản tóm tắt mới, ẩn cửa hàng khỏi RM, vô hiệu hóa kết quả AI đã lưu cho RM.
- `ai_explanation = false`: `explain` và `draft` trả `403 CONSENT_REQUIRED`; thu hồi giữa lúc gọi AI thì hủy kết quả, không lưu `ai_analyses` và trả `403 CONSENT_REVOKED`.
- Chỉ `APPROVER_L2` được ghi; actor khác cửa hàng bị chặn theo `404 NOT_FOUND` (R-N-27).
- MĐ2 `verified_revenue_other_purpose`: chưa nhận trong body v0.2; trường lạ trả `422 VALIDATION_ERROR`. Bổ sung theo lộ trình.

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id`, actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | `X-Demo-Role` thiếu, không khớp roster hoặc không phải `APPROVER_L2` |
| 404 | `NOT_FOUND` | Cửa hàng không tồn tại hoặc actor khác cửa hàng |
| 422 | `VALIDATION_ERROR` | Body rỗng, sai kiểu, có trường ngoài hai mục đích |

**Ví dụ JSON**

Yêu cầu "Đồng ý tất cả":

```json
{
  "vpbank_sharing": true,
  "ai_explanation": true
}
```

Phản hồi `200`:

```json
{
  "merchant_id": "MCH-018",
  "vpbank_sharing": true,
  "ai_explanation": true,
  "updated_at": "2026-12-19T09:00:00+07:00",
  "updated_by": "owner_01"
}
```

### 3.4. `GET /api/merchants/{merchant_id}/audit-logs` (API-N-23, Đã có code)

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Header | `X-Demo-Actor-Id` | string | Có với yêu cầu cần phạm vi theo actor | Định danh actor demo |
| Header | `X-Demo-Role` | string | Có với yêu cầu cần phạm vi theo vai trò | `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` |

Bộ lọc `case_id`, `actor_id`, `action`, `from`, `to` và phân trang của thiết kế cũ chưa có trong v0.2/API_SPEC; giữ ở lộ trình.

| Trường phản hồi | Kiểu | Mô tả |
|---|---|---|
| `at` | string | Thời điểm hành động, ISO 8601 `+07:00` |
| `actor` | string | `actor_id` người thực hiện hoặc `system` với bước tự động |
| `action` | string | Loại sự kiện audit, ví dụ `PROPOSAL_APPROVAL_RECORDED`, `WAIT_CONFIRMATION_RECORDED` |
| `order_id` | string \| null | Mã đơn liên quan; `null` với sự kiện cấp cửa hàng như thay đổi đồng ý |
| `source_record_ids` | array | Mã bản ghi gốc để truy ngược |

Quy tắc backend phải kiểm:

- R-N-12, BR-22: nhật ký chỉ ghi thêm; không tồn tại `PUT`, `PATCH`, `DELETE` trên `/audit-logs`.
- R-N-13: mọi phát hiện, hành động, quyết định chờ, lần bị chặn quyền, thay đổi vai trò, tài khoản, cấu hình, đồng ý đều có bản ghi gắn dòng gốc.
- R-N-27: chỉ trả bản ghi thuộc `merchant_id`; cửa hàng khác trả `404 NOT_FOUND`.
- Truy vấn nhật ký của Tuân thủ hoặc người có Q1 không ghi lại vào nhật ký nghiệp vụ.
- Không trả dữ liệu cá nhân người mua trong mọi trường (BR-30).

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ định danh demo |
| 403 | `ROLE_FORBIDDEN` | Không có Q1 và không phải Tuân thủ, hoặc là RM |
| 404 | `NOT_FOUND` | Cửa hàng không tồn tại hoặc ngoài phạm vi actor |

Lưu ý: API đọc giữ khung lỗi chuỗi; trả 503 khi dữ liệu chưa khởi tạo hoặc lỗi đọc.

**Ví dụ JSON**

```json
[
  {
    "at": "2026-12-17T09:30:00+07:00",
    "actor": "acc_lead_01",
    "action": "PROPOSAL_APPROVAL_RECORDED",
    "order_id": "ORD-00047",
    "source_record_ids": ["ORD-00047", "ACT-00047-01"]
  },
  {
    "at": "2026-12-17T10:05:00+07:00",
    "actor": "acc_staff_01",
    "action": "WAIT_CONFIRMATION_RECORDED",
    "order_id": "ORD-02186",
    "source_record_ids": ["ORD-02186"]
  }
]
```

### 3.5. `GET /api/demo-actors` (API-N-04, Hợp đồng v0.2)

Không có tham số vào; không yêu cầu vai trò nghiệp vụ. Chỉ mở ở demo mode.

| Trường phản hồi | Kiểu | Mô tả |
|---|---|---|
| `actor_id` | string | Khóa định danh actor demo |
| `display_name` | string | Tên hiển thị |
| `role` | `"SUBMITTER"` \| `"APPROVER_L1"` \| `"APPROVER_L2"` | Vai trò triển khai |
| `merchant_id` | string | Cửa hàng của actor |

Quy tắc backend phải kiểm:

- R-N-01, BR-33: actor và tài nguyên phải cùng `merchant_id`; `X-Demo-Role` phải khớp roster.
- Ngoài demo mode trả `404 NOT_FOUND`.
- Đây là nguồn danh tính demo thay cho đăng nhập trong MVP; ưu tiên P1.

| HTTP | Mã | Khi nào |
|---|---|---|
| 404 | `NOT_FOUND` | Demo mode đang tắt |

**Ví dụ JSON**

```json
[
  {
    "actor_id": "acc_staff_01",
    "display_name": "Kế toán viên demo",
    "role": "SUBMITTER",
    "merchant_id": "MCH-018"
  },
  {
    "actor_id": "acc_lead_01",
    "display_name": "Kế toán trưởng demo",
    "role": "APPROVER_L1",
    "merchant_id": "MCH-018"
  },
  {
    "actor_id": "owner_01",
    "display_name": "Chủ cửa hàng demo",
    "role": "APPROVER_L2",
    "merchant_id": "MCH-018"
  }
]
```

### 3.6. `POST /api/demo/reset` (API-N-05, Hợp đồng v0.2, P1)

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Header | `X-Demo-Actor-Id` | string | Có | Actor hợp lệ trong roster demo |
| Header | `X-Demo-Role` | string | Có | Vai trò của actor trong roster |
| Body | `{}` | object | Có | Body rỗng |

| Trường phản hồi | Kiểu | Mô tả |
|---|---|---|
| `reset` | boolean | Luôn `true` khi thành công |
| `demo_mode` | boolean | Luôn `true` trong demo mode |
| `reset_at` | string | Thời điểm khởi tạo lại, ISO 8601 `+07:00` |

Quy tắc backend phải kiểm:

- Chỉ mở ở demo mode; ngoài demo mode trả `404 NOT_FOUND`.
- Xóa và khởi tạo lại dữ liệu ghi demo; ghi audit `DEMO_RESET` trong cùng giao dịch (R-N-13, BR-22).
- Mọi actor hợp lệ trong roster được gọi; không yêu cầu vai trò nghiệp vụ.

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id`, actor không có trong roster |
| 404 | `NOT_FOUND` | Demo mode đang tắt |
| 422 | `VALIDATION_ERROR` | Body sai schema |

**Ví dụ JSON**

```json
{
  "reset": true,
  "demo_mode": true,
  "reset_at": "2026-12-19T09:05:00+07:00"
}
```

## 4. Endpoint lộ trình

| Đường dẫn mới | Mục đích | Quy tắc nghiệp vụ giữ từ thiết kế cũ | Lý do chưa có trong MVP |
|---|---|---|---|
| `POST /api/auth/login` | Xác thực và tạo phiên, trả danh tính, phạm vi cửa hàng, quyền hiệu lực | R-N-01, R-N-02, BR-30, BR-33 | MVP dùng danh tính demo `X-Demo-Actor-Id`, `X-Demo-Role` và `GET /api/demo-actors` |
| `POST /api/auth/logout` | Hủy phiên hiện tại | R-N-01, E-N-01 | Chưa có phiên đăng nhập |
| `GET /api/auth/session` | Danh tính, vai trò, quyền hiệu lực, cửa hàng của phiên | R-N-01, R-N-02, R-N-04, R-N-17 | Chưa có phiên đăng nhập |
| `GET /api/roles` | Danh sách vai trò cửa hàng và vai trò ngân hàng chỉ đọc | R-N-04, R-N-21, BR-33 | P0 dùng bộ mẫu vai trò; màn hình SC-12 ở P1 |
| `POST /api/roles` | Tạo vai trò cửa hàng từ Q1–Q5 | R-N-21, BR-33, BR-34, E-N-19 | P0 dùng bộ mẫu vai trò; SC-12 ở P1 |
| `GET /api/roles/permissions` | Danh mục C1, quyền Q1–Q5 cố định | R-N-18, C1 | C1 cố định, chưa có màn hình quản trị |
| `PATCH /api/roles/{role_id}` | Sửa tên hoặc tập quyền vai trò cửa hàng, tạo phiên bản mới | R-N-20, R-N-21, V-03 | SC-12 ở P1 |
| `GET /api/accounts` | Danh sách tài khoản cửa hàng và vai trò được gán | R-N-02, BR-33 | SC-12 ở P1 |
| `PUT /api/accounts/{account_id}/roles` | Gán danh sách vai trò cửa hàng cho tài khoản | R-N-20, R-N-21, E-N-20 | SC-12 ở P1 |
| `GET /api/config/approval-matrix` | Trả C3: tầng sàn chỉ đọc và tầng cửa hàng | R-N-18, R-N-26, C3, P-05 | SC-13 ở P1 |
| `PUT /api/config/approval-matrix` | Lưu tầng cửa hàng của C3 sau kiểm hợp lệ, tạo phiên bản mới | R-N-19, R-N-20, V-01, V-02, V-05 | SC-13 ở P1 |
| `GET /api/config/close-documents` | Trả C4: chứng từ bắt buộc theo cách xử lý | R-N-23, C4 | SC-13 ở P1 |
| `PUT /api/config/close-documents` | Thêm yêu cầu chứng từ cho C4, không bớt bộ mẫu | R-N-19, V-06 | SC-13 ở P1 |
| `GET /api/config/reason-owners` | Trả C5: mã nguyên nhân, nhóm việc, vai trò phụ trách | R-N-22, C5 | SC-13 ở P1 |
| `PUT /api/config/reason-owners` | Sửa vai trò phụ trách của một mã nguyên nhân trong C5 | R-N-19, R-N-22 | SC-13 ở P1 |
| `GET /api/config/parameters` | Trả C6: tham số, đơn vị, nguồn, cờ chỉ đọc | R-N-26, C6 | SC-13 ở P1 |
| `PUT /api/config/parameters` | Sửa tham số C6 được phép sửa, tạo phiên bản mới | R-N-19, R-N-26, V-07 | SC-13 ở P1 |
| `GET /api/audit-logs/{audit_id}` | Xem chi tiết một bản ghi, gồm dòng gốc, phiên bản luật và cấu hình | R-N-12, R-N-13, BR-22 | MVP mới có bản đọc danh sách theo cửa hàng |

Mục đích đồng ý MĐ2 `verified_revenue_other_purpose` (dùng doanh thu đã xác minh cho tín dụng) là lộ trình: chưa có trường trong `ConsentRecord` v0.2 và chưa có tính năng tín dụng (F-18, P2). Khi bổ sung, thêm trường vào `PUT /api/merchants/{merchant_id}/consent` và vẫn lưu theo từng mục đích, không gộp với `ai_explanation` hay `vpbank_sharing`.

## 5. Luật nghiệp vụ theo quyết định 19/12/2026

| Luật | Nội dung áp dụng cho module N | Chỗ hợp đồng v0.2 còn khác và việc cần cập nhật |
|---|---|---|
| Đề xuất engine và `submit` | Đề xuất do engine tạo và qua kiểm lại thì vào thẳng chờ duyệt. `submit` chỉ dùng khi người có Q2 sửa nháp. | Hợp đồng v0.2 mục 14.5 bắt mọi đề xuất `PROPOSED` phải `submit` mới sang `PENDING_APPROVAL`; cần sửa luồng và `next_actions`. Yêu cầu dev cập nhật theo DEV-03 (gửi), liên quan DEV-02 (bảng hành động). |
| Duyệt một người | Hồ sơ ≤ 1.000.000đ không đổi sổ: một `APPROVER_L1` duyệt. Ví dụ `ORD-00047` đòi 418.460đ, không đổi sổ sách: 1 cấp, Quản lý duyệt và gửi. | V0.2 mục 14.5 đã cho cấp 1 duyệt bằng `APPROVER_L1`; cần chốt ánh xạ vai trò thật và cập nhật `next_actions` theo bảng hành động. Yêu cầu dev cập nhật theo DEV-01 (duyệt một người), liên quan DEV-02. |
| Hai cấp, hai người khác nhau | Hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback: 2 cấp, hai người khác nhau. Ví dụ `ORD-00373` hoàn 931.000đ, có thay đổi sổ sách: 2 cấp, Quản lý cấp 1, Chủ cửa hàng cấp 2. `ORD-01646` đòi 2.483.020đ (> 1.000.000đ): 2 cấp; cửa hàng một tài khoản chỉ duyệt được cấp 1, hồ sơ dừng ở "Chờ duyệt cấp 2". | V0.2 đã có `SELF_APPROVAL_FORBIDDEN` và `DUPLICATE_APPROVER`; chưa có loại hành động cho ghép khoản báo có và chargeback trong bảng hành động. Yêu cầu dev cập nhật theo DEV-02 (bảng hành động). |
| Người sửa nháp không duyệt cấp cuối | Người đã sửa nháp không duyệt cấp cuối (luật cứng 3, R-N-25). | V0.2 chỉ chặn submitter (`submitted_by`) duyệt cả hai cấp; chưa có trường người sửa nháp vì `PUT /api/proposals/{action_id}/draft` còn là lộ trình. Cần bổ sung khi mở endpoint sửa nháp. |
| AI tự chạy khi mở chi tiết đơn | AI tự chạy khi mở chi tiết đơn (`GET /api/orders/{order_id}`); người dùng không phải gọi riêng. | V0.2 chỉ có `POST /api/orders/{order_id}/explain` và `POST /api/orders/{order_id}/draft` gọi tường minh; `GET /api/orders/{order_id}` chưa tự gọi AI. Yêu cầu dev cập nhật theo DEV-04 (AI tự chạy). |
| Đầu ra AI lệch số liệu luật | Đầu ra AI lệch số tiền, ngày hoặc mã so với số liệu luật thì thay bằng mẫu theo luật, trả cờ `fallback_used`; AI lỗi thì màn hình vẫn hiện số liệu luật (BR-18, R-N-08, R-N-09). | V0.2 trả `503 AI_UNAVAILABLE` khi AI lỗi; response map ra client (`whatHappened`, `why`, `nextStep`, `draftType`, `text`) chưa có `fallback_used` và `model`. Yêu cầu dev cập nhật theo DEV-05 (kiểm ngày). |
| Xác nhận "chờ" | Chỉ vai trò duyệt (Q3) được xác nhận "chờ" với khoản `IN_TRANSIT`; không phải duyệt, 1 người có Q3 xác nhận (R-N-24). Ví dụ `ORD-02186` là `IN_TRANSIT`: 0 cấp duyệt, 1 người có Q3 xác nhận "chờ". | V0.2 cho cả `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` gọi `wait-confirmations`; cần giới hạn còn vai trò duyệt. Yêu cầu dev cập nhật theo DEV-08 (xác nhận chờ). |
| Che dữ liệu cá nhân | Che tên, số điện thoại, email, tài khoản cá nhân, địa chỉ người mua ở prompt, log, màn hình, video; không đưa văn bản tự do vào AI (`mask_text()`, R-N-06, R-N-07, BR-30). | V0.2 chỉ nêu `mask_text()` cho `note`, `reason`; cần rà toàn bộ trường tự do và log theo DEV-06 (che dữ liệu). |
| Đồng ý theo mục đích | Ba mục đích lưu riêng: `ai_explanation`, `vpbank_sharing` (MĐ1), `verified_revenue_other_purpose` (MĐ2, lộ trình). Nút "Đồng ý tất cả" vẫn lưu theo từng mục đích; mỗi thay đổi ghi audit riêng; thu hồi có hiệu lực ngay (R-N-14, R-N-15, R-N-16). | V0.2 chỉ có `vpbank_sharing` và `ai_explanation`; MĐ2 bổ sung khi có tính năng tín dụng (F-18, P2). `PUT consent` v0.2 không có `expected_version`; nếu cần chống ghi đè thì dùng `409 STATE_CONFLICT`. |
| Hạng mục F-28 | Hạng mục F-28 theo quyết định 19/12/2026. | Chưa có trong hợp đồng v0.2; yêu cầu dev cập nhật theo DEV-09 (F-28). |

## 6. Ánh xạ mã lỗi

| Mã đặc tả cũ | Mã triển khai theo hợp đồng v0.2 | Ghi chú |
|---|---|---|
| 401 `UNAUTHENTICATED` | 401 `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` |
| 403 `PERMISSION_DENIED` | 403 `ROLE_FORBIDDEN` | Sai vai trò hoặc không đủ quyền |
| 403 `HARD_RULE_VIOLATION` (luật cứng 2) | 403 `DUPLICATE_APPROVER` | Cùng actor duyệt cả cấp 1 và cấp 2 |
| 403 `HARD_RULE_VIOLATION` (luật cứng 3) | 403 `SELF_APPROVAL_FORBIDDEN` | Người nộp tự duyệt |
| 403 `HARD_RULE_VIOLATION` (luật cứng 1, tài khoản AI gọi API ghi) | 401 `ACTOR_REQUIRED` hoặc 403 `ROLE_FORBIDDEN` | Tài khoản AI không có trong roster demo và không đủ quyền |
| 403 `CROSS_TENANT_DENIED` | 404 `NOT_FOUND` | Không tiết lộ tài nguyên cửa hàng khác |
| 403 `CONSENT_REQUIRED` | 403 `CONSENT_REQUIRED` hoặc 403 `CONSENT_REVOKED` | `CONSENT_REVOKED` khi đồng ý bị thu hồi trước hoặc giữa lúc gọi AI |
| 409 `INVALID_STATE` | 409 `STATE_CONFLICT`, 409 `PROPOSAL_STALE` hoặc 409 `ORDER_IN_TRANSIT_LOCKED` | `PROPOSAL_STALE` khi sai `expected_version` hoặc đề xuất hết hiệu lực; `ORDER_IN_TRANSIT_LOCKED` khi `submit`/`draft` trên đơn `IN_TRANSIT` |
| 422 `VALIDATION_ERROR` | 422 `VALIDATION_ERROR` | Body sai schema, thiếu `Idempotency-Key`, `reason` rỗng, consent không có trường nào, `draft_type` ngoài enum |
| 422 `BUSINESS_RULE_VIOLATION` (đầu ra AI lệch số) | Không trả mã lỗi; thay bằng mẫu theo luật, cờ `fallback_used` | BR-18, R-N-08 |
| 503 `AI_UNAVAILABLE` | 503 `AI_UNAVAILABLE` | AI quá thời gian, lỗi mạng hoặc response không hợp lệ |
| 422 `BUSINESS_RULE_VIOLATION` (cấu hình nới lỏng mức sàn, chứng từ) | Chưa có trong hợp đồng v0.2 | Endpoint cấu hình là lộ trình; chờ dev bổ sung mã |
| 409 `INVALID_STATE` (`CONSENT_VERSION_CONFLICT`) | 409 `STATE_CONFLICT` khi bổ sung kiểm phiên bản | V0.2 `PUT consent` cập nhật theo giá trị, không có `expected_version` |
| 409 `IDEMPOTENCY_CONFLICT` | 409 `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng request khác |

## Lịch sử thay đổi

| Ngày | Nội dung |
|---|---|
| Trước 19/12/2026 | Đặc tả endpoint nhóm `/auth`, `/roles`, `/accounts`, `/config`, `/consents`, `/audit-logs` theo thiết kế nghiệp vụ và bộ mã lỗi dùng chung. |
| 19/12/2026 | Viết lại theo mã nguồn Backend và hợp đồng v0.2; đổi đường dẫn theo bảng ánh xạ; thêm trạng thái triển khai. |
