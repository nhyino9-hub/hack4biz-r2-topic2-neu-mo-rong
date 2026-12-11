# PHƯƠNG PHÁP LUẬN RA QUYẾT ĐỊNH & ĐỀ XUẤT CHIẾN LƯỢC CUỐI CÙNG (KIỂM CHỨNG HỘI TỤ ĐA PHƯƠNG PHÁP)
## Đề tài 2: AI Merchant Revenue Assurance Agent (VPBank × BUV — Hack4Biz 2026 Vòng 2)

> **Vai trò tài liệu:** Bản tổng hợp phương pháp luận ra quyết định, kiểm định độ nhạy, đề xuất chiến lược cuối cùng và phương án dự phòng của đội **NEU mở rộng**.  
> **Bộ hồ sơ nền đi kèm (đồng bộ trên GitHub):**  
> - **File 1 (Dữ liệu gốc nguyên văn 100%):** [`01_raw_market_and_vpbank_research.md`](./01_raw_market_and_vpbank_research.md)  
> - **File 2 (Các phương án mở & Khung pháp lý/Mục 6.3–6.4):** [`02_strategic_options_for_debate.md`](./02_strategic_options_for_debate.md)  
> - **File 3 (Bản nháp toán học ROI Phụ lục B):** [`03_draft_roi_model_appendix_b.md`](./03_draft_roi_model_appendix_b.md)

---

## 1. Mục đích & Kỷ luật Bằng chứng (`0%` Dataset Giả lập)

Thay vì chọn phân khúc theo cảm tính hoặc chỉ dựa vào một bảng điểm có thể bị chất vấn *"con số trọng số lấy ở đâu"*, tài liệu này áp dụng nguyên tắc **Kiểm chứng Hội tụ Đa phương pháp (*Multi-Method Triangulation*)**:

1. **Tuyệt đối `0%` số liệu từ dataset giả lập của BTC:** Toàn bộ 3 phương pháp kiểm chứng, bảng tính, lập luận ngành hàng/kênh, mô hình kinh doanh và điều kiện chốt dưới đây chỉ dùng **100% dữ liệu thị trường Việt Nam thật, BCTC/sản phẩm VPBank, đối thủ và khung pháp lý 2026** trích từ File 1, cùng ngưỡng hòa vốn/stress-test từ File 3.
2. **Minh bạch 100% mọi giả định (`[Giả định minh họa]`):** Mọi trọng số (`20% × 5`, `30/25/20/15/10`) và điểm số (`1–5`) đều gắn nhãn rõ là giả định đánh giá, đồng thời chỉ ra chính xác **ngưỡng giả định bao nhiêu thì kết luận bị lật** (*Sensitivity / Flip Threshold*).
3. **Giữ nguyên các chuẩn mực tuân thủ Mục 6.3 & Pháp lý 2026:**
   - Biểu phí `% MDR` & `SLA T+n` của VPBank sau mốc `01/08/2026` luôn ghi nguyên văn **"Không công bố công khai (cần liên hệ thỏa thuận)"**; biểu phí cũ gắn nhãn *"biểu phí trước `01/08/2026`, có thể đã thay đổi"*.
   - Chỉ tiêu chưa có thống kê tại Việt Nam giữ nguyên **"Không có nguồn công khai"**.
   - **Luật 91/2025/QH15 & Nghị định 356/2025/NĐ-CP** (hiệu lực `01/01/2026`) **thay thế hoàn toàn Nghị định 13/2023/NĐ-CP**.
   - Không trộn mẫu số: `16%` COD (Worldpay 2026) đo theo *tổng giá trị TMĐT*, khác với `77,5%` người mua chọn COD (Tạp chí Kinh tế - Tài chính 2025) đo theo *tần suất hành vi*; `1%–5% EBITA` (EY) và `3%–5% doanh thu` (MGI Research) là hai trích dẫn thứ cấp khác mẫu số — không cộng gộp.

---

## 2. Kiểm chứng Hội tụ Đa phương pháp (Multi-Method Triangulation) cho Bài toán Phân khúc

