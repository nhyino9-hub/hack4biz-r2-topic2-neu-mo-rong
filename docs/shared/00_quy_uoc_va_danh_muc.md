# Quy ước tài liệu và danh mục định danh (v1.1)

Tài liệu này là hợp đồng chung cho mọi tài liệu của dự án DOSANA từ phiên bản 1.1. Khi có mâu thuẫn, thứ tự áp dụng: (1) đề bài `docs/de-bai/DE_BAI_V2_tieng_viet.md`; (2) `docs/brd/02_chot_brainstorm_gop_y_mentor.md`; (3) tài liệu này; (4) `docs/brd/BRD_DOSANA_v1.0.md`.

Định dạng bàn giao: chỉ Markdown (`.md`). Không xuất `.docx`. Sơ đồ dùng Mermaid trong `.md` hoặc ảnh PNG/SVG đặt trong thư mục `img/` cạnh file dùng ảnh.

## 1. Văn phong

| Quy tắc | Áp dụng |
|---|---|
| Kiểu văn bản | Tài liệu đặc tả kỹ thuật – nghiệp vụ. Câu khẳng định, ngắn, một ý. Ưu tiên bảng, danh sách đánh số, mã định danh |
| Không dùng | Lối kể chuyện, câu dẫn dắt ("Trước hết", "Như chúng ta thấy", "Hãy cùng"), ngôi thứ nhất và thứ hai ("chúng tôi", "bạn", "mình"), câu hỏi tu từ, cảm thán, emoji, từ cường điệu ("tuyệt vời", "mạnh mẽ", "toàn diện") |
| Mở đầu mỗi file | Một đoạn 1–3 câu nêu phạm vi tài liệu; sau đó vào nội dung |
| Con số | Mỗi con số có nguồn (mã S-xx, Phụ lục của đề bài, bảng dữ liệu BTC) hoặc nhãn giả định (GA-xx). Không tự tạo số liệu thị trường |
| Tham chiếu | Dẫn bằng mã: BR-xx, UC-xx, US-xx, SC-x, F-xx, P-xx, QT-xx, GA-xx, RR-xx, KPI-xx, ND-xx, S-xx |
| Ngôn ngữ | Tiếng Việt có dấu. Thuật ngữ tiếng Anh chỉ dùng khi là tên trường dữ liệu, mã trạng thái BTC hoặc tên sản phẩm; lần đầu kèm giải nghĩa |
| Trạng thái chưa chốt | Ghi "Cần xác nhận: …" kèm bên xác nhận; không để câu mơ hồ |

## 2. Thuật ngữ chuẩn

| Dùng | Không dùng | Định nghĩa |
|---|---|---|
| cửa hàng | shop, merchant (trừ tên trường, tên đề bài) | Đơn vị kinh doanh dùng DOSANA; dữ liệu tách theo cửa hàng |
| chủ cửa hàng | chủ shop | Người đại diện cửa hàng |
| ngoại lệ | lỗi, case lỗi | Đơn có `is_exception = 1` sau đối soát |
| hồ sơ | ticket, case | Đối tượng theo dõi xử lý một ngoại lệ, có vòng đời (mục 7) |
| nháp | bản thảo | Nội dung đề xuất (khiếu nại, hoàn tiền, chỉnh sổ) do AI soạn, người có quyền Sửa nháp được sửa |
| quyền | permission | Đơn vị thao tác nhỏ nhất (mục 5.1) |
| vai trò | role | Tập quyền có tên (mục 5.2) |
| tài khoản | user | Danh tính đăng nhập, gán một hoặc nhiều vai trò |
| ma trận phê duyệt | maker-checker matrix | Bảng điều kiện → số cấp → vai trò duyệt từng cấp (mục 6) |
| mức sàn | – | Tầng ma trận do ngân hàng đặt, cửa hàng không sửa |
| mức của cửa hàng | – | Tầng ma trận do cửa hàng cấu hình, chỉ được chặt hơn mức sàn |
| còn thiếu / còn phải hoàn / còn chênh sổ | – | Số còn phải xử lý của hồ sơ, tính theo hướng dòng tiền (mục 16, D-15) |
| chứng từ | evidence file | Tài liệu bắt buộc để đóng hồ sơ (bảng cấu hình C4) |
| bên giữ tiền | – | Hãng vận chuyển, sàn, cổng thanh toán, ngân hàng đang giữ khoản tiền |
| tiền đang rủi ro | open exposure | `open_exposure_vnd` dương, không gồm IN_TRANSIT |
| tuổi nợ | ageing | Số ngày từ ngày tiền về dự kiến đến ngày đánh giá |
| ngày đánh giá | ngày chốt (khi nói về F-12) | Tham số thời điểm chạy đối soát |
| chế độ chuẩn / chế độ mô phỏng | – | Chế độ chuẩn chạy tại P-01; chế độ mô phỏng (F-12) không ghi đè chế độ chuẩn |

## 3. Module

| Mã | Tên | Thư mục | Câu hỏi nghiệp vụ |
|---|---|---|---|
| M1 | Dữ liệu | `docs/functions/M1_du_lieu` | Dữ liệu nạp vào có hợp lệ không? |
| M2 | Đối soát | `docs/functions/M2_doi_soat` | Tiền có về đủ và đúng không; đơn nào là ngoại lệ? |
| M3 | Hồ sơ xử lý | `docs/functions/M3_ho_so_xu_ly` | Ngoại lệ đang được xử lý đến đâu; ai phụ trách? |
| M4 | Phê duyệt | `docs/functions/M4_phe_duyet` | Cần bao nhiêu cấp duyệt; vai trò nào duyệt? |
| M5 | Tổng quan và báo cáo | `docs/functions/M5_tong_quan_bao_cao` | Tình hình tiền của cửa hàng ra sao? |
| M6 | Kênh thu và VPBank | `docs/functions/M6_kenh_thu_vpbank` | Nên thu tiền qua kênh nào? |
| N | Nền tảng và kiểm soát | `docs/functions/N_nen_tang_kiem_soat` | Ai được làm gì; dữ liệu có được bảo vệ không? |

AI không là module riêng. Mọi tính năng AI chạy qua bộ quy tắc chung F-07 (module N).

## 4. Danh mục tính năng (F)

