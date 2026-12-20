# Tổng kết bàn giao & Kế hoạch công việc tiếp theo (Team Dev)

> **Dự án:** DOSANA — AI Merchant Revenue Assurance Agent (Hack4Biz 2026 · Vòng 2 · Đề tài 2 · Team NEU mở rộng)  
> **Cập nhật:** 16/12/2026 · **Nhánh nền:** `develop` · **Hạn nộp:** 23/12/2026  
> **Phụ trách tích hợp & chuẩn hóa:** Huy (`hwimae`) · **2 dev nhận bàn giao:** Thịnh (Backend) & Sơn (Frontend)

---

## 1. Công việc Huy đã hoàn thành (16/12/2026)

### 1.1 Tích hợp `develop` & xử lý lỗi sau review merge
- Merge 2 nhánh tính năng chính vào `develop`:
  - `feat/b1-reconciliation-engine` (Backend B1 của Thịnh)
  - `feat/ui-shadcn` (Frontend DOSANA của Sơn)
- Rà soát và xử lý toàn bộ phát hiện review sau merge trên cả 3 mảng (68 files, commit `1e39caf`):
  - **Backend:**
    - *Gia cố đối soát/payout/quarantine:* giữ `contractual_net_vnd = null` khi phải ước tính loại thẻ ONEPAY (`rail_assumption`), tính nhận COD `collected_by_carrier` là đã thu, xử lý đúng `chargeback` / thanh toán thiếu / `provider_hold` / `transfer_unmatched`, và chặn ghi DB khi dữ liệu nguồn có lỗi quarantine nghiêm trọng.
    - *Bảo toàn trạng thái duyệt:* khi chạy lại `app.cli run`, đọc giữ nguyên các trạng thái `APPROVED` / `REJECTED` / `PENDING_APPROVAL` trước khi ghi mới, không bị reset về `PROPOSED`.
    - *Sắp xếp tuổi nợ (ageing):* cố định thứ tự thời gian `0-7` → `8-14` → `15-30` → `>30` thay vì sort theo chữ cái.
    - *Che PII:* tự động che SĐT VN và số tài khoản ngân hàng (`>= 10` chữ số) ở cả `evidence.summary` trả về API lẫn log quarantine trên CLI.
    - *Cấu hình & kiểm thử:* đọc `CORS_ORIGINS` từ biến môi trường (nhiều domain cách nhau dấu phẩy) và bổ sung bộ unit test API, persistence, PII, reconciliation.
  - **Frontend:**
    - *Tách logic thuần + unit test:* đưa các phép tính nghiệp vụ (`cashflowHealth`, `overviewMetrics`, `periodReport`, `csvCheck`, `ownerTeams`) ra khỏi JSX để viết unit test độc lập.
    - *Chống sập trắng trang:* bọc toàn ứng dụng bằng `ErrorBoundary` kèm thông báo tiếng Việt và nút tải lại trang.
    - *Consent fail-closed:* khi API báo `REVOKED` hoặc gọi API consent lỗi thì mặc định khóa sạch cả chia sẻ VPBank lẫn AI (bất chấp `localStorage`), đồng thời sửa regex không bắt nhầm chữ `"ai"` / `"đai"` trong tiếng Việt.
    - *Chuẩn hóa `ApiError`:* đọc trường `detail` của FastAPI, chuyển trang HTML fallback (HTTP 200 của SPA khi thiếu file mock) thành lỗi `404` và bắt gọn body không phải JSON thay vì văng `SyntaxError`.
  - **Tài liệu & quản lý nợ kỹ thuật:** cập nhật [`docs/stack-va-deploy.md`](stack-va-deploy.md), viết [`docs/HUONG_DAN_CHAY_VA_TEST.md`](HUONG_DAN_CHAY_VA_TEST.md) (hướng dẫn chạy Mock/Live + 8 kịch bản Happy Case), ghi nhận mục hoãn `[F6]` tại [`_bmad-output/deferred-work.md`](../_bmad-output/deferred-work.md).

