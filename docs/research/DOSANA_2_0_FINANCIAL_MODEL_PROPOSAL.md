# ĐỀ XUẤT MÔ HÌNH TÀI CHÍNH DOSANA 2.0 — EMBEDDED & PHASED INVESTMENT MODEL

> **Dự án:** **DOSANA** — *AI Merchant Revenue Assurance Agent* (Hack4Biz 2026 · Vòng 2 · Topic 2 · Đội **NEU mở rộng**)  
> **Tính chất tài liệu:** Tài liệu đề xuất chuẩn hóa và thay thế phần Dự toán Tài chính cũ (`BRD_DOSANA_v1.1.md` Mục 13/Phụ lục B và `docs/research/roi_model.py`), dùng để **PM – PO – BA thống nhất 1 nguồn sự thật duy nhất**, gửi **cố vấn chuyên môn phản biện**, và làm nền tảng đồng bộ cho **File bảng tính Excel/Google Sheets**, **Business Model Canvas**, **BRD** và **Project Overview Slides**.  
> **Phiên bản:** `v2.1 (Audit-Grade — Đầy đủ Giải trình Thay đổi Công thức & Truy xuất Nguồn tài liệu)`  
> **Ngày lập:** 18/12/2026  
> **Kỷ luật kiểm chứng bắt buộc:**
> 1. Mọi tham số không có trong đề bài BTC hoặc không do VPBank công bố công khai đều gắn nhãn **`[GIẢ ĐỊNH]`** kèm đơn vị phụ trách thẩm định tại VPBank.
> 2. Mọi số liệu được truy xuất đích danh tới **mã nguồn tài liệu (`BTC-*`, `VPB-*`, `LAW-*`, `MKT-*`, `INT-*`)** ở Mục 3.
> 3. Mô hình tính trên cơ sở **trước thuế (Pre-tax)** và đóng vai trò *Hypothesis-driven Business Case* trước Pilot — **tuyệt đối không** lấy dữ liệu sandbox (`40` shop / `2.400` đơn) hay kết quả của tổ chức nước ngoài làm dự báo ROI cho VPBank.

---

## 0. TỪ ĐIỂN THUẬT NGỮ TÀI CHÍNH (GIẢI THÍCH BẰNG TIẾNG VIỆT ĐỜI THƯỜNG)

- **`CapEx` (Chi phí đầu tư ban đầu):** Tiền bỏ ra theo đợt để xây dựng, tích hợp, kiểm thử và triển khai hệ thống (Năm 0 cho Pilot và Năm 2 cho mở rộng Scale-up).
- **`OpEx cố định` (Định phí vận hành hằng năm):** Tiền duy trì hệ thống sống hằng năm (hạ tầng nền, nhân sự vận hành dùng chung, bảo mật, cập nhật luật/biểu phí), tăng theo nấc quy mô tệp.
- **`OpEx biến đổi` (Biến phí theo từng shop):** Tiền phát sinh thêm mỗi khi có thêm 1 cửa hàng hoạt động (tiền gọi AI/token, lưu trữ dữ liệu tăng thêm, hỗ trợ khách hàng).
- **`Contribution Margin` (Biên đóng góp ròng / shop / năm):** Bằng `Tổng lợi ích trực tiếp 1 shop mang lại − Biến phí phục vụ 1 shop`. Đây là thước đo sống còn: nếu dương (`> 0`), càng mở rộng càng có tiền bù định phí; nếu âm (`< 0`), **càng mở rộng càng lỗ sâu**.
- **`CASA` & `CASA Spread` (`3,5%`):** `CASA` là tiền gửi không kỳ hạn trên tài khoản thanh toán của chủ shop (lãi suất trả khách rất thấp, ~`0,1%–0,5%/năm`). Khi ngân hàng dùng nguồn vốn rẻ này thay cho nguồn vốn huy động đắt hơn (`COF`), chênh lệch tiết kiệm vốn ròng sau dự trữ bắt buộc và điều chuyển vốn nội bộ (`FTP`) gọi là **`CASA Spread`**.
- **`Merchant Acquiring` & `Biên đóng góp ròng` (`0,10%`):** Là thu nhập ngân hàng nhận được khi chủ shop dùng `MerchantQR`, `POS/SmartPOS/SoftPOS`, `EcomPay`. **Biên đóng góp ròng (`0,10%` = `10 bps`)** là phần còn lại *sau khi* ngân hàng trừ phí chuyển mạch (NAPAS/tổ chức thẻ), chi phí thiết bị và ưu đãi — thấp hơn nhiều so với biểu phí gộp công bố (`0,3%–0,7%`).
- **`NPV @ 12%` (Giá trị hiện tại ròng chiết khấu `12%/năm`):** Tiền thu ở Năm 1, 2, 3 phải quy đổi về giá trị hôm nay (Năm 0) bằng cách chia cho `(1 + 12%)^t` (Năm 1 chia `1,12`; Năm 2 chia `1,2544`; Năm 3 chia `1,404928`). `NPV > 0` là sinh lời vượt kỳ vọng `12%/năm`; `NPV = 0` là hòa vốn chiết khấu.
- **`Stage-Gate` (Giải ngân qua cổng kiểm soát):** Không cam kết toàn bộ ngân sách ngay từ đầu; chỉ giải ngân khoản nhỏ làm Pilot, cuối Năm 1 phải vượt qua **4 cổng KPI định lượng (Go/No-Go)** mới mở khóa khoản đầu tư mở rộng — nếu không đạt thì dừng ngay để cắt lỗ.

---

## 1. BỐI CẢNH ĐỀ XUẤT & VÌ SAO PHẢI THAY ĐỔI MÔ HÌNH TÀI CHÍNH CŨ?

Trong bộ hồ sơ hiện tại của đội đang có **2 mô hình tài chính bị lệch pha nhau** (`docs/research/roi_model.py` trên nhánh `develop` vs `BRD_DOSANA_v1.1.md` Mục 13 & Phụ lục B), đồng thời phát sinh **4 điểm yếu lớn** khi đối chiếu với phản biện thực tế của Mentor buổi 2 (`17/12/2026` — `Mentor-buoi-2-H4B.md`) và thiết kế sản phẩm/kỹ thuật mới nhất (`AI_ARCHITECTURE_FLOW.md`):

1. **Lệch số liệu nội bộ ngay trong repo:** `roi_model.py` cũ tính gộp sẵn lợi ích tín dụng (`2,785tr/shop/năm`) và dùng `annual_ramp = [0,4; 0,75; 1,0]` cho NPV `-9,32 tỷ` (ở `2.500` SME), trong khi `BRD v1.1` đã tách tín dụng ra ngoài (`1,525tr/shop/năm`) và dùng `20% / 50% / 80%` làm ramp 3 năm cho NPV **`-10,91 tỷ`**. Theo quy định Hack4Biz (`BTC-02`), lệch số giữa các tài liệu nộp bị trừ nặng (`10–20 điểm`).
2. **Không trả lời được câu hỏi trực diện của Mentor (`17/12/2026`):** *"Kế hoạch tài chính phải trả lời được vì sao là 7 tỷ."* Thực chất, con số `CapEx 7,5 tỷ` + `OpEx cố định 3,0 tỷ/năm` ở bản cũ được ước lượng theo kiểu **xây một phần mềm độc lập từ con số 0** (tự dựng hạ tầng, bảo mật, hệ thống định danh riêng) rồi đem ép lên tệp nhỏ `2.500` SME — trái ngược với định vị thực tế của DOSANA là **phân hệ nhúng trên hệ sinh thái sẵn có của VPBank (`NEOBiz / Shop Thịnh Vượng`)**.
3. **Đứt gãy giữa Tài chính và Tính năng Sản phẩm + Kiến trúc Kỹ thuật:**
   - Mục 6.3 của đề bài (`BTC-01`) và Luồng 2 của AI Service (`INT-03`) được thiết kế để gợi ý chuyển sang dịch vụ thanh toán VPBank (`MerchantQR / POS / EcomPay`), nhưng mô hình tài chính cũ lại để **doanh thu thanh toán = `0đ`**.
   - Kiến trúc AI mới của đội (`INT-03`) đã tối ưu chi phí cực sâu bằng nhánh `0-LLM`, phân tầng `System 1/2`, kho RAG file JSON cục bộ (`0đ` Vector DB) và cache kết quả, nhưng `BRD v1.1` cũ vẫn dự toán riêng `Cloud 1,2 tỷ/năm` và `LLM/RAG cố định 0,3 tỷ/năm` cho chỉ `500–2.000` shop.
