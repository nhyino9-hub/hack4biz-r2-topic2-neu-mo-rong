# M6. Kênh thu và VPBank

Module M6 trả lời câu hỏi "Nên thu tiền qua kênh nào?". Module chấm điểm kênh thu tiền theo cửa hàng, kết luận giữ, đổi nhà cung cấp, thêm kênh hoặc bỏ kênh (F-24), hiện phương án dịch vụ VPBank khi đủ điều kiện (F-06), tạo bản tóm tắt gửi VPBank ở mức mô phỏng (F-14) và cung cấp góc nhìn chỉ xem cho RM (F-22).

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md). Quy ước áp dụng: `docs/shared/00_quy_uoc_va_danh_muc.md`.

## 1. Tính năng của module

| Mã | Tên | Tầng | MoSCoW | Mức làm trong Vòng 2 |
|---|---|---|---|---|
| F-24 | Khuyến nghị kênh theo cửa hàng | P0 | Must | Bắt buộc cho MCH-018 và MCH-011 |
| F-06 | Phương án VPBank (đề bài mục 6.3) | P0 | Must | Hiện khi điều kiện áp dụng; COD và sàn theo BR-24 v1.1 |
| F-14 | Bản tóm tắt gửi VPBank (mô phỏng gửi) | P1 | Should | Xem trước và gửi mô phỏng; chỉ khi đồng ý đang bật |
| F-22 | Góc nhìn RM | P1 | Should | Vai trò RM chỉ xem trong F-26; dùng lại SC-1, SC-5, SC-10; không có màn hình riêng |
| F-16 | Tối ưu kênh nâng cao | P2 | Won't | Tầm nhìn |
| F-18 | Kết nối nhu cầu tài chính (vay vốn, thấu chi, kết nối tư vấn) | P2 | Won't | Chỉ trình bày trong slide; không chấm điểm tín dụng, không đề xuất số tiền vay |

## 2. Truy vết

| Loại | Mã | Ghi chú |
|---|---|---|
| BR | BR-13, BR-23, BR-24, BR-25, BR-27 | Bảng BR của module trích từ BRD v1.1 |
| BR liên quan | BR-26, BR-31, BR-33, BR-34 | Vai trò RM chỉ xem; bảng cấu hình C1–C6; phân quyền; quản trị cấu hình |
| UC | UC-10, UC-12, UC-RM-01, UC-RM-02, UC-RM-03 | UC-10 thuộc M6; UC-12 dùng SC-10 (M5) và SC-6 (N); UC-RM-* dùng lại SC-1, SC-5, SC-10 |
| US | US-10, US-RM-01, US-RM-02, US-RM-03 | US-RM-03 thuộc P2 |
| SC | SC-5 | Màn hình của M6 (F-24, F-06, AI L3) |
| SC liên quan | SC-6, SC-1, SC-10, SC-0 | SC-6 do N sở hữu, chứa phần xem trước và gửi bản tóm tắt F-14; SC-1, SC-10 do M5 sở hữu, RM xem ở chế độ chỉ xem; SC-0 (N) chọn cửa hàng cho RM |

## 3. Phụ thuộc với module khác

| Module | Cung cấp cho M6 | M6 dùng để |
|---|---|---|
| M1 Dữ liệu | Dữ liệu đơn đã nạp và kiểm tra (F-01) | Nguồn số liệu kênh, tỷ lệ khớp, dòng tiền |
| M2 Đối soát | Số tiền ròng, ngày tiền về dự kiến (F-02a); kết quả so khớp, mã nguyên nhân, tiền đang rủi ro, tuổi nợ (F-02b) | Chấm tiêu chí tỷ lệ khớp, tốc độ tiền về, tiền đang rủi ro, tuổi nợ; phát hiện ND-07 |
| M3 Hồ sơ xử lý | Dữ liệu đơn, hồ sơ, loại hành động | Loại phương án VPBank khỏi hành động cấp đơn; nguồn dòng tiền COD và sàn |
| M5 Tổng quan và báo cáo | CS1–CS5 và xếp hạng sức khỏe dòng tiền (F-13) | Nội dung bản tóm tắt F-14; SC-10 RM chỉ xem |

| Module | Dùng kết quả của M6 | Nội dung |
|---|---|---|
| N Nền tảng và kiểm soát | F-24, F-06, F-14, F-22 | Phân quyền Q1–Q5 (F-26), ghi nhận đồng ý (F-10) cho F-14 và RM, bảng cấu hình C1–C6 (F-27), nhật ký kiểm toán (F-09), che dữ liệu (F-11), bộ quy tắc AI F-07, SC-6 |
| M5 Tổng quan và báo cáo | CS1–CS5 | Đối chiếu chỉ số dùng trong bản tóm tắt và góc nhìn RM |

## 4. Danh sách file của module

| File | Mô tả |
|---|---|
| `README.md` | Phạm vi, tính năng, truy vết, phụ thuộc và danh sách file |
| `01_yeu_cau_chi_tiet.md` | Bảng BR, quy tắc nghiệp vụ R-M6-xx, dữ liệu vào/ra, ca biên và lỗi, giới hạn MVP, nội dung mục 11 BRD |
| `02_use_case_user_story.md` | Bảng UC, luồng UC-10 (P0) và UC P1, user story kèm tiêu chí Cho trước – Khi – Thì |
| `03_luong_nghiep_vu.md` | Sơ đồ Mermaid luồng chấm kênh, hiện phương án VPBank và gửi bản tóm tắt |
| `04_wireframe.md` | Wireframe SC-5 (Kênh thu và phương án VPBank) |
| `05_so_do_tuan_tu.md` | Sơ đồ tuần tự cho xem khuyến nghị, tư vấn AI L3, gửi bản tóm tắt và RM xem chỉ xem |
| `06_api.md` | Endpoint `/channels`, `/vpbank-alternatives`, `/vpbank-summary`, `/ai/vpbank-advice` |
| `07_prompt.md` | Prompt luồng AI L3: tư vấn phương án VPBank bằng RAG có trích nguồn |
