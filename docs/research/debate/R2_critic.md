# Vòng tranh luận 2 (vòng cuối) – PHẢN BIỆN: kiểm tra bản C\*\* của bên đề xuất

> **Hồ sơ lịch sử, đã thay thế một phần sau feedback 12/12/2026.** Tiêu chí khớp demo/phủ merchant và các kết luận loại F&B dựa trên dataset không dùng để chọn thị trường. Quyết định hiện hành và giới hạn bằng chứng ở [07_phuong_phap_chon_phan_khuc.md](../07_phuong_phap_chon_phan_khuc.md), [khách hàng mục tiêu](../../KHACH_HANG_MUC_TIEU.md) và [ROI hiện hành](../06_mo_hinh_roi.md). Giữ nội dung tranh luận bên dưới để tra cứu lịch sử.

- Dự án: Hack4Biz 2026, Vòng 2, Chủ đề 2 "AI Merchant Revenue Assurance Agent" (VPBank)
- Ngày viết: 12/12/2026. Hạn nộp: 23:59 ngày 23/12/2026.
- Vai trò: bên phản biện, vòng 2 (vòng cuối). Phạm vi hẹp: (a) chấm từng việc V1–V6 và 10 ràng buộc R1–R10 trong R1_judge.md là ĐẠT hay CHƯA ĐẠT, có trích mục làm bằng chứng; (b) chỉ nêu vấn đề **mới và nghiêm trọng**, tối đa 5, mỗi vấn đề có câu sửa cụ thể. **Không tranh luận lại** các điểm trọng tài đã chốt (phân khúc C\*\*, 5 tiêu chí và trọng số, điểm số, việc đóng D sửa, tình huống 4).
- Đã đọc: đề bài, các file 00–04, R1_judge.md, R2_proposer.md.
- Đã tự kiểm lại: 12 file CSV và tài liệu docs/vpbank-merchant-services-snapshot.md trong gói dữ liệu; mở lại 5 nguồn web (mục 3.3), trong đó đọc trực tiếp 3 trang PDF biểu phí VPBank.
- Ký hiệu: [DỮ LIỆU] là số đếm trên bộ dữ liệu giả, chỉ dùng để kiểm tra, **không phải bằng chứng thị trường**. "Mục x.y" là mục trong R2_proposer.md.
- Tài liệu này không chứa tên hay số điện thoại người mua.

---

## 0. Kết luận nhanh (đọc phần này là đủ)

1. **V1–V6: cả 6 việc ĐẠT** theo đúng phép kiểm tra trọng tài đặt ra (mục 1).
2. **Ràng buộc: 9/10 ĐẠT. R4 (phí VPBank) CHƯA ĐẠT.** Phí lấy đúng nguồn có ngày, nhưng chép thiếu biểu phí, nên 2 màn hình bắt buộc sẽ cho thấy VPBank rẻ hơn thực tế (vấn đề N1).
3. **Số liệu kiểm lại đều đúng:** mọi phép tính TAM/SAM/ROI; mọi số tiền và ngày của 8 đơn trong phụ lục khớp CSV; phép chia 23 thuộc / 17 không thuộc đúng; không lọt số dữ liệu giả vào mục thị trường; không có dữ liệu cá nhân.
4. **5 vấn đề mới:** N1 nghiêm trọng (thiếu phí cổng quốc tế của EcomPay, áp sai điều kiện miễn phí thuê POS); N2 và N3 mức vừa (hàm ý pháp lý nói quá văn bản; định nghĩa phân khúc còn kẽ hở với người bán chỉ dùng cổng thanh toán); N4 và N5 mức nhẹ đến vừa (ngôn ngữ "trọng tài" trong bảng điểm và một câu so sánh điểm sai; 4 chỗ nhãn nguồn chưa đúng).
5. **Công sửa:** khoảng 1,5 giờ, chỉ thay câu chữ và số phí, **không đổi phân khúc, không đổi tình huống demo**.
6. **Điểm:** sửa N1 thì phản biện không thấy lý do hạ điểm: **4,20**. Không sửa N1 thì theo chính bảng độ nhạy của trọng tài, điểm Giá trị VPBank có nguy cơ về 3, tổng còn **4,00**. N2–N5 không đổi điểm phân khúc nhưng ảnh hưởng điểm Phân tích nghiệp vụ (30%) và Tài liệu (20%).

---

## 1. Kiểm tra 6 việc bắt buộc (V1–V6)

