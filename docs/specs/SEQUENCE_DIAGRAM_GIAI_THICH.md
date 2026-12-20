# Diễn giải bằng lời — Sequence Diagram DOSANA

> **Dự án:** DOSANA — AI Merchant Revenue Assurance Agent (Hack4Biz 2026 · Vòng 2 · Đề tài 2 · Team NEU mở rộng)  
> **Phiên bản:** `v1.1` · **Cập nhật:** 17/12/2026  
> **Sơ đồ nguồn:** [`SEQUENCE_DIAGRAM.md`](SEQUENCE_DIAGRAM.md) · **Tài liệu liên quan:** [`API_SPEC.md`](API_SPEC.md) · [`PROMPT_DOC.md`](PROMPT_DOC.md)  
> **Mục đích sử dụng:** Diễn giải bằng lời văn đầy đủ cho BRD (mục 5 & 8), slide thuyết trình và hỏi đáp ban giám khảo vòng 2.

---

## Phần 1 — Vòng đời xử lý đơn mẫu thật `ORD-00047` (`MCH-018`)

### Bối cảnh tình huống mẫu

Đơn hàng `ORD-00047` thuộc cửa hàng `MCH-018`, bán qua kênh website (`WEB`) theo hình thức thu hộ `COD` qua đơn vị vận chuyển J&T (mã `JNT`). Hãng vận chuyển đã thu hộ khách `436.000 ₫` (chứng từ `PAY-000045`); sau khi trừ phí hãng `17.540 ₫`, số tiền cửa hàng thực nhận theo hợp đồng là `418.460 ₫` với hạn nộp `2026-09-14`. Tuy nhiên, vận đơn `SHP-000003` vẫn ở trạng thái chờ (`pending`) dù đã quá hạn và quá thời gian ân hạn.

Bộ luật đối soát xác định nguyên nhân gốc là **`COD_NOT_REMITTED`** với số tiền sai lệch mở **`+418.460 ₫`**. Vì giá trị không vượt quá `1.000.000 ₫` và không làm thay đổi sổ kế toán (`changes_books = false`), đơn này thuộc diện **phê duyệt 1 cấp**.

---

### Pha 1 — Tải chi tiết đơn hàng và kiểm tra quyền đồng ý (Consent)

Kế toán A (đóng vai người lập đề xuất — **Maker**) mở màn hình chi tiết đơn `ORD-00047` (`SC-3`). Frontend không truy cập trực tiếp cơ sở dữ liệu mà gửi yêu cầu `GET /api/orders/ORD-00047` lên Backend. Backend truy vấn kết quả đối soát, trạng thái đề xuất hiện hành và đầy đủ 4 chứng từ liên quan (`ORD-00047`, `PAY-000045`, `SHP-000003`, `JNL-00047`), sau đó chạy bộ lọc che thông tin cá nhân (`mask_text()`) trên toàn bộ mô tả chứng từ trước khi trả kết quả về giao diện.

Song song đó, Frontend gọi `GET /api/merchants/MCH-018/consent` để đọc trạng thái đồng ý chia sẻ dữ liệu của cửa hàng. Khi cơ sở dữ liệu xác nhận trạng thái `GRANTED` cho cả hai mục đích (sử dụng AI `ai_explanation` và chia sẻ dữ liệu VPBank `vpbank_sharing`), giao diện hiển thị đầy đủ số liệu đối soát `418.460 ₫`, 4 chứng từ đối chiếu và mở khu vực trợ lý AI.

---

### Pha 2 — Giải thích nguyên nhân và soạn bản nháp khiếu nại qua AI (chỉ mang tính tham khảo)

