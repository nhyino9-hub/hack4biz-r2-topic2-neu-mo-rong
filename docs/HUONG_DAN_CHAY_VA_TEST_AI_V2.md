# Hướng dẫn chạy và kiểm thử phần AI V2 & Trợ lý Hỏi AI — DOSANA

Tài liệu này hướng dẫn cài đặt, khởi chạy dịch vụ **AI Service V2** cùng cầu nối **Backend** và bảng **Hỏi AI** trên **Frontend** ở cả hai chế độ (**Mock Mode** và **Live Full-Stack Mode**), kèm kịch bản kiểm thử từng bước cho toàn bộ tính năng AI và các tính năng mới vừa bổ sung.

> **Tài liệu liên quan:** [`HUONG_DAN_CHAY_VA_TEST.md`](HUONG_DAN_CHAY_VA_TEST.md) (luồng B1 cơ bản) · [`specs/AI_ARCHITECTURE_FLOW_V2.md`](specs/AI_ARCHITECTURE_FLOW_V2.md) (kiến trúc AI V2) · [`specs/AI_ARCHITECTURE_FLOW.md`](specs/AI_ARCHITECTURE_FLOW.md) (kiến trúc V1)

---

## 1. Tổng quan 2 chế độ chạy AI V2

| Chế độ | Khi nào dùng | Yêu cầu | Phạm vi tính năng AI |
|---|---|---|---|
| **Cách A: Mock Mode** *(nhanh nhất)* | Muốn test ngay giao diện nút **Hỏi AI**, `ui_actions[]` và luồng Consent trên trình duyệt mà chưa cần bật Python/API key | Chỉ cần **Node.js 20+** | Panel **Hỏi AI** (`Mock V2`), ngữ cảnh sống theo màn hình, tự điều hướng/mở đơn, mẫu điều tra System 2 ngoại tuyến, giải thích & soạn nháp mô phỏng |
| **Cách B: Live Full-Stack Mode** *(đầy đủ)* | Muốn test trọn vẹn **Frontend ↔ Backend Bridge ↔ AI Service V2** (Dual-Track LLM thật, RAG 2 ngăn, 7 tiêu chí VPBank, SQLite Sandbox, Multi-Agent `2/2` Voting) | **Node.js 20+**, **Python 3.11+**, dữ liệu tại `backend/data/`, khóa API trong `.env` (hoặc `AI_PROVIDER=mock` để test logic không tốn quota) | Toàn bộ **40 cửa hàng / 2.400 đơn**, 6 endpoint V1, Contextual Assistant `/api/assistant/query`, Shadow-Ledger Proof trên dữ liệu thật (`ORD-00223`, `ORD-00373`, `ORD-00047`, `ORD-02186`) |

---

## 2. Yêu cầu môi trường & cấu hình `.env`

Kiểm tra máy đã cài sẵn:

- **Node.js** `>= 20` và `npm` (`node -v`, `npm -v`)
- **Python** `>= 3.11` (`python --version`) — *bắt buộc khi chạy Cách B hoặc chạy test AI/Backend*

Với **Cách B (Live Full-Stack Mode)**, kiểm tra file `.env` ở **thư mục gốc dự án** đã điền đủ các biến sau:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=<khóa Gemini của bạn>
AI_FAST_MODEL=gemini-2.5-flash
AI_SLOW_MODEL=gemini-2.5-flash
AI_INTERNAL_KEY=<chuỗi bí mật nội bộ bất kỳ, ví dụ: dosana-local-secret-2026>

