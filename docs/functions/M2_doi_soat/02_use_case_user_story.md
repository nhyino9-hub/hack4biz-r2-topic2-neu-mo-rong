# M2. Đối soát – 02. Use case và user story

Tài liệu ghi danh mục use case của module M2, luồng chính, luồng thay thế, ngoại lệ, hậu điều kiện của từng use case tầng P0 và danh sách user story kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Nguồn nội dung: BRD v1.1.

## 1. Danh mục use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-03 | Xem dự báo tiền về | Người có Q1 | Số tiền ròng và ngày tiền về dự kiến từng đơn (P0); lịch theo ngày, tuần (P1) | SC-3; SC-11 | BR-07, BR-08, BR-09 | P0, P1 |
| UC-04 | Việc cần xử lý | Người có Q1 | Trang đầu sau đăng nhập: khối cảnh báo AL-00 đến AL-04 (mới nhất trước); danh sách ngoại lệ xếp ưu tiên QT-01 trước, mỗi dòng có kết luận một dòng của AI L1, người phụ trách, số tiền, hạn, trạng thái hồ sơ; lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân | SC-2 | BR-01, BR-14 | P0 |
| UC-06 | Xử lý đơn còn trong hạn | Người có Q3 | Nhãn "Chưa tới hạn, không đòi", khóa khiếu nại; người có Q3 (`APPROVER_L1` hoặc `APPROVER_L2`) xác nhận "chờ đến ngày X"; xác nhận nhiều đơn một lần thuộc lộ trình | SC-3 | BR-19 | P0 |
| UC-14 | Theo dõi theo ngày đánh giá | Người có Q1 | Chọn mốc T2 hoặc T3; nhãn "Mô phỏng"; so trạng thái trước và sau | SC-1 | BR-10 | P1 |
| UC-19 | Chạy đối soát hằng ngày và xem cảnh báo | Người có Q2 chạy; người có Q1 xem | Nút [Chạy hằng ngày] trên thanh trên chung; chuông cảnh báo; khối cảnh báo AL-00 đến AL-04 ở đầu SC-2; bản tin hằng ngày | SC-2; thanh trên chung | BR-10, BR-14 | P0 |

Ghi chú: UC-03 P1 (lịch theo ngày, tuần, SC-11) thuộc M5; M2 cung cấp dữ liệu F-02a. UC-06 thao tác tại SC-3 (M3); M2 sở hữu luật trạng thái "chờ".

## 2. UC-03. Xem dự báo tiền về (P0, P1)

- Actor chính: người có Q1.
- Tiền điều kiện: đã đăng nhập; phiên có cửa hàng; đơn tồn tại trong phạm vi cửa hàng phiên.
- Luồng chính (P0, SC-3):
  1. Người dùng mở SC-3 của đơn.
  2. Giao diện gọi `GET /api/orders/{order_id}?eval_date=2026-12-02` để lấy đơn, khối tiền, nguyên nhân và dòng gốc (D-06).
  3. Backend kiểm quyền Q1 và phạm vi cửa hàng theo phiên.
  4. Backend gọi bộ luật tính `seller_basis`, `contract_net_vnd`, ngày tiền về dự kiến, ân hạn, quá hạn theo R-M2-04 đến R-M2-08.
  5. Bộ luật trả khối tiền kèm dòng gốc và khóa nối.
  6. Giao diện hiển thị số tiền ròng, ngày dự kiến, nhãn quá hạn hoặc "Chưa tới hạn, không đòi".
- Luồng thay thế:
  - Luồng P1 (SC-11): người dùng mở lịch tiền về theo ngày hoặc tuần; M5 đọc kết quả F-02a của các đơn; M2 không giữ màn hình riêng.
  - Đơn COD chưa xác nhận hãng thu: hiển thị "Chưa có ngày dự kiến"; dùng lịch dự kiến nội bộ nếu giao dịch đang bị giữ.
  - Đơn còn trong hạn: hiển thị nhãn "Chưa tới hạn, không đòi".
