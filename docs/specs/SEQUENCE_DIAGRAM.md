# Sequence Diagram — Khung chuẩn & Mẫu thật

> **Dự án:** DOSANA — AI Merchant Revenue Assurance Agent (Hack4Biz 2026 · Vòng 2 · Đề tài 2 · Team NEU mở rộng)  
> **Phiên bản:** `v1.1` (đã rà soát & cập nhật sau `bmad-review`) · **Cập nhật:** 17/12/2026 · **Liên kết:** [`API_SPEC.md`](API_SPEC.md) · [`PROMPT_DOC.md`](PROMPT_DOC.md)  
> **Phụ trách nội bộ:** Huy (AI & Tích hợp) + Thịnh (Backend) · **Mục đích sử dụng:** BRD mục 5 & 8 (hạng mục `#06`), tài liệu kỹ thuật nộp vòng 2

---

## Phần 1 — Khung chuẩn Sequence Diagram (Quy ước & Bất biến)

### 1.1 Danh sách 6 nhóm thành phần chuẩn

Mọi sơ đồ tuần tự trong dự án DOSANA chỉ sử dụng **6 nhóm thành phần chuẩn** theo đúng ranh giới kiến trúc 4 tầng trong [`AGENTS.md`](../../AGENTS.md) *(tác nhân `U` có thể tách thành `Maker` và `Checker` trong các luồng phê duyệt)*:

| Alias | Tên hiển thị | Vai trò & Ranh giới trách nhiệm |
|---|---|---|
| `U` | **Chủ cửa hàng / Kế toán (Maker / Checker)** | Người dùng cuối; luôn giữ quyền kiểm tra và quyết định cuối cùng. |
| `FE` | **Frontend (React · Vercel)** | Hiển thị giao diện, kiểm tra hợp lệ đầu vào cơ bản, **chỉ gọi Backend `/api/*`**, không gọi thẳng AI hay DB. |
| `BE` | **Backend API (FastAPI)** | Điều phối nghiệp vụ, kiểm tra **Consent Gate**, chặn sớm `IN_TRANSIT`, che **PII (`mask_text`)**, khóa **Maker–Checker**, gửi `X-Internal-API-Key` sang AI và lưu vết **Audit Log**. |
| `DB` | **Database (SQLite / Neon Postgres)** | Lưu `reconciliation_results`, `action_proposals`, `merchant_consents`, `audit_logs`, `ai_analyses`. |
| `AI` | **AI Service (FastAPI · Render)** | Xác thực `X-Internal-API-Key`, giữ guardrail tầng 2 (Consent + khóa `IN_TRANSIT` + hậu kiểm số tiền VND + bộ sinh mẫu xác định fallback khi LLM quá 25s), ghép prompt và RAG biểu phí VPBank. |
| `LLM` | **LLM Provider (Gemini / nhà cung cấp dự phòng)** | Sinh giải thích tiếng Việt và bản nháp theo JSON schema cố định; **không** tự tính hay sửa số tiền VND. *(Cơ chế fallback mẫu xác định nằm bên trong `AI Service`, xem [`PROMPT_DOC.md`](PROMPT_DOC.md) §1.2 G6.)* |

### 1.2 Checklist 6 bất biến bắt buộc trên sơ đồ