AI_URL=http://127.0.0.1:8001
AI_HTTP_TIMEOUT_SECONDS=65
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
VITE_API_URL=http://127.0.0.1:8000/api
```

*(Nếu muốn test full 3 tầng nhưng không tốn quota LLM, chỉ cần đổi `AI_PROVIDER=mock` — toàn bộ SQLite read-only sandbox, RAG 2 ngăn, 2-Agent Voting và `ui_actions[]` vẫn chạy thật trên dữ liệu 2.400 đơn.)*

---

## 3. Hướng dẫn chạy dự án

### Cách A: Chạy nhanh bằng Mock Mode (chỉ cần Frontend)

Mặc định khi `VITE_API_URL` để trống, giao diện sẽ chạy nút **Hỏi AI** ở chế độ `Mock V2` và đọc dữ liệu mẫu trong `frontend/public/mock/`.

**Bước 1 — Cài thư viện và bật Frontend:**

```bash
cd frontend
npm ci
npm run dev
```

**Bước 2 — Mở trình duyệt:**

- Truy cập `http://localhost:5173`.
- Bấm nút **Hỏi AI** màu xanh ngọc ở góc trên bên phải thanh tiêu đề (nhãn hiển thị `Mock V2`).

---

### Cách B: Chạy đầy đủ AI Service + Backend + Frontend (Live Full-Stack Mode)

Cần mở **3 cửa sổ terminal** song song (AI cổng `8001`, Backend cổng `8000`, Frontend cổng `5173`).

#### Bước 1 — Chuẩn bị dữ liệu đối soát Backend (nếu chưa có `backend/.local/reconciliation.sqlite`)

```powershell
cd backend
python -m app.cli run
```

Kết quả mong đợi: đọc đủ `40 merchants`, `2.400` đơn hàng và ghi ra `backend/.local/reconciliation.sqlite`.

#### Bước 2 — Cài và bật AI Service (`:8001`) ở Terminal 1

**Windows (PowerShell):**

```powershell
cd ai
pip install -e .
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

**macOS / Linux:**

```bash
cd ai
pip install -e .
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

- Kiểm tra sức khỏe tại `http://127.0.0.1:8001/health` → trả về `{"status": "ok"}`.

#### Bước 3 — Bật Backend API + AI Bridge (`:8000`) ở Terminal 2

**Windows (PowerShell):**

```powershell
cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**macOS / Linux:**

```bash
cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- Kiểm tra sức khỏe tại `http://127.0.0.1:8000/health` → trả về `{"status": "ok"}`.

#### Bước 4 — Bật Frontend trỏ về Backend thật (`:5173`) ở Terminal 3

**Windows (PowerShell):**

```powershell
cd frontend
$env:VITE_API_URL = "http://127.0.0.1:8000/api"
npm run dev
```

**macOS / Linux:**

```bash
cd frontend
VITE_API_URL=http://127.0.0.1:8000/api npm run dev
```

Mở trình duyệt tại `http://localhost:5173`. Khi mở panel **Hỏi AI**, nhãn góc trên sẽ hiện **`Live V2`** (đã nối trực tiếp Backend → AI Service).

---

## 4. Kịch bản kiểm thử phần AI V2 & các tính năng mới (End-to-End)

Trước khi bắt đầu, nên mở tab ẩn danh (hoặc xóa `localStorage`) để kiểm tra đúng trạng thái Consent mặc định. Các Case 1–6 chạy được trên cả **Mock Mode** lẫn **Live Full-Stack Mode**; các Case 7–9 kiểm tra đầy đủ năng lực live của Backend Bridge & AI Service V2 ở **Cách B**.

---

### Case 1 — Mở nút Hỏi AI & kiểm tra cổng chặn Consent Gate (Fail-Closed)

**Mục tiêu:** Xác nhận nguyên tắc an toàn *fail-closed* trên Trợ lý Hỏi AI mới — chưa đồng ý thì không cho gửi câu hỏi hay chạy điều tra.

1. Mở `http://localhost:5173` và chọn cửa hàng **`MCH-018 — Organic Góc Bếp`**.
2. Bấm nút **Hỏi AI** ở thanh tiêu đề trên cùng.
3. Quan sát bảng **Hỏi AI DOSANA** trượt ra bên phải:
   - Hiện thanh cảnh báo màu hổ phách *"Cần bật đồng ý AI để trò chuyện."* kèm nút **Mở Đồng ý**.
   - Ô nhập câu hỏi và các nút gợi ý nhanh đều đang bị khóa.
