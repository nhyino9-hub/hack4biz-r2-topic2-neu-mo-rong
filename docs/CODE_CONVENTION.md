# Code Convention — Layered Architecture & Dependency Injection

Tài liệu quy ước kiến trúc và tiêu chuẩn viết code thống nhất cho toàn bộ repository **DOSANA** (`backend/`, `frontend/`, `ai/`), dùng chung cho cả lập trình viên và AI coding agent.

---

## 1. Nguyên lý cốt lõi

Toàn bộ dự án tuân thủ **Layered Architecture** kết hợp **Dependency Inversion + Dependency Injection (DI)**:

```mermaid
flowchart TB
  subgraph Root["Composition Root (container.py / src/di/)"]
    Wiring["Nối adapter cụ thể vào service"]
  end

  subgraph Presentation["Layer 1: Presentation"]
    P["FastAPI Routes & Schemas / React Screens & Components"]
  end

  subgraph Application["Layer 2: Application"]
    S["Use-Case Services"]
    Ports["Ports (Protocol / Interface) & App Errors"]
  end

  subgraph Domain["Layer 3: Domain (Pure)"]
    D["Entities, Value Objects, Pure Business Rules"]
  end

  subgraph Infrastructure["Layer 4: Infrastructure"]
    I["SQLite / Postgres / Ingest / HTTP / Mock / LLM / LocalStorage"]
  end

  P -->|gọi qua DI| S
  S --> Ports
  S --> D
  I -.->|implements| Ports
  I --> D
  Wiring --> S
  Wiring --> I
```

### Ma trận cho phép import (Dependency Rule)

| Tầng | Được phép import | Tuyệt đối CẤM import |
|---|---|---|
| **Domain** | Thư viện chuẩn ngôn ngữ, các module khác trong `domain/` | `api`, `application`, `persistence`, `ingest`, `infrastructure`, `di`, `fastapi`, `sqlite3`, `react`, `fetch`, `localStorage`, `os.environ` |
| **Application** | `domain/`, `config`, `application/ports`, `application/errors` | `api`, `persistence`, `ingest`, `infrastructure`, `fastapi`, `sqlite3`, `react` |
| **Infrastructure** | `domain/`, `application/ports`, `application/errors`, `config`, thư viện I/O (`sqlite3`, `httpx`, `fetch`, `localStorage`...) | `api`, `screens`, `components` |
| **Presentation** | `application/` (service, ports, errors), `domain/` (types/helpers thuần), `di/` hoặc `api/dependencies` | `persistence`, `ingest`, `infrastructure`, `sqlite3`, `fetch` trực tiếp, `os.environ` |
| **Composition Root** (`container.py`, `src/di/`) | Mọi tầng (nơi duy nhất thực hiện wiring) | Không chứa logic nghiệp vụ |

---

## 2. Backend (`backend/`) — Python 3.11+ & FastAPI

### 2.1 Cấu trúc thư mục chuẩn

```text
backend/app/
├── api/                     # Layer 1: Presentation (HTTP)
│   ├── routes.py            # Thin endpoints, chỉ nhận Depends() và trả response
│   ├── dependencies.py      # FastAPI Depends() providers lấy service từ container
│   └── schemas.py           # Pydantic v2 DTOs khớp backend/CONTRACT.md
├── application/             # Layer 2: Application (Use Cases + Ports)
│   ├── ports.py             # typing.Protocol: MerchantReadRepository, DatasetSource, ReconciliationWriter, AiAdvisorPort
│   ├── errors.py            # StorageUnavailableError, ResourceNotFoundError
│   ├── query_service.py     # MerchantQueryService (orchestrate đọc dữ liệu & 404 semantics)
│   └── pipeline_service.py  # ReconciliationPipelineService (ingest → reconcile → KPI → persist)
├── domain/                  # Layer 3: Domain (Pure business rules, ZERO I/O)
│   ├── models.py, money.py, calendar.py, contracts.py, joins.py,
│   │   payout.py, exposure.py, root_causes.py, reconciliation.py, kpi.py, practice.py
├── ingest/                  # Layer 4: Infrastructure (Source dataset adapter)
│   ├── loader.py            # DatasetLoader implements DatasetSource
│   ├── parse.py
│   └── quarantine.py
├── persistence/             # Layer 4: Infrastructure (Storage adapters)
│   ├── queries.py           # ReadQueries implements MerchantReadRepository (SQLite read-only)
│   ├── store.py             # ReconciliationStore implements ReconciliationWriter
│   └── schema.sql
├── container.py             # Composition Root: AppContainer, build_container()
├── config.py                # Config dataclass (frozen) + env parsing
├── pii.py                   # PII masking utilities (mask_phone, mask_account, mask_text)
├── pipeline.py              # Facade tiện ích delegating sang ReconciliationPipelineService
├── cli.py                   # CLI entry-point (dùng container, không tự new adapter)
└── main.py                  # create_app(container=...) + exception handlers (404 / 503)
```

