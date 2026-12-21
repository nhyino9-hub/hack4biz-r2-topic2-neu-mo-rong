# Kiến trúc & Luồng hoạt động Chi tiết AI Service V2 — DOSANA

> **Dự án:** DOSANA — AI Merchant Revenue Assurance Agent (Hack4Biz 2026 · Vòng 2 · Đề tài 2 · Team NEU mở rộng)  
> **Phiên bản:** `v2.0` (Hợp nhất Contextual AI Assistant + Python Agent Harness + BRD v1.1 7 tiêu chí) · **Cập nhật:** 20/12/2026  
> **Tài liệu nền giữ nguyên:** [`AI_ARCHITECTURE_FLOW.md`](AI_ARCHITECTURE_FLOW.md) (V1) · [`ai-agent-harness-proposal.md`](../../ai-agent-harness-proposal.md) (Đề xuất gốc) · [`BRD_DOSANA_v1.1.md`](../brd/BRD_DOSANA_v1.1.md) · [`CODE_CONVENTION.md`](../CODE_CONVENTION.md)  
> **Nguồn quyết định kiến trúc:** [`brainstorm-ai-architecture-harness-alignment.md`](../../_bmad-output/initiative-ai-advisory-flows/brainstorm-ai-architecture-harness-alignment/brainstorm-ai-architecture-harness-alignment.md)

---

## 0. Triết lý V2 — Nguyên tắc 99% / 1% & Hóa giải 6 xung đột V1–V2

Kiến trúc V2 **không xóa bỏ** V1 mà nâng cấp V1 thành lớp lõi công cụ phía dưới một **Trợ lý AI hiểu ngữ cảnh xuyên màn hình ("Hỏi AI")** và **Python Agent Harness điều tra có kiểm chứng**. Toàn bộ hệ thống giữ một triết lý thống nhất:

> **Nguyên tắc 99% / 1% (Advisory-only):** AI hỗ trợ tới **99%** thao tác tìm kiếm, giải thích, đối chiếu tái tính trên snapshot, điều hướng màn hình, lọc danh sách và điền sẵn bản nháp — nhưng **1% chốt tiền, sửa sổ kế toán, hoàn tiền, gửi khiếu nại và bấm Duyệt** luôn thuộc về bộ luật xác định ở Backend và con người.

### Bảng hóa giải 6 xung đột giữa V1 và V2