4. Bấm nút **Mở Đồng ý** ngay trong thanh cảnh báo → ứng dụng tự chuyển sang **Hồ sơ & chứng từ**.
5. Bật công tắc **"Cho phép AI tóm tắt giải thích"**, sau đó bấm mở lại nút **Hỏi AI**.

**Kết quả đạt:** Thanh cảnh báo biến mất, ô chat và các gợi ý nhanh mở khóa ngay lập tức, đồng thời luôn hiển thị banner **"AI chỉ đề xuất — không tự thực thi"** ở chân bảng chat.

---

### Case 2 — Theo dõi ngữ cảnh sống (`page_context`) & tự động mở đơn (`open_order`)

**Mục tiêu:** Xác nhận Trợ lý AI biết người dùng đang ở cửa hàng/màn hình/đơn nào và tự thao tác chuyển màn hình theo câu hỏi.

1. Đổi cửa hàng sang **`MCH-011 — Denim Dust Studio`** (vào **Hồ sơ & chứng từ** bật đồng ý AI cho `MCH-011` nếu chưa bật).
2. Mở bảng **Hỏi AI**, giữ nguyên dấu tick **"Tự điều hướng / lọc trang khi AI gợi ý"**.
3. Chuyển lần lượt qua **Tổng quan** → **Đối soát giao dịch** → bấm mở một đơn bất kỳ, quan sát dòng **`Ngữ cảnh:`** dưới tiêu đề panel tự cập nhật (`MCH-011 · Tổng quan` → `MCH-011 · Danh sách đơn lệch` → `MCH-011 · Chi tiết đơn · ORD-xxxxx`).
4. Quay về màn **Tổng quan**, gõ vào khung chat:
   > `Giải thích giúp anh đơn ORD-00373 vì sao bị giữ thừa tiền?`
5. Bấm gửi và quan sát phản hồi cùng màn hình chính phía sau.

**Kết quả đạt:**
- Trợ lý trả thẻ câu trả lời có nhãn trạng thái (**Đã xác minh**), mã model, thời gian xử lý (`ms`) và danh sách mã chứng từ (`evidence_refs`).
- Màn hình chính **tự động nhảy sang Chi tiết đơn `ORD-00373`** kèm thông báo xác nhận xanh ở đầu trang (*"Trợ lý AI đã mở chi tiết đơn ORD-00373"*).

---

### Case 3 — Hỏi xuyên màn hình về thống kê hồ sơ & tự động áp bộ lọc (`navigate`, `apply_filter`)

**Mục tiêu:** Xác nhận người dùng đang xem chi tiết một đơn vẫn hỏi được số liệu của màn hình khác (`SC-2`) mà không phải tự bấm lọc tay, và hệ thống không bịa số `0` khi thiếu lịch sử sự kiện.

1. Đang đứng tại chi tiết đơn **`ORD-00373`** (`MCH-011`), gõ tiếp trong cùng cuộc chat:
   > `Từ 01/11 đến 30/11/2026 có bao nhiêu hồ sơ mới và đã giải quyết?`
2. Quan sát thẻ trả lời và hành động tự động trên giao diện.

**Kết quả đạt:**
- Nếu chưa có sự kiện vòng đời hồ sơ (`case_events`) trong kỳ, trợ lý báo trung thực trạng thái **Cần xem xét** (*chưa đủ lịch sử sự kiện, không khẳng định giá trị 0*). Nếu có lịch sử sự kiện, trả đúng 3 chỉ số `new_created`, `resolved`, `open_at_end` theo múi giờ `+07:00`.
- Màn hình tự động chuyển về **Đối soát giao dịch** (`SC-2`) và hiển thị các nút thao tác an toàn (**Mở Danh sách đơn lệch (SC-2)**, **Lọc kỳ 2026-11-01 → 2026-11-30**).

---

### Case 4 — Thao tác chuẩn bị bản nháp an toàn (`prefill_draft`) cho đơn thu trùng `ORD-00373`

