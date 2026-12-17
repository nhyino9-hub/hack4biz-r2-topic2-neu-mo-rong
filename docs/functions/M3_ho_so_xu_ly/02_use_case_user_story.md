# M3. Hồ sơ xử lý – 02. Use case và user story

Tài liệu mô tả ba use case của module M3 (UC-05, UC-07, UC-09) và các user story liên quan (US-04, US-06, US-09) kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Nguồn nội dung: BRD v1.1.

## 1. Bảng use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-05 | Điều tra một đơn | Người có Q1; AI (L1) | Dòng gốc, công thức, bằng chứng, nguyên nhân, vai trò phụ trách; AI giải thích | SC-3 | BR-05, BR-11, BR-17 | P0 |
| UC-07 | Chuẩn bị đề xuất | Hệ thống, AI (L1); người có Q2 | AI soạn nháp từ kết quả luật; người có Q2 sửa nếu cần; luật kiểm lại số liệu; hệ thống tra ma trận và chuyển "Chờ duyệt" | SC-3 | BR-15, BR-17, BR-18, BR-20 | P0 |
| UC-09 | Theo dõi đến khi đóng | Người có Q1; người có Q2; người có Q4 | Theo dõi số theo dõi theo hướng dòng tiền (Thu về, Hoàn trả, Chỉnh sổ); ghi nhận "Hãng đã phản hồi"; đóng khi đủ điều kiện và chứng từ C4 | SC-3 | BR-16 | P0, P1 |

Tham chiếu màn hình: SC-3 thuộc module M3. Hành động duyệt và gửi thực hiện tại SC-4 (module M4), sử dụng kết quả ma trận do hệ thống tra từ C3.

## 2. UC-05 — Điều tra một đơn (P0)

| Mục | Nội dung |
|---|---|
| Actor chính | Người có Q1; AI (L1) |
| Tầng | P0 |
| Màn hình | SC-3 |
| BR | BR-05, BR-11, BR-17 |
| Tiền điều kiện | Người dùng đã đăng nhập; phiên có phạm vi cửa hàng; đơn thuộc cửa hàng; kết quả luật của đơn đã có (M2); với đơn ngoại lệ: hồ sơ đã mở ở trạng thái "Phát hiện" hoặc trạng thái sau đó |

### Luồng chính

1. Người có Q1 mở SC-3 từ danh sách việc hoặc từ danh sách đơn lệch.
2. Backend kiểm phiên, phạm vi cửa hàng và quyền Q1; đọc hồ sơ, đơn, kết quả luật, cấu hình C5.
3. Màn hình hiển thị khối tiền: số tiền ròng, ngày tiền về dự kiến (F-02a), hướng xử lý (D-15), số theo dõi theo hướng (Thu về: số cần thu/đòi; Hoàn trả: số phải hoàn cho khách; Chỉnh sổ: số còn chênh sổ), mã nguyên nhân.
4. Màn hình hiển thị dòng dữ liệu gốc, công thức, bằng chứng, độ tin cậy do luật tính (Cao, Vừa, Thấp).
5. Màn hình hiển thị bảng quyết định theo mã nguyên nhân: hướng xử lý, hành động, nhóm việc (nhãn), vai trò phụ trách (C5), đường duyệt (số cấp từ C3).
6. Người có Q1 chọn dòng gốc của một con số để xem nguồn.
7. Người có Q1 bấm giải thích; Backend gọi AI luồng L1 với dữ liệu đã che.
8. AI trả lời giải thích tiếng Việt dễ hiểu kèm bằng chứng và độ tin cậy.
9. Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI.
10. Màn hình hiển thị giải thích đã kiểm trong khung AI L1 có nhãn "Do AI soạn, cần người duyệt"; người dùng xem xong.

### Luồng thay thế