| Mã | Tính năng | Module | Tầng | MoSCoW |
|---|---|---|---|---|
| F-01 | Nạp và kiểm tra dữ liệu | M1 | P0 | Must |
| F-02a | Số tiền ròng và ngày tiền về dự kiến từng đơn (Forecast) | M2 | P0 | Must |
| F-02b | So khớp, phân loại, gán 22 mã nguyên nhân, xếp ưu tiên (Evaluate) | M2 | P0 | Must |
| F-12 | Chạy theo ngày đánh giá, chế độ mô phỏng (mốc T2, T3) | M2 | P1 | Should |
| F-25 | Tín hiệu gian lận | M2 | P2 | Won't |
| F-28 | Chạy tự động hằng ngày và cảnh báo | M2 | P0 | Must |
| F-04 | Chi tiết đơn và vòng đời hồ sơ đến khi đóng | M3 | P0 (vòng đời); P1 (tự tính lại "còn thiếu" khi nạp sao kê mới) | Must |
| F-05 | AI giải thích và soạn nháp | M3 | P0 | Must |
| F-17 | Đo hiệu quả thu hồi | M3 | P2 | Won't |
| F-08 | Duyệt theo ma trận phê duyệt hai tầng | M4 | P0 | Must |
| F-03 | Tổng quan cửa hàng: 6 chỉ số đề bài, bản đồ tiền theo bên giữ, danh sách việc | M5 | P0 | Must |
| F-21 | Báo cáo đối soát theo kỳ | M5 | P0 | Should |
| F-13 | Sức khỏe dòng tiền CS1–CS5 | M5 | P1 | Should |
| F-23 | Lịch tiền về theo ngày, tuần | M5 | P1 | Should |
| F-15 | Dự báo nhiều kỳ | M5 | P2 | Won't |
| F-24 | Khuyến nghị kênh theo cửa hàng | M6 | P0 | Must |
| F-06 | Phương án VPBank (đề bài 6.3) | M6 | P0 | Must |
| F-14 | Bản tóm tắt gửi VPBank (gửi mô phỏng) | M6 | P1 | Should |
| F-22 | Góc nhìn RM (vai trò chỉ xem, không có màn hình riêng) | M6 | P1 | Should |
| F-16 | Tối ưu kênh nâng cao | M6 | P2 | Won't |
| F-18 | Kết nối nhu cầu tài chính (vay vốn, thấu chi, kết nối tư vấn) | M6 | P2 | Won't |
| F-07 | Bộ quy tắc AI chung | N | P0 | Must |
| F-09 | Nhật ký kiểm toán | N | P0 | Must |
| F-10 | Ghi nhận và thu hồi đồng ý | N | P0 | Must |
| F-11 | Che dữ liệu người mua, tách dữ liệu theo cửa hàng | N | P0 | Must |
| F-26 | Phân quyền theo vai trò (RBAC) | N | P0 (chạy bằng bộ mẫu); P1 (màn hình quản trị) | Must |
| F-27 | Bảng cấu hình | N | P0 (chạy bằng bộ mẫu); P1 (màn hình quản trị) | Must |
| F-29 | Máy chủ MCP chỉ đọc để theo dõi hằng ngày | N | P2 | Won't |
| F-19 | Kết nối API 24/7, ERP, kế toán | M1 | Future | Won't |
| F-20 | Mở rộng hộ kinh doanh, F&B | – | Future | Won't |

## 5. Phân quyền (F-26)

### 5.1 Quyền (cố định, hệ thống định sẵn)

| Mã | Quyền | Cho phép |
|---|---|---|
| Q1 | Xem | Đọc số liệu, đơn, hồ sơ, báo cáo của cửa hàng |
| Q2 | Sửa nháp và nhập liệu | Sửa nội dung nháp do AI soạn; tạo nháp thủ công; nạp dữ liệu (SC-8); chạy lại đối soát; ghi nhận "Hãng đã phản hồi" |
| Q3 | Duyệt và gửi | Duyệt một cấp của hồ sơ; người duyệt cấp cuối thực hiện gửi; xác nhận "chờ" với khoản IN_TRANSIT |
| Q4 | Đóng hồ sơ | Xác nhận chuyển "Chờ xác nhận đóng" → "Đã đóng" |
| Q5 | Quản trị | Quản lý vai trò, tài khoản, cấu hình trong giới hạn mức sàn; bật, tắt đồng ý |

### 5.2 Vai trò

Hai loại vai trò:

- **Vai trò của cửa hàng:** cửa hàng tự tạo từ Q1–Q5, gán cho tài khoản; một tài khoản có thể có nhiều vai trò. Bộ mẫu:

| Vai trò mẫu | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| Kế toán | ✓ | ✓ | | | |
| Quản lý | ✓ | | ✓ | ✓ | |
| Chủ cửa hàng | ✓ | ✓ | ✓ | ✓ | ✓ |

- **Vai trò phía ngân hàng:** định sẵn, cửa hàng không sửa, chỉ xem.

| Vai trò | Phạm vi |
|---|---|
| RM | Chỉ cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; xem SC-1, SC-5, SC-10 ở chế độ chỉ xem; không thấy dữ liệu người mua |
| Tuân thủ | Xem nhật ký kiểm toán (SC-14), cờ tín hiệu cần rà soát tuân thủ (BR-04, GA-18); không thao tác nghiệp vụ |

## 6. Ma trận phê duyệt (F-08, F-27)

**Mức sàn (ngân hàng đặt, cửa hàng không sửa; P-05, đề bài 6.4):**

| Điều kiện | Số cấp tối thiểu |
|---|---|
| Hành động thực thi ≤ 1.000.000đ, không thay đổi sổ sách | 1 |
| Hành động thực thi > 1.000.000đ | 2 |
| Mọi thay đổi sổ sách (kể cả xóa nợ), mọi mức tiền | 2 |
| Xác nhận "chờ" với khoản IN_TRANSIT | 1 người có quyền Q3 xác nhận (không phải duyệt) |

**Mức của cửa hàng (bộ mẫu):** cấp 1 = vai trò Quản lý; cấp 2 = vai trò Chủ cửa hàng. Cửa hàng chỉ được làm chặt hơn mức sàn: hạ ngưỡng, thêm cấp, thu hẹp vai trò được duyệt. Lưu cấu hình nới lỏng hơn mức sàn bị từ chối.

**Luật cứng (không cấu hình):**