**Mục tiêu:** Xác nhận AI giúp chuẩn bị sẵn bản nháp hoàn tiền đúng nghiệp vụ (tách bạch gross/net, duyệt 2 cấp) nhưng **dừng lại trước bước duyệt/gửi** (Advisory-only 99% / 1%).

1. Mở đơn **`ORD-00373`** (`MCH-011`), mở bảng **Hỏi AI** (hoặc bấm nút gợi ý nhanh **Điền sẵn nháp xử lý**).
2. Gõ:
   > `Điền sẵn bản nháp hoàn tiền cho đơn này giúp anh`
3. Kiểm tra khối **Bản nháp chuẩn bị sẵn (chờ bạn duyệt)** hiện ra trong câu trả lời:
   - Nêu rõ **Ưu tiên #1** hoàn/hủy giao dịch thu thừa cho khách.
   - Tách bạch **`931.000 ₫`** (số hoàn/void cho khách theo giao dịch gốc) với **`922.807 ₫`** (chênh lệch ròng cửa hàng giữ thừa sau phí VNPAY).
   - Nhắc yêu cầu **2 người duyệt độc lập**.
4. Bấm nút **Chép** → xác nhận đổi sang **Đã chép**.
5. Bấm nút thao tác **Điền sẵn bản nháp refund (chờ duyệt)** → quan sát thông báo ở đầu trang.

**Kết quả đạt:** Nội dung bản nháp đúng số tiền nguyên VND, cho phép sao chép nhanh, hệ thống nhắc người dùng tự kiểm tra và phê duyệt thủ công — **không tự hoàn tiền, không tự ghi sổ**.

---

### Case 5 — Điều tra lại System 2 Multi-Agent (`2/2`) & Shadow-Ledger Proof (`ORD-00223`)

**Mục tiêu:** Kiểm tra tính năng lõi của V2 Agent Harness — chạy song song 2 Agent điều tra độc lập (xuôi dòng & ngược dòng) trên SQLite read-only sandbox để phản biện phí thẻ của đơn mơ hồ `ORD-00223`.

1. Ở chế độ **Cách B (Live Full-Stack Mode)**, đổi cửa hàng sang **`MCH-028`** (vào **Hồ sơ & chứng từ** bật đồng ý AI cho `MCH-028`). *(Ở Mock Mode vẫn có thể gõ câu hỏi này để xem mẫu giao diện Shadow-Ledger.)*
2. Mở **Hỏi AI** và gõ:
   > `Vì sao phí thẻ đơn ORD-00223 cao như vậy? Kiểm tra lại giúp anh xem có chắc đã chọn đúng tuyến thẻ không?`
3. Quan sát thẻ trả lời trả về:
   - Nhãn trạng thái: **Cần xem xét** (`needs_review`).
   - Khối **System 2 Multi-Agent (`2/2`)** kèm mã snapshot (`snap-mch-028-...`).
   - Khối **Shadow-Ledger Proof** có nhãn **`Verifier OK`** hiển thị đối chiếu:
     - Quan sát: **`25.034 ₫`** | Tái tính: **`7.865 ₫`** | Lệch: **`17.169 ₫`**.
     - Ghi chú đối chiếu đủ 2 hợp đồng hiệu lực: `CTR-0324 (CARD_DOM, 176 bps): 5.034 ₫` và `CTR-0325 (CARD_INT, 275 bps): 7.865 ₫`.
   - Khối cảnh báo **Thiếu chứng từ:** *Chứng từ xác nhận tuyến thẻ thực tế (nội địa vs quốc tế) từ cổng thanh toán*.
4. Bấm nút **Đánh dấu chứng từ điều tra** → kiểm tra banner liệt kê đúng các mã chứng từ (`PAY-000219`, `CTR-0324`, `CTR-0325`, `STL-00166-002`).

**Kết quả đạt:** 2 Agent độc lập đồng thuận `2/2`, Verifier xác nhận bằng chứng tái tính bằng số nguyên VND, không bịa kết luận tuyến thẻ khi thiếu chứng từ gốc và không tự ghi đè số chính thức của Backend.