| Việc | Phép kiểm tra của trọng tài | Kết quả | Bằng chứng trong R2 (và phần phản biện tự kiểm) |
|---|---|---|---|
| **V1** Định nghĩa phân khúc | (a) MCH-018, MCH-011 và cửa hàng tình huống 4 thuộc; có cửa hàng không thuộc | **ĐẠT** | Mục 9.1: "23 thuộc (19 công ty, 4 hộ) và 17 không thuộc"; MCH-018, MCH-011, MCH-030 thuộc. Phản biện chạy lại trên merchants.csv, sales_orders.csv, cod_shipments.csv: đúng 23/17, đúng từng mã [DỮ LIỆU] |
| | (b) Ít nhất 4 nhóm "không thuộc" có tên | **ĐẠT** | Mục 1.2 có 6 nhóm |
| | (c) Bỏ dấu hiệu "tiền về từ ít nhất 3 bên trung gian" | **ĐẠT** | Tìm "3 bên trung gian", "ít nhất 3 bên": 0 kết quả. Dấu hiệu mới ở 1.1: "sao kê có tiền về từ ít nhất 1 hãng COD hoặc 1 sàn, trả theo đợt" |
| | Phần còn lại của V1 | **ĐẠT** | Ngưỡng 1 tỷ chỉ còn là "Nhóm ưu tiên (không dùng để loại ai)" (1.1); trọng tâm gọi theo loại chênh lệch (1.3). Lưu ý: còn kẽ hở với người bán chỉ dùng cổng thanh toán, xem **N3** |
| **V2** Quy mô thị trường | (a) 0 kết quả cho "1,33 triệu", "1,3 triệu hộ", "137 nghìn tỷ", "SOM", "Antom" | **ĐẠT** | Phản biện tìm trên toàn file: 0 kết quả cho cả 5 cụm |
| | (b) Mỗi số ở mục thị trường có nguồn, ngày xuất bản, nhãn 04 | **ĐẠT, trừ 1 số** | Bảng 2.1–2.5 đủ 3 cột. Ngoại lệ: mốc phí giao dịch TikTok Shop "lên 6% (từ 09/05/2026)" ghi nguồn một bài báo năm 2025, xem **N5a** |
| | (c) Số chính đầu mục là số XÁC NHẬN | **ĐẠT** | Mục 3.1: 859.048 DN; 3,83 triệu hộ; 429,66 nghìn tỷ đồng; 200.000 khách SME của VPBank, đều [04 – XÁC NHẬN] |
| | Phần còn lại của V2 | **ĐẠT** | TAM/SAM có 3 mức, giả định đặt cạnh, mỗi giả định có cách kiểm chứng (3.2, 8.1); 20/50/80% tách riêng (3.4); W1–W4 đã được kiểm lại. Phản biện mở lại W1–W4: số khớp (mục 3.3 dưới đây) |
| **V3** Giá trị VPBank theo dòng tiền | (a) Đủ 6 dòng, mỗi ô "VPBank được gì" có nhãn | **ĐẠT** | Bảng 7.1: COD, sàn, cổng web, chuyển khoản và VietQR, quầy, cho vay; dòng nào cũng có cột nhãn |
| | (b) MCH-018 có phương án cho quầy và web; MCH-011 có EcomPay/MerchantQR, sàn ghi "ngân hàng chỉ hỗ trợ bằng chứng" | **ĐẠT** | Bảng 7.3 |
| | (c) Không dùng phí của dữ liệu giả; không ghi 0% cho MerchantQR | **ĐẠT** | 7.1: "ưu đãi 0% đã hết hạn 26/11/2026"; 7.3: "Phí và thời gian này là của nhà cung cấp giả lập, không phải của VPBank" |
| | Phần còn lại của V3 | **ĐẠT** | "Chuyển COD sang trả trước" ở lộ trình, nhãn [GIẢ ĐỊNH], có phản chứng (7.2); CASA tách hộ và công ty (7.4); quầy giữ mức cơ bản và thêm đếm hạn tranh chấp thẻ (6.1). Lưu ý: **nội dung phí** còn thiếu, xem **N1** |
| **V4** Tách dữ liệu giả | (a) Mục bối cảnh thị trường, lý do chọn phân khúc, phạm vi và loại trừ có 0 nhãn [DỮ LIỆU] | **ĐẠT** | Phản biện tìm "[DỮ LIỆU": chỉ có ở bảng nhãn đầu file, mục 0 (tự kiểm) và mục 9 |
| | (b) "Khớp demo" chấm theo danh mục phủ | **ĐẠT** | Bảng 4.2 |
| | Phần còn lại của V4 | **ĐẠT** | "79,2%", "54,8%", "22/40", "1,02 triệu", "19,7 triệu": 0 kết quả. Lý do bỏ tiền mặt chỉ còn 3 ý (6.2). Màn hình vẫn hiện chênh két, ghi "chưa đối soát" (1.3, 6.1) |
| **V5** Tình huống 4 và persona chủ hộ | (a) Cửa hàng thuộc phân khúc | **ĐẠT** | MCH-030: hộ kinh doanh, web + Shopee + Lazada, có COD qua J&T và GHN [DỮ LIỆU] |
| | (b) Có quy tắc mà 3 đơn bắt buộc không có | **ĐẠT** | ORD-01646 cần đòi 2.483.020đ, trên 1.000.000đ nên cần 2 người duyệt (9.3) |
| | (c) Thuộc loại chênh lệch trọng tâm | **ĐẠT** | COD_NOT_REMITTED, nhóm "tiền nằm ở bên thứ ba" |
| | (d) Tổng thời lượng không quá 60 giây | **ĐẠT** | 9.4: 40 giây + 20 giây phần phụ |
| | Phần còn lại của V5 | **ĐẠT** | Số tiền khớp CSV (mục 3.2 dưới đây); agent không tự gửi; không có tên người mua; persona 2 ghi "nhân vật giả định", có US-04 đến US-06 kèm tiêu chí nghiệm thu (5.2) |
| **V6** Bảng điểm vào BRD | (a) Bảng 8 ứng viên × 5 tiêu chí và phần độ nhạy | **ĐẠT** | 4.3 và 4.4 |
| | (b) Có câu giải thích khác 3 file nghiên cứu | **ĐẠT** | 4.5 |
| | (c) Không dùng "MVP 2" để loại D sửa | **ĐẠT** | 4.3 dùng điểm MVP 3 của trọng tài; lý do loại D sửa là dấu hiệu nhận biết và việc MCH-011 không có quầy. Lưu ý: ngôn ngữ nội bộ và một câu so sánh điểm sai, xem **N4** |

