# Kiểm chứng nguồn – Nghiên cứu thị trường (chế độ Validate)

- **Dự án:** AI Merchant Revenue Assurance Agent – Hack4Biz 2026, Vòng 2, Đề 2 (VPBank)
- **Ngày kiểm chứng:** 11/12/2026
- **Phạm vi:** 40 nhận định có số liệu quan trọng nhất cho BRD, lấy từ 3 file `01_thi_truong_phap_ly.md`, `02_noi_dau_doi_soat.md`, `03_doi_thu_vpbank.md`. Cột "Nhận định" ghi số hiệu gốc, ví dụ (01-#12) là file 01, dòng 12.
- **Cách làm:**
  1. Mở lại từng URL gốc (WebFetch) và đối chiếu câu chứa con số cùng ngày đăng.
  2. Tìm nguồn thứ hai độc lập (WebSearch rồi mở trang).
  3. Với tài liệu của VPBank, tải PDF gốc về đọc trực tiếp: Biểu phí chấp nhận thanh toán (hiệu lực 01/8/2026), Performance Pack 2Q26 và Báo cáo thường niên 2025.
- **Lưu ý về độ tin cậy:** Trong file này, "nguồn chính thức" là văn bản do VPBank, NAPAS, cơ quan nhà nước phát hành, hoặc báo chí dẫn nguyên văn số của cơ quan nhà nước. Số do doanh nghiệp tự công bố (Techcombank, Sapo, KiotViet…) chỉ là "lời tự nhận", không coi là chính thức.

**Nhãn:**
- **XÁC NHẬN**: có từ 2 nguồn khớp nhau, hoặc đã đọc trực tiếp nguồn chính thức.
- **MỘT PHẦN**: chỉ có 1 nguồn, hoặc số đúng nhưng đã cũ, hết hạn, bị hiểu sai phạm vi, hoặc lệch với nguồn khác.
- **LOẠI**: không tìm thấy, sai, hoặc URL hỏng. Không đưa vào BRD.

## Tổng hợp

| Nhãn | Số nhận định |
|---|---|
| XÁC NHẬN | 25 |
| MỘT PHẦN | 13 |
| LOẠI | 2 |
| **Tổng** | **40** |

---

## Bảng kiểm chứng

### A. Quy mô doanh nghiệp và hộ kinh doanh

| # | Nhận định | Con số | Nguồn | URL | Nhãn | Ghi chú (sửa lại số nếu sai) |
|---|---|---|---|---|---|---|
| 1 | Kết quả sơ bộ Tổng điều tra kinh tế 2026, số liệu đến 31/12/2025 (01-#1) | Gần 6,3 triệu cơ sở kinh tế; gần 5,3 triệu cơ sở SXKD cá thể; khoảng 876,2 nghìn DN/HTX | VnEconomy (dẫn Cục Thống kê), 13/07/2026; VietnamPlus và nhiều báo khác cùng ngày | https://vneconomy.vn/ca-nuoc-co-63-trieu-co-so-kinh-te-dang-hoat-dong-va-co-ket-qua-san-xuat-kinh-doanh.htm | XÁC NHẬN | Số đúng. Đây là kết quả **sơ bộ**. Kết quả chính thức dự kiến công bố khoảng 12/2026, cần kiểm tra lại trước khi nộp bài (hạn 23/12). |
| 2 | Số doanh nghiệp hoạt động có kết quả SXKD cuối 2025 (01-#2) | 859.048 DN; +2,4% so với 2024; +25,5% so với 2020 | VietnamPlus (TTXVN), 13/07/2026; các báo khác ghi thêm: lọc từ 1,22 triệu DN được thu thập thông tin | https://www.vietnamplus.vn/ca-nuoc-co-859048-doanh-nghiep-dang-hoat-dong-san-xuat-kinh-doanh-post1123945.vnp | XÁC NHẬN | Số đúng. Không cộng với số "vượt 1 triệu DN" (đó là số DN đang hoạt động theo đăng ký, cách đếm khác). |
| 3 | DN nhỏ và vừa chiếm gần như toàn bộ số DN (01-#4) | Siêu nhỏ + nhỏ 93,7%; vừa 3,7% (30.746 DN), trên gần 839.000 DN (31/12/2024) | Báo Pháp luật VN dẫn Sách trắng DN Việt Nam 2026 (Cục Thống kê), 10/10/2026; VCCI ("gần 98%"), 28/02/2025 | https://doanhnhan.baophapluat.vn/khoi-doanh-nghiep-vua-boc-lo-khoang-trong-quy-mo-chi-chiem-3-7-tong-so-luong-toan-nganh.html | XÁC NHẬN | Nên viết "khoảng 97% DN là DNNVV (số cuối 2024)". Mẫu số 839 nghìn là số năm 2024, khác số 859.048 của năm 2025. |
| 4 | Báo cáo của VCCI về hộ kinh doanh (01-#5, 02-#28) | Khoảng 6,1 triệu hộ cuối 2025; 81,5% hộ giảm doanh thu | VCCI (bản tiếng Anh), 04/05/2026; Tiền Phong, 21/05/2026 | https://en.vcci.com.vn/vcci-news/over-80-of-household-businesses-see-revenue-declines-legal-pressure-emerges-as-the-biggest-barrier-117182 | XÁC NHẬN | 6,1 triệu là **ước tính sơ bộ** của VCCI, không phải số thống kê chính thức (số chính thức là 5,3 triệu cơ sở cá thể). **Hai file đang dùng hai số khác nhau cho cùng ý "thủ tục thuế phức tạp":** file 01 ghi 93,4% (bản tiếng Anh), file 02 ghi 71,2% (Tiền Phong). Khi dùng, chọn một số và ghi rõ câu hỏi khảo sát. |
| 5 | Số hộ kinh doanh do ngành thuế quản lý (01-#6) | Khoảng 3,83 triệu hộ (đến 10/2025). Theo nhóm doanh thu: dưới 200 triệu 1,7 triệu hộ (44,4%); 200 triệu–3 tỷ 883.000 hộ (23%); trên 3 tỷ 39.000 hộ (1%) | VCCI đăng lại Thời báo Tài chính, 18/11/2025; VnBusiness dẫn Cục Thuế, 13/11/2025 | https://www.vcci.com.vn/en/news/giam-ganh-nang-hanh-chinh-cho-ho-kinh-doanh-chuyen-doi-khi-xoa-bo-thue-khoan ; https://vnbusiness.vn/thue-ngan-sach/883-000-ho-kinh-doanh-bi-tac-dong-boi-chinh-sach-thue-moi-1110785.html | XÁC NHẬN | Số 3,83 triệu đúng. Lưu ý: ba nhóm cộng lại chỉ khoảng 2,62 triệu hộ (68%), phần còn lại nguồn không giải thích. |
| 6 | Số hộ có doanh thu dưới ngưỡng miễn thuế 1 tỷ đồng (01-#7) | Hơn 2,5 triệu hộ, cá nhân kinh doanh (ước tính của Bộ Tài chính; lúc đề xuất là khoảng 2,56 triệu) | Báo Nhân Dân, 01/05/2026; nhiều báo đưa cùng số khi Bộ Tài chính đề xuất | https://nhandan.vn/giam-ganh-nang-thue-cho-ho-kinh-doanh-post959513.html | XÁC NHẬN | Số đúng. |
| 7 | **Suy luận của file 01 (mục 3): "tối đa khoảng 1,3 triệu hộ có doanh thu trên 1 tỷ đồng"** = 3,83 triệu − 2,5 triệu | 1,3 triệu hộ | Phép trừ của nhóm nghiên cứu, không có nguồn công bố | (không có) | **LOẠI** | **Sai về phương pháp, không dùng.** Hai số lấy từ hai cách đếm khác nhau. Theo chính số của Cục Thuế (dòng 5), cả nhóm 200 triệu–3 tỷ chỉ có 883.000 hộ, nhóm trên 3 tỷ có 39.000 hộ. Vậy số hộ trên 1 tỷ **tối đa khoảng 0,92 triệu**. Nếu lấy 2,62 triệu hộ có phân nhóm trừ 2,5 triệu hộ dưới 1 tỷ, con số thực tế **có thể chỉ khoảng 100 nghìn hộ**. Đây vẫn là suy luận, cần ghi là "giả định". Khi viết BRD, nên nói phân khúc "hộ trên 1 tỷ đồng" là nhóm nhỏ nhưng có nghĩa vụ tuân thủ cao, không nói "1,3 triệu hộ". |

### B. Thanh toán không dùng tiền mặt

| # | Nhận định | Con số | Nguồn | URL | Nhãn | Ghi chú (sửa lại số nếu sai) |
|---|---|---|---|---|---|---|
| 8 | Thanh toán không tiền mặt và thanh toán QR cả năm 2025 so với 2024, số liệu NHNN (01-#17, #18) | Tổng: +42,21% số lượng, +22,65% giá trị. QR: +50,94% số lượng, +124,06% giá trị | VnEconomy, 02/02/2026; Diễn đàn Doanh nghiệp, 02/02/2026 | https://vneconomy.vn/gia-tri-thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp.htm ; https://diendandoanhnghiep.vn/thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp-10170885.html | XÁC NHẬN | Số đúng. Không trộn với số 9 tháng 2025 (+61,63% số lượng, +150,67% giá trị). Tóm tắt của file 02 ghi "150,67% trong 9 tháng" là đúng, nhưng nếu nói "năm 2025" thì phải dùng 124,06%. |
| 9 | VietQR 10 tháng đầu 2025 (01-#19, 03-#27) | 3,6 tỷ giao dịch (+52%); 9,2 triệu tỷ đồng (+85%); gần 90 triệu tài khoản mobile banking quét VietQR | NAPAS (tiếng Việt), 19/11/2025; NAPAS (tiếng Anh), 21/11/2025 | https://napas.com.vn/cong-dong-ngan-hang-va-trung-gian-thanh-toan-cam-ket-dong-hanh-thuc-day-thanh-toan-noi-dia-va-xuyen-bien-gioi-182251119163215242.htm | XÁC NHẬN | Nguồn chính thức. Đây là số 10 tháng, chưa có số cả năm 2025. |
| 10 | Số máy POS và ATM cuối 3/2026 (01-#20) | 772.552 POS (+0,53%); 20.699 ATM (-3,01%); QR quý 1/2026 +16,43% số lượng, +52,4% giá trị | Diễn đàn Doanh nghiệp, 05/05/2026 | https://diendandoanhnghiep.vn/tang-pos-giam-atm-thi-truong-nang-cao-thanh-toan-khong-dung-tien-mat-10178308.html | MỘT PHẦN | Số khớp với trang, nhưng mới thấy 1 báo đưa. Nên ghi "theo NHNN, Diễn đàn Doanh nghiệp dẫn lại". |

### C. Thương mại điện tử và giao đồ ăn

| # | Nhận định | Con số | Nguồn | URL | Nhãn | Ghi chú (sửa lại số nếu sai) |
|---|---|---|---|---|---|---|
| 11 | Quy mô bán lẻ trực tuyến 2025 theo Báo cáo thị trường nội địa (Bộ Công Thương) (01-#23) | Khoảng 32 tỷ USD, khoảng 12% tổng mức bán lẻ; tổng bán lẻ khoảng 269 tỷ USD | Báo Đại biểu Nhân dân, 03/01/2026; Báo Chính phủ (tiếng Anh) và Báo Pháp luật VN đưa cùng số | https://daibieunhandan.vn/thuong-mai-dien-tu-tru-cot-tang-truong-cua-thi-truong-ban-le-10402507.html | XÁC NHẬN | Số đúng. Lưu ý: Cục TMĐT và Kinh tế số (cùng Bộ Công Thương) dùng số **khoảng 31 tỷ USD, 10–11%** vì đo theo phạm vi khác. Khi trích phải ghi rõ cơ quan nào. |
| 12 | e-Conomy SEA 2025 (Google, Temasek, Bain): TMĐT Việt Nam (01-#22) | 25 tỷ USD (+17%); kinh tế số 39 tỷ USD | VIR, 26/11/2025; VnEconomy (tiếng Anh) | https://vir.com.vn/vietnams-digital-economy-to-touch-39-billion-in-2025-141430.html | XÁC NHẬN | Số đúng. Đây là ước tính GMV, khác cách đo với dòng 11. Không so trực tiếp 25 tỷ với 32 tỷ. |
| 13 | Metric: doanh thu và thị phần 4 sàn lớn năm 2025 (01-#25) | 429,66 nghìn tỷ đồng (+34,75%); Shopee 56,04%; TikTok Shop 41,31%; 601.800 shop (-7,43%) | VnEconomy (tiếng Anh), 31/01/2026; Báo Đại biểu Nhân dân, 17/01/2026 | https://en.vneconomy.vn/2025-revenue-for-top-4-e-commerce-giants-estimated-at-165-bln.htm ; https://daibieunhandan.vn/toan-canh-thuong-mai-dien-tu-2025-cuoc-dua-song-ma-va-su-thanh-loc-khac-nghiet-10404029.html | XÁC NHẬN | Số đúng. Metric là dữ liệu thu thập và ước tính từ bên ngoài, không phải số do sàn công bố. Một nguồn gọi 601.800 là "shop có doanh thu", nguồn kia gọi là "shop đang hoạt động", nên ghi chung là "khoảng 600 nghìn shop (Metric)". |
| 14 | Thị trường giao đồ ăn 2025 (Momentum Works) (01-#28, 02-#25) | GMV 2,1 tỷ USD (+19%); ShopeeFood 48%, GrabFood 48%, beFood 4% | VnExpress International, 29/01/2026; The Investor, 29/01/2026 | https://e.vnexpress.net/news/business/data-speaks/vietnamese-spend-2-1b-on-food-delivery-in-2025-5011109.html | XÁC NHẬN | Số đúng. Momentum Works chỉ tính đơn hoàn tất qua app. |

### D. COD và hoàn hàng

| # | Nhận định | Con số | Nguồn | URL | Nhãn | Ghi chú (sửa lại số nếu sai) |
|---|---|---|---|---|---|---|
| 15 | COD chiếm hơn 80% và tỷ lệ trả hàng 15–20% (01-#26, 02-#13) | COD >80%; trả hàng 15–20% | Cổng TTĐT Bộ Công Thương, 15/03/2024, dẫn Allied Market Research **năm 2022** | https://moit.gov.vn/tin-tuc/chuyen-doi-so/dam-bao-giao-dich-trong-thuong-mai-dien-tu-huong-den-phat-trien-thuong-mai-dien-tu-ben-vung.html | MỘT PHẦN | Trang có đúng hai số này, nhưng **số liệu năm 2022**, chỉ có một gốc dữ liệu (các báo khác chỉ chép lại). Không dùng làm số hiện tại. Nếu cần, ghi: "hơn 80% (số 2022, Allied Market Research qua Bộ Công Thương)". Tỷ lệ trả hàng 15–20% cũng là số 2022. |
| 16 | COD khoảng 67% giao dịch mua online (01-#27, 02-#14) | 67% theo số lượng; ví điện tử 18% | PCMI, đăng 24/10/2024, cập nhật 11/2024; Tạp chí Kinh tế – Tài chính (17/12/2025) chép lại số PCMI | https://paymentscmi.com/insights/vietnam-ecommerce-market-data/ | MỘT PHẦN | Trang PCMI **không ghi năm của số liệu**, chỉ ghi "by share of volume". Tạp chí Kinh tế – Tài chính chỉ chép lại nên không tính là nguồn độc lập. Nên ghi "khoảng 2/3 số đơn (PCMI, công bố 2024)". |
| 17 | COD chỉ 16% năm 2025 theo Antom (02-mục 4) | 16% | Antom (Ant International) | https://www.antom.com/markets/vietnam | **LOẠI** | URL chuyển hướng tới địa chỉ lỗi (0.0.0.0), không mở được. Con số 16% vênh rất xa các nguồn khác. Không dùng. Kết luận chung về COD: các nguồn vênh từ khoảng 1/3 đến 2/3 tùy cách đo, chỉ nên nói "COD vẫn là phương thức phổ biến và đang giảm dần". **Số COD của đội nên lấy từ dataset (quan sát) và ghi tách riêng.** |

### E. Phí sàn và phí app

| # | Nhận định | Con số | Nguồn | URL | Nhãn | Ghi chú (sửa lại số nếu sai) |
|---|---|---|---|---|---|---|
| 18 | Báo cáo SHS: người bán chỉ giữ khoảng 68% giá trị đơn (02-#7) | Phí sàn khoảng 8% (2022), 13% (2023), 18% (2024), **dự báo** 33,8% (2026); khoảng 32% doanh thu bị trừ | VCCI đăng lại Tạp chí Đầu tư Tài chính, 28/05/2026 | https://vcci.com.vn/tin-tuc/shopee-tiktok-shop-tang-manh-phi-san-nhieu-shop-cang-ban-cang-lo | MỘT PHẦN | Trang có đúng các số này. Nhưng: (a) mốc 2026 là **dự báo**; (b) chưa mở được bản gốc báo cáo SHS (file PDF 23 MB, tải bị quá thời gian); (c) các nguồn khác ước tổng phí 25–30%. Nên ghi "khoảng 25–32% doanh thu đơn hàng, tùy nguồn". |
| 19 | Shopee tăng phí xử lý giao dịch tháng 5/2026; tổng phí của một shop (02-#5) | Phí xử lý giao dịch từ 4,91% lên 6%; tổng phí từ 24,5% lên hơn 30,5%; biên lợi nhuận ròng 7–10% | VCCI, 23/05/2026 | https://vcci.com.vn/tin-tuc/san-thuong-mai-dien-tu-dua-tang-phi-day-nguoi-ban-hang-vao-the-kho | MỘT PHẦN | Mức 4,91% lên 6% có trong bài. Còn "tổng phí 30,5%" và "biên lợi nhuận 7–10%" là **lời kể của chủ shop**, không phải thống kê. Chỉ dùng làm ví dụ minh họa. |
| 20 | TikTok Shop tăng hoa hồng từ 18/7/2025 (02-#1) | Hoa hồng từ 3–4% lên 10–12%; phí giao dịch 5%/đơn; tổng khấu trừ tới 17% | Tuổi Trẻ, 06/08/2025; các nguồn khác (Sapo, báo chí) xác nhận mốc 18/7/2025 và mức hoa hồng 10% cho ngành thời trang | https://tuoitre.vn/tiktok-shop-tang-phi-300-san-thanh-loc-nhieu-nguoi-ban-hang-lao-dao-20250805230653437.htm | XÁC NHẬN | Chỉ áp dụng cho **gian hàng thường**. Gian hàng Mall có mức khác. Sau đó TikTok Shop còn tăng phí giao dịch từ 5% lên 6% (từ 9/5/2026, 02-#4). |
| 21 | Chiết khấu của app giao đồ ăn (02-#25) | 20–30% mỗi đơn; cộng thêm 10–20% phí hiển thị, marketing, voucher | VCCI, 14/04/2026; báo chí và Sapo ghi GrabFood 20–30%, VnReview ghi trung bình 25–27,5% | https://vcci.com.vn/en/news/quan-fb-dut-ao-roi-food-app | XÁC NHẬN | Mức 20–30% có nhiều nguồn. Phần "10–20% phí ẩn" mới có 1 nguồn (VCCI). Chưa có số riêng của ShopeeFood. |

### F. Thuế, hóa đơn, tài khoản và dữ liệu cá nhân

| # | Nhận định | Con số | Nguồn | URL | Nhãn | Ghi chú (sửa lại số nếu sai) |
|---|---|---|---|---|---|---|
| 22 | NĐ 117/2025/NĐ-CP: sàn có chức năng thanh toán khấu trừ và nộp thuế thay hộ, cá nhân bán hàng (01-#15, 02-#11) | Ban hành 9/6/2025, hiệu lực 1/7/2025. Hàng hóa: GTGT 1% + TNCN 0,5%. Dịch vụ: 5% + 2%. Dịch vụ gắn hàng hóa: 3% + 1,5% | VCCI, 13/06/2025; EY Việt Nam, 19/06/2025 | https://www.vcci.com.vn/tin-tuc/san-giao-dich-thuong-mai-dien-tu-nop-thue-thay-cho-ho-kinh-doanh-tu-ngay-1-7 ; https://www.ey.com/vi_vn/technical/tax/tax-and-law-updates/tin-nhanh-tu-van-thue-nhan-su-thang-6-nam-2025-nghi-dinh-117-ve-quan-ly-thue-doi-voi-hoat-dong-kinh-doanh-tren-nen-tang-thuong-mai-dien-tu-nen-tang-so | XÁC NHẬN | Đúng tại mốc 2025. **Cần kiểm tra thêm:** một nguồn (11/2026) cho biết quy định này đã được điều chỉnh bởi NĐ 68/2026 (sửa bởi NĐ 141/2026) và TT 89/2026/TT-BTC, nhất là với hộ dưới ngưỡng 1 tỷ. Chưa đọc được văn bản sửa đổi. Trong BRD nên viết "theo NĐ 117/2025 và các văn bản sửa đổi". |
| 23 | Bỏ thuế khoán từ 01/01/2026 (01-#10) | Mốc 01/01/2026; Nghị quyết 198/2025/QH15 (Quốc hội thông qua 17/5/2025) | VCCI đăng lại Thời báo Tài chính, 19/05/2025; LuatVietnam, 21/05/2025 | https://www.vcci.com.vn/tin-tuc/bo-thue-khoan-voi-ho-kinh-doanh-tu-1-1-2026 ; https://luatvietnam.vn/thue-phi-le-phi/10-chinh-sach-moi-ve-thue-phi-theo-nghi-quyet-198-2025-qh15-565-102213-article.html | XÁC NHẬN | Số hiệu 198/2025/QH15 đã xác nhận qua LuatVietnam. |
| 24 | NĐ 141/2026/NĐ-CP (29/4/2026) sửa NĐ 68/2026: nâng ngưỡng miễn GTGT và TNCN từ 500 triệu lên 1 tỷ đồng/năm; hộ trên 1 tỷ phải dùng HĐĐT có mã hoặc HĐĐT từ máy tính tiền (01-#12) | Ngưỡng 1 tỷ đồng/năm, áp dụng từ 01/01/2026 | Báo Nhân Dân, 29/04/2026; Tạp chí Công Thương, 01/05/2026 | https://nhandan.vn/ho-kinh-doanh-co-doanh-thu-hon-1-ty-dong-phai-dung-hoa-don-dien-tu-post959209.html ; https://tapchicongthuong.vn/chinh-thuc--nang-nguong-chiu-thue-voi-ho-kinh-doanh-len-1-ty-dong-nam--ap-dung-tu-1-1-2026-514336.htm | XÁC NHẬN | Số hiệu, ngày ban hành và ngưỡng đều đúng. |
| 25 | NĐ 70/2025/NĐ-CP (sửa NĐ 123/2020) là căn cứ bắt buộc hộ từ 1 tỷ đồng dùng HĐĐT khởi tạo từ máy tính tiền (01-#11) | Hiệu lực 01/06/2025; ngưỡng 1 tỷ đồng/năm | VOV, 23/03/2025; VCCI, 25/04/2025 | https://vov.vn/kinh-te/sua-doi-bo-sung-mot-so-dieu-cua-nghi-dinh-so-1232020nd-cp-ve-hoa-don-chung-tu-post1163274.vov | MỘT PHẦN | Đúng tại thời điểm 2025, nhưng **đã hết hiệu lực**. Từ 01/7/2026, **NĐ 254/2026/NĐ-CP** (ban hành 30/6/2026, kèm TT 91/2026/TT-BTC) thay thế NĐ 123/2020 và NĐ 70/2025 về hóa đơn, chứng từ điện tử (EY Việt Nam, 16/7/2026: https://www.ey.com/vi_vn/technical/tax/tax-and-law-updates/nghi-dinh-254-2026-nd-cp-ve-hoa-don-dien-tu-va-chung-tu-dien-tu ). **Sửa trong BRD: trích NĐ 254/2026 và NĐ 141/2026, không trích NĐ 70/2025.** |
| 26 | TT 25/2025/TT-NHNN: tài khoản của hộ kinh doanh phải mang đúng tên hộ đã đăng ký (01-#14) | Hiệu lực 01/03/2026 | Cổng TTĐT tỉnh Hà Tĩnh, 03/02/2026; Znews, LSVN, Sapo đưa cùng nội dung; một nguồn ghi thông tư ban hành 31/8/2025 | https://hatinh.gov.vn/vi/bai-viet/ho-kinh-doanh-phai-dung-tai-khoan-ngan-hang-dung-ten-dang-ky-tu-13 | XÁC NHẬN | Đúng. Trang của Cổng PBGDPL Cần Thơ (nguồn phụ trong file 01) nay báo lỗi 404, nên dùng trang Hà Tĩnh. |
| 27 | TT 18/2026/TT-BTC: hộ kinh doanh thông báo số tài khoản ngân hàng, ví điện tử dùng cho kinh doanh với cơ quan thuế (01-#13) | Mẫu 01/BK-STK; hạn 20/4/2026 cho hộ có doanh thu từ 500 triệu trở xuống | LuatVietnam, 16/04/2026; các nguồn khác ghi TT ban hành 05/3/2026 | https://luatvietnam.vn/tin-van-ban-moi/truoc-20-4-2026-ho-kinh-doanh-phai-thong-bao-tai-khoan-ngan-hang-vi-dien-tu-cho-co-quan-thue-186-107554-article.html | XÁC NHẬN | Bổ sung: TT 18/2026 đã được sửa bởi **TT 50/2026/TT-BTC (13/5/2026)**, mẫu 01/BK-STK vẫn áp dụng. Hạn 20/4/2026 đã qua, nay chủ yếu là nghĩa vụ báo lại khi đổi tài khoản. |
| 28 | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15: hiệu lực 01/01/2026, phạt tối đa 5% doanh thu năm trước (01-#29) | 5% doanh thu năm trước liền kề | VCCI, 15/01/2026; VnEconomy, 26/06/2025 | https://www.vcci.com.vn/tin-tuc/luat-bao-ve-du-lieu-ca-nhan-luu-y-ve-hanh-lang-phap-ly-moi-cho-doanh-nghiep ; https://vneconomy.vn/luat-bao-ve-du-lieu-ca-nhan-hanh-vi-mua-ban-du-lieu-ca-nhan-co-the-phat-den-10-lan-khoan-thu-co-duoc-tu-hanh-vi-vi-pham.htm | MỘT PHẦN | Số hiệu luật và ngày hiệu lực đúng. Nhưng file 01 viết như thể 5% là mức phạt chung, **cách hiểu này sai**. Mức đúng: **5% doanh thu** chỉ áp dụng cho vi phạm **chuyển dữ liệu ra nước ngoài**; mua bán dữ liệu bị phạt tới **10 lần khoản thu trái phép**; các vi phạm khác phạt tối đa **3 tỷ đồng**. Phần miễn trừ cho hộ KD/DN siêu nhỏ và ân hạn 5 năm (Điều 41 NĐ 356/2025) mới có 1 nguồn (VCCI). |
| 29 | NĐ 330/2026/NĐ-CP xử phạt vi phạm về an ninh mạng và bảo vệ dữ liệu cá nhân (01-#30) | Ban hành 19/8/2026; phạt đến 70 triệu đồng với vi phạm về dữ liệu vị trí và sinh trắc học | Cổng TTĐT Bộ Tư pháp; EY Việt Nam (hiệu lực từ ngày ký 19/8/2026) | https://moj.gov.vn/portal/tin-tuc/infographic/phat-en-70-trieu-ong-oi-voi-cac-hanh-vi-vi-pham-quy-inh-ve-bao-ve-du-lieu-vi-tri-ca-nhan-va-du-lieu-sinh-trac-hoc-tl2xdh718f.html | XÁC NHẬN | Ngày hiệu lực 19/8/2026 nay đã có nguồn thứ hai (EY). Thông tin về "NĐ 363/2026" vẫn chưa xác minh, không dùng. |
| 30 | TT 15/2024/TT-NHNN: thời hạn tra soát và khiếu nại giao dịch thanh toán (01-#31) | Khách hàng có ít nhất 60 ngày để yêu cầu tra soát; bên nhận trả lời trong 4 ngày làm việc; khiếu nại xử lý không quá 30 ngày | LuatVietnam, 17/10/2024; Thời báo Tài chính cũng ghi mức 60 ngày | https://luatvietnam.vn/linh-vuc-khac/quy-trinh-xu-ly-sai-sot-trong-giao-dich-chuyen-tien-theo-quy-dinh-moi-nhat-883-99502-article.html | MỘT PHẦN | Các số đúng với bản gốc năm 2024. Nhưng TT 15/2024 **đã bị sửa hai lần**: TT 30/2025/TT-NHNN (hiệu lực 18/11/2025) và TT 21/2026/TT-NHNN (19/5/2026, sửa Điều 15). Chưa đọc được toàn văn để chắc rằng mốc 60 ngày không đổi. Trong BRD ghi "theo TT 15/2024/TT-NHNN (đã sửa đổi), cần đối chiếu văn bản hợp nhất". |

### G. VPBank và đối thủ

| # | Nhận định | Con số | Nguồn | URL | Nhãn | Ghi chú (sửa lại số nếu sai) |
|---|---|---|---|---|---|---|
| 31 | Biểu phí chấp nhận thanh toán VPBank, hiệu lực 01/8/2026 (03-#1 đến #4) | Thẻ ghi nợ nội địa 0,7%. Thẻ quốc tế: phát hành trong nước 1,2–2,2%, ngoài nước 3,5–3,8%. Thuê POS 3G 160.000đ, SmartPOS 200.000đ/tháng, miễn nếu doanh số qua máy từ 60 triệu/tháng. SoftPOS 50.000đ/tháng, miễn nếu từ 100 triệu/tháng. VietQR Pay 0,3%; VietQR Global 0,6%. Thanh toán trực tuyến thẻ nội địa 0,7% + 1.500đ/giao dịch (cổng nội địa) | VPBank: PDF biểu phí (đã đọc trực tiếp) và thông báo ngày 24/07/2026 | https://www.vpbank.com.vn/-/media/tin-tuc/2026/BIEU-PHI-CAC-DICH-VU-THANH-TOAN-CHAP-NHAN-THE.pdf ; https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/vpbank-thong-bao-cap-nhat-bieu-phi-dich-vu-chap-nhan-thanh-toan | XÁC NHẬN | Nguồn chính thức, mọi số khớp. Tất cả **chưa gồm VAT**. Biểu phí không nêu thời gian tiền về tài khoản (T+0 hay T+1). |
| 32 | Ưu đãi MerchantQR: 0% cho giao dịch nội địa, 0,3% cho khách quốc tế (02-#23, 03-#3) | 0% / 0,3% **đến hết 26/11/2026** | Báo Đầu tư, 03/09/2026; Thương hiệu & Công luận, 04/09/2026 | https://baodautu.vn/mot-ma-qr-da-dang-dau-vao-vpbank-sme-mo-co-hoi-don-khach-quoc-te-cho-doanh-nghiep-viet-d693148.html | MỘT PHẦN | Số đúng nhưng **ưu đãi đã hết hạn** (hôm nay là 11/12/2026) và chưa thấy thông báo gia hạn. Khi tính phí trong demo nên dùng mức niêm yết **0,3% (VietQR Pay) và 0,6% (VietQR Global)**, chỉ ghi ưu đãi như thông tin lịch sử. |
| 33 | VPBank phục vụ khoảng 200.000 khách hàng SME cuối 2025 (03-#8) | Khoảng 200.000 DN; số khách hàng +30%; dư nợ SME +38% | VPBank, Báo cáo thường niên 2025 (đã đọc trực tiếp); Tạp chí Tòa án nhân dân, 16/04/2026 ("gần 200.000") | https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf ; https://tapchitoaan.vn/sau-sac-hoa-chien-luoc-phan-khuc-vpbank-mo-ra-du-dia-tin-dung-moi-nhu-the-nao15379.html | XÁC NHẬN | BCTN ghi nguyên văn "tăng trưởng 30% về số lượng khách hàng, nâng tổng quy mô phục vụ lên khoảng 200.000 doanh nghiệp". |
| 34 | VPBank NEOBiz (03-#9) | Hơn 100.000 DN dùng; doanh số giao dịch gần 1 triệu tỷ đồng (2025); 10,8 triệu giao dịch (2025) | CafeF, 15/11/2025; VPBank BCTN 2025 (số 10,8 triệu giao dịch) | https://cafef.vn/tri-an-khach-hang-doanh-nghiep-voi-vpbank-neobiz-partner-gathering-2025-18825111514104648.chn | XÁC NHẬN | Mỗi phần số có 1 nguồn, nhưng một nguồn là BCTN chính thức. Số 82.221 khách hàng (cuối 2024) chưa mở lại. |
| 35 | Shop Thịnh Vượng (03-#10) | Gần 300 nghìn khách hàng (7/2026) | VnExpress, 03/07/2026 (VPBank tự công bố) | https://vnexpress.net/vpbank-nang-cap-nen-tang-so-shop-thinh-vuong-5093151.html | MỘT PHẦN | Có 1 nguồn, là số tự công bố. Một bài 1/2026 ghi "gần 70.000 khách hàng lũy kế", có thể khác cách đếm. Nên ghi "gần 300 nghìn người dùng (VPBank công bố 7/2026)". |
| 36 | Chỉ số tài chính VPBank 2Q26 (03-#11, #12) | CASA 103 nghìn tỷ đồng (+6,5% từ đầu năm); tỷ lệ CASA 14%; dư nợ hộ kinh doanh +17,4% từ đầu năm | VPBank, Performance Pack 2Q26 (đã đọc trực tiếp) | https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/tai-lieu-danh-cho-nha-dau-tu/bao-cao-ket-qua-hoat-dong/2026/Performance-Pack-2Q26.pdf | XÁC NHẬN | Nguồn chính thức. Có câu "driving sustainable CASA growth through ecosystem synergies and enhancement of payment solutions", hữu ích cho phần lợi ích ngân hàng. |
| 37 | Techcombank phục vụ hơn 2,5 triệu hộ kinh doanh trên khoảng 6,5 triệu hộ cả nước (03-#15) | >2,5 triệu / ~6,5 triệu | Dân trí, 28/08/2026 (Techcombank tự nói) | https://dantri.com.vn/kinh-doanh/techcombank-bien-moi-giao-dich-thanh-nguon-luc-tang-truong-cho-ho-kinh-doanh-20260828200652205.htm | MỘT PHẦN | Bài có câu này, nhưng là số tự công bố, chỉ 1 nguồn. **Báo cáo thường niên 2025 của Techcombank ghi "hơn 2,3 triệu hộ kinh doanh"** (https://techcombank.com/nha-dau-tu/bao-cao-thuong-nien/2025/khoi-ngan-hang-ban-le). Mẫu số "6,5 triệu hộ" không khớp số chính thức (5,3 triệu cơ sở cá thể hoặc 6,1 triệu theo VCCI). Nên viết: "hơn 2,3 triệu hộ (BCTN 2025), Techcombank tự công bố hơn 2,5 triệu vào 8/2026". |
| 38 | KiotViet có hơn 300.000 nhà kinh doanh (03-#18) | >300.000 merchant, hơn 20 ngành | NAPAS (tiếng Anh), 05/08/2026; KiotViet (trang riêng) | https://en.napas.com.vn/napas-and-kiotviet-partner-to-expand-the-vietqr-payment-ecosystem-184260820095404275.htm | XÁC NHẬN | Hai nguồn khớp, nhưng gốc vẫn là số KiotViet tự công bố, NAPAS dẫn lại. |
| 39 | Sapo có hơn 230.000 nhà bán hàng (03-#19) | >230.000 | Trang giới thiệu của Sapo (không ghi ngày, ©2026) | https://www.sapo.vn/sapo-la-gi.html | MỘT PHẦN | Số tự quảng cáo, 1 nguồn, không có ngày. Ghi "Sapo tự công bố". |
| 40 | Chi phí thuê kế toán của hộ kinh doanh; tỷ lệ hộ không giữ sổ sách (02-#30) | Thuê kế toán phổ biến 3–5 triệu đồng/tháng (khảo sát VCCI **2022**); hơn 70% hộ khoán không duy trì sổ sách đầy đủ (Tổng cục Thuế **2023**) | Tạp chí Nghiên cứu Tài chính Kế toán (Học viện Tài chính), số 301, kỳ 1 tháng 12/2025 (đã đọc PDF) | https://tapchitckt.hvtc.edu.vn/DesktopModules/SubPortal/TapChiNCTCKT/Service/TraVeFilePDF.aspx?ID=1950 | MỘT PHẦN | Hai câu có trong bài, nhưng đây là **trích dẫn lại số cũ** (2022, 2023). Giá dịch vụ kế toán năm 2026 trên trang của các công ty dịch vụ dao động khoảng 0,5–5 triệu đồng/tháng, đều là quảng cáo, chưa kiểm chứng. Trong BRD nên ghi là "giả định chi phí" và nêu khoảng. |

---

## Những chỗ cần sửa trong file 01/02/03 trước khi đưa vào BRD

1. **Bỏ con số "tối đa ~1,3 triệu hộ trên 1 tỷ đồng" (dòng 7).** Thay bằng: "Nhóm hộ có doanh thu trên 1 tỷ đồng là nhóm nhỏ. Cục Thuế ghi nhận 883.000 hộ ở mức 200 triệu–3 tỷ và 39.000 hộ trên 3 tỷ (10/2025). Ước tính số hộ trên 1 tỷ: dưới 0,9 triệu, có thể chỉ khoảng 100 nghìn (giả định của nhóm)."
2. **Luật BVDLCN (dòng 28):** sửa "phạt tới 5% doanh thu" thành "phạt tới 5% doanh thu với vi phạm chuyển dữ liệu ra nước ngoài; tối đa 3 tỷ đồng với vi phạm khác; mua bán dữ liệu phạt tới 10 lần khoản thu".
3. **Hóa đơn điện tử (dòng 25):** thay căn cứ NĐ 70/2025 bằng **NĐ 254/2026/NĐ-CP** (hiệu lực 01/7/2026) và NĐ 141/2026.
4. **MerchantQR (dòng 32):** ưu đãi 0% đã hết hạn 26/11/2026. Dùng phí niêm yết 0,3% / 0,6% (chưa VAT).
5. **Techcombank (dòng 37):** dùng 2,3 triệu (BCTN 2025), hoặc ghi rõ "Techcombank tự công bố hơn 2,5 triệu (8/2026)". Không dùng mẫu số 6,5 triệu hộ.
6. **COD (dòng 15–17):** không dùng một con số duy nhất cho toàn thị trường. Dùng tỷ lệ COD **quan sát được trong dataset** và ghi rõ đó là "quan sát dataset", tách khỏi "số liệu thị trường".
7. **Tỷ lệ hộ lo thủ tục thuế (dòng 4):** chọn một trong hai số (93,4% hoặc 71,2%) và ghi đúng câu hỏi khảo sát, không dùng lẫn.
8. **Phí sàn (dòng 18–19):** ghi là khoảng 25–32% tùy nguồn. Mốc 33,8% năm 2026 là dự báo. Mức 30,5% là lời kể của chủ shop.
9. **Tra soát 60 ngày (dòng 30):** ghi "TT 15/2024/TT-NHNN (đã sửa đổi bởi TT 30/2025 và TT 21/2026)" và đối chiếu văn bản hợp nhất trước khi chốt.
10. **NĐ 117/2025 (dòng 22):** thêm cụm "và các văn bản sửa đổi năm 2026", vì có thể đã điều chỉnh cho hộ dưới ngưỡng 1 tỷ.

## Phát hiện mới trong lúc kiểm chứng (chưa có trong file 01/02/03)

- **NĐ 254/2026/NĐ-CP** (ban hành 30/6/2026, hiệu lực 01/7/2026) và **TT 91/2026/TT-BTC**: khung mới về hóa đơn, chứng từ điện tử, thay NĐ 123/2020 và NĐ 70/2025. Nguồn: EY Việt Nam 16/7/2026; LuatVietnam, Crowe, MISA đưa cùng nội dung.
- **TT 50/2026/TT-BTC** (13/5/2026) sửa TT 18/2026 về thông báo tài khoản. Mới thấy qua kết quả tìm kiếm, chưa mở văn bản.
- **TT 89/2026/TT-BTC** được một nguồn nhắc là có điều chỉnh việc khấu trừ thuế trên sàn. Chưa xác minh.
- **Luật Quản lý thuế số 108/2025/QH15** là luật gốc mà NĐ 254/2026 hướng dẫn. Mới thấy qua kết quả tìm kiếm.

## Chưa kiểm chứng được (không đưa vào BRD như số chắc chắn)

- Bản gốc báo cáo TMĐT của SHS (PDF 23 MB, tải bị quá thời gian).
- Trang thị trường Việt Nam của Antom (URL chuyển hướng lỗi).
- Con số "96,23% hộ dưới 1 tỷ đồng" xuất hiện trong một trích đoạn tìm kiếm, không tìm thấy nguồn gốc. Không dùng.

## Gợi ý cách trình bày trong BRD (theo tiêu chí chấm Business Analysis)

- **Tách 3 lớp thông tin:**
  - (1) **Số liệu thị trường có ngày**: chỉ lấy các dòng XÁC NHẬN, ghi kèm "nguồn, ngày".
  - (2) **Quan sát từ dataset**: ví dụ tỷ lệ COD, số đơn chênh lệch của MCH-018 và MCH-011.
  - (3) **Giả định của nhóm**: ví dụ số hộ trên 1 tỷ, chi phí kế toán, giờ đối soát mỗi tuần.
- **Số "vàng" an toàn để dẫn chứng phân khúc và kênh:**
  - VPBank có khoảng 200.000 khách hàng SME, tăng 30% (#33).
  - CASA của VPBank chỉ 14%, và VPBank muốn tăng CASA nhờ giải pháp thanh toán (#36).
  - Biểu phí acquiring 01/8/2026 (#31).
  - Thuế khoán bỏ từ 01/01/2026 (#23); ngưỡng 1 tỷ theo NĐ 141/2026 (#24); tài khoản đúng tên hộ từ 01/3/2026 (#26); sàn khấu trừ thuế theo NĐ 117/2025 (#22).
  - Shopee 56% và TikTok Shop 41% (#13); thanh toán QR tăng 50,94% về số lượng năm 2025 (#8).
- **Liên hệ với các demo bắt buộc:** MCH-018 và MCH-011 là **công ty** (không phải hộ kinh doanh), bán online và COD. Vì vậy các số về DN nhỏ (#2, #3, #33) và về sàn/COD (#13, #15–#21) sát với demo hơn các số về hộ kinh doanh. Các số về hộ kinh doanh (#4–#7, #23–#27) nên dùng cho phần "mở rộng giai đoạn 2".
