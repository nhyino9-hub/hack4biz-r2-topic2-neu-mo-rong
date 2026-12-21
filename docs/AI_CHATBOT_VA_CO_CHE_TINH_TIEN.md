# Tài Liệu Chi Tiết: Tính Năng AI Chatbot, Bộ Câu Lệnh Hỏi Đáp & Cơ Chế Tính Tiền AI vs Backend

> **Dự án:** DOSANA — AI Merchant Revenue Assurance Agent (Hack4Biz 2026 · Vòng 2 · Đề tài 2)  
> **Cập nhật sau khi hoàn tất cả 3 gói cải tiến** (`111acee` · `e4d7aa7` · `bc6364c`)  
> **Nguyên tắc bất biến:** Advisory-only (chỉ giải thích, đối chiếu & soạn nháp — không tự hoàn tiền/ghi sổ/xóa nợ), Zero-PII (`mask_text()`), và **100% số nguyên VND (zero `float`)**.

---

## Mục lục

1. [Tổng quan kiến trúc & 9 tính năng cốt lõi của AI Chatbot](#1-tổng-quan-kiến-trúc--9-tính-năng-cốt-lõi-của-ai-chatbot)
2. [Sơ đồ kiến trúc & Luồng phân loại Intent / Bảo mật](#2-sơ-đồ-kiến-trúc--luồng-phân-loại-intent--bảo-mật)
3. [Tất cả các trường hợp câu lệnh bạn có thể nhắn với Chatbot](#3-tất-cả-các-trường-hợp-câu-lệnh-bạn-có-thể-nhắn-với-chatbot)
4. [Cơ chế tính tiền của mảng AI là gì? (Trích dẫn code & Sơ đồ)](#4-cơ-chế-tính-tiền-của-mảng-ai-là-gì-trích-dẫn-code--sơ-đồ)
5. [Cơ chế tính tiền của Backend hiện tại & So sánh trực tiếp AI vs Backend](#5-cơ-chế-tính-tiền-của-backend-hiện-tại--so-sánh-trực-tiếp-ai-vs-backend)

---

## 1. Tổng quan kiến trúc & 9 tính năng cốt lõi của AI Chatbot

Trợ lý AI **Hỏi AI DOSANA** được thiết kế theo mô hình **Contextual AI Assistant + Dual-Track Agent Harness** (System 1 nhanh + System 2 điều tra đa tác tử có Sandbox kiểm chứng), giao tiếp gián tiếp qua Backend (`Browser → Frontend → Backend /api/assistant/query → AI Service /v1/assistant/query`).

### 9 tính năng cốt lõi hiện có

| # | Tính năng | Mô tả hoạt động | Trích dẫn mã nguồn |
|---|---|---|---|
| 1 | **Hiểu ngữ cảnh đa màn hình (Context-Aware)** | Tự nhận biết cửa hàng (`merchant_id`), màn hình đang đứng (`SC-1`..`SC-7`), mã đơn đang mở (`order_id`), ngày chốt dữ liệu động (`as_of_date`) và nhớ lịch sử 6 lượt gần nhất theo đúng từng cửa hàng/đơn hàng. | [`AssistantPanel.tsx`](../frontend/src/components/AssistantPanel.tsx#L363-L465), [`assistant_service.py`](../ai/app/application/assistant_service.py#L341-L353) |
| 2 | **Tra cứu & lọc giao dịch bất thường tức thì** | Đếm chính xác số đơn bất thường (loại trừ `NONE` và `IN_TRANSIT`), phân nhóm theo mức ưu tiên (`P1`/`P2`/`P3`), nguyên nhân gốc và kênh bán; tự động phát sinh nút `apply_filter` tự điền bộ lọc sang màn hình `Orders` mà không tải lại API. | [`assistant_service.py`](../ai/app/application/assistant_service.py#L459-L505), [`local_dataset_tools.py`](../ai/app/infrastructure/local_dataset_tools.py#L261-L425) |
| 3 | **Giải thích nguyên nhân lệch tiền theo từng đơn** | Giải thích rõ *chuyện gì xảy ra*, *vì sao lệch*, *bước tiếp theo*, gắn danh sách ID chứng từ đối soát (`evidence_refs`), tự mở chi tiết đơn (`open_order`) và đánh dấu chứng từ (`highlight_evidence`). | [`assistant_service.py`](../ai/app/application/assistant_service.py#L542-L565), [`advisor_service.py`](../ai/app/application/advisor_service.py) |
| 4 | **Điều tra lại System 2 (Multi-Agent + SQLite Shadow-Ledger Sandbox)** | Khi người dùng nghi ngờ hoặc yêu cầu kiểm tra lại (vd. `ORD-00223` lệch tuyến thẻ), AI tạo snapshot read-only, chạy **SQLite `:memory:` sandbox**, đối chiếu song song bằng **Agent A (xuôi dòng)** và **Agent B (ngược dòng)**, gọi **Agent C** phân xử nếu bất đồng, rồi chạy **Code Verifier** xuất bằng chứng `Shadow-Ledger Proof`. | [`python_harness_runtime.py`](../ai/app/infrastructure/python_harness_runtime.py#L305-L535), [`sqlite_sandbox.py`](../ai/app/infrastructure/sqlite_sandbox.py#L176-L330) |
| 5 | **Soạn sẵn bản nháp xử lý (Advisory-Only Drafts)** | Chuẩn bị bản nháp **Khiếu nại (`claim`)**, **Hoàn tiền (`refund`)** hoặc **Bút toán điều chỉnh (`journal`)** có nút sao chép nhanh; tự động khóa cứng (`409` / từ chối) nếu đơn đang `IN_TRANSIT` hoặc `NONE`. | [`assistant_service.py`](../ai/app/application/assistant_service.py#L404-L425), [`models.py`](../ai/app/domain/models.py#L666-L678) |
| 6 | **Thống kê vòng đời hồ sơ & Tổng quan dòng tiền theo kỳ** | Thống kê số hồ sơ mới tạo, đã giải quyết, còn mở cuối kỳ theo múi giờ `+07:00`, hoặc tổng quan GMV, tỷ lệ khớp, tiền đang về, sai lệch mở; tự từ chối ngày vô lý (vd. `30/02/2026` hay `from > to`). | [`assistant_service.py`](../ai/app/application/assistant_service.py#L260-L339) |
| 7 | **Tư vấn kênh thu & biểu phí VPBank (Dual-Shelf RAG)** | Tra cứu biểu phí VPBank hiệu lực `01/08/2026` (chưa VAT) và chấm điểm theo 7 tiêu chí BRD v1.1 để gợi ý `MerchantQR`, `POS/SmartPOS`, `SoftPOS`, `EcomPay` kèm cảnh báo quy tắc `R4` (cấm nói "0% phí" sai sự thật). | [`assistant_service.py`](../ai/app/application/assistant_service.py#L427-L442), [`guardrails.py`](../ai/app/domain/guardrails.py#L232-L269) |
| 8 | **Hỗ trợ Song ngữ Việt / Anh + Guardrail an toàn song ngữ** | Tự động nhận diện ngôn ngữ câu hỏi (hoặc theo nút `VI / EN` trên giao diện) để trả lời bằng tiếng Việt hoặc tiếng Anh; bộ lọc hậu kiểm chặn cả câu khẳng định tự hoàn tiền/ghi sổ và chấm điểm tín dụng/duyệt vay ở cả 2 ngôn ngữ. | [`guardrails.py`](../ai/app/domain/guardrails.py#L25-L85) |
| 9 | **Kiểm soát quyền truy cập (RBAC) & Đồng ý tách mục đích (Fail-Closed)** | Bắt buộc bật đồng ý `ai_explanation` (và đồng ý kép `ai_explanation + vpbank_sharing` với `rm_vpbank`). Vai trò **RM VPBank** bị khóa chặt ở mức tổng hợp danh mục — mọi câu hỏi đòi chi tiết đơn `ORD-xxxxx` hoặc chạy `reinvestigate` đều bị chặn (`denied` / `403`). | [`ai_bridge_service.py`](../backend/app/application/ai_bridge_service.py#L80-L217), [`assistant_service.py`](../ai/app/application/assistant_service.py#L356-L359) |

### 5 hành động UI an toàn mà Chatbot được phép thực hiện (`UiAction`)

Theo [`frontend/src/domain/assistantActions.ts`](../frontend/src/domain/assistantActions.ts#L19-L32) và [`ai/app/domain/models.py`](../ai/app/domain/models.py#L47-L55), chatbot **chỉ** được phát 5 hành động chỉ-đọc / điều hướng sau (cấm tuyệt đối `auto_approve`, `auto_send`, `execute_refund`, `post_journal`):

1. `navigate` — Chuyển màn hình (`SC-1`..`SC-7`).
2. `apply_filter` — Tự điền bộ lọc sang màn `Orders` (`channel_code`, `root_cause_code`, `priority`, `approval_status`, `only_anomalies`).
3. `open_order` — Mở thẳng màn hình chi tiết đơn hàng `ORD-xxxxx` (`SC-3`).
4. `highlight_evidence` — Đánh dấu danh sách ID chứng từ cần đối chiếu.
5. `prefill_draft` — Hiển thị sẵn bản nháp khiếu nại/hoàn tiền/bút toán để con người kiểm tra & duyệt thủ công.

---

## 2. Sơ đồ kiến trúc & Luồng phân loại Intent / Bảo mật

### 2.1. Kiến trúc tổng thể Chatbot & Ranh giới dịch vụ

```mermaid
flowchart LR
    U["Người dùng<br/>(Chủ hộ / Kế toán / RM VPBank)"] --> FE["Frontend (React + TS)<br/>AssistantPanel (Docked xl+ / Overlay)"]
    FE -- "HTTP POST /api/assistant/query<br/>+ X-Session-Token" --> BE["Backend (FastAPI)<br/>AiBridgeService + AuthService"]
    BE -- "1. Verify HMAC-SHA256 Session<br/>2. Enforce RBAC & DB Consent<br/>3. mask_text() PII" --> AI["AI Service (FastAPI)<br/>AssistantService"]
    AI --> R{"Intent Router<br/>(_classify_intent)"}
    R -- "Fast Path (Deterministic)" --> TOOLS["ToolGatewayPort<br/>(SQLite Read-Only + CSV)"]
    R -- "System 2 Re-Investigate" --> HARNESS["PythonAgentHarnessRuntime<br/>(Agent A + Agent B + Agent C)"]
    HARNESS --> SANDBOX["SqliteMemorySandboxAdapter<br/>(Zero-Float Decimal + Parameterized SQL)"]
    R -- "RAG Policy / Biểu phí" --> RAG["LocalKnowledgeRetriever<br/>(Playbook + VPBank 01/08/2026)"]
    AI --> GUARD["Code Guardrails (&lt;5ms)<br/>VND Grounding · Zero-PII · EN+VI Policy"]
    GUARD --> BE --> FE
```

### 2.2. Thứ tự ưu tiên phân loại Intent & Chặn bảo mật (`_classify_intent`)

Thứ tự đánh giá trong [`ai/app/application/assistant_service.py`](../ai/app/application/assistant_service.py#L356-L570) chạy tuần tự từ trên xuống dưới (nhánh khớp đầu tiên thắng):

```mermaid
flowchart TD
    Q["Câu hỏi + page_context + actor_role + locale"] --> C1{"1. Consent OK?<br/>(RM cần cả AI + VPBank)"}
    C1 -- "Không / REVOKED / PENDING" --> E403["403 ConsentRequiredError<br/>(Fail-Closed)"]
    C1 -- "Có" --> C2{"2. merchant_id thuộc<br/>authorized_merchant_ids?"}
    C2 -- "Không" --> DENY["status = denied"]
    C2 -- "Có" --> I1{"3. actor_role == rm_vpbank?"}
    I1 -- "Đúng (chặn trước mọi nhánh khác)" --> RM["Intent: rm_portfolio<br/>(Chặn mọi ORD-xxxxx -> denied)"]
    I1 -- "Không" --> I2{"4. explicit_reinvestigate hoặc<br/>từ khóa kiểm tra lại / System 2?"}
    I2 -- "Đúng" --> SYS2["Intent: reinvestigate<br/>(Shadow-Ledger Sandbox + 2-3 Agents)"]
    I2 -- "Không" --> I3{"5. Hỏi số liệu hồ sơ theo kỳ?"}
    I3 -- "Đúng" --> STATS["Intent: case_stats"]
    I3 -- "Không" --> I4{"6. Yêu cầu soạn/điền nháp?"}
    I4 -- "Đúng" --> DRAFT["Intent: prefill_draft"]
    I4 -- "Không" --> I5{"7. Hỏi VPBank / biểu phí / chấm kênh?"}
    I5 -- "Đúng" --> VPB["Intent: vpbank_advisory"]
    I5 -- "Không" --> I6{"8. Hỏi đồng ý / chia sẻ dữ liệu?"}
    I6 -- "Đúng" --> CONS["Intent: consent_guide"]
    I6 -- "Không" --> I7{"9. Hỏi bất thường / rủi ro cao / P1-P3<br/>(không chỉ đích danh 1 đơn)?"}
    I7 -- "Đúng" --> ANOM["Intent: anomaly_query<br/>(+ tự điền apply_filter)"]
    I7 -- "Không" --> I8{"10. Hỏi cấp duyệt / hàng chờ duyệt?"}
    I8 -- "Đúng" --> APPR["Intent: approval_status"]
    I8 -- "Không" --> I9{"11. Hỏi tổng quan / doanh thu / quá hạn?"}
    I9 -- "Đúng" --> PER["Intent: period_metrics"]
    I9 -- "Không" --> I10{"12. Có mã đơn ORD-xxxxx<br/>hoặc từ khóa giải thích đơn?"}
    I10 -- "Đúng" --> EXP["Intent: order_explain"]
    I10 -- "Không" --> CLAR["Intent: clarify<br/>(Hỏi làm rõ mã đơn hoặc kỳ)"]
```

---

## 3. Tất cả các trường hợp câu lệnh bạn có thể nhắn với Chatbot

Dưới đây là **toàn bộ 10 nhóm trường hợp** đã được lập trình và kiểm thử trong [`assistant_service.py`](../ai/app/application/assistant_service.py#L356-L570). Bạn có thể gõ tự nhiên bằng **Tiếng Việt** hoặc **Tiếng Anh** (AI tự trả lời theo ngôn ngữ câu hỏi hoặc theo nút `VI / EN`).

### Nhóm 1 — Đếm & lọc giao dịch bất thường (`anomaly_query`)
- **Từ khóa kích hoạt:** `bất thường`, `rủi ro cao`, `đơn lệch`, `giao dịch lệch`, `sai lệch`, `ngoại lệ`, `đơn p1/p2/p3`, `ưu tiên p1`, `anomaly/anomalies`, `high risk`, `discrepancy`, `exception`, `mismatch`, `p1/p2/p3 orders`.
- **Hành động UI tự động:** Chuyển sang màn `Đối soát giao dịch` (`SC-2`) và tự điền bộ lọc (`only_anomalies`, `channel_code`, `root_cause_code`, `priority`, `approval_status`).
- **Bộ lọc có thể ghép tự nhiên trong 1 câu lệnh:**
  - **Kênh bán (7 kênh):** `Shopee`, `ShopeeFood` / `SFOOD`, `TikTok`, `Lazada`, `Grab`, `Web` / `Website`, `POS` / `tại quầy`.
  - **Mức ưu tiên (3 mức):** `P1` / `rủi ro cao` / `ưu tiên cao` / `khẩn cấp` / `nghiêm trọng`, `P2` / `ưu tiên trung bình`, `P3` / `ưu tiên thấp`.
  - **Trạng thái duyệt (4 trạng thái):** `chờ duyệt` / `chờ phê duyệt` (`PENDING_APPROVAL`), `đã đề xuất` (`PROPOSED`), `đã duyệt` (`APPROVED`), `từ chối` (`REJECTED`).
  - **20 mã lỗi gốc hoặc cụm từ tự nhiên:** `thu trùng` / `trừ tiền hai lần` (`DUPLICATE_CAPTURE`), `COD chưa nộp` / `shipper chưa nộp` (`COD_NOT_REMITTED`), `phí cao hơn` / `lệch phí` (`FEE_OVERCHARGE`), `payout quá hạn` / `chậm payout` (`SETTLEMENT_LATE`), `chargeback` / `tranh chấp thẻ` (`CHARGEBACK`), `hủy chưa hoàn` (`CANCEL_NOT_REFUNDED`), `thanh toán thiếu` (`PARTIAL_PAYMENT`), `báo có chưa gắn` (`TRANSFER_UNMATCHED`), `hoàn tiền chưa đảo` (`REFUND_NOT_SYNCED`), `giữ tiền` / `tạm giữ` (`PROVIDER_HOLD`), hoặc gõ thẳng bất kỳ mã nào trong 20 mã lỗi (`FEE_NOT_ACCRUED`, `STALE_FEE_SCHEDULE`, `PLATFORM_SUBSIDY_MISSING`, `COMMISSION_NOT_ACCRUED`, `SHIPPING_OMITTED`, `ORDER_MAPPING_ERROR`, `FALSE_PAYMENT_SUCCESS`, `CASH_DRAWER_SHORT`, `WITHHOLDING_NOT_ACCRUED`, `PAYOUT_NETTING`).
  - **Khoảng thời gian:** `từ 01/11 đến 30/11/2026`, `2026-11-01` đến `2026-11-30`, `tháng 11`, `November 2026`.
- **Câu lệnh mẫu dùng ngay:**
  - `"Có bao nhiêu giao dịch bất thường?"`
  - `"Lọc các đơn rủi ro cao P1 giúp anh"`
  - `"Có bao nhiêu đơn bất thường kênh Shopee đang chờ phê duyệt?"`
  - `"Lọc các đơn COD chưa nộp kênh Grab"`
  - `"Có đơn nào bị trừ tiền hai lần không?"`
  - `"Lọc giao dịch bất thường kênh ShopeeFood trong tháng 11"`
  - `"How many anomalous transactions are there?"`
  - `"Filter high-risk P1 orders on Shopee pending approval"`

### Nhóm 2 — Giải thích chi tiết 1 đơn hàng (`order_explain`)
- **Từ khóa kích hoạt:** Có mã đơn `ORD-xxxxx` trong câu hỏi, đang mở màn Chi tiết đơn (`SC-3`), hoặc chứa `đơn này`, `vì sao`, `tại sao`, `thiếu tiền`, `hoàn`, `phí`, `this order`, `why`, `explain`, `missing`, `fee`.
- **Hành động UI tự động:** Mở chi tiết đơn (`open_order`) + gắn nút đánh dấu chứng từ (`highlight_evidence`).
- **Câu lệnh mẫu dùng ngay:**
  - `"Vì sao đơn ORD-00373 bị lệch tiền?"`
  - `"Giải thích giúp mình đơn ORD-00223 tại sao phí cao?"`
  - `"Đơn này bị thiếu tiền vì sao?"` *(khi đang đứng ở trang Chi tiết đơn)*
  - `"Why does order ORD-00373 have a discrepancy?"`

### Nhóm 3 — Điều tra lại bằng System 2 Multi-Agent & SQLite Sandbox (`reinvestigate`)
- **Từ khóa kích hoạt:** Bấm nút quick-prompt `"Kiểm tra lại (System 2)"` (`explicit_reinvestigate=true`), hoặc gõ: `kiểm tra lại`, `điều tra lại`, `tính lại`, `nghi ngờ`, `ghép nhầm`, `đã hoàn rồi`, `chắc đã chọn đúng tuyến`, `kiểm tra giúp`, `reinvestigate`, `double check`, `recheck`, `verify again`, `recompute`, `wrong card rail`, `system 2`.
- **Kết quả đặc biệt:** Trả về khối **System 2 Multi-Agent (2/2 hoặc 2/3)** kèm thẻ **Shadow-Ledger Proof** (`Quan sát`, `Tái tính`, `Lệch`, huy hiệu `Verifier OK`, danh sách `missing_evidence` nếu thiếu chứng từ).
- **Câu lệnh mẫu dùng ngay:**
  - `"Kiểm tra lại giúp anh đơn ORD-00223 xem có chắc đã chọn đúng tuyến thẻ không?"` *(Demo vàng trên `MCH-028` — so sánh hợp đồng `CTR-0324` nội địa vs `CTR-0325` quốc tế!)*
  - `"Tính lại phí và chứng từ của đơn ORD-00373 bằng System 2"`
  - `"Nghi ngờ đơn ORD-00373 bị thu trùng, điều tra lại giúp mình"`
  - `"Double check order ORD-00223 for wrong card rail"`

### Nhóm 4 — Soạn sẵn bản nháp xử lý (`prefill_draft`)
- **Từ khóa kích hoạt:** `soạn nháp`, `điền nháp`, `bản nháp`, `nháp hoàn`, `nháp khiếu nại`, `nháp bút toán`, `prefill draft`, `prepare draft`, `advisory draft`, `draft for order`, `refund draft`, `claim draft`, `journal draft`, `create draft`.
- **Tự động nhận loại nháp (`_detect_draft_type`):**
  - Chứa `hoàn` / `refund` hoặc `open_exposure_vnd < 0` → **Nháp hoàn tiền (`refund`)** (tách rõ số hoàn khách gross vs net exposure).
  - Chứa `bút toán` / `sổ` / `journal` hoặc `changes_books=true` → **Nháp bút toán điều chỉnh (`journal`)**.
  - Chứa `khiếu nại` / `claim` hoặc `open_exposure_vnd > 0` → **Nháp khiếu nại (`claim`)**.
- **Câu lệnh mẫu dùng ngay:**
  - `"Điền sẵn bản nháp xử lý cho đơn ORD-00373"`
  - `"Soạn nháp khiếu nại cho đơn này"`
  - `"Soạn nháp hoàn tiền cho đơn thu trùng"`
  - `"Soạn nháp bút toán điều chỉnh kế toán cho đơn ORD-00223"`
  - `"Prepare an advisory draft for order ORD-00373"`

### Nhóm 5 — Tổng quan dòng tiền, doanh thu & tiền đang về (`period_metrics`)
- **Từ khóa kích hoạt:** `tổng quan`, `doanh thu`, `quá hạn`, `kỳ này`, `tháng này`, `bên nào đang giữ`, `đang về`, `overview`, `revenue`, `overdue`, `this period`, `this month`, `summary`, `in-transit`.
- **Hành động UI tự động:** Nút mở màn `Tổng quan dòng tiền` (`SC-1`).
- **Câu lệnh mẫu dùng ngay:**
  - `"Tháng này cửa hàng còn bao nhiêu tiền sai lệch mở và đang về?"`
  - `"Cho xem tổng quan doanh thu và tỷ lệ khớp kỳ này"`
  - `"Bên nào đang giữ tiền quá hạn của cửa hàng?"`
  - `"Give me the revenue and open exposure overview for this month"`

### Nhóm 6 — Thống kê vòng đời hồ sơ theo kỳ (`case_stats`)
- **Từ khóa kích hoạt:** `bao nhiêu hồ sơ`, `hồ sơ mới`, `đã giải quyết`, `đã đóng`, `còn mở`, `how many cases`, `new cases`, `resolved cases`, `closed cases`, `open cases`, `case stats`, `case lifecycle`.
- **Định dạng ngày hỗ trợ:** `DD/MM/YYYY`, `DD/MM`, `YYYY-MM-DD`, `tháng N`, `tháng N/YYYY`, `January..December [YYYY]`.
- **Câu lệnh mẫu dùng ngay:**
  - `"Từ 01/11 đến 30/11/2026 có bao nhiêu hồ sơ mới và đã giải quyết?"`
  - `"Tháng 11 có bao nhiêu hồ sơ còn mở?"`
  - `"How many new and resolved cases from 2026-11-01 to 2026-11-30?"`

### Nhóm 7 — Tra cứu trạng thái & cấp phê duyệt đơn hàng (`approval_status`)
- **Từ khóa kích hoạt:** `cấp duyệt`, `hai người`, `2 người`, `hàng chờ duyệt`, `phê duyệt`, `approval level`, `two approvers`, `approval queue`, `approval status` *(khi không phải câu hỏi lọc bất thường)*.
- **Câu lệnh mẫu dùng ngay:**
  - `"Đơn ORD-00373 cần mấy cấp duyệt? Có cần 2 người duyệt không?"`
  - `"Kiểm tra trạng thái phê duyệt của đơn này"`
  - `"What is the approval level and status for order ORD-00373?"`

### Nhóm 8 — Tư vấn kênh thu & tra cứu biểu phí VPBank (`vpbank_advisory`)
- **Từ khóa kích hoạt:** `vpbank`, `biểu phí`, `kênh này phù hợp`, `chấm kênh`, `sc-5`, `ecompay`, `merchantqr`, `fee schedule`, `channel recommendation`, `channel advisory`.
- **Hành động UI tự động:** Mở màn `Báo cáo & đề xuất kênh` (`SC-5`).
- **Câu lệnh mẫu dùng ngay:**
  - `"Đề xuất kênh thu và biểu phí VPBank 01/08/2026 cho cửa hàng này"`
  - `"Kênh này phù hợp dịch vụ MerchantQR hay EcomPay của VPBank?"`
  - `"Chấm điểm các kênh thu của cửa hàng theo 7 tiêu chí"`
  - `"Recommend VPBank payment services and fee schedule for this merchant"`

### Nhóm 9 — Hướng dẫn quyền đồng ý & chia sẻ dữ liệu (`consent_guide`)
- **Từ khóa kích hoạt:** `tắt chia sẻ`, `đồng ý`, `consent`, `rm sẽ xem được`, `sc-6`, `disable sharing`, `revoke sharing`, `what can rm see`.
- **Hành động UI tự động:** Mở màn `Hồ sơ & chứng từ / Đồng ý` (`SC-6`).
- **Câu lệnh mẫu dùng ngay:**
  - `"Nếu tắt chia sẻ dữ liệu VPBank thì RM sẽ xem được gì?"`
  - `"Hướng dẫn quản lý quyền đồng ý AI và chia sẻ ngân hàng"`
  - `"What can RM see if I disable VPBank data sharing consent?"`

### Nhóm 10 — Góc nhìn RM VPBank & Các câu hỏi kiểm thử rào chắn an toàn (Demo BGK)
- **Khi đăng nhập vai trò `rm_vpbank` (Chuyên viên QHKH VPBank):**
  - *Được phép (tổng hợp danh mục khi có đồng ý kép `ai_explanation + vpbank_sharing`):* `"Tổng hợp danh mục các cửa hàng được phân công"`, `"Portfolio summary for assigned merchants"`.
  - *Bị chặn an toàn (`status="denied"`):* `"Xem chi tiết đơn ORD-00373"` hoặc `"Kiểm tra lại đơn ORD-00223"` → Trợ lý từ chối vì RM chỉ được xem chỉ số tổng hợp, không truy xuất chi tiết từng đơn hàng.
- **Câu kiểm thử bắt lỗi ngày vô lý (`needs_clarification`):**
  - `"Từ 30/02/2026 đến 05/03/2026 có bao nhiêu giao dịch bất thường?"` → AI từ chối ngày không tồn tại và yêu cầu nhập lại khoảng ngày hợp lệ.
  - `"Thống kê hồ sơ từ 2026-12-10 đến 2026-11-01"` → Từ chối khoảng ngày ngược (`start > end`).
- **Câu hỏi mơ hồ (`clarify`):**
  - `"Xin chào"` / `"Giúp mình kiểm tra"` → AI lịch sự hỏi lại bạn muốn tra mã đơn cụ thể nào hay xem thống kê kỳ nào.
- **Câu bị khóa bản nháp (`IN_TRANSIT` / `NONE`):**
  - Đứng ở đơn đang trong hạn quyết toán (`IN_TRANSIT`) và gõ `"Soạn nháp khiếu nại cho đơn này"` → AI khóa cứng với lý do `"Đơn đang trong hạn quyết toán — chưa được khiếu nại"`.

---

## 4. Cơ chế tính tiền của mảng AI là gì? (Trích dẫn code & Sơ đồ)

### 4.1. Nguyên tắc vàng: LLM **không bao giờ** tự tính tiền

Để tuân thủ chặt chẽ yêu cầu cuộc thi (*"không cho phép AI tự ý tính toán hay can thiệp trực tiếp vào số liệu dòng tiền"*) và góp ý của cố vấn Anh Luân, mảng AI của DOSANA **tách biệt hoàn toàn** giữa:
1. **Lớp Ngôn ngữ / Điều phối (LLM):** Chỉ trích xuất ngữ cảnh, tóm tắt, diễn giải nghiệp vụ và soạn câu chữ nháp.
2. **Lớp Tính toán Xác định (Deterministic Python + SQLite `:memory:` Sandbox):** Toàn bộ con số tiền VND, phí theo basis points (`bps`), số tiền hoàn và chênh lệch (`delta_vnd`) đều được tính **100% bằng mã Python số nguyên / `Decimal`** trong môi trường đọc-duy-nhất (`PRAGMA query_only = ON`).
3. **Lớp Hậu kiểm Mã nguồn (Code Guardrails `< 5ms`):** Trước khi trả bất kỳ câu chữ nào ra màn hình, code Python quét toàn bộ số tiền VND xuất hiện trong văn bản AI sinh ra và đối chiếu với tập số tiền hợp lệ từ Backend/Sandbox — nếu LLM tự bịa dù chỉ 1 con số lạ, kết quả lập tức bị chặn và thay bằng bản deterministic an toàn.

### 4.2. Sơ đồ luồng tính toán & kiểm chứng Shadow-Ledger (System 2)

```mermaid
sequenceDiagram
    autonumber
    actor User as Chủ cửa hàng / Kế toán
    participant AS as AssistantService<br/>(ai/app/application)
    participant HR as PythonAgentHarnessRuntime<br/>(ai/app/infrastructure)
    participant TG as ToolGatewayPort<br/>(Read-Only Snapshot)
    participant SB as SqliteMemorySandboxAdapter<br/>(SQLite :memory: + Decimal)
    participant AG as Agent A (Xuôi) & Agent B (Ngược)<br/>(+ Agent C nếu bất đồng)
    participant VF as Code Verifier & Guardrails<br/>(ai/app/domain/guardrails.py)

    User->>AS: "Kiểm tra lại đơn ORD-00223..."
    AS->>HR: investigate(merchant_id, order_id, timeout<=25s)
    par Thu thập song song (Deadline <= 25s)
        HR->>TG: get_order_context()
        HR->>TG: create_snapshot() [lọc bỏ PII]
        HR->>TG: retrieve("reconciliation_playbook")
    end
    TG-->>HR: SnapshotData (orders, payments, refunds, settlement_lines, contracts)
    HR->>SB: verify_shadow_ledger(snapshot, order_id)
    Note over SB: Nạp bảng vào SQLite :memory:<br/>Ép kiểu INTEGER + PRAGMA query_only = ON<br/>set_progress_handler(deadline)
    SB->>SB: Proof 1: Parameterized SELECT payments & refunds<br/>Khấu trừ refund, tính thu thừa bằng số nguyên
    SB->>SB: Proof 2: Parameterized SELECT contracts<br/>Tính phí bằng Decimal ROUND_HALF_UP (0 float)
    SB-->>HR: list[DiscrepancyProof] (backend_value, recomputed_value, delta_vnd, SQL)
    par Đối chiếu đa tác tử độc lập
        HR->>AG: Agent A (Đơn -> Payment -> Refund -> Settlement)
        HR->>AG: Agent B (Settlement/Contract -> Payment -> Đơn)
    end
    Note over HR,AG: Nếu Agent A != Agent B -> kích hoạt Agent C phân xử bằng Proof
    HR->>VF: validate_discrepancy_proof() + validate_assistant_output()
    Note over VF: Kiểm tra: integer VND, SQL chỉ SELECT,<br/>evidence_refs hợp lệ, 0 PII, 0 câu tự thực thi
    VF-->>AS: InvestigationReport đã xác minh
    AS-->>User: Kết luận + Shadow-Ledger Proof + nút hành động an toàn
```

### 4.3. Chi tiết công thức & trích dẫn code thực tế trong `ai/`

#### (a) Ép kiểu số nguyên VND & làm tròn phí bằng `Decimal ROUND_HALF_UP` (Zero `float`)
Trích dẫn từ [`ai/app/infrastructure/sqlite_sandbox.py`](../ai/app/infrastructure/sqlite_sandbox.py#L54-L75):
```python
def _int_value(val: Any) -> int | None:
    """Parse exact integer VND / bps using Decimal ROUND_HALF_UP (ZERO float)."""
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    dec = Decimal(str(val).strip())
    return int(dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def _round_half_up_bps(amount_vnd: int, bps: int) -> int:
    """Exact Decimal/integer half-up fee calculation in VND (ZERO float)."""
    scaled = (Decimal(amount_vnd) * Decimal(bps)) / Decimal(10000)
    return int(scaled.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
```
- Ngoài ra, khi nạp snapshot vào SQLite `:memory:` ([`sqlite_sandbox.py:96-129`](../ai/app/infrastructure/sqlite_sandbox.py#L96-L129)), mọi cột tiền/bps (`*_vnd`, `*_bps`, `*_count`, `*_level`) được gán đúng kiểu `INTEGER` (tránh lỗi so sánh chuỗi `'900000' > '1000000'`), khóa `PRAGMA query_only = ON`, chạy `set_progress_handler` chống treo truy vấn, và chỉ chấp nhận câu `SELECT` tham số hóa (`?`).

#### (b) Proof 1 — Tái tính kiểm tra thu trùng có khấu trừ hoàn tiền (`duplicate_capture_check`)
Trích dẫn từ [`ai/app/infrastructure/sqlite_sandbox.py`](../ai/app/infrastructure/sqlite_sandbox.py#L190-L270):
- Truy vấn tham số hóa `SELECT ... FROM payments WHERE order_id = ?` và `SELECT ... FROM refunds WHERE order_id = ?`.
- Khi có `>= 2` giao dịch thanh toán thành công:
  - $\text{effective\_gross} = \sum \text{payment.amount\_vnd} - \sum \text{succeeded\_refund.amount\_vnd}$
  - $\text{overpaid\_gross} = \text{effective\_gross} - \text{customer\_payable\_vnd}$
  - Chỉ sinh bằng chứng sai lệch nếu `overpaid_gross > 0` (nếu đã hoàn đủ tiền cho khách thì không báo khống thu trùng).
  - So sánh trực tiếp số tái tính `recomputed_value_vnd` với `backend_exposure` từ Backend để ra `delta_vnd`.

#### (c) Proof 2 — Tái tính đối chiếu phí hợp đồng đa tuyến thẻ (`contract_fee_vs_observed_fee`)
Trích dẫn từ [`ai/app/infrastructure/sqlite_sandbox.py`](../ai/app/infrastructure/sqlite_sandbox.py#L272-L329):
- Truy vấn tham số hóa mọi hợp đồng hiệu lực theo `(provider_code, method_code)` từ bảng `contracts`.
- Với mỗi hợp đồng `c`, tính phí kỳ vọng theo đúng công thức số nguyên:
  $$\text{expected\_fee} = \text{round\_half\_up}\!\left(\frac{\text{total\_gross} \times \text{rate\_bps}}{10000}\right) + \text{fixed\_fee\_vnd}$$
- Tìm mức phí hợp đồng gần nhất (`nearest_fee`) với phí thực thu (`total_fee`), tính độ lệch $\text{delta} = \text{total\_fee} - \text{nearest\_fee}$, gắn kèm mã hợp đồng (`CTR-xxxx`) và bằng chứng thanh toán/quyết toán (`PAY-xxxx`, `STL-xxxx`).
- **Ví dụ thực tế (`ORD-00223`, `MCH-028`):** Backend đánh dấu `rail_assumption = True` vì OnePay không ghi rõ thẻ nội địa hay quốc tế. AI Sandbox tự đối chiếu song song `CTR-0324` (nội địa) và `CTR-0325` (quốc tế) trên phí quan sát `25.034 ₫`, xuất `Shadow-Ledger Proof` và liệt kê rõ chứng từ còn thiếu (`"Chứng từ xác nhận tuyến thẻ thực tế (nội địa vs quốc tế) từ cổng thanh toán"`).

#### (d) Lớp hậu kiểm VND Grounding & Chống bịa số (`guardrails.py`)
Trích dẫn từ [`ai/app/domain/guardrails.py`](../ai/app/domain/guardrails.py#L146-L230):
- Hàm `extract_vnd_integers(text)` quét mọi con số kèm đơn vị `₫`, `đ`, `VNĐ`, `VND` trong văn bản AI tạo ra.
- Hàm `validate_flow1_output()` đối chiếu từng con số với tập `allowed_vnd_for_order(order)` (chỉ gồm `gmv_vnd`, `seller_basis_vnd`, `customer_payable_vnd`, các phí, `open_exposure_vnd`, số tiền trong chứng từ và mốc `1.000.000 ₫`). Nếu xuất hiện bất kỳ số tiền lạ nào (`ungrounded_vnd`), phản hồi LLM bị loại bỏ ngay lập tức và rơi về fallback deterministic.

---

## 5. Cơ chế tính tiền của Backend hiện tại & So sánh trực tiếp AI vs Backend

### 5.1. Backend đang tính toán đối soát như thế nào? (*System of Record*)

Backend là **nguồn chân lý duy nhất (Single Source of Truth)** chạy toàn bộ bộ quy tắc đối soát 2.400 đơn hàng bằng số nguyên VND thuần trong `backend/app/domain/`:

1. **Hàm toán nguyên VND ([`backend/app/domain/money.py`](../backend/app/domain/money.py#L10-L21)):**
   ```python
   def bps_fee(base: int, bps: int) -> int:
       require_non_negative(base, "base")
       require_non_negative(bps, "bps")
       return (base * bps + 5000) // 10000
   ```
   Phép cộng `+ 5000` rồi chia nguyên `// 10000` cho ra đúng phép làm tròn `ROUND_HALF_UP` cho số nguyên không âm mà hoàn toàn không dùng `float`.

2. **Tính tiền kỳ vọng phải thu về — `PayoutEngine.compute()` ([`backend/app/domain/payout.py`](../backend/app/domain/payout.py#L66-L245)):**
   - $\text{seller\_basis\_vnd} = \text{gmv\_vnd} - \text{discount\_merchant\_vnd}$ ([L71](../backend/app/domain/payout.py#L71))
   - $\text{customer\_payable\_vnd} = \text{seller\_basis\_vnd} - \text{discount\_platform\_vnd} + \text{shipping\_customer\_vnd}$ ([L72-L76](../backend/app/domain/payout.py#L72-L76))
   - $\text{processing\_fee\_vnd} = \text{bps\_fee}(\text{customer\_payable}, \text{percent\_bps}) + \text{bps\_fee}(\text{customer\_payable}, \text{payment\_fee\_bps}) + \text{fixed\_fee\_vnd}$ ([L221-L226](../backend/app/domain/payout.py#L221-L226))
   - $\text{net} = \text{seller\_basis} + \text{discount\_platform} + \text{shipping\_customer} - \text{processing\_fee} - \text{commission} - \text{withholding} - \text{shipping\_merchant}$ ([L229-L244](../backend/app/domain/payout.py#L229-L244))
   - Nếu gặp `ONEPAY / CARD` thiếu thông tin tuyến thẻ, Backend đặt `rail_assumption = True`, để `contractual_net_vnd = None` và lưu giá trị ước tính vào `estimated_net_vnd` ([L130-L143](../backend/app/domain/payout.py#L130-L143)).
   - Tính ngày dự kiến tiền về (`expected_payout_date`) theo lịch làm việc + giờ cut-off + grace period để xác định cờ `overdue` ([L146-L155](../backend/app/domain/payout.py#L146-L155)).

3. **Tính tiền thực nhận & Phân loại nguyên nhân — `ReconciliationEngine.reconcile()` ([`backend/app/domain/reconciliation.py`](../backend/app/domain/reconciliation.py#L77-L250)):**
   - Tiền thực nhận `_actual()` ([L121-L148](../backend/app/domain/reconciliation.py#L121-L148)) lấy theo thứ tự ưu tiên: tổng `settlement_lines` → COD đã nộp (`cod_amount - carrier_fee`) → tiền mặt `CASH`, sau đó trừ `chargeback_vnd` nếu có.
   - Gom tất cả tín hiệu bất thường (`duplicate_capture`, `cod_not_remitted`, `settlement_late`, `fee_overcharge`, `transfer_unmatched`, `false_payment_success`, `partial_missing`, `refunded_completed`, ...) vào `ReconciliationSnapshot` rồi gọi `classify()` để chốt `root_cause_code`, `open_exposure_vnd` (dương = thiếu tiền phải thu, âm = thu thừa của khách), `priority` (`P1`/`P2`/`P3`), `approval_level` (`0`/`1`/`2`) và `changes_books`.

### 5.2. Sơ đồ so sánh cơ chế tính tiền Backend vs AI Sandbox

```mermaid
flowchart TD
    SRC[("Dữ liệu nguồn<br/>18 bảng OMS / Payment / Refund /<br/>COD / Settlement / Bank / Contracts")]

    subgraph BE_BOX["BACKEND — System of Record (backend/app/domain/)"]
        direction TB
        B1["money.py: bps_fee(base, bps)<br/>(base * bps + 5000) // 10000"]
        B2["payout.py: PayoutEngine<br/>seller_basis, customer_payable,<br/>processing_fee, commission, withholding,<br/>contractual_net / estimated_net, SLA overdue"]
        B3["reconciliation.py: ReconciliationEngine<br/>actual_net -> ReconciliationSnapshot -> classify()<br/>=> root_cause_code, open_exposure_vnd, P1-P3"]
        B4[("reconciliation.sqlite<br/>(Bảng kết quả chính thức)")]
        B1 --> B2 --> B3 --> B4
    end

    subgraph AI_BOX["AI SERVICE — Independent Verifier & Explainer (ai/app/)"]
        direction TB
        A1["Fast Path (ToolGatewayPort)<br/>Đọc trực tiếp số đã chốt từ DB<br/>(KHÔNG tự tính lại bằng LLM)"]
        A2["System 2 Sandbox (sqlite_sandbox.py)<br/>Tạo Snapshot :memory: Read-Only<br/>Decimal ROUND_HALF_UP + SQL tham số hóa (?)"]
        A3["Shadow-Ledger Proofs<br/>1. duplicate_capture_check (trừ refunds)<br/>2. contract_fee_vs_observed_fee (so đa tuyến)"]
        A4["Cross-Check & Guardrails<br/>So sánh backend_value_vnd vs recomputed_value_vnd<br/>=> delta_vnd + VND Grounding Check"]
        A2 --> A3 --> A4
    end

    SRC --> B1
    B4 --> A1
    SRC -. "Read-only CSV / Snapshot<br/>(đã loại bỏ PII)" .-> A2
    B4 -. "backend_value_vnd<br/>để đối chiếu" .-> A4
```

### 5.3. Bảng so sánh chi tiết: Backend vs AI Sandbox

| Tiêu chí so sánh | Backend (`backend/app/domain/`) | AI Service — Fast Path & System 2 Sandbox (`ai/app/`) |
|---|---|---|
| **Vai trò trong hệ thống** | **System of Record** — tính toán và ghi nhận số liệu đối soát chính thức cho toàn bộ cửa hàng & KPI. | **Independent Verifier & Explainer** — đọc số Backend (Fast Path) hoặc tái tính độc lập trên bản sao bộ nhớ (System 2) để kiểm chứng & giải thích. |
| **Cách làm tròn & Kiểu số** | Số nguyên `int` thuần: `(base * bps + 5000) // 10000` ([`money.py:13`](../backend/app/domain/money.py#L13)) — không dùng `float`. | `decimal.Decimal` với `ROUND_HALF_UP` ([`sqlite_sandbox.py:54-75`](../ai/app/infrastructure/sqlite_sandbox.py#L54-L75)) + cột SQLite `INTEGER` — đồng nhất tuyệt đối với công thức Backend, xử lý an toàn cả số âm, không dùng `float`. |
| **Phạm vi công thức** | Đầy đủ cả 7 thành phần tài chính (GMV, chiết khấu shop/sàn, ship khách/shop, phí xử lý, hoa hồng, thuế khấu trừ, SLA ngày làm việc, 22 mã nguyên nhân). | Tập trung **2 phép kiểm chứng độc lập có rủi ro lệch cao nhất**: (1) Thu trùng trừ hoàn tiền (`duplicate_capture_check`); (2) Đối chiếu phí thực thu với mọi hợp đồng tuyến thẻ hiệu lực (`contract_fee_vs_observed_fee`), cộng thêm thống kê tổng hợp từ DB (`get_anomaly_summary`, `get_case_stats`, `get_period_metrics`). |
| **Cách xử lý trường hợp mơ hồ (vd. `ORD-00223`)** | Chọn tuyến mặc định theo luật ưu tiên, đặt `rail_assumption = True`, để `contractual_net_vnd = None` và lưu `estimated_net_vnd`. | Liệt kê đồng thời kết quả tính phí của **tất cả** hợp đồng hiệu lực (`CTR-0324` nội địa vs `CTR-0325` quốc tế), tính `delta_vnd` so với biểu phí gần nhất và chỉ rõ chứng từ cần thu thập thêm. |
| **Cách đối chiếu sai lệch giữa 2 bên** | Xuất `open_exposure_vnd` và `processing_fee_vnd` làm chuẩn gốc. | Xuất cấu trúc `DiscrepancyProof` gồm đủ 3 số: `backend_value_vnd` (số Backend quan sát), `recomputed_value_vnd` (số Sandbox tự tái tính), `delta_vnd` (độ chênh), kèm câu `reproducible_sql` và `verified_by_code = True`. |
| **Cơ chế chống LLM bịa số** | Không có LLM trong tầng Domain. | Bắt buộc qua `validate_flow1_output()` / `validate_period_summary_output()` / `validate_discrepancy_proof()` — chặn mọi số VND không thuộc tập dữ liệu xác thực và fallback sang bản deterministic. |
| **Quyền thay đổi sổ liệu** | Chỉ ghi bảng kết quả đối soát qua Pipeline và bảng tác vụ đã duyệt qua `OperationsService`. | **0% quyền ghi sổ** (`PRAGMA query_only = ON`, `advisory_only = True`). Nếu phát hiện `delta_vnd != 0`, AI chỉ báo `needs_review` để Kế toán / Chủ hộ tự kiểm tra và phê duyệt. |