---

## 2. Kiểm tra 10 ràng buộc (R1–R10)

| # | Kết quả | Bằng chứng |
|---|---|---|
| R1. Phủ đủ demo bắt buộc | **ĐẠT** | 9.3: 3 đơn bắt buộc, mỗi đơn đi đủ 5 bước vấn đề → dữ liệu → phương pháp → phát hiện → hành động. 7.3 và 9.2: màn hình MCH-018 và MCH-011 kèm phương án VPBank |
| R2. Định nghĩa chứa công ty nhỏ và vừa có web và COD | **ĐẠT** | 1.1: "công ty nhỏ và vừa chưa dùng ERP"; "Không bắt buộc có quầy, không bắt buộc bán trên sàn." |
| R3. Tách 3 lớp thông tin | **ĐẠT** (lưu ý N5b, N5c) | Bảng nhãn đầu file; nhãn [DỮ LIỆU] chỉ có ở mục 9 |
| R4. Phí VPBank từ nguồn công khai có ngày | **CHƯA ĐẠT** | Đúng nguồn (biểu phí hiệu lực 01/08/2026, chưa VAT; MerchantQR 0,3% / 0,6%; thời gian tiền về [GIẢ ĐỊNH]), nhưng **bỏ sót phí cổng quốc tế** và **áp sai điều kiện miễn phí thuê POS** cho MCH-018. Xem N1 |
| R5. Chỉ dùng số theo nhãn file 04; cập nhật pháp lý | **ĐẠT** (lưu ý N2a, N5a) | Không dùng dòng LOẠI. 2.4 có NĐ 254/2026, "TT 15/2024/TT-NHNN (đã sửa đổi ...)", "NĐ 117/2025/NĐ-CP và các văn bản sửa đổi", 3 mức phạt của Luật BVDLCN; 2.5 dùng "Hơn 2,3 triệu hộ (BCTN 2025)" cho Techcombank |
| R6. Engine tính đủ 2.400 đơn; giải thích bỏ tiền mặt | **ĐẠT** | 1.3 và đầu mục 6: "đủ 2.400 đơn"; 6.2: 3 lý do |
| R7. Bảo vệ người dùng | **ĐẠT** | 6.3: tiền của khách ưu tiên 1; IN_TRANSIT "không bao giờ" bị tính là mất; agent chỉ đề xuất; người duyệt thứ hai khi trên 1.000.000đ hoặc có thay đổi sổ sách; quy tắc dựa vào loại dòng, mốc thời gian, số tiền, mã giao dịch. Tình huống 2 dựa vào mã giao dịch của cổng, không dựa vào dòng mô tả "Thanh toan lan 1 / lan 2" có trong CSV |
| R8. Không có dữ liệu cá nhân | **ĐẠT** | Phản biện kiểm bằng máy: 0/40 tên người mua trong sales_orders.csv xuất hiện trong R2; 0 chuỗi dạng số điện thoại; 2 persona ghi "nhân vật giả định" |
| R9. 20/50/80% chỉ là tham số Phụ lục B | **ĐẠT** | 3.4: "tham số đề bài, không phải dự báo thị trường" |
| R10. Video 3–5 phút, tình huống 4 tối đa 60 giây | **ĐẠT** | 9.4: tổng khoảng 4 phút 30 giây; tình huống 4 gồm phần phụ là 60 giây |

---

## 3. Kiểm tra số liệu

### 3.1. Phép tính TAM, SAM, ROI (mục 3.3–3.5): đúng hết

- Công ty: 859.048 × 97% = 833.277. Nhân 20% × 15% = 24.998 ≈ 25.000; nhân 30% × 25% = 62.496 ≈ 62.500; nhân 40% × 40% = 133.324 ≈ 133.300. Đúng.
- Hộ: 3,83 triệu × 3% / 6% / 10% = 114.900 / 229.800 / 383.000. Đúng. TAM = 139.900 / 292.300 / 516.300, làm tròn đúng. Nhóm ưu tiên (× 20%) = 22.980 / 45.960 / 76.600, làm tròn đúng.
- SAM: công ty 6.000 / 15.000 / 32.000; hộ 9.000 / 18.000 / 30.000; tổng 15.000 / 33.000 / 62.000. Đúng. SAM nhỏ hơn TAM ở cả hai thành phần.
- Bảng 20/50/80% (3.4): 9 ô đều đúng. "Mức cao gấp khoảng 3,7 đến 4,1 lần mức thấp": 516/140 = 3,69 và 62/15 = 4,13. Đúng.
- 429,66 nghìn tỷ × 0,1% = 429,66 tỷ đồng: tính đúng, nhưng nên xóa câu này (N5c).
- Số ở mục 2 so với file 04: 859.048 DN; 93,7% và 3,7%; 6,3 và 5,3 triệu cơ sở; 3,83 triệu hộ, 883.000 và 39.000 hộ; hơn 2,5 triệu hộ; +42,21% và +22,65%; +50,94% và +124,06%; 3,6 tỷ giao dịch, 9,2 triệu tỷ đồng; 772.552 máy POS; 32 tỷ USD; 25 tỷ USD; 429,66 nghìn tỷ đồng, 56,04%, 41,31%; 25–32%; 4,91% lên 6%; 2,1 tỷ USD; 200.000 khách SME; 100.000 DN dùng NEOBiz; CASA 103 nghìn tỷ đồng, 14%, +17,4%; 300 nghìn người dùng; 2,3 triệu hộ; 300.000 và 230.000 nhà bán. **Tất cả đúng số và đúng nhãn của file 04.**

