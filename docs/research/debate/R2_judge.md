# Vòng 2 – Phán quyết cuối và quyết định chốt

> **Hồ sơ lịch sử, đã thay thế một phần sau feedback 12/12/2026.** Tiêu chí khớp demo/phủ merchant và các kết luận loại F&B dựa trên dataset không dùng để chọn thị trường. Quyết định hiện hành và giới hạn bằng chứng ở [07_phuong_phap_chon_phan_khuc.md](../07_phuong_phap_chon_phan_khuc.md), [khách hàng mục tiêu](../../KHACH_HANG_MUC_TIEU.md) và [ROI hiện hành](../06_mo_hinh_roi.md). Giữ nội dung tranh luận bên dưới để tra cứu lịch sử.

- Dự án: Hack4Biz 2026, Vòng 2, Chủ đề 2 "AI Merchant Revenue Assurance Agent" (VPBank). Hạn nộp 23:59 ngày 23/12/2026.
- Ngày viết: 12/12/2026. Vai trò: người chấm cuối, kiêm biên tập bản cuối. Không có vòng 3.
- Đã đọc: đề bài; research/00–04; R1_judge.md; R2_proposer.md; R2_critic.md.
- Đã tự kiểm: (1) mở lại 2 URL của VPBank ngày 12/12/2026: PDF biểu phí (3 trang, đọc trực tiếp) và trang thông báo (đề ngày 24/07/2026, "hiệu lực từ ngày 01/08/2026 đến khi có thông báo mới"); (2) chạy lại trên CSV: giao dịch thẻ, ví, QR của MCH-018 và MCH-011, 8 đơn trong phụ lục demo, phép chia 23/17. Số kiểm trên CSV là [DỮ LIỆU giả], chỉ để kiểm, không phải bằng chứng thị trường.

## 1. Phán quyết 5 vấn đề

