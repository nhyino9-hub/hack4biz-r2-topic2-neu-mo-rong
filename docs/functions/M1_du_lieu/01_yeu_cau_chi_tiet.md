# M1. Dữ liệu – 01. Yêu cầu chi tiết

Tài liệu quy định yêu cầu nghiệp vụ BR-28, quy tắc kiểm tra dữ liệu nạp, định dạng CSV mẫu, khóa tự nhiên chống nạp trùng, dữ liệu vào, dữ liệu ra, ca biên và giới hạn MVP của module M1. Nguồn nội dung: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md) và `docs/data-dictionary.md` của bộ dữ liệu.

## 1. Yêu cầu nghiệp vụ (BR)

Chép nguyên văn từ BRD v1.1.

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-28 | M1 | Nạp file CSV theo mẫu; báo dòng lỗi, thiếu, trùng, sai định dạng; một dòng lỗi không dừng cả lần nạp; chạy lại hoặc nạp lại cùng dữ liệu không tạo bản ghi, cảnh báo, số tiền trùng | Must | P0 | Đề bài mục 6.1 | File có 3 dòng lỗi cố ý báo đúng 3 dòng; chạy hai lần cho cùng kết quả |

## 2. Tham số và bảng cấu hình dùng trong module

| Mã | Nội dung dùng trong M1 | Nguồn |
|---|---|---|
| P-01 | Ngày đánh giá chuẩn 02/12/2026 23:59:59 (giờ Việt Nam); lần nạp chế độ chuẩn ghi nhãn mốc này. Chế độ mô phỏng (F-12) không ghi đè chế độ chuẩn | Bảng C6; BRD 10.2 |
| P-06 | Sai số cho phép khi so tiền: 0đ sau làm tròn cùng cơ sở tính; dùng cho phép kiểm tra cân đối ở R-M1-12 | Bảng C6; BRD 10.2 |
| C1 | Quyền Q1–Q5; M1 dùng Q2 cho thao tác nạp | Mục 5.1 quy ước |
| C2 | Vai trò và gán tài khoản; bộ mẫu Kế toán và Chủ cửa hàng có Q2 | Mục 5.2, mục 8 quy ước |
| C6 | Bảng tham số chứa P-01, P-06 | Mục 8 quy ước |

M1 không dùng P-02, P-03, P-04, P-05, P-07 đến P-18. Các tham số này thuộc M2, M4, M5, M6.

## 3. Quy tắc nghiệp vụ chi tiết

Ký hiệu: "dòng" là một bản ghi dữ liệu trong tệp, không tính dòng tiêu đề. "Bảng đích" là bảng nhận dữ liệu theo R-M1-01.

### R-M1-01 — Danh mục bảng và tệp mẫu

- Nội dung: Mỗi tệp CSV ánh xạ đúng một bảng trong danh mục 18 bảng tại R-M1-07. Dòng đầu là tiêu đề chứa đúng tên cột của bảng theo `docs/data-dictionary.md`, cùng thứ tự và cùng chữ hoa/thường. Một lần nạp nhận một tệp cho một bảng.
- Công thức/điều kiện: `header(import) = header template(table_code)`. Sai tên cột, thiếu cột hoặc thừa cột thì từ chối toàn bộ tệp.
- Tham số/bảng: Không dùng tham số; danh mục bảng ở R-M1-07.
- BR: BR-28.

### R-M1-02 — Định dạng vật lý tệp

- Nội dung: Tệp văn bản CSV, mã hóa UTF-8 (chấp nhận BOM ở đầu tệp và bỏ qua trước khi đọc tiêu đề), phân tách trường bằng dấu phẩy, trường chứa dấu phẩy hoặc xuống dòng đặt trong dấu ngoặc kép theo RFC 4180, xuống dòng `\n` hoặc `\r\n`. Dòng hoàn toàn trống bị bỏ qua và không tính vào tổng số dòng.
- Công thức/điều kiện: Đọc được tiêu đề và mọi dòng theo RFC 4180. Tệp 0 byte, tệp không giải mã được UTF-8 hoặc tệp chỉ có tiêu đề thì từ chối toàn bộ tệp.
- Tham số/bảng: Không.
- BR: BR-28.

### R-M1-03 — Kiểu giá trị từng cột

