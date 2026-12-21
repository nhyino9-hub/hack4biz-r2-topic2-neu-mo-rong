# M6. Kênh thu và VPBank – 06. API

Tài liệu đặc tả API của module M6 do BA biên soạn, đối chiếu mã nguồn Backend nhánh `develop` và hợp đồng API v0.2 (`backend/CONTRACT.md`) ngày 19/12/2026. Bản một trang: `docs/overview/05_api_mot_trang.md`. Bốn trạng thái của endpoint: **Đã có code** (có trên nhánh `develop`); **Hợp đồng v0.2** (đã ghi trong `backend/CONTRACT.md` hoặc `docs/specs/API_SPEC.md`, chưa code); **Đề xuất v0.3** (bổ sung theo quyết định 19/12/2026); **Lộ trình** (thiết kế nghiệp vụ, chưa có trong MVP). M6 không có API ghi nghiệp vụ trong MVP; endpoint gửi bản tóm tắt VPBank là mô phỏng và thuộc lộ trình.

## 1. Quy ước chung

| Quy ước | Nội dung |
|---|---|
| Tiền tố | `/api/*`; đường dẫn không có dấu `/` cuối. |
| Phạm vi cửa hàng | `merchant_id` trên đường dẫn phải khớp phạm vi cửa hàng của phiên; khác phạm vi trả `404 NOT_FOUND` (không tiết lộ tài nguyên). API ghi không nhận `merchant_id` từ client. |
| Danh tính demo | Header `X-Demo-Actor-Id` (actor trong roster) và `X-Demo-Role` (`SUBMITTER` \| `APPROVER_L1` \| `APPROVER_L2`); thiếu actor trả `401 ACTOR_REQUIRED`; sai role trả `403 ROLE_FORBIDDEN`. API đọc B1 hiện chưa bắt buộc hai header này; phân quyền theo phiên là yêu cầu nghiệp vụ cần bổ sung. |
| Ánh xạ vai trò | `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5). |
| API ghi | Theo hợp đồng v0.2: kèm `Idempotency-Key` và `expected_version` cho `submit`, `approve`, `reject`; M6 không có các endpoint này. |
| Tiền | Số nguyên VND; không dùng số thực. |
| Thời gian | ISO 8601, múi giờ `+07:00`; ngày dạng `YYYY-MM-DD`; kỳ dạng `YYYY-MM`. |
| Khung lỗi | API ghi trả `{"detail": {"code", "message"}}` theo hợp đồng v0.2 mục 14.7. API đọc hiện trả `{"detail": "..."}`; mã lỗi trong file dùng mã của hợp đồng để đối chiếu. |
| AI | Chỉ tư vấn (`advisory_only = true`); AI không có quyền ghi, duyệt hay gửi; không tự thực thi. |
| Che dữ liệu | Không trả hoặc gửi tên, số điện thoại, số tài khoản người mua; chỉ số liệu tổng hợp và định danh bản ghi; văn bản tự do đi qua `mask_text()` trước khi lưu, ghi nhật ký hoặc gửi AI. |

## 2. Danh sách endpoint

| Mã | Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Quy tắc nghiệp vụ (BR/R) | UC/US/SC |
|---|---|---|---|---|---|---|---|
| API-M6-01 | GET | `/api/merchants/{merchant_id}/channel-recommendations` | Q1; RM chỉ xem với cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank" | Khuyến nghị kênh thu theo cửa hàng, kỳ, ngày đánh giá; kết luận giữ, đổi nhà cung cấp, thêm, bỏ kênh | Lộ trình | BR-23, BR-31; R-M6-01, R-M6-02, R-M6-03, R-M6-04, R-M6-05, R-M6-06, R-M6-17, R-M6-20 | SC-5 |
| API-M6-02 | GET | `/api/channels/{channel_id}/criteria` | Q1; RM chỉ xem với cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank" | Chi tiết bảy tiêu chí, trọng số, bằng chứng và tiêu chí bị loại của một kênh | Lộ trình | BR-23; R-M6-02, R-M6-03, R-M6-04, R-M6-05, R-M6-17 | SC-5 |
| API-M6-03 | GET | `/api/merchants/{merchant_id}/vpbank-alternatives` | Q1; RM chỉ xem với cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank" | Phương án VPBank theo dòng tiền, điều kiện hiển thị, câu ghi bắt buộc | Lộ trình | BR-24, BR-25; R-M6-07, R-M6-08, R-M6-09, R-M6-10, R-M6-11, R-M6-12, R-M6-13, R-M6-17 | SC-5 |
| API-M6-04 | POST | `/api/orders/{order_id}/vpbank-suggestion` | Q1; RM chỉ xem với cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank" | Tư vấn AI luồng L3 bằng RAG có trích nguồn về phương án VPBank cho đơn | Hợp đồng v0.2 | BR-24, BR-25; R-M6-14, R-M6-15, R-M6-17 | SC-5 |
| API-M6-05 | GET | `/api/merchants/{merchant_id}/vpbank-summary/preview` | Q1 | Xem trước bản tóm tắt gửi VPBank (F-14); danh sách trường có và không có; điều kiện gửi | Lộ trình | BR-13, BR-12; R-M6-16 | SC-6 |
| API-M6-06 | POST | `/api/merchants/{merchant_id}/vpbank-summary/send` | Q5 (`APPROVER_L2`) | Gửi mô phỏng bản tóm tắt cho VPBank khi đồng ý đang bật; ghi nhật ký | Lộ trình | BR-13, BR-12; R-M6-16, R-M6-17, R-M6-18 | SC-6, UC-12 |

## 3. Chi tiết endpoint MVP

### 3.1 API-M6-04 `POST /api/orders/{order_id}/vpbank-suggestion` — Hợp đồng v0.2

Endpoint Backend theo `docs/specs/API_SPEC.md` (Nhóm C), chưa code trên `develop`. AI service nội bộ đã có `POST /v1/vpbank-suggestion` (Đã có code). Tên trường lấy đúng từ `VpbankSuggestionResponse` của `docs/specs/API_SPEC.md`.

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `order_id` | path | chuỗi | Có | Mã đơn thuộc phạm vi cửa hàng của phiên. |
| `force_refresh` | body | boolean | Không | `true` để bỏ qua bản lưu trong `ai_analyses` và gọi lại AI; mặc định `false`. Body mặc định `{}`. |
| `X-Demo-Actor-Id`, `X-Demo-Role` | header | chuỗi | Theo quy ước chung | Danh tính demo và vai trò; dùng để xác định phạm vi cửa hàng và quyền xem. |

Client không gửi `merchant_id`, số tiền, tên người duyệt, ngữ cảnh đơn hay dữ liệu cá nhân trong body.

**Trường phản hồi chính**

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `service` | chuỗi | Dịch vụ VPBank gần nhất: `MerchantQR`, `POS/SmartPOS`, `SoftPOS`, `EcomPay`. |
| `reason` | chuỗi | Lý do gợi ý dịch vụ theo dòng tiền và tình trạng đơn. |
| `scope_note` | chuỗi hoặc `null` | Phạm vi áp dụng và giới hạn; nêu rõ dịch vụ không thay thế trực tiếp luồng thu hộ COD. |
| `fee_text` | chuỗi | Phí theo biểu phí P-11 hiệu lực 01/08/2026, chưa VAT; phần chưa công bố ghi "Cần VPBank xác nhận". |
| `settlement_time_text` | chuỗi | Thời gian tiền về; chưa công bố ghi "Cần VPBank xác nhận". |
| `source_text` | chuỗi | Nguồn tài liệu và ngày hiệu lực của phí, thời gian tiền về. |
| `advisory_only` | boolean | Luôn là `true`; nội dung chỉ tư vấn. |
| `disclaimer` | chuỗi | Câu miễn trừ trách nhiệm. |
| `model` | chuỗi | Mô hình AI hoặc `deterministic-fallback`. |
| `fallback_used` | boolean | `true` khi đầu ra AI lệch số liệu luật và đã thay bằng mẫu theo luật. |

Ghi chú ánh xạ phía giao diện theo `docs/specs/API_SPEC.md` mục 1.2: `scope_note` → `scopeNote`, `fee_text` → `feeText`, `settlement_time_text` → `settlementTimeText`, `source_text` → `sourceText`.

**Quy tắc nghiệp vụ backend phải kiểm**

- Phân quyền: người có Q1 được xem; RM chỉ xem khi cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; thu hồi đồng ý thì cửa hàng rời phạm vi ngay. Đơn không tồn tại hoặc thuộc cửa hàng khác trả `404 NOT_FOUND`.
- Cổng đồng ý: đọc consent từ DB ở mỗi lần gọi, không cache; cần cả `ai_explanation = true` và `vpbank_sharing = true`; đọc lỗi coi như tắt (fail-closed). Kiểm tra trước khi gọi AI và sau khi AI trả về; consent bị thu hồi giữa lúc gọi thì hủy kết quả, không lưu `ai_analyses` và trả `403 CONSENT_REVOKED`.
- Backend là nơi duy nhất gọi AI service `POST /v1/vpbank-suggestion`, kèm header `X-Internal-API-Key`; giao diện không gọi thẳng AI. Payload gửi AI là `OrderAdvisoryRequest` đã che dữ liệu, chỉ gồm các trường định danh đơn và ngữ cảnh tài chính cho phép; không gửi PII.
- Kết quả lưu theo khóa `(order_id, analysis_type, draft_type, rule_version, as_of_date)`; dữ liệu và luật không đổi thì trả bản lưu, không gọi lại AI; `force_refresh = true` bỏ qua bản lưu (R-M6-20).
- Nội dung theo luật: ghép dịch vụ VPBank theo dòng tiền (EcomPay cho thẻ, ví, QR cổng web và đơn tự bán ngoài sàn; MerchantQR cho VietQR và chuyển khoản; POS/SmartPOS/SoftPOS cho thẻ tại quầy); dòng COD không có dịch vụ thay thế trực tiếp, gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web; dòng sàn theo D-21; phí chỉ lấy từ P-11 hiệu lực 01/08/2026, không dùng ưu đãi 0% đã hết hạn 26/11/2026 và không dùng phí dữ liệu giả lập làm phí VPBank; phí hoặc thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận"; RAG chỉ trích tài liệu VPBank còn hiệu lực kèm tên tài liệu và ngày hiệu lực, không có nguồn thì trả lời "chưa có thông tin"; xếp hạng trung thực, chỉ nêu "tiết kiệm phí" khi đủ biểu phí và điều kiện so sánh.
- Kiểm lại đầu ra AI: mọi số tiền, ngày, mã trong đầu ra phải khớp kết quả bộ luật; theo quyết định 19/12/2026, lệch số liệu thì thay bằng mẫu theo luật và đặt `fallback_used = true`, không trả nội dung sai. AI không phản hồi hoặc quá thời gian thì trả `503 AI_UNAVAILABLE`; giao diện vẫn hiển thị số liệu và kết luận của bộ luật.
- AI không có quyền ghi, duyệt hay gửi; `advisory_only = true` và `disclaimer` luôn có. Kiểm quyền và ghi nhật ký theo BR-22, BR-33; lưu kết quả thành công vào `ai_analyses` cùng audit trong một giao dịch.

**Mã lỗi**

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` / actor không có trong roster. |
| 403 | `ROLE_FORBIDDEN` | `X-Demo-Role` thiếu, không khớp roster hoặc tài khoản không có quyền Q1; RM ngoài phạm vi chỉ xem. |
| 403 | `CONSENT_REQUIRED` | `ai_explanation = false` hoặc `vpbank_sharing = false`; không đọc được consent được coi là tắt. |
| 403 | `CONSENT_REVOKED` | Consent bị thu hồi trước hoặc giữa lúc gọi AI; kết quả bị hủy, không lưu và không trả nội dung. |
| 404 | `NOT_FOUND` | `order_id` không tồn tại hoặc thuộc cửa hàng khác. |
| 422 | `VALIDATION_ERROR` | Body sai kiểu, ví dụ `force_refresh` không phải boolean. |
| 503 | `AI_UNAVAILABLE` | AI quá thời gian, lỗi mạng, trả 5xx hoặc response không hợp lệ. |

