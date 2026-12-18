# M5. Tổng quan và báo cáo – 01. Yêu cầu chi tiết

File đặc tả yêu cầu nghiệp vụ module M5 (Tổng quan và báo cáo): bảng BR v1.1, quy tắc R-M5-xx, dữ liệu vào và ra, ca biên, xử lý lỗi, giới hạn MVP. Nguồn nội dung: trích BRD v1.1 cho module M5.

## 1. Yêu cầu nghiệp vụ (BR)

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-01 | M5 | Hiển thị chỉ số theo cửa hàng và theo kênh: tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa giải quyết, tiền đang rủi ro, tuổi nợ; tách tiền bán với khoản phi bán hàng; có danh sách việc, lọc theo trạng thái, kênh, bên giữ tiền | Must | P0 | Đề bài mục 6.2 (Phân tích); ND-01 đến ND-12 | Chỉ số của MCH-018, MCH-011 đủ nhóm; tổng khớp đối soát (KPI-08) |
| BR-02 | M5 | Bản đồ tiền: tổng tiền theo bên giữ (hãng vận chuyển, sàn, cổng, ngân hàng) kèm hạn và số tiền, tách trong hạn với quá hạn; tiền của khách đang giữ hiển thị riêng | Must | P0 | Điểm nhấn A; ND-01, ND-02, ND-03 | Tổng các bên giữ bằng tổng đang về cộng quá hạn; ORD-02186 ở nhóm trong hạn |
| BR-06 | M5 | Báo cáo đối soát theo kỳ: tổng quan, vấn đề còn tồn, việc đã xử lý; AI viết tóm tắt 3 ý | Should | P0 | Nhu cầu báo cáo định kỳ | Tổng báo cáo trùng màn tổng quan cùng kỳ (KPI-08) |
| BR-09 | M5 | Lịch tiền về dự kiến theo ngày hoặc tuần bằng cùng công thức; đơn quá hạn tách riêng; đơn đã có dòng tiền không còn là "dự kiến"; AI không tham gia | Should | P1 | Mở rộng chức năng Dự báo; ND-02 | ORD-02186 nằm trong lịch, không bị coi là mất |
| BR-12 | M5 | Sức khỏe dòng tiền: năm nhóm CS1 đến CS5 (quy mô tiền thực nhận đã xác minh; tỷ lệ thực thu so với kỳ vọng; đơn thu thừa và sai lệch khác; phụ thuộc kênh và COD; tiền đang về trong hạn); xếp hạng Ổn định / Cần theo dõi / Cần xử lý theo ngưỡng P-10, luôn kèm lý do; thiếu dữ liệu ghi "Chưa đủ dữ liệu"; AI chỉ tóm tắt ba ý từ chỉ số đã tính | Should | P1 | Điểm nhấn D; ND-11 | Chạy 40 cửa hàng; khớp ví dụ kiểm (KPI-11); đổi ngưỡng thì xếp hạng đổi |

## 2. Quy tắc nghiệp vụ chi tiết

### R-M5-01. Sáu chỉ số theo cửa hàng và theo kênh
- **Nội dung:** Màn SC-1 và báo cáo SC-9 hiển thị đủ 6 chỉ số: (1) tỷ lệ khớp, (2) khấu trừ và phí hiệu dụng, (3) tốc độ tiền về, (4) chênh lệch chưa giải quyết, (5) tiền đang rủi ro, (6) tuổi nợ. Mỗi chỉ số có hai lát cắt: theo cửa hàng và theo kênh.
- **Công thức:** Giá trị lấy trực tiếp từ kết quả bộ luật M2 tại ngày đánh giá; M5 không tính lại. Công thức từng chỉ số: Cần xác nhận: công thức chi tiết của từng chỉ số do M2/N chốt (nhóm Backend, BA M2).
- **Tham số, bảng:** P-01 (ngày đánh giá chuẩn), C6.
- **BR:** BR-01.

### R-M5-02. Tách tiền bán với khoản phi bán hàng
- **Nội dung:** Chỉ số và bản đồ tiền chỉ tính tiền bán từ đơn. Tách riêng lãi, phí tài khoản, góp vốn, tiền chủ tự nạp và dòng điều chỉnh không gắn đơn. Chuyển khoản chưa rõ nguồn được ghi nhận và phân loại, không loại bỏ.
- **Điều kiện:** Khoản khớp nhận diện tiền chủ tự nạp theo P-18 (khoản vào từ tài khoản đối ứng thuộc danh sách chủ cửa hàng đã khai; không dựa vào chữ trong nội dung chuyển khoản). Chuyển khoản chưa rõ nguồn hiển thị nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại"; cờ tín hiệu cần rà soát tuân thủ chỉ ghi nhật ký nội bộ và hiện cho vai trò Tuân thủ (GA-18).
- **Tham số, bảng:** P-18, C6.
- **BR:** BR-01.

