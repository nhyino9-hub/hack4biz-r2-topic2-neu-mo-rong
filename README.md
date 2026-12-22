# DOSANA — AI Merchant Revenue Assurance Agent

> **Hack4Biz 2026 · Round 2 · Topic 2 · Team NEU Mở Rộng**  
> An **advisory-only** multi-channel revenue reconciliation, exception triage, and cashflow health platform for Vietnamese SMEs and household businesses, built with VPBank payment & credit advisory integration.

---

## 1. Key Capabilities & System Invariants

- **Deterministic Integer-VND Reconciliation (`backend/`):** Reconciles 18 operational tables across 40 merchants and 2,400 orders (Web, POS, Shopee, TikTok, Lazada, Grab, ShopeeFood, COD) against effective provider contracts (`effective_from <= order_date <= effective_to`), classifying 22 root causes with strict `int` VND math (zero floats).
- **Strict Separation of `IN_TRANSIT` vs. Realized Loss:** In-transit receivables within SLA are never counted as loss or matched revenue, and all claim/refund/manual-close drafts remain locked until overdue.
- **Human-in-the-Loop Governance & Two-Mode Approval:**
  - **Household Business (`HKD`):** `SOLE_OWNER_2STEP` — two-step owner confirmation; accountants cannot approve on behalf of the owner (`403`).
  - **SME Enterprise:** `DUAL_CONTROL` — Maker–Checker dual approval blocking self-approval/duplicate approvers (`409`) and blocking policy downgrade (`403`).
  - **Level-2 Approval Threshold:** Mandatory whenever `abs(open_exposure_vnd) > 1,000,000 VND` or `changes_books = true`.
- **Advisory-Only Bilingual AI Assistant (`ai/`):** Contextual Q&A (VI / EN), deterministic FAQ & built-in step-by-step project user guides (`get_user_guide` + **"Hướng dẫn sử dụng"** fallback button alongside AI chat suggestions), 3-mode tool-calling agent (14 role-scoped tools), direct System 2 Shadow-Ledger SQLite read-only sandbox verification (full merchant snapshot with `_vnd` SQL alias validation), hardened grounding (full & scaled `triệu`/`tỷ`/`nghìn` VND, order counts, percentages, order IDs, dates), and safe UI action suggestions. Never executes refunds, journal entries, or claims.
- **Zalo Bot Platform Integration (`backend/`):** Supports slash commands (`/help`, `/shops`, `/switch`, `/summary`, `/reset`), natural-language AI chat with merchant-scoped memory, and PII-masked proactive daily summary alerts.
- **Privacy & Purpose-Separated Consent:** Zero PII in API responses, prompts, or logs (`mask_text()` enforced across free-text evidence); three independent consent switches (`data_processing`, `ai_explanation`, `vpbank_sharing`) enforced fail-closed at the backend.

---

## 2. Architecture

```text
Browser (Web) ──► Frontend (frontend/ · Vite + React 19 + TypeScript · Vercel)
                      │  HTTPS /api/* + X-Session-Token (per backend/CONTRACT.md)
                      ▼
Zalo Bot ───────► Backend  (backend/  · Python 3.11+ + FastAPI · Render Docker)
                   ├──► Database (SQLite local / reconciliation.sqlite)
                   └──► AI Service (ai/ · FastAPI Internal :8001 · RAG + SQLite Sandbox)
                          └──► LLM & Embeddings (Gemini / OpenRouter / OpenAI)
```

Every service follows **4-layer Clean/Layered Architecture + Dependency Injection** (`Presentation → Application → Domain ← Infrastructure`), enforced automatically by AST architecture tests (`backend/tests/test_architecture_layers.py`, `ai/tests/test_ai_architecture.py`, `frontend/src/architecture.test.ts`).

> See [`docs/ARCHITECTURE_DIAGRAM.md`](docs/ARCHITECTURE_DIAGRAM.md) for the complete Mermaid **System Architecture**, **4-Layer DI Blueprint**, **AI Assistant & Guardrails Pipeline**, **Request Lifecycle Sequence Diagrams** (Web + Zalo), **Deployment Topology**, and **Codebase Onboarding Guide**.