Ba phương án phân khúc khách hàng được đặt lên bàn cân (đều lấy từ File 2):
- **Phương án A:** Thuần **Micro/Small SME** đa kênh triển khai trên **`VPBank NEOBiz`**.
- **Phương án B:** Thuần **Hộ kinh doanh (HKD) chính quy hóa ≥ 1 tỷ VNĐ/năm** triển khai trên **`Shop Thịnh Vượng Pro` (`VPBank CommCredit`)**.
- **Phương án C:** **Lộ trình 2 Pha (`SME-First` Pha 1 → `HKD-Roadmap` Pha 2)** — Pha 1 tập trung 100% phạm vi triển khai vào Micro/Small SME đa kênh trên `VPBank NEOBiz`; Pha 2 mở rộng sang HKD ≥ 1 tỷ/năm trên `Shop Thịnh Vượng Pro`.

### 2.1. Phương pháp 1 — Lọc theo 3 Cổng Cứng (`Pass / Fail` — `0%` Trọng số Chủ quan)

Phương pháp này **không dùng bất kỳ tỷ lệ `%` hay điểm `1–5` cảm tính nào**, mà dùng các ràng buộc thực thi bắt buộc của ngân hàng và tài chính:

| Cổng Lọc Cứng (Hard Gate) | Điều kiện Bắt buộc & Căn cứ Số liệu Thật | Phương án A *(Thuần SME)* | Phương án B *(Thuần HKD ≥ 1 tỷ)* | Phương án C *(2 Pha SME → HKD)* |
| :--- | :--- | :---: | :---: | :---: |
| **Cổng 1: Kiểm soát 2 cấp ngay Ngày 1** | Phân khúc trọng tâm phải tự vận hành được **Maker-Checker 2 người định danh độc lập** (*không phụ thuộc ngoại lệ pháp lý chưa có câu trả lời*) và tránh đâm trực diện mặt trận quà tặng miễn phí bão hòa (MB `mSeller` >15.000 HKD*, ACB gói 30tr, VCB `Merchant Up` `23/11/2026`, `81,5%` HKD sụt DT*). | **`PASS`** *(DN có pháp nhân, bộ máy kế toán–quản lý tách vai tự nhiên)* | **`FAIL` (LOẠI)** *(HKD đa số 1 chủ kiêm nhiệm; chưa rõ ai đủ tư cách pháp lý làm Người duyệt 2 — vẫn phải hỏi VPBank tại `Q6`)* | **`PASS`** *(Pha 1 dùng bộ máy SME; Pha 2 chỉ kích hoạt sau khi VPBank chốt cơ chế ủy quyền duyệt 2)* |
| **Cổng 2: Tệp nền công bố đủ đạt Điểm hòa vốn** | Tệp mục tiêu phải có quy mô nền **công bố chính thức** đủ lớn để đạt điểm hòa vốn NPV (`3.413 active merchants` tại `r = 12%` `[Giả định minh họa]` từ File 3) mà không bị pha loãng biên CASA. | **`PASS`** *(`3.413 / ~200.000` DN SME VPBank = **`1,71%`**; TK DN không bị co biên bởi Tự động sinh lời `3,5%`)* | **`FAIL / RỦI RO`** *(Quy mô HKD `CommCredit` riêng lẻ **Không công bố công khai**; Shop Thịnh Vượng có Tự động sinh lời `3,5%`)* | **`PASS`** *(Pha 1 neo trên nền `~200.000` SME công bố công khai)* |
| **Cổng 3: Bao phủ sóng Tuân thủ 2026–2028** | Tận dụng được đòn bẩy thị trường từ cải cách thuế lịch sử 2026 (`3.534.814` HKD đăng ký thuế, bỏ thuế khoán `01/01/2026`, NĐ 70, TT 25/2025, NĐ 68/2026) và 2 trụ cột VPBank. | **`CHỈ ĐẠT 1 PHẦN`** *(Bỏ lỡ mảng `CommCredit / Shop Thịnh Vượng Pro`)* | *(Đã bị loại ở Cổng 1)* | **`PASS ĐẦY ĐỦ`** *(Khóa 100% năng lực Pha 1 cho SME, giữ đường tăng trưởng Pha 2 đón sóng HKD)* |