### R-M5-03. Bản đồ tiền theo bên giữ
- **Nội dung:** Tổng tiền theo từng bên giữ (hãng vận chuyển, sàn, cổng thanh toán, ngân hàng), kèm ngày tiền về dự kiến, hạn và số tiền. Mỗi bên giữ tách hai nhóm: trong hạn và quá hạn. Tiền của khách đang giữ hiển thị riêng, không cộng vào nhóm đang về: "Tiền của khách đang giữ" là số giữ thừa sau phí, khớp `open_exposure_vnd` âm (ORD-00373, MCH-011: 922.807đ); "Số phải hoàn khách" là 931.000đ (phí cổng 8.193đ không được hoàn).
- **Điều kiện:** Ngày tiền về dự kiến = ngày gốc + SLA (P-04); hạn = ngày tiền về dự kiến + ân hạn P-03 (1 ngày làm việc, lịch làm việc P-02). Khoản còn trong hạn khi ngày đánh giá chưa sau hạn; khoản quá hạn khi ngày đánh giá sau hạn. ORD-00047: dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026. ORD-02186: dự kiến 02/12/2026, hạn 03/12/2026, trong hạn tại 02/12/2026, quá hạn tại T3 04/12/2026 (chế độ mô phỏng). Khoản IN_TRANSIT nằm ở nhóm trong hạn, không phải ngoại lệ.
- **Bất biến kiểm tra:** Tổng các bên giữ = tổng đang về + tổng quá hạn. Lệch thì chặn hiển thị và trả lỗi 422 `BUSINESS_RULE_VIOLATION`.
- **Tham số, bảng:** P-01, P-02, P-03, P-04, C6.
- **BR:** BR-02.

### R-M5-04. Danh sách việc
- **Nội dung:** Danh sách việc trên SC-1 và SC-9 gồm: mã đơn, cửa hàng/kênh, bên giữ tiền, mã nguyên nhân, số tiền, tuổi nợ, trạng thái hồ sơ, vai trò phụ trách (C5). Lọc được theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân.
- **Thứ tự:** Theo QT: bậc QT-01 đến QT-05 → hạn chót gần nhất → tuổi nợ giảm dần → số tiền giảm dần → mã đơn. Tiền của khách (QT-01) đứng đầu.
- **Điều kiện:** Khoản còn trong hạn mang nhãn "Chờ", không có nút khiếu nại. Khoản còn thiếu không rời danh sách việc trước khi hồ sơ "Đã đóng".
- **Tham số, bảng:** P-07 (nhóm tuổi nợ 0–7 / 8–30 / trên 30 ngày), C5.
- **BR:** BR-01, BR-16.

### R-M5-05. Báo cáo đối soát theo kỳ
- **Nội dung:** SC-9 có ba khối: tổng quan, vấn đề còn tồn, việc đã xử lý. Báo cáo dùng lại kết quả đối soát của cùng kỳ; tổng của báo cáo trùng màn tổng quan cùng kỳ (KPI-08). Khối việc đã xử lý: khoản IN_TRANSIT đã xác nhận "chờ" ghi "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)".
- **Điều kiện:** Người dùng chọn kỳ. Định nghĩa kỳ (dải ngày hay tháng lịch) chưa có trong nguồn: Cần xác nhận: quy ước kỳ báo cáo — BA M5 và Backend.
- **Tham số, bảng:** P-01, C6.
- **BR:** BR-06.

### R-M5-06. Tóm tắt AI ba ý (luồng L2)
- **Nội dung:** AI viết tóm tắt 3 ý từ chỉ số đã tính cho SC-9, SC-10, SC-6 (bản tóm tắt gửi VPBank). Khung AI ghi nhãn "Do AI tóm tắt từ số liệu của luật". AI không tính số, không thêm số ngoài chỉ số. Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra; lệch thì chặn.
- **Điều kiện:** AI không phản hồi thì màn hình vẫn hiện số liệu của luật, khối tóm tắt ghi "AI không phản hồi: số liệu của luật vẫn hiển thị". Xem trước bản tóm tắt gửi VPBank cần Q1; gửi cần Q5 và đồng ý mục đích "chia sẻ với VPBank" đang bật; thao tác nằm tại SC-6, SC-5 và SC-10 chỉ có liên kết sang SC-6. Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; dữ liệu và luật không đổi thì không gọi lại AI. Dữ liệu gửi AI đã che theo F-11.
- **Tham số, bảng:** C6; đặc tả prompt tại `07_prompt.md`.
- **BR:** BR-06, BR-12.