| # | Xung đột (V1 vs. V2) | Giải pháp kiến trúc đã triển khai ở V2 |
|---|---|---|
| **1** | V1: *Không chatbot tự do* vs. V2: *Hỏi AI hội thoại xuyên màn hình* | **Tự do đầu vào, đường ray đầu ra:** `POST /v1/assistant/query` nhận câu hỏi tự nhiên kèm `page_context` + `target_context` + `thread_id`, định tuyến vào công cụ xác định / 6 endpoint V1 và luôn trả JSON có cấu trúc (`status`, `answer`, `facts`, `filters_used`, `evidence_refs`, `ui_actions[]`) qua cổng hậu kiểm cứng `< 5ms`. |
| **2** | V1: *AI cấm tính tiền* vs. V2: *Sandbox tự tính lại & phản biện Backend* | **Shadow-Ledger Proof:** Agent chỉ được chạy truy vấn chỉ-đọc bằng số nguyên `int` VND trên `SnapshotData` đóng dấu `snapshot_id` + `rule_version`. Kết quả không bao giờ ghi đè số chính thức mà đóng gói thành `DiscrepancyProof` (số quan sát vs. số tái tính + `delta_vnd` + câu SQL tái lập + `evidence_ids`) để Verifier bằng code kiểm chứng. |
| **3** | V1: *Stateless `<= 25s`* vs. V2: *Multi-agent & trạng thái hội thoại* | **Tách 2 nhịp chạy:** Hỏi đáp/thống kê/V1 chạy đồng bộ trong trần `<= 25s`; điều tra sâu chạy `PythonAgentHarnessRuntime` (song song hóa tool + Agent A/B, checkpoint compaction, phát `ProgressEvent` qua NDJSON stream). |
| **4** | V1: *`Backend → AI` 1 chiều* vs. V2: *Agent gọi Tool Gateway* | **Cắm qua `ToolGatewayPort`:** `ai/` không đụng DB ngoài trực tiếp; hiện dùng `LocalDatasetToolAdapter` đọc bộ 2.400 đơn để dev/test độc lập, khi tích hợp Production chỉ đổi 1 dòng trong `ai/app/container.py` sang `HttpBackendToolAdapter`. |
| **5** | V1: *Python thuần + Gemini REST* vs. V2: *Fork Codex CLI (Rust + Bubblewrap)* | **Python Agent Harness sau `InvestigationRuntimePort`:** Tái hiện đầy đủ pattern Codex CLI bằng Python 3.11+ theo 4 tầng DI, dùng `sqlite3 :memory:` (`PRAGMA query_only = ON`) sau `SandboxRunnerPort`, cắm thẳng Gemini/OpenRouter/Mock; về sau vẫn cắm được `CodexCliAdapter` mà không sửa domain/application. |
| **6** | V1: *Khóa cứng 0-LLM `IN_TRANSIT`/`NONE`* vs. V2: *Cho phép "Kiểm tra lại"* | **Tách đường nhanh & đường điều tra:** `/v1/explain` vẫn đi Nhánh 0 (0-LLM) và `/v1/draft` vẫn khóa cứng `409`; khi người dùng chủ động yêu cầu *"Kiểm tra lại"*, Agent được kiểm tra bằng chứng/giả định trên snapshot nhưng vẫn khóa mọi hành động đòi tiền. |

---

## 1. Tổng quan hệ thống 3 tầng đã triển khai

```mermaid
flowchart LR
    USER["Chủ shop / Kế toán / RM"] --> FE["Frontend (frontend/ · React 19 + TS)<br/>Nút Hỏi AI · AssistantPanel · ActionDispatcher"]
    FE -->|"HTTP /api/* JSON (VITE_API_URL)"| BE["Backend (backend/ · FastAPI)<br/>B1 Read + AiBridgeService (PII mask, Consent, 65s timeout)"]
    BE -->|SQL| DB[("SQLite local / Neon Postgres")]
    BE -->|"HTTP /v1/* + X-Internal-API-Key"| AI["AI Service (ai/ · FastAPI · 4 tầng DI)"]

    subgraph AI_V2["Bên trong ai/ — Kiến trúc V2 hợp nhất"]
        direction TB
        AUTH["ASGI Auth (401 trước 422) + Pydantic extra='ignore'"]
        ASSIST["AssistantService (V2)<br/>page_context · thread scope · RBAC/Consent · ui_actions[]"]
        V1["6 Endpoint V1 (Tool nội bộ)<br/>Dual-Track S1/S2 + RAG 2 ngăn + 7 tiêu chí BRD v1.1"]
        HARNESS["InvestigationRuntimePort<br/>PythonAgentHarnessRuntime (Agent A // B → C → Verifier)"]
        SANDBOX["SandboxRunnerPort<br/>SqliteMemorySandboxAdapter (SELECT-only · int VND)"]
        TOOLS["ToolGatewayPort<br/>LocalDatasetToolAdapter (2.400 đơn, strip PII)"]

        AUTH --> ASSIST
        AUTH --> V1
        ASSIST --> V1
        ASSIST --> TOOLS
        ASSIST --> HARNESS
        HARNESS --> TOOLS
        HARNESS --> SANDBOX
    end

    AI --> AI_V2
    V1 & HARNESS --> LLM["Gemini REST (x-goog-api-key) / OpenRouter / Mock"]
```