---

## 3. Quick Start

### Option A: Mock Mode (Frontend Only — Fastest)

Requires **Node.js 20+**. Uses sample fixtures in `frontend/public/mock/`.

```bash
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173` (optional hero preview: `http://localhost:5173/?demo=hero`).

### Option B: Full Live Stack (Backend + AI Service + Frontend)

Requires **Python 3.11+**, **Node.js 20+**, and the raw hackathon dataset placed outside Git under `backend/data/`:

```text
backend/data/
├── data/revenue_assurance.sqlite
├── reference/*.csv
└── practice_set/practice_t2_payouts.csv
```

1. **Install dependencies & run reconciliation pipeline:**

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install -e ".[dev]"
python -m app.cli run
```

This reads all 18 tables (40 merchants, 2,400 orders) and writes `backend/.local/reconciliation.sqlite`.

2. **Start the 3 services (3 terminals):**

```powershell
# Terminal 1 — AI Service (port 8001; set AI_PROVIDER=mock, openrouter, or gemini)
cd ai
pip install -e ".[dev]"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# Terminal 2 — Backend API (port 8000)
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 3 — Frontend connected to Live Backend (port 5173)
cd frontend
npm ci
$env:VITE_API_URL = "http://127.0.0.1:8000/api"   # macOS/Linux: export VITE_API_URL=http://127.0.0.1:8000/api
npm run dev -- --host 127.0.0.1 --port 5173
```

Health checks:
- AI Service: `GET http://127.0.0.1:8001/health` → `200 {"status": "ok"}`
- Backend API: `GET http://127.0.0.1:8000/health` → `200 {"status": "ok"}`
- Frontend: `http://127.0.0.1:5173/`

*(See `.env.example`, `backend/.env.example`, and `ai/.env.example` for optional Google Sign-In, OpenRouter/Gemini LLM, Neon Postgres, and Zalo Bot configuration.)*

---

## 4. Testing

### Automated Test Suites

Run all checks before merging or deploying:

| Service | Command | Verified Coverage |
|---|---|---|
| **Backend** | `cd backend && python -m unittest discover -s tests -v` | **204 tests** (reconciliation formulas, contract dates, exposure, KPI, RBAC/sessions, approval policies, consent gates, Zalo bot, layered architecture AST) |
| **AI Service** | `cd ai && python -m unittest discover -s tests -v` | **86 tests** (bilingual guardrails, FAQ & feature user guides, fallback guide button + AI prompts, 3-mode agent, scaled VND/count/percentage grounding, `_vnd` SQL alias enforcement, full merchant snapshot, direct System 2 reinvestigation, Shadow-Ledger Proof 1 & 2, layered architecture AST) |
| **Frontend** | `cd frontend && npm test && npm run lint && npm run build` | **119 unit tests** (KPI, cashflow health, consent gates, approval rules, assistant fallback & offline user guide, i18n parity, DI/architecture guardrails), **0 lint errors** (`oxlint`), clean `tsc -b && vite build` |

### Four Core Demo Scenarios (As-of `2026-12-02`, `Asia/Ho_Chi_Minh`)

