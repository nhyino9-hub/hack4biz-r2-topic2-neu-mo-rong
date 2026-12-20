# Tổng quan chức năng, phạm vi và mức ưu tiên

Nguồn: docs/brd/BRD_DOSANA_v1.1.md

Tài liệu tổng hợp phạm vi chức năng theo module M1–M6 và module nền N, tầng ưu tiên P0/P1/P2/Future, danh mục màn hình SC-0 đến SC-14 và ánh xạ tình huống demo của DOSANA v1.1. Mã định danh và thuật ngữ theo `docs/shared/00_quy_uoc_va_danh_muc.md`. Tài liệu này là bản tổng hợp, không thay thế BRD.

## 1. Tầng ưu tiên

| Tầng | Câu hỏi nghiệp vụ | Cam kết Vòng 2 |
|---|---|---|
| P0 | Tiền của cửa hàng có về đủ và đúng không? | Bắt buộc, không cắt giảm |
| P1 | Dòng tiền đang ổn định hay có vấn đề; cửa hàng có tự chỉnh cấu hình được không? | Bản MVP bổ sung; mô phỏng ở chỗ cần dữ liệu ngoài |
| P2 | Cải thiện dòng tiền bằng cách nào? | Không phát triển; chỉ trình bày trong BRD và slide tầm nhìn (BR-32) |
| Future | Kết nối và mở rộng thế nào? | Không phát triển; lộ trình dài hạn |

Nguyên tắc chung: luật tính toán, AI giải thích, con người phê duyệt. Mọi ngưỡng, quyền và quy tắc nằm trong bảng cấu hình, không viết cứng trong mã nguồn.

## 2. Module nghiệp vụ

AI không là module riêng. Mọi tính năng AI chạy qua bộ quy tắc chung F-07 (module N). Theo bộ mẫu vai trò: Kế toán (Q1, Q2), Quản lý (Q1, Q3, Q4), Chủ cửa hàng (Q1–Q5); RM và Tuân thủ là vai trò phía ngân hàng, chỉ xem.

| Mã | Tên | Câu hỏi nghiệp vụ | Người dùng theo quyền hoặc vai trò |
|---|---|---|---|
| M1 | Dữ liệu | Dữ liệu nạp vào có hợp lệ không? | Kế toán (Q1, Q2); nạp tại SC-8 |
| M2 | Đối soát | Tiền có về đủ và đúng không; đơn nào là ngoại lệ? | Kế toán (Q1); Chủ cửa hàng (Q1) xem dự báo tiền về |
| M3 | Hồ sơ xử lý | Ngoại lệ đang được xử lý đến đâu; ai phụ trách? | Người có Q1–Q4: Q2 sửa nháp, Q3 duyệt và gửi, Q4 đóng hồ sơ; vai trò Kế toán, Quản lý, Chủ cửa hàng |
| M4 | Phê duyệt | Cần bao nhiêu cấp duyệt; vai trò nào duyệt? | Người có Q3 (bộ mẫu: Quản lý cấp 1, Chủ cửa hàng cấp 2) |
| M5 | Tổng quan và báo cáo | Tình hình tiền của cửa hàng ra sao? | Chủ cửa hàng, Kế toán (Q1); RM xem SC-1, SC-10 ở chế độ chỉ xem (P1) |
| M6 | Kênh thu và VPBank | Nên thu tiền qua kênh nào? | Chủ cửa hàng, Kế toán (Q1); RM xem SC-5 ở chế độ chỉ xem (P1) |
| N | Nền tảng và kiểm soát | Ai được làm gì; dữ liệu có được bảo vệ không? | Người có Q5 (Quản trị); Tuân thủ xem SC-14; RM chỉ xem theo phạm vi đồng ý |

## 3. Bản đồ module và tầng

| Module | P0 | P1 | P2 / Future |
|---|---|---|---|
| M1 Dữ liệu | F-01 | – | F-19 (Future) |
| M2 Đối soát | F-02a, F-02b | F-12 | F-25 |
| M3 Hồ sơ xử lý | F-04 (vòng đời), F-05 | F-04 (tự tính lại "còn thiếu" khi nạp sao kê mới) | F-17 |
| M4 Phê duyệt | F-08 | – | – |
| M5 Tổng quan và báo cáo | F-03, F-21 | F-13, F-23 | F-15 |
| M6 Kênh thu và VPBank | F-24, F-06 | F-14, F-22 | F-16, F-18 |
| N Nền tảng và kiểm soát | F-07, F-09, F-10, F-11, F-26 (bộ mẫu), F-27 (bộ mẫu) | F-26, F-27 (màn hình quản trị SC-12, SC-13) | – |
| Ngoài module | – | – | F-20 (Future) |

