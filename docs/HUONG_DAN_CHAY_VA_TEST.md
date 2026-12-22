# Hướng dẫn chạy dự án và kiểm thử Happy Case — DOSANA

Tài liệu này hướng dẫn cài đặt, khởi chạy ứng dụng **DOSANA (AI Merchant Revenue Assurance Agent)** ở cả hai chế độ (**Mock Mode** và **Live API Mode**), kèm kịch bản kiểm thử luồng **Happy Case** đầu-cuối để kiểm tra toàn bộ nghiệp vụ của dự án.

---

## 1. Tổng quan 2 chế độ chạy

| Chế độ | Khi nào dùng | Yêu cầu | Phạm vi dữ liệu |
|---|---|---|---|
| **Cách A: Mock Mode** *(nhanh nhất)* | Muốn mở giao diện test/demo ngay mà chưa có bộ dữ liệu SQLite gốc | Chỉ cần **Node.js 20+** | 2 cửa hàng mẫu (`MCH-018`, `MCH-011`) và 3 đơn demo (`ORD-00047`, `ORD-00373`, `ORD-02186`) |
| **Cách B: Live API Mode** *(đầy đủ)* | Muốn chạy trọn vẹn động cơ đối soát Backend + giao diện Frontend | **Node.js 20+**, **Python 3.11+**, bộ dữ liệu nguồn tại `backend/data/` | Toàn bộ **40 cửa hàng / 2.400 đơn hàng** và 4 đơn demo (`ORD-00047`, `ORD-00373`, `ORD-02186`, `ORD-01646`) |

---

## 2. Yêu cầu môi trường

Kiểm tra máy đã cài sẵn:

- **Node.js** `>= 20` và `npm` (`node -v`, `npm -v`)
- **Python** `>= 3.11` (`python --version`) — *chỉ bắt buộc khi chạy Cách B (Live API Mode) hoặc chạy test Backend*

---

## 3. Hướng dẫn chạy dự án

### Cách A: Chạy nhanh bằng Mock Mode (chỉ cần Frontend)

Mặc định khi biến môi trường `VITE_API_URL` để trống, giao diện sẽ tự đọc dữ liệu mẫu trong `frontend/public/mock/`.

**Bước 1 — Cài thư viện Frontend:**

```bash
cd frontend
npm ci
```

*(Nếu `npm ci` báo lỗi lockfile do phiên bản npm, có thể dùng `npm install`.)*

**Bước 2 — Khởi chạy giao diện:**

```bash
npm run dev
```

**Bước 3 — Mở trình duyệt:**

- Truy cập địa chỉ Vite in ra (mặc định: `http://localhost:5173`).
- *(Tùy chọn)* Xem màn hình giới thiệu hero demo tại: `http://localhost:5173/?demo=hero`.

---

### Cách B: Chạy đầy đủ Backend + Frontend (Live API Mode)

#### Bước 1 — Chuẩn bị bộ dữ liệu nguồn (bắt buộc cho Backend)

Dataset thô nằm ngoài Git. Đặt dữ liệu đúng cấu trúc sau trong thư mục `backend/data/`:

```text
backend/data/
├── data/revenue_assurance.sqlite      # SQLite nguồn (engine chỉ mở read-only)
├── reference/*.csv
└── practice_set/practice_t2_payouts.csv
```

*(Nếu đặt dataset ở thư mục khác, thiết lập biến môi trường `B1_DATASET_DIR` trỏ tới thư mục đó.)*

#### Bước 2 — Cài đặt môi trường Backend

**Windows (PowerShell):**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

**macOS / Linux:**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

#### Bước 3 — Chạy pipeline đối soát để sinh cơ sở dữ liệu kết quả

```bash
python -m app.cli run
```

Kết quả mong đợi:
- Đọc đủ 18 bảng, 40 merchants, 2.400 đơn hàng.
- Ghi kết quả đối soát ra `backend/.local/reconciliation.sqlite`.
- In thống kê phân bố 22 nguyên nhân gốc, tổng exposure và 4 đơn demo (`ORD-00047`, `ORD-00373`, `ORD-02186`, `ORD-01646`).

*(Có thể kiểm tra riêng các bước phụ bằng `python -m app.cli check-dataset`, `python -m app.cli practice`, hoặc `python -m app.cli demo`.)*

#### Bước 4 — Bật Backend API

```bash
python -m app.cli serve
```

