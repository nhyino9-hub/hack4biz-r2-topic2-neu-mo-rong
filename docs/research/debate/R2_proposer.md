# Vòng tranh luận 2 (vòng cuối) – Bên ĐỀ XUẤT: nghiên cứu thị trường và quyết định phân khúc

> **Hồ sơ lịch sử, đã thay thế một phần sau feedback 12/12/2026.** Tiêu chí khớp demo/phủ merchant và các kết luận loại F&B dựa trên dataset không dùng để chọn thị trường. Quyết định hiện hành và giới hạn bằng chứng ở [07_phuong_phap_chon_phan_khuc.md](../07_phuong_phap_chon_phan_khuc.md), [khách hàng mục tiêu](../../KHACH_HANG_MUC_TIEU.md) và [ROI hiện hành](../06_mo_hinh_roi.md). Giữ nội dung tranh luận bên dưới để tra cứu lịch sử.

- Dự án: Hack4Biz 2026, Vòng 2, Chủ đề 2 "AI Merchant Revenue Assurance Agent" (VPBank)
- Ngày viết: 11/12/2026. Hạn nộp bài: 23:59 ngày 23/12/2026.
- Vai trò: bên đề xuất, vòng 2. Đây là bản gần hoàn chỉnh, dùng thẳng cho các mục của BRD: "Bối cảnh thị trường", "Nhóm khách hàng mục tiêu", "Phát biểu vấn đề", "Phạm vi MVP và loại trừ", "Giả định và rủi ro".
- Căn cứ: đề bài; các file 00 đến 04 trong research/; R1_proposer, R1_critic và **R1_judge (ràng buộc: 6 việc V1–V6 và 10 ràng buộc R1–R10)**.
- Tài liệu không chứa dữ liệu cá nhân. Hai persona là **nhân vật giả định**. Tên và số điện thoại người mua trong bộ dữ liệu không được chép vào đây.

**Cách đọc nhãn nguồn.** Giám khảo BA yêu cầu tách 3 lớp: số thị trường có ngày, quan sát từ dữ liệu, giả định của nhóm.

