# BRD – DOSANA: AI Merchant Revenue Assurance Agent

*Hack4Biz 2026 · Vòng 2 · Chủ đề 2 (VPBank x BUV) · Tài liệu yêu cầu nghiệp vụ (BRD) · Phiên bản 1.1*

Tài liệu đặc tả yêu cầu nghiệp vụ của DOSANA: bối cảnh, phân khúc, quy trình, phạm vi, yêu cầu, quy tắc, tham số, giả định, rủi ro, chỉ số thành công và truy vết. Phiên bản 1.1 thay thế phiên bản 1.0; áp dụng góp ý mentor ngày 16/12/2026, các quyết định A1–D3 cùng ngày và bộ quy ước định danh v1.1.

## Mục lục

- **0. Thông tin tài liệu**
  - 0.1 Thông tin chung
  - 0.2 Lịch sử thay đổi
  - 0.3 Quy ước mã và trình bày
- **1. Tóm tắt điều hành**
- **2. Bối cảnh thị trường và phát biểu vấn đề**
  - 2.1 Bối cảnh
  - 2.2 Quy mô tệp và giới hạn ước tính
  - 2.3 Phát biểu vấn đề
  - 2.4 Nỗi đau theo dòng tiền
- **3. Khách hàng và kênh trọng tâm**
  - 3.1 Định nghĩa phân khúc
  - 3.2 Các nhóm ngoài thí điểm đầu
  - 3.3 Trọng tâm theo loại chênh lệch
  - 3.4 Lý do chọn và giới hạn bằng chứng
  - 3.5 Persona (nhân vật giả định)
- **4. Các bên liên quan và nhu cầu**
- **5. Quy trình As-Is và To-Be**
  - 5.1 As-Is: 8 giai đoạn hiện tại
  - 5.2 To-Be: luật, AI và người có quyền
  - 5.3 So sánh As-Is và To-Be
- **6. Phạm vi MVP và phần loại trừ**
  - 6.1 Tầng phạm vi
  - 6.2 Phạm vi theo module
  - 6.3 Mức làm của từng tính năng
  - 6.4 Trong MVP và ngoài MVP
  - 6.5 Thứ tự cắt giảm khi trễ tiến độ
- **7. Yêu cầu nghiệp vụ và độ ưu tiên**
- **8. Use case và User story**
  - 8.1 Actor
  - 8.2 Danh sách use case
  - 8.3 User story và tiêu chí nghiệm thu
  - 8.4 Gắn 4 tình huống demo
- **9. Phương pháp đối soát và vai trò của AI**
  - 9.1 Thứ tự đối chiếu
  - 9.2 Nối khóa và liên kết dữ liệu
  - 9.3 Phân loại
  - 9.4 Gán nguyên nhân chỉ bằng bằng chứng đối soát
  - 9.5 Phân vai luật và AI; ba luồng AI
  - 9.6 Khi AI sai hoặc có hại
  - 9.7 Tiền không phải doanh thu
- **10. Quy tắc nghiệp vụ và tham số**
  - 10.1 Công thức (theo Phụ lục A của đề bài)
  - 10.2 Bảng tham số
  - 10.3 Quy tắc ưu tiên (QT)
  - 10.4 Bảng quyết định theo 22 mã nguyên nhân
  - 10.5 Phân quyền và ma trận phê duyệt
  - 10.6 Lưu vết
  - 10.7 Bảo vệ dữ liệu
  - 10.8 Vòng đời hồ sơ
  - 10.9 Bảng cấu hình C1–C6
- **11. Đề xuất kênh thu tiền và phương án VPBank**
  - 11.1 Phương pháp chấm kênh
  - 11.2 Giá trị VPBank theo 6 dòng tiền
  - 11.3 Điều kiện hiển thị và quy tắc về phí
  - 11.4 Khung màn hình cho 2 cửa hàng demo
  - 11.5 CASA theo loại hình
- **12. Giả định, ràng buộc và rủi ro**
  - 12.1 Giả định (GA)
  - 12.2 Ràng buộc
  - 12.3 Rủi ro (RR)
- **13. Chỉ số thành công và lợi ích kỳ vọng**
- **14. Ma trận truy vết**
  - 14.1 Truy vết theo nỗi đau
  - 14.2 Truy vết theo tính năng
  - 14.3 Danh mục màn hình
- **Phụ lục**
  - Phụ lục A. Căn cứ chọn phân khúc
  - Phụ lục B. Kiểm thử demo và tham số tài chính
  - Phụ lục C. Danh mục nguồn
  - Phụ lục D. Thuật ngữ Việt – Anh

Danh mục hình: Hình 1 Sơ đồ ngữ cảnh (mục 4) · Hình 2 As-Is (mục 5.1) · Hình 3 To-Be xử lý ngoại lệ (mục 5.2) · Hình 4 To-Be kênh thu và VPBank (mục 5.2) · Hình 5 Liên kết dữ liệu (mục 9.2) · Hình 6 Các lớp logic và ranh giới AI (mục 9.5) · Hình 7 Vòng đời hồ sơ (mục 10.8).

## 0. Thông tin tài liệu

### 0.1 Thông tin chung

| Mục | Nội dung |
|---|---|
| Tên tài liệu | Business Requirements Document: DOSANA, AI Merchant Revenue Assurance Agent |
| Phiên bản | 1.1 (thay thế 1.0; bản 1.0 lưu nguyên trạng làm lịch sử) |
| Ngày | 16/12/2026; cập nhật 19/12/2026 |
| Người viết | Nhóm DOSANA |
| Người duyệt | Đại diện nhóm DOSANA |
| Đối tượng đọc | Ban tổ chức, VPBank |
| Hạn nộp | 23:59, 23/12/2026 |
| Thứ tự áp dụng khi có mâu thuẫn | (1) Đề bài Vòng 2, Chủ đề 2; (2) biên bản chốt sau góp ý mentor ngày 16/12/2026; (3) quy ước tài liệu và danh mục định danh v1.1; (4) BRD v1.0 |

| Phiên bản | Ngày | Thay đổi |
|---|---|---|
| 1.0 | 15/12/2026 | Bản đầy đủ đầu tiên |
| 1.1 | 16/12/2026 | Áp dụng góp ý mentor ngày 16/12/2026 và các quyết định A1–D3; chi tiết tại mục 0.2 |
| 1.1 | 19/12/2026 | Cập nhật theo góp ý mentor buổi 2 ngày 17/12/2026, đánh giá mô hình tài chính 2.0 và đối chiếu mã nguồn; chi tiết tại mục 0.2 |

### 0.2 Lịch sử thay đổi

Cột "Căn cứ" dẫn chiếu góp ý mentor ngày 16/12/2026 (GY-1: phân quyền theo vai trò và hai quy tắc duyệt; GY-2: điều kiện chuyển "Chờ xác nhận đóng", ca tiền về một phần; GY-3: tách mốc "Hãng đã phản hồi" khỏi mốc "khoản chênh đã được xử lý", quy định đóng hồ sơ; GY-4: bổ sung sơ đồ), mã quyết định ngày 16/12/2026 (A1–A6, B1–B5, C1–C3, D1–D3) hoặc Đánh giá khách quan 16/12/2026 (D-12, D-15 đến D-21; file `docs/review/danh_gia_khach_quan_2026-12-16.md`).