### Quy ước bất biến toàn hệ thống
1. **Frontend KHÔNG BAO GIỜ** gọi trực tiếp `AI_URL` hay giữ `AI_INTERNAL_KEY` / API key model.
2. **Backend (`AiBridgeService`)** kiểm tra tồn tại tài nguyên (`404`), ép Consent `REVOKED` từ DB (fail-closed), chạy `mask_text()` cho câu hỏi, lịch sử chat và `evidence[].summary`, gọi `ai/` với timeout `65s` và dịch lỗi chuẩn (`403` / `409` / `503` / `504`).
3. **Đồng bộ 7 tiêu chí chấm kênh (`BRD_DOSANA_v1.1.md §11.1`):** Toàn bộ Luồng 2 (`/v1/vpbank-advisory`) và công cụ chấm kênh của Assistant dùng đủ **7 tiêu chí trọng số P-13 (tổng 100)**:
   - `fee_vs_contract` (`15`), `effective_fee_rate` (`15`), `settlement_speed` (`20`), `match_rate` (`20`), `exposure_at_risk` (`15`), `ageing_profile` (`5`), `provider_concentration` (`10`).

---

## 2. Kiến trúc 4 tầng + 3 Port cắm nóng bên trong `ai/`

Cả 3 dịch vụ (`ai/`, `backend/`, `frontend/`) tuân thủ ma trận cấm import tầng (kiểm tra tự động bằng AST trong `ai/tests/test_ai_architecture.py`, `backend/tests/test_architecture_layers.py` và `frontend/src/architecture.test.ts`).

### Cấu trúc mã nguồn thực tế của `ai/`

```text
ai/app/
├── config.py                              # AiConfig.from_env(): OS env > .env gốc > mặc định
├── container.py                           # Composition Root duy nhất: nối LLM, RAG & 3 Port V2
├── main.py                                # create_app(), lifespan đóng httpx.Client, ASGI auth, error handlers
├── domain/                                # Tầng 3: Thuần nghiệp vụ (ZERO I/O, ZERO framework)
│   ├── models.py                          # Models V1 (7 tiêu chí) + V2 (UiAction, SnapshotData, DiscrepancyProof, InvestigationReport)
│   ├── pii.py                             # mask_text(text, allowlist=...) + escape_reconciliation_tags()
│   ├── guardrails.py                      # Consent fail-closed, G3 VND/record_id, R4 0%, CS3a, validate_ui_actions(), validate_discrepancy_proof()
│   ├── fallbacks.py                       # Nhánh 0 (0-LLM IN_TRANSIT/NONE) + Fallback tiếng Việt cho cả 3 luồng
│   └── prompts.py                         # SYSTEM_PROMPT_BASE + prompt V1 & Agent A/B điều tra
├── application/                           # Tầng 2: Use-Cases + Ports (tất cả Protocol dùng synchronous def)
│   ├── ports.py                           # FastDecisionPort, SlowReasonerPort, KnowledgeRetrieverPort + ToolGatewayPort, SandboxRunnerPort, InvestigationRuntimePort
│   ├── errors.py                          # ConsentRequiredError, DraftLockedError, ProviderCallError
│   ├── harness.py                         # FastSlowHarness (<=25s monotonic, Noul >=0.75, Choice <0.65, trace_meta an toàn)
│   ├── advisor_service.py                 # Luồng 1: /v1/explain, /v1/draft (tương thích ngược legacy LlmProviderPort)
│   ├── vpbank_service.py                  # Luồng 2: /v1/vpbank-suggestion, /v1/vpbank-advisory (7 tiêu chí, R4)
│   ├── summary_service.py                 # Luồng 3: /v1/period-summary, /v1/cashflow-summary (dual consent cho bank)
│   └── assistant_service.py               # V2 Contextual Assistant: intent router, scope reset, RM guard, ui_actions[]
├── infrastructure/                        # Tầng 4: Adapters cụ thể
│   ├── gemini_adapter.py                  # GeminiFastAdapter / GeminiSlowAdapter (header x-goog-api-key, thinkingConfig)
│   ├── openrouter_adapter.py              # OpenRouterFastAdapter / OpenRouterSlowAdapter (strict json_schema)
│   ├── mock_adapters.py                   # MockFastDecisionAdapter / MockSlowReasonerAdapter
│   ├── local_dataset_tools.py             # Implements ToolGatewayPort (đọc SQLite + CSV 2.400 đơn, strip payer_name, case_events +07:00)
│   ├── sqlite_sandbox.py                  # Implements SandboxRunnerPort (sqlite3 :memory:, PRAGMA query_only=ON, Shadow-Ledger Proof)
│   ├── python_harness_runtime.py          # Implements InvestigationRuntimePort (parallel gather, checkpoint, Agent A/B/C, Verifier)
│   └── knowledge/
│       ├── retriever.py                   # LocalKnowledgeRetriever (importlib.resources, startup R4 0% scan)
│       ├── reconciliation_playbook.json   # Ngăn 1: Sổ tay đối soát & quy tắc duyệt 1/2 cấp
│       └── vpbank_official_2026_08.json   # Ngăn 2: Biểu phí VPBank 01/08/2026 chưa VAT (0% = cấm)
└── api/                                   # Tầng 1: Presentation mỏng (FastAPI + Pydantic v2 extra="ignore")
    ├── auth.py                            # InternalApiKeyMiddleware (401 trước 422, /health công khai)
    ├── dependencies.py                    # Thread-safe lazy AiContainer + Depends providers
    ├── schemas.py                         # Pydantic v2 DTOs cho V1 + V2
    ├── routes.py                          # /health + gắn 4 router con
    ├── routes_orders.py                   # POST /v1/explain, /v1/draft
    ├── routes_vpbank.py                   # POST /v1/vpbank-suggestion, /v1/vpbank-advisory
    ├── routes_summary.py                  # POST /v1/period-summary, /v1/cashflow-summary
    └── routes_assistant.py                # POST /v1/assistant/query, /v1/assistant/query/stream, GET /v1/assistant/investigations/{id}
```

