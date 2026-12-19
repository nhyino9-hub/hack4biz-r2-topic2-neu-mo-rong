# M1. Dữ liệu – 02. Use case và user story

Tài liệu mô tả use case UC-01 (P0) và user story US-01 của module M1, kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Quy tắc chi tiết tham chiếu R-M1-xx tại `01_yeu_cau_chi_tiet.md`.

## 1. Bảng use case của module

Chép từ BRD v1.1.

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-01 | Nạp và kiểm tra dữ liệu | Người có Q2 (mẫu: Kế toán) | Nạp CSV theo mẫu; báo dòng lỗi, thiếu, trùng; nạp lại không cộng đúp | SC-8 | BR-28 | P0 |

Module M1 chỉ có một use case. Use case của module khác dùng dữ liệu M1: UC-03, UC-07, UC-08, UC-09 (M2, M3, M4).

## 2. UC-01 — Nạp và kiểm tra dữ liệu (P0)

| Thuộc tính | Giá trị |
|---|---|
| Mã | UC-01 |
| Tên | Nạp và kiểm tra dữ liệu |
| Actor chính | Người có Q2; bộ mẫu: Kế toán, Chủ cửa hàng |
| Actor phụ | Backend, Bộ luật kiểm tra dữ liệu, Dữ liệu |
| Màn hình | SC-8 |
| Yêu cầu | BR-28 |
| Tầng | P0 |
| Quy tắc liên quan | R-M1-01 đến R-M1-20; P-01, P-06; C1, C2, C6 |

### 2.1 Tiền điều kiện

1. Người dùng đã đăng nhập; phiên có danh tính tài khoản và mã cửa hàng.
2. Tài khoản có quyền Q2 theo bảng C1, C2.
3. Tệp CSV theo mẫu của bảng đích (R-M1-19); bảng đích thuộc 18 bảng tại R-M1-07.
4. Hệ thống đọc được cấu hình C1, C2, C6; tham số P-01 và P-06 có giá trị hiệu lực.

### 2.2 Luồng chính

1. Người có Q2 mở SC-8. Giao diện hiển thị ô chọn bảng, ô chọn tệp, chế độ kiểm tra, ngày đánh giá theo P-01 (02/12/2026) và danh sách lần nạp gần nhất.
2. Người dùng chọn `table_code` trong danh sách 18 bảng tại R-M1-07. Giao diện gọi `GET /api/import-templates/{table_code}` khi người dùng bấm "Tải tệp mẫu".
3. Người dùng chọn tệp CSV của cửa hàng và chế độ `validate` hoặc `commit`, bấm "Kiểm tra" hoặc "Nạp".
4. Giao diện gửi `POST /api/merchants/{merchant_id}/imports` kèm tệp, `table_code`, `mode`.
5. Backend lấy danh tính và mã cửa hàng từ phiên; kiểm quyền Q2 (R-M1-15). Thiếu Q2 thì chuyển ngoại lệ E1. Thanh trên chung đang ở chế độ mô phỏng (F-12, M2) thì chuyển ngoại lệ E9.
6. Backend kiểm cấu trúc tệp: tiêu đề đúng tên cột và thứ tự, mã hóa UTF-8, tách trường hợp lệ, có ít nhất một dòng dữ liệu (R-M1-01, R-M1-02). Không đạt thì chuyển ngoại lệ E2.
7. Backend xử lý từng dòng theo thứ tự trong tệp. Mỗi dòng được kiểm: phạm vi cửa hàng, cột bắt buộc, kiểu giá trị, miền mã, khóa ngoài, trùng trong tệp, trùng hoặc xung đột với dữ liệu đã nạp (R-M1-03 đến R-M1-09, R-M1-11).
8. Dòng hợp lệ: ở chế độ `commit`, Backend ghi bản ghi vào bảng đích; ở chế độ `validate`, Backend chỉ đếm dòng dự kiến ghi và không ghi bảng đích.
9. Dòng lỗi hoặc dòng trùng: Backend không ghi bảng đích, ghi nhận số dòng, cột và mã lỗi, rồi tiếp tục dòng kế tiếp. Một dòng lỗi không dừng lần nạp (R-M1-11).
10. Sau dòng cuối, Backend chạy phép kiểm tra toàn vẹn theo R-M1-12 với sai số P-06 và tạo danh sách cảnh báo.
11. Backend lưu kết quả lần nạp với `import_id`, nhãn ngày đánh giá theo P-01 (R-M1-14) và ghi nhật ký kiểm toán (R-M1-16).
12. Backend trả kết quả. SC-8 hiển thị bốn bộ đếm: hợp lệ, lỗi, thiếu, trùng; danh sách dòng lỗi; danh sách cảnh báo; trạng thái lần nạp.
13. Người dùng xem danh sách lỗi, sửa tệp và nạp lại từ bước 3 nếu cần.