| STT | Mục | Nội dung thay đổi so với v1.0 | Căn cứ |
|---|---|---|---|
| 1 | 0 | Phiên bản 1.1, ngày 16/12/2026; thêm lịch sử thay đổi; chèn Hình 1 đến Hình 7 tại các mục liên quan, mỗi hình có ghi chú; bổ sung mã Q, C, L, M1–M6, N | GY-1 đến GY-4; B1, C1 |
| 2 | Toàn văn | Thuật ngữ chuẩn: "cửa hàng" thay từ mượn tiếng Anh; dùng "hồ sơ", "nháp", "quyền", "vai trò", "tài khoản", "còn thiếu", "chứng từ"; câu kể chuyện, dẫn dắt, hội thoại viết lại thành câu khẳng định; user story bỏ ngôi thứ nhất | Quy ước v1.1, mục 1–2 |
| 3 | 1 | Tóm tắt điều hành nêu cấu trúc module, ma trận phê duyệt hai tầng, bảng cấu hình C1–C6; bốn tình huống demo trình bày theo ma trận | GY-1; A1, B1, C1, D1 |
| 4 | 3.1, 3.2, 3.5 | Người dùng phía cửa hàng diễn đạt theo vai trò cấu hình được; hộ một chủ gắn với luật cứng 2 và trạng thái "Chờ duyệt cấp 2"; persona RM bỏ bảng điều khiển riêng và kết nối tư vấn; thêm persona Quản lý cửa hàng | GY-1; A6, D1 |
| 5 | 4 | Bên liên quan diễn đạt theo quyền Q1–Q5, vai trò cấu hình được và vai trò phía ngân hàng (RM, Tuân thủ); bỏ actor cố định "người duyệt cấp 1, cấp 2"; thêm VPBank là bên đặt mức sàn; chèn Hình 1 | GY-1, GY-4; A1, A6 |
| 6 | 5.1, 5.2, 5.3 | Viết lại To-Be: AI soạn nháp, người có Q2 sửa, duyệt theo ma trận, người duyệt cấp cuối gửi, theo dõi "còn thiếu", đóng khi đủ chứng từ; bỏ mô tả bước gửi duyệt gắn với một chức danh và số cấp gắn cứng theo ngưỡng tiền; chèn Hình 2, Hình 3, Hình 4 | GY-1, GY-2, GY-4; A1 |
| 7 | 6 | Phạm vi theo module M1–M6, N; F-02 tách thành F-02a (Dự báo) và F-02b (Đánh giá); thêm F-26, F-27; F-21 ở P0; F-12 giới hạn hai mốc T2, T3; F-22 là vai trò chỉ xem; kết nối tư vấn chuyển vào F-18 (P2); thêm thứ tự cắt giảm khi trễ tiến độ | A2, A3, A6, B1, B2, B3, B4, C1 |
| 8 | 7 | Bảng BR thêm cột Module, sắp theo mã; sửa BR-03 (quy tắc mã lệch theo `provider_order_ref`), BR-10, BR-15, BR-16, BR-18, BR-19, BR-21, BR-24, BR-26, BR-27, BR-31, BR-32; thêm BR-33, BR-34 | GY-1, GY-2, GY-3; A1, A4, A5, A6, B3, C1; quy tắc đối soát của Ban tổ chức |
| 9 | 8.1 | Actor diễn đạt theo quyền Q1–Q5 và vai trò phía ngân hàng; AI tách theo ba luồng L1–L3 | GY-1 |
| 10 | 8.2 | Sửa UC-01, UC-03, UC-06 đến UC-09, UC-11 đến UC-16, UC-RM-01 đến UC-RM-03; thêm UC-17, UC-18; thêm cột Màn hình và Tầng theo danh mục SC mới | GY-1; A6, C1 |
| 11 | 8.3 | Viết lại US-07 (duyệt theo ma trận, ca bị chặn, ca dừng ở "Chờ duyệt cấp 2") và US-09 (tiền về một phần, hãng phản hồi không đổi trạng thái, đóng thiếu chứng từ bị chặn); thêm US-14, US-15; mọi US P0 có ca lỗi hoặc ca biên; US-RM-03 chuyển P2 | GY-1, GY-2, GY-3; D2 |
| 12 | 8.4 | Giữ nguyên số liệu demo; cột phê duyệt ghi theo ma trận; ORD-01646 dừng ở "Chờ duyệt cấp 2" khi cửa hàng chỉ có một tài khoản có Q3 | D1 |
| 13 | 9.2 | Sửa lỗi v1.0: v1.0 ghi "khi mã đơn hai bên lệch thì tin mã phía cổng (provider_txn_id)"; quy tắc đúng là khi `payments.order_id` và `payments.provider_order_ref` trỏ hai đơn khác nhau thì tin `provider_order_ref`. Ghi đủ bốn khóa nối chuẩn và các liên kết bổ sung (vận đơn COD, hoàn tiền, sổ, tiền mặt); chèn Hình 5 | Quy tắc đối soát của Ban tổ chức (`reconciliation-rules.md`); GY-4 |
| 14 | 9.5 | Ba luồng AI cố định L1–L3 và bộ quy tắc chung F-07; chèn Hình 6 | Quy ước v1.1, mục 12 |
| 15 | 10.2 | P-01 ghi là ngày đánh giá chuẩn; P-05 ghi là mức sàn; P-12 viết lại theo ma trận hai tầng và 5 luật cứng | A1 |
| 16 | 10.4 | Thêm cột "Vai trò phụ trách (C5)"; cột số cấp ghi là mức sàn; IN_TRANSIT ghi người có Q3 xác nhận "chờ" | A4, C3 |
| 17 | 10.5 | Viết lại thành "Phân quyền và ma trận phê duyệt": Q1–Q5, vai trò, bảng vai trò × thao tác, mức sàn, mức của cửa hàng, 5 luật cứng thành dòng riêng | GY-1; A1, C3 |
| 18 | 10.8 | Mục mới "Vòng đời hồ sơ": bảng chuyển trạng thái, tách mốc "Hãng đã phản hồi" và mốc "Khoản chênh đã được xử lý", ví dụ ORD-00047, quy tắc đóng hồ sơ, Hình 7 | GY-2, GY-3, GY-4 |
| 19 | 10.9 | Mục mới "Bảng cấu hình C1–C6" | C1, C2 |
| 20 | 11.2, 11.3, 11.4 | Cập nhật theo BR-24 v1.1: COD gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web; sàn ghi "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp"; phí chưa công bố ghi "Cần VPBank xác nhận" | A5 |
| 21 | 12 | Cập nhật GA-07, GA-16, GA-18; thêm GA-19 đến GA-22; cập nhật RR-03, RR-06, RR-08; thêm RR-13 đến RR-16 (cấu hình sai, thiếu người duyệt hợp lệ, tự cấp quyền, trễ tiến độ) | GY-1; C1 |
| 22 | 13 | KPI-04 đo theo ma trận và luật cứng; KPI-12 theo vai trò RM; thêm KPI-19, KPI-20 | GY-1; C1 |
| 23 | 14 | Ma trận truy vết cập nhật F, BR, UC, US, SC; thêm bảng truy vết theo tính năng; danh mục màn hình từ SC-0 đến SC-14, RM dùng màn hình chung ở chế độ chỉ xem | A6, C1 |
| 24 | PL-B | Bảng kiểm thử demo thêm ca phân quyền, ma trận, vòng đời, cấu hình | D1, D2 |
| 25 | PL-D | Bổ sung thuật ngữ: quyền, vai trò, tài khoản, mức sàn, mức của cửa hàng, ma trận phê duyệt, luật cứng, còn thiếu, chứng từ, chế độ chuẩn, chế độ mô phỏng | Quy ước v1.1, mục 2 |
| 26 | 7, 10.8, 10.9, 8.3 | Vòng đời hồ sơ theo hướng dòng tiền (D-15): cập nhật BR-16; mục 10.8 thêm bảng ba hướng thu về, hoàn trả, chỉnh sổ kèm số theo dõi, ý nghĩa "Đã gửi" và chứng từ đóng; bảng C4 thêm dòng chỉnh sổ; US-09 thêm tiêu chí hoàn trả ORD-00373 (còn phải hoàn 931.000đ về 0 khi có chứng từ hoàn) | Đánh giá khách quan 16/12/2026 (D-15); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 27 | 6.3, 7, 10.7, 8.2, 8.3 | Hai mục đích đồng ý (D-16): BR-29, F-10, mục 10.7, UC-11, US-11 nêu MĐ1 "Chia sẻ bản tóm tắt với VPBank" và MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác"; MĐ2 chỉ là điểm ghi nhận đồng ý trong luồng | Đánh giá khách quan 16/12/2026 (D-16); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 28 | 8.4 | Dòng ORD-00373 bổ sung: cửa hàng giữ thừa 922.807đ sau phí; số phải hoàn cho khách 931.000đ vì phí cổng 8.193đ không được hoàn (D-12) | Đánh giá khách quan 16/12/2026 (D-12); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 29 | 10.1, 10.2 | Công thức đầy đủ: phí theo tỷ lệ `(số tiền × bps + 5000) // 10000`; phí xử lý trên số tiền khách trả, cộng `payment_fee_bps` nếu là sàn; hoa hồng và khấu trừ trên `seller_basis`; số tiền ròng theo hợp đồng; ngày gốc theo ngày làm việc và giờ chốt, dùng thời điểm thanh toán hoàn tất, thiếu thì thời điểm khởi tạo; ngày dự kiến và hạn; COD; không có ngày dự kiến khi chưa thanh toán thành công hoặc chưa xác nhận hãng thu COD; P-06 bằng 0đ kèm lý do | Đánh giá khách quan 16/12/2026; `docs/reconciliation-rules.md`; `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 30 | 3.1, 3.2, 10.5, 8.4 | Cửa hàng một tài khoản (D-17): phân khúc thí điểm có ít nhất hai người duyệt; hệ thống vẫn chạy với một tài khoản, hành động một cấp làm được, hành động cần hai cấp dừng ở "Chờ duyệt cấp 2"; tình huống 4 là ca minh họa giới hạn, không phải khách thí điểm | Đánh giá khách quan 16/12/2026 (D-17); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 31 | 9.5 | Giá trị AI (D-18): thêm câu kiến trúc AI trả văn bản cho Backend, Backend kiểm số và lưu nháp, AI không ghi dữ liệu; thêm đoạn ca mơ hồ minh họa TRANSFER_UNMATCHED, ghi rõ không lấy từ dữ liệu Ban tổ chức | Đánh giá khách quan 16/12/2026 (D-18); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 32 | 3.3, 6.3, 7 | Ưu tiên (D-19): BR-06 và F-21 đổi MoSCoW thành Must; F-02b ghi phạm vi 22 mã, CASH_DRAWER_SHORT chỉ hiển thị, sáu mã trọng tâm có luồng đầy đủ | Đánh giá khách quan 16/12/2026 (D-19); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 33 | 4, 10.4 | Tranh chấp thẻ (D-20): thêm bên ngân hàng nhận thanh toán thẻ xử lý tranh chấp, giả lập trong MVP; dòng CHARGEBACK ghi rõ | Đánh giá khách quan 16/12/2026 (D-20); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 34 | 7, 11.3, 11.4, 8.3 | Phương án VPBank với sàn (D-21): BR-24, mục 11.3, 11.4 nêu EcomPay là dịch vụ VPBank gần nhất khi giữ kênh sàn, điều kiện tốt hơn và giới hạn không thay vai trò kéo khách của sàn; US-10 cập nhật theo | Đánh giá khách quan 16/12/2026 (D-21); `docs/review/danh_gia_khach_quan_2026-12-16.md` |
| 35 | 1, 2.2, 3.2 | Tệp mục tiêu N = 10.000: 2.500 SME theo phễu GA-01 và 7.500 hộ kinh doanh bán đa kênh, dòng tiền ≥ 100 triệu đồng/tháng (khoảng 2,5% của gần 300.000 khách Shop Thịnh Vượng; tỷ lệ giả định); hộ đạt sàn doanh thu thuộc tệp mục tiêu từ 19/12/2026, hộ dưới ngưỡng thuộc lộ trình (F-20); Tóm tắt điều hành cập nhật NPV cơ sở −2,45 tỷ đồng, lỗ tối đa có cổng chặn −4,64 tỷ đồng, 1.330 FTE-năm giờ đối soát tiết kiệm | Góp ý mentor buổi 2 (17/12/2026); đánh giá mô hình tài chính 2.0; đối chiếu mã nguồn |
| 36 | 5.2, 5.3, 9.5 | AI L1 tự chạy ngay sau đối soát khi hồ sơ mở; hồ sơ tự gán người phụ trách có tên theo C5; hồ sơ ≤ 1.000.000đ không đổi sổ một người duyệt có tên, trên 1.000.000đ hoặc đổi sổ hai người duyệt; Gửi là thao tác riêng của người duyệt cấp cuối; chạy hằng ngày và cảnh báo (F-28); đầu ra AI lệch số thay bằng mẫu theo luật (`fallback_used`) hoặc chặn; dẫn chiếu `docs/overview/04_vai_tro_ai.md` | Góp ý mentor buổi 2 (17/12/2026); đánh giá mô hình tài chính 2.0; đối chiếu mã nguồn |
| 37 | 6.3, 6.4, 6.5, 7 | F-05 AI tự chạy khi mở hồ sơ; thêm F-28 (M2, P0, Must: nút [Chạy hằng ngày], đồng hồ mô phỏng, 5 quy tắc cảnh báo AL-00 đến AL-04, chuông trong ứng dụng) và F-29 (N, P2, Won't: máy chủ MCP chỉ đọc, lộ trình); F-22 ghi màn hình RM chỉ xem `RmView`; F-20 ghi hộ dưới ngưỡng 100 triệu đồng/tháng; BR-15, BR-17, BR-21 cập nhật; thêm BR-35 | Góp ý mentor buổi 2 (17/12/2026); đánh giá mô hình tài chính 2.0; đối chiếu mã nguồn |
| 38 | 8.1, 8.2, 8.3, 8.4, 10.5 | Thêm UC-19, US-16, US-17, US-18; US-06 đổi điều kiện "Khi hồ sơ mở"; 10.5 thêm bảng hành động → số cấp (R-M4-19), quy tắc chống chia nhỏ (R-M4-20), bảng ánh xạ vai trò triển khai MVP (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`; tài khoản demo) | Góp ý mentor buổi 2 (17/12/2026); đánh giá mô hình tài chính 2.0; đối chiếu mã nguồn |
| 39 | 10.2, 10.8, 10.9 | Thêm P-19, P-20 cho ngưỡng cảnh báo F-28; bảng ánh xạ trạng thái code (`PROPOSED`, `PENDING_APPROVAL`, `APPROVED`, `REJECTED`, `SENT`); cập nhật C6 | Góp ý mentor buổi 2 (17/12/2026); đánh giá mô hình tài chính 2.0; đối chiếu mã nguồn |
| 40 | 12.1, 12.3, 13 | Sửa GA-01, GA-02, GA-03, GA-04, GA-08; đổi mã tạm GA-22-01 đến GA-22-09 thành GA-23 đến GA-31 và bổ sung vào bảng 12.1; xóa ghi chú mã tạm; cập nhật RR-07, RR-09; thêm dòng dẫn chiếu KPI-AI-01..05 | Góp ý mentor buổi 2 (17/12/2026); đánh giá mô hình tài chính 2.0; đối chiếu mã nguồn |
| 41 | 14, PL-C | Truy vết thêm F-28, F-29; F-22 thêm `RmView`; SC-2 đổi tên "Việc cần xử lý", là trang đầu sau đăng nhập; thêm cột màn hình code; thêm nguồn S-27 đến S-33 | Góp ý mentor buổi 2 (17/12/2026); đánh giá mô hình tài chính 2.0; đối chiếu mã nguồn |
| 42 | 6.4, 10.5 | Chốt với mentor 19/12/2026: ghi rõ demo chạy qua CSV, kiến trúc sẵn sàng cắm API sàn; Hỏi AI theo ngữ cảnh là hạng mục có điều kiện, BR-18 giữ nguyên; Agent điều tra và Local LLM nội bộ ghi là định hướng dài hạn; thêm đoạn cấu hình số cấp duyệt (mức sàn đổi qua cấu hình triển khai của ngân hàng; MVP 1 hoặc 2 cấp, cấp 3 trở lên thuộc lộ trình) và hướng xử lý hộ một chủ (người duyệt thứ hai độc lập do hộ mời vào; RM không duyệt thay; đối tác kế toán là hướng mở rộng) | Góp ý mentor 19/12/2026 (cố vấn kỹ thuật); xác nhận của chị Gấm |
| 43 | 3.2, 6.4, 7, 9.5, 10.5, 12.1, 12.3, PL-A, PL-C | Rà soát chéo và đối chiếu thị trường 20/12/2026: đoạn hộ một chủ tách riêng (vai trò người duyệt độc lập Q1 và Q3; C3 cấp 1 chủ hộ, cấp 2 người duyệt độc lập; mức sàn riêng cho phân khúc hộ là quyết định của ngân hàng khi triển khai thật; kế toán dịch vụ hợp vai trò rà soát định kỳ chỉ xem); GA-07, RR-06 cập nhật theo; BR-21 ghi phần chống chia nhỏ theo bên giữ tiền thuộc P1; Hỏi AI theo ngữ cảnh nằm trong L1 nên BR-18 không đổi; Local LLM ghi căn cứ tham khảo; ranh giới ca mơ hồ L1 và agent điều tra; thêm nguồn S-34 đến S-37 | Rà soát chéo tài liệu; nghiên cứu thị trường 20/12/2026 |
| 44 | 3.2, 10.5, 12.1, 12.3, PL-A | Hộ một chủ đổi sang chế độ một chủ: hệ thống tự áp theo loại hình khi đăng ký; chủ hộ tự duyệt, hồ sơ trên 1.000.000đ hoặc đổi sổ sách thêm xác thực lại, nhật ký ghi chế độ; cửa hàng không tự bật, tắt; Vòng 2 giữ mức sàn đề bài; bỏ yêu cầu hộ mời người duyệt thứ hai (thay phần tương ứng ở dòng 43); GA-07, RR-04, RR-06 cập nhật | Quyết định của BA 20/12/2026; S-34 |
| 45 | 1, 5.2, 6.3, 6.5, 7, 8.3, 8.4, 9.5, 9.6, 10.2, 10.5, 10.7, 10.8, 10.9, 11.3, 11.5, 12.3, 13 | Rà soát luồng: AI lệch số thì chặn nháp của AI và thay bằng nháp theo mẫu của luật, nháp theo mẫu vẫn vào "Chờ duyệt cấp 1"; sửa nháp được khi "Phát hiện" hoặc "Chờ duyệt", lưu hợp lệ thì hủy lượt duyệt cũ và về cấp 1; dữ liệu đổi sau khi duyệt thì đề xuất hết hiệu lực, không gửi được, tiền về đủ thì sang "Chờ xác nhận đóng" (nhánh 10, 10.8.1 thêm ba dòng, RR-05); thêm bảng năm quy tắc AL-00 đến AL-04; tên người chuyển chỉ đưa vào AI dưới dạng cờ khớp; phạm vi MĐ1 gồm quyền xem của RM, hộp thoại hỏi MĐ1; cắt F-14 vẫn giữ điểm đồng ý trong luồng ở SC-6; câu CASA ở mục 1 ghi đúng phạm vi; tình huống 4 gọi là điểm khác biệt về kiểm soát; luật cứng 3 thống nhất "lập hoặc sửa nháp"; header demo là ngoại lệ của luật cứng 1; 10.8.4 thêm trường hợp đóng chỉnh sổ; C2 thêm phân công RM; P-11 thêm phí thẻ quốc tế; bóc tách CapEx thí điểm; cổng 1 gắn KPI; thêm KPI-21 | Rà soát BRD 20/12/2026 |

### 0.3 Quy ước mã và trình bày

**Quy ước mã:** ND nỗi đau · F tính năng · BR yêu cầu nghiệp vụ · UC use case · US user story · P tham số · QT quy tắc ưu tiên · GA giả định · RR rủi ro · KPI chỉ số · SC màn hình · S nguồn · Q quyền (Q1–Q5) · C bảng cấu hình (C1–C6) · L luồng AI (L1–L3) · AL cảnh báo (AL-00 đến AL-04) · M1–M6 module nghiệp vụ · N module nền · GY góp ý mentor. Tầng phạm vi: P0 bắt buộc, P1 bản MVP bổ sung, P2 tầm nhìn, Future lộ trình dài hạn.

**Quy ước trình bày:** số liệu thị trường ghi dạng (Nguồn: tên, ngày) kèm mã S-xx tra ở Phụ lục C. Điều chưa xác nhận ghi nhãn "giả định" hoặc "ước tính" và liệt kê ở mục 12 (GA-xx). Điểm chưa chốt ghi "Cần xác nhận: …" kèm bên xác nhận. Phụ lục của tài liệu này viết tắt PL-A đến PL-D; phụ lục của đề bài luôn ghi "của đề bài". Tiền tính bằng đồng (VND), làm tròn đến đồng.

**Quy ước về người dùng:** quyền (Q1–Q5) là đơn vị thao tác nhỏ nhất; vai trò là tập quyền có tên; tài khoản được gán một hoặc nhiều vai trò. Tài liệu gọi người dùng theo quyền ("người có Q3") hoặc theo vai trò phía ngân hàng (RM, Tuân thủ). Tên vai trò mẫu (Kế toán, Quản lý, Chủ cửa hàng) chỉ dùng khi mô tả bộ mẫu cấu hình (mục 10.5).

**Quy ước hình:** mỗi hình đặt tại mục nội dung liên quan, gồm tên hình và ghi chú cách đọc. Mã màu thống nhất: xanh dương là hệ thống (bộ luật), tím là AI, xanh lá là người dùng theo quyền, viền đứt là bên thứ ba giả lập.

**Tài liệu đi kèm:** slide Project Overview; đặc tả theo module M1–M6, N tại `docs/functions/` (yêu cầu chi tiết, use case, luồng nghiệp vụ, wireframe, sơ đồ tuần tự, API, prompt); mã nguồn và README.

## 1. Tóm tắt điều hành

- **Vấn đề.** Cửa hàng nhận tiền qua nhiều bên giữ tiền (hãng vận chuyển thu hộ COD, sàn, cổng thanh toán, ngân hàng); mỗi bên trả theo chu kỳ, phí và mã tham chiếu riêng. Chủ cửa hàng và kế toán không xác định được từng đơn đã về đủ và đúng hạn hay chưa. Hệ quả: khách chờ hoàn tiền, khoản quá hạn bị bỏ sót, khoản đang về bị đòi nhầm.
- **Phân khúc.** SME bán lẻ hàng hóa có kênh online tự vận hành và có hãng COD hoặc sàn trả theo đợt, chưa có ERP đối soát xuyên kênh; ước tính khoảng 2.500 trong 200.000 SME của VPBank (giả định, GA-01). Tệp mục tiêu N = 10.000 gồm 2.500 SME theo phễu này và 7.500 hộ kinh doanh bán đa kênh, dòng tiền ≥ 100 triệu đồng/tháng (mục 2.2, 13; Cần xác nhận: VPBank đếm tệp ở cổng 0). Chênh lệch trọng tâm: tiền của khách (thu hai lần, hủy chưa hoàn) và tiền ở bên thứ ba quá hạn (COD chưa nộp, quyết toán trễ, bị giữ, bù trừ).
- **Giải pháp.** Sáu module nghiệp vụ và một module nền (mục 6.2): M1 Dữ liệu, M2 Đối soát, M3 Hồ sơ xử lý, M4 Phê duyệt, M5 Tổng quan và báo cáo, M6 Kênh thu và VPBank, N Nền tảng và kiểm soát. Bốn năng lực của đề bài mục 6.2: Phân tích (M5: 6 chỉ số theo cửa hàng và kênh, bản đồ tiền theo bên giữ), Dự báo (M2: số tiền ròng và ngày tiền về dự kiến từng đơn), Đánh giá (M2: ngoại lệ, 22 mã nguyên nhân, tiền đang rủi ro), Đề xuất (M3, M4: hành động, vai trò phụ trách, đường duyệt, chứng từ; M6: khuyến nghị kênh, phương án VPBank).
- **Kiểm soát.** Luật tính mọi con số; AI giải thích và soạn nháp; người có quyền quyết định. AI không duyệt, không gửi, không có quyền ghi. Phê duyệt theo ma trận hai tầng: mức sàn do ngân hàng đặt (hành động trên 1.000.000đ hoặc mọi thay đổi sổ sách cần hai cấp, theo đề bài mục 6.4); mức của cửa hàng chỉ được chặt hơn mức sàn. Quyền, vai trò, ma trận, chứng từ khi đóng, vai trò phụ trách và tham số nằm trong sáu bảng cấu hình C1–C6, không gắn cứng trong mã nguồn. Hồ sơ không tự đóng. Dữ liệu người mua được che.
- **Giá trị.** Người bán: tiết kiệm khoảng 156 giờ đối soát mỗi năm nếu giảm 50% (giả định, trên mặc định 6 giờ/tuần của đề bài); với tệp N = 10.000, 2.340.000 giờ ≈ 1.330 FTE-năm giờ đối soát tiết kiệm cho cửa hàng. VPBank: giả thuyết số dư CASA tăng thêm 35 triệu đồng ở mỗi cửa hàng chuyển dòng tiền sàn, COD về VPBank; kịch bản Cơ sở giả định 50% cửa hàng chuyển (GA-23, GA-24). NPV cơ sở −2,45 tỷ đồng (N = 10.000, không thu phí); lỗ tối đa có cổng chặn −4,64 tỷ đồng; chi tiết mục 13.
- **Bốn tình huống demo** (chi tiết mục 8.4):
  1. ORD-00047: COD quá hạn, cần đòi 418.460đ; ma trận trả 1 cấp duyệt.
  2. ORD-00373: thu hai lần, hoàn 931.000đ, ưu tiên 1; có thay đổi sổ sách nên cần 2 cấp duyệt.
  3. ORD-02186: còn trong hạn, không đòi; một người có Q3 xác nhận "chờ", hệ thống hẹn ngày kiểm lại.
  4. ORD-01646: COD của hộ kinh doanh, cần đòi 2.483.020đ, cần 2 cấp duyệt; cửa hàng chỉ có một tài khoản có Q3 thì hồ sơ dừng ở "Chờ duyệt cấp 2".

## 2. Bối cảnh thị trường và phát biểu vấn đề

### 2.1 Bối cảnh

- Bán lẻ trực tuyến Việt Nam năm 2025 khoảng 32 tỷ USD, chiếm khoảng 12% tổng mức bán lẻ. Sàn trả tiền theo đợt, sau khi trừ phí và hàng hoàn. (Nguồn: Bộ Công Thương qua Báo Đại biểu Nhân dân, 03/01/2026; S-06)
- Thanh toán QR năm 2025 tăng 50,94% về số lượng và 124,06% về giá trị. Khi báo có thiếu mã đơn, kế toán phải tìm giao dịch tương ứng. (Nguồn: NHNN qua VnEconomy, 02/02/2026; S-07)
- Shopee chiếm 56,04% và TikTok Shop 41,31% doanh thu bốn sàn lớn năm 2025, nên quyết toán gộp theo đợt đến chủ yếu từ hai bên. Số của Metric là dữ liệu thu thập và ước tính bên ngoài. (Nguồn: Metric qua VnEconomy, 31/01/2026; S-08) Phí sàn đổi liên tục: TikTok Shop tăng hoa hồng gian hàng thường từ 3–4% lên 10–12% từ 18/07/2025. (Nguồn: Tuổi Trẻ, 06/08/2025; S-10)
- COD vẫn phổ biến và đang giảm dần. Các nguồn ước từ khoảng một phần ba đến hai phần ba tùy cách đo, chưa đủ để chốt một tỷ lệ chung, nên tài liệu không dùng tỷ lệ COD toàn thị trường. (Nguồn: PCMI, 2024 và tổng hợp, mới xác nhận một phần; S-09) Quy trình COD thực tế có phiên chuyển tiền và tra soát với sao kê. (Nguồn: GHN, đọc 12/12/2026; S-25)
- Bỏ thuế khoán với hộ kinh doanh từ 01/01/2026 làm tăng nhu cầu tách khoản thu bán hàng khỏi tiền chủ tự nạp (ND-11). (Nguồn: VCCI, 19/05/2025; S-12)
- Nền VPBank: khoảng 200.000 khách SME cuối 2025 (Nguồn: VPBank, Báo cáo thường niên 2025; S-22); hơn 100.000 doanh nghiệp dùng NEOBiz theo VPBank tự công bố (Nguồn: CafeF, 15/11/2025; S-23); tỷ lệ CASA 14% (Nguồn: VPBank, Performance Pack 2Q26; S-24).

Khung pháp lý tác động đến thiết kế (văn bản sửa đổi cần pháp chế VPBank đối chiếu, GA-13):

| Văn bản | Nội dung | Tác động đến sản phẩm |
|---|---|---|
| NQ 198/2025/QH15; NĐ 141/2026/NĐ-CP (S-12, S-13) | Bỏ thuế khoán từ 01/01/2026; ngưỡng miễn thuế 1 tỷ đồng/năm | Hộ cần tách tiền bán với tiền tự nạp; phân nhóm hộ khi mở rộng |
| NĐ 117/2025/NĐ-CP (S-11) | Sàn khấu trừ và nộp thuế thay hộ, cá nhân bán hàng từ 01/07/2025 | Quyết toán sàn có thêm dòng khấu trừ thuế; luật tính phải tách dòng |
| TT 25/2025/TT-NHNN; TT 18/2026/TT-BTC (S-14, S-15) | Tài khoản hộ đúng tên hộ từ 01/03/2026; hộ thông báo tài khoản, ví dùng kinh doanh cho cơ quan thuế | Nhận diện tài khoản hộ khi đối chiếu sao kê; lý do gom tiền về một tài khoản |
| Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15; NĐ 330/2026/NĐ-CP (S-17, S-18) | Hiệu lực 01/01/2026; xử phạt vi phạm dữ liệu cá nhân từ 19/08/2026 | Che dữ liệu người mua, ghi nhận đồng ý theo mục đích, phân quyền theo cửa hàng |
| TT 15/2024/TT-NHNN, đã sửa đổi (S-19) | Ít nhất 60 ngày yêu cầu tra soát; bên nhận trả lời trong 4 ngày làm việc | Nhắc hạn khiếu nại; phạm vi theo loại thanh toán cần xác nhận (P-09, GA-05) |

### 2.2 Quy mô tệp và giới hạn ước tính

- Nền VPBank khoảng 200.000 khách SME (cuối 2025). Bốn tỷ lệ lọc dưới đây là giả định, chưa có thống kê, áp theo thứ tự lên số còn lại.

| Bước lọc hoặc kết quả | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Bán hàng hóa | 10% | 20% | 30% |
| Có kênh online tự vận hành | 5% | 15% | 25% |
| Có COD hoặc sàn trả theo đợt | 50% | 65% | 80% |
| Chưa có ERP đối soát xuyên kênh | 50% | 65% | 80% |
| SME VPBank sau lọc (làm tròn) | ~250 | ~2.500 | ~9.600 |

- Công thức cơ sở: 200.000 × 20% × 15% × 65% × 65% = 2.535, làm tròn khoảng 2.500. Đây là độ nhạy quy mô, chưa tính tỷ lệ đủ dữ liệu, đủ người duyệt và đồng ý tham gia, nên tệp thực tế có thể nhỏ hơn (GA-01).
- Toàn quốc: 859.048 doanh nghiệp hoạt động cuối 2025 (S-01) và khoảng 97% là DNNVV cuối 2024 (S-02) là hai số khác kỳ, không nhân chéo. Hộ kinh doanh có ba số theo ba phạm vi: gần 5,3 triệu cơ sở cá thể (S-03), khoảng 3,83 triệu hộ do ngành thuế quản lý (S-04), khoảng 6,1 triệu hộ theo ước tính của VCCI (S-05). Hộ kinh doanh đạt sàn doanh thu ≥ 100 triệu đồng/tháng thuộc tệp mục tiêu từ 19/12/2026; hộ dưới ngưỡng thuộc lộ trình (F-20).

**Tệp mục tiêu N = 10.000 (mục 13).** Tệp gồm 2.500 SME theo phễu GA-01 và 7.500 hộ kinh doanh bán đa kênh có dòng tiền từ 100 triệu đồng/tháng, ước tính khoảng 2,5% của gần 300.000 khách Shop Thịnh Vượng (Nguồn: VnExpress, 03/07/2026; S-27; tỷ lệ 2,5% là giả định). Cần xác nhận: VPBank đếm tệp đủ điều kiện ở cổng 0 (VPBank).

| Thành phần tệp mục tiêu | Số cửa hàng | Căn cứ |
|---|---:|---|
| SME theo phễu GA-01 | 2.500 | Bốn tỷ lệ lọc tại bảng trên; GA-01 |
| Hộ kinh doanh bán đa kênh, dòng tiền ≥ 100 triệu đồng/tháng | 7.500 | Khoảng 2,5% của gần 300.000 khách Shop Thịnh Vượng (S-27); tỷ lệ 2,5% là giả định |
| Tổng tệp mục tiêu N | 10.000 | Mục 13.1 |

Phạm vi thí điểm ưu tiên vẫn là SME theo phễu GA-01 (2.500). Độ nhạy N = 2.500 SME giữ tại mục 13.

### 2.3 Phát biểu vấn đề

- Chủ doanh nghiệp nắm được đơn đã giao; kế toán nhận một khoản báo có gộp. Không có chi tiết theo đơn thì không xác định được bên đang giữ tiền, số thực nhận sau phí và ngày đến hạn.
- Hệ quả: khách chờ hoàn tiền; khoản quá hạn bị bỏ sót; khiếu nại được gửi khi tiền còn đang về.
- Tiêu chí thành công: mỗi khoản tiền truy được về đơn và chứng từ; tiền của khách được xử lý trước; chỉ đòi khoản đã quá hạn; khoản còn trong hạn có ngày kiểm lại; hồ sơ được theo dõi đến khi tiền thực về và được xác nhận đóng có chứng từ.

### 2.4 Nỗi đau theo dòng tiền

| Mã | Dòng tiền / kênh | Nỗi đau | Người chịu |
|---|---|---|---|
| ND-01 | COD | Hãng đã thu hộ nhưng qua hạn vẫn chưa nộp, chủ cửa hàng thiếu tiền hàng (ví dụ ORD-00047) | Chủ cửa hàng |
| ND-02 | COD | Tiền còn trong ân hạn bị ghi là thất thoát, dẫn đến đòi hãng quá sớm (ví dụ ORD-02186) | Kế toán |
| ND-03 | Sàn | Sàn trả gộp nhiều đơn, một khoản báo có khó chỉ ra đơn nào còn thiếu | Kế toán |
| ND-04 | Sàn | Phí đổi theo kỳ, tiền hàng hoàn bị khấu trừ; áp sai điều khoản sẽ tính sai số sàn còn nợ | Kế toán sàn |
| ND-05 | Cổng web / thẻ | Hồ sơ tranh chấp thẻ có hạn phản hồi; gom chứng từ chậm có thể làm cửa hàng mất tiền | Nhân viên thanh toán |
| ND-06 | Cổng web | Mã giao dịch của cổng khác mã đơn, khó lần từ tiền cổng trả về đơn gốc | Kế toán |
| ND-07 | Chuyển khoản / QR | Khách chuyển đúng số tiền nhưng thiếu mã đơn, thu ngân khó xác nhận đơn nào đã trả | Thu ngân, người mua |
| ND-08 | Chuyển khoản | Khoản chuyển chưa rõ nguồn dễ bị gán nhầm vào đơn bán hàng | Kế toán |
| ND-09 | Tiền của khách / cổng web | Một đơn bị thu hai lần, khách chờ hoàn khoản bị trừ thừa (ví dụ ORD-00373) | Người mua, nhân viên thanh toán |
| ND-10 | Tiền của khách / đơn trả trước | Đơn đã hủy nhưng khách chưa nhận lại tiền | Người mua |
| ND-11 | Sổ sách / tài khoản ngân hàng | Tiền chủ tự nạp lẫn với tiền bán, ghi cả vào doanh thu làm sai sổ | Chủ cửa hàng, kế toán |
| ND-12 | Sổ sách / công nợ | Kế toán đóng khoản phải thu khi mới gửi khiếu nại, khoản còn thiếu biến khỏi danh sách theo dõi | Kế toán công nợ |

Tần suất và mức tổn thất bình quân của từng nỗi đau chưa có số đo trực tiếp; sẽ đo trong thí điểm (KPI-13 đến KPI-15).


## 3. Khách hàng và kênh trọng tâm

### 3.1 Định nghĩa phân khúc

- Doanh nghiệp nhỏ và vừa bán lẻ hàng hóa, có ít nhất một kênh online tự vận hành và ít nhất một hãng COD hoặc sàn trả tiền theo đợt.
- ERP hiện có chưa bao phủ đối soát xuyên kênh, hoặc doanh nghiệp chưa dùng ERP.
- Doanh nghiệp cung cấp được dữ liệu đơn, quyết toán, sao kê và có ít nhất hai người có thể duyệt (hai tài khoản có Q3 thuộc hai người khác nhau) để làm được hành động cần hai cấp theo mức sàn (mục 10.5). Hệ thống vẫn chạy với cửa hàng một tài khoản: hành động một cấp làm được; hành động cần hai cấp dừng ở "Chờ duyệt cấp 2" (luật cứng 2, 5). Điều kiện hai người duyệt là điều kiện của phân khúc thí điểm, kiểm tra ở từng doanh nghiệp.
- Người dùng phía cửa hàng làm việc theo vai trò do cửa hàng cấu hình từ năm quyền Q1–Q5 (bộ mẫu: Kế toán, Quản lý, Chủ cửa hàng). Người dùng phía ngân hàng gồm hai vai trò định sẵn, chỉ xem: RM (nhân viên quan hệ khách hàng phụ trách cửa hàng) và Tuân thủ. Hãng vận chuyển, sàn, cổng thanh toán là bên nhận khiếu nại, không phải người dùng.

### 3.2 Các nhóm ngoài thí điểm đầu

- Cửa hàng chỉ bán tại quầy: thiếu luồng đơn online cần đối chiếu.
- F&B qua ứng dụng giao đồ ăn: cần đối chiếu phí và voucher theo hợp đồng riêng, cần thêm dữ liệu và nghiên cứu chuyên ngành. Có bằng chứng nhu cầu đối soát thực tế (Nguồn: ShopeeFood, đọc 12/12/2026; S-26).
- Doanh nghiệp chỉ bán trên sàn: thiếu kênh online tự vận hành.
- Doanh nghiệp lớn hoặc đã có ERP đối soát xuyên kênh; ngành dịch vụ và B2B có chu kỳ thanh toán khác.
- Hộ kinh doanh đạt sàn doanh thu ≥ 100 triệu đồng/tháng thuộc tệp mục tiêu từ 19/12/2026 (mục 2.2, 13); hộ dưới ngưỡng thuộc lộ trình (F-20). Hộ một chủ: khi triển khai thật, hệ thống tự áp chế độ một chủ theo loại hình đăng ký (chủ hộ tự duyệt, hồ sơ lớn thêm xác thực lại; mục 10.5); cần VPBank xác nhận (GA-07). MCH-030 (ORD-01646) là ca minh họa giới hạn của cửa hàng một tài khoản: hành động một cấp làm được, hành động cần hai cấp dừng ở "Chờ duyệt cấp 2" (luật cứng 2, 5); MCH-030 không phải khách thí điểm.

Việc chưa ưu tiên một nhóm không chứng minh nhóm đó thiếu nhu cầu.

### 3.3 Trọng tâm theo loại chênh lệch

- **Tiền của khách** (web, QR) xử lý trước: giao dịch thu trùng (DUPLICATE_CAPTURE) và đơn hủy chưa hoàn (CANCEL_NOT_REFUNDED).
- **Tiền ở bên thứ ba:** COD chưa nộp (COD_NOT_REMITTED), quyết toán trễ (SETTLEMENT_LATE), tiền bị giữ (PROVIDER_HOLD), khoản bù trừ (PAYOUT_NETTING).
- **Khoản còn trong hạn (IN_TRANSIT)** có ngày kiểm lại. Chỉ lập khiếu nại khi đủ bằng chứng và đã qua hạn.
- **Sáu mã trọng tâm** DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED, COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING có luồng hành động đầy đủ kèm nháp gửi bên thứ ba. Các mã còn lại dùng hành động mặc định theo bảng quyết định 22 mã (mục 10.4).
- CASH_DRAWER_SHORT chỉ hiển thị chênh két, không mở hồ sơ trong MVP; NONE và IN_TRANSIT không mở hồ sơ.
- Các kênh còn lại xử lý ở mức cơ bản trên cùng bộ luật.

### 3.4 Lý do chọn và giới hạn bằng chứng

- Nối vận đơn COD, đợt quyết toán và sao kê là bài toán có thật. (Nguồn: GHN, đọc 12/12/2026; S-25)
- Nhóm chọn SME bán hàng hóa có COD hoặc sàn làm giả thuyết phạm vi thí điểm hẹp. Chưa có khảo sát so sánh để kết luận nhóm này có nhu cầu hoặc mức sẵn sàng trả phí cao nhất; điều kiện xem xét lại ở PL-A.
- Bộ dữ liệu của Ban tổ chức chỉ dùng để chạy, kiểm thử và trình diễn, không dùng làm căn cứ chọn hoặc loại thị trường.

### 3.5 Persona (nhân vật giả định)

Persona hình thành từ nghiên cứu tài liệu, chưa qua phỏng vấn người dùng thật (GA-10). Persona mô tả con người; quyền trong hệ thống do vai trò được gán quyết định (mục 10.5).

| Persona | Mục tiêu | Nỗi đau | Hành vi | Cần gì từ sản phẩm | Vai trò mẫu thường gán |
|---|---|---|---|---|---|
| Chủ SME bán online (kèm COD) | Biết tiền khả dụng để nhập hàng | COD quá hạn, sàn trả thiếu chi tiết (ND-01, ND-03) | Xem sao kê, hỏi kế toán khoản lớn | Tổng tiền theo bên giữ, hạn và chứng từ để duyệt đòi; cấu hình người duyệt | Chủ cửa hàng (Q1–Q5) |
| Kế toán cửa hàng | Chốt công nợ đúng từng đơn | Phí sàn đổi, mã cổng lệch, dễ đóng nợ sớm (ND-04, ND-06, ND-12) | Ghép file đơn, quyết toán, sao kê, khoảng 6 giờ/tuần | Truy đến dòng gốc, sửa nháp hồ sơ, theo dõi "còn thiếu" đến khi tiền về | Kế toán (Q1, Q2) |
| Quản lý cửa hàng | Kiểm soát khoản chi ra và khiếu nại gửi đi | Thiếu bằng chứng khi duyệt (ND-09, ND-10) | Xem hàng chờ duyệt; yêu cầu bằng chứng trước khi duyệt | Hàng chờ duyệt có bằng chứng và số cấp yêu cầu | Quản lý (Q1, Q3, Q4) |
| Chủ hộ chưa có kế toán (lộ trình) | Biết việc cần xử lý trong ngày | Dễ đòi sớm hoặc lẫn tiền tự nạp (ND-02, ND-11) | Tự kiểm tra tài khoản trên điện thoại | Danh sách việc bằng tiếng Việt đơn giản, ngày kiểm lại; trạng thái "Chờ duyệt cấp 2" hiển thị rõ khi chỉ có một tài khoản | Chủ cửa hàng (Q1–Q5) |
| RM VPBank | Tư vấn kênh thu và dịch vụ phù hợp cho cửa hàng phụ trách | Báo có thiếu tham chiếu, doanh thu lẫn tiền tự nạp (ND-07, ND-11) | Trao đổi với chủ cửa hàng về khoản khó khớp; chỉ xem khi cửa hàng đồng ý | Tổng quan, sức khỏe dòng tiền, kênh thu và phương án VPBank của cửa hàng đã đồng ý, ở chế độ chỉ xem; gợi ý sản phẩm có nguồn | RM (vai trò phía ngân hàng) |

## 4. Các bên liên quan và nhu cầu

Phía cửa hàng được mô tả theo quyền, không theo chức danh: tài khoản nhận quyền qua vai trò được gán; một người có thể giữ nhiều vai trò (mục 10.5). Phía ngân hàng có hai vai trò định sẵn; cửa hàng không sửa các vai trò này.

![Hình 1. Sơ đồ ngữ cảnh DOSANA](../overview/img/01_ngu_canh.png)

*Hình 1. Sơ đồ ngữ cảnh DOSANA.*

> **Ghi chú:** Bên trái là vai trò của cửa hàng (tự cấu hình, bộ mẫu Chủ cửa hàng, Kế toán, Quản lý) và vai trò phía ngân hàng (RM, Tuân thủ; định sẵn, chỉ xem); phía trên là nguồn dữ liệu giả lập; bên phải là bên thứ ba giả lập, chỉ nhận yêu cầu sau khi được duyệt; phía dưới là kho tài liệu sản phẩm VPBank dùng cho tra cứu có trích nguồn.

| Bên | Loại · vai trò trong hệ thống | Nhu cầu | Mối quan tâm / rủi ro | Ảnh hưởng · Quan tâm | Sản phẩm phục vụ |
|---|---|---|---|---|---|
| Chủ cửa hàng / chủ hộ | Phía cửa hàng; thường gán vai trò có đủ Q1–Q5 (mẫu Chủ cửa hàng) | Biết bán được bao nhiêu so với thực nhận; kiểm soát quyền, cấu hình và đồng ý | Mất tiền, tốn thời gian | Cao · Cao | Tổng quan, bản đồ tiền, việc cần làm (SC-1); đồng ý (SC-6); quản trị (SC-12, SC-13, P1) |
| Người có Q2 (Sửa nháp) | Phía cửa hàng; vai trò có Q2 (mẫu Kế toán) | Nạp dữ liệu, đối soát, điều tra, sửa nháp khiếu nại, hoàn tiền, chỉnh sổ | Sai sổ, thiếu bằng chứng | Trung bình · Cao | Nạp dữ liệu (SC-8), Việc cần xử lý (SC-2), chi tiết đơn và hồ sơ (SC-3) |
| Người có Q3 (Duyệt và gửi) | Phía cửa hàng; vai trò có Q3 được ma trận chỉ định cho từng cấp (bộ mẫu: Quản lý cấp 1, Chủ cửa hàng cấp 2) | Đủ bằng chứng để duyệt đúng cấp; người duyệt cấp cuối gửi; xác nhận "chờ" với khoản IN_TRANSIT | Duyệt sai, bị coi là tự duyệt | Cao · Cao | Hàng chờ duyệt (SC-4), chi tiết hồ sơ (SC-3) |
| Người có Q4 (Đóng hồ sơ) | Phía cửa hàng; vai trò có Q4 (bộ mẫu: Quản lý, Chủ cửa hàng) | Đóng hồ sơ khi đủ điều kiện và chứng từ | Đóng khi tiền chưa về | Cao · Trung bình | Chi tiết hồ sơ (SC-3) |
| Người có Q5 (Quản trị) | Phía cửa hàng; vai trò có Q5 (bộ mẫu: Chủ cửa hàng) | Quản lý vai trò, tài khoản, cấu hình trong giới hạn mức sàn; bật, thu hồi đồng ý | Cấu hình sai; thiếu người duyệt hợp lệ | Cao · Trung bình | SC-6; SC-12, SC-13 (P1) |
| RM | Phía ngân hàng; vai trò định sẵn, chỉ xem (P1) | Hiểu vấn đề thu tiền của cửa hàng được phân công và đang bật đồng ý; gợi ý dịch vụ có nguồn | Xem cửa hàng chưa đồng ý; gợi ý sản phẩm sai | Cao · Trung bình | SC-1, SC-5, SC-10 ở chế độ chỉ xem; chọn cửa hàng tại SC-0 |
| Tuân thủ | Phía ngân hàng; vai trò định sẵn, chỉ xem | Lưu vết, che dữ liệu, ghi nhận đồng ý; cờ tín hiệu cần rà soát | Chế tài theo Luật Bảo vệ dữ liệu cá nhân | Cao · Trung bình | Nhật ký kiểm toán (SC-14) |
| VPBank (đơn vị chủ quản) | Tổ chức; bên đặt mức sàn của ma trận phê duyệt | Kiểm soát rủi ro vận hành; CASA; dữ liệu khi cửa hàng đồng ý | Uy tín khi giải pháp sai; chi phí triển khai | Cao · Trung bình | Mức sàn chỉ đọc (C3); phương án VPBank (F-06); bản tóm tắt (F-14, P1) |
| Bên giữ tiền (cổng, sàn, hãng vận chuyển, ngân hàng) | Bên nhận khiếu nại (giả lập) | Khiếu nại chính xác, có bằng chứng | Khiếu nại sai | Thấp · Thấp | Gói bằng chứng chuẩn, chỉ gửi sau khi đủ cấp duyệt |
| Ngân hàng nhận thanh toán thẻ (acquirer) | Bên xử lý tranh chấp thẻ (CHARGEBACK); bên ngoài hệ thống, giả lập như bên thứ ba trong MVP | Nhận hồ sơ bằng chứng tranh chấp trong hạn phản hồi | Tranh chấp quá hạn, mất tiền | Trung bình · Trung bình | Hồ sơ bằng chứng tranh chấp thẻ, đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận |
| Người mua | Chủ thể dữ liệu | Được hoàn tiền, không lộ dữ liệu | Tiền bị giữ | Thấp · Cao | Ưu tiên tiền của khách (QT-01); che dữ liệu (BR-30) |

## 5. Quy trình As-Is và To-Be

Mục này mô tả quy trình hiện tại của cửa hàng (As-Is, theo Phụ lục C của đề bài) và quy trình mục tiêu khi dùng DOSANA (To-Be). Sơ đồ To-Be phân biệt bước do luật thực hiện, bước do AI thực hiện và bước do người có quyền quyết định.

### 5.1 As-Is: 8 giai đoạn hiện tại

![Hình 2. Quy trình As-Is](../overview/img/03_as_is.png)

*Hình 2. Quy trình As-Is.*

> **Ghi chú:** 8 giai đoạn hiện tại của cửa hàng theo Phụ lục C của đề bài, từ bán và thu tiền đến báo cáo, thuế. Các giai đoạn đối soát, phát hiện, tìm nguyên nhân, xử lý và theo dõi thực hiện thủ công trên bảng tính, email và nhóm chat.

MVP chủ yếu phủ giai đoạn 3 đến 7; giai đoạn 1, 2 cung cấp dữ liệu; giai đoạn 8 thuộc lộ trình.

| Giai đoạn | Người bán làm gì hiện nay | Khó khăn | Nỗi đau |
|---|---|---|---|
| 1. Bán và thu tiền | Ghi đơn trên POS, phần mềm bán hàng hoặc sàn; tiền về ngân hàng, ví, số dư sàn, số dư COD của hãng | Mỗi kênh có mã đơn và lịch trả riêng; ngân hàng chỉ thấy tiền, không thấy chi tiết đơn | ND-06, ND-07 |
| 2. Chốt cuối ngày | Đếm tiền mặt, xem thông báo ngân hàng | Chỉ tiền mặt và chuyển khoản tức thời đối chiếu được trong ngày; tiền tự nạp lẫn tiền bán | ND-11 |
| 3. Đối soát | Kế toán ghép đơn, đợt trả tiền, sao kê trên bảng tính hằng tuần hoặc tháng (khoảng 6 giờ/cửa hàng/tuần) | Tiền về một cục; mã khác nhau giữa hệ thống; phí đổi theo thời gian | ND-03, ND-04, ND-06, ND-08 |
| 4. Phát hiện chênh lệch | Phát hiện khi chốt ngày hoặc đối soát | Phát hiện muộn; tiền đang về bị nhầm với tiền mất | ND-02 |
| 5. Tìm nguyên nhân | Gọi hoặc nhắn ngân hàng, cổng, sàn, hãng | Chậm, thủ công; dễ bỏ lỡ hạn phản hồi tranh chấp | ND-01, ND-05 |
| 6. Xử lý | Gửi email, phiếu, nhóm chat; khiếu nại, hoàn tiền, chỉnh sổ | Không rõ ai hành động; bằng chứng gom thủ công; khoản thu hai lần, đơn hủy chờ lâu | ND-09, ND-10 |
| 7. Theo dõi và đóng | Theo dõi khiếu nại còn mở | Vấn đề bị bỏ hoặc đóng trước khi tiền về | ND-12 |
| 8. Báo cáo, thuế (lộ trình) | Kê khai doanh thu | Sổ không khớp tiền làm doanh thu và GTGT sai | ND-11 |

### 5.2 To-Be: luật, AI và người có quyền

Nguyên tắc: luật tính mọi con số; AI giải thích và soạn nháp, không có quyền ghi; người có quyền quyết định. Mỗi làn người trên sơ đồ là một quyền (Q2 Sửa nháp, Q3 Duyệt và gửi, Q4 Đóng hồ sơ); tài khoản thuộc vai trò có quyền đó thì thực hiện bước đó. Số cấp duyệt và vai trò từng cấp do ma trận phê duyệt hai tầng quyết định (mục 10.5), không do người lập chọn. Mọi bước ghi nhật ký kiểm toán, chỉ ghi thêm.

![Hình 3. Quy trình To-Be xử lý ngoại lệ](../overview/img/04_to_be.png)

*Hình 3. Quy trình To-Be xử lý ngoại lệ.*

> **Ghi chú:** Theo làn: người có Q2, người có Q3, người có Q4, AI (không có quyền ghi), Hệ thống (bộ luật) và bên thứ ba (giả lập). Luồng chính: chạy hằng ngày hoặc nạp file → đối soát → kiểm tra còn trong hạn → mở hồ sơ, gán người phụ trách có tên theo C5 → AI L1 tự chạy khi hồ sơ mở, soạn nháp → luật kiểm lại và tra ma trận → duyệt một cấp (≤ 1.000.000đ, không đổi sổ) hoặc hai cấp (> 1.000.000đ hoặc đổi sổ) → người duyệt cấp cuối bấm Gửi → theo dõi "còn thiếu" → chờ xác nhận đóng → đóng kèm chứng từ. Nhánh IN_TRANSIT dẫn tới bước xác nhận "chờ" của người có Q3. Chạy hằng ngày và cảnh báo AL-00 đến AL-04 theo F-28.

![Hình 4. Quy trình To-Be kênh thu và phương án VPBank](../overview/img/05_to_be_kenh_vpbank.png)

*Hình 4. Quy trình To-Be kênh thu và phương án VPBank.*

> **Ghi chú:** Quy trình To-Be khuyến nghị kênh thu và phương án VPBank theo làn RM (chỉ xem), người có Q5, AI và Hệ thống: luật chấm kênh và kết luận giữ, đổi, thêm, bỏ; khi đề xuất nêu dịch vụ không phải VPBank, luật chọn dịch vụ VPBank gần nhất (COD: gợi ý thu trước cho đơn web; sàn: VPBank không có dịch vụ thay thế trực tiếp); AI (L3) giải thích bằng RAG có trích nguồn; luật kiểm số trong lời giải thích; người có Q5 bật đồng ý và gửi bản tóm tắt (P1); RM xem SC-1, SC-5, SC-10 ở chế độ chỉ xem.

| Bước | Làn thực hiện | Việc | Kết quả | Tham chiếu |
|---|---|---|---|---|
| 1 | Người có Q2; Hệ thống | Bấm [Chạy hằng ngày] tại thanh trên chung (hoặc nạp file CSV theo mẫu tại SC-8); hệ thống kéo dữ liệu theo ngày đánh giá; luật kiểm dòng lỗi, thiếu, trùng; nạp lại không cộng đúp | Dữ liệu hợp lệ; danh sách dòng lỗi | F-01, F-28, BR-28 |
| 2 | Hệ thống | Che dữ liệu người mua; chuẩn hóa mã; nối khóa (mục 9.2) | Bản ghi đã nối, đã che | F-11, BR-03, BR-30 |
| 3 | Hệ thống | Tính số tiền ròng và ngày tiền về dự kiến từng đơn; so khớp đơn, thanh toán, quyết toán, sao kê, sổ; tách khoản phi doanh thu; gán mã nguyên nhân | Kết quả đối soát từng đơn | F-02a, F-02b, BR-04, BR-07, BR-08, BR-11 |
| 4 | Hệ thống | Đơn IN_TRANSIT: nhãn "Chưa tới hạn, không đòi", khóa khiếu nại, tính ngày kiểm lại; không mở hồ sơ đòi tiền | Đơn ở trạng thái chờ | BR-19 |
| 5 | Người có Q3 | Xác nhận "chờ đến ngày X" với khoản IN_TRANSIT (xác nhận, không phải duyệt); đến ngày kiểm lại, hệ thống đối soát lại | Nhật ký ghi tên tài khoản, thời điểm | BR-19, UC-06 |
| 6 | Hệ thống | Mở hồ sơ trạng thái "Phát hiện" cho mỗi ngoại lệ; xếp ưu tiên (tiền của khách trước); gán ngay một tài khoản phụ trách có tên theo C5 (mã nguyên nhân, kênh → vai trò → tài khoản mặc định của cửa hàng; vai trò chưa có tài khoản thì gán chủ cửa hàng) | Hồ sơ; danh sách việc | BR-14, BR-15, BR-16 |
| 7 | AI (L1) | Tự chạy ngay sau đối soát khi hồ sơ mở (không cần bấm; chạy lại khi dữ liệu nguồn của đơn thay đổi); giải thích nguyên nhân, soạn nháp khiếu nại, hoàn tiền hoặc chỉnh sổ từ dữ liệu đã che và kết quả của luật | Nháp | F-05, BR-17 |
| 8 | Hệ thống | Kiểm lại mọi số tiền, ngày, mã trong nháp của AI; lệch thì chặn nháp của AI, thay bằng nháp theo mẫu của luật (`fallback_used`, nhãn "Nháp theo mẫu"); người duyệt không thấy số sai; nháp đạt kiểm (của AI hoặc theo mẫu) đi tiếp bước 10 và vào thẳng "Chờ duyệt cấp 1" | Nháp đạt kiểm | F-07, BR-18 |
| 9 | Người có Q2 | Sửa nháp khi cần (tùy chọn), khi hồ sơ ở "Phát hiện" hoặc "Chờ duyệt"; luật kiểm lại mỗi lần lưu; sửa làm số khác luật thì lần lưu bị chặn, nháp trước đó giữ nguyên; lưu hợp lệ thì hồ sơ nộp lại vào "Chờ duyệt cấp 1", các lượt duyệt đã có bị hủy và ghi nhật ký | Nháp đã sửa, đạt kiểm | UC-07 |
| 10 | Hệ thống | Tra ma trận phê duyệt (C3) theo bảng hành động, số tiền, có thay đổi sổ sách hay không; xác định số cấp và vai trò từng cấp; chuyển hồ sơ sang "Chờ duyệt" | Hồ sơ "Chờ duyệt cấp 1" | F-08, BR-21 |
| 11 | Người có Q3 | Duyệt hoặc từ chối từng cấp tại SC-4. Hồ sơ ≤ 1.000.000đ không đổi sổ: một người duyệt có tên. Trên 1.000.000đ hoặc đổi sổ sách: hai người duyệt khác nhau (CHARGEBACK luôn hai cấp). Từ chối kèm lý do đưa hồ sơ về "Phát hiện". Không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N" | Hồ sơ "Đã duyệt" | BR-21, BR-33 |
| 12 | Người có Q3 (người duyệt cấp cuối) | Bấm Gửi (thao tác riêng) hồ sơ đã duyệt tới bên giữ tiền (giả lập); hệ thống chỉ chuẩn bị gói gửi, không tự gửi. Ngay trước khi gửi, luật kiểm lại số theo dữ liệu mới nhất: dữ liệu nguồn đổi sau khi duyệt thì đề xuất hết hiệu lực (`stale`), không gửi được (409 `PROPOSAL_STALE`) và xử lý theo nhánh 10 | "Đã gửi", tự động sang "Đang theo dõi" | BR-16, BR-20 |
| 13 | Bên thứ ba (giả lập) | Phản hồi, nộp tiền hoặc hoàn tiền theo hồ sơ đã gửi | Phản hồi; dòng sao kê mới | – |
| 14 | Người có Q2; Hệ thống | Người có Q2 ghi nhận "Hãng đã phản hồi" (không đổi trạng thái). Hệ thống tính "còn thiếu" = số cần thu − số đã về theo sao kê; còn thiếu > 0 thì giữ "Đang theo dõi"; còn thiếu = 0, hoặc có quyết định xử lý phần còn thiếu đã duyệt theo ma trận, thì chuyển "Chờ xác nhận đóng". P1: tự tính lại khi nạp sao kê mới | Trạng thái hồ sơ | BR-16 |
| 15 | Người có Q4 | Xác nhận đóng khi đủ chứng từ theo bảng C4 | Hồ sơ "Đã đóng" | BR-16, BR-31 |
| 16 | Hệ thống; AI (L3) | Chấm kênh, khuyến nghị giữ, đổi, thêm, bỏ; hiện phương án VPBank khi đủ điều kiện; AI tư vấn bằng RAG có trích nguồn | Khuyến nghị kênh tại SC-5 | F-24, F-06, BR-23, BR-24, BR-25 |
| 17 | Người có Q5 | Bật hoặc thu hồi đồng ý theo mục đích; gửi bản tóm tắt cho VPBank (gửi mô phỏng, P1) | Nhật ký đồng ý; bản tóm tắt đã gửi | F-10, F-14, BR-13, BR-29 |
| 18 | RM (chỉ xem, P1) | Xem SC-1, SC-5, SC-10 của cửa hàng được phân công và đang bật đồng ý | Tư vấn dịch vụ | F-22, BR-26 |
| 19 | Hệ thống; AI (L2) | Đánh giá 5 quy tắc cảnh báo AL-00 đến AL-04 sau đối soát; lưu cảnh báo, cập nhật chuông trong ứng dụng và bản tin hằng ngày; AI L2 tóm tắt bản tin; không cảnh báo khoản IN_TRANSIT còn trong hạn | Cảnh báo; bản tin hằng ngày | F-28, BR-35 |

Các nhánh xử lý:

1. Tiền của khách được xử lý trước (QT-01).
2. Khoản còn trong hạn: không đòi, không khiếu nại; một người có Q3 xác nhận "chờ"; hệ thống hẹn ngày kiểm lại (BR-19, GA-16).
3. Số cấp duyệt do ma trận và bảng hành động quyết định: hồ sơ ≤ 1.000.000đ không đổi sổ một người duyệt có tên; trên 1.000.000đ hoặc mọi thay đổi sổ sách (hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có) hai người duyệt khác nhau; CHARGEBACK luôn hai cấp; ngưỡng tính trên tổng cùng hồ sơ và cùng bên giữ tiền trong ngày (mục 10.5). AI là bên soạn, không tính là một cấp; hệ thống không tự gửi.
4. Từ chối ở bất kỳ cấp nào đưa hồ sơ về "Phát hiện" kèm lý do; nháp được sửa và đi lại từ bước 8.
5. Không đủ người duyệt hợp lệ: hồ sơ dừng ở "Chờ duyệt cấp N", hiển thị trạng thái đó và vẫn nằm trong danh sách việc (luật cứng 5).
6. Tiền về một phần: hồ sơ giữ "Đang theo dõi" với "còn thiếu" > 0. Bên giữ tiền từ chối phần còn lại thì quyết định xóa nợ đi qua ma trận ở dòng thay đổi sổ sách (hai cấp); duyệt xong hồ sơ mới sang "Chờ xác nhận đóng".
7. Dữ liệu người mua được che trước khi đưa vào AI, log, video (BR-30).
8. Đồng ý của cửa hàng là điều kiện trước khi dùng doanh thu đã xác minh cho mục đích khác, kể cả khi RM xem số liệu (BR-29).
9. Chạy hằng ngày và cảnh báo (F-28): cảnh báo AL-00 đến AL-04 chỉ là thông báo đọc, không thay quy trình duyệt, gửi, đóng hồ sơ; không cảnh báo khoản IN_TRANSIT còn trong hạn; dùng từ "quá hạn", không dùng từ "mất".
10. Dữ liệu nguồn đổi khi hồ sơ đang "Chờ duyệt" hoặc "Đã duyệt" (ví dụ tiền về trước khi gửi): đề xuất cũ hết hiệu lực, các lượt duyệt bị hủy. Số cần thu còn lớn hơn 0 thì hồ sơ về "Phát hiện", AI soạn lại theo số mới và duyệt lại từ cấp 1; tiền về đủ thì hồ sơ sang "Chờ xác nhận đóng" kèm dòng sao kê khớp. Hệ thống không gửi yêu cầu đòi khoản đã nhận.

**Năm quy tắc cảnh báo (F-28).** Điều kiện đầy đủ và các trường hợp không cảnh báo xem `docs/functions/M2_doi_soat/08_chay_tu_dong_va_canh_bao.md`.

| Mã | Cảnh báo khi | Mức | Người nhận |
|---|---|---|---|
| AL-00 | Không kéo được dữ liệu từ một hoặc nhiều nguồn trong lần chạy hằng ngày; hệ thống giữ kết quả lần chạy trước, không đối soát trên dữ liệu thiếu | Cao | Người có Q2 |
| AL-01 | Phát hiện mới khoản tiền của khách: thu hai lần (`DUPLICATE_CAPTURE`) hoặc hủy chưa hoàn (`CANCEL_NOT_REFUNDED`); bậc QT-01 | Cao | Chủ cửa hàng; người phụ trách hồ sơ |
| AL-02 | Đơn chuyển từ "trong hạn" sang "quá hạn" tại ngày đánh giá (Phụ lục A, P-03) | Trung bình; Cao khi số cần thu từ 1.000.000đ (P-20) | Người phụ trách hồ sơ (C5) |
| AL-03 | Hồ sơ chưa đóng còn không quá 7 ngày (P-19) đến hạn chót P-09 | Cao | Người phụ trách hồ sơ |
| AL-04 | Tiền đang rủi ro của một hồ sơ từ 1.000.000đ (P-20) | Trung bình | Quản lý |

### 5.3 So sánh As-Is và To-Be

| Giai đoạn | Thực hiện (As-Is → To-Be) | Thời gian | Rủi ro giảm được |
|---|---|---|---|
| 1–2. Bán, thu tiền, chốt ngày | Kế toán, thu ngân → người có Q2 bấm [Chạy hằng ngày] hoặc nạp file theo mẫu, luật kiểm tra | Bớt công ghép file | Lẫn tiền phi doanh thu (ND-11); mã lệch (ND-06, ND-07) |
| 3. Đối soát | Kế toán → luật nối khóa và tính theo hợp đồng | Chiếm nhiều giờ nhất trong 6 giờ/tuần; mức giảm 50% là giả định (GA-02) | Khớp nhầm, bỏ sót đơn (ND-03, ND-04, ND-08) |
| 4–5. Phát hiện, tìm nguyên nhân | Kế toán → luật phân loại, gán mã; AI L1 tự chạy khi hồ sơ mở, giải thích; cảnh báo AL-00 đến AL-04 (F-28) | Tức thời khi chạy | Coi đang về là mất (ND-02); bỏ lỡ hạn (ND-01, ND-05) |
| 6. Xử lý | Kế toán → AI L1 tự chạy soạn nháp khi hồ sơ mở, người có Q2 sửa nếu cần, người có Q3 duyệt theo ma trận và bảng hành động (một người duyệt có tên hoặc hai người duyệt), người duyệt cấp cuối bấm Gửi | Bỏ bước bắt buộc lưu nháp; số cấp do ma trận quyết định | Tự duyệt, hoàn nhầm, đòi nhầm (ND-09, ND-10) |
| 7. Theo dõi và đóng | Kế toán → hệ thống tính "còn thiếu"; người có Q4 đóng khi đủ chứng từ | Theo dõi liên tục đến khi tiền về | Đóng sớm khi mới gửi khiếu nại (ND-12) |
| 8. Báo cáo, thuế (lộ trình) | Kế toán → báo cáo đối soát theo kỳ làm đầu vào | Ngoài MVP | Sổ lệch tiền (ND-11) |

Thời gian từng bước chưa có số đo; giờ tiết kiệm đo ở thí điểm (KPI-13).

## 6. Phạm vi MVP và phần loại trừ

Phạm vi trình bày theo sáu module nghiệp vụ M1–M6 và module nền N. Mỗi module trả lời một câu hỏi nghiệp vụ. AI không là module riêng: tính năng AI nằm trong module sử dụng nó và chạy qua bộ quy tắc chung F-07 (module N).

### 6.1 Tầng phạm vi

| Tầng | Câu hỏi nghiệp vụ | Cam kết Vòng 2 |
|---|---|---|
| P0 | Tiền của cửa hàng có về đủ và đúng không? | Bắt buộc, không cắt giảm |
| P1 | Dòng tiền đang ổn định hay có vấn đề; cửa hàng có tự chỉnh cấu hình được không? | Bản MVP bổ sung; mô phỏng ở chỗ cần dữ liệu ngoài |
| P2 | Cải thiện dòng tiền bằng cách nào? | Không phát triển; chỉ trình bày trong BRD và slide tầm nhìn (BR-32) |
| Future | Kết nối và mở rộng thế nào? | Không phát triển; lộ trình dài hạn |

### 6.2 Phạm vi theo module

| Module | Câu hỏi nghiệp vụ | P0 | P1 | P2 | Future |
|---|---|---|---|---|---|
| M1 Dữ liệu | Dữ liệu nạp vào có hợp lệ không? | F-01 | – | – | F-19 |
| M2 Đối soát | Tiền có về đủ và đúng không; đơn nào là ngoại lệ? | F-02a, F-02b, F-28 | F-12 | F-25 | – |
| M3 Hồ sơ xử lý | Ngoại lệ đang được xử lý đến đâu; ai phụ trách? | F-04 (vòng đời), F-05 | F-04 (tự tính lại "còn thiếu" khi nạp sao kê mới) | F-17 | – |
| M4 Phê duyệt | Cần bao nhiêu cấp duyệt; vai trò nào duyệt? | F-08 | – (màn hình sửa ma trận thuộc F-27) | – | – |
| M5 Tổng quan và báo cáo | Tình hình tiền của cửa hàng ra sao? | F-03, F-21 | F-13, F-23 | F-15 | – |
| M6 Kênh thu và VPBank | Nên thu tiền qua kênh nào? | F-24, F-06 | F-14, F-22 | F-16, F-18 | – |
| N Nền tảng và kiểm soát | Ai được làm gì; dữ liệu có được bảo vệ không? | F-07, F-09, F-10, F-11, F-26 (bộ mẫu), F-27 (bộ mẫu) | F-26, F-27 (màn hình quản trị SC-12, SC-13) | F-29 | – |
| Ngoài module | Mở rộng khách hàng | – | – | – | F-20 |

Bốn năng lực của đề bài mục 6.2 ánh xạ vào module: Phân tích → M5 (F-03, F-21); Dự báo → M2 (F-02a; P1 thêm F-23 ở M5); Đánh giá → M2 (F-02b); Đề xuất từng ngoại lệ → M3, M4 (F-04, F-05, F-08); Đề xuất từng cửa hàng và phương án VPBank (đề bài mục 6.3) → M6 (F-24, F-06); bảo vệ người dùng (đề bài mục 6.4) → M4, N (F-07, F-08, F-09, F-10, F-11, F-26).

### 6.3 Mức làm của từng tính năng

| Mã | Tính năng | Module | Tầng | MoSCoW | Mức làm trong Vòng 2 |
|---|---|---|---|---|---|
| F-01 | Nạp và kiểm tra dữ liệu | M1 | P0 | Must | Một định dạng CSV mẫu; xử lý dòng lỗi, thiếu, trùng; nạp lại không cộng đúp |
| F-02a | Số tiền ròng và ngày tiền về dự kiến từng đơn (Dự báo) | M2 | P0 | Must | Đủ 2.400 đơn, 40 cửa hàng |
| F-02b | So khớp, phân loại, gán 22 mã nguyên nhân, xếp ưu tiên (Đánh giá) | M2 | P0 | Must | Đủ 2.400 đơn; gán đủ 22 mã của Ban tổ chức: 21 mã ngoại lệ mở hồ sơ, CASH_DRAWER_SHORT chỉ hiển thị chênh két và không mở hồ sơ trong MVP; sáu mã trọng tâm DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED, COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING có luồng hành động đầy đủ kèm nháp gửi bên thứ ba, các mã còn lại dùng hành động mặc định theo mục 10.4; IN_TRANSIT không bị coi là mất |
| F-12 | Chạy theo ngày đánh giá, chế độ mô phỏng (điểm nhấn B) | M2 | P1 | Should | Hai mốc: T2 02/12/2026 (chế độ chuẩn) và T3 04/12/2026 (mô phỏng); không ghi đè chế độ chuẩn; nạp sao kê bổ sung là phần cắt đầu tiên |
| F-25 | Tín hiệu gian lận | M2 | P2 | Won't | Tầm nhìn |
| F-28 | Chạy tự động hằng ngày và cảnh báo | M2 | P0 | Must | Nút [Chạy hằng ngày] và đồng hồ mô phỏng; 5 quy tắc cảnh báo AL-00 đến AL-04; chuông trong ứng dụng; bản tin hằng ngày; không cảnh báo khoản IN_TRANSIT còn trong hạn |
| F-04 | Chi tiết đơn và vòng đời hồ sơ đến khi đóng (điểm nhấn C) | M3 | P0; P1 | Must | P0: bảy trạng thái, "Hãng đã phản hồi", "Còn thiếu", vai trò phụ trách (C5), chứng từ khi đóng (C4). P1: tự tính lại "còn thiếu" khi nạp sao kê mới |
| F-05 | AI giải thích và soạn nháp (L1) | M3 | P0 | Must | AI tự chạy khi mở hồ sơ và khi dữ liệu nguồn đổi; nút "Tạo lại giải thích" chỉ để sinh lại; AI không phản hồi thì màn hình vẫn hiện số liệu của luật |
| F-17 | Đo hiệu quả thu hồi | M3 | P2 | Won't | Tầm nhìn |
| F-08 | Duyệt theo ma trận phê duyệt hai tầng | M4 | P0 | Must | Đọc ma trận từ C3 (bộ mẫu); 5 luật cứng; người duyệt cấp cuối gửi |
| F-03 | Tổng quan cửa hàng: 6 chỉ số đề bài, bản đồ tiền theo bên giữ (điểm nhấn A), danh sách việc | M5 | P0 | Must | Đủ 6 chỉ số theo cửa hàng và theo kênh; tách tiền không phải bán hàng |
| F-21 | Báo cáo đối soát theo kỳ (AI tóm tắt L2) | M5 | P0 | Must | Dùng lại kết quả đối soát; số trùng màn tổng quan cùng kỳ |
| F-13 | Sức khỏe dòng tiền CS1–CS5 (điểm nhấn D) | M5 | P1 | Should | MVP; không phải điểm tín dụng; CS3a giữ ngưỡng 0% |
| F-23 | Lịch tiền về theo ngày, tuần | M5 | P1 | Should | Chỉ dùng luật; dùng lại kết quả F-02a |
| F-15 | Dự báo nhiều kỳ | M5 | P2 | Won't | Tầm nhìn |
| F-24 | Khuyến nghị kênh theo cửa hàng | M6 | P0 | Must | Bắt buộc cho MCH-018 và MCH-011 |
| F-06 | Phương án VPBank (đề bài mục 6.3) | M6 | P0 | Must | Hiện khi điều kiện áp dụng; COD và sàn theo BR-24 v1.1 |
| F-14 | Bản tóm tắt gửi VPBank (điểm nhấn D) | M6 | P1 | Should | Xem trước và gửi mô phỏng; chỉ khi đồng ý đang bật |
| F-22 | Góc nhìn RM | M6 | P1 | Should | Vai trò RM chỉ xem trong F-26; chế độ chỉ xem `RmView` trong code dùng lại SC-1, SC-5, SC-10, không phải màn hình riêng (BR-26) |
| F-16 | Tối ưu kênh nâng cao | M6 | P2 | Won't | Tầm nhìn |
| F-18 | Kết nối nhu cầu tài chính (vay vốn, thấu chi, kết nối tư vấn) | M6 | P2 | Won't | Chỉ trình bày trong slide; không chấm điểm tín dụng, không đề xuất số tiền vay |
| F-07 | Bộ quy tắc AI chung | N | P0 | Must | Che dữ liệu trước khi gửi AI; AI không có quyền ghi; luật kiểm lại đầu ra; AI lỗi vẫn hiện số liệu |
| F-09 | Nhật ký kiểm toán | N | P0 | Must | Chỉ ghi thêm; gồm thay đổi cấu hình và lần bị chặn quyền |
| F-10 | Ghi nhận và thu hồi đồng ý | N | P0 | Must | Mặc định tắt, thu hồi được; hai mục đích MĐ1 "Chia sẻ bản tóm tắt với VPBank" và MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác"; MVP chỉ ghi nhận MĐ2 trong luồng (SC-6 và hộp thoại khi lần đầu tạo bản tóm tắt), không có tính năng tín dụng |
| F-11 | Che dữ liệu người mua, tách dữ liệu theo cửa hàng | N | P0 | Must | Bắt buộc |
| F-26 | Phân quyền theo vai trò (RBAC) | N | P0; P1 | Must | P0: chạy bằng bộ mẫu Q1–Q5, ba vai trò mẫu, hai vai trò phía ngân hàng. P1: màn hình SC-12 |
| F-27 | Bảng cấu hình | N | P0; P1 | Must | P0: đọc C1–C6 từ bộ mẫu. P1: màn hình SC-13 |
| F-29 | Máy chủ MCP chỉ đọc để theo dõi hằng ngày | N | P2 | Won't | Lộ trình; chỉ đặc tả, không thuộc MVP |
| F-19 | Kết nối API 24/7, ERP, kế toán | M1 | Future | Won't | Lộ trình |
| F-20 | Mở rộng hộ kinh doanh dưới ngưỡng 100 triệu đồng/tháng, F&B | – | Future | Won't | Lộ trình |

Ghi chú: mã F-02 của v1.0 tách thành F-02a và F-02b từ v1.1. Bảng điều khiển RM và kết nối nhu cầu tư vấn của v1.0 (F-22) chuyển thành vai trò chỉ xem (F-22) và tầm nhìn (F-18).

### 6.4 Trong MVP và ngoài MVP

| Hạng mục | Trong MVP | Ngoài MVP / Lộ trình | Lý do |
|---|---|---|---|
| Tính tiền và ngày tiền về | Đủ 2.400 đơn, 40 cửa hàng | – | Đề bài mục 6.2 |
| Điều tra sâu | Kênh và loại chênh lệch trọng tâm (mục 3.3) | Các kênh còn lại ở mức cơ bản | Phân khúc |
| Tiền mặt | Hiện chênh két theo ngày, nhãn "chưa đối soát" | Đối soát sâu | Đề bài cho phép bỏ; không có bên thứ ba trả tiền về để đối chiếu; chống rửa tiền cần quy trình riêng (B5) |
| Phân quyền và cấu hình | P0 chạy bằng bộ mẫu C1–C6; P1 có màn hình quản trị SC-12, SC-13 | – | C1 |
| Kết nối cổng, sàn, hãng vận chuyển | Giả lập; demo Vòng 2 chạy qua CSV trên dữ liệu đề bài; kiến trúc bộ kết nối sẵn sàng cắm API, chưa kết nối API thật | Gọi API thật (F-19) | Đề bài mục 6.1 |
| Cập nhật dữ liệu theo thời gian | Mức 1: mô phỏng theo ngày đánh giá, hai mốc T2 02/12/2026 và T3 04/12/2026 (P1); mức 2: nạp sao kê bổ sung (P1, cắt đầu tiên khi trễ) | Mức 3: API tự động | Cần từng bên xác nhận (GA-11, GA-15); B3 |
| Chạy hằng ngày và cảnh báo (F-28) | Nút [Chạy hằng ngày], đồng hồ mô phỏng, bộ kết nối mô phỏng, 5 quy tắc AL-00 đến AL-04, chuông trong ứng dụng, bản tin hằng ngày | Lịch chạy thật, gửi email hoặc Zalo, F-29 máy chủ MCP chỉ đọc | Góp ý mentor 17/12/2026; đề bài mục 6.1 cho phép mô phỏng tích hợp |
| Nhúng vào kênh số VPBank (NEOBiz) | Ứng dụng web độc lập; luật tách khỏi giao diện | Lộ trình | Cần VPBank đồng ý (GA-08) |
| Cho vay theo doanh thu đã xác minh | Chỉ bước ghi nhận đồng ý | Lộ trình (F-18) | Cần thẩm định riêng của ngân hàng (B4) |
| VietQR động, tài khoản ảo theo từng đơn | – | Lộ trình | Ghi chú nghiệp vụ của đề bài |
| Hỏi AI theo ngữ cảnh ở danh sách và chi tiết đơn | Có điều kiện: chỉ làm khi P0 xong trước Code Freeze 22/12/2026; câu hỏi chọn sẵn, không ô gõ tự do, gọi lại luồng L1 hoặc API đọc sẵn có, qua luật kiểm lại số; nút chỉ gọi luồng L1 hoặc API đọc nên BR-18 không đổi | Trợ lý hội thoại có ngữ cảnh chỉ dùng công cụ đọc dữ liệu | Góp ý mentor 19/12/2026; R-N-07, R-N-08 |
| Agent điều tra ca mơ hồ nhiều luồng; Local LLM nội bộ | – | Định hướng kỹ thuật dài hạn, chưa làm: agent chỉ đọc, người duyệt vẫn quyết định; mô hình chạy trong hạ tầng VPBank hoặc đám mây trong nước, không dùng dữ liệu cửa hàng để huấn luyện, người duyệt quyết định cuối | Góp ý mentor 19/12/2026; cần VPBank xác nhận hạ tầng; căn cứ tham khảo S-36, S-37; không có quy định bắt buộc chạy tại chỗ |

### 6.5 Thứ tự cắt giảm khi trễ tiến độ

Áp dụng khi phần P1 có nguy cơ không hoàn thành trước hạn nộp. Cắt theo thứ tự dưới đây; dừng cắt khi tiến độ đủ. P0 không cắt; F-28 thuộc P0 nên không cắt; F-29 thuộc P2, không phát triển trong Vòng 2.

| Thứ tự | Phần cắt | Phần giữ lại | Ảnh hưởng |
|---|---|---|---|
| 1 | F-12: nạp sao kê bổ sung | F-12 với hai mốc T2, T3 | BR-10 còn chọn mốc ngày; không còn mức cập nhật 2 |
| 2 | F-23 Lịch tiền về | Ngày tiền về dự kiến từng đơn (F-02a, P0) | UC-03 chỉ còn phần P0; BR-09 không làm |
| 3 | Màn hình quản trị F-26, F-27 (SC-12, SC-13) | Bộ mẫu cấu hình C1–C6 (P0) | BR-34, UC-17, UC-18 không làm; cấu hình sửa bằng dữ liệu cấu hình |
| 4 | F-14 Bản tóm tắt gửi VPBank; F-22 Góc nhìn RM | Ghi nhận đồng ý MĐ1, MĐ2 tại SC-6 (F-10, P0); SC-6 vẫn là điểm ghi nhận đồng ý trong luồng mà đề bài yêu cầu | BR-13, BR-26 không làm; hộp thoại đồng ý khi tạo bản tóm tắt không còn, điểm đồng ý trong luồng giữ ở SC-6 |
| 5 | F-13 Sức khỏe dòng tiền | 6 chỉ số tổng quan (F-03, P0) | BR-12 không làm |

## 7. Yêu cầu nghiệp vụ và độ ưu tiên

Độ ưu tiên theo MoSCoW: Must bắt buộc, Should nên có, Could có thể có, Won't không làm trong Vòng 2. Tầng P0, P1, P2 cho biết thời điểm phát triển. Cột Module chỉ module sở hữu yêu cầu (mục 6.2). Bảng sắp theo mã. Yêu cầu sửa ở v1.1: BR-03, BR-06, BR-10, BR-15, BR-16, BR-18, BR-19, BR-21, BR-24, BR-26, BR-27, BR-29, BR-31, BR-32; yêu cầu mới: BR-33, BR-34; bổ sung BR-35 ngày 19/12/2026. Các yêu cầu còn lại giữ nội dung v1.0, chỉ chuẩn hóa thuật ngữ.

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-01 | M5 | Hiển thị chỉ số theo cửa hàng và theo kênh: tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa giải quyết, tiền đang rủi ro, tuổi nợ; tách tiền bán với khoản phi bán hàng; có danh sách việc, lọc theo trạng thái, kênh, bên giữ tiền | Must | P0 | Đề bài mục 6.2 (Phân tích); ND-01 đến ND-12 | Chỉ số của MCH-018, MCH-011 đủ nhóm; tổng khớp đối soát (KPI-08) |
| BR-02 | M5 | Bản đồ tiền: tổng tiền theo bên giữ (hãng vận chuyển, sàn, cổng, ngân hàng) kèm hạn và số tiền, tách trong hạn với quá hạn; tiền của khách đang giữ hiển thị riêng | Must | P0 | Điểm nhấn A; ND-01, ND-02, ND-03 | Tổng các bên giữ bằng tổng đang về cộng quá hạn; ORD-02186 ở nhóm trong hạn |
| BR-03 | M2 | Nối khóa nhiều nguồn theo quy tắc đối soát của Ban tổ chức (mục 9.2): `settlements.bank_reference` = `bank_statement.end_to_end_id`; `settlement_lines.provider_txn_id` = `payments.provider_txn_id`; `settlement_lines.channel_order_ref` = `sales_orders.channel_order_ref` (bỏ khoảng trắng đầu, cuối); khi `payments.order_id` và `payments.provider_order_ref` trỏ hai đơn khác nhau thì mã phía cổng (`provider_order_ref`) là nguồn đúng | Must | P0 | Phụ lục C của đề bài; quy tắc đối soát của Ban tổ chức; ND-03, ND-06 | ORD-00373 nối đúng hai giao dịch cổng với một đơn; đơn có `order_id` lệch `provider_order_ref` được gán theo mã phía cổng (ORDER_MAPPING_ERROR) |
| BR-04 | M2 | Tách tiền phi doanh thu (lãi, phí tài khoản, góp vốn, điều chỉnh không gắn đơn, tiền chủ tự nạp theo tài khoản đối ứng đã khai, P-18) khỏi doanh thu. Chuyển khoản chưa rõ nguồn được ghi nhận và phân loại, không loại bỏ; tự ghép theo số tiền và cửa sổ P-17, từ hai ứng viên trở lên thì chuyển người xử lý; cờ tuân thủ chỉ ghi nhật ký nội bộ, cửa hàng không thấy | Must | P0 | Ghi chú nghiệp vụ của đề bài; ND-08, ND-11 | Khoản phi doanh thu không vào tổng thực thu; hai ứng viên cùng số tiền không bị tự ghép |
| BR-05 | M3 | Chi tiết đơn có dòng dữ liệu gốc, công thức, bằng chứng, nguyên nhân; mọi con số bấm xem được dòng gốc | Must | P0 | ND-03, ND-06 | Kiểm trên 4 tình huống demo |
| BR-06 | M5 | Báo cáo đối soát theo kỳ: tổng quan, vấn đề còn tồn, việc đã xử lý; AI viết tóm tắt 3 ý | Must | P0 | Nhu cầu báo cáo định kỳ; D-19 | Tổng báo cáo trùng màn tổng quan cùng kỳ (KPI-08) |
| BR-07 | M2 | Tính số thực nhận theo hợp đồng cho mọi đơn (phí, hoa hồng, khấu trừ theo tỷ lệ và mức cố định, theo ngày hiệu lực), làm tròn đến đồng | Must | P0 | Đề bài mục 6.2, Phụ lục A; ND-03, ND-04 | Khớp 50/50 đơn practice_set (KPI-01); chạy trọn 2.400 đơn |
| BR-08 | M2 | Tính ngày tiền về dự kiến từng đơn theo ngày làm việc (P-02), giờ chốt và SLA nhà cung cấp (P-04), ân hạn 1 ngày làm việc (P-03); xác định quá hạn theo ngày đánh giá | Must | P0 | Phụ lục A của đề bài; ND-01, ND-02 | Khớp ngày dự kiến của 4 tình huống và practice_set |
| BR-09 | M5 | Lịch tiền về dự kiến theo ngày hoặc tuần bằng cùng công thức; đơn quá hạn tách riêng; đơn đã có dòng tiền không còn là "dự kiến"; AI không tham gia | Should | P1 | Mở rộng chức năng Dự báo; ND-02 | ORD-02186 nằm trong lịch, không bị coi là mất |
| BR-10 | M2 | Theo dõi theo thời gian: "ngày đánh giá" là tham số; chọn mốc ngày hoặc nạp sao kê bổ sung thì trạng thái cập nhật và có cảnh báo; chế độ ghi "Mô phỏng", không ghi đè kết quả chuẩn; chạy lại không tạo cảnh báo trùng; dòng đến trễ hoặc sửa giữ phiên bản. Phạm vi MVP gồm mốc T2 (02/12/2026, chế độ chuẩn) và T3 (04/12/2026, chế độ mô phỏng); nạp sao kê bổ sung là phần cắt đầu tiên khi trễ tiến độ (mục 6.5) | Should | P1 | Điểm nhấn B; ND-02; B3 | ORD-02186 là "Chờ" ở 02/12/2026 và "Quá hạn" khi ngày đánh giá sau 03/12/2026; chế độ chuẩn vẫn IN_TRANSIT (KPI-10) |
| BR-11 | M2 | Phân loại chênh lệch (chậm, mất, thừa, lỗi ghi sổ, còn trong hạn), gán loss_stage và mã nguyên nhân theo bộ 22 mã của Ban tổ chức, chỉ dựa vào loại dòng, mốc thời gian, số tiền, mã giao dịch; không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng; định lượng tiền đang rủi ro (không gồm IN_TRANSIT) | Must | P0 | Đề bài mục 6.2 (Đánh giá); ND-01, ND-09, ND-10 | Đổi mô tả hoặc thứ tự dòng thì kết quả không đổi; 4/4 tình huống đúng mã (KPI-07) |
| BR-12 | M5 | Sức khỏe dòng tiền: năm nhóm CS1 đến CS5 (quy mô tiền thực nhận đã xác minh; tỷ lệ thực thu so với kỳ vọng; đơn thu thừa và sai lệch khác; phụ thuộc kênh và COD; tiền đang về trong hạn); xếp hạng Ổn định / Cần theo dõi / Cần xử lý theo ngưỡng P-10, luôn kèm lý do; thiếu dữ liệu ghi "Chưa đủ dữ liệu"; AI chỉ tóm tắt ba ý từ chỉ số đã tính | Should | P1 | Điểm nhấn D; ND-11 | Chạy 40 cửa hàng; khớp ví dụ kiểm (KPI-11); đổi ngưỡng thì xếp hạng đổi |
| BR-13 | M6 | Bản tóm tắt gửi VPBank: xem trước, chỉ gửi khi cửa hàng bật đồng ý đúng mục đích, gửi mô phỏng, ghi nhật ký; có mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng kèm lý do, tóm tắt AI; không có dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng hay đề xuất số tiền vay | Should | P1 | Điểm nhấn D | Đồng ý tắt thì bị chặn; kiểm nội dung theo danh sách có và không có |
| BR-14 | M2 | Xếp ưu tiên theo QT-01 đến QT-05, rồi hạn chót gần nhất (hạn khiếu nại, hạn phản hồi tranh chấp thẻ do người xử lý nhập, P-09), tuổi nợ, số tiền; tiền thu thừa của khách luôn đứng đầu; đếm ngược hạn | Must | P0 | Đề bài phần ưu tiên tiền của khách; ND-05, ND-09, ND-10 | ORD-00373 đứng đầu danh sách MCH-011; hồ sơ có hạn xếp đúng thứ tự (KPI-09) |
| BR-15 | M3 | Với mỗi ngoại lệ, đưa hành động, vai trò phụ trách, người phụ trách có tên, đường duyệt và bằng chứng theo bảng quyết định 22 mã (mục 10.4). Vai trò phụ trách lấy từ bảng cấu hình C5 (khởi tạo từ `default_owner` của bộ mã Ban tổ chức); khi mở hồ sơ, gán ngay một tài khoản phụ trách có tên theo C5 (mã nguyên nhân, kênh → vai trò → tài khoản mặc định của cửa hàng); vai trò chưa có tài khoản thì gán chủ cửa hàng; nhóm việc giữ làm nhãn | Must | P0 | Đề bài mục 6.2, 6.4; Góp ý mentor 17/12/2026; A4 | 4 tình huống có đủ hành động, vai trò phụ trách, người phụ trách có tên, đường duyệt, bằng chứng; đổi vai trò phụ trách trong C5 thì hồ sơ mở sau đó gán theo vai trò mới |
| BR-16 | M3 | Vòng đời hồ sơ theo mục 10.8: bảy trạng thái Phát hiện, Chờ duyệt, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng. Hồ sơ có trường "Hướng xử lý" gán theo mã nguyên nhân: thu về, hoàn trả hoặc chỉnh sổ. Số theo dõi tương ứng: "Còn thiếu" (số cần thu − số đã về theo sao kê) với hướng thu về; "Còn phải hoàn" (số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn) với hướng hoàn trả; "Còn chênh sổ" (chênh lệch giữa sổ và số theo luật) với hướng chỉnh sổ. Ý nghĩa "Đã gửi": đã gửi yêu cầu cho bên giữ tiền (thu về); đã gửi lệnh hoàn cho cổng thanh toán (hoàn trả); đã chuyển bút toán đề xuất cho người ghi sổ (chỉnh sổ; hệ thống và AI không ghi sổ). Hồ sơ có trường "Hãng đã phản hồi" (ngày, nội dung; người có Q2 ghi nhận; không đổi trạng thái). Chuyển "Chờ xác nhận đóng" chỉ khi số theo dõi = 0, hoặc có quyết định xử lý phần còn lại (ví dụ xóa nợ) đã duyệt theo ma trận ở dòng thay đổi sổ sách. Chuyển "Đã đóng" khi người có Q4 xác nhận và đủ chứng từ theo bảng C4 (thu về: dòng sao kê khớp; hoàn trả: chứng từ hoàn tiền + quyết định đã duyệt; chỉnh sổ: bút toán đã ghi khớp + quyết định đã duyệt; xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền). Tiền về một phần giữ "Đang theo dõi". Không có đường tự đóng; khoản còn thiếu không rời danh sách việc trước khi "Đã đóng". P1: nạp sao kê mới thì số theo dõi được tính lại tự động | Must | P0, P1 | Điểm nhấn C; ND-12; GY-2, GY-3; D-15 | ORD-00047 (kịch bản 300.000đ về): còn thiếu 118.460đ, "Đang theo dõi"; ghi nhận "Hãng đã phản hồi" không đổi trạng thái; đóng thiếu chứng từ C4 bị chặn; không có đường tự đóng; ORD-00373: còn phải hoàn 931.000đ về 0 khi có chứng từ hoàn (KPI-15) |
| BR-17 | M3 | AI giải thích nguyên nhân bằng tiếng Việt dễ hiểu và soạn nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng từ dữ kiện đã tính; AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn thay đổi, đầu ra gồm kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, mức ưu tiên và nháp; nút "Tạo lại giải thích" chỉ để sinh lại, không đổi mã nguyên nhân, không đổi số liệu luật; ca mơ hồ thì đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy; nháp không có tên, số điện thoại người mua; nháp chỉ được lưu, không được gửi; AI là bên soạn, không phải người duyệt | Must | P0 | Đề bài mục 6.2, 6.4; Góp ý mentor 17/12/2026; ND-01, ND-09 | Nháp ORD-00047 đủ trường bằng chứng; quét nháp không thấy dữ liệu cá nhân; hồ sơ mở thì L1 chạy không cần bấm |
| BR-18 | N | Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; lệch thì chặn nháp của AI, thay bằng nháp theo mẫu của luật (`fallback_used`) và hiện giá trị của luật; AI không được sửa số; AI lỗi thì màn hình vẫn hiện số liệu. AI chỉ có ba luồng cố định (mục 9.5): L1 giải thích và soạn nháp theo đơn; L2 tóm tắt (báo cáo theo kỳ, sức khỏe dòng tiền, bản tóm tắt gửi VPBank, bản tin hằng ngày); L3 tư vấn phương án VPBank bằng RAG có trích nguồn. Không có chatbot tự do; không đưa cả bảng giao dịch vào AI | Must | P0 | Nguyên tắc luật tính, AI giải thích; đề bài mục 6.4 | Đổi số trong đầu ra AI thì bị chặn; tắt AI thì số liệu vẫn hiện (KPI-06) |
| BR-19 | M2, M3 | Không bao giờ coi khoản IN_TRANSIT là mất: hiện "Chưa tới hạn, không đòi", khóa nút khiếu nại, không tính vào tiền đang rủi ro, hiện ngày kiểm lại. Quyết định "chờ" do một tài khoản có Q3 xác nhận (xác nhận, không phải duyệt; không cần cấp thứ hai), nhật ký ghi tên và thời điểm | Must | P0 | Phần C của đề bài (lỗi bị trừ nặng); ND-02; C3 | 0 đề xuất đòi tiền cho đơn còn trong hạn (KPI-02); ORD-02186 bị khóa nút khiếu nại; tài khoản thiếu Q3 xác nhận "chờ" nhận lỗi 403 |
| BR-20 | N | AI chỉ đề xuất; Backend không cấp cho AI quyền gọi API ghi (hoàn tiền, sửa sổ, gửi khiếu nại) | Must | P0 | Đề bài mục 6.4 | Tài khoản dịch vụ của AI bị từ chối mọi API ghi |
| BR-21 | M4 | Duyệt theo ma trận phê duyệt hai tầng (mục 10.5). Mức sàn do ngân hàng đặt theo bảng hành động: hành động không thay đổi sổ sách (yêu cầu bên giữ tiền nộp hoặc trả tiền; khiếu nại COD, sàn, ví hướng Thu về; hồ sơ bằng chứng phản hồi chargeback) cần 1 cấp nếu ≤ 1.000.000đ và 2 cấp nếu > 1.000.000đ; mọi thay đổi sổ sách (hoàn tiền cho khách, chỉnh sổ, bút toán đề xuất, xóa nợ, ghép khoản báo có chưa gắn đơn) cần 2 cấp ở mọi mức tiền; CHARGEBACK luôn 2 cấp. Ngưỡng 1.000.000đ áp trên tổng số tiền các hành động của cùng hồ sơ và trên tổng các hành động gửi cùng một bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá (chống chia nhỏ; phần tổng theo bên giữ tiền trong ngày thuộc P1, MVP tính tổng cùng hồ sơ). Mức của cửa hàng chỉ được chặt hơn mức sàn (hạ ngưỡng, thêm cấp, thu hẹp vai trò được duyệt). Mỗi cấp chỉ định vai trò được duyệt. Hồ sơ 1 cấp do một người có Q3 theo C3 duyệt (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng), một người duyệt có tên; hồ sơ 2 cấp do hai tài khoản khác nhau duyệt. Bỏ bước bắt buộc người có Q2 xem, sửa, lưu nháp: AI L1 soạn nháp, nháp khớp kiểm lại của luật thì vào thẳng "Chờ duyệt cấp 1"; sửa nháp của người có Q2 là tùy chọn. Người duyệt cấp cuối thực hiện Gửi là thao tác riêng; hệ thống chỉ chuẩn bị gói gửi, không tự gửi. Nút Duyệt vô hiệu khi kiểm lại của luật chưa khớp hoặc thiếu bằng chứng bắt buộc. Áp dụng 5 luật cứng không cấu hình: (1) AI không duyệt, không gửi, là bên soạn, không được tính là một cấp; danh tính người duyệt lấy từ phiên đăng nhập; (2) các cấp của cùng một hồ sơ do các tài khoản khác nhau thực hiện; (3) khi hồ sơ cần từ hai cấp, tài khoản đã lập hoặc sửa nháp không duyệt cấp cuối; (4) mọi thao tác ghi nhật ký, chỉ ghi thêm; (5) không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N" và hiển thị trạng thái đó | Must | P0 | Đề bài mục 6.4; Góp ý mentor 17/12/2026; ND-09; GY-1; A1 | 100% hành động có một người duyệt có tên (KPI-03); ORD-00373, ORD-01646 cần hai tài khoản khác nhau; một tài khoản duyệt hai cấp bị chặn (KPI-04); tài khoản đã sửa nháp duyệt cấp cuối bị chặn; lưu mức cửa hàng có ngưỡng cao hơn hoặc số cấp thấp hơn mức sàn bị từ chối (KPI-19); tổng hành động cùng bên giữ tiền trong ngày vượt ngưỡng thì áp 2 cấp; nút Duyệt bị khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng; hệ thống không tự gửi |
| BR-22 | N | Nhật ký kiểm toán chỉ ghi thêm; mỗi phát hiện, hành động và quyết định chờ gắn dòng gốc, người thực hiện, thời điểm, phiên bản luật | Must | P0 | Đề bài mục 6.4 | Không có API sửa, xóa; truy ngược một hành động về dòng gốc |
| BR-23 | M6 | Khuyến nghị kênh thu tiền theo cửa hàng (giữ, đổi nhà cung cấp, thêm, bỏ kênh) bằng chấm bảy tiêu chí có trọng số (mục 11.1); chỉ so trên tiêu chí có bằng chứng ở cả hai phía, tiêu chí thiếu bằng chứng được đánh dấu, không tự điền | Must | P0 | Đề bài mục 6.2 (Đề xuất); ND-04, ND-07 | MCH-018, MCH-011 có điểm theo tiêu chí và kết luận một trong bốn loại; đổi trọng số thì điểm đổi |
| BR-24 | M6 | Phương án VPBank có điều kiện: khi khuyến nghị kênh nêu dịch vụ không phải của VPBank, hoặc giữ cấu hình không phải VPBank, hiện dịch vụ VPBank gần nhất (EcomPay, MerchantQR, POS/SmartPOS, SoftPOS), so với lựa chọn hàng đầu và nêu điều gì làm nó tốt hơn; không áp dụng cho hành động cấp đơn. Với COD: gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD. Với sàn: khi khuyến nghị giữ kênh sàn, vẫn hiện dịch vụ VPBank gần nhất là EcomPay (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn và nêu điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; ghi rõ giới hạn EcomPay không thay vai trò kéo khách của sàn. Phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận" | Must | P0 | Đề bài mục 6.3; ND-07; A5; D-21 | SC-5 của MCH-018, MCH-011 hiện đúng theo điều kiện; dòng COD có gợi ý thu trước; dòng sàn hiện EcomPay kèm điều kiện tốt hơn và giới hạn |
| BR-25 | M6 | Biểu phí VPBank (P-11, hiệu lực 01/08/2026, chưa VAT) do Backend giữ và tính phí; RAG chỉ trích tài liệu còn hiệu lực kèm nguồn, không có nguồn thì "chưa có thông tin"; chưa công bố thì "Cần VPBank xác nhận"; không dùng phí trong dữ liệu giả gán cho VPBank; chỉ nói "tiết kiệm phí" khi đủ biểu phí để so | Must | P0 | Đề bài mục 6.3; S-20 | Phí hiển thị khớp biểu phí công bố; câu hỏi ngoài tài liệu trả lời "chưa có thông tin" |
| BR-26 | M6, N | Vai trò phía ngân hàng RM: chỉ xem; chỉ cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; thu hồi đồng ý thì cửa hàng rời phạm vi ngay; dùng SC-1, SC-5, SC-10 ở chế độ chỉ xem, chọn cửa hàng tại SC-0, không có màn hình riêng; không thấy dữ liệu người mua, giao dịch chi tiết; xem tóm tắt AI và gợi ý sản phẩm VPBank có nguồn, không bịa phí | Should | P1 | Đề bài mục 3 (người dùng RM); A6 | Cửa hàng chưa đồng ý hoặc chưa phân công không xuất hiện trong danh sách chọn của RM; RM gọi API ghi nhận lỗi 403 (KPI-12) |
| BR-27 | M6 | Kết nối nhu cầu tư vấn: chuyển sang tầm nhìn, thuộc F-18; không chấm điểm tín dụng, không đề xuất số tiền vay | Won't | P2 | Quyết định 16/12 (A6, B4) | Không phát triển trong Vòng 2 |
| BR-28 | M1 | Nạp file CSV theo mẫu; báo dòng lỗi, thiếu, trùng, sai định dạng; một dòng lỗi không dừng cả lần nạp; chạy lại hoặc nạp lại cùng dữ liệu không tạo bản ghi, cảnh báo, số tiền trùng | Must | P0 | Đề bài mục 6.1 | File có 3 dòng lỗi cố ý báo đúng 3 dòng; chạy hai lần cho cùng kết quả |
| BR-29 | N | Ghi nhận đồng ý theo hai mục đích: MĐ1 "Chia sẻ bản tóm tắt với VPBank" (gồm bản tóm tắt F-14 và quyền xem chỉ đọc của RM được phân công tại SC-1, SC-5, SC-10, F-22; không gồm dữ liệu người mua); MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác". Mặc định tắt, thu hồi được, Backend chặn mọi chia sẻ khi tắt (`CONSENT_REQUIRED`), mọi thay đổi ghi nhật ký. Trong MVP, MĐ2 chỉ là điểm ghi nhận đồng ý trong luồng (SC-6 và hộp thoại xác nhận khi lần đầu tạo bản tóm tắt); không có tính năng tín dụng (F-18 là P2). Khi thu hồi: chặn lần gửi mới, ẩn cửa hàng khỏi RM, vô hiệu hóa kết quả AI đã lưu cho RM | Must | P0 | Luật 91/2025/QH15; GA-14; D-16 | Tắt đồng ý thì gửi bị chặn; MĐ2 tắt thì việc dùng doanh thu đã xác minh cho mục đích khác bị chặn |
| BR-30 | N | Che dữ liệu cá nhân người mua trong prompt, log, màn hình, video (tên kể cả không dấu, số điện thoại, email; địa chỉ chỉ giữ tỉnh thành; tài khoản cá nhân giữ 4 số cuối; không đưa văn bản tự do vào AI); đăng nhập và phân quyền theo cửa hàng | Must | P0 | Đề bài (bảo vệ dữ liệu người mua); Luật 91/2025/QH15 | Quét prompt, log: 0 trường dữ liệu cá nhân (KPI-05); cửa hàng A truy cập B bị từ chối |
| BR-31 | N | Sáu bảng cấu hình C1–C6 (mục 10.9) thay cho gắn cứng: quyền, vai trò và gán tài khoản, ma trận phê duyệt hai tầng, chứng từ khi đóng, mã nguyên nhân → vai trò phụ trách, tham số (ngưỡng duyệt, ân hạn, SLA, biểu phí, mốc đổi phí, trọng số chấm kênh, ngưỡng xếp hạng). Không gắn cứng theo mã đơn; mọi thay đổi ghi nhật ký kèm phiên bản | Must | P0 | Khả năng đáp ứng thay đổi yêu cầu; ND-04; P-05, P-12; C1 | Đổi giá trị cấu hình thì kết quả đổi mà không sửa mã nguồn; hạ ngưỡng của cửa hàng xuống 500.000đ thì hồ sơ 600.000đ cần 2 cấp |
| BR-32 | – | Phạm vi tầm nhìn: F-15 đến F-20, F-25, F-29 và BR-27 (mục 6) | Won't | P2, Future | Mục 6 | Không phát triển trong Vòng 2 |
| BR-33 | N | Phân quyền theo vai trò: quyền Q1–Q5 → vai trò → tài khoản; cửa hàng tự tạo vai trò từ Q1–Q5; một tài khoản có thể có nhiều vai trò; Backend kiểm quyền ở mọi API ghi; vai trò phía ngân hàng (RM, Tuân thủ) định sẵn, chỉ xem, cửa hàng không sửa | Must | P0 (bộ mẫu) | GY-1; đề bài mục 6.4 | Tài khoản thiếu Q3 gọi API duyệt nhận lỗi 403; tài khoản RM gọi API ghi nhận lỗi 403 (KPI-20) |
| BR-34 | N | Màn hình quản trị: quản lý vai trò và tài khoản (SC-12); sửa C3–C6 trong giới hạn mức sàn (SC-13), mức sàn hiển thị chỉ đọc; kiểm hợp lệ trước khi lưu; ghi nhật ký kèm phiên bản | Should | P1 | Quyết định 16/12 (C1) | Lưu ma trận nới lỏng hơn mức sàn bị từ chối, có thông báo lý do (KPI-19) |
| BR-35 | M2 | Chạy đối soát hằng ngày theo ngày đánh giá (nút [Chạy hằng ngày] cho người có Q2, đồng hồ mô phỏng) và sinh cảnh báo theo 5 quy tắc AL-00 đến AL-04; cảnh báo hiển thị bằng chuông trong ứng dụng và bản tin hằng ngày; không cảnh báo khoản IN_TRANSIT còn trong hạn; dùng từ "quá hạn", không dùng từ "mất"; chạy lại cùng ngày đánh giá, cùng phiên bản dữ liệu không tạo cảnh báo trùng; cảnh báo chỉ là thông báo đọc, không thay quy trình duyệt, gửi, đóng hồ sơ | Must | P0 | Góp ý mentor 17/12/2026; ND-02; F-28 | ORD-02186 tại 02/12/2026 trong hạn, không có cảnh báo AL-02; tại 04/12/2026 (mô phỏng) chuyển quá hạn, sinh AL-02, AI đề xuất yêu cầu GHTK; chạy lại không tạo cảnh báo trùng |

Phân nhóm theo năng lực: Phân tích BR-01 đến BR-06; Dự báo BR-07 đến BR-10; Đánh giá BR-11 đến BR-13, BR-35; Đề xuất BR-14 đến BR-18; Bảo vệ người dùng BR-19 đến BR-22, BR-33; Đề xuất kênh và VPBank BR-23 đến BR-27; Dữ liệu, bảo mật và cấu hình BR-28 đến BR-32, BR-34.

## 8. Use case và User story

### 8.1 Actor

Actor phía cửa hàng được xác định theo quyền, không theo chức danh. Một tài khoản có thể giữ nhiều quyền qua nhiều vai trò; vai trò mẫu ghi trong ngoặc chỉ để tham chiếu bộ mẫu cấu hình (mục 10.5).

| Actor | Loại | Phạm vi trong hệ thống | Use case |
|---|---|---|---|
| Người có Q1 (Xem) | Phía cửa hàng; mọi vai trò mẫu | Xem số liệu, đơn, hồ sơ, báo cáo, cảnh báo của cửa hàng | UC-02, UC-03, UC-04, UC-05, UC-09, UC-10, UC-12, UC-13, UC-14, UC-15, UC-19 |
| Người có Q2 (Sửa nháp) | Phía cửa hàng (mẫu: Kế toán, Chủ cửa hàng) | Nạp dữ liệu; chạy đối soát hằng ngày; sửa nháp do AI soạn, tạo nháp thủ công; ghi nhận "Hãng đã phản hồi" | UC-01, UC-07, UC-09, UC-19 |
| Người có Q3 (Duyệt và gửi) | Phía cửa hàng (mẫu: Quản lý, Chủ cửa hàng) | Duyệt hoặc từ chối một cấp theo vai trò ma trận chỉ định; người duyệt cấp cuối gửi; xác nhận "chờ" với khoản IN_TRANSIT | UC-06, UC-08 |
| Người có Q4 (Đóng hồ sơ) | Phía cửa hàng (mẫu: Quản lý, Chủ cửa hàng) | Xác nhận chuyển "Chờ xác nhận đóng" → "Đã đóng" khi đủ chứng từ | UC-09 |
| Người có Q5 (Quản trị) | Phía cửa hàng (mẫu: Chủ cửa hàng) | Quản lý vai trò, tài khoản, cấu hình trong giới hạn mức sàn; bật, thu hồi đồng ý; gửi bản tóm tắt cho VPBank | UC-11, UC-12, UC-17, UC-18 |
| RM | Phía ngân hàng; định sẵn, chỉ xem (P1) | Cửa hàng được phân công và đang bật đồng ý; SC-1, SC-5, SC-10 chế độ chỉ xem | UC-RM-01, UC-RM-02 |
| Tuân thủ | Phía ngân hàng; định sẵn, chỉ xem | Nhật ký kiểm toán, cờ tín hiệu cần rà soát | UC-15 |
| Hệ thống (bộ luật) | Hệ thống | Tính tiền, ngày, so khớp, phân loại, xếp ưu tiên, tính "còn thiếu", tra ma trận, chấm điểm kênh, kiểm lại đầu ra AI, đánh giá quy tắc cảnh báo | UC-03, UC-04, UC-07, UC-09, UC-10, UC-16, UC-19 |
| AI | Hệ thống; không có quyền ghi | L1 giải thích và soạn nháp theo đơn; L2 tóm tắt; L3 tư vấn phương án VPBank bằng RAG | UC-05, UC-07, UC-10, UC-12, UC-13, UC-19, UC-RM-02 |
| Bên thứ ba (giả lập) | Bên ngoài | Nhận hồ sơ đã duyệt; phản hồi, nộp tiền, hoàn tiền | UC-08, UC-09 |

### 8.2 Danh sách use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-01 | Nạp và kiểm tra dữ liệu | Người có Q2 (mẫu: Kế toán) | Nạp CSV theo mẫu; báo dòng lỗi, thiếu, trùng; nạp lại không cộng đúp | SC-8 | BR-28 | P0 |
| UC-02 | Xem tổng quan, chỉ số và bản đồ tiền | Người có Q1 | 6 chỉ số theo cửa hàng và kênh, tiền theo bên giữ, danh sách việc | SC-1 | BR-01, BR-02 | P0 |
| UC-03 | Xem dự báo tiền về | Người có Q1 | Số tiền ròng và ngày tiền về dự kiến từng đơn (P0); lịch theo ngày, tuần (P1) | SC-3; SC-11 | BR-07, BR-08, BR-09 | P0, P1 |
| UC-04 | Xem việc cần xử lý | Người có Q1 | Lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT | SC-2 | BR-01, BR-14 | P0 |
| UC-05 | Điều tra một đơn | Người có Q1; AI (L1) | Dòng gốc, công thức, bằng chứng, nguyên nhân, vai trò phụ trách; AI giải thích | SC-3 | BR-05, BR-11, BR-17 | P0 |
| UC-06 | Xử lý đơn còn trong hạn | Người có Q3 | Nhãn "Chưa tới hạn, không đòi", khóa khiếu nại; một người có Q3 xác nhận "chờ đến ngày X" | SC-3 | BR-19 | P0 |
| UC-07 | Chuẩn bị đề xuất | Hệ thống, AI (L1); người có Q2 | AI soạn nháp từ kết quả luật; người có Q2 sửa nếu cần; luật kiểm lại số liệu; hệ thống tra ma trận và chuyển "Chờ duyệt" | SC-3 | BR-15, BR-17, BR-18, BR-20 | P0 |
| UC-08 | Duyệt theo ma trận và gửi | Người có Q3 | Duyệt hoặc từ chối từng cấp; người duyệt cấp cuối gửi tới bên thứ ba (giả lập) | SC-4 | BR-21, BR-33 | P0 |
| UC-09 | Theo dõi đến khi đóng | Người có Q1; người có Q2; người có Q4 | Theo dõi "còn thiếu"; ghi nhận "Hãng đã phản hồi"; đóng khi đủ điều kiện và chứng từ C4 | SC-3 | BR-16 | P0, P1 |
| UC-10 | Xem khuyến nghị kênh và phương án VPBank | Người có Q1; AI (L3) | Điểm từng kênh; kết luận giữ, đổi, thêm, bỏ; phương án VPBank khi đủ điều kiện | SC-5 | BR-23, BR-24, BR-25 | P0 |
| UC-11 | Ghi nhận và thu hồi đồng ý | Người có Q5 | Bật hoặc thu hồi đồng ý theo hai mục đích: MĐ1 "Chia sẻ bản tóm tắt với VPBank"; MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác"; MĐ2 chỉ là điểm ghi nhận trong luồng (SC-6, hộp thoại khi lần đầu tạo bản tóm tắt), chưa có tính năng tín dụng | SC-6 | BR-29 | P0 |
| UC-12 | Xem sức khỏe dòng tiền và gửi bản tóm tắt cho VPBank | Người có Q1; người có Q5 (gửi); AI (L2) | CS1–CS5, xếp hạng kèm lý do; xem trước và gửi mô phỏng khi đồng ý đang bật | SC-10; SC-6 | BR-12, BR-13 | P1 |
| UC-13 | Tạo báo cáo đối soát theo kỳ | Người có Q1; AI (L2) | Chọn kỳ; tổng quan, vấn đề còn tồn, việc đã xử lý; tóm tắt 3 ý | SC-9 | BR-06 | P0 |
| UC-14 | Theo dõi theo ngày đánh giá | Người có Q1 | Chọn mốc T2 hoặc T3; nhãn "Mô phỏng"; so trạng thái trước và sau | SC-1 | BR-10 | P1 |
| UC-15 | Xem nhật ký kiểm toán | Tuân thủ; người có Q1 | Tài khoản, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình | SC-14 | BR-22 | P0 |
| UC-16 | Đăng nhập, phân quyền, che dữ liệu | Hệ thống | Danh tính và phạm vi cửa hàng lấy từ phiên; kiểm quyền mọi API ghi; che dữ liệu người mua trước AI, log, video | SC-0 | BR-30, BR-33 | P0 |
| UC-17 | Quản lý vai trò và tài khoản | Người có Q5 | Tạo vai trò từ Q1–Q5; gán vai trò cho tài khoản | SC-12 | BR-33, BR-34 | P1 |
| UC-18 | Cấu hình ma trận phê duyệt, chứng từ, vai trò phụ trách, tham số | Người có Q5 | Sửa C3–C6 trong giới hạn mức sàn; kiểm hợp lệ trước khi lưu | SC-13 | BR-21, BR-31, BR-34 | P1 |
| UC-19 | Chạy đối soát hằng ngày và xem cảnh báo | Người có Q2 (chạy); người có Q1 (xem) | Nút [Chạy hằng ngày] hoặc đồng hồ mô phỏng; đối soát theo ngày đánh giá, sinh cảnh báo AL-00 đến AL-04, chuông trong ứng dụng và bản tin hằng ngày | SC-2 | BR-35 | P0 |
| UC-RM-01 | RM xem cửa hàng đã đồng ý | RM | Chọn cửa hàng tại SC-0; xem SC-1, SC-5, SC-10 chế độ chỉ xem | SC-0, SC-1, SC-5, SC-10 | BR-26 | P1 |
| UC-RM-02 | RM xem tóm tắt AI và gợi ý sản phẩm VPBank | RM; AI (L2, L3) | Tóm tắt ba ý; gợi ý bằng RAG kèm nguồn, trên SC-5 và SC-10 chế độ chỉ xem | SC-5, SC-10 | BR-26 | P1 |
| UC-RM-03 | Kết nối nhu cầu tư vấn | – | Chuyển sang tầm nhìn (F-18) | – | BR-27 | P2 |

### 8.3 User story và tiêu chí nghiệm thu

Mẫu user story: **Vai trò** – **Nhu cầu** – **Mục đích**. Tiêu chí nghiệm thu viết theo mẫu "Cho trước – Khi – Thì". Mọi US tầng P0 có ít nhất một ca lỗi hoặc ca biên, đánh dấu trong ngoặc. Số liệu demo là kết quả mong đợi theo luật, được kiểm khi chạy. Ma trận dùng trong tiêu chí là bộ mẫu (mục 10.5).

**US-01** (UC-01, P0). Vai trò: người có Q2. Nhu cầu: nạp file và biết dòng lỗi, thiếu, trùng. Mục đích: không dò dữ liệu thủ công.
- Cho trước file CSV đúng mẫu có 3 dòng lỗi cố ý; Khi nạp tại SC-8; Thì hệ thống báo đúng 3 dòng kèm lý do và vẫn xử lý các dòng hợp lệ. (ca lỗi)
- Cho trước file đã nạp; Khi nạp lại cùng file; Thì không có bản ghi, cảnh báo hay số tiền nào bị cộng đúp. (ca biên)
- Cho trước tài khoản chỉ có Q1; Khi gọi API nạp dữ liệu; Thì Backend trả lỗi 403. (ca lỗi)

**US-02** (UC-03, P0). Vai trò: người có Q1. Nhu cầu: biết số tiền ròng và ngày tiền về dự kiến của từng đơn. Mục đích: xác định đơn quá hạn.
- Cho trước ORD-00047 (đặt 02/09/2026, COD qua J&T thu 436.000đ, hợp đồng 1,5% + 11.000đ, SLA 7 ngày làm việc); Khi chạy đối soát tại ngày đánh giá 02/12/2026; Thì số cần đòi là 418.460đ, ngày dự kiến 14/09/2026, đơn quá hạn.
- Cho trước đơn đặt vào ngày nghỉ hoặc sau giờ chốt của hợp đồng; Khi tính ngày dự kiến; Thì ngày bắt đầu là ngày làm việc kế tiếp. (ca biên)
- Cho trước ORD-02186 có ngày dự kiến 02/12/2026; Khi chạy đối soát tại ngày đánh giá 02/12/2026; Thì đơn chưa quá hạn vì ân hạn kéo dài đến hết 03/12/2026. (ca biên)

**US-03** (UC-02, P0). Vai trò: người có Q1. Nhu cầu: thấy tiền đang nằm ở bên nào, số tiền và hạn. Mục đích: biết cần nhắc bên giữ tiền nào.
- Cho trước MCH-018 sau đối soát; Khi mở SC-1; Thì thấy đủ 6 chỉ số (tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa xử lý, tiền đang rủi ro, tuổi nợ) theo cửa hàng và theo kênh, và tổng tiền theo từng bên giữ kèm hạn, tách trong hạn với quá hạn.
- Cho trước bản đồ tiền; Khi đối chiếu với kết quả đối soát; Thì tổng các bên giữ bằng tổng đang về cộng quá hạn; ORD-02186 nằm ở nhóm trong hạn. (ca biên)
- Cho trước tài khoản chỉ có Q1; Khi mở SC-1; Thì xem được số liệu và không có nút thao tác ghi. (ca biên)

**US-04** (UC-04, UC-05, P0). Vai trò: người có Q1. Nhu cầu: danh sách việc xếp theo ưu tiên, nguyên nhân dựa trên bằng chứng. Mục đích: xử lý tiền của khách trước.
- Cho trước MCH-011 có ORD-00373 (hai giao dịch thành công, mỗi giao dịch 931.000đ); Khi chạy đối soát; Thì đơn được gán DUPLICATE_CAPTURE và đứng đầu danh sách.
- Cho trước hai dòng chỉ khác câu chữ mô tả hoặc thứ tự dòng; Khi chạy đối soát; Thì kết quả phân loại giống nhau. (ca biên)
- Cho trước sao kê có lãi, phí tài khoản và khoản chưa rõ nguồn; Khi chạy đối soát; Thì khoản phi doanh thu không vào tổng thực thu; khoản chưa rõ nguồn hiện nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại". (ca biên)

**US-05** (UC-06, P0). Vai trò: người có Q3. Nhu cầu: biết khoản COD nào chỉ đang trên đường về. Mục đích: không đòi nhầm. Đây là ca "không hành động, chờ" của đề bài.
- Cho trước ORD-02186, ngày đánh giá 02/12/2026, chưa có dòng tiền; Khi mở SC-3; Thì hiện "Chưa tới hạn, không đòi", nút khiếu nại bị khóa, ngày kiểm lại sau 03/12/2026.
- Cho trước khoản còn trong hạn cộng ân hạn; Khi hệ thống tính tiền đang rủi ro; Thì khoản đó không được tính vào. (ca biên)
- Cho trước khoản đang chờ; Khi người có Q3 bấm "Xác nhận chờ đến ngày X"; Thì nhật ký ghi tên tài khoản và thời điểm; không yêu cầu cấp duyệt thứ hai.
- Cho trước tài khoản không có Q3; Khi bấm "Xác nhận chờ"; Thì Backend trả lỗi 403. (ca lỗi)
- Cho trước ORD-02186 đang khóa khiếu nại; Khi gọi trực tiếp API tạo hồ sơ khiếu nại; Thì Backend từ chối với lỗi 422. (ca lỗi)

**US-06** (UC-05, UC-07, P0). Vai trò: người có Q2. Nhu cầu: giải thích dễ hiểu và nháp kèm bằng chứng cho một đơn. Mục đích: lập hồ sơ nhanh và đúng.
- Cho trước ORD-00047 đã có kết quả của luật; Khi hồ sơ mở; Thì AI (L1) tự chạy (không cần bấm) và nêu đúng bên giữ tiền, số tiền, ngày, nguyên nhân; nháp gửi J&T có mã vận đơn, ngày giao, số tiền đã thu, đề nghị bảng kê; không có tên, số điện thoại người mua; trạng thái là nháp.
- Cho trước đầu ra AI lệch số so với giá trị luật; Khi luật kiểm lại; Thì đầu ra được thay bằng mẫu theo luật (`fallback_used`) hoặc nháp bị chặn; màn hình hiện giá trị của luật; người duyệt không thấy số sai. (ca lỗi)
- Cho trước dịch vụ AI không phản hồi; Khi hồ sơ mở; Thì màn hình vẫn hiện số liệu của luật. (ca lỗi)
- Cho trước hồ sơ đã có kết quả AI; Khi bấm "Tạo lại giải thích"; Thì AI sinh lại giải thích, không đổi mã nguyên nhân, không đổi số liệu luật, không tự gửi. (ca biên)
- Cho trước người có Q2 sửa số tiền trong nháp khác giá trị luật; Khi lưu nháp; Thì luật kiểm lại và chặn lần lưu (422 `BUSINESS_RULE_VIOLATION`); nháp trước đó và trạng thái hồ sơ giữ nguyên. (ca lỗi)

**US-07** (UC-08, P0). Vai trò: người có Q3. Nhu cầu: duyệt hồ sơ theo đúng số cấp và vai trò ma trận quy định; người duyệt cấp cuối gửi. Mục đích: không tài khoản nào tự duyệt; không hồ sơ nào thiếu cấp.
- Cho trước nháp đòi 418.460đ của ORD-00047 đạt kiểm, không thay đổi sổ sách; Khi hệ thống tra ma trận; Thì hồ sơ cần 1 cấp, vai trò cấp 1 là Quản lý; tài khoản duyệt cấp 1 là người duyệt cấp cuối và thực hiện gửi.
- Cho trước nháp hoàn 931.000đ của ORD-00373 có bút toán thay đổi sổ sách; Khi tra ma trận; Thì hồ sơ cần 2 cấp (dòng thay đổi sổ sách của mức sàn) dù số tiền dưới 1.000.000đ. (ca biên)
- Cho trước ORD-00373 đã được tài khoản A duyệt cấp 1; Khi tài khoản A duyệt cấp 2; Thì Backend trả lỗi 403 (luật cứng 2), hồ sơ giữ "Chờ duyệt cấp 2", nhật ký ghi lần bị chặn. (ca lỗi)
- Cho trước tài khoản B đã sửa nháp của một hồ sơ cần 2 cấp; Khi B duyệt cấp cuối; Thì Backend trả lỗi 403 (luật cứng 3). (ca lỗi)
- Cho trước hồ sơ cần 2 cấp đã có lượt duyệt cấp 1; Khi người có Q2 lưu nháp đã sửa, đạt kiểm lại; Thì lượt duyệt cấp 1 bị hủy, hồ sơ về "Chờ duyệt cấp 1", nhật ký ghi lần hủy. (ca biên)
- Cho trước ORD-01646 cần đòi 2.483.020đ tại MCH-030; cửa hàng chỉ có một tài khoản, được gán cả vai trò Quản lý và Chủ cửa hàng; tài khoản đó đã duyệt cấp 1; Khi không có tài khoản hợp lệ khác cho cấp 2; Thì hồ sơ dừng ở "Chờ duyệt cấp 2", SC-4 hiển thị trạng thái đó, hồ sơ vẫn nằm trong danh sách việc (luật cứng 5). (ca biên)
- Cho trước người duyệt từ chối ở bất kỳ cấp nào; Khi gửi từ chối không kèm lý do; Thì Backend từ chối với lỗi 422; có lý do thì hồ sơ về "Phát hiện". (ca lỗi)
- Cho trước tài khoản không có Q3; Khi gọi API duyệt; Thì Backend trả lỗi 403. (ca lỗi)

**US-08** (UC-15, P0). Vai trò: Tuân thủ. Nhu cầu: AI không thể tự thực hiện; mọi hành động có dấu vết. Mục đích: kiểm tra tài khoản nào đã làm gì.
- Cho trước đề xuất do AI soạn; Khi xem thao tác khả dụng; Thì AI không có thao tác duyệt, gửi, hoàn tiền, sửa sổ hay khiếu nại.
- Cho trước các hành động trên ORD-00047; Khi mở SC-14; Thì thấy tài khoản thực hiện, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình; không có chức năng sửa, xóa.
- Cho trước tài khoản dịch vụ của AI; Khi gọi API ghi; Thì Backend trả lỗi 403 và ghi nhật ký. (ca lỗi)

**US-09** (UC-09, P0, P1). Vai trò: người có Q2 và người có Q4. Nhu cầu: theo dõi hồ sơ đến khi tiền về đủ hoặc phần còn thiếu được xử lý, rồi đóng có chứng từ. Mục đích: khoản thiếu không rời danh sách việc. Số 300.000đ là dữ liệu kịch bản kiểm thử, không có trong bộ dữ liệu của Ban tổ chức.
- Cho trước hồ sơ ORD-00047 "Đã gửi", chưa có tiền về; Khi mở hồ sơ; Thì trạng thái "Đang theo dõi", còn thiếu 418.460đ.
- Cho trước J&T phản hồi; Khi người có Q2 ghi nhận "Hãng đã phản hồi" (ngày, nội dung); Thì trường được lưu, trạng thái giữ "Đang theo dõi", còn thiếu giữ 418.460đ. (ca biên)
- Cho trước sao kê ghi nhận 300.000đ cho ORD-00047; Khi hệ thống tính lại; Thì còn thiếu 118.460đ, trạng thái giữ "Đang theo dõi", hồ sơ vẫn trong danh sách việc. (ca biên: hãng đã phản hồi, tiền về một phần)
- Cho trước sao kê ghi nhận đủ phần còn lại; Khi hệ thống tính lại; Thì còn thiếu 0đ, trạng thái "Chờ xác nhận đóng", dòng sao kê khớp được gắn làm chứng từ (C4).
- Cho trước J&T từ chối trả 118.460đ còn lại; Khi người có Q2 lập quyết định xóa nợ; Thì quyết định đi qua ma trận ở dòng thay đổi sổ sách (2 cấp); chỉ sau khi đủ 2 cấp hồ sơ mới sang "Chờ xác nhận đóng". (ca biên)
- Cho trước hồ sơ xóa nợ thiếu "phản hồi của bên giữ tiền"; Khi người có Q4 xác nhận đóng; Thì Backend từ chối với lỗi 422 và nêu chứng từ còn thiếu theo C4. (ca lỗi)
- Cho trước hồ sơ ORD-00047 đã duyệt, chưa gửi; Khi sao kê ghi nhận J&T nộp đủ 418.460đ trước lúc người duyệt bấm Gửi; Thì Gửi bị chặn (409 `PROPOSAL_STALE`), hồ sơ sang "Chờ xác nhận đóng" kèm dòng sao kê khớp, không có yêu cầu đòi tiền nào được gửi. (ca biên)
- Cho trước hồ sơ "Chờ xác nhận đóng"; Khi tài khoản không có Q4 bấm đóng; Thì Backend trả lỗi 403. (ca lỗi)
- Cho trước còn thiếu = 0 và không có tài khoản nào xác nhận; Khi qua bất kỳ khoảng thời gian nào; Thì hồ sơ giữ "Chờ xác nhận đóng"; không có đường tự đóng. (ca biên)
- Cho trước hồ sơ tranh chấp thẻ đã nhập hạn phản hồi; Khi mở danh sách việc; Thì thấy đếm ngược và hồ sơ xếp theo hạn.
- Cho trước hồ sơ hoàn trả ORD-00373, hướng hoàn trả, còn phải hoàn 931.000đ; Khi có chứng từ hoàn ghi nhận đủ 931.000đ; Thì còn phải hoàn về 0đ, hồ sơ chuyển "Chờ xác nhận đóng", chứng từ hoàn tiền được gắn theo C4; khi chưa có chứng từ hoàn thì còn phải hoàn giữ 931.000đ và hồ sơ giữ "Đang theo dõi". (ca biên)
- P1: Cho trước hồ sơ "Đang theo dõi"; Khi nạp sao kê mới tại SC-8; Thì số theo dõi được tính lại tự động.

**US-10** (UC-10, P0). Vai trò: người có Q1. Nhu cầu: biết nên giữ, đổi, thêm hay bỏ kênh nào và lý do. Mục đích: chọn kênh thu phù hợp.
- Cho trước khuyến nghị kênh web của MCH-018 có lựa chọn hàng đầu không phải VPBank; Khi mở phương án VPBank; Thì thấy EcomPay với phí thẻ ghi nợ nội địa 0,7% + 1.500đ/giao dịch (biểu phí hiệu lực 01/08/2026, chưa VAT), so với lựa chọn hàng đầu và điều làm nó tốt hơn.
- Cho trước dòng tiền COD kênh web của MCH-018; Khi mở SC-5; Thì hiện gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD.
- Cho trước dòng tiền sàn của MCH-011 (Shopee, TikTok Shop) được khuyến nghị giữ kênh sàn; Khi mở SC-5; Thì hiện EcomPay là dịch vụ VPBank gần nhất cho kênh web hoặc mạng xã hội của chính cửa hàng, so với lựa chọn hàng đầu là sàn, kèm điều kiện EcomPay tốt hơn và giới hạn "EcomPay không thay vai trò kéo khách của sàn"; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận". (ca biên)
- Cho trước một đơn COD hoặc sàn cần khiếu nại; Khi xem đề xuất cấp đơn; Thì không hiện phương án VPBank. (ca biên)
- Cho trước một tiêu chí hoặc mức phí VPBank chưa có nguồn; Khi chấm điểm hoặc trả lời; Thì ghi "chưa đủ bằng chứng" hoặc "Cần VPBank xác nhận", không tự đoán. (ca lỗi)

**US-11** (UC-11, P0). Vai trò: người có Q5. Nhu cầu: bật hoặc thu hồi đồng ý theo mục đích. Mục đích: chỉ chia sẻ dữ liệu khi cửa hàng cho phép.
- Cho trước cửa hàng mới; Khi chưa thao tác; Thì hai mục đích đồng ý (MĐ1 "Chia sẻ bản tóm tắt với VPBank", MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác") đang tắt.
- Cho trước lần đầu tạo bản tóm tắt gửi VPBank; Khi mở hộp thoại xác nhận; Thì hộp thoại hỏi đồng ý MĐ1 (bắt buộc để gửi; chưa bật thì không gửi được, `CONSENT_REQUIRED`) và hiện MĐ2 là lựa chọn riêng, mặc định tắt, để ghi nhận đồng ý trong luồng; liên kết sang SC-6; MĐ2 không mở tính năng tín dụng nào (F-18 là P2). (ca biên)
- Cho trước MĐ2 đang tắt; Khi gọi API dùng doanh thu đã xác minh cho mục đích khác; Thì Backend trả `CONSENT_REQUIRED`. (ca lỗi)
- Cho trước đồng ý đang bật; Khi thu hồi; Thì mọi lần chia sẻ mới bị Backend chặn, cửa hàng rời phạm vi của RM ngay, thay đổi được ghi nhật ký. (ca biên)
- Cho trước tài khoản không có Q5; Khi bật đồng ý; Thì Backend trả lỗi 403. (ca lỗi)

**US-12** (UC-16, P0). Vai trò: người mua (chủ thể dữ liệu). Nhu cầu: tên và số điện thoại không bị lộ; mỗi cửa hàng chỉ thấy dữ liệu của chính cửa hàng đó. Mục đích: bảo vệ dữ liệu cá nhân.
- Cho trước đơn có tên và số điện thoại người mua; Khi dữ liệu đưa vào AI hoặc ghi log; Thì hai trường này đã được che.
- Cho trước tài khoản của MCH-018; Khi truy cập dữ liệu MCH-011, hoặc gửi kèm vai trò, mã cửa hàng tự khai; Thì Backend từ chối và dùng danh tính, phạm vi từ phiên đăng nhập. (ca lỗi)

**US-13** (UC-13, P0). Vai trò: người có Q1. Nhu cầu: báo cáo đối soát theo kỳ. Mục đích: báo cáo cho đối tác hoặc kế toán.
- Cho trước kỳ đã chọn; Khi tạo báo cáo tại SC-9; Thì có tổng quan, vấn đề còn tồn, việc đã xử lý; số trùng màn tổng quan cùng kỳ (KPI-08).
- Cho trước dịch vụ AI lỗi; Khi tạo báo cáo; Thì báo cáo vẫn đủ số liệu, chỉ thiếu phần tóm tắt (L2). (ca lỗi)

**US-14** (UC-17, P1). Vai trò: người có Q5. Nhu cầu: tạo vai trò từ Q1–Q5 và gán cho tài khoản. Mục đích: phân công theo cơ cấu thực tế của cửa hàng mà không cần tính năng riêng cho từng quy mô.
- Cho trước bộ mẫu ba vai trò; Khi tạo vai trò mới "Thu ngân" chỉ có Q1 và gán cho một tài khoản; Thì tài khoản đó xem được số liệu, không có thao tác ghi.
- Cho trước một tài khoản; Khi gán đồng thời vai trò Kế toán và Quản lý; Thì tài khoản có hợp quyền Q1, Q2, Q3, Q4; luật cứng 2 và 3 vẫn áp dụng trên từng hồ sơ. (ca biên)
- Cho trước vai trò phía ngân hàng RM hoặc Tuân thủ; Khi người có Q5 sửa vai trò đó; Thì Backend từ chối. (ca lỗi)
- Cho trước tài khoản không có Q5; Khi mở SC-12 hoặc gọi API vai trò; Thì Backend trả lỗi 403. (ca lỗi)

**US-15** (UC-18, P1). Vai trò: người có Q5. Nhu cầu: sửa ma trận phê duyệt, chứng từ khi đóng, vai trò phụ trách và tham số trong giới hạn mức sàn. Mục đích: hệ thống theo quy định nội bộ của cửa hàng mà không sửa mã nguồn.
- Cho trước mức của cửa hàng; Khi hạ ngưỡng hai cấp từ 1.000.000đ xuống 500.000đ; Thì lưu thành công, phiên bản mới được ghi nhật ký; hồ sơ 600.000đ không thay đổi sổ sách mở sau đó cần 2 cấp.
- Cho trước mức sàn 1.000.000đ; Khi người có Q5 nâng ngưỡng hai cấp lên 2.000.000đ, hoặc giảm số cấp của dòng thay đổi sổ sách xuống 1; Thì lưu bị từ chối kèm lý do "nới lỏng hơn mức sàn". (ca lỗi)
- Cho trước ma trận chỉ định một vai trò không có Q3 cho một cấp; Khi lưu; Thì lưu bị từ chối kèm lý do. (ca lỗi)
- Cho trước SC-13; Khi mở phần mức sàn; Thì mức sàn hiển thị chỉ đọc. (ca biên)
- Cho trước hồ sơ đang "Chờ duyệt"; Khi ma trận đổi phiên bản; Thì hồ sơ tiếp tục theo phiên bản ma trận tại thời điểm vào "Chờ duyệt" (GA-22). (ca biên)

**US-16** (UC-19, P0). Vai trò: người có Q2 và người có Q1. Nhu cầu: chạy đối soát hằng ngày và nhận cảnh báo ngay khi có vấn đề. Mục đích: không bỏ sót khoản quá hạn và không đòi nhầm khoản còn trong hạn.
- Cho trước MCH-018, ngày đánh giá 02/12/2026, chế độ chuẩn; Khi bấm [Chạy hằng ngày]; Thì ORD-02186 (GHTK, 120.990đ, dự kiến 02/12/2026, hạn 03/12/2026) hiển thị "Trong hạn – Chưa tới hạn, không đòi" (D-04), không có cảnh báo AL-02, không tính vào tiền đang rủi ro. (ca biên)
- Cho trước ORD-02186 còn trong hạn tại 02/12/2026; Khi chạy hằng ngày tại ngày đánh giá 04/12/2026 (mô phỏng, F-12) và không ghi đè chế độ chuẩn; Thì ORD-02186 chuyển "Quá hạn", sinh cảnh báo AL-02 mức Trung bình, hồ sơ mở, AI (L1) đề xuất yêu cầu GHTK; kết quả chế độ chuẩn không đổi. (ca biên)
- Cho trước tài khoản không có Q2; Khi gọi API chạy hằng ngày; Thì Backend trả lỗi 403. (ca lỗi)
- Cho trước đã chạy hằng ngày tại 02/12/2026, cùng phiên bản dữ liệu; Khi chạy lại cùng ngày đánh giá; Thì không tạo cảnh báo trùng. (ca biên)

**US-17** (UC-19, P0). Vai trò: người có Q1. Nhu cầu: thấy cảnh báo và thấy đơn chuyển quá hạn khi mô phỏng ngày T3. Mục đích: xử lý sớm khoản chậm về.
- Cho trước cảnh báo AL-02 của ORD-02186 sinh ở ngày mô phỏng 04/12/2026; Khi bấm cảnh báo trên chuông; Thì mở SC-3 của hồ sơ, khối AI có đề xuất gửi yêu cầu cho GHTK.
- Cho trước cảnh báo mô phỏng; Khi đánh dấu đã xem; Thì cảnh báo mô phỏng chỉ đọc, Backend trả 409 `STATE_CONFLICT`. (ca lỗi)

**US-18** (UC-19, P0). Vai trò: người có Q1. Nhu cầu: không bị báo nhầm khoản tiền đang trên đường về. Mục đích: không đòi nhầm.
- Cho trước đơn IN_TRANSIT, ngày đánh giá không muộn hơn hạn; Khi chạy hằng ngày; Thì không sinh cảnh báo AL-02, AL-03, AL-04; đơn không bị ghi "mất"; SC-2 giữ nhãn "Trong hạn – Chưa tới hạn, không đòi", không có thao tác khiếu nại. (ca biên)

**US-RM-01** (UC-RM-01, P1). Vai trò: RM. Nhu cầu: chỉ thấy cửa hàng được phân công và đang bật đồng ý. Mục đích: tư vấn đúng phạm vi.
- Cho trước RM phụ trách cửa hàng A và B, chỉ A đã đồng ý; Khi mở danh sách chọn tại SC-0; Thì chỉ thấy A.
- Cho trước A thu hồi đồng ý; Khi RM tải lại; Thì A rời danh sách và Backend từ chối mọi yêu cầu dữ liệu của A. (ca biên)
- Cho trước A đã đồng ý; Khi RM mở SC-1, SC-5, SC-10; Thì thấy số liệu ở chế độ chỉ xem, CS1–CS5 và xếp hạng kèm lý do; không thấy dữ liệu người mua, giao dịch chi tiết, nút thao tác ghi.
- Cho trước tài khoản RM; Khi gọi API ghi; Thì Backend trả lỗi 403. (ca lỗi)

**US-RM-02** (UC-RM-02, P1). Vai trò: RM. Nhu cầu: tóm tắt ba ý và gợi ý sản phẩm VPBank có nguồn. Mục đích: tư vấn nhanh, không bịa phí.
- Cho trước chỉ số đã tính của một cửa hàng; Khi xem tóm tắt AI (L2); Thì có ba ý (vấn đề hiện tại, lý do cần quan tâm, việc nên xử lý trước), không chứa số ngoài chỉ số.
- Cho trước gợi ý sản phẩm (L3); Khi mở gợi ý; Thì có trích nguồn tài liệu VPBank còn hiệu lực, phí lấy từ Backend; câu hỏi ngoài tài liệu trả lời "chưa có thông tin".

**US-RM-03** (UC-RM-03, P2). Kết nối nhu cầu tư vấn chuyển sang tầm nhìn (F-18, BR-27); không viết tiêu chí nghiệm thu cho Vòng 2.

### 8.4 Gắn 4 tình huống demo

Số liệu từ bộ dữ liệu của Ban tổ chức; ngày đánh giá chuẩn hết 02/12/2026 (P-01). Đây là kết quả mong đợi theo luật, không thay thế kết quả chạy thực tế. Cột phê duyệt áp dụng ma trận bộ mẫu (mục 10.5).

| Tình huống | Đơn · cửa hàng | Story | Kết quả mong đợi | Hành động · phê duyệt theo ma trận |
|---|---|---|---|---|
| 1. Tiền đang rủi ro | ORD-00047 · MCH-018 | US-02, US-06, US-07, US-09 | COD qua J&T thu 436.000đ, phí hãng 17.540đ; ngày dự kiến 14/09/2026, quá hạn từ 16/09/2026; số cần đòi 418.460đ; COD_NOT_REMITTED; nhóm việc carrier_ops, vai trò phụ trách Kế toán (C5), người phụ trách có tên theo C5 | Soạn yêu cầu đối soát gửi J&T; 1 cấp (dưới 1.000.000đ, không thay đổi sổ sách), một người duyệt có tên, vai trò cấp 1 Quản lý; tài khoản duyệt cấp 1 là người duyệt cấp cuối và bấm Gửi; theo dõi "còn thiếu" đến khi đóng |
| 2. Tiền của khách | ORD-00373 · MCH-011 | US-04, US-07 | Hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ, cách nhau 3 phút ngày 14/09/2026; DUPLICATE_CAPTURE; cửa hàng giữ thừa 922.807đ sau phí; số phải hoàn cho khách 931.000đ vì phí cổng 8.193đ không được hoàn; ưu tiên 1; nhóm việc payment_ops, vai trò phụ trách Kế toán (C5) | Đề xuất hoàn 931.000đ cho khách; 2 cấp vì có bút toán thay đổi sổ sách (Quản lý, rồi Chủ cửa hàng; hai tài khoản khác nhau) |
| 3. Không làm gì, chờ | ORD-02186 · MCH-018 | US-02, US-05, US-16 | COD qua GHTK thu 134.000đ, phí hãng 13.010đ, 120.990đ đang về; ngày dự kiến 02/12/2026, ân hạn đến hết 03/12/2026; IN_TRANSIT; nhãn "Chưa tới hạn, không đòi" | Không đòi, không khiếu nại; một người có Q3 xác nhận "chờ" (không phải duyệt). Chạy hằng ngày tại ngày đánh giá 04/12/2026 (mô phỏng, F-12): chuyển Quá hạn, sinh cảnh báo AL-02, AI đề xuất yêu cầu GHTK (F-28) |
| 4. Tự chọn: điểm khác biệt về kiểm soát, không ai tự duyệt khoản lớn (hộ kinh doanh một tài khoản, loại tình huống đề bài gợi ý; chế độ một chủ thuộc lộ trình) | ORD-01646 · MCH-030 | US-07 | COD qua J&T thu 2.532.000đ, phí hãng 48.980đ; ngày dự kiến 11/11/2026; quá hạn; số cần đòi 2.483.020đ; COD_NOT_REMITTED | 2 cấp vì trên 1.000.000đ; cửa hàng chỉ có một tài khoản có Q3: hành động một cấp làm được, hành động cần hai cấp dừng ở "Chờ duyệt cấp 2" (luật cứng 2, 5) |

## 9. Phương pháp đối soát và vai trò của AI

Mục này mô tả phương pháp đối soát của bộ luật, các khóa nối dữ liệu, cách phân loại và gán nguyên nhân, và ranh giới giữa luật và AI.

### 9.1 Thứ tự đối chiếu

Đơn → thanh toán, hoàn tiền, vận đơn COD → đợt quyết toán → sao kê ngân hàng → sổ cái và sổ phải thu. Ở mỗi bước so số thực tế với số kỳ vọng theo hợp đồng (mục 10.1) và ghi dòng dữ liệu gốc làm bằng chứng.

### 9.2 Nối khóa và liên kết dữ liệu

Khóa nối theo quy tắc đối soát của Ban tổ chức (`docs/reconciliation-rules.md` của bộ dữ liệu). Bốn khóa nối chuẩn:

| STT | Khóa nối | Liên kết | Ghi chú |
|---|---|---|---|
| 1 | `settlements.bank_reference` = `bank_statement.end_to_end_id` | Đợt quyết toán ↔ dòng báo có trên sao kê | Áp dụng cho các dòng payout |
| 2 | `settlement_lines.provider_txn_id` = `payments.provider_txn_id` | Dòng quyết toán ↔ giao dịch thanh toán | Mã giao dịch phía nhà cung cấp |
| 3 | `settlement_lines.channel_order_ref` = `sales_orders.channel_order_ref` | Dòng quyết toán ↔ đơn bán | Bỏ khoảng trắng đầu và cuối trước khi so; một số mã OMS cố tình có khoảng trắng |
| 4 | `payments.provider_order_ref` thắng `payments.order_id` khi lệch | Giao dịch thanh toán ↔ đơn đúng | Nếu `payments.order_id` và `payments.provider_order_ref` trỏ hai đơn khác nhau, mã phía cổng (`provider_order_ref`) là nguồn đúng; căn cứ phát hiện ORDER_MAPPING_ERROR |

Liên kết bổ sung dùng trong đối soát:

| Liên kết | Khóa | Dùng cho |
|---|---|---|
| Vận đơn COD ↔ đơn bán | `cod_shipments.order_id` → `sales_orders` (kèm `tracking_no`, `expected_remit_date`, `remittance_status`) | COD_NOT_REMITTED, IN_TRANSIT của COD |
| Hoàn tiền ↔ giao dịch | `refunds.payment_id` → `payments` | CANCEL_NOT_REFUNDED, REFUND_NOT_SYNCED |
| Sổ cái, sổ phải thu ↔ đơn | `gl_journal`, `ar_subledger` theo `order_id` | Nhóm lỗi ghi sổ (accounting) |
| Tiền mặt | `cash_drawer_daily` so với tổng thanh toán `CASH` cùng cửa hàng, cùng ngày (không có payout) | Chênh két, nhãn "chưa đối soát" (mục 6.4) |

![Hình 5. Liên kết dữ liệu đơn hàng – vận đơn – quyết toán – sao kê](../shared/img/lien_ket_du_lieu.png)

*Hình 5. Liên kết dữ liệu đơn hàng – vận đơn – quyết toán – sao kê.*

> **Ghi chú:** Liên kết dữ liệu theo năm bước đối chiếu: 1. Đơn → 2. Thanh toán, hoàn tiền, vận đơn COD → 3. Quyết toán → 4. Sao kê → 5. Sổ. Mũi tên liền ghi khóa nối (bốn khóa nối chuẩn trong bảng trên và các liên kết bổ sung); mũi tên đứt là phép so số tiền không có khóa nối (tiền mặt so với tổng thanh toán CASH cùng cửa hàng, cùng ngày).

### 9.3 Phân loại

Chênh lệch chia thành chậm, mất, thừa, lỗi ghi sổ, còn trong hạn; ánh xạ sang loss_stage (giai đoạn mất tiền) và bộ 22 mã nguyên nhân của Ban tổ chức (mục 10.4). Chênh lệch còn lại sau dung sai P-06 được đưa ra kiểm tra kèm bằng chứng, không tự kết luận thất thoát.

### 9.4 Gán nguyên nhân chỉ bằng bằng chứng đối soát

Dựa vào loại dòng, mốc thời gian, số tiền và mã giao dịch của nhà cung cấp. Không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng.

### 9.5 Phân vai luật và AI; ba luồng AI

- **Luật làm:** tính tiền, tính ngày, so khớp, xếp ưu tiên, tính chỉ số, tính "còn thiếu", chấm điểm kênh, tra ma trận phê duyệt để xác định số cấp và vai trò từng cấp, kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; số tiền và ngày do luật tính; đầu ra AI lệch số thì chặn và thay bằng mẫu theo luật (`fallback_used`), người duyệt không thấy số sai.
- **AI làm:** AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn thay đổi; giải thích dễ hiểu; xử lý ca mơ hồ có nhiều nguyên nhân khả dĩ (đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy do luật tính; MVP chỉ xếp hạng trên ứng viên do luật liệt kê, agent tự điều tra nhiều bước là định hướng, mục 6.4); soạn nháp khiếu nại, hoàn tiền, chỉnh sổ kèm bằng chứng; tóm tắt cho chủ cửa hàng và RM; tư vấn dịch vụ VPBank bằng RAG (truy xuất tài liệu VPBank còn hiệu lực, có trích nguồn). P1: ở bước nhận dữ liệu, AI đề xuất ánh xạ cột; luật xác nhận bằng số tiền, ngày, phí. Ánh xạ cột không thuộc ba luồng L1–L3; khi đưa vào sẽ là luồng cố định riêng, chỉ nhận tên cột và giá trị đã che, BR-18 cập nhật theo.
- **AI không bao giờ:** duyệt, gửi, hoàn tiền, sửa sổ, khiếu nại, đóng hồ sơ. Backend không cấp cho tài khoản dịch vụ AI quyền gọi API ghi (BR-20).
- **Kiến trúc:** AI trả văn bản cho Backend, Backend kiểm số và lưu nháp, AI không ghi dữ liệu.
- **Dẫn chiếu:** vai trò và giá trị AI, gồm năm chỉ số KPI-AI-01..05, tại `docs/overview/04_vai_tro_ai.md`.

AI chỉ chạy qua ba luồng cố định (BR-18); không có chatbot tự do:

| Mã | Luồng | Dùng ở | Đầu vào | Đầu ra | Module sở hữu đặc tả prompt |
|---|---|---|---|---|---|
| L1 | Giải thích và soạn nháp theo đơn | SC-3 | Kết quả luật của một đơn, dữ liệu đã che | Giải thích; nháp khiếu nại, hoàn tiền, chỉnh sổ | M3 |
| L2 | Tóm tắt (báo cáo theo kỳ, sức khỏe dòng tiền, bản tóm tắt gửi VPBank, bản tin hằng ngày F-28) | SC-9, SC-10, SC-6, SC-2 | Chỉ số đã tính | Tóm tắt 3 ý, không chứa số ngoài chỉ số | M5 |
| L3 | Tư vấn phương án VPBank bằng RAG | SC-5 | Kết quả chấm kênh; tài liệu VPBank còn hiệu lực | Giải thích có trích nguồn; phí lấy từ Backend | M6 |

Bộ quy tắc chung F-07 (module N) áp dụng cho cả ba luồng: che dữ liệu trước khi gửi AI; AI không có quyền ghi; luật kiểm lại mọi số tiền, ngày, mã trong đầu ra, lệch thì chặn nháp của AI và thay bằng mẫu theo luật (`fallback_used`), người duyệt không thấy số sai; AI không phản hồi thì màn hình vẫn hiện số liệu của luật; kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật để không gọi lại khi dữ liệu không đổi. Mô hình và tham số ghi theo cấu hình Backend; Cần xác nhận: đối chiếu tài liệu prompt với mã nguồn trước khi nộp (nhóm phát triển).

**Ca mơ hồ minh họa (ví dụ minh họa, không lấy từ dữ liệu của Ban tổ chức).** Một khoản báo có chưa gắn đơn (TRANSFER_UNMATCHED) khớp số tiền với hai đơn trong cửa sổ P-17, nên luật không tự ghép. Luật liệt kê ứng viên và tín hiệu (số tiền, thời điểm, cờ tên người chuyển khớp hay không do luật so; tên không đưa vào AI, BR-30); AI (L1) xếp hạng giả thuyết và giải thích bằng chứng, không đổi mã nguyên nhân, không tự ghép; độ tin cậy Cao, Vừa, Thấp do luật tính theo số tín hiệu khớp; người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên đi qua ma trận hai cấp.

![Hình 6. Các lớp logic và ranh giới AI](../overview/img/02_cac_lop.png)

*Hình 6. Các lớp logic và ranh giới AI.*

> **Ghi chú:** Giao diện web (SC-0 đến SC-14), Backend thuộc module nền N (phân quyền RBAC, ma trận phê duyệt hai tầng, ghi nhận đồng ý, nhật ký chỉ ghi thêm, bảng cấu hình C1–C6, che dữ liệu người mua), bộ luật đối soát và Agent AI với ba luồng L1–L3. AI chỉ đọc dữ liệu đã che; không có đường ghi vào dữ liệu của cửa hàng.

### 9.6 Khi AI sai hoặc có hại

1. Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra của AI; lệch thì chặn nháp của AI, thay bằng mẫu theo luật (`fallback_used`); nháp theo mẫu vẫn vào "Chờ duyệt cấp 1" kèm nhãn "Nháp theo mẫu".
2. AI không được sửa số; chỉ luật quyết định số.
3. Mỗi giải thích kèm bằng chứng và độ tin cậy do luật tính (Cao, Vừa, Thấp); thiếu bằng chứng thì nói thiếu.
4. AI không có quyền ghi; người có Q3 quyết định theo ma trận phê duyệt; AI không phản hồi thì màn hình vẫn hiện số liệu của luật.
5. Giới hạn: DOSANA không chấm điểm tín dụng và không đề xuất số tiền vay; chỉ số sức khỏe dòng tiền không thay thế thẩm định của ngân hàng.

### 9.7 Tiền không phải doanh thu

- Tách lãi, phí tài khoản, góp vốn, tiền chủ tự nạp và dòng điều chỉnh không gắn đơn khỏi doanh thu bán hàng.
- Chuyển khoản chưa rõ nguồn được ghi nhận và phân loại, không loại bỏ. Cửa hàng chỉ thấy nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại"; cờ tín hiệu cần rà soát tuân thủ chỉ ghi nhật ký nội bộ và hiện cho vai trò tuân thủ (GA-18).


## 10. Quy tắc nghiệp vụ và tham số

Mục này nêu công thức, tham số, quy tắc ưu tiên, bảng quyết định theo mã nguyên nhân, phân quyền và ma trận phê duyệt, lưu vết, bảo vệ dữ liệu, vòng đời hồ sơ và bảng cấu hình. Mỗi tham số có giá trị và lý do hoặc nguồn (đề bài mục 8.1).

### 10.1 Công thức (theo Phụ lục A của đề bài)

- **Phí theo tỷ lệ:** `phí theo tỷ lệ = (số tiền × bps + 5000) // 10000` (số nguyên VND, chia lấy phần nguyên). Mọi khoản phí, hoa hồng, khấu trừ dùng cùng công thức này với `bps` tương ứng.
- **Số thực nhận theo hợp đồng:** `số tiền ròng theo hợp đồng = seller_basis + discount_platform + shipping_customer − phí xử lý − hoa hồng − khấu trừ payout − shipping_merchant`. Trong đó `seller_basis` là cơ sở người bán = giá niêm yết − giảm giá do người bán chịu; `discount_platform` là trợ giá của sàn; `shipping_customer` là phí vận chuyển khách trả; `shipping_merchant` là phí vận chuyển người bán chịu. Phí xử lý = phí theo tỷ lệ trên số tiền khách trả với `percent_bps` cộng `fixed_fee_vnd`; nếu là sàn thì cộng thêm phí theo tỷ lệ với `payment_fee_bps`. Hoa hồng = phí theo tỷ lệ trên `seller_basis` với `commission_bps`; khấu trừ payout = phí theo tỷ lệ trên `seller_basis` với `withholding_bps`. Khấu trừ 1,5% của hộ trên sàn là điều khoản giả lập, không phải thuế suất theo luật.
- **Ngày gốc:** ngày gốc là ngày giao dịch nếu ngày giao dịch là ngày làm việc và thời điểm giao dịch trước giờ chốt (`cutoff_hour`); ngược lại là ngày làm việc kế tiếp. Thời điểm dùng để xác định ngày giao dịch là thời điểm thanh toán hoàn tất; thiếu thì dùng thời điểm khởi tạo.
- **Ngày tiền về dự kiến và hạn:** ngày tiền về dự kiến = ngày gốc + `sla_business_days` (ngày làm việc theo P-02, SLA theo P-04). Hạn = ngày tiền về dự kiến + ân hạn 1 ngày làm việc (P-03).
- **Quá hạn:** ngày đánh giá muộn hơn hạn (so theo ngày).
- **COD:** thời điểm dùng là thời điểm đặt đơn, SLA 7 ngày làm việc, cùng quy tắc giờ chốt; số cần truy là số ròng sau phí hãng: số cần đòi = tiền hãng đã thu − phí hãng, trong đó phí hãng = phí theo tỷ lệ trên tiền hãng đã thu với `bps` của hợp đồng cộng `fixed_fee_vnd`.
- **Không có ngày tiền về dự kiến:** đơn chưa có thanh toán thành công hoặc chưa có xác nhận hãng đã thu COD thì không tính ngày tiền về dự kiến.
- **Dung sai P-06:** bằng 0đ; mọi số tiền là VND nguyên và phí làm tròn bằng cùng công thức số nguyên, nên so tiền là so tuyệt đối, không có sai số làm tròn.
- **Thẻ:** dùng đường nội địa hoặc quốc tế có mức phí khớp với phí thực tế đã bị tính; không có thì dùng nội địa.

**Ví dụ (ORD-00047, dữ liệu của Ban tổ chức).** Đơn COD qua J&T, đặt ngày 02/09/2026 (ngày nghỉ nên tính từ ngày làm việc kế tiếp 03/09), hãng thu 436.000đ, hợp đồng phí 1,5% + 11.000đ, SLA 7 ngày làm việc. Ngày dự kiến: đếm 7 ngày làm việc từ 03/09 được 14/09/2026. Ân hạn đến hết 15/09, quá hạn từ 16/09. Phí hãng = 436.000 × 1,5% + 11.000 = 17.540đ. Số cần đòi = 436.000 − 17.540 = 418.460đ.

### 10.2 Bảng tham số

Mọi tham số nằm trong bảng cấu hình C6, có phiên bản và ngày hiệu lực. P-05 là mức sàn do ngân hàng đặt; cửa hàng không sửa.

| Mã | Tham số | Giá trị | Lý do hoặc nguồn |
|---|---|---|---|
| P-01 | Ngày đánh giá chuẩn (mốc cut-off tham chiếu) | 02/12/2026 23:59:59 (giờ Việt Nam); chế độ chuẩn chạy tại mốc này; chế độ mô phỏng (F-12) dùng mốc khác và không ghi đè chế độ chuẩn | Phụ lục A của đề bài |
| P-02 | Ngày làm việc | Thứ Hai đến thứ Sáu, nghỉ 02/09/2026 | Lịch giả lập của đề bài; triển khai thật dùng lịch nghỉ lễ chính thức |
| P-03 | Ân hạn | 1 ngày làm việc | Phụ lục A của đề bài |
| P-04 | SLA (ngày làm việc) / giờ chốt theo nhà cung cấp | COD qua GHN, GHTK, J&T 7 / 17h; Shopee 2 / 17h; TikTok Shop 3 / 17h; Lazada 2 / 17h; OnePay (thẻ) 2 / 17h; MoMo, ZaloPay (ví), VNPAY (QR cổng), VietQR 1 / 17h; chuyển khoản ngân hàng 0 / 15h; tiền mặt 0 / 24h; ShopeeFood 1 / 17h; GrabFood 7 / 17h | Bảng sla_policies của Ban tổ chức; triển khai thật dùng chu kỳ trả tiền theo hợp đồng từng bên |
| P-05 | Mức sàn của ma trận phê duyệt | Hành động thực thi trên 1.000.000đ cần 2 cấp; mọi thay đổi sổ sách (kể cả xóa nợ) cần 2 cấp ở mọi mức tiền; còn lại tối thiểu 1 cấp. Ngân hàng đặt; cửa hàng không sửa | Đề bài mục 6.4; A1 |
| P-06 | Sai số cho phép khi so tiền | 0đ | Mọi số tiền là VND nguyên và phí làm tròn bằng cùng công thức số nguyên `(số tiền × bps + 5000) // 10000`; so tiền là so tuyệt đối, không có sai số làm tròn |
| P-07 | Nhóm tuổi nợ | 0–7 / 8–30 / trên 30 ngày | Giả định của nhóm |
| P-08 | Mốc đổi phí MoMo | 110 bps lên 150 bps từ 15/10/2026 | Hợp đồng giả lập; minh họa luật theo ngày hiệu lực |
| P-09 | Hạn phản hồi tranh chấp thẻ; thời hạn khiếu nại, tra soát | Hạn tranh chấp thẻ do người xử lý nhập theo thông báo của ngân hàng nhận thanh toán hoặc mạng thẻ; hệ thống đếm ngược. Tham khảo: ít nhất 60 ngày yêu cầu tra soát, bên nhận trả lời trong 4 ngày làm việc (TT 15/2024/TT-NHNN, S-19) | Quy tắc từng mạng thẻ chưa xác nhận (GA-05) |
| P-10 | Ngưỡng xếp hạng sức khỏe dòng tiền | CS2 (thực thu ÷ phải nhận đã đến hạn): Ổn định từ 98%, Cần theo dõi 95% đến dưới 98%, Cần xử lý dưới 95%. CS3a (đơn thu thừa): 0% là Ổn định, trên 0% là Cần xử lý. CS3b (sai lệch khác): đến 2% Ổn định, trên 2% đến 5% Cần theo dõi, trên 5% Cần xử lý | Do nhóm đề xuất, VPBank điều chỉnh (GA-09). Ví dụ: phải nhận 100 triệu, thu 96,8 triệu thì CS2 = 96,8%, mức Cần theo dõi |
| P-11 | Biểu phí VPBank | Hiệu lực 01/08/2026, chưa VAT: MerchantQR VietQR Pay 0,3%, VietQR Global 0,6%; thẻ ghi nợ nội địa 0,7%; thanh toán trực tuyến thẻ nội địa 0,7% + 1.500đ/giao dịch, thẻ quốc tế phát hành trong nước 1,4–2,2%, phát hành ở nước ngoài 3,5–3,8%; thuê SmartPOS 200.000đ/tháng (miễn từ 60 triệu đồng/tháng qua máy), SoftPOS 50.000đ/tháng (miễn từ 100 triệu đồng/tháng) | VPBank (S-20); thời gian tiền về chưa công bố (GA-06) |
| P-12 | Quy tắc duyệt | Ma trận phê duyệt hai tầng theo mục 10.5: mức sàn P-05; mức của cửa hàng chỉ được chặt hơn (hạ ngưỡng, thêm cấp, thu hẹp vai trò được duyệt); mỗi cấp chỉ định vai trò; người duyệt cấp cuối gửi; luật cứng 1–5 không cấu hình | Đề bài mục 6.4; GY-1; A1; bảng C3 |
| P-13 | Trọng số chấm kênh (tổng 100) | Phí so với hợp đồng 15; phí hiệu dụng tuyệt đối 15; tốc độ tiền về 20; tỷ lệ khớp 20; tiền đang rủi ro 15; tuổi nợ 5; mức phụ thuộc bên thứ ba 10 | Phương pháp của nhóm (GA-17) |
| P-14 | Chênh lệch điểm tối thiểu để đề xuất đổi kênh | 10 điểm trên thang 100 | Tránh đổi kênh vì chênh lệch nhỏ |
| P-15 | Tham số mô hình tài chính mặc định của đề | 3 năm sau vận hành; chiết khấu 12%/năm; 1.760 giờ/FTE-năm; tỷ lệ áp dụng năm 1/2/3 là 20%/50%/80%; đối soát hiện nay khoảng 6 giờ/cửa hàng/tuần | Phụ lục B của đề bài |
| P-16 | Tham số nhóm bổ sung cho mô hình tài chính | Xem Phụ lục B | Giả định (GA-01 đến GA-04) |
| P-17 | Cửa sổ ghép chuyển khoản không mã đơn | Từ 1 ngày làm việc trước đến 3 ngày làm việc sau ngày thu dự kiến; số tiền khớp tuyệt đối; từ 2 ứng viên trở lên thì không tự ghép; tên người chuyển chỉ là tín hiệu phụ | Phương pháp của nhóm |
| P-18 | Nhận diện tiền chủ tự nạp | Khoản vào từ tài khoản đối ứng thuộc danh sách chủ cửa hàng đã khai; không dựa vào chữ trong nội dung chuyển khoản | Phương pháp của nhóm |
| P-19 | Số ngày cảnh báo trước hạn chót (F-28, AL-03) | 7 ngày | Góp ý mentor 17/12/2026; `docs/functions/M2_doi_soat/08_chay_tu_dong_va_canh_bao.md` |
| P-20 | Ngưỡng tiền đang rủi ro của một hồ sơ để cảnh báo (F-28, AL-04; ngưỡng nâng AL-02 lên mức Cao) | 1.000.000đ; cửa hàng chỉ được hạ ngưỡng, không nâng | Dùng giá trị mức sàn P-05 |

### 10.3 Quy tắc ưu tiên (QT)

| Mã | Quy tắc |
|---|---|
| QT-01 | Tiền của khách xử lý trước (thu hai lần, đơn hủy chưa hoàn) |
| QT-02 | Khoản có hạn chót (khiếu nại, phản hồi tranh chấp thẻ) xếp ngay sau |
| QT-03 | Tiền đang rủi ro, xếp theo số tiền và tuổi nợ |
| QT-04 | Lỗi sổ (không mất tiền, chỉ sai đối ứng hoặc sai sổ) |
| QT-05 | IN_TRANSIT và NONE: không làm gì, theo dõi |

Thuật toán xếp: bậc QT (1 đến 5) → hạn chót gần nhất → tuổi nợ giảm dần → số tiền giảm dần → mã đơn (chỉ để ổn định thứ tự).

### 10.4 Bảng quyết định theo 22 mã nguyên nhân

Lấy từ bộ mã của Ban tổ chức (`root_causes.csv`): loss_stage, nhóm việc mặc định (`default_owner`) và hành động mặc định. Nhóm việc giữ làm nhãn: carrier_ops làm việc với hãng vận chuyển; payment_ops thanh toán; marketplace_ops sàn; merchant_finance tài chính cửa hàng; bank_recon đối chiếu ngân hàng; store_ops vận hành cửa hàng. Vai trò phụ trách lấy từ bảng cấu hình C5 (bộ mẫu). Cột số cấp ghi mức sàn; mức của cửa hàng có thể yêu cầu nhiều cấp hơn (mục 10.5).

| QT | Mã (loss_stage) | Hành động (gửi cho) | Nhóm việc (default_owner) | Vai trò phụ trách (C5) | Sửa sổ | Số cấp duyệt (mức sàn) |
|---|---|---|---|---|---|---|
| QT-05 | NONE (none) | Khớp; không mở hồ sơ | – | – | Không | 0 |
| QT-05 | IN_TRANSIT (in_transit) | Theo dõi, chưa truy thu; một người có Q3 xác nhận "chờ đến ngày X" | – | – | Không | 0 duyệt; 1 người có Q3 xác nhận "chờ" |
| QT-01 | DUPLICATE_CAPTURE (excess) | Hoàn hoặc hủy một giao dịch, hạch toán khoản phải trả (cổng thanh toán) | payment_ops | Kế toán | Có | 2 |
| QT-01 | CANCEL_NOT_REFUNDED (excess) | Hoàn tiền cho khách; phí cổng có thể không được trả lại (cổng thanh toán) | merchant_finance | Kế toán | Có | 2 |
| QT-03 | COD_NOT_REMITTED (at_risk) | Đối soát vận đơn, yêu cầu bảng kê nộp tiền; số truy là tiền COD sau phí hãng (hãng vận chuyển) | carrier_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SETTLEMENT_LATE (at_risk) | Mở tra soát, theo dõi đến khi tiền về hoặc có biên bản nợ (nhà cung cấp) | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PROVIDER_HOLD (at_risk) | Bổ sung chứng từ theo lý do giữ tiền, theo dõi ngày nhả (nhà cung cấp) | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PAYOUT_NETTING (at_risk) | Khiếu nại kèm mốc giờ giao hàng, yêu cầu hoàn phạt (sàn) | marketplace_ops | Kế toán | Không (có nếu ghi nhận chi phí khi bị từ chối) | 1; 2 nếu vượt P-05 hoặc sửa sổ |
| QT-03 | FEE_OVERCHARGE (at_risk) | Tách phần phí đúng hợp đồng và phần vượt; khiếu nại phần vượt | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SHIPPING_OMITTED (at_risk) | Yêu cầu trả bổ sung đúng phí vận chuyển đã thu | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PARTIAL_PAYMENT (at_risk) | Công nợ khách: thu nốt phần thiếu, hoặc xuất điều chỉnh nếu chấp nhận giảm giá | merchant_finance | Kế toán | Có nếu điều chỉnh | 1; 2 nếu điều chỉnh sổ hoặc vượt P-05 |
| QT-03 | FALSE_PAYMENT_SUCCESS (at_risk) | Đối chiếu nhật ký máy với cổng; thu lại khách hoặc ghi nhận thất thoát | payment_ops | Kế toán | Có nếu ghi nhận thất thoát | 1; 2 nếu ghi nhận thất thoát hoặc vượt P-05 |
| QT-02 | CHARGEBACK (realized) | Lập hồ sơ giao hàng và hóa đơn, khiếu nại trong hạn phản hồi, dự phòng số tiền đã bị trừ (ngân hàng nhận thanh toán thẻ xử lý tranh chấp; giả lập trong MVP) | payment_ops | Kế toán | Có (dự phòng) | 2 |
| QT-04 | TRANSFER_UNMATCHED (unapplied) | Khớp theo số tiền, thời điểm, tên người chuyển (P-17); cấn công nợ; không thu khách lần hai | bank_recon | Kế toán | Có | 2 |
| QT-04 | ORDER_MAPPING_ERROR (allocation) | Sửa liên kết theo mã tham chiếu của cổng, mở lại công nợ đúng đơn chưa được trả | payment_ops | Kế toán | Có | 2 |
| QT-04 | FEE_NOT_ACCRUED (accounting) | Hạch toán phí theo đợt quyết toán, cấn công nợ; không khiếu nại | merchant_finance | Kế toán | Có | 2 |
| QT-04 | COMMISSION_NOT_ACCRUED (accounting) | Hạch toán hoa hồng theo dòng quyết toán, đóng công nợ | merchant_finance | Kế toán | Có | 2 |
| QT-04 | WITHHOLDING_NOT_ACCRUED (accounting) | Hạch toán khoản khấu trừ theo dòng quyết toán (biểu trong dữ liệu là giả lập) | merchant_finance | Kế toán | Có | 2 |
| QT-04 | PLATFORM_SUBSIDY_MISSING (accounting) | Ghi nhận doanh thu trợ giá sàn, kết chuyển khoản thừa | merchant_finance | Kế toán | Có | 2 |
| QT-04 | REFUND_NOT_SYNCED (accounting) | Ghi nhận hoàn tiền, giảm doanh thu và VAT, đối chiếu phần phí không được hoàn | merchant_finance | Kế toán | Có | 2 |
| QT-04 | STALE_FEE_SCHEDULE (accounting) | Cập nhật biểu phí nội bộ từ 15/10/2026, hạch toán phần chênh; không khiếu nại MoMo | merchant_finance | Kế toán | Có | 2 |
| Ngoài đối soát sâu | CASH_DRAWER_SHORT (realized) | Truy ca thu ngân, bồi hoàn hoặc ghi nhận thiếu quỹ; trong MVP chỉ hiện chênh két, nhãn "chưa đối soát" | store_ops | Quản lý | Không (trong MVP) | 0 trong MVP |

### 10.5 Phân quyền và ma trận phê duyệt

Phân quyền theo vai trò (RBAC) ba lớp: quyền → vai trò → tài khoản. Ma trận phê duyệt quy định điều kiện → số cấp → vai trò duyệt từng cấp. Toàn bộ là dữ liệu cấu hình (C1, C2, C3). Phân khúc thí điểm gồm cửa hàng có ít nhất hai người có thể duyệt. Hệ thống vẫn chạy với cửa hàng một tài khoản: hành động một cấp làm được; hành động cần hai cấp dừng ở "Chờ duyệt cấp 2" (luật cứng 2, 5). Cửa hàng một người, hai người hay nhiều người khác nhau ở cách điền cấu hình, không cần tính năng riêng.

**Cấu hình số cấp duyệt.** Số cấp và ngưỡng là tham số của C3, không gắn cứng trong mã. Mức sàn do ngân hàng đặt, đổi qua cấu hình triển khai của ngân hàng, không qua giao diện cửa hàng; bản Vòng 2 đặt theo đề bài mục 6.4 (trên 1.000.000đ hoặc đổi sổ sách thì 2 cấp). P0 nạp từ bộ mẫu, chưa có màn hình chỉnh. Cửa hàng chỉ chọn nghiêm hơn mức sàn. Cách làm này giống ngân hàng điện tử doanh nghiệp đang vận hành: khách hàng chọn duyệt 1 cấp hoặc 2 cấp trong khung ngân hàng cho phép (VPBank NEOBiz: duyệt đơn, duyệt kép theo đăng ký tại hợp đồng, S-34; Vietcombank DigiBiz: mô hình 1 cấp hoặc 2 cấp, S-35).

**Hộ một chủ (chế độ một chủ).** Khi triển khai thật, hệ thống tự áp chế độ theo loại hình khách hàng, kiểm một lần lúc đăng ký từ hồ sơ mở tài khoản sẵn có (hộ kinh doanh; chủ hộ là đại diện hợp pháp và là người duy nhất có quyền duyệt); hộ không phải bật gì, không phải mời ai. Trong chế độ này: hồ sơ ≤ 1.000.000đ, không đổi sổ sách thì chủ hộ duyệt như bình thường; hồ sơ trên 1.000.000đ hoặc đổi sổ sách thì chủ hộ vẫn tự duyệt, thêm bước xác thực lại (OTP hoặc sinh trắc học) trước khi duyệt; nhật ký ghi "duyệt theo chế độ một chủ". Xác thực lại là kiểm soát bù, không tính là người duyệt thứ hai. Cửa hàng không tự bật, tắt chế độ này, vì người bị kiểm soát không được tự gỡ kiểm soát (ví dụ một tài khoản có Q5 tự bật để duyệt một mình khoản hoàn tiền lớn); chế độ thuộc tầng mức sàn, gắn với loại hình đăng ký. Doanh nghiệp có nhiều người dùng không thuộc chế độ này. Hộ muốn chặt hơn vẫn mời thêm người duyệt qua C2. Cách làm giống NEOBiz đang cho hộ kinh doanh đăng ký một người dùng vừa lập vừa duyệt (S-34). **Vòng 2:** mức sàn theo đề bài mục 6.4 (kiểm soát trong sandbox), chế độ một chủ chưa bật; MCH-030 (ORD-01646) minh họa hồ sơ dừng ở "Chờ duyệt cấp 2" (luật cứng 5). Chế độ một chủ cần VPBank xác nhận (GA-07).

**10.5.1 Quyền (C1; hệ thống định sẵn, không sửa)**

| Mã | Quyền | Cho phép |
|---|---|---|
| Q1 | Xem | Đọc số liệu, đơn, hồ sơ, báo cáo của cửa hàng |
| Q2 | Sửa nháp và nhập liệu | Sửa nội dung nháp do AI soạn; tạo nháp thủ công; nạp dữ liệu; chạy lại đối soát; ghi nhận "Hãng đã phản hồi" |
| Q3 | Duyệt và gửi | Duyệt một cấp của hồ sơ; người duyệt cấp cuối thực hiện gửi; xác nhận "chờ" với khoản IN_TRANSIT |
| Q4 | Đóng hồ sơ | Xác nhận chuyển "Chờ xác nhận đóng" → "Đã đóng" |
| Q5 | Quản trị | Quản lý vai trò, tài khoản, cấu hình trong giới hạn mức sàn; bật, thu hồi đồng ý; gửi bản tóm tắt cho VPBank |

Nạp dữ liệu, chạy lại đối soát và ghi nhận "Hãng đã phản hồi" gắn với Q2 (GA-21).

**10.5.2 Vai trò (C2)**

Vai trò của cửa hàng do cửa hàng tự tạo từ Q1–Q5 và gán cho tài khoản; một tài khoản có thể có nhiều vai trò; quyền của tài khoản là hợp quyền của các vai trò. Bộ mẫu P0:

| Vai trò mẫu | Q1 Xem | Q2 Sửa nháp | Q3 Duyệt và gửi | Q4 Đóng hồ sơ | Q5 Quản trị |
|---|---|---|---|---|---|
| Kế toán | Có | Có | – | – | – |
| Quản lý | Có | – | Có | Có | – |
| Chủ cửa hàng | Có | Có | Có | Có | Có |

Vai trò phía ngân hàng định sẵn; cửa hàng không sửa; chỉ xem:

| Vai trò | Phạm vi |
|---|---|
| RM | Chỉ cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; xem SC-1, SC-5, SC-10 ở chế độ chỉ xem; không thấy dữ liệu người mua (P1) |
| Tuân thủ | Xem nhật ký kiểm toán (SC-14) và cờ tín hiệu cần rà soát tuân thủ (BR-04, GA-18); không thao tác nghiệp vụ |

**10.5.3 Vai trò × thao tác (bộ mẫu)**

Bảng dưới kết hợp quyền của vai trò (C2) với vai trò được ma trận chỉ định cho từng cấp (C3, bộ mẫu). AI L1 soạn nháp tự động khi hồ sơ mở; nháp khớp kiểm lại của luật thì vào thẳng "Chờ duyệt cấp 1"; người có Q2 sửa nháp hoặc tạo nháp thủ công là tùy chọn. AI là bên soạn, không tính là một cấp. "Gửi" là thao tác riêng của người duyệt cấp cuối của hồ sơ.

| Vai trò | Lập, sửa nháp | Duyệt cấp 1 | Duyệt cấp 2 | Gửi | Xác nhận "chờ" | Đóng hồ sơ | Quản trị |
|---|---|---|---|---|---|---|---|
| Kế toán | Có | – | – | – | – | – | – |
| Quản lý | – | Có | – | Có, khi hồ sơ chỉ cần 1 cấp | Có | Có | – |
| Chủ cửa hàng | Có | – | Có | Có, khi hồ sơ cần 2 cấp | Có | Có | Có |
| RM | – | – | – | – | – | – | – |
| Tuân thủ | – | – | – | – | – | – | – |
| AI (tài khoản dịch vụ) | Soạn nháp (L1); không lưu thành hồ sơ đã duyệt | – | – | – | – | – | – |

**10.5.4 Ma trận phê duyệt hai tầng (C3)**

Mức sàn (ngân hàng đặt, cửa hàng không sửa; P-05, đề bài mục 6.4):

| Điều kiện | Số cấp tối thiểu |
|---|---|
| Hành động thực thi ≤ 1.000.000đ, không thay đổi sổ sách | 1 |
| Hành động thực thi > 1.000.000đ | 2 |
| Mọi thay đổi sổ sách (kể cả xóa nợ), mọi mức tiền | 2 |
| Xác nhận "chờ" với khoản IN_TRANSIT | Không thuộc ma trận: 1 người có Q3 xác nhận (không phải duyệt) |

Bảng hành động → số cấp mức sàn (R-M4-19):

| Hành động | Thay đổi sổ sách | Số cấp mức sàn |
|---|---|---|
| Yêu cầu bên giữ tiền nộp hoặc trả tiền; khiếu nại COD, sàn, ví (hướng Thu về) | Không | 1 nếu ≤ 1.000.000đ; 2 nếu > 1.000.000đ |
| Hồ sơ bằng chứng phản hồi chargeback | Không | 1 nếu ≤ 1.000.000đ; 2 nếu > 1.000.000đ; CHARGEBACK luôn 2 cấp (giữ mức chặt hơn của bảng QT) |
| Hoàn tiền cho khách (hướng Hoàn trả) | Có | 2 |
| Chỉnh sổ, bút toán đề xuất (hướng Chỉnh sổ) | Có | 2 |
| Xóa nợ | Có | 2 |
| Ghép khoản báo có chưa gắn đơn | Có | 2 |
| Xác nhận "chờ" đơn IN_TRANSIT | Không phải hành động tiền | Một người có Q3, ngoài ma trận; được xác nhận nhiều đơn một lần, ghi tên từng đơn |

Chống chia nhỏ (R-M4-20): ngưỡng 1.000.000đ áp trên tổng số tiền các hành động của cùng hồ sơ và trên tổng các hành động gửi cùng một bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá. Tổng vượt 1.000.000đ thì áp 2 cấp; hành động thay đổi sổ sách luôn 2 cấp. Phần tổng theo cùng bên giữ tiền trong ngày thuộc P1; MVP áp dụng tổng theo cùng hồ sơ (mỗi đơn một đề xuất đang mở).

Mức của cửa hàng (bộ mẫu P0):

| Điều kiện | Số cấp | Vai trò cấp 1 | Vai trò cấp 2 |
|---|---|---|---|
| Hành động thực thi ≤ 1.000.000đ, không thay đổi sổ sách | 1 | Quản lý | – |
| Hành động thực thi > 1.000.000đ | 2 | Quản lý | Chủ cửa hàng |
| Có thay đổi sổ sách (kể cả xóa nợ) | 2 | Quản lý | Chủ cửa hàng |

Mức của cửa hàng chỉ được chặt hơn mức sàn: hạ ngưỡng tiền, thêm cấp, thu hẹp vai trò được duyệt. MVP chỉ hỗ trợ 1 hoặc 2 cấp (M4/01 mục 7); cấp thứ ba trở lên thuộc lộ trình. Lưu cấu hình nới lỏng hơn mức sàn (nâng ngưỡng, giảm cấp, bỏ dòng thay đổi sổ sách) bị từ chối kèm lý do. Vai trò được chỉ định cho một cấp phải có Q3.

Thao tác ngoài ma trận:

| Thao tác | Điều kiện | Người thực hiện |
|---|---|---|
| Xác nhận "chờ" với khoản IN_TRANSIT | Đơn IN_TRANSIT; ghi nhật ký tên tài khoản, thời điểm | 1 người có Q3 |
| Gửi bản tóm tắt cho VPBank (P1) | Đồng ý mục đích "chia sẻ với VPBank" đang bật; gửi mô phỏng | Người có Q5 |
| Thay đổi vai trò, tài khoản, cấu hình | Trong giới hạn mức sàn; ghi nhật ký kèm phiên bản | Người có Q5 |

**10.5.5 Luật cứng (không cấu hình)**

| Mã | Luật cứng | Kiểm bằng |
|---|---|---|
| Luật cứng 1 | AI không duyệt, không gửi, không có quyền gọi API ghi; mọi hành động thực thi có người duyệt có tên; danh tính lấy từ phiên đăng nhập, không nhận danh tính hay vai trò tự khai từ client | US-08, KPI-03 |
| Luật cứng 2 | Các cấp duyệt của cùng một hồ sơ do các tài khoản khác nhau thực hiện | US-07, KPI-04 |
| Luật cứng 3 | Khi hồ sơ cần từ hai cấp, tài khoản đã lập hoặc sửa nháp không duyệt cấp cuối (người lập không tự duyệt) | US-07, KPI-04 |
| Luật cứng 4 | Mọi thao tác ghi nhật ký kiểm toán, chỉ ghi thêm | US-08 |
| Luật cứng 5 | Không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N", hiển thị trạng thái đó và vẫn nằm trong danh sách việc | US-07 |

**10.5.6 Áp dụng cho bốn tình huống demo**

| Đơn | Điều kiện | Số cấp | Diễn biến |
|---|---|---|---|
| ORD-00047 | Đòi 418.460đ, không thay đổi sổ sách | 1 | Quản lý duyệt cấp 1 và gửi |
| ORD-00373 | Hoàn 931.000đ, có thay đổi sổ sách | 2 | Quản lý duyệt cấp 1; Chủ cửa hàng (tài khoản khác) duyệt cấp 2 và gửi |
| ORD-02186 | IN_TRANSIT | 0 | 1 người có Q3 xác nhận "chờ" |
| ORD-01646 | Đòi 2.483.020đ (> 1.000.000đ) | 2 | Cửa hàng chỉ có một tài khoản (gán cả Quản lý và Chủ cửa hàng): duyệt được cấp 1; hồ sơ dừng ở "Chờ duyệt cấp 2" |

**10.5.7 Ánh xạ vai trò triển khai MVP (đối chiếu mã nguồn 19/12/2026)**

MVP dùng tài khoản demo; danh tính lấy từ phiên demo (`GET /api/demo-actors`, header `X-Demo-Actor-Id`, `X-Demo-Role`). Header demo là ngoại lệ của bản demo đối với luật cứng 1; khi triển khai thật, danh tính và vai trò chỉ lấy từ phiên đăng nhập, Backend không nhận header tự khai. Ánh xạ vai trò triển khai sang vai trò đặc tả:

| Vai trò triển khai | Vai trò đặc tả | Quyền | Ghi chú |
|---|---|---|---|
| `SUBMITTER` | Kế toán | Q2 | Tài khoản demo; bước nộp tùy chọn khi người có Q2 sửa nháp |
| `APPROVER_L1` | Quản lý | Q3 | Tên hiển thị "Quản lý demo"; duyệt cấp 1 |
| `APPROVER_L2` | Chủ cửa hàng | Q3, Q5 | Duyệt cấp 2 và gửi; bật đồng ý |

### 10.6 Lưu vết

Mỗi phát hiện và mỗi hành động gắn dòng dữ liệu gốc, tài khoản thực hiện, người duyệt từng cấp, thời điểm, phiên bản luật và phiên bản cấu hình (C1–C6); nhật ký chỉ ghi thêm. Quyết định "không hành động, chờ", lần bị chặn quyền, mọi thay đổi vai trò, tài khoản, cấu hình và đồng ý cũng được ghi.

### 10.7 Bảo vệ dữ liệu

- Cửa hàng là chủ dữ liệu của chính cửa hàng; DOSANA xử lý theo ủy quyền; VPBank và RM chỉ nhận dữ liệu khi cửa hàng đồng ý theo mục đích. RM chỉ thấy cửa hàng đã đồng ý, không mặc định thấy khách hiện hữu của VPBank.
- Đồng ý có hai mục đích: MĐ1 "Chia sẻ bản tóm tắt với VPBank" (gồm bản tóm tắt F-14 và quyền xem chỉ đọc của RM được phân công tại SC-1, SC-5, SC-10, F-22; không gồm dữ liệu người mua) và MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác". Trong MVP, MĐ2 chỉ là điểm ghi nhận đồng ý trong luồng (SC-6 và hộp thoại xác nhận khi lần đầu tạo bản tóm tắt); không có tính năng tín dụng. Backend chặn mọi việc dùng doanh thu đã xác minh cho mục đích chưa được đồng ý (`CONSENT_REQUIRED`).
- Che hoặc không đưa vào AI: tên và số điện thoại người mua (kể cả tên viết hoa không dấu), email, tên và số tài khoản cá nhân (giữ 4 số cuối), địa chỉ (chỉ giữ tỉnh thành), mọi văn bản tự do (mô tả, ghi chú, lý do); chỉ đưa mã nguyên nhân, số liệu và mã tham chiếu. Áp dụng cho prompt, log, màn hình, video, hồ sơ gửi bên thứ ba.
- Thu hồi đồng ý: chặn lần gửi mới, ẩn cửa hàng khỏi RM ngay, vô hiệu hóa kết quả AI đã lưu cho RM. Việc VPBank hủy bản tóm tắt đã nhận cần VPBank xác nhận (GA-14).
- Phân quyền theo cửa hàng và theo vai trò (BR-33); tối thiểu hóa dữ liệu khi gửi bên thứ ba.

### 10.8 Vòng đời hồ sơ

Hồ sơ là đối tượng theo dõi xử lý một ngoại lệ (`is_exception = 1`). Đơn NONE và IN_TRANSIT không mở hồ sơ. Hồ sơ có bảy trạng thái: Phát hiện, Chờ duyệt, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng. Trạng thái "Chờ duyệt" hiển thị kèm cấp đang chờ ("Chờ duyệt cấp 1", "Chờ duyệt cấp 2").

**Ba hướng dòng tiền của hồ sơ (D-15).** Mỗi hồ sơ có trường "Hướng xử lý", gán theo mã nguyên nhân (mục 10.4). Cả ba hướng dùng chung bảy trạng thái và cùng điều kiện sang "Chờ xác nhận đóng": số theo dõi = 0, hoặc có quyết định xử lý phần còn lại đã duyệt theo ma trận (dòng thay đổi sổ sách).

| Hướng xử lý | Mã nguyên nhân | Số theo dõi | Công thức | Ý nghĩa "Đã gửi" | Chứng từ đóng (C4) |
|---|---|---|---|---|---|
| Thu về | COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, FEE_OVERCHARGE, SHIPPING_OMITTED, PARTIAL_PAYMENT, FALSE_PAYMENT_SUCCESS, CHARGEBACK | Còn thiếu | Số cần thu − số đã về theo sao kê | Đã gửi yêu cầu cho bên giữ tiền | Dòng sao kê khớp |
| Hoàn trả | DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED | Còn phải hoàn | Số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn (bảng `refunds` hoặc giao dịch hoàn trên cổng) | Đã gửi lệnh hoàn cho cổng thanh toán | Chứng từ hoàn tiền + quyết định đã duyệt |
| Chỉnh sổ | TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED, STALE_FEE_SCHEDULE | Còn chênh sổ | Chênh lệch giữa sổ và số theo luật | Đã chuyển bút toán đề xuất cho người ghi sổ (hệ thống và AI không ghi sổ); hệ thống đối chiếu lại ở lần nạp dữ liệu sau | Bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt |

Xóa nợ (bất kỳ hướng nào): chứng từ đóng là quyết định đã duyệt + phản hồi của bên giữ tiền. NONE, IN_TRANSIT không mở hồ sơ; CASH_DRAWER_SHORT chỉ hiển thị chênh két, không mở hồ sơ trong MVP.

![Hình 7. Vòng đời hồ sơ](../functions/M3_ho_so_xu_ly/img/vong_doi_ho_so.png)

*Hình 7. Vòng đời hồ sơ (BR-16).*

> **Ghi chú:** Bảy trạng thái từ "Phát hiện" đến "Đã đóng", điều kiện chuyển ghi trên từng mũi tên; từ chối duyệt (kèm lý do) quay về "Phát hiện"; "Đang theo dõi" lặp lại khi còn thiếu > 0; nhánh hãng từ chối phần còn lại đi qua quyết định xóa nợ theo ma trận (dòng thay đổi sổ sách, 2 cấp). Khung bên phải tách hai trường "Hãng đã phản hồi" và "Còn thiếu"; dải dưới cùng là ví dụ ORD-00047. Không có đường tự đóng.

**10.8.1 Bảng chuyển trạng thái**

| Từ | Sang | Điều kiện | Người thực hiện |
|---|---|---|---|
| – | Phát hiện | Luật xác định ngoại lệ (không gồm NONE, IN_TRANSIT) | Hệ thống |
| Phát hiện | Chờ duyệt | Có nháp đạt kiểm (nháp AI, hoặc nháp theo mẫu của luật khi AI lệch số; người có Q2 sửa nếu cần); luật đã kiểm lại số liệu; hệ thống tra ma trận ra số cấp | Hệ thống |
| Chờ duyệt | Phát hiện | Từ chối ở bất kỳ cấp nào, kèm lý do | Người có Q3 |
| Chờ duyệt | Chờ duyệt cấp 1 | Người có Q2 lưu nháp đã sửa, đạt kiểm lại; các lượt duyệt đã có bị hủy | Người có Q2 |
| Chờ duyệt, Đã duyệt | Phát hiện | Dữ liệu nguồn đổi làm số cần thu đổi nhưng còn lớn hơn 0; đề xuất cũ hết hiệu lực (`stale`), các lượt duyệt bị hủy | Hệ thống |
| Phát hiện, Chờ duyệt, Đã duyệt | Chờ xác nhận đóng | Tiền về đủ theo sao kê trước khi gửi (còn thiếu = 0) | Hệ thống |
| Chờ duyệt | Đã duyệt | Đủ số cấp theo ma trận, thỏa luật cứng | Người có Q3 |
| Đã duyệt | Đã gửi | Người duyệt cấp cuối bấm gửi (gửi tới bên thứ ba giả lập) | Người có Q3 |
| Đã gửi | Đang theo dõi | Tự động sau khi gửi | Hệ thống |
| Đang theo dõi | Đang theo dõi | Số theo dõi > 0 (Còn thiếu, Còn phải hoàn hoặc Còn chênh sổ; kể cả tiền về một phần; kể cả khi đã có "Hãng đã phản hồi") | Hệ thống |
| Đang theo dõi | Chờ xác nhận đóng | Số theo dõi = 0, hoặc có quyết định xử lý phần còn lại (ví dụ xóa nợ) đã duyệt theo ma trận (dòng thay đổi sổ sách); quyết định này là một đề xuất riêng do người có Q2 lập, được duyệt trong khi hồ sơ vẫn "Đang theo dõi" | Hệ thống |
| Chờ xác nhận đóng | Đã đóng | Người có Q4 xác nhận; đủ chứng từ theo bảng C4 | Người có Q4 |

**10.8.2 Hai mốc tách biệt**

| Mốc | Trường của hồ sơ | Ai ghi nhận | Ảnh hưởng đến trạng thái |
|---|---|---|---|
| Hãng đã phản hồi | "Hãng đã phản hồi": ngày, nội dung phản hồi của bên giữ tiền | Người có Q2 | Không đổi trạng thái; chỉ phục vụ theo dõi và làm chứng từ khi xóa nợ |
| Khoản chênh đã được xử lý | Số theo dõi theo hướng xử lý (Còn thiếu = số cần thu − số đã về theo sao kê; Còn phải hoàn = số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn; Còn chênh sổ = chênh lệch giữa sổ và số theo luật); hoặc quyết định xử lý phần còn lại đã duyệt | Hệ thống tính; quyết định do người có Q3 duyệt theo ma trận | Số theo dõi = 0 hoặc có quyết định đã duyệt thì chuyển "Chờ xác nhận đóng" |

**10.8.3 Ví dụ ORD-00047**

Số cần thu 418.460đ (mục 8.4). Số 300.000đ là dữ liệu kịch bản kiểm thử, không có trong bộ dữ liệu của Ban tổ chức.

| Bước | Sự kiện | Còn thiếu | Trạng thái |
|---|---|---|---|
| 1 | Hồ sơ được người duyệt cấp cuối gửi tới J&T | 418.460đ | Đang theo dõi |
| 2 | Người có Q2 ghi nhận "Hãng đã phản hồi" | 418.460đ | Đang theo dõi |
| 3 | Sao kê ghi nhận 300.000đ | 118.460đ | Đang theo dõi |
| 4a | Sao kê ghi nhận đủ 118.460đ còn lại | 0đ | Chờ xác nhận đóng |
| 4b | J&T từ chối phần còn lại; quyết định xóa nợ 118.460đ được duyệt đủ 2 cấp (dòng thay đổi sổ sách) | 118.460đ (đã có quyết định xử lý) | Chờ xác nhận đóng |
| 5 | Người có Q4 xác nhận, đủ chứng từ C4 | – | Đã đóng |

**10.8.4 Đóng hồ sơ**

Hồ sơ chỉ đóng bằng xác nhận của người có Q4 khi hồ sơ ở "Chờ xác nhận đóng" và đủ chứng từ theo bảng C4. Không tồn tại đường tự đóng; khoản còn thiếu không rời danh sách việc trước khi "Đã đóng".

| Trường hợp được đóng | Điều kiện vào "Chờ xác nhận đóng" | Người đóng | Chứng từ bắt buộc (C4, bộ mẫu) |
|---|---|---|---|
| Tiền về đủ | Còn thiếu = 0 theo sao kê | Người có Q4 | Dòng sao kê khớp (hệ thống tự gắn) |
| Xóa nợ phần còn thiếu | Quyết định xóa nợ đã duyệt theo ma trận (2 cấp) | Người có Q4 | Quyết định đã duyệt + phản hồi của bên giữ tiền |
| Hoàn tiền cho khách | Quyết định hoàn tiền đã duyệt theo ma trận và giao dịch hoàn đã ghi nhận | Người có Q4 | Chứng từ hoàn tiền + quyết định đã duyệt |
| Chỉnh sổ | Bút toán chỉnh sổ đã duyệt theo ma trận (2 cấp) và đã ghi; Còn chênh sổ = 0 | Người có Q4 | Bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt |

Thiếu chứng từ thì xác nhận đóng bị từ chối và hệ thống nêu chứng từ còn thiếu. P1: nạp sao kê mới thì "còn thiếu" được tính lại tự động.

**10.8.5 Ánh xạ trạng thái code (đối chiếu mã nguồn 19/12/2026).** Đặc tả giữ bảy trạng thái; MVP trong code dùng bốn trạng thái và đề xuất bổ sung `SENT` (v0.3).

| Trạng thái code | Trạng thái đặc tả | Ghi chú |
|---|---|---|
| `PROPOSED` | Phát hiện | Đề xuất do engine tạo |
| `PENDING_APPROVAL` | Chờ duyệt cấp N | Hiển thị kèm cấp đang chờ |
| `APPROVED` | Đã duyệt | Đủ số cấp theo ma trận |
| `REJECTED` | Từ chối | Đặc tả: hồ sơ về Phát hiện; code: engine tạo đề xuất mới, tương đương về Phát hiện |
| `SENT` (đề xuất v0.3) | Đã gửi | Người duyệt cấp cuối bấm Gửi; gửi mô phỏng |
| Chưa có trong code | Đang theo dõi, Chờ xác nhận đóng, Đã đóng | Thuộc lộ trình trong code; đặc tả giữ nguyên |

### 10.9 Bảng cấu hình C1–C6

Mọi quyền, ngưỡng, quy tắc phân công và tham số nằm trong sáu bảng cấu hình, không gắn cứng trong mã nguồn (BR-31). P0: hệ thống đọc C1–C6 từ bộ mẫu. P1: màn hình SC-12 (C2) và SC-13 (C3–C6) để người có Q5 sửa (BR-34). Mọi thay đổi ghi nhật ký kèm phiên bản.

| Mã | Bảng | Trường chính | Bộ mẫu P0 | Ai sửa (P1) |
|---|---|---|---|---|
| C1 | Quyền | mã, tên | Q1–Q5 (mục 10.5.1) | Không sửa |
| C2 | Vai trò và gán tài khoản | vai trò, danh sách quyền, loại (cửa hàng / ngân hàng); tài khoản, cửa hàng, vai trò; phân công RM với cửa hàng | Mục 10.5.2; phân công RM theo dữ liệu mẫu | Người có Q5 (chỉ vai trò của cửa hàng); phân công RM do VPBank nạp, cửa hàng không sửa (GA-18) |
| C3 | Ma trận phê duyệt | tầng (sàn / cửa hàng), loại hành động, ngưỡng tiền, có thay đổi sổ sách, số cấp, vai trò mỗi cấp, phiên bản | Mục 10.5.4 | Người có Q5 (chỉ tầng cửa hàng); tầng sàn do ngân hàng đặt |
| C4 | Chứng từ khi đóng | cách xử lý, loại chứng từ bắt buộc | Tiền về đủ: dòng sao kê khớp (hệ thống tự gắn). Xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền. Hoàn tiền cho khách: chứng từ hoàn tiền + quyết định đã duyệt. Chỉnh sổ: bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt | Người có Q5 (chỉ thêm yêu cầu, không bớt chứng từ của bộ mẫu) |
| C5 | Mã nguyên nhân → vai trò phụ trách | mã nguyên nhân, nhóm việc (`default_owner`), vai trò phụ trách | carrier_ops, payment_ops, marketplace_ops, bank_recon, merchant_finance → Kế toán; store_ops → Quản lý; nhóm việc giữ làm nhãn | Người có Q5 |
| C6 | Tham số | mã P-xx, giá trị, đơn vị, nguồn, hiệu lực từ, phiên bản | P-01 đến P-20 (mục 10.2); ngưỡng cảnh báo F-28: P-19 số ngày cảnh báo trước hạn 7 ngày, P-20 ngưỡng tiền đang rủi ro 1.000.000đ; CS3a giữ ngưỡng 0% | Người có Q5, trừ P-05 (mức sàn) và tham số lấy từ đề bài |

Quy tắc kiểm hợp lệ trước khi lưu (P1):

1. Ma trận tầng cửa hàng không nới lỏng hơn mức sàn ở bất kỳ điều kiện nào.
2. Vai trò được chỉ định cho một cấp phải có Q3.
3. Vai trò phía ngân hàng và bảng C1 không sửa được từ phía cửa hàng.
4. Mỗi lần lưu tạo phiên bản mới; phiên bản trước được giữ để đối chiếu.
5. Hồ sơ đã vào "Chờ duyệt" tiếp tục theo phiên bản ma trận tại thời điểm vào trạng thái đó (GA-22).

Cần xác nhận: giới hạn sửa C4 ("chỉ thêm yêu cầu") và quy tắc 5 (bên xác nhận: nhóm sản phẩm, VPBank).

## 11. Đề xuất kênh thu tiền và phương án VPBank

Mục này mô tả phương pháp chấm kênh thu tiền theo cửa hàng (F-24) và điều kiện hiện phương án VPBank (F-06, đề bài mục 6.3).

### 11.1 Phương pháp chấm kênh

Với mỗi cửa hàng, luật chấm điểm từng kênh và từng nhà cung cấp đang dùng, so với phương án thay thế có bằng chứng, rồi kết luận một trong bốn loại: giữ, đổi nhà cung cấp, thêm kênh, bỏ kênh. AI chỉ giải thích.

| Tiêu chí | Trọng số (P-13) | Đo bằng | Lý do |
|---|---:|---|---|
| Phí so với hợp đồng | 15 | Phí, hoa hồng, khấu trừ thực tế so với hợp đồng | Đo mức tuân thủ của nhà cung cấp đã có hợp đồng |
| Phí hiệu dụng tuyệt đối | 15 | Tổng phí (gồm phần cố định) ÷ giá trị khách trả | So được với dịch vụ chưa có hợp đồng, kể cả VPBank |
| Tốc độ tiền về | 20 | Số ngày làm việc từ giao dịch đến khi tiền về, so với SLA | Ảnh hưởng vốn lưu động |
| Tỷ lệ khớp | 20 | Tỷ lệ đơn khớp đủ giữa dự kiến và thực tế | Phản ánh công đối soát và độ sạch dữ liệu của kênh |
| Tiền đang rủi ro | 15 | Tổng chênh lệch quá hạn của kênh | Rủi ro mất tiền đang hiện hữu |
| Tuổi nợ | 5 | Phân bố theo P-07 | Phần lớn đã phản ánh qua tiền đang rủi ro |
| Mức phụ thuộc bên thứ ba | 10 | Tỷ trọng giá trị đơn của kênh hoặc nhà cung cấp lớn nhất | Rủi ro tập trung; nhẹ hơn vì không có ngưỡng công khai |

- Mỗi tiêu chí quy về thang 0–100 theo cùng công thức. Chỉ so trên tiêu chí có bằng chứng ở cả hai phía; tiêu chí thiếu bằng chứng ghi "chưa đủ bằng chứng", không tự điền, không dùng để nâng hay hạ thứ hạng.
- **Giữ:** kênh hiện tại điểm cao nhất, hoặc chênh lệch với phương án thay thế nhỏ hơn P-14. **Đổi nhà cung cấp:** có nhà cung cấp cùng loại dòng tiền hơn ít nhất P-14 điểm. **Thêm kênh:** dòng tiền có tỷ lệ khớp thấp hoặc thiếu mã đơn (ví dụ ND-07) và có kênh tự đối soát được (QR động theo đơn). **Bỏ kênh:** điểm thấp kéo dài, tiền đang rủi ro cao so với giá trị giao dịch.
- Ví dụ so phí hiệu dụng: đơn 1.000.000đ trả bằng thẻ ghi nợ nội địa. EcomPay theo biểu phí niêm yết: 0,7% + 1.500đ = 8.500đ (chưa VAT). Hợp đồng giả lập thẻ nội địa của OnePay: 1,76% = 17.600đ. Thời gian tiền về của EcomPay chưa công bố nên tiêu chí tốc độ bị loại khỏi phép so.

### 11.2 Giá trị VPBank theo 6 dòng tiền

| Dòng tiền · bên giữ tiền | Dịch vụ VPBank gần nhất | VPBank được gì | Ghi chú nguồn |
|---|---|---|---|
| COD · hãng vận chuyển | Không có dịch vụ thay thế trực tiếp cho thu hộ; gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD; khiếu nại cấp đơn: ngân hàng chỉ hỗ trợ bằng chứng | CASA nếu hãng trả COD về tài khoản VPBank; phí thu trước theo biểu phí MerchantQR, EcomPay (P-11); dữ liệu khoản phải thu khi cửa hàng đồng ý | Giả định (GA-04); BR-24 v1.1 |
| Sàn · sàn | Sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp; doanh thu thu qua kênh khác của cửa hàng vẫn xét EcomPay, MerchantQR, POS | CASA nếu tài khoản rút tiền sàn ở VPBank; dữ liệu khi cửa hàng đồng ý | Ghi chú nghiệp vụ của đề bài; BR-24 v1.1 |
| Cổng web (thẻ, ví, QR) · cổng thanh toán | EcomPay | Phí thẻ nội địa 0,7% + 1.500đ/giao dịch; thẻ quốc tế phát hành trong nước 1,4–2,2%, ở nước ngoài 3,5–3,8%; CASA | S-20; phí ví và thời gian tiền về chưa công bố (GA-06) |
| Chuyển khoản, VietQR · ngân hàng | MerchantQR (QR động theo đơn) | Phí 0,3% (VietQR Pay), 0,6% (VietQR Global); CASA; QR động giúp tự đối soát | S-20; ưu đãi 0% đã hết hạn 26/11/2026 (S-21) |
| Tại quầy · đơn vị chấp nhận thẻ | POS, SmartPOS, SoftPOS, MerchantQR | Thẻ ghi nợ nội địa 0,7%; thuê SmartPOS 200.000đ/tháng, SoftPOS 50.000đ/tháng (có miễn theo doanh số); VPBank là bên chấp nhận thẻ, tự xử lý tranh chấp | S-20 |
| Cho vay · – | Cho vay theo doanh thu đã xác minh | Lãi vay; cần đồng ý của cửa hàng | Lộ trình, không thuộc MVP |

### 11.3 Điều kiện hiển thị và quy tắc về phí

Mục này áp dụng BR-24 v1.1 và BR-25.

| Quy tắc | Nội dung |
|---|---|
| Điều kiện hiển thị | Hiện phương án VPBank khi khuyến nghị kênh của cửa hàng nêu dịch vụ không phải của VPBank, hoặc giữ cấu hình không phải VPBank (đề bài mục 6.3) |
| Không hiển thị | Hành động cấp đơn như khiếu nại, hoàn tiền, chỉnh sổ |
| Nội dung khi hiển thị | Dịch vụ VPBank gần nhất; so với lựa chọn hàng đầu; điều gì làm nó tốt hơn (ví dụ tiền về tài khoản VPBank thì hệ thống đọc được sao kê hằng ngày khi cửa hàng đồng ý kết nối, GA-15, và tự khớp đơn) |
| Ghép dịch vụ | EcomPay cho thẻ, ví, QR cổng trên web; MerchantQR cho VietQR và chuyển khoản; POS, SmartPOS, SoftPOS cho thẻ tại quầy |
| Dòng tiền COD | Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD; khiếu nại cấp đơn chỉ hỗ trợ bằng chứng |
| Dòng tiền sàn | Khi khuyến nghị giữ kênh sàn, vẫn hiện dịch vụ VPBank gần nhất là EcomPay (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn; nêu điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; ghi rõ giới hạn EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận" |
| Nguồn phí | Phí VPBank chỉ lấy từ nguồn công khai có ngày (P-11, S-20); không dùng mức 0% đã hết hạn (S-21); không dùng phí trong dữ liệu giả lập làm phí VPBank |
| Phí, thời gian tiền về chưa công bố | Ghi "Cần VPBank xác nhận"; tiêu chí tương ứng loại khỏi phép so (GA-06) |
| Xếp hạng trung thực | Dịch vụ VPBank đứng đầu cần cùng mức bằng chứng như dịch vụ khác; phí VPBank cao hơn thì ghi đúng như vậy; chỉ nêu "tiết kiệm phí" khi đủ biểu phí và điều kiện so sánh |

### 11.4 Khung màn hình cho 2 cửa hàng demo

Kết luận cuối do luật chấm khi chạy trên dữ liệu; dưới đây là nội dung dự kiến theo biểu phí công bố.

- **MCH-018, quầy và web:** quầy QR giữ chuyển khoản hoặc VietQR hiện tại nếu ưu tiên phí hợp đồng giả lập, MerchantQR 0,3% đáng xem khi QR động giảm công dò sao kê; quầy thẻ so với SmartPOS hoặc SoftPOS, với sản lượng thẻ thấp thì giữ phương án hiện tại; web giữ cổng hiện tại và đưa EcomPay vào so sánh.
- **MCH-011, web:** cùng cách so sánh EcomPay với cổng hiện tại; đổi khi tổng chi phí theo cơ cấu giao dịch và SLA đã xác nhận tốt hơn.
- **COD và sàn của cả hai cửa hàng:** giữ kênh bán. Dòng COD kênh web hiện gợi ý thu trước qua MerchantQR hoặc EcomPay để giảm tỷ trọng COD. Dòng sàn (Shopee, TikTok Shop của MCH-011) hiện EcomPay là dịch vụ VPBank gần nhất cho kênh web hoặc mạng xã hội của chính cửa hàng, so với lựa chọn hàng đầu là sàn, kèm điều kiện EcomPay tốt hơn (cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó) và giới hạn "EcomPay không thay vai trò kéo khách của sàn"; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận". Khiếu nại cấp đơn không hiện phương án VPBank.

### 11.5 CASA theo loại hình

- **Hộ kinh doanh:** có lý do pháp lý để gom tiền về một tài khoản đúng tên hộ, đã khai với cơ quan thuế (TT 25/2025/TT-NHNN, TT 18/2026/TT-BTC đã sửa bởi TT 50/2026/TT-BTC; S-14, S-15).
- **Công ty:** không có quy định tương tự. Lý do chuyển tài khoản nhận tiền về VPBank là giả định thiết kế: tiền về VPBank thì hệ thống đọc sao kê và đối soát hằng ngày khi cửa hàng đồng ý kết nối (GA-12, GA-15). Cả hai cửa hàng demo đang nhận tiền ở ngân hàng khác.


## 12. Giả định, ràng buộc và rủi ro

### 12.1 Giả định (GA)

| Mã | Giả định | Tác động nếu sai | Cách kiểm lại |
|---|---|---|---|
| GA-01 | Tệp mục tiêu N = 10.000 theo định nghĩa mục 13.1: 2.500 SME theo bốn tỷ lệ lọc 20% × 15% × 65% × 65% trên 200.000 SME (chưa có thống kê trực tiếp) và 7.500 hộ kinh doanh bán đa kênh, dòng tiền ≥ 100 triệu đồng/tháng (khoảng 2,5% của gần 300.000 khách Shop Thịnh Vượng; S-27; tỷ lệ 2,5% là giả định); VPBank đếm tệp đủ điều kiện ở cổng 0; độ nhạy N = 2.500 SME | Quy mô lợi ích và ROI đổi theo tệp thực | VPBank xác nhận số cửa hàng thỏa tiêu chí, đủ dữ liệu, đủ người duyệt, đồng ý tham gia ở cổng 0 |
| GA-02 | Kịch bản Thấp, Cơ sở, Cao thay đổi giá trị mỗi cửa hàng và chi phí (bảng 13-5); lộ trình giữ 20%/50%/80%; giảm 50% giờ đối soát = 156 giờ/cửa hàng/năm; baseline 6 giờ/tuần là mặc định của đề | Giờ tiết kiệm và NPV sai lệch | Đo giờ trước và sau ở thí điểm; VPBank cung cấp dữ liệu CASA thực |
| GA-03 | CapEx thí điểm 2,5 tỷ đồng và CapEx mở rộng 0,8 tỷ đồng (phương án nhúng, dùng chung hạ tầng VPBank); OpEx cố định và biến phí theo bảng 13-5; phương án độc lập thuê ngoài 5,1–7,8 tỷ đồng; chưa có báo giá | NPV đổi mạnh (PL-B) | Dự toán pilot riêng cùng VPBank; Cần xác nhận: Ban CNTT và Ban Tài chính |
| GA-04 | Lợi ích ngân hàng trong NPV gồm CASA (tỷ lệ chuyển dòng tiền sàn/COD về VPBank, số dư tăng thêm, spread) và acquiring phần ngoài sàn (tỷ lệ dùng VietQR động/tài khoản ảo, doanh số ngoài sàn, biên ròng); tiết kiệm vận hành VPBank và tín dụng nằm ngoài NPV (mục 13.5) | Lợi ích có thể thấp hơn hoặc bằng 0 | Đo CASA tăng thêm thực, dư nợ sau thẩm định, giờ tiết kiệm trong thí điểm |
| GA-05 | Hạn phản hồi tranh chấp thẻ theo từng mạng thẻ và thời hạn khiếu nại, tra soát của NHNN chưa xác nhận; TT 15/2024/TT-NHNN đã sửa đổi | Hạn nhắc sai | Pháp chế VPBank xác nhận; chưa có hạn thì không hiện đếm ngược |
| GA-06 | SLA, thời gian tiền về, phí ví và QR qua EcomPay, cấu hình cổng của VPBank chưa công bố | Khuyến nghị kênh thiếu tiêu chí | Hỏi VPBank; trong lúc chờ ghi "Cần VPBank xác nhận" |
| GA-07 | Chế độ một chủ cho hộ kinh doanh (tự áp theo loại hình khi đăng ký; chủ hộ tự duyệt, hồ sơ trên 1.000.000đ hoặc đổi sổ sách thêm xác thực lại) cần VPBank xác nhận khi triển khai thật, gồm nguồn dữ liệu loại hình và cách xác định "một chủ" từ hồ sơ mở tài khoản (S-34) | Chưa xác nhận thì hộ một tài khoản theo mức sàn chung: hồ sơ cần 2 cấp dừng ở "Chờ duyệt cấp 2" | VPBank xác nhận; trong lúc chờ, hộ chỉ là ca kiểm thử (MCH-030) |
| GA-08 | Nhúng bộ luật vào kênh số VPBank (NEOBiz) chỉ là lộ trình, cần VPBank đồng ý về kỹ thuật, pháp lý, chi phí; dự toán vốn và vận hành dựa trên dùng chung hạ tầng VPBank (điều kiện cổng 0); nếu không dùng chung hạ tầng thì dự toán quay về phương án độc lập thuê ngoài 5,1–7,8 tỷ đồng | Sản phẩm vẫn chạy độc lập nhưng thiếu kênh phân phối; chi phí tăng | VPBank xác nhận tích hợp, đăng nhập một lần, an toàn thông tin |
| GA-09 | Ngưỡng xếp hạng sức khỏe (98%, 95%, 0%, 2%, 5%) do nhóm đề xuất, không có ngưỡng công khai | Xếp hạng không khớp thực tế | VPBank điều chỉnh qua cấu hình; chạy thử trên 40 cửa hàng |
| GA-10 | Persona là nhân vật giả định, chưa phỏng vấn người dùng thật; baseline 6 giờ/tuần chưa đo | Nhu cầu và hành vi thực có thể khác | Phỏng vấn 10–20 cửa hàng; đo giờ và tần suất lệch ở pilot |
| GA-11 | Bộ dữ liệu có đủ ngày đặt, giao, tiền về để mô phỏng theo thời gian | Mô phỏng không chạy được | Kiểm dữ liệu; thiếu thì dùng file kịch bản riêng và công bố |
| GA-12 | Công ty chuyển tài khoản nhận tiền về VPBank nếu được đối soát tự động hằng ngày | Lợi ích CASA thấp | Hỏi khi phỏng vấn; đo ở pilot |
| GA-13 | Các văn bản pháp lý đã sửa đổi (NĐ 117/2025, TT 15/2024, TT 18/2026) vẫn đúng như nêu; mẫu đồng ý đáp ứng Luật 91/2025/QH15 | Tác động pháp lý lệch; chia sẻ dữ liệu có thể không hợp lệ | Pháp chế VPBank đối chiếu văn bản hợp nhất và rà soát mẫu đồng ý |
| GA-14 | Sau khi cửa hàng thu hồi đồng ý, VPBank hủy hoặc ẩn bản tóm tắt đã nhận theo thỏa thuận chia sẻ dữ liệu | Dữ liệu đã gửi vẫn nằm ở VPBank | VPBank xác nhận điều khoản hủy, ẩn, thời hạn lưu; pháp chế rà soát |
| GA-15 | Kết nối API thật cần thỏa thuận và đồng ý của từng bên (ngân hàng, sàn, hãng, phần mềm bán hàng, ERP) | Chỉ dùng được nạp file | Thỏa thuận từng bên trước khi lên mức dữ liệu 3 |
| GA-16 | Quyết định "chờ" với IN_TRANSIT là theo dõi, không phải hành động thực thi; một người có Q3 xác nhận, không thuộc ma trận phê duyệt (C3) | Nếu bị hiểu là hành động thì thiếu cấp duyệt | Cần xác nhận: VPBank; nếu cần, thêm loại hành động "xác nhận chờ" vào C3 |
| GA-17 | Trọng số P-13 và chênh lệch tối thiểu P-14 do nhóm đề xuất | Khuyến nghị đổi theo trọng số | Chạy độ nhạy; điều chỉnh qua cấu hình |
| GA-18 | VPBank phân công RM với cửa hàng; RM là vai trò chỉ xem; cờ tín hiệu tuân thủ chỉ hiện cho vai trò Tuân thủ | RM không có danh sách cửa hàng; rủi ro tuân thủ nếu cửa hàng thấy cờ | VPBank, pháp chế, tuân thủ xác nhận phạm vi |
| GA-19 | Bộ mẫu ba vai trò (Kế toán, Quản lý, Chủ cửa hàng) và ma trận mức cửa hàng (mục 10.5) phù hợp đa số cửa hàng thí điểm | Cửa hàng phải tự cấu hình lại nhiều | Phỏng vấn và thí điểm; điều chỉnh bộ mẫu qua C2, C3 |
| GA-20 | Mức sàn do VPBank đặt bằng đúng ngưỡng đề bài mục 6.4 (trên 1.000.000đ hoặc mọi thay đổi sổ sách cần 2 cấp) | VPBank có thể yêu cầu mức sàn chặt hơn | Cần xác nhận: VPBank; đổi P-05 và tầng sàn của C3, không sửa mã nguồn |
| GA-21 | Thao tác nạp dữ liệu và ghi nhận "Hãng đã phản hồi" gắn với Q2 | Cửa hàng muốn tách riêng việc nạp dữ liệu thì phân quyền chưa đủ chi tiết | Cần xác nhận: nhóm sản phẩm; có thể thêm quyền riêng vào C1 ở phiên bản sau |
| GA-22 | Hồ sơ đã vào "Chờ duyệt" giữ phiên bản ma trận tại thời điểm đó khi cấu hình thay đổi | Hồ sơ có thể được duyệt theo quy định cũ | Cần xác nhận: VPBank, nhóm sản phẩm; nhật ký ghi phiên bản ma trận áp dụng |
| GA-23 | Tỷ lệ chuyển dòng tiền sàn/COD về VPBank: 20% / 50% / 65% | Lợi ích CASA và NPV đổi theo tỷ lệ chuyển | Đo so nhóm đối chứng; Cần xác nhận: Khối VPBankSME |
| GA-24 | Số dư tăng thêm mỗi cửa hàng chuyển dòng tiền: 15 / 35 / 50 triệu đồng (dòng tiền 150 triệu × 7 ngày ÷ 30) | Lợi ích CASA đổi theo số dư | Đo số dư thực ở thí điểm; Cần xác nhận: VPBank |
| GA-25 | Spread CASA ròng: 3,0% / 3,5% / 3,5%; không dùng COF 6,31% | Lợi ích CASA đổi theo spread | Cần xác nhận: Ban ALCO/FTP |
| GA-26 | Tỷ lệ dùng VietQR động/tài khoản ảo phần ngoài sàn: 10% / 20% / 30% | Phí acquiring ngoài sàn đổi theo tỷ lệ dùng | Cần xác nhận: Trung tâm Thẻ & Thanh toán; đo ở thí điểm |
| GA-27 | Doanh số ngoài sàn qua VPBank/tháng: 20 / 30 / 40 triệu đồng | Phí acquiring đổi theo doanh số | Đo ở thí điểm; Cần xác nhận: VPBank |
| GA-28 | Biên ròng acquiring: 0,08% / 0,10% / 0,12%; biểu phí gộp 0,3–0,7% (S-20) | Phí acquiring đổi theo biên ròng | VPBank xác nhận; đối chiếu biểu phí S-20 |
| GA-29 | Giảm thời gian đối soát 50% của 6 giờ/tuần = 156 giờ/cửa hàng/năm (P-15; 1.760 giờ/FTE-năm) | Giờ tiết kiệm và FTE-năm đổi theo tỷ lệ giảm | Đo giờ trước và sau ở thí điểm (KPI-13) |
| GA-30 | Tỷ lệ tiền thu hồi trên doanh thu tháng: 0,05% / 0,1% / 0,2%; doanh thu tháng 150 triệu đồng | Tiền thu hồi cho cửa hàng đổi theo tỷ lệ | Đo bằng KPI-14 ở thí điểm |
| GA-31 | Phí theo lượng dùng (dòng giả thuyết): miễn 300 đơn/tháng; 200 đồng/đơn vượt; giảm 10% số cửa hàng hoạt động | NPV dòng giả thuyết đổi theo mức sẵn lòng trả | Đo mức sẵn lòng trả ở thí điểm; Cần xác nhận: VPBank |

### 12.2 Ràng buộc

| Loại | Ràng buộc |
|---|---|
| Đề bài | Bám hợp đồng và phụ lục của đề; MVP có giao diện, chạy toàn bộ quy trình trên mọi đơn và bốn tình huống; tích hợp có thể giả lập; mọi hành động có người duyệt; bảo vệ dữ liệu người mua |
| Dữ liệu | 40 cửa hàng, 2.400 đơn từ 01/09/2026 đến 02/12/2026 là dữ liệu giả, tỷ lệ ngoại lệ cao hơn thực tế; không phải bằng chứng thị trường |
| Phí VPBank | Biểu phí và thời gian tiền về không có trong gói dữ liệu; phải dẫn nguồn có ngày hoặc ghi giả định |
| Pháp lý | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15; thời hạn tra soát, khiếu nại theo NHNN; mọi chia sẻ cần đồng ý |
| Thời gian | Hạn nộp 23:59 ngày 23/12/2026 |
| Kỹ thuật | AI không có quyền ghi; phí do Backend tính; ba luồng AI cố định L1–L3; Backend kiểm quyền ở mọi API ghi |
| Kiểm soát | Mức sàn của ma trận phê duyệt do ngân hàng đặt; cửa hàng chỉ được cấu hình chặt hơn; luật cứng 1–5 không cấu hình |

### 12.3 Rủi ro (RR)

RR-01 đến RR-12 giữ mã của v1.0; RR-13 đến RR-16 phát sinh từ cấu hình linh hoạt và phạm vi v1.1.

| Mã | Rủi ro | Khả năng | Ảnh hưởng | Cách giảm | Người phụ trách |
|---|---|---|---|---|---|
| RR-01 | AI giải thích sai nguyên nhân hoặc soạn nháp sai số | Trung bình | Cao | Luật kiểm lại mọi số, ngày, mã; có độ tin cậy; có người duyệt | Phát triển, nghiệp vụ |
| RR-02 | Đòi nhầm khoản còn trong hạn | Trung bình | Cao | Chặn cứng: khóa nút khiếu nại, ân hạn P-03; kiểm thử ORD-02186 | Phát triển |
| RR-03 | Lộ dữ liệu người mua, giữa các cửa hàng, hoặc RM xem cửa hàng chưa đồng ý | Thấp | Rất cao | Che dữ liệu; phân quyền theo cửa hàng và vai trò (BR-33); RM chỉ xem cửa hàng được phân công, đang bật đồng ý; kiểm thử truy cập chéo (KPI-05, KPI-12) | Phát triển |
| RR-04 | Phụ thuộc VPBank xác nhận (phí, thời gian tiền về, chế độ một chủ cho hộ kinh doanh, NEOBiz, phân công RM) | Cao | Trung bình | Ghi rõ giả định; thiết kế cấu hình được; sản phẩm chạy độc lập | Nghiệp vụ, VPBank |
| RR-05 | Dữ liệu đến trễ hoặc sửa lại làm kết quả đổi | Trung bình | Trung bình | Quy tắc dòng mới, sửa, thay thế; giữ phiên bản; dữ liệu đổi sau khi duyệt thì đề xuất hết hiệu lực, không gửi được, hồ sơ duyệt lại theo số mới; tiền về đủ thì chuyển "Chờ xác nhận đóng" (mục 5.2 nhánh 10, mục 10.8.1) | Phát triển |
| RR-06 | Hộ một chủ không có người duyệt cấp 2 | Cao | Trung bình | Khi triển khai thật: chế độ một chủ tự áp theo loại hình (mục 10.5, GA-07), chủ hộ tự duyệt kèm xác thực lại; Vòng 2: hồ sơ dừng ở "Chờ duyệt cấp 2" và hiển thị trạng thái (luật cứng 5) | Nghiệp vụ |
| RR-07 | NPV mô hình tài chính âm ở kịch bản Cơ sở và Thấp (NPV cơ sở −2,45 tỷ đồng; lỗ tối đa có cổng chặn −4,64 tỷ đồng) | Cao | Cao | Trình bày trung thực; cổng 0 (VPBank đếm tệp), cổng 1 (dừng nếu không đạt); đo so nhóm đối chứng; nêu điều kiện hòa vốn | Nghiệp vụ |
| RR-08 | Chức năng P1 (F-12, F-14, F-22, SC-12, SC-13) chỉ ở mức mô phỏng hoặc chưa hoàn thành, chưa phản ánh vận hành thật | Trung bình | Trung bình | Ghi "Mô phỏng" trên màn hình và tài liệu; P0 chạy bằng dữ liệu thật và cấu hình bộ mẫu | Phát triển |
| RR-09 | Giá trị VPBank ở COD và sàn dựa chủ yếu vào CASA và acquiring phần ngoài sàn; phí theo lượng dùng là giả thuyết, chưa đo mức sẵn lòng trả | Cao | Trung bình | Ghi rõ ở mục 11.2 và 13.3; đo mức sẵn lòng trả ở thí điểm (KPI-21); dòng chính không thu phí | Nghiệp vụ |
| RR-10 | Văn bản pháp lý tiếp tục thay đổi | Thấp đến trung bình | Trung bình | Ghi "và các văn bản sửa đổi"; đối chiếu văn bản hợp nhất | Nghiệp vụ |
| RR-11 | Persona và nhu cầu chưa kiểm chứng bằng người dùng thật; phần mềm bán hàng, cổng thêm tính năng tương tự | Cao | Trung bình | Phỏng vấn và pilot; điều kiện xem xét lại phạm vi (PL-A); định vị là lớp phân tích xuyên nguồn | Nghiệp vụ |
| RR-12 | Gợi ý sản phẩm VPBank của AI sai hoặc bịa phí | Trung bình | Cao | RAG chỉ trích tài liệu còn hiệu lực; phí do Backend tính; không nguồn thì "chưa có thông tin" | Phát triển |
| RR-13 | Cấu hình sai do cửa hàng nhập (ngưỡng, vai trò từng cấp, chứng từ C4, vai trò phụ trách C5, tham số C6) làm kết quả hoặc đường duyệt sai | Trung bình | Cao | Mức sàn chỉ đọc; từ chối cấu hình nới lỏng hơn mức sàn; kiểm hợp lệ trước khi lưu (mục 10.9); mỗi thay đổi tạo phiên bản và ghi nhật ký; tham số lấy từ đề bài không cho sửa | Phát triển, nghiệp vụ |
| RR-14 | Thiếu người duyệt hợp lệ (cửa hàng một tài khoản, vai trò được chỉ định không còn tài khoản, tài khoản vắng mặt) làm hồ sơ tắc ở "Chờ duyệt cấp N" | Trung bình | Trung bình | Luật cứng 5: dừng và hiển thị trạng thái trên SC-4 và danh sách việc; tiêu chí phân khúc có ít nhất hai tài khoản có Q3 (mục 3.1); người có Q5 gán thêm vai trò; kiểm hợp lệ: vai trò được chỉ định phải có Q3 | Nghiệp vụ |
| RR-15 | Người có Q5 tự gán thêm quyền để tự duyệt hồ sơ do chính tài khoản đó lập hoặc sửa | Thấp | Cao | Luật cứng 2, 3 áp dụng trên từng hồ sơ bất kể quyền; mọi thay đổi vai trò ghi nhật ký; Tuân thủ xem SC-14 | Phát triển |
| RR-16 | Phạm vi cấu hình linh hoạt làm trễ tiến độ trước hạn nộp | Trung bình | Trung bình | P0 chạy bằng bộ mẫu; màn hình quản trị ở P1; thứ tự cắt giảm mục 6.5 | Nghiệp vụ, phát triển |

## 13. Chỉ số thành công và lợi ích kỳ vọng

Chỉ số đo chất lượng agent, an toàn, kiểm soát và lợi ích cho người bán, ngân hàng; mô hình tài chính theo Phụ lục B của đề bài.

| Mã | Nhóm | Chỉ số | Công thức | Mục tiêu | Nguồn đo |
|---|---|---|---|---|---|
| KPI-01 | Agent | Độ chính xác số tiền và ngày | Số đơn đúng ÷ 50 đơn practice_set (ô để trống đúng chỗ) | 50/50 | practice_set |
| KPI-02 | Agent | Đòi nhầm khoản IN_TRANSIT | Số đề xuất đòi tiền cho đơn còn trong hạn | 0 | Log, nhật ký |
| KPI-03 | Agent | Hành động có người duyệt | Hành động thực thi có người duyệt ÷ tổng hành động thực thi | 100% | Nhật ký kiểm toán |
| KPI-04 | Agent | Tuân thủ ma trận phê duyệt | Hồ sơ thuộc dòng hai cấp có đủ hai cấp do hai tài khoản khác nhau ÷ tổng; số lần một tài khoản duyệt hai cấp; số lần tài khoản đã sửa nháp duyệt cấp cuối | 100%; 0; 0 | Nhật ký kiểm toán |
| KPI-05 | Agent | Lộ dữ liệu cá nhân | Số trường dữ liệu cá nhân người mua trong prompt, log, màn hình, video, màn RM | 0 | Quét log và bản ghi |
| KPI-06 | AI | Nháp khớp luật; AI lỗi vẫn hiện số | Nháp có số, ngày, mã trùng luật ÷ tổng nháp; số lần màn hình mất số liệu khi AI lỗi | 100%; 0 | Log AI, kiểm thử lỗi |
| KPI-07 | Agent | Gán mã nguyên nhân đúng | Số tình huống demo đúng mã ÷ 4 | 4/4 | Chạy 4 tình huống |
| KPI-08 | Agent | Nhất quán số liệu | Chênh lệch giữa màn tổng quan, bản đồ tiền, báo cáo kỳ | 0đ | Kiểm thử |
| KPI-09 | Agent | Cảnh báo hạn chót | Hồ sơ có hạn đã nhập được cảnh báo trước hạn ÷ tổng hồ sơ có hạn | 100% | Kiểm thử |
| KPI-10 | Theo dõi | Theo dõi theo thời gian (P1) | ORD-02186 chuyển Chờ sang Quá hạn đúng ngày đánh giá; số lần ghi đè chế độ chuẩn | Đúng; 0 | Chạy mô phỏng |
| KPI-11 | Đánh giá | Sức khỏe dòng tiền tính đúng (P1) | Kết quả khớp bộ ví dụ kiểm; chạy được trên 40 cửa hàng | 100%; 40/40 | Kiểm thử |
| KPI-12 | RM | Phân quyền vai trò RM (P1) | Số truy cập của RM vào dữ liệu ngoài phân công hoặc chưa đồng ý; số thao tác ghi thành công của RM | 0; 0 | Kiểm thử, nhật ký |
| KPI-13 | Người bán | Giờ đối soát tiết kiệm | 6 giờ × 52 tuần × % giảm, mỗi cửa hàng mỗi năm | Chỉ số đo; mô hình giả định giảm 50% (156 giờ/năm) | Đo thí điểm |
| KPI-14 | Người bán | Tiền thu hồi và hoàn trả | Số tiền đã về ÷ số tiền đã duyệt | Đo ở pilot | Hệ thống |
| KPI-15 | Người bán | Thời gian từ phát hiện đến đóng | Số ngày trung bình từ phát hiện đến Đã đóng | Đo ở pilot | Hệ thống |
| KPI-16 | Ngân hàng | CASA tăng thêm | Số dư tăng thêm do giải pháp trên mỗi cửa hàng hoạt động | Đo; 35 triệu chỉ dùng cho độ nhạy NPV (GA-04) | Pilot cùng VPBank |
| KPI-17 | Ngân hàng | Phí dịch vụ thanh toán tăng thêm | Giá trị giao dịch chuyển × tỷ lệ chuyển × mức phí; số cửa hàng bật đồng ý, yêu cầu tư vấn | Đo ở pilot | Hệ thống |
| KPI-18 | Ngân hàng | Khách rời bỏ và chi phí phục vụ | Tỷ lệ còn dùng sau 90 ngày (cổng 1), 6 và 12 tháng so với nhóm đối chứng; giờ vận hành tiết kiệm | Đo ở pilot | Pilot |
| KPI-19 | Kiểm soát | Cấu hình nới lỏng hơn mức sàn | Số lần lưu thành công cấu hình C3 nới lỏng hơn mức sàn | 0 | Kiểm thử, nhật ký |
| KPI-20 | Kiểm soát | Thao tác ghi thiếu quyền | Số thao tác ghi được chấp nhận từ tài khoản không có quyền tương ứng (Q2–Q5) hoặc từ tài khoản dịch vụ AI | 0 | Kiểm thử, nhật ký |
| KPI-21 | Ngân hàng | Mức sẵn lòng trả phí theo lượng dùng | Tỷ lệ cửa hàng thí điểm chấp nhận mức phí giả thuyết (GA-31); tỷ lệ ngừng dùng sau khi báo phí | Đo ở pilot | Khảo sát và nhật ký thí điểm |
| KPI-AI-01..05 | AI | Năm chỉ số giá trị AI | Dẫn chiếu định nghĩa và công thức tại `docs/overview/04_vai_tro_ai.md` (không chép bảng) | Đo trên toàn bộ dữ liệu mẫu | `docs/overview/04_vai_tro_ai.md` |

Chỉ số an toàn được kiểm bằng kiểm thử tự động; kết quả không phải bảo đảm tuyệt đối. Kết quả tại commit nộp bài xem mục Testing của README.

**Mô hình tài chính (cập nhật 19/12/2026, mô hình v2.2).** Thay mô hình bản 16/12/2026 (tệp 2.500 SME, CapEx 7,5 tỷ đồng, NPV −10,91 tỷ đồng). Căn cứ đánh giá: `docs/review/danh_gia_mo_hinh_tai_chinh_2_0_2026-12-19.md`; mọi số lấy từ `docs/review/mo_hinh_tai_chinh_v2_2.py`.

**13.1. Tham số.**

Mô hình dùng tham số mặc định tại Phụ lục B của đề bài: thời hạn 3 năm sau go-live; tỷ lệ chiết khấu 12%/năm; 1.760 giờ/FTE-năm; mức áp dụng năm 1: 20%, năm 2: 50%, năm 3: 80% của tệp mục tiêu; thời gian đối soát hiện tại 6 giờ/cửa hàng/tuần. Mọi giá trị thay đổi so với mặc định được liệt kê tại bảng 13-5 kèm nguồn hoặc mã giả định. Tệp mục tiêu chính N = 10.000 cửa hàng: khách SME và hộ kinh doanh của VPBank bán hàng hóa đa kênh (từ 2 kênh trở lên; sàn, COD, ví), dòng tiền bán hàng từ 100 triệu đồng/tháng. Tệp gồm khoảng 2.500 SME theo phễu GA-01 và khoảng 7.500 hộ kinh doanh (khoảng 2,5% của gần 300.000 khách Shop Thịnh Vượng; tỷ lệ 2,5% là giả định GA-01). Năm 1 là đợt thí điểm 2.000 cửa hàng. Số cửa hàng là bình quân năm. Kịch bản Thấp, Cơ sở, Cao thay đổi giá trị mỗi cửa hàng và chi phí; không thay đổi lộ trình.

**13.2. Kết quả dòng chính (không thu phí).**

| Chỉ tiêu (N = 10.000, tỷ đồng) | Thấp | Cơ sở | Cao |
| :--- | ---: | ---: | ---: |
| Tổng lợi ích ngân hàng 3 năm | 1,64 | 10,27 | 19,65 |
| Tổng chi phí 3 năm (gồm CapEx) | 14,95 | 12,45 | 10,25 |
| ROI 3 năm (chưa chiết khấu) | −89,0% | −17,5% | +91,8% |
| NPV (chiết khấu 12%) | −11,12 | −2,45 | +6,56 |
| NPV khi dừng ở cổng cuối năm 1 | −4,64 | −2,80 | — |

Nguồn: `docs/review/tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`, khối "DONG CHINH: KHONG THU PHI", N = 10.000.

**13.3. Dòng giả thuyết phí theo lượng dùng.**

Mô hình có một dòng giả thuyết phí theo lượng dùng, không thuộc dòng chính. Cách tính: miễn phí đến 300 đơn đối soát/tháng; vượt mức thu 200 đồng/đơn (gồm AI); miễn phí cho cửa hàng đã chuyển dòng tiền về VPBank; giả định phí làm giảm 10% số cửa hàng hoạt động. Kết quả N = 10.000: NPV Thấp −9,45 tỷ đồng; Cơ sở −0,73 tỷ đồng (ROI +0,5%); Cao +8,61 tỷ đồng; tệp hòa vốn Cơ sở 11.669 cửa hàng. Dòng này không thay thế dòng chính vì mức sẵn lòng trả chưa được đo và phí chồng lấn cơ chế CASA. Mức sẵn lòng trả là KPI thí điểm (KPI-21).

**13.4. Lợi ích cửa hàng (báo riêng, không cộng vào NPV ngân hàng).**

- Giờ đối soát tiết kiệm: 6 giờ/tuần × giảm 50% = 156 giờ/cửa hàng/năm. Với 15.000 lượt cửa hàng-năm (N = 10.000, lộ trình 20%/50%/80%): 2.340.000 giờ ≈ 1.330 FTE-năm (chia 1.760 giờ/FTE-năm).
- Tiền thu hồi: chỉ khoản mất đã xác nhận (phí sai, COD quá hạn đã xác nhận, hoàn thiếu), không gồm tiền đang về trong hạn. Tỷ lệ giả định 0,05% / 0,1% / 0,2% doanh thu tháng 150 triệu đồng: 0,9 / 1,8 / 3,6 triệu đồng/cửa hàng/năm; tổng 13,5 / 27,0 / 54,0 tỷ đồng cho 15.000 lượt cửa hàng-năm. Đo ở thí điểm bằng KPI-14.
- Với N = 2.500: 332 FTE-năm; tiền thu hồi 3,4 / 6,8 / 13,5 tỷ đồng.

**13.5. Kết luận có điều kiện.**

- Cổng 0 (trước CapEx thí điểm): VPBank đếm được tệp đủ điều kiện từ 10.000 cửa hàng theo định nghĩa mục 13.1 và đồng ý dùng chung hạ tầng (GA-08). Không đạt: thu nhỏ thí điểm theo tệp thật hoặc không làm.
- Cổng 1 (tháng 9 năm 1, trên 6 tháng dữ liệu, nhóm đối chứng ngẫu nhiên từ ngày đầu): giá trị ngân hàng tăng thêm từ 648.494 đồng/cửa hàng hoạt động/năm (biên đóng góp từ 348.494 đồng), đo so với nhóm đối chứng (KPI-16, KPI-17); 0 sai lệch số tiền vượt hậu kiểm (KPI-01, KPI-06); 0 rò rỉ dữ liệu (KPI-05); đồng ý fail-closed (BR-29, KPI-12); giữ chân 90 ngày từ 60% (KPI-18). Không đạt: không chi CapEx mở rộng; dừng. Lỗ tối đa có cổng chặn: −4,64 tỷ đồng.
- Hòa vốn toàn dự án Cơ sở: lợi ích ngân hàng từ 897.914 đồng/cửa hàng/năm, hoặc tệp từ 19.101 cửa hàng. Cơ sở 684.500 đồng/cửa hàng/năm vượt ngưỡng cổng 1 và thấp hơn ngưỡng hòa vốn toàn dự án; NPV Cơ sở −2,45 tỷ đồng.
- Kịch bản Thấp có biên đóng góp âm (−240.800 đồng/cửa hàng/năm); mở rộng ở kịch bản này làm tăng lỗ. Bắt buộc dừng ở cổng 1.
- Tiết kiệm vận hành VPBank và tín dụng không thuộc dòng NPV. Tiết kiệm vận hành đo ở thí điểm (KPI-18). Tín dụng là lộ trình, cần đồng ý của cửa hàng, trừ tổn thất dự kiến và vốn; không thuộc MVP.

**Bảng 13-5. Tham số thay đổi so với mặc định Phụ lục B.**

| Nhóm tham số | Giá trị Thấp / Cơ sở / Cao | Nguồn hoặc mã giả định |
| :--- | :--- | :--- |
| Tệp mục tiêu N | 10.000 (độ nhạy 2.500) | GA-01 (sửa đổi); 2.500 SME từ S-22 (Báo cáo thường niên VPBank 2025); 7.500 hộ ≈ 2,5% của gần 300.000 khách Shop Thịnh Vượng (VnExpress 03/07/2026, S-27; tỷ lệ 2,5% là giả định); Cần xác nhận: VPBank đếm tệp (cổng 0) |
| Lộ trình áp dụng | 20% / 50% / 80% | Phụ lục B đề bài (giữ mặc định) |
| Tỷ lệ chuyển dòng tiền sàn/COD về VPBank | 20% / 50% / 65% | Giả định (GA-23); đo so nhóm đối chứng; Cần xác nhận: Khối VPBankSME |
| Số dư tăng thêm/cửa hàng chuyển | 15 / 35 / 50 triệu đồng | Giả định (GA-24); dòng tiền 150 triệu × 7 ngày ÷ 30 |
| Spread CASA ròng | 3,0% / 3,5% / 3,5% | Giả định (GA-25); Cần xác nhận: Ban ALCO/FTP; không dùng COF 6,31% |
| Tỷ lệ dùng VietQR động/tài khoản ảo phần ngoài sàn | 10% / 20% / 30% | Giả định (GA-26); Cần xác nhận: Trung tâm Thẻ & Thanh toán |
| Doanh số ngoài sàn qua VPBank/tháng | 20 / 30 / 40 triệu đồng | Giả định (GA-27) |
| Biên ròng acquiring | 0,08% / 0,10% / 0,12% | Giả định (GA-28); biểu phí gộp 0,3–0,7% (S-20, PDF biểu phí 24/07/2026) |
| CapEx thí điểm (t = 0) | 3,0 / 2,5 / 2,0 tỷ đồng | GA-03 (sửa đổi); Cơ sở gồm lõi đối soát, AI, giao diện 18 MM × 65 triệu đồng = 1,17 tỷ; tích hợp SSO/RBAC, API sao kê, bộ nạp dữ liệu 0,6 tỷ; an toàn thông tin, pentest, DPIA, UAT 0,4 tỷ; hạ tầng khởi tạo 0,15 tỷ; triển khai, đào tạo 0,15 tỷ (`docs/review/tu_lieu_tai_chinh_v2_2/v22_tham_so.md`); Cần xác nhận: Ban CNTT và Ban Tài chính |
| CapEx mở rộng (t = 1) | 1,0 / 0,8 / 0,6 tỷ đồng | GA-03 (sửa đổi); kết nối 6 nguồn 0,6 tỷ + nâng tải 0,2 tỷ |
| OpEx cố định | Nền 1,0/0,8/0,7 tỷ + 180/150/120 nghìn đồng/cửa hàng | GA-03 (sửa đổi) |
| Biến phí/cửa hàng/năm | 350.000 / 300.000 / 250.000 đồng | GA-03 (sửa đổi); Cơ sở: LLM 80.000 (bảng giá Gemini API 18/12/2026, S-29) + đám mây 60.000 + hỗ trợ 160.000 |
| Giảm thời gian đối soát | 50% của 6 giờ/tuần = 156 giờ/cửa hàng/năm | GA-29; Phụ lục B (6 giờ/tuần), 1.760 giờ/FTE-năm |
| Tỷ lệ tiền thu hồi trên doanh thu tháng | 0,05% / 0,1% / 0,2% | Giả định (GA-30); doanh thu tháng 150 triệu đồng; đo bằng KPI-14 |
| Phí lượng dùng (dòng giả thuyết) | Miễn 300 đơn/tháng; 200 đồng/đơn vượt; giảm 10% cửa hàng | GA-31; góp ý mentor 17/12/2026; chỉ là dòng giả thuyết |

- Đơn giá man-month: nội bộ 60–80 triệu đồng (ITviec 2025–2026, S-30; hệ số chi phí 1,35–1,55 là ước tính); thuê ngoài 4.500–6.500 USD/MM (Second Talent, Incorp, S-31).
- Điều kiện GA-08: nếu VPBank không cho dùng chung hạ tầng, dự toán quay về phương án độc lập thuê ngoài 5,1–7,8 tỷ đồng.

**Công thức.**

- Lợi ích ngân hàng/cửa hàng/năm = tỷ lệ chuyển CASA × số dư tăng thêm × spread + tỷ lệ dùng ngoài sàn × doanh số/tháng × 12 × biên ròng acquiring.
- Biên đóng góp/cửa hàng/năm = lợi ích ngân hàng/cửa hàng/năm − biến phí/cửa hàng/năm.
- Số cửa hàng năm t = N × mức áp dụng năm t (20%, 50%, 80%).
- Chi phí năm t: t = 0 gồm CapEx thí điểm; t ≥ 1 gồm CapEx mở rộng (chỉ t = 1) + OpEx nền + số cửa hàng hoạt động × (150.000 đồng cố định theo cửa hàng + biến phí).
- Dòng tiền năm t = số cửa hàng hoạt động × lợi ích/cửa hàng − chi phí năm t.
- NPV = tổng của dòng tiền năm t chia (1 + 12%)^t, t = 0 đến 3.
- ROI 3 năm = (tổng lợi ích 3 năm − tổng chi phí 3 năm) ÷ tổng chi phí 3 năm.
- Ngưỡng lợi ích hòa vốn = lợi ích/cửa hàng hiện tại − NPV ÷ tổng cửa hàng-năm chiết khấu.
- Ngưỡng biên đóng góp cổng 1 = [CapEx mở rộng + (OpEx nền + phần theo cửa hàng × n₂) ÷ 1,12 + (OpEx nền + phần theo cửa hàng × n₃) ÷ 1,12²] ÷ (n₂ ÷ 1,12 + n₃ ÷ 1,12²); ngưỡng lợi ích = ngưỡng biên đóng góp + biến phí.
- FTE-năm của cửa hàng = tổng cửa hàng-năm × 156 ÷ 1.760.
- Tiền thu hồi = tổng cửa hàng-năm × 150 triệu đồng × 12 × tỷ lệ tiền thu hồi.


## 14. Ma trận truy vết

Truy vết hai chiều: từ nỗi đau đến yêu cầu, tính năng, màn hình, user story, tình huống kiểm thử và chỉ số (14.1); từ tính năng đến yêu cầu, use case, user story và màn hình (14.2).

### 14.1 Truy vết theo nỗi đau

| Nỗi đau | Yêu cầu | Tính năng · Màn hình | User story | Tình huống demo · test | KPI |
|---|---|---|---|---|---|
| ND-01 COD bị giữ | BR-02, BR-07, BR-08, BR-11, BR-15, BR-16, BR-21 | F-02a, F-02b, F-04, F-08 · SC-1, SC-3, SC-4 | US-02, US-07, US-09 | ORD-00047, ORD-01646 | KPI-01, KPI-04, KPI-13, KPI-14 |
| ND-02 Nhầm tiền đang về | BR-08, BR-10, BR-19 | F-02a, F-02b, F-04, F-12 · SC-1, SC-2, SC-3 | US-02, US-05 | ORD-02186 | KPI-02, KPI-10 |
| ND-03 Sàn trả gộp | BR-01, BR-02, BR-03, BR-05, BR-07 | F-02a, F-02b, F-03, F-04 · SC-1, SC-3 | US-02, US-03 | Tổng quan cửa hàng MCH-011 (Shopee, TikTok Shop) | KPI-01, KPI-08 |
| ND-04 Phí đổi theo kỳ | BR-07, BR-23, BR-31 | F-02a, F-24, F-27 · SC-3, SC-5, SC-13 | US-02, US-10, US-15 | Mốc đổi phí P-08 (MoMo) | KPI-01 |
| ND-05 Hạn tranh chấp thẻ | BR-14, BR-16 | F-02b, F-04 · SC-2, SC-3 | US-04, US-09 | Hồ sơ CHARGEBACK nhập hạn tay | KPI-09 |
| ND-06 Mã cổng khác mã đơn | BR-03, BR-05 | F-02b, F-04 · SC-3 | US-04 | ORD-00373 (nối hai giao dịch cổng) | KPI-01, KPI-07 |
| ND-07 Chuyển khoản thiếu mã đơn | BR-03, BR-23, BR-24 | F-02b, F-06, F-24 · SC-5 | US-10 | Khuyến nghị kênh MCH-018 | KPI-07, KPI-17 |
| ND-08 Chuyển khoản chưa rõ nguồn | BR-04 | F-02b · SC-2 | US-04 | Dòng sao kê chưa rõ nguồn trong dữ liệu | KPI-07 |
| ND-09 Thu hai lần | BR-11, BR-14, BR-21, BR-33 | F-02b, F-08, F-26 · SC-1, SC-4 | US-04, US-07 | ORD-00373 | KPI-04, KPI-07 |
| ND-10 Đơn hủy chưa hoàn | BR-11, BR-14, BR-16 | F-02b, F-04 · SC-2, SC-3 | US-04, US-09 | Các đơn CANCEL_NOT_REFUNDED trong dữ liệu | KPI-07 |
| ND-11 Tiền tự nạp lẫn tiền bán | BR-04, BR-12, BR-26 | F-02b, F-13, F-22 · SC-1, SC-10 | US-04, US-RM-01 | Dòng phi doanh thu trong sao kê | KPI-08, KPI-11 |
| ND-12 Đóng công nợ sớm | BR-16, BR-31 | F-04, F-27 · SC-3 | US-09 | ORD-00047 (tiền về một phần, còn thiếu 118.460đ; đóng có chứng từ C4) | KPI-15 |
| Yêu cầu nền tảng, không gắn riêng một nỗi đau | BR-06, BR-09, BR-13, BR-17, BR-18, BR-20, BR-22, BR-25, BR-27, BR-28, BR-29, BR-30, BR-32, BR-33, BR-34 | F-01, F-05, F-07, F-09, F-10, F-11, F-14, F-21, F-23, F-26, F-27 · SC-0, SC-3, SC-6, SC-8, SC-9, SC-11, SC-12, SC-13, SC-14 | US-01, US-06, US-08, US-11, US-12, US-13, US-14, US-15, US-RM-02 | ORD-00047 (nháp), nạp lại cùng file, quét dữ liệu cá nhân, đồng ý tắt, cấu hình nới lỏng bị từ chối | KPI-03, KPI-05, KPI-06, KPI-12, KPI-16, KPI-18, KPI-19, KPI-20 |

### 14.2 Truy vết theo tính năng

| Tính năng | Module | Tầng | Yêu cầu | Use case | User story | Màn hình |
|---|---|---|---|---|---|---|
| F-01 | M1 | P0 | BR-28 | UC-01 | US-01 | SC-8 |
| F-02a | M2 | P0 | BR-07, BR-08 | UC-03 | US-02 | SC-3 |
| F-02b | M2 | P0 | BR-03, BR-04, BR-11, BR-14, BR-19 | UC-04, UC-05, UC-06 | US-04, US-05 | SC-2, SC-3 |
| F-12 | M2 | P1 | BR-10 | UC-14 | – | SC-1 |
| F-25 | M2 | P2 | BR-32 | – | – | – |
| F-28 | M2 | P0 | BR-35 | UC-19 | US-16, US-17, US-18 | SC-2 |
| F-04 | M3 | P0, P1 | BR-05, BR-15, BR-16, BR-19 | UC-05, UC-06, UC-09 | US-05, US-09 | SC-3 |
| F-05 | M3 | P0 | BR-17, BR-18 | UC-05, UC-07 | US-06 | SC-3 |
| F-17 | M3 | P2 | BR-32 | – | – | – |
| F-08 | M4 | P0 | BR-21 | UC-07, UC-08 | US-07 | SC-4 |
| F-03 | M5 | P0 | BR-01, BR-02 | UC-02, UC-04 | US-03, US-04 | SC-1, SC-2 |
| F-21 | M5 | P0 | BR-06 | UC-13 | US-13 | SC-9 |
| F-13 | M5 | P1 | BR-12 | UC-12 | US-RM-01 | SC-10 |
| F-23 | M5 | P1 | BR-09 | UC-03 | – | SC-11 |
| F-15 | M5 | P2 | BR-32 | – | – | – |
| F-24 | M6 | P0 | BR-23 | UC-10 | US-10 | SC-5 |
| F-06 | M6 | P0 | BR-24, BR-25 | UC-10 | US-10 | SC-5 |
| F-14 | M6 | P1 | BR-13 | UC-12 | – | SC-6 |
| F-22 | M6 | P1 | BR-26 | UC-RM-01, UC-RM-02 | US-RM-01, US-RM-02 | SC-0, SC-1, SC-5, SC-10; `RmView` |
| F-16 | M6 | P2 | BR-32 | – | – | – |
| F-18 | M6 | P2 | BR-27, BR-32 | UC-RM-03 | US-RM-03 | – |
| F-07 | N | P0 | BR-18, BR-20 | UC-05, UC-07 | US-06, US-08 | SC-3, SC-5, SC-9 |
| F-09 | N | P0 | BR-22 | UC-15 | US-08 | SC-14 |
| F-10 | N | P0 | BR-29 | UC-11 | US-11 | SC-6 |
| F-11 | N | P0 | BR-30 | UC-16 | US-12 | SC-0 |
| F-26 | N | P0, P1 | BR-33, BR-34 | UC-16, UC-17 | US-07, US-14 | SC-0, SC-12 |
| F-27 | N | P0, P1 | BR-31, BR-34 | UC-18 | US-15 | SC-13 |
| F-29 | N | P2 | BR-32 | – | – | – |
| F-19 | M1 | Future | BR-32 | – | – | – |
| F-20 | – | Future | BR-32 | – | – | – |

### 14.3 Danh mục màn hình

| Mã | Màn hình | Module | Tầng | Nội dung chính | Tính năng | Màn hình code |
|---|---|---|---|---|---|---|
| SC-0 | Đăng nhập và chọn cửa hàng | N | P0 | Danh tính và phạm vi cửa hàng lấy từ phiên; RM chọn trong danh sách cửa hàng được phân công và đã đồng ý (P1) | F-11, F-26, F-22 | Chưa có màn hình đăng nhập; dùng tài khoản demo (`GET /api/demo-actors`) |
| SC-1 | Tổng quan cửa hàng | M5 | P0 | 6 chỉ số đề bài theo cửa hàng và kênh; bản đồ tiền theo bên giữ; danh sách việc (tiền thu thừa của khách đứng đầu); bộ chọn ngày đánh giá và nhãn "Mô phỏng" (P1, F-12) | F-03, F-12 | `Overview.tsx`; `Dashboard.tsx` (develop) trùng một phần |
| SC-2 | Việc cần xử lý | M2 | P0 | Trang đầu sau đăng nhập. Lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT; khoản còn trong hạn mang nhãn "Chờ", không có nút khiếu nại; khối cảnh báo F-28 và bản tin hằng ngày | F-02b, F-03, F-28 | `Home.tsx` "Việc cần làm"; `Orders.tsx` |
| SC-3 | Chi tiết đơn và hồ sơ | M3 | P0 | Khối tiền (số tiền ròng, ngày tiền về dự kiến); dòng gốc, công thức, bằng chứng, nguyên nhân; vai trò phụ trách; khung AI (L1) tự chạy khi mở hồ sơ; vòng đời; "Hãng đã phản hồi", "Còn thiếu"; chứng từ; xác nhận "chờ"; đóng hồ sơ | F-02a, F-04, F-05, F-07, F-09 | `OrderDetail.tsx` + `AiAssist.tsx` |
| SC-4 | Hàng chờ duyệt | M4 | P0 | Hồ sơ chờ theo cấp; số cấp yêu cầu, vai trò từng cấp; duyệt, từ chối (lý do bắt buộc), Gửi; trạng thái "Chờ duyệt cấp N" | F-08, F-09 | `ApprovalQueue.tsx` |
| SC-5 | Kênh thu và phương án VPBank | M6 | P0 | Điểm từng kênh theo bảy tiêu chí; giữ, đổi, thêm, bỏ; phương án VPBank khi đủ điều kiện, có nguồn và ngày hiệu lực; AI (L3) | F-24, F-06 | `ChannelAdvice.tsx` + `VpbankSuggestion.tsx` |
| SC-6 | Đồng ý và chia sẻ | N | P0; P1 | Đồng ý theo mục đích (mặc định tắt), lịch sử bật, tắt (P0); xem trước, gửi bản tóm tắt cho VPBank (P1, F-14) | F-10, F-14 | `AuditConsent.tsx` (phần đồng ý) |
| SC-7 | Không dùng từ v1.1 | – | – | Góc nhìn RM chỉ xem bằng `RmView.tsx`; dùng lại SC-0, SC-1, SC-5, SC-10 ở chế độ chỉ xem | F-22 | `RmView.tsx` |
| SC-8 | Nạp dữ liệu | M1 | P0 | Chọn file theo mẫu; kết quả: dòng hợp lệ, lỗi, thiếu, trùng | F-01 | `ImportData.tsx` |
| SC-9 | Báo cáo đối soát theo kỳ | M5 | P0 | Chọn kỳ; tổng quan, vấn đề còn tồn, việc đã xử lý; tóm tắt AI 3 ý (L2) | F-21 | `PeriodReport.tsx` |
| SC-10 | Sức khỏe dòng tiền | M5 | P1 | CS1–CS5, xếp hạng kèm lý do; tóm tắt AI (L2) | F-13 | `CashflowHealth.tsx` |
| SC-11 | Lịch tiền về | M5 | P1 | Khoản dự kiến theo ngày, tuần; quá hạn tách riêng | F-23 | Chưa có |
| SC-12 | Quản trị vai trò và tài khoản | N | P1 | Ma trận vai trò × quyền; gán tài khoản | F-26 | Chưa có |
| SC-13 | Quản trị cấu hình | N | P1 | C3–C6; mức sàn hiển thị chỉ đọc; kiểm hợp lệ trước khi lưu | F-27 | Chưa có |
| SC-14 | Nhật ký kiểm toán | N | P0 | Lọc theo hồ sơ, tài khoản, thời gian; chỉ đọc | F-09 | `AuditConsent.tsx` (phần nhật ký) |

## Phụ lục

### Phụ lục A. Căn cứ chọn phân khúc

| Loại căn cứ | Dùng vào việc gì | Giới hạn |
|---|---|---|
| Thị trường và quy trình thực tế | Xác nhận có dòng tiền trung gian, lịch quyết toán, nhu cầu đối chiếu báo cáo với sao kê | Chưa tự chứng minh mức sẵn sàng dùng, trả phí hay lợi ích bình quân |
| Giả định của nhóm | Thu hẹp phạm vi thí điểm, lập kế hoạch tiếp cận, phân tích ROI | Ghi rõ là giả định (mục 12.1), nêu điều kiện thay đổi và đo lại |
| Đề bài và bộ dữ liệu giả lập | Thiết kế kiểm soát, kiểm thử số tiền, ngày và demo bắt buộc | Không dùng tỷ trọng giao dịch, số cửa hàng hay độ phủ demo để chọn hoặc loại thị trường |

| Ứng viên | Căn cứ và điều kiện | Phạm vi |
|---|---|---|
| SME bán hàng hóa có online và COD hoặc sàn | Có dòng tiền trung gian và nhiều báo cáo cần nối; cần xác nhận nhu cầu, dữ liệu, phân vai ở từng doanh nghiệp | Thí điểm ưu tiên (giả thuyết phạm vi hẹp) |
| Hộ kinh doanh có COD hoặc sàn | Có thể cùng nhu cầu; không mặc định hộ thiếu người duyệt | Lộ trình, sau khi VPBank xác nhận chế độ một chủ (GA-07) |
| F&B qua ứng dụng giao đồ ăn | Có bằng chứng nhu cầu đối soát (S-26); cần thêm hợp đồng, cấu trúc báo cáo, phỏng vấn | Chưa ưu tiên thí điểm đầu |
| Chỉ bán tại quầy hoặc chỉ bán trên sàn | Có thể có nhu cầu khác | Xem xét lại khi phỏng vấn cho thấy nhu cầu tốt hơn |
| Doanh nghiệp có ERP bao phủ đối soát | Cần kiểm tra phần thiếu và chi phí tích hợp | Ngoài trọng tâm ban đầu |

Điều kiện xem xét lại phạm vi thí điểm: (1) VPBank cung cấp tệp khách, đầu mối tiếp cận và dữ liệu, thay cho giả định; (2) phỏng vấn cho thấy F&B, hộ hoặc nhóm chỉ bán sàn có nhu cầu cấp thiết hơn thì so lại bằng cùng tiêu chí; (3) xác nhận mỗi cửa hàng có đủ tài khoản có Q3 cho mức sàn hai cấp; (4) lập dự toán pilot riêng (mục 13).

### Phụ lục B. Kiểm thử demo và tham số tài chính

**B.1 Kiểm thử demo.** Số liệu đếm trên bộ dữ liệu giả của Ban tổ chức (40 cửa hàng, 2.400 đơn, 01/09/2026 đến 02/12/2026); chỉ dùng để kiểm thử, không dùng làm bằng chứng thị trường.

| Kiểm thử | Nội dung | Tham chiếu |
|---|---|---|
| ORD-00047 · MCH-018 | Tiền đang rủi ro; COD quá hạn; 418.460đ; ma trận 1 cấp; theo dõi "còn thiếu" | Mục 8.4, US-02, US-06, US-07, US-09 |
| ORD-00373 · MCH-011 | Tiền của khách; thu hai lần; hoàn 931.000đ; 2 cấp do thay đổi sổ sách | Mục 8.4, US-04, US-07 |
| ORD-02186 · MCH-018 | Không mất, không đòi; IN_TRANSIT; khóa khiếu nại; người có Q3 xác nhận "chờ" | Mục 8.4, US-02, US-05 |
| ORD-01646 · MCH-030 | Ca tự chọn: hộ một tài khoản; 2.483.020đ; dừng ở "Chờ duyệt cấp 2" | Mục 8.4, US-07 |
| Tổng quan cửa hàng, khuyến nghị kênh MCH-018, MCH-011 | 6 chỉ số theo kênh; điểm kênh; phương án VPBank khi đủ điều kiện; dòng COD và sàn theo BR-24 v1.1 | Mục 11.4, US-03, US-10 |
| Phân quyền và ma trận | Tài khoản thiếu quyền gọi API ghi (403); một tài khoản duyệt hai cấp; người sửa nháp duyệt cấp cuối; RM gọi API ghi | US-05, US-07, US-14, US-RM-01 |
| Vòng đời hồ sơ | Hãng phản hồi không đổi trạng thái; tiền về một phần (kịch bản 300.000đ); đóng thiếu chứng từ C4; không có đường tự đóng | Mục 10.8, US-09 |
| Cấu hình | Hạ ngưỡng mức cửa hàng được lưu; nâng ngưỡng hoặc giảm cấp so với mức sàn bị từ chối | Mục 10.9, US-15 |
| Kiểm thử cạnh | Phân quyền chéo cửa hàng; AI lỗi; nạp lại cùng file; thu hồi đồng ý; RM chưa được phân công | US-01, US-06, US-11, US-12, US-RM-01 |

**B.2. Tham số.**

Tham số mặc định: thời hạn 3 năm sau go-live; tỷ lệ chiết khấu 12%/năm; 1.760 giờ/FTE-năm; mức áp dụng năm 1: 20%, năm 2: 50%, năm 3: 80%; thời gian đối soát hiện tại 6 giờ/cửa hàng/tuần. Tham số thay đổi: bảng 13-5 mục 13. Nguồn số: `docs/review/tu_lieu_tai_chinh_v2_2/v22_tham_so.md`, `docs/review/tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`, script `docs/review/mo_hinh_tai_chinh_v2_2.py`.

**B.3. Dòng tiền cơ sở theo năm (N = 10.000, không thu phí, tỷ đồng).**

| Chỉ tiêu | Năm 0 | Năm 1 (2.000 cửa hàng) | Năm 2 (5.000 cửa hàng) | Năm 3 (8.000 cửa hàng) | Tổng |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Lợi ích ngân hàng (684.500 đồng/cửa hàng) | — | 1,37 | 3,42 | 5,48 | 10,27 |
| CapEx | 2,50 | 0,80 | — | — | 3,30 |
| OpEx cố định (0,8 tỷ + 150.000 đồng × cửa hàng) | — | 1,10 | 1,55 | 2,00 | 4,65 |
| Biến phí (300.000 đồng × cửa hàng) | — | 0,60 | 1,50 | 2,40 | 4,50 |
| Tổng chi phí | 2,50 | 2,50 | 3,05 | 4,40 | 12,45 |
| Dòng tiền ròng | −2,50 | −1,13 | +0,37 | +1,08 | −2,18 |
| Hệ số chiết khấu 12% | 1,0000 | 0,8929 | 0,7972 | 0,7118 | |
| Dòng tiền chiết khấu | −2,50 | −1,01 | +0,30 | +0,77 | NPV −2,45 |

- Kết quả: NPV Cơ sở −2,45 tỷ đồng; ROI 3 năm −17,5%; lỗ tối đa có cổng chặn −4,64 tỷ đồng.
- Dòng tiền các kịch bản Thấp và Cao: Thấp −3,00 / −2,84 / −3,10 / −4,37; Cao −2,00 / +0,58 / +4,00 / +6,82.
- Giờ tiết kiệm: 2.340.000 giờ ≈ 1.330 FTE-năm. Tiền thu hồi Cơ sở: 1,8 triệu đồng/cửa hàng/năm, 27,0 tỷ đồng cho 15.000 lượt cửa hàng-năm.

### Phụ lục C. Danh mục nguồn

Mức kiểm chứng: Xác nhận (từ hai nguồn khớp hoặc nguồn chính thức đã đọc); Một phần (một nguồn, đã cũ hoặc phạm vi lệch, dùng kèm ghi chú); Tham chiếu (chỉ để mô tả quy trình, không phải số liệu thị trường).

| Mã | Nội dung | Đơn vị phát hành, ngày | URL | Mức kiểm chứng | Dùng ở |
|---|---|---|---|---|---|
| S-01 | 859.048 doanh nghiệp hoạt động có kết quả SXKD cuối 2025 | Cục Thống kê qua VietnamPlus, 13/07/2026 | https://www.vietnamplus.vn/ca-nuoc-co-859048-doanh-nghiep-dang-hoat-dong-san-xuat-kinh-doanh-post1123945.vnp | Xác nhận | 2.2 |
| S-02 | Khoảng 97% DNNVV (siêu nhỏ và nhỏ 93,7%, vừa 3,7%), số cuối 2024 | Sách trắng doanh nghiệp Việt Nam 2026 qua Báo Pháp luật Việt Nam, 10/10/2026 | https://doanhnhan.baophapluat.vn/khoi-doanh-nghiep-vua-boc-lo-khoang-trong-quy-mo-chi-chiem-3-7-tong-so-luong-toan-nganh.html | Xác nhận | 2.2 |
| S-03 | Gần 5,3 triệu cơ sở SXKD cá thể cuối 2025 (sơ bộ) | Cục Thống kê qua VnEconomy, 13/07/2026 | https://vneconomy.vn/ca-nuoc-co-63-trieu-co-so-kinh-te-dang-hoat-dong-va-co-ket-qua-san-xuat-kinh-doanh.htm | Xác nhận | 2.2 |
| S-04 | Khoảng 3,83 triệu hộ do ngành thuế quản lý (10/2025) | VCCI đăng lại Thời báo Tài chính, 18/11/2025; VnBusiness dẫn Cục Thuế, 13/11/2025 | https://www.vcci.com.vn/en/news/giam-ganh-nang-hanh-chinh-cho-ho-kinh-doanh-chuyen-doi-khi-xoa-bo-thue-khoan | Xác nhận | 2.2 |
| S-05 | Khoảng 6,1 triệu hộ kinh doanh (ước tính sơ bộ của VCCI) | VCCI, 04/05/2026 | https://en.vcci.com.vn/vcci-news/over-80-of-household-businesses-see-revenue-declines-legal-pressure-emerges-as-the-biggest-barrier-117182 | Xác nhận (ước tính sơ bộ) | 2.2 |
| S-06 | Bán lẻ online 2025 khoảng 32 tỷ USD, khoảng 12% tổng bán lẻ | Bộ Công Thương qua Báo Đại biểu Nhân dân, 03/01/2026 | https://daibieunhandan.vn/thuong-mai-dien-tu-tru-cot-tang-truong-cua-thi-truong-ban-le-10402507.html | Xác nhận | 2.1 |
| S-07 | Thanh toán QR 2025: +50,94% số lượng, +124,06% giá trị | NHNN qua VnEconomy, 02/02/2026 | https://vneconomy.vn/gia-tri-thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp.htm | Xác nhận | 2.1 |
| S-08 | Shopee 56,04% và TikTok Shop 41,31% doanh thu bốn sàn lớn 2025 | Metric qua VnEconomy (tiếng Anh), 31/01/2026 | https://en.vneconomy.vn/2025-revenue-for-top-4-e-commerce-giants-estimated-at-165-bln.htm | Xác nhận (Metric là dữ liệu thu thập và ước tính bên ngoài) | 2.1 |
| S-09 | COD vẫn phổ biến, nguồn ước khoảng hai phần ba số đơn, các nguồn khác khác nhau tùy cách đo | PCMI, 24/10/2024; Cổng TTĐT Bộ Công Thương, 15/03/2024; VCCI đăng lại báo cáo SHS, 28/05/2026 | https://paymentscmi.com/insights/vietnam-ecommerce-market-data/; https://vcci.com.vn/tin-tuc/shopee-tiktok-shop-tang-manh-phi-san-nhieu-shop-cang-ban-cang-lo | Một phần | 2.1 |
| S-10 | TikTok Shop tăng hoa hồng gian hàng thường từ 3–4% lên 10–12% từ 18/07/2025 | Tuổi Trẻ, 06/08/2025 | https://tuoitre.vn/tiktok-shop-tang-phi-300-san-thanh-loc-nhieu-nguoi-ban-hang-lao-dao-20250805230653437.htm | Xác nhận | 2.1 |
| S-11 | NĐ 117/2025/NĐ-CP: sàn khấu trừ và nộp thuế thay, hiệu lực 01/07/2025 (văn bản sửa đổi chưa đối chiếu) | VCCI, 13/06/2025; EY Việt Nam, 19/06/2025 | https://www.vcci.com.vn/tin-tuc/san-giao-dich-thuong-mai-dien-tu-nop-thue-thay-cho-ho-kinh-doanh-tu-ngay-1-7 | Xác nhận | 2.1 |
| S-12 | NQ 198/2025/QH15: bỏ thuế khoán từ 01/01/2026 | VCCI đăng lại Thời báo Tài chính, 19/05/2025; LuatVietnam, 21/05/2025 | https://www.vcci.com.vn/tin-tuc/bo-thue-khoan-voi-ho-kinh-doanh-tu-1-1-2026 | Xác nhận | 2.1 |
| S-13 | NĐ 141/2026/NĐ-CP: ngưỡng 1 tỷ đồng/năm từ 01/01/2026 | Báo Nhân Dân, 29/04/2026; Tạp chí Công Thương, 01/05/2026 | https://nhandan.vn/ho-kinh-doanh-co-doanh-thu-hon-1-ty-dong-phai-dung-hoa-don-dien-tu-post959209.html | Xác nhận | 2.1 |
| S-14 | TT 25/2025/TT-NHNN: tài khoản hộ đúng tên hộ từ 01/03/2026 | Cổng TTĐT Hà Tĩnh, 03/02/2026 | https://hatinh.gov.vn/vi/bai-viet/ho-kinh-doanh-phai-dung-tai-khoan-ngan-hang-dung-ten-dang-ky-tu-13 | Xác nhận | 2.1, 11.5 |
| S-15 | TT 18/2026/TT-BTC (sửa bởi TT 50/2026/TT-BTC): thông báo tài khoản, ví dùng kinh doanh | LuatVietnam, 16/04/2026 | https://luatvietnam.vn/tin-van-ban-moi/truoc-20-4-2026-ho-kinh-doanh-phai-thong-bao-tai-khoan-ngan-hang-vi-dien-tu-cho-co-quan-thue-186-107554-article.html | Xác nhận | 2.1, 11.5 |
| S-17 | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15, hiệu lực 01/01/2026; mức phạt theo Điều 8: 5% doanh thu chỉ với chuyển dữ liệu ra nước ngoài, mua bán dữ liệu tới 10 lần khoản thu trái phép, vi phạm khác tối đa 3 tỷ đồng | VCCI, 15/01/2026; LSVN, 15/07/2025; VnEconomy, 26/06/2025 | https://www.vcci.com.vn/tin-tuc/luat-bao-ve-du-lieu-ca-nhan-luu-y-ve-hanh-lang-phap-ly-moi-cho-doanh-nghiep; https://lsvn.vn/mua-ban-du-lieu-ca-nhan-trai-phep-co-the-bi-phat-toi-10-lan-doanh-thu-a160473.html | Một phần | 2.1 |
| S-18 | NĐ 330/2026/NĐ-CP xử phạt vi phạm về an ninh mạng và dữ liệu cá nhân, hiệu lực 19/08/2026 | Cổng TTĐT Bộ Tư pháp; EY Việt Nam, 19/08/2026 | https://moj.gov.vn/portal/tin-tuc/infographic/phat-en-70-trieu-ong-oi-voi-cac-hanh-vi-vi-pham-quy-inh-ve-bao-ve-du-lieu-vi-tri-ca-nhan-va-du-lieu-sinh-trac-hoc-tl2xdh718f.html | Xác nhận | 2.1 |
| S-19 | TT 15/2024/TT-NHNN: ít nhất 60 ngày yêu cầu tra soát, 4 ngày làm việc trả lời; đã sửa đổi bởi TT 30/2025 và TT 21/2026, cần đối chiếu văn bản hợp nhất | LuatVietnam, 17/10/2024 | https://luatvietnam.vn/linh-vuc-khac/quy-trinh-xu-ly-sai-sot-trong-giao-dich-chuyen-tien-theo-quy-dinh-moi-nhat-883-99502-article.html | Một phần | 2.1, 10.2 |
| S-20 | Biểu phí dịch vụ chấp nhận thanh toán của VPBank, hiệu lực 01/08/2026, chưa VAT | VPBank, 24/07/2026 | https://www.vpbank.com.vn/-/media/tin-tuc/2026/BIEU-PHI-CAC-DICH-VU-THANH-TOAN-CHAP-NHAN-THE.pdf; https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/vpbank-thong-bao-cap-nhat-bieu-phi-dich-vu-chap-nhan-thanh-toan | Xác nhận | 10.2, 11 |
| S-21 | Ưu đãi MerchantQR 0% hết hạn 26/11/2026; dùng mức niêm yết | Báo Đầu tư, 03/09/2026 | https://baodautu.vn/mot-ma-qr-da-dang-dau-vao-vpbank-sme-mo-co-hoi-don-khach-quoc-te-cho-doanh-nghiep-viet-d693148.html | Một phần | 11.2 |
| S-22 | Khoảng 200.000 khách hàng SME cuối 2025, số khách tăng 30% | VPBank, Báo cáo thường niên 2025 | https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf | Xác nhận | 2.1, 2.2 |
| S-23 | VPBank NEOBiz: hơn 100.000 doanh nghiệp dùng (VPBank tự công bố, chưa có nguồn độc lập) | CafeF, 15/11/2025 | https://cafef.vn/tri-an-khach-hang-doanh-nghiep-voi-vpbank-neobiz-partner-gathering-2025-18825111514104648.chn | Một phần | 2.1 |
| S-24 | CASA 103 nghìn tỷ đồng, tỷ lệ CASA 14% (2Q26) | VPBank, Performance Pack 2Q26 | https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/tai-lieu-danh-cho-nha-dau-tu/bao-cao-ket-qua-hoat-dong/2026/Performance-Pack-2Q26.pdf | Xác nhận | 2.1 |
| S-25 | Quy trình COD của hãng vận chuyển: phiên chuyển tiền, đối soát với sao kê | GHN, đọc 12/12/2026 | https://ghn.vn/blogs/tien-thu-ho-cod | Tham chiếu | 2.1, 3.4 |
| S-26 | Hướng dẫn đối soát doanh thu F&B với tiền nhận ngân hàng | ShopeeFood, đọc 12/12/2026 | https://merchant.shopeefood.vn/edu/article/huong-dan-doi-soat-doanh-thu | Tham chiếu | 3.2, PL-A |
| S-27 | Shop Thịnh Vượng gần 300.000 khách | VnExpress, 03/07/2026 (bài về nâng cấp nền tảng số Shop Thịnh Vượng) | https://vnexpress.net/ | Một phần | 2.2, 13, GA-01 |
| S-28 | CASA ngân hàng mẹ 111 nghìn tỷ đồng, tỷ lệ 14,1% quý 3/2026 | Thời báo Tài chính Việt Nam, 10/12/2026 | https://thoibaotaichinhvietnam.vn/casa-cham-day-3-nam-ngan-hang-tim-cach-giu-chan-dong-tien-208208-208208.html | Một phần | 2.1, 13 |
| S-29 | Bảng giá Gemini API | Google AI Studio, đọc 18/12/2026 | https://aistudio.google.com/docs/pricing | Xác nhận | 13 |
| S-30 | Lương Tech Lead trung vị 51,8 triệu đồng/tháng | ITviec, báo cáo 2025–2026 | https://itviec.com/report/vietnam-it-salary-and-recruitment-market | Một phần | 13 |
| S-31 | Đơn giá thuê ngoài 4.500–6.500 USD/MM | Second Talent | https://www.secondtalent.com/resources/true-cost-outsource-software-development-vietnam/ | Một phần | 13 |
| S-32 | Thông tư 50/2024/TT-NHNN: an toàn thông tin ngân hàng điện tử cấp độ 3 | LuatVietnam (bản tiếng Anh) | https://english.luatvietnam.vn/tai-chinh/circular-50-2024-tt-nhnn-security-confidentiality-in-provision-of-online-banking-services-374068-d1.html | Một phần | 10.7, 12.2 |
| S-33 | Metric: Shopee 56,04% và TikTok Shop 41,31% doanh số sàn năm 2025 | doanhnhan.baophapluat.vn, 15/01/2026 | https://doanhnhan.baophapluat.vn/ | Xác nhận | 2.1 |
| S-34 | VPBank NEOBiz: duyệt đơn, duyệt kép theo đăng ký tại hợp đồng; hộ kinh doanh, đơn vị kế toán đơn giản đăng ký được 01 người dùng vừa khởi tạo vừa duyệt giao dịch | VPBank, Điều kiện giao dịch chung NEOBiz (không ghi ngày; truy cập 20/12/2026) | https://neobiz.vpbank.com.vn/file/terms_and_conditions.pdf | Một phần | 10.5, 12.1 |
| S-35 | Vietcombank DigiBiz: mô hình duyệt 1 cấp hoặc 2 cấp; mã quản trị của doanh nghiệp cài hạn mức | Vietcombank, FAQ DigiBiz (truy cập 20/12/2026) | https://vcbdigibiz.vietcombank.com.vn/statics/FAQs/index.html | Một phần | 10.5 |
| S-36 | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 và Nghị định 356/2025/NĐ-CP: xử lý dữ liệu thu thập tại Việt Nam trên nền tảng ở nước ngoài tính là chuyển dữ liệu xuyên biên giới | Tạp chí Ngân hàng, 09/04/2026 (bài tổng hợp) | – | Một phần; cần đối chiếu văn bản gốc | 6.4 |
| S-37 | Thông tư 53/2026/TT-NHNN về ứng dụng AI trong ngân hàng: bên thứ ba không dùng dữ liệu ngân hàng để huấn luyện khi chưa có đồng ý bằng văn bản; con người được ghi đè quyết định AI, can thiệp được ghi lại | Công báo Chính phủ; VietnamPlus, 08/10/2026 | https://congbao.chinhphu.vn/van-ban/thong-tu-so-53-2026-tt-nhnn-470694.htm | Một phần; cần đối chiếu văn bản gốc | 6.4 |

### Phụ lục D. Thuật ngữ Việt – Anh

| Việt | Anh |
|---|---|
| Đối soát | Reconciliation |
| Thu hộ khi giao hàng | COD (cash on delivery) |
| Tiền đang về | In transit |
| Ân hạn | Grace period |
| Thu trùng | Duplicate capture |
| Tiền đang rủi ro | Open exposure |
| Tuổi nợ | Ageing |
| Hai người duyệt; người lập khác người duyệt | Maker-checker, two-person approval |
| Nhật ký kiểm toán | Audit trail |
| Ghi nhận đồng ý | Consent |
| Số thực nhận theo hợp đồng | Contractual net amount |
| Phí hiệu dụng | Effective fee |
| Tỷ lệ khớp | Match rate |
| Tranh chấp thẻ | Chargeback |
| Tài khoản không kỳ hạn | CASA |
| Nhân viên quan hệ khách hàng của ngân hàng | Relationship manager (RM) |
| Truy xuất tài liệu để hỗ trợ trả lời | RAG (retrieval-augmented generation) |
| Cam kết thời gian xử lý | SLA (service level agreement) |
| Giờ chốt trong ngày | cutoff_hour |
| Giai đoạn mất tiền | loss_stage |
| Điểm cơ bản (1 bps = 0,01%) | bps (basis point) |
| Phần mềm quản lý doanh nghiệp | ERP |
| Bảng điều khiển; khung nhìn theo cửa hàng | Dashboard; merchant view |
| Quyền | Permission |
| Vai trò | Role |
| Tài khoản | User account |
| Phân quyền theo vai trò | Role-based access control (RBAC) |
| Ma trận phê duyệt | Approval matrix (maker-checker matrix) |
| Mức sàn (tầng ma trận do ngân hàng đặt, cửa hàng không sửa) | Bank floor |
| Mức của cửa hàng (tầng ma trận do cửa hàng cấu hình, chỉ chặt hơn mức sàn) | Merchant-level policy |
| Luật cứng (quy tắc không cấu hình) | Hard rule |
| Hồ sơ (đối tượng theo dõi xử lý một ngoại lệ) | Case |
| Nháp (nội dung đề xuất do AI soạn) | Draft |
| Còn thiếu (số cần thu trừ số đã về theo sao kê) | Outstanding amount |
| Chứng từ (tài liệu bắt buộc để đóng hồ sơ, bảng C4) | Evidence document |
| Bên giữ tiền | Funds holder |
| Ngày đánh giá | Evaluation date |
| Chế độ chuẩn (chạy tại P-01) | Standard mode |
| Chế độ mô phỏng (F-12, không ghi đè chế độ chuẩn) | Simulation mode |
| Bảng cấu hình | Configuration table |
