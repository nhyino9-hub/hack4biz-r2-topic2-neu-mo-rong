# M5. Tổng quan và báo cáo

Module M5 trả lời câu hỏi nghiệp vụ: tình hình tiền của cửa hàng ra sao. Module cung cấp 6 chỉ số theo cửa hàng và kênh, bản đồ tiền theo bên giữ, danh sách việc, báo cáo đối soát theo kỳ, sức khỏe dòng tiền CS1–CS5 và lịch tiền về. Mọi số liệu do bộ luật tính; AI (luồng L2) chỉ tóm tắt 3 ý.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md)

## Tính năng

| Mã | Tên | Tầng |
|---|---|---|
| F-03 | Tổng quan cửa hàng: 6 chỉ số đề bài, bản đồ tiền theo bên giữ, danh sách việc | P0 |
| F-21 | Báo cáo đối soát theo kỳ | P0 |
| F-13 | Sức khỏe dòng tiền CS1–CS5 | P1 |
| F-23 | Lịch tiền về theo ngày, tuần | P1 |
| F-15 | Dự báo nhiều kỳ | P2 |

## Truy vết

| Loại | Mã |
|---|---|
| Yêu cầu (BR) | BR-01, BR-02, BR-06, BR-09, BR-12 |
| Use case (UC) | UC-02, UC-03, UC-12, UC-13 |
| User story (US) | US-02, US-03, US-13 |
| Màn hình (SC) | SC-1, SC-9, SC-10, SC-11 |

## Phụ thuộc với module khác

| Module | M5 lấy gì | M5 cung cấp gì |
|---|---|---|
| M1 | Kết quả nạp dữ liệu và sao kê mới để tính lại "còn thiếu" (P1) | – |
| M2 | Kết quả đối soát (ngoại lệ, mã nguyên nhân, số tiền ròng, ngày tiền về dự kiến, tiền đang rủi ro, tuổi nợ); kết quả F-12 theo ngày đánh giá và chế độ mô phỏng | Báo cáo theo kỳ dùng lại kết quả đối soát cùng kỳ |
| M3 | Vòng đời hồ sơ, "Còn thiếu", "Hãng đã phản hồi" cho danh sách việc và báo cáo | – |
| M4 | Trạng thái duyệt của hồ sơ cho danh sách việc và báo cáo | – |
| M6 | Bản tóm tắt sức khỏe dòng tiền cho bản tóm tắt gửi VPBank (P1, F-14) | Đầu vào cho SC-6 |
| N | Quyền Q1–Q5, cấu hình C1–C6, F-07, F-09, F-11 | Yêu cầu kiểm quyền, ghi nhật ký, che dữ liệu |

## Tài liệu của module

| File | Nội dung |
|---|---|
| README.md | Phạm vi, tính năng, truy vết, phụ thuộc, danh sách file |
| 01_yeu_cau_chi_tiet.md | Bảng BR; quy tắc R-M5-xx; dữ liệu vào, ra; ca biên và lỗi; giới hạn MVP |
| 02_use_case_user_story.md | Luồng UC-02, UC-03, UC-12, UC-13; tiêu chí nghiệm thu US-02, US-03, US-13 |
| 03_luong_nghiep_vu.md | Sơ đồ Mermaid luồng nghiệp vụ, đánh dấu luật, AI, người |
| 04_wireframe.md | Đặc tả SC-1, SC-9, SC-10, SC-11 |
| 05_so_do_tuan_tu.md | Sơ đồ tuần tự các luồng chính |
| 06_api.md | Endpoint `/api/merchants/{merchant_id}/dashboard`, `/reports`, `/cashflow-health`, `/payout-calendar`, `/ai/summarize` |
| 07_prompt.md | Đặc tả prompt luồng AI L2 |
