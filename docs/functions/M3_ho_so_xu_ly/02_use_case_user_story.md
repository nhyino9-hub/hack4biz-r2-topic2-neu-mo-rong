# M3. Hồ sơ xử lý – 02. Use case và user story

Tài liệu mô tả ba use case của module M3 (UC-05, UC-07, UC-09) và các user story liên quan (US-04, US-06, US-09) kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Nguồn nội dung: BRD v1.1; quyết định ngày 19/12/2026; đường dẫn API, vai trò và mã lỗi theo `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; `backend/CONTRACT.md` v0.2.

## 1. Bảng use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-05 | Điều tra một đơn | Người có Q1; AI (L1) | Dòng gốc, công thức, bằng chứng, nguyên nhân, vai trò và tài khoản phụ trách có tên theo C5; AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn đổi; nút "Tạo lại giải thích" chỉ để sinh lại | SC-3 | BR-05, BR-11, BR-17 | P0 |
| UC-07 | Chuẩn bị đề xuất | Hệ thống, AI (L1); người có Q2 (sửa nháp tùy chọn); người có Q3 (duyệt) | AI L1 tự soạn nháp từ kết quả luật; luật kiểm lại số liệu; nháp khớp kiểm lại vào thẳng "Chờ duyệt cấp 1"; người có Q2 sửa nháp là tùy chọn, khi đã sửa thì nộp lại qua `POST /api/proposals/{action_id}/submit` | SC-3 | BR-15, BR-17, BR-18, BR-20 | P0 |
| UC-09 | Theo dõi đến khi đóng | Người có Q1; người có Q2; người có Q3; người có Q4 | Theo dõi số theo dõi theo hướng dòng tiền (Thu về, Hoàn trả, Chỉnh sổ); người duyệt cấp cuối gửi qua `POST /api/proposals/{action_id}/send`; ghi nhận "Hãng đã phản hồi"; đóng khi đủ điều kiện và chứng từ C4; xác nhận "chờ" IN_TRANSIT ngoài ma trận | SC-3 | BR-16 | P0, P1 |

Tham chiếu màn hình: SC-3 thuộc module M3. Hành động duyệt và gửi thực hiện tại SC-4 (module M4), sử dụng kết quả ma trận do hệ thống tra từ C3. Đường dẫn API theo `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13: duyệt `POST /api/proposals/{action_id}/approve`, từ chối `POST /api/proposals/{action_id}/reject` kèm `reason`, gửi `POST /api/proposals/{action_id}/send` (đề xuất v0.3, gửi mô phỏng, trạng thái `SENT`), hàng chờ `GET /api/merchants/{merchant_id}/proposals`, chi tiết `GET /api/orders/{order_id}`.

## 2. UC-05 — Điều tra một đơn (P0)

| Mục | Nội dung |
|---|---|
| Actor chính | Người có Q1; AI (L1) |
| Tầng | P0 |
| Màn hình | SC-3 |
| BR | BR-05, BR-11, BR-17 |
| Tiền điều kiện | Người dùng đã đăng nhập; phiên có phạm vi cửa hàng; đơn thuộc cửa hàng; kết quả luật của đơn đã có (M2); với đơn ngoại lệ: hồ sơ đã mở ở trạng thái "Phát hiện" hoặc trạng thái sau đó; hồ sơ đã gán tài khoản phụ trách có tên theo C5 khi mở |

### Luồng chính

1. Người có Q1 mở SC-3 từ danh sách việc hoặc từ danh sách đơn lệch; Giao diện gọi `GET /api/orders/{order_id}` (chi tiết đơn kèm đề xuất hiện hành `action_id`).
2. Backend kiểm phiên, phạm vi cửa hàng và quyền Q1; đọc hồ sơ, đơn, kết quả luật, cấu hình C5, C3.
3. Màn hình hiển thị khối tiền: số tiền ròng, ngày tiền về dự kiến (F-02a), hướng xử lý (D-15), số theo dõi theo hướng (Thu về: số cần thu/đòi; Hoàn trả: số phải hoàn cho khách; Chỉnh sổ: số còn chênh sổ), mã nguyên nhân.
4. Màn hình hiển thị dòng dữ liệu gốc, công thức, bằng chứng, độ tin cậy do luật tính (Cao, Vừa, Thấp).
5. Màn hình hiển thị bảng quyết định theo mã nguyên nhân: hướng xử lý, hành động, nhóm việc (nhãn), vai trò phụ trách (C5), người phụ trách có tên (hồ sơ tự gán tài khoản phụ trách theo C5 khi mở; vai trò chưa có tài khoản thì gán chủ cửa hàng), đường duyệt (số cấp từ C3).
6. Người có Q1 chọn dòng gốc của một con số để xem nguồn.
7. AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn thay đổi; không cần người dùng bấm. Backend gửi kết quả luật của đơn đã che tên, số điện thoại người mua.
8. AI trả lời giải thích tiếng Việt dễ hiểu kèm bằng chứng, độ tin cậy và nháp.
9. Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI. Đầu ra AI lệch số liệu luật: người duyệt chỉ thấy số liệu của luật; đầu ra AI thay bằng mẫu theo luật (cờ `fallback_used`).
10. Màn hình hiển thị giải thích đã kiểm trong khung AI L1 có nhãn "Do AI soạn, cần người duyệt"; người dùng xem xong.
11. Nút "Tạo lại giải thích" chỉ để sinh lại; không đổi mã nguyên nhân, không đổi số liệu luật, không tự gửi.

