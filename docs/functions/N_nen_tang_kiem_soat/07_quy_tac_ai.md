# N. Nền tảng và kiểm soát – 07. Bộ quy tắc AI chung (F-07)

> Đối chiếu mã nguồn ngày 19/12/2026: tài liệu Prompt Engineering nộp bài là `docs/specs/PROMPT_DOC.md` (nhánh `develop`), khớp mã nguồn `ai/app/` (khung JSON `what_happened`, `why`, `next_step`; `draft_type`: `claim`, `refund`, `journal`). File này là đặc tả nghiệp vụ; chênh lệch và việc cần sửa tại `docs/review/doi_chieu_nhanh_2026-12-19.md` (DC-08, DC-09, DC-12).

Tài liệu quy định bộ quy tắc AI chung của module N, áp dụng cho ba luồng cố định L1, L2, L3 của mọi module dùng AI. Nội dung gồm che dữ liệu, quyền của tài khoản dịch vụ AI, kiểm lại đầu ra bằng luật, xử lý lỗi, bộ nhớ đệm và ghi log đã che.

## 1. Ba luồng cố định

| Mã | Luồng | Dùng ở | Đầu vào | Đầu ra | Module sở hữu prompt |
|---|---|---|---|---|---|
| L1 | Giải thích và soạn nháp theo đơn | SC-3 | Kết quả luật của một đơn, dữ liệu đã che | Giải thích; nháp khiếu nại, hoàn tiền, chỉnh sổ | M3 |
| L2 | Tóm tắt báo cáo theo kỳ, sức khỏe dòng tiền, bản tóm tắt gửi VPBank | SC-9, SC-10, SC-6 | Chỉ số đã tính | Tóm tắt 3 ý, không chứa số ngoài chỉ số | M5 |
| L3 | Tư vấn phương án VPBank bằng RAG | SC-5 | Kết quả chấm kênh; tài liệu VPBank còn hiệu lực | Giải thích có trích nguồn; phí lấy từ Backend | M6 |

Quy tắc cố định:

1. AI chỉ chạy qua L1, L2, L3; không có chatbot tự do; yêu cầu ngoài ba luồng trả 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "AI_FLOW_NOT_ALLOWED"`.
2. Không đưa cả bảng giao dịch vào AI; mỗi lời gọi L1 chỉ nhận kết quả luật của một đơn.
3. AI chỉ đề xuất; quyết định số do luật; hành động thực thi do người có quyền quyết định theo ma trận C3.
4. AI không chấm điểm tín dụng, không đề xuất số tiền vay; chỉ số sức khỏe dòng tiền không thay thế thẩm định của ngân hàng.
5. Mô hình và tham số ghi theo cấu hình Backend; Cần xác nhận: tên mô hình, phiên bản mô hình, tham số sinh (bên xác nhận: nhóm phát triển).

### 1.1. Nhãn hiển thị của ba luồng

Mỗi khung AI hiển thị đúng một nhãn theo luồng; nhãn giữ nguyên văn trên mọi màn hình và mọi tài liệu.

| Mã | Luồng | Nhãn |
|---|---|---|
| L1 | Giải thích và soạn nháp theo đơn | "Do AI soạn, cần người duyệt" |
| L2 | Tóm tắt | "Do AI tóm tắt từ số liệu của luật" |
| L3 | Tư vấn phương án VPBank bằng RAG | "Do AI giải thích, có trích nguồn" |

Mọi khung AI ở trạng thái lỗi hoặc quá thời gian có dòng "AI không phản hồi: số liệu của luật vẫn hiển thị".

## 2. Tài khoản dịch vụ AI

| Hạng mục | Quy định |
|---|---|
| Loại tài khoản | `actor_type = ai_service`; không phải tài khoản người dùng |
| Được phép | Gọi API đọc có cờ `masked_only = true`; chỉ nhận dữ liệu đã che; đọc kết quả luật, chỉ số đã tính, tài liệu VPBank còn hiệu lực |
| Không được phép | Gọi mọi API ghi: duyệt, từ chối, gửi, hoàn tiền, chỉnh sổ, xóa nợ, khiếu nại, đóng hồ sơ, đổi cấu hình, đổi đồng ý, đổi vai trò |
| Xử lý khi gọi API ghi | Backend trả 403 `ROLE_FORBIDDEN` (luật cứng 1); ghi nhật ký kèm `actor_id`, API bị gọi, thời điểm |
| Xử lý khi gọi API đọc dữ liệu chưa che | Backend trả 403 `ROLE_FORBIDDEN`, `details.reason = "UNMASKED_READ_FORBIDDEN"`; ghi nhật ký; không trả dữ liệu |
| Danh tính trong nhật ký | `actor_type = ai_service`; không lấy danh tính người dùng thay thế |
| Đầu ra | Chỉ là giải thích hoặc nháp; không tự động trở thành hồ sơ đã duyệt, không có đường ghi vào dữ liệu cửa hàng |

## 3. Che dữ liệu trước khi gửi AI

### 3.1. Trường che và quy tắc che

| Trường | Điều kiện nhận diện | Kết quả sau che | Ghi chú |
|---|---|---|---|
| Tên người mua | Trường `buyer_name` và mẫu họ tên; nhận diện cả chữ hoa không dấu | `[TÊN_NGƯỜI_MUA]` | Không giữ ký tự đầu, không giữ độ dài thật |
| Tên người mua viết không dấu | Bỏ dấu chuỗi trước khi so mẫu họ tên | `[TÊN_NGƯỜI_MUA]` | Áp dụng cho mọi biến thể chữ hoa, chữ thường |
| Số điện thoại | Chuỗi số dạng số điện thoại Việt Nam, có hoặc không có mã quốc gia | `[SĐT]` | Che cả khi nằm trong ô mô tả tự do trước khi loại bỏ |
| Email | Chuỗi dạng địa chỉ email | `[EMAIL]` | |
| Tên tài khoản cá nhân | Trường tài khoản cá nhân của người mua | `[TÊN_TK]` | |
| Số tài khoản cá nhân | Trường số tài khoản cá nhân | Giữ 4 số cuối, phần trước thay bằng `****` | Ví dụ dạng `****1234`, không dùng số thật trong tài liệu |
| Địa chỉ | Trường địa chỉ người mua | `[TỈNH_THÀNH]` | Chỉ giữ tỉnh thành |
| Văn bản tự do: mô tả, ghi chú, lý do | Trường văn bản không thuộc danh sách cho phép | Loại bỏ hoàn toàn | Không gửi AI dưới mọi dạng, kể cả đã che |
| Trường được phép giữ | Mã đơn, mã cửa hàng, mã hồ sơ, mã nguyên nhân, số tiền, ngày, chỉ số đã tính | Giữ nguyên | Chỉ gồm dữ liệu có cấu trúc |

### 3.2. Quy trình che

1. Trích dữ liệu theo danh sách trường cho phép; loại bỏ văn bản tự do ngay tại bước trích.
2. Che các trường cá nhân theo bảng 3.1; không dùng lại giá trị gốc ở bất kỳ trường nào khác.
3. Quét lại toàn bộ payload bằng bộ nhận diện; kết quả phải bằng 0 trường dữ liệu cá nhân.
4. Nếu còn trường chưa che: chặn yêu cầu, trả 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MASKING_FAILED"`, ghi nhật ký, không gọi AI, không lưu payload.
5. Tính băm của payload đã che để dùng cho bộ nhớ đệm và log.

Áp dụng cho: prompt gửi AI, log, màn hình, video và hồ sơ gửi bên thứ ba; đầu ra AI cũng bị che trước khi hiển thị cho RM.

### 3.3. Ví dụ payload đã che cho ORD-00373

```json
{
  "flow": "L1",
  "merchant_id": "MCH-011",
  "period": "2026-12",
  "order_code": "ORD-00373",
  "reason_code": "DUPLICATE_CAPTURE",
  "currency": "VND",
  "transactions": [
    {"amount_vnd": 931000},
    {"amount_vnd": 931000}
  ],
  "buyer_name": "[TÊN_NGƯỜI_MUA]",
  "buyer_phone": "[SĐT]",
  "evidence_codes": ["<mã dòng gốc từ M2>"],
  "rule_version": "Cần xác nhận: phiên bản luật đối soát"
}
```

## 4. Kiểm lại đầu ra bằng luật

### 4.1. Nguyên tắc

1. Luật trích mọi số tiền, ngày và mã trong đầu ra AI; AI không được sửa số.
2. Mỗi giá trị trích được phải thuộc tập giá trị luật của cùng đối tượng: cùng đơn, cùng hồ sơ, cùng cửa hàng, cùng kỳ.
3. Có giá trị ngoài tập luật, hoặc giá trị khác giá trị luật: chặn nháp, trả `rule_check = mismatch`, hiển thị giá trị luật; ghi nhật ký `rule_check = mismatch`.
4. Không chặn câu chữ giải thích không chứa số liệu mới; mọi số liệu phải lấy từ luật.
5. Mỗi giải thích kèm bằng chứng và độ tin cậy do luật tính (Cao, Vừa, Thấp); thiếu bằng chứng thì ghi rõ thiếu, không suy đoán.
6. AI không được tạo mã đơn, mã hồ sơ, mã nguyên nhân mới.