## 4. Chi tiết từng module

### M1. Dữ liệu

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-01 | Nạp và kiểm tra dữ liệu | P0 | Một định dạng CSV mẫu; xử lý dòng lỗi, thiếu, trùng; nạp lại không cộng đúp |
| F-19 | Kết nối API 24/7, ERP, kế toán | Future | Lộ trình |

### M2. Đối soát

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-02a | Số tiền ròng và ngày tiền về dự kiến từng đơn (Dự báo) | P0 | Đủ 2.400 đơn, 40 cửa hàng |
| F-02b | So khớp, phân loại, gán 22 mã nguyên nhân, xếp ưu tiên (Đánh giá) | P0 | Đủ 2.400 đơn; IN_TRANSIT không bị coi là mất |
| F-28 | Chạy tự động hằng ngày và cảnh báo | P0 | Nút [Chạy hằng ngày] cho người có Q2; bộ kết nối mô phỏng theo ngày đánh giá; cảnh báo AL-00 đến AL-04 trong ứng dụng; bản tin hằng ngày xem trong ứng dụng; lịch chạy thật, kết nối API thật, email hoặc Zalo, F-29 ở lộ trình |
| F-12 | Chạy theo ngày đánh giá, chế độ mô phỏng | P1 | Hai mốc: T2 02/12/2026 (chế độ chuẩn) và T3 04/12/2026 (mô phỏng); không ghi đè chế độ chuẩn; nạp sao kê bổ sung là phần cắt đầu tiên |
| F-25 | Tín hiệu gian lận | P2 | Tầm nhìn |

### M3. Hồ sơ xử lý

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-04 | Chi tiết đơn và vòng đời hồ sơ đến khi đóng | P0; P1 | P0: bảy trạng thái, "Hãng đã phản hồi", "Còn thiếu", vai trò phụ trách (C5), chứng từ khi đóng (C4). P1: tự tính lại "còn thiếu" khi nạp sao kê mới |
| F-05 | AI giải thích và soạn nháp (L1) | P0 | Làm đủ; AI không phản hồi thì màn hình vẫn hiện số liệu của luật |
| F-17 | Đo hiệu quả thu hồi | P2 | Tầm nhìn |

### M4. Phê duyệt

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-08 | Duyệt theo ma trận phê duyệt hai tầng | P0 | Đọc ma trận từ C3 (bộ mẫu); 5 luật cứng; người duyệt cấp cuối gửi |

### M5. Tổng quan và báo cáo

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-03 | Tổng quan cửa hàng: 6 chỉ số đề bài, bản đồ tiền theo bên giữ, danh sách việc | P0 | Đủ 6 chỉ số theo cửa hàng và theo kênh; tách tiền không phải bán hàng |
| F-21 | Báo cáo đối soát theo kỳ (AI tóm tắt L2) | P0 | Dùng lại kết quả đối soát; số trùng màn tổng quan cùng kỳ |
| F-13 | Sức khỏe dòng tiền CS1–CS5 | P1 | MVP; không phải điểm tín dụng; CS3a giữ ngưỡng 0% |
| F-23 | Lịch tiền về theo ngày, tuần | P1 | Chỉ dùng luật; dùng lại kết quả F-02a |
| F-15 | Dự báo nhiều kỳ | P2 | Tầm nhìn |

### M6. Kênh thu và VPBank

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-24 | Khuyến nghị kênh theo cửa hàng | P0 | Bắt buộc cho MCH-018 và MCH-011 |
| F-06 | Phương án VPBank (đề bài mục 6.3) | P0 | Hiện khi điều kiện áp dụng; COD và sàn theo BR-24 v1.1 |
| F-14 | Bản tóm tắt gửi VPBank | P1 | Xem trước và gửi mô phỏng; chỉ khi đồng ý đang bật |
| F-22 | Góc nhìn RM | P1 | Vai trò RM chỉ xem trong F-26; màn hình riêng chỉ xem `RmView` (nhánh `feat/ui-screens-r2`, chấp nhận ngày 19/12/2026, DC-13); chỉ cửa hàng được phân công và đang bật đồng ý chia sẻ |
| F-16 | Tối ưu kênh nâng cao | P2 | Tầm nhìn |
| F-18 | Kết nối nhu cầu tài chính (vay vốn, thấu chi, kết nối tư vấn) | P2 | Chỉ trình bày trong slide; không chấm điểm tín dụng, không đề xuất số tiền vay |