### Luồng thay thế

- 1a. Đơn `NONE` hoặc `IN_TRANSIT`: không có hồ sơ. Màn hình hiển thị kết quả đơn và nhãn tương ứng; `IN_TRANSIT` hiển thị "Chưa tới hạn, không đòi" và nút xác nhận "chờ" cho người có Q3; nút gọi `POST /api/orders/{order_id}/wait-confirmations` (M2, UC-06), ngoài ma trận, một người có Q3 được xác nhận nhiều đơn một lần, ghi tên từng đơn (ví dụ ORD-02186); không mở hồ sơ, không đi qua SC-4.
- 2a. Người dùng không có Q1: Backend trả 403 `ROLE_FORBIDDEN`.
- 2b. Đơn khác cửa hàng hoặc không tồn tại: Backend trả 404 `NOT_FOUND`.
- 6a. Con số không có dòng gốc: màn hình hiển thị "Cần xác nhận: thiếu dòng gốc" — coi là lỗi dữ liệu của luật (Cần xác nhận: mã lỗi cụ thể, nhóm Backend).
- 7a. Đơn có nhiều nguyên nhân khả dĩ hoặc ca mơ hồ D-18 (ví dụ minh họa, không lấy từ dữ liệu của Ban tổ chức: khoản báo có chưa gắn đơn TRANSFER_UNMATCHED khớp số tiền với hai đơn trong cửa sổ P-17): luật liệt kê ứng viên và tín hiệu (số tiền, thời điểm, tên người chuyển); AI L1 đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy do luật tính; AI không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên đi qua ma trận hai cấp (nhánh ngoại lệ E-M3-20).
- 7b. Thiếu bằng chứng: AI nêu rõ thiếu bằng chứng (E-M3-21).
- 7c. AI không phản hồi: màn hình vẫn hiện số liệu của luật; khung AI hiển thị dòng "AI không phản hồi: số liệu của luật vẫn hiển thị"; API AI trả 503 `AI_UNAVAILABLE` (E-M3-02).
- 7d. Dữ liệu nguồn của đơn thay đổi: AI L1 tự chạy lại; kết quả mới đi qua kiểm lại trước khi lưu.
- 11a. Người có Q1 bấm "Tạo lại giải thích": Backend gọi lại AI L1 (`POST /api/orders/{order_id}/explain`); kết quả mới qua kiểm lại; số liệu lệch bị chặn, màn hình chỉ hiện số liệu của luật.
- 11b. AI không phản hồi khi tạo lại: giữ giải thích cũ đã kiểm nếu có; ghi nhật ký.

### Ngoại lệ

| Mã | Ngoại lệ | Xử lý |
|---|---|---|
| E-M3-01 | Đầu ra AI có số tiền khác giá trị luật | Thay đầu ra bằng mẫu theo luật (cờ `fallback_used`); người duyệt chỉ thấy số liệu của luật |
| E-M3-02 | Dịch vụ AI không phản hồi | API AI trả 503 `AI_UNAVAILABLE`; số liệu luật vẫn hiển thị |
| E-M3-20 | Nhiều nguyên nhân khả dĩ; ca mơ hồ TRANSFER_UNMATCHED có hai ứng viên (ví dụ minh họa D-18) | Hiển thị danh sách giả thuyết xếp hạng kèm bằng chứng và độ tin cậy do luật tính, không khẳng định một nguyên nhân; không đổi mã nguyên nhân, không tự ghép |
| E-M3-21 | Thiếu bằng chứng | Ghi rõ thiếu bằng chứng; không bịa số |

### Hậu điều kiện

- Không thay đổi mã nguyên nhân và số liệu luật. Mỗi lần AI tự chạy (khi hồ sơ mở, khi dữ liệu nguồn của đơn đổi) và mỗi lần bấm "Tạo lại giải thích" ghi nhật ký; kết quả AI lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật để không gọi lại khi dữ liệu không đổi; AI không có quyền ghi.

## 3. UC-07 — Chuẩn bị đề xuất (P0)

| Mục | Nội dung |
|---|---|
| Actor chính | Hệ thống, AI (L1); người có Q2 (sửa nháp tùy chọn) |
| Tầng | P0 |
| Màn hình | SC-3 |
| BR | BR-15, BR-17, BR-18, BR-20 |
| Tiền điều kiện | Hồ sơ đang ở "Phát hiện" và đã gán tài khoản phụ trách có tên theo C5 khi mở; kết quả luật của đơn đã có; AI chạy bằng tài khoản dịch vụ không quyền ghi |

### Luồng chính