→ **Kết quả Phương pháp 1 (`0%` trọng số chủ quan):** **Loại B ở Cổng 1** → còn **A vs. C** → **C vượt A** ở Cổng 3 *(với điều kiện giữ kỷ luật 100% phạm vi Pha 1 cho SME để không loãng nguồn lực).*

---

### 2.2. Phương pháp 2 — Chấm điểm Công bằng (`20% × 5` Tiêu chí, Giả định Trọng số Ngang nhau)

Giả định cả 5 nhóm tiêu chí đánh giá có vai trò ngang bằng nhau (`20%` mỗi tiêu chí `[Giả định minh họa]`):

| Tiêu chí (`20%` mỗi tiêu chí) | A *(Thuần SME)* | B *(Thuần HKD)* | **C *(2 Pha)*** | Căn cứ Số liệu Thật từ File 1 |
| :--- | :---: | :---: | :---: | :--- |
| **1. Tệp nền sẵn có & độ chắc dữ liệu VPBank** | 4 | 3 | **5** | VPBank công bố rõ **gần `200.000` DN SME** trên `NEOBiz`; quy mô HKD `CommCredit` riêng lẻ *Không công bố công khai*; C tận dụng cả 2 trụ cột. |
| **2. Quy mô & cú hích tuân thủ pháp lý 2026** | 3 | **5** | 4 | HKD chịu áp lực trực diện nhất (`3,53 triệu` hộ đăng ký thuế, `~5 triệu` hộ bỏ thuế khoán `01/01/2026`, NĐ 70, TT 25, NĐ 68); C đón ở Pha 2 nên chấm 4. |
| **3. Khoảng trống vốn & bán chéo tín dụng / CASA** | 4 | 4 | **5** | DN siêu nhỏ thiếu vốn sâu nhất (chỉ **`8,8%`** tiếp cận vốn vs **`61,4%`** DN lớn, FiinGroup `07/2026`; dư nợ SME VPBank `+38%` YoY); C mở cả rổ `Grow Online 500tr / Thấu chi 1,5 tỷ / Tín chấp SME 3 tỷ` + `V20000 / Tín chấp HKD 1 tỷ`. |
| **4. Khả thi vận hành kiểm soát 2 cấp thực tế** | **5** | 2 | 4 | SME có nhân sự kế toán–quản lý tách vai; HKD 1 chủ vướng *Người duyệt thứ 2*; C chạy chuẩn ở Pha 1 và thiết kế ủy quyền/Lite ở Pha 2. |
| **5. Dư địa khác biệt hóa trước đối thủ** | 4 | 2 | 4 | Mặt trận HKD bão hòa ưu đãi miễn phí (MB `mSeller`, ACB `30tr`, VCB `Merchant Up`, `81,5%` HKD giảm DT); SME đa kênh còn khoảng trống đối soát xuyên sàn/COD ngoài ngân hàng. |
| **TỔNG ĐIỂM (`20% × 5`)** | **4,00** | **3,20** | **4,40** | **Kết quả Phương pháp 2: C (`4,40`) > A (`4,00`) > B (`3,20`)** |

*Phép tính kiểm chứng:* `A = (4+3+4+5+4)×0,20 = 4,00` | `B = (3+5+4+2+2)×0,20 = 3,20` | `C = (5+4+5+4+4)×0,20 = 4,40`.

---

### 2.3. Phương pháp 3 — Trọng số Ưu tiên Kinh doanh VPBank (`30 / 25 / 20 / 15 / 10` `[Giả định minh họa]`)

Giả định phân bổ trọng số theo thứ tự ưu tiên duyệt dự án thực tế của một ngân hàng thương mại dựa trên BCTC VPBank 9T/2026 (không phải số liệu khách quan):