### N. Nền tảng và kiểm soát

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-07 | Bộ quy tắc AI chung | P0 | Che dữ liệu trước khi gửi AI; AI không có quyền ghi; luật kiểm lại đầu ra; AI lỗi vẫn hiện số liệu |
| F-09 | Nhật ký kiểm toán | P0 | Chỉ ghi thêm; gồm thay đổi cấu hình và lần bị chặn quyền |
| F-10 | Ghi nhận và thu hồi đồng ý | P0 | Mặc định tắt, thu hồi được |
| F-11 | Che dữ liệu người mua, tách dữ liệu theo cửa hàng | P0 | Bắt buộc |
| F-26 | Phân quyền theo vai trò (RBAC) | P0; P1 | P0: chạy bằng bộ mẫu Q1–Q5, ba vai trò mẫu, hai vai trò phía ngân hàng. P1: màn hình SC-12 |
| F-27 | Bảng cấu hình | P0; P1 | P0: đọc C1–C6 từ bộ mẫu. P1: màn hình SC-13 |
| F-29 | Máy chủ MCP chỉ đọc để theo dõi hằng ngày | P2 | Lộ trình; công cụ chỉ đọc theo quyền và phạm vi cửa hàng; không có công cụ ghi; dữ liệu người mua đã che; RM chỉ dùng khi cửa hàng đang bật đồng ý chia sẻ với VPBank |

### Ngoài module

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-20 | Mở rộng hộ kinh doanh, F&B | Future | Lộ trình. Hộ một chủ dùng chế độ một chủ: hệ thống tự áp theo loại hình khi đăng ký, chủ hộ tự duyệt, hồ sơ trên 1.000.000đ hoặc đổi sổ sách thêm xác thực lại, không phải mời thêm người duyệt; cửa hàng không tự bật, tắt; cần VPBank xác nhận (BRD 10.5, GA-07). Vòng 2 giữ mức sàn đề bài: hồ sơ cần 2 cấp dừng ở "Chờ duyệt cấp 2" |

## 5. Danh mục màn hình

| Mã | Màn hình | Module | Tầng | Nội dung chính | Tính năng |
|---|---|---|---|---|---|
| SC-0 | Đăng nhập và chọn cửa hàng | N | P0 | Danh tính và phạm vi cửa hàng lấy từ phiên; RM chọn trong danh sách cửa hàng được phân công và đã đồng ý (P1) | F-11, F-26, F-22 |
| SC-1 | Tổng quan cửa hàng | M5 | P0 | 6 chỉ số đề bài theo cửa hàng và kênh; bản đồ tiền theo bên giữ; danh sách việc (tiền thu thừa của khách đứng đầu); bộ chọn ngày đánh giá và nhãn "Mô phỏng" (P1, F-12) | F-03, F-12 |
| SC-2 | Việc cần xử lý | M2 | P0 | Trang đầu sau đăng nhập; khối cảnh báo F-28; kết luận AI một dòng và người phụ trách; lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT; khoản còn trong hạn mang nhãn "Chờ", không có nút khiếu nại | F-02b, F-03 |
| SC-3 | Chi tiết đơn và hồ sơ | M3 | P0 | Khối tiền (số tiền ròng, ngày tiền về dự kiến); dòng gốc, công thức, bằng chứng, nguyên nhân; vai trò phụ trách; khung AI (L1); vòng đời; "Hãng đã phản hồi", "Còn thiếu"; chứng từ; xác nhận "chờ"; đóng hồ sơ | F-02a, F-04, F-05, F-07, F-09 |
| SC-4 | Hàng chờ duyệt | M4 | P0 | Hồ sơ chờ theo cấp; số cấp yêu cầu, vai trò từng cấp; duyệt, từ chối (lý do bắt buộc), gửi; trạng thái "Chờ duyệt cấp N" | F-08, F-09 |
| SC-5 | Kênh thu và phương án VPBank | M6 | P0 | Điểm từng kênh theo bảy tiêu chí; giữ, đổi, thêm, bỏ; phương án VPBank khi đủ điều kiện, có nguồn và ngày hiệu lực; AI (L3) | F-24, F-06 |
| SC-6 | Đồng ý và chia sẻ | N | P0; P1 | Đồng ý theo mục đích (mặc định tắt), lịch sử bật, tắt (P0); xem trước, gửi bản tóm tắt cho VPBank (P1, F-14) | F-10, F-14 |
| SC-7 | Không dùng từ v1.1 | – | – | Góc nhìn RM dùng SC-0, SC-1, SC-5, SC-10 ở chế độ chỉ xem | – |
| SC-8 | Nạp dữ liệu | M1 | P0 | Chọn file theo mẫu; kết quả: dòng hợp lệ, lỗi, thiếu, trùng | F-01 |
| SC-9 | Báo cáo đối soát theo kỳ | M5 | P0 | Chọn kỳ; tổng quan, vấn đề còn tồn, việc đã xử lý; tóm tắt AI 3 ý (L2) | F-21 |
| SC-10 | Sức khỏe dòng tiền | M5 | P1 | CS1–CS5, xếp hạng kèm lý do; tóm tắt AI (L2) | F-13 |
| SC-11 | Lịch tiền về | M5 | P1 | Khoản dự kiến theo ngày, tuần; quá hạn tách riêng | F-23 |
| SC-12 | Quản trị vai trò và tài khoản | N | P1 | Ma trận vai trò × quyền; gán tài khoản | F-26 |
| SC-13 | Quản trị cấu hình | N | P1 | C3–C6; mức sàn hiển thị chỉ đọc; kiểm hợp lệ trước khi lưu | F-27 |
| SC-14 | Nhật ký kiểm toán | N | P0 | Lọc theo hồ sơ, tài khoản, thời gian; chỉ đọc | F-09 |