- 1a. Đơn `NONE` hoặc `IN_TRANSIT`: không có hồ sơ. Màn hình hiển thị kết quả đơn và nhãn tương ứng; `IN_TRANSIT` hiển thị "Chưa tới hạn, không đòi" và nút xác nhận "chờ" cho người có Q3; nút gọi `POST /api/v1/orders/{order_id}/hold-confirmation` (M2, UC-06), không mở hồ sơ, không đi qua SC-4.
- 2a. Người dùng không có Q1: Backend trả 403.
- 2b. Đơn khác cửa hàng hoặc không tồn tại: Backend trả 404.
- 6a. Con số không có dòng gốc: màn hình hiển thị "Cần xác nhận: thiếu dòng gốc" — coi là lỗi dữ liệu của luật (Cần xác nhận: mã lỗi cụ thể, nhóm Backend).
- 7a. Đơn có nhiều nguyên nhân khả dĩ hoặc ca mơ hồ D-18 (ví dụ minh họa, không lấy từ dữ liệu của Ban tổ chức: khoản báo có chưa gắn đơn TRANSFER_UNMATCHED khớp số tiền với hai đơn trong cửa sổ P-17): luật liệt kê ứng viên và tín hiệu (số tiền, thời điểm, tên người chuyển); AI đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy do luật tính; AI không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên đi qua ma trận hai cấp (nhánh ngoại lệ E-M3-20).
- 7b. Thiếu bằng chứng: AI nêu rõ thiếu bằng chứng (E-M3-21).
- 7c. AI không phản hồi: màn hình vẫn hiện số liệu của luật; khung AI hiển thị thông báo không có giải thích (E-M3-02).

### Ngoại lệ

| Mã | Ngoại lệ | Xử lý |
|---|---|---|
| E-M3-01 | Đầu ra AI có số tiền khác giá trị luật | Chặn phần lệch; màn hình hiện giá trị của luật |
| E-M3-02 | Dịch vụ AI không phản hồi | API AI trả 503; số liệu luật vẫn hiển thị |
| E-M3-20 | Nhiều nguyên nhân khả dĩ; ca mơ hồ TRANSFER_UNMATCHED có hai ứng viên (ví dụ minh họa D-18) | Hiển thị danh sách giả thuyết xếp hạng kèm bằng chứng và độ tin cậy do luật tính, không khẳng định một nguyên nhân; không đổi mã nguyên nhân, không tự ghép |
| E-M3-21 | Thiếu bằng chứng | Ghi rõ thiếu bằng chứng; không bịa số |

### Hậu điều kiện

- Không thay đổi dữ liệu hồ sơ. Mỗi lần gọi AI ghi nhật ký đọc; kết quả AI lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật để không gọi lại khi dữ liệu không đổi.

## 3. UC-07 — Chuẩn bị đề xuất (P0)

| Mục | Nội dung |
|---|---|
| Actor chính | Hệ thống, AI (L1); người có Q2 |
| Tầng | P0 |
| Màn hình | SC-3 |
| BR | BR-15, BR-17, BR-18, BR-20 |
| Tiền điều kiện | Hồ sơ đang ở "Phát hiện"; kết quả luật của đơn đã có; người có Q2 thuộc cửa hàng hoặc AI chạy bằng tài khoản dịch vụ không quyền ghi |

### Luồng chính

1. Hệ thống gọi AI L1 để soạn nháp theo đơn từ kết quả luật đã tính (không phải từ văn bản tự do).
2. AI soạn nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng; nháp không chứa tên, số điện thoại người mua.
3. Backend lưu nháp ở trạng thái nháp; hiển thị trên SC-3 cho người có Q2.
4. Người có Q2 xem nháp và bằng chứng; nếu cần thì sửa nội dung nháp trên SC-3.
5. Người có Q2 lưu nháp; Backend gọi luật kiểm lại mọi số tiền, ngày, mã so với giá trị luật.
6. Luật khớp: nháp hợp lệ. Backend tra ma trận C3 tại phiên bản hiện hành để ra số cấp và vai trò từng cấp.
7. Backend ghi nhật ký và chuyển hồ sơ từ "Phát hiện" sang "Chờ duyệt", hiển thị "Chờ duyệt cấp 1" (hoặc cấp tương ứng).
8. Hồ sơ xuất hiện trong hàng chờ duyệt tại SC-4 (M4) với số cấp yêu cầu và vai trò từng cấp.

### Luồng thay thế