### 3.2. Phụ lục demo (mục 9) so với file CSV: khớp 100% [DỮ LIỆU]

| Đơn | Đã kiểm | Kết quả |
|---|---|---|
| ORD-00047 | Đặt 02/09/2026 11:05, giao 03/09; khách trả 436.000đ (gồm ship 25.000đ); J&T thu 436.000đ, phí 17.540đ (= 1,5% + 11.000đ theo hợp đồng); hạn nộp 14/09; "pending"; không có dòng quyết toán; công nợ mở 418.460đ. 02/09/2026 là thứ Tư và là ngày nghỉ theo Phụ lục A, nên tính từ 03/09 là đúng | Khớp |
| ORD-00373 | 2 giao dịch VNPAY QR cổng, 931.000đ mỗi lần, xong lúc 11:12:56 và 11:15:56 ngày 14/09, 2 mã giao dịch khác nhau; phí 8.193đ mỗi lần (0,88%); STL-00203 có đúng 4 dòng; báo có 1.845.614đ ngày 15/09; không có hoàn tiền; sổ ghi 922.807đ | Khớp |
| ORD-02186 | Đặt 21/11 18:58 (thứ Bảy), giao 22/11; GHTK 134.000đ, phí 13.010đ; hạn 02/12; "pending"; 134.000 − 13.010 = 120.990đ | Khớp |
| ORD-01646 | Đặt 31/10 12:35 (thứ Bảy), giao 01/11; J&T 2.532.000đ, phí 48.980đ; hạn 11/11; "pending"; công nợ mở 2.483.020đ | Khớp |
| ORD-02191 | J&T 518.000đ; đặt 23/11 18:32 (thứ Hai, sau 17h nên tính từ 24/11); hạn 03/12 | Khớp |
| ORD-00418 | Shopee 4.159.000đ; 5 dòng của STL-00331 đúng từng số; báo có 3.807.075đ ngày 18/09; hạn giao 10:53:43, giao 10:33:43 ngày 16/09; hợp đồng 4,5% / 1,5% / 1,5%. Mã PAYOUT_NETTING ("Bị phạt payout dù giao đúng hạn", người xử lý marketplace_ops) đúng theo root_causes.csv | Khớp |
| ORD-00358, ORD-00655 (dự phòng, 9.5) | Số tiền, hạn, mức phạt, giờ giao | Khớp |

- **9.2 (hồ sơ 2 cửa hàng):** số đơn theo kênh, số giao dịch theo cách trả, hãng COD, ngân hàng nhận tiền (TPBank, Vietcombank): khớp từng ô.
- **6.3 (mã nguyên nhân):** đủ 22 mã của root_causes.csv, không thiếu, không thừa; người xử lý ở các tình huống (carrier_ops, payment_ops, marketplace_ops) đúng cột default_owner.

### 3.3. Năm nguồn web đã mở lại (11/12/2026)

| Nguồn | Phản biện thấy gì | Kết luận |
|---|---|---|
| VPBank, Biểu phí dịch vụ chấp nhận thanh toán, hiệu lực 01/8/2026 (PDF 3 trang dạng ảnh, đọc trực tiếp) | Mọi mức R2 chép đều đúng. Nhưng R2 bỏ sót mục III.2.a (cổng quốc tế) và đọc thiếu điều kiện miễn phí thuê POS | Xem **N1** |
| W1, Doanh nghiệp Hội nhập, 30/07/2026 | Có câu "khoảng 20% hộ kinh doanh đạt mức doanh thu trên 1 tỷ đồng/năm phải thực hiện kê khai và nộp thuế"; số liệu kê khai 6 tháng đầu 2026; bài nằm trong nội dung Bộ Tài chính trả lời cử tri; mẫu số không rõ | R2 ghi đúng, kể cả lưu ý về mẫu số |
| W2, CafeF đăng lại Thời báo Ngân hàng, 25/11/2026 | "COD ... giảm tỷ trọng từ 16% năm 2025 xuống 12% vào năm 2030", trong đoạn mở đầu "Theo Worldpay". Bài **không ghi rõ** đo theo giá trị hay theo số đơn | Nhãn MỘT PHẦN đúng. Chữ "Theo giá trị chi tiêu TMĐT năm 2025" ở 2.3 chỉ giữ nếu nguồn thứ hai (Fintech Singapore) ghi rõ "transaction value"; nếu không, đổi thành "Theo tỷ trọng (báo không ghi rõ đo theo giá trị hay số đơn)" |
| W3, VietnamBiz, 15/06/2025 | 77,5% người tiêu dùng TMĐT chọn COD, lời Cục trưởng Cục TMĐT và Kinh tế số; bài không nêu khảo sát gốc | R2 ghi đúng ("không công bố khảo sát gốc") |
| W4, Tạp chí Luật sư Việt Nam, 09/03/2026 | Ngày 06/3/2026 VPBank "ký Biên bản ghi nhớ với Cục Thuế"; giải pháp gồm ghi nhận doanh thu và dòng tiền qua tài khoản, quản lý bán hàng, hỗ trợ kế toán, hóa đơn điện tử, chữ ký số, kê khai và nộp thuế; "hơn 5,4 triệu hộ kinh doanh" | R2 đúng nội dung; chữ "ký hợp tác" nên đổi, xem **N5d** |

