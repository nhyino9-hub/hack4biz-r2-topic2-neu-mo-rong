# API Specification một trang — DOSANA

Trang này tóm tắt API của DOSANA cho MVP demo: backend FastAPI phục vụ frontend, AI service chỉ được backend gọi. Chi tiết đầy đủ ở `docs/specs/API_SPEC.md` (`develop`) và `backend/CONTRACT.md` v0.2 (`feat/p0-write-api-contract`); đặc tả nghiệp vụ đích theo module ở `docs/functions/*/06_api.md`.

**Quy ước chung**


| Mục | Quy ước |
|---|---|
| Base URL backend | `/api/*` và `/health`; frontend chỉ gọi backend, không gọi thẳng AI hay DB |
| AI service | `/v1/*` và `/health`; chỉ backend gọi, kèm header `X-Internal-API-Key` (thiếu/sai → 401) |
| Định danh demo | Header `X-Demo-Actor-Id`, `X-Demo-Role`; thiếu hoặc ngoài roster → 401 `ACTOR_REQUIRED` |
| API ghi | `Idempotency-Key` bắt buộc cho `submit`, `approve`, `reject`, `wait-confirmations`; `expected_version` cho `submit`, `approve`, `reject` |
| Dữ liệu | Tiền là số nguyên VND, không dùng `float`; timestamp ISO-8601 `+07:00`; mọi văn bản tự do qua `mask_text()` |
| Khung lỗi | API ghi: `{"detail": {"code", "message"}}`; API đọc giữ `{"detail": "..."}` |
| AI | Chỉ tư vấn: `advisory_only: true` kèm `disclaimer`; không tự thực thi, không tự gửi |


**Bảng endpoint**


| Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Đặc tả nghiệp vụ |
|---|---|---|---|---|---|
| **Hệ thống** | | | | | |
| `GET` | `/health` | Mọi vai trò | Kiểm tra backend sống | Đã có code | — |
| `GET` | `/health` (AI) | Backend | Kiểm tra AI service sống | Đã có code | — |
| **Đọc dữ liệu** | | | | | |
| `GET` | `/api/merchants` | Mọi vai trò | Liệt kê cửa hàng trong dữ liệu demo | Đã có code | F-01 |
| `GET` | `/api/merchants/{merchant_id}/dashboard` | Mọi vai trò | Tổng quan tiền, đối soát và hàng chờ duyệt | Đã có code | F-03 |
| `GET` | `/api/merchants/{merchant_id}/orders` | Mọi vai trò | Danh sách đơn kèm kết quả đối soát | Đã có code | F-02 |
| `GET` | `/api/orders/{order_id}` | Mọi vai trò | Chi tiết đơn, chứng từ và đề xuất hiện hành | Đã có code | F-04 |
| `GET` | `/api/merchants/{merchant_id}/audit-logs` | Mọi vai trò | Nhật ký kiểm toán cấp cửa hàng | Đã có code | F-09 |
| `GET` | `/api/merchants/{merchant_id}/consent` | Mọi vai trò | Đọc trạng thái đồng ý hai mục đích | Đã có code | F-10 |
| **Đề xuất và duyệt** | | | | | |
| `GET` | `/api/merchants/{merchant_id}/proposals` | Mọi vai trò | Danh sách đề xuất cho hàng chờ duyệt | Hợp đồng v0.2 | F-08 |
| `GET` | `/api/orders/{order_id}/proposals` | Mọi vai trò | Lịch sử đề xuất của một đơn | Hợp đồng v0.2 | F-04 |
| `POST` | `/api/orders/{order_id}/proposals` | `SUBMITTER` | Tạo đề xuất xử lý đơn lệch | Chỉ có trong API_SPEC; không dùng: engine tạo đề xuất (DC-04) | F-04 |
| `POST` | `/api/proposals/{action_id}/submit` | `SUBMITTER` | Nộp đề xuất, kiểm `expected_version` | Hợp đồng v0.2 | F-08 |
| `POST` | `/api/proposals/{action_id}/approve` | `APPROVER_L1`, `APPROVER_L2` | Duyệt đề xuất theo cấp | Hợp đồng v0.2 | F-08 |
| `POST` | `/api/proposals/{action_id}/reject` | `APPROVER_L1`, `APPROVER_L2` | Từ chối đề xuất, bắt buộc lý do | Hợp đồng v0.2 | F-08 |
| `POST` | `/api/proposals/{action_id}/send` | `APPROVER_L1`, `APPROVER_L2` | Gửi mô phỏng đề xuất đã duyệt, sang `SENT` | Đề xuất v0.3 | F-08 |
| `POST` | `/api/orders/{order_id}/wait-confirmations` | `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` | Ghi nhận chờ xác nhận cho đơn `IN_TRANSIT` | Hợp đồng v0.2 | F-02 |
| **Đồng ý** | | | | | |
| `PUT` | `/api/merchants/{merchant_id}/consent` | `APPROVER_L2` | Bật/tắt đồng ý theo từng mục đích | Hợp đồng v0.2 | F-10 |
| **AI** | | | | | |
| `POST` | `/api/orders/{order_id}/explain` | Mọi vai trò | Sinh giải thích AI cho một đơn | Hợp đồng v0.2 | F-05 |
| `POST` | `/api/orders/{order_id}/draft` | Mọi vai trò | Sinh nháp khiếu nại, hoàn tiền hoặc bút toán | Hợp đồng v0.2 | F-05 |
| `POST` | `/api/orders/{order_id}/vpbank-suggestion` | Mọi vai trò | Gợi ý dịch vụ VPBank cho cửa hàng | Hợp đồng v0.2 | F-06 |
| `POST` | `/v1/explain` (AI) | Backend | AI sinh giải thích; backend gọi nội bộ | Đã có code | F-05 |
| `POST` | `/v1/draft` (AI) | Backend | AI sinh nháp; backend gọi nội bộ | Đã có code | F-05 |
| `POST` | `/v1/vpbank-suggestion` (AI) | Backend | AI gợi ý VPBank; backend gọi nội bộ | Đã có code | F-06 |
| **Chạy hằng ngày và cảnh báo** | | | | | |
| `POST` | `/api/merchants/{merchant_id}/daily-runs` | `SUBMITTER` | Chạy đối soát hằng ngày theo `as_of_date` | Đề xuất v0.3 | F-28 |
| `GET` | `/api/merchants/{merchant_id}/alerts` | Mọi vai trò | Liệt kê cảnh báo cần xử lý | Đề xuất v0.3 | F-28 |
| `PATCH` | `/api/alerts/{alert_id}` | Mọi vai trò | Cập nhật trạng thái cảnh báo | Đề xuất v0.3 | F-28 |
| `GET` | `/api/merchants/{merchant_id}/daily-report` | Mọi vai trò | Báo cáo kết quả chạy hằng ngày | Đề xuất v0.3 | F-28 |
| **Demo** | | | | | |
| `GET` | `/api/demo-actors` | Mọi vai trò | Liệt kê tài khoản demo và vai trò | Hợp đồng v0.2 | — |
| `POST` | `/api/demo/reset` | Mọi vai trò | Khôi phục dữ liệu demo (P1) | Hợp đồng v0.2 | — |