### 2.2 Quy tắc Dependency Injection ở Backend

1. **Định nghĩa Port bằng `typing.Protocol`** trong `app/application/ports.py`:
   ```python
   class MerchantReadRepository(Protocol):
       def ensure_ready(self) -> None: ...
       def merchants(self) -> list[dict]: ...
       def dashboard(self, merchant_id: str) -> dict | None: ...
       def orders(self, merchant_id: str) -> list[dict] | None: ...
       def order(self, order_id: str) -> dict | None: ...
       def audit_logs(self, merchant_id: str) -> list[dict] | None: ...
       def consent(self, merchant_id: str) -> dict | None: ...
   ```
2. **Constructor Injection cho mọi Service:**
   ```python
   class MerchantQueryService:
       def __init__(self, repository: MerchantReadRepository) -> None:
           self._repository = repository
   ```
   - Không đọc `os.environ` hay gọi `Config.from_env()` bên trong Service hoặc Route.
   - Không `import sqlite3` trong `api/` hay `application/`.
3. **Composition Root (`app/container.py`):**
   - `AppContainer` giữ cấu hình và factory tạo repository/service.
   - `create_app(container: AppContainer | None = None)` gắn `app.state.container = container` (nếu `None`, `dependencies.py` resolve container động theo `Config.from_env()` mỗi request để hỗ trợ đổi DB lúc test/runtime).
4. **Exception Translation tập trung ở Presentation (`app/main.py`):**
   - `ResourceNotFoundError` → HTTP `404` với `{"detail": "..."}`.
   - `StorageUnavailableError` → HTTP `503` với `{"detail": "..."}`.
   - Route không bắt `sqlite3.Error` hay kiểm tra file DB tồn tại.
5. **Sẵn sàng chuyển SQLite → Neon Postgres (B2+):**
   - Khi tích hợp Neon Postgres, tạo adapter mới `app/persistence/postgres_queries.py` implement `MerchantReadRepository` và đổi wiring duy nhất trong `app/container.py` dựa trên `DATABASE_URL` — **không sửa một dòng nào trong `api/`, `application/`, hay `domain/`**.

### 2.3 Quy ước Python

- Luôn khai báo `from __future__ import annotations` ở đầu file.
- Type annotations đầy đủ cho signature hàm/method public.
- Domain model dùng `@dataclass(frozen=True)` (bất biến).
- Tiền VND là `int`, tuyệt đối không dùng `float` trong tính toán tiền tệ.
- Không trả hoặc log PII; chuỗi văn bản tự do ra ngoài phải qua `mask_text()`.
- Đặt tên: `snake_case` cho file/hàm/biến, `PascalCase` cho class/Protocol, `UPPER_SNAKE_CASE` cho hằng số.

---

## 3. Frontend (`frontend/`) — Vite + React 19 + TypeScript

### 3.1 Cấu trúc thư mục chuẩn