### 4.2. Cách kiểm

| Loại giá trị | Cách trích từ đầu ra AI | Tập giá trị luật | Ví dụ demo | Khi lệch |
|---|---|---|---|---|
| Số tiền | Mọi số có đơn vị VND, ký hiệu đ hoặc định dạng phân cách nghìn | Số tiền ròng, số cần thu, số đã về, còn thiếu, phí, số tiền giao dịch của đơn/hồ sơ | ORD-00047: cần thu 418.460đ, sao kê 300.000đ, còn thiếu 118.460đ; ORD-00373: hai giao dịch 931.000đ; ORD-01646: 2.532.000đ, phí 48.980đ, cần đòi 2.483.020đ | Chặn nháp, hiện số của luật |
| Ngày | Mọi ngày dạng dd/mm/yyyy, yyyy-mm-dd, dd-mm-yyyy | Ngày giao dịch, ngày tiền về dự kiến, ngày đánh giá, ngày hồ sơ, ngày hiệu lực tài liệu | 02/12/2026 mốc T2; 04/12/2026 mốc T3; ORD-02186 IN_TRANSIT tại 02/12/2026 | Chặn nháp, hiện ngày của luật |
| Mã | Mọi mã dạng ORD-, MCH-, mã hồ sơ, mã nguyên nhân, mã tham chiếu | Danh sách mã của đơn/hồ sơ và danh mục mã nguyên nhân C5 | ORD-00047, ORD-00373, ORD-02186, ORD-01646; MCH-018, MCH-011, MCH-030; DUPLICATE_CAPTURE, IN_TRANSIT | Chặn nháp, hiện mã của luật |

### 4.3. Ca đổi số để kiểm

| Ca | Đầu ra AI | Kết quả |
|---|---|---|
| Đúng | "ORD-00047 còn thiếu 118.460đ, trạng thái Đang theo dõi." | `rule_check = passed` |
| Sai số tiền | "ORD-00047 còn thiếu 100.000đ." | `rule_check = mismatch`, chặn nháp, hiện 118.460đ |
| Đúng số khác ngữ cảnh | "ORD-00047 cần thu 418.460đ; sao kê ghi 300.000đ." | `passed` nếu cả hai giá trị thuộc tập luật của đơn |
| Sai mã | "ORD-00048 cần thu 418.460đ." | `rule_check = mismatch`, hiện ORD-00047 |
| Sai ngày | "ORD-02186 IN_TRANSIT ngày 04/12/2026." khi luật ghi 02/12/2026 | `rule_check = mismatch`, hiện 02/12/2026 |

## 5. AI lỗi hoặc quá thời gian