1. **Không có mũi tên trực tiếp** từ `FE` sang `DB`, `AI`, hoặc `LLM`.
2. **Có khối rẽ nhánh kiểm tra Consent (`alt`)** trước mọi nhánh đọc cache/gọi `AI` (gồm cả `/vpbank-suggestion`) và kiểm tra lại Consent sau khi LLM trả về để chống thu hồi giữa chừng.
3. **Có bước xác thực nội bộ `X-Internal-API-Key`** trên mọi yêu cầu `BE → AI` (`/v1/*`).
4. **Có bước `mask_text()`** (che số điện thoại (SĐT), số tài khoản (STK), loại bỏ tên người mua) tại `BE` trước khi gửi sang `AI` (và trên cả ghi chú `note`/`reason` của B2), kèm kiểm tra tầng 2 tại `AI` trước khi gọi `LLM`.
5. **Có nhánh chặn cứng `IN_TRANSIT` trả `409 Conflict`** ngay tại `BE` trước khi gọi `AI` (và lớp chặn tầng 2 tại `AI`), đảm bảo 0 khiếu nại nhầm tiền đang về.
6. **Mọi phản hồi từ `AI` đều gắn `advisory_only = true`**, và mọi hành động thực thi đều đi qua phê duyệt có định danh người lập/người duyệt khác nhau (`1 cấp` hoặc `2 cấp độc lập`), cập nhật đúng khóa `(order_id, rule_version, as_of_date)` và ghi `audit_logs`.

---

## Phần 2 — 1 Mẫu thật hoàn chỉnh: Vòng đời xử lý đơn `ORD-00047` (`MCH-018`)

> **Ngữ cảnh thật:** Đơn `ORD-00047` của cửa hàng `MCH-018` (kênh `WEB`, phương thức `COD`) có J&T (mã `JNT`) thu hộ COD `436.000 ₫` (`PAY-000045`), phí hãng `17.540 ₫`, thực nhận theo hợp đồng `418.460 ₫` và hạn nộp `2026-09-14` (`SHP-000003` vẫn `pending`). Hệ thống xác định nguyên nhân `COD_NOT_REMITTED` với sai lệch mở `+418.460 ₫` (`<= 1.000.000 ₫`, `changes_books = false` → **phê duyệt 1 cấp**).

### 2.1 Đọc đơn, Tư vấn AI & Gợi ý VPBank (Pha 1–3)