4. **Vừa "lạc quan ngầm" ở chỗ không nên, vừa "thiếu cơ chế cắt lỗ":** Bản cũ mặc định **`100%`** shop dùng miễn phí đều mang thêm `35 triệu` CASA và gộp thẳng `300k/shop` tiết kiệm vận hành VPBank (soft savings) vào Cơ sở, nhưng lại không có bất kỳ ngưỡng kiểm soát **Stage-Gate** nào nếu Pilot thất bại (Kịch bản Thấp lỗ sâu tới `-15,31 tỷ`).

---

## 2. GIẢI TRÌNH CHI TIẾT 7 THAY ĐỔI CÔNG THỨC & CẤU TRÚC (TẠI SAO ĐỔI & CHẶT CHẼ HƠN Ở ĐÂU?)

Đây là trọng tâm kiểm toán của bản đề xuất: **từng công thức thay đổi đều được đặt cạnh bản cũ để chứng minh bản mới chặt chẽ hơn về nghiệp vụ ngân hàng, không phải cắt bừa chi phí để "làm đẹp NPV".**

| # | Hạng mục thay đổi | Cách tính / Công thức CŨ (`BRD v1.1` / `roi_model.py`) | **Cách tính / Công thức MỚI (`DOSANA 2.0`)** | **Nguyên nhân phải đổi & Chứng minh chặt chẽ hơn ở đâu** |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Lợi ích CASA / shop / năm** | `35.000.000 × 3,5%` = **`1.225.000đ`**<br>*(Mặc định `100%` shop dùng app đều chuyển CASA về VPBank)* | **`50%` × `35.000.000 × 3,5%`** = **`612.500đ`**<br>*(Tách riêng biến `Tỷ lệ chuyển đổi CASA`: Thấp `30%` / Cơ sở `50%` / Cao `65%`)* | **Lỗ hổng bản cũ:** Giả định `100%` người dùng công cụ miễn phí đều dồn tiền về VPBank là phi thực tế vì SME thường dùng song song 2–3 ngân hàng.<br>**Chặt chẽ hơn:** Giảm một nửa giả định chuyển đổi (`100% → 50%`), tách biến chuyển đổi để có thể **kiểm chứng độc lập bằng nhóm đối chứng** trong Pilot. |
| **2** | **Lợi ích Merchant Acquiring / shop / năm** | **`0đ`** *(Hoàn toàn bỏ trống dù Mục 6.3 đề bài yêu cầu gợi ý dịch vụ thanh toán VPBank)* | **`40%` × `30.000.000/tháng` × `12` × `0,10%`** = **`144.000đ`**<br>*(Thấp `20% / 20tr / 0,08%`; Cao `60% / 40tr / 0,12%`)* | **Lỗ hổng bản cũ:** Đứt gãy giữa Tài chính và Sản phẩm (xây cả Luồng 2 gợi ý `MerchantQR/POS/EcomPay` nhưng ghi nhận `0đ` doanh thu).<br>**Chặt chẽ hơn:** Khớp 100% với Mục 6.3 (`BTC-01`) & Biểu phí `01/08/2026` (`VPB-03`), nhưng **không lấy biểu phí gộp `0,3%–0,7%`** mà chiết khấu mạnh về **biên đóng góp ròng `0,10%` (`10 bps`)** sau chi phí chuyển mạch/thiết bị/ưu đãi. |
| **3** | **Phân tầng Tiết kiệm vận hành VPBank (`300k`) & Tín dụng (`1,26tr`)** | `roi_model.py` gộp **cả 2** vào Cơ sở (`2,785tr/shop`).<br>`BRD v1.1` tách Tín dụng nhưng vẫn gộp `Ops 300k` vào Cơ sở (`1,525tr/shop`). | **Tách cả 2 ra khỏi Kịch bản Cơ sở:**<br>• **Tầng 1 (Cơ sở):** Chỉ tính `CASA + Acquiring` = **`756.500đ/shop`**.<br>• **Tầng 2 (Có điều kiện):** `Ops VPBank +300k` → riêng Kịch bản mở rộng 1 (`NPV +1,21 tỷ`).<br>• **Tầng 3 (P2 Future):** `Tín dụng +1,26tr` → chỉ tính từ **Năm 2–3** khi có Consent & thẩm định VPBank (`NPV +6,41 tỷ`). | **Lỗ hổng bản cũ:** Trộn *tiết kiệm giờ làm lý thuyết* (soft savings) và *doanh thu cho vay P2* vào dòng tiền gốc.<br>**Chặt chẽ hơn:** Đúng kỷ luật tài chính ngân hàng — **Tầng 1 chỉ gồm dòng tiền trực tiếp gắn với hành vi thanh toán/tiền gửi**; Tầng 2 chỉ công nhận khi giải phóng được chi phí thật; Tầng 3 tuân thủ tuyệt đối ranh giới DOSANA không chấm điểm tín dụng (`BTC-01`). |
| **4** | **Cấu trúc đầu tư `CapEx` & Quản trị rủi ro** | **`7,50 tỷ` cam kết 100% ngay Năm 0** *(theo kịch bản xây hệ thống độc lập, không có điểm dừng lỗ)* | **`1,50 tỷ` (Năm 0 — Pilot) + `0,50 tỷ` (Năm 2 — Scale-up có điều kiện)** = **`2,00 tỷ`** *(Incremental CapEx nhúng lên hạ tầng VPBank, khóa qua 4 cổng Stage-Gate)* | **Lỗ hổng bản cũ:** Phí phạm vốn cố định cho hạ tầng mà VPBank (`NEOBiz / Shop Thịnh Vượng`) đã có sẵn; nếu Pilot hỏng mất trắng toàn bộ cam kết.<br>**Chặt chẽ hơn:** Bóc tách rõ **Man-Month & đơn giá tăng thêm**, đồng thời chứng minh định lượng cơ chế **Stage-Gate cắt lỗ** (cắt `48,3%` NPV lỗ ở Kịch bản Thấp, từ `-3,94 tỷ` xuống `-2,04 tỷ`). |
| **5** | **Cấu trúc `OpEx cố định` & Tách bạch chi phí AI** | **`3,00 tỷ/năm` cứng mọi năm** (gồm `Cloud 1,2 tỷ` + `LLM/RAG cố định 0,3 tỷ/năm`) + biến phí `200k/shop` | **Tăng theo 3 nấc quy mô:** `600tr` (Y1) → `800tr` (Y2) → `1.200tr` (Y3), dùng **Shared FTE** (`0,4 → 0,65 → 1,0 FTE`).<br>Biến phí `200k/shop` bóc rõ: **`40k` AI** + `60k` Cloud/DB + `100k` Support. | **Lỗ hổng bản cũ:** Gánh định phí cho `500` shop ngang với `50.000` shop; tính trùng chi phí AI giữa cố định và biến đổi; mâu thuẫn với kiến trúc tiết kiệm token của team AI.<br>**Chặt chẽ hơn:** Gắn trực tiếp vào kiến trúc thực tế `AI_ARCHITECTURE_FLOW.md` (`INT-03`: nhánh `0-LLM`, `Fast/Slow`, `Local JSON RAG`, `Backend Cache`) để chứng minh `40k/shop/năm` không bị "đốt token". |
| **6** | **Tệp khách hàng & Cách dùng tỷ lệ Phụ lục B (`20% / 50% / 80%`)** | `BRD v1.1`: giữ cứng `2.500` SME suốt 3 năm (`500 / 1.250 / 2.000`) rồi mới viết ghi chú mở rộng `10.000` ở ngoài.<br>`roi_model.py`: chạy 2 kịch bản rời với `ramp [0,4; 0,75; 1,0]`. | **1 lộ trình 2 giai đoạn liên hoàn trên 1 dòng tiền:**<br>• **Y1 (Pilot `2.500` SME):** Cơ sở đạt đúng `20%` = **`500`** shop (`Thấp 250 / Cao 750`).<br>• **Y2–Y3 (Scale-up `10.000` SME sau Stage-Gate):** Y3 bám đúng **`20% / 50% / 80%`** của Phụ lục B = **`2.000 / 5.000 / 8.000`** shop (`Y2 = 1.000 / 2.500 / 4.000`). | **Lỗ hổng bản cũ:** Tự mâu thuẫn giữa `roi_model.py` và `BRD v1.1`; giữ quy mô Pilot suốt 3 năm dù thực tế VPBank có `~200k` SME + gần `300k` *Shop Thịnh Vượng*.<br>**Chặt chẽ hơn:** Thống nhất 1 bộ số duy nhất giữa code, BRD và Slide; tệp `10.000` SME chỉ chiếm **`~3,3%`** tệp *Shop Thịnh Vượng* (hoàn toàn khả thi). |
| **7** | **Chỉ số kiểm soát đơn vị (`Contribution Margin`) & `SME FTE`** | Chưa theo dõi `Contribution Margin / shop`; `BRD v1.1` tính `~332 FTE-năm` SME trên tệp `2.500`. | Đưa **`Contribution Margin / shop`** (`-4,1k` / `+556,5k` / `+1.283,1k`) làm thước đo cổng Stage-Gate (Gate 2); tính đầy đủ **`SME FTE` tách riêng** theo đúng Phụ lục B–C (`156h/shop/năm ÷ 1.760h` = **`709 FTE-năm`** ở Cơ sở). | **Chặt chẽ hơn:** Phát hiện ngay Kịch bản Thấp **âm biên đóng góp (`-4.100đ/shop`)** → chứng minh bằng toán học tại sao bắt buộc phải dừng mở rộng ở Kịch bản Thấp; đồng thời tuân thủ trọn vẹn yêu cầu báo cáo `FTE` cho SME của BTC mà không trộn vào tiền VPBank. |

