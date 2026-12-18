# API Specification & Chốt khung dữ liệu JSON (Backend – AI – Frontend)

> **Dự án:** DOSANA — AI Merchant Revenue Assurance Agent (Hack4Biz 2026 · Vòng 2 · Đề tài 2 · Team NEU mở rộng)  
> **Phiên bản:** `v1.2` (đồng bộ hợp đồng Luồng 1 · Dual-Track Fast/Slow & RAG Ngăn 1) · **Cập nhật:** 18/12/2026  
> **Phụ trách nội bộ:** Huy (AI & Tích hợp) + Thịnh (Backend) · **Bên tiêu thụ:** Sơn (Frontend)  
> **Nguồn đối chiếu code:** [`backend/CONTRACT.md`](../../backend/CONTRACT.md), [`backend/app/api/schemas.py`](../../backend/app/api/schemas.py), [`backend/app/persistence/schema.sql`](../../backend/app/persistence/schema.sql), [`ai/app/api/schemas.py`](../../ai/app/api/schemas.py), [`frontend/src/domain/types.ts`](../../frontend/src/domain/types.ts)

---

## Phần 1 — Khung chuẩn API Spec (Template & Quy ước chung)

### 1.1 Kiến trúc ranh giới, Base URL & Bảo mật

```text
Browser ──► Frontend (Vercel · VITE_API_URL=/api)
                │  HTTP JSON (/api/*) — KHÔNG gọi thẳng AI hay DB
                ▼
            Backend  (FastAPI · B1 Read + B2 Write + B3 AI Bridge)
             ├──► Database (SQLite local / Neon Postgres prod)
             └──► AI Service (FastAPI trên Render · /v1/* · X-Internal-API-Key · timeout 65s)
```

| Dịch vụ | Base URL (Local) | Base URL (Production) | Prefix |
|---|---|---|---|
| **Backend API** | `http://127.0.0.1:8000` | `https://<backend-host>` (qua Vercel rewrite `/api/*`) | `/api/*` và `/health` |
| **AI Service** | `http://127.0.0.1:8001` | `https://<ai-host>.onrender.com` (`AI_URL`, nội bộ Backend gọi) | `/v1/*` và `/health` |

#### 1.1.1 Bảo mật, Xác thực nội bộ & Cô lập cửa hàng (BRD §10.7, RR-03)
- **Khóa truy cập nội bộ Backend ↔ AI (ASGI Fail-Closed — `401` trước `422`):** Mọi endpoint `/v1/*` của AI Service **bắt buộc** kiểm tra header `X-Internal-API-Key` khớp biến môi trường `AI_INTERNAL_KEY` (so sánh hằng thời gian `hmac.compare_digest`) ngay tại **ASGI Auth Middleware** trước khi Pydantic kiểm tra schema. Chế độ fail-closed: nếu `AI_INTERNAL_KEY` rỗng hoặc thiếu/sai header → trả ngay `401 Unauthorized` trước `422` (chỉ `GET /health` công khai). Thứ tự chặn lỗi cứng tại AI Service: **`401` (Auth) → `422` (Schema) → `403` (Consent) → `409` (Draft Lock)**. Quy tắc này ngăn chặn mọi lời gọi trực tiếp từ Internet vượt qua Consent Gate, bộ che PII hoặc Audit Log của Backend.
- **Cô lập dữ liệu theo cửa hàng (Merchant Scoping / RBAC):**
  - *Phạm vi MVP Demo:* Mọi request ghi (Nhóm B) và đọc chi tiết đơn/đề xuất phải kiểm tra `order_id` / `action_id` thuộc đúng `merchant_id` đang thao tác (qua ngữ cảnh phiên hoặc header `X-Merchant-Scope` + `X-Actor-Role`), trả `403 Forbidden` nếu chéo cửa hàng (chống IDOR).
  - *Phạm vi Production (lộ trình):* Thay thế bằng JWT/OAuth2 do VPBank cấp, nhúng `merchant_ids[]`, `actor_id` và `role` (`merchant_owner`, `accountant`, `rm_vpbank`).

### 1.2 Quy ước JSON, Thời gian, Timeout & Bất biến dữ liệu

1. **Định dạng chung:** Dùng `Content-Type: application/json; charset=utf-8` và đặt tên trường theo `snake_case`; không dùng dấu `/` ở cuối đường dẫn. Danh sách trả về **mảng JSON trần** (`[...]`); giá trị trống trả `null` (không trả `""` hoặc `0` giả). Toàn bộ request schema ở AI Service đặt `ConfigDict(extra="ignore")` để loại bỏ trường PII lạ ngay tại biên API.
   - **Ánh xạ `snake_case` (Backend/AI) → `camelCase` (Frontend `HttpAiAdvisorService`):**
     - `ExplanationResponse`: `what_happened` → `whatHappened`, `why` → `why`, `next_step` → `nextStep` (kèm `confidence`, `hypotheses`, `advisory_only`, `disclaimer`, `model`, `fallback_used`).
     - `VpbankSuggestionResponse`: `service` → `service`, `reason` → `reason`, `scope_note` → `scopeNote`, `fee_text` → `feeText`, `settlement_time_text` → `settlementTimeText`, `source_text` → `sourceText`.
