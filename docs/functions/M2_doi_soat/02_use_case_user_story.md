# M2. Đối soát – 02. Use case và user story

Tài liệu ghi danh mục use case của module M2, luồng chính, luồng thay thế, ngoại lệ, hậu điều kiện của từng use case tầng P0 và danh sách user story kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Nguồn nội dung: BRD v1.1.

## 1. Danh mục use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-03 | Xem dự báo tiền về | Người có Q1 | Số tiền ròng và ngày tiền về dự kiến từng đơn (P0); lịch theo ngày, tuần (P1) | SC-3; SC-11 | BR-07, BR-08, BR-09 | P0, P1 |
| UC-04 | Xem danh sách đơn lệch | Người có Q1 | Lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT | SC-2 | BR-01, BR-14 | P0 |
| UC-06 | Xử lý đơn còn trong hạn | Người có Q3 | Nhãn "Chưa tới hạn, không đòi", khóa khiếu nại; một người có Q3 xác nhận "chờ đến ngày X" | SC-3 | BR-19 | P0 |
| UC-14 | Theo dõi theo ngày đánh giá | Người có Q1 | Chọn mốc T2 hoặc T3; nhãn "Mô phỏng"; so trạng thái trước và sau | SC-1 | BR-10 | P1 |

Ghi chú: UC-03 P1 (lịch theo ngày, tuần, SC-11) thuộc M5; M2 cung cấp dữ liệu F-02a. UC-06 thao tác tại SC-3 (M3); M2 sở hữu luật trạng thái "chờ".

## 2. UC-03. Xem dự báo tiền về (P0, P1)

- Actor chính: người có Q1.
- Tiền điều kiện: đã đăng nhập; phiên có cửa hàng; đơn tồn tại trong phạm vi cửa hàng phiên.
- Luồng chính (P0, SC-3):
  1. Người dùng mở SC-3 của đơn.
  2. Giao diện gọi `GET /api/v1/orders/{order_id}?eval_date=2026-12-02` để lấy đơn, khối tiền, nguyên nhân và dòng gốc (D-06).
  3. Backend kiểm quyền Q1 và phạm vi cửa hàng theo phiên.
  4. Backend gọi bộ luật tính `seller_basis`, `contract_net_vnd`, ngày tiền về dự kiến, ân hạn, quá hạn theo R-M2-04 đến R-M2-08.
  5. Bộ luật trả khối tiền kèm dòng gốc và khóa nối.
  6. Giao diện hiển thị số tiền ròng, ngày dự kiến, nhãn quá hạn hoặc "Chưa tới hạn, không đòi".
- Luồng thay thế:
  - Luồng P1 (SC-11): người dùng mở lịch tiền về theo ngày hoặc tuần; M5 đọc kết quả F-02a của các đơn; M2 không giữ màn hình riêng.
  - Đơn COD chưa xác nhận hãng thu: hiển thị "Chưa có ngày dự kiến"; dùng lịch dự kiến nội bộ nếu giao dịch đang bị giữ.
  - Đơn còn trong hạn: hiển thị nhãn "Chưa tới hạn, không đòi".
- Ngoại lệ:
  - Thiếu Q1: Backend trả 403 `PERMISSION_DENIED` (`details.required = "Q1"`); giao diện thông báo thiếu quyền, không hiển thị số liệu.
  - Chưa đăng nhập: Backend trả 401 `UNAUTHENTICATED`.
  - `order_id` không thuộc cửa hàng phiên: Backend trả 404 `NOT_FOUND` (`details.resource = "order"`).
  - Đơn chưa có kết quả đối soát tại ngày đánh giá: Cần xác nhận: hành vi trả về (đề xuất bộ luật tính tại chỗ và gắn nhãn chưa chốt; BA/Backend xác nhận).
- Hậu điều kiện: khối tiền hiển thị đúng số thực nhận và ngày dự kiến; không ghi dữ liệu nghiệp vụ; không trả dữ liệu người mua.
- BR: BR-07, BR-08, BR-09; tham số P-02, P-03, P-04.

## 3. UC-04. Xem danh sách đơn lệch (P0)

- Actor chính: người có Q1.
- Tiền điều kiện: đã đăng nhập; phiên có cửa hàng; có kết quả đối soát F-02b tại ngày đánh giá (mặc định P-01).
- Luồng chính:
  1. Người dùng mở SC-2.
  2. Giao diện gọi `GET /api/v1/orders/exceptions` với bộ lọc mặc định (trạng thái, kênh, bên giữ tiền, mã nguyên nhân).
  3. Backend kiểm quyền Q1 và lọc theo `merchant_id` từ phiên.
  4. Bộ luật áp dụng phân loại, mã nguyên nhân và thứ tự ưu tiên QT-01 đến QT-05 (R-M2-10, R-M2-14).
  5. Backend trả danh sách kèm trạng thái đối soát, trạng thái hồ sơ, số cần đòi, tiền đang rủi ro và tổng hợp.
  6. Giao diện hiển thị bảng hai cột trạng thái riêng (D-04); khoản IN_TRANSIT hiển thị "Trong hạn – Chưa tới hạn, không đòi", không có nút khiếu nại.