| Tình huống | Cách xử lý | Đầu ra màn hình | API |
|---|---|---|---|
| Quá thời gian chờ | Dừng chờ; không chặn số liệu luật | Số liệu luật, dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" | 503 `AI_UNAVAILABLE` cho API AI; API nghiệp vụ trả 200 kèm số liệu luật |
| AI trả lỗi 5xx hoặc lỗi mạng | Ghi nhật ký; không chờ thêm | Số liệu luật, dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" | 503 `AI_UNAVAILABLE` |
| AI trả JSON sai cấu trúc hoặc rỗng | Không dùng đầu ra; ghi nhật ký | Số liệu luật, dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" | 503 `AI_UNAVAILABLE`, `details.reason = "AI_INVALID_OUTPUT"` |
| AI trả số liệu lệch | Chặn nháp | Giá trị luật | 200 kèm `rule_check = mismatch` |
| AI gọi API ghi | Từ chối | Không áp dụng | 403 `ROLE_FORBIDDEN` (luật cứng 1) |
| Yêu cầu ngoài L1, L2, L3 | Từ chối trước khi gọi AI | Không áp dụng | 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "AI_FLOW_NOT_ALLOWED"` |

Quy tắc:

1. AI lỗi hoặc quá thời gian không làm mất số liệu của luật; màn hình vẫn hiện số liệu luật.
2. Không tự động gọi lại với dữ liệu khác; Cần xác nhận: số lần thử lại và thời gian chờ (bên xác nhận: nhóm phát triển; ghi theo cấu hình Backend, mã P-xx cần xác nhận).
3. Mọi lần AI lỗi hoặc quá thời gian ghi nhật ký đã che với `ai_status = unavailable` hoặc `timeout`.
4. Không hiển thị thông báo lỗi kỹ thuật thô cho người dùng cuối.

## 6. Bộ nhớ đệm

| Thành phần khóa | Ý nghĩa | Nguồn |
|---|---|---|
| `merchant_id` | Cửa hàng | Phiên |
| `period` | Kỳ báo cáo hoặc ngày đánh giá | M2, M5 |
| `data_version` | Phiên bản dữ liệu đã dùng để tính luật | M1, M2 |
| `rule_version` | Phiên bản luật đối soát | M2 |
| `flow` | L1, L2 hoặc L3 | Yêu cầu |
| `prompt_version` | Phiên bản prompt của M3, M5 hoặc M6 | Cấu hình Backend |
| `masked_input_hash` | Băm payload đã che | Bước che dữ liệu |

Quy tắc:

1. Khóa đệm là tổ hợp bảy thành phần trên; trùng khóa trả bản lưu, không gọi lại AI.
2. Chỉ lưu kết quả sau khi luật kiểm xong; kết quả bị chặn nháp lưu cờ `mismatch` để không gọi lại khi dữ liệu không đổi.
3. Đổi `data_version`, `rule_version` hoặc `prompt_version` làm khóa cũ không còn hiệu lực.
4. Thu hồi đồng ý mục đích chia sẻ với VPBank vô hiệu hóa ngay mọi kết quả đã lưu dành cho RM; kết quả cho cửa hàng giữ nguyên.
5. Bản đệm chỉ chứa đầu ra đã kiểm luật và dữ liệu đã che; không lưu prompt thô.
6. Cần xác nhận: thời hạn lưu tối đa ngoài điều kiện phiên bản (bên xác nhận: nhóm phát triển).

## 7. Ghi log đã che

| Trường log | Nội dung | Bắt buộc |
|---|---|---|
| `request_id` | Mã yêu cầu | Có |
| `occurred_at` | Thời điểm ISO 8601 giờ Việt Nam | Có |
| `flow` | L1, L2 hoặc L3 | Có |
| `actor_type` | `ai_service` hoặc người dùng | Có |
| `merchant_id`, `period` | Cửa hàng, kỳ | Có |
| `data_version`, `rule_version`, `prompt_version` | Phiên bản dữ liệu, luật, prompt | Có |
| `masked_input_hash` | Băm payload đã che | Có |
| `ai_status` | `ok`, `unavailable`, `timeout`, `invalid_output` | Có |
| `rule_check` | `passed` hoặc `mismatch` | Có |
| `mismatch_fields` | Danh sách trường lệch: tiền, ngày, mã | Khi có |
| `latency_ms` | Thời gian phản hồi | Có |
| `cached` | Có dùng bản đệm hay không | Có |
| `model_config_version` | Phiên bản cấu hình mô hình | Có |

Quy tắc:

1. Không ghi nguyên văn prompt, đầu ra thô, văn bản tự do, tên, số điện thoại, email, địa chỉ đầy đủ, số tài khoản đầy đủ.
2. Trước khi ghi, chạy lại bộ quét che; phát hiện trường cá nhân thì bỏ payload, ghi `BUSINESS_RULE_VIOLATION` với `details.reason = "MASKING_FAILED"` và không ghi nội dung.
3. Log AI và nhật ký kiểm toán là hai bản ghi tách biệt; nhật ký kiểm toán ghi sự kiện gọi AI và kết quả kiểm luật, log AI ghi chi tiết kỹ thuật đã che.
4. Chỉ nhóm phát triển và Tuân thủ có quyền đọc log AI theo quyền hệ thống; Cần xác nhận: thời hạn lưu log AI (bên xác nhận: nhóm phát triển, nhóm tuân thủ).
5. Quét prompt và log phải cho 0 trường dữ liệu cá nhân (KPI-05).

## 8. Ràng buộc riêng cho từng luồng

| Luồng | Đầu vào bắt buộc | Đầu vào cấm | Ràng buộc đầu ra | Kiểm bằng luật | Khi AI lỗi |
|---|---|---|---|---|---|
| L1 | Kết quả luật của một đơn; mã nguyên nhân; bằng chứng; dữ liệu đã che | Cả bảng giao dịch; văn bản tự do; tên, số điện thoại, email, địa chỉ đầy đủ, số tài khoản đầy đủ | Giải thích; nháp khiếu nại, hoàn tiền hoặc chỉnh sổ kèm bằng chứng; không vượt quá một đơn | Mọi số tiền, ngày, mã; độ tin cậy Cao, Vừa, Thấp | Hiện số liệu luật của đơn và dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| L2 | Chỉ số đã tính; kỳ; phiên bản dữ liệu | Giao dịch chi tiết; văn bản tự do; dữ liệu cá nhân | Tóm tắt đúng 3 ý; không chứa số ngoài chỉ số | Mọi số tiền, ngày, mã phải khớp chỉ số | Hiện chỉ số luật, không hiện tóm tắt; dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| L3 | Kết quả chấm kênh; tài liệu VPBank còn hiệu lực; phí từ Backend | Văn bản người dùng tự gõ (R-N-07); văn bản ngoài tài liệu hiệu lực; dữ liệu cá nhân; hứa hẹn ngoài tài liệu | Giải thích có trích nguồn và ngày hiệu lực; phí lấy từ Backend; phí chưa công bố ghi "Cần VPBank xác nhận" | Số tiền phí, ngày hiệu lực, mã tài liệu; nguồn trích dẫn tồn tại trong tập tài liệu | Hiện kết quả chấm kênh, không hiện tư vấn; dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" |

## 9. Mã lỗi và ca kiểm thử

| HTTP | Mã | Khi nào |
|---|---|---|
| 403 | `ROLE_FORBIDDEN` | Tài khoản dịch vụ AI gọi API ghi (luật cứng 1) |
| 403 | `ROLE_FORBIDDEN` | Người dùng không có quyền với dữ liệu hoặc hành động; tài khoản dịch vụ AI đọc dữ liệu chưa che; `details.required` ghi quyền cần |
| 422 | `BUSINESS_RULE_VIOLATION` | Yêu cầu ngoài L1, L2, L3 (`details.reason = "AI_FLOW_NOT_ALLOWED"`) |
| 422 | `BUSINESS_RULE_VIOLATION` | Payload còn trường dữ liệu cá nhân sau khi che (`details.reason = "MASKING_FAILED"`) |
| 200 | `rule_check = mismatch` | Đầu ra AI lệch số tiền, ngày hoặc mã; nháp bị chặn |
| 503 | `AI_UNAVAILABLE` | AI lỗi hoặc quá thời gian chờ |
| 503 | `AI_UNAVAILABLE` | AI trả sai cấu trúc hoặc rỗng (`details.reason = "AI_INVALID_OUTPUT"`) |

| Ca kiểm thử | Cho trước | Khi | Thì | KPI, BR |
|---|---|---|---|---|
| KT-01 | Đầu ra AI của ORD-00047 ghi 100.000đ thay vì 118.460đ | Chạy kiểm luật | Chặn nháp, hiện 118.460đ, ghi `rule_check = mismatch` | KPI-06, BR-18 |
| KT-02 | AI không phản hồi khi tóm tắt SC-9 | Mở báo cáo kỳ | Chỉ số luật vẫn hiện; dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" | KPI-06, BR-18 |
| KT-03 | Prompt và log của L1 cho ORD-00047 | Quét bộ nhận diện dữ liệu cá nhân | 0 trường tên, số điện thoại, email, địa chỉ đầy đủ, số tài khoản đầy đủ | KPI-05, BR-30 |
| KT-04 | Tài khoản dịch vụ AI | Gọi API duyệt hoặc gửi | Trả 403 `ROLE_FORBIDDEN` (luật cứng 1), ghi nhật ký | US-08, BR-20 |
| KT-05 | Kết quả L2 của MCH-018 kỳ 2026-12 đã lưu | Gọi lại cùng phiên bản dữ liệu và luật | Trả bản đệm, không gọi AI, `cached = true` | BR-18 |
| KT-06 | Cửa hàng thu hồi đồng ý | RM tải lại SC-0 | Cửa hàng rời danh sách; kết quả AI đã lưu cho RM bị vô hiệu hóa | BR-29 |
| KT-07 | Tên người mua viết hoa không dấu trong dữ liệu đơn | Đưa vào L1 | Tên bị thay bằng `[TÊN_NGƯỜI_MUA]` trước khi gọi AI | BR-30 |
| KT-08 | Đầu ra L3 nêu phí không có trong kết quả Backend | Chạy kiểm luật | Chặn tư vấn, hiện phí từ Backend hoặc "Cần VPBank xác nhận" | BR-18, BR-24 |

Cần đối chiếu với mã nguồn Backend trước khi nộp.