```mermaid
sequenceDiagram
    autonumber
    actor Maker as "Kế toán A (Maker)"
    participant FE as "Frontend (SC-3 OrderDetail)"
    participant BE as "Backend API (FastAPI)"
    participant DB as "Database (SQLite / Neon)"
    participant AI as "AI Service (Render)"
    participant LLM as "LLM Provider"

    rect rgb(240, 248, 255)
        Note over Maker,DB: Pha 1 — Tải chi tiết đơn & trạng thái Consent
        Maker->>FE: Mở chi tiết đơn ORD-00047
        FE->>BE: GET /api/orders/ORD-00047
        BE->>DB: Truy vấn reconciliation_results + evidence_links + active_proposal
        DB-->>BE: 1 đơn + 4 chứng từ (ORD-00047, PAY-000045, SHP-000003, JNL-00047)
        Note over BE: Chạy mask_text() trên evidence.summary (0 PII)
        BE-->>FE: 200 OK OrderDetail (open_exposure_vnd=418460, approval_level=1)
        FE->>BE: GET /api/merchants/MCH-018/consent
        BE->>DB: Truy vấn merchant_consents (MCH-018)
        DB-->>BE: status=GRANTED, purposes={ai_explanation:true, vpbank_sharing:true}
        BE-->>FE: 200 OK MerchantConsent
        FE-->>Maker: Hiển thị số liệu hợp đồng 418.460 ₫ + 4 bằng chứng + panel AI
    end

    rect rgb(242, 252, 245)
        Note over Maker,LLM: Pha 2 — Giải thích nguyên nhân & Soạn nháp khiếu nại qua AI (Advisory-only)
        Maker->>FE: Bấm "Giải thích bằng AI"
        FE->>BE: POST /api/orders/ORD-00047/explain
        BE->>DB: Kiểm tra Consent ai_explanation (MCH-018) = true (trước khi đọc cache)
        Note over BE: Đóng gói OrderAdvisoryRequest đủ 4 chứng từ đã mask PII + method_code=COD
        BE->>AI: POST /v1/explain [X-Internal-API-Key, timeout=65s]
        Note over AI: Xác thực khóa nội bộ + consent_ai_granted=true + bọc <reconciliation_data>
        AI->>LLM: System + User Prompt (timeout nội bộ <= 25s)
        alt LLM phản hồi hợp lệ trong 25s
            LLM-->>AI: JSON {what_happened, why, next_step}
            Note over AI: Hậu kiểm G3 (số tiền VND + dấu + record_id) + gắn advisory_only=true
        else LLM lỗi / timeout > 25s / trượt hậu kiểm G3
            Note over AI: Kích hoạt bộ sinh mẫu xác định (G6), fallback_used=true
        end
        AI-->>BE: 200 OK ExplanationResponse (kèm model & fallback_used)
        BE->>DB: Kiểm tra lại ai_explanation = true (chống thu hồi giữa chừng)
        BE->>DB: Lưu bảng ai_analyses (khóa order_id+analysis_type+rule_version+as_of_date) + audit_logs
        BE-->>FE: 200 OK ExplanationResponse
        FE-->>Maker: Hiện 3 mục Giải thích + AiBanner tham khảo

        Maker->>FE: Bấm "Soạn nháp khiếu nại sàn/ĐVVC" (draft_type=claim)
        FE->>BE: POST /api/orders/ORD-00047/draft {"draft_type": "claim"}
        Note over BE: Chặn sớm Consent (403) + kiểm tra không phải IN_TRANSIT & exposure > 0 (409)
        BE->>AI: POST /v1/draft [X-Internal-API-Key]
        AI->>LLM: Prompt soạn khiếu nại JNT kèm 4 mã chứng từ
        LLM-->>AI: Nội dung bản nháp khiếu nại
        AI-->>BE: 200 OK DraftResponse (advisory_only=true)
        BE->>DB: Kiểm tra lại Consent -> lưu ai_analyses
        BE-->>FE: 200 OK DraftResponse
        FE-->>Maker: Hiển thị bản nháp để Kế toán kiểm tra & chỉnh sửa
    end

    rect rgb(255, 250, 240)
        Note over Maker,LLM: Pha 3 — Gợi ý dịch vụ VPBank (Consent Gate + chuẩn R4)
        FE->>BE: POST /api/orders/ORD-00047/vpbank-suggestion
        BE->>DB: Kiểm tra Consent ai_explanation (MCH-018)
        alt ai_explanation = false hoặc REVOKED
            BE-->>FE: 403 Forbidden {"detail": "Cần bật đồng ý AI trước khi tạo gợi ý."}
        else ai_explanation = true
            BE->>AI: POST /v1/vpbank-suggestion [X-Internal-API-Key, channel=WEB, method_code=COD]
            Note over AI: Nạp bảng RAG biểu phí VPBank 01/08/2026 (R4: cấm 0%, SLA [GIẢ ĐỊNH])
            AI->>LLM: Prompt gợi ý dịch vụ + ngữ cảnh RAG
            LLM-->>AI: JSON MerchantQR + scope_note (không thay luồng COD)
            Note over AI: Hậu kiểm R4 + gắn advisory_only=true
            AI-->>BE: 200 OK VpbankSuggestionResponse
            BE-->>FE: 200 OK VpbankSuggestionResponse
            FE-->>Maker: Hiện thẻ gợi ý VPBank (chỉ ghi nhận quan tâm cục bộ, không tự gửi ngân hàng)
        end
    end
```

### 2.2 Lập đề xuất & Phê duyệt Maker–Checker cấp 1 (Pha 4)

