# DOSANA — System Architecture Diagram & Codebase Onboarding

> Tài liệu **Architecture Diagram** kèm hướng dẫn **Codebase Onboarding** cho hệ thống **DOSANA (AI Merchant Revenue Assurance Agent)** — Hack4Biz 2026 · Vòng 2 · Đề tài 2 · Team NEU mở rộng.
> Mọi sơ đồ Mermaid trong file này đều tương thích trực tiếp với GitHub, VS Code, Notion và trình nhập Mermaid (như MockFlow / Mermaid Live).

---

## 1. Tổng quan hệ thống (Overview)

**DOSANA** là nền tảng trợ lý AI đối soát doanh thu và bảo vệ dòng tiền đa kênh (Shopee, TikTok, Lazada, Grab, ShopeeFood, Web, POS, COD) dành cho hộ kinh doanh/SME và góc nhìn tổng hợp cho RM VPBank.

**4 bất biến kiến trúc bắt buộc:**
1. **Service Boundary:** Frontend **không bao giờ** gọi thẳng AI Service hoặc Database; mọi yêu cầu đi qua Backend (`/api/*`).
2. **Advisory-Only:** AI chỉ giải thích, đối chiếu bằng chứng và tạo bản nháp tham khảo; không tự hoàn tiền, ghi sổ, duyệt hay gửi khiếu nại.
3. **Zero PII & Fail-Closed Consent:** Không trả về hay ghi log PII (`customer_name`, `customer_phone`, SĐT, số tài khoản); mọi luồng AI/RM kiểm tra đồng ý trực tiếp từ DB theo cơ chế *fail-closed*.
4. **Integer VND:** Toàn bộ logic tính tiền trong Domain dùng số nguyên `int` (hoặc `Decimal` chuẩn hóa `ROUND_HALF_UP`), tuyệt đối không dùng `float`.

---

## 2. Tech Stack

| Tầng / Dịch vụ | Công nghệ chính | Phiên bản / Ghi chú | Thư mục |
|---|---|---|---|
| **Frontend** | React + TypeScript + Vite + Tailwind CSS v4 + shadcn/Radix + Recharts | React `19.3`, Vite `8.4`, TS `~7.0`, `oxlint` | `frontend/` |
| **Backend API** | Python + FastAPI + Pydantic v2 + Uvicorn + HTTPX | Python `>=3.11`, FastAPI `>=0.110` | `backend/` |
| **AI Service** | Python + FastAPI + Pydantic v2 + HTTPX (Fast/Slow Harness + RAG + SQLite Sandbox) | Python `>=3.11`, Gemini / OpenRouter / OpenAI Embeddings | `ai/` |
| **Database** | SQLite (read-only source + reconciliation store + `:memory:` sandbox); thiết kế sẵn Port cho Postgres/Neon | `backend/data/revenue_assurance.sqlite`, `backend/.local/reconciliation.sqlite` | `backend/app/persistence/` |
| **Messaging / Auth** | Google Identity Services (GIS), Signed Session Token (`X-Session-Token`), Zalo Bot Platform | `bot-api.zaloplatforms.com` | `backend/app/infrastructure/` |
| **Testing** | Python `unittest` (Backend + AI + AST Architecture Tests), Node `node --test` (Frontend) | 204 Backend + 86 AI + 119 Frontend tests | `backend/tests/`, `ai/tests/`, `frontend/src/**/*.test.ts` |

---

## 3. High-Level System Architecture Diagram

Sơ đồ kiến trúc tổng thể thể hiện các nhóm tác nhân, lớp trình bày, dịch vụ lõi, lưu trữ dữ liệu và tích hợp bên ngoài:

```mermaid
flowchart TB
  subgraph Clients["1. Clients & Channels"]
    Browser["Web Browser (Merchant Owner / Accountant / VPBank RM)"]
    ZaloUser["Zalo User / Group Chat"]
  end

  subgraph Frontend["2. Frontend Layer (Vercel · frontend/)"]
    ReactApp["React 19 SPA (Screens SC-1..SC-8, AssistantPanel, OnboardingTour)"]
    FeDI["Frontend DI Container (React Context + HTTP / Offline Adapters)"]
    ReactApp --> FeDI
  end

  subgraph Backend["3. Backend API Gateway & Core Engine (backend/ · :8000)"]
    Routes["FastAPI Routes (/api/*) + Auth & RBAC Guard"]
    QuerySvc["MerchantQueryService (Dashboard, Orders, Audit, Consent)"]
    OpsSvc["OperationsService (Daily Summary, Approvals 2-Level, Manual Close, Alerts)"]
    PipelineSvc["ReconciliationPipelineService (Ingest, 22 Root Causes, Exposure, KPI)"]
    AiBridge["AiBridgeService (DB Consent Gate, PII Masking, RM Scope Filter)"]
    ZaloSvc["ZaloBotService (/help, /shops, /switch, /summary, NL Chat)"]
    Routes --> QuerySvc
    Routes --> OpsSvc
    Routes --> AiBridge
    Routes --> ZaloSvc
    ZaloSvc --> QuerySvc
    ZaloSvc --> OpsSvc
    ZaloSvc --> AiBridge
  end

  subgraph DataLayer["4. Data & Storage Layer"]
    SourceData["Source Dataset (Read-Only SQLite + Reference CSVs · 40 Merchants / 2400 Orders)"]
    ReconDB["Reconciliation Store (reconciliation.sqlite: Results, KPIs, Approvals, Consents, Audit Logs)"]
    PipelineSvc --> SourceData
    PipelineSvc --> ReconDB
    QuerySvc --> ReconDB
    OpsSvc --> ReconDB
    AiBridge --> ReconDB
  end

  subgraph AiService["5. AI Advisory Service (ai/ · Internal :8001)"]
    AiRoutes["FastAPI Routes (/v1/* + X-AI-Internal-Key)"]
    AssistantSvc["AssistantService (FAQ, Explicit System 2, 3-Mode Tool Agent)"]
    OrderAdv["OrderAdvisorService (Explain & Drafts)"]
    VpbankAdv["VpbankAdvisorService (7 Criteria + 01/08/2026 Fee Schedule)"]
    SummarySvc["SummaryService (Period & Cashflow CS1-CS5)"]
    RagStore["Local Dual-Shelf RAG (Reconciliation Playbook + VPBank 2026-08 JSON)"]
    Sandbox["SQLite :memory: Read-Only Sandbox (Full Merchant Snapshot + Shadow-Ledger)"]
    AiRoutes --> AssistantSvc
    AiRoutes --> OrderAdv
    AiRoutes --> VpbankAdv
    AiRoutes --> SummarySvc
    AssistantSvc --> OrderAdv
    AssistantSvc --> VpbankAdv
    AssistantSvc --> RagStore
    AssistantSvc --> Sandbox
    AssistantSvc --> ReconDB
    AssistantSvc --> SourceData
  end

  subgraph External["6. External Services"]
    GoogleAuth["Google Identity Services (ID Token Verification)"]
    LlmProviders["LLM & Embedding APIs (Gemini / OpenRouter / OpenAI Embeddings)"]
    ZaloPlatform["Zalo Bot Platform (bot-api.zaloplatforms.com)"]
  end

  Browser -->|"HTTPS"| ReactApp
  FeDI -->|"HTTPS JSON + X-Session-Token"| Routes
  ZaloUser <-->|"Messages & Commands"| ZaloPlatform
  ZaloPlatform -->|"Webhook POST + X-Bot-Api-Secret-Token"| Routes
  OpsSvc -->|"Outbound Alert"| ZaloPlatform
  ZaloSvc -->|"sendMessage"| ZaloPlatform
  Routes -->|"Verify Google Token"| GoogleAuth
  AiBridge -->|"Server-to-Server HTTP + X-AI-Internal-Key"| AiRoutes
  AssistantSvc -->|"Fast / Slow JSON + Embeddings"| LlmProviders
  OrderAdv --> LlmProviders
  VpbankAdv --> LlmProviders
  SummarySvc --> LlmProviders
```