### 1.2 Ban hành bộ tài liệu chuẩn cho Team & AI Coding Agent
- [`AGENTS.md`](../AGENTS.md) *(root repo)*: Luật nạp nhanh cho mọi AI coding agent & dev — chốt bất biến hệ thống, kiến trúc 4 tầng + DI, Design System và lệnh verify bắt buộc.
- [`docs/CODE_CONVENTION.md`](CODE_CONVENTION.md): Chuẩn **Layered Architecture + Dependency Injection** kèm ma trận import được phép/cấm cho `backend/`, `frontend/`, `ai/`, chuẩn API contract, test và Git.
- [`docs/DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md): Hệ thống thiết kế **DOSANA (VPBank ecosystem)** — token 3 tầng (Primitive → Semantic → Component), typography & `tabular-nums` VND, màu trạng thái đối soát, component dùng chung và checklist Do/Don't cho AI.

### 1.3 Refactor toàn bộ B1 sang Layered Architecture + DI + Design Tokens
- **Backend (`backend/`):**
  - Tách tầng `app/application/` (`ports.py`, `errors.py`, `query_service.py`, `pipeline_service.py`) dùng `typing.Protocol` + constructor injection.
  - Tạo Composition Root tại `app/container.py` và FastAPI provider tại `app/api/dependencies.py`; làm mỏng `app/api/routes.py` & `app/main.py` (loại bỏ hoàn toàn `sqlite3` và truy cập DB trực tiếp khỏi tầng API).
  - Khắc phục phụ thuộc ngược `domain -> ingest` bằng cách đưa `QuarantineReport` về `app/domain/quarantine.py`.
  - Thêm bộ kiểm tra tự động bằng AST [`backend/tests/test_architecture_layers.py`](../backend/tests/test_architecture_layers.py) → **148/148 tests pass**.
- **Frontend (`frontend/`):**
  - Tổ chức lại `frontend/src/` thành 4 tầng rõ ràng: `domain/` (thuần TS, tách sạch `localStorage`), `application/` (ports & `ApiError`), `infrastructure/` (`HttpRevenueRepository`, `MockAiAdvisorService`, `BrowserConsentStorage`), và `di/` (`AppServicesProvider` + hooks `useRevenueRepository`, `useAiAdvisor`, `useConsentStorage`).
  - Toàn bộ `App.tsx`, `screens/` và `components/` đã chuyển sang dùng DI hooks; dọn sạch các file phẳng cũ ở `src/`.
  - Chuẩn hóa **3 tầng token** trong `src/index.css` + `src/lib/designTokens.ts`, tách `<StatusPill />` và `<ChannelBadge />` về `src/components/ui/`.
  - Thêm guardrail test [`frontend/src/di/architecture.test.ts`](../frontend/src/di/architecture.test.ts) → **43/43 tests pass**, `oxlint` 0 lỗi, `tsc -b && vite build` thành công.
- **AI Service (`ai/`):**
  - Dựng khung FastAPI 4 tầng + DI đồng bộ 1-1 với Backend (`domain/`, `application/`, `infrastructure/mock_llm.py`, `api/`, `container.py`, `main.py`) kèm guardrail Consent Gate + khóa bản nháp khi `IN_TRANSIT` + `advisory_only = True`.
  - Thêm [`ai/tests/test_ai_architecture.py`](../ai/tests/test_ai_architecture.py) → **2/2 tests pass**.

---

## 2. Lưu ý bắt buộc trước khi 2 dev bắt đầu code tiếp

1. **Pull nhánh `develop` mới nhất** và đọc nhanh 3 file: [`AGENTS.md`](../AGENTS.md), [`docs/CODE_CONVENTION.md`](CODE_CONVENTION.md), [`docs/DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md).
2. **Không phá luật import tầng:** repo đã có test tự động kiểm tra kiến trúc (`test_architecture_layers.py`, `src/di/architecture.test.ts`, `test_ai_architecture.py`) — viết sai tầng hoặc gọi thẳng DB/`fetch` từ tầng Presentation sẽ fail test ngay.
3. **Trước khi mở PR:** chạy pass đầy đủ bộ test/lint/build của mảng mình phụ trách (ghi trong mục 5 của [`AGENTS.md`](../AGENTS.md)).