1. Hệ thống tự gọi AI L1 khi hồ sơ mở và khi dữ liệu nguồn của đơn thay đổi; không còn bước người dùng bấm "giải thích và soạn nháp". AI soạn nháp theo đơn từ kết quả luật đã tính (không phải từ văn bản tự do).
2. AI soạn nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng; nháp không chứa tên, số điện thoại người mua.
3. Backend gọi luật kiểm lại mọi số tiền, ngày, mã trong nháp so với giá trị luật.
4. Luật khớp: nháp hợp lệ. Backend tra ma trận C3 tại phiên bản hiện hành để ra số cấp và vai trò từng cấp. Hồ sơ ≤ 1.000.000đ, không đổi sổ sách: 1 cấp (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng). Hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback hoặc > 1.000.000đ: 2 cấp (`APPROVER_L1` là Quản lý, `APPROVER_L2` là Chủ cửa hàng), hai tài khoản khác nhau; ngưỡng 1.000.000đ tính trên tổng cùng hồ sơ và tổng cùng bên giữ tiền trong ngày đánh giá; AI không duyệt, không tính cấp.
5. Backend ghi nhật ký và chuyển thẳng hồ sơ từ "Phát hiện" sang "Chờ duyệt cấp 1"; bỏ bước bắt buộc người có Q2 xem, sửa, lưu nháp.
6. Hồ sơ xuất hiện trong hàng chờ duyệt tại SC-4 (M4) với số cấp yêu cầu, vai trò và người duyệt từng cấp.
7. Sửa nháp là tùy chọn của người có Q2 trước khi duyệt: `PUT /api/proposals/{action_id}/draft` (lộ trình), mỗi lần sửa đi qua kiểm lại; khi đã sửa, người có Q2 nộp lại qua `POST /api/proposals/{action_id}/submit`.
8. Người có Q3 duyệt tại SC-4 qua `POST /api/proposals/{action_id}/approve`; nút [Duyệt] khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng. Người duyệt cấp cuối gửi qua `POST /api/proposals/{action_id}/send`; hệ thống không tự gửi.

### Luồng thay thế

- 1a. AI không phản hồi: API AI trả 503 `AI_UNAVAILABLE`; hồ sơ vẫn mở; màn hình vẫn hiện số liệu của luật; người có Q2 tạo nháp thủ công theo cách cũ; hệ thống không tự chuyển "Chờ duyệt" khi chưa có nháp hợp lệ (E-M3-02).
- 1b. Dữ liệu nguồn của đơn thay đổi: AI L1 tự chạy lại; kết quả mới đi qua kiểm lại trước khi lưu.
- 3a. Đầu ra AI lệch số tiền, ngày hoặc mã: chặn nháp; đầu ra AI thay bằng mẫu theo luật (cờ `fallback_used`); người duyệt chỉ thấy số liệu của luật; hồ sơ vẫn chuyển "Chờ duyệt cấp 1" với nháp mẫu theo luật (E-M3-01).
- 4a. Tổng các hành động cùng hồ sơ hoặc tổng các hành động gửi cùng một bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá vượt 1.000.000đ: áp 2 cấp (E-M3-31).
- 5a. Cấu hình C3 thiếu dòng khớp hoặc thiếu vai trò một cấp: 422 `BUSINESS_RULE_VIOLATION`; hồ sơ không vào "Chờ duyệt".
- 5b. Không có tài khoản nào có Q3 trong cửa hàng: hồ sơ vẫn vào "Chờ duyệt"; hiển thị "Chờ duyệt cấp 1"; không tự động bỏ qua cấp.
- 5c. Cấu hình C5 thay đổi sau khi hồ sơ mở: hồ sơ mở trước đó giữ vai trò và người phụ trách đã gán; hồ sơ mở sau gán theo cấu hình mới (Cần xác nhận: xem R-M3-03).
- 7a. Người có Q2 sửa nháp làm số tiền, ngày, mã khác giá trị luật: lần lưu bị chặn (422 `BUSINESS_RULE_VIOLATION`, `details.gia_tri_luat`), màn hình hiện giá trị của luật; hồ sơ giữ trạng thái hiện tại (E-M3-03).
- 7b. Người có Q2 sửa nháp hợp lệ rồi nộp lại: `PUT /api/proposals/{action_id}/draft` (lộ trình) rồi `POST /api/proposals/{action_id}/submit`; hồ sơ vào "Chờ duyệt cấp 1".

### Ngoại lệ

| Mã | Ngoại lệ | Xử lý |
|---|---|---|
| E-M3-01 | AI soạn số tiền khác giá trị luật | Chặn nháp; đầu ra AI thay bằng mẫu theo luật (cờ `fallback_used`); người duyệt chỉ thấy số liệu của luật |
| E-M3-02 | AI không phản hồi | 503 `AI_UNAVAILABLE`; không có nháp tự động; tạo nháp thủ công; số liệu luật vẫn hiện |
| E-M3-03 | Người có Q2 sửa số tiền khác giá trị luật | Từ chối lưu 422 `BUSINESS_RULE_VIOLATION`; hồ sơ không chuyển "Chờ duyệt" |
| E-M3-15 | Tài khoản dịch vụ AI gọi API ghi | Từ chối 403 `ROLE_FORBIDDEN` |
| E-M3-16 | Gọi API ghi với `merchant_id` ngoài phiên | Từ chối 404 `NOT_FOUND` |