| Scenario | Order ID | Merchant ID | Root Cause & Financial Profile | Expected System Behavior |
|---|---|---|---|---|
| **TS-1: Money at Risk (Overdue COD)** | `ORD-00047` | `MCH-018` *(HKD)* | `COD_NOT_REMITTED` · Exposure `+418,460 VND` (`<= 1,000,000 VND`, `changes_books = false`) | Approval Level 1 (`SOLE_OWNER_2STEP` for HKD); claim draft enabled; AI advisory-only explanation grounded to evidence IDs. |
| **TS-2: Customer Overpayment (Priority P1)** | `ORD-00373` | `MCH-011` *(SME)* | `DUPLICATE_CAPTURE` · Charged `931,000 VND` twice; net held exposure `-922,807 VND` (`changes_books = true`) | Priority `P1`, Approval Level 2 (`DUAL_CONTROL` Maker–Checker; same approver blocked with `409`); refund draft explicitly splits gross refund (`931,000 VND`) vs. net exposure (`-922,807 VND`). |
| **TS-3: Not Lost, Do Not Claim (`IN_TRANSIT`)** | `ORD-02186` | `MCH-018` *(HKD)* | `IN_TRANSIT` · Contractual net `120,990 VND`, open exposure `0 VND` (within SLA as of `2026-12-02`) | Shown separately from realized loss; Approval Level `0`; claim, refund, and manual-close actions strictly locked (`409`). |
| **TS-4: High-Value Exposure (`> 1M VND`)** | `ORD-01646` | `MCH-030` | `COD_NOT_REMITTED` · Exposure `+2,483,020 VND` (`> 1,000,000 VND`) | Automatically escalates to Approval Level 2 due to exceeding the `1,000,000 VND` threshold; stops at `PENDING_APPROVAL` after step 1 until step 2 confirmation. |
| **Bonus — System 2 Card-Rail Investigation** | `ORD-00223` | `MCH-028` | `FEE_OVERCHARGE` · OnePay `CARD` observed fee `25,034 VND` vs. `CTR-0324` (`CARD_DOM`, `5,034 VND`) & `CTR-0325` (`CARD_INT`, `7,865 VND`) | `rail_assumption = true`, `contractual_net_vnd = null`, estimated exposure `+20,000 VND`; System 2 SQLite sandbox cross-checks both rails and flags `needs_review` for card-rail proof. |

### Key Security & Control Verification Checks

- **Fail-Closed Auth & RBAC:** Unauthenticated calls to protected merchant endpoints return `401`; `rm_vpbank` role is restricted to aggregate views (`SC-5`, `SC-6`, `SC-7`) and blocked (`403`) from order-level endpoints and audit logs.
- **Consent Enforcement:** Revoking `ai_explanation` blocks AI explain/draft/chat (`403`); revoking `vpbank_sharing` blocks `rm_vpbank` access (`403`).
- **Self-Approval & Downgrade Prevention:** Duplicate approver names (including Vietnamese Unicode NFC/NFD & case variants) return `409`; attempting to downgrade an SME from `DUAL_CONTROL` to `SOLE_OWNER_2STEP` returns `403`.
- **PII Masking:** Phone numbers, bank account numbers, and emails in free-text reasons or evidence are masked before storage, API serialization, or LLM prompting.

---

## 5. Documentation Map

| Document | Purpose |
|---|---|
| [`AGENTS.md`](AGENTS.md) | System invariants, architecture rules, and mandatory verification commands |
| [`docs/ARCHITECTURE_DIAGRAM.md`](docs/ARCHITECTURE_DIAGRAM.md) | Full Mermaid system/layered/AI/sequence/deployment architecture diagrams & codebase onboarding guide |
| [`backend/CONTRACT.md`](backend/CONTRACT.md) | Frozen B1 reconciliation formulas, integer-VND rules, KPI definitions, and API contract |
| [`docs/CODE_CONVENTION.md`](docs/CODE_CONVENTION.md) | 4-layer architecture & DI conventions across Backend, Frontend, and AI Service |
| [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md) | Design tokens, component primitives, and typography rules |
| [`docs/HUONG_DAN_CHAY_VA_TEST.md`](docs/HUONG_DAN_CHAY_VA_TEST.md) | Detailed local setup guide and Happy Case walkthrough |
| [`docs/KICH_BAN_KIEM_THU_TOAN_DU_AN.md`](docs/KICH_BAN_KIEM_THU_TOAN_DU_AN.md) | Full E2E QA checklist and bilingual AI chatbot test scenarios |
| [`docs/stack-va-deploy.md`](docs/stack-va-deploy.md) | Environment variables, CORS, SQLite/Neon Postgres, and Render/Vercel deployment |