- Ngoại lệ:
  - Thiếu Q1: Backend trả 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`); giao diện thông báo thiếu quyền, không hiển thị số liệu.
  - Chưa đăng nhập: Backend trả 401 `ACTOR_REQUIRED`.
  - `order_id` không thuộc cửa hàng phiên: Backend trả 404 `NOT_FOUND` (`details.resource = "order"`).
  - Đơn chưa có kết quả đối soát tại ngày đánh giá: Cần xác nhận: hành vi trả về (đề xuất bộ luật tính tại chỗ và gắn nhãn chưa chốt; BA/Backend xác nhận).
- Hậu điều kiện: khối tiền hiển thị đúng số thực nhận và ngày dự kiến; không ghi dữ liệu nghiệp vụ; không trả dữ liệu người mua.
- BR: BR-07, BR-08, BR-09; tham số P-02, P-03, P-04.

## 3. UC-04. Việc cần xử lý (P0)

- Actor chính: người có Q1.
- Tiền điều kiện: đã đăng nhập; phiên có cửa hàng; có kết quả đối soát F-02b tại ngày đánh giá (mặc định P-01).
- Luồng chính:
  1. Người dùng đăng nhập; SC-2 "Việc cần xử lý" là trang đầu sau đăng nhập.
  2. Giao diện gọi `GET /api/merchants/{merchant_id}/alerts` để hiển thị khối cảnh báo ở đầu trang gồm cảnh báo AL-00 đến AL-04 của F-28, mới nhất trước (file 08).
  3. Giao diện gọi `GET /api/merchants/{merchant_id}/orders` với bộ lọc mặc định (trạng thái, kênh, bên giữ tiền, mã nguyên nhân).
  4. Backend kiểm quyền Q1 và lọc theo `merchant_id` từ phiên.
  5. Bộ luật áp dụng phân loại, mã nguyên nhân và thứ tự ưu tiên QT-01 đến QT-05 (R-M2-10, R-M2-14).
  6. Backend trả danh sách kèm trạng thái đối soát, trạng thái hồ sơ, số cần đòi, tiền đang rủi ro và tổng hợp.
  7. Giao diện hiển thị danh sách ngoại lệ sắp theo ưu tiên QT-01 trước; mỗi dòng có kết luận một dòng của AI (AI L1 tự chạy khi hồ sơ mở), người phụ trách có tên, số tiền, hạn, trạng thái hồ sơ.
  8. Giao diện hiển thị bảng hai cột trạng thái riêng (D-04); khoản IN_TRANSIT còn trong hạn giữ nhãn "Trong hạn – Chưa tới hạn, không đòi", không có thao tác khiếu nại.
- Luồng thay thế:
  - Người dùng đổi một hoặc nhiều bộ lọc: giao diện gọi lại API với tham số mới; thứ tự QT giữ nguyên.
  - Người dùng chọn một dòng: mở SC-3 (M3); SC-3 đọc `GET /api/orders/{order_id}` (M2, kèm đề xuất hiện hành `action_id`) (D-06).
  - Không có đơn lệch: hiển thị trạng thái rỗng, giữ bộ lọc.
- Ngoại lệ:
  - Thiếu Q1: 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`); chưa đăng nhập: 401 `ACTOR_REQUIRED`.
  - Tham số lọc sai hoặc mã nguyên nhân ngoài 22 mã: 422 `VALIDATION_ERROR` kèm trường lỗi.
  - Khoản tiền mặt chênh két: hiển thị nhãn "chưa đối soát", không mở hồ sơ trong MVP.
- Hậu điều kiện: danh sách đúng thứ tự QT; khối cảnh báo hiển thị mới nhất trước; không tạo cảnh báo trùng khi mở lại.
- BR: BR-01, BR-14, BR-11; tham số P-06, P-07, P-09; F-28.

## 4. UC-06. Xử lý đơn còn trong hạn (P0)

