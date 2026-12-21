> **Hồ sơ nghiên cứu nền, cập nhật trạng thái 12/12/2026.** Các đề xuất phân khúc, bảng điểm, quy mô và ROI trong bản này là lịch sử/giả thuyết, có nội dung đã thay thế. Dùng [07](07_phuong_phap_chon_phan_khuc.md) cho căn cứ chọn pilot, [06](06_mo_hinh_roi.md) cho ROI hiện hành và [THI_TRUONG.md](../THI_TRUONG.md) cho số chốt. Không dùng dữ liệu giả hoặc độ phủ demo để chọn thị trường.

# CÁC PHƯƠNG ÁN CHIẾN LƯỢC MỞ ĐỂ TRANH LUẬN & CHỐT BRD
## Đề tài 2: AI Merchant Revenue Assurance Agent (VPBank × BUV — Hack4Biz 2026 Vòng 2)

> **Trạng thái tài liệu:** **ĐỀ XUẤT MỞ — CHƯA KHÓA QUYẾT ĐỊNH** *(dùng cho buổi đối chiếu & phản biện giữa PM nhóm và BA nhóm tối `11/12/2026`, chuẩn bị trước Mentor #1 `13/12` và Workshop VPBank `14/12`)*.  
> **Hồ sơ dữ liệu gốc đi kèm:** [`08_nen_thi_truong_va_he_sinh_thai_vpbank.md`](./08_nen_thi_truong_va_he_sinh_thai_vpbank.md) *(100% nguyên văn nguồn thị trường Việt Nam, pháp lý 2026, hệ sinh thái VPBank & đối thủ — không tóm tắt, không thêm nhận định chủ quan)*.  
> **Bản nháp tài chính tách riêng:** [`06_mo_hinh_roi.md`](./06_mo_hinh_roi.md) *(Bản nháp tiền khả thi theo Phụ lục B cho Slide #1, không cần đưa vào buổi debate BRD tối `11/12`)*.

---

## 1. Nguyên tắc Kỷ luật Bằng chứng & Phân tách Dữ liệu

Để bảo vệ tuyệt đối bài nộp ở hạng mục **Business Analysis (`30%` điểm)** và **MVP (`25%` điểm)**, toàn bộ quá trình tranh luận và chốt BRD phải tuân thủ 5 nguyên tắc sau:

1. **Cấm tuyệt đối dùng dataset giả lập để quyết định chiến lược kinh doanh:** Mọi lập luận chọn phân khúc, ngành hàng, kênh ưu tiên và mô hình kinh doanh ở Mục 2, 3, 4 dưới đây **chỉ sử dụng 100% số liệu thị trường Việt Nam thật, BCTC/sản phẩm VPBank, đối thủ và pháp lý 2026** từ [`08_nen_thi_truong_va_he_sinh_thai_vpbank.md`](./08_nen_thi_truong_va_he_sinh_thai_vpbank.md). Tuyệt đối không lấy cấu trúc 40 shop hay 2.400 đơn giả lập làm căn cứ thị trường.
2. **Không tự chấm điểm bằng trọng số chủ quan:** Tài liệu này không áp đặt ma trận trọng số hay bảng điểm tự đặt, mà trình bày trung lập **Ưu điểm / Nhược điểm / Đánh đổi bằng số liệu thật** kèm **Câu hỏi mở** để PM và BA tự đối chiếu và chốt quyết định.
3. **Tuyệt đối không trộn mẫu số (Zero Denominator Mixing):**
   - `16% COD` (Worldpay 2026, số liệu 2025) đo trên *tổng giá trị tiền TMĐT*, khác hoàn toàn với `77,5% người mua chọn COD` (Tạp chí Kinh tế - Tài chính 2025) đo trên *tần suất hành vi người mua* (tập trung ở lượng lớn đơn nhỏ). Không nhân `77,5%` với tổng GMV.
   - `1%–5% EBITA thực tế/năm` (EY) và `3%–5% doanh thu` (MGI Research 12/2025) là hai trích dẫn thứ cấp quốc tế khác mẫu số — tuyệt đối không cộng gộp.
4. **Tuân thủ tuyệt đối Mục 6.3 (Không bịa biểu phí VPBank):** Biểu phí `% MDR` và `SLA T+n` của VPBank sau mốc cập nhật `01/08/2026` luôn ghi nguyên văn **"Không công bố công khai (cần liên hệ thỏa thuận)"**; các con số cũ (thuê POS `220.000đ/tháng`, SoftPOS `50.000đ/tháng`, thẻ ghi nợ nội địa `0,7%`) phải gắn nhãn *"biểu phí trước 01/08/2026, có thể đã thay đổi"*; nghiêm cấm dùng biểu phí sandbox làm phí thực của VPBank.
5. **Cập nhật đúng hiệu lực Pháp lý 2026 & Minh bạch nguồn:** **Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15** và **Nghị định 356/2025/NĐ-CP** (hiệu lực `01/01/2026`) đã **thay thế hoàn toàn Nghị định 13/2023/NĐ-CP**. Chỉ tiêu chưa có thống kê tại Việt Nam giữ nguyên **"Không có nguồn công khai"**.

---

## 2. Bài toán Phân khúc Khách hàng — So sánh Trung lập 3 Phương án

### 2.1. Bức tranh Phân khúc Thực tế tại Việt Nam & Hạ tầng VPBank (từ File 1)

- **Nhóm Doanh nghiệp SME (`company`):**
  - Toàn quốc có **859.048 DN đang hoạt động** cuối 2025 (`827.500` ngoài Nhà nước, Cục Thống kê `13/07/2026`) và gần **195,1 nghìn DN thành lập mới** trong 2025 (NSO `01/2026`). Tỷ trọng SME đạt **98,7%** theo chuẩn cũ (hoặc **~98,4%** sau khi nâng ngưỡng lên `400 tỷ đồng` theo Luật Phát triển DNVVN `20/11/2026`; **~94%** theo FiinGroup).
  - **Khoảng trống tín dụng & rủi ro:** Theo FiinGroup (`07/2026`), chỉ **20,5%** SME tiếp cận được vốn vay ngân hàng — riêng **DN siêu nhỏ chỉ đạt `8,8%`** (`91,2%` bị bỏ ngỏ), thấp hơn gần **7 lần** so với DN lớn (`61,4%`). Tỷ lệ đóng cửa ở DN siêu nhỏ là **22,7%** và DN nhỏ & vừa là **12,7%**.
  - **Hạ tầng VPBank sẵn có:** **VPBankSME (`VPBank NEOBiz / NEOBiz Plus`)** đã phục vụ **gần 200.000 DN SME** cuối 2025 (dư nợ SME `+38%` YoY), với các gói tín dụng không tài sản đảm bảo gắn dòng tiền: **Grow Online** (đến `500 triệu`), **Thấu chi tín chấp** (đến `1,5 tỷ`, dựa trên lịch sử 3 tháng tại VPBank), **Cấp vốn tín chấp SME** (đến `3 tỷ`).
- **Nhóm Hộ kinh doanh (`household`):**
  - Cục Thuế ghi nhận **3.534.814 HKD đang hoạt động đã đăng ký thuế** tính đến `14/09/2026` (`+24,4%`), cùng **628.719 HKD đăng ký mới** từ đầu năm 2026; tổng quy mô thuộc diện chuyển đổi thuế khoảng **5 triệu hộ** (ước tính khác `5,2–5,5 triệu hộ`).
  - **Áp lực tuân thủ cưỡng bức 2026:** Xóa bỏ hoàn toàn thuế khoán từ `01/01/2026` (NQ 198/2025/QH15); hộ doanh thu **≥ 1 tỷ/năm** bắt buộc HĐĐT khởi tạo từ máy tính tiền (NĐ 70/2025 — hơn `196.000` cơ sở đăng ký 9T/2025, gấp `3,7×`); tài khoản phải đứng tên HKD từ `01/03/2026` (TT 25/2025/TT-NHNN) và phải thông báo toàn bộ TK ngân hàng/ví kinh doanh với cơ quan thuế (NĐ 68/2026/NĐ-CP). Có **81,5%** HKD sụt giảm doanh thu năm 2025 *(VCCI 04/2026 — cần bổ sung URL gốc)*.
  - **Hạ tầng VPBank sẵn có:** **VPBank CommCredit + `Shop Thịnh Vượng Pro` (2026)** tích hợp đối soát realtime với tài khoản VPBank, Loa Thịnh Vượng, phần mềm bán hàng, HĐĐT không giới hạn, Tự động sinh lời `3,5%`, nộp thuế eTax, cùng gói **V20000** (`20.000 tỷ`) và **Vay tín chấp HKD xác minh doanh thu từ đối tác/sàn TMĐT/giao hàng** tới `1 tỷ đồng`.

### 2.2. Bảng So sánh Trung lập Ưu / Nhược điểm & Đánh đổi 3 Phương án

| Khía cạnh | Phương án A: Thuần Micro/Small SME (`company`) | Phương án B: Thuần Hộ kinh doanh ≥ 1 tỷ/năm (`household`) | Phương án C: Lộ trình 2 Pha (Beachhead SME → Expansion HKD) |
| :--- | :--- | :--- | :--- |
| **Kênh triển khai tại VPBank** | Nhúng vào **`VPBank NEOBiz / NEOBiz Plus`**. | Nhúng vào **`Shop Thịnh Vượng Pro` (`CommCredit`)**. | Pha 1 trên **`VPBank NEOBiz`** → Pha 2 mở rộng sang **`Shop Thịnh Vượng Pro`**. |
| **Ưu điểm (Bằng chứng thật)** | • Tệp nền sẵn có rõ ràng (**gần 200.000 DN SME** cuối 2025).<br>• Đánh trúng điểm nghẽn vốn lớn nhất (**91,2%** DN siêu nhỏ chưa tiếp cận vốn vay ngân hàng, FiinGroup `07/2026`).<br>• Có sẵn sổ sách kế toán/VAT và nhân sự tách vai để chạy mượt **Maker-Checker 2 cấp** (Lớp 2).<br>• Tránh đối đầu trực diện phân khúc HKD đang bão hòa ưu đãi loa/phần mềm miễn phí (MB mSeller, ACB 30tr, VCB Merchant Up). | • Quy mô thị trường rộng lớn nhất (**3,53 triệu** HKD đã đăng ký thuế, `~5 triệu` hộ diện chuyển đổi thuế).<br>• Động lực mua/dùng cấp bách nhất năm 2026 do xóa thuế khoán (`01/01/2026`), bắt buộc HĐĐT máy tính tiền (`≥ 1 tỷ`), tách TK theo TT 25/2025 & NĐ 68/2026.<br>• Khớp công cụ mới nâng cấp 2026 của VPBank là `Shop Thịnh Vượng Pro`. | • Tận dụng được đồng thời **cả 2 trụ cột** chiến lược của VPBank (`VPBankSME` và `CommCredit`).<br>• Pha 1 tập trung nguồn lực đúng vào nhóm có bộ máy kế toán rõ ràng & khả thi Maker-Checker 2 cấp.<br>• Pha 2 giữ đường tăng trưởng dài hạn đón sóng chuyển đổi HKD ≥ 1 tỷ/năm và gói tín chấp HKD 1 tỷ qua doanh thu TMĐT/đối tác. |
| **Nhược điểm & Đánh đổi** | • Bỏ qua làn sóng chuyển đổi thuế lịch sử của `3,53–5 triệu` HKD trong năm 2026–2027 nếu không có lộ trình mở rộng.<br>• Chưa tận dụng trực tiếp sản phẩm `Shop Thịnh Vượng Pro` vừa nâng cấp 2026. | • Số lượng HKD CommCredit hiện hữu của VPBank **không công bố công khai**.<br>• Nhiều HKD 1 chủ kiêm nhiệm → **khó vận hành chuẩn Maker-Checker 2 người định danh** khi sửa sổ hoặc xử lý khoản `> 1 triệu đồng`.<br>• Mức độ bão hòa cạnh tranh cao (MB, ACB, Vietcombank đều tặng miễn phí phần mềm + loa + HĐĐT) và `81,5%` HKD sụt doanh thu.<br>• `Shop Thịnh Vượng Pro` có tính năng Tự động sinh lời `3,5%` có thể làm hẹp biên lãi ròng nguồn tiền gửi so với CASA doanh nghiệp. | • Đòi hỏi giải thích rạch ròi với giám khảo ranh giới **Pha 1 (phạm vi sản phẩm cốt lõi)** vs **Pha 2 (lộ trình mở rộng)** để tránh bị đánh giá là *"ôm đồm, thiếu trọng tâm"* trong thời gian thi ngắn.<br>• Vẫn phải thiết kế quy tắc cho HKD 1 chủ khi bàn sang Pha 2 (ai làm Người duyệt thứ 2?). |

### 2.3. Câu hỏi mở để nhóm tự chốt Phân khúc
1. **Về khẩu vị rủi ro cạnh tranh:** Team muốn né mặt trận HKD đang bị MB/ACB/VCB đánh mạnh bằng quà tặng miễn phí (chọn **A** hoặc **C**) hay đánh thẳng vào cơn khát tuân thủ thuế 2026 của HKD ≥ 1 tỷ (chọn **B**)?
2. **Về tính hợp lý của kiểm soát nội bộ (Lớp 2 Maker-Checker):** Với HKD 1 chủ, Gấm dự kiến thiết kế quy trình người duyệt thứ 2 như thế nào trong Business Flow/Use Cases (ủy quyền kế toán dịch vụ ngoài, người thân đồng sở hữu, hay chỉ bật chế độ *Lite* để xuất sổ thuế mà chưa tự động ghi sổ kế toán)?
3. **Nếu chọn C (2 Pha):** Định nghĩa điều kiện gia nhập Pha 1 bằng **độ phức tạp kênh bán** (ví dụ: bán `≥ 2 kênh` và thu qua `≥ 2 phương thức`, vì Việt Nam hiện *không có nguồn công khai* phân bổ giờ đối soát theo bậc doanh thu) có đủ rõ để Gấm viết thành tiêu chí khách hàng mục tiêu trong BRD không?

---

## 3. Ưu tiên Ngành hàng & Kênh Tích hợp (100% Dữ liệu Thị trường Thật)

### 3.1. Lựa chọn Ngành hàng: Bán lẻ Hàng hóa Đa kênh vs. F&B Giao đồ ăn

- **Bán lẻ hàng hóa đa kênh (`Retail Omnichannel`):**
  - Theo khảo sát 15.000 nhà bán của Sapo, **`55,4%` nhà bán hàng tại Việt Nam đang vận hành đa kênh** (vượt chỉ bán tại cửa hàng `26,6%` và chỉ bán online `18%`). *(Tỷ trọng % doanh thu tách riêng Website D2C độc lập: **Không có nguồn công khai**).*
  - Quy mô TMĐT bán lẻ B2C năm 2025 đạt **`31 tỷ USD`** (`10%–12%` tổng mức bán lẻ, Bộ Công Thương; toàn thị trường TMĐT đạt `38,5 tỷ USD` theo VECOM) với gần **2 tỷ đơn hàng** — quy mô lớn gấp **~14,8 lần** thị trường giao đồ ăn trực tuyến.
  - Rủi ro rò rỉ nặng nề: Metric.vn ước tính **`40%` SME** không tính được lợi nhuận ròng chính xác (chi phí quảng cáo `15%–20%`, phí sàn `5%–10%`, tỷ lệ hàng hoàn `~10%`; đợt tăng phí Q2/2026 đẩy tổng chi phí thực trên Shopee lên **`14%–33%`** và một số ngành TikTok Shop lên **`20%–30%`**).
- **Ngành Ẩm thực / Giao đồ ăn (`F&B Delivery`):**
  - GMV giao đồ ăn trực tuyến năm 2025 đạt **`2,1 tỷ USD`** (`~55.000 tỷ VNĐ`, `+19%` YoY theo Momentum Works `28/01/2026`), tập trung tuyệt đối vào 2 app là **GrabFood (`48%`)** và **ShopeeFood (`48%`)** = **`96%` thị phần** (`beFood ~4%`).
  - *Đánh đổi GTM:* F&B có tần suất đơn tại quầy/app giao đồ ăn cao nhưng không có dòng COD 3–5 ngày qua hãng vận chuyển như bán lẻ hàng hóa; ngược lại tỷ suất biên F&B rất nhạy với hoa hồng app `GrabFood/ShopeeFood`.

### 3.2. Độ tập trung Kênh Thanh toán & Nền tảng Số tại Việt Nam (Cơ sở Xếp thứ tự Kênh)

| Nhóm Kênh / Phương thức | Bằng chứng Thị phần & Tăng trưởng (Nguồn thật 2025–2026) | Nỗi đau Vận hành & Điểm rò rỉ Đặc thù |
| :--- | :--- | :--- |
| **1. Chuyển khoản / VietQR (`A2A`)** | • Dẫn đầu giá trị thanh toán TMĐT năm 2025 ở mức **`28%`** (Worldpay 2026).<br>• QR Code tăng **20 lần/5 năm**; năm 2025 tăng **`+50,94%` SL & `+124,06%` GT**; NAPAS 10T/2026 đạt **12,4 tỷ GD** (`+~32%`). | • VietQR P2P không gắn mã đơn dẫn tới chuyển thiếu, gõ sai nội dung, trộn tiền cá nhân (trái TT 25/2025 & NĐ 68/2026) và rủi ro **bill chuyển khoản giả** (proxy SIMO chặn gần `3.060 tỷ đồng`). |
| **2. Thu hộ COD (`GHN, GHTK, J&T`)** | • Chiếm **`16%` tổng giá trị TMĐT** (Worldpay 2026) nhưng chiếm tới **`77,5%` tần suất người mua lựa chọn** (Tạp chí KT-TC 2025) → mật độ đơn nhỏ dày đặc. | • Chu kỳ giữ tiền lệch nhau: GHN đối soát T2–T6 (`5.500đ/GD`), GHTK mặc định 3 lần/tuần (`5.500đ/phiên` hoặc `16.500đ` rút nhanh), J&T cấn trừ PP-PM & T+1 sau bảng kê *(biểu phí chính thức không công khai)*. Rủi ro đọng vốn, quá hạn nộp COD, cấn trừ phí hoàn hàng/khai giá. |
| **3. Sàn TMĐT (`Shopee, TikTok Shop, Lazada`)** | • Song mã **97%** Q3/2025: **Shopee `~56%` + TikTok Shop `~41%`**, **Lazada `3%`** (Metric & YouNet ECI). TikTok Shop tăng `+95,9%` số shop có doanh thu (`~267.000` shop). | • Tăng phí dồn dập Q2/2026: Shopee cố định `1,5%–17%` + thanh toán `6%` + hạ tầng `3.000đ/đơn` (tổng `14%–33%`); TikTok thanh toán `6%` + `3.000đ/đơn` (tổng `20%–30%`); Lazada điều chỉnh từ `04/06/2026`; khấu trừ thuế thay `1,5%` (NĐ 117/2025). |
| **4. Ví điện tử & POS/Thẻ** | • Toàn quốc gần **`400.000` máy POS** (`+19,86%` cuối 2025; *tăng trưởng riêng GD thẻ POS: Không có nguồn công khai*).<br>• **47** tổ chức ví, `>30 triệu` ví hoạt động; thâm nhập Q2/2025: **MoMo `64%`, ZaloPay `43%`**. VNPAY-QR `0,88%–1,1%`, Gateway `1,1% + 1.650đ/GD` (QT `2,4% + 2.200đ`), SLA `T+1`. | • Độ trễ quyết toán `T+1` ngày làm việc; phí rút ví vượt hạn mức (MoMo `0,5%–1,0%` ngoài B2B, ZaloPay `0,5%` từ GD 6); rủi ro thu trùng/timeout tại cổng thanh toán. |
| **5. Giao đồ ăn (`GrabFood, ShopeeFood`)** | • **GrabFood `48%` + ShopeeFood `48%` = `96%`** (GMV `2,1 tỷ USD`, Momentum Works `28/01/2026`). | • Phù hợp đưa vào trọng tâm nếu chọn mở rộng sang ngành F&B hoặc làm **Pha 1.5 GTM** sau bán lẻ hàng hóa. |

### 3.3. Câu hỏi mở để nhóm chốt Ngành & Kênh
1. Team chọn **ưu tiên GTM ngành Bán lẻ hàng hóa đa kênh trước** (chiếm quy mô `31 tỷ USD` & `77,5%` tần suất COD) rồi mở **F&B (`GrabFood/ShopeeFood`) ở Pha 1.5**, hay thiết kế BRD dùng chung ngang hàng cho cả Bán lẻ + F&B ngay từ đầu?
2. Trên mặt trận kênh tích hợp, Gấm có đồng ý xếp thứ tự ưu tiên trên Business Flow & Wireframe là: **Sao kê ngân hàng + VietQR** → **COD (`GHN, GHTK, J&T`)** → **Sàn TMĐT (`Shopee, TikTok Shop`)** → **Ví & Cổng (`VNPAY, MoMo, ZaloPay`) / POS** → **Food App & Lazada**?

---

## 4. Mô hình Kinh doanh & Định vị Cạnh tranh VPBank Alternative (Mục 6.3)

### 4.1. Hai Phương án Thương mại hóa (Monetization Options)

| Phương án | Mô tả cơ chế | Bằng chứng Ủng hộ & Phản bác (từ File 1) |
| :--- | :--- | :--- |
| **Hướng 1: Thu phí SaaS trực tiếp** *(vd. thu thuê bao tháng của Merchant)* | Merchant trả phí định kỳ để dùng tính năng đối soát AI & cảnh báo thất thoát. | • **Điểm yếu lớn:** Thị trường phần mềm bán hàng + HĐĐT + loa thông báo cho SME/HKD đã bước vào cuộc đua miễn phí (MB `mSeller` miễn phí, ACB gói `30 triệu`, Vietcombank `Merchant Up`, và chính **Shop Thịnh Vượng Pro** của VPBank đang miễn phí phần mềm + HĐĐT không giới hạn). Cộng thêm **`81,5%` HKD sụt doanh thu** và tỷ lệ đóng cửa DN siêu nhỏ `22,7%`, rào cản thu phí SaaS là rất cao. |
| **Hướng 2: Embedded Freemium (`0 VNĐ` phí SaaS lõi) gắn Tài khoản Quyết toán Chính tại VPBank** | Miễn phí lớp đối soát & cảnh báo cốt lõi ngay trong `VPBank NEOBiz` / `Shop Thịnh Vượng Pro` khi merchant đặt VPBank làm **Primary Settlement Account**; mở bán chéo tín dụng có Consent và dịch vụ trả phí nâng cao (tuỳ chọn). | • **Đánh trúng nút thắt tài chính VPBank 9T/2026:** Chi phí lãi VPBank tăng **`+80,9%` YoY** (lên gần `54.099 tỷ`, do phụ thuộc chứng chỉ tiền gửi kỳ hạn `<12T` tăng `3,85×`), vượt xa thu nhập lãi (`+49,3%`), trong khi CASA cuối 2025 là **`15,3%`** (`96.301 tỷ`). Trên nền Tiền gửi KH Q3/2026 **`793.047 tỷ`**, mỗi **`+1,0 điểm %` CASA** mang lại **`+7.930,47 tỷ` vốn rẻ**.<br>• **Mở khóa tín dụng & dịch vụ:** Kết nối trực tiếp vào `Grow Online` (`500tr`), `Thấu chi` (`1,5 tỷ`, cần lịch sử **3 tháng tại VPBank**), `Tín chấp SME` (`3 tỷ`), `Tín chấp HKD theo doanh thu TMĐT` (`1 tỷ`), trong bối cảnh **lãi thuần dịch vụ VPBank 9T/2026 đang tăng `+76,3%` YoY**. |

- **Câu hỏi mở cho nhóm:** Trong BRD, team chọn **Hướng 2 (Embedded Freemium gắn Primary Settlement Account)**, hay muốn kết hợp thêm gói thu phí nâng cao *(vd. cho chuỗi nhiều chi nhánh hoặc xuất hồ sơ đối soát sâu)*?

### 4.2. Khung Định vị Cạnh tranh & 5 Guardrails Bắt buộc cho VPBank Alternative (Mục 6.3)

- **Điểm khác biệt cốt lõi trước đối thủ (Techcombank, ACB, MB, Vietcombank, VNPAY):**
  - Không cạnh tranh bằng giá phí thẻ (vì Techcombank công khai SoftPOS `15.000đ/tháng`, ACB công khai QR xuyên biên giới `≤ 0,55%`, còn biểu phí `% MDR` & `SLA T+n` từ `01/08/2026` của VPBank **Không công bố công khai**).
  - Các ngân hàng đối thủ hiện mới dừng ở đối soát giao dịch chảy qua tài khoản nội bộ (như Tài khoản định danh Techcombank, Acceptance Portal ACB) hoặc phần mềm bán hàng/HĐĐT (MB mSeller, Shop Thịnh Vượng Pro). **Khoảng trống chưa ai giải quyết công khai** là **đối soát tự động xuyên hệ thống cả tiền đang kẹt ngoài ngân hàng** (Shopee, TikTok Shop, GHN/GHTK/J&T, ví VNPAY/MoMo/ZaloPay và sao kê ngân hàng khác).
- **4 Sản phẩm VPBank Alternative (từ `vpbank-merchant-services-snapshot.md` & Hồ sơ 1):**
  1. **MerchantQR / QR Payment (ShopQR)** + **Loa Thịnh Vượng** *(VietQR tức thời 24/7 `<500tr`, đa chuẩn VietQR/Visa/MC/UnionPay, QR xuyên biên giới Thái Lan/Campuchia; Zero Fee 2026 đăng ký mới; phí nguồn thẻ/xuyên biên giới sau `01/08/2026`: **"Không công bố công khai (cần liên hệ thỏa thuận)"**)*.
  2. **POS & SmartPOS** *(150.000 POS cuối 2024, tích hợp Shop Thịnh Vượng Pro; biểu phí cũ trước `01/08/2026`: thẻ nội địa `0,7%` chưa VAT, thuê `220.000đ/tháng` miễn nếu ≥ `60tr/tháng`; sau `01/08/2026`: **"Không công bố công khai (cần liên hệ thỏa thuận)"**)*.
  3. **SoftPOS (Tap2Phone / NEO Accept)** *(NFC Android ≥ 10 kích hoạt 100% online; biểu phí cũ 2024 trước `01/08/2026`: `50.000đ/tháng` miễn nếu ≥ `100tr/tháng`; `% MDR` sau `01/08/2026`: **"Không công bố công khai (cần liên hệ thỏa thuận)"**)*.
  4. **EcomPay Gateway (Standard/Platinum) & Simplify** *(Pay-by-Link, EMV 3-D Secure; ưu đãi theo kỳ; biểu phí & SLA sau `01/08/2026`: **"Không công bố công khai (cần liên hệ thỏa thuận)"**)*.
- **5 Guardrails Bắt buộc trên UX/AI (Mục 6.3):**
  1. Khi lựa chọn tối ưu không phải VPBank, **luôn hiển thị kèm VPBank Alternative tương ứng gần nhất** (chú ý trung thực: VPBank *không thay thế được hãng vận chuyển COD*, nên gợi ý chuyển khách lặp lại sang trả trước qua Pay-by-Link EcomPay / MerchantQR).
  2. **Cấm dùng biểu phí sandbox** gán làm biểu phí thật của VPBank.
  3. Biểu phí `% MDR` và `SLA T+n` VPBank từ `01/08/2026` luôn hiển thị **"Không công bố công khai (cần liên hệ thỏa thuận)"**.
  4. Mọi số liệu phí cũ (POS `220k`, SoftPOS `50k`, thẻ nội địa `0,7%`) bắt buộc gắn nhãn *"biểu phí trước `01/08/2026`, có thể đã thay đổi"*.
  5. Mọi ước tính lợi ích tiết kiệm bằng con số phải gắn nhãn **`[Giả định minh họa]`**.

---

## 5. Khung Pháp lý 2026 cho 5 Lớp Bảo vệ Người dùng (Mục 6.4) & Hướng Meaningful AI

### 5.1. Bản đồ Pháp lý 2026 làm nền cho BRD & Use Cases (Mục 6.4)

| Lớp Bảo vệ Người dùng (Mục 6.4) | Căn cứ Pháp lý 2026 (Đã kiểm chứng trong File 1) | Yêu cầu Nghiệp vụ đưa vào BRD / Use Cases |
| :--- | :--- | :--- |
| **1. Proposal-Only** *(Chỉ đề xuất)* | • **TT 15/2024/TT-NHNN**, **TT 18/2024/TT-NHNN** & **TT 40/2024/TT-NHNN:** Rút ngắn thời hạn giải quyết tra soát, khiếu nại xuống **≤ 30 ngày làm việc** → gửi khiếu nại / điều chỉnh sổ sách là hành vi có hệ quả pháp lý, không thể để AI tự thực thi. | AI tuyệt đối không có nút/API tự hoàn tiền, tự ghi sổ hoặc tự gửi email khiếu nại; mọi đầu ra của AI là bản nháp chờ duyệt (`PROPOSED`). |
| **2. Maker-Checker 1/2 Cấp** | • **NQ 198/2025/QH15** (xóa thuế khoán `01/01/2026`) & **NĐ 70/2025/NĐ-CP** (HĐĐT ≥ 1 tỷ) → sai lệch ghi nhận doanh thu/hoàn trả làm sai tờ khai thuế, chịu rủi ro truy thu và xử phạt *(mức `5–25 triệu đồng` cần bổ sung Nghị định/URL)*. | Mọi hành động cần ít nhất 1 người duyệt định danh; khoản **có giá trị `> 1.000.000 VNĐ` HOẶC có sửa sổ kế toán** bắt buộc có **người duyệt thứ 2 định danh** (`Checker 2 ≠ Checker 1 ≠ Maker`). |
| **3. Immutable Audit Trail** | • **TT 15/18/40/2024** (hồ sơ tra soát 30 ngày LV); **TT 25/2025/TT-NHNN** (TK đứng tên HKD); **NĐ 68/2026/NĐ-CP** (K4 Đ13 khai báo mọi TK/ví với thuế). | Lưu nhật ký không thể sửa/xóa ghi rõ ai đề xuất, ai duyệt 1/2, thời điểm và liên kết chứng từ gốc; hỗ trợ xuất gói chứng từ tra soát. |
| **4. Explicit Consent Gate** | • **Điều 9 Luật 91/2025/QH15** & **Điều 5 NĐ 356/2025/NĐ-CP** *(thay NĐ 13/2023)*: Đồng ý tự nguyện, **tách biệt từng mục đích**, sự im lặng không được coi là đồng ý; phản hồi rút đồng ý trong **02 ngày làm việc**, ngừng xử lý trong **12 ngày**. | Tách rời quyền `Đối soát nội bộ` và quyền `Chia sẻ doanh thu đã xác minh để xét cấp tín dụng`; cho phép chủ shop rút lại Consent bất kỳ lúc nào. |
| **5. Privacy & Tenant Isolation** | • **Khoản 1 Điều 2 Luật 91/2025:** *Dữ liệu cá nhân sau khi khử nhận dạng không còn là dữ liệu cá nhân.*<br>• **Điều 20–22 & Điều 30:** DPIA cho AI/ngân hàng gửi **Cục A05 (Bộ Công an)**, cập nhật `06 tháng/lần`.<br>• **Điều 8 & Điều 29 NĐ 356:** Phạt tới **5% doanh thu** (xuyên biên giới), **10×** khoản thu (mua bán DLCN), **3 tỷ** vi phạm khác; báo sự cố trong **72 giờ**. | Mask/khử nhận dạng 100% PII người mua tại hạ tầng nội địa trước khi đưa vào LLM, log, UI và video demo; cô lập tuyệt đối dữ liệu giữa từng merchant. |

### 5.2. Định hướng Kiến trúc Meaningful AI *(Đề xuất từ góc độ pháp lý/BA để PO tham khảo và chốt kỹ thuật)*

- **Tách 2 tầng bảo toàn 100% độ chính xác & tuân thủ Khoản 1 Điều 2 Luật 91/2025:**
  - **Tầng 1 (Deterministic Engine + Lớp Khử nhận dạng PII nội địa):** Thực hiện toàn bộ phép tính tiền, lịch SLA, đối khớp chứng từ và gắn 22 mã lỗi chuẩn bằng code xác định (`0%` ảo giác số liệu), đồng thời khử nhận dạng toàn bộ PII trước khi ra khỏi hạ tầng nội địa.
  - **Tầng 2 (Meaningful AI Agent):** Không lặp lại bảng lỗi sẵn có, mà tập trung vào 5 bài toán cần suy luận ngôn ngữ/ngữ cảnh thực sự: (1) giải mã nội dung chuyển khoản P2P tự do bị thiếu/lệch mã đơn; (2) đọc ghi chú vận hành phi cấu trúc từ ticket và cảnh báo nếu mâu thuẫn sao kê thực tế; (3) tổng hợp rủi ro cấp merchant & tư vấn chuyển dịch kênh thanh toán kèm VPBank Alternative đúng guardrails Mục 6.3; (4) soạn gói hồ sơ tra soát đúng đối tác/hạn chót `≤ 30 ngày LV`; (5) xếp hạng ưu tiên (tiền khách thừa #1 → tiền rủi ro → lỗi sổ sách) và giải thích chặn báo động giả cho giao dịch đang trong hạn SLA.
- **Lưu ý hạ tầng cho VPBank (`Câu Q5`):** Do giá LLM API đã giảm ~80% (`Gemini 2.5 Flash-Lite` `$0,10/$0,40` hoặc `GPT-4o mini` `$0,15/$0,60` per 1M tokens) nhưng rủi ro pháp lý chuyển DLCN xuyên biên giới rất nặng (phạt tới `5% doanh thu`), phương án đề xuất là **Hybrid Compliance** (Tầng 1 + PII Masking chạy Private Cloud nội địa; Tầng 2 dùng Model-Agnostic Router với 0% PII — hoặc chuyển 100% sang mô hình nguồn mở nội địa nếu VPBank yêu cầu). **Quyết định thiết kế kỹ thuật cuối cùng do PO/Lead AI Mai Tiến Huy chốt.**

---

## 6. Ghi chú Kỹ thuật Tách biệt — Kiểm tra Tương thích Phạm vi MVP
*(Mục này **KHÔNG** dùng để lập luận chọn phân khúc hay chiến lược thị trường; chỉ dùng để kiểm tra độ khớp kỹ thuật với đề bài BTC trước khi BA & Tech chốt scope.)*

1. **Tính tương thích của mọi phương án phân khúc với bài chấm MVP:** Dù ở Mục 2, Yến và Gấm chọn Phương án A, B hay C cho chiến lược kinh doanh, code Engine đối soát của team vẫn phải xử lý sạch **100% toàn bộ 40 shop (`24 company` + `16 household`) và 2.400 đơn (`7 kênh`)** đúng theo yêu cầu bắt buộc của đề bài. Nhờ vậy, hệ thống luôn demo đầy đủ 2 merchant bắt buộc (`MCH-018` và `MCH-011`) mà không cần ép phân khúc thị trường theo dataset.
2. **Xử lý chuẩn AML cho dòng vốn bất thường trên `MCH-018` (`BNK-000865: +80.000.000đ BO SUNG VON LUU DONG`):**
   - Đối chiếu luật thật: `80.000.000đ` chỉ bằng **`20%`** ngưỡng báo cáo tiền mặt (`400 triệu/ngày`, **QĐ 11/2023/QĐ-TTg**) và **`16%`** ngưỡng chuyển tiền điện tử trong nước (`500 triệu`, **TT 09/2023 & TT 27/2025/TT-NHNN**).
   - Xử lý đúng trong Business Flow & Use Cases: phân loại là **dòng tiền phi doanh thu — bổ sung vốn** (không tính vào doanh thu chịu thuế), **không dán nhãn "nghi rửa tiền"** để tránh báo động giả, lưu Audit Trail theo dõi lũy kế, và chỉ mở gợi ý hạn mức tín dụng sau Consent Gate.
3. **Các ứng viên Mở cho Tình huống Demo #4 (Chờ Yến, Gấm & Huy chọn):**
   - Ba đơn bắt buộc của BTC đã phủ: Case 1 `ORD-00047` (quá hạn COD, `+418.460đ`, duyệt 1 cấp), Case 2 `ORD-00373` (thu trùng VNPAY, `-922.807đ`, duyệt 2 cấp *do sửa sổ* TK `3387`), và Case 3 `ORD-02186` (`IN_TRANSIT`, `0đ`, *no action, wait*).
   - **3 hướng ứng viên cho Case #4** để team thảo luận & chọn:
     - *Ứng viên 1 — `ORD-00985` (`MCH-011`, J&T COD `1.761.000đ`, net `1.723.585đ`):* Minh họa nhánh **duyệt 2 cấp do vượt ngưỡng `> 1.000.000 VNĐ`** ngay trên shop bắt buộc `MCH-011`. *(Điều kiện kỹ thuật: Engine của Thịnh chạy chuẩn ngày chốt `2026-12-02 23:59:59` phải xác nhận `ORD-00985` đã quá hạn/`is_exception = 1`; nếu vẫn đang `IN_TRANSIT` thì tự động lọc trong output của engine đơn ngoại lệ trên `MCH-011`/`MCH-018` có `abs(open_exposure_vnd) > 1.000.000` mà không hardcode ID.)*
     - *Ứng viên 2 — `ORD-00085` (`MCH-018`, VNPAY `failed – POS timeout`, `263.000đ`):* Minh họa đối chiếu sai lệch trạng thái failed giữa POS/OMS và cổng thanh toán ngay trên `MCH-018`.
     - *Ứng viên 3 — Lỗi thuần sổ sách (`open_exposure_vnd = 0` nhưng `is_exception = 1`):* Chọn `STALE_FEE_SCHEDULE` (MoMo tăng phí từ `15/10/2026`) hoặc `WITHHOLDING_NOT_ACCRUED` để làm nổi bật năng lực đọc hợp đồng có hiệu lực theo ngày và kiểm soát nghĩa vụ thuế.

---

## 7. Hạn chế Dữ liệu & 8 Câu hỏi Vàng cho Mentor #1 (`13/12`) và VPBank (`14/12`)

### 7.1. Hạn chế Dữ liệu (7 chỉ tiêu giữ nguyên + 3 cờ URL cần bổ sung trước BRD)
1. **7 chỉ tiêu "Không có nguồn công khai" (không tự bịa số):** (i) % doanh thu tách riêng Website D2C; (ii) tăng trưởng riêng giao dịch thẻ POS 2025–2026; (iii) % rò rỉ doanh thu trung bình tại VN/ĐNÁ; (iv) thiệt hại riêng từ bill chuyển khoản giả; (v) khảo sát định lượng giờ đối soát thủ công riêng tại VN; (vi) lương chuẩn hóa riêng cho nhân sự Ops/CSKH Merchant ngân hàng; (vii) chuẩn mức CapEx xây dựng hệ thống AI đối soát tại VN.
2. **3 chỉ số từ hồ sơ gốc cần nhóm bổ sung URL / số hiệu Nghị định trước khi nộp BRD:**
   - Khảo sát VCCI `04/2026`: `81,5%` HKD sụt giảm doanh thu năm 2025;
   - `MB mSeller > 15.000 HKD` & QR động miễn phí;
   - Mức xử phạt hành chính về thuế `5–25 triệu đồng`.

### 7.2. 8 Câu hỏi Vàng cho Mentor #1 (`13/12`) & VPBank Workshop #2 (`14/12`)

| # | Đối tượng | Câu hỏi Trọng tâm | Tác động trực tiếp |
|:-:|:---|:---|:---|
| **Q1** | **VPBank (`14/12`)** | Với Mục 6.3: đội có được hiển thị biểu phí cũ có ngày (`POS 0,7%` `01/09/2023`; `SoftPOS 50k` 2024) kèm nhãn *"trước 01/08/2026"*, hay **chỉ** ghi *"Không công bố công khai (cần liên hệ thỏa thuận)"*? VPBank có gợi ý khung `[Giả định minh họa]` cho mô hình ROI không? | Tránh lỗi Mục 6.3 (`25%` MVP). |
| **Q2** | **VPBank (`14/12`)** | Agent nên định vị ưu tiên trên **`VPBank NEOBiz` (SME)** hay **`Shop Thịnh Vượng Pro` (HKD)**, hay lộ trình 2 Pha có khớp định hướng chiến lược VPBank 2027? | Xác thực phân khúc (`30%` BA). |
| **Q3** | **VPBank (`14/12`)** | Doanh thu đã xác minh từ tài khoản ngân hàng khác (có Consent) có được xét sớm `Grow Online` / `Thấu chi` (hiện yêu cầu 3 tháng tại VPBank), hay bắt buộc chuyển **Primary Settlement Account** về VPBank trước? | Chốt logic Consent Gate & kéo CASA. |
| **Q4** | **VPBank (`14/12`)** | **`EcomPay Gateway`** hiện có cơ chế chống thu trùng (`idempotency key` / khóa `provider_txn_id`) và `SLA T+n` tiêu chuẩn nào để đội tư vấn trung thực? | Chuẩn xác phần VPBank Alternative. |
| **Q5** | **VPBank (`14/12`)** | VPBank có chấp nhận gọi **Cloud LLM API** sau khi khử nhận dạng 100% PII (**Khoản 1 Điều 2 Luật 91/2025/QH15**), hay bắt buộc **100% Private Cloud / On-Premise nội địa**? Có cần DPIA gửi Cục A05 ngay từ MVP? | Chốt kiến trúc Lớp 5 (`25%` Solution Design). |
| **Q6** | **VPBank (`14/12`)** | Nếu triển khai cho **HKD 1 chủ**, ai đủ tư cách pháp lý làm **Người duyệt thứ 2 định danh** theo chuẩn kiểm soát ngân hàng (kế toán dịch vụ, người được ủy quyền trên tài khoản, hay RM)? | Giữ chuẩn Lớp 2 Maker-Checker. |
| **Q7** | **Mentor #1 (`13/12`)** | Cho **Case #4 tự chọn**, nên chọn trường hợp **khoản ngoại lệ `> 1 triệu` (duyệt 2 cấp)** hay một lỗi **thuần sổ sách (`STALE_FEE_SCHEDULE` / `WITHHOLDING_NOT_ACCRUED`)** để đạt điểm cao nhất? Khoản `+80tr` bổ sung vốn nên định vị thuần *"phi doanh thu"* hay nhấn mạnh thêm *"theo dõi lũy kế AML"*? | Khóa Demo trước `15/12`. |
| **Q8** | **Mentor #1 (`13/12`)** | Trong giới hạn `≤ 10 slides` của Project Overview, nên trình bày **ROI song song Merchant + VPBank** trên cùng 1 slide hay tách 2 slide? Mức chấp nhận `[Giả định minh họa]` cho CapEx/OpEx của giám khảo như thế nào? | Tối ưu điểm `20%` Tech Docs & Presentation. |