## 6. Bốn năng lực đề bài mục 6.2 ánh xạ vào module

| Năng lực | Module | Tính năng |
|---|---|---|
| Phân tích (Analyze) | M5 | F-03, F-21 |
| Dự báo (Forecast) | M2; P1 thêm F-23 ở M5 | F-02a, F-23 (P1) |
| Đánh giá (Evaluate) | M2 | F-02b |
| Đề xuất từng ngoại lệ (Recommend) | M3, M4 | F-04, F-05, F-08 |
| Đề xuất từng cửa hàng và phương án VPBank (đề bài mục 6.3) | M6 | F-24, F-06 |
| Bảo vệ người dùng (đề bài mục 6.4) | M4, N | F-08, F-07, F-09, F-10, F-11, F-26 |

## 7. Bốn tình huống demo ánh xạ vào module

| Tình huống | Đơn · cửa hàng | Module | Kết quả mong đợi · hành động và phê duyệt |
|---|---|---|---|
| 1. Tiền đang rủi ro | ORD-00047 · MCH-018 | M2, M3, M4 | COD qua J&T thu 436.000đ, phí hãng 17.540đ; ngày dự kiến 14/09/2026, quá hạn từ 16/09/2026; số cần đòi 418.460đ; COD_NOT_REMITTED; nhóm việc carrier_ops, vai trò phụ trách Kế toán (C5). Soạn yêu cầu đối soát gửi J&T; 1 cấp (dưới 1.000.000đ, không thay đổi sổ sách), vai trò cấp 1 Quản lý; tài khoản duyệt cấp 1 là người duyệt cấp cuối và gửi; theo dõi "còn thiếu" đến khi đóng |
| 2. Tiền của khách | ORD-00373 · MCH-011 | M2, M3, M4 | Hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ, cách nhau 3 phút ngày 14/09/2026; DUPLICATE_CAPTURE; cửa hàng giữ thừa 922.807đ sau phí; ưu tiên 1; nhóm việc payment_ops, vai trò phụ trách Kế toán (C5). Đề xuất hoàn 931.000đ cho khách; 2 cấp vì có bút toán thay đổi sổ sách (Quản lý, rồi Chủ cửa hàng; hai tài khoản khác nhau) |
| 3. Không làm gì, chờ | ORD-02186 · MCH-018 | M2, M3 | COD qua GHTK thu 134.000đ, phí hãng 13.010đ, 120.990đ đang về; ngày dự kiến 02/12/2026, ân hạn đến hết 03/12/2026; IN_TRANSIT; nhãn "Chưa tới hạn, không đòi". Không đòi, không khiếu nại; một người có Q3 xác nhận "chờ" (không phải duyệt). Ngày đánh giá sau 03/12/2026 mà chưa có tiền thì chuyển Quá hạn (mô phỏng, F-12) |
| 4. Tự chọn: hộ kinh doanh (ca kiểm thử phân quyền, thuộc lộ trình) | ORD-01646 · MCH-030 | M4, N | COD qua J&T thu 2.532.000đ, phí hãng 48.980đ; ngày dự kiến 11/11/2026; quá hạn; số cần đòi 2.483.020đ; COD_NOT_REMITTED. 2 cấp vì trên 1.000.000đ; cửa hàng chỉ có một tài khoản có Q3 thì hồ sơ dừng ở "Chờ duyệt cấp 2" (luật cứng 2, 5) |