- Actor chính: người có Q3 (vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`; người có Q1 xem).
- Tiền điều kiện: đơn có mã IN_TRANSIT; ngày đánh giá chưa vượt ngày dự kiến cộng 1 ngày làm việc (R-M2-07); đơn chưa mở hồ sơ khiếu nại.
- Luồng chính:
  1. Người dùng mở SC-3 của đơn (ví dụ ORD-02186 tại ngày đánh giá 02/12/2026).
  2. Giao diện hiển thị "Chưa tới hạn, không đòi"; nút khiếu nại bị khóa; ngày kiểm lại sau 03/12/2026.
  3. Người có Q3 (`APPROVER_L1` hoặc `APPROVER_L2`) bấm "Xác nhận chờ đến ngày X".
  4. Giao diện gọi `POST /api/orders/{order_id}/wait-confirmations` với `Idempotency-Key` và ghi chú không bắt buộc.
  5. Backend kiểm quyền Q3, phạm vi cửa hàng và trạng thái còn trong hạn.
  6. Backend ghi nhận tên tài khoản và thời điểm; không yêu cầu cấp duyệt thứ hai; ghi nhật ký kiểm toán.
  7. Giao diện hiển thị xác nhận và ngày kiểm lại.
- Luồng thay thế:
  - Người dùng chỉ có Q1 hoặc có Q2 nhưng không có Q3: nút "Xác nhận chờ" ẩn; chỉ xem trạng thái.
  - Xác nhận nhiều đơn một lần: thuộc lộ trình, dùng `POST /api/merchants/{merchant_id}/wait-confirmations` (chưa có trong code); MVP xác nhận từng đơn.
  - Ngày đánh giá đã vượt ân hạn: đơn chuyển "Quá hạn" theo R-M2-16; không còn là khoản chờ.
- Ngoại lệ:
  - Tài khoản không có Q3 bấm "Xác nhận chờ": Backend trả 403 `ROLE_FORBIDDEN` (`details.required = "Q3"`).
  - Đơn không tồn tại hoặc khác cửa hàng phiên: 404 `NOT_FOUND` (`details.resource = "order"`).
  - Gọi trực tiếp API tạo hồ sơ khiếu nại khi đơn đang khóa khiếu nại: Backend từ chối 409 `ORDER_IN_TRANSIT_LOCKED`.
  - Đơn đã quá hạn: 409 `STATE_CONFLICT` (`details.reason = "NOT_IN_TRANSIT"`).
  - Thanh trên chung ở chế độ mô phỏng: Backend trả 409 `STATE_CONFLICT`; thao tác xác nhận "chờ" bị vô hiệu (D-03).
- Hậu điều kiện: nhật ký có tên tài khoản, thời điểm và ngày kiểm lại; không tạo cấp duyệt thứ hai; không đổi vòng đời hồ sơ theo mục 7 tài liệu quy ước.
- BR: BR-19, BR-08; tham số P-03, P-05; C3 (dòng xác nhận "chờ").

## 5. UC-14. Theo dõi theo ngày đánh giá (P1)

- Actor chính: người có Q1.
- Tiền điều kiện: có kết quả chế độ chuẩn tại T2 02/12/2026.
- Luồng chính:
  1. Người dùng chọn mốc T2 hoặc T3 trên bộ chọn ngày đánh giá tại SC-1 (M5).
  2. Giao diện hiển thị kết quả T2 chuẩn hoặc nhãn "Mô phỏng" khi chọn T3 04/12/2026.
  3. Với T3, giao diện gọi `POST /api/merchants/{merchant_id}/daily-runs` với `as_of_date=2026-12-04` và `mode=simulation`.
  4. Backend chạy lại bộ luật với ngày đánh giá T3, lưu kết quả riêng, không ghi đè chế độ chuẩn.
  5. Giao diện hiển thị trạng thái trước và sau, nêu thay đổi (ví dụ ORD-02186 từ "Trong hạn" sang "Quá hạn").
- Luồng thay thế: chọn lại T2 trả về kết quả chuẩn đã lưu; không tạo cảnh báo trùng.
- Ngoại lệ: thiếu Q1 trả 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`); yêu cầu ghi đè chế độ chuẩn trả 409 `STATE_CONFLICT` (`details.reason = "OVERWRITE_STANDARD_FORBIDDEN"`); nạp sao kê bổ sung bị cắt khi trễ tiến độ.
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
- Cho trước tài khoản không có Q1; Khi gọi API `GET /api/merchants/{merchant_id}/orders`; Thì Backend trả 403 `ROLE_FORBIDDEN`. (ca lỗi)
- Cho trước tham số lọc có mã nguyên nhân ngoài 22 mã; Khi gọi API `GET /api/merchants/{merchant_id}/orders`; Thì Backend trả 422 `VALIDATION_ERROR` kèm trường lỗi. (ca lỗi)

### US-05 (UC-06, P0)