---

### Case 6 — Đổi cửa hàng giữa cuộc hội thoại (Cô lập phạm vi merchant)

**Mục tiêu:** Xác nhận khi người dùng đổi cửa hàng trong lúc panel **Hỏi AI** đang mở, ngữ cảnh hội thoại được làm mới sạch để tránh trộn dữ liệu giữa 2 shop.

1. Tiếp nối cuộc chat ở Case 5 (`MCH-028`), đổi cửa hàng trên thanh tiêu đề sang **`MCH-018 — Organic Góc Bếp`**.
2. Xác nhận dòng `Ngữ cảnh:` trong panel đổi ngay sang `MCH-018`.
3. Gõ câu hỏi:
   > `Tháng này cửa hàng còn bao nhiêu tiền sai lệch mở và đang về?`

**Kết quả đạt:** Câu trả lời mở đầu bằng ghi chú *(Đã làm mới ngữ cảnh hội thoại khi chuyển từ MCH-028 sang MCH-018)* và chỉ trả số liệu của `MCH-018`, không chứa bất kỳ mã đơn nào của `MCH-028`.

---

### Case 7 — Giải thích & Soạn nháp V1 qua Backend Live (`ORD-00047` & `ORD-02186`) *(Cách B)*

**Mục tiêu:** Xác nhận thẻ **AI giải thích & soạn nháp** có sẵn ở màn Chi tiết đơn đã nối live qua Backend Bridge, giữ đúng Nhánh 0 (0-LLM) và khóa cứng `409` cho `IN_TRANSIT`.

1. Ở cửa hàng **`MCH-018`**, mở chi tiết đơn **`ORD-00047`** → kéo xuống thẻ **AI giải thích & soạn nháp**.
2. Bấm **Giải thích đơn này** và **Nháp khiếu nại sàn/ĐVVC**.
   - Mở F12 DevTools → tab **Network**, xác nhận gọi thật `POST /api/orders/ORD-00047/explain` và `POST /api/orders/ORD-00047/draft` (HTTP `200`).
   - Nội dung khớp **`418.460 ₫`**, không xuất hiện thông tin cá nhân khách hàng.
3. Mở đơn **`ORD-02186`** (`IN_TRANSIT`):
   - Bấm **Giải thích đơn này** → trả ngay trong `< 50ms` (0 lượt gọi LLM), khẳng định tiền đang về trong hạn và không khiếu nại.
   - Toàn bộ 3 nút soạn nháp đều bị khóa (nếu gọi API trực tiếp sẽ trả `409 Conflict`).

**Kết quả đạt:** Luồng V1 hoạt động live qua Backend Bridge, Nhánh 0 trả tức thì và khóa `IN_TRANSIT` tuyệt đối.

---

### Case 8 — Tư vấn kênh VPBank theo **7 tiêu chí BRD v1.1** (R4) & Dòng tiền góc nhìn RM *(Cách B)*

**Mục tiêu:** Xác nhận đã đồng bộ đủ 7 tiêu chí chấm kênh BRD v1.1, quy tắc R4 không chứa `"0%"`, và yêu cầu đồng ý kép cho góc nhìn ngân hàng (`bank`).

1. Trong panel **Hỏi AI** của **`MCH-011`**, gõ:
   > `Đề xuất kênh thu và biểu phí VPBank 01/08/2026 cho cửa hàng này`
   - Xác nhận trả lời nêu rõ đánh giá theo **7 tiêu chí BRD v1.1**, biểu phí hiệu lực `01/08/2026` (chưa VAT), `SHOPEE`/`TIKTOK` chỉ hỗ trợ gói bằng chứng, **không** xuất hiện chuỗi `"0%"`, và có nút chuyển sang **Báo cáo & phân tích (`SC-5`)**.
2. Kiểm tra nhanh API tư vấn 7 tiêu chí và đồng ý kép góc nhìn `bank` bằng PowerShell:

```powershell
# 1. Test /api/merchants/MCH-011/cashflow-summary góc nhìn bank KHI THIẾU vpbank_sharing -> PHẢI trả 403
$cf = @{
  perspective = "bank"; as_of_date = "2026-12-02"; overall_level = "action"
  consent_ai_granted = $true; consent_vpbank_granted = $false
  metrics = @{
    cs1_matched_vnd = 85000000; cs2_on_time_rate = 0.88; cs3a_overpaid_rate = 0.015
    cs3b_other_open_rate = 0.04; cs4_top_channel_code = "SHOPEE"
    cs4_top_channel_share = 0.55; cs4_cod_share = 0.2; cs5_in_transit_vnd = 12000000
  }
}
try {
  Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/merchants/MCH-011/cashflow-summary `
    -ContentType "application/json" -Body ($cf | ConvertTo-Json -Depth 5)
} catch {
  "HTTP Status (mong doi 403): " + $_.Exception.Response.StatusCode.value__
}

# 2. Bật đủ consent_vpbank_granted = $true -> 200 OK kèm cảnh báo Ưu tiên #1 cho CS3a > 0
$cf.consent_vpbank_granted = $true
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/merchants/MCH-011/cashflow-summary `
  -ContentType "application/json" -Body ($cf | ConvertTo-Json -Depth 5) | ConvertTo-Json -Depth 5
```

**Kết quả đạt:** Thiếu `vpbank_sharing` bị chặn **`403`**; bật đủ trả **`200`** có `priority_alert` cảnh báo thu thừa `CS3a` và dòng `data_limitations` khẳng định không chấm điểm tín dụng hay đề xuất hạn mức vay.

---

### Case 9 — Kiểm tra nhanh bảo mật & streaming tầng API *(chỉ thực hiện khi chạy Cách B)*

Khi cả AI Service (`:8001`) và Backend (`:8000`) đang chạy:

1. **Auth `401`-trước-`422` trên AI Service (`:8001`):**
   ```powershell
   try {
     Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/v1/explain -ContentType "application/json" -Body '{"sai":"schema"}'
   } catch {
     "HTTP Status (mong doi 401): " + $_.Exception.Response.StatusCode.value__
   }
   ```
   *Kỳ vọng:* Trả **`401`** (chặn trước khi Pydantic kiểm `422`), trong khi `GET http://127.0.0.1:8001/health` vẫn trả `200`.

2. **Chặn tra cứu chéo cửa hàng trên báo cáo điều tra (`404`):**
   ```powershell
   $inv = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/assistant/query -ContentType "application/json" -Body '{
     "thread_id":"sec-check","question":"Kiểm tra lại đơn ORD-00223","consent_ai_granted":true,"explicit_reinvestigate":true,
     "page_context":{"screen_id":"SC-3","merchant_id":"MCH-028","order_id":"ORD-00223"}
   }'
   # Đúng shop MCH-028 -> 200 OK
   Invoke-RestMethod "http://127.0.0.1:8000/api/assistant/investigations/$($inv.investigation_id)?merchant_id=MCH-028" | ConvertTo-Json -Depth 3
   # Sai shop MCH-011 -> PHẢI bị chặn 404
   try {
     Invoke-RestMethod "http://127.0.0.1:8000/api/assistant/investigations/$($inv.investigation_id)?merchant_id=MCH-011"
   } catch {
     "Cross-merchant status (mong doi 404): " + $_.Exception.Response.StatusCode.value__
   }
   ```

3. **Kiểm tra stream tiến độ NDJSON (`/v1/assistant/query/stream`):**
   Thay `<AI_INTERNAL_KEY>` bằng giá trị trong `.env` gốc:
   ```powershell
   Invoke-WebRequest -Method Post -Uri http://127.0.0.1:8001/v1/assistant/query/stream `
     -Headers @{"X-Internal-API-Key"="<AI_INTERNAL_KEY>"} -ContentType "application/json" `
     -Body '{"thread_id":"stream-1","question":"Kiểm tra lại ORD-00223","consent_ai_granted":true,"explicit_reinvestigate":true,"page_context":{"screen_id":"SC-3","merchant_id":"MCH-028","order_id":"ORD-00223"}}' | Select-Object -ExpandProperty Content
   ```
   *Kỳ vọng:* Nhận nhiều dòng JSON `{"type":"progress", ...}` (từng bước Agent) kết thúc bằng 1 dòng `{"type":"final", ...}`.