```mermaid
sequenceDiagram
    autonumber
    actor Maker as "Kế toán A (Maker)"
    actor Checker as "Chủ cửa hàng B (Checker)"
    participant FE as "Frontend (SC-3 / SC-4)"
    participant BE as "Backend API (FastAPI)"
    participant DB as "Database (SQLite / Neon)"

    Maker->>FE: Xác nhận lập đề xuất đòi JNT 418.460 ₫
    FE->>BE: POST /api/orders/ORD-00047/proposals [Idempotency-Key]
    Note over BE: Kiểm tra thuộc MCH-018, không trùng đề xuất mở
    Note over BE: Khớp action_type=claim và che PII bằng mask_text(note)
    BE->>DB: INSERT action_proposals (PROPOSED) + audit_logs
    DB-->>BE: Commit thành công (ACT-20261217-0001)
    BE-->>FE: 201 Created (action_id, approval_level=1)
    FE-->>Maker: Hiển thị đề xuất ACT-20261217-0001 (Chờ duyệt)

    Checker->>FE: Mở hàng chờ duyệt (SC-4)
    FE->>BE: GET /api/merchants/MCH-018/proposals?status=PROPOSED
    BE->>DB: Truy vấn action_proposals của MCH-018
    DB-->>BE: Danh sách gồm ACT-20261217-0001
    BE-->>FE: 200 OK ActionProposalResponse[]
    FE-->>Checker: Hiển thị danh sách đề xuất chờ duyệt

    Checker->>FE: Đối chiếu 4 chứng từ ORD-00047 & bấm "Phê duyệt"
    FE->>BE: POST /api/proposals/ACT-20261217-0001/approve
    Note over BE: Kiểm tra Maker != Checker và approval_level == 1
    BE->>DB: UPDATE action_proposals = APPROVED (WHERE status=PROPOSED)
    BE->>DB: UPDATE reconciliation_results (order_id, rule_version, as_of_date)
    BE->>DB: INSERT audit_logs (actor=Checker, action=APPROVE_L1)
    DB-->>BE: Commit thành công (1 transaction nguyên tử)
    BE-->>FE: 200 OK (status=APPROVED, approver_1_name)
    FE-->>Checker: Cập nhật trạng thái Đã duyệt & khóa sửa đề xuất
```

---

## Phần 3 — 3 Sơ đồ đối chứng cho các chốt chặn bắt buộc (Guardrails)

### 3.1 Chặn cứng `IN_TRANSIT` tại Backend & AI — Ca demo `ORD-02186` (`MCH-018`)

> Đơn `ORD-02186` giao `2026-11-22`, GHTK thu hộ `134.000 ₫`, thực nhận `120.990 ₫`, hạn nộp `2026-12-02` (ân hạn đến `2026-12-03`). Tại ngày chốt `2026-12-02`, đơn vẫn **trong hạn** (`IN_TRANSIT`, `open_exposure_vnd = 0`, `approval_level = 0`).

```mermaid
sequenceDiagram
    autonumber
    actor U as "Kế toán (MCH-018)"
    participant FE as "Frontend (SC-3)"
    participant BE as "Backend API"
    participant DB as "Database"
    participant AI as "AI Service"

    U->>FE: Mở đơn ORD-02186 (root_cause_code=IN_TRANSIT)
    Note over FE: Nút nháp khiếu nại / hoàn tiền / chỉnh sổ tự động DISABLED
    Note over FE: Lý do: "Đơn đang trong hạn quyết toán — chưa được khiếu nại"

    Note over U,AI: Nếu client hoặc script gọi thẳng API bỏ qua UI (Defense-in-Depth)
    FE->>BE: POST /api/orders/ORD-02186/draft {"draft_type": "claim"}
    BE->>DB: Đọc đơn ORD-02186 & trạng thái Consent
    Note over BE: Lớp chặn 1 tại Backend: phát hiện root_cause_code == IN_TRANSIT -> chặn ngay, KHÔNG gọi AI
    BE-->>FE: 409 Conflict {"detail": "Đơn đang trong hạn quyết toán — chưa được khiếu nại"}
    FE-->>U: Không tạo khiếu nại; hiển thị ngày hẹn kiểm tra lại 2026-12-03

    Note over AI: Lớp chặn 2 tại AI Service: check_draft_allowed() vẫn trả 409 nếu /v1/draft bị gọi nội bộ trực tiếp
```

### 3.2 Phê duyệt Maker–Checker 2 cấp độc lập & Từ chối — Ca demo `ORD-00373` & `ORD-01646`