Vai trò: người có Q3 (vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`). Nhu cầu: biết khoản COD nào chỉ đang trên đường về. Mục đích: không đòi nhầm. Đây là ca "không hành động, chờ" của đề bài.

- Cho trước ORD-02186, ngày đánh giá 02/12/2026, chưa có dòng tiền; Khi mở SC-3; Thì hiện "Chưa tới hạn, không đòi", nút khiếu nại bị khóa, ngày kiểm lại sau 03/12/2026.
- Cho trước khoản còn trong hạn cộng ân hạn; Khi hệ thống tính tiền đang rủi ro; Thì khoản đó không được tính vào. (ca biên)
- Cho trước khoản đang chờ; Khi người có Q3 bấm "Xác nhận chờ đến ngày X"; Thì gọi `POST /api/orders/{order_id}/wait-confirmations`, nhật ký ghi tên tài khoản và thời điểm; không yêu cầu cấp duyệt thứ hai.
- Cho trước tài khoản không có Q3 (kể cả có Q2); Khi bấm "Xác nhận chờ"; Thì Backend trả lỗi 403 `ROLE_FORBIDDEN` (`details.required = "Q3"`). (ca lỗi)
- Cho trước ORD-02186 đang khóa khiếu nại; Khi gọi trực tiếp API tạo hồ sơ khiếu nại; Thì Backend từ chối với lỗi 409 `ORDER_IN_TRANSIT_LOCKED`. (ca lỗi)
- Cho trước ORD-02186 đã quá hạn khi ngày đánh giá sau 03/12/2026; Khi gọi API xác nhận chờ; Thì Backend từ chối với lỗi 409 `STATE_CONFLICT` (`details.reason = "NOT_IN_TRANSIT"`). (ca lỗi)

## 7. UC-19. Chạy đối soát hằng ngày và xem cảnh báo (P0)

- Actor chính: người có Q2 chạy; người có Q1 xem cảnh báo, chuông, bản tin.
- Tiền điều kiện: đã đăng nhập; phiên có cửa hàng; thanh trên chung hiển thị ngày đánh giá và nhãn chế độ.
- Luồng chính:
  1. Người có Q2 bấm [Chạy hằng ngày] trên thanh trên chung.
  2. Giao diện gọi `POST /api/merchants/{merchant_id}/daily-runs` với `as_of_date` và `mode = standard`.
  3. Backend kéo dữ liệu mô phỏng theo ngày đánh giá, kiểm tra dữ liệu F-01, đối soát F-02a và F-02b, mở hồ sơ và gán người phụ trách, chạy AI L1, đánh giá AL-00 đến AL-04, lưu cảnh báo, cập nhật chuông và tạo bản tin.
  4. Người có Q1 mở SC-2 "Việc cần xử lý": khối cảnh báo ở đầu trang hiển thị AL-00 đến AL-04, mới nhất trước; chuông cập nhật số đếm.
  5. Người dùng mở bản tin hằng ngày qua `GET /api/merchants/{merchant_id}/daily-report`.
- Luồng thay thế:
  - Chạy mô phỏng T3: gọi cùng API với `as_of_date = 2026-12-04`, `mode = simulation`; kết quả lưu riêng, nhãn "Mô phỏng", không ghi đè chế độ chuẩn.
  - Chạy lại cùng ngày đánh giá, cùng phiên bản dữ liệu: không tạo cảnh báo trùng.
  - Nguồn dữ liệu lỗi: sinh AL-00, giữ kết quả lần chạy trước, không đối soát trên dữ liệu thiếu.
- Ngoại lệ:
  - Thiếu Q2 khi chạy chế độ chuẩn: 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`); nút [Chạy hằng ngày] ẩn.
  - Thiếu Q1 khi xem cảnh báo, chuông, bản tin: 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`).
  - Chưa đăng nhập: 401 `ACTOR_REQUIRED`.
  - `mode` không hợp lệ hoặc ngày sai định dạng: 422 `VALIDATION_ERROR`.
  - Chạy trong chế độ mô phỏng với thao tác ghi: 409 `STATE_CONFLICT`.
- Hậu điều kiện: cảnh báo, chuông và bản tin tách theo cửa hàng phiên; bản tin không chứa dữ liệu người mua; cảnh báo chỉ đọc, không thay quy trình hồ sơ.
- BR: BR-10, BR-14; F-28 (file 08).

## 8. User story cho UC-19

### US-16 (UC-19, P0)

Vai trò: người có Q2. Nhu cầu: chạy đối soát hằng ngày tại ngày đánh giá. Mục đích: có cảnh báo và bản tin ngay trong ngày.

- Cho trước cửa hàng MCH-018, ngày đánh giá 02/12/2026, chế độ chuẩn; Khi chạy hằng ngày; Thì ORD-02186 (GHTK, 120.990đ, dự kiến 02/12/2026, hạn 03/12/2026) hiển thị "Đang về – trong hạn", trạng thái đối soát "Trong hạn", không có cảnh báo AL-02, `total_at_risk_vnd` không gồm 120.990đ. (AC-28-02)
- Cho trước tài khoản không có Q2; Khi mở thanh trên chung và gọi API chạy hằng ngày; Thì nút [Chạy hằng ngày] ẩn, API trả 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`). (ca lỗi, AC-28-01)