### Hợp đồng 3 Port cắm nóng V2

| Port (`ai/app/application/ports.py`) | Adapter hiện tại (Local-First / Free-Tier Ready) | Đường nâng cấp (chỉ đổi 1 dòng ở `container.py`) |
|---|---|---|
| **`ToolGatewayPort`** | `LocalDatasetToolAdapter` — đọc trực tiếp `backend/.local/reconciliation.sqlite` & CSV `backend/data/`, loại bỏ cột `payer_name`, tính `case_events` theo `+07:00`. | Cắm `HttpBackendToolAdapter` gọi API đọc Data Pool / Neon Postgres khi tách riêng dịch vụ trên cloud. |
| **`SandboxRunnerPort`** | `SqliteMemorySandboxAdapter` — nạp `SnapshotData` vào `sqlite3 :memory:` với `PRAGMA query_only = ON`, chặn mọi lệnh khác `SELECT`, xuất `DiscrepancyProof` số nguyên VND. | Cắm `DuckDbSandboxAdapter` hoặc container sandbox cô lập khi quy mô snapshot lớn hơn. |
| **`InvestigationRuntimePort`** | `PythonAgentHarnessRuntime` — thu thập tool song song, checkpoint compaction, chạy độc lập Agent A // Agent B (+ Agent C khi bất đồng), Code Verifier. | Cắm `CodexCliRuntimeAdapter` nếu triển khai trên server Linux có khóa OpenAI Responses API. |

---

## 3. Luồng điều tra System 2 Multi-Agent & Shadow-Ledger Proof