1. **Giải thích chênh lệch bằng AI:**  
   Kế toán A bấm nút **"Giải thích bằng AI"**, Frontend gọi `POST /api/orders/ORD-00047/explain`. Ngay tại Backend, hệ thống kiểm tra quyền đồng ý `ai_explanation` trước cả khi đọc dữ liệu lưu sẵn, đóng gói đầy đủ số liệu tài chính, phương thức `COD` và 4 chứng từ đã che PII rồi chuyển sang AI Service (`/v1/explain`) kèm khóa xác thực nội bộ `X-Internal-API-Key` (đặt ngưỡng chờ phía Backend 65 giây để hấp thụ thời gian khởi động nguội trên Render).  
   Tại AI Service, hệ thống kiểm tra lại khóa nội bộ và quyền đồng ý, bọc dữ liệu chứng từ trong thẻ phân tách `<reconciliation_data>` để chống tiêm lệnh (prompt injection), rồi gửi sang mô hình ngôn ngữ (LLM) với thời hạn nội bộ tối đa 25 giây. Nếu LLM phản hồi hợp lệ, AI Service thực hiện bước hậu kiểm để bảo đảm mọi con số VND, chiều thiếu/thừa và mã chứng từ đều khớp tuyệt đối với dữ liệu gốc, sau đó gắn cờ `advisory_only = true`. Ngược lại, nếu LLM gặp lỗi, vượt quá 25 giây hoặc trượt hậu kiểm, AI Service lập tức kích hoạt bộ sinh mẫu xác định (fallback) để trả kết quả an toàn mà không làm gián đoạn trải nghiệm. Trước khi lưu vào bảng `ai_analyses`, ghi nhật ký `audit_logs` và trả về giao diện, Backend kiểm tra lại một lần nữa xem quyền đồng ý có bị thu hồi giữa chừng hay không.

2. **Soạn bản nháp khiếu nại:**  
   Khi Kế toán A bấm **"Soạn nháp khiếu nại sàn/ĐVVC"**, Frontend gửi yêu cầu với loại `claim`. Backend kiểm tra sớm cả quyền đồng ý lẫn điều kiện nghiệp vụ (chặn ngay nếu là đơn đang trong hạn `IN_TRANSIT` hoặc không có khoản thiếu `> 0 ₫`), sau đó gọi AI Service (`/v1/draft`) để soạn thư khiếu nại gửi J&T đính kèm đủ 4 mã chứng từ. Bản nháp hiển thị trên màn hình cùng thông báo chỉ mang tính tham khảo để Kế toán rà soát và chỉnh sửa trước khi trình duyệt.

---

### Pha 3 — Gợi ý dịch vụ VPBank (tuân thủ Consent Gate và chuẩn R4)

Để hỗ trợ tối ưu dòng tiền dài hạn cho cửa hàng, Frontend gọi `POST /api/orders/ORD-00047/vpbank-suggestion`. Backend kiểm tra quyền đồng ý `ai_explanation`: nếu cửa hàng chưa cấp quyền hoặc đã thu hồi, hệ thống dừng ngay và trả lỗi `403`. Khi hợp lệ, AI Service đối chiếu kênh `WEB` kèm phương thức `COD` với bảng dữ liệu RAG biểu phí VPBank hiệu lực `01/08/2026`, từ đó đề xuất giải pháp **`MerchantQR`** cho phần doanh thu website, tại quầy và chuyển khoản của `MCH-018`.

Phản hồi qua lớp hậu kiểm tuân thủ chặt chẽ quy tắc R4: ghi chú rõ giải pháp **không thay thế trực tiếp luồng thu hộ COD của đơn vị vận chuyển**, không hiển thị mức phí `0%` đã hết hạn, và nêu rõ thời gian tiền về cần VPBank xác nhận. Trên màn hình, thẻ gợi ý chỉ cho phép cửa hàng đánh dấu quan tâm cục bộ, tuyệt đối không tự động đăng ký hay tự chuyển thông tin sang ngân hàng.

---

### Pha 4 — Lập đề xuất và phê duyệt Maker–Checker cấp 1 (chi tiết bước 1–20 của sơ đồ 2.2)

Luồng phê duyệt của đơn `ORD-00047` gồm **3 nhịp khép kín** với đầy đủ phản hồi về giao diện và xác nhận giao dịch cơ sở dữ liệu:

1. **Nhịp 1 — Kế toán A (Maker) lập đề xuất (Bước 1–6):**  
   Sau khi kiểm tra chứng từ và bản nháp khiếu nại, Kế toán A xác nhận lập đề xuất đòi J&T `418.460 ₫` trên giao diện (**bước 1**). Frontend gửi yêu cầu `POST /api/orders/ORD-00047/proposals` kèm khóa `Idempotency-Key` chống bấm trùng lên Backend (**bước 2**). Tại đây, Backend kiểm tra 4 điều kiện an toàn: đơn thuộc đúng cửa hàng `MCH-018`, chưa có đề xuất nào đang mở, loại hành động `claim` khớp với khoản thiếu tiền và lọc che thông tin cá nhân trên ghi chú bằng `mask_text(note)`. Khi đạt đủ điều kiện, Backend ghi đề xuất mới ở trạng thái `PROPOSED` cùng nhật ký kiểm toán vào Database (**bước 3**), nhận xác nhận commit mã `ACT-20261217-0001` (**bước 4**), trả mã `201 Created` về Frontend (**bước 5**) để hiển thị ngay trạng thái **Chờ duyệt** cho Kế toán A (**bước 6**).

