# M2. Đối soát

Module M2 trả lời câu hỏi: tiền có về đủ và đúng không; đơn nào là ngoại lệ. Module tính số thực nhận theo hợp đồng, ngày tiền về dự kiến, so khớp sao kê với quyết toán và đơn, phân loại chênh lệch, gán mã nguyên nhân, xếp ưu tiên và cung cấp kết quả cho các module khác.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md)

## Tính năng

| Mã | Tính năng | Tầng | MoSCoW |
|---|---|---|---|
| F-02a | Số tiền ròng và ngày tiền về dự kiến từng đơn (Forecast) | P0 | Must |
| F-02b | So khớp, phân loại, gán 22 mã nguyên nhân, xếp ưu tiên (Evaluate) | P0 | Must |
| F-12 | Chạy theo ngày đánh giá, chế độ mô phỏng (mốc T2, T3) | P1 | Should |
| F-25 | Tín hiệu gian lận | P2 | Won't |

## Truy vết

| Loại | Mã | Ghi chú |
|---|---|---|
| Yêu cầu nghiệp vụ | BR-03, BR-04, BR-07, BR-08, BR-10, BR-11, BR-14 | Bảng BR của module |
| Yêu cầu nghiệp vụ liên quan | BR-19 | UC-06, US-05 |
| Use case | UC-03, UC-04, UC-06, UC-14 | UC-03, UC-04, UC-06 ở P0; UC-14 ở P1 |
| User story | US-02, US-04, US-05 | Mỗi US P0 có ca biên hoặc ca lỗi |
| Màn hình | SC-2; SC-3 (khối tiền, màn hình thuộc M3); SC-11 (lịch tiền về thuộc M5, P1) | SC-2 thuộc M2 |
| Tham số, cấu hình | P-01, P-02, P-03, P-04, P-05, P-06, P-07, P-08, P-09, P-17, P-18; C3, C5, C6 | P-05 là mức sàn ngân hàng đặt |
| Điểm nhấn | B (F-12), C (vòng đời tại M3), A3 (tiền không phải doanh thu) | Theo BRD v1.1 |

## Phụ thuộc với module khác

| Module | Quan hệ | Dữ liệu hoặc kết quả |
|---|---|---|
| M1 Dữ liệu | M1 cung cấp dữ liệu đã nạp và kiểm hợp lệ | sales_orders, payments, settlements, settlement_lines, bank_statement, cod_shipments, refunds, gl_journal, ar_subledger, cash_drawer_daily và bảng tham chiếu (F-01) |
| N Nền tảng và kiểm soát | N cung cấp quyền, vai trò, cấu hình, nhật ký, che dữ liệu | C1–C6, Q1–Q3, nhật ký kiểm toán, F-11, F-07; M2 không gọi AI và không trả dữ liệu người mua |
| M3 Hồ sơ xử lý | M3 đọc kết quả M2 để mở hồ sơ và hiển thị khối tiền tại SC-3 | is_exception, root_cause_code, loss_stage, open_exposure_vnd, contract_net_vnd, expected_payout_date, owner_role, số cấp theo ma trận; AI L1 tại M3 chỉ đọc kết quả |
| M4 Phê duyệt | M4 đọc số cấp và vai trò từng cấp theo mã nguyên nhân | C3, C5, cột số cấp ở bảng quyết định 22 mã |
| M5 Tổng quan và báo cáo | M5 dùng kết quả M2 cho SC-1, SC-9, SC-10, SC-11 | tổng thực thu, còn thiếu, tiền đang rủi ro, tuổi nợ, lịch tiền về |
| M6 Kênh thu và VPBank | M6 đọc dữ liệu tiền đang rủi ro và tuổi nợ theo kênh | đầu vào chấm điểm kênh (F-24) |

## Danh sách file của module

| File | Nội dung |
|---|---|
| `README.md` | Phạm vi, tính năng, truy vết, phụ thuộc, danh sách file |
| `01_yeu_cau_chi_tiet.md` | Bảng BR, quy tắc chi tiết R-M2-01 đến R-M2-18, dữ liệu vào và ra, ca biên, giới hạn MVP |
| `02_use_case_user_story.md` | Bảng UC, luồng từng UC, user story US-02, US-04, US-05 kèm tiêu chí Cho trước – Khi – Thì |
| `03_luong_nghiep_vu.md` | Sơ đồ luồng đối soát và luồng theo dõi theo ngày đánh giá, bảng giải thích từng bước |
| `04_wireframe.md` | Màn hình SC-2 theo mẫu |
| `05_so_do_tuan_tu.md` | Sơ đồ tuần tự cho luồng chạy đối soát, mô phỏng T3, xác nhận "chờ", xem dự báo |
| `06_api.md` | Endpoint, tham số, ví dụ JSON, mã lỗi |
| `08_chay_tu_dong_va_canh_bao.md` | F-28 chạy tự động hằng ngày và cảnh báo: luồng, quy tắc AL-00 đến AL-04, bản tin hằng ngày, dữ liệu cảnh báo, quyền, API, tiêu chí chấp nhận; F-29 máy chủ MCP chỉ đọc (lộ trình) |