- Luồng thay thế:
  - Người dùng đổi một hoặc nhiều bộ lọc: giao diện gọi lại API với tham số mới; thứ tự QT giữ nguyên.
  - Người dùng chọn một dòng: mở SC-3 (M3); SC-3 đọc `GET /api/v1/orders/{order_id}` (M2) và `GET /api/v1/cases/{case_id}` (M3, nếu có) (D-06).
  - Không có đơn lệch: hiển thị trạng thái rỗng, giữ bộ lọc.
- Ngoại lệ:
  - Thiếu Q1: 403 `PERMISSION_DENIED` (`details.required = "Q1"`); chưa đăng nhập: 401 `UNAUTHENTICATED`.
  - Tham số lọc sai hoặc mã nguyên nhân ngoài 22 mã: 400 `VALIDATION_ERROR` kèm trường lỗi.
  - Khoản tiền mặt chênh két: hiển thị nhãn "chưa đối soát", không mở hồ sơ trong MVP.
- Hậu điều kiện: danh sách đúng thứ tự QT; không tạo cảnh báo trùng khi mở lại.
- BR: BR-01, BR-14, BR-11; tham số P-06, P-07, P-09.

## 4. UC-06. Xử lý đơn còn trong hạn (P0)

- Actor chính: người có Q3 (người có Q1 xem).
- Tiền điều kiện: đơn có mã IN_TRANSIT; ngày đánh giá chưa vượt ngày dự kiến cộng 1 ngày làm việc (R-M2-07); đơn chưa mở hồ sơ khiếu nại.
- Luồng chính:
  1. Người dùng mở SC-3 của đơn (ví dụ ORD-02186 tại ngày đánh giá 02/12/2026).
  2. Giao diện hiển thị "Chưa tới hạn, không đòi"; nút khiếu nại bị khóa; ngày kiểm lại sau 03/12/2026.
  3. Người có Q3 bấm "Xác nhận chờ đến ngày X".
  4. Giao diện gọi `POST /api/v1/orders/{order_id}/hold-confirmation` kèm ngày xác nhận.
  5. Backend kiểm quyền Q3, phạm vi cửa hàng và trạng thái còn trong hạn.
  6. Backend ghi nhận tên tài khoản và thời điểm; không yêu cầu cấp duyệt thứ hai; ghi nhật ký kiểm toán.
  7. Giao diện hiển thị xác nhận và ngày kiểm lại.
- Luồng thay thế:
  - Người dùng chỉ có Q1: nút "Xác nhận chờ" ẩn; chỉ xem trạng thái.
  - Ngày đánh giá đã vượt ân hạn: đơn chuyển "Quá hạn" theo R-M2-16; không còn là khoản chờ.
- Ngoại lệ:
  - Tài khoản không có Q3 bấm "Xác nhận chờ": Backend trả 403 `PERMISSION_DENIED` (`details.required = "Q3"`).
  - Đơn không tồn tại hoặc khác cửa hàng phiên: 404 `NOT_FOUND` (`details.resource = "order"`).
  - Gọi trực tiếp API tạo hồ sơ khiếu nại khi đơn đang khóa khiếu nại: Backend từ chối 422 `BUSINESS_RULE_VIOLATION` (`details.reason = "APPEAL_LOCKED"`).
  - Đơn đã quá hạn: 422 `BUSINESS_RULE_VIOLATION` (`details.reason = "NOT_IN_TRANSIT"`).
  - Thanh trên chung ở chế độ mô phỏng: Backend trả 409 `INVALID_STATE`; thao tác xác nhận "chờ" bị vô hiệu (D-03).
- Hậu điều kiện: nhật ký có tên tài khoản, thời điểm và ngày kiểm lại; không tạo cấp duyệt thứ hai; không đổi vòng đời hồ sơ theo mục 7 tài liệu quy ước.
- BR: BR-19, BR-08; tham số P-03, P-05; C3 (dòng xác nhận "chờ").

## 5. UC-14. Theo dõi theo ngày đánh giá (P1)

- Actor chính: người có Q1.
- Tiền điều kiện: có kết quả chế độ chuẩn tại T2 02/12/2026.
- Luồng chính:
  1. Người dùng chọn mốc T2 hoặc T3 trên bộ chọn ngày đánh giá tại SC-1 (M5).
  2. Giao diện hiển thị kết quả T2 chuẩn hoặc nhãn "Mô phỏng" khi chọn T3 04/12/2026.
  3. Với T3, giao diện gọi `POST /api/v1/reconciliation/simulate` với `eval_date=2026-12-04`.
  4. Backend chạy lại bộ luật với ngày đánh giá T3, lưu kết quả riêng, không ghi đè chế độ chuẩn.
  5. Giao diện hiển thị trạng thái trước và sau, nêu thay đổi (ví dụ ORD-02186 từ "Trong hạn" sang "Quá hạn").