---

## 4. Năm vấn đề mới và cách sửa

### N1 (NGHIÊM TRỌNG) – Phí VPBank trên 2 màn hình bắt buộc thiếu một phần biểu phí 01/08/2026

**Ở đâu:** 7.1 (dòng "Cổng web"); 7.3 (MCH-018: "Quầy: thẻ", "Web: thẻ, ví, QR cổng"; MCH-011: "Như trên"); 9.2.

**Biểu phí gốc** (phản biện đọc lại PDF ngày 11/12/2026; mọi mức chưa VAT):
- Mục III.1, thanh toán trực tuyến: thẻ ghi nợ nội địa 0,7%; thẻ quốc tế phát hành trong nước 1,4%–2,2%, phát hành ngoài nước 3,5%–3,8%.
- Mục III.2.a, **cổng quốc tế**: phí xử lý mỗi giao dịch với đơn vị chấp nhận thanh toán thông thường: Cybersource 3.000đ, MPGS 2.500đ; **phí duy trì dịch vụ hằng tháng 700.000đ/MID**; thêm phí tokenization theo bậc.
- Mục III.2.b, cổng nội địa: phí xử lý 1.500đ/giao dịch; phí duy trì hằng tháng và phí tokenization: miễn phí.
- Mục I.2: POS 3G 160.000đ, SmartPOS 200.000đ/tháng, **chỉ miễn** khi doanh số qua máy trong tháng từ 60 triệu đồng; SoftPOS 50.000đ/tháng, **chỉ miễn** khi từ 100 triệu đồng.

**R2 sai ở đâu:**
1. Thẻ quốc tế qua EcomPay chỉ ghi phần trăm, **bỏ phí 2.500–3.000đ/giao dịch và 700.000đ/MID/tháng** của cổng quốc tế. Mức 1.500đ R2 ghi là phí của **cổng nội địa**.
2. MCH-018, quầy: ghi "miễn phí thuê máy theo ngưỡng doanh số", đọc như cửa hàng được miễn. Trên dữ liệu, MCH-018 chỉ có **2 giao dịch thẻ tại quầy trong 3 tháng** (371.000đ tháng 9; 218.000đ tháng 11); cộng cả QR và ví tại quầy cũng chỉ tối đa khoảng 2,3 triệu đồng/tháng [DỮ LIỆU]. Xa ngưỡng 60 triệu, nên cửa hàng phải trả phí thuê.
3. Cả 2 cửa hàng bắt buộc đều có thẻ quốc tế trên web (nhận ra theo phí thực thu 2,75% so với 1,76% trong hợp đồng giả lập, đúng cách Phụ lục A hướng dẫn): MCH-018 có 2 trên 8 giao dịch thẻ web; MCH-011 có 2 trên 4 [DỮ LIỆU]. Ví dụ MCH-018: 2 giao dịch thẻ quốc tế trên web trong 3 tháng chỉ có tổng 691.000đ (281.000đ tháng 10, 410.000đ tháng 11), thấp hơn phí duy trì cổng quốc tế của một tháng (700.000đ) [DỮ LIỆU]. Với câu phí hiện tại, màn hình sẽ tính EcomPay rẻ hơn thực tế.
4. Bảng 7.3 thiếu dòng "Quầy: QR cổng" của MCH-018 (2 giao dịch theo 9.2).

**Vì sao nghiêm trọng:** giám khảo VPBank biết biểu phí của chính họ. Đề bài mục 6.3 đòi "xếp hạng trung thực", R4 đòi phí đúng nguồn. Một màn hình bắt buộc cho thấy phương án VPBank rẻ hơn biểu phí là lỗi dễ thấy nhất trong phần VPBank, và làm yếu chính câu "VPBank đứng đầu cũng phải có bằng chứng như bên khác" mà R2 đã viết ở 7.3.

**Sửa (thay đúng câu):**
- 7.1, dòng "Cổng web", cột "VPBank được gì": thay
  "Phí thẻ nội địa 0,7% + 1.500đ/giao dịch; thẻ quốc tế phát hành trong nước 1,4–2,2%, phát hành ở nước ngoài 3,5–3,8%."
  bằng
  "Cổng nội địa: thẻ ghi nợ nội địa 0,7% + phí xử lý 1.500đ/giao dịch; không thu phí duy trì tháng, không thu phí tokenization. Cổng quốc tế: thẻ quốc tế phát hành trong nước 1,4–2,2%, phát hành ở nước ngoài 3,5–3,8%, cộng phí xử lý 3.000đ (Cybersource) hoặc 2.500đ (MPGS) mỗi giao dịch và phí duy trì 700.000đ/MID/tháng. Tất cả chưa VAT."
- 7.1, cùng dòng, cột nhãn: thay "Phí thẻ quốc tế: cùng biểu phí, ghi ở [03 #4]." bằng "Phí thẻ quốc tế và phí cổng quốc tế: [04 #31 – XÁC NHẬN], biểu phí mục III.1 và III.2.a."
- 7.3, MCH-018, dòng "Quầy: thẻ": thay
  "Phí thẻ ghi nợ nội địa 0,7%; miễn phí thuê máy theo ngưỡng doanh số; đếm ngược hạn tranh chấp thẻ"
  bằng
  "Phí thẻ ghi nợ nội địa 0,7%. Thuê máy: SmartPOS 200.000đ/tháng (chỉ miễn khi doanh số qua máy từ 60 triệu đồng/tháng) hoặc SoftPOS 50.000đ/tháng (chỉ miễn từ 100 triệu đồng/tháng). Thẻ tại quầy của cửa hàng này rất ít (Phụ lục 9.2), nên màn hình ghi thẳng: phương án POS của VPBank đắt hơn lựa chọn số 1; phương án VPBank nên giới thiệu ở quầy là MerchantQR. Vẫn đếm ngược hạn tranh chấp thẻ."