### R-M5-07. Lịch tiền về theo ngày và tuần
- **Nội dung:** SC-11 hiển thị khoản dự kiến theo ngày hoặc theo tuần bằng cùng công thức với F-02a (M2). Đơn quá hạn tách riêng. Đơn đã có dòng tiền không còn là "dự kiến". AI không tham gia.
- **Công thức:** Ngày tiền về dự kiến = ngày gốc + SLA (P-04) tính theo ngày làm việc (P-02); ngày gốc là ngày giao dịch nếu là ngày làm việc và trước giờ chốt, nếu không là ngày làm việc kế tiếp; COD dùng thời điểm đặt đơn, SLA 7 ngày làm việc. Quá hạn khi ngày đánh giá sau hạn (ngày tiền về dự kiến cộng ân hạn P-03). M5 không tính lại, chỉ dùng kết quả F-02a.
- **Tham số, bảng:** P-01, P-02, P-03, P-04.
- **BR:** BR-09.

### R-M5-08. Sức khỏe dòng tiền CS1–CS5
- **Nội dung:** Năm nhóm chỉ số: CS1 quy mô tiền thực nhận đã xác minh; CS2 tỷ lệ thực thu so với kỳ vọng; CS3 đơn thu thừa (CS3a) và sai lệch khác (CS3b); CS4 phụ thuộc kênh và COD; CS5 tiền đang về trong hạn. Mỗi nhóm có giá trị và xếp hạng kèm lý do. Thiếu dữ liệu thì ghi "Chưa đủ dữ liệu", không xếp hạng.
- **Công thức:** CS2 = thực thu ÷ phải nhận đã đến hạn. Công thức CS1, CS3a, CS3b, CS4, CS5: Cần xác nhận: công thức chi tiết từng nhóm — BA M5 và N.
- **Tham số, bảng:** P-10, C6. Không phải điểm tín dụng; không đề xuất số tiền vay.
- **BR:** BR-12.

### R-M5-09. Ngưỡng xếp hạng sức khỏe dòng tiền
- **Nội dung:** Xếp hạng ba mức: Ổn định, Cần theo dõi, Cần xử lý.
- **Điều kiện (P-10):** CS2: Ổn định từ 98%; Cần theo dõi từ 95% đến dưới 98%; Cần xử lý dưới 95%. CS3a (đơn thu thừa): 0% Ổn định; trên 0% Cần xử lý. CS3b (sai lệch khác): đến 2% Ổn định; trên 2% đến 5% Cần theo dõi; trên 5% Cần xử lý.
- **Ví dụ kiểm:** phải nhận 100 triệu, thu 96,8 triệu → CS2 = 96,8%, Cần theo dõi (KPI-11).
- **Tham số, bảng:** P-10 (bảng C6). Đổi giá trị P-10 thì xếp hạng đổi, không sửa mã nguồn.
- **BR:** BR-12.

### R-M5-10. Ngày đánh giá và chế độ mô phỏng
- **Nội dung:** Bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung, áp dụng cho mọi màn hình đọc kết quả đối soát của M5 (SC-1, SC-9, SC-10, SC-11); không màn hình nào có ô chọn mô phỏng riêng. Chế độ chuẩn chạy tại P-01 (ngày đánh giá 02/12/2026; giờ chốt 23:59:59 theo định nghĩa P-01). Ngày đánh giá hiển thị dạng ngày "02/12/2026". Chế độ mô phỏng dùng mốc khác, không ghi đè chế độ chuẩn; khi đang mô phỏng, thanh trên chung hiện nhãn "Mô phỏng" và mọi thao tác ghi bị vô hiệu, API trả `INVALID_STATE`.
- **Điều kiện:** Chỉ hai mốc trong MVP: T2 02/12/2026 (chế độ chuẩn) và T3 04/12/2026 (mô phỏng). Ngày đánh giá sau 03/12/2026 với ORD-02186 thì chuyển Quá hạn (mô phỏng).
- **Tham số, bảng:** P-01, P-02.
- **BR:** BR-01 (chỉ số), BR-02.

