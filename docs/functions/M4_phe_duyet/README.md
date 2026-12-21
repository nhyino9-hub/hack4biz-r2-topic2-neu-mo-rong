# M4. Phê duyệt

Module M4 xác định số cấp duyệt và vai trò được duyệt cho mỗi hồ sơ ngoại lệ theo ma trận phê duyệt hai tầng, thực hiện duyệt, từ chối và gửi theo vòng đời hồ sơ. Phạm vi gồm tính năng F-08 (P0) và màn hình SC-4.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md).

## Tính năng

| Mã | Tên | Tầng |
|---|---|---|
| F-08 | Duyệt theo ma trận phê duyệt hai tầng | P0 |

## Truy vết

| Loại | Mã | Tên |
|---|---|---|
| Yêu cầu | BR-21 | Duyệt theo ma trận phê duyệt hai tầng |
| Use case | UC-08 | Duyệt theo ma trận và gửi |
| User story | US-07 | Duyệt theo ma trận, người duyệt cấp cuối gửi |
| Màn hình | SC-4 | Hàng chờ duyệt |
| Tính năng | F-08 | Duyệt theo ma trận phê duyệt hai tầng |

Tham chiếu liên quan: BR-31 (bảng cấu hình C1–C6), BR-33 (phân quyền theo vai trò), BR-34 (quản trị cấu hình, P1), BR-19 (người xác nhận "chờ" có Q3), BR-22 (nhật ký kiểm toán).

## Phụ thuộc với module khác

| Module | Quan hệ | Dữ liệu / kết quả |
|---|---|---|
| M2 Đối soát | cung cấp | Đơn, cờ ngoại lệ, mã nguyên nhân, số cần đòi, số tiền thực thi, cờ thay đổi sổ sách |
| M3 Hồ sơ xử lý | cung cấp | Hồ sơ, nháp đã kiểm số liệu, người lập nháp, người sửa nháp, trạng thái hồ sơ trước khi vào "Chờ duyệt" |
| N Nền tảng và kiểm soát | cung cấp | Phiên đăng nhập, quyền Q1–Q5, vai trò (C2), ma trận phê duyệt (C3), tham số (C6), nhật ký kiểm toán; kiểm hợp lệ cấu hình |
| M3 Hồ sơ xử lý | dùng kết quả | Hồ sơ "Đã duyệt" nhận lệnh gửi; sau gửi chuyển "Đã gửi" → "Đang theo dõi" |
| N Nền tảng và kiểm soát | dùng kết quả | Bản ghi nhật ký kiểm toán cho duyệt, từ chối, gửi, lần bị chặn, xác nhận "chờ" |
| M5 Tổng quan và báo cáo | dùng kết quả | Danh sách việc (SC-1) hiển thị hồ sơ dừng ở "Chờ duyệt cấp N" |
| Bên thứ ba giả lập | dùng kết quả | Nhận yêu cầu gửi sau khi người duyệt cấp cuối bấm gửi |

## File của module

| File | Mô tả |
|---|---|
| `README.md` | Phạm vi, tính năng, truy vết, phụ thuộc, danh sách file |
| `01_yeu_cau_chi_tiet.md` | BR-21, quy tắc R-M4-01 đến R-M4-18, thuật toán tra ma trận, dữ liệu vào/ra, ca biên, giới hạn MVP |
| `02_use_case_user_story.md` | UC-08, US-07 kèm tiêu chí "Cho trước – Khi – Thì" |
| `03_luong_nghiep_vu.md` | Sơ đồ luồng nghiệp vụ tra ma trận, duyệt, gửi, dừng và xác nhận "chờ" |
| `04_wireframe.md` | Wireframe SC-4 Hàng chờ duyệt |
| `05_so_do_tuan_tu.md` | Sơ đồ tuần tự cho các luồng chính |
| `06_api.md` | Endpoint nhóm `/api/merchants/{merchant_id}/proposals` |

Không có file `07_prompt.md`: M4 không có luồng AI riêng. Bộ quy tắc AI chung F-07 thuộc module N; luồng L1 thuộc M3.