2. **Nhịp 2 — Chủ cửa hàng B (Checker) mở hàng chờ duyệt (Bước 7–12):**  
   Chủ cửa hàng B truy cập màn hình hàng chờ duyệt `SC-4` (**bước 7**). Frontend gọi `GET /api/merchants/MCH-018/proposals?status=PROPOSED` lên Backend (**bước 8**). Backend truy vấn danh sách đề xuất đang mở của cửa hàng từ Database (**bước 9–10**), trả danh sách chứa `ACT-20261217-0001` về Frontend (**bước 11**) để hiển thị trực tiếp trên màn hình cho Chủ cửa hàng B xem (**bước 12**).

3. **Nhịp 3 — Phê duyệt nguyên tử và lưu vết kiểm toán (Bước 13–20):**  
   Chủ cửa hàng B đối chiếu lại đủ 4 chứng từ của `ORD-00047` rồi bấm **"Phê duyệt"** (**bước 13**). Frontend gửi `POST /api/proposals/ACT-20261217-0001/approve` lên Backend (**bước 14**). Backend xác minh người duyệt khác người lập đề xuất (`Maker ≠ Checker`) và xác nhận đơn chỉ yêu cầu duyệt 1 cấp, sau đó thực thi **trong cùng một transaction nguyên tử** 3 thao tác ghi vào Database:
   - Chuyển trạng thái `action_proposals` sang `APPROVED` với điều kiện khóa lạc quan `WHERE status = PROPOSED` (**bước 15**);
   - Đồng bộ trạng thái đã duyệt trên `reconciliation_results` theo đúng khóa phức hợp `(order_id, rule_version, as_of_date)` để không ghi đè kỳ đối soát lịch sử (**bước 16**);
   - Ghi nhật ký kiểm toán `APPROVE_L1` gắn tên người duyệt vào `audit_logs` (**bước 17**).

   Khi Database xác nhận commit thành công toàn bộ giao dịch (**bước 18**), Backend trả `200 OK` kèm trạng thái `APPROVED` và tên người duyệt về Frontend (**bước 19**), và giao diện cập nhật trạng thái **Đã duyệt** đồng thời khóa không cho chỉnh sửa đề xuất (**bước 20**).

---

## Phần 2 — Diễn giải 3 sơ đồ chốt chặn bảo vệ bắt buộc (Guardrails)

### 2.1 Chặn cứng `IN_TRANSIT` tại 3 lớp (UI + Backend + AI) — Ca demo `ORD-02186`

**Mục tiêu chốt chặn:** Tuyệt đối không bao giờ coi tiền đang trên đường về là tiền mất và không tạo khiếu nại sớm khi đơn còn trong hạn quyết toán (lỗi bị trừ điểm nặng nhất theo đề bài).

- **Ngữ cảnh:** Đơn `ORD-02186` của `MCH-018` giao ngày `2026-11-22`, GHTK thu hộ `134.000 ₫`, thực nhận sau phí là `120.990 ₫` với hạn nộp `2026-12-02` (ân hạn đến hết `2026-12-03`). Tại mốc chốt `2026-12-02`, đơn vẫn trong hạn nên có `root_cause_code = IN_TRANSIT`, sai lệch mở `0 ₫`, cấp duyệt `0`.
- **Lớp bảo vệ 1 — Giao diện (Frontend `SC-3`):** Ngay khi Kế toán mở chi tiết đơn `ORD-02186` (**bước 1**), toàn bộ các nút soạn nháp (*khiếu nại, hoàn tiền, chỉnh sổ*) tự động bị khóa (`DISABLED`) kèm lý do hiển thị rõ: *"Đơn đang trong hạn quyết toán — chưa được khiếu nại"*.
- **Lớp bảo vệ 2 — Backend API (phòng thủ chiều sâu):** Trong trường hợp có client hoặc script bỏ qua giao diện và gọi thẳng `POST /api/orders/ORD-02186/draft` (**bước 2**), Backend đọc trạng thái đơn và Consent từ Database (**bước 3**), lập tức phát hiện `root_cause_code == IN_TRANSIT` và **chặn ngay tại Backend mà không gọi sang AI Service** (tránh tốn tới 60 giây khởi động nguội trên Render). Backend trả mã `409 Conflict` kèm thông báo nguyên nhân (**bước 4**), còn giao diện không tạo khiếu nại mà hiển thị ngày hẹn kiểm tra lại là `2026-12-03` (**bước 5**).
- **Lớp bảo vệ 3 — AI Service:** Ngay cả khi endpoint nội bộ `/v1/draft` bị gọi trực tiếp, hàm `check_draft_allowed()` ở tầng miền nghiệp vụ của AI Service vẫn chặn cứng và trả `409 Conflict`.

