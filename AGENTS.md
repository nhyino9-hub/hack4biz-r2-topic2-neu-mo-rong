# AGENTS.md — DOSANA (AI Merchant Revenue Assurance Agent)

> Tài liệu nạp nhanh cho **AI coding agents** và **thành viên team** (Hack4Biz 2026 · Vòng 2 · Đề tài 2 · Team NEU mở rộng).
> Mọi thay đổi code trong repo này **bắt buộc** tuân thủ kiến trúc phân tầng (**Layered Architecture**), **Dependency Injection (DI)** và **Design System** dưới đây.

## 1. Bản đồ tài liệu chuẩn (đọc trước khi code)

| Tài liệu | Khi nào bắt buộc đọc |
|---|---|
| [`docs/CODE_CONVENTION.md`](docs/CODE_CONVENTION.md) | Trước khi tạo hoặc sửa bất kỳ file nào trong `backend/`, `frontend/`, `ai/` |
| [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md) | Trước khi tạo hoặc sửa giao diện, CSS, component, chart trong `frontend/` |
| [`backend/CONTRACT.md`](backend/CONTRACT.md) | Trước khi chạm vào logic đối soát, công thức tiền VND, KPI, hoặc API JSON |
| [`docs/stack-va-deploy.md`](docs/stack-va-deploy.md) | Khi đụng tới biến môi trường, CORS, database (SQLite/Neon), deploy Vercel/Render |

## 2. Kiến trúc hệ thống & ranh giới dịch vụ

```text
Browser ──► Frontend (frontend/ · Vite + React 19 + TS)
                │  HTTP /api/* (JSON theo backend/CONTRACT.md)
                ▼
            Backend  (backend/  · Python 3.11+ + FastAPI)
             ├──► Database (SQLite local / Neon Postgres prod)
             └──► AI Service (ai/ · Python + FastAPI)
```

**Bất biến hệ thống:**
- **Frontend KHÔNG BAO GIỜ** gọi thẳng AI service hoặc database.
- **Advisory-only:** hệ thống chỉ đề xuất & tạo bản nháp; không tự động hoàn tiền, ghi sổ, hay đòi tiền.
- **Không PII trong API / log / repo:** cấm trả về hoặc log `customer_name`, `customer_phone`, SĐT, số tài khoản ngân hàng; mọi chuỗi evidence tự do phải đi qua `mask_text()`.
- **Tiền tệ là số nguyên VND:** tuyệt đối không dùng `float` trong logic tính tiền ở `backend/app/domain/`.

## 3. Quy tắc Layered Architecture + DI (Bắt buộc toàn repo)

Mọi dịch vụ (`backend/`, `frontend/`, `ai/`) chia thành **4 tầng** với chiều phụ thuộc **một chiều**:

```text
Presentation (api / screens / components)
      │  gọi qua DI (FastAPI Depends / React Context)
      ▼
Application  (services / use-cases + ports / interfaces)
      │  sử dụng                   ▲ implement (Dependency Inversion)
      ▼                            │
Domain       (models & pure rules) │
                                   │
Infrastructure (persistence / ingest / http / localStorage / llm)
```

- **Domain** (`domain/`): thuần logic nghiệp vụ. **Cấm** import framework (`fastapi`, `react`), I/O (`sqlite3`, `fetch`, `localStorage`, `os.environ`), hay các tầng trên.
- **Application** (`application/`): chứa **Ports** (`typing.Protocol` ở Python, `interface` ở TS), **Application Errors**, và **Services/Use-cases** nhận dependency qua constructor (`__init__` / factory). **Cấm** import adapter cụ thể ở Infrastructure.
- **Infrastructure** (`persistence/`, `ingest/`, `infrastructure/`): implement các Port từ `application/ports`. Mọi chi tiết SQLite/Postgres/HTTP/LLM/localStorage nằm gọn ở đây.
- **Presentation** (`api/`, `screens/`, `components/`): mỏng, chỉ lo parse/render và gọi Application service qua DI (`Depends(...)` ở FastAPI, `useAppServices()` ở React). **Cấm** gọi thẳng DB, `sqlite3`, `fetch`, hay khởi tạo adapter cụ thể.
- **Composition Root** (`container.py` ở Python, `src/di/` ở Frontend): **nơi duy nhất** nối adapter thật với service. Test được phép inject fake/mock qua container hoặc override DI.

> Các luật import tầng được kiểm tra tự động bằng test AST (`backend/tests/test_architecture_layers.py`, `ai/tests/test_ai_architecture.py`).

## 4. Quy tắc Design System (Frontend)

- Mọi màu sắc, surface, radius, shadow, status pill phải dùng **Design Token** định nghĩa trong `frontend/src/index.css` hoặc component chuẩn trong `frontend/src/components/ui/` (`Button`, `Card`, `Badge`, `StatusPill`, `ChannelBadge`, ...).
- **Cấm hardcode mã hex tùy tiện** trong `screens/` và feature `components/` (ngoại trừ cấu hình chart SVG/Recharts phải đọc từ hằng token dùng chung trong `src/lib/designTokens.ts`).
- Mọi số tiền VND, phần trăm, mã đơn hàng, ngày tháng phải dùng `tabular-nums`; tiền định dạng tiếng Việt qua `formatVnd()` trong `src/domain/rootCauses.ts`.

## 5. Lệnh kiểm chứng bắt buộc trước khi kết thúc công việc

| Phạm vi | Lệnh phải chạy và pass |
|---|---|
| Backend | `cd backend && python -m unittest discover -s tests -v` |
| Frontend | `cd frontend && npm test && npm run lint && npm run build` |
| AI service | `cd ai && python -m unittest discover -s tests -v` |

Không được báo "xong" khi test, lint hoặc typecheck còn lỗi.