1. AI không duyệt, không gửi, không có quyền gọi API ghi; mọi hành động thực thi có người duyệt có tên, danh tính lấy từ phiên đăng nhập.
2. Các cấp của cùng một hồ sơ do các tài khoản khác nhau thực hiện.
3. Khi hồ sơ cần từ hai cấp, tài khoản đã sửa nháp không duyệt cấp cuối.
4. Mọi thao tác ghi nhật ký kiểm toán, chỉ ghi thêm.
5. Không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N" và hiển thị trạng thái đó.

## 7. Vòng đời hồ sơ (F-04, BR-16)

| Từ | Sang | Điều kiện | Người thực hiện |
|---|---|---|---|
| – | Phát hiện | Luật xác định ngoại lệ (không gồm NONE, IN_TRANSIT) | Hệ thống |
| Phát hiện | Chờ duyệt | Có nháp (AI soạn; người có Q2 sửa nếu cần); luật đã kiểm lại số liệu; hệ thống tra ma trận ra số cấp | Hệ thống |
| Chờ duyệt | Phát hiện | Từ chối ở bất kỳ cấp nào, kèm lý do | Người có Q3 |
| Chờ duyệt | Đã duyệt | Đủ số cấp theo ma trận, thỏa luật cứng | Người có Q3 |
| Đã duyệt | Đã gửi | Người duyệt cấp cuối bấm gửi (gửi tới bên thứ ba giả lập) | Người có Q3 |
| Đã gửi | Đang theo dõi | Tự động sau khi gửi | Hệ thống |
| Đang theo dõi | Đang theo dõi | Còn thiếu > 0 (kể cả tiền về một phần) | Hệ thống |
| Đang theo dõi | Chờ xác nhận đóng | Còn thiếu = 0, hoặc có quyết định xử lý phần còn thiếu (ví dụ xóa nợ) đã duyệt theo ma trận (dòng "thay đổi sổ sách") | Hệ thống |
| Chờ xác nhận đóng | Đã đóng | Người có Q4 xác nhận; đủ chứng từ theo bảng C4 | Người có Q4 |

Trường của hồ sơ bổ sung ở v1.1: **Hãng đã phản hồi** (ngày, nội dung; người dùng ghi nhận; không đổi trạng thái) và **Còn thiếu** (luật tính). Không tồn tại đường tự đóng. Khoản còn thiếu không rời danh sách việc trước khi "Đã đóng". P1: nạp sao kê mới thì "còn thiếu" được tính lại tự động.

Ví dụ chuẩn: ORD-00047 cần thu 418.460đ; sao kê ghi nhận 300.000đ → còn thiếu 118.460đ, trạng thái "Đang theo dõi"; ghi nhận đủ → còn thiếu 0đ, "Chờ xác nhận đóng".

## 8. Bảng cấu hình (F-27, BR-31)

| Mã | Bảng | Trường chính | Bộ mẫu P0 |
|---|---|---|---|
| C1 | Quyền | mã, tên | Q1–Q5 (mục 5.1), không sửa |
| C2 | Vai trò và gán tài khoản | vai trò, danh sách quyền, loại (cửa hàng / ngân hàng); tài khoản, cửa hàng, vai trò | Mục 5.2 |
| C3 | Ma trận phê duyệt | tầng (sàn / cửa hàng), loại hành động, ngưỡng tiền, có thay đổi sổ sách, số cấp, vai trò mỗi cấp, phiên bản | Mục 6 |
| C4 | Chứng từ khi đóng | cách xử lý, loại chứng từ bắt buộc | Tiền về đủ: dòng sao kê khớp (hệ thống tự gắn). Xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền. Hoàn tiền cho khách: chứng từ hoàn tiền + quyết định đã duyệt |
| C5 | Mã nguyên nhân → vai trò phụ trách | mã nguyên nhân, nhóm việc (`default_owner`), vai trò phụ trách | `carrier_ops`, `payment_ops`, `marketplace_ops`, `bank_recon`, `merchant_finance` → Kế toán; `store_ops` → Quản lý. Nhóm việc giữ nguyên làm nhãn |
| C6 | Tham số | mã P-xx, giá trị, đơn vị, nguồn, hiệu lực từ, phiên bản | BRD mục 10.2 (P-01 đến P-18); P-12 viết lại theo mục 6 |

P0: hệ thống đọc C1–C6 từ cấu hình (bộ mẫu). P1: màn hình SC-12, SC-13 để sửa. Mọi thay đổi cấu hình ghi nhật ký kèm phiên bản.

## 9. Yêu cầu nghiệp vụ thay đổi ở v1.1

Các BR không liệt kê dưới đây giữ nguyên văn BRD v1.0. Cột theo mẫu: Mã | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm.