---

## 4. Kiến trúc 4 tầng & Dependency Injection (Clean Layered Architecture)

Cả 3 dịch vụ (`frontend/`, `backend/`, `ai/`) đều tuân thủ cùng một kiến trúc 4 tầng phụ thuộc **một chiều** và được kiểm tra tự động bằng AST test (`backend/tests/test_architecture_layers.py`, `ai/tests/test_ai_architecture.py`, `frontend/src/architecture.test.ts`):

```mermaid
flowchart TB
  Root["Composition Root (backend: container.py / ai: container.py / frontend: src/di/)"]

  subgraph L1["Layer 1: Presentation"]
    Pres["FastAPI Routes & Pydantic Schemas / React Screens & UI Components"]
  end

  subgraph L2["Layer 2: Application"]
    Services["Use-Case Services (Query, Ops, AiBridge, Assistant, Advisor)"]
    Ports["Ports & Errors (typing.Protocol / TS Interfaces)"]
  end

  subgraph L3["Layer 3: Domain (Pure — Zero I/O, Zero Framework)"]
    Domain["Entities, Integer VND Math, 22 Root Causes, Guardrails, FAQ, Agent Tool Specs"]
  end

  subgraph L4["Layer 4: Infrastructure"]
    Infra["SQLite Stores, CSV Ingest, HTTP Clients, LLM Adapters, LocalStorage, Zalo Client"]
  end

  Root --> Pres
  Root --> Services
  Root --> Infra
  Pres -->|"Calls via DI (Depends / useAppServices)"| Services
  Services --> Ports
  Services --> Domain
  Infra -.->|"Implements (Dependency Inversion)"| Ports
  Infra --> Domain
```

---

## 5. Kiến trúc nội bộ AI Assistant & Guardrails (`ai/`)

Sơ đồ luồng xử lý bên trong `POST /v1/assistant/query` (hỗ trợ cả Web Chatbot và Zalo Bot):

```mermaid
flowchart LR
  Req["AssistantQueryContext (Session-bound Merchant, Role, DB Consent)"]
  Gate1["1. Fail-Closed Consent, RBAC & RM Order Block"]
  Gate2["2. Prompt Injection Screen (Regex + System 1 Noul)"]
  Sys2["3. Explicit System 2 Flag (Direct reinvestigate_order -> 2-Agent Voting + Shadow-Ledger Proof)"]
  Faq["4. Step 1 Static Bilingual FAQ (Embedding / Longest-Keyword Match: App Guide, Feature Guides, Root Causes)"]
  Agent["5. Step 2 3-Mode JSON Agent Loop (answer / tool_call max 3 loops / out_of_scope)"]
  Tools["14 Role-Scoped Tools (Period Metrics, Anomalies, Order Details, Prefill Draft, Reinvestigate, VPBank, User Guide, Read-Only SQL)"]
  SqlCheck["SQL Guard (Full Merchant Snapshot, SELECT-only, Mandatory _vnd Alias Retry)"]
  Ground["6. Deterministic Grounding Guardrails (Full + Scaled triệu/tỷ VND, Counts, Percentages, Order IDs, Dates, PII Mask)"]
  Fallback["7. Safe Fallback (Deterministic Handler / Out-of-Scope / Clarify + 'Hướng dẫn sử dụng' Button + 3-4 AI Prompts)"]
  Resp["AssistantResponse (Advisory-Only, UI Actions, Evidence Refs, Suggestions)"]

  Req --> Gate1 --> Gate2
  Gate2 -->|"explicit_reinvestigate=true"| Sys2 --> Resp
  Gate2 -->|"normal query"| Faq
  Faq -->|"FAQ matched (<5ms)"| Resp
  Faq -->|"no FAQ match"| Agent
  Agent -->|"tool_call"| Tools
  Tools -->|"run_readonly_sql"| SqlCheck
  SqlCheck -->|"missing _vnd -> retry_required"| Agent
  SqlCheck -->|"valid rows"| Agent
  Tools -->|"observation"| Agent
  Agent -->|"answer"| Ground
  Agent -->|"out_of_scope / error / loop cap"| Fallback
  Ground -->|"passed"| Resp
  Ground -->|"ungrounded number/date/order"| Fallback
  Fallback --> Resp
```