Ghi chú: `docs/specs/API_SPEC.md` quy định Backend timeout AI 65 giây và trả `504` khi vượt ngưỡng; hợp đồng v0.2 ánh xạ lỗi gọi AI sang `503 AI_UNAVAILABLE`, file dùng mã hợp đồng.

**Ví dụ trả về (ORD-00047, MCH-018, dòng tiền COD)**

```json
{
  "service": "MerchantQR",
  "reason": "Đơn ORD-00047 thu hộ COD qua ĐVVC JNT đang bị chậm nộp 418.460 ₫. Với phần doanh thu website, tại quầy và chuyển khoản của cửa hàng MCH-018, có thể cân nhắc VPBank MerchantQR để gắn mã đơn vào giao dịch và tiền về thẳng tài khoản.",
  "scope_note": "Áp dụng cho doanh thu web, tại quầy và chuyển khoản của cửa hàng (ngân hàng chỉ hỗ trợ gói bằng chứng, không thay thế trực tiếp luồng thu hộ COD của ĐVVC).",
  "fee_text": "VietQR Pay 0,3% · VietQR Global 0,6% (chưa VAT; áp dụng cho giao dịch VietQR, không áp dụng cho QR thẻ quốc tế)",
  "settlement_time_text": "Cần VPBank xác nhận [GIẢ ĐỊNH — biểu phí 01/08/2026 không nêu SLA]",
  "source_text": "Nguồn: Biểu phí dịch vụ chấp nhận thanh toán VPBank hiệu lực 01/08/2026.",
  "advisory_only": true,
  "disclaimer": "Nội dung AI chỉ mang tính đề xuất tham khảo — không tự đăng ký, không tự gửi thông tin sang VPBank khi chưa có đồng ý.",
  "model": "gemini-2.5-flash",
  "fallback_used": false
}
```