> Kích hoạt khi `abs(open_exposure_vnd) > 1.000.000 ₫` (vd. `ORD-01646`: `2.483.020 ₫`) **hoặc** `changes_books = true` (vd. `ORD-00373`: thu trùng `-922.807 ₫`, cần hoàn khách `931.000 ₫` và chỉnh sổ tài khoản kế toán 3387).

```mermaid
sequenceDiagram
    autonumber
    actor C1 as "Người duyệt 1 (Kế toán trưởng)"
    actor C2 as "Người duyệt 2 (Chủ cửa hàng)"
    participant FE as "Frontend (SC-4 ApprovalForm)"
    participant BE as "Backend API"
    participant DB as "Database"

    Note over BE,DB: Đề xuất ACT-00373 (exposure=-922807, changes_books=true -> approval_level=2)
    C1->>FE: Duyệt cấp 1 cho ACT-00373
    FE->>BE: POST /api/proposals/ACT-00373/approve (approver_1)
    Note over BE: Kiểm tra same_approver(maker_name, approver_1) == false
    BE->>DB: UPDATE action_proposals = PENDING_APPROVAL (WHERE status=PROPOSED)
    BE->>DB: UPDATE reconciliation_results (order_id, rule_version, as_of_date)
    DB-->>BE: Commit thành công
    BE-->>FE: 200 OK (status=PENDING_APPROVAL)
    FE-->>C1: Cập nhật trạng thái Chờ người duyệt thứ 2

    alt Người duyệt 2 trùng tên Người duyệt 1 hoặc Maker (sau chuẩn hóa NFC + xóa \p{Cf})
        C1->>FE: Thử bấm duyệt cấp 2 bằng cùng tên
        FE->>BE: POST /api/proposals/ACT-00373/approve (tên trùng)
        BE-->>FE: 400 Bad Request (Người duyệt 2 phải khác Người duyệt 1)
        FE-->>C1: Báo lỗi & giữ nguyên trạng thái PENDING_APPROVAL
    else Người duyệt 2 từ chối đề xuất ở PENDING_APPROVAL
        C2->>FE: Bấm "Từ chối" kèm lý do kiểm tra lại sao kê VNPAY
        FE->>BE: POST /api/proposals/ACT-00373/reject (approver_2, reason)
        BE->>DB: UPDATE status=REJECTED (giữ approver_1) + audit_logs
        DB-->>BE: Commit thành công
        BE-->>FE: 200 OK (status=REJECTED)
        FE-->>C2: Đóng đề xuất & cho phép Maker lập đề xuất mới
    else Người duyệt 2 khác tên & đồng ý phê duyệt
        C2->>FE: Đối chiếu PAY-000368, PAY-000369 & bấm Duyệt cấp 2
        FE->>BE: POST /api/proposals/ACT-00373/approve (approver_2)
        BE->>DB: UPDATE action_proposals = APPROVED (WHERE status=PENDING_APPROVAL)
        BE->>DB: UPDATE reconciliation_results (order_id, rule_version, as_of_date)
        BE->>DB: INSERT audit_logs (đủ Maker + Checker 1 + Checker 2)
        DB-->>BE: Commit thành công (1 transaction nguyên tử)
        BE-->>FE: 200 OK (status=APPROVED)
        FE-->>C2: Hoàn tất phê duyệt 2 cấp
    end
```

### 3.3 Thu hồi Consent (Fail-Closed) — Chặn ngay lập tức cả AI lẫn chia sẻ VPBank