2. **Tiền tệ VND:** Luôn là **số nguyên (`integer`)**, đơn vị VND, tuyệt đối không dùng `float`.
   - `open_exposure_vnd > 0`: cửa hàng còn **thiếu tiền phải thu** (sàn, cổng thanh toán hoặc đơn vị vận chuyển (ĐVVC) đang giữ).
   - `open_exposure_vnd < 0`: cửa hàng đang **giữ thừa tiền của khách** (thu trùng / hủy chưa hoàn → Ưu tiên #1 hoàn tiền).
   - `open_exposure_vnd == 0`: khớp (`NONE`), đang trong hạn (`IN_TRANSIT`), hoặc ngoại lệ sổ sách/điều tra không đổi tiền ngay.
3. **Ngày giờ & sắp xếp nhất quán trong Database:**
   - Ngày dự kiến tiền về dùng `YYYY-MM-DD` (`2026-09-14`).
   - Timestamp dùng chuẩn ISO-8601 với **một múi giờ lưu trữ duy nhất** trên toàn hệ thống (`+07:00` — `Asia/Ho_Chi_Minh`, gồm cả `store.py`, B2 write endpoints và frontend mock). **Cấm** trộn lẫn `+00:00`/`Z` với `+07:00` trong cùng cột `TEXT` (`at`, `created_at`), tránh làm sai thứ tự từ điển khi chạy `ORDER BY at DESC` trên `audit_logs` và `merchant_consents`.
4. **Cấm tuyệt đối PII:** Không bao giờ truyền, lưu log hoặc trả `customer_name`, `payer_name`, số điện thoại (SĐT), số tài khoản (STK) ngân hàng đầy đủ hay email khách hàng. Mọi chuỗi văn bản tự do — bao gồm `evidence[].summary` lẫn các trường ghi B2 (`note`, `draft_content`, `reason`) — đều phải đi qua `mask_text()` trước khi lưu DB hoặc gửi sang AI Service (chi tiết bộ lọc 2 lớp xem [`PROMPT_DOC.md`](PROMPT_DOC.md) §1.2 G2).
5. **Advisory-only:** Mọi phản hồi từ AI Service bắt buộc chứa `advisory_only: true` và `disclaimer`; hệ thống không tự hoàn tiền, không tự ghi sổ và không tự gửi khiếu nại.
6. **Ngưỡng Timeout lồng nhau, Dual-Track Fast/Slow & Quy ước 5 đường đi `(model, fallback_used)` (BE ↔ AI ↔ LLM):**
   - **AI Service → LLM Provider (Dual-Track + RAG Ngăn 1, trần `<= 25 giây`, `retries = 0`):** Kiến trúc tách 2 nhánh độc lập — **Track System 1 (Nhanh, `<= 5s`, `AI_FAST_MODEL`)** xử lý đơn rõ và chỉ **leo thang `System 1 → System 2`** khi `confidence < 0.65` hoặc ca mơ hồ (`<= min(18s, remaining)`); **Track System 2 (Sâu, `<= 20s`, `AI_SLOW_MODEL` + RAG Ngăn 1 `reconciliation_playbook.json`)** xử lý trực tiếp `/v1/draft`. Tổng ngân sách nội bộ bị kẹp cứng `[1..25]` giây (mặc định `25s`).
   - **Quy ước 5 đường đi cho `(model, fallback_used)` trên phản hồi AI:**

| Đường đi xử lý | Ngân sách (`retries = 0`) | `model` trả về | `fallback_used` |
|---|---|---|---|
| **1. Nhánh 0 xác định 0-LLM** (`/v1/explain` với `IN_TRANSIT` / `NONE`) | `< 5 ms` | `"deterministic-fast-path"` | `false` |
| **2. Track System 1 độc lập** (đơn rõ, không gọi System 2) | `<= 5 s` + Hậu kiểm `< 5 ms` | Giá trị `AI_FAST_MODEL` *(vd. `gemini-2.5-flash-lite` / `google/gemini-2.5-flash-lite`)* | `false` |
| **3. Track System 2 độc lập hoặc Leo thang `S1 → S2`** (`/v1/draft`, ca mơ hồ `/v1/explain` + RAG Ngăn 1) | `S2 <= 20 s` *(hoặc `S1 <= 5 s` + `S2 <= 18 s`)* | Giá trị `AI_SLOW_MODEL` *(vd. `gemini-3.5-flash-lite` / `google/gemini-2.5-flash`)* | `false` |
| **4. Chế độ giả lập (`AI_PROVIDER=mock`)** | `< 10 ms` | `"mock"` | `false` |
| **5. Sự cố / Quá hạn `25s` / Chặn tiêm lệnh (`Noul >= 0.75`) / Trượt hậu kiểm cứng** | Trả ngay khi chạm ngưỡng | `"deterministic-fallback"` | `true` |

   - **Backend → AI Service:** HTTP timeout đặt **65 giây** để hấp thụ thời gian khởi động nguội (cold-start 30–60s) trên Render. Nếu AI Service quá 65s không phản hồi, Backend trả `504 Gateway Timeout`; nếu lỗi kết nối hoặc AI trả `502`/`503`, Backend ánh xạ sang `503 Service Unavailable` với thông báo tiếng Việt thân thiện.
7. **Quy chuẩn mã lỗi HTTP (FastAPI `{"detail": "..."}`):**

| HTTP Status | Ngữ nghĩa chuẩn | Ghi chú áp dụng *(xem payload cụ thể ở Mẫu 2.6)* |
|---|---|---|
| `200 OK` | Thành công (đọc, cập nhật, duyệt, suy luận AI) | Trả JSON đúng schema |
| `201 Created` | Tạo mới tài nguyên thành công | Áp dụng cho tạo đề xuất (`POST /proposals`) |
| `400 Bad Request` | Vi phạm quy tắc nghiệp vụ đầu vào | Vd. Maker tự duyệt hoặc người duyệt cấp 2 trùng cấp 1 |
| `401 Unauthorized` | Thiếu, sai hoặc chưa cấu hình khóa nội bộ | ASGI middleware kiểm `X-Internal-API-Key` **trước** `422` trên mọi `/v1/*` (fail-closed khi `AI_INTERNAL_KEY` rỗng) |
| `403 Forbidden` | Thiếu sự đồng ý (Consent Gate) hoặc sai phạm vi cửa hàng | Fail-closed: `consent_status` là `REVOKED`/`PENDING` (bất kể boolean) hoặc `effective_ai_consent != true` |
| `404 Not Found` | Không tìm thấy tài nguyên | Sai `merchant_id`, `order_id`, hoặc `action_id` |
| `409 Conflict` | Xung đột trạng thái hoặc bị khóa cứng | Vd. khiếu nại/soạn nháp cho `IN_TRANSIT`/`NONE`, tạo trùng đề xuất đang mở, sai `action_type`/`draft_type`, duyệt đề xuất đã đóng |
| `422 Unprocessable Entity` | Sai schema hoặc giá trị rỗng sau chuẩn hóa | Thiếu trường bắt buộc, sai enum, `approver_name`/`reason` chỉ có khoảng trắng (chạy sau `401` Auth tại AI Service) |
| `503 Service Unavailable` | Database chưa khởi tạo hoặc AI Service mất kết nối | Chưa chạy pipeline khởi tạo DB, hoặc lỗi mạng/502/503 từ AI |
| `504 Gateway Timeout` | AI Service vượt ngưỡng chờ `65s` | Render cold-start quá hạn |

### 1.3 Bảng Enum chuẩn dùng chung (Backend – AI – Frontend)

| Kiểu | Giá trị hợp lệ |
|---|---|
| `BusinessType` | `"company"` \| `"household"` |
| `AgeingBucket` | `"0-7"` \| `"8-14"` \| `"15-30"` \| `">30"` *(thứ tự cố định, không sort theo chữ cái)* |
| `NonRevenueKind` | `"interest"` \| `"account_fee"` \| `"owner_capital"` |
| `OrderPriority` | `"P1"` \| `"P2"` \| `"P3"` \| `"NONE"` |
| `ApprovalLevel` | `0` \| `1` \| `2` *(`2` khi `abs(open_exposure_vnd) > 1_000_000` hoặc `changes_books == true`)* |
| `ApprovalStatus` | `"NONE"` \| `"PROPOSED"` \| `"PENDING_APPROVAL"` \| `"APPROVED"` \| `"REJECTED"` |
| `ConsentStatus` | `"GRANTED"` \| `"PENDING"` \| `"REVOKED"` |
| `ConsentPurposeKey` | `"vpbank_sharing"` \| `"ai_explanation"` |
| `EvidenceSource` | `"OMS"` \| `"Payment"` \| `"Refund"` \| `"COD"` \| `"Settlement"` \| `"BankStatement"` \| `"GL"` \| `"Ticket"` |
| `DraftType` | `"claim"` \| `"refund"` \| `"journal"` |
| `ConfidenceLevel` | `"high"` \| `"medium"` \| `"low"` *(quy đổi từ `confidence`: `>= 0.75 → "high"`, `0.45 <= c < 0.75 → "medium"`, `< 0.45 → "low"`)* |
| `ProposalActionType` | `"claim"` \| `"refund"` \| `"journal"` \| `"investigate"` *(`investigate` dùng cho ngoại lệ `exposure == 0 & changes_books == false` như `TRANSFER_UNMATCHED`)* |
| `VpbankServiceName` | `"MerchantQR"` \| `"POS/SmartPOS"` \| `"SoftPOS"` \| `"EcomPay"` |

---

### 1.4 Danh mục Endpoint chốt (Contract Matrix)

#### Nhóm A — Backend Read API (B1 — Đã triển khai trên `develop`)

> Chi tiết cấu trúc toàn bộ schema B1 xem [`backend/CONTRACT.md`](../../backend/CONTRACT.md) (mục 12).

| Method & Path | Response Schema | Lỗi chính | Trạng thái |
|---|---|---|---|
| `GET /health` | `{"status": "ok"}` | — | Đã chạy |
| `GET /api/merchants` | `Merchant[]` | `503` | Đã chạy |
| `GET /api/merchants/{merchant_id}/dashboard` | `MerchantDashboard` | `404`, `503` | Đã chạy |
| `GET /api/merchants/{merchant_id}/orders` | `OrderSummary[]` | `404`, `503` | Đã chạy |
| `GET /api/orders/{order_id}` | `OrderDetail` | `404`, `503` | Đã chạy |
| `GET /api/merchants/{merchant_id}/audit-logs` | `AuditLogEntry[]` | `404`, `503` | Đã chạy |
| `GET /api/merchants/{merchant_id}/consent` | `MerchantConsent` | `404`, `503` | Đã chạy |

> **Đồng bộ schema B1 mở rộng cho B2/B3 (tương thích ngược):**
> - `OrderEvidence`: Backend bổ sung 2 trường tùy chọn `amount_vnd: int | null = None` và `mismatch: bool | null = None` khớp `frontend/src/domain/types.ts`, đồng thời nâng cấp `backend/app/persistence/queries.py` xuất đủ ngữ cảnh hãng/vận đơn thay vì chuỗi rút gọn.
> - `OrderDetail`: Bổ sung trường tùy chọn `active_proposal: ActionProposalResponse | null = None` để màn `SC-3` biết ngay `action_id` và trạng thái đề xuất hiện hành.
> - `GET /api/merchants/{merchant_id}/consent`: Khi `merchant_id` hợp lệ nhưng bảng `merchant_consents` chưa có bản ghi nào, trả `200 OK` mặc định `status: "PENDING"` với `purposes: {"vpbank_sharing": false, "ai_explanation": false}` (fail-closed, không gây `404` trên màn Consent).
> - `AuditLogEntry`: Đổi `order_id` thành `str | null` để hỗ trợ các bản ghi nhật ký cấp cửa hàng (ví dụ bật/tắt Consent không gắn riêng một đơn hàng).

#### Nhóm B — Backend Write & Proposal Read API (B2 — Hợp đồng Backend – Frontend)

| Method & Path | Mục đích | Request Body | Response | Lỗi chính |
|---|---|---|---|---|
| `GET /api/merchants/{merchant_id}/proposals` | Tải danh sách đề xuất cho hàng chờ duyệt (`SC-4`); hỗ trợ `?status=&order_id=` | — | `ActionProposalResponse[]` (`200`) | `404`, `503` |
| `GET /api/orders/{order_id}/proposals` | Xem lịch sử đề xuất của 1 đơn hàng (`SC-3`) | — | `ActionProposalResponse[]` (`200`) | `404`, `503` |
| `POST /api/orders/{order_id}/proposals` | Maker lập đề xuất xử lý đơn lệch *(hỗ trợ header `Idempotency-Key`)* | `CreateProposalRequest` | `ActionProposalResponse` (`201`) | `404`, `409`, `422` |
| `POST /api/proposals/{action_id}/approve` | Checker duyệt cấp 1 hoặc cấp 2 | `ApprovalDecisionRequest` | `ActionProposalResponse` (`200`) | `400`, `404`, `409`, `422` |
| `POST /api/proposals/{action_id}/reject` | Checker từ chối đề xuất (ở `PROPOSED` hoặc `PENDING_APPROVAL`) | `RejectDecisionRequest` | `ActionProposalResponse` (`200`) | `404`, `409`, `422` |
| `POST /api/merchants/{merchant_id}/consent` | Bật/tắt Consent theo từng mục đích hoặc ký lại sau thu hồi | `UpdateConsentRequest` | `MerchantConsent` (`200`) | `404`, `422` |

**Quy tắc chuyển trạng thái & bảo vệ bắt buộc ở Nhóm B:**
1. **Chống trùng đề xuất & Idempotency:** Chỉ cho phép `POST /proposals` khi đơn đang có trạng thái `NONE` hoặc `REJECTED` (và `root_cause_code` không phải `IN_TRANSIT`/`NONE`). Nếu đơn đã có đề xuất ở `PROPOSED`, `PENDING_APPROVAL`, hoặc `APPROVED` → trả `409 Conflict` (bảo vệ ở tầng DB bằng `UNIQUE` partial index).
2. **Khớp `action_type` với bản chất đơn:** `claim` đòi `open_exposure_vnd > 0`; `refund` đòi `open_exposure_vnd < 0`; `journal` đòi `changes_books == true`; `investigate` dùng cho ngoại lệ có `open_exposure_vnd == 0` và `changes_books == false` (vd. `TRANSFER_UNMATCHED`). Sai điều kiện → trả `409 Conflict`.
3. **Phân tách Maker–Checker & Chuẩn hóa tên:**
   - Thuật toán `same_approver(a, b)` ở Backend phải khớp 100% với `frontend/src/domain/approval.ts`: chuẩn hóa Unicode `NFC` → xóa ký tự định dạng ẩn `\p{Cf}` (như `U+200B`) → `trim` → gộp khoảng trắng liên tiếp → chữ thường locale tiếng Việt. Nếu tên rỗng sau chuẩn hóa → trả `422`.
   - Tại `/approve`: chặn cả **Maker tự duyệt** (`same_approver(maker_name, approver_name)`) lẫn **người duyệt cấp 2 trùng người duyệt cấp 1** (`same_approver(approver_1_name, approver_2_name)`) bằng `400 Bad Request`.
   - Chặn duyệt khi `approval_level not in (1, 2)` (`409`). Dùng cập nhật nguyên tử (optimistic lock `UPDATE ... WHERE action_id = ? AND status = ?`) để chống ghi đè khi 2 người bấm duyệt đồng thời.
   - Khi cập nhật `reconciliation_results.approval_status`, bắt buộc lọc đủ khóa phức hợp `WHERE order_id = ? AND rule_version = ? AND as_of_date = ?`.
4. **Từ chối ở `PENDING_APPROVAL`:** `POST /reject` bắt buộc `approver_name` và `reason` không rỗng (`422`), giữ nguyên dấu `approver_1_name`/`approver_1_at` đã duyệt trước đó, đặt `status = "REJECTED"` trên cả `action_proposals` lẫn `reconciliation_results`, và ghi `audit_logs`.
5. **Consent đa mục đích không khóa nhầm (nhóm API B2 bổ sung `purposes` vào `MerchantConsent`):**
   - `MerchantConsent` giữ nguyên 4 trường gốc `{representative_name, purpose, status, at}` và bổ sung `purposes: {"vpbank_sharing": boolean, "ai_explanation": boolean}`.
   - Khi tắt riêng `ai_explanation` trong khi `vpbank_sharing` vẫn `true`, `status` tổng giữ `"GRANTED"` (chỉ đặt `"REVOKED"` khi cả 2 mục đích đều `false` hoặc người dùng thu hồi toàn bộ hồ sơ). Gửi lại `POST /consent` với `granted: true` luôn được phép để ký lại sau khi thu hồi.

**Schema JSON chi tiết Nhóm B:**

```json
// POST /api/orders/{order_id}/proposals — CreateProposalRequest
{
  "maker_name": "string (bắt buộc, không rỗng sau chuẩn hóa)",
  "action_type": "claim | refund | journal | investigate",
  "note": "string | null (tùy chọn, Backend chạy mask_text() trước khi lưu)",
  "draft_content": "string | null (tùy chọn, bản nháp từ AI đã chỉnh sửa & chạy mask_text())"
}

// POST /api/proposals/{action_id}/approve — ApprovalDecisionRequest
{
  "approver_name": "string (bắt buộc; phải khác maker_name và nếu cấp 2 phải khác approver_1_name)",
  "note": "string | null (Backend chạy mask_text())"
}

// POST /api/proposals/{action_id}/reject — RejectDecisionRequest
{
  "approver_name": "string (bắt buộc)",
  "reason": "string (bắt buộc, không rỗng sau trim; Backend chạy mask_text())"
}

// ActionProposalResponse (amount_vnd mang dấu nguyên bản theo open_exposure_vnd)
{
  "action_id": "string",
  "order_id": "string",
  "merchant_id": "string",
  "root_cause_code": "string",
  "action_type": "claim | refund | journal | investigate",
  "amount_vnd": 0,
  "owner_team": "string",
  "approval_level": 1,
  "changes_books": false,
  "status": "PROPOSED | PENDING_APPROVAL | APPROVED | REJECTED",
  "maker_name": "string",
  "note": "string | null",
  "draft_content": "string | null",
  "approver_1_name": "string | null",
  "approver_1_at": "ISO-8601 (+07:00) | null",
  "approver_2_name": "string | null",
  "approver_2_at": "ISO-8601 (+07:00) | null",
  "rejected_by": "string | null",
  "rejection_reason": "string | null",
  "source_record_ids": ["string"],
  "created_at": "ISO-8601 (+07:00)"
}

// POST /api/merchants/{merchant_id}/consent — UpdateConsentRequest
{
  "representative_name": "string (bắt buộc)",
  "purpose_key": "vpbank_sharing | ai_explanation",
  "granted": true
}

// MerchantConsent (phản hồi GET & POST /consent)
{
  "representative_name": "string",
  "purpose": "string",
  "status": "GRANTED | PENDING | REVOKED",
  "at": "ISO-8601 (+07:00)",
  "purposes": {
    "vpbank_sharing": true,
    "ai_explanation": true
  }
}
```

##### Yêu cầu Migration Database (B2 & B3 trên `backend/app/persistence/schema.sql` và `store.py`)
1. **`action_proposals`:** Thêm các cột `action_type`, `maker_name`, `note`, `draft_content`, `approver_1_name`, `approver_1_at`, `approver_2_name`, `approver_2_at`, `rejected_by`, `rejection_reason`; thêm `UNIQUE` partial index trên `(order_id) WHERE status IN ('PROPOSED', 'PENDING_APPROVAL', 'APPROVED')`; **sửa `store.py` không chạy `DELETE FROM action_proposals`** khi chạy lại pipeline B1 (bảo toàn toàn bộ lịch sử đề xuất/duyệt B2).
2. **`merchant_consents`:** Thêm cột `purposes_json TEXT` để lưu trạng thái độc lập cho `vpbank_sharing` và `ai_explanation`.
3. **`audit_logs`:** Chuyển cột `order_id` sang `TEXT NULL` để ghi vết sự kiện cấp cửa hàng (như cấp/thu hồi Consent).
4. **`ai_analyses`:** Thêm các cột `analysis_type TEXT NOT NULL`, `draft_type TEXT`, `rule_version TEXT NOT NULL`, `as_of_date TEXT NOT NULL` và index khóa cache `(order_id, analysis_type, draft_type, rule_version, as_of_date)`.

#### Nhóm C — Backend ↔ AI Bridge API (B3 — Hợp đồng Backend – AI – Frontend)

> **Đồng bộ hợp đồng Luồng 1 trên `ai/` (v1.2 · `AD-1`, `AD-2`, `AD-4`, `AD-9`, `AD-10`):**
> - Toàn bộ request schema kế thừa `ConsentFields` (`consent_granted`, `consent_ai_granted`, `consent_vpbank_granted`, `consent_status`) với `ConfigDict(extra="ignore")` để loại khóa PII lạ ngay tại biên API, đồng thời bổ sung trường tùy chọn `contributing_signals`, `fees`, `evidence`, ... (mặc định `None`/`[]` tương thích ngược payload 8 trường).
> - ASGI Auth middleware kiểm tra `X-Internal-API-Key` trả `401` **trước** `422` (fail-closed khi `AI_INTERNAL_KEY` rỗng); Consent Gate đa mục đích trả `403` khi `consent_status in ("REVOKED", "PENDING")` hoặc `effective_ai_consent != true`.
> - Luồng 1 vận hành **Dual-Track Fast/Slow + RAG Ngăn 1 (`reconciliation_playbook.json`)**: `ExplanationResponse` bổ sung `confidence`, `hypotheses[]`, và mọi AI response trả đủ phong bì `{advisory_only, disclaimer, model, fallback_used}` theo bảng 5 đường đi ở §1.2.6.

| Layer | Method & Path | Request Schema | Response Schema | Lỗi chính |
|---|---|---|---|---|
| **FE → BE** | `POST /api/orders/{order_id}/explain` | `{}` *(hoặc `{"force_refresh": true}` để bỏ qua bản lưu sẵn trong `ai_analyses`)* | `ExplanationResponse` | `403`, `404`, `503`, `504` |
| **FE → BE** | `POST /api/orders/{order_id}/draft` | `{"draft_type": "claim" \| "refund" \| "journal", "force_refresh"?: boolean}` | `DraftResponse` | `403`, `404`, `409`, `503`, `504` |
| **FE → BE** | `POST /api/orders/{order_id}/vpbank-suggestion` | `{}` *(hoặc `{"force_refresh": true}`)* | `VpbankSuggestionResponse` | `403`, `404`, `503`, `504` |
| **BE → AI** | `GET /health` | — | `{"status": "ok"}` | — |
| **BE → AI** | `POST /v1/explain` *(header `X-Internal-API-Key`)* | `OrderAdvisoryRequest` | `ExplanationResponse` | `401`, `403`, `422` |
| **BE → AI** | `POST /v1/draft` *(header `X-Internal-API-Key`)* | `DraftRequest` | `DraftResponse` | `401`, `403`, `409`, `422` |
| **BE → AI** | `POST /v1/vpbank-suggestion` *(header `X-Internal-API-Key`)* | `OrderAdvisoryRequest` | `VpbankSuggestionResponse` | `401`, `403`, `422` |

**Quy tắc Consent & Cache bắt buộc tại Backend Bridge (B3) & AI Service:**
- **Thứ tự chặn sớm tại Backend:** Trước khi đọc cache `ai_analyses` hoặc gọi AI Service, Backend bắt buộc kiểm tra: (1) tồn tại đơn (`404`) và đúng phạm vi cửa hàng (`403`), (2) **Consent Gate** (`ai_explanation == true` cho `/explain`, `/draft` và `/vpbank-suggestion` vì cả 3 đều gửi số liệu đơn sang LLM; riêng hành động gửi thông tin quan tâm sang VPBank đòi hỏi thêm `vpbank_sharing == true`), (3) **chặn cứng `IN_TRANSIT` / `NONE` / sai `draft_type` trả `409` ngay tại Backend** cho `/draft` (tránh chờ cold-start Render 60s).
- **Quy tắc Consent đa mục đích tại AI Service (`AD-2`, fail-closed):** Thứ tự cứng **`401` (Auth) → `422` (Schema) → `403` (Consent) → `409` (Draft Lock)**. Nếu `consent_status in ("REVOKED", "PENDING")` → trả `403` bất kể giá trị boolean. Với Luồng 1, yêu cầu `effective_ai_consent == true` (tính bằng `consent_ai_granted` nếu khác `null`, ngược lại `consent_granted` nếu khác `null`, ngược lại `false`).
- **Kiểm tra lại Consent sau khi AI trả về (chống thu hồi giữa chừng):** Sau khi AI Service trả phản hồi, Backend kiểm tra lại `ai_explanation == true` trước khi ghi bảng `ai_analyses` và trả `200 OK`; nếu đã bị thu hồi trong lúc LLM đang chạy → hủy lưu và trả `403 Forbidden`.

**Schema JSON formal Nhóm C:**

```json
// OrderAdvisoryRequest (BE → AI; ConfigDict(extra="ignore") loại bỏ khóa PII lạ)
{
  "order_id": "string (bắt buộc)",
  "merchant_id": "string (bắt buộc)",
  "channel_code": "string (bắt buộc)",
  "method_code": "string | null (vd. 'COD', 'QR', 'CARD' — dùng nhận diện đơn WEB+COD)",
  "root_cause_code": "string (bắt buộc)",
  "contributing_signals": ["string (tùy chọn, mặc định [] — tín hiệu đối soát phụ giúp phát hiện ca mơ hồ)"],
  "open_exposure_vnd": 0,
  "changes_books": false,
  "approval_level": 1,
  "consent_granted": "boolean | null (mặc định null; fallback tương thích ngược cho consent_ai_granted)",
  "consent_ai_granted": "boolean | null (mặc định null; ưu tiên hơn consent_granted)",
  "consent_vpbank_granted": "boolean | null (mặc định null)",
  "consent_status": "GRANTED | PENDING | REVOKED | null (REVOKED/PENDING luôn trả 403 fail-closed)",

  "order_time": "ISO-8601 (+07:00) | null",
  "gmv_vnd": 0,
  "seller_basis_vnd": 0,
  "customer_payable_vnd": 0,
  "fees": {
    "processing_fee_vnd": 0,
    "commission_vnd": 0,
    "withholding_vnd": 0,
    "shipping_merchant_vnd": 0
  },
  "contractual_net_vnd": "integer | null (null khi chưa capture hoặc rail_assumption=true)",
  "estimated_net_vnd": "integer | null (chỉ có khi rail_assumption=true)",
  "rail_assumption": false,
  "expected_payout_date": "YYYY-MM-DD | null",
  "owner_team": "string | null",
  "evidence": [
    {
      "source": "OMS | Payment | Refund | COD | Settlement | BankStatement | GL | Ticket",
      "record_id": "string",
      "summary": "string (BẮT BUỘC đã chạy mask_text(), 0 PII)",
      "amount_vnd": "integer | null",
      "mismatch": "boolean | null"
    }
  ]
}

// DraftRequest (BE → AI — kế thừa toàn bộ OrderAdvisoryRequest + trường draft_type)
{
  "...OrderAdvisoryRequest": "...",
  "draft_type": "claim | refund | journal"
}

// ExplanationResponse (AI → BE → FE)
{
  "what_happened": "string",
  "why": "string",
  "next_step": "string",
  "confidence": "high | medium | low",
  "hypotheses": [
    {
      "statement": "string (rỗng [] với đơn rõ; có giả thuyết khi leo thang S1 -> S2 cho ca mơ hồ)",
      "evidence_ids": ["string (phải tồn tại trong evidence[].record_id)"],
      "confidence": "high | medium | low"
    }
  ],
  "advisory_only": true,
  "disclaimer": "string",
  "model": "string (5 đường đi: 'deterministic-fast-path' | AI_FAST_MODEL | AI_SLOW_MODEL | 'mock' | 'deterministic-fallback')",
  "fallback_used": false
}

// DraftResponse (AI → BE → FE)
{
  "draft_type": "claim | refund | journal",
  "content": "string",
  "advisory_only": true,
  "disclaimer": "string",
  "model": "string",
  "fallback_used": false
}

// VpbankSuggestionResponse (AI → BE → FE)
{
  "service": "MerchantQR | POS/SmartPOS | SoftPOS | EcomPay",
  "reason": "string",
  "scope_note": "string | null",
  "fee_text": "string",
  "settlement_time_text": "string",
  "source_text": "string",
  "advisory_only": true,
  "disclaimer": "string",
  "model": "string",
  "fallback_used": false
}
```

---

## Phần 2 — 1 Mẫu thật hoàn chỉnh (Ca demo `ORD-00047` · `MCH-018`)

> Dữ liệu thật lấy từ [`frontend/public/mock/orders/ORD-00047.json`](../../frontend/public/mock/orders/ORD-00047.json) (khớp công thức `backend/CONTRACT.md`: `customer_payable = 411.000 + 25.000 = 436.000 ₫`; `processing_fee = 17.540 ₫`; `contractual_net = 436.000 - 17.540 = 418.460 ₫`; `expected_payout_date = 2026-09-14`; quá hạn sau ân hạn `2026-09-15` so với mốc chốt `2026-12-02`).

### Mẫu 2.1 — Frontend đọc chi tiết đơn: `GET /api/orders/ORD-00047`

**Response `200 OK`:**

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
      "source": "Payment",
      "record_id": "PAY-000045",
      "summary": "JNT thu hộ COD 436.000 ₫, trạng thái collected_by_carrier.",
      "amount_vnd": 436000
    },
    {
      "source": "COD",
      "record_id": "SHP-000003",
      "summary": "Vận đơn JNT00000002, phí hãng 17.540 ₫, hạn nộp 2026-09-14, vẫn pending.",
      "amount_vnd": 418460,
      "mismatch": true
    },
    {
      "source": "GL",
      "record_id": "JNL-00047",
      "summary": "Đã ghi phí 17.540 ₫; công nợ còn mở 418.460 ₫, chưa có tiền về.",
      "amount_vnd": 418460,
      "mismatch": true
    }
  ]
}
```

### Mẫu 2.2 — Backend gọi AI giải thích đơn: `POST /v1/explain` (nội bộ sau `POST /api/orders/ORD-00047/explain`)

**Request BE → AI (`POST {AI_URL}/v1/explain`, kèm header `X-Internal-API-Key`):**
*(Kế thừa đầy đủ các trường tài chính và trọn vẹn 4 chứng từ `[OMS] ORD-00047`, `[Payment] PAY-000045`, `[COD] SHP-000003`, `[GL] JNL-00047` từ Mẫu 2.1 sau khi chạy `mask_text()`, bổ sung các trường ngữ cảnh B3 sau:)*

```json
{
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "channel_code": "WEB",
  "method_code": "COD",
  "root_cause_code": "COD_NOT_REMITTED",
  "contributing_signals": [],
  "open_exposure_vnd": 418460,
  "changes_books": false,
  "approval_level": 1,
  "consent_granted": true,
  "consent_ai_granted": true,
  "consent_vpbank_granted": true,
  "consent_status": "GRANTED",
  "rail_assumption": false,
  "estimated_net_vnd": null
}
```

**Response `200 OK` (AI → BE → FE — Track System 1 độc lập cho đơn rõ; ca mơ hồ leo thang `S1 → S2` sẽ trả `AI_SLOW_MODEL` kèm `hypotheses[]`):**

```json
{
  "what_happened": "Đơn ORD-00047 (kênh WEB) đang thiếu 418.460 ₫ chưa về so với số thực nhận theo hợp đồng 418.460 ₫ (khách trả 436.000 ₫, trừ phí hãng JNT 17.540 ₫).",
  "why": "Nguyên nhân đối soát là COD_NOT_REMITTED: JNT đã thu hộ COD 436.000 ₫ (PAY-000045), vận đơn SHP-000003 có hạn nộp 2026-09-14 (qua ân hạn 1 ngày làm việc) nhưng trạng thái vẫn pending và sổ công nợ JNL-00047 chưa ghi nhận tiền về.",
  "next_step": "Soạn bản nháp khiếu nại đòi 418.460 ₫ gửi hãng vận chuyển JNT (đội phụ trách: carrier_ops), đính kèm chứng từ PAY-000045, SHP-000003, JNL-00047 và trình duyệt cấp 1 (giá trị <= 1.000.000 ₫ và không sửa sổ).",
  "confidence": "high",
  "hypotheses": [],
  "advisory_only": true,
  "disclaimer": "Nội dung AI chỉ mang tính đề xuất tham khảo — cần con người kiểm tra và phê duyệt trước khi thực hiện.",
  "model": "gemini-2.5-flash-lite",
  "fallback_used": false
}
```

### Mẫu 2.3 — Soạn nháp khiếu nại: `POST /api/orders/ORD-00047/draft` → `POST /v1/draft` (Track System 2 trực tiếp + RAG Ngăn 1)

**Request FE → BE:**

```json
{
  "draft_type": "claim"
}
```

**Response `200 OK`:**

```json
{
  "draft_type": "claim",
  "content": "Tiêu đề: [Khiếu nại đối soát] Đơn ORD-00047 — ĐVVC chưa chuyển tiền COD (WEB)\n\nKính gửi: Bộ phận hỗ trợ đối soát đối tác vận chuyển JNT,\n\nCửa hàng MCH-018 đề nghị kiểm tra và hoàn tất chuyển tiền thu hộ COD quá hạn của đơn ORD-00047 (ngày đặt 2026-09-02, giao 2026-09-03):\n- Khách hàng đã thanh toán COD: 436.000 ₫\n- Phí vận chuyển/thu hộ theo hợp đồng: 17.540 ₫\n- Thực nhận theo hợp đồng cần chi trả: 418.460 ₫\n- Hạn dự kiến nộp tiền: 2026-09-14 (đã quá hạn + ân hạn 1 ngày làm việc)\n\nChứng từ đối chiếu (mã bản ghi hệ thống, không chứa PII):\n- [OMS] ORD-00047\n- [Payment] PAY-000045 (436.000 ₫ — collected_by_carrier)\n- [COD] SHP-000003 (vận đơn JNT00000002 — pending, 418.460 ₫)\n- [GL] JNL-00047 (công nợ còn mở 418.460 ₫)\n\nĐề nghị đối tác kiểm tra bảng kê và chuyển bổ sung đúng khoản 418.460 ₫.",
  "advisory_only": true,
  "disclaimer": "Nội dung AI chỉ mang tính đề xuất tham khảo — cần con người kiểm tra và phê duyệt trước khi thực hiện.",
  "model": "gemini-3.5-flash-lite",
  "fallback_used": false
}
```

### Mẫu 2.4 — Gợi ý dịch vụ VPBank (tuân thủ quy tắc R4 — xem [`PROMPT_DOC.md`](PROMPT_DOC.md) §1.2 G5): `POST /api/orders/ORD-00047/vpbank-suggestion`

**Response `200 OK`:**

```json
{
  "service": "MerchantQR",
  "reason": "Đơn ORD-00047 thu hộ COD qua ĐVVC JNT đang bị chậm nộp 418.460 ₫. Với phần doanh thu website, tại quầy và chuyển khoản của cửa hàng MCH-018, có thể cân nhắc VPBank MerchantQR để gắn mã đơn vào giao dịch và tiền về thẳng tài khoản.",
  "scope_note": "Áp dụng cho doanh thu web, tại quầy và chuyển khoản của cửa hàng (ngân hàng chỉ hỗ trợ gói bằng chứng, không thay thế trực tiếp luồng thu hộ COD của ĐVVC).",
  "fee_text": "VietQR Pay 0,3% · VietQR Global 0,6% (chưa VAT; áp dụng cho giao dịch VietQR, không áp dụng cho QR thẻ quốc tế)",
  "settlement_time_text": "Cần VPBank xác nhận [GIẢ ĐỊNH — biểu phí 01/08/2026 không nêu SLA]",
  "source_text": "Nguồn: Biểu phí dịch vụ chấp nhận thanh toán VPBank hiệu lực 01/08/2026.",
  "advisory_only": true,
  "disclaimer": "Nội dung AI chỉ mang tính đề xuất tham khảo — không tự đăng ký, không tự gửi thông tin sang VPBank khi chưa có đồng ý.",
  "model": "gemini-2.5-flash",
  "fallback_used": false
}
```

### Mẫu 2.5 — Lập đề xuất & Phê duyệt (Maker–Checker cấp 1 cho `ORD-00047`)

**1) Maker tạo đề xuất — `POST /api/orders/ORD-00047/proposals`:**

```json
// Request
{
  "maker_name": "Kế toán A (demo)",
  "action_type": "claim",
  "note": "Quá hạn nộp COD JNT từ 2026-09-14, đủ 4 chứng từ.",
  "draft_content": null
}