```mermaid
sequenceDiagram
    autonumber
    participant UI as Frontend (AssistantPanel)
    participant BE as Backend (/api/assistant/query)
    participant AS as AssistantService (ai/)
    participant RT as PythonAgentHarnessRuntime
    participant TG as ToolGatewayPort (Snapshot)
    participant SB as SqliteMemorySandboxAdapter
    participant VER as Code Verifier & Voting

    UI->>BE: POST /api/assistant/query (page_context, explicit_reinvestigate=true)
    BE->>BE: Kiểm 404 merchant, ép Consent DB, mask_text()
    BE->>AS: POST /v1/assistant/query + X-Internal-API-Key
    AS->>AS: Kiểm Consent fail-closed, RBAC, scope reset khi đổi shop
    AS->>RT: investigate(merchant_id, order_id, question, as_of_date)

    par Batch 1 — Thu thập dữ liệu song song
        RT->>TG: get_order_context(merchant_id, order_id)
        RT->>TG: create_snapshot(merchant_id, order_id) [đã strip PII]
        RT->>RT: RAG Ngăn 1 (reconciliation_playbook)
    end

    RT->>SB: verify_shadow_ledger(snapshot, order_id) [PRAGMA query_only=ON]
    SB-->>RT: DiscrepancyProof[] (int VND + SELECT tái lập + evidence_ids)
    RT->>RT: Compaction Checkpoint (snapshot_id, rule_version, proofs)

    par Batch 2 — 2 Agent điều tra độc lập
        RT->>RT: Agent A (Xuôi dòng: Đơn -> Payment/Refund -> Settlement)
        RT->>RT: Agent B (Ngược dòng: Settlement/Hợp đồng -> Payment -> Đơn)
    end

    alt Agent A và Agent B bất đồng giả thuyết
        RT->>RT: Kích hoạt Agent C phân xử độc lập trên cùng snapshot
    end

    RT->>VER: validate_discrepancy_proof() + đếm phiếu (2/2 hoặc 2/3)
    VER-->>RT: confirmed | discrepancy_found | needs_review (nếu thiếu chứng từ)
    RT-->>AS: InvestigationReport + ProgressEvent[] + HarnessTelemetry
    AS-->>BE: AssistantResponse (answer, facts, proofs, ui_actions[], investigation_id)
    BE-->>UI: 200 OK JSON
    UI->>UI: Hiển thị Shadow-Ledger Proof + thực thi safe ui_actions[]
```

---

## 4. Hợp đồng API V2 & Bề mặt Thao tác UI an toàn (`ui_actions[]`)

### 4.1 Danh mục Endpoint kết nối 3 tầng

| Endpoint Frontend gọi (Backend `:8000`) | Endpoint nội bộ AI Service (`:8001`) | Vai trò |
|---|---|---|
| `POST /api/orders/{order_id}/explain` | `POST /v1/explain` | Giải thích đơn (Nhánh 0 0-LLM / S1 Nhanh / Leo thang S2 + RAG) |
| `POST /api/orders/{order_id}/draft` | `POST /v1/draft` | Soạn nháp `claim` / `refund` / `journal` (khóa cứng `409` với `IN_TRANSIT`/`NONE`) |
| `POST /api/orders/{order_id}/vpbank-suggestion` | `POST /v1/vpbank-suggestion` | Gợi ý dịch vụ VPBank theo 1 đơn (R4, cấm `"0%"`) |
| `POST /api/merchants/{merchant_id}/vpbank-advisory` | `POST /v1/vpbank-advisory` | Tư vấn kênh & VPBank theo **7 tiêu chí BRD v1.1** |
| `POST /api/merchants/{merchant_id}/period-summary` | `POST /v1/period-summary` | Tóm tắt báo cáo kỳ đúng 3 mục |
| `POST /api/merchants/{merchant_id}/cashflow-summary` | `POST /v1/cashflow-summary` | Tóm tắt dòng tiền 2 góc nhìn (`merchant` / `bank` cần consent kép) |
| `POST /api/assistant/query` | `POST /v1/assistant/query` | **Trợ lý V2 hiểu ngữ cảnh**, hỏi xuyên màn hình, điều tra System 2 & trả `ui_actions[]` |
| *(Trực tiếp nội bộ / sẵn sàng proxy)* | `POST /v1/assistant/query/stream` | Stream NDJSON từng `ProgressEvent` trước bản tin `final` |
| `GET /api/assistant/investigations/{id}?merchant_id=...` | `GET /v1/assistant/investigations/{id}` | Tra lại báo cáo điều tra theo đúng phạm vi cửa hàng (`404` nếu khác shop) |