Góc nhìn cửa hàng và kênh của MCH-018, MCH-011 dùng M5, M6.

## 8. Trong MVP và ngoài MVP

| Hạng mục | Trong MVP | Ngoài MVP / lộ trình | Lý do |
|---|---|---|---|
| Tính tiền và ngày tiền về | Đủ 2.400 đơn, 40 cửa hàng | – | Đề bài mục 6.2 |
| Điều tra sâu | Kênh và loại chênh lệch trọng tâm (mục 3.3) | Các kênh còn lại ở mức cơ bản | Phân khúc |
| Tiền mặt | Hiện chênh két theo ngày, nhãn "chưa đối soát" | Đối soát sâu | Đề bài cho phép bỏ; không có bên thứ ba trả tiền về để đối chiếu; chống rửa tiền cần quy trình riêng (B5) |
| Phân quyền và cấu hình | P0 chạy bằng bộ mẫu C1–C6; P1 có màn hình quản trị SC-12, SC-13 | – | C1 |
| Kết nối cổng, sàn, hãng vận chuyển | Giả lập | Gọi API thật (F-19) | Đề bài mục 6.1 |
| Cập nhật dữ liệu theo thời gian | Mức 1: mô phỏng theo ngày đánh giá, hai mốc T2 02/12/2026 và T3 04/12/2026 (P1); mức 2: nạp sao kê bổ sung (P1, cắt đầu tiên khi trễ) | Mức 3: API tự động | Cần từng bên xác nhận (GA-11, GA-15); B3 |
| Nhúng vào kênh số VPBank (NEOBiz) | Ứng dụng web độc lập; luật tách khỏi giao diện | Lộ trình | Cần VPBank đồng ý (GA-08) |
| Cho vay theo doanh thu đã xác minh | Chỉ bước ghi nhận đồng ý | Lộ trình (F-18) | Cần thẩm định riêng của ngân hàng (B4) |
| VietQR động, tài khoản ảo theo từng đơn | – | Lộ trình | Ghi chú nghiệp vụ của đề bài |

## 9. Thứ tự cắt giảm khi trễ tiến độ

Áp dụng khi phần P1 có nguy cơ không hoàn thành trước hạn nộp. Cắt theo thứ tự dưới đây; dừng cắt khi tiến độ đủ. P0 không cắt.

| Thứ tự | Phần cắt | Phần giữ lại | Ảnh hưởng |
|---|---|---|---|
| 1 | F-12: nạp sao kê bổ sung | F-12 với hai mốc T2, T3 | BR-10 còn chọn mốc ngày; không còn mức cập nhật 2 |
| 2 | F-23 Lịch tiền về | Ngày tiền về dự kiến từng đơn (F-02a, P0) | UC-03 chỉ còn phần P0; BR-09 không làm |
| 3 | Màn hình quản trị F-26, F-27 (SC-12, SC-13) | Bộ mẫu cấu hình C1–C6 (P0) | BR-34, UC-17, UC-18 không làm; cấu hình sửa bằng dữ liệu cấu hình |
| 4 | F-14 Bản tóm tắt gửi VPBank; F-22 Góc nhìn RM | Ghi nhận đồng ý (F-10, P0) | BR-13, BR-26 không làm |
| 5 | F-13 Sức khỏe dòng tiền | 6 chỉ số tổng quan (F-03, P0) | BR-12 không làm |

## 10. Phụ lục: đối chiếu nhóm cũ G1–G9 với module mới

| Nhóm cũ | Module mới |
|---|---|
| G1 Nạp, chuẩn hóa dữ liệu | M1 |
| G2 Tính tiền và dự báo | M2 (F-02a); F-23 sang M5 |
| G3 Đối soát và điều tra | M2 (F-02b); F-04 sang M3 |
| G4 Tổng quan và chỉ số | M5 |
| G5 Đề xuất, phê duyệt, theo dõi | M3 (F-04, F-05), M4 (F-08); F-07, F-09 sang N |
| G6 Đề xuất kênh và VPBank | M6 |
| G7 Dòng tiền và RM | F-12 sang M2; F-13 sang M5; F-14, F-22 sang M6 |
| G8 Bảo vệ người dùng | N |
| G9 Tầm nhìn | Bỏ; mỗi tính năng P2 nằm ở cột P2 của module của nó |