- Nội dung: Kiểu giá trị theo `docs/data-dictionary.md`:
  - Tiền: số nguyên VND, không dấu phân cách nghìn, không ký hiệu tiền tệ, không phần thập phân. Ví dụ đúng: `418460`. Ví dụ sai: `418.460`, `418460đ`, `418460.00`.
  - Thời điểm: ISO 8601 có múi giờ `+07:00`, ví dụ `2026-12-02T23:59:59+07:00`.
  - Ngày: `YYYY-MM-DD`.
  - Tỷ lệ bps: số nguyên, ví dụ `110` nghĩa 1,10%.
  - Ô rỗng nghĩa là null. Không dùng chuỗi `NULL`, `N/A`, `-`.
- Công thức/điều kiện: Biểu thức kiểm tra theo kiểu từng cột; một ô sai kiểu làm dòng lỗi `E_FORMAT`.
- Tham số/bảng: Không.
- BR: BR-28 (báo dòng sai định dạng).

### R-M1-04 — Cột bắt buộc

- Nội dung: Cột bắt buộc của bảng gồm cột khóa tự nhiên tại R-M1-07 và các cột khóa ngoài tại R-M1-06. Các cột còn lại được phép rỗng. Ô rỗng ở cột bắt buộc là lỗi `E_MISSING`, được đếm vào cả "lỗi" và "thiếu".
- Công thức/điều kiện: Một dòng có từ một ô rỗng ở cột bắt buộc trở lên thì dòng lỗi `E_MISSING`; ghi nhận toàn bộ cột thiếu của dòng trong báo cáo lỗi.
- Tham số/bảng: Không.
- BR: BR-28.
- Cần xác nhận: danh sách cột bắt buộc đầy đủ ngoài khóa tự nhiên và khóa ngoài (ví dụ `sales_orders.order_time`, `payments.amount_vnd`) — BA và Backend chốt theo BRD.

### R-M1-05 — Miền giá trị mã

- Nội dung: Kiểm tra giá trị của các cột mã theo tập cho phép tại `docs/data-dictionary.md`:

| Bảng | Cột | Tập giá trị cho phép |
|---|---|---|
| merchants | business_type | company, household |
| merchants | size_band | micro, small, medium |
| merchants | vat_registered | 0, 1 |
| sales_orders | channel_code | POS, WEB, SHOPEE, TIKTOK, LAZADA, SFOOD, GRAB |
| sales_orders | fulfillment_status | delivered, returned, cancelled, in_transit |
| sales_orders | einvoice_status | issued, pending, not_required |
| sales_orders | currency | VND |
| payments | method_code | CASH, VIETQR, EWALLET, QR_GATEWAY, CARD, TRANSFER, COD, ESCROW |
| payments | status | success, failed, partial, held, pending, collected_by_carrier |
| cod_shipments | carrier | GHN, GHTK, JNT |
| cod_shipments | remittance_status | remitted, pending |
| settlements | status | paid |
| settlement_lines | line_type | sale, platform_subsidy, commission, payment_fee, withholding, shipping_fee, refund, penalty, adjustment |
| ops_tickets | status | open, closed |
| bank_statement | description | PAYOUT, CHARGEBACK, TRA LAI, PHI DICH VU, BO SUNG VON hoặc nội dung chuyển khoản (văn bản tự do) |

- Công thức/điều kiện: Giá trị khác rỗng và không thuộc tập cho phép thì dòng lỗi `E_DOMAIN`. Cột `description`, `memo`, `note`, `notes`, `failure_reason`, `reason_text`, `symptom`, `latest_note` là văn bản tự do, không kiểm miền.
- Tham số/bảng: Không.
- BR: BR-28.
- Cần xác nhận: mã trạng thái của `refunds.status` và `payments.failure_reason` không có tập giá trị trong data-dictionary — BTC.

### R-M1-06 — Khóa ngoài và thứ tự nạp

- Nội dung: Kiểm tra khóa ngoài của từng dòng với dữ liệu đã nạp trong cùng cửa hàng. Mọi dòng có `merchant_id` phải trùng mã cửa hàng của phiên đăng nhập; dòng con phải cùng `merchant_id` với dòng cha. Thứ tự nạp bắt buộc: bảng tham chiếu trước; sau đó `merchants` → `sales_orders` → `order_lines` → `payments` → `refunds` → `cod_shipments` → `settlements` → `settlement_lines` → `bank_statement` → `bank_accounts` → `gl_journal` → `ar_subledger` → `cash_drawer_daily` → `ops_tickets`.

