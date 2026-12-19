# M1. Dữ liệu – 04. Wireframe

Tài liệu mô tả màn hình SC-8 (Nạp dữ liệu) của module M1 theo danh mục màn hình BRD v1.1 mục 14.3. SC-8 là màn hình duy nhất thuộc M1; điểm vào gồm mục "Nạp dữ liệu" ở thanh điều hướng trái (M1) và nút [Nạp dữ liệu] trên SC-1, hiển thị cho tài khoản có Q2 (D-07).

### SC-8. Nạp dữ liệu

| Thuộc tính | Giá trị |
|---|---|
| Module | M1 |
| Tầng | P0 |
| Mục đích | Nạp tệp CSV theo mẫu cho một bảng của cửa hàng, báo dòng hợp lệ, lỗi, thiếu, trùng và không cộng đúp khi nạp lại. |
| Quyền truy cập | Q2 nạp dữ liệu (bộ mẫu: Kế toán, Chủ cửa hàng). Q1 xem lịch sử nạp ở chế độ chỉ đọc (D-07). RM và Tuân thủ không mở được màn hình; API trả 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`). |
| API nguồn | POST /api/merchants/{merchant_id}/imports; GET /api/merchants/{merchant_id}/imports; GET /api/imports/{import_id}; GET /api/imports/{import_id}/errors; GET /api/import-templates/{table_code} |

**Bố cục**

![SC-8. Nạp dữ liệu](../../wireframe/html/img/SC-8.png)

Bản HTML: [SC-8.html](../../wireframe/html/SC-8.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Tên cửa hàng, vai trò, ngày đánh giá, chế độ | MCH-018; Kế toán (Q2); 02/12/2026; Chuẩn (P-01) | Phiên đăng nhập; GET /api/merchants/{merchant_id}/imports |
| 1. Chọn dữ liệu | Ô chọn bảng | Danh sách 18 bảng tại R-M1-07, ví dụ `sales_orders` | GET /api/import-templates/{table_code} |
| 1. Chọn dữ liệu | Nút "Tải tệp mẫu CSV" | Tệp tiêu đề theo `docs/data-dictionary.md` | GET /api/import-templates/{table_code} |
| 1. Chọn dữ liệu | Ô chọn tệp | Tên tệp, ví dụ `sales_orders.csv`; chỉ nhận `.csv` | – |
| 1. Chọn dữ liệu | Ô chọn chế độ | (o) Kiểm tra trước (`validate`); ( ) Nạp ngay (`commit`) | – |
| 1. Chọn dữ liệu | Nút "Kiểm tra", "Nạp" | Nút "Nạp" mờ khi chưa chọn tệp | POST /api/merchants/{merchant_id}/imports |
| 2. Kết quả | Dòng trạng thái | `import_id`, trạng thái `COMPLETED`, `COMPLETED_WITH_ERRORS`, `REJECTED` | POST /api/merchants/{merchant_id}/imports; GET /api/imports/{import_id} |
| 2. Kết quả | Bốn bộ đếm | Hợp lệ (đã ghi), Lỗi, Thiếu, Trùng | POST /api/merchants/{merchant_id}/imports |
| 2. Kết quả | Bảng dòng lỗi | Dòng, Cột, Loại, Lý do; không hiển thị giá trị cột dữ liệu người mua | GET /api/imports/{import_id}/errors |
| 2. Kết quả | Dòng cảnh báo toàn vẹn | Mã `W_ORDER_TOTAL_MISMATCH`, `W_SETTLEMENT_TOTAL_MISMATCH`, `W_GL_UNBALANCED` hoặc "không có" | GET /api/imports/{import_id} |
| 3. Lịch sử | Danh sách lần nạp gần nhất | Mã lần nạp, tên tệp, trạng thái, liên kết "Xem chi tiết" | GET /api/merchants/{merchant_id}/imports |
| 3. Lịch sử | Liên kết "Xem chi tiết" | Mở bảng kết quả của lần nạp đã chọn | GET /api/imports/{import_id}/errors |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Mở SC-8 | Q2 (bộ mẫu: Kế toán, Chủ cửa hàng); Q1 mở ở chế độ chỉ đọc khối lịch sử nạp (D-07) | Hiển thị màn hình và lịch sử nạp | Thiếu Q2 ở thao tác nạp: API trả 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`), màn hình báo "Không đủ quyền nạp dữ liệu", ghi nhật ký |
| Tải tệp mẫu theo bảng | Q2 | Trả tệp CSV mẫu đúng tiêu đề | `table_code` ngoài danh mục: 422 `VALIDATION_ERROR` (`details.reason = "TABLE_UNSUPPORTED"`) |
| Kiểm tra trước (`mode = validate`) | Q2 | Báo cáo dự kiến: hợp lệ, lỗi, thiếu, trùng; không ghi bảng đích | Thiếu Q2: 403 `ROLE_FORBIDDEN`; chưa chọn bảng hoặc tệp: nút mờ |
| Nạp dữ liệu (`mode = commit`) | Q2 | Ghi dòng hợp lệ; trả báo cáo; `valid_rows = 0` khi không có dòng hợp lệ | Thiếu Q2: 403 `ROLE_FORBIDDEN`; tệp sai cấu trúc: 422 `BUSINESS_RULE_VIOLATION`, `status = REJECTED`; thanh trên chung ở chế độ mô phỏng: 409 `STATE_CONFLICT`, thao tác nạp bị vô hiệu |
| Nạp lại cùng tệp | Q2 | Kết quả phân loại giống lần đầu; mọi dòng từng hợp lệ thành trùng; không cộng tiền | Thiếu Q2: 403 `ROLE_FORBIDDEN` |
| Xem chi tiết dòng lỗi của một lần nạp | Q1, Q2 (Q1 chỉ đọc) | Danh sách dòng lỗi theo trang | Thiếu quyền: 403 `ROLE_FORBIDDEN`; `import_id` không thuộc cửa hàng phiên: 404 `NOT_FOUND` (`details.resource = "import"`) |
| Xem lịch sử nạp | Q1, Q2 (Q1 chỉ đọc) | Danh sách lần nạp của cửa hàng | Thiếu quyền: 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Khối 1 sẵn sàng với bảng `sales_orders` mặc định; khối 3 ghi "Chưa có lần nạp nào"; khối 2 ẩn |
| Đang tải | Nút "Nạp"/"Kiểm tra" khóa, nhãn "Đang kiểm tra…"; khối 2 hiện ô chờ; khối 3 làm mờ danh sách |
| Lỗi | Thanh thông báo kèm mã lỗi và thông điệp, ví dụ `BUSINESS_RULE_VIOLATION` (`details.reason = "HEADER_MISMATCH"`): "Tiêu đề tệp không khớp tệp mẫu của bảng sales_orders"; giữ tệp đã chọn để nạp lại |
| AI không phản hồi | Không áp dụng: SC-8 không có AI, F-07 không áp dụng cho M1 |
| Chỉ xem (RM hoặc thiếu quyền) | RM và Tuân thủ không mở được SC-8. Tài khoản chỉ có Q1 xem lịch sử nạp ở chế độ chỉ đọc (D-07): ẩn nút "Kiểm tra", "Nạp", "Chọn tệp", chỉ hiện khối 3. Tài khoản thiếu quyền nhận 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`), thông báo "Không đủ quyền nạp dữ liệu" |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung, không có ô chọn mô phỏng riêng trên SC-8. Trong chế độ mô phỏng thao tác nạp dữ liệu bị vô hiệu, API trả 409 `STATE_CONFLICT`; kết quả chế độ chuẩn không bị ghi đè |

Ghi chú dữ liệu trong khung: mã cửa hàng MCH-018, bảng `sales_orders`, ngày đánh giá 02/12/2026 theo P-01 và số dòng lỗi 3 lấy từ tình huống kiểm thử của BR-28. Dòng 12, 18, 19 trong bảng lỗi là số dòng minh họa. Cần xác nhận: nội dung và số dòng cụ thể của tệp kiểm thử có 3 dòng lỗi cố ý — Ban tổ chức và BA; các ô `__` là bộ đếm do API trả, chưa có giá trị trong nguồn.