---

## 6. Luồng xử lý Request End-to-End (Request Lifecycle)

### 6.1 Luồng Web Chatbot (`POST /api/assistant/query`)

```mermaid
sequenceDiagram
  actor User as User (Browser)
  participant UI as AssistantPanel.tsx
  participant FE as HttpAssistantService
  participant BE as Backend Routes + AiBridgeService
  participant DB as reconciliation.sqlite
  participant AI as AI AssistantService (:8001)
  participant LLM as Gemini / OpenRouter

  User->>UI: Nhập câu hỏi hoặc bấm nút gợi ý
  UI->>FE: assistantService.query(request)
  FE->>BE: POST /api/assistant/query (Header: X-Session-Token)
  BE->>BE: Xác thực session token & kiểm tra RBAC merchant_id
  BE->>DB: Kiểm tra DB Consent (fail-closed 403 nếu PENDING/REVOKED)
  BE->>BE: Mask PII + lọc history theo merchant & quyền RM
  BE->>AI: POST /v1/assistant/query (Header: X-AI-Internal-Key)
  AI->>AI: Consent/RBAC -> Injection Screen -> Explicit System 2 / FAQ
  alt Cần LLM Agent (Live Mode)
    AI->>LLM: System + User Prompt (JSON Schema 3 modes)
    LLM-->>AI: tool_call (vd. get_period_metrics / run_readonly_sql / get_user_guide)
    AI->>DB: Đọc snapshot / metrics trong phạm vi merchant_id phiên
    AI->>LLM: Tool observation
    LLM-->>AI: Final answer + suggested_questions
    AI->>AI: validate_agent_grounding() + mask_output_text()
  end
  AI-->>BE: AssistantResponse JSON (advisory_only=true)
  BE-->>FE: HTTP 200 JSON
  FE-->>UI: Render câu trả lời, chứng từ, UI Actions & gợi ý
```

### 6.2 Luồng Zalo Bot (`POST /api/integrations/zalo/webhook`)

```mermaid
sequenceDiagram
  actor ZaloUser as Merchant trên Zalo
  participant ZaloAPI as Zalo Bot Platform
  participant BE as Backend ZaloBotService
  participant DB as reconciliation.sqlite
  participant AI as AI Service (:8001)

  ZaloUser->>ZaloAPI: Nhắn câu hỏi hoặc lệnh (/help, /shops, /switch, /summary)
  ZaloAPI->>BE: POST /api/integrations/zalo/webhook (X-Bot-Api-Secret-Token)
  BE-->>ZaloAPI: HTTP 200 OK (xử lý nền qua BackgroundTasks)
  BE->>BE: Khử trùng lặp message_id + phân giải cửa hàng được phép
  alt Lệnh hệ thống (/help, /shops, /switch, /summary)
    BE->>DB: Đọc KPI / Daily Summary & kiểm tra consent fail-closed
  else Câu hỏi ngôn ngữ tự nhiên
    BE->>AI: Gọi qua AiBridgeService (giữ lịch sử hội thoại theo chat + merchant)
    AI-->>BE: Câu trả lời đã xác minh & ẩn PII
  end
  BE->>ZaloAPI: POST /bot<TOKEN>/sendMessage (mask PII + chia chunk <=1900 ký tự)
  ZaloAPI-->>ZaloUser: Hiển thị phản hồi DOSANA trên Zalo
```

---

## 7. Kiến trúc triển khai (Deployment Architecture)

Dựa trên `render.yaml`, `Dockerfile`, `scripts/start-cloud.sh` và `frontend/vercel.json`:

```mermaid
flowchart LR
  subgraph Vercel["Vercel (Static Edge Hosting)"]
    FEBuild["Vite Production Bundle (frontend/dist: SPA + /brand/* + /mock/*)"]
  end

  subgraph Render["Render Web Service (dosana-api · Docker python:3.12-slim)"]
    Boot["1. bootstrap_data.py (Fetch dosana-data.zip -> Build SQLite)"]
    AISub["2. AI Service Subprocess (uvicorn 127.0.0.1:8001)"]
    BEProc["3. Backend API Process (uvicorn 0.0.0.0:$PORT)"]
    LocalSQLite["Container Local SQLite (backend/.local/reconciliation.sqlite)"]
    Boot --> LocalSQLite
    BEProc --> LocalSQLite
    AISub --> LocalSQLite
    BEProc -->|"Loopback HTTP"| AISub
  end

  GHRelease["GitHub Private Release (data-v1 / dosana-data.zip)"]
  CloudAPIs["External APIs (Google GIS, Gemini/OpenRouter, Zalo Bot Platform)"]

  Boot -->|"GITHUB_TOKEN"| GHRelease
  FEBuild -->|"HTTPS VITE_API_URL"| BEProc
  BEProc --> CloudAPIs
  AISub --> CloudAPIs
```

---

## 8. Bản đồ thư mục & Điểm vào chính (Directory Map & Key Entry Points)

### Key Entry Points

| Thành phần | Entry Point | Vai trò |
|---|---|---|
| **Frontend App** | `frontend/src/main.tsx`, `frontend/src/App.tsx` | Mount `<AppServicesProvider>`, Auth/Landing gate, shell điều hướng SC-1..SC-8, `AssistantPanel` |
| **Frontend DI** | `frontend/src/di/container.ts`, `frontend/src/di/context.ts` | Nối live HTTP adapters hoặc offline mock fallback |
| **Backend API** | `backend/app/main.py`, `backend/app/api/routes.py` | FastAPI app factory, exception handlers (`401`/`403`/`404`/`503`), toàn bộ `/api/*` endpoints |
| **Backend DI & CLI** | `backend/app/container.py`, `backend/app/cli.py` | Composition root và lệnh chạy pipeline đối soát B1 |
| **AI Service** | `ai/app/main.py`, `ai/app/api/routes_assistant.py` | FastAPI app factory, `X-AI-Internal-Key` auth, endpoints `/v1/*` |
| **AI Composition Root** | `ai/app/container.py`, `ai/app/config.py` | Chọn provider (`gemini` / `openrouter` / `mock`), nối RAG + SQLite Sandbox + Harness |
| **Cloud Startup** | `Dockerfile`, `render.yaml`, `scripts/start-cloud.sh` | Tải dataset private và chạy đồng thời AI (`:8001`) + Backend (`:8000`) |

### Directory Map