---

## 5. Chạy bộ kiểm thử tự động (AI, Backend, Frontend)

Chạy toàn bộ 3 lệnh kiểm chứng bắt buộc trước khi demo hoặc nộp bài:

### AI Service (trong `ai/`)

```bash
python -m unittest discover -s tests -v
```

- Tổng cộng **29 tests**: kiểm tra AST ranh giới 4 tầng, `AiConfig`, Auth `401`-trước-`422`, PII 2 lớp, Consent đa mục đích, RAG 2 ngăn & R4 `0%`, 7 tiêu chí BRD v1.1, SQLite read-only sandbox, Multi-Agent `2/2` trên `ORD-00223`, `prefill_draft` trên `ORD-00373`, thống kê vòng đời `+07:00` và NDJSON streaming.

### Backend (trong `backend/`)

```bash
python -m unittest discover -s tests -v
```

- Tổng cộng **151 tests** (gồm toàn bộ engine B1, AST ranh giới 4 tầng và `test_ai_bridge.py` kiểm tra che PII, ép Consent DB `REVOKED` và dịch lỗi `403`/`409`/`504`).

### Frontend (trong `frontend/`)

```bash
npm test       # Chạy 48 unit tests (AST 4 tầng, assistantActions, HttpAssistantService, Consent, KPI...)
npm run lint   # Kiểm tra lint bằng oxlint (0 lỗi)
npm run build  # Kiểm tra TypeScript (tsc -b) và đóng gói production vào frontend/dist/
```

---

## 6. Xử lý sự cố thường gặp

| Tình huống | Nguyên nhân & Cách xử lý |
|---|---|
| Panel **Hỏi AI** hiện `Mock V2` thay vì `Live V2` | Biến `VITE_API_URL` chưa được truyền khi chạy `npm run dev`. Đặt `$env:VITE_API_URL = "http://127.0.0.1:8000/api"` rồi khởi động lại Frontend. |
| Backend trả `503` *"Không thể kết nối tới dịch vụ AI nội bộ"* | AI Service ở cổng `8001` chưa chạy hoặc `AI_URL` trong `.env` khác cổng. Kiểm tra `http://127.0.0.1:8001/health`. |
| AI Service trả `401` khi Backend gọi sang | `AI_INTERNAL_KEY` trong `.env` gốc đang để trống hoặc 2 dịch vụ chưa restart sau khi sửa `.env`. Đặt cùng 1 giá trị ở `.env` gốc và khởi động lại cả `:8001` và `:8000`. |
| `/v1/explain` trả `"model": "deterministic-fallback"` khi dùng Gemini | Model `AI_FAST_MODEL` mặc định (`gemini-2.5-flash-lite`) có thể bị `404` trên khóa API hiện tại. Thêm `AI_FAST_MODEL=gemini-2.5-flash` và `AI_SLOW_MODEL=gemini-2.5-flash` vào `.env` gốc rồi khởi động lại AI Service. |
| Bật nút **Hỏi AI** nhưng ô chat vẫn bị khóa | Chưa bật đồng ý AI cho cửa hàng đang chọn (mỗi cửa hàng có trạng thái Consent riêng). Bấm nút **Mở Đồng ý** để bật công tắc trong **Hồ sơ & chứng từ**. |
| Không thấy `MCH-028` hoặc `ORD-00223` trong danh sách | Đang chạy ở **Mock Mode** (chỉ có 2 shop `MCH-018`, `MCH-011`). Chuyển sang **Cách B (Live Full-Stack Mode)** để có đủ 40 shop và 2.400 đơn hàng. |