- API chạy tại `http://127.0.0.1:8000` (đổi cổng bằng `--port 9000` nếu cần).
- Kiểm tra nhanh sức khỏe server tại `http://127.0.0.1:8000/health` → trả về `{"status": "ok", ...}`.

#### Bước 5 — Bật Frontend trỏ về Backend thật

Mở một cửa sổ terminal mới tại thư mục `frontend/`:

**Windows (PowerShell):**

```powershell
cd frontend
npm ci
$env:VITE_API_URL = "http://127.0.0.1:8000/api"
npm run dev
```

**macOS / Linux:**

```bash
cd frontend
npm ci
VITE_API_URL=http://127.0.0.1:8000/api npm run dev
```

Mở trình duyệt tại `http://localhost:5173`. Lúc này giao diện sẽ lấy toàn bộ 40 cửa hàng và 2.400 đơn hàng từ Backend thật (không còn thông báo đang dùng dữ liệu mock).

---

### Cách C: Chạy Frontend đóng gói bằng Docker (tùy chọn)

Tại thư mục gốc dự án:

```bash
docker compose up --build
```

Truy cập giao diện tại `http://localhost:8080`.

---

## 4. Kịch bản kiểm thử luồng Happy Case (End-to-End)

Kịch bản dưới đây chạy được trên **cả Mock Mode lẫn Live API Mode**. Trước khi bắt đầu, nên mở tab ẩn danh hoặc xóa `localStorage` của trang để kiểm tra đúng trạng thái quyền đồng ý (Consent) mặc định ban đầu.

---

### Case 1 — Tổng quan & chuyển đổi cửa hàng

**Mục tiêu:** Xác nhận màn hình Tổng quan tải đủ số liệu, biểu đồ và xếp đúng thứ tự ưu tiên đơn mở.

1. Mở ứng dụng tại `http://localhost:5173`.
2. Ở bộ chọn cửa hàng (Merchant Switcher), chọn **`MCH-018 — Organic Góc Bếp`**.
3. Quan sát màn hình **Tổng quan**:
   - Các thẻ KPI hiển thị tổng doanh thu, tiền đã về, chênh lệch mở rõ ràng, không hiện `NaN` hay lỗi màn hình.
   - Biểu đồ tình trạng đối soát (donut) và doanh thu theo kênh hiển thị đầy đủ.
   - Chuyển đổi khung thời gian ở biểu đồ dòng tiền theo tuần giữa **`8 tuần` / `12 tuần` / `Tất cả`** → biểu đồ cập nhật mượt.
4. Bấm vào biểu tượng **Chuông thông báo** ở thanh trên cùng → hiển thị danh sách đơn mở cần chú ý; bấm vào một đơn có thể mở thẳng trang chi tiết.

**Kết quả đạt:** Giao diện hiển thị sạch, các chỉ số khớp nhau, chuyển đổi cửa hàng và khung thời gian không phát sinh lỗi.

---

### Case 2 — Xử lý đơn COD quá hạn (`ORD-00047`, duyệt 1 cấp)

**Mục tiêu:** Kiểm tra luồng đối soát khoản thiếu tiền từ hãng vận chuyển (Ưu tiên 2), xem đường đi của tiền, gợi ý VPBank và lập đề xuất duyệt 1 cấp.

1. Đảm bảo đang chọn cửa hàng **`MCH-018 — Organic Góc Bếp`**.
2. Vào mục **Đối soát giao dịch** (hoặc **Yêu cầu xử lý**), tìm và mở đơn **`ORD-00047`**.
3. Kiểm tra thông tin chi tiết đơn:
   - Nguyên nhân gốc: **COD chưa nộp** (`COD_NOT_REMITTED`).
   - Khách phải trả `436.000 ₫`, phí xử lý `17.540 ₫`, tiền thực nhận kỳ vọng `418.460 ₫`.
   - Chênh lệch mở: **`+418.460 ₫`** (hãng JNT đã thu hộ nhưng quá hạn `2026-09-14` chưa chuyển tiền về).
   - Timeline **"Đường đi của tiền"** hiển thị đủ 4 mốc chứng từ (`OMS` → `Payment` → `COD` → `GL`), có đánh dấu các điểm lệch.