| Mã | Yêu cầu (v1.1) | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|
| BR-10 | Giữ nguyên v1.0; bổ sung: phạm vi MVP gồm mốc T2 (02/12/2026, chế độ chuẩn) và T3 (04/12/2026, mô phỏng); nạp sao kê bổ sung là phần cắt đầu tiên khi trễ tiến độ | Should | P1 | Điểm nhấn B; ND-02 | Như v1.0 |
| BR-15 | Với mỗi ngoại lệ, đưa hành động, vai trò phụ trách, đường duyệt và bằng chứng theo bảng quyết định 22 mã (mục 10.4). Vai trò phụ trách lấy từ bảng cấu hình C5 | Must | P0 | Đề bài 6.2 (Recommend) | 4 tình huống có đủ hành động, vai trò phụ trách, đường duyệt, bằng chứng |
| BR-16 | Vòng đời hồ sơ theo mục 7 của tài liệu quy ước: 7 trạng thái; trường "Hãng đã phản hồi" và "Còn thiếu"; chuyển sang "Chờ xác nhận đóng" khi còn thiếu = 0 hoặc có quyết định xử lý đã duyệt; đóng khi người có Q4 xác nhận và đủ chứng từ C4; tiền về một phần giữ "Đang theo dõi"; không tự đóng. P1: tự tính lại còn thiếu khi nạp sao kê mới | Must | P0, P1 | Điểm nhấn C; ND-12; góp ý mentor 16/12 | ORD-00047 với 300.000đ về: còn thiếu 118.460đ, "Đang theo dõi"; không có đường tự đóng (KPI-15) |
| BR-19 | Giữ nguyên v1.0; người xác nhận "chờ" là tài khoản có Q3 | Must | P0 | Như v1.0 | Như v1.0 |
| BR-21 | Duyệt theo ma trận phê duyệt hai tầng (mục 6): mức sàn do ngân hàng đặt; mức của cửa hàng chỉ chặt hơn; mỗi cấp chỉ định vai trò; 5 luật cứng | Must | P0 | Đề bài 6.4; ND-09; góp ý mentor 16/12 | ORD-00373, ORD-01646 cần hai tài khoản khác nhau; một tài khoản duyệt hai cấp bị chặn (KPI-04); lưu cấu hình nâng ngưỡng sàn bị từ chối |
| BR-24 | Giữ nguyên v1.0; thay câu cuối bằng: với COD, gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD; với sàn, ghi "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp"; phí chưa công bố ghi "Cần VPBank xác nhận" | Must | P0 | Đề bài 6.3; ND-07 | SC-5 của MCH-018, MCH-011 hiện đúng theo điều kiện |
| BR-26 | Vai trò phía ngân hàng RM: chỉ xem; chỉ cửa hàng được phân công và đang bật đồng ý; thu hồi đồng ý thì cửa hàng rời phạm vi ngay; dùng SC-1, SC-5, SC-10 ở chế độ chỉ xem, không có màn hình riêng; không thấy dữ liệu người mua | Should | P1 | Đề bài mục 3 (người dùng RM) | Cửa hàng chưa đồng ý không xuất hiện trong danh sách chọn của RM |
| BR-27 | Kết nối nhu cầu tư vấn: chuyển sang tầm nhìn, thuộc F-18 | Won't | P2 | Quyết định 16/12 (A6) | Không phát triển trong Vòng 2 |
| BR-31 | Sáu bảng cấu hình C1–C6 (mục 8) thay cho gắn cứng; không gắn cứng theo mã đơn; mọi thay đổi ghi nhật ký kèm phiên bản | Must | P0 | Khả năng đáp ứng thay đổi; P-05, P-12 | Đổi giá trị cấu hình thì kết quả đổi mà không sửa mã nguồn |
| BR-32 | Phạm vi tầm nhìn: F-15 đến F-20, F-25 và BR-27 | Won't | P2, Future | Mục 6 | Không phát triển trong Vòng 2 |
| BR-33 | Phân quyền theo vai trò: quyền Q1–Q5 → vai trò → tài khoản; cửa hàng tự tạo vai trò; một tài khoản nhiều vai trò; Backend kiểm quyền ở mọi API ghi; vai trò phía ngân hàng (RM, Tuân thủ) định sẵn, chỉ xem | Must | P0 (bộ mẫu) | Góp ý mentor 16/12; đề bài 6.4 | Tài khoản thiếu Q3 gọi API duyệt nhận lỗi 403 |
| BR-34 | Màn hình quản trị: quản lý vai trò và tài khoản (SC-12); sửa C3–C6 trong giới hạn mức sàn (SC-13); kiểm hợp lệ trước khi lưu; ghi nhật ký | Should | P1 | Quyết định 16/12 (C1) | Lưu ma trận nới lỏng hơn mức sàn bị từ chối, có thông báo lý do |

Tham số P-12 (v1.1): "Ma trận phê duyệt hai tầng theo mục 6; luật cứng 1–5". P-05 giữ nguyên, là mức sàn.

## 10. Use case và user story thay đổi ở v1.1

| Mã | Tên (v1.1) | Actor chính | Mô tả ngắn | BR | Tầng |
|---|---|---|---|---|---|
| UC-01 | Nạp và kiểm tra dữ liệu | Kế toán | Tại SC-8 | BR-28 | P0 |
| UC-03 | Xem dự báo tiền về | Chủ cửa hàng, kế toán | Từng đơn tại SC-3 (P0); lịch theo ngày, tuần tại SC-11 (P1) | BR-07, BR-08, BR-09 | P0, P1 |
| UC-07 | Chuẩn bị đề xuất | Hệ thống, AI; người có Q2 | AI soạn nháp từ kết quả luật; người có Q2 sửa nếu cần; luật kiểm lại số liệu; hệ thống tra ma trận và chuyển "Chờ duyệt" | BR-15, BR-17, BR-18, BR-20 | P0 |
| UC-08 | Duyệt theo ma trận và gửi | Người có Q3 | Tại SC-4: duyệt hoặc từ chối từng cấp; người duyệt cấp cuối gửi | BR-21, BR-33 | P0 |
| UC-09 | Theo dõi đến khi đóng | Người có Q1; người có Q4 | Theo dõi "còn thiếu"; ghi nhận "Hãng đã phản hồi"; đóng khi đủ điều kiện và chứng từ | BR-16 | P0, P1 |
| UC-12 | Xem sức khỏe dòng tiền | Chủ cửa hàng | SC-10; gửi bản tóm tắt tại SC-6 (BR-13) | BR-12, BR-13 | P1 |
| UC-13 | Tạo báo cáo đối soát theo kỳ | Chủ cửa hàng, kế toán | SC-9 | BR-06 | P0 |
| UC-15 | Xem nhật ký kiểm toán | Tuân thủ, người có Q1 | SC-14 | BR-22 | P0 |
| UC-RM-01 | RM xem cửa hàng đã đồng ý | RM | Chọn cửa hàng tại SC-0; xem SC-1, SC-5, SC-10 chỉ xem | BR-26 | P1 |
| UC-RM-02 | RM xem tóm tắt AI và gợi ý sản phẩm VPBank | RM, AI | Trên SC-5 chế độ chỉ xem | BR-26 | P1 |
| UC-RM-03 | Kết nối nhu cầu tư vấn | – | Chuyển sang tầm nhìn (F-18) | BR-27 | P2 |
| UC-17 | Quản lý vai trò và tài khoản | Người có Q5 | SC-12 | BR-33, BR-34 | P1 |
| UC-18 | Cấu hình ma trận phê duyệt, chứng từ, vai trò phụ trách, tham số | Người có Q5 | SC-13 | BR-21, BR-31, BR-34 | P1 |

User story thay đổi hoặc mới: US-07 (duyệt theo ma trận, gồm ca bị chặn và ca dừng ở "Chờ duyệt cấp 2"); US-09 (thêm ca tiền về một phần ORD-00047, ca hãng phản hồi không đổi trạng thái, ca đóng thiếu chứng từ bị chặn); US-14 (UC-17); US-15 (UC-18, gồm ca nới lỏng mức sàn bị từ chối). US-RM-03 chuyển P2. Tiêu chí nghiệm thu viết theo mẫu "Cho trước – Khi – Thì".

## 11. Màn hình (SC)