| Bảng | Cột | Khóa đích |
|---|---|---|
| mọi bảng có `merchant_id` | merchant_id | `merchants.merchant_id` |
| order_lines | order_id | `sales_orders.order_id` |
| payments | order_id | `sales_orders.order_id` khi khác rỗng |
| refunds | payment_id; order_id | `payments.payment_id`; `sales_orders.order_id` |
| cod_shipments | order_id | `sales_orders.order_id` |
| settlement_lines | settlement_id | `settlements.settlement_id` |
| settlement_lines | channel_order_ref | `sales_orders.channel_order_ref` sau khi bỏ khoảng trắng đầu và cuối, khi khác rỗng |
| settlement_lines | provider_txn_id | `payments.provider_txn_id` khi khác rỗng |
| bank_statement | end_to_end_id | `settlements.bank_reference` khi khác rỗng |
| gl_journal | order_id | `sales_orders.order_id` khi khác rỗng |
| ar_subledger | order_id | `sales_orders.order_id` |
| ops_tickets | order_id | `sales_orders.order_id` |

- Công thức/điều kiện: Khóa đích không tồn tại trong dữ liệu đã nạp của cửa hàng thì dòng lỗi `E_REF`. `payments.order_id` không bị đối chiếu với `payments.provider_order_ref` ở M1; mâu thuẫn giữa hai mã thuộc M2 (ORDER_MAPPING_ERROR).
- Tham số/bảng: Bảng C1, C2 cho quyền và phạm vi; dữ liệu đã nạp.
- BR: BR-28.

### R-M1-07 — Khóa tự nhiên chống nạp trùng

- Nội dung: Khóa tự nhiên của từng bảng dùng để nhận diện bản ghi trùng trong cùng tệp và giữa các lần nạp:

| # | Tệp | Bảng | Khóa tự nhiên | Loại |
|---|---|---|---|---|
| 1 | merchants.csv | merchants | `merchant_id` | Danh mục |
| 2 | sales_orders.csv | sales_orders | `order_id` | Giao dịch |
| 3 | order_lines.csv | order_lines | `line_id` | Giao dịch |
| 4 | payments.csv | payments | `payment_id` | Giao dịch |
| 5 | refunds.csv | refunds | `refund_id` | Giao dịch |
| 6 | cod_shipments.csv | cod_shipments | `shipment_id` | Giao dịch |
| 7 | settlements.csv | settlements | `settlement_id` | Giao dịch |
| 8 | settlement_lines.csv | settlement_lines | `line_id` | Giao dịch |
| 9 | bank_statement.csv | bank_statement | `statement_line_id` | Giao dịch |
| 10 | bank_accounts.csv | bank_accounts | `merchant_id`, `bank_name`, `account_no` | Danh mục |
| 11 | gl_journal.csv | gl_journal | `journal_id`, `line_no` | Sổ |
| 12 | ar_subledger.csv | ar_subledger | `merchant_id`, `order_id` | Sổ |
| 13 | cash_drawer_daily.csv | cash_drawer_daily | `merchant_id`, `business_date` | Sổ |
| 14 | ops_tickets.csv | ops_tickets | `ticket_id` | Vận hành |
| 15 | reference/merchant_provider_contracts.csv | merchant_provider_contracts | `contract_id` | Tham chiếu |
| 16 | reference/sla_policies.csv | sla_policies | `provider_code`, `method_code` | Tham chiếu |
| 17 | reference/chart_of_accounts.csv | chart_of_accounts | `account_code` | Tham chiếu |
| 18 | reference/root_causes.csv | root_causes | `root_cause_code` | Tham chiếu |

- Công thức/điều kiện: So khóa sau khi chuẩn hóa theo R-M1-13. Khóa là tổ hợp cột thì ghép tổ hợp theo thứ tự cột nêu trong bảng.
- Tham số/bảng: Không.
- BR: BR-28.

### R-M1-08 — Trùng khóa trong cùng tệp

- Nội dung: Khóa tự nhiên xuất hiện lần đầu trong tệp được xử lý bình thường. Mọi dòng sau có cùng khóa bị loại với mã `E_DUP_FILE`, ghi số dòng của cả dòng đầu và dòng trùng. Dòng trùng không làm dừng việc nạp các dòng khác.
- Công thức/điều kiện: `key(dòng i) đã xuất hiện ở dòng j < i` → dòng i là `E_DUP_FILE`, không ghi vào bảng đích.
- Tham số/bảng: Khóa tự nhiên tại R-M1-07.
- BR: BR-28.

### R-M1-09 — Trùng khóa với dữ liệu đã nạp

- Nội dung: So khóa tự nhiên của dòng với dữ liệu đã nạp của cửa hàng:
  - Khóa đã tồn tại và toàn bộ giá trị các cột trùng nhau: dòng bị bỏ qua với mã `E_DUP_EXISTING`, đếm vào "trùng". Không tạo bản ghi, không cộng số tiền, không tạo cảnh báo.
  - Khóa đã tồn tại nhưng có ít nhất một cột khác giá trị đã nạp: dòng lỗi `E_CONFLICT`, đếm vào "lỗi". Không ghi đè dữ liệu cũ.