### 4.2 Tập `ui_actions[]` an toàn (Whitelist 2 lớp: Backend/AI & Frontend)

| `type` | Hành vi trên Frontend (`App.tsx` ActionDispatcher) | Ràng buộc Advisory-only |
|---|---|---|
| `navigate` | Chuyển trang theo `screen_id` (`SC-1`..`SC-7`). | Chỉ điều hướng xem. |
| `apply_filter` | Chuyển sang `SC-2` và áp bộ lọc kênh/nguyên nhân/kỳ. | Chỉ lọc dữ liệu hiển thị. |
| `open_order` | Mở đúng màn Chi tiết đơn `SC-3` (`order_id`). | Chỉ mở màn xem chứng từ. |
| `highlight_evidence` | Mở đơn và hiện banner đánh dấu danh sách `evidence_ids`. | Không sửa chứng từ. |
| `prefill_draft` | Mở đơn & hiển thị bản nháp chuẩn bị sẵn kèm nút **Chép** (`requires_confirm=true`). | **Cấm tuyệt đối** `auto_approve`, `auto_send`, `execute_refund`, `post_journal` — luôn dừng trước bước duyệt thủ công. |

---

## 5. Ma trận An toàn, Phân quyền & Thống kê vòng đời

- **Thứ tự chặn lỗi tại `ai/`:** `401 Unauthorized` (ASGI Auth, trước `422`) → `422 Unprocessable Entity` (Pydantic `extra="ignore"`) → `403 Forbidden` (Consent fail-closed) → `409 Conflict` (Khóa nháp `IN_TRANSIT`/`NONE`) → `200 OK`.
- **Đổi cửa hàng trong cùng `thread_id`:** `AssistantService` phát hiện thay đổi `merchant_id`, làm mới phạm vi nhớ ngữ cảnh để không trộn dữ liệu shop cũ sang shop mới.
- **Góc nhìn RM (`actor_role="rm_vpbank"`, `SC-7`):** Bắt buộc đồng ý kép (`ai_explanation=true` VÀ `vpbank_sharing=true`); chỉ trả chỉ số tổng hợp của các shop nằm trong `authorized_merchant_ids`, trả `status="denied"` nếu yêu cầu chi tiết 1 mã đơn cụ thể.
- **Thống kê vòng đời hồ sơ (`+07:00`):** Tính theo `distinct case_id` (`new_created`, `resolved` chỉ tính `CLOSED`/`Đã đóng`, `open_at_end`), loại `NONE`/`IN_TRANSIT`; nếu thiếu dữ liệu sự kiện trả `status="needs_review"` với `coverage_sufficient=false`, **không bao giờ trả `0` giả**.

---

## 6. Trạng thái triển khai & Lộ trình sau bản V2.0

- **Đã hoàn tất (MUST + SHOULD):** Toàn bộ 3 dịch vụ `ai/` (`29/29` test), `backend/` (`151/151` test), `frontend/` (`48/48` test + `oxlint` 0 lỗi + `vite build` xanh).
- **Rổ COULD (mở rộng nhanh khi cần):** Ghim nhiều đối tượng cùng lúc vào một cuộc hội thoại; bộ benchmark định lượng 1-Agent vs. 2-Agent Voting; Deferred tool search; `HttpBackendToolAdapter` khi tách hoàn toàn dữ liệu sang Postgres.
- **Rổ Future (theo Mục 8.2 của đề xuất gốc):** Self-host Local LLM/GPU (FP8, KV-cache, speculative decoding, VPC), Fork Codex CLI Rust + Bubblewrap trên Linux, Data Lake/connector API ngân hàng thật, nhúng vào Shop Thịnh Vượng / VPBank NEOBiz.