| Tiêu chí Đánh giá | Trọng số `[Giả định]` | Lý do Gán Mức `%` theo BCTC & Luật 2026 | A | B | **C** |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **1. Giá trị Kinh tế cho VPBank (CASA & Tín dụng sạch)** | **`30%`** *(Nặng nhất)* | **Điều kiện sống còn của người cấp vốn:** Chi phí lãi 9T/2026 VPBank tăng **`+80,9%` YoY** (gần `54.099 tỷ`, vượt xa thu nhập lãi `+49,3%`) trên nền CASA **`15,3%`**. Nếu không kéo được CASA & tín dụng, mô hình `0đ` SaaS sẽ lỗ. | 4 | 4 | **5** |
| **2. Quy mô & Cú hích Nhu cầu Bắt buộc 2026** | **`25%`** *(Lớn thứ 2)* | **Điều kiện đạt điểm hòa vốn (`3.413 shop`):** Không có nhu cầu bắt buộc thì tỷ lệ adoption sẽ thấp như kịch bản 20% (NPV `-6,09 tỷ` ở File 3). Năm 2026 hội tụ bỏ thuế khoán, HĐĐT ≥ 1 tỷ, TT 25/2025, NĐ 68/2026, `40%` SME mù lãi ròng & phí sàn `14%–33%`. | 3 | **5** | 4 |
| **3. Khả thi Kiểm soát Rủi ro & Pháp lý Ngân hàng** | **`20%`** *(Cổng duyệt)* | **Cổng Pháp chế/Rủi ro:** Luật 91/2025 phạt tới **`5%` doanh thu**; sai sổ sách dẫn tới rủi ro thuế. Phân khúc không vận hành nổi Maker-Checker 2 cấp sẽ khó qua thẩm định ngân hàng. | **5** | 2 | 4 |
| **4. Dư địa Khác biệt hóa trước Đối thủ** | **`15%`** | **Chi phí thu hút & giữ chân khách hàng:** Tránh chiến trường quà/loa/PM miễn phí bão hòa ở HKD (MB, ACB, VCB) để đi vào khoảng trống đối soát xuyên kênh ngoài ngân hàng. | 4 | 2 | 4 |
| **5. Tệp nền Sẵn có & Độ rõ Dữ liệu tại VPBank** | **`10%`** | **Tốc độ triển khai:** VPBank đã công bố công khai **gần `200.000` DN SME** trên `NEOBiz`, thuận lợi lên kế hoạch thí điểm ngay. | 4 | 3 | **5** |
| **TỔNG ĐIỂM (`Σ Trọng số × Điểm`)** | **`100%`** | `A: 0,30×4 + 0,25×3 + 0,20×5 + 0,15×4 + 0,10×4`<br>`B: 0,30×4 + 0,25×5 + 0,20×2 + 0,15×2 + 0,10×3`<br>`C: 0,30×5 + 0,25×4 + 0,20×4 + 0,15×4 + 0,10×5` | **3,95** | **3,45** | **4,40** |

---

### 2.4. Tổng hợp Hội tụ, Lý giải Bản chất & Ngưỡng Lật Kèo (*Sensitivity Analysis*)

| Phương pháp kiểm chứng | Bản chất giả định | Xếp hạng Kết quả |
| :--- | :--- | :--- |
| **Phương pháp 1: 3 Cổng Cứng (`Pass/Fail`)** | Không dùng trọng số hay điểm `1–5`; lọc thuần bằng ràng buộc kiểm soát & điểm hòa vốn. | **Loại B**; **C > A** *(với kỷ luật giữ gọn Pha 1)* |
| **Phương pháp 2: Công bằng (`20% × 5`)** | Giả định 5 tiêu chí quan trọng ngang nhau. | **C (`4,40`) > A (`4,00`) > B (`3,20`)** |
| **Phương pháp 3: Ưu tiên VPBank (`30/25/20/15/10`)** | Đặt nặng kinh tế CASA/Tín dụng VPBank (`30%`) & Cú hích 2026 (`25%`). | **C (`4,40`) > A (`3,95`) > B (`3,45`)** |