- Công thức/điều kiện: `key(dòng) ∈ keys(bảng đích)` → so từng cột sau khi chuẩn hóa theo R-M1-13; bằng nhau → `E_DUP_EXISTING`, khác nhau → `E_CONFLICT`.
- Tham số/bảng: Khóa tự nhiên tại R-M1-07.
- BR: BR-28.
- Cần xác nhận: xử lý dòng trùng khóa nhưng khác nội dung bằng `E_CONFLICT` (không ghi đè) — BA và Backend.

### R-M1-10 — Chạy lại và nạp lại không cộng đúp

- Nội dung: Nạp lại cùng một tệp, hoặc chạy lại một lần nạp, cho cùng kết quả phân loại như lần đầu. Lần nạp sau không thêm bản ghi vào bảng đích, không phát sinh cảnh báo mới và không cộng số tiền lần hai. Mọi bản ghi đích chỉ được ghi thêm.
- Công thức/điều kiện: Với tệp F đã nạp: `inserted(F, lần 2) = 0`; `valid(F, lần 2) = 0`; các dòng từng hợp lệ ở lần 1 trở thành `E_DUP_EXISTING`; tổng số dòng theo từng nhóm bằng lần 1; tổng tiền của bảng đích không đổi.
- Tham số/bảng: Không.
- BR: BR-28.

### R-M1-11 — Một dòng lỗi không dừng lần nạp

- Nội dung: Xử lý từng dòng độc lập theo thứ tự trong tệp. Dòng lỗi không được ghi vào bảng đích và không chặn các dòng hợp lệ. Lần nạp kết thúc với báo cáo gồm số dòng hợp lệ, lỗi, thiếu, trùng và danh sách dòng lỗi. Từ chối toàn bộ tệp chỉ xảy ra với lỗi cấu trúc tệp tại R-M1-01, R-M1-02; từ chối cả tệp không tạo bản ghi nào.
- Công thức/điều kiện: `total_rows = inserted_rows + duplicate_rows + error_rows`; `missing_rows ≤ error_rows`; `duplicate_rows = E_DUP_FILE + E_DUP_EXISTING`; `error_rows = E_FORMAT + E_MISSING + E_DOMAIN + E_REF + E_SCOPE + E_CONFLICT`. Dòng chỉ báo một mã lỗi theo thứ tự ưu tiên: `E_SCOPE` → `E_MISSING` → `E_FORMAT` → `E_DOMAIN` → `E_REF` → `E_DUP_FILE` → `E_CONFLICT` → `E_DUP_EXISTING`.
- Tham số/bảng: Không.
- BR: BR-28.

### R-M1-12 — Kiểm tra toàn vẹn và cảnh báo

- Nội dung: Sau khi ghi các dòng hợp lệ, kiểm tra tính cân đối trên dữ liệu của cửa hàng. Lệch quá sai số P-06 tạo một cảnh báo gắn với lần nạp; cảnh báo không xóa dòng đã ghi và không chặn lần nạp:

| Mã cảnh báo | Phép kiểm | Ngưỡng |
|---|---|---|
| W_ORDER_TOTAL_MISMATCH | Tổng `order_lines.line_amount_vnd` theo `order_id` so với `sales_orders.gmv_vnd` | Lệch khác 0đ (P-06) |
| W_SETTLEMENT_TOTAL_MISMATCH | Với mỗi `settlement_id`: `gross_credit_vnd` = tổng `amount_vnd` dương của `settlement_lines`; `gross_debit_vnd` = trị tuyệt đối tổng `amount_vnd` âm; `net_vnd` = `gross_credit_vnd` − `gross_debit_vnd` | Lệch khác 0đ (P-06) |
| W_GL_UNBALANCED | Với mỗi `journal_id`: tổng `debit_vnd` = tổng `credit_vnd` | Lệch khác 0đ (P-06) |

- Công thức/điều kiện: Chạy sau khi nạp dòng hợp lệ, trên tập bản ghi thuộc bảng liên quan của cửa hàng. Mỗi lần nạp tạo cảnh báo cho các bản ghi liên quan đến dòng vừa nạp.
- Tham số/bảng: P-06 (bảng C6).
- BR: BR-28.

### R-M1-13 — Toàn vẹn giá trị gốc và chuẩn hóa khóa so