## 4. Endpoint lộ trình

| Đường dẫn mới | Mục đích | Quy tắc nghiệp vụ giữ từ thiết kế cũ | Lý do chưa có trong MVP |
|---|---|---|---|
| `GET /api/merchants/{merchant_id}/channel-recommendations` | Khuyến nghị kênh thu theo cửa hàng, kỳ, ngày đánh giá; kết luận giữ, đổi nhà cung cấp, thêm, bỏ kênh. | Bảy tiêu chí, trọng số P-13: phí so với hợp đồng 15, phí hiệu dụng tuyệt đối 15, tốc độ tiền về 20, tỷ lệ khớp 20, tiền đang rủi ro 15, tuổi nợ 5, mức phụ thuộc bên thứ ba 10. Chỉ so trên tiêu chí có bằng chứng ở cả hai phía; thiếu bằng chứng ghi "chưa đủ bằng chứng", không tự điền và loại khỏi tổng điểm. Điểm từng tiêu chí quy về thang 0–100; điểm tổng có trọng số. Giữ khi kênh hiện tại cao nhất hoặc chênh lệch dưới P-14 (10 điểm); đổi nhà cung cấp khi cùng loại dòng tiền hơn ít nhất P-14 điểm; thêm kênh khi tỷ lệ khớp thấp hoặc thiếu mã đơn và có kênh tự đối soát; bỏ kênh khi điểm thấp kéo dài, tiền đang rủi ro cao. Không đủ tiêu chí thì ghi "chưa đủ dữ liệu để chấm", không kết luận. Kỳ không có dữ liệu trả danh sách rỗng. Lưu theo cửa hàng, kỳ, `data_version`, `rules_version`; đổi P-13 thì tính lại. | Màn hình hiện chấm kênh phía giao diện; chưa có code Backend và hợp đồng v0.2. |
| `GET /api/channels/{channel_id}/criteria` | Chi tiết bảy tiêu chí, trọng số, bằng chứng và tiêu chí bị loại của một kênh. | Mỗi tiêu chí gồm mã, tên, trọng số P-13, cách đo, điểm 0–100, trạng thái bằng chứng và `evidence_ref`; tiêu chí bị loại nêu lý do "chưa đủ bằng chứng" hoặc "Cần VPBank xác nhận". Kênh phải thuộc cửa hàng của phiên, nếu không trả `404 NOT_FOUND`. | Chưa có code và hợp đồng v0.2. |
| `GET /api/merchants/{merchant_id}/vpbank-alternatives` | Phương án VPBank theo dòng tiền và điều kiện hiển thị. | Hiện khi khuyến nghị kênh nêu dịch vụ không phải VPBank hoặc cửa hàng giữ cấu hình không phải VPBank; không hiện cho hành động cấp đơn (khiếu nại, hoàn tiền, chỉnh sổ). Ghép dịch vụ: EcomPay cho thẻ, ví, QR cổng web và đơn tự bán ngoài sàn; MerchantQR cho VietQR và chuyển khoản; POS/SmartPOS/SoftPOS cho thẻ tại quầy. COD không có dịch vụ thay thế trực tiếp, gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web, khiếu nại chỉ hỗ trợ bằng chứng. Dòng sàn theo D-21: hiện EcomPay so với sàn, nêu điều kiện cửa hàng có đơn tự bán ngoài sàn và phí EcomPay thấp hơn tổng hoa hồng và phí sàn, ghi giới hạn EcomPay không thay vai trò kéo khách của sàn. Phí chỉ lấy từ P-11 hiệu lực 01/08/2026; không dùng ưu đãi 0% đã hết hạn 26/11/2026; không dùng phí dữ liệu giả lập làm phí VPBank; phí hoặc thời gian chưa công bố ghi "Cần VPBank xác nhận" và loại tiêu chí tương ứng; xếp hạng trung thực. | Chưa có code và hợp đồng v0.2; Backend cần giữ biểu phí P-11 và tham số P-13. |
| `GET /api/merchants/{merchant_id}/vpbank-summary/preview` | Xem trước bản tóm tắt gửi VPBank (F-14), danh sách trường có và không có, điều kiện gửi. | Người có Q1 xem trước. Nội dung có: mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng kèm lý do, tóm tắt AI L2. Không có: dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng, đề xuất số tiền vay. Kiểm đồng ý mục đích "chia sẻ với VPBank"; chỉ cho gửi khi đồng ý đang bật và người gọi có Q5. | Chưa có code và hợp đồng v0.2; phụ thuộc kết quả CS1–CS5 và tóm tắt AI L2 của M5. |
| `POST /api/merchants/{merchant_id}/vpbank-summary/send` | Gửi mô phỏng bản tóm tắt cho VPBank khi đồng ý đang bật; ghi nhật ký. | Người có Q5 (`APPROVER_L2`) thực hiện theo UC-12; chỉ gửi khi đồng ý mục đích "chia sẻ với VPBank" đang bật và đã xem trước; gửi mô phỏng đến "VPBank giả lập"; trả `sent`, `sent_at`, `sent_by`, `destination`, `audit_log_id`; thiếu Q5 trả `403 ROLE_FORBIDDEN`; đồng ý tắt trả `403 CONSENT_REQUIRED`; ghi nhật ký; thao tác ghi trong chế độ mô phỏng bị vô hiệu, trả `409 STATE_CONFLICT`. | Chưa có code và hợp đồng v0.2; F-14 thuộc P1. |