```text
frontend/src/
├── domain/                        # Layer 3: Domain (Pure TS, ZERO React/fetch/localStorage)
│   ├── types.ts                   # Canonical DTO & domain types khớp backend/CONTRACT.md
│   ├── approval.ts (+ .test.ts)   # Quy tắc duyệt 2 cấp (>1tr VND hoặc changes_books)
│   ├── cashflowHealth.ts (+ .test.ts)
│   ├── consent.ts (+ .test.ts)    # Logic resolve consent (API REVOKED luôn thắng local)
│   ├── csvCheck.ts (+ .test.ts)   # Parser & kiểm tra CSV nạp dữ liệu
│   ├── overviewMetrics.ts (+ .test.ts)
│   ├── ownerTeams.ts
│   ├── periodReport.ts (+ .test.ts)
│   └── rootCauses.ts              # Map 22 root causes + formatVnd()
├── application/                   # Layer 2: Application (Ports & Errors)
│   ├── ports.ts                   # RevenueRepository, AiAdvisorService, ConsentStorage
│   └── errors.ts                  # ApiError
├── infrastructure/                # Layer 4: Infrastructure Adapters
│   ├── apiUrl.ts (+ .test.ts)
│   ├── httpRevenueRepository.ts (+ .test.ts)  # Implements RevenueRepository (fetch + mock fallback)
│   ├── mockAiAdvisorService.ts (+ .test.ts)   # Implements AiAdvisorService (tạm cho B1/B2, đổi sang Backend AI ở B3)
│   └── browserConsentStorage.ts               # Implements ConsentStorage (bọc localStorage an toàn)
├── di/                            # Composition Root (React Context DI)
│   ├── container.ts               # AppServices interface + createDefaultAppServices()
│   ├── context.ts                 # React Context + hooks (tách file để sạch React Fast Refresh)
│   └── AppServicesProvider.tsx    # Provider component bọc toàn App ở main.tsx
├── lib/                           # UI & styling utilities thuần
│   ├── utils.ts                   # cn()
│   └── designTokens.ts            # Token đọc cho JS/Recharts khớp index.css
├── components/                    # Layer 1: Presentation (Reusable UI)
│   ├── ui/                        # Design System primitives (shadcn + StatusPill, ChannelBadge)
│   └── *.tsx                      # Feature components (AiAssist, ApprovalForm, MockNotice...)
├── screens/                       # Layer 1: Presentation (Page-level views)
│   └── *.tsx                      # Overview, Orders, OrderDetail, CashflowHealth, ...
├── App.tsx                        # Shell layout & điều hướng
├── main.tsx                       # Entry-point gắn <AppServicesProvider>
└── index.css                      # 3-layer Design Tokens (Primitive → Semantic → Component)
```

### 3.2 Quy tắc Dependency Injection ở Frontend

1. **Screen và Component KHÔNG BAO GIỜ import trực tiếp `fetch`, `httpRevenueRepository`, `mockAiAdvisorService`, hay `window.localStorage`.**
2. Mọi truy cập dữ liệu / AI / storage đi qua hook từ `@/di/context`:
   ```tsx
   import { useRevenueRepository, useAiAdvisor, useConsentStorage } from '@/di/context'

   export function Orders({ merchant }: OrdersProps) {
     const repo = useRevenueRepository()
     useEffect(() => {
       const controller = new AbortController()
       repo.getOrders(merchant.merchant_id, controller.signal)
         .then(setOrders)
         .catch(...)
       return () => controller.abort()
     }, [repo, merchant.merchant_id])
   }
   ```
3. **Swap Mock ↔ Live API ↔ B2/B3 Endpoints không sửa UI:**
   - Muốn nối AI thật qua Backend (B3), chỉ viết `HttpAiAdvisorService implements AiAdvisorService` trong `src/infrastructure/` và thay 1 dòng trong `src/di/container.ts`.
   - Khi viết test component, bọc `<AppServicesProvider services={fakeServices}>`.
4. **Mọi async effect phải truyền `AbortSignal`** và hủy trong cleanup (`controller.abort()`) để tránh race condition khi đổi cửa hàng hoặc chuyển tab.

### 3.3 Quy ước TypeScript & React

- Tuân thủ strict TS (`tsconfig.app.json`: `verbatimModuleSyntax`, `erasableSyntaxOnly`, `noUnusedLocals`, `noUnusedParameters`).
- Dùng `import type { ... }` cho mọi import chỉ dùng làm kiểu dữ liệu.
- Tách file component với file constants/context/variants nếu `oxlint` báo `react(only-export-components)`.
- Không viết logic tính toán nghiệp vụ (tính KPI, xếp hạng ưu tiên, kiểm tra duyệt 2 cấp) trực tiếp trong JSX — đẩy xuống hàm thuần ở `src/domain/` và viết unit test bằng `node --test`.
- File `domain/` và `infrastructure/` dùng `.ts` thuần có thể chạy trực tiếp bằng `node --test` mà không cần bundler.