---

## 3. Tổng quan công việc sắp tới của 2 dev còn lại

### 3.1 Thịnh — Backend (`backend/`)

**Trọng tâm:** Hoàn thiện B2 (API ghi & DB production), làm cầu nối B3 sang AI Service, và deploy Backend công khai cho Frontend.

| Ưu tiên | Hạng mục | Chi tiết & Điểm cắm theo kiến trúc mới |
|---|---|---|
| **P0** | **Hỗ trợ Neon Postgres (prod) song song SQLite (local)** | Đọc `DATABASE_URL` trong `app/config.py`. Viết adapter Postgres implement `MerchantReadRepository` & `ReconciliationWriter` trong `app/persistence/`, chỉ đổi wiring tại `app/container.py` (không sửa `api/`, `application/`, `domain/`). Tránh SQL đặc thù chỉ có ở SQLite. |
| **P0** | **API ghi B2 — Phê duyệt Maker–Checker (1 cấp / 2 cấp)** | Thêm endpoint ghi (vd. `POST /api/orders/{order_id}/proposals` hoặc `/approve`, `/reject`) qua service mới trong `app/application/`. Kiểm tra đủ rule: ngưỡng `> 1.000.000 ₫` hoặc `changes_books = true` bắt buộc 2 người duyệt khác nhau; ghi đồng thời vào `action_proposals`, `reconciliation_results` và `audit_logs`. |
| **P0** | **API ghi B2 — Consent & Audit Logs thật** | Thêm endpoint cập nhật đồng ý chia sẻ dữ liệu (`POST /api/merchants/{merchant_id}/consent`) theo từng mục đích (`vpbank_sharing`, `ai_explanation`) và ghi vết `audit_logs` cho mọi thao tác cấp/thu hồi. |
| **P0** | **B3 Bridge gọi AI Service (`ai/`)** | Implement `AiAdvisorPort` (đã khai báo sẵn ở `app/application/ports.py`) bằng `HttpAiAdvisorAdapter` gọi `AI_URL` (Render) với timeout `>= 60s`. Expose `/api/orders/{order_id}/explain` và `/api/orders/{order_id}/draft` (kiểm tra Consent trước khi gọi, tuyệt đối không gửi PII sang AI, lưu kết quả vào bảng `ai_analyses`). |
| **P0** | **Deploy Backend & chốt hợp đồng cho Frontend** | Chốt deploy lên **Render** hoặc **Vercel** (mở rộng `allow_methods=["GET", "POST"]`, cấu hình `CORS_ORIGINS`), gửi URL public + cập nhật [`backend/CONTRACT.md`](../backend/CONTRACT.md) cho Sơn nối API. |
| **P1** | **Bổ sung theo phạm vi demo** | (a) API lọc báo cáo theo kỳ (`2026-09`, `2026-10`, `2026-11`) cho màn `PeriodReport`; (b) API upload CSV cho màn `ImportData` (nếu chốt làm trong B2); (c) Xử lý mục hoãn `[F6]` (đối soát chuyển khoản trực tiếp theo `bank_statement`) ngay khi xác nhận format BTC. |

---

### 3.2 Sơn — Frontend (`frontend/`)

**Trọng tâm:** Nối API ghi B2 & AI B3 thật (thay mock cục bộ), hoàn thiện đồng bộ Design System, và deploy bản hoàn chỉnh lên Vercel.