```text
.
├── frontend/
│   ├── public/brand/         → Bộ nhận diện chính thức DOSANA (logo-light, logo-dark, app-icon, zalo avatars, DOSA sprites)
│   └── src/
│       ├── domain/           → Luật nghiệp vụ thuần TS (types, approval, auth, consent, rootCauses, assistantActions, i18n)
│       ├── application/      → Ports (interfaces) & ApiError
│       ├── infrastructure/   → HTTP/Mock adapters (Revenue, Ops, Auth, Assistant, Consent, LocalStorage)
│       ├── di/               → React Context DI Composition Root
│       ├── components/       → UI primitives (components/ui/) & feature components (AssistantPanel, LoginGate, ApprovalForm...)
│       └── screens/          → Màn hình SC-1..SC-8 + Landing + ImportData
├── backend/
│   ├── CONTRACT.md           → Hợp đồng công thức VND, 22 mã nguyên nhân, KPI và JSON API
│   └── app/
│       ├── api/              → FastAPI routes, Depends(), Pydantic schemas
│       ├── application/      → Query, Pipeline, Ops, Auth, AiBridge, ZaloBot services + Ports
│       ├── domain/           → Pure integer-VND reconciliation rules (money, calendar, contracts, joins, payout, exposure, kpi)
│       ├── ingest/           → Đọc dataset nguồn & quarantine dòng lỗi
│       ├── persistence/      → SQLite ReadQueries, ReconciliationStore, OpsStore, ConsentStore, schema.sql
│       └── infrastructure/   → AI HTTP client, Google token verifier, Zalo Bot client, Alert notifier
├── ai/
│   └── app/
│       ├── api/              → /health, /v1/explain, /v1/draft, /v1/vpbank-*, /v1/period-summary, /v1/cashflow-summary, /v1/assistant/*
│       ├── application/      → AssistantService, OrderAdvisorService, VpbankAdvisorService, SummaryService, FastSlowHarness, FaqMatcher
│       ├── domain/           → Models, Prompts, Guardrails, FAQ & User Guides, Agent Tool Specs, PII masking
│       └── infrastructure/   → Gemini/OpenRouter/Mock adapters, OpenAI Embedding, LocalDatasetToolAdapter, SqliteMemorySandboxAdapter, RAG JSON
├── scripts/                  → bootstrap_data.py, start-cloud.sh
└── docs/                     → CODE_CONVENTION.md, DESIGN_SYSTEM.md, stack-va-deploy.md, kịch bản test
```

---

## 9. Quy ước phát triển & Lệnh thường dùng (Conventions & Common Tasks)

### Quy ước chính
- **Git:** Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`); nhánh làm việc chính là `develop`.
- **Naming:** Python `snake_case` (file/hàm) & `PascalCase` (class/Protocol); Frontend `PascalCase.tsx` (screens/components) & `camelCase.ts` (domain/infrastructure); test dạng `*.test.ts` (FE) và `test_*.py` (BE/AI).
- **Frontend Styling:** Bắt buộc dùng Design Token trong `frontend/src/index.css` và `frontend/src/lib/designTokens.ts` (không hardcode hex tùy tiện); dùng `tabular-nums` và `formatVnd()` cho mọi số tiền.
- **Error Handling:** Backend chuyển đổi `ApplicationError` tập trung tại `backend/app/main.py` (`401`, `403`, `404`, `503`); Frontend dùng `ApiError` + `AbortSignal` cho mọi async effect.

### Lệnh chạy & kiểm chứng bắt buộc

```bash
# Backend tests (bao gồm test_architecture_layers.py)
cd backend && python -m unittest discover -s tests -v

# AI Service tests (bao gồm test_ai_architecture.py)
cd ai && python -m unittest discover -s tests -v

# Frontend tests + lint + typecheck + build
cd frontend && npm test && npm run lint && npm run build
```

### Tra cứu nhanh ("Where to Look")

| Nhu cầu | File / Thư mục cần xem |
|---|---|
| Thêm/sửa API endpoint Backend | `backend/app/api/routes.py`, `backend/app/api/schemas.py`, `backend/CONTRACT.md` |
| Sửa công thức đối soát / tiền VND | `backend/app/domain/` (`money.py`, `contracts.py`, `exposure.py`, `root_causes.py`) |
| Thêm tool / hướng dẫn / guardrail cho Chatbot AI | `ai/app/domain/agent_tools.py`, `ai/app/domain/faq.py`, `ai/app/domain/guardrails.py`, `ai/app/application/assistant_service.py` |
| Sửa hành vi Zalo Bot | `backend/app/application/zalo_bot_service.py`, `backend/app/infrastructure/zalo_bot_client.py` |
| Sửa giao diện Chat AI hoặc màn hình SC-1..SC-8 | `frontend/src/components/AssistantPanel.tsx`, `frontend/src/screens/` |
| Đổi token màu, font, logo thương hiệu | `frontend/src/index.css`, `frontend/src/components/ui/brand-logo.tsx`, `frontend/public/brand/` |
| Đổi cấu hình triển khai Render / Vercel | `render.yaml`, `Dockerfile`, `scripts/start-cloud.sh`, `frontend/vercel.json` |