// Response 201 Created
{
  "action_id": "ACT-20261217-0001",
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "root_cause_code": "COD_NOT_REMITTED",
  "action_type": "claim",
  "amount_vnd": 418460,
  "owner_team": "carrier_ops",
  "approval_level": 1,
  "changes_books": false,
  "status": "PROPOSED",
  "maker_name": "Kế toán A (demo)",
  "note": "Quá hạn nộp COD JNT từ 2026-09-14, đủ 4 chứng từ.",
  "draft_content": null,
  "approver_1_name": null,
  "approver_1_at": null,
  "approver_2_name": null,
  "approver_2_at": null,
  "rejected_by": null,
  "rejection_reason": null,
  "source_record_ids": ["ORD-00047", "PAY-000045", "SHP-000003", "JNL-00047"],
  "created_at": "2026-12-17T09:15:00+07:00"
}
```

**2) Checker duyệt cấp 1 — `POST /api/proposals/ACT-20261217-0001/approve`:**
*(Vì `approval_level == 1` và `Chủ shop B (demo)` khác `Kế toán A (demo)` nên chốt `APPROVED` ngay; với `approval_level == 2` sẽ chuyển sang `PENDING_APPROVAL` chờ người duyệt thứ 2. Các trường không liệt kê bên dưới giữ nguyên như phản hồi tạo mới ở Bước 1:)*

```json
// Request
{
  "approver_name": "Chủ shop B (demo)",
  "note": "Đã đối chiếu vận đơn SHP-000003, đồng ý gửi khiếu nại."
}