4. Kéo xuống khối **Gợi ý giải pháp VPBank** → hiển thị khuyến nghị kênh thanh toán phù hợp cho ngữ cảnh đơn.
5. Ở khối **Đề xuất & Phê duyệt (Maker-Checker)**:
   - Xác nhận hệ thống yêu cầu **1 cấp duyệt** (vì giá trị dưới 1.000.000 ₫ và không làm thay đổi sổ sách).
   - Chọn phương án xử lý, nhập ghi chú của người lập và gửi đề xuất → trạng thái cập nhật sang bước duyệt thành công (nhắc rõ hệ thống chỉ đề xuất, không tự đòi tiền/ghi sổ).

**Kết quả đạt:** Đủ bằng chứng 4 lớp, đúng số tiền lệch `+418.460 ₫`, quy trình duyệt 1 cấp hoạt động trơn tru.

---

### Case 3 — Kiểm tra đơn còn trong thời hạn thanh toán (`ORD-02186`)

**Mục tiêu:** Xác nhận hệ thống phân biệt được "tiền đang trên đường về" với "thất thoát", giúp kế toán không gửi khiếu nại nhầm.

1. Ở cửa hàng **`MCH-018 — Organic Góc Bếp`**, mở đơn **`ORD-02186`**.
2. Kiểm tra chi tiết:
   - Nguyên nhân: **Đang trên đường về / còn trong hạn** (`IN_TRANSIT`).
   - Chênh lệch mở: **`0 ₫`** (vận đơn GHTK hạn nộp `2026-12-02`, ân hạn đến `2026-12-03`).
   - Timeline chứng từ cho thấy công nợ còn trong hạn, **không** đánh dấu sai lệch và **không** đòi hỏi quy trình phê duyệt xử lý ngoại lệ.

**Kết quả đạt:** Đơn không bị báo nhầm là thất thoát, không tạo yêu cầu khiếu nại sớm.

---

### Case 4 — Xử lý đơn thu trùng 2 lần (`ORD-00373`, Ưu tiên số 1 & duyệt 2 cấp)

**Mục tiêu:** Xác nhận tiền thu thừa của khách luôn được ưu tiên số 1 và bắt buộc quy trình 2 cấp phê duyệt Maker-Checker.

1. Đổi cửa hàng sang **`MCH-011 — Denim Dust Studio`**.
2. Vào **Tổng quan** hoặc **Đối soát giao dịch**, xác nhận đơn **`ORD-00373`** nằm ở nhóm ưu tiên cao nhất (thu thừa của khách).
3. Mở chi tiết đơn **`ORD-00373`**:
   - Nguyên nhân gốc: **Thu tiền trùng** (`DUPLICATE_CAPTURE`).
   - Chênh lệch mở: **`-922.807 ₫`** (VNPAY thu trùng 2 lần `931.000 ₫`, đã chi trả `1.845.614 ₫` vào tài khoản ngân hàng, cần hoàn lại cho khách).
   - Timeline **"Đường đi của tiền"** hiển thị đủ 6 mốc chứng từ, chỉ rõ 2 mã giao dịch `TXN-000362` và `TXN-000363`.
4. Ở khối **Đề xuất & Phê duyệt (Maker-Checker)**:
   - Xác nhận hệ thống tự động yêu cầu **2 cấp phê duyệt** (do có tác động sổ sách `changes_books = true`).
   - Thực hiện lập đề xuất và đi qua đủ bước duyệt theo hướng dẫn trên form.

**Kết quả đạt:** Đơn thu thừa được đẩy lên ưu tiên số 1, đủ bằng chứng 2 lần thu tiền và ép đúng quy trình duyệt 2 cấp.

---

### Case 5 — Kiểm soát quyền đồng ý (Consent Gate) & Trợ lý AI

**Mục tiêu:** Xác nhận nguyên tắc an toàn *fail-closed* — Trợ lý AI chỉ chạy sau khi người dùng chủ động cấp quyền.

1. Mở lại đơn **`ORD-00047`** (`MCH-018`) hoặc **`ORD-00373`** (`MCH-011`).
2. Quan sát khối **Trợ lý AI**:
   - Khi chưa bật đồng ý cho AI → khối AI hiển thị thông báo đang bị khóa, **không** sinh nội dung giải thích hay bản nháp.
3. Vào mục **Hồ sơ & chứng từ** trên thanh menu trái.
4. Bật công tắc đồng ý cho mục đích: **"Cho AI đọc số liệu đã đối soát để giải thích"**.
   - Xác nhận trạng thái chuyển sang đã bật và xuất hiện dòng ghi nhận trong lịch sử kiểm toán phiên làm việc.