### R-M5-11. Quyền xem và phạm vi dữ liệu
- **Nội dung:** Người có Q1 xem SC-1, SC-9, SC-10, SC-11. SC-1 có nút [Nạp dữ liệu] hiển thị cho tài khoản có Q2 và mở SC-8 (M1); nạp dữ liệu bị vô hiệu trong chế độ mô phỏng (API trả `INVALID_STATE`). Người có Q1 xem lịch sử nạp ở chế độ chỉ đọc. Vai trò RM chỉ xem SC-1 và SC-10 của cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; thu hồi đồng ý thì cửa hàng rời phạm vi ngay. RM không thấy dữ liệu người mua. M5 không có API ghi; thiếu quyền xem trả 403 `PERMISSION_DENIED` kèm `details.required`; RM chưa phân công trả 403 `CROSS_TENANT_DENIED`; đồng ý đã tắt trả 403 `CONSENT_REQUIRED`.
- **Điều kiện:** Phạm vi cửa hàng lấy từ phiên đăng nhập, không nhận `merchant_id` từ client. Mọi API kiểm quyền và ghi nhật ký (BR-22, BR-33).
- **Tham số, bảng:** C1, C2.
- **BR:** BR-01, BR-26 (N), BR-33.

### R-M5-12. Dùng chung kết quả đối soát, không tính lại
- **Nội dung:** Mọi chỉ số, bản đồ tiền, lịch và xếp hạng lấy từ kết quả bộ luật M2/M3/M4; M5 không tạo công thức tiền riêng. Báo cáo cùng kỳ phải khớp màn tổng quan cùng kỳ.
- **Điều kiện:** Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật.
- **Tham số, bảng:** C6.
- **BR:** BR-01, BR-06, BR-12.

## 3. Dữ liệu vào

| Nhóm dữ liệu | Trường chính | Nguồn |
|---|---|---|
| Ngoại lệ và phân loại | `order_id`, mã nguyên nhân, `is_exception`, bên giữ tiền, hạn chót | M2 |
| Tiền đang rủi ro | `open_exposure_vnd` (dương: cửa hàng đang thiếu; âm: giữ thừa; 0: không lệch) | M2 |
| Số tiền ròng, ngày dự kiến | số tiền ròng, ngày tiền về dự kiến, ngày gốc, SLA | M2 (F-02a) |
| Hồ sơ | trạng thái vòng đời, "Còn thiếu", "Hãng đã phản hồi", trạng thái duyệt | M3, M4 |
| Kết quả đối soát kỳ | kết quả F-02b, tổng hợp theo kỳ | M2 |
| Sao kê và giao dịch | dòng tiền về, `customer_payable_vnd`, `variance_vnd` | M1, M2 |
| Ngày đánh giá, chế độ | ngày đánh giá, cờ mô phỏng (F-12) | Số liệu F-12 |
| Tham số và cấu hình | P-01, P-02, P-03, P-04, P-07, P-10, P-18; C5, C6 | Bảng cấu hình (N) |
| Danh tính và quyền | tài khoản, vai trò, cửa hàng, trạng thái đồng ý chia sẻ | Phiên đăng nhập (N) |

## 4. Dữ liệu ra

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `merchant_id` | chuỗi | Cửa hàng, lấy từ phiên |
| `as_of_date` | ISO 8601 | Ngày đánh giá |
| `is_simulation` | boolean | Cờ nhãn "Mô phỏng" |
| `kpi[]` | mảng | 6 chỉ số, mỗi chỉ số có `code`, `value`, `unit`, `scope` (cửa hàng/kênh) |
| `money_map.holders[]` | mảng | Bên giữ tiền: `type`, `name`, `in_term_vnd`, `overdue_vnd`, `due_date` |
| `money_map.customer_held_vnd` | số nguyên | Tiền của khách đang giữ, hiển thị riêng: giữ thừa sau phí (MCH-011: 922.807đ); số phải hoàn khách (MCH-011: 931.000đ) là trường riêng `customer_refund_due_vnd` |
| `tasks[]` | mảng | Việc: đơn, kênh, bên giữ, mã nguyên nhân, số tiền, tuổi nợ, trạng thái, vai trò phụ trách |
| `report.total`, `report.open_issues[]`, `report.resolved[]` | mảng/số | Ba khối SC-9 |
| `health.cs1` … `health.cs5` | đối tượng | `value`, `rating` (Ổn định/Cần theo dõi/Cần xử lý), `reason` hoặc "Chưa đủ dữ liệu" |
| `calendar.groups[]` | mảng | Theo ngày hoặc tuần, ngày/tuần, khoản dự kiến; `calendar.overdue[]` tách riêng |
| `ai_summary` | đối tượng | 3 ý tóm tắt, `status` (ok/không phản hồi), phiên bản dữ liệu, phiên bản luật |