- Nội dung: M1 lưu nguyên văn giá trị đã nạp để làm bằng chứng dữ liệu gốc (BRD 9.1). M1 không tự sửa chữ, không tự đổi mã đơn, không tự xóa khoảng trắng trong dữ liệu lưu. Khi so khóa nối `settlement_lines.channel_order_ref` với `sales_orders.channel_order_ref`, bỏ khoảng trắng đầu và cuối ở cả hai phía (BRD 9.2, khóa nối 3). Giá trị dùng để so `payments.provider_txn_id` với `settlement_lines.provider_txn_id` giữ nguyên như dữ liệu nạp.
- Công thức/điều kiện: `trim(channel_order_ref)` chỉ dùng trong phép so, không ghi đè giá trị lưu. Ô rỗng lưu là null, không lưu chuỗi rỗng.
- Tham số/bảng: Không.
- BR: BR-28; BRD 9.1, 9.2.

### R-M1-14 — Nhãn mốc dữ liệu và ngày đánh giá

- Nội dung: Mỗi lần nạp lưu `evaluated_date` là ngày đánh giá của dữ liệu: dùng P-01 (02/12/2026) cho chế độ chuẩn. Dữ liệu và kết quả của chế độ mô phỏng (F-12, M2) lưu tách biệt, không ghi đè dữ liệu chế độ chuẩn. Trong chế độ mô phỏng, thao tác nạp dữ liệu bị vô hiệu; API trả 409 `STATE_CONFLICT`. M1 không tự đổi ngày đánh giá và không chạy đối soát.
- Công thức/điều kiện: `evaluated_date(lần nạp) = P-01` ở chế độ chuẩn. Nạp bổ sung cho cùng ngày đánh giá không tạo phiên bản dữ liệu mới nếu chỉ thêm bản ghi chưa có.
- Tham số/bảng: P-01, bảng C6.
- BR: BR-28; BR-10 (phạm vi mốc T2, T3).

### R-M1-15 — Quyền nạp và phạm vi cửa hàng