## 5. Luật nghiệp vụ theo quyết định 19/12/2026

| Luật áp dụng cho M6 | Chỗ hợp đồng v0.2 còn khác và yêu cầu cập nhật |
|---|---|
| AI chỉ tư vấn, tự chạy khi mở màn hình/cửa hàng hoặc chi tiết đơn; không tự ghi, duyệt hay gửi. | Hợp đồng v0.2 mới có `explain`/`draft` cho đơn, chưa có `vpbank-suggestion`; `docs/specs/API_SPEC.md` đã có endpoint này. Dev cần bổ sung vào hợp đồng và cho màn hình gọi tự động theo khóa dữ liệu (DEV-04). |
| Đầu ra AI lệch số liệu luật thì thay bằng mẫu theo luật và đặt `fallback_used = true`; AI không phản hồi thì màn hình vẫn hiện số liệu và kết luận của bộ luật. | `docs/specs/API_SPEC.md` xử lý lệch bằng `BLOCKED`/`422 BUSINESS_RULE_VIOLATION` và timeout bằng `504`; hợp đồng v0.2 chưa có `fallback_used`. Dev cập nhật theo DEV-04 và DEV-06. |
| Che dữ liệu trước khi gửi AI; AI không nhận và không trả PII; văn bản tự do qua `mask_text()`. | Hợp đồng v0.2 đã nêu nguyên tắc không PII cho `explain`/`draft`; dev áp dụng cho payload `vpbank-suggestion`, tài liệu RAG và nhật ký theo DEV-06. |
| Kiểm ngày đánh giá, kỳ và mốc mô phỏng: mặc định P-01 (02/12/2026), mốc mô phỏng T3 (04/12/2026) không ghi đè chế độ chuẩn; thao tác ghi khi đang mô phỏng trả `409 STATE_CONFLICT`. | Hợp đồng v0.2 chưa có tham số `assessment_date`/`period` cho các endpoint M6 và chưa có kiểm ngày thống nhất; dev bổ sung theo DEV-05. |
| Gửi bản tóm tắt VPBank cần Q5 và đồng ý mục đích "chia sẻ với VPBank"; `APPROVER_L2` là chủ cửa hàng (Q3, Q5) gửi; RM chỉ xem; AI L3 cần cả `ai_explanation` và `vpbank_sharing`. | Hợp đồng v0.2 chỉ nêu consent `ai_explanation` cho `explain`/`draft` và chưa có endpoint F-14; roster demo chỉ có ba role generic gắn Q2/Q3/Q5, chưa có role cho Q1 và RM chỉ xem. Dev bổ sung vào hợp đồng khi triển khai M6. |
| Không chấm điểm tín dụng, không đề xuất số tiền vay; không có API cho F-16, F-18 trong Vòng 2. | Hợp đồng v0.2 không có các trường này; giữ nguyên giới hạn khi bổ sung endpoint M6. |