### Hậu điều kiện

- Hồ sơ ở "Chờ duyệt" kèm cấp đang chờ, số cấp, vai trò và người duyệt từng cấp ghi nhận theo phiên bản ma trận tại thời điểm chuyển; nháp được lưu kèm bằng chứng; nhật ký ghi thêm bản ghi cho lần AI tự chạy, lần sửa nháp, lần nộp lại và lần chuyển trạng thái.
- Nháp chưa được gửi đi đâu; việc duyệt và gửi thuộc UC-08 tại SC-4 (M4): duyệt `POST /api/proposals/{action_id}/approve`, gửi `POST /api/proposals/{action_id}/send` (đề xuất v0.3, gửi mô phỏng, trạng thái `SENT`); hệ thống không tự gửi.

## 4. UC-09 — Theo dõi đến khi đóng (P0; phần P1 ghi gọn)

| Mục | Nội dung |
|---|---|
| Actor chính | Người có Q1; người có Q2; người có Q3; người có Q4 |
| Tầng | P0; P1 (tính lại "còn thiếu" khi nạp sao kê mới) |
| Màn hình | SC-3 |
| BR | BR-16 |
| Tiền điều kiện | Hồ sơ đã được gửi (trạng thái "Đang theo dõi"); có kết quả duyệt và gửi từ M4; phạm vi cửa hàng từ phiên |

**Hướng dòng tiền (D-15):** hồ sơ có trường "Hướng xử lý" gán theo mã nguyên nhân. Ba hướng giữ nguyên 7 trạng thái.

| Hướng | Mã nguyên nhân | Số theo dõi | "Đã gửi" | Chứng từ đóng (C4) |
|---|---|---|---|---|
| Thu về | COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, FEE_OVERCHARGE, SHIPPING_OMITTED, PARTIAL_PAYMENT, FALSE_PAYMENT_SUCCESS, CHARGEBACK | Còn thiếu = số cần thu − số đã về theo sao kê | Đã gửi yêu cầu cho bên giữ tiền | Dòng sao kê khớp; xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền |
| Hoàn trả | DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED | Còn phải hoàn = số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn (bảng `refunds` hoặc giao dịch hoàn trên cổng) | Đã gửi lệnh hoàn cho cổng thanh toán | Chứng từ hoàn tiền + quyết định đã duyệt |
| Chỉnh sổ | TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED, STALE_FEE_SCHEDULE | Còn chênh sổ = chênh lệch giữa sổ và số theo luật | Đã chuyển bút toán đề xuất cho người ghi sổ (hệ thống và AI không ghi sổ); hệ thống đối chiếu lại ở lần nạp dữ liệu sau | Bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt |

CHARGEBACK (D-20): ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp, là bên ngoài hệ thống, giả lập như bên thứ ba; DOSANA chuẩn bị hồ sơ bằng chứng và đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận; không thêm vai trò mới; chargeback luôn 2 cấp.

### Luồng chính

1. Người có Q1 mở SC-3 của hồ sơ ở "Đang theo dõi" (`GET /api/orders/{order_id}`).
2. Hệ thống hiển thị hướng xử lý, số theo dõi theo hướng (Thu về: "Còn thiếu" = số cần thu − số đã về theo sao kê; Hoàn trả: "Còn phải hoàn" = số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn; Chỉnh sổ: "Còn chênh sổ" = chênh lệch giữa sổ và số theo luật) và "Hãng đã phản hồi" (nếu có).
3. Hãng vận chuyển hoặc bên giữ tiền phản hồi; người có Q2 ghi nhận ngày và nội dung phản hồi qua `POST /api/proposals/{action_id}/carrier-response` (lộ trình).
4. Backend lưu trường "Hãng đã phản hồi"; trạng thái giữ "Đang theo dõi"; "còn thiếu" không đổi; ghi nhật ký.
5. Dữ liệu mới về (sao kê, chứng từ hoàn hoặc đối chiếu sổ); hệ thống tính lại số theo dõi.
6. Trường hợp số theo dõi = 0: hệ thống tự gắn chứng từ C4 tương ứng (Thu về: dòng sao kê khớp; Hoàn trả: chứng từ hoàn tiền; Chỉnh sổ: bút toán đã ghi khớp) và chuyển "Chờ xác nhận đóng".
7. Trường hợp số theo dõi > 0 (tiền về một phần, hoàn một phần, chênh sổ còn lại): giữ "Đang theo dõi"; hồ sơ vẫn trong danh sách việc.
8. Trường hợp bên giữ tiền từ chối phần còn lại: người có Q3 lập quyết định xử lý phần còn lại (ví dụ xóa nợ, hoàn tiền, chỉnh sổ) và quyết định đi qua ma trận tại dòng thay đổi sổ sách (bộ mẫu 2 cấp, M4).
9. Quyết định đủ số cấp: chuyển "Chờ xác nhận đóng"; chưa đủ cấp: giữ trạng thái hiện tại.
10. Người có Q4 mở hồ sơ "Chờ xác nhận đóng", kiểm chứng từ theo C4 và xác nhận đóng qua `POST /api/proposals/{action_id}/close` (lộ trình).
11. Backend kiểm quyền Q4, trạng thái "Chờ xác nhận đóng" và đủ chứng từ C4.
12. Đủ điều kiện: chuyển "Đã đóng"; ghi nhật ký; số theo dõi rời danh sách việc.

