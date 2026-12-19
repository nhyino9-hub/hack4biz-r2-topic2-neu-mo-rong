# M2. Đối soát – 04. Wireframe

Tài liệu mô tả màn hình thuộc module M2 theo danh mục màn hình BRD v1.1: SC-2 Việc cần xử lý (P0). Màn hình code tương ứng: `Home.tsx` ("Việc cần làm") và `Orders.tsx` (nhánh `develop`). SC-3 thuộc màn hình M3; M2 cung cấp dữ liệu đơn và khối tiền cho SC-3 qua `GET /api/orders/{order_id}` (D-06); hồ sơ và đề xuất hiện hành (`action_id`) lấy qua `GET /api/orders/{order_id}` của M3.

### SC-2. Việc cần xử lý

| Thuộc tính | Giá trị |
|---|---|
| Module | M2 |
| Tầng | P0 |
| Vai trò trang | Trang đầu sau đăng nhập. |
| Mục đích | Hiển thị khối cảnh báo ở đầu trang (AL-00 đến AL-04 của F-28, mới nhất trước); danh sách ngoại lệ sắp theo ưu tiên QT-01 trước, mỗi dòng có kết luận một dòng của AI (AI L1 tự chạy khi hồ sơ mở), người phụ trách có tên, số tiền, hạn, trạng thái hồ sơ; khoản IN_TRANSIT còn trong hạn giữ nhãn "Trong hạn – Chưa tới hạn, không đòi", không có thao tác khiếu nại; lọc theo trạng thái đối soát, trạng thái hồ sơ, kênh, bên giữ tiền, mã nguyên nhân; hai cột trạng thái tách riêng (D-04). |
| Quyền truy cập | Q1 xem và lọc; Q2 chạy hằng ngày bằng nút [Chạy hằng ngày] trên thanh trên chung (mục 5.1); Q3 không thao tác trên SC-2 (xác nhận "chờ" mở tại SC-3, chỉ người có Q3 với vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`); RM không có phạm vi SC-2; thiếu quyền nhận 403 `ROLE_FORBIDDEN`. |
| API nguồn | GET /api/merchants/{merchant_id}/orders; GET /api/merchants/{merchant_id}/alerts; PATCH /api/alerts/{alert_id}; POST /api/merchants/{merchant_id}/daily-runs; GET /api/merchants/{merchant_id}/daily-report |
| Màn hình code | `Home.tsx` ("Việc cần làm"); `Orders.tsx` (nhánh `develop`) |

**Bố cục**

![SC-2. Việc cần xử lý](../../wireframe/html/img/SC-2.png)

Bản HTML: [SC-2.html](../../wireframe/html/SC-2.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thanh trên chung | Chuông cảnh báo, nút [Chạy hằng ngày] cho người có Q2, ngày đánh giá, nhãn chế độ | Số cảnh báo chưa xem; MCH-018; 02/12/2026; "Chuẩn" hoặc "Mô phỏng" | GET /api/merchants/{merchant_id}/alerts; POST /api/merchants/{merchant_id}/daily-runs |
| Khối cảnh báo | Khối cảnh báo ở đầu trang (F-28) | AL-00 đến AL-04, mới nhất trước; mức Cao hoặc Trung bình; nội dung mẫu; mã hồ sơ hoặc mã đơn liên quan; trạng thái Mới, Đã xem, Đã xử lý | GET /api/merchants/{merchant_id}/alerts |
| Bộ lọc | Danh sách thả trạng thái đối soát, trạng thái hồ sơ, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT | Giá trị danh mục từ dữ liệu đã nạp; mặc định "Tất cả" | GET /api/merchants/{merchant_id}/orders |
| Bảng danh sách | Cột QT, Mã đơn, Nguyên nhân, Kết luận AI L1, Người phụ trách, Số tiền, Hạn, Trạng thái đối soát, Trạng thái hồ sơ | QT-03; ORD-00047; COD_NOT_REMITTED; kết luận một dòng của AI L1; tên người phụ trách theo C5; 418.460đ; 15/09/2026; Quá hạn; Đang theo dõi; QT-05; ORD-02186; IN_TRANSIT; 120.990đ; 03/12/2026; Trong hạn – Chưa tới hạn, không đòi; – | GET /api/merchants/{merchant_id}/orders |
| Kết luận AI L1 | Dòng kết luận một dòng của AI cho mỗi ngoại lệ | AI L1 tự chạy khi hồ sơ mở; ví dụ "Đơn COD quá hạn từ 16/09/2026, cần gửi yêu cầu J&T"; nhãn "Do AI soạn, cần người duyệt" | GET /api/merchants/{merchant_id}/orders |
| Thanh tổng hợp | Số đơn, còn thiếu, tiền đang rủi ro | 2 đơn; còn thiếu 418.460đ; tiền đang rủi ro 418.460đ (không gồm IN_TRANSIT) | GET /api/merchants/{merchant_id}/orders |
| Nhãn khoản trong hạn | Thay chỗ nút khiếu nại | Khoản IN_TRANSIT còn trong hạn giữ nhãn "Trong hạn – Chưa tới hạn, không đòi"; không có thao tác khiếu nại | GET /api/merchants/{merchant_id}/orders |
| Nút chi tiết | Mở SC-3 (M3) | Mã đơn được chọn; dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc, đề xuất hiện hành `action_id` theo D-06 | GET /api/orders/{order_id} |
| Nút [Chạy hằng ngày] | Gọi chạy đối soát tại ngày đánh giá (Q2) trên thanh trên chung | Lần chạy mới, giữ phiên bản; lưu cảnh báo, cập nhật chuông, tạo bản tin; không tạo cảnh báo trùng | POST /api/merchants/{merchant_id}/daily-runs |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem việc cần xử lý | Q1 | Tải khối cảnh báo và bảng theo cửa hàng phiên và ngày đánh giá | 401 `ACTOR_REQUIRED` chưa đăng nhập; 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`) thiếu Q1 |
| Lọc danh sách | Q1 | Gọi lại API với tham số lọc; giữ thứ tự QT | 422 `VALIDATION_ERROR` tham số sai hoặc mã ngoài 22 mã; 403 `ROLE_FORBIDDEN` |
| Chạy hằng ngày | Q2 | Gọi `POST /api/merchants/{merchant_id}/daily-runs` với `as_of_date` và `mode = standard`; lưu cảnh báo, cập nhật chuông, tạo bản tin | 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`); 409 `STATE_CONFLICT` khi thanh trên chung ở chế độ mô phỏng hoặc khi yêu cầu ghi đè chế độ chuẩn |
| Chuyển trạng thái cảnh báo | Q1 cho Mới → Đã xem; người phụ trách có Q1 hoặc người có Q2 cho Đã xem → Đã xử lý | Gọi `PATCH /api/alerts/{alert_id}`; ghi nhật ký kiểm toán | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` với cảnh báo mô phỏng; 404 `NOT_FOUND` với cảnh báo cửa hàng khác |
| Mở chi tiết đơn | Q1 | Mở SC-3 (M3); dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc và đề xuất hiện hành lấy từ `GET /api/orders/{order_id}` (D-06) | 404 `NOT_FOUND` (`details.resource = "order"`) đơn không thuộc cửa hàng phiên; 403 `ROLE_FORBIDDEN` |
| Khiếu nại từ SC-2 | Không có trên SC-2 | Khoản IN_TRANSIT còn trong hạn không có thao tác khiếu nại; thao tác xác nhận "chờ" mở tại SC-3 với Q3 (`APPROVER_L1` hoặc `APPROVER_L2`); xác nhận nhiều đơn một lần thuộc lộ trình | 409 `ORDER_IN_TRANSIT_LOCKED` khi gọi trực tiếp API tạo hồ sơ khiếu nại với đơn đang khóa; 403 `ROLE_FORBIDDEN` khi thiếu Q3 |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Dòng "Không có việc cần xử lý trong kỳ"; giữ nguyên bộ lọc và thanh tổng hợp bằng 0 |
| Đang tải | Khung chờ tại khối cảnh báo và bảng; khóa nút chi tiết và nút [Chạy hằng ngày] |
| Lỗi | Thông báo lỗi kèm mã lỗi và nút "Thử lại"; giữ bộ lọc đã chọn |
| AI không phản hồi | Số liệu của luật và danh sách vẫn hiển thị; dòng kết luận AI L1 ghi "AI không phản hồi" |
| Chỉ xem (RM hoặc thiếu quyền) | RM không có phạm vi SC-2; tài khoản thiếu Q1 nhận 403 `ROLE_FORBIDDEN` và chỉ thấy thông báo thiếu quyền, không thấy dữ liệu |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung (M5), SC-2 không có ô chọn mô phỏng riêng. Tiêu đề hiển thị "Mô phỏng · T3 04/12/2026"; trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT`, nút [Chạy hằng ngày] bị vô hiệu; kết quả mô phỏng lưu riêng, không ghi đè chế độ chuẩn; chọn lại T2 hiển thị kết quả chuẩn |

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Tên SC-2 | Danh sách đơn lệch | Việc cần xử lý; trang đầu sau đăng nhập | Quyết định 19/12/2026 |
| Khối cảnh báo | Không có | Khối cảnh báo ở đầu trang gồm AL-00 đến AL-04 của F-28, mới nhất trước; chuông cảnh báo trên thanh trên chung | Quyết định 19/12/2026 |
| Danh sách ngoại lệ | Cột QT, Mã đơn, Nguyên nhân, Số tiền, Hạn, Trạng thái đối soát, Trạng thái hồ sơ | Thêm kết luận một dòng của AI L1 (AI tự chạy khi hồ sơ mở) và người phụ trách có tên; sắp ưu tiên QT-01 trước | Quyết định 19/12/2026 |
| Khoản IN_TRANSIT | Nhãn "Trong hạn – Chưa tới hạn, không đòi", không nút khiếu nại | Giữ nguyên | Quyết định 19/12/2026 |
| Nút chạy | Nút chạy lại trên màn hình | Nút [Chạy hằng ngày] trên thanh trên chung cho người có Q2 | F-28 |
| Màn hình code | Không ghi | `Home.tsx` ("Việc cần làm") và `Orders.tsx` (nhánh `develop`) | Quyết định 19/12/2026 |
| Đường dẫn API | Đường dẫn cũ có tiền tố phiên bản: GET orders/exceptions; POST reconciliation/evaluate; GET orders/{order_id}; GET cases/{case_id} | GET `/api/merchants/{merchant_id}/orders`; POST `/api/merchants/{merchant_id}/daily-runs`; GET `/api/merchants/{merchant_id}/alerts`; PATCH `/api/alerts/{alert_id}`; GET `/api/orders/{order_id}` | Bảng ánh xạ API 19/12/2026 |
| Mã lỗi | Mã lỗi cũ theo bộ chung trước 19/12/2026 | `ACTOR_REQUIRED`, `ROLE_FORBIDDEN`, `STATE_CONFLICT`, `ORDER_IN_TRANSIT_LOCKED`, `VALIDATION_ERROR` 422 | Bảng ánh xạ mã lỗi 19/12/2026 |