| Mã | Màn hình | Module | Tầng | Nội dung chính |
|---|---|---|---|---|
| SC-0 | Đăng nhập và chọn cửa hàng | N | P0 | Danh tính từ phiên; RM chọn trong danh sách cửa hàng được phân công và đã đồng ý (P1) |
| SC-1 | Tổng quan cửa hàng | M5 | P0 | 6 chỉ số đề bài theo cửa hàng và kênh; bản đồ tiền theo bên giữ; danh sách việc; bộ chọn ngày đánh giá và nhãn "Mô phỏng" (P1, F-12) |
| SC-2 | Việc cần xử lý | M2 | P0 | Trang đầu sau đăng nhập; khối cảnh báo F-28 ở đầu; ngoại lệ sắp theo ưu tiên, mỗi dòng có kết luận một dòng của AI và người phụ trách có tên; lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân |
| SC-3 | Chi tiết đơn và hồ sơ | M3 | P0 | Khối AI "Kết luận và đề xuất" ở đầu (AI L1 tự chạy khi mở); khối tiền (số tiền ròng, ngày tiền về dự kiến); dòng gốc, công thức, bằng chứng, nguyên nhân; người phụ trách có tên; vòng đời; "Hãng đã phản hồi", "Còn thiếu"; chứng từ; xác nhận "chờ"; đóng hồ sơ |
| SC-4 | Hàng chờ duyệt | M4 | P0 | Đề xuất chờ theo cấp; hồ sơ ≤ 1.000.000đ không đổi sổ một người duyệt; hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback hai người; duyệt, từ chối; gửi là thao tác riêng của người duyệt cấp cuối |
| SC-5 | Kênh thu và phương án VPBank | M6 | P0 | Điểm từng kênh; giữ, đổi, thêm, bỏ; phương án VPBank khi đủ điều kiện, có nguồn |
| SC-6 | Đồng ý và chia sẻ | N | P0 (đồng ý); P1 (xem trước, gửi bản tóm tắt F-14) | Một màn hình đồng ý ở lần dùng đầu; ba mục đích lưu riêng (AI trên dữ liệu đã che; chia sẻ với VPBank; tín dụng – lộ trình); [Đồng ý tất cả] vẫn lưu theo mục đích; lịch sử bật, tắt |
| SC-7 | Không dùng từ v1.1 | – | – | Góc nhìn RM: màn hình chỉ xem `RmView` (chấp nhận ngày 19/12/2026, D-31) |
| SC-8 | Nạp dữ liệu | M1 | P0 | Chọn file theo mẫu; kết quả: dòng hợp lệ, lỗi, thiếu, trùng |
| SC-9 | Báo cáo đối soát theo kỳ | M5 | P0 | Chọn kỳ; tổng quan, vấn đề còn tồn, việc đã xử lý; tóm tắt AI 3 ý |
| SC-10 | Sức khỏe dòng tiền | M5 | P1 | CS1–CS5, xếp hạng kèm lý do |
| SC-11 | Lịch tiền về | M5 | P1 | Khoản dự kiến theo ngày, tuần; quá hạn tách riêng |
| SC-12 | Quản trị vai trò và tài khoản | N | P1 | Ma trận vai trò × quyền; gán tài khoản |
| SC-13 | Quản trị cấu hình | N | P1 | C3–C6; mức sàn hiển thị chỉ đọc |
| SC-14 | Nhật ký kiểm toán | N | P0 | Lọc theo hồ sơ, tài khoản, thời gian; chỉ đọc |

## 12. AI: ba luồng cố định (BR-18)

| Mã | Luồng | Dùng ở | Module sở hữu đặc tả prompt |
|---|---|---|---|
| L1 | Giải thích và soạn nháp theo đơn | SC-3 | M3 (`07_prompt.md`) |
| L2 | Tóm tắt (báo cáo theo kỳ, sức khỏe dòng tiền, bản tóm tắt gửi VPBank) | SC-9, SC-10, SC-6 | M5 (`07_prompt.md`) |
| L3 | Tư vấn phương án VPBank bằng RAG, có trích nguồn | SC-5 | M6 (`07_prompt.md`) |

Bộ quy tắc chung F-07 (N, `07_quy_tac_ai.md`): che dữ liệu trước khi gửi AI; AI không có quyền ghi; luật kiểm lại mọi số tiền, ngày, mã trong đầu ra; lệch thì chặn nháp của AI, thay bằng nháp theo mẫu của luật (`fallback_used`); AI không phản hồi thì màn hình vẫn hiện số liệu của luật; kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật.

AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn đổi; nút "Tạo lại giải thích" chỉ để sinh lại (D-22). Tài liệu Prompt Engineering nộp bài là `docs/specs/PROMPT_DOC.md` (nhánh `develop`), khớp mã nguồn `ai/app/`; các file `07_prompt.md` là đặc tả nghiệp vụ của luồng (D-30). L2 chưa có trong mã nguồn (P1).

## 13. Quy ước API

API của DOSANA do BA biên soạn theo mã nguồn Backend (nhánh `develop`) và hợp đồng API v0.2 của đội dev (`backend/CONTRACT.md`), đối chiếu ngày 19/12/2026 (D-28). Bản một trang: `docs/overview/05_api_mot_trang.md`; đặc tả theo module: `docs/functions/*/06_api.md`; chi tiết kỹ thuật của dev: `docs/specs/API_SPEC.md`.