- 4a. Người có Q2 tạo nháp thủ công không qua AI: thực hiện cùng bước 5–7.
- 5a. Luật phát hiện lệch số tiền, ngày hoặc mã: chặn lưu (422 `BUSINESS_RULE_VIOLATION`, `details.gia_tri_luat`), màn hình hiện giá trị của luật; hồ sơ giữ "Phát hiện" (E-M3-01, E-M3-03).
- 7a. Không có tài khoản nào có Q3 trong cửa hàng: hồ sơ vẫn vào "Chờ duyệt"; hiển thị "Chờ duyệt cấp 1"; không tự động bỏ qua cấp.
- 7b. Cấu hình C5 thay đổi sau khi hồ sơ mở: hồ sơ mở trước đó giữ vai trò đã gán; hồ sơ mở sau gán theo vai trò mới (Cần xác nhận: xem R-M3-03).
- 1a. AI không phản hồi: người có Q2 tạo nháp thủ công; hệ thống không tự chuyển "Chờ duyệt" khi chưa có nháp (E-M3-02).

### Ngoại lệ

| Mã | Ngoại lệ | Xử lý |
|---|---|---|
| E-M3-01 | AI soạn số tiền khác giá trị luật | Chặn nháp; hiện giá trị luật |
| E-M3-02 | AI không phản hồi | Không có nháp tự động; tạo nháp thủ công; số liệu luật vẫn hiện |
| E-M3-03 | Người có Q2 sửa số tiền khác giá trị luật | Từ chối lưu 422 `BUSINESS_RULE_VIOLATION`; hồ sơ không chuyển "Chờ duyệt" |
| E-M3-15 | Tài khoản dịch vụ AI gọi API ghi | Từ chối 403 `HARD_RULE_VIOLATION` (`details.rule = 1`) |
| E-M3-16 | Gọi API ghi với `merchant_id` ngoài phiên | Từ chối 403 `CROSS_TENANT_DENIED` |

### Hậu điều kiện

- Hồ sơ ở "Chờ duyệt" kèm cấp đang chờ, số cấp và vai trò từng cấp ghi nhận theo phiên bản ma trận tại thời điểm chuyển; nháp được lưu kèm bằng chứng; nhật ký ghi thêm bản ghi cho lần lưu và lần chuyển trạng thái.
- Nháp chưa được gửi đi đâu; việc gửi thuộc UC-08 tại SC-4 (M4).

## 4. UC-09 — Theo dõi đến khi đóng (P0; phần P1 ghi gọn)

| Mục | Nội dung |
|---|---|
| Actor chính | Người có Q1; người có Q2; người có Q4 |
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

CHARGEBACK (D-20): ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp, là bên ngoài hệ thống, giả lập như bên thứ ba; DOSANA chuẩn bị hồ sơ bằng chứng và đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận; không thêm vai trò mới.

### Luồng chính

1. Người có Q1 mở SC-3 của hồ sơ ở "Đang theo dõi".
2. Hệ thống hiển thị hướng xử lý, số theo dõi theo hướng (Thu về: "Còn thiếu" = số cần thu − số đã về theo sao kê; Hoàn trả: "Còn phải hoàn" = số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn; Chỉnh sổ: "Còn chênh sổ" = chênh lệch giữa sổ và số theo luật) và "Hãng đã phản hồi" (nếu có).
3. Hãng vận chuyển hoặc bên giữ tiền phản hồi; người có Q2 ghi nhận ngày và nội dung phản hồi.
4. Backend lưu trường "Hãng đã phản hồi"; trạng thái giữ "Đang theo dõi"; "còn thiếu" không đổi; ghi nhật ký.
5. Dữ liệu mới về (sao kê, chứng từ hoàn hoặc đối chiếu sổ); hệ thống tính lại số theo dõi.
6. Trường hợp số theo dõi = 0: hệ thống tự gắn chứng từ C4 tương ứng (Thu về: dòng sao kê khớp; Hoàn trả: chứng từ hoàn tiền; Chỉnh sổ: bút toán đã ghi khớp) và chuyển "Chờ xác nhận đóng".
7. Trường hợp số theo dõi > 0 (tiền về một phần, hoàn một phần, chênh sổ còn lại): giữ "Đang theo dõi"; hồ sơ vẫn trong danh sách việc.
8. Trường hợp bên giữ tiền từ chối phần còn lại: người có Q3 lập quyết định xử lý phần còn lại (ví dụ xóa nợ, hoàn tiền, chỉnh sổ) và quyết định đi qua ma trận tại dòng thay đổi sổ sách (bộ mẫu 2 cấp, M4).
9. Quyết định đủ số cấp: chuyển "Chờ xác nhận đóng"; chưa đủ cấp: giữ trạng thái hiện tại.
10. Người có Q4 mở hồ sơ "Chờ xác nhận đóng", kiểm chứng từ theo C4 và xác nhận đóng.
11. Backend kiểm quyền Q4, trạng thái "Chờ xác nhận đóng" và đủ chứng từ C4.
12. Đủ điều kiện: chuyển "Đã đóng"; ghi nhật ký; số theo dõi rời danh sách việc.

