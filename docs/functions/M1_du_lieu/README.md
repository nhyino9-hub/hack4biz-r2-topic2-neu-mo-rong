# M1. Dữ liệu

Module M1 nhận tệp CSV theo mẫu cho một cửa hàng, kiểm tra từng dòng và báo dòng hợp lệ, lỗi, thiếu, trùng. Dữ liệu hợp lệ được lưu làm nguồn cho đối soát và báo cáo. Module không dùng AI.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md)

## Phạm vi

- Câu hỏi nghiệp vụ: dữ liệu nạp vào có hợp lệ không?
- Định dạng nạp duy nhất trong Vòng 2: CSV theo mẫu (F-01).
- Ngoài phạm vi: kết nối API 24/7, ERP, kế toán (F-19, Future, Won't); đối soát, tính số tiền ròng và phân loại nguyên nhân (M2).

## Tính năng thuộc module

| Mã | Tính năng | Tầng | MoSCoW | Mức làm Vòng 2 |
|---|---|---|---|---|
| F-01 | Nạp và kiểm tra dữ liệu | P0 | Must | Một định dạng CSV mẫu; xử lý dòng lỗi, thiếu, trùng; nạp lại không cộng đúp |
| F-19 | Kết nối API 24/7, ERP, kế toán | Future | Won't | Lộ trình |

## Truy vết

| Mã | Tên | Liên kết |
|---|---|---|
| BR-28 | Nạp file CSV theo mẫu; báo dòng lỗi, thiếu, trùng, sai định dạng; một dòng lỗi không dừng cả lần nạp; nạp lại cùng dữ liệu không tạo bản ghi, cảnh báo, số tiền trùng | 01_yeu_cau_chi_tiet.md |
| UC-01 | Nạp và kiểm tra dữ liệu | 02_use_case_user_story.md |
| US-01 | Nạp file và biết dòng lỗi, thiếu, trùng | 02_use_case_user_story.md |
| SC-8 | Nạp dữ liệu | 04_wireframe.md |
| F-01 | Nạp và kiểm tra dữ liệu | 01 đến 06 |

Ghi nhận từ README v1.0: SC-1 có nút "Nạp dữ liệu" mở SC-8. BRD v1.1 mục 14.3 xếp SC-8 thuộc M1. Cần xác nhận: vị trí và nhãn nút mở SC-8 trên SC-1 — M5 và BA.

## Phụ thuộc với module khác

| Module | Quan hệ | Nội dung |
|---|---|---|
| N (Nền tảng và kiểm soát) | N cung cấp | Quyền Q1–Q5 và vai trò (F-26, BR-33); bảng cấu hình C1–C6 (F-27, BR-31); nhật ký kiểm toán (F-09); che dữ liệu người mua và tách dữ liệu theo cửa hàng (F-11) |
| M2 (Đối soát) | M1 cung cấp dữ liệu | Dữ liệu gốc đã kiểm tra cho F-02a, F-02b, F-12; nạp sao kê bổ sung là phần cắt đầu tiên khi trễ tiến độ (BR-10) |
| M3 (Hồ sơ xử lý) | M1 cung cấp dữ liệu | Dòng dữ liệu gốc làm bằng chứng cho chi tiết đơn (F-04) |
| M5 (Tổng quan và báo cáo) | M5 đọc kết quả | Số liệu đã nạp cho F-03, F-21; SC-1 mở SC-8 |
| M6 (Kênh thu và VPBank) | M1 cung cấp dữ liệu | Dữ liệu gốc của đơn và kênh (qua M2) |
| M4 (Phê duyệt) | Không phụ thuộc trực tiếp | – |

## Danh sách file của module

| File | Mô tả |
|---|---|
| `README.md` | Phạm vi, tính năng, truy vết, phụ thuộc, danh sách file |
| `01_yeu_cau_chi_tiet.md` | BR-28, quy tắc R-M1-01 đến R-M1-20, dữ liệu vào và ra, khóa tự nhiên 19 bảng, ca biên, giới hạn MVP |
| `02_use_case_user_story.md` | UC-01, luồng chi tiết, US-01 với tiêu chí "Cho trước – Khi – Thì" |
| `03_luong_nghiep_vu.md` | Hai sơ đồ Mermaid luồng nạp và kiểm tra dữ liệu, bảng giải thích từng bước |
| `04_wireframe.md` | SC-8 Nạp dữ liệu |
| `05_so_do_tuan_tu.md` | Sơ đồ tuần tự: nạp tệp có dòng lỗi, nạp lại cùng tệp, thiếu quyền Q2 |
| `06_api.md` | Endpoint `/api/merchants/{merchant_id}/imports` theo mục 13 quy ước |