### Luồng thay thế

- 3a. Không có phản hồi của hãng: bỏ qua bước 3–4; hồ sơ vẫn theo dõi theo "còn thiếu".
- 6a. Hồ sơ đã có quyết định xử lý phần còn lại đã duyệt trước khi số theo dõi = 0: chuyển "Chờ xác nhận đóng" theo điều kiện quyết định đã duyệt.
- 8a. Người có Q2 lập quyết định xóa nợ cho 118.460đ còn lại của ORD-00047: quyết định cần 2 cấp; chỉ sau khi đủ 2 cấp hồ sơ sang "Chờ xác nhận đóng".
- 10a. Hồ sơ tranh chấp thẻ (CHARGEBACK, D-20): ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp, là bên ngoài hệ thống, giả lập như bên thứ ba; DOSANA chuẩn bị hồ sơ bằng chứng, đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận; danh sách việc hiển thị đếm ngược, xếp theo hạn; khi mở SC-3 hiển thị hạn phản hồi; không thêm vai trò mới.
- 10b. Người dùng không có Q4: từ chối 403 `ROLE_FORBIDDEN`, ghi nhật ký lần bị chặn.
- 11a. Thiếu chứng từ C4: từ chối 422 `BUSINESS_RULE_VIOLATION`, nêu chứng từ còn thiếu ở `details.chung_tu_con_thieu`; hồ sơ giữ "Chờ xác nhận đóng" (E-M3-08).
- 11b. Tài khoản đã sửa nháp hoặc đã duyệt: xác nhận đóng theo C4 không phụ thuộc luật cứng 2–3 của ma trận; Cần xác nhận: có cấm người đã sửa nháp xác nhận đóng không (nhóm sản phẩm).
- 10c. Hồ sơ ORD-00373 (Hoàn trả, DUPLICATE_CAPTURE, 931.000đ, đổi sổ sách): số phải hoàn cho khách 931.000đ (D-12; phí cổng 8.193đ không được hoàn); chưa có chứng từ hoàn thì "Còn phải hoàn" 931.000đ, giữ "Đang theo dõi"; quyết định hoàn tiền cần 2 cấp (cấp 1 Quản lý `APPROVER_L1`, cấp 2 Chủ cửa hàng `APPROVER_L2`, hai tài khoản khác nhau; người đã sửa nháp không duyệt cấp cuối); có chứng từ hoàn tiền và quyết định hoàn tiền đã duyệt đủ 2 cấp thì chuyển "Chờ xác nhận đóng"; đóng khi có chứng từ hoàn tiền, quyết định đã duyệt và người có Q4 xác nhận.
- 10d. Hồ sơ ORD-00047 (Thu về, 418.460đ, không đổi sổ sách): 1 cấp; một người có Q3 (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng) duyệt cấp 1 rồi gửi qua `POST /api/proposals/{action_id}/send`; sau gửi hồ sơ "Đang theo dõi".
- 10e. Hồ sơ ORD-01646 (Thu về, 2.483.020đ, MCH-030): 2 cấp; cửa hàng chỉ có một tài khoản Q3 nên dừng ở "Chờ duyệt cấp 2", vẫn trong danh sách việc.
- 10f. Đơn ORD-02186 (IN_TRANSIT, 120.990đ đang về): không mở hồ sơ; một người có Q3 xác nhận "chờ" trên SC-3 qua `POST /api/orders/ORD-02186/wait-confirmations` (M2, UC-06), ngoài ma trận, không đi qua SC-4; được xác nhận nhiều đơn một lần, ghi tên từng đơn.
- P1: nạp sao kê mới tại SC-8 (M1) → hệ thống tự tính lại "còn thiếu" cho hồ sơ "Đang theo dõi"; không cần thao tác người.

### Ngoại lệ

| Mã | Ngoại lệ | Xử lý |
|---|---|---|
| E-M3-04 | Ghi nhận "Hãng đã phản hồi" | Lưu trường, không đổi trạng thái |
| E-M3-05 | Tiền về một phần 300.000đ | Còn thiếu 118.460đ, "Đang theo dõi" |
| E-M3-06 | Tiền về đủ | Còn thiếu 0đ, "Chờ xác nhận đóng", chứng từ dòng sao kê khớp |
| E-M3-07 | Quyết định xóa nợ chưa đủ 2 cấp | Chưa chuyển "Chờ xác nhận đóng" |
| E-M3-08 | Thiếu chứng từ C4 khi xác nhận đóng | 422 `BUSINESS_RULE_VIOLATION` kèm danh sách chứng từ còn thiếu |
| E-M3-09 | Không có Q4 | 403 `ROLE_FORBIDDEN` |
| E-M3-10 | Còn thiếu = 0 và không ai xác nhận | Giữ "Chờ xác nhận đóng"; không tự đóng |
| E-M3-18 | Sai trạng thái khi đóng (ví dụ "Đang theo dõi") | 409 `STATE_CONFLICT` |
| E-M3-24 | Nạp sao kê mới (P1) | Tính lại số theo dõi tự động |
| E-M3-26 | Hồ sơ hoàn trả ORD-00373 chưa có chứng từ hoàn | Còn phải hoàn 931.000đ; giữ "Đang theo dõi"; đóng khi có chứng từ hoàn và quyết định đã duyệt |
| E-M3-30 | Xác nhận "chờ" nhiều đơn IN_TRANSIT một lần | Một người có Q3 xác nhận; nhật ký ghi tên từng đơn, tài khoản, thời điểm |