### Luồng thay thế

- 3a. Không có phản hồi của hãng: bỏ qua bước 3–4; hồ sơ vẫn theo dõi theo "còn thiếu".
- 6a. Hồ sơ đã có quyết định xử lý phần còn lại đã duyệt trước khi số theo dõi = 0: chuyển "Chờ xác nhận đóng" theo điều kiện quyết định đã duyệt.
- 8a. Người có Q2 lập quyết định xóa nợ cho 118.460đ còn lại của ORD-00047: quyết định cần 2 cấp; chỉ sau khi đủ 2 cấp hồ sơ sang "Chờ xác nhận đóng".
- 10a. Hồ sơ tranh chấp thẻ (CHARGEBACK, D-20): ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp, là bên ngoài hệ thống, giả lập như bên thứ ba; DOSANA chuẩn bị hồ sơ bằng chứng, đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận; danh sách việc hiển thị đếm ngược, xếp theo hạn; khi mở SC-3 hiển thị hạn phản hồi; không thêm vai trò mới.
- 10b. Người dùng không có Q4: từ chối 403 `PERMISSION_DENIED`, ghi nhật ký lần bị chặn.
- 11a. Thiếu chứng từ C4: từ chối 422 `BUSINESS_RULE_VIOLATION`, nêu chứng từ còn thiếu ở `details.chung_tu_con_thieu`; hồ sơ giữ "Chờ xác nhận đóng" (E-M3-08).
- 11b. Tài khoản đã sửa nháp hoặc đã duyệt: xác nhận đóng theo C4 không phụ thuộc luật cứng 2–3 của ma trận; Cần xác nhận: có cấm người đã sửa nháp xác nhận đóng không (nhóm sản phẩm).
- 10c. Hồ sơ ORD-00373 (Hoàn trả, DUPLICATE_CAPTURE): số phải hoàn cho khách 931.000đ (D-12; phí cổng 8.193đ không được hoàn); chưa có chứng từ hoàn thì "Còn phải hoàn" 931.000đ, giữ "Đang theo dõi"; có chứng từ hoàn tiền và quyết định hoàn tiền đã duyệt đủ 2 cấp thì chuyển "Chờ xác nhận đóng"; đóng khi có chứng từ hoàn tiền, quyết định đã duyệt và người có Q4 xác nhận.
- P1: nạp sao kê mới tại SC-8 (M1) → hệ thống tự tính lại "còn thiếu" cho hồ sơ "Đang theo dõi"; không cần thao tác người.

### Ngoại lệ

| Mã | Ngoại lệ | Xử lý |
|---|---|---|
| E-M3-04 | Ghi nhận "Hãng đã phản hồi" | Lưu trường, không đổi trạng thái |
| E-M3-05 | Tiền về một phần 300.000đ | Còn thiếu 118.460đ, "Đang theo dõi" |
| E-M3-06 | Tiền về đủ | Còn thiếu 0đ, "Chờ xác nhận đóng", chứng từ dòng sao kê khớp |
| E-M3-07 | Quyết định xóa nợ chưa đủ 2 cấp | Chưa chuyển "Chờ xác nhận đóng" |
| E-M3-08 | Thiếu chứng từ C4 khi xác nhận đóng | 422 `BUSINESS_RULE_VIOLATION` kèm danh sách chứng từ còn thiếu |
| E-M3-09 | Không có Q4 | 403 `PERMISSION_DENIED` |
| E-M3-10 | Còn thiếu = 0 và không ai xác nhận | Giữ "Chờ xác nhận đóng"; không tự đóng |
| E-M3-18 | Sai trạng thái khi đóng (ví dụ "Đang theo dõi") | 409 |
| E-M3-24 | Nạp sao kê mới (P1) | Tính lại số theo dõi tự động |
| E-M3-26 | Hồ sơ hoàn trả ORD-00373 chưa có chứng từ hoàn | Còn phải hoàn 931.000đ; giữ "Đang theo dõi"; đóng khi có chứng từ hoàn và quyết định đã duyệt |