5. Quay lại đơn **`ORD-00047`** (hoặc **`ORD-00373`**) → khối **Trợ lý AI** đã mở khóa:
   - Hiển thị phần giải thích nguyên nhân chênh lệch khớp với số liệu của đơn.
   - Bấm xem/sao chép bản nháp thư khiếu nại / thông báo hoàn tiền / gợi ý bút toán.

**Kết quả đạt:** Chưa đồng ý thì AI bị chặn tuyệt đối; bật đồng ý thì AI hoạt động ngay và có vết ghi nhận ở Hồ sơ & chứng từ.

---

### Case 6 — Đánh giá sức khỏe dòng tiền & Chia sẻ báo cáo cho VPBank

**Mục tiêu:** Kiểm tra chấm điểm dòng tiền, cảnh báo ưu tiên hoàn tiền và cổng chặn chia sẻ dữ liệu sang VPBank.

1. Vào mục **Dòng tiền** (thử với cả `MCH-018` và `MCH-011`):
   - Xác nhận màn hình hiển thị kết luận sức khỏe dòng tiền (`Ổn định` / `Cần theo dõi` / `Cần xử lý`) cùng 5 chỉ số cấu thành.
   - Với `MCH-011` (có đơn thu thừa `ORD-00373`), xác nhận xuất hiện cảnh báo ưu tiên số 1 yêu cầu hoàn tiền thu thừa cho khách.
2. Quan sát khối **Chia sẻ tóm tắt dòng tiền cho VPBank**:
   - Khi chưa bật quyền đồng ý chia sẻ VPBank → nút gửi sang VPBank bị khóa.
3. Vào mục **Hồ sơ & chứng từ** → bật công tắc: **"Chia sẻ tóm tắt dòng tiền cho VPBank để cân nhắc hạn mức/ngân sách"**.
4. Quay lại mục **Dòng tiền**:
   - Xem trước nội dung tóm tắt sẽ chia sẻ (chỉ gồm số liệu tổng hợp, không có thông tin cá nhân khách mua hàng).
   - Bấm gửi mô phỏng → hiển thị xác nhận đã gửi thành công.

**Kết quả đạt:** Điểm sức khỏe dòng tiền rõ ràng, cảnh báo thu thừa hoạt động đúng, và chia sẻ VPBank tuân thủ chặt Consent Gate.

---

### Case 7 — Yêu cầu xử lý, Báo cáo kỳ & Kiểm tra file CSV nạp dữ liệu

**Mục tiêu:** Kiểm tra 3 màn hình vận hành còn lại của kế toán/chủ shop.

1. **Yêu cầu xử lý:**
   - Vào mục **Yêu cầu xử lý** → bấm các thẻ lọc theo nguyên nhân → danh sách lọc chính xác và bấm mở được chi tiết đơn.
2. **Báo cáo & phân tích:**
   - Vào mục **Báo cáo & phân tích** → kiểm tra báo cáo đối soát kỳ (gom nhóm theo nguyên nhân gốc, ưu tiên khoản thu thừa lên trước), bảng KPI theo kênh, biểu đồ tuổi nợ quá hạn (`Ageing`) và bảng các khoản không phải doanh thu (tiền chủ tự nạp, lãi tiền gửi...).
   - Nếu đã bật Consent AI ở Case 5, xác nhận hiện tóm tắt 3 ý chính; thử nút **In báo cáo** để kiểm tra bố cục in.
3. **Nạp dữ liệu (CSV Checker):**
   - Tạo nhanh một file mẫu tên `orders_test.csv` với nội dung sau:
     ```csv
     order_id,order_date,channel_code,gmv_vnd
     ORD-90001,2026-12-01,WEB,500000
     ORD-90002,2026-12-01,SHOPEE,750000
     ```
   - Vào mục **Nạp dữ liệu**, chọn loại dữ liệu **"Đơn hàng OMS"**, kéo thả hoặc chọn file `orders_test.csv`.
   - Xác nhận hệ thống báo **file hợp lệ**, hiển thị đúng số cột (4), số dòng dữ liệu (2), xem trước bảng sạch và lưu tên file vào danh sách đã kiểm tra trong phiên. *(Lưu ý: nút gửi lên server hiện đang khóa có chủ đích chờ API upload ở giai đoạn B2.)*

**Kết quả đạt:** Cả 3 màn hình hoạt động đúng nghiệp vụ, không lỗi giao diện.

---