**Vì sao cả 3 phương pháp khác nhau lại hội tụ về cùng một kết quả là C?**
Không phải do khéo chọn trọng số, mà do cấu trúc dữ liệu thật năm 2026 tạo ra hai lực đẩy ngược chiều:
1. **Phương án B (Thuần HKD)** tuy đứng đầu về độ lớn sóng pháp lý (`3,53 triệu` HKD đăng ký thuế) nhưng bị gãy ở hai điểm yếu thực thi cứng: *hộ 1 chủ vướng Maker-Checker 2 cấp* và *cạnh tranh quà tặng miễn phí bão hòa + thiếu số liệu nền HKD công bố công khai*.
2. **Phương án C theo mô hình `SME-First (Pha 1), HKD-Roadmap (Pha 2)`** giữ nguyên 100% ưu thế thực chiến của **A** ở giai đoạn đầu (tệp `~200.000` SME công bố rõ, tách vai 2 cấp tự nhiên, đánh trúng khoảng trống `91,2%` DN siêu nhỏ chưa vay được vốn), đồng thời **khắc phục đúng điểm hụt duy nhất của A** bằng việc mở sẵn đường tăng trưởng sang làn sóng chính quy hóa HKD ≥ 1 tỷ/năm.

**Kiểm định Ngưỡng Lật Kèo (*Flip Threshold* — khi nào kết luận thay đổi?):**
- Để **B thắng được C** ở bảng điểm có trọng số: phải gán riêng trọng số cho *Sóng pháp lý HKD 2026* lên **trên `65%`** *(đồng nghĩa gần như bỏ qua rủi ro kiểm soát 2 cấp và bão hòa cạnh tranh)* — rất thiếu thực tế với một ngân hàng.
- Để **A thắng được C**: xảy ra khi một trong hai điều kiện xuất hiện: *(i)* gán trọng số riêng *Maker-Checker 2 cấp* **trên `50%`**, **HOẶC** *(ii)* đội ngũ thiếu kỷ luật khiến việc giữ Pha 2 trong BRD làm loãng phạm vi xây dựng sản phẩm trong **14 ngày thi Vòng 2**.

---

## 3. Kết luận Đề xuất Cuối cùng trên 4 Trụ cột Chiến lược

Từ kết quả hội tụ ở Mục 2 và dữ liệu từ File 1–3, đề xuất chiến lược cuối cùng của đội trên 4 trụ cột:

1. **Phân khúc Khách hàng — Chọn Phương án C theo kỷ luật `SME-First (Pha 1), HKD-Roadmap (Pha 2)`:**
   - **Pha 1 (100% phạm vi BRD/MVP hiện tại):** **Micro & Small SME (`company`) bán lẻ đa kênh** *(định nghĩa bằng độ phức tạp kênh: bán `≥ 2 kênh` và thu qua `≥ 2 phương thức`, do Việt Nam hiện không có nguồn công khai về số giờ đối soát theo bậc doanh thu)*, nhúng trên **`VPBank NEOBiz`**. Giải quyết thẳng khoảng trống tín dụng lớn nhất (`8,8%` DN siêu nhỏ tiếp cận vốn so với `61,4%` DN lớn, FiinGroup `07/2026`) và tỷ lệ đóng cửa `22,7%`.
   - **Pha 2 (Roadmap mở rộng trong BRD, không làm phình phạm vi MVP):** **Hộ kinh doanh ≥ 1 tỷ VNĐ/năm** (đúng ngưỡng bắt buộc HĐĐT máy tính tiền theo **NĐ 70/2025/NĐ-CP**) vận hành chế độ *Lite Tax-Ready Mode* trên **`Shop Thịnh Vượng Pro`**, kích hoạt sau khi VPBank xác nhận cơ chế người duyệt thứ 2 (`Q6`).