### Hậu điều kiện

- Hồ sơ ở "Đã đóng" chỉ khi có xác nhận của người có Q4 và đủ chứng từ C4 theo hướng dòng tiền; mọi thay đổi ghi nhật ký kiểm toán chỉ ghi thêm.
- Không tồn tại đường tự đóng ở mọi trường hợp. Số theo dõi theo hướng không rời danh sách việc trước khi hồ sơ "Đã đóng".

## 5. User story

### US-04 (UC-04, UC-05, P0) — chép từ nguồn

Vai trò: người có Q1. Nhu cầu: danh sách việc xếp theo ưu tiên, nguyên nhân dựa trên bằng chứng. Mục đích: xử lý tiền của khách trước.

- Cho trước MCH-011 có ORD-00373 (hai giao dịch thành công, mỗi giao dịch 931.000đ); Khi chạy đối soát; Thì đơn được gán DUPLICATE_CAPTURE và đứng đầu danh sách.
- Cho trước hai dòng chỉ khác câu chữ mô tả hoặc thứ tự dòng; Khi chạy đối soát; Thì kết quả phân loại giống nhau. (ca biên)
- Cho trước sao kê có lãi, phí tài khoản và khoản chưa rõ nguồn; Khi chạy đối soát; Thì khoản phi doanh thu không vào tổng thực thu; khoản chưa rõ nguồn hiện nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại". (ca biên)
- (bổ sung) Cho trước hồ sơ đã "Đã đóng"; Khi mở danh sách việc; Thì hồ sơ không còn trong danh sách việc; hồ sơ chưa "Đã đóng" vẫn còn dù còn thiếu = 0. (ca biên)

### US-06 (UC-05, UC-07, P0) — chép từ nguồn

Vai trò: người có Q2. Nhu cầu: giải thích dễ hiểu và nháp kèm bằng chứng cho một đơn. Mục đích: lập hồ sơ nhanh và đúng.

- Cho trước ORD-00047 đã có kết quả của luật; Khi bấm giải thích và soạn nháp; Thì AI (L1) nêu đúng bên giữ tiền, số tiền, ngày, nguyên nhân; nháp gửi J&T có mã vận đơn, ngày giao, số tiền đã thu, đề nghị bảng kê; không có tên, số điện thoại người mua; trạng thái là nháp.
- Cho trước đầu ra của AI có số tiền khác giá trị luật; Khi luật kiểm lại; Thì nháp bị chặn và màn hình hiện giá trị của luật. (ca lỗi)
- Cho trước dịch vụ AI không phản hồi; Khi yêu cầu giải thích; Thì màn hình vẫn hiện số liệu của luật. (ca lỗi)
- Cho trước người có Q2 sửa số tiền trong nháp khác giá trị luật; Khi lưu nháp; Thì luật kiểm lại và chặn, hồ sơ không chuyển "Chờ duyệt". (ca lỗi)
- (bổ sung) Cho trước tài khoản chỉ có Q1; Khi gọi API lưu nháp; Thì Backend trả 403 và ghi nhật ký lần bị chặn. (ca lỗi)
- (bổ sung) Cho trước đơn có nhiều nguyên nhân khả dĩ; Khi AI soạn giải thích; Thì đầu ra là danh sách giả thuyết xếp hạng kèm bằng chứng và độ tin cậy, không khẳng định một nguyên nhân. (ca biên)
- (bổ sung, ví dụ minh họa D-18, không lấy từ dữ liệu của Ban tổ chức) Cho trước khoản báo có chưa gắn đơn (TRANSFER_UNMATCHED) khớp số tiền với hai đơn trong cửa sổ P-17; Khi AI L1 giải thích và soạn nháp; Thì luật liệt kê hai ứng viên và tín hiệu (số tiền, thời điểm, tên người chuyển); AI xếp hạng giả thuyết kèm bằng chứng và độ tin cậy do luật tính, không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp. (ca biên)