Ghi chú: luật đề xuất do engine tạo vào thẳng chờ duyệt, `submit` chỉ khi người có Q2 sửa nháp, duyệt một người cho hồ sơ ≤ 1.000.000đ không đổi sổ, hai cấp cho hoàn tiền/chỉnh sổ/xóa nợ/ghép khoản báo có/chargeback, người đã sửa nháp không duyệt cấp cuối, xác nhận "chờ" chỉ vai trò duyệt thuộc M4/M2; M6 không có các thao tác này.

## 6. Ánh xạ mã lỗi

| Mã đặc tả cũ | Mã triển khai |
|---|---|
| `UNAUTHENTICATED` | `ACTOR_REQUIRED` (401) |
| `PERMISSION_DENIED` | `ROLE_FORBIDDEN` (403) |
| `CROSS_TENANT_DENIED` | `NOT_FOUND` (404) |
| `CONSENT_REQUIRED` | `CONSENT_REQUIRED` hoặc `CONSENT_REVOKED` (403) |
| `INVALID_STATE` | `STATE_CONFLICT` (409) |
| `VALIDATION_ERROR` (400) | `VALIDATION_ERROR` (422) |
| `BUSINESS_RULE_VIOLATION` (đầu ra AI lệch số hoặc bịa phí) | Không trả lỗi; thay bằng mẫu theo luật, cờ `fallback_used` |
| `BUSINESS_RULE_VIOLATION` (thiếu biểu phí P-11/P-13 hoặc cấu hình dưới sàn) | `STATE_CONFLICT` (409) |
| `AI_UNAVAILABLE` | `AI_UNAVAILABLE` (503) |
| `NOT_FOUND` | `NOT_FOUND` (404) |

## Lịch sử thay đổi

| Ngày | Nội dung |
|---|---|
| 19/12/2026 | Viết lại theo mã nguồn Backend và hợp đồng v0.2; đổi đường dẫn cũ theo bảng ánh xạ; thêm trạng thái triển khai |