2. **Ngành hàng & Thứ tự Kênh Tích hợp (`100%` Dữ liệu Thị trường Thật):**
   - **Ngành hàng:** Ưu tiên **Bán lẻ hàng hóa đa kênh** làm GTM chính (`31 tỷ USD` TMĐT B2C, gấp **~14,8 lần** giao đồ ăn `2,1 tỷ USD`; `55,4%` nhà bán lẻ vận hành đa kênh theo Sapo; `40%` SME không tính được lợi nhuận ròng theo Metric.vn). **F&B (`GrabFood 48% + ShopeeFood 48% = 96%`)** định vị là **Pha 1.5 GTM**.
   - **Thứ tự Kênh (`P1 → P3`):**
     - *P1 (Cốt lõi):* **Sao kê ngân hàng + VietQR/A2A** (`28%` giá trị TMĐT, QR tăng `+124,06%` GT, chặn rủi ro bill giả proxy SIMO `~3.060 tỷ`); **COD `GHN, GHTK, J&T`** (`77,5%` tần suất người mua chọn mua, `16%` giá trị TMĐT); **Sàn TMĐT `Shopee (~56%) + TikTok Shop (~41%) = 97%`** (tổng phí ngành `14%–33%` và `20%–30%` sau đợt tăng phí Q2/2026).
     - *P2:* **Ví điện tử & Cổng (`VNPAY, MoMo 64%, ZaloPay 43%`) + POS/Thẻ** (`~400.000` máy POS toàn quốc).
     - *P3 (Mở rộng):* **F&B (`GrabFood / ShopeeFood`)** và **`Lazada` (`3%`)**.

3. **Mô hình Kinh doanh & Định vị Cạnh tranh VPBank Alternative (Mục 6.3):**
   - **Chọn Hướng 2 — Embedded Freemium (`0 VNĐ` phí SaaS gói cốt lõi) gắn điều kiện Tài khoản Quyết toán Chính (Primary Settlement Account) tại VPBank:** Không thu phí SaaS cơ bản vì thị trường phần mềm bán hàng/HĐĐT/loa miễn phí đã bão hòa (và `81,5%` HKD sụt doanh thu). Ngược lại, gom dòng tiền về tài khoản VPBank giải trực tiếp nút thắt chi phí lãi tăng **`+80,9%`** 9T/2026 trên nền CASA **`15,3%`** — ở quy mô thí điểm `10.000 shop`, điểm hòa vốn NPV (`12%`) là **`3.413 shop`** (`1,71%` tệp SME sẵn có của VPBank), và ở quy mô toàn ngân hàng (`793.047 tỷ` Tiền gửi KH), mỗi **`+0,10 điểm %` CASA** tiết kiệm **`27,76 tỷ VNĐ/năm`** @ spread `3,5%` (`[Giả định minh họa]` từ File 3).
   - **5 Guardrails Mục 6.3 bắt buộc đưa vào BRD/UI:** Thắng bằng **đối soát xuyên kênh ngoài ngân hàng**; luôn hiển thị dịch vụ **VPBank Alternative** gần nhất (`MerchantQR / POS & SmartPOS / SoftPOS / EcomPay`); cấm dùng biểu phí sandbox; giữ nguyên chuỗi **"Không công bố công khai (cần liên hệ thỏa thuận)"** cho MDR/SLA sau `01/08/2026`; gắn nhãn thời điểm biểu phí cũ & `[Giả định minh họa]` cho mọi con số ước tính.