### US-09 (UC-09, P0, P1) — chép từ nguồn

Vai trò: người có Q2 và người có Q4. Nhu cầu: theo dõi hồ sơ đến khi tiền về đủ hoặc phần còn thiếu được xử lý, rồi đóng có chứng từ. Mục đích: khoản thiếu không rời danh sách việc. Số 300.000đ là dữ liệu kịch bản kiểm thử, không có trong bộ dữ liệu của Ban tổ chức.

- Cho trước hồ sơ ORD-00047 (hướng Thu về) "Đã gửi", chưa có tiền về; Khi mở hồ sơ; Thì trạng thái "Đang theo dõi", còn thiếu 418.460đ.
- Cho trước J&T phản hồi; Khi người có Q2 ghi nhận "Hãng đã phản hồi" (ngày, nội dung); Thì trường được lưu, trạng thái giữ "Đang theo dõi", còn thiếu giữ 418.460đ. (ca biên)
- Cho trước sao kê ghi nhận 300.000đ cho ORD-00047; Khi hệ thống tính lại; Thì còn thiếu 118.460đ, trạng thái giữ "Đang theo dõi", hồ sơ vẫn trong danh sách việc. (ca biên: hãng đã phản hồi, tiền về một phần)
- Cho trước sao kê ghi nhận đủ phần còn lại; Khi hệ thống tính lại; Thì còn thiếu 0đ, trạng thái "Chờ xác nhận đóng", dòng sao kê khớp được gắn làm chứng từ (C4).
- Cho trước J&T từ chối trả 118.460đ còn lại; Khi người có Q2 lập quyết định xóa nợ; Thì quyết định đi qua ma trận ở dòng thay đổi sổ sách (2 cấp); chỉ sau khi đủ 2 cấp hồ sơ mới sang "Chờ xác nhận đóng". (ca biên)
- Cho trước hồ sơ ORD-00373 (hướng Hoàn trả, DUPLICATE_CAPTURE), chưa có chứng từ hoàn; Khi mở hồ sơ; Thì số theo dõi "Còn phải hoàn" = 931.000đ (số phải hoàn cho khách; phí cổng 8.193đ không được hoàn) và trạng thái "Đang theo dõi". (ca biên)
- Cho trước hồ sơ ORD-00373 "Đang theo dõi" đã có chứng từ hoàn tiền và quyết định hoàn tiền đã duyệt đủ 2 cấp; Khi hệ thống tính lại và người có Q4 xác nhận đóng; Thì hồ sơ chuyển "Chờ xác nhận đóng" rồi "Đã đóng" với chứng từ hoàn tiền + quyết định đã duyệt. (ca biên)
- Cho trước hồ sơ xóa nợ thiếu "phản hồi của bên giữ tiền"; Khi người có Q4 xác nhận đóng; Thì Backend từ chối với lỗi 422 và nêu chứng từ còn thiếu theo C4. (ca lỗi)
- Cho trước hồ sơ "Chờ xác nhận đóng"; Khi tài khoản không có Q4 bấm đóng; Thì Backend trả lỗi 403. (ca lỗi)
- Cho trước còn thiếu = 0 và không có tài khoản nào xác nhận; Khi qua bất kỳ khoảng thời gian nào; Thì hồ sơ giữ "Chờ xác nhận đóng"; không có đường tự đóng. (ca biên)
- Cho trước hồ sơ tranh chấp thẻ (CHARGEBACK, D-20) đã nhập hạn phản hồi; Khi mở danh sách việc; Thì thấy đếm ngược và hồ sơ xếp theo hạn; hồ sơ chờ cửa hàng duyệt và gửi theo ma trận, ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp; không thêm vai trò mới.
- P1: Cho trước hồ sơ "Đang theo dõi"; Khi nạp sao kê mới tại SC-8; Thì "còn thiếu" được tính lại tự động.
- (bổ sung) Cho trước hồ sơ "Phát hiện" chưa có nháp; Khi hệ thống tra ma trận; Thì hồ sơ chưa chuyển "Chờ duyệt". (ca biên)