| Nhãn | Nghĩa | Được dùng ở đâu |
|---|---|---|
| **[04 #n – XÁC NHẬN]** | Số thị trường đã được file 04_kiem_chung.md kiểm chứng: có 2 nguồn khớp nhau, hoặc đã đọc nguồn chính thức. "#n" là số dòng trong bảng của file 04 | Mục 2, 3, 7. Được làm số chính |
| **[04 #n – MỘT PHẦN]** | Số đúng nhưng chỉ có 1 nguồn, đã cũ, hết hạn hoặc phạm vi hẹp | Chỉ dùng kèm ghi chú, không làm số chính |
| **[R2 – XÁC NHẬN] / [R2 – MỘT PHẦN]** | Nguồn mới bên phản biện nêu ở vòng 1 (W1–W4). Bên đề xuất kiểm lại ngày 11/12/2026 theo đúng cách của file 04: mở lại trang gốc, tìm thêm nguồn thứ hai độc lập. W5, W6 không kiểm và không dùng | Như hai dòng trên |
| **[ĐỀ BÀI]** | Quy tắc, tham số do ban tổ chức đặt | Mọi mục |
| **[GIẢ ĐỊNH]** | Con số hoặc điều kiện nhóm tự đặt, chưa có nguồn. Luôn kèm cách kiểm chứng | Mục 3, 5, 7, 8 |
| **[SUY LUẬN]** | Phép tính của nhóm dựa trên các số ở trên | Mục 3 |
| **[03 – ĐỊNH TÍNH]** | Mô tả tính năng đối thủ trong file 03, phần lớn là tài liệu của chính nhà cung cấp. File 04 không kiểm phần này. Chỉ dùng để mô tả, không dùng làm số | Mục 2.5 |
| **[DỮ LIỆU]** | Quan sát trên bộ dữ liệu giả của ban tổ chức. **Không phải bằng chứng thị trường** | **Chỉ ở Phụ lục (mục 9)** |

Không có số nào bị file 04 xếp LOẠI trong tài liệu này.

**Từ viết tắt dùng trong tài liệu:**

| Từ | Nghĩa dễ hiểu |
|---|---|
| COD | Giao hàng thu tiền hộ: hãng vận chuyển thu tiền của người mua, sau đó mới trả lại cho người bán |
| TMĐT | Thương mại điện tử (bán qua website, sàn như Shopee, TikTok Shop, Lazada) |
| CASA | Tiền gửi không kỳ hạn trong tài khoản thanh toán; ngân hàng muốn số này tăng vì là nguồn vốn rẻ |
| SME | Doanh nghiệp nhỏ và vừa |
| RM | Cán bộ quản lý quan hệ khách hàng của ngân hàng |
| ERP | Phần mềm quản trị tổng thể doanh nghiệp (thường chỉ doanh nghiệp lớn dùng) |
| TAM / SAM | TAM: toàn bộ người bán thuộc phân khúc trên cả nước. SAM: phần trong đó VPBank chạm tới được qua kênh sẵn có |
| Tranh chấp thẻ (chargeback) | Chủ thẻ khiếu nại một giao dịch; người bán phải phản hồi trong hạn, trễ hạn là mất tiền |
| Đợt trả tiền / quyết toán | Lần cổng thanh toán, sàn hoặc hãng vận chuyển chuyển tiền gộp nhiều đơn về tài khoản người bán |

---

## 0. Trả lời phán quyết vòng 1

### 0.1. Sáu việc bắt buộc sửa (V1–V6)

| Việc | Đã sửa gì | Ở mục | Tự kiểm theo phép thử của trọng tài |
|---|---|---|---|
| **V1** Định nghĩa phân khúc đo được | Viết lại bằng 3 tiêu chí đo được: (i) bán hàng hóa, có ít nhất 1 kênh online tự vận hành; (ii) có ít nhất 1 bên giữ tiền hộ và trả theo đợt (hãng COD hoặc sàn); (iii) công ty nhỏ và vừa chưa có ERP, hoặc hộ kinh doanh có đăng ký. Ngưỡng "trên 1 tỷ" chỉ còn là nhóm ưu tiên. Thêm bảng 6 nhóm "ai KHÔNG thuộc". Dấu hiệu nhận biết mới: "có ít nhất 1 hãng COD hoặc 1 sàn trả tiền theo đợt". Trọng tâm gọi theo loại chênh lệch: **tiền nằm ở bên thứ ba** và **tiền của khách** | 1.1, 1.2, 1.3 | (a) Áp lên 40 cửa hàng: 23 thuộc, 17 không thuộc; MCH-018, MCH-011, MCH-030 đều thuộc (Phụ lục 9.1). (b) 6 nhóm "không thuộc" có tên, 3 nhóm trong số đó có mặt trong bộ dữ liệu. (c) Đã bỏ hẳn dấu hiệu nhận biết cũ dựa trên số bên trung gian |
| **V2** Làm lại quy mô thị trường | Bỏ mọi số bị file 04 xếp LOẠI; bỏ tỷ lệ hộ tự suy từ phép trừ; bỏ việc "kiểm tra chéo" với số shop trên sàn và số người bán video; bỏ con số phí sàn nhân tỷ lệ khấu trừ; bỏ tên gọi viết tắt cũ cho "thị phần đạt được". Số đứng đầu mục 2 và mục 3 đều là số XÁC NHẬN. TAM/SAM có mức thấp / cơ sở / cao, giả định đặt ngay cạnh, mỗi giả định có cách kiểm chứng. Nguồn W1–W4 được kiểm lại trước khi dùng | 2, 3, 10 | (a) Đã rà bằng công cụ: các cụm từ cấm trong phép thử V2(a) cho 0 kết quả trong toàn file. (b) Mỗi số ở mục 2–3 có nguồn, ngày xuất bản, nhãn. (c) Số chính: 859.048 DN; khoảng 3,83 triệu hộ; 429,66 nghìn tỷ đồng qua 4 sàn; khoảng 200.000 khách SME của VPBank, đều XÁC NHẬN |
| **V3** Giá trị VPBank theo từng dòng tiền | Bảng 6 dòng tiền: COD, sàn, cổng web, chuyển khoản/VietQR, tại quầy, cho vay. Mỗi dòng ghi ai giữ tiền, dịch vụ VPBank gần nhất, VPBank được gì, nhãn nguồn. "Chuyển COD sang trả trước" đưa xuống lộ trình, nhãn [GIẢ ĐỊNH], kèm phản chứng. CASA: hộ dùng TT 25/2025 và TT 18/2026 (đã sửa bởi TT 50/2026); công ty ghi là giả định thiết kế. Kênh quầy giữ mức cơ bản và thêm theo dõi hạn phản hồi tranh chấp thẻ | 6.1, 7 | (a) Đủ 6 dòng, mỗi ô "VPBank được gì" có nhãn. (b) Màn hình MCH-018 có phương án cho cả quầy (SmartPOS/SoftPOS/MerchantQR) và web (EcomPay); MCH-011 có EcomPay/MerchantQR cho web, sàn ghi "ngân hàng chỉ hỗ trợ bằng chứng" (7.3). (c) Phí chỉ lấy từ biểu phí hiệu lực 01/08/2026, chưa VAT; MerchantQR dùng mức niêm yết 0,3% / 0,6% |
| **V4** Tách dữ liệu giả khỏi lập luận | Mọi số đếm trên bộ dữ liệu dồn vào Phụ lục 9, nhãn [DỮ LIỆU – không phải thị trường]. Lý do bỏ tiền mặt chỉ còn 3 ý: đề bài cho phép; không có bên thứ ba trả tiền về; chống rửa tiền cần quy trình riêng. Màn hình vẫn hiện chênh két theo ngày, ghi "chưa đối soát". "Khớp demo" chấm theo danh mục phủ | 1, 2, 4.2, 6, 9 | (a) Mục 1 (kết luận và lý do chọn), mục 2 (bối cảnh thị trường), mục 6 (phạm vi và loại trừ): 0 nhãn [DỮ LIỆU]. (b) Bảng 4.2 chấm khớp demo theo danh mục 3 đơn + 2 màn hình + tình huống 4 |
| **V5** Tình huống 4 và persona chủ hộ | Tình huống chính: ORD-01646 (MCH-030, COD qua J&T quá hạn, đòi 2.483.020đ sau phí hãng, 2 người duyệt có tên). Phần phụ tối đa 20 giây: ORD-00418 ("không phải khoản trừ nào cũng là mất tiền"). ORD-02191 chỉ hiện trên màn hình MCH-030. Thêm persona 2: chủ hộ không có kế toán, kèm user story có tiêu chí nghiệm thu | 5.2, 9.3, 9.4 | (a) MCH-030 thuộc phân khúc. (b) Thể hiện quy tắc mà 3 đơn bắt buộc không có: trên 1.000.000đ thì cần 2 người duyệt. (c) COD_NOT_REMITTED thuộc nhóm "tiền nằm ở bên thứ ba". (d) Tổng 60 giây. Số tiền khớp CSV; agent chỉ đề xuất, không tự gửi; không có tên người mua |
| **V6** Bảng điểm và lý do lựa chọn vào BRD | Dùng bảng điểm 8 ứng viên × 5 tiêu chí của trọng tài và phần độ nhạy. D sửa đóng lại vì 2 điều kiện thách đấu không đạt. Thêm đoạn giải thích vì sao khác khuyến nghị của 3 file nghiên cứu | 4 | (a) Có bảng 4.3 và độ nhạy 4.4. (b) Có đoạn 4.5. (c) Không dùng điểm khả thi MVP làm lý do loại D sửa |

### 0.2. Trả lời từng phản biện vòng 1

| Phản biện | Phán quyết trọng tài | Bên đề xuất đã làm gì |
|---|---|---|
| P1a. Ba kênh "sâu" nằm ngoài dịch vụ chấp nhận thanh toán của VPBank | Đúng một phần | Chấp nhận với COD và sàn: bảng 7.1 ghi rõ "ngân hàng chỉ giúp chuẩn bị bằng chứng". Với cổng web thì giữ "sâu", vì đây chính là chỗ EcomPay thay được nhà cung cấp hiện tại |
| P1b. Tại quầy là kênh duy nhất VPBank là bên chấp nhận thanh toán | Sai | Giữ quầy ở mức cơ bản, nhưng thêm đếm ngược hạn phản hồi tranh chấp thẻ (6.1) và phương án SmartPOS/SoftPOS/MerchantQR cho quầy (7.3) |
| P1c. "Chuyển COD sang trả trước" chưa có bằng chứng | Đúng | Đưa xuống lộ trình, nhãn [GIẢ ĐỊNH], kèm phản chứng 77,5% người tiêu dùng TMĐT chọn trả tiền mặt khi nhận hàng (7.2) |
| P1d. Câu chuyện CASA nhắm sai đối tượng | Đúng | Tách hộ (có căn cứ pháp lý) và công ty (giả định thiết kế) (7.4) |
| P1e. Hạ điểm VPBank | Đúng | Dùng điểm của trọng tài (mục 4) |
| P2a–2e. Quy mô thị trường | Đúng | Làm lại toàn bộ mục 3 |
| P2f. Lấy TAM theo tiền bằng tỷ lệ COD 16% | Đúng một phần | Đã kiểm lại nguồn Worldpay: 2 báo thứ cấp khớp nhau, chưa đọc được báo cáo gốc, nên nhãn [R2 – MỘT PHẦN]. Chỉ đặt trong bảng "COD đo theo nhiều cách" (2.3), không làm số chính, không nhân ra TAM |
| P3a. Đề bài đặt hộ kinh doanh ở trung tâm | Đúng một phần | Hộ có mặt ở định nghĩa (mọi hộ có đăng ký), persona 2 và tình huống 4. Trọng tâm vẫn đặt theo loại chênh lệch, vì 2 cửa hàng demo bắt buộc là công ty |
| P3b. Hộ của tình huống 4 nằm ngoài định nghĩa cũ | Đúng | Bỏ điều kiện "trên 1 tỷ". MCH-030 thuộc định nghĩa mới (Phụ lục 9.1) |
| P3c. ORD-00418 không thể hiện phân khúc | Đúng một phần | Hạ xuống phần phụ 20 giây, giữ ý "phân biệt khoản trừ đúng và sai bằng loại dòng và mốc thời gian" |
| P3d. Lý do bỏ tiền mặt dựa vào số dữ liệu giả | Đúng | Viết lại, chỉ còn 3 lý do (6.2) |
| P3e. Bỏ ngưỡng trên 1 tỷ khỏi điều kiện vào phân khúc | Đúng | Đã làm (1.1) |
| P4a. Dấu hiệu nhận biết không phân biệt được ai | Đúng | Đổi dấu hiệu (1.1) |
| P4b. Phân khúc quá rộng | Đúng một phần | Thêm 6 nhóm "không thuộc" (1.2) |
| P4c. Số dữ liệu giả dùng làm lý do | Đúng | Chuyển hết vào Phụ lục 9 |
| P4d. Gọi tên trọng tâm theo loại chênh lệch | Đúng | Đã làm (1.3) |
| P5a. Đi ngược khuyến nghị 3 file nghiên cứu mà không giải thích | Đúng | Thêm 4.5 |
| P5b. Điểm bằng chứng không nhất quán | Đúng một phần | Dùng điểm trọng tài cho mọi ứng viên |
| P5c. Điểm MVP của D sửa | Đúng | Dùng điểm 3 của trọng tài, không dùng làm lý do loại |
| P5d. C\* và D sửa gần như là một | Đúng một phần | 4.3 nêu 2 điểm khác thật: dấu hiệu nhận biết và trọng tâm theo loại chênh lệch |
| P5e. D sửa thắng | Sai | D sửa 3,65; C\*\* 4,20 có điều kiện (mục 4) |

### 0.3. Tự kiểm 10 ràng buộc của trọng tài

| Ràng buộc | Đáp ứng ở |
|---|---|
| R1. Phủ đủ demo bắt buộc | 9.3 (3 đơn bắt buộc), 9.2 và 7.3 (2 màn hình cửa hàng kèm phương án VPBank) |
| R2. Định nghĩa chứa công ty nhỏ và vừa có web và COD; không bắt buộc quầy, không bắt buộc sàn, không giới hạn "công ty nhỏ" | 1.1 |
| R3. Tách 3 lớp thông tin | Bảng nhãn ở đầu; nhãn [DỮ LIỆU] chỉ xuất hiện ở mục 9 |
| R4. Phí VPBank chỉ từ biểu phí 01/08/2026, chưa VAT; MerchantQR 0,3% / 0,6%; thời gian tiền về ghi [GIẢ ĐỊNH] | 7.1, 7.3 |
| R5. Chỉ dùng số theo nhãn file 04; cập nhật căn cứ pháp lý (NĐ 254/2026; TT 15/2024 đã sửa đổi; NĐ 117/2025 và văn bản sửa đổi; 3 mức phạt của Luật BVDLCN; Techcombank theo BCTN 2025) | 2.4, 2.5, 10 |
| R6. Engine tính đủ 2.400 đơn; tiền mặt có giải thích | Đầu mục 6; 6.2 |
| R7. Bảo vệ người dùng | 6.3 |
| R8. Không có dữ liệu cá nhân | Persona ghi "nhân vật giả định"; phụ lục không có tên, số điện thoại người mua |
| R9. 20% / 50% / 80% chỉ là tham số Phụ lục B | 3.4 |
| R10. Tình huống 4 trong video tối đa 60 giây | 9.4 |

---

## 1. Kết luận (đọc 1 trang)

### 1.1. Phân khúc được chọn (C\*\*): "Người bán hàng hóa có kênh online tự vận hành và có tiền nằm ở bên thứ ba"

Một người bán thuộc phân khúc khi thỏa **cả 3 tiêu chí**:

| # | Tiêu chí | Cách đo |
|---|---|---|
| (i) | Bán **hàng hóa**, có **ít nhất 1 kênh online tự vận hành** (website, fanpage hoặc mạng xã hội nhận đơn trực tiếp, không qua sàn) | Phần mềm bán hàng có kênh nhận đơn riêng ngoài sàn, hoặc người bán tự khai |
| (ii) | Có **ít nhất 1 bên giữ tiền hộ và trả theo đợt**: hãng vận chuyển thu hộ (COD) hoặc sàn TMĐT | **Dấu hiệu nhận biết:** sao kê có tiền về từ ít nhất 1 hãng COD hoặc 1 sàn, trả theo đợt |
| (iii) | Quy mô: **công ty nhỏ và vừa chưa dùng ERP**, hoặc **hộ kinh doanh có đăng ký** (mọi mức doanh thu) | Loại hình đăng ký; người bán khai chưa dùng ERP |

- **Kênh phụ được phép có:** cửa hàng tại quầy, app giao đồ ăn. **Không bắt buộc có quầy, không bắt buộc bán trên sàn.**
- **Nhóm ưu tiên (không dùng để loại ai):** (a) hộ có doanh thu trên 1 tỷ đồng/năm, vì phải tự kê khai và dùng hóa đơn điện tử [04 #23, #24 – XÁC NHẬN]; (b) người bán có từ 2 hãng COD trở lên, hoặc có cả COD lẫn sàn, vì phải khớp nhiều đợt trả tiền hơn [SUY LUẬN].

### 1.2. Ai KHÔNG thuộc phân khúc

| # | Nhóm | Vì sao không thuộc |
|---|---|---|
| 1 | Cửa hàng chỉ bán tại quầy (tiền mặt, QR, thẻ, ví) | Không có bên giữ tiền hộ trả theo đợt; tiền QR và chuyển khoản về gần như ngay. Nhóm này đã được các ngân hàng tặng app quản lý bán hàng [03 – ĐỊNH TÍNH] |
| 2 | Quán ăn bán tại quầy và qua app giao đồ ăn, không có kênh online tự vận hành | Nỗi đau có thật (chiết khấu app cao, đối soát theo tháng) nhưng là bài toán khác. Để làm hướng mở rộng giai đoạn 2 |
| 3 | Người bán chỉ trên sàn, không có website hay fanpage nhận đơn riêng | Toàn bộ dòng tiền nằm trong hệ thống của sàn, phần mềm bán hàng đã đối soát sàn một phần [03 – ĐỊNH TÍNH]. Tiêu chí (i) giữ phân khúc hẹp |
| 4 | Thương hiệu lớn, gian hàng Mall, chuỗi lớn, doanh nghiệp đã có ERP | Đã có kế toán và hệ thống riêng |
| 5 | Cá nhân bán hàng không đăng ký kinh doanh | Không có tài khoản kinh doanh để ngân hàng phục vụ bằng gói dịch vụ người bán |
| 6 | Người bán dịch vụ thuần, không giao hàng | Không có COD, không có hàng hoàn, không có đợt trả tiền của sàn |

### 1.3. Trọng tâm: gọi theo loại chênh lệch

| Nhóm trọng tâm | Mã nguyên nhân (root_causes.csv) | Ai đang giữ tiền |
|---|---|---|
| **Tiền của khách** (luôn xử lý trước) | DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED | Cửa hàng đang giữ thừa tiền của khách |
| **Tiền nằm ở bên thứ ba** | COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, IN_TRANSIT | Hãng vận chuyển, sàn, cổng thanh toán |

- **Kênh làm sâu:** COD qua hãng vận chuyển; sàn TMĐT; thanh toán trên website (cổng thẻ, ví, QR cổng, VietQR, chuyển khoản).
- **Kênh làm cơ bản:** thẻ, QR, ví tại quầy (có thêm theo dõi hạn tranh chấp thẻ); app giao đồ ăn.
- **Ngoài đối soát sâu:** tiền mặt. Màn hình vẫn hiện chênh két theo ngày, ghi "chưa đối soát".
- Engine vẫn tính số tiền được nhận và ngày tiền về cho **đủ 2.400 đơn** [ĐỀ BÀI]. Trọng tâm chỉ quyết định phần nào có quy tắc điều tra và màn hình làm kỹ.

### 1.4. Ba lý do chọn

1. **Đây là chỗ tiền dễ "kẹt" nhất mà người bán khó tự thấy.** Hãng vận chuyển không phải trung gian thanh toán được cấp phép, tiền COD chỉ được hợp đồng bảo vệ, nên cần cảnh báo sớm [ĐỀ BÀI]. Sàn trừ phí và thuế trước khi trả, và phí đổi liên tục: TikTok Shop tăng hoa hồng gian hàng thường từ 3–4% lên 10–12% từ 18/07/2025 [04 #20 – XÁC NHẬN]; tổng các khoản sàn trừ khoảng 25–32% doanh thu đơn, tùy nguồn [04 #18 – MỘT PHẦN]; từ 01/07/2025 sàn khấu trừ thuế thay hộ và cá nhân bán hàng [04 #22 – XÁC NHẬN]. Tiền về một cục, đã trừ nhiều khoản, không kèm chi tiết từng đơn [ĐỀ BÀI, Phụ lục C].
2. **Khớp đúng bài toán đề bài đặt ra.** Ba tình huống bắt buộc gồm: 1 đơn COD cần theo dõi việc hãng nộp tiền; 1 đơn cần kiểm tra các lần thu và hoàn tiền của khách; 1 đơn đặt sát ngày chốt, phải phân biệt "chưa tới hạn" với "mất tiền" [ĐỀ BÀI, mục 7]. Cả ba nằm gọn trong hai nhóm trọng tâm ở 1.3. Đề bài cũng nêu riêng "trừ tiền 2 lần là vấn đề bảo vệ người tiêu dùng: xử lý trước" [ĐỀ BÀI, ghi chú nghiệp vụ]. Phần kiểm tra khớp cụ thể trên dữ liệu giả nằm ở Phụ lục 9 và không phải bằng chứng thị trường.
3. **VPBank có chỗ đứng thật, và khoảng trống chưa ai lấp.** Kênh website và quầy là nơi VPBank thay được nhà cung cấp hiện tại bằng EcomPay, MerchantQR, POS/SoftPOS, với biểu phí công khai từ 01/08/2026 [04 #31 – XÁC NHẬN]. VPBank tự nêu ưu tiên tăng CASA nhờ cải thiện giải pháp thanh toán, khi tỷ lệ CASA mới 14% [04 #36 – XÁC NHẬN], và đã ký hợp tác với Cục Thuế ngày 06/03/2026 để giúp hộ kinh doanh theo dõi doanh thu, dòng tiền qua tài khoản [R2 – XÁC NHẬN]. Phần mềm bán hàng hiện chỉ đối soát từng kênh, chưa thấy sản phẩm nào giải thích nguyên nhân và đề xuất hành động [03 – ĐỊNH TÍNH].

### 1.5. Phát biểu vấn đề

> Người bán hàng hóa nhỏ và vừa có bán online đang để một phần tiền bán hàng nằm ở hãng vận chuyển, sàn và cổng thanh toán – những bên trả tiền theo đợt, đã trừ phí và không kèm chi tiết từng đơn – nên họ không biết kịp thời khoản nào đang trễ, khoản nào bị trừ sai, khoản nào là tiền phải trả lại khách và khoản nào chỉ cần chờ.

---

## 2. Bối cảnh thị trường (chỉ số liệu ngoài, có nguồn và ngày)

Mục này chỉ dùng số đã qua kiểm chứng. Không có số nào lấy từ bộ dữ liệu giả.

### 2.1. Quy mô người bán

| Nhận định | Con số | Nguồn, ngày xuất bản | Nhãn |
|---|---|---|---|
| Doanh nghiệp hoạt động có kết quả sản xuất kinh doanh, cuối 2025 | **859.048 DN** (+2,4% so với 2024) | VietnamPlus dẫn Cục Thống kê, 13/07/2026 | [04 #2 – XÁC NHẬN] |
| Tỷ trọng doanh nghiệp nhỏ và vừa | Siêu nhỏ + nhỏ 93,7%; vừa 3,7%; cộng lại khoảng 97% (số cuối 2024, trên gần 839.000 DN) | Báo Pháp luật VN dẫn Sách trắng DN Việt Nam 2026, 10/10/2026; VCCI, 28/02/2025 | [04 #3 – XÁC NHẬN] |
| Cơ sở kinh tế (sơ bộ Tổng điều tra kinh tế 2026, số đến 31/12/2025) | Gần 6,3 triệu cơ sở; gần 5,3 triệu cơ sở sản xuất kinh doanh cá thể | VnEconomy dẫn Cục Thống kê, 13/07/2026 | [04 #1 – XÁC NHẬN]. Số sơ bộ; kết quả chính thức dự kiến 12/2026 |
| Hộ kinh doanh do ngành thuế quản lý | **Khoảng 3,83 triệu hộ** (10/2025). Nhóm 200 triệu–3 tỷ: 883.000 hộ; trên 3 tỷ: 39.000 hộ | VCCI đăng lại Thời báo Tài chính, 18/11/2025; VnBusiness dẫn Cục Thuế, 13/11/2025 | [04 #5 – XÁC NHẬN] |
| Hộ, cá nhân kinh doanh có doanh thu dưới 1 tỷ đồng/năm | Hơn 2,5 triệu | Báo Nhân Dân, 01/05/2026 | [04 #6 – XÁC NHẬN] |
| Tỷ lệ hộ có doanh thu trên 1 tỷ đồng/năm | Khoảng 20% (Bộ Tài chính, theo dữ liệu kê khai 6 tháng đầu 2026) | Doanh nghiệp Hội nhập, 30/07/2026; Vietstock dẫn VietNamNet, 28/07/2026 | [R2 – XÁC NHẬN] về tỷ lệ. Hai bài không nói rõ mẫu số là toàn bộ hộ hay hộ đã kê khai |
| Ước tính số hộ kinh doanh của VCCI | Khoảng 6,1 triệu hộ cuối 2025; 81,5% hộ giảm doanh thu | VCCI, 04/05/2026; Tiền Phong, 21/05/2026 | [04 #4 – XÁC NHẬN]. Là ước tính, không phải số thống kê chính thức |

**Đọc thế nào:** số "hộ kinh doanh" khác nhau tùy cách đếm: 5,3 triệu cơ sở cá thể (thống kê), 3,83 triệu hộ do thuế quản lý, 6,1 triệu (ước tính VCCI). Tài liệu này dùng 3,83 triệu khi nói về hộ có nghĩa vụ thuế. Nhóm hộ trên 1 tỷ là nhóm nhỏ (khoảng 1/5 theo Bộ Tài chính) nhưng có nghĩa vụ tuân thủ cao, nên là nhóm ưu tiên chứ không phải điều kiện vào phân khúc.

### 2.2. Thanh toán không dùng tiền mặt

| Nhận định | Con số | Nguồn, ngày xuất bản | Nhãn |
|---|---|---|---|
| Thanh toán không tiền mặt năm 2025 so với 2024 (số liệu NHNN) | +42,21% số lượng; +22,65% giá trị | VnEconomy, 02/02/2026; Diễn đàn Doanh nghiệp, 02/02/2026 | [04 #8 – XÁC NHẬN] |
| Riêng thanh toán QR năm 2025 | +50,94% số lượng; +124,06% giá trị | Như trên | [04 #8 – XÁC NHẬN] |
| VietQR 10 tháng đầu 2025 (NAPAS) | 3,6 tỷ giao dịch (+52%); 9,2 triệu tỷ đồng (+85%); gần 90 triệu tài khoản quét VietQR | NAPAS, 19/11/2025 và 21/11/2025 | [04 #9 – XÁC NHẬN] |
| Số máy POS cuối 3/2026 | 772.552 máy | Diễn đàn Doanh nghiệp dẫn NHNN, 05/05/2026 | [04 #10 – MỘT PHẦN], mới thấy 1 báo đưa |

**Ý nghĩa cho phân khúc:** tiền QR và chuyển khoản về tài khoản gần như ngay, nên ít "kẹt" ở bên thứ ba. Nỗi đau chính của QR và chuyển khoản là không gắn được tiền với đơn. Vì vậy cửa hàng chỉ bán tại quầy không thuộc phân khúc, còn VietQR và chuyển khoản trên website vẫn được làm sâu ở phần khớp tiền với đơn.

### 2.3. Thương mại điện tử, sàn và COD

| Nhận định | Con số | Nguồn, ngày xuất bản | Nhãn |
|---|---|---|---|
| Bán lẻ trực tuyến 2025 (Bộ Công Thương, Báo cáo thị trường nội địa) | Khoảng 32 tỷ USD, khoảng 12% tổng mức bán lẻ | Báo Đại biểu Nhân dân, 03/01/2026 | [04 #11 – XÁC NHẬN]. Cục TMĐT và Kinh tế số dùng số khoảng 31 tỷ USD vì đo phạm vi khác |
| TMĐT Việt Nam 2025 (e-Conomy SEA của Google, Temasek, Bain) | 25 tỷ USD (+17%) | VIR, 26/11/2025 | [04 #12 – XÁC NHẬN]. Cách đo khác dòng trên, không so trực tiếp |
| Doanh thu 4 sàn lớn 2025 (Metric) | **429,66 nghìn tỷ đồng** (+34,75%); Shopee 56,04%, TikTok Shop 41,31%; khoảng 600 nghìn shop | VnEconomy (tiếng Anh), 31/01/2026; Báo Đại biểu Nhân dân, 17/01/2026 | [04 #13 – XÁC NHẬN]. Metric ước tính từ dữ liệu bên ngoài, không phải số sàn công bố |
| TikTok Shop tăng phí với gian hàng thường | Hoa hồng từ 3–4% lên 10–12% (từ 18/07/2025); phí giao dịch 5%, sau đó lên 6% (từ 09/05/2026) | Tuổi Trẻ, 06/08/2025 (mốc 5% lên 6% theo ghi chú của file 04) | [04 #20 – XÁC NHẬN] |
| Shopee tăng phí xử lý giao dịch | Từ 4,91% lên 6% (5/2026) | VCCI, 23/05/2026 | [04 #19 – MỘT PHẦN]. Câu "tổng phí 30,5%" là lời kể của chủ shop, không dùng làm số |
| Tổng các khoản sàn trừ trên doanh thu đơn | Khoảng 25–32%, tùy nguồn | VCCI dẫn báo cáo SHS, 28/05/2026 | [04 #18 – MỘT PHẦN]. Mốc năm 2026 là dự báo; chưa đọc được bản gốc |
| Giao đồ ăn trực tuyến 2025 (Momentum Works) | GMV 2,1 tỷ USD; ShopeeFood 48%, GrabFood 48% | VnExpress International, 29/01/2026 | [04 #14 – XÁC NHẬN]. Thuộc hướng mở rộng giai đoạn 2 |

**COD vẫn phổ biến và đang giảm. Các nguồn vênh nhau rất xa tùy cách đo, nên tài liệu này không dùng một con số COD duy nhất.**

| Cách đo | Con số | Nguồn, ngày xuất bản | Nhãn |
|---|---|---|---|
| Theo số đơn mua trực tuyến | Khoảng 2/3 (67%) | PCMI, đăng 24/10/2024, cập nhật 11/2024; trang không ghi năm của số liệu | [04 #16 – MỘT PHẦN] |
| Tỷ trọng COD, số liệu năm 2022 | Hơn 80%; tỷ lệ trả hàng 15–20% | Cổng TTĐT Bộ Công Thương dẫn Allied Market Research, 15/03/2024 | [04 #15 – MỘT PHẦN]. Cũ, không dùng làm số hiện tại |
| Tỷ lệ người tiêu dùng TMĐT chọn trả tiền mặt khi nhận hàng | 77,5% | Phát biểu của Cục trưởng Cục TMĐT và Kinh tế số tại hội thảo ngày 14/06/2025. VnEconomy 14/06/2025; Tuổi Trẻ 15/06/2025; VietnamBiz 15/06/2025 | [R2 – XÁC NHẬN] về phát biểu. Không công bố khảo sát gốc; là tỷ lệ người chọn, không phải tỷ trọng giá trị |
| Theo giá trị chi tiêu TMĐT năm 2025 (Worldpay Global Payments Report 2026) | Khoảng 16%, dự báo còn 12% năm 2030 | CafeF đăng lại Thời báo Ngân hàng, 25/11/2026; Fintech Singapore, 03/04/2026 | [R2 – MỘT PHẦN]. Hai nguồn thứ cấp khớp nhau, chưa đọc được báo cáo gốc |

**Đọc thế nào:** tính theo người mua thì COD còn rất phổ biến; tính theo giá trị thì thấp hơn nhiều và đang giảm. Vì vậy nhóm **không** tính quy mô thị trường bằng tỷ lệ COD (mục 3), và **không** hứa VPBank sẽ "chuyển COD sang trả trước" (mục 7.2). Phân khúc được định nghĩa bằng "có bên giữ tiền hộ" (COD **hoặc** sàn), nên không phụ thuộc riêng vào COD.

### 2.4. Pháp lý 2025–2026 liên quan đến người bán và đối soát

| Văn bản | Nội dung liên quan | Hiệu lực | Nguồn, ngày xuất bản | Nhãn |
|---|---|---|---|---|
| Nghị quyết 198/2025/QH15 | Bỏ thuế khoán với hộ, cá nhân kinh doanh | 01/01/2026 | VCCI, 19/05/2025; LuatVietnam, 21/05/2025 | [04 #23 – XÁC NHẬN] |
| NĐ 141/2026/NĐ-CP (sửa NĐ 68/2026) | Nâng ngưỡng miễn thuế GTGT, TNCN lên 1 tỷ đồng/năm; hộ trên 1 tỷ phải dùng hóa đơn điện tử có mã hoặc hóa đơn khởi tạo từ máy tính tiền | Áp dụng từ 01/01/2026 (ban hành 29/04/2026) | Báo Nhân Dân, 29/04/2026; Tạp chí Công Thương, 01/05/2026 | [04 #24 – XÁC NHẬN] |
| NĐ 254/2026/NĐ-CP (kèm TT 91/2026/TT-BTC) | Khung mới về hóa đơn, chứng từ điện tử, thay thế NĐ 123/2020 và các nghị định sửa đổi trước đó | 01/07/2026 (ban hành 30/06/2026) | EY Việt Nam, 16/07/2026 | Căn cứ cập nhật theo [04 #25]. Đây là căn cứ hóa đơn điện tử hiện hành, thay cho nghị định năm 2025 đã hết hiệu lực |
| TT 25/2025/TT-NHNN | Tài khoản ngân hàng của hộ kinh doanh phải mang đúng tên hộ đã đăng ký | 01/03/2026 | Cổng TTĐT tỉnh Hà Tĩnh, 03/02/2026 | [04 #26 – XÁC NHẬN] |
| TT 18/2026/TT-BTC, đã sửa bởi TT 50/2026/TT-BTC (13/05/2026) | Hộ, cá nhân kinh doanh thông báo với cơ quan thuế các tài khoản ngân hàng, ví điện tử dùng cho kinh doanh (mẫu 01/BK-STK) | Hạn đầu 20/04/2026; nay chủ yếu là báo lại khi đổi tài khoản | LuatVietnam, 16/04/2026 | [04 #27 – XÁC NHẬN] |
| NĐ 117/2025/NĐ-CP và các văn bản sửa đổi | Sàn có chức năng thanh toán khấu trừ, nộp thuế thay hộ, cá nhân bán hàng (hàng hóa: GTGT 1%, TNCN 0,5%) | 01/07/2025 | VCCI, 13/06/2025; EY Việt Nam, 19/06/2025 | [04 #22 – XÁC NHẬN]. Có thể đã được điều chỉnh năm 2026 với hộ dưới 1 tỷ; chưa đọc văn bản sửa đổi |
| Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 | Ba mức phạt: tới 5% doanh thu năm trước với vi phạm chuyển dữ liệu ra nước ngoài; tới 10 lần khoản thu trái phép với mua bán dữ liệu; tối đa 3 tỷ đồng với vi phạm khác | 01/01/2026 | VCCI, 15/01/2026; VnEconomy, 26/06/2025 | [04 #28 – MỘT PHẦN] (đã sửa cách hiểu mức phạt theo file 04) |
| NĐ 330/2026/NĐ-CP | Xử phạt vi phạm hành chính về an ninh mạng và bảo vệ dữ liệu cá nhân | 19/08/2026 | Cổng TTĐT Bộ Tư pháp; EY Việt Nam | [04 #29 – XÁC NHẬN] |
| TT 15/2024/TT-NHNN (đã sửa đổi bởi TT 30/2025/TT-NHNN và TT 21/2026/TT-NHNN) | Khách hàng có ít nhất 60 ngày để yêu cầu tra soát; khiếu nại xử lý không quá 30 ngày | Bản gốc năm 2024 | LuatVietnam, 17/10/2024 | [04 #30 – MỘT PHẦN]. Cần đối chiếu văn bản hợp nhất trước khi chốt |

**Hàm ý:**
1. Từ 2026, hộ kinh doanh phải minh bạch dòng tiền qua tài khoản đúng tên hộ, đã khai báo với cơ quan thuế. Đây là lý do pháp lý để hộ gom tiền về một "tài khoản kinh doanh chính" và cần đối chiếu tiền về với doanh thu.
2. Với công ty, không có quy định tương tự buộc đổi tài khoản. Lý do để công ty chuyển tài khoản nhận tiền về VPBank phải đến từ giá trị của sản phẩm (mục 7.4).
3. Dữ liệu đơn hàng có tên, số điện thoại người mua, nên phải che trước khi đưa vào AI, log hay video [ĐỀ BÀI; 04 #28, #29].
4. Thời hạn tra soát là mốc thật: chênh lệch phải được phát hiện và có hồ sơ trong vài ngày, không đợi cuối tháng [04 #30].

### 2.5. VPBank, đối thủ và khoảng trống

**VPBank (số đã kiểm chứng):**

| Nhận định | Con số | Nguồn, ngày xuất bản | Nhãn |
|---|---|---|---|
| Khách hàng SME của VPBank cuối 2025 | Khoảng 200.000 DN; số khách hàng tăng 30% | VPBank, Báo cáo thường niên 2025 (PDF 30/03/2026); Tạp chí Tòa án nhân dân, 16/04/2026 | [04 #33 – XÁC NHẬN] |
| VPBank NEOBiz | Hơn 100.000 DN dùng; 10,8 triệu giao dịch năm 2025 | CafeF, 15/11/2025; VPBank BCTN 2025 | [04 #34 – XÁC NHẬN] |
| CASA và ưu tiên chiến lược (2Q26) | CASA 103 nghìn tỷ đồng; tỷ lệ CASA 14%; dư nợ hộ kinh doanh +17,4% từ đầu năm; câu nguyên văn: "driving sustainable CASA growth through ecosystem synergies and enhancement of payment solutions" | VPBank, Performance Pack 2Q26 (7/2026) | [04 #36 – XÁC NHẬN] |
| Shop Thịnh Vượng (kênh tiếp cận hộ kinh doanh) | Gần 300 nghìn người dùng (7/2026) | VnExpress, 03/07/2026 (VPBank tự công bố) | [04 #35 – MỘT PHẦN] |
| VPBank ký hợp tác với Cục Thuế để hỗ trợ hộ kinh doanh | Ký ngày 06/03/2026; giải pháp "all-in-one": theo dõi doanh thu và dòng tiền qua tài khoản, quản lý bán hàng, hóa đơn điện tử, kê khai thuế; nhắm tới "hơn 5,4 triệu hộ kinh doanh" | Tạp chí Luật sư Việt Nam, 09/03/2026; Dân trí, 09/03/2026 | [R2 – XÁC NHẬN]. 5,4 triệu là thị trường VPBank nhắm tới, không phải số khách hàng |
| Biểu phí dịch vụ chấp nhận thanh toán | Chi tiết ở mục 7.1 | VPBank, hiệu lực 01/08/2026 (thông báo 24/07/2026) | [04 #31 – XÁC NHẬN], chưa VAT |

**Đối thủ (số đã kiểm chứng):**

| Nhận định | Con số | Nguồn, ngày xuất bản | Nhãn |
|---|---|---|---|
| Techcombank phục vụ hộ kinh doanh | Hơn 2,3 triệu hộ (BCTN 2025). Techcombank tự công bố hơn 2,5 triệu vào 8/2026 | Techcombank, BCTN 2025; Dân trí, 28/08/2026 | [04 #37 – MỘT PHẦN] |
| KiotViet | Hơn 300.000 nhà kinh doanh | NAPAS (tiếng Anh), 05/08/2026, dẫn số KiotViet tự công bố | [04 #38 – XÁC NHẬN] |
| Sapo | Hơn 230.000 nhà bán hàng | Trang giới thiệu của Sapo, không ghi ngày | [04 #39 – MỘT PHẦN], số tự công bố |

**Khoảng trống (mô tả định tính) [03 – ĐỊNH TÍNH]:**

| Nhóm đối thủ | Làm được (theo tài liệu đã đọc) | Chưa thấy làm |
|---|---|---|
| Phần mềm bán hàng: KiotViet, Sapo, MISA eShop, Haravan, Nhanh.vn | Nhập file đối soát của sàn; theo dõi công nợ COD với hãng vận chuyển; xác nhận QR | Giải thích nguyên nhân chênh lệch; đề xuất hành động. Còn nhiều bước làm tay (nhập file, tự tạo phiếu thu) |
| Công cụ xác nhận chuyển khoản: payOS/Casso, SePay, Tingee | Khớp chuyển khoản với đơn bằng QR động, tài khoản ảo, webhook | Tiền sàn, COD, phí thẻ |
| App ngân hàng cho hộ: Techcombank, MB, VietinBank, BIDV, ACB, TPBank; VPBank Shop Thịnh Vượng | QR, loa báo tiền, sổ thu chi, hóa đơn điện tử, kê khai thuế, cảnh báo dòng tiền | Đối soát với sàn, COD hay app giao đồ ăn |

**Kết luận khoảng trống:** chưa tìm thấy sản phẩm nào ở Việt Nam làm cùng lúc 3 việc: (a) đối soát các kênh có bên thứ ba giữ tiền, (b) chỉ ra nguyên nhân, (c) đề xuất hành động có người duyệt. "Chưa tìm thấy" không có nghĩa là chắc chắn không có (xem rủi ro ở mục 8). Cách định vị: **lớp phân tích đặt trên phần mềm bán hàng và sao kê ngân hàng**, không thay KiotViet hay Sapo.

---
## 3. Quy mô thị trường (TAM / SAM)

### 3.1. Số chính (chỉ số XÁC NHẬN, không nhân với giả định)

- **859.048 doanh nghiệp** hoạt động có kết quả sản xuất kinh doanh cuối 2025, khoảng 97% là doanh nghiệp nhỏ và vừa [04 #2, #3 – XÁC NHẬN].
- **Khoảng 3,83 triệu hộ kinh doanh** do ngành thuế quản lý (10/2025) [04 #5 – XÁC NHẬN].
- **429,66 nghìn tỷ đồng** doanh thu qua 4 sàn lớn năm 2025. Toàn bộ số tiền này đi qua ví sàn trước khi về người bán [04 #13 – XÁC NHẬN].
- **Khoảng 200.000 khách hàng SME** của VPBank cuối 2025 [04 #33 – XÁC NHẬN].

TAM và SAM bên dưới đều là **[SUY LUẬN + GIẢ ĐỊNH]**, viết thành khoảng thấp / cơ sở / cao. Khi đưa lên slide phải ghi kèm giả định.

### 3.2. Đầu vào

| Mã | Đầu vào | Thấp | Cơ sở | Cao | Loại | Nguồn, hoặc cách kiểm chứng giả định |
|---|---|---|---|---|---|---|
| a | Doanh nghiệp hoạt động có kết quả SXKD, cuối 2025 | 859.048 | 859.048 | 859.048 | [NGUỒN] | [04 #2 – XÁC NHẬN] |
| b | Tỷ trọng doanh nghiệp nhỏ và vừa | 97% | 97% | 97% | [NGUỒN] | [04 #3 – XÁC NHẬN]. Số cuối 2024 áp lên số cuối 2025; chấp nhận vì tỷ trọng này ít thay đổi |
| c | Trong DN nhỏ và vừa, tỷ lệ **bán hàng hóa** cho người mua cuối (bán lẻ, bán buôn hàng tiêu dùng) | 20% | 30% | 40% | **[GIẢ ĐỊNH]** | Kiểm chứng bằng kết quả chính thức Tổng điều tra kinh tế 2026 phân theo ngành (dự kiến 12/2026), hoặc Sách trắng DN 2026, ngành bán buôn và bán lẻ |
| d | Trong nhóm c, tỷ lệ có kênh online tự vận hành **và** có COD hoặc sàn | 15% | 25% | 40% | **[GIẢ ĐỊNH]** | Phỏng vấn nhanh 10–20 người bán trước 20/12/2026; hỏi cán bộ quản lý khách hàng (RM) của VPBank tỷ lệ khách SME có tiền về từ hãng vận chuyển hoặc sàn trên sao kê |
| e | Hộ kinh doanh do ngành thuế quản lý | 3,83 triệu | 3,83 triệu | 3,83 triệu | [NGUỒN] | [04 #5 – XÁC NHẬN] |
| f | Trong số hộ, tỷ lệ bán hàng hóa **và** có kênh online tự vận hành **và** có COD hoặc sàn | 3% | 6% | 10% | **[GIẢ ĐỊNH]** | Như d. Thêm: hỏi VPBank tỷ lệ người dùng Shop Thịnh Vượng có tiền về từ hãng vận chuyển hoặc sàn (dữ liệu nội bộ) |
| g | Tỷ lệ hộ có doanh thu trên 1 tỷ đồng/năm. **Chỉ dùng để tính nhóm ưu tiên, không dùng để loại** | 20% | 20% | 20% | [NGUỒN] | [R2 – XÁC NHẬN]. Mẫu số chưa rõ. Giả định thêm: tỷ lệ này như nhau ở hộ bán online và hộ không bán online (thực tế có thể cao hơn ở hộ bán online) |
| h | Khách hàng SME của VPBank | 200.000 | 200.000 | 200.000 | [NGUỒN] | [04 #33 – XÁC NHẬN] |
| i | Người dùng Shop Thịnh Vượng, dùng làm đại diện cho số hộ VPBank chạm được | 300.000 | 300.000 | 300.000 | [NGUỒN] | [04 #35 – MỘT PHẦN]. Số VPBank tự công bố, có thể khác cách đếm; có thể gồm cả cá nhân chưa đăng ký |

### 3.3. Phép tính [SUY LUẬN + GIẢ ĐỊNH]

**TAM: số người bán thuộc phân khúc trên cả nước**

| Thành phần | Công thức | Thấp | Cơ sở | Cao |
|---|---|---|---|---|
| Công ty | a × b × c × d | 859.048 × 97% × 20% × 15% ≈ **25.000** | × 30% × 25% ≈ **62.500** | × 40% × 40% ≈ **133.300** |
| Hộ kinh doanh | e × f | 3,83 triệu × 3% ≈ **114.900** | × 6% ≈ **229.800** | × 10% ≈ **383.000** |
| **TAM** | | **≈ 140.000** | **≈ 292.000** | **≈ 516.000** |
| Trong đó: hộ thuộc nhóm ưu tiên (trên 1 tỷ) | hộ × g | ≈ 23.000 | ≈ 46.000 | ≈ 77.000 |

**SAM: người bán thuộc phân khúc đang là khách hàng VPBank, chạm được qua kênh sẵn có (RM, NEOBiz, Shop Thịnh Vượng)**

| Thành phần | Công thức | Thấp | Cơ sở | Cao |
|---|---|---|---|---|
| Công ty | h × c × d | 200.000 × 20% × 15% = **6.000** | × 30% × 25% = **15.000** | × 40% × 40% = **32.000** |
| Hộ kinh doanh | i × f | 300.000 × 3% = **9.000** | × 6% = **18.000** | × 10% = **30.000** |
| **SAM** | | **≈ 15.000** | **≈ 33.000** | **≈ 62.000** |

Ghi chú: chưa trừ phần trùng giữa hai tập; chưa tính người bán chưa là khách VPBank nhưng có thể chạm được qua đối tác phần mềm (KiotViet, Sapo). Phần này để giai đoạn mở rộng.

**Tiền đi qua bên thứ ba (bối cảnh, không phải tiền thất thoát):** riêng 4 sàn lớn đã có 429,66 nghìn tỷ đồng đi qua ví sàn năm 2025 [04 #13]. Con số này gồm cả người bán nằm ngoài phân khúc (chỉ bán trên sàn, gian hàng Mall), nên chỉ là **mức trần** của phần tiền sàn. Phần tiền COD qua hãng vận chuyển chưa có số theo giá trị đủ tin cậy (mục 2.3), nên **không cộng vào**. Để thấy độ lớn: mỗi 0,1% chênh lệch không được phát hiện trên 429,66 nghìn tỷ đồng tương đương khoảng 430 tỷ đồng/năm [SUY LUẬN, chỉ minh họa, không phải ước tính thất thoát].

### 3.4. Số người bán dùng sản phẩm theo tham số Phụ lục B (không phải dự báo thị trường)

Chỉ dùng trong slide ROI. Áp tỷ lệ khách hàng sử dụng mặc định của đề bài (năm 1: 20%, năm 2: 50%, năm 3: 80%) [ĐỀ BÀI, Phụ lục B] lên ba mức SAM. Slide phải ghi: "tham số đề bài, không phải dự báo thị trường".

| Năm | SAM thấp (15.000) | SAM cơ sở (33.000) | SAM cao (62.000) |
|---|---|---|---|
| Năm 1 (20%) | 3.000 | 6.600 | 12.400 |
| Năm 2 (50%) | 7.500 | 16.500 | 31.000 |
| Năm 3 (80%) | 12.000 | 26.400 | 49.600 |

### 3.5. Giới hạn của phần quy mô

- Ba giả định c, d, f quyết định toàn bộ TAM và SAM; mức cao gấp khoảng 3,7 đến 4,1 lần mức thấp. Trước 20/12/2026, nhóm ưu tiên kiểm d và f bằng phỏng vấn nhanh (mục 8.1).
- Không dùng bất kỳ tỷ lệ nào đếm trên bộ dữ liệu giả để thay cho c, d, f.
- Không dùng số shop trên sàn hay số người bán video để "kiểm chứng" TAM. Đó là nhóm khác, gồm cả người chỉ bán trên sàn mà mục 1.2 đã loại.

---

## 4. Bảng chấm điểm cuối và lý do loại

### 4.1. Tiêu chí (giữ như vòng 1)

Nỗi đau thất thoát và đối soát 25%; Bằng chứng thị trường có ngày 20%; Khớp demo 20% (chấm theo danh mục phủ, mục 4.2); Giá trị cho VPBank 20%; Khả thi MVP trước 23/12 15%. Điểm từ 1 (thấp) đến 5 (cao).

### 4.2. "Khớp demo" chấm theo danh mục phủ, không theo tỷ trọng tiền

| Hạng mục phải phủ | C\*\* có phủ không |
|---|---|
| ORD-00047, MCH-018: tiền COD đang rủi ro | Có. Nhóm "tiền nằm ở bên thứ ba" |
| ORD-00373, MCH-011: tiền của khách | Có. Nhóm "tiền của khách", ưu tiên 1 |
| ORD-02186, MCH-018: không mất, đừng đòi | Có. IN_TRANSIT, ca "không làm gì" |
| Màn hình tổng quan và đề xuất kênh MCH-018, kèm phương án VPBank | Có. Phương án cho cả quầy và web (7.3) |
| Màn hình tổng quan và đề xuất kênh MCH-011, kèm phương án VPBank | Có. Phương án cho web; sàn ghi "ngân hàng chỉ hỗ trợ bằng chứng" (7.3) |
| Tình huống 4 thể hiện phân khúc | Có. ORD-01646 của hộ MCH-030, cửa hàng thuộc phân khúc (9.1, 9.3) |

### 4.3. Bảng điểm (dùng nguyên điểm của trọng tài vòng 1)

| Ứng viên | Nỗi đau (25%) | Bằng chứng (20%) | Khớp demo (20%) | VPBank (20%) | MVP (15%) | **Tổng** | Kết luận |
|---|---|---|---|---|---|---|---|
| A. Hộ kinh doanh bán tại quầy | 2 | 4 | 1 | 4 | 4 | **2,90** | Loại |
| B. SME đa kênh online, không trọng tâm COD | 4 | 4 | 2 | 2 | 3 | **3,05** | Loại |
| C. Shop online có COD (viết nguyên văn) | 4 | 2 | 3 | 3 | 4 | **3,20** | Gộp vào C\* |
| C\*. Bản vòng 1 của bên đề xuất | 4 | 3 | 4 | 3 | 4 | **3,60** | Thay bằng C\*\* |
| D. Người bán omnichannel từ 3 kênh (viết nguyên văn) | 4 | 3 | 2 | 4 | 2 | **3,10** | Loại |
| D sửa (từ 3 kênh thu tiền, bỏ chữ "nhỏ") | 4 | 4 | 3 | 4 | 3 | **3,65** | Đóng lại |
| E. Quán ăn đa kênh (quầy + app giao đồ ăn) | 4 | 3 | 1 | 3 | 4 | **3,00** | Loại; hướng giai đoạn 2 |
| **C\*\*. Bản cuối (tài liệu này)** | **4** | **4** | **5** | **4** | **4** | **4,20** | **Chọn** (điểm có điều kiện: V1–V6 phải đạt) |

Cách tính C\*\*: 4×0,25 + 4×0,20 + 5×0,20 + 4×0,20 + 4×0,15 = 1,00 + 0,80 + 1,00 + 0,80 + 0,60 = **4,20**.

**Lý do loại từng ứng viên:**
- **A:** không phủ được 2 cửa hàng demo bắt buộc, vốn là công ty có website và COD.
- **B:** buộc phải bán trên sàn, nên loại MCH-018; không giải thích được vì sao tình huống bắt buộc 1 là đơn COD.
- **C nguyên văn:** câu chữ mơ hồ (hiểu chặt thì loại cả 2 cửa hàng demo, hiểu rộng thì chính là C\*). Đã gộp.
- **C\*:** dấu hiệu nhận biết không phân biệt được ai, quy mô thị trường dùng số bị loại, tình huống 4 dùng cửa hàng nằm ngoài định nghĩa. Đã thay bằng C\*\*.
- **D nguyên văn:** chữ "công ty nhỏ" loại MCH-011 (công ty vừa); điều kiện "quầy + web + sàn" loại MCH-018 (không bán sàn).
- **D sửa (ứng viên thách đấu):** đóng lại vì không đạt 2 điều kiện trọng tài đặt ra. (a) Dấu hiệu "từ 3 kênh thu tiền" không phân biệt được người bán: ngoài đời, quán nào nhận QR, một ví và chuyển khoản cũng đạt; trên dữ liệu giả, mọi cửa hàng đều đạt (Phụ lục 9.1). (b) Phần giá trị VPBank cao hơn của D sửa dựa vào kênh quầy, mà MCH-011 không có quầy, nên không thể nâng giá trị VPBank mà không làm giảm độ khớp demo. Các phần tốt của D sửa đã được nhập vào C\*\* làm phần phụ: theo dõi hạn tranh chấp thẻ, MerchantQR và SoftPOS tại quầy, persona chủ hộ.
- **E:** không phủ 2 cửa hàng demo. Giữ làm hướng mở rộng giai đoạn 2.

**C\*\* khác D sửa ở 2 điểm thật:** (1) dấu hiệu nhận biết "có ít nhất 1 hãng COD hoặc 1 sàn trả tiền theo đợt" phân biệt được người bán, còn "từ 3 kênh thu tiền" thì không; (2) trọng tâm đặt theo loại chênh lệch (tiền ở bên thứ ba và tiền của khách), nên giải thích được vì sao 3 tình huống bắt buộc đều rơi vào đó.

### 4.4. Độ nhạy (theo trọng tài)

- Nếu việc V3 (giá trị VPBank) không thuyết phục, C\*\* còn 4,00. Nếu V5 (tình huống 4) không đạt, còn 4,00. Nếu cả hai không đạt, còn 3,80. Nếu thêm V2 (thị trường) không đạt, còn 3,60.
- Trong mọi trường hợp trên, C\*\* không thua D sửa (3,65) về điểm. **Rủi ro thật là mất điểm BA (30%)** nếu V2 và V4 không đạt. Vì vậy mục 2, 3 và 9 được làm kỹ nhất.
- Luật hòa (chênh dưới 0,3 điểm thì chọn phạm vi hẹp hơn) vẫn áp dụng; C\*\* hẹp hơn D sửa.

### 4.5. Vì sao khác khuyến nghị của 3 file nghiên cứu

Cả 3 file nghiên cứu (01, 02, 03) khuyến nghị nhóm bán đa kênh; file 01 xếp ưu tiên 1 là hộ và doanh nghiệp siêu nhỏ ngành ăn uống bán tại quầy và qua app giao đồ ăn. Nhóm chọn khác vì 3 lý do: (1) ưu tiên 1 của file 01 không phủ được 2 cửa hàng demo bắt buộc, vốn là công ty bán hàng hóa có website và COD; (2) chính file 03 ghi rằng lựa chọn ngành "còn phụ thuộc bộ dữ liệu của đề bài"; (3) nỗi đau COD được chính đề bài nêu: hãng vận chuyển không phải trung gian thanh toán được cấp phép, cần cảnh báo sớm. C\*\* vẫn giữ tinh thần "đa kênh, tiền đi qua bên thứ ba" của file 02, chỉ thu hẹp lại bằng điều kiện "có bên giữ tiền hộ trả theo đợt".

---

## 5. Persona (nhân vật giả định)

Hai persona dưới đây là **nhân vật giả định**, ghép từ nghiên cứu ở mục 2. Mọi thông tin về doanh nghiệp của họ là [GIẢ ĐỊNH], trừ chỗ có ghi nguồn.

### 5.1. Persona 1 – Chị Hạnh, chủ công ty nhỏ bán online kèm COD (nhân vật giả định)

- **Hồ sơ:** 38 tuổi, đồng sở hữu một công ty TNHH nhỏ bán thực phẩm khô và đồ dùng nhà bếp. Có một cửa hàng nhỏ, nhưng phần lớn đơn đến từ website và fanpage, giao COD qua 3 hãng vận chuyển. Khách trên web trả bằng thẻ, ví, QR qua cổng thanh toán hoặc chuyển khoản [GIẢ ĐỊNH].
- **Ai đối soát:** một kế toán làm bán thời gian, đối chiếu bằng Excel mỗi tuần, mất khoảng 6 giờ/tuần [ĐỀ BÀI, Phụ lục B].
- **Tài khoản nhận tiền:** ở một ngân hàng khác VPBank [GIẢ ĐỊNH, để thể hiện bài toán CASA với công ty].
- **Nỗi lo:** (1) tiền COD "treo" ở hãng mà không ai nhắc; (2) khách bị trừ tiền 2 lần ở cổng thanh toán rồi phàn nàn; (3) tiền cổng thanh toán về một cục, không biết đã trừ đúng phí chưa.
- **Điều chị cần:** mỗi sáng thấy danh sách việc theo đúng thứ tự: tiền của khách → tiền đang kẹt quá hạn → khoản bị trừ sai → khoản chỉ cần chờ.
- **Trong demo:** gần với MCH-018 (công ty nhỏ, quầy và web, có COD).

| Mã | User story | Tiêu chí nghiệm thu |
|---|---|---|
| US-01 | Là kế toán, tôi muốn biết mỗi vận đơn COD đã quá hạn nộp tiền chưa và cần đòi bao nhiêu, để gửi yêu cầu đúng hãng | (1) Ngày dự kiến = ngày đặt hàng (nếu sau giờ chốt hoặc rơi vào ngày nghỉ thì tính từ ngày làm việc kế tiếp) + 7 ngày làm việc [ĐỀ BÀI, Phụ lục A]. (2) Chỉ báo "quá hạn" khi ngày chốt muộn hơn ngày dự kiến cộng 1 ngày làm việc ân hạn. (3) Số cần đòi = tiền COD − phí hãng theo hợp đồng. (4) Agent soạn yêu cầu; chỉ chuyển đi sau khi 1 người duyệt có tên bấm duyệt (2 người nếu trên 1.000.000đ) |
| US-02 | Là chủ cửa hàng, tôi muốn thấy ngay đơn nào khách bị trừ tiền 2 lần, để hoàn trước khi khách khiếu nại | (1) Ca "tiền của khách" luôn đứng đầu danh sách. (2) Phát hiện dựa trên 2 giao dịch thành công cùng đơn, cùng số tiền, mã giao dịch cổng khác nhau; không dựa vào nội dung mô tả. (3) Đề xuất hoàn kèm bút toán ghi nhận khoản phải trả, nên cần người duyệt thứ hai |
| US-03 (ca "không làm gì") | Là kế toán, tôi muốn agent nói rõ khoản COD nào chỉ đang trên đường về, để tôi không đòi nhầm | (1) Khoản còn trong hạn cộng ân hạn có nhãn "Chờ – không cần làm gì", không có nút khiếu nại. (2) Hiện ngày sẽ kiểm tra lại. (3) Không tính vào "tiền đang rủi ro" |

### 5.2. Persona 2 – Anh Dũng, chủ hộ kinh doanh không có kế toán (nhân vật giả định)

- **Hồ sơ:** 32 tuổi, chủ một hộ kinh doanh có đăng ký, bán phụ kiện điện thoại và đồ điện gia dụng nhỏ qua website và 2 sàn. Đơn website giao COD qua 2 hãng vận chuyển. Không có kế toán, tự ghi sổ buổi tối. Vợ anh phụ đóng gói và cùng đăng ký làm người duyệt [GIẢ ĐỊNH].
- **Bối cảnh pháp lý:** từ 2026 không còn thuế khoán [04 #23]; tài khoản phải mang đúng tên hộ từ 01/03/2026 [04 #26]; phải báo với cơ quan thuế các tài khoản, ví dùng cho kinh doanh [04 #27]; nếu doanh thu vượt 1 tỷ đồng/năm phải dùng hóa đơn điện tử [04 #24]; trên đơn sàn, sàn đã khấu trừ thuế thay [04 #22].
- **Nỗi lo:** (1) không biết hãng vận chuyển còn giữ bao nhiêu tiền của mình; (2) sàn trả về ít hơn giá bán, không biết khoản nào là phí đúng, khoản nào bị trừ sai; (3) sợ tiền về tài khoản lệch với doanh thu khai thuế.
- **Điều anh cần:** "kiểm tra đơn giản, đáng tin, không cần kế toán" [ĐỀ BÀI, mục 3]. Mỗi sáng mở điện thoại thấy hôm nay có mấy việc, bao nhiêu tiền, việc nào chỉ cần chờ.
- **Trong demo:** gần với MCH-030 (hộ kinh doanh, web và 2 sàn, có COD), dùng cho tình huống 4.

| Mã | User story | Tiêu chí nghiệm thu |
|---|---|---|
| US-04 | Là chủ hộ không có kế toán, mỗi sáng tôi muốn thấy hôm nay có mấy việc, tổng bao nhiêu tiền, việc nào chỉ cần chờ | (1) Màn hình đầu chỉ có 3 khối: "Cần làm", "Đang chờ – chưa tới hạn", "Đã khớp". (2) Mỗi việc ghi số tiền, bên đang giữ tiền, hạn, việc cần làm, bằng một câu tiếng Việt không có thuật ngữ kế toán. (3) Khoản còn trong hạn không bao giờ nằm ở khối "Cần làm". (4) Mọi con số bấm vào được để xem dòng dữ liệu gốc |
| US-05 | Là chủ hộ, khi hãng vận chuyển giữ một khoản COD lớn đã quá hạn, tôi muốn có sẵn yêu cầu đòi tiền kèm bằng chứng | (1) Số cần đòi = tiền COD − phí hãng. (2) Trên 1.000.000đ: hiện "cần 2 người duyệt có tên"; chưa đủ 2 người thì không gửi. (3) Gói bằng chứng gồm mã vận đơn, ngày giao, số tiền hãng đã thu, hạn nộp; không có tên, số điện thoại người mua |
| US-06 | Là chủ hộ, khi sàn trả thiếu, tôi muốn biết khoản trừ nào đúng hợp đồng, khoản nào sai | (1) Tách từng dòng của đợt trả tiền theo loại dòng (tiền hàng, hoa hồng, phí thanh toán, khấu trừ, phạt). (2) So mỗi dòng với hợp đồng có hiệu lực tại ngày giao dịch. (3) Dòng phạt giao trễ chỉ bị coi là sai khi giờ giao thực tế không muộn hơn hạn cam kết. (4) Các khoản đúng hợp đồng ghi "không phải thất thoát" |

**Người duyệt thứ hai với hộ kinh doanh [GIẢ ĐỊNH thiết kế]:** khi đăng ký, hộ khai ít nhất 2 người duyệt có tên (ví dụ chủ hộ và một người thân, hoặc kế toán dịch vụ). Nếu chỉ có 1 người, mọi hành động cần 2 người duyệt sẽ dừng ở trạng thái "chờ người duyệt thứ hai". Agent không bỏ qua bước này.

---

## 6. Kênh trong và ngoài phạm vi MVP, thứ tự ưu tiên

**Nguyên tắc:** engine vẫn tính số tiền được nhận theo hợp đồng và ngày tiền về cho **đủ 2.400 đơn**, vì giám khảo chấm "chạy trọn quy trình trên mọi đơn" [ĐỀ BÀI, mục C]. Phạm vi dưới đây chỉ quyết định độ sâu: phần nào có quy tắc điều tra riêng, kịch bản hành động riêng và màn hình làm kỹ.

### 6.1. Theo kênh

| Kênh | Mức | Làm gì | Lý do |
|---|---|---|---|
| COD qua hãng vận chuyển | **Sâu** | Theo dõi hạn nộp tiền từng vận đơn; tính số cần đòi sau phí hãng; tách "quá hạn" khỏi "đang trên đường về"; soạn yêu cầu kèm bằng chứng | Hãng vận chuyển không phải trung gian thanh toán được cấp phép, cần cảnh báo sớm [ĐỀ BÀI]. Tình huống bắt buộc 1 là đơn COD [ĐỀ BÀI, mục 7] |
| Sàn TMĐT | **Sâu** | Tách từng dòng của đợt trả tiền; so với hợp đồng theo ngày hiệu lực; phân biệt khoản trừ đúng và sai bằng loại dòng và mốc thời gian | Sàn trừ phí, thuế trước khi trả; phí đổi nhiều lần [04 #18–#20, #22]. Theo đề bài, rủi ro chính ở sàn là phí đổi theo chính sách, hàng hoàn, COD chưa trả |
| Thanh toán trên website: cổng thẻ, ví, QR cổng, VietQR, chuyển khoản | **Sâu** | Phát hiện thu 2 lần, đơn hủy chưa hoàn; khớp đợt quyết toán với từng giao dịch; khớp chuyển khoản không có mã đơn | Tiền của khách phải xử lý trước [ĐỀ BÀI]. Đây cũng là chỗ VPBank thay được bằng EcomPay, MerchantQR [04 #31] |
| Thẻ, QR, ví tại quầy | **Cơ bản**, có thêm theo dõi hạn tranh chấp thẻ | Tính tiền và ngày tiền về; gắn mã nguyên nhân; đề xuất hành động chuẩn; **đếm ngược hạn phản hồi tranh chấp thẻ** | Với thẻ, ngân hàng là bên chấp nhận thanh toán và tự xử lý tranh chấp; trễ hạn phản hồi là mất tiền [ĐỀ BÀI]. Quầy là kênh phụ của phân khúc |
| App giao đồ ăn | **Cơ bản** | Dùng chung công thức hợp đồng | Không thuộc phân khúc chính; hướng mở rộng giai đoạn 2 |
| Tiền mặt | **Ngoài đối soát sâu** | Chỉ hiện chênh két theo ngày, ghi rõ "chưa đối soát" | Xem 6.2 |

### 6.2. Vì sao để tiền mặt ngoài đối soát sâu

1. **Đề bài cho phép** bỏ tiền mặt khỏi MVP nếu giải thích lý do [ĐỀ BÀI, ghi chú nghiệp vụ].
2. **Không có bên thứ ba trả tiền về** để đối chiếu. Chênh két thường do tiền lẻ đầu ca hoặc nộp trễ [ĐỀ BÀI]; đây là việc kiểm quỹ tại cửa hàng, không phải bài toán "tiền nằm ở bên thứ ba" của phân khúc.
3. **Chống rửa tiền cần quy trình riêng.** Nộp tiền mặt lớn hoặc chia nhỏ bất thường là tín hiệu chống rửa tiền [ĐỀ BÀI]. Làm đúng cần quy trình và thẩm quyền riêng của ngân hàng, không nên để một agent hỗ trợ người bán tự kết luận.

### 6.3. Thứ tự ưu tiên xử lý và quy tắc bảo vệ người dùng

| Ưu tiên | Nhóm | Mã nguyên nhân | Đơn demo |
|---|---|---|---|
| 1 | **Tiền của khách** | DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED | ORD-00373 |
| 2 | **Tiền ở bên thứ ba đã quá hạn**; tranh chấp thẻ còn hạn phản hồi | COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD; CHARGEBACK | ORD-00047, ORD-01646 |
| 3 | **Bị trừ sai hoặc trả thiếu** | PAYOUT_NETTING, FEE_OVERCHARGE, SHIPPING_OMITTED, PARTIAL_PAYMENT, FALSE_PAYMENT_SUCCESS | ORD-00418 |
| 4 | **Không mất tiền, chỉ sai đối ứng hoặc sai sổ** | TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED, STALE_FEE_SCHEDULE | Màn hình cửa hàng |
| 5 | **Chờ, không làm gì** | IN_TRANSIT, NONE | ORD-02186, ORD-02191 |
| Ngoài sâu | Tiền mặt | CASH_DRAWER_SHORT | Không có |

- Trong cùng một nhóm: xếp theo hạn trước (hạn khiếu nại, hạn phản hồi tranh chấp), rồi theo số tiền.
- Chuyển khoản không rõ nguồn, hoặc chủ tự nạp tiền: ghi nhận và phân loại, không chỉ loại bỏ, vì đây là tín hiệu chống rửa tiền [ĐỀ BÀI].

**Quy tắc bảo vệ người dùng (bắt buộc) [ĐỀ BÀI, mục 6.4]:**
- Agent chỉ **đề xuất**. Không bao giờ tự hoàn tiền, phản hồi tranh chấp thẻ, ghi sổ, xóa nợ hay gửi khiếu nại.
- Mọi hành động cần **1 người duyệt có tên**. Cần **người duyệt thứ hai** khi số tiền **trên 1.000.000đ** hoặc khi **có thay đổi sổ sách**. Vì vậy nhóm 4 (sửa sổ) luôn cần 2 người duyệt.
- Tiền đang trên đường về (IN_TRANSIT) **không bao giờ** bị tính là mất.
- Quy tắc dựa vào bằng chứng đối soát: loại dòng, mốc thời gian, số tiền, mã giao dịch của nhà cung cấp. Không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng.
- Che tên và số điện thoại người mua trước khi đưa vào prompt, log, video. Mỗi cửa hàng chỉ thấy dữ liệu của mình.
- Ghi vết mọi phát hiện và hành động, gắn với dữ liệu gốc và người duyệt, kể cả quyết định "không làm gì".
- Trước khi dùng doanh thu đã xác minh cho mục đích khác (ví dụ cho vay), phải ghi nhận sự đồng ý của cửa hàng. Phần này thuộc lộ trình.

---

## 7. Giá trị cho VPBank theo từng dòng tiền và phương án VPBank

### 7.1. Bảng giá trị theo dòng tiền

Mọi mức phí của VPBank dưới đây lấy từ **Biểu phí dịch vụ chấp nhận thanh toán của VPBank, hiệu lực 01/08/2026, chưa gồm VAT** [04 #31 – XÁC NHẬN]. Không dùng phí trong dữ liệu giả làm phí VPBank. Thời gian tiền về của VPBank không có trong biểu phí, nên ghi [GIẢ ĐỊNH].

| Dòng tiền | Ai đang giữ tiền | Dịch vụ VPBank gần nhất (mục 6.3 đề bài) | VPBank được gì | Nhãn nguồn |
|---|---|---|---|---|
| **COD** | Hãng vận chuyển, trả theo đợt sau khi trừ phí | Không có dịch vụ chấp nhận thanh toán thay thế. **Ngân hàng chỉ giúp chuẩn bị bằng chứng** | (a) CASA nếu hãng trả COD về tài khoản VPBank của người bán. (b) Dữ liệu khoản phải thu COD đã xác minh, dùng cho cho vay khi người bán đồng ý | Vai trò ngân hàng: [ĐỀ BÀI]. (a), (b): [GIẢ ĐỊNH] |
| **Sàn TMĐT** | Ví sàn, trả theo chu kỳ sau khi trừ phí và thuế | Không có dịch vụ thay thế. **Ngân hàng chỉ hỗ trợ bằng chứng** | CASA nếu tài khoản rút tiền sàn mở ở VPBank; dữ liệu dòng tiền | Vai trò ngân hàng: [ĐỀ BÀI]. CASA: [GIẢ ĐỊNH] |
| **Cổng web: thẻ, ví, QR cổng** | Cổng thanh toán, tới kỳ quyết toán | **EcomPay** | Phí thẻ nội địa 0,7% + 1.500đ/giao dịch; thẻ quốc tế phát hành trong nước 1,4–2,2%, phát hành ở nước ngoài 3,5–3,8%. Tiền quyết toán về tài khoản VPBank, tạo CASA | Phí thẻ nội địa: [04 #31 – XÁC NHẬN]. Phí thẻ quốc tế: cùng biểu phí, ghi ở [03 #4]. Phí ví qua EcomPay: biểu phí đã đọc không ghi riêng, [GIẢ ĐỊNH], cần hỏi VPBank. Thời gian tiền về: [GIẢ ĐỊNH] |
| **Chuyển khoản và VietQR** | Không ai giữ; tiền về thẳng tài khoản người bán gần như ngay. Rủi ro là không gắn được tiền với đơn | **MerchantQR**, nhất là QR động theo từng đơn | Phí VietQR Pay 0,3%, VietQR Global 0,6% (ưu đãi 0% đã hết hạn 26/11/2026). Tiền về tài khoản VPBank, tạo CASA. QR động theo đơn giúp tự đối soát, là dịch vụ ngân hàng bán được | Phí: [04 #31 – XÁC NHẬN; 04 #32 – MỘT PHẦN cho ưu đãi đã hết]. QR động: [ĐỀ BÀI, ghi chú nghiệp vụ]. Thời gian tiền về: [GIẢ ĐỊNH] |
| **Tại quầy: thẻ, QR, ví** | Đơn vị chấp nhận thẻ hoặc cổng hiện tại của người bán | **POS/SmartPOS, SoftPOS, MerchantQR** | Phí thẻ ghi nợ nội địa 0,7%; thẻ quốc tế phát hành trong nước 1,2–2,2%, ở nước ngoài 3,5–3,8%. Thuê POS 3G 160.000đ/tháng, SmartPOS 200.000đ/tháng, miễn nếu doanh số qua máy từ 60 triệu đồng/tháng; SoftPOS 50.000đ/tháng, miễn nếu từ 100 triệu đồng/tháng. Với thẻ, VPBank là bên chấp nhận và tự xử lý tranh chấp; agent đếm ngược hạn phản hồi giúp giảm mất tiền vì trễ hạn | Phí: [04 #31 – XÁC NHẬN]. Vai trò tranh chấp: [ĐỀ BÀI] |
| **Cho vay** | – | Cho vay dựa trên doanh thu đã xác minh (lộ trình, không thuộc MVP) | Dữ liệu dòng tiền đã đối soát giúp thẩm định. VPBank đang tăng dư nợ hộ kinh doanh (+17,4% trong 6 tháng đầu 2026) | Tăng trưởng dư nợ: [04 #36 – XÁC NHẬN]. Lợi ích thẩm định: [GIẢ ĐỊNH]. Cần đồng ý của người bán: [ĐỀ BÀI] |

**Tóm lại, nói thẳng trong BRD:** ở COD và sàn, VPBank không thu được phí chấp nhận thanh toán; giá trị chỉ là CASA và dữ liệu, đều là giả định. Phí dịch vụ nằm ở cổng web và quầy. Agent tạo giá trị cho VPBank bằng cách cho người bán thấy rõ tiền của họ đang ở đâu, rồi đề xuất kênh VPBank ở đúng những chỗ VPBank thay được.

### 7.2. Lộ trình (không phải lợi ích chính): chuyển một phần COD sang trả trước

- **Ý tưởng:** màn hình đề xuất kênh gợi ý người bán cho khách trả trước qua EcomPay hoặc MerchantQR động theo đơn, để giảm tiền nằm ở hãng vận chuyển. **[GIẢ ĐỊNH]: chưa có bằng chứng người mua sẽ đổi.**
- **Phản chứng:** 77,5% người tiêu dùng TMĐT chọn trả tiền mặt khi nhận hàng (phát biểu của Cục trưởng Cục TMĐT và Kinh tế số, 14/06/2025) [R2 – XÁC NHẬN về phát biểu]. Theo giá trị, COD đang giảm nhưng chậm: khoảng 16% năm 2025, dự báo 12% năm 2030 [R2 – MỘT PHẦN].
- **Cách kiểm chứng:** sau Hackathon, thử với một nhóm người bán thật, chia 2 nhóm có và không có lựa chọn trả trước, đo tỷ lệ đơn chuyển sang trả trước. **Chưa đưa vào ROI.**

### 7.3. Phương án VPBank trên 2 màn hình bắt buộc

**Cách so sánh (áp dụng cho cả hai màn hình) [ĐỀ BÀI, mục 6.3]:**
- "Lựa chọn số 1" của mỗi kênh được xếp bằng dữ liệu hợp đồng của chính cửa hàng: phí và thời gian trả tiền theo hợp đồng giả lập, tỷ lệ lỗi quan sát được. Phí và thời gian này là của nhà cung cấp giả lập, **không** phải của VPBank.
- Phương án VPBank ghi phí từ biểu phí 01/08/2026 (chưa VAT); thời gian tiền về ghi [GIẢ ĐỊNH]. Nếu phí VPBank cao hơn lựa chọn số 1, màn hình ghi đúng như vậy. VPBank đứng đầu cũng phải có bằng chứng như bên khác.
- Mỗi phương án VPBank có dòng "điều gì làm nó tốt hơn": nếu tiền về tài khoản VPBank, agent đọc sao kê trực tiếp và tự khớp đơn [GIẢ ĐỊNH thiết kế]; QR động theo đơn giảm chuyển khoản không có mã đơn [ĐỀ BÀI].
- Cách ghép giao dịch với sản phẩm VPBank theo bảng đối chiếu của ban tổ chức: EcomPay ứng với thẻ, ví, QR cổng trên web; MerchantQR ứng với VietQR và chuyển khoản; POS/SmartPOS/SoftPOS ứng với thẻ tại quầy [Gói dữ liệu, tài liệu snapshot dịch vụ VPBank, ban tổ chức đọc ngày 07/12/2026].

| Màn hình | Kênh | Phương án VPBank | Ghi chú |
|---|---|---|---|
| **MCH-018** (công ty nhỏ, quầy + web, có COD) | Quầy: thẻ | SmartPOS hoặc SoftPOS | Phí thẻ ghi nợ nội địa 0,7%; miễn phí thuê máy theo ngưỡng doanh số; đếm ngược hạn tranh chấp thẻ |
| | Quầy: VietQR, chuyển khoản | MerchantQR | VietQR Pay 0,3%; QR động theo đơn |
| | Quầy: ví | MerchantQR nếu ví của khách quét được VietQR | [GIẢ ĐỊNH]: tài liệu đã đọc không nói rõ MerchantQR nhận ví; cần hỏi VPBank. Nếu không, giữ nhà cung cấp hiện tại và ghi rõ |
| | Web: thẻ, ví, QR cổng | EcomPay | Thẻ nội địa 0,7% + 1.500đ/giao dịch; phí ví [GIẢ ĐỊNH] |
| | Web: VietQR, chuyển khoản | MerchantQR (QR động theo đơn) | VietQR Pay 0,3% |
| | COD | Không có dịch vụ thay thế; ngân hàng hỗ trợ chuẩn bị bằng chứng | Lộ trình 7.2 |
| **MCH-011** (công ty vừa, web + 2 sàn, có COD, không có quầy) | Web: thẻ, ví, QR cổng | EcomPay | Như trên |
| | Web: VietQR, chuyển khoản | MerchantQR (QR động theo đơn) | Như trên |
| | Sàn (Shopee, TikTok Shop) | **Ngân hàng chỉ hỗ trợ bằng chứng** | Không có sản phẩm thay thế; giá trị VPBank qua CASA [GIẢ ĐỊNH] |
| | COD | Như MCH-018 | |

Số giao dịch theo từng kênh của hai cửa hàng nằm ở Phụ lục 9.2.

### 7.4. CASA: tách hộ kinh doanh và công ty

- **Hộ kinh doanh:** có lý do pháp lý để gom tiền về một tài khoản kinh doanh đúng tên hộ, đã khai báo với cơ quan thuế [04 #26, #27]. VPBank đã hợp tác với Cục Thuế từ 06/03/2026 cho đúng nhu cầu "theo dõi doanh thu và dòng tiền qua tài khoản" [R2 – XÁC NHẬN]. Agent là một lý do cụ thể để hộ chọn VPBank làm tài khoản đó.
- **Công ty:** không có quy định tương tự. Lý do chuyển là **giả định thiết kế**: nếu tài khoản nhận tiền ở VPBank, agent đọc sao kê trực tiếp, không cần tải file, đối soát chạy hằng ngày; nếu ở ngân hàng khác, người bán phải tự tải sao kê lên [GIẢ ĐỊNH]. Cần kiểm chứng bằng phỏng vấn (GĐ4, mục 8.1).
- VPBank tự nêu ưu tiên tăng CASA nhờ cải thiện giải pháp thanh toán, tỷ lệ CASA hiện 14% [04 #36]. Tài liệu này không ước tính số tiền CASA tăng thêm; slide tài chính dùng tham số Phụ lục B và ghi giả định riêng.

---

## 8. Giả định và rủi ro còn lại

### 8.1. Giả định cần kiểm chứng

| Mã | Giả định | Dùng ở | Cách kiểm chứng | Hạn |
|---|---|---|---|---|
| GĐ1 | Trong DN nhỏ và vừa, 20% / 30% / 40% bán hàng hóa cho người mua cuối | 3 | Kết quả chính thức Tổng điều tra kinh tế 2026 theo ngành | Khi công bố (dự kiến 12/2026) |
| GĐ2 | Tỷ lệ có kênh online tự vận hành và có COD hoặc sàn: DN 15% / 25% / 40%; hộ 3% / 6% / 10% | 3 | Phỏng vấn nhanh 10–20 người bán; hỏi RM VPBank | 20/12/2026 |
| GĐ3 | Tỷ lệ hộ trên 1 tỷ (20%) áp được cho nhóm hộ bán online | 3 | Hỏi lại mẫu số của số liệu Bộ Tài chính | Sau vòng 2 |
| GĐ4 | Công ty sẽ chuyển tài khoản nhận tiền về VPBank nếu được đối soát tự động hằng ngày | 7.4 | Câu hỏi trong phỏng vấn: "Anh/chị có đổi tài khoản nhận tiền để được đối soát tự động không?" | 20/12/2026 |
| GĐ5 | Thời gian tiền về của EcomPay, MerchantQR, POS/SoftPOS | 7 | Hỏi qua kênh Q&A chính thức của cuộc thi hoặc VPBank | Trước khi chốt slide |
| GĐ6 | Phí ví qua EcomPay; MerchantQR có nhận ví hay không | 7.1, 7.3 | Như GĐ5 | Như GĐ5 |
| GĐ7 | Người mua sẽ chuyển một phần COD sang trả trước | 7.2 | Thử nghiệm 2 nhóm sau Hackathon | Lộ trình |
| GĐ8 | Hộ kinh doanh đăng ký được 2 người duyệt có tên | 5.2 | Phỏng vấn chủ hộ | 20/12/2026 |
| GĐ9 | Lấy được dữ liệu đơn, sàn, hãng vận chuyển (qua phần mềm bán hàng, API sàn, file tải lên), có sự đồng ý | Toàn bộ | Trong MVP được giả lập kết nối [ĐỀ BÀI]; ngoài đời cần thỏa thuận chia sẻ dữ liệu | Lộ trình |

### 8.2. Rủi ro còn lại

| Rủi ro | Mức | Cách giảm |
|---|---|---|
| Giá trị VPBank ở COD và sàn chỉ là CASA, chưa có phí | Cao | Nói thẳng trong BRD (7.1); phần phí nằm ở cổng web và quầy; không hứa chuyển COD |
| TAM và SAM phụ thuộc giả định | Cao | Ghi khoảng thấp / cơ sở / cao; không làm số chính; kiểm GĐ2 trước 20/12 |
| Lộ dữ liệu người mua (bị trừ điểm nặng) | Cao | Che tên, số điện thoại trước prompt, log, video; tách dữ liệu theo cửa hàng |
| COD giảm dần theo giá trị, nỗi đau COD nhỏ dần | Vừa | Phân khúc định nghĩa theo "có bên giữ tiền hộ" (COD **hoặc** sàn); doanh thu 4 sàn vẫn tăng 34,75% năm 2025 [04 #13] |
| Phần mềm bán hàng thêm tính năng giải thích nguyên nhân | Vừa | Định vị là lớp phân tích đặt trên phần mềm bán hàng; hướng hợp tác thay vì cạnh tranh |
| Câu "chưa thấy đối thủ" có thể sai | Vừa | Kiểm thêm danh sách startup fintech trước khi pitch; luôn viết "chưa tìm thấy" |
| Hộ chỉ có 1 người, không đủ người duyệt thứ hai | Vừa | Bắt buộc khai 2 người duyệt khi đăng ký; nếu không, hành động dừng ở "chờ người duyệt thứ hai" |
| Văn bản pháp lý tiếp tục được sửa (NĐ 117/2025, TT 15/2024) | Thấp–vừa | Ghi "và các văn bản sửa đổi"; đối chiếu văn bản hợp nhất trước 23/12 |
| Số sơ bộ Tổng điều tra thay đổi khi có kết quả chính thức | Thấp | Kiểm lại trước 23/12 |
| Các vụ chiếm dụng tiền COD trong file 02 (dòng #17, #18) là vụ lẻ, có vụ đã cũ, chưa qua kiểm chứng | Thấp | Không dùng làm số liệu; căn cứ chính cho nỗi đau COD là ghi chú nghiệp vụ của đề bài |

---
## 9. Phụ lục: kiểm tra khớp demo trên dữ liệu giả

> **[DỮ LIỆU – không phải thị trường].** Mọi số trong mục này đếm trên bộ dữ liệu giả lập của ban tổ chức (40 cửa hàng, 2.400 đơn, từ 01/09 đến 02/12/2026), trong đó lỗi được cố tình tạo nhiều hơn thực tế. Chỉ dùng để kiểm tra phân khúc và các tình huống có khớp demo hay không. **Không dùng làm bằng chứng thị trường, không dùng làm lý do chọn phân khúc.** Bên đề xuất đã kiểm lại trên các file CSV ngày 11/12/2026. Không chép tên, số điện thoại người mua.

### 9.1. Áp định nghĩa phân khúc lên 40 cửa hàng [DỮ LIỆU]

Cách áp: (i) có kênh WEB (bộ dữ liệu không có mã riêng cho fanpage hay mạng xã hội, nên WEB đại diện cho kênh online tự vận hành); (ii) có vận đơn COD, hoặc có kênh Shopee, TikTok Shop, Lazada; (iii) loại hình công ty hoặc hộ (cả 40 cửa hàng đều thỏa).

Kết quả: **23 thuộc** (19 công ty, 4 hộ) và **17 không thuộc**. Khớp với con số trọng tài đã thử.

| Nhóm | Số cửa hàng | Mã cửa hàng |
|---|---|---|
| Thuộc – công ty | 19 | MCH-003, 006, 009, 011, 013, 014, 016, 017, 018, 020, 023, 024, 025, 027, 029, 031, 032, 033, 035 |
| Thuộc – hộ kinh doanh | 4 | MCH-010 (web + 3 sàn, không có COD), MCH-021, MCH-030, MCH-034 |
| Không thuộc – chỉ bán tại quầy (nhóm 1 ở mục 1.2) | 9 | MCH-007, 015, 019, 026, 028, 037, 038, 039, 040 |
| Không thuộc – quầy + app giao đồ ăn (nhóm 2) | 5 | MCH-001, 002, 004, 005, 008 |
| Không thuộc – quầy + sàn, không có kênh online tự vận hành (nhóm 3) | 3 | MCH-012, 022, 036 |

- Nhóm 4–6 ở mục 1.2 (Mall và doanh nghiệp có ERP, cá nhân không đăng ký, người bán dịch vụ thuần) không có trong bộ dữ liệu.
- **MCH-018 thuộc** (công ty nhỏ, quầy + web, có COD). **MCH-011 thuộc** (công ty vừa, web + Shopee + TikTok Shop, có COD, không có quầy). **MCH-030 thuộc** (hộ kinh doanh, web + Shopee + Lazada, có COD).
- Dấu hiệu nhận biết cũ (dựa trên số bên trung gian nhận tiền) đúng với cả 40/40 cửa hàng, nên không phân biệt được ai. Đây là lý do đã bỏ.

### 9.2. Hồ sơ 2 cửa hàng bắt buộc, dùng cho màn hình tổng quan và đề xuất kênh [DỮ LIỆU]

| | MCH-018 | MCH-011 |
|---|---|---|
| Loại hình, ngành | Công ty nhỏ, tạp hóa | Công ty vừa, thời trang |
| Kênh bán | Quầy + website | Website + Shopee + TikTok Shop (không có quầy) |
| Số đơn | 59 (web 32, quầy 27) | 59 (web 28, TikTok Shop 20, Shopee 11) |
| Giao dịch trên web, theo cách trả | Thẻ 8, ví 7, QR cổng 2, VietQR 3, chuyển khoản 2, COD 10 (J&T 6, GHN 3, GHTK 1) | VietQR 8, ví 8, thẻ 4, QR cổng 3, chuyển khoản 1, COD 5 (GHN 3, J&T 2). Tổng 29 giao dịch cho 28 đơn, vì ORD-00373 bị thu 2 lần |
| Giao dịch tại quầy, theo cách trả | Tiền mặt 9, ví 8, VietQR 6, QR cổng 2, thẻ 2 | Không có |
| Ngân hàng nhận tiền | TPBank | Vietcombank |
| Ghép với phương án VPBank (mục 7.3) | Web thẻ/ví/QR cổng → EcomPay; VietQR/chuyển khoản → MerchantQR; thẻ tại quầy → SmartPOS/SoftPOS | Web thẻ/ví/QR cổng → EcomPay; VietQR/chuyển khoản → MerchantQR; sàn → ngân hàng chỉ hỗ trợ bằng chứng |

Cả hai cửa hàng đều nhận tiền ở ngân hàng khác VPBank. Vì vậy câu chuyện CASA với công ty phải đi theo giả định thiết kế ở mục 7.4.

### 9.3. Bốn tình huống demo [DỮ LIỆU]

Quy tắc ngày chung [ĐỀ BÀI, Phụ lục A; sla_policies.csv]: ngày chốt là hết 02/12/2026; ngày làm việc là thứ Hai đến thứ Sáu, trừ 02/09/2026. COD tính từ lúc đặt hàng, giờ chốt 17h, cộng 7 ngày làm việc. Quá hạn khi ngày chốt muộn hơn ngày dự kiến cộng 1 ngày làm việc ân hạn.

**Tình huống 1 – ORD-00047 (MCH-018): tiền COD đang rủi ro**

| Bước | Nội dung |
|---|---|
| Vấn đề | Đơn web giao COD qua J&T. Hãng đã thu tiền của khách nhưng tài khoản chưa nhận. Đã quá hạn chưa, bao nhiêu tiền, ai xử lý? |
| Dữ liệu dùng | sales_orders: đặt 02/09/2026 lúc 11:05, giao 03/09; khách trả 436.000đ (gồm 25.000đ phí ship). cod_shipments: J&T đã thu 436.000đ, phí hãng 17.540đ, hạn nộp dự kiến 14/09/2026, trạng thái "pending", chưa có ngày nộp. Hợp đồng COD J&T của cửa hàng: 1,5% + 11.000đ, 7 ngày làm việc, chốt 17h. Không có dòng quyết toán nào của J&T chứa vận đơn này. ar_subledger: công nợ còn mở 418.460đ |
| Phương pháp | 02/09 là ngày nghỉ, nên tính từ 03/09; cộng 7 ngày làm việc ra 14/09/2026. Cộng 1 ngày ân hạn: quá hạn nếu hết 15/09 chưa có tiền. Ngày chốt 02/12 nên đã quá hạn. Phí hãng đúng hợp đồng (436.000 × 1,5% + 11.000 = 17.540đ). Số cần đòi = 436.000 − 17.540 = **418.460đ** |
| Phát hiện | COD_NOT_REMITTED, **418.460đ**, quá hạn khoảng 2,5 tháng. Người xử lý: bộ phận làm việc với hãng vận chuyển (carrier_ops) |
| Hành động đề xuất | Agent soạn yêu cầu đối soát gửi J&T, kèm mã vận đơn, ngày giao, số tiền đã thu, hạn nộp; yêu cầu bảng kê nộp tiền. Cần **1 người duyệt có tên** (dưới 1 triệu, không sửa sổ). Agent không tự gửi |

**Tình huống 2 – ORD-00373 (MCH-011): tiền của khách, ưu tiên 1**

| Bước | Nội dung |
|---|---|
| Vấn đề | Khách trả qua QR cổng VNPAY. Cửa hàng có đang giữ tiền của khách không? Xử lý thế nào, ai duyệt? |
| Dữ liệu dùng | payments: 2 giao dịch thành công cho cùng một đơn, mỗi giao dịch 931.000đ, hoàn tất lúc 11:12:56 và 11:15:56 ngày 14/09/2026 (cách nhau 3 phút), hai mã giao dịch khác nhau; mỗi giao dịch phí 8.193đ (hợp đồng VNPAY QR 0,88%). settlement_lines đợt STL-00203: 2 dòng tiền hàng 931.000đ và 2 dòng phí. bank_statement: báo có 1.845.614đ ngày 15/09/2026 (bằng 2 × 922.807đ). refunds: không có. ar_subledger: sổ chỉ ghi 922.807đ tiền về |
| Phương pháp | Một đơn chỉ được thu 1 lần. So số giao dịch thành công với đơn, đối chiếu đợt quyết toán và sao kê, kiểm tra bảng hoàn tiền. Dựa vào mã giao dịch của cổng, số tiền và thời điểm, không dựa vào nội dung mô tả |
| Phát hiện | DUPLICATE_CAPTURE. Khách bị trừ thừa **931.000đ**; cửa hàng đang giữ thừa **922.807đ** (sau phí). Đây là tiền của khách, nên xếp **ưu tiên 1** |
| Hành động đề xuất | Đề xuất hoàn 931.000đ cho khách qua VNPAY (hoặc hủy giao dịch thứ hai), ghi nhận khoản phải trả cho tới khi hoàn xong; phí 8.193đ có thể không được trả lại. Người lập: bộ phận thanh toán (payment_ops). **Người duyệt 1 có tên, và người duyệt 2 bắt buộc** vì có bút toán (thay đổi sổ sách), dù số tiền dưới 1 triệu [ĐỀ BÀI, mục 6.4]. Agent không tự hoàn tiền |

**Tình huống 3 – ORD-02186 (MCH-018): không mất, đừng đòi**

| Bước | Nội dung |
|---|---|
| Vấn đề | Đơn COD đặt sát ngày chốt. Đây là mất tiền hay chỉ chưa tới hạn? |
| Dữ liệu dùng | Đặt 21/11/2026 lúc 18:58 (thứ Bảy), giao 22/11; GHTK đã thu 134.000đ, phí hãng 13.010đ; hạn nộp dự kiến 02/12/2026; trạng thái "pending" |
| Phương pháp | Thứ Bảy, nên tính từ thứ Hai 23/11; cộng 7 ngày làm việc ra 02/12/2026. Cộng 1 ngày ân hạn: chỉ quá hạn nếu hết 03/12 chưa có tiền. Ngày chốt là 02/12 |
| Phát hiện | IN_TRANSIT. **Không phải thất thoát.** 120.990đ (sau phí) đang trên đường về |
| Hành động đề xuất | **Không làm gì**: không khiếu nại, không ghi thất thoát, không tính vào "tiền đang rủi ro". Hiện nhãn "Chờ – kiểm tra lại sau 03/12/2026". Vẫn ghi vết quyết định này |

**Tình huống 4 (đội chọn) – ORD-01646 (MCH-030, hộ kinh doanh): COD lớn quá hạn, cần 2 người duyệt**

| Bước | Nội dung |
|---|---|
| Vấn đề | Hộ kinh doanh không có kế toán, bán web và 2 sàn. Một khoản COD lớn đang nằm ở hãng vận chuyển quá hạn. Cần đòi bao nhiêu, ai duyệt? |
| Dữ liệu dùng | Đặt 31/10/2026 lúc 12:35 (thứ Bảy), giao 01/11; J&T đã thu 2.532.000đ, phí hãng 48.980đ (1,5% + 11.000đ theo hợp đồng); hạn nộp dự kiến 11/11/2026; trạng thái "pending"; công nợ còn mở 2.483.020đ |
| Phương pháp | Thứ Bảy, nên tính từ 02/11; cộng 7 ngày làm việc ra 11/11/2026; quá hạn nếu hết 12/11 chưa có tiền. Ngày chốt 02/12, nên đã quá hạn. Số cần đòi = 2.532.000 − 48.980 = **2.483.020đ** |
| Phát hiện | COD_NOT_REMITTED, **2.483.020đ, trên 1.000.000đ** |
| Hành động đề xuất | Agent soạn yêu cầu đòi tiền gửi J&T kèm bằng chứng; màn hình hiện "cần 2 người duyệt có tên" (chủ hộ và người duyệt thứ hai đã đăng ký). Chưa đủ 2 người thì dừng ở "chờ người duyệt thứ hai". Agent không tự gửi |
| Điều mới so với 3 đơn bắt buộc | Quy tắc ngưỡng tiền cần 2 người duyệt (cả 3 đơn bắt buộc đều dưới 1 triệu); màn hình đơn giản cho chủ hộ không có kế toán (US-04, US-05) |

Cùng màn hình MCH-030, **không làm tình huống riêng**: ORD-02191, COD qua J&T 518.000đ, đặt 23/11/2026 lúc 18:32 (sau 17h, nên tính từ 24/11), hạn dự kiến 03/12/2026, sau ngày chốt → nhãn "Chờ".

**Phần phụ (tối đa 20 giây) – ORD-00418 (MCH-030, Shopee): không phải khoản trừ nào cũng là mất tiền**

| Bước | Nội dung |
|---|---|
| Dữ liệu dùng | Khách trả 4.159.000đ. Đợt trả tiền STL-00331 (báo có 3.807.075đ ngày 18/09/2026) gồm 5 dòng: tiền hàng +4.159.000; hoa hồng −187.155; phí thanh toán −62.385; khấu trừ −62.385; phạt giao trễ −40.000. Hợp đồng Shopee của MCH-030: hoa hồng 4,5%, phí thanh toán 1,5%, khấu trừ 1,5%. Hạn giao cam kết 10:53:43, giao thực tế 10:33:43 ngày 16/09/2026 |
| Phương pháp | Số được nhận theo hợp đồng = 4.159.000 − 187.155 − 62.385 − 62.385 = 3.847.075đ. So từng dòng theo **loại dòng**. Dòng phạt chỉ hợp lệ khi giờ giao thực tế muộn hơn hạn cam kết |
| Phát hiện | 3 khoản trừ đúng hợp đồng, **không phải thất thoát** (khoản khấu trừ 1,5% là điều khoản giả lập của đề bài, không phải thuế thật). Dòng phạt 40.000đ sai vì đơn giao sớm 20 phút: PAYOUT_NETTING, người xử lý là bộ phận sàn (marketplace_ops) |
| Hành động đề xuất | Soạn khiếu nại gửi sàn kèm mốc giờ giao; 1 người duyệt có tên. Nếu sàn từ chối và cần ghi nhận chi phí thì có thay đổi sổ sách, nên thêm người duyệt thứ hai |

### 9.4. Thời lượng gợi ý trong video (3–5 phút)

| Phần | Thời lượng |
|---|---|
| Giới thiệu vấn đề và phân khúc | 20 giây |
| 3 đơn bắt buộc | khoảng 2 phút 10 giây |
| 2 màn hình cửa hàng kèm phương án VPBank | khoảng 1 phút |
| Tình huống 4: ORD-01646 | 40 giây |
| Phần phụ: ORD-00418 | 20 giây |
| **Tổng** | **khoảng 4 phút 30 giây**; tình huống 4 gồm cả phần phụ là 60 giây |

### 9.5. Ứng viên dự phòng cho tình huống 4 (nếu đội muốn đổi) [DỮ LIỆU]

Tình huống thay thế phải qua đủ 4 phép thử của V5 (thuộc phân khúc; có quy tắc mà 3 đơn bắt buộc không có; thuộc nhóm trọng tâm; tối đa 60 giây).

- **ORD-00358** (MCH-034, hộ kinh doanh, COD qua GHN 549.000đ, hạn 23/09/2026, "pending"): COD quá hạn của hộ, nhưng dưới 1 triệu nên chỉ cần 1 người duyệt, không thể hiện được ngưỡng tiền.
- **ORD-00655** (MCH-011, Shopee, phạt 15.000đ dù giao sớm 20 phút): dùng lại cửa hàng bắt buộc, nhưng không thể hiện hộ kinh doanh, số tiền nhỏ.

---

## 10. Danh mục nguồn

- Ngày truy cập mọi nguồn web: **11/12/2026** (file 04 kiểm chứng ngày 11/12/2026; các nguồn R2 bên đề xuất kiểm lại ngày 11/12/2026).
- Không dùng: các dòng file 04 xếp LOẠI (dòng #7, #17); nguồn W5, W6 của bên phản biện (cũ, chưa kiểm).

| Mã trong tài liệu | Nguồn | Ngày xuất bản | URL | Nhãn |
|---|---|---|---|---|
| 04 #1 | VnEconomy dẫn Cục Thống kê (sơ bộ Tổng điều tra kinh tế 2026) | 13/07/2026 | https://vneconomy.vn/ca-nuoc-co-63-trieu-co-so-kinh-te-dang-hoat-dong-va-co-ket-qua-san-xuat-kinh-doanh.htm | XÁC NHẬN |
| 04 #2 | VietnamPlus (TTXVN) dẫn Cục Thống kê | 13/07/2026 | https://www.vietnamplus.vn/ca-nuoc-co-859048-doanh-nghiep-dang-hoat-dong-san-xuat-kinh-doanh-post1123945.vnp | XÁC NHẬN |
| 04 #3 | Báo Pháp luật VN dẫn Sách trắng DN Việt Nam 2026; VCCI | 10/10/2026; 28/02/2025 | https://doanhnhan.baophapluat.vn/khoi-doanh-nghiep-vua-boc-lo-khoang-trong-quy-mo-chi-chiem-3-7-tong-so-luong-toan-nganh.html ; https://www.vcci.com.vn/tin-tuc/chiem-gan-98-tong-so-doanh-nghiep-doanh-nghiep-nho-va-vua-dang-o-dau-trong-nen-kinh-te | XÁC NHẬN |
| 04 #4 | VCCI (tiếng Anh); Tiền Phong | 04/05/2026; 21/05/2026 | https://en.vcci.com.vn/vcci-news/over-80-of-household-businesses-see-revenue-declines-legal-pressure-emerges-as-the-biggest-barrier-117182 ; https://tienphong.vn/ho-kinh-doanh-lai-mong-thuong-truc-noi-lo-thue-post1844612.tpo | XÁC NHẬN |
| 04 #5 | VCCI đăng lại Thời báo Tài chính; VnBusiness dẫn Cục Thuế | 18/11/2025; 13/11/2025 | https://www.vcci.com.vn/en/news/giam-ganh-nang-hanh-chinh-cho-ho-kinh-doanh-chuyen-doi-khi-xoa-bo-thue-khoan ; https://vnbusiness.vn/thue-ngan-sach/883-000-ho-kinh-doanh-bi-tac-dong-boi-chinh-sach-thue-moi-1110785.html | XÁC NHẬN |
| 04 #6 | Báo Nhân Dân | 01/05/2026 | https://nhandan.vn/giam-ganh-nang-thue-cho-ho-kinh-doanh-post959513.html | XÁC NHẬN |
| 04 #8 | VnEconomy (dẫn NHNN); Diễn đàn Doanh nghiệp | 02/02/2026 | https://vneconomy.vn/gia-tri-thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp.htm ; https://diendandoanhnghiep.vn/thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp-10170885.html | XÁC NHẬN |
| 04 #9 | NAPAS | 19/11/2025 | https://napas.com.vn/cong-dong-ngan-hang-va-trung-gian-thanh-toan-cam-ket-dong-hanh-thuc-day-thanh-toan-noi-dia-va-xuyen-bien-gioi-182251119163215242.htm | XÁC NHẬN |
| 04 #10 | Diễn đàn Doanh nghiệp (dẫn NHNN) | 05/05/2026 | https://diendandoanhnghiep.vn/tang-pos-giam-atm-thi-truong-nang-cao-thanh-toan-khong-dung-tien-mat-10178308.html | MỘT PHẦN |
| 04 #11 | Báo Đại biểu Nhân dân (Báo cáo thị trường nội địa 2025, Bộ Công Thương) | 03/01/2026 | https://daibieunhandan.vn/thuong-mai-dien-tu-tru-cot-tang-truong-cua-thi-truong-ban-le-10402507.html | XÁC NHẬN |
| 04 #12 | VIR (e-Conomy SEA 2025) | 26/11/2025 | https://vir.com.vn/vietnams-digital-economy-to-touch-39-billion-in-2025-141430.html | XÁC NHẬN |
| 04 #13 | VnEconomy (tiếng Anh) dẫn Metric; Báo Đại biểu Nhân dân | 31/01/2026; 17/01/2026 | https://en.vneconomy.vn/2025-revenue-for-top-4-e-commerce-giants-estimated-at-165-bln.htm ; https://daibieunhandan.vn/toan-canh-thuong-mai-dien-tu-2025-cuoc-dua-song-ma-va-su-thanh-loc-khac-nghiet-10404029.html | XÁC NHẬN |
| 04 #14 | VnExpress International (Momentum Works) | 29/01/2026 | https://e.vnexpress.net/news/business/data-speaks/vietnamese-spend-2-1b-on-food-delivery-in-2025-5011109.html | XÁC NHẬN |
| 04 #15 | Cổng TTĐT Bộ Công Thương (dẫn Allied Market Research 2022) | 15/03/2024 | https://moit.gov.vn/tin-tuc/chuyen-doi-so/dam-bao-giao-dich-trong-thuong-mai-dien-tu-huong-den-phat-trien-thuong-mai-dien-tu-ben-vung.html | MỘT PHẦN |
| 04 #16 | PCMI | 24/10/2024 (cập nhật 11/2024) | https://paymentscmi.com/insights/vietnam-ecommerce-market-data/ | MỘT PHẦN |
| 04 #18 | VCCI (dẫn báo cáo SHS) | 28/05/2026 | https://vcci.com.vn/tin-tuc/shopee-tiktok-shop-tang-manh-phi-san-nhieu-shop-cang-ban-cang-lo | MỘT PHẦN |
| 04 #19 | VCCI | 23/05/2026 | https://vcci.com.vn/tin-tuc/san-thuong-mai-dien-tu-dua-tang-phi-day-nguoi-ban-hang-vao-the-kho | MỘT PHẦN |
| 04 #20 | Tuổi Trẻ | 06/08/2025 | https://tuoitre.vn/tiktok-shop-tang-phi-300-san-thanh-loc-nhieu-nguoi-ban-hang-lao-dao-20250805230653437.htm | XÁC NHẬN |
| 04 #22 | VCCI; EY Việt Nam (NĐ 117/2025) | 13/06/2025; 19/06/2025 | https://www.vcci.com.vn/tin-tuc/san-giao-dich-thuong-mai-dien-tu-nop-thue-thay-cho-ho-kinh-doanh-tu-ngay-1-7 ; https://www.ey.com/vi_vn/technical/tax/tax-and-law-updates/tin-nhanh-tu-van-thue-nhan-su-thang-6-nam-2025-nghi-dinh-117-ve-quan-ly-thue-doi-voi-hoat-dong-kinh-doanh-tren-nen-tang-thuong-mai-dien-tu-nen-tang-so | XÁC NHẬN |
| 04 #23 | VCCI (đăng lại Thời báo Tài chính); LuatVietnam (NQ 198/2025/QH15) | 19/05/2025; 21/05/2025 | https://www.vcci.com.vn/tin-tuc/bo-thue-khoan-voi-ho-kinh-doanh-tu-1-1-2026 ; https://luatvietnam.vn/thue-phi-le-phi/10-chinh-sach-moi-ve-thue-phi-theo-nghi-quyet-198-2025-qh15-565-102213-article.html | XÁC NHẬN |
| 04 #24 | Báo Nhân Dân; Tạp chí Công Thương (NĐ 141/2026) | 29/04/2026; 01/05/2026 | https://nhandan.vn/ho-kinh-doanh-co-doanh-thu-hon-1-ty-dong-phai-dung-hoa-don-dien-tu-post959209.html ; https://tapchicongthuong.vn/chinh-thuc--nang-nguong-chiu-thue-voi-ho-kinh-doanh-len-1-ty-dong-nam--ap-dung-tu-1-1-2026-514336.htm | XÁC NHẬN |
| 04 #25 (căn cứ cập nhật) | EY Việt Nam (NĐ 254/2026 về hóa đơn, chứng từ điện tử) | 16/07/2026 | https://www.ey.com/vi_vn/technical/tax/tax-and-law-updates/nghi-dinh-254-2026-nd-cp-ve-hoa-don-dien-tu-va-chung-tu-dien-tu | Phát hiện mới của file 04 |
| 04 #26 | Cổng TTĐT tỉnh Hà Tĩnh (TT 25/2025/TT-NHNN) | 03/02/2026 | https://hatinh.gov.vn/vi/bai-viet/ho-kinh-doanh-phai-dung-tai-khoan-ngan-hang-dung-ten-dang-ky-tu-13 | XÁC NHẬN |
| 04 #27 | LuatVietnam (TT 18/2026/TT-BTC) | 16/04/2026 | https://luatvietnam.vn/tin-van-ban-moi/truoc-20-4-2026-ho-kinh-doanh-phai-thong-bao-tai-khoan-ngan-hang-vi-dien-tu-cho-co-quan-thue-186-107554-article.html | XÁC NHẬN |
| 04 #28 | VCCI; VnEconomy (Luật BVDLCN) | 15/01/2026; 26/06/2025 | https://www.vcci.com.vn/tin-tuc/luat-bao-ve-du-lieu-ca-nhan-luu-y-ve-hanh-lang-phap-ly-moi-cho-doanh-nghiep ; https://vneconomy.vn/luat-bao-ve-du-lieu-ca-nhan-hanh-vi-mua-ban-du-lieu-ca-nhan-co-the-phat-den-10-lan-khoan-thu-co-duoc-tu-hanh-vi-vi-pham.htm | MỘT PHẦN |
| 04 #29 | Cổng TTĐT Bộ Tư pháp (NĐ 330/2026) | Trang không hiển thị ngày (sau 19/08/2026) | https://moj.gov.vn/portal/tin-tuc/infographic/phat-en-70-trieu-ong-oi-voi-cac-hanh-vi-vi-pham-quy-inh-ve-bao-ve-du-lieu-vi-tri-ca-nhan-va-du-lieu-sinh-trac-hoc-tl2xdh718f.html | XÁC NHẬN |
| 04 #30 | LuatVietnam (TT 15/2024/TT-NHNN) | 17/10/2024 | https://luatvietnam.vn/linh-vuc-khac/quy-trinh-xu-ly-sai-sot-trong-giao-dich-chuyen-tien-theo-quy-dinh-moi-nhat-883-99502-article.html | MỘT PHẦN |
| 04 #31 (và 03 #4) | VPBank: Biểu phí dịch vụ chấp nhận thanh toán (PDF) và thông báo cập nhật biểu phí | Hiệu lực 01/08/2026; thông báo 24/07/2026 | https://www.vpbank.com.vn/-/media/tin-tuc/2026/BIEU-PHI-CAC-DICH-VU-THANH-TOAN-CHAP-NHAN-THE.pdf ; https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/vpbank-thong-bao-cap-nhat-bieu-phi-dich-vu-chap-nhan-thanh-toan | XÁC NHẬN |
| 04 #32 | Báo Đầu tư (ưu đãi MerchantQR, đã hết hạn 26/11/2026) | 03/09/2026 | https://baodautu.vn/mot-ma-qr-da-dang-dau-vao-vpbank-sme-mo-co-hoi-don-khach-quoc-te-cho-doanh-nghiep-viet-d693148.html | MỘT PHẦN |
| 04 #33 | VPBank, Báo cáo thường niên 2025; Tạp chí Tòa án nhân dân | 30/03/2026; 16/04/2026 | https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf ; https://tapchitoaan.vn/sau-sac-hoa-chien-luoc-phan-khuc-vpbank-mo-ra-du-dia-tin-dung-moi-nhu-the-nao15379.html | XÁC NHẬN |
| 04 #34 | CafeF (VPBank NEOBiz) | 15/11/2025 | https://cafef.vn/tri-an-khach-hang-doanh-nghiep-voi-vpbank-neobiz-partner-gathering-2025-18825111514104648.chn | XÁC NHẬN |
| 04 #35 | VnExpress (Shop Thịnh Vượng) | 03/07/2026 | https://vnexpress.net/vpbank-nang-cap-nen-tang-so-shop-thinh-vuong-5093151.html | MỘT PHẦN |
| 04 #36 | VPBank, Performance Pack 2Q26 | 7/2026 | https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/tai-lieu-danh-cho-nha-dau-tu/bao-cao-ket-qua-hoat-dong/2026/Performance-Pack-2Q26.pdf | XÁC NHẬN |
| 04 #37 | Techcombank, BCTN 2025 (khối ngân hàng bán lẻ); Dân trí | BCTN 2025; 28/08/2026 | https://techcombank.com/nha-dau-tu/bao-cao-thuong-nien/2025/khoi-ngan-hang-ban-le ; https://dantri.com.vn/kinh-doanh/techcombank-bien-moi-giao-dich-thanh-nguon-luc-tang-truong-cho-ho-kinh-doanh-20260828200652205.htm | MỘT PHẦN |
| 04 #38 | NAPAS (tiếng Anh), hợp tác với KiotViet | 05/08/2026 | https://en.napas.com.vn/napas-and-kiotviet-partner-to-expand-the-vietqr-payment-ecosystem-184260820095404275.htm | XÁC NHẬN |
| 04 #39 | Sapo, trang giới thiệu | Không ghi ngày | https://www.sapo.vn/sapo-la-gi.html | MỘT PHẦN |
| R2 – W1 | Doanh nghiệp Hội nhập; Vietstock (dẫn VietNamNet): Bộ Tài chính, khoảng 20% hộ có doanh thu trên 1 tỷ đồng/năm (kê khai 6 tháng đầu 2026) | 30/07/2026; 28/07/2026 | https://doanhnghiephoinhap.vn/tang-nguong-len-1-ty-dong-80-ho-kinh-doanh-chinh-thuc-khong-phai-nop-thue-144740.html ; https://vietstock.vn/2026/07/ho-kinh-doanh-lo-kho-ke-khai-thue-bo-tai-chinh-noi-gi-758-1472527.htm | XÁC NHẬN (tỷ lệ); mẫu số chưa rõ |
| R2 – W2 | CafeF đăng lại Thời báo Ngân hàng; Fintech Singapore: Worldpay Global Payments Report 2026, COD khoảng 16% chi tiêu TMĐT năm 2025, dự báo 12% năm 2030 | 25/11/2026; 03/04/2026 | https://cafef.vn/vi-dien-tu-tang-toc-trong-cuoc-dua-thanh-toan-ban-le-188261125070951151.chn ; https://fintechnews.sg/128337/e-commerce/southeast-asia-payment-methods-2026-global-payments-report/ | MỘT PHẦN (chưa đọc báo cáo gốc) |
| R2 – W3 | VnEconomy; Tuổi Trẻ; VietnamBiz: Cục trưởng Cục TMĐT và Kinh tế số nêu 77,5% người tiêu dùng TMĐT chọn trả tiền mặt khi nhận hàng (hội thảo 14/06/2025) | 14/06/2025; 15/06/2025; 15/06/2025 | https://vneconomy.vn/thanh-toan-khong-tien-mat-ho-tro-thuong-mai-dien-tu-dong-luc-tang-truong-kinh-te-so-minh-bach-dong-tien.htm ; https://tuoitre.vn/tang-toc-thanh-toan-khong-tien-mat-bao-mat-di-truoc-20250615082855779.htm ; https://vietnambiz.vn/nghich-ly-tmdt-viet-nam-775-nguoi-tieu-dung-van-chon-thanh-toan-bang-tien-mat-khi-nhan-hang-2025615192910833.htm | XÁC NHẬN (phát biểu); khảo sát gốc không công bố |
| R2 – W4 | Tạp chí Luật sư Việt Nam; Dân trí: VPBank ký hợp tác với Cục Thuế ngày 06/03/2026, giải pháp "all-in-one" cho hộ kinh doanh | 09/03/2026; 09/03/2026 | https://lsvn.vn/vpbank-hop-tac-cuc-thue-ho-tro-5-4-trieu-ho-kinh-doanh-bang-giai-phap-so-all-in-one-a170179.html ; https://dantri.com.vn/kinh-doanh/vpbank-va-cuc-thue-ho-tro-ho-kinh-doanh-thich-ung-co-che-thue-moi-20260309155126491.htm | XÁC NHẬN |
| 03 – ĐỊNH TÍNH | Mô tả tính năng đối thủ: file 03_doi_thu_vpbank.md, bảng 2a (dòng #14–#26) và ma trận 2b. Phần lớn là tài liệu của chính nhà cung cấp; ngày từng nguồn ghi trong file 03 | Theo file 03 | Theo file 03 | Chưa qua file 04; chỉ mô tả |
| ĐỀ BÀI | Đề bài Vòng 2, Chủ đề 2 (bản tiếng Việt) | Hạn nộp 23/12/2026 | Tệp trong thư mục dự án | – |
| Gói dữ liệu | docs/vpbank-merchant-services-snapshot.md (ban tổ chức tóm tắt dịch vụ VPBank); reference/root_causes.csv; reference/sla_policies.csv; reference/merchant_provider_contracts.csv | Ban tổ chức đọc thông tin VPBank ngày 07/12/2026 | Tệp trong gói dữ liệu | Dùng cho cách ghép sản phẩm và quy tắc; phí trong gói dữ liệu không phải phí thật |