4. **Khung Tuân thủ 2026 (Mục 6.4) & Đề xuất Định hướng Meaningful AI *(để PO Mai Tiến Huy tham khảo & chốt kỹ thuật)*:**
   - Toàn bộ 5 lớp bảo vệ người dùng được neo vào 4 trụ cột pháp lý 2026 (**TT 15/18/40/2024** trần tra soát `≤ 30` ngày LV → *Proposal-only*; **NQ 198/2025 & NĐ 70/2025** → *Maker-Checker 2 cấp* khi `> 1 triệu` hoặc sửa sổ; **TT 25/2025 & NĐ 68/2026** → *Audit Trail*; **Điều 9 Luật 91/2025 & Điều 5 NĐ 356/2025** → *Consent Gate* tách mục đích, phản hồi `02 ngày LV` / ngừng `12 ngày`; **Khoản 1 Điều 2, Điều 8, 20–22, 30 Luật 91/2025** → *Khử nhận dạng PII nội địa*, tránh phạt tới `5%` doanh thu).
   - CFO Stress-Test trong File 3 chứng minh bằng toán học: nếu tắt **Lớp 4 Consent Gate** (`0%` chuyển đổi tín dụng sạch), NPV Kịch bản Cơ sở (`50%`) rơi từ **`+6,84 tỷ`** xuống **`-3,66 tỷ VNĐ`** — khẳng định Lớp 4 vừa là yêu cầu tuân thủ, vừa là **trụ cột tài chính sống còn**.
   - Từ góc độ pháp lý/BA, đề xuất **kiến trúc 2 tầng (Deterministic Engine + PII De-identification nội địa → Model-Agnostic LLM `0% PII`)** tập trung vào 5 năng lực AI không thể thay bằng template *(giải mã nội dung VietQR P2P tự do; đọc ghi chú ticket phi cấu trúc và cảnh báo xung đột sao kê; chẩn đoán rủi ro cấp merchant & tư vấn chuyển dịch kênh kèm VPBank Alternative; soạn gói hồ sơ tra soát chuẩn `30 ngày LV`; xếp hạng ưu tiên và chặn báo động giả)*. **Quyết định kiến trúc kỹ thuật cuối cùng do PO/Lead AI Mai Tiến Huy chốt.**

---

## 4. Các Đề xuất Dự phòng & Điều kiện Lật Quyết định (*Decision Triggers* sau `13–14/12`)

Vì các giả định trọng số và hành vi vận hành vẫn cần kiểm chứng thực tế với Mentor (`13/12`) và VPBank (`14/12`), đội thiết kế sẵn **3 phương án dự phòng** kích hoạt theo điều kiện rõ ràng:

| Đề xuất Dự phòng | Điều kiện Kích hoạt (*Trigger* từ `13–14/12`) | Hành động Điều chỉnh Ngay |
| :--- | :--- | :--- |
| **Dự phòng 1: Thu gọn 100% về Phương án A (`Thuần SME`)** | Mentor #1 (`13/12`) hoặc bộ phận BA/PM đánh giá giữ phần Roadmap Pha 2 (HKD) trong BRD làm loãng câu chuyện trước giám khảo trong 14 ngày thi. | Chuyển toàn bộ nội dung HKD thành 1 đoạn ngắn ở mục *"Future Scope (2027+)"*; giữ 100% trọng tâm BRD/Use Cases/Wireframe vào **Micro/Small SME bán lẻ đa kênh trên `VPBank NEOBiz`**. |
| **Dự phòng 2: Đảo trọng tâm sang Phương án B (`Thuần HKD ≥ 1 tỷ`)** | Tại Workshop `14/12` (`Q2`, `Q6`), đại diện VPBank khẳng định **ưu tiên số 1 năm 2027 là `Shop Thịnh Vượng Pro` (HKD)** **VÀ** cung cấp được giải pháp pháp lý cho *Người duyệt thứ 2* ở hộ 1 chủ. | Kích hoạt cơ chế chuyển từ `NEOBiz` sang `Shop Thịnh Vượng Pro` làm kênh chính trong BRD; cập nhật lại phần pha loãng CASA (`Spread 2,0%–2,5%` đã kiểm chứng vẫn cho NPV dương `+2,46` đến `+3,92 tỷ` trong CFO Stress-Test File 3). |
| **Dự phòng 3: Hybrid `Freemium + Pro Add-on`** | Tại Workshop `14/12` hoặc từ feedback BA, nhóm SME chuỗi lớn sẵn sàng trả phí cho tính năng xuất gói tra soát tự động đa chi nhánh / tích hợp ERP. | Giữ `0 VNĐ` cho gói đối soát cốt lõi (để không cản trở adoption kéo CASA) và bổ sung gói **Pro Add-on trả phí nhẹ** cho tính năng quản trị chuỗi / API kế toán nâng cao. |