### 2.3 Luồng thay thế

| Mã | Tình huống | Luồng |
|---|---|---|
| A1 | Chế độ `validate` | Bước 8 chỉ đếm; không ghi bảng đích; kết quả có cùng bốn bộ đếm và danh sách lỗi |
| A2 | Nạp lại cùng tệp hoặc chạy lại lần nạp đã có | Mọi dòng từng hợp lệ thành `E_DUP_EXISTING`; `valid_rows = 0`; không tạo bản ghi, cảnh báo hay số tiền mới; kết quả phân loại giống lần đầu (R-M1-10) |
| A3 | Tải tệp mẫu trước khi nạp | Gọi `GET /api/import-templates/{table_code}`; luồng tiếp tục ở bước 3 |
| A4 | Xem lại lịch sử lần nạp | Gọi `GET /api/merchants/{merchant_id}/imports` và `GET /api/imports/{import_id}`; xem lại danh sách lỗi qua `GET /api/imports/{import_id}/errors`. Q1 xem lịch sử nạp ở chế độ chỉ đọc (D-07) |
| A5 | Có cảnh báo toàn vẹn | Lần nạp vẫn hoàn tất; SC-8 hiển thị cảnh báo; xử lý lệch thuộc M2 |
| A6 | Nạp bổ sung dữ liệu mới cho cùng ngày đánh giá | Dòng mới được ghi; dòng đã có theo R-M1-09 |

### 2.4 Ngoại lệ

