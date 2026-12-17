# M2. Đối soát – 04. Wireframe

Tài liệu mô tả màn hình thuộc module M2 theo danh mục màn hình BRD v1.1: SC-2 Danh sách đơn lệch (P0). SC-3 thuộc màn hình M3; M2 cung cấp dữ liệu đơn và khối tiền cho SC-3 qua `GET /api/v1/orders/{order_id}` (D-06), hồ sơ do M3 trả qua `GET /api/v1/cases/{case_id}` nếu có.

### SC-2. Danh sách đơn lệch

| Thuộc tính | Giá trị |
|---|---|
| Module | M2 |
| Tầng | P0 |
| Mục đích | Hiển thị và lọc các đơn lệch theo trạng thái đối soát, trạng thái hồ sơ, kênh, bên giữ tiền, mã nguyên nhân; xếp theo thứ tự QT; hai cột trạng thái tách riêng (D-04); khoản IN_TRANSIT hiển thị "Trong hạn – Chưa tới hạn, không đòi", không có nút khiếu nại. |
| Quyền truy cập | Q1 xem và lọc; Q2 chạy lại đối soát (mục 5.1); Q3 không thao tác trên SC-2 (xác nhận "chờ" mở tại SC-3); RM không có phạm vi SC-2; thiếu quyền nhận 403 `PERMISSION_DENIED`. |
| API nguồn | GET /api/v1/orders/exceptions; POST /api/v1/reconciliation/evaluate |

**Bố cục**

![SC-2. Danh sách đơn lệch](../../wireframe/html/img/SC-2.png)

Bản HTML: [SC-2.html](../../wireframe/html/SC-2.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thanh tiêu đề | Tên màn hình, cửa hàng, ngày đánh giá, nhãn chế độ | MCH-018; 02/12/2026; "Chuẩn" hoặc "Mô phỏng" | GET /api/v1/orders/exceptions |
| Bộ lọc | Danh sách thả trạng thái đối soát, trạng thái hồ sơ, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT | Giá trị danh mục từ dữ liệu đã nạp; mặc định "Tất cả" | GET /api/v1/orders/exceptions |
| Bảng danh sách | Cột QT, Mã đơn, Nguyên nhân, Số tiền, Hạn, Trạng thái đối soát, Trạng thái hồ sơ | QT-03; ORD-00047; COD_NOT_REMITTED; 418.460đ; 15/09/2026; Quá hạn; Đang theo dõi; QT-05; ORD-02186; IN_TRANSIT; 120.990đ; 03/12/2026; Trong hạn – Chưa tới hạn, không đòi; – | GET /api/v1/orders/exceptions |
| Thanh tổng hợp | Số đơn, còn thiếu, tiền đang rủi ro | 2 đơn; còn thiếu 418.460đ; tiền đang rủi ro 418.460đ (không gồm IN_TRANSIT) | GET /api/v1/orders/exceptions |
| Nhãn khoản trong hạn | Thay chỗ nút khiếu nại | Khoản IN_TRANSIT còn trong hạn hiển thị "Trong hạn – Chưa tới hạn, không đòi"; không có thao tác khiếu nại | GET /api/v1/orders/exceptions |
| Nút chi tiết | Mở SC-3 (M3) | Mã đơn được chọn; dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc theo D-06 | GET /api/v1/orders/{order_id} |
| Nút chạy lại | Gọi đối soát tại ngày đánh giá (Q2) | Lần chạy mới, giữ phiên bản; không tạo cảnh báo trùng | POST /api/v1/reconciliation/evaluate |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem danh sách | Q1 | Tải bảng theo cửa hàng phiên và ngày đánh giá | 401 `UNAUTHENTICATED` chưa đăng nhập; 403 `PERMISSION_DENIED` (`details.required = "Q1"`) thiếu Q1 |
| Lọc danh sách | Q1 | Gọi lại API với tham số lọc; giữ thứ tự QT | 400 `VALIDATION_ERROR` tham số sai hoặc mã ngoài 22 mã; 403 `PERMISSION_DENIED` |
| Mở chi tiết đơn | Q1 | Mở SC-3 (M3); dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc lấy từ `GET /api/v1/orders/{order_id}`, hồ sơ lấy từ `GET /api/v1/cases/{case_id}` của M3 nếu có (D-06) | 404 `NOT_FOUND` (`details.resource = "order"`) đơn không thuộc cửa hàng phiên; 403 `PERMISSION_DENIED` |
| Chạy lại đối soát | Q2 (mục 5.1) | Tạo lần chạy mới theo phiên bản; chạy lại không tạo cảnh báo trùng | 403 `PERMISSION_DENIED` (`details.required = "Q2"`); 409 `INVALID_STATE` khi thanh trên chung ở chế độ mô phỏng hoặc khi yêu cầu ghi đè chế độ chuẩn |
| Khiếu nại từ SC-2 | Không có trên SC-2 | Nút khóa với khoản IN_TRANSIT; thao tác xác nhận "chờ" mở tại SC-3 với Q3 | 422 `BUSINESS_RULE_VIOLATION` (`details.reason = "APPEAL_LOCKED"`) khi gọi trực tiếp API tạo hồ sơ khiếu nại với đơn đang khóa |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Dòng "Không có đơn lệch trong kỳ"; giữ nguyên bộ lọc và thanh tổng hợp bằng 0 |
| Đang tải | Khung bảng chờ; khóa nút chi tiết và nút chạy lại |
| Lỗi | Thông báo lỗi kèm mã lỗi và nút "Thử lại"; giữ bộ lọc đã chọn |
| AI không phản hồi | Không áp dụng: SC-2 không gọi AI; AI L1 tại M3 chỉ đọc kết quả đã che dữ liệu (F-07) |
| Chỉ xem (RM hoặc thiếu quyền) | RM không có phạm vi SC-2; tài khoản thiếu Q1 nhận 403 `PERMISSION_DENIED` và chỉ thấy thông báo thiếu quyền, không thấy dữ liệu |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung (M5), SC-2 không có ô chọn mô phỏng riêng. Tiêu đề hiển thị "Mô phỏng · T3 04/12/2026"; trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả 409 `INVALID_STATE`, nút "Chạy lại đối soát" bị vô hiệu; kết quả mô phỏng lưu riêng, không ghi đè chế độ chuẩn; chọn lại T2 hiển thị kết quả chuẩn |