---

### 2.2 Phê duyệt Maker–Checker 2 cấp độc lập & Từ chối — Ca demo `ORD-00373` & `ORD-01646`

**Mục tiêu chốt chặn:** Mọi đề xuất có giá trị tuyệt đối vượt ngưỡng `1.000.000 ₫` (như `ORD-01646`: `2.483.020 ₫`) **hoặc** có chỉnh sửa sổ kế toán `changes_books = true` (như `ORD-00373`: thu trùng VNPAY `-922.807 ₫`, cần hoàn khách `931.000 ₫` và điều chỉnh tài khoản kế toán `3387`) bắt buộc phải qua **2 người duyệt độc lập**, không ai được tự duyệt hai lần.

- **Bước duyệt cấp 1:** Người duyệt 1 (Kế toán trưởng) mở đề xuất `ACT-00373` và bấm duyệt cấp 1. Backend kiểm tra đảm bảo Người duyệt 1 khác người lập đề xuất (`same_approver(maker_name, approver_1) == false`), sau đó cập nhật `action_proposals` từ `PROPOSED` sang **`PENDING_APPROVAL`** (chưa chốt `APPROVED`), đồng bộ trạng thái trên `reconciliation_results` theo đúng khóa `(order_id, rule_version, as_of_date)`, trả `200 OK` và thông báo trên giao diện là đang **chờ người duyệt thứ 2**.
- **Từ trạng thái `PENDING_APPROVAL`, luồng rẽ làm 3 nhánh rõ ràng:**
  1. **Nhánh 1 — Chặn gian lận tự duyệt lần 2:** Nếu Người duyệt 1 cố tình duyệt tiếp cấp 2 bằng cùng tên (kể cả thay đổi chữ hoa/thường, thêm khoảng trắng kép hay ký tự ẩn Unicode `\p{Cf}`), Backend chuẩn hóa tên theo `NFC` và phát hiện trùng lặp, trả ngay `400 Bad Request` và giữ nguyên trạng thái `PENDING_APPROVAL`.
  2. **Nhánh 2 — Người duyệt 2 từ chối đề xuất:** Nếu Người duyệt 2 (Chủ cửa hàng) thấy cần kiểm tra lại sao kê VNPAY và bấm **"Từ chối"** kèm lý do bắt buộc (`POST /api/proposals/ACT-00373/reject`), Backend cập nhật trạng thái sang **`REJECTED`** nhưng vẫn **giữ nguyên dấu vết Người duyệt 1** và ghi nhật ký kiểm toán `audit_logs`, sau đó đóng đề xuất để Maker có thể lập đề xuất mới khi bổ sung đủ chứng từ.
  3. **Nhánh 3 — Người duyệt 2 khác tên đồng ý phê duyệt:** Khi Chủ cửa hàng đối chiếu xong 2 chứng từ thu trùng `PAY-000368`, `PAY-000369` và bấm duyệt cấp 2, Backend kiểm tra tên khác cả Maker lẫn Người duyệt 1, rồi chạy **1 transaction nguyên tử** cập nhật `action_proposals = APPROVED` (khóa `WHERE status = PENDING_APPROVAL`), đồng bộ `reconciliation_results` đúng khóa phức hợp và ghi đầy đủ dấu vết `Maker + Checker 1 + Checker 2` vào `audit_logs`, hoàn tất quy trình phê duyệt 2 cấp.

---