| Hạng mục | Quy ước |
|---|---|
| Kiểu | REST, JSON; tiền là số nguyên VND; thời gian ISO 8601 `+07:00` |
| Tiền tố | `/api/*` và `/health`; AI service `/v1/*`, chỉ Backend gọi (header `X-Internal-API-Key`) |
| Tài nguyên chính | Cửa hàng `/api/merchants/{merchant_id}/...`; đơn `/api/orders/{order_id}`; đề xuất xử lý (ứng với hồ sơ) `/api/proposals/{action_id}`; mỗi đơn ngoại lệ có một đề xuất đang mở |
| Danh tính MVP | Tài khoản demo qua header `X-Demo-Actor-Id`, `X-Demo-Role`; danh sách tại `GET /api/demo-actors`; đăng nhập thật thuộc lộ trình |
| Vai trò triển khai | `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5); RM, Tuân thủ chỉ xem (P1) |
| API ghi | Kèm `Idempotency-Key`; `expected_version` cho submit, approve, reject; mọi API ghi kiểm quyền (BR-33) và ghi nhật ký (BR-22); AI chỉ tư vấn (`advisory_only`), không có quyền ghi |
| Khung lỗi | API ghi: `{"detail": {"code", "message"}}`; API đọc: `{"detail": "..."}` |
| Trạng thái endpoint | Đã có code; Hợp đồng v0.2; Đề xuất v0.3 (theo quyết định 19/12/2026, dev bổ sung); Lộ trình (BA thiết kế, chưa có trong MVP) |

Mã lỗi dùng chung: 401 `ACTOR_REQUIRED`; 403 `ROLE_FORBIDDEN` (thiếu quyền), `SELF_APPROVAL_FORBIDDEN` (người nộp hoặc người đã sửa nháp duyệt; luật cứng 3), `DUPLICATE_APPROVER` (một người duyệt hai cấp; luật cứng 2), `CONSENT_REQUIRED`, `CONSENT_REVOKED`; 404 `NOT_FOUND` (không tồn tại hoặc khác cửa hàng); 409 `STATE_CONFLICT`, `PROPOSAL_STALE`, `ORDER_IN_TRANSIT_LOCKED`, `IDEMPOTENCY_CONFLICT`; 422 `VALIDATION_ERROR`; 503 `AI_UNAVAILABLE` (chỉ API AI; API nghiệp vụ vẫn trả số liệu luật). Đầu ra AI lệch số liệu luật được thay bằng mẫu theo luật, cờ `fallback_used`. Endpoint lộ trình dùng thêm 422 `BUSINESS_RULE_VIOLATION` (vi phạm quy tắc nghiệp vụ: cấu hình nới lỏng hơn mức sàn, tệp nạp sai mẫu, nháp sửa lệch số liệu luật) và 422 `MASKING_FAILED` (còn dữ liệu cá nhân chưa che trước khi gửi AI); hai mã này là đề xuất bổ sung vào hợp đồng v0.3.

Ánh xạ mã lỗi bản đặc tả trước ngày 19/12/2026: `UNAUTHENTICATED` → `ACTOR_REQUIRED`; `PERMISSION_DENIED` → `ROLE_FORBIDDEN`; `HARD_RULE_VIOLATION` (luật cứng 2, 3) → `DUPLICATE_APPROVER`, `SELF_APPROVAL_FORBIDDEN`; `CROSS_TENANT_DENIED` → `NOT_FOUND` (Cần xác nhận: dev thống nhất 403 hay 404, DEV-10); `INVALID_STATE` → `STATE_CONFLICT`; `VALIDATION_ERROR` 400 → 422; `BUSINESS_RULE_VIOLATION` (đầu ra AI lệch) → `fallback_used`.

Mục đích đồng ý: `ai_explanation` (xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che); `vpbank_sharing` = MĐ1 `share_with_vpbank`; MĐ2 `verified_revenue_other_purpose` (tín dụng) thuộc lộ trình.

Trạng thái đề xuất (code) ↔ hồ sơ (đặc tả): `PROPOSED` ↔ Phát hiện; `PENDING_APPROVAL` ↔ Chờ duyệt cấp N; `APPROVED` ↔ Đã duyệt; `REJECTED` ↔ từ chối; `SENT` (Đề xuất v0.3) ↔ Đã gửi; Đang theo dõi, Chờ xác nhận đóng, Đã đóng thuộc lộ trình trong code.

## 14. Cấu trúc thư mục module

Mỗi `docs/functions/<module>/` gồm:

| File | Nội dung bắt buộc |
|---|---|
| `README.md` | Phạm vi; tính năng và tầng; truy vết BR, UC, US, SC; phụ thuộc với module khác; danh sách file |
| `01_yeu_cau_chi_tiet.md` | Bảng BR (bản v1.1); quy tắc nghiệp vụ chi tiết đánh số (R-<module>-xx); dữ liệu vào, dữ liệu ra; tham số dùng (P-xx, C-x); ca biên và xử lý lỗi; giới hạn MVP |
| `02_use_case_user_story.md` | Bảng UC; luồng chính, luồng thay thế, ngoại lệ cho từng UC P0; US kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì" (mọi US P0 có ít nhất một ca lỗi hoặc ca biên) |
| `03_luong_nghiep_vu.md` | Sơ đồ Mermaid luồng nghiệp vụ của module; đánh dấu bước Luật, AI, Người |
| `04_wireframe.md` | Mỗi màn hình của module: mã SC, mục đích, quyền truy cập, khung bố cục dạng khối văn bản cố định độ rộng, bảng thành phần (vùng, thành phần, dữ liệu, nguồn API), hành động theo quyền, trạng thái (rỗng, đang tải, lỗi, AI không phản hồi, chỉ xem), dữ liệu mẫu lấy từ 4 tình huống demo |
| `05_so_do_tuan_tu.md` | Sơ đồ tuần tự Mermaid: người dùng, giao diện, Backend, bộ luật, AI, dữ liệu, hệ thống giả lập |
| `06_api.md` | Endpoint của module: phương thức, đường dẫn, quyền, đầu vào, đầu ra, lỗi |
| `07_prompt.md` | Chỉ M3 (L1), M5 (L2), M6 (L3): mục đích, đầu vào đã che, system prompt, ví dụ, guardrail, ca biên, kiểm lại bằng luật |
| `07_quy_tac_ai.md` | Chỉ N: bộ quy tắc AI chung F-07 |

## 15. Tình huống demo (số liệu chuẩn)

Lấy nguyên văn từ BRD v1.0 mục 8.4 và Phụ lục B; không tự tính lại khác đi. ORD-00047 / MCH-018 (COD, 418.460đ); ORD-00373 / MCH-011 (DUPLICATE_CAPTURE, hai giao dịch 931.000đ); ORD-02186 / MCH-018 (IN_TRANSIT tại 02/12/2026); ORD-01646 / MCH-030 (COD J&T 2.532.000đ, phí 48.980đ, số cần đòi 2.483.020đ, cần hai cấp).

## 16. Quy ước hiển thị và quyết định đồng bộ (16/12/2026)

| # | Chủ đề | Quy ước |
|---|---|---|
| D-01 | Hai mốc ngày của một khoản | "Ngày tiền về dự kiến" = ngày gốc + SLA (P-04). "Hạn" = ngày tiền về dự kiến + ân hạn P-03 (1 ngày làm việc). Quá hạn khi ngày đánh giá sau "Hạn". ORD-00047: dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026. ORD-02186: dự kiến 02/12/2026, hạn 03/12/2026, trong hạn tại 02/12/2026, quá hạn tại T3 04/12/2026 (chế độ mô phỏng) |
| D-02 | Ngày đánh giá | Hiển thị dạng ngày "02/12/2026". Giờ chốt 23:59:59 chỉ ghi trong định nghĩa P-01 |
| D-03 | Chế độ mô phỏng (F-12, module M2) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung, áp dụng cho mọi màn hình đọc kết quả đối soát. Trong chế độ mô phỏng mọi thao tác ghi (duyệt, gửi, đóng, xác nhận "chờ", nạp dữ liệu) bị vô hiệu, API trả `STATE_CONFLICT`. Không màn hình nào có ô chọn mô phỏng riêng |
| D-04 | Trạng thái trên SC-2 | Hai cột tách riêng: "Trạng thái đối soát" (Khớp, Trong hạn, Quá hạn, Lệch tiền, Lỗi sổ) và "Trạng thái hồ sơ" (7 trạng thái vòng đời hoặc "–" khi không mở hồ sơ). IN_TRANSIT hiển thị "Trong hạn – Chưa tới hạn, không đòi" |
| D-05 | Xác nhận "chờ" (IN_TRANSIT) | Thao tác trên SC-3, quyền Q3, API `POST /api/orders/{order_id}/wait-confirmations` (module M2, UC-06). Không mở hồ sơ, không đi qua SC-4. Nhật ký ghi tên, thời điểm, ngày kiểm lại |
| D-06 | Dữ liệu của SC-3 | `GET /api/orders/{order_id}` (M2: đơn, khối tiền, nguyên nhân, dòng gốc) và `GET /api/orders/{order_id}` (M3: hồ sơ, nếu có). SC-2 mở SC-3 |
| D-07 | Điểm vào SC-8 | Mục "Nạp dữ liệu" ở thanh điều hướng trái (M1) và nút [Nạp dữ liệu] trên SC-1; hiển thị cho tài khoản có Q2. Q1 xem lịch sử nạp (chỉ đọc) |
| D-08 | Bản tóm tắt gửi VPBank (F-14) | Xem trước: Q1. Gửi: Q5 và đồng ý mục đích "chia sẻ với VPBank" đang bật. Thao tác nằm ở SC-6; SC-5 và SC-10 chỉ có liên kết sang SC-6 |
| D-09 | Tách dữ liệu theo cửa hàng trong wireframe | Mỗi khung chỉ chứa dữ liệu một cửa hàng. Mẫu dùng: SC-1, SC-2, SC-3, SC-5, SC-8, SC-11 theo MCH-018 (ORD-00047, ORD-02186); SC-4, SC-9, SC-10 theo MCH-011 (ORD-00373); ca một tài khoản theo MCH-030 (ORD-01646) ghi trong ghi chú. Giá trị của cửa hàng khác ghi ở bảng "Mẫu theo cửa hàng" dưới khung, không trộn trong khung |
| D-10 | Nhãn AI | L1 (nháp): "Do AI soạn, cần người duyệt". L2 (tóm tắt): "Do AI tóm tắt từ số liệu của luật". L3 (tư vấn VPBank): "Do AI giải thích, có trích nguồn". Mọi khung AI có dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" ở trạng thái lỗi |
| D-11 | Đồng ý mặc định | Mặc định tắt khi tạo cửa hàng. Khung mẫu SC-6 ghi rõ "Trạng thái sau khi người có Q5 bật" |
| D-12 | Tiền của khách (ORD-00373, MCH-011) | "Tiền của khách đang giữ" = 922.807đ (giữ thừa sau phí, khớp `open_exposure_vnd` âm). "Số phải hoàn khách" = 931.000đ (phí cổng 8.193đ không được hoàn) |
| D-13 | Hàng chờ SC-4 của MCH-011 | ORD-00373: cần 2 cấp (thay đổi sổ sách); cấp 1 vai trò Quản lý, cấp 2 vai trò Chủ cửa hàng. Khung mẫu thể hiện thời điểm "đã duyệt cấp 1, chờ duyệt cấp 2" nhất quán giữa danh sách và chi tiết |
| D-14 | Việc đã xử lý trên SC-9 | Khoản IN_TRANSIT đã xác nhận "chờ" ghi "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)" |
| D-15 | Hướng dòng tiền của hồ sơ (sửa lỗ hổng vòng đời) | Mỗi hồ sơ có trường "Hướng xử lý", gán theo mã nguyên nhân. (1) **Thu về**: COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, FEE_OVERCHARGE, SHIPPING_OMITTED, PARTIAL_PAYMENT, FALSE_PAYMENT_SUCCESS, CHARGEBACK. Số theo dõi "Còn thiếu" = số cần thu − số đã về theo sao kê. "Đã gửi" = đã gửi yêu cầu cho bên giữ tiền. (2) **Hoàn trả**: DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED. Số theo dõi "Còn phải hoàn" = số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn (bảng `refunds` hoặc giao dịch hoàn trên cổng). "Đã gửi" = đã gửi lệnh hoàn cho cổng thanh toán. (3) **Chỉnh sổ**: TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED, STALE_FEE_SCHEDULE. Số theo dõi "Còn chênh sổ" = chênh lệch giữa sổ và số theo luật. "Đã gửi" = đã chuyển bút toán đề xuất cho người ghi sổ (hệ thống và AI không ghi sổ); hệ thống đối chiếu lại ở lần nạp dữ liệu sau. Cả ba hướng giữ nguyên 7 trạng thái; sang "Chờ xác nhận đóng" khi số theo dõi = 0 hoặc có quyết định xử lý phần còn lại đã duyệt; chứng từ đóng theo C4: thu về = dòng sao kê khớp; hoàn trả = chứng từ hoàn tiền + quyết định đã duyệt; chỉnh sổ = bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt; xóa nợ = quyết định đã duyệt + phản hồi của bên giữ tiền. NONE, IN_TRANSIT không mở hồ sơ; CASH_DRAWER_SHORT chỉ hiển thị chênh két, không mở hồ sơ trong MVP |
| D-16 | Mục đích đồng ý (đề bài 6.4) | Hai mục đích, mặc định tắt, thu hồi được, mọi thay đổi ghi nhật ký: MĐ1 "Chia sẻ bản tóm tắt với VPBank" (F-14, phạm vi RM); MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác". Trong MVP, MĐ2 chỉ là điểm ghi nhận đồng ý trong luồng (SC-6 và hộp thoại xác nhận khi lần đầu tạo bản tóm tắt); không có tính năng tín dụng (F-18 là P2). Backend chặn mọi việc dùng doanh thu đã xác minh cho mục đích chưa được đồng ý (`CONSENT_REQUIRED`) |
| D-17 | Cửa hàng một tài khoản | Phân khúc thí điểm: cửa hàng có ít nhất hai người có thể duyệt, để làm được hành động cần hai cấp. Hệ thống vẫn chạy với cửa hàng một tài khoản: hành động một cấp làm được; hành động cần hai cấp dừng ở "Chờ duyệt cấp 2" theo đề bài 6.4. Tình huống 4 (MCH-030, ORD-01646) minh họa giới hạn này, không phải khách thí điểm. Cách cấp tài khoản duyệt thứ hai cho hộ một chủ thuộc lộ trình (GA-07) |
| D-18 | Giá trị của AI và ca mơ hồ | Kiến trúc: AI trả văn bản cho Backend; Backend kiểm số bằng luật rồi lưu nháp; AI không ghi dữ liệu. Ca mơ hồ minh họa (không lấy từ dữ liệu BTC): một khoản báo có chưa gắn đơn (TRANSFER_UNMATCHED) khớp số tiền với hai đơn trong cửa sổ P-17, nên luật không tự ghép. Luật liệt kê ứng viên và tín hiệu (số tiền, thời điểm, tên người chuyển); AI (L1) xếp hạng giả thuyết và giải thích bằng chứng; độ tin cậy Cao, Vừa, Thấp do luật tính theo số tín hiệu khớp; người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên đi qua ma trận hai cấp. AI không đổi mã nguyên nhân, không tự ghép |
| D-19 | Ưu tiên và phạm vi mã | Mọi tính năng P0 có MoSCoW Must (F-21, BR-06 đổi từ Should sang Must). F-02b gán đủ 22 mã của BTC; 21 mã ngoại lệ mở hồ sơ trừ CASH_DRAWER_SHORT (chỉ hiển thị trong MVP). Sáu mã trọng tâm có luồng hành động đầy đủ kèm nháp gửi bên thứ ba: DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED, COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING; các mã còn lại dùng hành động mặc định theo BRD 10.4 |
| D-20 | Tranh chấp thẻ (CHARGEBACK) | Ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp. Trong MVP đây là bên ngoài hệ thống, giả lập như bên thứ ba. DOSANA chuẩn bị hồ sơ bằng chứng, đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận. Không thêm vai trò mới |
| D-21 | Phương án VPBank với dòng tiền sàn (đề bài 6.3) | Khi khuyến nghị giữ kênh sàn, vẫn hiện dịch vụ VPBank gần nhất là EcomPay (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu (sàn) và nêu điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó. Ghi rõ giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận". Với COD giữ nguyên D-trước (gợi ý thu trước qua MerchantQR hoặc EcomPay) |


## 17. Quyết định ngày 19/12/2026

Căn cứ: góp ý mentor buổi 2 (17/12/2026), đánh giá mô hình tài chính 2.0, đối chiếu mã nguồn các nhánh. Chi tiết: `docs/review/ke_hoach_xu_ly_gop_y_mentor_buoi2_2026-12-19.md`, `docs/review/doi_chieu_nhanh_2026-12-19.md`, `docs/review/danh_gia_mo_hinh_tai_chinh_2_0_2026-12-19.md`.

| Mã | Chủ đề | Quyết định |
|---|---|---|
| D-22 | AI đi đầu | AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn đổi; khối AI "Kết luận và đề xuất" ở đầu SC-3; số tiền và ngày vẫn do bộ luật tính (R-M3-19) |
| D-23 | Rút gọn duyệt | AI và engine là bên soạn; bỏ bước bắt buộc người có Q2 lưu nháp; hồ sơ ≤ 1.000.000đ không đổi sổ một người duyệt có tên; hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback hai người; ngưỡng tính trên tổng để chống chia nhỏ; nút Duyệt khóa khi luật chưa khớp (R-M4-19 đến R-M4-22; đề bài mục 6.4) |
| D-24 | Gửi | Gửi là thao tác riêng của người duyệt cấp cuối; hệ thống chỉ chuẩn bị gói gửi, không tự gửi; trạng thái `SENT` (Đề xuất v0.3) |
| D-25 | Trang đầu | SC-2 đổi tên "Việc cần xử lý" và là trang đầu sau đăng nhập; tự gán người phụ trách có tên theo C5 khi mở hồ sơ |
| D-26 | Tự động hóa | F-28 chạy hằng ngày và cảnh báo AL-00 đến AL-04 (MVP: nút [Chạy hằng ngày], đồng hồ mô phỏng, chuông trong ứng dụng); F-29 máy chủ MCP chỉ đọc thuộc lộ trình |
| D-27 | Đồng ý | Một màn hình ở lần dùng đầu; ba mục đích lưu riêng; mục đích tùy chọn mặc định tắt; [Đồng ý tất cả] vẫn lưu theo mục đích; kiểm tra lại khi dùng cho tín dụng |
| D-28 | API | API do BA biên soạn theo mã nguồn và hợp đồng v0.2; tiền tố `/api/*`; vai trò triển khai `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`; mã lỗi theo hợp đồng (mục 13) |
| D-29 | Mô hình tài chính | Mô hình v2.2 thay bản 16/12/2026 và đề xuất v2.1: lộ trình Phụ lục B theo năm; tệp N = 10.000 có sàn doanh thu; dòng chính không thu phí NPV cơ sở −2,45 tỷ đồng; lỗ tối đa có cổng chặn −4,64 tỷ đồng; phí theo lượng dùng là dòng giả thuyết |
| D-30 | Tài liệu prompt | Bản nộp bài là `docs/specs/PROMPT_DOC.md` (khớp mã nguồn); file `07_prompt.md` là đặc tả nghiệp vụ |
| D-31 | Góc nhìn RM | Chấp nhận màn hình riêng chỉ xem `RmView` đã làm trên nhánh `feat/ui-screens-r2` |
| D-32 | Tệp mục tiêu | SME và hộ kinh doanh bán đa kênh, dòng tiền ≥ 100 triệu đồng/tháng; hộ dưới ngưỡng thuộc lộ trình (F-20); VPBank đếm tệp ở cổng 0 |