- Nội dung: Chỉ tài khoản có quyền Q2 được nạp dữ liệu (UC-01). Q1 xem lịch sử nạp ở chế độ chỉ đọc (D-07). Backend kiểm quyền ở mọi API ghi; thiếu Q2 trả lỗi 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`) và ghi nhật ký lần bị chặn. Vai trò RM và Tuân thủ không nạp dữ liệu. Phạm vi cửa hàng lấy từ phiên đăng nhập; API không nhận `merchant_id` từ client; dòng mang mã cửa hàng khác mã cửa hàng của phiên là lỗi `E_SCOPE`.
- Công thức/điều kiện: `Q2 ∈ quyền(tài khoản)`; `merchant_id(dòng) = merchant_id(phiên)`.
- Tham số/bảng: C1, C2.
- BR: BR-28, BR-33.
- Cần xác nhận: quyền nạp bảng tham chiếu (tệp trong `reference/`) dùng Q2 như dữ liệu giao dịch hay chỉ Q5; ai được nạp dữ liệu cho nhiều cửa hàng (bộ mẫu 40 cửa hàng, 2.400 đơn của F-02a) — BA và Backend.

### R-M1-16 — Nhật ký kiểm toán

- Nội dung: Mỗi lần nạp ghi một bản ghi nhật ký kiểm toán: tài khoản, thời điểm, `table_code`, tên tệp, `mode`, `import_id`, số dòng theo từng nhóm, kết quả. Mỗi lần gọi bị từ chối vì thiếu quyền cũng ghi nhật ký (F-09, BR-22). Nhật ký chỉ ghi thêm.
- Công thức/điều kiện: Sinh bản ghi nhật ký ở cả nhánh thành công, nhánh có dòng lỗi và nhánh 403.
- Tham số/bảng: Không.
- BR: BR-28; BR-22.

### R-M1-17 — Che dữ liệu người mua

- Nội dung: Kết quả nạp và báo cáo lỗi không trả về giá trị các cột dữ liệu người mua: `customer_name`, `customer_phone_masked`, `payer_name`. Dòng lỗi chỉ nêu số dòng, tên cột và mã lỗi, không nêu giá trị ô. Bản ghi lỗi không sao chép nội dung các cột văn bản tự do.
- Công thức/điều kiện: Trường `value` trong báo cáo lỗi bị bỏ đối với cột thuộc danh sách trên.
- Tham số/bảng: Không.
- BR: BR-28; F-11.

### R-M1-18 — Bảng tham chiếu và hiệu lực theo ngày

- Nội dung: Bảng `merchant_provider_contracts` giữ lịch sử theo `effective_from`, `effective_to`; bản ghi cũ không bị ghi đè; hợp đồng mới là bản ghi mới với `contract_id` mới (ví dụ mốc đổi phí P-08). `sla_policies` định danh theo `provider_code` + `method_code`. `chart_of_accounts` và `root_causes` là dữ liệu tham chiếu, nạp một lần, nạp lại cho kết quả trùng. Bảng tham chiếu được nạp trước dữ liệu giao dịch.
- Công thức/điều kiện: Khóa tự nhiên theo R-M1-07; trùng khóa khác nội dung là `E_CONFLICT`.
- Tham số/bảng: Không.
- BR: BR-28; P-08 (minh họa lịch sử hiệu lực).

### R-M1-19 — Tệp mẫu CSV

- Nội dung: Hệ thống cung cấp một tệp mẫu cho mỗi bảng trong 18 bảng tại R-M1-07. Tệp mẫu gồm đúng dòng tiêu đề theo `docs/data-dictionary.md`, không có dòng dữ liệu. Tệp mẫu là hợp đồng định dạng duy nhất của M1 trong Vòng 2.
- Công thức/điều kiện: Tải theo `table_code`; `table_code` không thuộc danh mục trả 422 `VALIDATION_ERROR` (`details.reason = "TABLE_UNSUPPORTED"`).
- Tham số/bảng: Không.
- BR: BR-28.

### R-M1-20 — Không sửa, không xóa dữ liệu đã nạp

- Nội dung: Không có API sửa hoặc xóa bản ghi trong bảng đích. Sửa dữ liệu sai bằng cách nạp tệp mới có khóa tự nhiên mới, sau khi đã đối soát; bản ghi cũ giữ làm bằng chứng. Không có dữ liệu nào bị ghi đè, kể cả bảng tham chiếu.
- Công thức/điều kiện: Mọi thao tác ghi là thêm bản ghi; không có phương thức PUT, PATCH, DELETE trên `/api/merchants/{merchant_id}/imports`.
- Tham số/bảng: Không.
- BR: BR-28; BRD 9.1.

## 4. Dữ liệu vào

| Trường | Kiểu | Bắt buộc | Quy tắc |
|---|---|---|---|
| `file` | Tệp CSV | Có | Theo R-M1-01, R-M1-02; một tệp cho một bảng |
| `table_code` | Chuỗi | Có | Một trong 18 bảng tại R-M1-07, ví dụ `sales_orders` |
| `mode` | Chuỗi | Có | `validate` (chỉ kiểm tra, không ghi bảng đích) hoặc `commit` (kiểm tra và ghi dòng hợp lệ) |
| `note` | Chuỗi | Không | Ghi chú của người nạp; không chứa dữ liệu người mua |
| `merchant_id` | – | Không nhận | Lấy từ phiên đăng nhập (R-M1-15) |
| Nội dung tệp | Dòng CSV | – | Cột theo `docs/data-dictionary.md` của bảng tương ứng |

Dòng dữ liệu vào gồm các cột của bảng đích. Ví dụ bảng `sales_orders` có các cột từ `order_id` đến `note` theo `docs/data-dictionary.md`.

## 5. Dữ liệu ra

| Trường | Kiểu | Mô tả |
|---|---|---|
| `import_id` | Chuỗi | Mã lần nạp |
| `table_code` | Chuỗi | Bảng đích |
| `file_name` | Chuỗi | Tên tệp đã tải lên |
| `mode` | Chuỗi | `validate` hoặc `commit` |
| `status` | Chuỗi | `COMPLETED`, `COMPLETED_WITH_ERRORS`, `REJECTED` |
| `total_rows` | Số nguyên | Tổng số dòng dữ liệu, không tính tiêu đề và dòng trống |
| `valid_rows` | Số nguyên | Số dòng hợp lệ và đã ghi (ở `validate`: dự kiến ghi) |
| `duplicate_rows` | Số nguyên | Số dòng trùng (`E_DUP_FILE` + `E_DUP_EXISTING`) |
| `error_rows` | Số nguyên | Số dòng lỗi (gồm cả dòng thiếu) |
| `missing_rows` | Số nguyên | Số dòng lỗi `E_MISSING` |
| `errors[]` | Mảng | Danh sách dòng lỗi: `row_number`, `column`, `error_code`, `message` |
| `warnings[]` | Mảng | Cảnh báo toàn vẹn tại R-M1-12: `warning_code`, `ref_id`, `message` |
| `evaluated_date` | Chuỗi | Mốc dữ liệu theo P-01: `2026-12-02T23:59:59+07:00` |
| `created_by` | Chuỗi | Tài khoản thực hiện, lấy từ phiên |
| `created_at` | Chuỗi | Thời điểm nhận tệp, ISO 8601 `+07:00` |
| `finished_at` | Chuỗi | Thời điểm hoàn tất, ISO 8601 `+07:00` |

Quy ước mã trạng thái `status`:

| Trạng thái | Điều kiện |
|---|---|
| `REJECTED` | Tệp bị từ chối toàn bộ do lỗi cấu trúc (R-M1-01, R-M1-02); không có dòng nào được ghi |
| `COMPLETED` | Tệp hợp lệ, không có dòng lỗi và không có dòng trùng |
| `COMPLETED_WITH_ERRORS` | Tệp hợp lệ, có ít nhất một dòng lỗi hoặc trùng; dòng hợp lệ vẫn được ghi |

Cần xác nhận: tên và tập mã trạng thái lần nạp — Backend.

## 6. Ca biên và xử lý lỗi

### 6.1 Mã lỗi dòng và cảnh báo

| Mã | Nhóm | Lý do | Đếm vào |
|---|---|---|---|
| `E_SCOPE` | Lỗi quyền phạm vi dữ liệu | `merchant_id` khác cửa hàng của phiên | `error_rows` |
| `E_MISSING` | Thiếu | Ô rỗng ở cột bắt buộc | `error_rows`, `missing_rows` |
| `E_FORMAT` | Sai định dạng | Sai kiểu tiền, ngày, thời điểm; sai số cột so với tiêu đề | `error_rows` |
| `E_DOMAIN` | Sai giá trị | Giá trị ngoài miền mã R-M1-05; số âm ở cột không cho phép âm | `error_rows` |
| `E_REF` | Khóa ngoài | Khóa đích không tồn tại tại R-M1-06 | `error_rows` |
| `E_DUP_FILE` | Trùng trong tệp | Khóa tự nhiên lặp lại trong cùng tệp | `duplicate_rows` |
| `E_DUP_EXISTING` | Trùng đã nạp | Khóa đã tồn tại, nội dung giống hệt | `duplicate_rows` |
| `E_CONFLICT` | Trùng đã nạp, khác nội dung | Khóa đã tồn tại, ít nhất một cột khác | `error_rows` |

### 6.2 Bảng ca biên

| # | Tình huống | Điều kiện | Xử lý | Mã / kết quả |
|---|---|---|---|---|
| 1 | Tệp rỗng | 0 byte | Từ chối toàn bộ tệp, HTTP 422 | `BUSINESS_RULE_VIOLATION` (`details.reason = "FILE_EMPTY"`) |
| 2 | Tệp chỉ có tiêu đề | 0 dòng dữ liệu | Từ chối toàn bộ tệp, HTTP 422 | `BUSINESS_RULE_VIOLATION` (`details.reason = "TABLE_EMPTY"`) |
| 3 | Sai tiêu đề | Thiếu cột, thừa cột hoặc sai tên cột | Từ chối toàn bộ tệp, HTTP 422 | `BUSINESS_RULE_VIOLATION` (`details.reason = "HEADER_MISMATCH"`) |
| 4 | Tệp không đọc được | Sai mã hóa, không tách được trường | Từ chối toàn bộ tệp, HTTP 422 | `BUSINESS_RULE_VIOLATION` (`details.reason = "FILE_UNREADABLE"`) |
| 5 | Dòng thiếu hoặc thừa cột | Số ô khác số cột tiêu đề | Dòng lỗi, các dòng khác tiếp tục | `E_FORMAT` |
| 6 | Ô bắt buộc rỗng | Ví dụ `order_id` rỗng | Dòng lỗi, ghi nhận cột thiếu | `E_MISSING` |
| 7 | Tiền có dấu phân cách | `418.460` hoặc `418,460` | Dòng lỗi | `E_FORMAT` |
| 8 | Tiền âm | Âm ở `settlement_lines.amount_vnd`, `bank_statement.amount_vnd`, `gl_journal.debit_vnd`/`credit_vnd`: hợp lệ; âm ở `sales_orders.gmv_vnd`, `payments.amount_vnd`: lỗi | Theo cột | Hợp lệ / `E_DOMAIN` |
| 9 | Ngày sai định dạng | `02/12/2026` | Dòng lỗi | `E_FORMAT` |
| 10 | Thời điểm thiếu múi giờ | `2026-12-02T10:00:00` | Dòng lỗi | `E_FORMAT` |
| 11 | Mã ngoài miền | `fulfillment_status = canceled` | Dòng lỗi | `E_DOMAIN` |
| 12 | Trùng khóa trong tệp | Cùng `order_id` ở hai dòng | Dòng đầu xử lý bình thường, dòng sau loại | `E_DUP_FILE` |
| 13 | Trùng khóa đã nạp, giống hệt | Nạp lại cùng tệp | Bỏ qua, không tạo bản ghi, không cộng tiền | `E_DUP_EXISTING` |
| 14 | Trùng khóa đã nạp, khác nội dung | Cùng `order_id`, khác `gmv_vnd` | Dòng lỗi, không ghi đè | `E_CONFLICT` |
| 15 | Nạp lại cùng tệp lần hai | Theo R-M1-10 | Cùng kết quả phân loại, `valid_rows = 0` | `COMPLETED_WITH_ERRORS` |
| 16 | Một đến nhiều dòng lỗi | Tệp kiểm thử có 3 dòng lỗi cố ý | Báo đúng 3 dòng kèm lý do; dòng hợp lệ vẫn nạp | `COMPLETED_WITH_ERRORS` |
| 17 | Toàn bộ dòng lỗi | Không có dòng hợp lệ | Không ghi dòng nào; trả báo cáo đầy đủ | `COMPLETED_WITH_ERRORS`, `valid_rows = 0` |
| 18 | Dòng thuộc cửa hàng khác | `merchant_id` khác phiên | Dòng lỗi | `E_SCOPE` |
| 19 | Khóa ngoài chưa có | Ví dụ dòng `payments` có `order_id` chưa nạp | Dòng lỗi | `E_REF` |
| 20 | Ô chứa dấu phẩy trong ngoặc kép | Theo RFC 4180 | Hợp lệ | – |
| 21 | BOM UTF-8 đầu tệp | Byte BOM trước tiêu đề | Bỏ qua BOM, đọc tiêu đề bình thường | Hợp lệ |
| 22 | Trùng khóa bảng tổ hợp | Hai dòng `gl_journal` cùng `journal_id`, `line_no` | Theo R-M1-08 | `E_DUP_FILE` |
| 23 | Không có quyền Q2 | Tài khoản chỉ có Q1 | HTTP 403, ghi nhật ký | `ROLE_FORBIDDEN` (`details.required = "Q2"`) |
| 24 | Tệp nạp cho bảng không thuộc danh mục | `table_code = invoices` | HTTP 400 | `VALIDATION_ERROR` (`details.reason = "TABLE_UNSUPPORTED"`) |
| 25 | Lệch tổng dòng hàng | Tổng `line_amount_vnd` khác `gmv_vnd` | Cảnh báo, dữ liệu vẫn nạp | `W_ORDER_TOTAL_MISMATCH` |
| 26 | Sổ cái không cân đối | Tổng Nợ khác tổng Có theo `journal_id` | Cảnh báo, dữ liệu vẫn nạp | `W_GL_UNBALANCED` |
| 27 | Lệch tổng quyết toán | Tổng dòng khác `gross_credit_vnd`/`gross_debit_vnd`/`net_vnd` | Cảnh báo, dữ liệu vẫn nạp | `W_SETTLEMENT_TOTAL_MISMATCH` |
| 28 | Nạp trong chế độ mô phỏng | Thanh trên chung chọn mốc mô phỏng T3 04/12/2026 (F-12, M2) | Vô hiệu thao tác nạp, không tạo lần nạp, HTTP 409 | `STATE_CONFLICT` |

Cần xác nhận: nội dung cụ thể của 3 dòng lỗi cố ý trong tệp kiểm thử (đề bài mục 6.1) — Ban tổ chức và BA.

## 7. Giới hạn MVP

- Một định dạng CSV mẫu cho mỗi bảng; 18 bảng tại R-M1-07.
- Không kết nối API 24/7, ERP, kế toán (F-19: Future, Won't); không có nhập từ Excel, PDF, ảnh.
- Không sửa, không xóa dữ liệu đã nạp (R-M1-20).
- Không tự tính số tiền ròng, ngày tiền về dự kiến, không phân loại nguyên nhân; các phần này thuộc M2.
- Không nạp chứng từ; chứng từ khi đóng hồ sơ thuộc bảng cấu hình C4.
- Nạp sao kê bổ sung (`bank_statement`) là phần cắt đầu tiên khi trễ tiến độ (BR-10).
- Không có màn hình AI trong module; F-07 không áp dụng.
- Cần xác nhận: giới hạn kích thước tệp và số dòng mỗi lần nạp — Backend.