- 7.3, MCH-018, dòng "Web: thẻ, ví, QR cổng" (dòng MCH-011 ghi "Như trên" sẽ tự theo): thay
  "Thẻ nội địa 0,7% + 1.500đ/giao dịch; phí ví [GIẢ ĐỊNH]"
  bằng
  "Thẻ ghi nợ nội địa 0,7% + 1.500đ/giao dịch (cổng nội địa, không phí tháng). Thẻ quốc tế đi qua cổng quốc tế: thêm 2.500–3.000đ/giao dịch và 700.000đ/MID/tháng; với vài giao dịch thẻ quốc tế mỗi tháng, phần này đắt hơn lựa chọn số 1 và màn hình ghi rõ như vậy. Phí ví [GIẢ ĐỊNH]"
- 7.3, thêm 1 dòng cho MCH-018, ngay sau dòng "Quầy: ví":

~~~
| | Quầy: QR cổng | MerchantQR (QR động theo đơn) | VietQR Pay 0,3%. Tài liệu snapshot của ban tổ chức ghi SmartPOS cũng hiện được mã QR động theo từng đơn |
~~~

- 9.2, thêm 1 dòng (vẫn thuộc mục [DỮ LIỆU]):

~~~
| Thẻ nội địa / quốc tế (nhận theo phí thực thu, Phụ lục A) | Web 6 / 2; quầy 1 / 1. Thẻ tại quầy: 371.000đ (tháng 9), 218.000đ (tháng 11) | Web 2 / 2 |
~~~

- 8.1, dòng GĐ6: thêm vào cột giả định: "; phí 700.000đ/MID/tháng của cổng quốc tế tính cho mỗi website hay mỗi doanh nghiệp".

### N2 (VỪA) – Hai hàm ý pháp lý nói quá văn bản

**(a) Thời hạn tra soát.** Mục 2.4, hàm ý 4 viết: "Thời hạn tra soát là mốc thật: chênh lệch phải được phát hiện và có hồ sơ trong vài ngày, không đợi cuối tháng [04 #30]." Nhưng chính dòng 04 #30 ghi khách hàng có **ít nhất 60 ngày** để yêu cầu tra soát; "4 ngày làm việc" là hạn bên nhận trả lời, không phải hạn người bán phải phát hiện. TT 15/2024 cũng chỉ áp dụng cho giao dịch qua ngân hàng và trung gian thanh toán, không áp dụng cho hãng vận chuyển hay sàn. Dòng 04 #30 là MỘT PHẦN nhưng câu này không kèm ghi chú. Giám khảo ngân hàng nắm rõ thông tư này nên sẽ thấy ngay.

Sửa: thay cả câu trên bằng
"4. Thời hạn tra soát là mốc thật nhưng không ngắn: theo bản gốc TT 15/2024/TT-NHNN, khách hàng có ít nhất 60 ngày để yêu cầu tra soát giao dịch thanh toán [04 #30 – MỘT PHẦN: thông tư đã sửa bởi TT 30/2025 và TT 21/2026, cần đối chiếu văn bản hợp nhất]. Mốc này áp dụng cho giao dịch qua ngân hàng và trung gian thanh toán (thẻ, QR, ví, chuyển khoản), không áp dụng cho hãng vận chuyển hay sàn (ở đó chỉ có hợp đồng). Nếu chỉ đối soát cuối tháng, giao dịch đầu tháng đã dùng gần một nửa thời hạn, nên agent đối soát hằng ngày và hiện số ngày còn lại để tra soát [SUY LUẬN]."

**(b) "Gom tiền về một tài khoản".** Mục 2.4 hàm ý 1 và mục 7.4 viết như thể quy định buộc hộ gom tiền về một tài khoản. Theo 04 #26 và #27: TT 25/2025 chỉ buộc tài khoản mang đúng tên hộ; TT 18/2026 cho hộ khai báo **các** tài khoản, ví dùng cho kinh doanh. Không có nghĩa vụ chỉ dùng một tài khoản.

Sửa:
- Hàm ý 1: thay "Đây là lý do pháp lý để hộ gom tiền về một "tài khoản kinh doanh chính" và cần đối chiếu tiền về với doanh thu." bằng "Quy định không buộc chỉ dùng một tài khoản (hộ được khai nhiều tài khoản, ví), nhưng tạo lý do pháp lý để tách tiền kinh doanh khỏi tiền cá nhân và đối chiếu tiền về với doanh thu. Gom về một tài khoản chính là lợi ích vận hành do nhóm đề xuất [SUY LUẬN]."
- 7.4: thay "có lý do pháp lý để gom tiền về một tài khoản kinh doanh đúng tên hộ, đã khai báo với cơ quan thuế [04 #26, #27]." bằng "có lý do pháp lý để dùng tài khoản kinh doanh đúng tên hộ, đã khai báo với cơ quan thuế, tách khỏi tài khoản cá nhân [04 #26, #27; ĐỀ BÀI: "nên tách và gợi ý mở tài khoản kinh doanh riêng"]. Chọn VPBank làm tài khoản chính là lựa chọn của hộ, không phải nghĩa vụ."