### US-17 (UC-19, P0)

Vai trò: người có Q1. Nhu cầu: thấy cảnh báo và thấy đơn chuyển quá hạn khi mô phỏng ngày T3. Mục đích: xử lý sớm khoản chậm về.

- Cho trước cửa hàng MCH-018, ORD-02186 còn trong hạn tại 02/12/2026; Khi chạy hằng ngày tại ngày đánh giá 04/12/2026 (mô phỏng T3), `mode = simulation`; Thì ORD-02186 chuyển "Quá hạn", sinh cảnh báo AL-02 mức Trung bình (120.990đ < 1.000.000đ); hồ sơ mở, có nháp đề xuất của AI L1 gửi yêu cầu cho GHTK; kết quả gắn nhãn "Mô phỏng"; kết quả chế độ chuẩn tại 02/12/2026 không đổi. (AC-28-03)
- Cho trước cảnh báo mô phỏng đã sinh; Khi người có Q1 bấm đánh dấu đã xem; Thì cảnh báo mô phỏng chỉ đọc; API `PATCH /api/alerts/{alert_id}` trả 409 `STATE_CONFLICT`. (ca lỗi, AC-28-11)

### US-18 (UC-19, P0)

Vai trò: người có Q1. Nhu cầu: không bị báo nhầm khoản tiền đang trên đường về. Mục đích: không đòi nhầm.

- Cho trước đơn có `root_cause_code = IN_TRANSIT`, ngày đánh giá không muộn hơn hạn; Khi chạy hằng ngày; Thì không sinh cảnh báo AL-02, AL-03, AL-04 cho đơn; đơn không bị ghi "mất"; hiển thị "Đang về – trong hạn". (AC-28-04)
- Cho trước khoản IN_TRANSIT còn trong hạn trên SC-2; Khi mở SC-2 "Việc cần xử lý"; Thì đơn giữ nhãn "Trong hạn – Chưa tới hạn, không đòi", không có thao tác khiếu nại. (ca biên)

## 9. Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| UC-04 | Xem danh sách đơn lệch | Việc cần xử lý; trang đầu sau đăng nhập; khối cảnh báo đầu trang; dòng có kết luận AI L1, người phụ trách, số tiền, hạn, trạng thái hồ sơ | Quyết định 19/12/2026 |
| F-28 | Chưa có use case | Thêm UC-19 "Chạy đối soát hằng ngày và xem cảnh báo" và US-16, US-17, US-18 từ AC-28-02, AC-28-03, AC-28-04 | Quyết định 19/12/2026 |
| Xác nhận "chờ" IN_TRANSIT | Người có Q3 | Chỉ người có Q3 (vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`); xác nhận nhiều đơn một lần thuộc lộ trình | Quyết định 19/12/2026 |
| Đường dẫn API | Đường dẫn cũ có tiền tố phiên bản: orders/exceptions, orders/{order_id}, orders/{order_id}/hold-confirmation, reconciliation/simulate, cases/{case_id} | `/api/merchants/{merchant_id}/orders`, `/api/orders/{order_id}`, `/api/orders/{order_id}/wait-confirmations`, `/api/merchants/{merchant_id}/daily-runs`, `/api/merchants/{merchant_id}/wait-confirmations` (lộ trình) | Bảng ánh xạ API 19/12/2026 |
| Mã lỗi | Mã lỗi cũ theo bộ chung trước 19/12/2026 | `ACTOR_REQUIRED`, `ROLE_FORBIDDEN`, `STATE_CONFLICT`, `ORDER_IN_TRANSIT_LOCKED`, `VALIDATION_ERROR` 422 | Bảng ánh xạ mã lỗi 19/12/2026 |