Chú thích: `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5); "Mọi vai trò" = cả ba. `Đã có code` trên `develop`; `Hợp đồng v0.2` theo `backend/CONTRACT.md` v0.2 và `docs/specs/API_SPEC.md`, chưa code; `Đề xuất v0.3` theo quyết định 19/12/2026.

**Mã lỗi chính**


| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu/sai `X-Demo-Actor-Id` hoặc actor ngoài roster |
| 403 | `ROLE_FORBIDDEN` | Thiếu/sai `X-Demo-Role` hoặc không đủ quyền cho endpoint/cấp duyệt |
| 403 | `SELF_APPROVAL_FORBIDDEN`, `DUPLICATE_APPROVER` | Người sửa nháp/submitter tự duyệt; cùng người duyệt cả hai cấp |
| 403 | `CONSENT_REQUIRED`, `CONSENT_REVOKED` | Chưa bật hoặc đã thu hồi `ai_explanation` khi gọi `explain`/`draft` |
| 404 | `NOT_FOUND` | Không tồn tại, khác cửa hàng, hoặc demo endpoint khi tắt demo mode |
| 409 | `STATE_CONFLICT`, `PROPOSAL_STALE`, `ORDER_IN_TRANSIT_LOCKED`, `IDEMPOTENCY_CONFLICT` | Sai trạng thái; `stale`/`expected_version` lệch; khóa `IN_TRANSIT`; trùng khóa khác request |
| 422 | `VALIDATION_ERROR` | Schema sai, thiếu `Idempotency-Key`, `reason` rỗng, consent rỗng, `draft_type` ngoài enum |
| 503 | `AI_UNAVAILABLE` | AI quá hạn, lỗi mạng/5xx hoặc response không hợp lệ |
| 422 | `BUSINESS_RULE_VIOLATION`, `MASKING_FAILED` | Chỉ ở endpoint lộ trình (cấu hình, nạp tệp, sửa nháp, che dữ liệu); đề xuất bổ sung hợp đồng v0.3 |

Luật nghiệp vụ (số cấp duyệt, AI tự chạy, gửi, che dữ liệu) theo quyết định ngày 19/12/2026; chênh lệch với hợp đồng v0.2 xem `docs/review/doi_chieu_nhanh_2026-12-19.md`.