### 2.3 Thu hồi Consent (Fail-Closed) — Chặn ngay lập tức cả AI lẫn chia sẻ VPBank

**Mục tiêu chốt chặn:** Tuân thủ bảo vệ dữ liệu cá nhân và quyền tự quyết của cửa hàng — tắt quyền nào khóa ngay quyền đó, khi thu hồi toàn bộ hoặc gặp lỗi hệ thống thì mặc định khóa an toàn (**fail-closed**), không để lọt bất kỳ cuộc gọi AI hay dữ liệu lưu cache nào.

- **Pha cập nhật trạng thái đồng ý (2 nhánh tách biệt):**
  1. **Tắt riêng 1 mục đích (`ai_explanation = false`, `vpbank_sharing` vẫn `true`):** Đại diện cửa hàng tắt công tắc *"Giải thích & soạn nháp AI"* trên màn `SC-6`. Frontend gửi `POST /api/merchants/MCH-018/consent` kèm `representative_name` và `purpose_key = "ai_explanation"`. Backend chỉ cập nhật `purposes_json` thành `ai_explanation: false` và **giữ nguyên `status = GRANTED`** để không vô tình khóa nhầm mục đích chia sẻ VPBank, đồng thời ghi vết sự kiện cấp cửa hàng vào `audit_logs` với `order_id = null`.
  2. **Thu hồi toàn bộ đồng ý:** Khi đại diện cửa hàng thu hồi toàn bộ (cả 2 mục đích đều `false`), Backend đặt `status = REVOKED`, lưu `purposes_json` về `false` hết và ghi `audit_logs` (`order_id = null`). Ngay khi nhận `REVOKED` (hoặc khi API lỗi), Frontend kích hoạt cơ chế **fail-closed** khóa sạch cả tính năng AI lẫn chia sẻ VPBank — nhưng hệ thống vẫn cho phép đại diện cửa hàng ký cấp lại quyền sau này thông qua `POST /consent`.
- **Pha kiểm chứng chặn thực thi AI sau khi thu hồi:** Khi người dùng thử bấm gọi giải thích AI trên đơn `ORD-00047` (`POST /api/orders/ORD-00047/explain`), Backend kiểm tra bảng Consent thấy `ai_explanation = false` và **dừng ngay tại Backend trước cả khi đọc bảng cache `ai_analyses` hay gọi AI Service**, trả về `403 Forbidden` (*"Cần bật đồng ý AI trước khi tạo giải thích"*) để giao diện hướng dẫn người dùng sang màn `SC-6` cấp đồng ý nếu muốn tiếp tục.

---

## Phần 3 — Bảng tóm tắt nhanh các chốt chặn an toàn (dùng cho thuyết trình & Q&A)

| Chốt chặn | Ca demo minh họa | Mã phản hồi / Hành vi | Ý nghĩa nghiệp vụ |
|---|---|---|---|
| **Advisory-only + Fallback `<= 25s`** | `ORD-00047` | `200 OK` (`advisory_only: true`) | AI chỉ hỗ trợ giải thích và soạn nháp, không tự hành động; luôn có mẫu xác định dự phòng nếu LLM lỗi/chậm |
| **Chặn cứng `IN_TRANSIT` 3 lớp** | `ORD-02186` | UI khóa + Backend/AI trả `409` | Đảm bảo **0 lần khiếu nại nhầm** tiền còn trong hạn quyết toán |
| **Maker–Checker 1 & 2 cấp** | `ORD-00047` (1 cấp), `ORD-00373` & `ORD-01646` (2 cấp) | `400` nếu trùng tên; `APPROVED` / `REJECTED` nguyên tử | Tách biệt người lập và người duyệt; bắt buộc 2 người duyệt độc lập khi `> 1.000.000 ₫` hoặc có sửa sổ |
| **Consent Gate Fail-Closed** | `MCH-018` (`SC-6`) | `403 Forbidden` trước cả khi đọc cache | Thu hồi quyền là chặn ngay lập tức; tắt riêng AI không khóa nhầm VPBank |
| **Che PII 2 lớp & Chuẩn R4 VPBank** | Mọi đơn hàng | `mask_text()` BE + AI; RAG biểu phí `01/08/2026` | Không rò rỉ SĐT/STK/tên người mua sang LLM; không quảng cáo mức phí `0%` đã hết hạn hay tự suy diễn SLA |
