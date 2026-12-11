> [!NOTE]
> **Bản nháp tiền khả thi cho Slide #1 (`Project Overview`) theo Phụ lục B** — toàn bộ tham số nội bộ VPBank là **`[Giả định minh họa]`**, sẽ tinh chỉnh sau buổi Q&A VPBank ngày **`14/12/2026`**; **KHÔNG cần đưa vào buổi debate BRD tối `11/12/2026`**.

# PHÂN TÍCH ĐỊNH LƯỢNG THỊ TRƯỜNG & MÔ HÌNH TÀI CHÍNH ROI (CHUẨN PHỤ LỤC B)

> **Đội thi:** NEU mở rộng — Hack4Biz 2026 Round 2 (Topic 2: *AI Merchant Revenue Assurance Agent*, VPBank × BUV)  
> **Vai trò:** Quantitative & ROI Analyst (`@quant-analyst`)  
> **Ngày hoàn thành:** `11/12/2026`  
> **Nguyên tắc kiểm chứng dữ liệu:**  
> 1. **100% số liệu thị trường, pháp lý, ngày công bố và URL** trích xuất nghiêm ngặt từ hồ sơ nghiên cứu độc lập `hai_yen_market_and_vpbank_research.md` — **tuyệt đối không** dùng thống kê của bộ dataset giả lập BTC (40 merchant / 2.400 đơn) làm số liệu thị trường thực tế.  
> 2. **Tuyệt đối không bịa đặt biểu phí MDR hoặc SLA T+n công khai của VPBank** sau mốc cập nhật `01/08/2026` (tuân thủ Mục 6.3).  
> 3. **Mọi tham số tài chính không có nguồn công khai** (CapEx xây dựng hệ thống, chi phí vận hành cloud, quy mô cohort, tỷ lệ ramp-up, số dư CASA tăng thêm, chênh lệch lãi suất vốn, tỷ lệ chuyển đổi tín dụng, mức thu hồi rò rỉ doanh thu, tỷ giá quy đổi) đều được gắn nhãn tường minh **`[Giả định minh họa]`** và đã kiểm toán chính xác 100% bằng Python.  
> 4. **Phạm vi mô hình nháp:** Minh họa bài toán tài chính tiền khả thi theo giả định mô hình **Embedded Freemium** gắn Tài khoản Quyết toán Chính tại VPBank trên Cohort mẫu 10.000 merchants (phân khúc A/B/C và Case Demo #4 đang mở chờ PM & BA chốt ở `02_strategic_options_for_debate.md`, các tham số nội bộ sẽ cập nhật sau Q&A VPBank `14/12`).

---

## PHẦN 1: MA TRẬN SO SÁNH ĐỊNH LƯỢNG THỊ TRƯỜNG & PHÂN KHÚC (`company` vs `household`)

### 1.1. Ma trận So sánh Trực diện: Micro/Small SME (`company`) vs. Hộ kinh doanh ≥ 1 tỷ/năm (`household`)

| Chiều phân tích | Doanh nghiệp SME (`company` — Micro & Small SME) | Hộ kinh doanh chính quy hóa (`household` — trọng tâm ≥ 1 tỷ VNĐ/năm) | Nguồn chính thức, Ngày công bố & URL gốc |
| :--- | :--- | :--- | :--- |
| **1. Quy mô thị trường (Market Size)** | • **859.048 doanh nghiệp** hoạt động hiệu quả cuối 2025 (+2,4% YoY; +25,5% so với 2020; gần 17,6 triệu lao động, +7,5% YoY); khu vực ngoài Nhà nước đạt **827.500 DN**.<br>• Tỷ trọng SME: **98,7%** (tiêu chí QLNN trước sửa đổi); dự kiến **~98,4%** sau khi nâng ngưỡng doanh thu DNVVN lên 400 tỷ đồng (Luật Phát triển DNVVN thông qua 20/11/2026); **~94%** theo phân loại FiinGroup.<br>• **Tệp sẵn có tại VPBank:** **Gần 200.000 DN SME** (cuối 2025, trên nền tảng `VPBank NEOBiz`). | • **3.534.814 hộ, cá nhân kinh doanh** đang hoạt động đã đăng ký thuế tính đến **14/09/2026** (+24,4%).<br>• Tổng quy mô ước tính toàn quốc thuộc diện chuyển đổi thuế: **~5 triệu hộ** (ước tính ngân hàng/báo chí khác: **5,2–5,5 triệu hộ**).<br>• Nhóm bắt buộc HĐĐT máy tính tiền (doanh thu ≥ 1 tỷ/năm theo NĐ 70/2025): 9T/2025 ghi nhận **>196.000 cơ sở kinh doanh** đăng ký (gấp **3,7 lần** cùng kỳ 2024).<br>• **Tệp KH HKD CommCredit riêng lẻ tại VPBank:** **Không công bố công khai** *(hạ tầng chung có 150.000 POS cuối 2024, 19,4 triệu KHCN cuối 2025)*. | • Cục Thống kê (13/07/2026): https://www.vietnamplus.vn/ca-nuoc-co-859048-doanh-nghiep-dang-hoat-dong-san-xuat-kinh-doanh-post1123945.vnp & https://vnexpress.net/ca-nuoc-co-gan-860-000-doanh-nghiep-dang-hoat-dong-5097010.html<br>• Bộ KH&ĐT (25/02/2025): https://www.quanlynhanuoc.vn/2025/02/25/nhu-cau-duoc-ho-tro-tai-chinh-cua-doanh-nghiep-nho-va-vua-viet-nam/<br>• CafeF (20/11/2026): https://cafef.vn/nang-nguong-doanh-thu-xac-dinh-doanh-nghiep-nho-va-vua-len-400-ty-dong-188261120112514789.chn<br>• FiinGroup (07/2026): https://fiingroup.vn/Data/pdf/BI/Cap-nhat-bao-cao-doanh-nghiep-SME-tai-Viet-Nam.pdf<br>• Cục Thuế (09/2026): https://thuonghieucongluan.com.vn/cuc-thue-3-534-814-ho-ca-nhan-kinh-doanh-dang-hoat-dong-da-dang-ky-thue-a337141.html<br>• Báo Nhân Dân (2025–2026): https://nhandan.vn/ho-tro-ho-kinh-doanh-chuyen-doi-len-doanh-nghiep-so-post913751.html<br>• Bộ Tài chính (2025–01/2026): https://mof.gov.vn/chuyen-doi-so/bo-tai-chinh-chuyen-doi-so/162000-ho-ca-nhan-kinh-doanh-dang-ky-thue-khai-thue-nop-thue-tren-cong-thong-tin-dien-tu<br>• BCTN VPBank 2025 (30/03/2026): https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf |
| **2. Tăng trưởng, Chính quy hóa & Đào thải 2026** | • Thành lập mới năm 2025: gần **195,1 nghìn DN**, vốn đăng ký **1.919,2 nghìn tỷ đồng** (+24,1% số DN YoY).<br>• Tỷ lệ đóng cửa cao: **22,7%** ở DN siêu nhỏ và **12,7%** ở DN nhỏ & vừa.<br>• Nghĩa vụ kế toán VAT, sổ cái chuẩn (`131`, `3331`, `3387`), BCTC nộp cơ quan thuế; có nhân sự tách vai để chạy Maker-Checker 2 cấp. | • Đăng ký mới từ đầu năm 2026: **628.719 hộ kinh doanh**.<br>• **Cú hích tuân thủ cưỡng bức 2026:** Xóa bỏ hoàn toàn thuế khoán & bãi bỏ lệ phí môn bài từ **01/01/2026** (NQ 68-NQ/TW & NQ 198/2025/QH15); bắt buộc HĐĐT máy tính tiền với hộ ≥ 1 tỷ/năm từ **01/06/2025** (NĐ 70/2025); tài khoản thanh toán phải đứng tên HKD từ **01/03/2026** (TT 25/2025/TT-NHNN); bắt buộc khai báo toàn bộ TK ngân hàng & ví điện tử với cơ quan thuế (NĐ 68/2026/NĐ-CP); sàn TMĐT khấu trừ thay thuế **1,5%** (1% GTGT + 0,5% TNCN, NĐ 117/2025).<br>• Áp lực đào thải: **81,5%** HKD sụt giảm doanh thu năm 2025 (VCCI, 04/2026); thu thuế TMĐT 2025 đạt **208.800 tỷ đồng** (+66,5%), xử lý **>10.000 trường hợp** vi phạm; rủi ro phạt hành chính về thuế **5–25 triệu đồng**. | • NSO (01/2026): https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2026/01/buc-tranh-phat-trien-doanh-nghiep-viet-nam-nam-2025/<br>• FiinGroup (07/2026): https://fiingroup.vn/Data/pdf/BI/Cap-nhat-bao-cao-doanh-nghiep-SME-tai-Viet-Nam.pdf<br>• Pháp luật & Văn hóa (2026): https://phapluatvanhoa.com.vn/hon-6000-ho-kinh-doanh-thanh-lap-moi-tinh-tu-dau-nam-den-nay-ha-noi-va-tphcm-dan-dau-ve-so-luong-dang-ky-a16845.html<br>• Thư viện Pháp luật (04/05/2025 & 17/05/2025): https://thuvienphapluat.vn/chinh-sach-phap-luat-moi/vn/ho-tro-phap-luat/tu-van-phap-luat/98607/bo-thue-khoan-2026-loi-ich-cua-ho-kinh-doanh-co-doanh-thu-tren-200-trieu-nam<br>• SmartPay (TT 25/2025, 31/08/2025): https://www.smartpayvn.com/tin-tuc/tu-1-3-2026-tai-khoan-ngan-hang-ho-kinh-doanh-phai-dung-ten-dang-ky/<br>• Chính phủ (NĐ 68/2026, 06/04/2026): https://xaydungchinhsach.chinhphu.vn/co-bat-buoc-lap-tai-khoan-ho-kinh-doanh-khong-119260406094853695.htm |
| **3. Đa kênh (Omnichannel) & Độ tập trung Kênh bán** | • **55,4%** nhà bán hàng vận hành đa kênh (vượt chỉ cửa hàng **26,6%** và chỉ online **18%**). *(Tỷ trọng % doanh thu riêng Website D2C độc lập: **Không có nguồn công khai**)*.<br>• TMĐT 2025 đạt **38,5 tỷ USD** (+21% YoY, VECOM); bán lẻ B2C đạt **31 tỷ USD** (10%–12% tổng bán lẻ; dự báo 2026 đạt 35–40 tỷ USD, 12%–15%), gần **2 tỷ đơn hàng**.<br>• **Độ tập trung cực đại (Song mã):**<br>&nbsp;&nbsp;- **Sàn TMĐT (Q3/2025):** **Shopee ~56% + TikTok Shop ~41% = 97%** (Lazada 3%). Biến động shop có doanh thu: TikTok Shop **+95,9%** (~267.000 shop), Shopee **-32,1%**, Lazada **-24,7%**, Tiki **-59,7%**.<br>&nbsp;&nbsp;- **Giao đồ ăn (2025):** GMV **2,1 tỷ USD** (~55.000 tỷ VNĐ, +19% YoY); **GrabFood 48% + ShopeeFood 48% = 96%** (beFood ~4%). | • Chịu chung cấu trúc đa kênh (**55,4%**) và độ tập trung 4 nền tảng lõi (**97%** sàn TMĐT + **96%** giao đồ ăn), nhưng tỷ trọng bán tại quầy (POS/VietQR) và F&B/tạp hóa thường lớn hơn.<br>• **Cú sốc phí sàn Q2/2026:** Shopee tăng phí cố định từ **23/05/2026** (`1,50%–17,00%`), phí xử lý giao dịch **6,0%** (tổng phí gồm gói dịch vụ **14%–33%** + phí hạ tầng 3.000đ/đơn); TikTok Shop phí thanh toán **6,0%** từ **09/05/2026** (tổng phí một số ngành **20%–30%** + 3.000đ/đơn); Lazada cập nhật từ **04/06/2026** (tham khảo cố định 3,3%–12,0% + thanh toán 4,99%). | • AppotaPay / Sapo (2025): https://appota.com/insights/thi-truong-ban-le-viet-nam-2025<br>• VECOM (2026): https://vecom.vn/bao-cao-chi-so-thuong-mai-dien-tu-viet-nam-2026<br>• Bộ Công Thương / MISA eShop (31/01/2026): https://www.misaeshop.vn/37099/bao-cao-thuong-mai-dien-tu-2025/<br>• Metric & YouNet ECI / Brands Vietnam (cuối 2025/đầu 2026): https://www.brandsvietnam.com/congdong/topic/bao-cao-thuong-mai-dien-tu-viet-nam-2025-2026-cuoc-cach-mang-content-to-commerce<br>• Momentum Works (28/01/2026): https://kinhtedouong.vn/thi-truong-giao-do-an-truc-tuyen-2025-130721.html<br>• Shopee (23/05/2026): https://banhang.shopee.vn/edu/article/27540<br>• Lazada (04/06/2026): https://sellercenter.lazada.vn/helpcenter/s/faq/knowledge?categoryId=1000028699&m_station=faq&questionId=1000155629 |
| **4. Thanh toán & Rủi ro Thất thoát Doanh thu (PHÂN BIỆT MẪU SỐ!)** | • **Bùng nổ thanh toán số:** TTKDTM 2025 gấp **~28 lần GDP** (+42,21% SL); 8T/2026 tăng **34,56%** SL & **13,26%** GT; bình quân **1,05 triệu tỷ đồng/ngày** (~40 tỷ USD/ngày); QR tăng **20 lần/5 năm** (riêng 2025: +50,94% SL, +124,06% GT); NAPAS 10T/2026 đạt **12,4 tỷ GD** (+gần 32% YoY, đỉnh >50 triệu GD/ngày); **~400.000 máy POS** (+19,86% cuối 2025; tăng trưởng riêng GD thẻ POS 2025–2026: *Không có nguồn công khai*); **47 tổ chức ví**, **>30 triệu ví hoạt động** (MoMo 64%, ZaloPay 43% Q2/2025).<br>• **Phân biệt mẫu số COD:** **16% giá trị TMĐT** (theo *tổng giá trị giao dịch*, Worldpay; A2A/VietQR dẫn đầu **28% giá trị**) **KHÁC VỚI** **77,5% người mua online chọn COD** (theo *tần suất hành vi trên lượng lớn đơn nhỏ* — nguồn gốc quá tải đối soát vận đơn GHN/GHTK/J&T).<br>• **Phân biệt mẫu số Revenue Leakage (CẤM CỘNG GỘP):** Benchmark quốc tế trích dẫn thứ cấp: **1%–5% EBITA thực tế/năm** (EY) **KHÁC MẪU SỐ** với **3%–5% doanh thu** (MGI Research 12/2025). *Tại VN/ĐNÁ: **Không có nguồn công khai** về % thất thoát doanh thu.*<br>• **Điểm mù nội địa & gian lận:** **40% SME** không tính được lợi nhuận ròng chính xác (quảng cáo 15%–20%, phí sàn 5%–10%, hàng hoàn ~10%). *Thiệt hại riêng từ bill chuyển khoản giả: **Không có nguồn công khai*** (proxy NHNN: hệ thống **SIMO** đến 14/01/2026 cảnh báo **>2,6 triệu lượt KH**, chặn **>831 nghìn GD** trị giá **gần 3.060 tỷ đồng**).<br>• **Chi phí kế toán SME (TopCV 2025–2026, chưa BHXH/thưởng):** Kế toán doanh thu **11 triệu/tháng = 132 triệu/năm (75.000 VNĐ/giờ)**; Kế toán tổng hợp **14 triệu/tháng = 168 triệu/năm (~95.455 VNĐ/giờ)**; DN lớn/FDI (Adecco 2026): **12–50 triệu/tháng**. | • Rủi ro rò rỉ tại điểm bán nặng nề hơn do dùng **VietQR P2P không gắn mã đơn** (nguy cơ bill chuyển khoản giả cao nếu thiếu Loa Thịnh Vượng / QR động) và trộn lẫn tài khoản cá nhân – kinh doanh.<br>• **Rào cản nhân sự kế toán:** Mức lương 1 FTE kế toán SME (`11–14 triệu/tháng`) vượt quá khả năng chi trả của đa số hộ kinh doanh, khiến chủ hộ phải tự đối soát thủ công (~6 giờ/tuần theo đề bài BTC; tham chiếu quốc tế 20–50 giờ/tháng trên 3–5 hệ thống theo Maxima.ai; *khảo sát định lượng thời gian đối soát riêng tại VN: **Không có nguồn công khai***).<br>• **Phù hợp quy trình kiểm soát:** Hộ 1 chủ khó vận hành cơ chế duyệt 2 cấp độc lập (Maker-Checker 2 người định danh), phù hợp hơn với chế độ **Lite Tax-Ready** ở Pha 2. | • NHNN / VnEconomy (02/02/2026): https://vneconomy.vn/gia-tri-thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp.htm<br>• Báo Chính phủ (06/10/2026 & 27/10/2026): https://baochinhphu.vn/thanh-toan-so-mo-rong-canh-cua-tai-chinh-toan-dien-den-nguoi-dan-102261006150114575.htm & https://baochinhphu.vn/napas-cung-cac-trung-gian-thanh-toan-mo-rong-thi-truong-ket-noi-quoc-te-102261027152431412.htm<br>• VietnamPlus / NAPAS (15/11/2026): https://www.vietnamplus.vn/he-thong-napas-da-xu-ly-124-ty-giao-dich-hoan-thien-he-sinh-thai-thanh-toan-so-toan-dien-post1148528.vnp<br>• Worldpay / Fintech News SG (2026): https://fintechnews.sg/128337/e-commerce/southeast-asia-payment-methods-2026-global-payments-report/<br>• Tạp chí Kinh tế - Tài chính (2025): https://thuehaiquan.tapchikinhtetaichinh.vn/775-nguoi-mua-hang-online-tra-tien-mat-rao-can-lon-cua-thuong-mai-dien-tu-96430.html<br>• xFactrs (12/2025 & 2026): https://xfactrs.com/revenue-leakage-statistics/<br>• VTV Money (20/02/2026): https://money.vtv.vn/canh-bao-lua-dao-chuyen-khoan-gia-nham-vao-nguoi-ban-hang-109260220144429747.htm<br>• TopCV (2025–2026): https://www.topcv.vn/luong-ke-toan<br>• Adecco (2026): https://www.adecco.com/-/jssmedia/project/adecco/adeccovn/pdf/adecco-vietnam-salary-guide-2026.pdf |
| **5. Khoảng trống Tín dụng (Credit Gap)** | • Chỉ **20,5%** SME tiếp cận được vốn vay ngân hàng (**79,5%** chưa tiếp cận); riêng **DN siêu nhỏ chỉ 8,8%** (**91,2%** bị bỏ ngỏ), DN nhỏ & vừa **30,9%**, so với **61,4%** ở DN lớn (thấp hơn gần **7 lần** giữa siêu nhỏ và DN lớn).<br>• Sản phẩm VPBankSME sẵn có: **Grow Online** (tín chấp 100% online đến **500 triệu**), **Thấu chi tín chấp** (đến **1,5 tỷ**, dựa trên lịch sử 3 tháng TK VPBank), **Cấp vốn tín chấp SME** (đến **3 tỷ**), **XNK tín chấp** (đến **5 tỷ**). | • Thiếu BCTC kiểm toán và dòng tiền lệch hóa đơn khiến hồ sơ vay dễ bị từ chối.<br>• Sản phẩm VPBank CommCredit sẵn có: Gói **V20000** (**20.000 tỷ đồng**, thế chấp tới 20 tỷ, tín chấp tới **1 tỷ** giảm 2% lãi suất), gói **Vay tín chấp HKD xác minh doanh thu từ đối tác VPBank/sàn TMĐT/giao hàng** tới **1 tỷ đồng** (12–60 tháng), và gói tín chấp tới **500 triệu** chỉ cần ĐKKD (11/2026). | • FiinGroup (07/2026): https://fiingroup.vn/Data/pdf/BI/Cap-nhat-bao-cao-doanh-nghiep-SME-tai-Viet-Nam.pdf<br>• VPBankSME: https://smeconnect.vpbank.com.vn/digital/vontinchap & https://smeconnect.vpbank.com.vn/growonline<br>• VPBank CommCredit: https://tinchaphokinhdoanh.vpbank.com.vn/<br>• BCTN VPBank 2025 (30/03/2026): https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf |
| **6. Mức độ khớp Hạ tầng Phân phối VPBank** | • Triển khai trực tiếp trên nền tảng ngân hàng số doanh nghiệp **`VPBank NEOBiz / NEOBiz Plus`** (tệp gần 200.000 DN SME, hỗ trợ tài khoản VAT, kế toán doanh nghiệp và duyệt nhiều cấp theo vai trò). | • Triển khai trực tiếp trên hệ sinh thái **`VPBank CommCredit / Shop Thịnh Vượng Pro` (2026)** (tích hợp sẵn Loa Thịnh Vượng, HĐĐT không giới hạn, nộp thuế eTax, Tự động sinh lời 3,5%). | • BCTN VPBank 2025 (30/03/2026): https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf<br>• VPBank Shop Thịnh Vượng Pro (2026): https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/shop-thinh-vuong-pro-phien-ban-nang-cap-toan-dien-giup-toi-uu-moi-nhu-cau-quan-ly-van-hanh-cua-ho-kinh-doanh-tren-mot-nen-tang |

> [!IMPORTANT]
> **Nguyên tắc kỷ luật mẫu số (Zero Denominator Mixing):**
> 1. **`16% COD` (Worldpay 2026)** đo trên mẫu số *tổng giá trị tiền TMĐT*, trong khi **`77,5% chọn COD` (Tạp chí Kinh tế - Tài chính 2025)** đo trên mẫu số *tần suất lựa chọn của người mua* (tập trung ở đơn hàng giá trị nhỏ). Tuyệt đối không dùng 77,5% nhân với GMV!
> 2. **`1%–5% EBITA` (EY)** và **`3%–5% doanh thu` (MGI Research)** là hai nguồn trích dẫn thứ cấp quốc tế có **mẫu số khác nhau** (lợi nhuận hoạt động trước lãi/thuế/khấu hao vs. doanh thu). Tuyệt đối không cộng gộp hai tỷ lệ này; trong mô hình tài chính Phần 2 chỉ dùng chuẩn doanh thu (MGI Research) với hệ số thu hồi thận trọng thấp hơn nhiều (`0,5%–1,0%` doanh thu, gắn nhãn `[Giả định minh họa]`).
> 3. **Luật Bảo vệ dữ liệu cá nhân:** **Luật số 91/2025/QH15** và **Nghị định 356/2025/NĐ-CP** (hiệu lực `01/01/2026`) đã **thay thế hoàn toàn Nghị định 13/2023/NĐ-CP** (NĐ 13/2023 đã hết hiệu lực).

---

### 1.2. Áp lực Tài chính VPBank 9T/2026 — Lý do Định lượng Buộc Đầu tư AI Agent Giữ Dòng tiền CASA

| Chỉ tiêu Tài chính Hợp nhất / Riêng lẻ VPBank | Năm 2025 (BCTN 2025, 30/03/2026) | 9 Tháng đầu năm 2026 (BCTC/TCBC Q3/2026) | Ý nghĩa Định lượng cho Bài toán ROI |
| :--- | :--- | :--- | :--- |
| **Tổng tài sản hợp nhất** | **1,26 triệu tỷ VNĐ** | **>1,61 triệu tỷ VNĐ** (+27,8% YTD) | Quy mô mở rộng rất nhanh, đòi hỏi nền vốn ổn định. |
| **Lợi nhuận trước thuế hợp nhất** | **30.625 tỷ VNĐ** (+53% YoY) | **29.911 tỷ VNĐ** (+46,7% YoY; riêng Q3 >11.030 tỷ) | Đủ dư địa tài chính để đầu tư hạ tầng AI chiến lược. |
| **Dư nợ tín dụng** | Dư nợ SME **+38% YoY**; WSME **25.658 tỷ VNĐ** | Riêng lẻ **1,1 triệu tỷ** (+~30% YTD); Cho vay KH hợp nhất **>1,21 triệu tỷ** (+28,4%) | Tăng trưởng tín dụng SME là động cơ chủ lực, nhưng cần giữ NPL riêng lẻ **~2%** (hợp nhất **<3%**). |
| **Tiền gửi KH & Giấy tờ có giá (GTCG)** | Tổng huy động **+35,6%** | **~986.742 tỷ VNĐ** (+34,2% YTD): Tiền gửi KH **793.047 tỷ** (+26,27%) & GTCG **193.694 tỷ** (+80,82%) | Huy động phụ thuộc mạnh vào chứng chỉ tiền gửi (tăng gần 97.500 tỷ; kỳ hạn <12T tăng **3,85 lần** lên >99.024 tỷ). |
| **Áp lực Chi phí lãi 9T/2026** | *Nền so sánh cùng kỳ* | **Tổng chi phí lãi tăng +80,9% YoY** (lên gần **54.099 tỷ VNĐ**), nhanh hơn nhiều so với thu nhập lãi (+49,3%); chi phí lãi GTCG **+136,5%** (>8.619 tỷ), chi phí lãi tiền gửi **+71%** (gần 35.550 tỷ) | **Nút thắt chi phí vốn cấp bách nhất của VPBank:** Cần nguồn vốn không kỳ hạn giá rẻ (CASA) từ dòng tiền giao dịch merchant để bảo vệ NIM. |
| **Quy mô & Tỷ lệ CASA** | **96.301 tỷ VNĐ** (+~38% YoY); tỷ lệ **15,3%** | **Không công bố công khai** *(chưa nêu trong TCBC Q3/2026)* | Còn biên độ tăng rất lớn so với nhóm dẫn đầu (MSB 28,9% cuối 2025, Techcombank). **Mỗi +1,0 điểm % CASA trên nền 793.047 tỷ Tiền gửi KH Q3/2026 = +7.930,47 tỷ VNĐ vốn rẻ.** |
| **Lãi thuần dịch vụ & An toàn vốn** | CAR **14,35%**; NPL **<3%**; Vốn CSH **180.276 tỷ** | Lãi thuần dịch vụ **+76,3% YoY**; CAR **>13%**; NPL riêng lẻ **~2%**; Vốn CSH **200.078 tỷ** | Động lực dịch vụ thanh toán tăng mạnh; AI Agent giúp vừa mở rộng dịch vụ vừa kiểm soát rủi ro tín dụng SME. |

*Nguồn chính thức:* BCTN VPBank 2025 (`30/03/2026`, https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf) & Thông cáo KQKD 9T/2026 (Q3/2026, https://www.vpbank.com.vn/tin-tuc/thong-cao-bao-chi/2026/vpbank-dat-loi-nhuan-gan-30000-ty-dong-sau-9-thang-tang-gan-47-so-voi-cung-ky-nam-ngoai).

---

## PHẦN 2: MÔ HÌNH TÀI CHÍNH & ROI 3 NĂM CHUẨN PHỤ LỤC B (ĐÃ KIỂM TOÁN BẰNG PYTHON)

### 2.1. Bảng Tổng hợp Tham số Đầu vào & Phân tách Nguồn Minh bạch

| Nhóm tham số | Giá trị sử dụng trong mô hình | Phân loại nguồn & Căn cứ xác thực |
| :--- | :--- | :--- |
| **Chân trời phân tích (Horizon)** | **3 năm** (Đầu tư CapEx tại `t = 0`; Dòng tiền vận hành tại `t = 1, 2, 3`) | **Bắt buộc theo Phụ lục B** (`hack4biz_r2_master_brief.md`) |
| **Tỷ lệ chiết khấu NPV (`r`)** | **12,0% / năm** (`DF_1 = 0,892857`; `DF_2 = 0,797194`; `DF_3 = 0,711780`) | **Bắt buộc theo Phụ lục B** (`hack4biz_r2_master_brief.md`) |
| **Chuẩn quy đổi FTE** | **1.760 giờ / FTE / năm** | **Bắt buộc theo Phụ lục B** & Hồ sơ nghiên cứu Phần I.3 |
| **Thời gian đối soát thủ công hiện tại** | **6 giờ / merchant / tuần** = **312 giờ / merchant / năm** (`6 × 52`) | **Đề bài BTC** (Mục 1.1 & Mục 4); nhất quán với chuẩn quốc tế 20–50 giờ/tháng (`Maxima.ai` / `Enterpryze`) |
| **Tỷ lệ giảm thời gian đối soát nhờ AI** | **80,0%** *(bảo thủ — còn lại 62,4 giờ/năm = 1,20 giờ/tuần để duyệt Maker-Checker)* | **Nguồn nghiên cứu:** `Enterpryze` (**80%**), chọn mức bảo thủ hơn so với `ResearchGate` (**93%**) |
| **3 Kịch bản tỷ lệ chấp nhận (Adoption)** | **Thấp 20% — Cơ sở 50% — Cao 80%** | **Bắt buộc theo Phụ lục B** |
| **Lương sàn Kế toán doanh thu SME (Base)** | **11.000.000 VNĐ/tháng** = **132.000.000 VNĐ/năm** = **75.000 VNĐ/giờ** *(chưa BHXH/thưởng)* | **Nguồn công khai:** TopCV Việt Nam 2025–2026 (https://www.topcv.vn/luong-ke-toan) |
| **Lương Kế toán tổng hợp SME (Upper Ref.)** | **14.000.000 VNĐ/tháng** = **168.000.000 VNĐ/năm** = **~95.455 VNĐ/giờ** (`168tr / 1.760`, chính xác `95.454,55`) | **Nguồn công khai:** TopCV Việt Nam 2025–2026 (https://www.topcv.vn/luong-ke-toan) |
| **Đơn giá LLM API (Tầng tối ưu chi phí)** | • Gemini 2.5 Flash-Lite / GPT-4.1 Nano: **$0,10 / 1M input** & **$0,40 / 1M output**<br>• GPT-4o mini: **$0,15 / 1M input** & **$0,60 / 1M output** | **Nguồn công khai:** AnotherWrapper (05/12/2026), AI Free API (01/2026), Iternal.ai (https://llm.anotherwrapper.com/tools/llm-pricing/gemini-2.5-flash/gpt-4.1-mini-2025-04-14) |
| **Tỷ giá quy đổi USD/VNĐ** | **25.500 VNĐ / USD** | **`[Giả định minh họa]`** |
| **Tệp mục tiêu triển khai 3 năm (Rollout Cohort)** | **10.000 merchants** *(~5,0% trên nền gần 200.000 DN SME hiện hữu của VPBank; Pha 1 SME NEOBiz → Pha 2 mở rộng HKD ≥ 1 tỷ trên Shop Thịnh Vượng Pro)* | **`[Giả định minh họa]`** *(neo bảo thủ trên nền công khai gần 200.000 SME của VPBank)* |
| **Lộ trình tăng tốc triển khai (Ramp-up)** | **Năm 1: 40%** → **Năm 2: 75%** → **Năm 3: 100%** quy mô kịch bản | **`[Giả định minh họa]`** *(phản ánh thực tế rollout 2 pha ngân hàng)* |
| **Tổng CapEx đầu tư ban đầu (Năm 0)** | **7.500 triệu VNĐ (7,50 tỷ VNĐ)** *(xem phân rã mục 2.3)* | **`[Giả định minh họa]`** *(hồ sơ nghiên cứu ghi rõ: Không có nguồn công khai chuẩn CapEx tại VN)* |
| **OpEx cố định (Fixed OpEx)** | **3.000 triệu VNĐ / năm (3,00 tỷ VNĐ/năm)** *(Private Cloud/On-prem nội địa 1,20 tỷ + 4 FTE vận hành/API/DPIA 1,80 tỷ)* | **`[Giả định minh họa]`** |
| **OpEx biến đổi (Variable OpEx / merchant)** | **200.000 VNĐ / merchant / năm** *(gồm ngân sách LLM API có đệm 5× = `$0,50/tháng` = `153.000 VNĐ/năm` + lưu trữ/cảnh báo `47.000 VNĐ/năm`)* | **`[Giả định minh họa]`** *(xây dựng trên đơn giá LLM API công khai 2025–12/2026)* |
| **Mô hình thương mại hóa (Monetization)** | **Embedded Freemium (`0 VNĐ` phí SaaS gói cốt lõi)** gắn điều kiện **Primary Settlement Account** tại VPBank | **Nhất quán `@strategist` (Hướng 2)** — phù hợp cạnh tranh khi Shop Thịnh Vượng Pro, MB mSeller, ACB đang miễn phí PMBH |
| **Động lực tạo giá trị trực tiếp cho VPBank** | • **CASA tăng thêm:** `35 triệu VNĐ/merchant` × chênh lệch chi phí vốn `3,5%/năm` = **`1,225 triệu VNĐ/merchant/năm`**<br>• **Bán chéo tín dụng sạch (Consent Gate):** `12%` chuyển đổi × dư nợ BQ `300 triệu VNĐ` × NIM sau rủi ro `3,5%/năm` = **`1,260 triệu VNĐ/merchant/năm`**<br>• **Tiết kiệm vận hành tra soát nội bộ:** `3,0 giờ/merchant/năm` × `100.000 VNĐ/giờ` = **`0,300 triệu VNĐ/merchant/năm`**<br>• **Tổng lợi ích trực tiếp VPBank:** **`2,785 triệu VNĐ/merchant/năm`** *(chưa tính Upside từ Acquiring MDR & giảm Churn để tuyệt đối không bịa biểu phí MDR VPBank sau 01/08/2026)* | **`[Giả định minh họa]`** *(mức lương Ops ngân hàng không có nguồn công khai; 100.000đ/giờ = 176tr/năm bảo thủ hơn nhiều so với lương RM TopCV 360tr/năm = ~204.545đ/giờ)* |

---

### 2.2. Góc nhìn (a): Kinh tế Đơn vị phía Merchant (Merchant-side Unit Economics / 1 Merchant / Năm)

#### A. Tiết kiệm Thời gian, FTE và Lương Kế toán Trực tiếp (Hard Savings — Không cần giả định doanh thu)

| Chỉ tiêu tính toán (trên 01 Merchant hoạt động / năm) | Công thức chuẩn Phụ lục B | Mức sàn bảo thủ (Kế toán doanh thu) | Mức tham chiếu cao (Kế toán tổng hợp) |
| :--- | :--- | :---: | :---: |
| Thời gian đối soát thủ công hiện tại (As-Is) | `6 giờ/tuần × 52 tuần` | **312,0 giờ / năm** | **312,0 giờ / năm** |
| Thời gian tiết kiệm nhờ AI (bảo thủ `80%`, Enterpryze) | `312,0 × 80%` | **249,6 giờ / năm** | **249,6 giờ / năm** |
| Thời gian còn lại cho Maker-Checker & ngoại lệ (To-Be) | `312,0 × 20%` | **62,4 giờ / năm** (`1,20 giờ/tuần`) | **62,4 giờ / năm** (`1,20 giờ/tuần`) |
| Quy đổi FTE tiết kiệm trên 1 Merchant | `249,6 / 1.760` | **0,141818 FTE / năm** *(1 FTE / 7,05 shop)* | **0,141818 FTE / năm** *(1 FTE / 7,05 shop)* |
| Đơn giá lương gộp theo giờ (TopCV 2025–2026, chưa BHXH) | `Lương tháng × 12 / 1.760` | **75.000 VNĐ / giờ** *(11 triệu/tháng)* | **95.454,55 VNĐ / giờ** *(~95.455đ, 14 triệu/tháng)* |
| **Giá trị tiết kiệm nhân công trực tiếp / Merchant / Năm** | `249,6 × Đơn giá giờ` | **18.720.000 VNĐ / năm** *(1.560.000đ/tháng)* | **23.825.455 VNĐ / năm** *(1.985.455đ/tháng)* |

#### B. Chi phí Biên LLM API theo Kiến trúc 2 Tầng (Deterministic Engine + Exception-only AI Agent)

Nhờ **Tầng 1 (Deterministic Engine)** xử lý 100% khớp lệnh chuẩn, tính phí/VAT/SLA với chi phí LLM = `0 VNĐ`, **Tầng 2 (LLM Agent)** chỉ được gọi cho nhóm đơn ngoại lệ, phân tích ghi chú phi cấu trúc và báo cáo tư vấn VPBank Alternative:
- **Tải giả định cho 1 SME đa kênh tiêu biểu `[Giả định minh họa]`:** `80 lệnh gọi LLM/tháng` (tương đương ~15% ngoại lệ trên 500 đơn/tháng + 4 báo cáo tuần + 1 báo cáo tư vấn tháng), mỗi lệnh `4.000 input tokens` + `1.000 output tokens` → **`0,32 triệu input tokens` + `0,08 triệu output tokens / merchant / tháng`**.
- **Chi phí lý thuyết theo đơn giá công khai 2025–12/2026 (tỷ giá `25.500 VNĐ/USD` `[Giả định minh họa]`):**
  - Dùng **Gemini 2.5 Flash-Lite / GPT-4.1 Nano** (`$0,10` input / `$0,40` output): `$0,0640 / tháng` = `$0,7680 / năm` ≈ **`19.584 VNĐ / merchant / năm`**.
  - Dùng **GPT-4o mini** (`$0,15` input / `$0,60` output): `$0,0960 / tháng` = `$1,1520 / năm` ≈ **`29.376 VNĐ / merchant / năm`**.
- **Ngân sách dự phòng đưa vào mô hình VPBank (`[Giả định minh họa]` — gấp ~5× chi phí lý thuyết GPT-4o mini để phòng ngừa biến động giá API như việc Gemini 3.8 Flash tăng gấp đôi từ `01/01/2027` và chứng từ nặng):** **`$0,50 / merchant / tháng` = `$6,00 / năm` = `153.000 VNĐ / merchant / năm`** (+ `47.000 VNĐ/năm` lưu trữ/cảnh báo = **`200.000 VNĐ / merchant / năm`** Variable OpEx).
- **Ý nghĩa kinh tế đơn vị:** Chi phí biên AI mà VPBank gánh (`29.376 – 153.000 VNĐ/năm`) chỉ chiếm **0,16% – 0,82%** so với giá trị lương kế toán tiết kiệm được cho chính merchant (`18,72 triệu VNĐ/năm`) — giải thích tại sao mô hình **Embedded Freemium (`0 VNĐ` phí SaaS)** cực kỳ bền vững về mặt kinh tế!

#### C. Độ nhạy Thu hồi Rò rỉ Doanh thu phía Merchant (`[Giả định minh họa]` trên Chuẩn Tham chiếu Quốc tế)

> *Lưu ý minh bạch:* Việt Nam **chưa có khảo sát công khai** đo tỷ lệ % thất thoát doanh thu SME. Bảng dưới sử dụng tỷ lệ thu hồi ròng rất thận trọng **`0,5%` và `1,0%` doanh thu** `[Giả định minh họa]` (chỉ bằng 1/6 đến 1/3 mức rò rỉ `3%–5% doanh thu` theo chuẩn tham chiếu quốc tế MGI Research 12/2025, tách biệt hoàn toàn với chuẩn `1%–5% EBITA` của EY).

| Quy mô Doanh thu / Năm của Merchant `[Giả định minh họa]` | Thu hồi rò rỉ @ `0,5%` doanh thu `[Giả định minh họa]` | Thu hồi rò rỉ @ `1,0%` doanh thu `[Giả định minh họa]` | Tổng Lợi ích Kinh tế / Merchant / Năm *(Tiết kiệm FTE `18,72–23,83tr` + Thu hồi rò rỉ)* |
| :--- | :---: | :---: | :---: |
| **Bậc 1:** HKD ≥ 1 tỷ / Micro SME (`1,5 tỷ VNĐ/năm`) | `7,50 triệu VNĐ` | `15,00 triệu VNĐ` | **26,22 – 38,83 triệu VNĐ / năm** |
| **Bậc 2:** Small Omnichannel SME (`3,0 tỷ VNĐ/năm`) | `15,00 triệu VNĐ` | `30,00 triệu VNĐ` | **33,72 – 53,83 triệu VNĐ / năm** |
| **Bậc 3:** SME đa kênh tăng trưởng (`6,0 tỷ VNĐ/năm`) | `30,00 triệu VNĐ` | `60,00 triệu VNĐ` | **48,72 – 83,83 triệu VNĐ / năm** |

---

### 2.3. Góc nhìn (b): Mô hình Đầu tư & ROI 3 Năm Góc nhìn Hệ sinh thái VPBank (Chuẩn Phụ lục B)

> **Nguyên tắc chống đếm trùng (Zero Double-Counting):** Lợi ích tiết kiệm lương kế toán phía Merchant (`18,72 triệu/shop/năm`) **KHÔNG được cộng vào dòng tiền NPV của VPBank**; nó được báo cáo ở dòng riêng như *Tác động Hệ sinh thái (Merchant Ecosystem Impact)*. Dòng tiền NPV/ROI của VPBank chỉ tính thuần 3 nguồn thu/tiết kiệm thực trên P&L ngân hàng (CASA Funding Spread + Risk-Adjusted Credit Cross-Sell NIM + Tiết kiệm Ops nội bộ), và **không cộng Acquiring MDR** để bảo toàn tính bảo thủ và tuân thủ Mục 6.3.

#### A. Cơ cấu Đầu tư CapEx Năm 0 (`[Giả định minh họa]` — Tổng `7.500 triệu VNĐ`)

| Hạng mục CapEx (Năm 0 — trước Go-Live) | Ngân sách `[Giả định minh họa]` | Mục tiêu kỹ thuật & Tuân thủ |
| :--- | :---: | :--- |
| 1. Deterministic Reconciliation Engine + Connector API Core Banking, 4 nền tảng lõi (`Shopee, TikTok, GrabFood, ShopeeFood`) & 3 hãng COD (`GHN, GHTK, J&T`) | **3.500 triệu VNĐ** | Đảm bảo đối soát chính xác 100%, hỗ trợ hợp đồng theo ngày hiệu lực, tách sao kê phi doanh thu. |
| 2. Meaningful AI Agent Core + Lớp PII De-identification nội địa + 5 lớp User Protections (Maker-Checker 1/2 cấp, Audit Trail, Consent Gate, Tenant Isolation) | **2.000 triệu VNĐ** | Tuân thủ **Khoản 1 Điều 2 & Điều 30 Luật 91/2025/QH15** và Mục 6.4 BTC. |
| 3. Tích hợp UI/UX nhúng vào `VPBank NEOBiz` & `Shop Thịnh Vượng Pro` | **1.200 triệu VNĐ** | Trải nghiệm liền mạch trên 2 nền tảng sẵn có của VPBank, không tạo app rời. |
| 4. Pentest An toàn thông tin, Lập Hồ sơ DPIA (gửi Cục A05 theo NĐ 356/2025/NĐ-CP) & UAT | **800 triệu VNĐ** | Kiểm định an toàn bảo mật ngân hàng & hoàn tất hồ sơ pháp lý trước vận hành. |
| **TỔNG CAPEX (NĂM 0)** | **7.500 triệu VNĐ (7,50 tỷ VNĐ)** | *Tất cả là `[Giả định minh họa]` do không có chuẩn CapEx công khai tại VN.* |

#### B. Bảng So sánh Kết quả 3 Kịch bản Adoption: Thấp (20%) — Cơ sở (50%) — Cao (80%) (`r = 12%/năm`)

*(Đơn vị tiền tệ: **triệu VNĐ** trừ khi ghi rõ; Cohort mục tiêu = `10.000 merchants` `[Giả định minh họa]`; Ramp-up Y1 `40%` / Y2 `75%` / Y3 `100%` `[Giả định minh họa]`)*

| Chỉ tiêu Tài chính & Vận hành (3 Năm) | Kịch bản THẤP (`20%`) | Kịch bản CƠ SỞ (`50%`) | Kịch bản CAO (`80%`) |
| :--- | :---: | :---: | :---: |
| **Số Merchant hoạt động (Y1 / Y2 / Y3)** | `800` / `1.500` / **`2.000`** | `2.000` / `3.750` / **`5.000`** | `3.200` / `6.000` / **`8.000`** |
| **Tổng Merchant-Years tích lũy 3 năm** | `4.300` | `10.750` | `17.200` |
| **CapEx (Năm 0)** `[Giả định minh họa]` | `7.500,00` | `7.500,00` | `7.500,00` |
| **Tổng OpEx 3 năm** *(Fixed `9.000` + Variable)* `[Giả định minh họa]` | `9.860,00` | `11.150,00` | `12.440,00` |
| **Tổng Chi phí 3 năm (CapEx + 3Y OpEx)** | `17.360,00` | `18.650,00` | `19.940,00` |
| — *Trong đó: Lợi ích CASA (3 năm)* | `5.267,50` | `13.168,75` | `21.070,00` |
| — *Trong đó: Lợi ích Tín dụng sạch (3 năm)* | `5.418,00` | `13.545,00` | `21.672,00` |
| — *Trong đó: Tiết kiệm Ops tra soát VPBank (3 năm)* | `1.290,00` | `3.225,00` | `5.160,00` |
| **Tổng Lợi ích Trực tiếp VPBank (3 năm)** `[Giả định minh họa]` | **`11.975,50`** | **`29.938,75`** | **`47.902,00`** |
| **Lợi nhuận ròng chưa chiết khấu (3 năm)** | `-5.384,50` | **`+11.288,75`** | **`+27.962,00`** |
| **PV(Lợi ích 3 năm @ 12%)** | `9.284,18` | `23.210,45` | `37.136,72` |
| **PV(Tổng chi phí: CapEx + PV OpEx @ 12%)** | `15.372,22` | `16.372,31` | `17.372,40` |
| **NPV 3 năm (Chiết khấu `12%/năm`)** | **`-6.088,04`** *(-6,09 tỷ)* | **`+6.838,14`** *(+6,84 tỷ)* | **`+19.764,31`** *(+19,76 tỷ)* |
| **Tỷ suất hoàn vốn nội bộ (IRR 3 năm)** | `-32,21%` | **`+48,75%`** | **`+106,42%`** |
| **ROI chưa chiết khấu** `=(3Y Ben - Total Cost) / Total Cost` | `-31,02%` | **`+60,53%`** | **`+140,23%`** |
| **ROI có chiết khấu** `= NPV / PV(Total Cost)` | `-39,60%` | **`+41,77%`** | **`+113,77%`** |
| **Thời gian hoàn vốn (Payback — chưa chiết khấu)** | **`> 36 tháng`** | **`21,6 tháng`** | **`14,1 tháng`** |
| **Thời gian hoàn vốn (Discounted Payback @ 12%)** | **`> 36 tháng`** | **`24,4 tháng`** | **`15,4 tháng`** |
| **Số dư CASA tăng thêm tại Năm 3 (tỷ VNĐ)** | `70,00 tỷ` *(+0,0088% tiền gửi)* | **`175,00 tỷ`** *(+0,0221% tiền gửi)* | **`280,00 tỷ`** *(+0,0353% tiền gửi)* |
| **FTE vận hành tra soát VPBank tiết kiệm (Y3 / Lũy kế 3Y)** | `3,41` / `7,33 FTE-năm` | **`8,52`** / **`18,32 FTE-năm`** | **`13,64`** / **`29,32 FTE-năm`** |
| **Tác động Hệ sinh thái Merchant: FTE tiết kiệm (Y3 / Lũy kế 3Y)** | `283,64` / `609,82 FTE-năm` | **`709,09`** / **`1.524,55 FTE-năm`** | **`1.134,55`** / **`2.439,27 FTE-năm`** |
| **Tác động Hệ sinh thái Merchant: Lương kế toán tiết kiệm 3 năm** *(mức sàn 75.000đ/giờ)* | `80.496,00` *(80,50 tỷ)* | **`201.240,00`** *(201,24 tỷ)* | **`321.984,00`** *(321,98 tỷ)* |

> [!NOTE]
> **Ý nghĩa quản trị của Kịch bản Thấp (20%) có NPV âm (`-6,09 tỷ VNĐ`):**
> Việc kịch bản stress-test Thấp (20%) ghi nhận NPV âm chứng minh mô hình tài chính **hoàn toàn trung thực, không "vẽ số" lạc quan giả tạo**. Ngay trong kịch bản này, dòng tiền vận hành hàng năm của dự án đã chuyển dương từ **Năm 2 (`+877,50 triệu`)** và **Năm 3 (`+2.170,00 triệu`)**.
> - **Điểm hòa vốn vận hành hàng năm (Steady-state OpEx Break-even):** Chỉ cần **`1.161 active merchants`** (`3.000 / (2,785 - 0,200) = 1.160,54`) là dòng tiền vận hành hàng năm bắt đầu có lãi.
> - **Điểm hòa vốn NPV 3 năm (`NPV @ 12% = 0`):** Cần **`3.413 peak merchants`** vào Năm 3, tương ứng tỷ lệ chấp nhận **`34,13%`** trên cohort 10.000 merchant (chỉ bằng **1,71%** trên tệp gần 200.000 DN SME hiện hữu của VPBank).

#### C. Chi tiết Dòng tiền Từng Năm (Năm 0 → Năm 3) — Kịch bản Cơ sở (`50%` Adoption) & 2 Kịch bản Biên

*(Đơn vị: **triệu VNĐ**; `DF_1 = 1/1,12 = 0,892857`; `DF_2 = 1/1,12² = 0,797194`; `DF_3 = 1/1,12³ = 0,711780`)*

| Kịch bản | Năm | Active Merchants | Lợi ích CASA | Lợi ích Tín dụng | Tiết kiệm Ops Bank | Tổng Lợi ích | Fixed OpEx | Var OpEx | Tổng OpEx | Dòng tiền thuần (`Net CF`) | Giá trị hiện tại (`PV @ 12%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **THẤP (20%)** | `Y0` | — | — | — | — | — | — | — | — | `-7.500,00` | `-7.500,00` |
| | `Y1` | `800` | `980,00` | `1.008,00` | `240,00` | `2.228,00` | `3.000,00` | `160,00` | `3.160,00` | `-932,00` | `-832,14` |
| | `Y2` | `1.500` | `1.837,50` | `1.890,00` | `450,00` | `4.177,50` | `3.000,00` | `300,00` | `3.300,00` | `+877,50` | `+699,54` |
| | `Y3` | `2.000` | `2.450,00` | `2.520,00` | `600,00` | `5.570,00` | `3.000,00` | `400,00` | `3.400,00` | `+2.170,00` | `+1.544,56` |
| **Tổng Thấp** | **3Y** | **4.300 MY** | **5.267,50** | **5.418,00** | **1.290,00** | **11.975,50** | **9.000,00** | **860,00** | **9.860,00** | **-5.384,50** | **NPV = -6.088,04** |
| **CƠ SỞ (50%)** | `Y0` | — | — | — | — | — | — | — | — | `-7.500,00` | `-7.500,00` |
| | `Y1` | `2.000` | `2.450,00` | `2.520,00` | `600,00` | `5.570,00` | `3.000,00` | `400,00` | `3.400,00` | `+2.170,00` | `+1.937,50` |
| | `Y2` | `3.750` | `4.593,75` | `4.725,00` | `1.125,00` | `10.443,75` | `3.000,00` | `750,00` | `3.750,00` | `+6.693,75` | `+5.336,22` |
| | `Y3` | `5.000` | `6.125,00` | `6.300,00` | `1.500,00` | `13.925,00` | `3.000,00` | `1.000,00` | `4.000,00` | `+9.925,00` | `+7.064,42` |
| **Tổng Cơ sở** | **3Y** | **10.750 MY** | **13.168,75** | **13.545,00** | **3.225,00** | **29.938,75** | **9.000,00** | **2.150,00** | **11.150,00** | **+11.288,75** | **NPV = +6.838,14** |
| **CAO (80%)** | `Y0` | — | — | — | — | — | — | — | — | `-7.500,00` | `-7.500,00` |
| | `Y1` | `3.200` | `3.920,00` | `4.032,00` | `960,00` | `8.912,00` | `3.000,00` | `640,00` | `3.640,00` | `+5.272,00` | `+4.707,14` |
| | `Y2` | `6.000` | `7.350,00` | `7.560,00` | `1.800,00` | `16.710,00` | `3.000,00` | `1.200,00` | `4.200,00` | `+12.510,00` | `+9.972,90` |
| | `Y3` | `8.000` | `9.800,00` | `10.080,00` | `2.400,00` | `22.280,00` | `3.000,00` | `1.600,00` | `4.600,00` | `+17.680,00` | `+12.584,27` |
| **Tổng Cao** | **3Y** | **17.200 MY** | **21.070,00** | **21.672,00** | **5.160,00** | **47.902,00** | **9.000,00** | **3.440,00** | **12.440,00** | **+27.962,00** | **NPV = +19.764,31** |

*(Ghi chú: `MY` = Merchant-Years tích lũy trong 3 năm; cột `PV @ 12%` ở dòng Tổng đã bao gồm `-7.500,00` CapEx Năm 0 và chính xác đến `0,01 triệu VNĐ` theo hệ số chiết khấu không làm tròn trong Python.)*

---

### 2.4. Phân tích Độ nhạy (Sensitivity Analysis) — Chứng minh Biên An toàn cho Ban Giám khảo VPBank

#### A. Độ nhạy 2 chiều NPV 3 năm (`@ 12%`, Kịch bản Cơ sở `50%`) theo Số dư CASA & Tỷ lệ Chuyển đổi Tín dụng (`[Giả định minh họa]`)

*(Đơn vị: **triệu VNĐ**; giữ nguyên CapEx `7.500tr`, Fixed OpEx `3.000tr/năm`, Var OpEx `200k/shop`, Spread CASA `3,5%`, Dư nợ BQ `300tr`, NIM `3,5%`, Ops `300k/shop`)*

| Số dư CASA tăng thêm / Merchant `[Giả định minh họa]` | Chuyển đổi Tín dụng `8%` | Chuyển đổi Tín dụng `12%` *(Base)* | Chuyển đổi Tín dụng `16%` |
| :--- | :---: | :---: | :---: |
| **Thận trọng (`20 triệu VNĐ/shop`)** | `-1.037,58` | **`+2.462,74`** | **`+5.963,06`** |
| **Cơ sở (`35 triệu VNĐ/shop`)** | **`+3.337,82`** | **`+6.838,14`** | **`+10.338,45`** |
| **Lạc quan (`50 triệu VNĐ/shop`)** | **`+7.713,22`** | **`+11.213,53`** | **`+14.713,85`** |

→ **Nhận xét quản trị rủi ro:** **8/9 ô kịch bản độ nhạy đều cho NPV dương** (từ `+2,46 tỷ` đến `+14,71 tỷ VNĐ`). Chỉ trong cú sốc kép cùng lúc giảm CASA xuống 20 triệu/shop *và* giảm chuyển đổi tín dụng xuống 8% thì NPV mới âm nhẹ (`-1,04 tỷ VNĐ`) — chưa kể phần biên an toàn chưa tính đến từ **tăng trưởng doanh số Acquiring (`MerchantQR / SmartPOS / SoftPOS / EcomPay`)** và **giảm tỷ lệ rời bỏ (Merchant Churn)**.

#### B. Độ nhạy Lợi ích Chi phí Vốn CASA ở Quy mô Toàn Ngân hàng VPBank (Neo trên Tiền gửi KH Q3/2026 = `793.047 tỷ VNĐ`)

Nếu dự án vượt qua giai đoạn thí điểm `10.000 merchant` và mở rộng toàn hệ sinh thái VPBankSME (~200.000 DN SME) + Shop Thịnh Vượng Pro (hàng trăm nghìn HKD), tác động tiết kiệm chi phí vốn hàng năm (trên nền Tiền gửi KH hợp nhất công bố Q3/2026 **`793.047 tỷ VNĐ`**) như sau:

| Mức cải thiện tỷ lệ CASA toàn VPBank *(từ nền 15,3% cuối 2025)* | Quy mô CASA tăng thêm (`793.047 tỷ × Δ%`) | Tiết kiệm chi phí vốn/năm @ Spread `2,5%` `[Giả định minh họa]` | Tiết kiệm chi phí vốn/năm @ Spread `3,5%` `[Giả định minh họa]` | Tiết kiệm chi phí vốn/năm @ Spread `4,5%` `[Giả định minh họa]` |
| :--- | :---: | :---: | :---: | :---: |
| **`+0,10 điểm %`** *(tương đương 15,40%)* | **+793,05 tỷ VNĐ** | `19,83 tỷ VNĐ/năm` | **`27,76 tỷ VNĐ/năm`** | `35,69 tỷ VNĐ/năm` |
| **`+0,25 điểm %`** *(tương đương 15,55%)* | **+1.982,62 tỷ VNĐ** | `49,57 tỷ VNĐ/năm` | **`69,39 tỷ VNĐ/năm`** | `89,22 tỷ VNĐ/năm` |
| **`+0,50 điểm %`** *(tương đương 15,80%)* | **+3.965,24 tỷ VNĐ** | `99,13 tỷ VNĐ/năm` | **`138,78 tỷ VNĐ/năm`** | `178,44 tỷ VNĐ/năm` |
| **`+1,00 điểm %`** *(tương đương 16,30%)* | **+7.930,47 tỷ VNĐ** | `198,26 tỷ VNĐ/năm` | **`277,57 tỷ VNĐ/năm`** | `356,87 tỷ VNĐ/năm` |

→ **Kết luận chiến lược tài chính:** Chỉ cần dự án AI Revenue Assurance Agent mở rộng toàn hệ sinh thái giúp VPBank cải thiện thêm **`+0,10 điểm %` tỷ lệ CASA** (chỉ 1/10 của 1 điểm phần trăm), riêng lợi ích tiết kiệm chi phí vốn hàng năm (`27,76 tỷ VNĐ/năm` @ spread 3,5%) đã **gấp 3,7 lần toàn bộ CapEx đầu tư ban đầu (`7,50 tỷ VNĐ`)** — chứng minh tính cấp thiết và đòn bẩy tài chính vượt trội cho VPBank trong bối cảnh chi phí lãi 9T/2026 đang tăng `+80,9%`.

---

## PHẦN 3: GIỚI HẠN DỮ LIỆU CÔNG KHAI (DATA LIMITATIONS) & ĐỀ XUẤT XÁC MINH VỚI VPBANK (14/12)

Để đảm bảo chuẩn mực kiểm toán dữ liệu tuyệt đối trước Ban Giám khảo:
1. **7 chỉ tiêu "Không có nguồn công khai" đã được giữ nguyên trạng, không bịa số:** (i) Tỷ trọng % doanh thu riêng Website D2C độc lập; (ii) Tăng trưởng giao dịch thẻ qua POS riêng năm 2025–2026; (iii) Tỷ lệ % thất thoát doanh thu trung bình riêng tại Việt Nam/ĐNÁ; (iv) Thống kê thiệt hại riêng từ bill chuyển khoản giả; (v) Khảo sát định lượng thời gian đối soát thủ công & sai lệch COD riêng tại VN; (vi) Lương chuẩn hóa riêng cho nhân sự Vận hành/CSKH Merchant ngân hàng; (vii) Chuẩn mức CapEx xây dựng hệ thống AI đối soát tại VN.
2. **4 thông số nội bộ VPBank "Không công bố công khai (cần liên hệ thỏa thuận)" cần ưu tiên hỏi tại Workshop #2 VPBank (`14/12/2026`):** (i) Biểu phí % MDR & SLA T+n cập nhật hiệu lực `01/08/2026` cho `MerchantQR` (nguồn thẻ/xuyên biên giới), `POS/SmartPOS`, `SoftPOS`, `EcomPay`; (ii) Quy mô tập khách hàng HKD CommCredit / Shop Thịnh Vượng Pro đang hoạt động và số dư CASA bình quân/merchant; (iii) Tỷ lệ chuyển đổi vay tín chấp qua dữ liệu doanh thu thay thế (`Grow Online` / `Vay tín chấp HKD theo doanh thu TMĐT`); (iv) Khối lượng ticket tra soát/tháng của đội Merchant Ops để thay thế các tham số `[Giả định minh họa]` bằng số thực nếu VPBank chia sẻ.

---

### 2.5. CFO Stress-Test Độc lập: Rủi ro Pha loãng CASA Spread Pha 2 & Vai trò Tài chính của Lớp 4 Consent Gate

Khi mở rộng sang HKD trên *Shop Thịnh Vượng* (có tính năng **Tự động sinh lời 3,5%**), net funding spread CASA bình quân pha trộn (*Blended CASA Spread*) có thể thấp hơn mức `3,5%` của tài khoản doanh nghiệp NEOBiz. Kiểm định Stress-Test độc lập bằng Python cho Kịch bản Cơ sở (`50%`, `r = 12%`) cho thấy:

| Kịch bản CFO Stress-Test (`@ 12%`, Kịch bản Cơ sở `50%` `[Giả định minh họa]`) | Lợi ích / Shop / Năm | NPV 3 năm (`@ 12%`) | Kết luận Quản trị |
| :--- | :---: | :---: | :--- |
| **Stress 1 — Pha loãng CASA Pha 2:** Blended Spread giảm từ `3,5%` xuống **`2,5%`** | `2,435 triệu` | **`+3.921,20 triệu` (`+3,92 tỷ`)** | Vẫn lãi đậm; hòa vốn NPV chỉ dịch nhẹ lên `39,47%` (`3.948` shop). |
| **Stress 2 — Pha loãng CASA sâu:** Blended Spread giảm mạnh xuống **`2,0%`** | `2,260 triệu` | **`+2.462,74 triệu` (`+2,46 tỷ`)** | Vẫn giữ vững biên NPV dương đáng kể. |
| **Stress 3 — Cú sốc kép:** Blended Spread **`2,5%` VÀ** chuyển đổi tín dụng giảm còn **`8%`** | `2,015 triệu` | **`+420,88 triệu` (`+0,42 tỷ`)** | Vẫn duy trì NPV dương ngay trong cú sốc kép. |
| **Stress 4 — Không bật Lớp 4 Consent Gate:** Chuyển đổi tín dụng = **`0%`** *(chỉ CASA `3,5%` + Ops)* | `1,525 triệu` | **`-3.662,82 triệu` (`-3,66 tỷ`)** | **Phát hiện sống còn:** Chứng minh bằng toán học rằng **Lớp 4 (Consent Gate → Tín dụng sạch)** không chỉ là nghĩa vụ Luật 91/Mục 6.4, mà là **trụ cột tài chính bắt buộc** giúp mô hình Embedded Freemium đạt NPV dương. |