```mermaid
sequenceDiagram
    autonumber
    actor Owner as "Đại diện cửa hàng"
    participant FE as "Frontend (SC-6 AuditConsent)"
    participant BE as "Backend API"
    participant DB as "Database"

    alt Tắt riêng 1 mục đích (ai_explanation=false, vpbank_sharing vẫn true)
        Owner->>FE: Tắt công tắc "Giải thích & soạn nháp AI"
        FE->>BE: POST /api/merchants/MCH-018/consent {"representative_name": "...", "purpose_key": "ai_explanation", "granted": false}
        BE->>DB: Cập nhật purposes_json={vpbank_sharing:true, ai_explanation:false}, giữ status=GRANTED
        BE->>DB: INSERT audit_logs (order_id=null, action=REVOKE_AI_CONSENT)
        BE-->>FE: 200 OK MerchantConsent (chỉ khóa AI, không khóa nhầm VPBank)
    else Thu hồi toàn bộ đồng ý (cả 2 mục đích đều false)
        Owner->>FE: Thu hồi toàn bộ đồng ý chia sẻ dữ liệu
        FE->>BE: POST /api/merchants/MCH-018/consent (representative_name, granted=false)
        BE->>DB: Đặt status=REVOKED, purposes_json={vpbank_sharing:false, ai_explanation:false} + INSERT audit_logs (order_id=null)
        BE-->>FE: 200 OK MerchantConsent (status=REVOKED — vẫn cho phép ký lại qua POST /consent)
        Note over FE: Fail-closed: khi status=REVOKED hoặc lỗi gọi API -> khóa sạch cả AI & VPBank
    end

    Owner->>FE: Thử gọi giải thích AI trên ORD-00047
    FE->>BE: POST /api/orders/ORD-00047/explain
    BE->>DB: Kiểm tra Consent ai_explanation -> false (dừng trước cả khi đọc cache ai_analyses)
    Note over BE: Dừng ngay tại Backend — KHÔNG gọi AI Service
    BE-->>FE: 403 Forbidden {"detail": "Cần bật đồng ý AI trước khi tạo giải thích."}
    FE-->>Owner: Hiện thông báo cần cấp đồng ý tại màn SC-6
```

---

## Phụ lục A — Khung mẫu tái sử dụng (Skeleton Template)

> Dùng làm khung copy-paste khi vẽ thêm các sơ đồ tuần tự mới (ví dụ luồng upload CSV hoặc báo cáo kỳ).

```mermaid
sequenceDiagram
    autonumber
    actor U as "Người dùng (Maker / Checker)"
    participant FE as "Frontend (React)"
    participant BE as "Backend API (FastAPI)"
    participant DB as "Database (SQLite / Neon)"
    participant AI as "AI Service (Render)"
    participant LLM as "LLM Provider"

    Note over FE,BE: Mọi request đi qua /api/* (JSON theo API_SPEC.md)
    U->>FE: Thực hiện thao tác trên màn hình SC-x
    FE->>BE: HTTP METHOD /api/...
    BE->>DB: Đọc trạng thái đơn + phạm vi cửa hàng + Consent

    alt Thiếu Consent hoặc vi phạm điều kiện chặn cứng
        BE-->>FE: 403 Forbidden / 409 Conflict {"detail": "..."}
        FE-->>U: Hiển thị cảnh báo tiếng Việt & giữ nút ở trạng thái khóa
    else Hợp lệ
        Note over BE: Che PII bằng mask_text(), không gửi tên/SĐT/STK
        BE->>AI: POST /v1/... [X-Internal-API-Key, timeout=65s]
        AI->>LLM: Gửi prompt đã bọc dữ liệu an toàn (timeout <= 25s)
        alt LLM phản hồi hợp lệ
            LLM-->>AI: Kết quả JSON
            Note over AI: Hậu kiểm số tiền VND + gắn advisory_only=true
            AI-->>BE: 200 OK (fallback_used=false)
        else LLM lỗi hoặc vượt 25s
            Note over AI: Chạy bộ sinh mẫu xác định (G6)
            AI-->>BE: 200 OK (fallback_used=true)
        end
        BE->>DB: Kiểm tra lại Consent -> lưu ai_analyses & audit_logs
        BE-->>FE: 200 OK (JSON)
        FE-->>U: Hiển thị kết quả kèm cảnh báo tham khảo & form Phê duyệt
    end
```