| # | Vấn đề | Phán quyết | Lý do ngắn | Sửa ở bản cuối |
|---|---|---|---|---|
| N1 | Phí EcomPay thiếu phần cổng quốc tế; áp sai điều kiện miễn phí thuê POS cho MCH-018; thiếu dòng "Quầy: QR cổng" | **ĐÚNG** | PDF khớp từng mức phản biện nêu (mục 2). CSV khớp: MCH-018 có 2 giao dịch thẻ tại quầy trong 3 tháng (371.000đ, 218.000đ); trên web 8 giao dịch thẻ, 2 là thẻ quốc tế (281.000đ + 410.000đ = 691.000đ); MCH-011 có 4 giao dịch thẻ web, 2 quốc tế; doanh số không tiền mặt tại quầy của MCH-018 cao nhất 2.297.000đ/tháng, xa ngưỡng 60 triệu. Chỉnh nhỏ: phí tokenization chỉ thu khi dùng; MerchantQR ở quầy không thay được việc quẹt hay chạm thẻ | Mục 7.1, 7.4, 8.1 (GĐ6), Phụ lục A.2 |
| N2 | Hai hàm ý pháp lý nói quá văn bản | **ĐÚNG** | (a) 04 #30 ghi khách hàng có ít nhất 60 ngày để yêu cầu tra soát, nên "phát hiện trong vài ngày" là sai. (b) 04 #26, #27: tài khoản phải đúng tên hộ, hộ được khai nhiều tài khoản và ví; không có nghĩa vụ chỉ dùng 1 tài khoản. Câu thay ở (a) được viết hẹp hơn đề xuất của phản biện: không khẳng định TT 15/2024 áp cho thẻ và ví, vì file 04 chưa kiểm phạm vi; chỉ nói tiền ở hãng vận chuyển và sàn do hợp đồng điều chỉnh [ĐỀ BÀI] | Mục 2.4, 7.5 |
| N3 | Định nghĩa bỏ ngỏ người bán online chỉ dùng cổng thanh toán | **ĐÚNG** | Tiêu chí (ii) chỉ tính COD hoặc sàn, nhưng phát biểu vấn đề có "cổng thanh toán". Thêm nhóm loại trừ thứ 7 (kèm giả định GĐ10), sửa câu vấn đề. Phép chia 23/17 không đổi vì dữ liệu không có cửa hàng loại này | Mục 1.1, 1.2, 1.5, 8.1 |
| N4 | Bảng điểm dùng ngôn ngữ tranh luận; câu "không thua trong mọi trường hợp" sai | **ĐÚNG** | 3,60 < 3,65: trường hợp cuối thấp hơn 0,05 điểm, chỉ giữ được nhờ luật hòa. Lỗi này có từ phán quyết vòng 1. Đổi tên tiêu chí "Khớp demo" thành "Phủ phạm vi bắt buộc của đề bài" | Mục 4 |
| N5 | 4 chỗ nhãn nguồn | **ĐÚNG** | (a) mốc 6% của TikTok Shop là VCCI 04/05/2026, 1 nguồn (02 #4); (b) 04 #13 chỉ xác nhận số ước tính của Metric, không xác nhận "toàn bộ đi qua ví sàn"; (c) tỷ lệ 0,1% không có nguồn, dễ bị đọc thành ước tính thất thoát, nên xóa; (d) bài gốc ghi "ký Biên bản ghi nhớ" | Mục 1.4, 2.3, 2.5, 3.1, 3.3, 7.5 |

**Thêm khi biên tập (cùng nguyên tắc "xếp hạng trung thực" với N1):**
- Hợp đồng giả lập của MCH-018 và MCH-011 thu 0% với VietQR và chuyển khoản, nên MerchantQR (0,3%) đắt hơn về phí; bù lại có QR động theo đơn. Ngược lại, MerchantQR rẻ hơn QR cổng (0,88% trong hợp đồng giả lập). Thẻ ghi nợ nội địa trên web qua EcomPay (0,7% + 1.500đ) rẻ hơn mức 1,76% giả lập khi đơn từ khoảng 142.000đ. Bản cuối ghi đúng chiều so sánh cho từng kênh (mục 7.4, Phụ lục A.2).
- Dòng COD của Worldpay bỏ chữ "theo giá trị", vì báo trong nước không ghi rõ đo theo giá trị hay số đơn (chính phản biện lưu ý ở mục 3.3 của R2_critic.md).

## 2. Biểu phí VPBank đã kiểm lại (PDF, đọc 12/12/2026; mọi mức chưa VAT)

- **I. POS, SoftPOS:** thẻ ghi nợ nội địa 0,7%; thẻ quốc tế phát hành trong nước 1,2–2,2%, ở nước ngoài 3,5–3,8%. Thuê POS 3G 160.000đ, SmartPOS 200.000đ mỗi tháng, chỉ miễn khi tổng giao dịch qua máy trong tháng từ 60 triệu đồng. SoftPOS 50.000đ mỗi tháng (đơn vị chấp nhận thanh toán thông thường), chỉ miễn khi từ 100 triệu đồng.
- **II. MerchantQR:** VietQR Pay 0,3%; VietQR Global 0,6%; thẻ quốc tế qua QR 0,6–2,2% (phát hành trong nước), 1,5–3,8% (ở nước ngoài).
- **III.1. Thanh toán trực tuyến (EcomPay):** thẻ ghi nợ nội địa 0,7%; thẻ quốc tế 1,4–2,2% (trong nước), 3,5–3,8% (nước ngoài).
- **III.2.a. Cổng quốc tế, đơn vị thông thường:** phí xử lý 3.000đ (Cybersource) hoặc 2.500đ (MPGS) mỗi giao dịch; phí duy trì 700.000đ/MID/tháng; phí tokenization theo bậc (từ 1.500đ trở xuống) nếu dùng.
- **III.2.b. Cổng nội địa:** phí xử lý 1.500đ mỗi giao dịch; phí duy trì tháng và phí tokenization: miễn phí.

## 3. Quyết định cuối

- **Phân khúc chọn:** người bán hàng hóa có kênh online tự vận hành và có tiền nằm ở bên thứ ba (hãng COD hoặc sàn); gồm công ty nhỏ và vừa chưa dùng ERP và hộ kinh doanh có đăng ký. Trọng tâm theo loại chênh lệch: tiền của khách (ưu tiên 1) và tiền nằm ở bên thứ ba. Tình huống 4: ORD-01646 (MCH-030), phần phụ ORD-00418.
- **Điểm cuối: 4,20/5** = 4×0,25 + 4×0,20 + 5×0,20 + 4×0,20 + 4×0,15. Không hạ điểm Giá trị VPBank: N1 đã sửa, và so sánh phí trung thực là đúng yêu cầu mục 6.3 của đề bài. Phương án dự phòng (người bán đa kênh mọi quy mô) 3,65, không chọn.
- **Độ nhạy:** Giá trị VPBank 4→3: 4,00. Phủ phạm vi đề bài 5→4: 4,00. Cả hai: 3,80. Thêm Bằng chứng 4→3: 3,60, thấp hơn phương án dự phòng 0,05 điểm; luật hòa (chênh dưới 0,3 thì chọn phạm vi hẹp hơn) vẫn giữ phân khúc chọn.

## 4. Rủi ro còn lại, đã ghi vào tài liệu cuối (mục 8.2)

1. Giá trị VPBank ở COD và sàn chỉ là CASA và dữ liệu, đều là giả định. Với người bán nhỏ, phương án VPBank đắt hơn ở POS (phí thuê), cổng quốc tế (phí tháng) và VietQR (so với nhận chuyển khoản 0%).
2. TAM và SAM phụ thuộc 3 giả định c, d, f; cần phỏng vấn nhanh trước 20/12/2026.
3. Nhóm loại trừ thứ 7 dựa trên giả định "cổng thanh toán dễ tự khớp hơn" (GĐ10).
4. Văn bản pháp lý còn được sửa (TT 15/2024, NĐ 117/2025); số Tổng điều tra kinh tế 2026 là số sơ bộ.
5. Thời gian tiền về, phí ví và QR qua EcomPay, cách tính MID chưa có nguồn; phải hỏi kênh Q&A.
6. Câu "chưa tìm thấy đối thủ" có thể sai; lộ dữ liệu người mua; hộ chỉ có 1 người duyệt.

## 5. Sản phẩm

- Bản cuối cho BA: `Nghien_cuu_thi_truong_va_phan_khuc.md` ở thư mục gốc dự án. Đã bỏ mục 0 (theo dõi tranh luận) và ngôn ngữ tranh luận; các file trong research/debate/ giữ nguyên làm hồ sơ.