Tên trường JSON cuối cùng: Cần xác nhận: đối chiếu hợp đồng API với Backend trước khi nộp (nhóm Backend).

## 5. Ca biên và xử lý lỗi

| Ca | Điều kiện | Xử lý | Mã lỗi hoặc hiển thị |
|---|---|---|---|
| Tổng bản đồ tiền lệch | Tổng các bên giữ khác tổng đang về cộng quá hạn | Chặn kết quả | 422 `BUSINESS_RULE_VIOLATION` |
| Khoản IN_TRANSIT | Khoản trong hạn, mã IN_TRANSIT | Hiện nhóm trong hạn, nhãn "Chờ" | – |
| Tiền về một phần | ORD-00047 cần thu 418.460đ, sao kê 300.000đ | Còn thiếu 118.460đ, "Đang theo dõi", vẫn trong danh sách việc | – |
| Thiếu dữ liệu nhóm sức khỏe | Nhóm CS không đủ dữ liệu | Ghi "Chưa đủ dữ liệu", không xếp hạng nhóm đó | – |
| Ngưỡng P-10 đổi | Đổi giá trị P-10 | Xếp hạng tính lại theo giá trị mới | – |
| AI không phản hồi | Dịch vụ AI quá hạn hoặc lỗi | Màn hình vẫn hiện số liệu luật; khối tóm tắt ghi "AI không phản hồi: số liệu của luật vẫn hiển thị" | 503 `AI_UNAVAILABLE` chỉ ở API AI |
| AI lệch số | Số, ngày, mã trong đầu ra AI khác chỉ số | Chặn nháp tóm tắt, giữ số liệu luật | 422 `BUSINESS_RULE_VIOLATION` ở API AI |
| Thiếu quyền xem | Tài khoản không có Q1; RM không được phân công hoặc đồng ý đã tắt | Chặn | 403 `PERMISSION_DENIED` (`details.required = "Q1"`), `CROSS_TENANT_DENIED` hoặc `CONSENT_REQUIRED` |
| Thao tác ghi trong chế độ mô phỏng | Nạp dữ liệu khi thanh trên chung đang ở chế độ mô phỏng | Vô hiệu thao tác ghi | 409 `INVALID_STATE` |
| Kỳ rỗng | Kỳ chọn không có dữ liệu | Hiển thị trạng thái rỗng, tổng bằng 0 | – |
| Kỳ vượt phạm vi | Ngày đánh giá sai định dạng hoặc ngoài mốc | Chặn | 400 `VALIDATION_ERROR` |
| Cửa hàng không tồn tại / ngoài phạm vi | `merchant_id` lấy từ phiên trỏ cửa hàng không hợp lệ | Chặn | 404 `NOT_FOUND` |

## 6. Giới hạn MVP

| Giới hạn | Nội dung |
|---|---|
| Chỉ số | Đủ 6 chỉ số theo cửa hàng và kênh; tách tiền không phải bán hàng |
| Ngày đánh giá | T2 02/12/2026 (chế độ chuẩn) và T3 04/12/2026 (mô phỏng); chế độ mô phỏng không ghi đè chế độ chuẩn |
| Sức khỏe dòng tiền | CS1–CS5; CS3a giữ ngưỡng 0%; không chấm điểm tín dụng, không đề xuất số tiền vay |
| Lịch tiền về | Chỉ dùng luật; dùng lại F-02a; không có AI; đơn quá hạn tách riêng |
| Báo cáo kỳ | Dùng lại kết quả đối soát; tổng khớp màn tổng quan cùng kỳ |
| AI | Chỉ luồng L2 tóm tắt 3 ý; lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật |
| Không làm | F-15 dự báo nhiều kỳ (P2); nạp sao kê bổ sung là phần cắt đầu tiên khi trễ tiến độ (BR-10) |
| Góc nhìn RM | Dùng lại SC-1, SC-10 ở chế độ chỉ xem; không có màn hình riêng (P1) |