---

## 4. AI Service (`ai/`) — Python 3.11+ & FastAPI

Dịch vụ AI (triển khai độc lập trên Render, chỉ Backend được gọi) áp dụng **cùng cấu trúc 4 tầng + DI như Backend**:

```text
ai/app/
├── api/
│   ├── routes.py            # /health, /v1/explain, /v1/draft (chỉ nhận Depends())
│   ├── dependencies.py      # FastAPI Depends() từ container
│   └── schemas.py           # Pydantic DTOs (không nhận PII)
├── application/
│   ├── ports.py             # LlmProviderPort Protocol
│   └── advisor_service.py   # Enforces guardrails (IN_TRANSIT lock, consent required, advisory disclaimer)
├── domain/
│   ├── models.py            # OrderContext, DraftType, GuardrailResult (pure)
│   └── prompts.py           # Prompt builder thuần, không I/O
├── infrastructure/
│   └── mock_llm.py          # MockLlmAdapter (sẵn sàng thay bằng GeminiLlmAdapter / OpenAiLlmAdapter)
├── container.py             # Composition Root
├── config.py                # AIConfig.from_env()
└── main.py                  # create_app(container=...)
```

**Bất biến AI Service:**
- **Consent gate:** từ chối sinh giải thích/bản nháp nếu `consent_granted` là `False`.
- **IN_TRANSIT lock:** luôn khóa mọi bản nháp hành động khi `root_cause_code == "IN_TRANSIT"`.
- **Advisory disclaimer:** mọi phản hồi AI phải gắn rõ `advisory_only = True` và nhắc nhở con người xác nhận trước khi hành động.
- **Timeout & lỗi rõ ràng:** Backend gọi AI đặt timeout `>= 60s` (Render free cold start) và trả thông báo lỗi sạch khi AI quá tải.

---

## 5. Hợp đồng API (API Contract) & Lỗi

- Prefix thống nhất: `/api/*` không có dấu `/` cuối (chi tiết tại [`backend/CONTRACT.md`](../backend/CONTRACT.md)).
- Danh sách trả về **mảng JSON trần** (`[...]`), tiền tệ là **số nguyên VND**, trường không có giá trị trả `null` (không trả `0` giả).
- Định dạng lỗi FastAPI chuẩn: `{"detail": "..."}` với HTTP `400/422` (input sai), `404` (không tìm thấy), `503` (DB chưa sẵn sàng).
- Mọi thay đổi schema JSON phải cập nhật đồng bộ ở **3 nơi**:
  1. `backend/app/api/schemas.py`
  2. `frontend/src/domain/types.ts`
  3. `backend/CONTRACT.md` + test smoke/contract

---

## 6. Quy ước Test, Lint & Git

### 6.1 Tiêu chuẩn Test

- **Domain:** bắt buộc có unit test thuần, không chạm DB/mạng.
- **Application / API:** test service bằng fake repository inject qua DI, **kèm** integration/smoke test trên pipeline thật.
- **Architecture guardrails:** giữ pass `backend/tests/test_architecture_layers.py` và `ai/tests/test_ai_architecture.py` (tự động quét AST cấm import vượt tầng).

### 6.2 Lệnh xác minh trước khi tạo PR / báo hoàn thành

```bash
# Backend
cd backend && python -m unittest discover -s tests -v

# Frontend
cd frontend && npm test && npm run lint && npm run build

# AI Service
cd ai && python -m unittest discover -s tests -v
```

### 6.3 Quy ước Git & Môi trường

- Commit theo chuẩn **Conventional Commits**: `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`.
- Không commit `.env`, SQLite output (`backend/.local/`), hay dữ liệu thô (`backend/data/`). Mỗi dịch vụ giữ `.env.example` chỉ chứa tên biến mẫu.
- Một PR không vừa refactor cấu trúc lớn vừa thêm nhiều tính năng mới không liên quan.