### N3 (VỪA) – Định nghĩa phân khúc còn kẽ hở: người bán online chỉ dùng cổng thanh toán

**Vấn đề:** mục 1.5 nói tiền nằm ở "hãng vận chuyển, sàn và cổng thanh toán – những bên trả tiền theo đợt"; mục 1.3 đặt SETTLEMENT_LATE và PROVIDER_HOLD (lỗi thường gặp ở cổng thanh toán và ví) vào trọng tâm. Nhưng tiêu chí (ii) ở 1.1 chỉ tính COD hoặc sàn, và bảng 1.2 không có dòng nào nói về người bán có website, chỉ nhận tiền qua cổng thẻ, ví, QR, không COD, không sàn. Giám khảo BA sẽ hỏi: nhóm này thuộc hay không thuộc, vì sao? Trên dữ liệu không có cửa hàng nào thuộc loại này, nên phép chia 23/17 **không đổi** khi sửa [DỮ LIỆU].

**Sửa:**
- 1.1, dòng (ii), cột "Cách đo": thêm sau câu dấu hiệu nhận biết: "Cổng thanh toán và ví không tính là dấu hiệu vào phân khúc. Với người bán đã thuộc phân khúc, tiền ở cổng vẫn được làm sâu (6.1)."
- 1.2, thêm dòng 7:

~~~
| 7 | Người bán online chỉ nhận tiền qua cổng thanh toán, ví, QR hoặc chuyển khoản (không COD, không sàn) | Cổng trả tiền theo chu kỳ ngắn và có mã giao dịch cho từng lần thu, nên chênh lệch dễ tự khớp hơn COD và sàn [GIẢ ĐỊNH, kiểm bằng phỏng vấn ở GĐ2]. Engine vẫn tính đủ; khi người bán thêm COD hoặc sàn thì vào phân khúc |
~~~

- 1.5: thay "nằm ở hãng vận chuyển, sàn và cổng thanh toán – những bên trả tiền theo đợt, đã trừ phí và không kèm chi tiết từng đơn" bằng "nằm ở hãng vận chuyển và sàn – những bên trả tiền theo đợt, đã trừ phí và không kèm chi tiết từng đơn – và một phần ở cổng thanh toán".
- Mục 0.1, dòng V1: đổi "6 nhóm" thành "7 nhóm" (nếu còn giữ mục 0).

### N4 (NHẸ–VỪA) – Bảng điểm mục 4 dùng ngôn ngữ của cuộc tranh luận nội bộ, và có 1 câu so sánh điểm sai

**Vấn đề:**
1. R2 tự nhận là bản "dùng thẳng cho các mục của BRD", và V6 bắt đưa bảng điểm vào BRD. Nhưng mục 4 có: "### 4.3. Bảng điểm (dùng nguyên điểm của trọng tài vòng 1)"; "**Chọn** (điểm có điều kiện: V1–V6 phải đạt)"; "đóng lại vì không đạt 2 điều kiện trọng tài đặt ra."; "### 4.4. Độ nhạy (theo trọng tài)"; "Nếu việc V3 (giá trị VPBank) không thuyết phục, C\*\* còn 4,00"; "**Rủi ro thật là mất điểm BA (30%)** nếu V2 và V4 không đạt. Vì vậy mục 2, 3 và 9 được làm kỹ nhất." Giám khảo VPBank không biết "trọng tài", "V1–V6", "C\*\*", "D sửa". Câu "mất điểm BA" cho thấy tài liệu viết để lấy điểm. Tên tiêu chí "Khớp demo" cũng dễ bị đọc là chọn phân khúc theo dữ liệu giả, trái tinh thần V4.
2. Câu ở 4.4: "Trong mọi trường hợp trên, C\*\* không thua D sửa (3,65) về điểm." **Sai số học:** trường hợp cuối là 3,60, thấp hơn 3,65 đúng 0,05 điểm. C\*\* chỉ thắng nhờ luật hòa.

**Sửa (giữ nguyên điểm số, trọng số, kết luận):**
- "### 4.3. Bảng điểm (dùng nguyên điểm của trọng tài vòng 1)" → "### 4.3. Bảng đánh giá các phương án phân khúc (nhóm chấm qua 2 vòng phản biện nội bộ)".
- Đổi tên ứng viên: "**C\*\*. Bản cuối (tài liệu này)**" → "**Phương án chọn: người bán hàng hóa có kênh online tự vận hành và có tiền nằm ở bên thứ ba**"; "C\*. Bản vòng 1 của bên đề xuất" → "Bản nháp đầu của phương án chọn"; "D sửa (từ 3 kênh thu tiền, bỏ chữ "nhỏ")" → "Người bán thu tiền từ 3 kênh trở lên".
- "**Chọn** (điểm có điều kiện: V1–V6 phải đạt)" → "**Chọn**".
- "đóng lại vì không đạt 2 điều kiện trọng tài đặt ra." → "không chọn, vì 2 lý do:".
- "### 4.4. Độ nhạy (theo trọng tài)" → "### 4.4. Độ nhạy". Viết lại ý đầu theo tên tiêu chí: "Nếu điểm Giá trị VPBank giảm từ 4 xuống 3: 4,00. Nếu điểm Phủ phạm vi đề bài giảm từ 5 xuống 4: 4,00. Cả hai: 3,80. Thêm điểm Bằng chứng giảm từ 4 xuống 3: 3,60."
- Thay "Trong mọi trường hợp trên, C\*\* không thua D sửa (3,65) về điểm." bằng "Trong 3 trường hợp đầu, phương án chọn vẫn cao hơn phương án 3 kênh (3,65). Trường hợp cuối (3,60) thấp hơn 0,05 điểm; khi đó áp luật hòa: chênh dưới 0,3 điểm thì chọn phạm vi hẹp hơn."
- Xóa câu "**Rủi ro thật là mất điểm BA (30%)** nếu V2 và V4 không đạt. Vì vậy mục 2, 3 và 9 được làm kỹ nhất."
- Tên tiêu chí "Khớp demo" (4.1, 4.2, 4.3) → "Phủ phạm vi bắt buộc của đề bài (3 tình huống, 2 cửa hàng)".
- Mục 0 (trả lời phán quyết) chỉ giữ trong hồ sơ nội bộ, không đưa vào BRD.

