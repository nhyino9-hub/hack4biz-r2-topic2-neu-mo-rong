# M1. Dữ liệu – 06. API

Tài liệu đặc tả API của module M1 do BA biên soạn, đối chiếu mã nguồn Backend nhánh `develop` và hợp đồng API v0.2 (`backend/CONTRACT.md`) ngày 19/12/2026. Bản một trang: `docs/overview/05_api_mot_trang.md`. Trạng thái endpoint dùng bốn giá trị: Đã có code; Hợp đồng v0.2; Đề xuất v0.3; Lộ trình. Tại 19/12/2026, cả năm endpoint của M1 thuộc trạng thái Lộ trình; module chưa có endpoint nào ở ba trạng thái còn lại.

## 1. Quy ước chung

| Quy ước | Giá trị |
|---|---|
| Tiền tố | `/api/*`; không dùng tiền tố cũ |
| Danh tính demo | Header `X-Demo-Actor-Id`, `X-Demo-Role`; actor và tài nguyên phải cùng cửa hàng |
| Chống ghi trùng | `Idempotency-Key` và `expected_version` cho API ghi theo hợp đồng v0.2; áp dụng cho lần nạp `commit` khi endpoint được bổ sung |
| Tiền | Số nguyên VND, không dùng số thực |
| Thời gian | ISO 8601 `+07:00`; ngày `YYYY-MM-DD` |
| Khung lỗi API ghi | `{"detail": {"code", "message"}}` |
| Khung lỗi API đọc | `{"detail": "..."}` dạng chuỗi, giữ nguyên theo hợp đồng v0.2 mục 14.7 |
| Vai trò | `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5); quyền đọc Q1 có ở cả ba vai trò demo |
| AI | Chỉ tư vấn (`advisory_only`); M1 không có API AI |

## 2. Danh sách endpoint

| Mã | Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Quy tắc nghiệp vụ (BR/R) | UC/US/SC |
|---|---|---|---|---|---|---|---|
| API-M1-01 | `POST` | `/api/merchants/{merchant_id}/imports` | Q2 (`SUBMITTER`) | Nạp tệp CSV cho một bảng ở chế độ `validate` hoặc `commit` | Lộ trình | BR-28, BR-33, R-M1-01 đến R-M1-16 | UC-01, D-07 |
| API-M1-02 | `GET` | `/api/merchants/{merchant_id}/imports` | Q1, Q2 (Q1 chỉ đọc) | Danh sách lần nạp của cửa hàng | Lộ trình | BR-28, R-M1-14, R-M1-15, R-M1-20 | D-07 |
| API-M1-03 | `GET` | `/api/imports/{import_id}` | Q1, Q2 (Q1 chỉ đọc) | Chi tiết một lần nạp, gồm cảnh báo toàn vẹn | Lộ trình | BR-28, R-M1-12, R-M1-17 | D-07 |
| API-M1-04 | `GET` | `/api/imports/{import_id}/errors` | Q1, Q2 (Q1 chỉ đọc) | Danh sách dòng lỗi, dòng trùng của một lần nạp | Lộ trình | BR-28, R-M1-08, R-M1-09, R-M1-11, R-M1-17 | D-07 |
| API-M1-05 | `GET` | `/api/import-templates/{table_code}` | Q2 (`SUBMITTER`) | Tải tệp CSV mẫu gồm đúng dòng tiêu đề của bảng | Lộ trình | BR-28, R-M1-01, R-M1-07, R-M1-19 | – |

Module M1 không có phương thức `PUT`, `PATCH`, `DELETE` (R-M1-20).

## 3. Chi tiết endpoint MVP

Module M1 không có endpoint trạng thái Đã có code, Hợp đồng v0.2 hoặc Đề xuất v0.3 tại 19/12/2026. Cả năm endpoint thuộc Lộ trình, đặc tả ở mục 4. Khi bổ sung vào hợp đồng, API ghi dùng khung lỗi `{"detail": {"code", "message"}}`, header danh tính demo và `Idempotency-Key` cho lần `commit`.

## 4. Endpoint lộ trình

| Đường dẫn mới | Mục đích | Quy tắc nghiệp vụ giữ từ thiết kế cũ | Lý do chưa có trong MVP |
|---|---|---|---|
| `POST /api/merchants/{merchant_id}/imports` | Nhận một tệp CSV cho một bảng, trả báo cáo lần nạp | Một tệp cho một bảng, tiêu đề khớp mẫu (R-M1-01); UTF-8, RFC 4180 (R-M1-02); kiểm kiểu, cột bắt buộc, miền mã, khóa ngoài (R-M1-03 đến R-M1-06); khóa tự nhiên chống trùng trong tệp và với dữ liệu đã nạp (R-M1-07 đến R-M1-10); một dòng lỗi không dừng cả lần nạp (R-M1-11); cảnh báo toàn vẹn `W_ORDER_TOTAL_MISMATCH`, `W_SETTLEMENT_TOTAL_MISMATCH`, `W_GL_UNBALANCED` (R-M1-12); lưu nguyên giá trị gốc (R-M1-13); ghi `evaluated_date` theo P-01 (R-M1-14); quyền Q2 và nhật ký kiểm toán (R-M1-15, R-M1-16); không trả dữ liệu người mua (R-M1-17); mã lỗi dòng `E_SCOPE`, `E_MISSING`, `E_FORMAT`, `E_DOMAIN`, `E_REF`, `E_CONFLICT`, `E_DUP_FILE`, `E_DUP_EXISTING` | Chưa có mã nguồn Backend trên `develop` tại 19/12/2026; MVP dùng bộ dữ liệu mẫu nạp sẵn để chạy đối soát |
| `GET /api/merchants/{merchant_id}/imports` | Danh sách lần nạp của cửa hàng, sắp xếp theo `created_at` giảm dần | Lọc theo bảng, trạng thái `COMPLETED`, `COMPLETED_WITH_ERRORS`, `REJECTED`, khoảng thời gian; phân trang; Q1 chỉ đọc (R-M1-15, R-M1-20) | Phụ thuộc API-M1-01 chưa có; chưa có bản ghi nạp để đọc |
| `GET /api/imports/{import_id}` | Chi tiết một lần nạp, gồm các bộ đếm và cảnh báo toàn vẹn | Trả `import_id`, `table_code`, `file_name`, `mode`, `status`, các bộ đếm dòng, `warnings[]`, `evaluated_date`, `created_by`, `created_at`, `finished_at`; không trả dữ liệu người mua (R-M1-12, R-M1-17); khác cửa hàng trả `NOT_FOUND` | Phụ thuộc API-M1-01 chưa có |
| `GET /api/imports/{import_id}/errors` | Danh sách dòng lỗi, dòng trùng của một lần nạp | Mỗi phần tử gồm `row_number`, `column`, `error_code`, `message`; không trả giá trị ô; lọc theo `error_code`, phân trang (R-M1-08, R-M1-09, R-M1-11, R-M1-17) | Phụ thuộc API-M1-01 chưa có |
| `GET /api/import-templates/{table_code}` | Trả tệp CSV mẫu gồm đúng dòng tiêu đề của bảng, không có dòng dữ liệu | Đúng 18 bảng tại R-M1-07; tên cột và thứ tự theo `docs/data-dictionary.md`; `table_code` ngoài danh mục trả `VALIDATION_ERROR` (R-M1-01, R-M1-19) | Phụ thuộc API-M1-01 chưa có; chưa có màn hình nạp dữ liệu trong MVP |

Ghi chú: đường dẫn mới đặt `{merchant_id}` trên đường dẫn; phạm vi cửa hàng kiểm theo `merchant_id` của tài nguyên và actor, khác cửa hàng trả `NOT_FOUND`. Dòng dữ liệu có `merchant_id` khác cửa hàng vẫn là lỗi dòng `E_SCOPE`, không phải lỗi HTTP (R-M1-15). Lỗi cấu trúc tệp (`FILE_EMPTY`, `TABLE_EMPTY`, `HEADER_MISMATCH`, `FILE_UNREADABLE`, `ROW_LIMIT_EXCEEDED`) trả `VALIDATION_ERROR` theo hợp đồng v0.2; mã lý do chi tiết giữ trong `message` khi dev chưa có trường mở rộng.

## 5. Luật nghiệp vụ theo quyết định 19/12/2026

Chỉ nêu các luật liên quan module M1.

| Luật | Áp dụng cho M1 | Chỗ hợp đồng v0.2 còn khác và yêu cầu dev |
|---|---|---|
| Không sửa, không xóa dữ liệu đã nạp; chỉ thêm bản ghi | Mọi thao tác ghi của M1 là thêm bản ghi; không có `PUT`, `PATCH`, `DELETE`; nạp lại cùng dữ liệu không tạo bản ghi, cảnh báo, số tiền trùng (BR-28, R-M1-10, R-M1-20) | Hợp đồng v0.2 chưa có endpoint nạp dữ liệu của M1; yêu cầu dev bổ sung vào hợp đồng khi triển khai |
| Chế độ mô phỏng không ghi đè chế độ chuẩn; thao tác ghi trong chế độ mô phỏng bị vô hiệu | Nạp dữ liệu khi thanh trên chung ở chế độ mô phỏng bị vô hiệu, trả `STATE_CONFLICT`; `evaluated_date` ở chế độ chuẩn luôn là P-01 `2026-12-02T23:59:59+07:00` (R-M1-14) | Hợp đồng v0.2 chưa mô tả chế độ mô phỏng cho API nạp; yêu cầu dev kiểm ngày và mốc đánh giá theo DEV-05 |
| Che dữ liệu người mua | Kết quả nạp và báo cáo lỗi không trả `customer_name`, `customer_phone_masked`, `payer_name`; dòng lỗi chỉ nêu `row_number`, `column`, `error_code`, `message` (R-M1-17) | Hợp đồng v0.2 đã có nguyên tắc không PII; yêu cầu dev kiểm ở endpoint nạp và báo cáo lỗi theo DEV-06 |
| Phạm vi cửa hàng và vai trò | Đường dẫn mới mang `{merchant_id}`; dòng có `merchant_id` khác cửa hàng là `E_SCOPE`; truy cập tài nguyên khác cửa hàng trả `NOT_FOUND` (R-M1-01, R-M1-15) | Phù hợp hợp đồng v0.2 (cross-shop trả `404 NOT_FOUND`); cần dev áp dụng khi bổ sung API |
| API ghi dùng danh tính demo, chống ghi trùng và nhật ký | `X-Demo-Actor-Id`, `X-Demo-Role`, `Idempotency-Key`; mọi lần nạp và lần bị chặn quyền đều ghi nhật ký (R-M1-16) | Hợp đồng v0.2 chưa có endpoint M1; yêu cầu dev dùng đúng header và khung lỗi `{"detail": {"code", "message"}}` khi bổ sung |

## 6. Ánh xạ mã lỗi

| Mã đặc tả cũ | Mã triển khai |
|---|---|
| `UNAUTHENTICATED` (401) | `ACTOR_REQUIRED` (401) |
| `PERMISSION_DENIED` (403) | `ROLE_FORBIDDEN` (403) |
| `CROSS_TENANT_DENIED` (403) | `NOT_FOUND` (404) |
| `NOT_FOUND` (404) | `NOT_FOUND` (404) |
| `INVALID_STATE` (409) | `STATE_CONFLICT` (409) |
| `VALIDATION_ERROR` (400) | `VALIDATION_ERROR` (422) |
| `BUSINESS_RULE_VIOLATION` (422, lỗi cấu trúc tệp) | `VALIDATION_ERROR` (422) |
| – (mới theo hợp đồng v0.2) | `IDEMPOTENCY_CONFLICT` (409) khi trùng `Idempotency-Key` với yêu cầu khác |

## Lịch sử thay đổi

| Ngày | Nội dung |
|---|---|
| 19/12/2026 | Viết lại theo mã nguồn Backend và hợp đồng v0.2; đổi đường dẫn cũ theo bảng ánh xạ; thêm trạng thái triển khai |