- Luồng thay thế: chọn lại T2 trả về kết quả chuẩn đã lưu; không tạo cảnh báo trùng.
- Ngoại lệ: thiếu Q1 trả 403 `PERMISSION_DENIED` (`details.required = "Q1"`); yêu cầu ghi đè chế độ chuẩn trả 409 `INVALID_STATE` (`details.reason = "OVERWRITE_STANDARD_FORBIDDEN"`); nạp sao kê bổ sung bị cắt khi trễ tiến độ.
- Hậu điều kiện: kết quả mô phỏng lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; chế độ chuẩn không đổi.
- BR: BR-10; tham số P-01.

## 6. User story và tiêu chí nghiệm thu

### US-02 (UC-03, P0)

Vai trò: người có Q1. Nhu cầu: biết số tiền ròng và ngày tiền về dự kiến của từng đơn. Mục đích: xác định đơn quá hạn.

- Cho trước ORD-00047 (đặt 02/09/2026, COD qua J&T thu 436.000đ, hợp đồng 1,5% + 11.000đ, SLA 7 ngày làm việc); Khi chạy đối soát tại ngày đánh giá 02/12/2026; Thì số cần đòi là 418.460đ, ngày dự kiến 14/09/2026, đơn quá hạn.
- Cho trước đơn đặt vào ngày nghỉ hoặc sau giờ chốt của hợp đồng; Khi tính ngày dự kiến; Thì ngày bắt đầu là ngày làm việc kế tiếp. (ca biên)
- Cho trước giao dịch có thời điểm trùng giờ chốt của hợp đồng; Khi tính ngày dự kiến; Thì ngày gốc là ngày làm việc kế tiếp. (ca biên)
- Cho trước ORD-02186 có ngày dự kiến 02/12/2026; Khi chạy đối soát tại ngày đánh giá 02/12/2026; Thì đơn chưa quá hạn vì ân hạn kéo dài đến hết 03/12/2026. (ca biên)
- Cho trước tài khoản không có Q1; Khi gọi API dự báo của ORD-00047; Thì Backend trả 403 và giao diện không hiển thị số liệu. (ca lỗi)

### US-04 (UC-04, P0)

Vai trò: người có Q1. Nhu cầu: danh sách việc xếp theo ưu tiên, nguyên nhân dựa trên bằng chứng. Mục đích: xử lý tiền của khách trước.

- Cho trước MCH-011 có ORD-00373 (hai giao dịch thành công, mỗi giao dịch 931.000đ); Khi chạy đối soát; Thì đơn được gán DUPLICATE_CAPTURE và đứng đầu danh sách.
- Cho trước hai dòng chỉ khác câu chữ mô tả hoặc thứ tự dòng; Khi chạy đối soát; Thì kết quả phân loại giống nhau. (ca biên)
- Cho trước sao kê có lãi, phí tài khoản và khoản chưa rõ nguồn; Khi chạy đối soát; Thì khoản phi doanh thu không vào tổng thực thu; khoản chưa rõ nguồn hiện nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại". (ca biên)
- Cho trước chênh lệch sau làm tròn cùng cơ sở khác 0đ; Khi đối soát; Thì chênh lệch được ghi nhận kèm bằng chứng, không tự kết luận thất thoát (P-06 = 0đ). (ca biên)
- Cho trước tài khoản không có Q1; Khi gọi API danh sách đơn lệch; Thì Backend trả 403. (ca lỗi)
- Cho trước tham số lọc có mã nguyên nhân ngoài 22 mã; Khi gọi API danh sách đơn lệch; Thì Backend trả 400 kèm trường lỗi. (ca lỗi)

### US-05 (UC-06, P0)

Vai trò: người có Q3. Nhu cầu: biết khoản COD nào chỉ đang trên đường về. Mục đích: không đòi nhầm. Đây là ca "không hành động, chờ" của đề bài.

- Cho trước ORD-02186, ngày đánh giá 02/12/2026, chưa có dòng tiền; Khi mở SC-3; Thì hiện "Chưa tới hạn, không đòi", nút khiếu nại bị khóa, ngày kiểm lại sau 03/12/2026.
- Cho trước khoản còn trong hạn cộng ân hạn; Khi hệ thống tính tiền đang rủi ro; Thì khoản đó không được tính vào. (ca biên)
- Cho trước khoản đang chờ; Khi người có Q3 bấm "Xác nhận chờ đến ngày X"; Thì nhật ký ghi tên tài khoản và thời điểm; không yêu cầu cấp duyệt thứ hai.
- Cho trước tài khoản không có Q3; Khi bấm "Xác nhận chờ"; Thì Backend trả lỗi 403 `PERMISSION_DENIED` (`details.required = "Q3"`). (ca lỗi)
- Cho trước ORD-02186 đang khóa khiếu nại; Khi gọi trực tiếp API tạo hồ sơ khiếu nại; Thì Backend từ chối với lỗi 422 `BUSINESS_RULE_VIOLATION` (`details.reason = "APPEAL_LOCKED"`). (ca lỗi)
- Cho trước ORD-02186 đã quá hạn khi ngày đánh giá sau 03/12/2026; Khi gọi API xác nhận chờ; Thì Backend từ chối với lỗi 422 `BUSINESS_RULE_VIOLATION` (`details.reason = "NOT_IN_TRANSIT"`). (ca lỗi)