// Response 200 OK (các trường cập nhật)
{
  "action_id": "ACT-20261217-0001",
  "status": "APPROVED",
  "approver_1_name": "Chủ shop B (demo)",
  "approver_1_at": "2026-12-17T09:20:00+07:00"
}
```

### Mẫu 2.6 — Các mã lỗi bảo vệ bắt buộc (Negative Cases để QA kiểm chứng)

| Tình huống | Endpoint & Input | HTTP Status | Response Body |
|---|---|---|---|
| **Khóa cứng `IN_TRANSIT`** (`ORD-02186`) | `POST /api/orders/ORD-02186/draft` với `{"draft_type": "claim"}` | `409 Conflict` | `{"detail": "Đơn đang trong hạn quyết toán — chưa được khiếu nại"}` |
| **Chưa cấp Consent AI** | `POST /api/orders/ORD-00047/explain` khi `ai_explanation = false` | `403 Forbidden` | `{"detail": "Cần bật đồng ý AI trước khi tạo giải thích."}` |
| **Maker tự duyệt đề xuất của mình** | `POST /api/proposals/{action_id}/approve` trùng `maker_name` | `400 Bad Request` | `{"detail": "Người duyệt phải khác người lập đề xuất."}` |
| **Trùng người duyệt 2 cấp** (`ORD-00373` / `ORD-01646`) | `POST /api/proposals/{action_id}/approve` (lần 2) trùng `approver_1_name` | `400 Bad Request` | `{"detail": "Người duyệt cấp 2 phải khác người duyệt cấp 1."}` |
| **AI Service vượt ngưỡng `65s`** | `POST /api/orders/ORD-00047/explain` khi Render không phản hồi quá `65s` | `504 Gateway Timeout` | `{"detail": "Dịch vụ AI đang khởi động hoặc quá thời gian phản hồi (65s). Vui lòng thử lại."}` |