| Ưu tiên | Hạng mục | Chi tiết & Điểm cắm theo kiến trúc mới |
|---|---|---|
| **P0** | **Nối API ghi B2 (bỏ mock cục bộ)** | Mở rộng interface `RevenueRepository` (`src/application/ports.ts`) và implement trong `HttpRevenueRepository` (`src/infrastructure/`):<br>• `ApprovalForm`: gửi & duyệt Maker–Checker thật lên Backend.<br>• `AuditConsent`: lưu bật/tắt Consent xuống Backend thay vì chỉ `localStorage`, hiển thị `audit_logs` thật từ server.<br>• `CashflowHealth`: nối trạng thái chia sẻ VPBank theo Consent thật. |
| **P0** | **Nối AI thật qua Backend (B3)** | Tạo `HttpAiAdvisorService implements AiAdvisorService` trong `src/infrastructure/` gọi endpoint Backend (`/api/orders/{id}/explain`, `/api/orders/{id}/draft`), sau đó chỉ đổi **1 dòng wiring** trong `src/di/container.ts` (khi có `VITE_API_URL` dùng HTTP, khi mock mode giữ `MockAiAdvisorService`). UI `AiAssist` và `VpbankSuggestion` không cần viết lại; chỉ bổ sung UX thông báo chờ thân thiện khi Render cold-start (`30–60s`). |
| **P0** | **Deploy Vercel & nối Backend** | Sau khi Thịnh gửi URL Backend public, thêm `frontend/vercel.json` rewrite `/api/:path*` → `https://<URL-backend>/api/:path*`, đặt `VITE_API_URL=/api` trên Vercel và Redeploy. |
| **P1** | **Hoàn thiện đồng bộ Design System** | Dọn nốt các mã `#hex` cứng còn lại trong các màn hình phụ (`CashflowHealth.tsx`, `PeriodReport.tsx`, `Dashboard.tsx`, `ImportData.tsx`, `OrderDetail.tsx`, `AiAssist.tsx`) sang semantic tokens trong `src/index.css` và `CHART_COLORS` trong `src/lib/designTokens.ts` theo [`docs/DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md). |
| **P1** | **Mở khóa các tính năng chờ Backend & tối ưu build** | (a) Mở khóa chọn kỳ ở `PeriodReport` và nút gửi file ở `ImportData` ngay khi Thịnh xong API tương ứng.<br>(b) Code-splitting các màn hình/Recharts để giảm kích thước bundle (hiện `index.js` ~1 MB khi `vite build`). |
| **P0** | **Kiểm thử End-to-End trước ngày demo** | Chạy trọn bộ 8 kịch bản Happy Case trong [`docs/HUONG_DAN_CHAY_VA_TEST.md`](HUONG_DAN_CHAY_VA_TEST.md) trên môi trường Vercel + Backend live (và giữ Mock Mode luôn hoạt động làm phương án dự phòng khi thuyết trình). |

---

## 4. Phần nối tiếp của Huy (AI Service `ai/` — để khớp tiến độ 3 người)

Để Thịnh và Sơn có đầu nối B3 sớm:
1. Viết adapter LLM thật (vd. `GeminiLlmAdapter` implement `LlmProviderPort` trong `ai/app/infrastructure/`) thay thế `MockLlmAdapter` trong `ai/app/container.py` khi có `AI_API_KEY`.
2. Bổ sung dữ liệu **RAG biểu phí & dịch vụ VPBank** cho phần giải thích & gợi ý dịch vụ (đảm bảo trích dẫn đúng nguồn, không bịa biểu phí).
3. Deploy `ai/` lên **Render**, cấu hình biến môi trường (`AI_PROVIDER`, `AI_MODEL`, `AI_API_KEY`, `AI_TIMEOUT_SECONDS=60`) và bàn giao `AI_URL` + payload JSON `/v1/explain`, `/v1/draft` cho Thịnh tích hợp vào Backend.

---

## 5. Điểm chốt giao tiếp giữa 3 dev (Handoff Checkpoints)

| Mốc | Người gửi → Người nhận | Nội dung cần bàn giao |
|---|---|---|
| **Mốc 1** | Huy → Thịnh | `AI_URL` (Render) + chốt JSON request/response cho `/v1/explain`, `/v1/draft` |
| **Mốc 2** | Thịnh → Sơn | URL Backend public + danh sách & schema các API ghi B2/B3 cập nhật trong `backend/CONTRACT.md` |
| **Mốc 3** | Cả 3 dev | Chạy test End-to-End 4 đơn demo (`ORD-00047`, `ORD-00373`, `ORD-02186`, `ORD-01646`) trên bản deploy thật trước hạn **23/12/2026** |