---

## 3. BẢNG TRUY XUẤT NGUỒN GỐC TÀI LIỆU & XUẤT XỨ TOÀN BỘ SỐ LIỆU (SOURCE TRACEABILITY REGISTRY)

### 3.1. Danh mục nguồn tài liệu gốc (Kiểm chứng được 100%)

| Mã nguồn | Tên tài liệu / Nguồn trích dẫn cụ thể | Mục / Thời điểm ban hành | Số liệu & Thông tin trích xuất sử dụng trong mô hình |
| :--- | :--- | :--- | :--- |
| **`BTC-01`** | **Đề bài Case Study Vòng 2:** `H4B_S1_Round_2_Topic_2_Case.pdf` | Mục 6.2, 6.3, 6.4; Phụ lục A, B, C (ban hành `08/12/2026`) | Khung `3 năm`, `3 kịch bản`, lãi suất chiết khấu **`r = 12%/năm`**, quy đổi **`1.760 giờ / FTE-năm`**, bộ tỷ lệ chuẩn **`20% / 50% / 80%`**, thời gian đối soát thủ công nền **`~6 giờ/shop/tuần`**, yêu cầu bán chéo kênh VPBank (Mục 6.3), nguyên tắc 5 lớp bảo vệ & không chấm điểm tín dụng (Mục 6.4). |
| **`BTC-02`** | **Sổ tay Vòng 2:** `[Official] HACK4BIZ COMPETITION SEASON 1 — ROUND 2 BOOKLET.pdf` | Mục 8.2 (Project Overview) & Tiêu chí chấm điểm | Trọng số Business Analysis **`30%`**, yêu cầu dự phóng `CapEx / OpEx / FTE / ROI / NPV` rõ ràng, và kỷ luật đồng bộ 100% số liệu giữa BRD, Code và Slide (lệch bị trừ `10–20 điểm`). |
| **`BTC-03`** | **Workshop #2 với VPBank (`14/12/2026`) & Ghi chú Mentor buổi 2 (`17/12/2026`)** | Tài liệu nội bộ `Mentor-buoi-2-H4B.md` | Đại diện VPBank (anh Đức Anh) xác nhận xu hướng **miễn phí phần lõi cho SME** để kéo **CASA** và **bán chéo**; Mentor buổi 2 đặt câu hỏi giải trình con số **`7 tỷ`** và gợi ý cân nhắc cơ chế thu phí theo lượng giao dịch/truy vấn tùy định hướng. |
| **`VPB-01`** | **Báo cáo Tài chính Ngân hàng mẹ & Hợp nhất VPBank Q3/2026** | Công bố `10/2026` *(tổng hợp trong `docs/research/09_bo_sung...md` & `BRD_DOSANA_v1.1.md`)* | **CASA NH mẹ `111.000 tỷ đồng`** (`+15%` YTD), tỷ lệ CASA **`14,1%`** *(thấp hơn trung bình 26 NH niêm yết `19,6%`)*; **COF tăng từ `4,51%` (Q3/2025) lên `6,31%` (Q3/2026)**; **NIM giảm từ `4,48%` xuống `4,19%`**; cơ cấu dư nợ NH mẹ: `90,6%` có TSBĐ / **`9,4%` tín chấp**; nợ nhóm 2 `+28 bps QoQ`. *(Lưu ý: đối chiếu lại trực tiếp PDF BCTC gốc VPBank trước khi nộp bản cuối `23/12`.)* |
| **`VPB-02`** | **Công bố quy mô tệp khách hàng SME & Hộ kinh doanh VPBank** | Báo cáo VPBank `2025–07/2026` *(tổng hợp trong `BRD_DOSANA_v1.1.md`)* | Quy mô **`~200.000` SME** (`NEOBiz > 100.000` DN) và gần **`300.000` khách hàng *Shop Thịnh Vượng*** (`07/2026`) — căn cứ chứng minh hạ tầng sẵn có và tính khả thi của tệp Scale-up `10.000` SME (`~3,3%` tệp Shop Thịnh Vượng). |
| **`VPB-03`** | **Biểu phí Dịch vụ Thanh toán chính thức VPBank** | Hiệu lực **`01/08/2026`** (chưa VAT), lưu chuẩn trong `ai/app/infrastructure/knowledge/vpbank_official_2026_08.json` | `MerchantQR`: VietQR Pay **`0,3%`**, VietQR Global **`0,6%`** *(ưu đãi `0%` đã hết hạn `26/11/2026`)*; `POS/SmartPOS/SoftPOS`: thẻ ghi nợ nội địa **`0,7%`**, thuê SmartPOS `200k/tháng` (miễn `≥60tr`), SoftPOS `50k/tháng` (miễn `≥100tr`); `EcomPay`: nội địa **`0,7% + 1.500đ/GD`**, duy trì `700k/MID/tháng` QT. *(Phí ví/QR EcomPay & SLA tiền về: `"Cần VPBank xác nhận [GIẢ ĐỊNH]"`).* |
| **`LAW-01`** | **Khung pháp lý Thuế & Tài khoản Hộ kinh doanh/SME VN 2025–2026** | `NQ 198/2025/QH15`, `NĐ 141/2026`, `NĐ 117/2025`, `TT 25/2025` | Bỏ thuế khoán từ **`01/01/2026`**, sàn TMĐT khấu trừ thuế, yêu cầu minh bạch tài khoản kinh doanh — động lực thị trường trực tiếp thúc đẩy SME và hộ kinh doanh dùng công cụ bảo vệ & minh bạch doanh thu. |
| **`LAW-02`** | **Khung pháp lý Dữ liệu, AI & Tra soát thanh toán VN 2024–2026** | `Luật 91/2025/QH15` & `NĐ 356/2025` (BVDLCN); `Luật 134/2025/QH15` & `NĐ 142/2026` (Luật AI); `TT 15/2024` | Căn cứ dự toán hạng mục rà soát pháp lý & kiểm thử bảo mật (`250tr` trong Pilot CapEx) và yêu cầu bắt buộc ở Gate 4 (`0` rò rỉ PII, `100%` Consent Gate fail-closed). |
| **`MKT-01`** | **Tổng hợp nghiên cứu thị trường TMĐT, Thanh toán & Tín dụng SME VN** | `docs/research/04_kiem_chung.md`, `THI_TRUONG.md` (*Metric 2025*, *NAPAS/NHNN 2025*, *FiinGroup 08/2026*, *Capgemini 2026*) | Bán lẻ trực tuyến VN `~32 tỷ USD` (`~12%` tổng bán lẻ); Shopee (`56,04%`) + TikTok Shop (`41,31%`) = **`97,35%`** thị phần sàn; thanh toán QR tăng `+50,94%` số lượng & `+124,06%` giá trị; **`79,5%`** SME chưa vay chính thức (`51.000` SME >5 năm CFO dương); **`66%`** merchant tin ngân hàng hơn PayTech. |
| **`INT-01`** | **Tài liệu nghiệp vụ cũ:** `BRD_DOSANA_v1.1.md` (BA Trần Thị Hồng Gấm) | Mục 13 & Phụ lục B (nhánh `docs/prd`) | Nguồn kế thừa phễu lọc `GA-01` (`2.500` SME), mức `CASA 35tr`, `Spread 3,5%`, `Variable OpEx 200k/shop`, `Bank Ops Saving 3h × 100k`, `Credit 12% × 300tr × 3,5%` và là mốc đối chiếu `7,5 tỷ / -10,91 tỷ`. |
| **`INT-02`** | **Mã nguồn tính ROI cũ:** `docs/research/roi_model.py` & `roi_results.json` | Nhánh `develop` | Mốc đối chiếu sự lệch pha cũ (`-9,32 tỷ` ở `2.500` SME / `+6,84 tỷ` ở `10.000` SME) và cấu trúc script Python cần cập nhật đồng bộ sau khi duyệt `DOSANA 2.0`. |
| **`INT-03`** | **Tài liệu kỹ thuật AI:** `AI_ARCHITECTURE_FLOW.md` (PO/Lead AI Mai Tiến Huy) | Cập nhật `17/12/2026` (`architecture-ai-fast-slow-rag.md`) | Nguồn chứng minh kỹ thuật cho chi phí AI thấp (`40k/shop/năm`): nhánh `deterministic-fast-path` (`0` lượt LLM cho `IN_TRANSIT/NONE`), tách biệt `System 1` (`AI_FAST_MODEL`, ≤5s) & `System 2` (`AI_SLOW_MODEL`, ≤20s, chỉ leo thang khi `<0,65`), `LocalKnowledgeRetriever` 2 ngăn file JSON (`<0,1s`, **không dùng Vector DB**) và cache `ai_analyses` ở Backend. |
| **`INT-04`** | **Chuẩn quản trị rủi ro AI tài chính quốc tế (Tham chiếu thiết kế)** | **MAS SAFR (`07/2026`)**, **MAS AI Risk Management Guidelines (`10/2026`)**, **Fed SR 26-2 (`04/2026`)**, **MAS FEAT (`2018`)** | Cơ sở tham chiếu thiết kế tầng kiểm soát hành động AI, cổng hậu kiểm cứng và tiêu chí nghiệm thu an toàn mô hình tại Gate 4 *(DOSANA tham chiếu thiết kế theo hướng Governance-by-Design, không tuyên bố đã được chứng nhận chính thức)*. |