### Hậu điều kiện

- Hồ sơ ở "Đã đóng" chỉ khi có xác nhận của người có Q4 và đủ chứng từ C4 theo hướng dòng tiền; mọi thay đổi ghi nhật ký kiểm toán chỉ ghi thêm.
- Không tồn tại đường tự đóng ở mọi trường hợp. Số theo dõi theo hướng không rời danh sách việc trước khi hồ sơ "Đã đóng". Gửi là thao tác riêng của người duyệt cấp cuối; hệ thống không tự gửi.

## 5. User story

### US-04 (UC-04, UC-05, P0) — chép từ nguồn

Vai trò: người có Q1. Nhu cầu: danh sách việc xếp theo ưu tiên, nguyên nhân dựa trên bằng chứng. Mục đích: xử lý tiền của khách trước.

- Cho trước MCH-011 có ORD-00373 (hai giao dịch thành công, mỗi giao dịch 931.000đ); Khi chạy đối soát; Thì đơn được gán DUPLICATE_CAPTURE và đứng đầu danh sách.
- Cho trước hai dòng chỉ khác câu chữ mô tả hoặc thứ tự dòng; Khi chạy đối soát; Thì kết quả phân loại giống nhau. (ca biên)
- Cho trước sao kê có lãi, phí tài khoản và khoản chưa rõ nguồn; Khi chạy đối soát; Thì khoản phi doanh thu không vào tổng thực thu; khoản chưa rõ nguồn hiện nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại". (ca biên)
- (bổ sung) Cho trước hồ sơ đã "Đã đóng"; Khi mở danh sách việc; Thì hồ sơ không còn trong danh sách việc; hồ sơ chưa "Đã đóng" vẫn còn dù còn thiếu = 0. (ca biên)

### US-06 (UC-05, UC-07, P0) — chép từ nguồn

Vai trò: người có Q2. Nhu cầu: giải thích dễ hiểu và nháp kèm bằng chứng cho một đơn. Mục đích: lập hồ sơ nhanh và đúng.

- Cho trước ORD-00047 đã có kết quả của luật; Khi hồ sơ mở (không cần bấm); Thì AI (L1) tự chạy và nêu đúng bên giữ tiền, số tiền, ngày, nguyên nhân; nháp gửi J&T có mã vận đơn, ngày giao, số tiền đã thu, đề nghị bảng kê; không có tên, số điện thoại người mua; nháp khớp kiểm lại của luật thì hồ sơ chuyển thẳng "Chờ duyệt cấp 1"; trạng thái ban đầu là nháp.
- Cho trước dữ liệu nguồn của đơn ORD-00047 thay đổi; Khi Backend phát hiện thay đổi; Thì AI L1 tự chạy lại, kết quả mới qua kiểm lại trước khi lưu. (ca biên)
- Cho trước đầu ra của AI có số tiền khác giá trị luật; Khi luật kiểm lại; Thì nháp AI thay bằng mẫu theo luật (cờ `fallback_used`); người duyệt chỉ thấy số liệu của luật. (ca lỗi)
- Cho trước dịch vụ AI không phản hồi; Khi hồ sơ mở hoặc dữ liệu nguồn của đơn đổi; Thì API AI trả 503 `AI_UNAVAILABLE`, màn hình vẫn hiện số liệu của luật. (ca lỗi)
- Cho trước người có Q2 sửa số tiền trong nháp khác giá trị luật; Khi lưu nháp; Thì luật kiểm lại và chặn (422 `BUSINESS_RULE_VIOLATION`), hồ sơ không chuyển "Chờ duyệt". (ca lỗi)
- (bổ sung) Cho trước tài khoản chỉ có Q1; Khi gọi API lưu nháp; Thì Backend trả 403 `ROLE_FORBIDDEN` và ghi nhật ký lần bị chặn. (ca lỗi)
- (bổ sung) Cho trước đơn có nhiều nguyên nhân khả dĩ; Khi AI L1 tự chạy lúc hồ sơ mở; Thì đầu ra là danh sách giả thuyết xếp hạng kèm bằng chứng và độ tin cậy, không khẳng định một nguyên nhân. (ca biên)
- (bổ sung, ví dụ minh họa D-18, không lấy từ dữ liệu của Ban tổ chức) Cho trước khoản báo có chưa gắn đơn (TRANSFER_UNMATCHED) khớp số tiền với hai đơn trong cửa sổ P-17; Khi AI L1 tự chạy lúc hồ sơ mở; Thì luật liệt kê hai ứng viên và tín hiệu (số tiền, thời điểm, tên người chuyển); AI xếp hạng giả thuyết kèm bằng chứng và độ tin cậy do luật tính, không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp. (ca biên)
- (bổ sung) Cho trước hồ sơ đã ở "Chờ duyệt cấp 1"; Khi người có Q1 bấm "Tạo lại giải thích"; Thì AI sinh lại kết quả và kết quả mới qua kiểm lại; không đổi mã nguyên nhân, không đổi số liệu luật, không tự gửi. (ca biên)
- (bổ sung) Cho trước ORD-00047 (418.460đ, không đổi sổ sách); Khi nháp AI khớp kiểm lại; Thì hồ sơ vào thẳng "Chờ duyệt cấp 1" với 1 cấp (Quản lý, `APPROVER_L1`); không có bước bắt buộc người có Q2 xem, sửa, lưu nháp; người duyệt cấp 1 là người duyệt cấp cuối và gửi.
- (bổ sung) Cho trước ORD-00373 (hoàn tiền 931.000đ, đổi sổ sách); Khi nháp AI khớp kiểm lại; Thì hồ sơ vào thẳng "Chờ duyệt cấp 1" với 2 cấp (cấp 1 Quản lý `APPROVER_L1`, cấp 2 Chủ cửa hàng `APPROVER_L2`), hai tài khoản khác nhau. (ca biên)
- (bổ sung) Cho trước ORD-01646 (2.483.020đ, cửa hàng một tài khoản); Khi hệ thống tra ma trận; Thì hồ sơ cần 2 cấp và dừng ở "Chờ duyệt cấp 2" vì không có tài khoản hợp lệ khác. (ca biên)
- (bổ sung) Cho trước người có Q2 đã sửa nháp; Khi lưu nháp hợp lệ; Thì người có Q2 nộp lại qua `POST /api/proposals/{action_id}/submit`; không có bước bắt buộc lưu nháp trước khi vào hàng chờ. (ca biên)