| Mã | Điều kiện | Xử lý |
|---|---|---|
| E1 | Tài khoản không có Q2 | Trả 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`); ghi nhật ký lần bị chặn; không tạo lần nạp; SC-8 hiển thị thông báo không đủ quyền |
| E2 | Tiêu đề sai, tệp rỗng, chỉ có tiêu đề, hoặc không đọc được | Trả 422 `BUSINESS_RULE_VIOLATION` (`details.reason` theo loại lỗi cấu trúc); `status = REJECTED`; không dòng nào được ghi; SC-8 hiển thị mã lỗi cấu trúc |
| E3 | Một hoặc nhiều dòng lỗi | Ghi nhận đúng từng dòng kèm mã lỗi; dòng hợp lệ vẫn được ghi; `status = COMPLETED_WITH_ERRORS` (R-M1-11) |
| E4 | Dòng mang `merchant_id` khác cửa hàng của phiên | Dòng lỗi `E_SCOPE`; không ghi; tiếp tục dòng sau |
| E5 | Khóa ngoài chưa tồn tại | Dòng lỗi `E_REF`; SC-8 gợi ý nạp bảng gốc trước theo thứ tự tại R-M1-06 |
| E6 | `table_code` không thuộc 18 bảng | Trả 422 `VALIDATION_ERROR` (`details.reason = "TABLE_UNSUPPORTED"`); không tạo lần nạp |
| E7 | Tệp có cột dữ liệu người mua | Dữ liệu được kiểm như mọi cột khác; giá trị cột người mua không hiển thị trong kết quả và báo cáo lỗi (R-M1-17) |
| E8 | Dòng trùng khóa nhưng khác nội dung | Dòng lỗi `E_CONFLICT`; không ghi đè dữ liệu cũ |
| E9 | Thanh trên chung đang ở chế độ mô phỏng (F-12, M2) | Trả 409 `STATE_CONFLICT`; thao tác nạp bị vô hiệu; không tạo lần nạp, không ghi bảng đích |

### 2.5 Hậu điều kiện

| Loại | Điều kiện |
|---|---|
| Thành công | Ở `commit`: bản ghi của các dòng hợp lệ có trong bảng đích. Kết quả lần nạp lưu theo `import_id`, `status` là `COMPLETED` hoặc `COMPLETED_WITH_ERRORS`. Nhật ký kiểm toán có bản ghi tương ứng. |
| Bị từ chối | `status = REJECTED`; không có bản ghi mới trong bảng đích; kết quả và lý do được lưu để tra cứu. |
| Thiếu quyền | Không tạo lần nạp; nhật ký có bản ghi lần gọi bị chặn 403. |
| Bất biến dữ liệu | Không bản ghi nào bị sửa hoặc xóa (R-M1-20). Nạp lại cùng tệp không làm tăng số bản ghi và tổng tiền bảng đích (R-M1-10). |
| Bất biến phạm vi | Mọi bản ghi ghi vào bảng đích thuộc cửa hàng của phiên. |
| Bất biến bảo mật | Giá trị cột `customer_name`, `customer_phone_masked`, `payer_name` không xuất hiện trong kết quả nạp và báo cáo lỗi. |

### 2.6 Điều kiện nghiệm thu UC-01 (P0)

1. Tệp kiểm thử có 3 dòng lỗi cố ý: SC-8 báo đúng 3 dòng kèm lý do; các dòng hợp lệ được ghi khi `mode = commit`.
2. Chạy hai lần cùng tệp: hai lần cho cùng kết quả phân loại; lần hai không tạo bản ghi, cảnh báo hay số tiền mới.
3. Tài khoản chỉ có Q1 gọi API nạp: Backend trả 403, nhật ký có bản ghi.
4. Tệp sai tiêu đề: toàn bộ tệp bị từ chối, không có dòng nào được ghi.
5. Cả 18 bảng tại R-M1-07 nạp được tệp mẫu tương ứng.

## 3. User story

### US-01 — Nạp dữ liệu và biết dòng lỗi, thiếu, trùng (UC-01, P0)

Vai trò: người có Q2. Nhu cầu: nạp file và biết dòng lỗi, thiếu, trùng. Mục đích: không dò dữ liệu thủ công.

| # | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| 1 | File CSV đúng mẫu có 3 dòng lỗi cố ý | Nạp tại SC-8 | Hệ thống báo đúng 3 dòng kèm lý do và vẫn xử lý các dòng hợp lệ | Ca lỗi |
| 2 | File đã nạp | Nạp lại cùng file | Không có bản ghi, cảnh báo hay số tiền nào bị cộng đúp | Ca biên |
| 3 | Tài khoản chỉ có Q1 | Gọi API nạp dữ liệu | Backend trả lỗi 403 | Ca lỗi |
| 4 | File CSV có tiêu đề sai tên cột so với tệp mẫu | Nạp tại SC-8 | Hệ thống từ chối toàn bộ tệp, báo mã `BUSINESS_RULE_VIOLATION` (`details.reason = "HEADER_MISMATCH"`), không tạo bản ghi nào | Ca lỗi |

Ghi chú tiêu chí: tiêu chí 1 đến 3 chép nguyên văn từ BRD v1.1. Tiêu chí 4 bổ sung theo R-M1-01, R-M1-02 và E2 của UC-01.

### 3.1 Truy vết tiêu chí nghiệm thu

| Tiêu chí | Quy tắc | Yêu cầu | Cách kiểm của BR-28 |
|---|---|---|---|
| US-01 #1 | R-M1-11, R-M1-01, R-M1-05 | BR-28 | "File có 3 dòng lỗi cố ý báo đúng 3 dòng" |
| US-01 #2 | R-M1-09, R-M1-10, R-M1-20 | BR-28 | "chạy hai lần cho cùng kết quả" |
| US-01 #3 | R-M1-15, R-M1-16 | BR-28, BR-33 | Lỗi 403 khi thiếu Q2 |
| US-01 #4 | R-M1-01, R-M1-02 | BR-28 | Từ chối tệp sai tiêu đề |

Cần xác nhận: nội dung và số dòng cụ thể của tệp kiểm thử có 3 dòng lỗi cố ý — Ban tổ chức và BA.