### 3.2. Danh mục đầy đủ 12 tham số `[GIẢ ĐỊNH]` của nhóm & Đơn vị VPBank cần xác nhận

*(Không có bất kỳ con số giả định nào bị giấu kín — mọi giả định đều ghi rõ kế thừa hay mới đề xuất, cơ sở chọn mức và ai tại VPBank sẽ thẩm định trước khi triển khai thật.)*

| Mã | Tham số `[GIẢ ĐỊNH]` | Thấp / **Cơ sở** / Cao | Nguồn gốc | Cơ sở chọn mức | Đơn vị VPBank thẩm định |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ASM-01` | Phễu tệp Pilot `2.500` SME & Scale-up `10.000` SME | `2.500 → 10.000` | Kế thừa `GA-01` (`INT-01`) + mở rộng | `200k × 20% × 15% × 65% × 65% ≈ 2.500`; `10.000` = `~3,3%` tệp *Shop Thịnh Vượng* (`VPB-02`) | Khối VPBankSME & CommCredit |
| `ASM-02` | Số shop hoạt động Y1 / Y2 / Y3 | Thấp `250/1k/2k`<br>**Cơ sở `500/2,5k/5k`**<br>Cao `750/4k/8k` | Mới — hòa giải `BTC-01` | Y1 đạt `20%` Pilot `2.500`; Y3 đạt đúng `20% / 50% / 80%` của Phụ lục B trên `10.000` SME | Khối VPBankSME |
| `ASM-03` | `CapEx` Pilot (Y0) + Scale-up (Y2) | **`1,50 tỷ` + `0,50 tỷ`** | Mới *(thay `7,5 tỷ`)* | Bóc tách man-month tăng thêm khi nhúng lên hạ tầng *NEOBiz / Shop Thịnh Vượng* (Mục 4.1) | Ban CNTT & Ban Tài chính |
| `ASM-04` | `OpEx cố định` Y1 / Y2 / Y3 | **`600 / 800 / 1.200 triệu`** | Mới *(thay `3,0 tỷ/năm`)* | Co giãn theo `Shared FTE` (`0,4 → 1,0 FTE`) & hạ tầng nền (Mục 4.2) | Ban CNTT & Vận hành |
| `ASM-05` | `OpEx biến đổi` / shop / năm | **`200.000đ`** | Kế thừa `INT-01` + bóc tách mới | `40k` LLM (theo `INT-03`) + `60k` Cloud/DB + `100k` hỗ trợ (Mục 4.3) | Ban CNTT & DVKH |
| `ASM-06` | Tỷ lệ chuyển đổi CASA | `30%` / **`50%`** / `65%` | Mới *(siết từ `100%`)* | Thực tế SME dùng nhiều ngân hàng; đo kiểm chứng bằng nhóm đối chứng tại Gate 3 | Khối VPBankSME |
| `ASM-07` | CASA tăng thêm / shop chuyển đổi | `15tr` / **`35tr`** / `50tr` | Kế thừa `INT-01` | SME bán lẻ doanh thu `150–300tr/tháng` giữ tiền luân chuyển `3,5–7 ngày` | Khối VPBankSME |
| `ASM-08` | CASA Spread ròng / năm | **`3,5%`** | Kế thừa `INT-01` | Thận trọng so với chênh lệch thô `COF 6,31%` (`VPB-01`) trừ lãi CASA ~`0,1–0,5%` | Ban ALCO / FTP |
| `ASM-09` | Tỷ lệ chuyển đổi Merchant Acquiring | `20%` / **`40%`** / `60%` | Mới *(bù thiếu Mục 6.3)* | Chuyển đổi tự nhiên từ gợi ý đúng kênh đội phí/lỗi (Luồng 2 `INT-03`) | Trung tâm Thẻ & Thanh toán |
| `ASM-10` | GMV thanh toán tăng thêm / tháng / shop chuyển đổi | `20tr` / **`30tr`** / `40tr` | Mới | ~`10%–20%` doanh thu tháng của 1 SME bán lẻ đa kênh chuyển qua QR/POS/EcomPay VPBank | Trung tâm Thẻ & Thanh toán |
| `ASM-11` | Biên đóng góp ròng Merchant Acquiring | `0,08%` / **`0,10%`** / `0,12%` | Mới *(chiết khấu từ `VPB-03`)* | Phí công bố `0,3%–0,7%` (`VPB-03`) trừ phí chuyển mạch NAPAS/thẻ, thiết bị & ưu đãi | Trung tâm Thẻ & Tài chính |
| `ASM-12` | Mức giảm thời gian đối soát cho SME | **`50%`** *(của `6h/tuần`)* | Kế thừa `INT-01` + `BTC-01` | Giảm từ `6h/tuần` xuống `3h/tuần` = `156h/shop/năm` (`~709 FTE-năm` ở Cơ sở) | Khảo sát UAT Pilot |

---

## 4. BÓC TÁCH CHI TIẾT CHI PHÍ (`CAPEX & OPEX`) THEO MAN-MONTH & KIẾN TRÚC KỸ THUẬT

![Biểu đồ 1: Tối ưu Cấu trúc Đầu tư (CapEx) và Chi phí Vận hành (OpEx) — DOSANA 2.0](charts/fig1_capex_opex_comparison.png)

### 4.1. Bóc tách `CapEx = 1,50 tỷ` (Pilot Năm 0) + `0,50 tỷ` (Scale-up Năm 2)
**Cơ sở lập dự toán:** Tính theo **chi phí đầu tư tăng thêm (*Incremental CapEx*)** khi nhúng DOSANA thành một phân hệ trên hạ tầng sẵn có của VPBank (*NEOBiz / Shop Thịnh Vượng* — tái sử dụng Cloud, SSO/RBAC, SOC bảo mật và kênh RM), không đầu tư trùng hạ tầng lõi như bản `7,5 tỷ`.

| Hạng mục đầu tư (`ASM-03`) | Bản cũ `v1.1` | **`DOSANA 2.0`** | Khối lượng công việc & đơn giá quy đổi |
| :--- | :---: | :---: | :--- |
| **1. Lõi đối soát xác định, AI Service & UI** | `3,00 tỷ` | **`600 triệu`** | ~**12 man-months** (1 Tech/AI Lead + 1 BE + 1 FE × 4 tháng × ~`50tr/tháng` chi phí nội bộ) hoàn thiện cấp production từ lõi 22 mã lỗi, kiến trúc `Fast/Slow` và kho RAG JSON cục bộ (`INT-03`, không tốn chi phí dựng Vector DB). |
| **2. Tích hợp API & Chuẩn hóa dữ liệu** | `1,50 tỷ` | **`350 triệu`** | ~**7 man-months** tích hợp SSO/RBAC nội bộ VPBank, API sao kê tài khoản thanh toán và bộ nạp/chuẩn hóa dữ liệu sàn TMĐT, hãng COD, ví điện tử cho Pilot. |
| **3. Kiểm thử, Bảo mật (Pentest) & Pháp lý** | `1,00 tỷ` | **`250 triệu`** | **Chi phí tăng thêm trên nền chứng chỉ bảo mật sẵn có của VPBank:** Pentest phân hệ/API mới (`~120tr`), rà soát phụ lục tuân thủ Luật BVDLCN `91/2025` & Luật AI `134/2025` (`LAW-02`, `~80tr`), và kiểm thử UAT + Guardrails (`~50tr`). |
| **4. Hạ tầng khởi tạo (Cloud/DB/CI-CD)** | `1,00 tỷ` | **`150 triệu`** | Dựng môi trường Staging/Prod, CSDL cô lập theo từng shop, CI/CD và đẩy Audit Log vào hệ thống giám sát SOC sẵn có của VPBank. |
| **5. Triển khai thí điểm & Đào tạo RM/SME** | `1,00 tỷ` | **`150 triệu`** | Bộ tài liệu/video hướng dẫn số (`~50tr`), đào tạo nhanh nhóm RM phụ trách `2.500` SME Pilot và vận hành kích hoạt ban đầu (`~100tr`). |
| **TỔNG ĐẦU TƯ GĐ 1 — PILOT (NĂM 0)** | **`7,50 tỷ`** | **`1,50 tỷ`** | **Giảm 80% rủi ro cam kết vốn ban đầu.** |
| **GĐ 2 — Đầu tư mở rộng Scale-up (Năm 2)** | `—` | **`500 triệu`** | Xây kết nối Open API tự động (Shopee/TikTok/GHTK/VNPAY/Sapo/KiotViet, `~300tr`) + nâng tải hạ tầng cho `10.000` SME (`~200tr`). **Chỉ giải ngân sau khi qua 4 Cổng Stage-Gate.** |
| **TỔNG NGÂN SÁCH MỤC TIÊU** | **`7,50 tỷ`** | **`2,00 tỷ`** | *(Phân loại hạch toán CapEx/OpEx chi tiết cần Ban Tài chính VPBank xác nhận).* |

### 4.2. Bóc tách `OpEx cố định` tăng theo 3 nấc quy mô (`600 → 800 → 1.200 triệu/năm`)

| Hạng mục OpEx cố định (`ASM-04`, triệu VNĐ) | Năm 1 (`500` shop) | Năm 2 (`2.500` shop) | Năm 3 (`5.000` shop) | Giải trình nguồn lực thực tế |
| :--- | :---: | :---: | :---: | :--- |
| **1. Cloud & xử lý dữ liệu nền** | `180` *(15tr/th)* | `240` *(20tr/th)* | `400` *(33,3tr/th)* | Hạ tầng ứng dụng, CSDL sao kê/đơn hàng và sao lưu tăng theo lượng shop. |
| **2. Nhân sự vận hành *(Shared FTE)*** | `240` *(20tr/th)* | `320` *(26,7tr/th)* | `480` *(40tr/th)* | **Phân bổ tỷ lệ thời gian dùng chung** từ đội vận hành NEOBiz sẵn có (`~0,4 FTE` Y1 → `~0,65 FTE` Y2 → `~1,0 FTE` Y3) — **không phải** tuyển mới 1 kỹ sư ngân hàng full-time lương `20tr/tháng`. |
| **3. Bảo mật, bảo trì & cập nhật biểu phí/luật** | `120` *(10tr/th)* | `160` *(13,3tr/th)* | `240` *(20tr/th)* | Vận hành quy trình 3 tầng cập nhật biểu phí sàn/COD/ví và kiểm thử hồi quy Guardrails. |
| **4. Nền tảng AI & quản trị kho RAG dùng chung** | `60` *(5tr/th)* | `80` *(6,7tr/th)* | `80` *(6,7tr/th)* | Giám sát chất lượng prompt, độ trễ System 1–2 và cập nhật 2 ngăn JSON RAG (`INT-03`). |
| **TỔNG OPEX CỐ ĐỊNH / NĂM** | **`600 triệu`** | **`800 triệu`** | **`1.200 triệu`** | **Tổng 3 năm: `2,60 tỷ`** *(giảm `6,40 tỷ` so với `9,00 tỷ` bản cũ)*. |

### 4.3. Bóc tách `OpEx biến đổi = 200.000đ / shop / năm` & Chứng minh chi phí AI theo `AI_ARCHITECTURE_FLOW.md` (`INT-03`)

| Thành phần biến phí (`ASM-05`) | Chi phí / shop / năm | Tương đương / tháng | Cơ sở kỹ thuật & phép tính kiểm chứng |
| :--- | :---: | :---: | :--- |
| **1. Chi phí gọi LLM (AI Inference)** | **`40.000đ`** | `~3.333đ` | Với 1 SME bán lẻ bình quân `~400` đơn/tháng (`4.800` đơn/năm) chạy trên kiến trúc `INT-03`:<br>• **`~75–80%` đơn khớp sạch / `IN_TRANSIT`** đi qua **`deterministic-fast-path` (`0` lượt LLM)** → **`0đ`**.<br>• **`~15–20%` ca ngoại lệ rõ (`~70` ca/tháng)** đi qua **System 1 (`AI_FAST_MODEL` — `flash-lite`)** (~`25đ/lần gọi`) ≈ `1.750đ/tháng`.<br>• **`~3–5%` ca mơ hồ/phức tạp (`~15` ca/tháng)** mới leo thang **System 2 (`AI_SLOW_MODEL`, ngưỡng `< 0,65`)** (~`100đ/lần gọi`) ≈ `1.500đ/tháng`.<br>• Kết hợp **Cache `ai_analyses` ở Backend** (xem lại không gọi lại AI) + **RAG file JSON cục bộ (`0đ` phí Vector DB)** → tổng chi phí token thực tế ~`3.250đ/tháng` ≈ **`~39.000–40.000đ/năm`**. |
| **2. Lưu trữ & tính toán tăng thêm (Cloud/DB)** | **`60.000đ`** | `~5.000đ` | Lưu trữ lịch sử đơn hàng, sao kê, chứng từ đối soát và Audit Trail bất biến. |
| **3. Hỗ trợ khách hàng & xử lý ticket biến đổi** | **`100.000đ`** | `~8.333đ` | Hỗ trợ kích hoạt ban đầu, hướng dẫn nạp file và giải đáp tra soát. |
| **TỔNG BIẾN PHÍ / SHOP / NĂM** | **`200.000đ`** | **`~16.667đ`** | **Giữ biên đóng góp ròng dương mạnh ở Cơ sở (`+556,5k`) & Cao (`+1.283,1k`).** |

> **Cơ chế chống lạm dụng & Phương án định giá theo sản lượng (`BTC-03` — góp ý Mentor `17/12`):** Gói lõi miễn phí 100% cho SME tiêu chuẩn đi kèm **hạn mức công bằng (*Fair-Use Cap*, VD: `≤ 1.500 đơn/tháng`, `≤ 100 lượt phân tích AI sâu/tháng`)** để chặn shop siêu lớn gây đội chi phí AI. Ở GĐ2 mở rộng, ngân hàng có sẵn tùy chọn **gói Pro tính phí theo sản lượng giao dịch/lượt đối soát (Usage-based Freemium)** cho các chuỗi lớn cần kết nối API 24/7.

---

## 5. KIẾN TRÚC LỢI ÍCH 4 TẦNG & DỰ PHÓNG DÒNG TIỀN CHI TIẾT TỪNG NĂM (`r = 12%`)

### 5.1. Tổng hợp 4 tầng giá trị & Bộ tham số 3 kịch bản

- **Tầng 1 (Tính vào Kịch bản Cơ sở):** Lợi ích **CASA** + **Merchant Acquiring**.
- **Tầng 2 (Tách thành Kịch bản mở rộng 1):** Tiết kiệm vận hành VPBank (`3 giờ × 100k = +300.000đ/shop/năm`, kế thừa `INT-01`, chỉ công nhận khi kiểm chứng giải phóng được nguồn lực thật).
- **Tầng 3 (Tách thành Quyền chọn P2 — Năm 2–3):** Cho vay theo dòng tiền (`12% × 300tr × 3,5% = +1.260.000đ/shop/năm`, kế thừa `INT-01`, chỉ xét khi bật Consent & thẩm định độc lập của VPBank).
- **Tầng 4 (Chỉ số tác động SME — Phụ lục B–C `BTC-01`):** Tiết kiệm `156 giờ/shop/năm` chia `1.760 giờ/FTE-năm` *(tách tuyệt đối khỏi dòng tiền VPBank)*.

| Tham số đầu vào (`[GIẢ ĐỊNH]`) | Kịch bản Thấp | **Kịch bản Cơ sở** | Kịch bản Cao |
| :--- | :---: | :---: | :---: |
| Số shop hoạt động Năm 1 (Pilot `2.500` SME) | `250` *(10%)* | **`500`** *(20%)* | `750` *(30%)* |
| Số shop hoạt động Năm 2 (Scale-up `10.000` SME) | `1.000` | **`2.500`** | `4.000` |
| Số shop hoạt động Năm 3 (Scale-up `10.000` SME — Phụ lục B) | `2.000` *(20%)* | **`5.000`** *(50%)* | `8.000` *(80%)* |
| **Tổng lượt shop-năm (3 năm)** | **`3.250`** | **`8.000`** | **`12.750`** |
| Tỷ lệ chuyển đổi CASA × CASA tăng thêm × Spread `3,5%` | `30% × 15tr × 3,5%`<br>= `157.500đ` | **`50% × 35tr × 3,5%`**<br>= **`612.500đ`** | `65% × 50tr × 3,5%`<br>= `1.137.500đ` |
| Tỷ lệ chuyển đổi Acquiring × GMV/th × `12` × Biên ròng | `20% × 20tr × 12 × 0,08%`<br>= `38.400đ` | **`40% × 30tr × 12 × 0,10%`**<br>= **`144.000đ`** | `60% × 40tr × 12 × 0,12%`<br>= `345.600đ` |
| **Tổng lợi ích trực tiếp / shop / năm (Tầng 1)** | **`195.900đ`** | **`756.500đ`** | **`1.483.100đ`** |
| (−) Biến phí phục vụ / shop / năm | `200.000đ` | **`200.000đ`** | `200.000đ` |
| **Biên đóng góp ròng (`Contribution Margin` / shop / năm)** | **`-4.100đ`** ⚠️ | **`+556.500đ`** | **`+1.283.100đ`** |

![Biểu đồ 2: Cơ cấu Giá trị Đơn vị (Unit Economics) và Biên đóng góp ròng 3 kịch bản](charts/fig2_unit_economics_waterfall.png)

### 5.2. Dòng tiền từng năm — Kịch bản CƠ SỞ (Thuần CASA + Acquiring · Đơn vị: tỷ VNĐ)

| Chỉ tiêu | Năm 0 | Năm 1 (`500` shop) | Năm 2 (`2.500` shop) | Năm 3 (`5.000` shop) | **Tổng 3 năm** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| (+) Lợi ích CASA (`612,5k × shop`) | `—` | `0,306` | `1,531` | `3,063` | **`4,900`** |
| (+) Lợi ích Acquiring (`144k × shop`) | `—` | `0,072` | `0,360` | `0,720` | **`1,152`** |
| **Tổng lợi ích trực tiếp (A)** | **`—`** | **`0,378`** | **`1,891`** | **`3,783`** | **`6,052`** |
| (−) `CapEx` 2 giai đoạn (Stage-Gate) | `1,500` | `—` | `0,500` | `—` | **`2,000`** |
| (−) `OpEx` cố định | `—` | `0,600` | `0,800` | `1,200` | **`2,600`** |
| (−) `OpEx` biến đổi (`200k × shop`) | `—` | `0,100` | `0,500` | `1,000` | **`1,600`** |
| **Tổng chi phí (B)** | **`1,500`** | **`0,700`** | **`1,800`** | **`2,200`** | **`6,200`** |
| **Dòng tiền ròng (`A − B`)** | **`-1,500`** | **`-0,322`** | **`+0,091`** | **`+1,583`** | **`-0,148`** |
| Dòng tiền lũy kế (chưa chiết khấu) | `-1,500` | `-1,822` | `-1,731` | **`-0,148`** | *(Hòa vốn Q1 Năm 4)* |
| **Dòng tiền chiết khấu (`@ 12%`)** | **`-1,500`** | **`-0,287`** | **`+0,073`** | **`+1,126`** | **NPV = `-0,588` (`-0,59 tỷ`)** |

*Kiểm chứng:* `ROI = (6,052 − 6,200) / 6,200 = -2,39%`. Cuối Năm 3 chỉ thiếu **`148 triệu`** trong khi dòng tiền ròng Năm 3 đạt **`+132 triệu/tháng`** (`1,583 tỷ ÷ 12`) → hoàn vốn dòng tiền ngay **đầu Q1 Năm 4 (`~3,1 năm`)**.

### 5.3. Dòng tiền từng năm — Kịch bản CƠ SỞ + Tiết kiệm vận hành VPBank (Tầng 2: `+300k/shop/năm`)

| Chỉ tiêu (tỷ VNĐ) | Năm 0 | Năm 1 (`500` shop) | Năm 2 (`2.500` shop) | Năm 3 (`5.000` shop) | **Tổng 3 năm** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| (+) Lợi ích Tầng 1 (CASA + Acquiring) | `—` | `0,378` | `1,891` | `3,783` | **`6,052`** |
| (+) Tiết kiệm vận hành VPBank (`300k × shop`) | `—` | `0,150` | `0,750` | `1,500` | **`2,400`** |
| **Tổng lợi ích (A)** | **`—`** | **`0,528`** | **`2,641`** | **`5,283`** | **`8,452`** |
| **Tổng chi phí (B)** | **`1,500`** | **`0,700`** | **`1,800`** | **`2,200`** | **`6,200`** |
| **Dòng tiền ròng (`A − B`)** | **`-1,500`** | **`-0,172`** | **`+0,841`** | **`+3,083`** | **`+2,252`** |
| Dòng tiền lũy kế (chưa chiết khấu) | `-1,500` | `-1,672` | `-0,831` | **`+2,252`** | **Hoàn vốn `~2,3 năm`** |
| **Dòng tiền chiết khấu (`@ 12%`)** | **`-1,500`** | **`-0,153`** | **`+0,671`** | **`+2,194`** | **NPV = `+1,211` (`+1,21 tỷ`)** |

*Kiểm chứng:* `ROI = (8,452 − 6,200) / 6,200 = +36,32%`; `Payback = 2 + 0,831 / 3,083 = 2,27 năm` (`~2,3 năm`).

### 5.4. Dòng tiền từng năm — Kịch bản THẤP (Đối chiếu *Cố mở rộng* vs *Kích hoạt Stage-Gate cắt lỗ*)

| Chỉ tiêu (tỷ VNĐ) | Năm 0 | Năm 1 (`250` shop) | Năm 2 (`1.000` shop) | Năm 3 (`2.000` shop) | **Không Stage-Gate** | **Dừng Stage-Gate cuối Năm 1** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| (+) Tổng lợi ích (`195,9k × shop`) | `—` | `0,049` | `0,196` | `0,392` | **`0,637` (`0,64 tỷ`)** | **`0,049` (`0,05 tỷ`)** |
| (−) Tổng chi phí (`CapEx + OpEx`) | `1,500` | `0,650` | `1,500` | `1,600` | **`5,250` (`5,25 tỷ`)** | **`2,150` (`2,15 tỷ`)** |
| **Dòng tiền ròng (`A − B`)** | **`-1,500`** | **`-0,601`** | **`-1,304`** | **`-1,208`** | **`-4,613`** | **`-2,101`** |
| **Dòng tiền chiết khấu (`@ 12%`)** | **`-1,500`** | **`-0,537`** | **`-1,040`** | **`-0,860`** | **NPV = `-3,94 tỷ`** | **NPV = `-2,04 tỷ`** *(cắt `48,3%` lỗ)* |

### 5.5. Dòng tiền từng năm — Kịch bản CAO (Thuần CASA + Acquiring · Đơn vị: tỷ VNĐ)

| Chỉ tiêu (tỷ VNĐ) | Năm 0 | Năm 1 (`750` shop) | Năm 2 (`4.000` shop) | Năm 3 (`8.000` shop) | **Tổng 3 năm** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| (+) Lợi ích CASA (`1.137,5k × shop`) | `—` | `0,853` | `4,550` | `9,100` | **`14,503`** |
| (+) Lợi ích Acquiring (`345,6k × shop`) | `—` | `0,259` | `1,382` | `2,765` | **`4,406`** |
| **Tổng lợi ích trực tiếp (A)** | **`—`** | **`1,112`** | **`5,932`** | **`11,865`** | **`18,910` (`18,91 tỷ`)** |
| (−) Tổng chi phí (`CapEx + OpEx`) | `1,500` | `0,750` | `2,100` | `2,800` | **`7,150` (`7,15 tỷ`)** |
| **Dòng tiền ròng (`A − B`)** | **`-1,500`** | **`+0,362`** | **`+3,832`** | **`+9,065`** | **`+11,760`** |
| Dòng tiền lũy kế (chưa chiết khấu) | `-1,500` | `-1,138` | `+2,695` | **`+11,760`** | **Hoàn vốn `~1,3 năm`** |
| **Dòng tiền chiết khấu (`@ 12%`)** | **`-1,500`** | **`+0,324`** | **`+3,055`** | **`+6,452`** | **NPV = `+8,331` (`+8,33 tỷ`)** |

*Kiểm chứng:* `ROI = (18,910 − 7,150) / 7,150 = +164,47%`; `Payback = 1 + 1,138 / 3,832 = 1,30 năm` (`~1,3 năm`).

### 5.6. Bảng tổng hợp toàn cảnh (Bao gồm Quyền chọn P2 & Tác động SME `FTE` tách riêng)

| Phương án / Kịch bản | Tổng lợi ích (tỷ) | Tổng chi phí (tỷ) | ROI 3 năm | **NPV `@ 12%`** | Hoàn vốn | **Tiết kiệm công SME (`156h/shop/năm ÷ 1.760h`)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Thấp — Không dừng Stage-Gate | `0,64` | `5,25` | `-87,87%` | `-3,94 tỷ` | Không hòa vốn | `507.000h` ≈ **`288 FTE-năm`** |
| Thấp — Dừng Stage-Gate cuối Năm 1 | `0,05` | `2,15` | `-97,72%` | **`-2,04 tỷ`** | Dừng cuối Năm 1 | `39.000h` ≈ `22 FTE-năm` |
| **CƠ SỞ — Thuần CASA + Acquiring** | **`6,05`** | **`6,20`** | **`-2,39%`** | **`-0,59 tỷ`** | **`~3,1 năm`** | **`1.248.000h` ≈ `709 FTE-năm`** |
| **CƠ SỞ + Tiết kiệm vận hành VPBank** | **`8,45`** | **`6,20`** | **`+36,32%`** | **`+1,21 tỷ`** | **`~2,3 năm`** | **`709 FTE-năm`** |
| **CƠ SỞ + Quyền chọn P2 Cho vay (`Y2–Y3`)** | **`15,50`** | **`6,20`** | **`+150,03%`** | **`+6,41 tỷ`** | **`~1,6 năm`** | **`709 FTE-năm`** *(P2: `7.500 × 1,26tr = +9,45 tỷ`, PV `+7,00 tỷ`)* |
| **CAO — Thuần CASA + Acquiring** | **`18,91`** | **`7,15`** | **`+164,47%`** | **`+8,33 tỷ`** | **`~1,3 năm`** | **`1.989.000h` ≈ `1.130 FTE-năm`** |

![Biểu đồ 3: Dòng tiền 3 năm Kịch bản Cơ sở và So sánh NPV (@12%) giữa các Phương án](charts/fig3_cashflow_and_scenarios.png)

---

## 6. PHÂN TÍCH ĐỘ NHẠY & 5 ĐÒN BẨY HÒA VỐN ĐỘC LẬP

### 6.1. Phép tính tìm ngưỡng hòa vốn NPV (`= 0`)
- Tổng lượt shop-năm quy đổi về hiện tại (Cơ sở):
  $$\text{PV Shop-Years} = \frac{500}{1,12} + \frac{2.500}{1,2544} + \frac{5.000}{1,404928} = 5.998,31 \text{ lượt shop-năm quy đổi}$$
- Mức lợi ích cần tăng thêm trên mỗi shop mỗi năm để NPV từ `-588.140.653đ` lên `0đ`:
  $$\Delta \text{Lợi ích / shop / năm} = \frac{588.140.653}{5.998,3145} = \mathbf{98.051\text{ đồng/shop/năm}} \quad (\text{chỉ } +13,0\% \text{ so với mức Cơ sở } 756.500\text{đ})$$

### 6.2. Năm đòn bẩy độc lập đưa NPV về `0` (chỉ cần đạt 1 trong 5, hoặc kết hợp nhẹ)

| Đòn bẩy kinh doanh | Mức Cơ sở | **Ngưỡng hòa vốn NPV (`= 0`)** | Phép tính kiểm chứng |
| :--- | :---: | :---: | :--- |
| **1. CASA tăng thêm / shop chuyển đổi** | `35,0 triệu` | **`40,6 triệu`** *(+16%)* | `50% × (+5,6tr) × 3,5% = +98.051đ` |
| **2. CASA Spread nội bộ (FTP)** | `3,50%` | **`4,06%`** *(so với `COF 6,31%`)* | `50% × 35tr × (+0,56%) = +98.051đ` |
| **3. Biên đóng góp ròng Acquiring** | `0,100%` | **`0,168%`** *(so với phí `0,3%–0,7%`)* | `40% × 30tr × 12 × (+0,068%) = +98.051đ` |
| **4. GMV thanh toán tăng thêm / tháng** | `30,0 triệu` | **`50,4 triệu`** | `40% × (+20,4tr) × 12 × 0,10% = +98.051đ` |
| **5. Tiết kiệm vận hành VPBank / shop / năm** | `0đ` | **`98.051đ`** *(chỉ `1/3` mức `300k`)* | `+98.051đ × 5.998,31 = +0,588 tỷ` |

### 6.3. Ma trận độ nhạy 2 chiều — NPV 3 năm Cơ sở (`tỷ VNĐ`, chưa tính Ops & Tín dụng)
*(Giữ nguyên Acquiring `144k/shop/năm`, Spread `3,5%` và chi phí Cơ sở; thay đổi đồng thời **Tỷ lệ chuyển đổi CASA** × **CASA tăng thêm / shop chuyển đổi**)*:

| Tỷ lệ chuyển đổi CASA \ CASA tăng thêm | `20 triệu` | **`35 triệu` *(Cơ sở)*** | `45 triệu` | `50 triệu` |
| :--- | :---: | :---: | :---: | :---: |
| **`30%`** | `-3,00 tỷ` | `-2,06 tỷ` | `-1,43 tỷ` | `-1,11 tỷ` |
| **`40%`** | `-2,58 tỷ` | `-1,32 tỷ` | `-0,48 tỷ` | `-0,06 tỷ` |
| **`50%` *(Cơ sở)*** | `-2,16 tỷ` | **`-0,59 tỷ`** | **`+0,46 tỷ`** | **`+0,99 tỷ`** |
| **`60%`** | `-1,74 tỷ` | **`+0,15 tỷ`** | **`+1,41 tỷ`** | **`+2,04 tỷ`** |

![Biểu đồ 4: Ma trận Độ nhạy NPV 2 chiều, 5 Đòn bẩy Hòa vốn Độc lập và Tác động SME](charts/fig4_sensitivity_heatmap_and_breakeven.png)

---

## 7. CỔNG KIỂM SOÁT STAGE-GATE (TIÊU CHÍ GO / NO-GO CUỐI NĂM 1) & GIỚI HẠN MÔ HÌNH

### 7.1. Bốn cổng nghiệm thu định lượng để mở khóa `500 triệu` Scale-up (Đo bằng *Test-and-Control Cohort*)

| Cổng kiểm soát | Chỉ số đo lường (KPI Pilot) | Ngưỡng bắt buộc để `GO` | Hành động nếu `NO-GO` |
| :--- | :--- | :--- | :--- |
| **Gate 1 — Độ phủ & Gắn kết** | Số shop hoạt động & giữ chân 90 ngày | `≥ 500` shop (`≥ 20%` tệp Pilot) & Retention 90 ngày `≥ 60%` | Tối ưu UX/Onboarding trước khi mở tệp |
| **Gate 2 — Sức khỏe Unit Economics** | Biên đóng góp ròng & Biến phí vận hành | `Contribution Margin ≥ +300.000đ/shop/năm`; biến phí `≤ 200.000đ`; nhánh `0-LLM ≥ 70%` | Tối ưu routing AI & siết Fair-Use Cap |
| **Gate 3 — Quy kết giá trị ngân hàng** | Uplift ròng CASA & Acquiring so với nhóm đối chứng | Chuyển đổi CASA `≥ 40%` *(uplift `≥ 25–35tr/shop`)* **HOẶC** Acquiring `≥ 30%` | **Dừng giải ngân `500tr` Scale-up** (cắt lỗ ở `-2,04 tỷ`) |
| **Gate 4 — Quản trị rủi ro & An toàn AI** | Sai lệch số tiền, PII, Consent (tham chiếu `INT-04`) | **`0`** ca lệch số tiền vượt cổng hậu kiểm; **`0`** rò rỉ PII; `100%` Consent Gate fail-closed | Khóa mở rộng cho đến khi khắc phục triệt để |

### 7.2. Bốn giới hạn cần Ban Tài chính & Khối SME VPBank thẩm định chính thức
1. **Tính trước thuế (Pre-tax):** Chưa tính thuế TNDN (`20%`) và khấu hao tài sản cố định theo chuẩn kế toán nội bộ ngân hàng.
2. **Điều kiện phân bổ chi phí nội bộ (Cost Allocation):** Mức `1,5 tỷ` Pilot và `600–1.200tr` OpEx đòi hỏi VPBank cho phép dùng chung hạ tầng Cloud/SSO/SOC và `Shared FTE` của *NEOBiz / Shop Thịnh Vượng*. Nếu yêu cầu tách cụm vật lý hoàn toàn độc lập, dự toán dịch chuyển về mức của `BRD v1.1`.
3. **Rủi ro dịch chuyển nội bộ (*Cannibalization*):** Chỉ công nhận phần CASA và GMV **tăng thêm ròng (*incremental*)** kéo từ ngân hàng/ví khác về VPBank hoặc tăng tỷ trọng thanh toán có phí, bắt buộc đo qua nhóm đối chứng tại Gate 3.
4. **Rủi ro rời bỏ (*Churn*):** Số shop trong bảng là **số shop hoạt động bình quân năm**; cần kiểm soát sát tỷ lệ giữ chân 90 ngày ở Gate 1.

---

## 8. BỘ 7 CÂU HỎI PHẢN BIỆN TRỌNG TÂM (Q&A DEFENSE)

1. ***"NPV Cơ sở vẫn âm `-0,59 tỷ` thì sao VPBank duyệt?"*** — Trong khung 3 năm và **cố tình bỏ hoàn toàn tiết kiệm vận hành lẫn cho vay**, dự án đã dương dòng tiền từ Năm 2 (`+91tr`), Năm 3 `+1,58 tỷ`, hòa vốn dòng tiền ngay đầu Q1 Năm 4 (`~3,1 năm`), chỉ cách hòa vốn NPV `+98k/shop/năm`. Nếu tính thêm tiết kiệm vận hành VPBank (`300k/shop`), NPV đạt **`+1,21 tỷ`** (hoàn vốn `2,3 năm`). Rủi ro ban đầu khóa ở `1,5 tỷ` nhưng mở ra quyền chọn `+1,21 tỷ` đến `+6,41 tỷ` (P2 cho vay).
2. ***"Giảm từ `7,5 tỷ` xuống `2,0 tỷ` có phải cố cắt chi phí cho đẹp số không?"*** — Không. Bản cũ ước tính như xây phần mềm độc lập từ số 0; bản mới tính **chi phí tăng thêm nhúng lên hạ tầng VPBank** có bóc tách man-month (Mục 4.1), đồng thời còn **siết chặt giả định doanh thu hơn** (hạ chuyển đổi CASA `100% → 50%`, tách `Ops 300k` ra khỏi Cơ sở).
3. ***"Nhân sự vận hành Năm 1 `240tr/năm` (`20tr/tháng`) sao thuê được kỹ sư ngân hàng?"*** — Đây là chi phí phân bổ **`~0,4 FTE` dùng chung** từ đội vận hành NEOBiz sẵn có cho `500` shop Pilot, tăng dần lên `~1,0 FTE` (`480tr`) ở Năm 3 (Mục 4.2).
4. ***"Cho dùng AI miễn phí có bị shop spam làm lỗ tiền token không?"*** — Không, nhờ 3 lớp: nhánh `0-LLM` (`75–80%` đơn rõ), `System 1/2` + `Backend Cache` + `Local JSON RAG` (`40k/shop/năm`, Mục 4.3), và `Fair-Use Cap` + tùy chọn gói Pro theo sản lượng ở P2.
5. ***"Sao không thu phí phần mềm (SaaS) ngay từ Năm 1?"*** — SME VN rất nhạy cảm với phí phần mềm mới; Workshop #2 VPBank (`14/12/2026`, `BTC-03`) cũng xác nhận hướng miễn phí phần lõi để hút dòng tiền. Trong bối cảnh `COF` VPBank tăng lên `6,31%` còn `CASA` mới `14,1%` (`VPB-01`), giá trị CASA (`612,5k`) + Acquiring (`144k`) lớn và bền vững hơn nhiều so với thu vài chục nghìn phí phần mềm rồi mất tỷ lệ áp dụng.
6. ***"Làm sao chứng minh CASA tăng `35tr` là nhờ DOSANA?"*** — Áp dụng thiết kế **Nhóm Thử nghiệm – Nhóm Đối chứng (*Test-and-Control Cohort*)** ngay tại Gate 3 trước khi giải ngân `500tr` Scale-up.
7. ***"Sao không cộng luôn `709 FTE-năm` của SME và `1,26tr` Tín dụng vào NPV?"*** — (a) `709 FTE-năm` là lợi ích của chủ shop (báo cáo riêng theo Phụ lục B–C `BTC-01`), không chảy vào P&L của VPBank nên cấm cộng lẫn; (b) Cho vay là phạm vi P2 phụ thuộc Consent và thẩm định độc lập của VPBank (`BTC-01`), nên phải tách thành Quyền chọn tăng trưởng (`+6,41 tỷ`).

---

## 9. KẾ HOẠCH ĐỒNG BỘ 4 ĐẦU MỤC SAU KHI ĐƯỢC PHÊ DUYỆT

1. **GitHub (`docs/research/DOSANA_2_0_FINANCIAL_MODEL_PROPOSAL.md`, `roi_model.py`, `roi_results.json`)** — cập nhật khớp 100% từng số thập phân.
2. **Bảng tính động 4 Tab (`DOSANA_2_0_Financial_Model.xlsx` / Google Sheets)** — công thức sống, tô màu 3 tầng nguồn, đính kèm gói `.zip`.
3. **Business Model Canvas & `BRD_DOSANA_v1.1.md` (Mục 13 & Phụ lục B)** — đồng bộ hoàn toàn sang cấu trúc Embedded & Phased Investment (`2,0 tỷ` Stage-Gate).
4. **Project Overview (`Slide 08/10` & `09/10`)** — trực quan hóa Stage-Gate, Unit Economics `+556,5k`, Dòng tiền Năm 0–3, cắt lỗ `-2,04 tỷ` và `709 FTE-năm` SME.