### US-09 (UC-09, P0, P1) — chép từ nguồn

Vai trò: người có Q2 và người có Q4. Nhu cầu: theo dõi hồ sơ đến khi tiền về đủ hoặc phần còn thiếu được xử lý, rồi đóng có chứng từ. Mục đích: khoản thiếu không rời danh sách việc. Số 300.000đ là dữ liệu kịch bản kiểm thử, không có trong bộ dữ liệu của Ban tổ chức.

- Cho trước hồ sơ ORD-00047 (hướng Thu về) "Đã gửi", chưa có tiền về; Khi mở hồ sơ; Thì trạng thái "Đang theo dõi", còn thiếu 418.460đ.
- Cho trước J&T phản hồi; Khi người có Q2 ghi nhận "Hãng đã phản hồi" (ngày, nội dung); Thì trường được lưu, trạng thái giữ "Đang theo dõi", còn thiếu giữ 418.460đ. (ca biên)
- Cho trước sao kê ghi nhận 300.000đ cho ORD-00047; Khi hệ thống tính lại; Thì còn thiếu 118.460đ, trạng thái giữ "Đang theo dõi", hồ sơ vẫn trong danh sách việc. (ca biên: hãng đã phản hồi, tiền về một phần)
- Cho trước sao kê ghi nhận đủ phần còn lại; Khi hệ thống tính lại; Thì còn thiếu 0đ, trạng thái "Chờ xác nhận đóng", dòng sao kê khớp được gắn làm chứng từ (C4).
- Cho trước J&T từ chối trả 118.460đ còn lại; Khi người có Q2 lập quyết định xóa nợ; Thì quyết định đi qua ma trận ở dòng thay đổi sổ sách (2 cấp); chỉ sau khi đủ 2 cấp hồ sơ mới sang "Chờ xác nhận đóng". (ca biên)
- Cho trước hồ sơ ORD-00373 (hướng Hoàn trả, DUPLICATE_CAPTURE), chưa có chứng từ hoàn; Khi mở hồ sơ; Thì số theo dõi "Còn phải hoàn" = 931.000đ (số phải hoàn cho khách; phí cổng 8.193đ không được hoàn) và trạng thái "Đang theo dõi". (ca biên)
- Cho trước hồ sơ ORD-00373 "Đang theo dõi" đã có chứng từ hoàn tiền và quyết định hoàn tiền đã duyệt đủ 2 cấp (cấp 1 Quản lý `APPROVER_L1`, cấp 2 Chủ cửa hàng `APPROVER_L2`); Khi hệ thống tính lại và người có Q4 xác nhận đóng; Thì hồ sơ chuyển "Chờ xác nhận đóng" rồi "Đã đóng" với chứng từ hoàn tiền + quyết định đã duyệt. (ca biên)
- Cho trước hồ sơ xóa nợ thiếu "phản hồi của bên giữ tiền"; Khi người có Q4 xác nhận đóng; Thì Backend từ chối với lỗi 422 `BUSINESS_RULE_VIOLATION` và nêu chứng từ còn thiếu theo C4. (ca lỗi)
- Cho trước hồ sơ "Chờ xác nhận đóng"; Khi tài khoản không có Q4 bấm đóng; Thì Backend trả lỗi 403 `ROLE_FORBIDDEN`. (ca lỗi)
- Cho trước còn thiếu = 0 và không có tài khoản nào xác nhận; Khi qua bất kỳ khoảng thời gian nào; Thì hồ sơ giữ "Chờ xác nhận đóng"; không có đường tự đóng. (ca biên)
- Cho trước hồ sơ tranh chấp thẻ (CHARGEBACK, D-20) đã nhập hạn phản hồi; Khi mở danh sách việc; Thì thấy đếm ngược và hồ sơ xếp theo hạn; hồ sơ chờ cửa hàng duyệt và gửi theo ma trận (2 cấp), ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp; không thêm vai trò mới.
- (bổ sung) Cho trước đơn ORD-02186 (IN_TRANSIT, 120.990đ đang về, chưa tới hạn, hạn 03/12/2026); Khi một người có Q3 xác nhận "chờ đến ngày X" trên SC-3; Thì gọi `POST /api/orders/ORD-02186/wait-confirmations` (M2, UC-06), không mở hồ sơ, không đi qua SC-4, ngoài ma trận; một người có Q3 được xác nhận nhiều đơn IN_TRANSIT một lần, ghi tên từng đơn. (ca biên)
- P1: Cho trước hồ sơ "Đang theo dõi"; Khi nạp sao kê mới tại SC-8; Thì "còn thiếu" được tính lại tự động.
- (bổ sung) Cho trước hồ sơ "Phát hiện" chưa có nháp hợp lệ (AI không phản hồi, chưa tạo nháp thủ công); Khi hệ thống tra ma trận; Thì hồ sơ chưa chuyển "Chờ duyệt". (ca biên)

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Thời điểm chạy AI L1 | Người dùng bấm giải thích hoặc bấm soạn nháp mới gọi AI | AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn đổi; nút "Tạo lại giải thích" chỉ để sinh lại; không đổi mã nguyên nhân, không đổi số liệu luật, không tự gửi | Quyết định 19/12/2026 |
| Người phụ trách | Chỉ nêu vai trò phụ trách theo C5 | Hồ sơ tự gán tài khoản phụ trách có tên theo C5 khi mở; vai trò chưa có tài khoản thì gán chủ cửa hàng; ghi nhật ký | Quyết định 19/12/2026 |
| Bước người có Q2 xem, sửa, lưu nháp | Bắt buộc trước khi chuyển "Chờ duyệt" | Bỏ bước bắt buộc; nháp AI khớp kiểm lại vào thẳng "Chờ duyệt cấp 1"; sửa nháp tùy chọn (`PUT /api/proposals/{action_id}/draft`, lộ trình), khi đã sửa thì nộp lại qua `POST /api/proposals/{action_id}/submit` | Quyết định 19/12/2026 |
| Đầu ra AI lệch số liệu luật | Chặn nháp, hiện giá trị của luật | Người duyệt chỉ thấy số liệu của luật; đầu ra AI thay bằng mẫu theo luật (cờ `fallback_used`) | Quyết định 19/12/2026 |
| Số người duyệt | Chưa nêu theo bảng hành động | ≤ 1.000.000đ, không đổi sổ sách: 1 cấp (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng); hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback hoặc > 1.000.000đ: 2 cấp (`APPROVER_L1`, `APPROVER_L2`), hai tài khoản khác nhau; chống chia nhỏ theo tổng cùng hồ sơ và tổng cùng bên giữ tiền trong ngày đánh giá; AI không duyệt, không tính cấp | Quyết định 19/12/2026 |
| Nút Duyệt và Gửi | Duyệt và gửi tại SC-4 | Nút Duyệt khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng; gửi là thao tác riêng của người duyệt cấp cuối qua `POST /api/proposals/{action_id}/send` (v0.3, gửi mô phỏng, trạng thái `SENT`); hệ thống không tự gửi | Quyết định 19/12/2026 |
| Xác nhận "chờ" IN_TRANSIT | Gọi API `hold-confirmation` của M2 | Gọi `POST /api/orders/{order_id}/wait-confirmations`; một người có Q3, ngoài ma trận, được xác nhận nhiều đơn một lần, ghi tên từng đơn (ORD-02186) | Quyết định 19/12/2026 |
| Đường dẫn API và mã lỗi | Đường dẫn cũ `cases/{case_id}`; mã lỗi theo bộ chung trước 19/12/2026 | `GET /api/orders/{order_id}`, `PUT /api/proposals/{action_id}/draft`, `POST /api/proposals/{action_id}/submit`; `ROLE_FORBIDDEN`, `NOT_FOUND`, `STATE_CONFLICT` theo `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 | Quyết định 19/12/2026 |
| Ví dụ kiểm thử | Chưa nêu đủ theo quyết định | ORD-00047 (418.460đ, không đổi sổ) một người duyệt rồi gửi; ORD-00373 (hoàn tiền 931.000đ, đổi sổ) hai người; ORD-01646 dừng ở "Chờ duyệt cấp 2"; ORD-02186 xác nhận "chờ" | Quyết định 19/12/2026 |