### N5 (NHẸ) – Bốn chỗ nhãn nguồn chưa đúng

**(a) Phí TikTok Shop 6%.** Bảng 2.3 ghi mốc "lên 6% (từ 09/05/2026)" với nguồn "Tuổi Trẻ, 06/08/2025" (bài viết trước sự kiện 9 tháng) và nhãn [04 #20 – XÁC NHẬN]. Nguồn thật là VCCI ngày 04/05/2026 (file 02, dòng #4, 1 nguồn); file 04 chỉ nhắc trong ghi chú, không kiểm riêng. Phép thử V2(b) đòi mỗi số có nguồn và ngày riêng.
Sửa: tách dòng TikTok Shop thành 2 dòng:

~~~
| TikTok Shop tăng phí với gian hàng thường | Hoa hồng từ 3–4% lên 10–12%; phí giao dịch 5% (từ 18/07/2025) | Tuổi Trẻ, 06/08/2025 | [04 #20 – XÁC NHẬN] |
| TikTok Shop tăng tiếp phí giao dịch | Từ 5% lên 6% (từ 09/05/2026) | VCCI, 04/05/2026 (https://vcci.com.vn/tin-tuc/tu-9-5-tiktok-shop-tiep-tuc-tang-bieu-phi-voi-nha-ban-hang) | [02 #4 – MỘT PHẦN]: 1 nguồn, file 04 chưa kiểm riêng |
~~~

**(b) "Toàn bộ đi qua ví sàn".** Mục 3.1: "Toàn bộ số tiền này đi qua ví sàn trước khi về người bán [04 #13 – XÁC NHẬN]." File 04 chỉ xác nhận con số (Metric tự ước tính từ dữ liệu bên ngoài), không xác nhận câu "toàn bộ đi qua ví sàn".
Sửa: "Đây là doanh thu ước tính của Metric, không phải số sàn công bố [04 #13 – XÁC NHẬN]. Phần lớn số tiền này do sàn giữ rồi trả theo đợt [SUY LUẬN]."

**(c) Câu minh họa 0,1%.** Mục 3.3: "Để thấy độ lớn: mỗi 0,1% chênh lệch không được phát hiện trên 429,66 nghìn tỷ đồng tương đương khoảng 430 tỷ đồng/năm [...]". Tỷ lệ 0,1% không có nguồn. Đặt trong mục quy mô thị trường, giám khảo dễ đọc thành ước tính thất thoát, tức số XÁC NHẬN nhân với giả định, điều V2 đã cấm.
Sửa: xóa cả câu. Nếu cần nói độ lớn tiền thu hồi, đưa vào slide ROI bằng tham số Phụ lục B, ghi rõ giả định.

**(d) "Ký hợp tác".** Bài gốc (Tạp chí Luật sư Việt Nam, 09/03/2026) ghi VPBank "ký Biên bản ghi nhớ với Cục Thuế".
Sửa: 1.4 "đã ký hợp tác với Cục Thuế ngày 06/03/2026" → "đã ký biên bản ghi nhớ hợp tác với Cục Thuế ngày 06/03/2026"; 2.5 "VPBank ký hợp tác với Cục Thuế để hỗ trợ hộ kinh doanh" → "VPBank ký biên bản ghi nhớ với Cục Thuế để hỗ trợ hộ kinh doanh"; 7.4 "VPBank đã hợp tác với Cục Thuế từ 06/03/2026" → "VPBank đã ký biên bản ghi nhớ với Cục Thuế ngày 06/03/2026".

---

## 5. Thứ tự sửa đề xuất

| Thứ tự | Việc | Thời gian ước tính | Lý do |
|---|---|---|---|
| 1 | N1 | 30 phút | Ảnh hưởng 2 màn hình bắt buộc và điểm Giá trị VPBank; nên xong trước khi vẽ mockup MCH-018, MCH-011 |
| 2 | N2, N3 | 25 phút | Giám khảo ngân hàng và giám khảo BA dễ hỏi đúng chỗ này |
| 3 | N5 | 15 phút | Để đạt trọn phép thử V2(b) |
| 4 | N4 | 15 phút | Làm khi ghép vào BRD |

## 6. Những điểm không tranh luận lại

- Phân khúc C\*\*, 5 tiêu chí và trọng số, điểm của trọng tài, việc đóng D sửa, tình huống 4 (ORD-01646) và phần phụ (ORD-00418): giữ nguyên.
- N1–N5 chỉ đổi câu chữ, số phí và nhãn nguồn, không đổi lựa chọn nào đã chốt.