### Case 8 — Kiểm tra nhanh Live API Backend *(chỉ thực hiện khi chạy Cách B)*

Khi Backend đang chạy tại `http://127.0.0.1:8000`:

1. **Endpoint công khai (mở trực tiếp trên trình duyệt không cần đăng nhập):**
   - `http://127.0.0.1:8000/health` → trả về trạng thái `ok`.
2. **Ba endpoint `/api/*` yêu cầu đăng nhập (`X-Session-Token`):**
   - Nếu gọi trực tiếp mà không gửi header `X-Session-Token`, API trả về HTTP **401**.
   - Đăng nhập bằng `POST /api/auth/demo` để lấy `session_token`, sau đó gửi kèm header `X-Session-Token` (ví dụ ngắn trên PowerShell bằng `Invoke-RestMethod`):
     ```powershell
     $token = (Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/auth/demo" -ContentType "application/json" -Body '{"profile":"merchant_owner"}').session_token
     $headers = @{ "X-Session-Token" = $token }
     Invoke-RestMethod "http://127.0.0.1:8000/api/merchants" -Headers $headers
     Invoke-RestMethod "http://127.0.0.1:8000/api/merchants/MCH-018/dashboard" -Headers $headers
     Invoke-RestMethod "http://127.0.0.1:8000/api/orders/ORD-00047" -Headers $headers
     ```
   - Xác nhận kết quả:
     - `http://127.0.0.1:8000/api/merchants` → trả về đủ **40** cửa hàng.
     - `http://127.0.0.1:8000/api/merchants/MCH-018/dashboard` → trả về KPI kênh, ageing và non-revenue của `MCH-018`.
     - `http://127.0.0.1:8000/api/orders/ORD-00047` → trả về chi tiết đơn khớp số liệu Case 2, **không** chứa SĐT/tên cá nhân/số tài khoản khách mua hàng.
3. Chạy lại lệnh `python -m app.cli run` lần thứ 2 → xác nhận tổng số bản ghi (`2400 results`) và tổng exposure **không bị nhân đôi** (idempotent).

---

## 5. Chạy bộ kiểm thử tự động (Unit Tests, Lint, Build)

Để kiểm tra nhanh chất lượng mã nguồn trước khi demo hoặc nộp bài:

### Frontend (trong `frontend/`)

```bash
npm test       # Chạy 37 unit tests (tính KPI, dòng tiền, Consent Gate, duyệt, CSV check, API client)
npm run lint   # Kiểm tra lint bằng oxlint (0 lỗi)
npm run build  # Kiểm tra TypeScript và đóng gói production vào frontend/dist/
```

### Backend (trong `backend/`)

```bash
python -m unittest discover -s tests -v
```

- Tổng cộng có **85 tests**.
- Nếu máy **có** bộ dữ liệu tại `backend/data/`: toàn bộ 85 tests chạy và pass.
- Nếu máy **chưa có** `backend/data/`: 76 unit tests chạy và pass, 9 integration tests phụ thuộc dataset thật sẽ tự động đánh dấu `skipped` (0 fail, 0 error).

---

## 6. Xử lý sự cố thường gặp

| Tình huống | Nguyên nhân & Cách xử lý |
|---|---|
| Backend báo không tìm thấy dataset khi chạy `python -m app.cli run` | Chưa đặt file SQLite nguồn vào `backend/data/data/revenue_assurance.sqlite` hoặc chưa đặt biến môi trường `B1_DATASET_DIR`. |
| Frontend báo không kết nối được API khi chạy Live Mode | Kiểm tra Backend đã chạy `python -m app.cli run` rồi mới `python -m app.cli serve` ở cổng `8000`, và `VITE_API_URL` có đúng đuôi `/api` (`http://127.0.0.1:8000/api`) chưa. |
| Muốn quay lại Mock Mode nhưng Frontend vẫn gọi API cũ | Xóa biến môi trường `VITE_API_URL` (hoặc mở terminal mới không set biến này) rồi chạy lại `npm run dev`. |
| Mở trang thấy Consent đã bật sẵn từ lần test trước | Trạng thái đồng ý cục bộ lưu trong `localStorage` của trình duyệt; xóa Site Data hoặc mở tab ẩn danh để test lại từ trạng thái mặc định. |
| Lỗi `ZoneInfoNotFoundError` trên Windows khi chạy Backend | Cài đủ dependencies qua `pip install -e ".[dev]"` (đã gồm gói `tzdata`). |
