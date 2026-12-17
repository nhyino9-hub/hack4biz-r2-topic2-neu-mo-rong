# M4. Phê duyệt – 04. Wireframe

Tài liệu đặc tả giao diện màn hình của module M4 theo danh mục màn hình BRD v1.1 mục 14.3. Module M4 có một màn hình: SC-4 Hàng chờ duyệt (P0).

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md).

### SC-4. Hàng chờ duyệt

| Thuộc tính | Giá trị |
|---|---|
| Module | M4 |
| Tầng | P0 |
| Mục đích | Người có quyền xem hàng chờ duyệt theo cấp, xem số cấp yêu cầu và vai trò từng cấp, duyệt hoặc từ chối từng cấp, gửi sau khi đủ cấp. |
| Quyền truy cập | Q1 xem; Q3 duyệt, từ chối, gửi; RM không truy cập SC-4 |
| API nguồn | GET /api/v1/approvals; GET /api/v1/approvals/{case_id}; POST /api/v1/approvals/{case_id}/decisions; POST /api/v1/approvals/{case_id}/send |

**Bố cục**

![SC-4. Hàng chờ duyệt](../../wireframe/html/img/SC-4.png)

Bản HTML: [SC-4.html](../../wireframe/html/SC-4.html)

**Mẫu theo cửa hàng**

| Cửa hàng | Hồ sơ | Cấp / vai trò | Số tiền | Trạng thái | Ghi chú |
|---|---|---|---|---|---|
| MCH-018 | ORD-00047 | 1/1, Quản lý | 418.460đ | Chờ duyệt cấp 1 | Hồ sơ 1 cấp; người duyệt cấp 1 là người duyệt cấp cuối và gửi |
| MCH-030 | ORD-01646 | 2/2, Chủ cửa hàng | 2.483.020đ | Chờ duyệt cấp 2 | Cửa hàng chỉ có một tài khoản Q3; hồ sơ dừng ở cấp 2, vẫn thuộc danh sách việc |

Ghi chú: khoản IN_TRANSIT ORD-02186 (MCH-018) không hiển thị trên SC-4; xác nhận "chờ" thực hiện trên SC-3 (M3) bởi người có Q3, gọi POST /api/v1/orders/{order_id}/hold-confirmation (M2, UC-06), không mở hồ sơ, không tính cấp.

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Tên màn hình, tên cửa hàng, tài khoản đang đăng nhập | "Hàng chờ duyệt", MCH-011, tên tài khoản lấy từ phiên | GET /api/v1/approvals |
| Bộ lọc | Chọn cấp, chọn trạng thái, ô tìm hồ sơ | Cấp 1, cấp 2; "Chờ duyệt cấp N", "Đã duyệt"; mã hồ sơ | GET /api/v1/approvals |
| Danh sách | Bảng hồ sơ chờ theo cấp | Mã hồ sơ, cấp hiện tại / số cấp yêu cầu, vai trò cấp hiện tại, số tiền thực thi, trạng thái "Chờ duyệt cấp N" | GET /api/v1/approvals |
| Chi tiết hồ sơ | Nháp và thông tin ma trận | Mã đơn, cửa hàng, mã nguyên nhân, đề xuất, số tiền, cờ thay đổi sổ sách, số cấp yêu cầu, vai trò từng cấp, người đã duyệt cấp trước, phiên bản C3 | GET /api/v1/approvals/{case_id} |
| Thanh hành động | Nút duyệt, từ chối, ô lý do, nút gửi | Cấp kế tiếp, vai trò cấp kế tiếp, trạng thái nút theo quyền và trạng thái hồ sơ | POST /api/v1/approvals/{case_id}/decisions; POST /api/v1/approvals/{case_id}/send |
| Thông báo | Lỗi, lý do bị chặn | "Tài khoản đã duyệt cấp 1", "Tài khoản đã sửa nháp không duyệt cấp cuối", "Chờ duyệt cấp 2: không có tài khoản hợp lệ khác" | Trường `error` của API |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem hàng chờ và chi tiết hồ sơ | Q1 | Hiển thị danh sách và chi tiết; không có nút duyệt, từ chối, gửi | 403 `PERMISSION_DENIED` (`details.required = Q1`); 403 `CROSS_TENANT_DENIED` |
| Duyệt cấp hiện tại | Q3 và vai trò được chỉ định cho cấp hiện tại | Ghi nhận duyệt; còn cấp thì "Chờ duyệt cấp k+1", đủ cấp thì "Đã duyệt" | 403 `PERMISSION_DENIED` (thiếu Q3, `details.required = Q3`, hoặc không có vai trò cấp); 403 `HARD_RULE_VIOLATION` (`details.rule = 2` hoặc `details.rule = 3`); 409 `INVALID_STATE` |
| Từ chối | Q3 và vai trò được chỉ định cho cấp hiện tại; lý do bắt buộc | Hồ sơ về "Phát hiện"; lý do ghi nhật ký | 403 `PERMISSION_DENIED`; 400 `VALIDATION_ERROR` (thiếu lý do); 409 `INVALID_STATE` |
| Gửi | Q3; tài khoản là người duyệt cấp cuối | Gửi bên thứ ba giả lập; hồ sơ "Đã gửi" rồi "Đang theo dõi" | 403 `PERMISSION_DENIED` (thiếu Q3 hoặc không phải người duyệt cấp cuối); 409 `INVALID_STATE` |
| Xác nhận "chờ" với khoản IN_TRANSIT | – | Không có trên SC-4; thực hiện trên SC-3 (M3), gọi POST /api/v1/orders/{order_id}/hold-confirmation (M2, UC-06); không mở hồ sơ, không tính cấp | – |
| Sửa nháp | Q2 | Không thực hiện tại SC-4; thực hiện tại SC-3 (M3) | – |
| Gọi API ghi bằng tài khoản dịch vụ AI | – | Bị chặn | 403 `HARD_RULE_VIOLATION` (`details.rule = 1`) |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có hồ sơ chờ duyệt" |
| Đang tải | Khung danh sách và chi tiết ở trạng thái chờ; hiển thị "Đang tải hàng chờ duyệt" |
| Lỗi | Thông báo lỗi theo trường `error`; nút Thử lại; danh sách hiển thị dữ liệu lần tải trước nếu có |
| AI không phản hồi | Không áp dụng: SC-4 không gọi AI; số liệu và trạng thái lấy từ bộ luật và C3 vẫn hiển thị |
| Chỉ xem (RM hoặc thiếu quyền) | Chỉ có Q1: ẩn nút Duyệt, Từ chối, Gửi; RM không truy cập SC-4; tài khoản có Q3 nhưng không có vai trò cấp hiện tại: thấy chi tiết, nút duyệt bị chặn với lý do |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, áp dụng cho mọi màn hình đọc kết quả đối soát; SC-4 không có ô chọn mô phỏng riêng. Trong chế độ mô phỏng nút Duyệt, Từ chối, Gửi bị vô hiệu, API trả 409 `INVALID_STATE` |
