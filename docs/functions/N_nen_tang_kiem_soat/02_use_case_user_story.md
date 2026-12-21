# N. Nền tảng và kiểm soát – 02. Use case và user story

Tài liệu liệt kê use case của module N theo BRD v1.1, mô tả luồng cho các use case tầng P0, mô tả gọn cho tầng P1 và chép user story kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Phạm vi gồm UC-11, UC-15, UC-16, UC-17, UC-18, UC-RM-01.

## 1. Bảng use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-11 | Ghi nhận và thu hồi đồng ý | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) | Đồng ý ở lần dùng đầu tại một màn hình: ba mục đích, mỗi mục một công tắc, lưu riêng, rút lại được | SC-6 | BR-29 | P0 |
| UC-15 | Xem nhật ký kiểm toán | Tuân thủ; người có Q1 | Tài khoản, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình | SC-14 | BR-22 | P0 |
| UC-16 | Đăng nhập, phân quyền, che dữ liệu | Hệ thống | MVP: danh tính demo qua header `X-Demo-Actor-Id`, `X-Demo-Role` và `GET /api/demo-actors`; kiểm quyền mọi API ghi; che dữ liệu người mua trước AI, log, video; trang đầu là SC-2 | SC-0 | BR-30, BR-33 | P0 |
| UC-17 | Quản lý vai trò và tài khoản | Người có Q5 | Tạo vai trò từ Q1–Q5; gán vai trò cho tài khoản | SC-12 | BR-33, BR-34 | P1 |
| UC-18 | Cấu hình ma trận phê duyệt, chứng từ, vai trò phụ trách, tham số | Người có Q5 | Sửa C3–C6 trong giới hạn mức sàn; kiểm hợp lệ trước khi lưu | SC-13 | BR-21, BR-31, BR-34 | P1 |
| UC-RM-01 | RM xem cửa hàng đã đồng ý | RM | Chọn cửa hàng tại SC-0; xem SC-2, SC-5, SC-10 chế độ chỉ xem; chưa có tài khoản demo (P1) | SC-0, SC-2, SC-5, SC-10 | BR-26 | P1 |

## 2. Use case tầng P0

### UC-11. Ghi nhận và thu hồi đồng ý

- **Actor chính:** Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`).
- **Màn hình:** SC-6.
- **Tiền điều kiện:** tài khoản demo hợp lệ qua `X-Demo-Actor-Id`, `X-Demo-Role` (hoặc phiên đăng nhập ở lộ trình); có Q5 trong cửa hàng đang chọn; SC-6 tải được trạng thái đồng ý.
- **Luồng chính (đồng ý ở lần dùng đầu):**
  1. Chủ cửa hàng mở SC-6 ở lần dùng đầu.
  2. Backend xác định danh tính, `merchant_id`; kiểm Q5; gọi `GET /api/merchants/{merchant_id}/consent`; trả ba mục đích: mục đích AI "Xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che" (`ai_explanation`), MĐ1 "Chia sẻ bản tóm tắt với VPBank" (`vpbank_sharing`; mã đặc tả `share_with_vpbank`), MĐ2 "Dùng doanh thu đã xác minh cho tín dụng" (`verified_revenue_other_purpose`, lộ trình). Chưa có bản ghi thì cả hai mục đích trong mã nguồn là `false`; MĐ2 mặc định tắt.
  3. SC-6 hiển thị ba mục đích, mỗi mục một công tắc, trạng thái hiện tại, lịch sử thay đổi và nút [Đồng ý tất cả].
  4. Chủ cửa hàng bật mục đích AI "Xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che" để dùng tính năng AI; bật MĐ1 "Chia sẻ bản tóm tắt với VPBank" (tùy chọn); bật MĐ2 (tùy chọn) hoặc bấm [Đồng ý tất cả].
  5. Backend kiểm Q5; gọi `PUT /api/merchants/{merchant_id}/consent` với thân `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`; lưu riêng từng mục đích; tăng phiên bản; ghi nhật ký kèm phiên bản đồng ý; trả cả hai mục đích theo `ConsentRecord`. Nút [Đồng ý tất cả] bật cả ba nhưng vẫn lưu riêng từng mục đích. Bỏ trống cả hai trường hoặc sai kiểu → 422 `VALIDATION_ERROR`.
  6. SC-6 hiển thị trạng thái mới; lịch sử có dòng mới.
  7. Với MĐ1: hệ thống đưa cửa hàng vào danh sách RM được phép xem ở lần tải danh sách kế tiếp.
  8. Với MĐ2: trong MVP chỉ ghi nhận đồng ý (lộ trình, chưa có trong mã nguồn); không có tính năng tín dụng (F-18 là P2); kiểm tra lại đồng ý ngay tại thời điểm dùng cho tín dụng.
  9. Dịch vụ đối soát bằng luật không phụ thuộc mục đích tùy chọn; tắt MĐ1, MĐ2 hoặc `ai_explanation` thì số liệu của luật vẫn hiển thị đầy đủ.
- **Luồng thay thế:**
  - A1. Chủ cửa hàng thu hồi đồng ý một mục đích: Backend đặt mục đích đó về `false`, ghi `revoked_at`, tăng phiên bản của đúng mục đích; ghi nhật ký. Với `ai_explanation`: AI dừng; lần gọi AI kế tiếp trả 403 `CONSENT_REQUIRED`; lời gọi đang chạy bị hủy kết quả, trả 403 `CONSENT_REVOKED`, không lưu `ai_analyses`; số liệu của luật vẫn hiển thị đầy đủ. Với MĐ1: trong cùng giao dịch chặn mọi lần chia sẻ mới, ẩn cửa hàng khỏi RM, đánh dấu vô hiệu hóa kết quả AI đã lưu cho RM; RM không thấy cửa hàng và không gửi được bản tóm tắt. Với MĐ2: chặn mọi việc dùng doanh thu đã xác minh cho tín dụng từ yêu cầu kế tiếp. Trả trạng thái mới.
  - A2. Chủ cửa hàng xem lịch sử: SC-6 hiển thị bản ghi mới nhất trước, kèm mục đích, người thực hiện và thời điểm.
  - A3. P1-F-14: người có Q1 xem trước bản tóm tắt gửi VPBank (`GET /api/merchants/{merchant_id}/vpbank-summary/preview`); người có Q5 gửi mô phỏng (`POST /api/merchants/{merchant_id}/vpbank-summary/send`) khi đồng ý MĐ1 `vpbank_sharing` đang bật; nếu MĐ1 tắt thì gửi bị chặn (403 `CONSENT_REQUIRED`, `details.purpose_code = "vpbank_sharing"`). MĐ2 mặc định tắt và không phải điều kiện gửi bản tóm tắt.
- **Ngoại lệ:**
  - E1. Tài khoản không có Q5 gọi API đổi đồng ý → 403 `ROLE_FORBIDDEN`, ghi nhật ký.
  - E2. Thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster demo → 401 `ACTOR_REQUIRED`.
  - E3. Hai yêu cầu cùng đổi trạng thái → yêu cầu sau nhận 409 `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"`.
  - E4. Hủy bản tóm tắt đã gửi phía VPBank: Cần xác nhận (GA-14; bên xác nhận: VPBank).
  - E5. Gửi bản tóm tắt khi MĐ1 tắt hoặc dùng doanh thu đã xác minh cho tín dụng khi MĐ2 tắt → 403 `CONSENT_REQUIRED`, `details.purpose_code` ghi mục đích chưa được đồng ý, ghi nhật ký.
  - E6. Gọi tính năng AI khi `ai_explanation` tắt → 403 `CONSENT_REQUIRED`; khi bị thu hồi trước hoặc giữa lúc gọi AI → 403 `CONSENT_REVOKED`, hủy kết quả; ghi nhật ký; số liệu của luật vẫn hiển thị đầy đủ.
- **Hậu điều kiện:** bản ghi đồng ý mới theo đúng mục đích (mục đích AI, MĐ1 hoặc MĐ2) có trạng thái, phiên bản, người thực hiện, thời điểm; một dòng nhật ký; trạng thái AI, trạng thái chia sẻ hoặc trạng thái dùng doanh thu đã xác minh của cửa hàng đổi ngay.

### UC-15. Xem nhật ký kiểm toán

- **Actor chính:** Tuân thủ; người có Q1.
- **Màn hình:** SC-14.
- **Tiền điều kiện:** tài khoản đã đăng nhập; vai trò Tuân thủ hoặc có Q1 trong cửa hàng; nhật ký có bản ghi trong phạm vi được xem.
- **Luồng chính:**
  1. Người dùng mở SC-14.
  2. Backend lấy danh tính và phạm vi cửa hàng từ phiên; kiểm quyền Tuân thủ hoặc Q1.
  3. SC-14 hiển thị bộ lọc và trang đầu của nhật ký, sắp xếp thời điểm mới nhất trước.
  4. Người dùng lọc theo hồ sơ, tài khoản, thời gian, hành động.
  5. Backend lọc theo `merchant_id` của phiên, trả các bản ghi khớp; không có chức năng sửa, xóa.
  6. Người dùng mở một bản ghi để xem dòng gốc, phiên bản luật, phiên bản cấu hình và người thực hiện.
- **Luồng thay thế:**
  - A1. Không có bản ghi khớp: SC-14 hiển thị trạng thái rỗng, giữ bộ lọc.
  - A2. Người dùng là Tuân thủ: xem được nhật ký và cờ tín hiệu cần rà soát; không thao tác nghiệp vụ.
  - A3. Tài khoản RM mở SC-14: không có quyền; API trả 403.
- **Ngoại lệ:**
  - E1. Thiếu quyền Q1 và không phải Tuân thủ → 403 `ROLE_FORBIDDEN`, ghi nhật ký.
  - E2. Tài khoản MCH-018 lọc nhật ký của MCH-011 → 404 `NOT_FOUND`, ghi nhật ký.
  - E3. Yêu cầu gọi API sửa hoặc xóa nhật ký → không có endpoint; từ chối 403 hoặc 405.
  - E4. Khoảng thời gian không hợp lệ (từ > đến) → 422 `VALIDATION_ERROR`, `details.reason = "INVALID_TIME_RANGE"`.
- **Hậu điều kiện:** không thay đổi dữ liệu; nhật ký giữ nguyên chỉ ghi thêm; kết quả lọc chỉ thuộc cửa hàng của phiên.

### UC-16. Đăng nhập, phân quyền, che dữ liệu

- **Actor chính:** Hệ thống; người dùng tại SC-0.
- **Màn hình:** SC-0.
- **Tiền điều kiện:** tài khoản tồn tại; vai trò và quyền đã khai trong C2; cửa hàng đã có trong dữ liệu.
- **Luồng chính:**
  1. Người dùng chọn tài khoản demo tại SC-0; giao diện gọi `GET /api/demo-actors` để lấy roster (`actor_id`, `display_name`, `role`, `merchant_id`).
  2. MVP: Backend xác định danh tính qua header `X-Demo-Actor-Id`, `X-Demo-Role`, đối chiếu roster; thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster → 401 `ACTOR_REQUIRED`; `X-Demo-Role` thiếu hoặc không khớp roster → 403 `ROLE_FORBIDDEN`. Lộ trình: đăng nhập thật qua `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session`; phiên chứa `user_id`, `merchant_id`, `role_ids`, `actor_type`.
  3. Backend tính quyền hiệu lực `effective_Q` là hợp quyền các vai trò trong C2 (R-N-02) và trả về SC-0.
  4. Người dùng vào cửa hàng; trang đầu sau đăng nhập là SC-2 "Việc cần xử lý" (không còn SC-1).
  5. Với mỗi yêu cầu sau đó, Backend lấy danh tính và phạm vi từ roster demo (MVP) hoặc phiên (lộ trình); bỏ qua vai trò hoặc mã cửa hàng do client tự khai.
  6. Với mọi API ghi, Backend kiểm quyền tối thiểu; thiếu quyền trả 403 `ROLE_FORBIDDEN` và ghi nhật ký.
  7. Trước khi đưa dữ liệu vào AI, ghi log, hiển thị cho RM, gửi bên thứ ba hoặc ghi video, Backend che dữ liệu người mua theo bảng 2.1 của tài liệu 01; quét lại để bảo đảm không còn trường chưa che.
  8. Tài khoản cửa hàng chỉ thấy dữ liệu có `merchant_id` bằng phạm vi của mình; tài khoản dịch vụ AI chỉ đọc dữ liệu đã che.
- **Luồng thay thế:**
  - A1. Người dùng có vai trò RM (lộ trình, P1; chưa có tài khoản demo): danh sách cửa hàng được phân công và đang bật đồng ý MĐ1 "Chia sẻ bản tóm tắt với VPBank" (`vpbank_sharing`); mở SC-2, SC-5, SC-10 ở chế độ chỉ xem.
  - A2. Người dùng có nhiều vai trò: `effective_Q` là hợp quyền các vai trò; luật cứng 2 và 3 vẫn áp dụng trên từng hồ sơ.
  - A3. Tài khoản dịch vụ AI gọi API đọc: chỉ nhận dữ liệu đã che.
- **Ngoại lệ:**
  - E1. Lộ trình: sai thông tin đăng nhập → 401 `ACTOR_REQUIRED`, `details.reason = "INVALID_CREDENTIALS"`. MVP: thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster → 401 `ACTOR_REQUIRED`.
  - E2. Thiếu danh tính demo (MVP) hoặc không có phiên (lộ trình) → 401 `ACTOR_REQUIRED`.
  - E3. Tài khoản MCH-018 truy cập dữ liệu MCH-011 hoặc gửi kèm mã cửa hàng/vai trò tự khai → Backend từ chối 404 `NOT_FOUND`; dùng danh tính, phạm vi từ roster demo (MVP) hoặc phiên (lộ trình).
  - E4. Tài khoản dịch vụ AI gọi API ghi → 403 `ROLE_FORBIDDEN` (luật cứng 1), ghi nhật ký.
  - E5. Dữ liệu sau khi che vẫn còn trường người mua → 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MASKING_FAILED"`, ghi nhật ký, không gửi AI, không ghi log thô.
- **Hậu điều kiện:** danh tính và quyền hiệu lực được xác định; trang đầu là SC-2; mọi yêu cầu ghi có nhật ký; dữ liệu người mua đã che trước khi ra khỏi phạm vi cho phép.

## 3. Use case tầng P1 (mô tả gọn)

### UC-17. Quản lý vai trò và tài khoản

- **Actor chính:** người có Q5. **Màn hình:** SC-12. **BR:** BR-33, BR-34.
- **Tiền điều kiện:** tài khoản có Q5; đăng nhập trong cửa hàng.
- **Luồng chính:** mở SC-12 → xem ma trận vai trò × Q1–Q5 và danh sách gán tài khoản → tạo hoặc sửa vai trò cửa hàng từ Q1–Q5 → gán vai trò cho tài khoản → lưu → Backend kiểm tên duy nhất, tập quyền, vai trò thuộc cùng cửa hàng; tạo phiên bản mới; ghi nhật ký.
- **Ngoại lệ:** thiếu Q5 → 403 `ROLE_FORBIDDEN`; sửa vai trò RM hoặc Tuân thủ → 403 `ROLE_FORBIDDEN`, `details.reason = "BANK_ROLE_IMMUTABLE"`; tên trùng → 409 `STATE_CONFLICT`, `details.reason = "ROLE_NAME_EXISTS"`; vai trò khác cửa hàng → 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_OUT_OF_MERCHANT"`; tài khoản nhiều vai trò nhận hợp quyền.
- **Hậu điều kiện:** C2 có phiên bản mới; quyền hiệu lực của tài khoản đổi; nhật ký ghi nhận.

### UC-18. Cấu hình ma trận phê duyệt, chứng từ, vai trò phụ trách, tham số

- **Actor chính:** người có Q5. **Màn hình:** SC-13. **BR:** BR-21, BR-31, BR-34.
- **Tiền điều kiện:** tài khoản có Q5; C3–C6 đã có bộ mẫu; mức sàn hiển thị chỉ đọc.
- **Luồng chính:** mở SC-13 → chọn bảng C3, C4, C5 hoặc C6 → sửa giá trị trong giới hạn mức sàn → gửi lưu → Backend kiểm V-01 đến V-07 → hợp lệ thì tạo phiên bản mới, ghi nhật ký; không hợp lệ thì trả 422 kèm lý do, giữ nguyên dữ liệu.
- **Ngoại lệ:** nới lỏng mức sàn; vai trò cấp không có Q3; sửa C1, vai trò ngân hàng, `P-05`; bớt chứng từ C4 → từ chối theo mã tại tài liệu 01; hồ sơ đang "Chờ duyệt" giữ phiên bản C3 cũ (GA-22).
- **Hậu điều kiện:** phiên bản mới được lưu; phiên bản cũ giữ để đối chiếu; nhật ký có phiên bản cũ và mới.

### UC-RM-01. RM xem cửa hàng đã đồng ý

- **Actor chính:** RM. **Màn hình:** SC-0, SC-2, SC-5, SC-10. **BR:** BR-26. **Tầng:** P1.
- **Tiền điều kiện:** RM được phân công tối thiểu một cửa hàng; chưa có tài khoản demo cho RM trong MVP; cửa hàng đang bật đồng ý mục đích "Chia sẻ bản tóm tắt với VPBank" (`vpbank_sharing`).
- **Luồng chính:** đăng nhập (lộ trình) → SC-0 chỉ hiển thị cửa hàng phân công và đang bật đồng ý → chọn cửa hàng → xem SC-2, SC-5, SC-10 ở chế độ chỉ xem, không thấy dữ liệu người mua và giao dịch chi tiết.
- **Ngoại lệ:** cửa hàng thu hồi đồng ý → rời danh sách ngay; yêu cầu dữ liệu của cửa hàng đó bị từ chối và RM không gửi được bản tóm tắt; RM gọi API ghi → 403 `ROLE_FORBIDDEN`; RM không thấy cửa hàng chưa đồng ý.
- **Hậu điều kiện:** chỉ đọc; không thay đổi dữ liệu; không thấy dữ liệu người mua.

## 4. User story

### US-08 (UC-15, P0)

**Vai trò:** Tuân thủ. **Nhu cầu:** AI không thể tự thực hiện; mọi hành động có dấu vết. **Mục đích:** kiểm tra tài khoản nào đã làm gì.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-08-1 | đề xuất do AI soạn | xem thao tác khả dụng | AI không có thao tác duyệt, gửi, hoàn tiền, sửa sổ hay khiếu nại | Chính |
| US-08-2 | các hành động trên ORD-00047 | mở SC-14 | thấy tài khoản thực hiện, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình; không có chức năng sửa, xóa | Chính |
| US-08-3 | tài khoản dịch vụ của AI | gọi API ghi | Backend trả lỗi 403 và ghi nhật ký | Ca lỗi |
| US-08-4 | tài khoản cửa hàng chưa xác định danh tính (thiếu `X-Demo-Actor-Id` ở MVP hoặc chưa đăng nhập ở lộ trình) | gọi API nhật ký | Backend trả lỗi 401 `ACTOR_REQUIRED`, không trả bản ghi | Ca lỗi |
| US-08-5 | tài khoản Tuân thủ | lọc nhật ký theo hồ sơ, tài khoản, khoảng thời gian | chỉ thấy bản ghi khớp phạm vi cửa hàng; không có nút sửa, xóa | Ca biên |

### US-11 (UC-11, P0)

**Vai trò:** Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`). **Nhu cầu:** bật hoặc thu hồi đồng ý theo từng mục đích tại một màn hình ở lần dùng đầu. **Mục đích:** chỉ chia sẻ dữ liệu và dùng AI khi cửa hàng cho phép.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-11-1 | cửa hàng mới | chưa thao tác | ba mục đích đồng ý đang tắt: mục đích AI `ai_explanation`, MĐ1 `vpbank_sharing`, MĐ2 `verified_revenue_other_purpose`; API trả `vpbank_sharing = false`, `ai_explanation = false` | Chính |
| US-11-2 | đồng ý MĐ1 đang bật | thu hồi | mọi lần chia sẻ mới bị Backend chặn (`CONSENT_REQUIRED`), cửa hàng rời phạm vi của RM ngay, RM không thấy cửa hàng và không gửi được bản tóm tắt, thay đổi được ghi nhật ký | Ca biên |
| US-11-3 | tài khoản không có Q5 | bật đồng ý một mục đích | Backend trả lỗi 403 `ROLE_FORBIDDEN` | Ca lỗi |
| US-11-4 | P1-F-14: đồng ý MĐ1 đang tắt | gửi bản tóm tắt cho VPBank | Backend chặn, trả 403 `CONSENT_REQUIRED`, `details.purpose_code = "vpbank_sharing"`, ghi nhật ký | Ca lỗi |
| US-11-5 | đồng ý MĐ1 đang bật và có kết quả AI đã lưu cho RM | thu hồi đồng ý MĐ1 | bản đệm AI cho RM bị vô hiệu hóa; RM tải lại không còn thấy cửa hàng | Ca biên |
| US-11-6 | cửa hàng mới, lần dùng đầu tại SC-6 | bấm [Đồng ý tất cả] | cả ba mục đích được bật nhưng vẫn lưu riêng từng mục đích; mỗi mục đích có bản ghi đồng ý và dòng nhật ký; trong MVP MĐ2 chỉ ghi nhận đồng ý, chưa có tính năng tín dụng | Ca biên |
| US-11-7 | MĐ2 đang tắt | gọi dùng doanh thu đã xác minh cho tín dụng | Backend chặn, trả 403 `CONSENT_REQUIRED`, `details.purpose_code = "verified_revenue_other_purpose"`, ghi nhật ký | Ca lỗi |
| US-11-8 | MĐ2 đang bật | thu hồi MĐ2 tại SC-6 | Backend ghi `off`, tăng phiên bản, chặn mọi việc dùng doanh thu đã xác minh cho tín dụng từ yêu cầu kế tiếp; ghi nhật ký | Ca biên |
| US-11-9 | đồng ý mục đích AI `ai_explanation` đang tắt | gọi tính năng AI (giải thích hoặc soạn nháp) | Backend chặn, trả 403 `CONSENT_REQUIRED`, ghi nhật ký; số liệu của luật vẫn hiển thị đầy đủ | Ca lỗi |
| US-11-10 | đồng ý mục đích AI đang bật | thu hồi trong lúc AI đang xử lý | kết quả bị hủy, Backend trả 403 `CONSENT_REVOKED`, không lưu `ai_analyses`; AI dừng; số liệu của luật vẫn hiển thị đầy đủ; ghi nhật ký | Ca biên |
| US-11-11 | MĐ1, MĐ2 hoặc `ai_explanation` đang tắt | chạy đối soát bằng luật | số liệu của luật vẫn hiển thị đầy đủ; dịch vụ đối soát bằng luật không phụ thuộc mục đích tùy chọn | Ca biên |

### US-12 (UC-16, P0)

**Vai trò:** người mua (chủ thể dữ liệu). **Nhu cầu:** tên và số điện thoại không bị lộ; mỗi cửa hàng chỉ thấy dữ liệu của chính cửa hàng đó. **Mục đích:** bảo vệ dữ liệu cá nhân.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-12-1 | đơn có tên và số điện thoại người mua | dữ liệu đưa vào AI hoặc ghi log | hai trường này đã được che | Chính |
| US-12-2 | tài khoản của MCH-018 | truy cập dữ liệu MCH-011, hoặc gửi kèm vai trò, mã cửa hàng tự khai | Backend từ chối (404 `NOT_FOUND` khi truy cập dữ liệu MCH-011); bỏ qua trường tự khai; dùng danh tính, phạm vi từ roster demo (MVP) hoặc phiên (lộ trình) | Ca lỗi |
| US-12-3 | tên người mua viết hoa không dấu, email, địa chỉ, số tài khoản cá nhân | dữ liệu đưa vào AI hoặc ghi log | tên không dấu bị che; email bị che; địa chỉ chỉ giữ tỉnh thành; số tài khoản giữ 4 số cuối; văn bản tự do không được đưa vào AI | Ca biên |
| US-12-4 | dữ liệu sau che còn trường người mua chưa che | gửi AI hoặc ghi log | Backend chặn, trả 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MASKING_FAILED"`, ghi nhật ký | Ca lỗi |
| US-12-5 | tài khoản RM | gọi API ghi | Backend trả 403 `ROLE_FORBIDDEN`, ghi nhật ký | Ca lỗi |

### US-14 (UC-17, P1)

**Vai trò:** người có Q5. **Nhu cầu:** tạo vai trò từ Q1–Q5 và gán cho tài khoản. **Mục đích:** phân công theo cơ cấu thực tế của cửa hàng mà không cần tính năng riêng cho từng quy mô.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-14-1 | bộ mẫu ba vai trò | tạo vai trò mới "Thu ngân" chỉ có Q1 và gán cho một tài khoản | tài khoản đó xem được số liệu, không có thao tác ghi | Chính |
| US-14-2 | một tài khoản | gán đồng thời vai trò Kế toán và Quản lý | tài khoản có hợp quyền Q1, Q2, Q3, Q4; luật cứng 2 và 3 vẫn áp dụng trên từng hồ sơ | Ca biên |
| US-14-3 | vai trò phía ngân hàng RM hoặc Tuân thủ | người có Q5 sửa vai trò đó | Backend từ chối | Ca lỗi |
| US-14-4 | tài khoản không có Q5 | mở SC-12 hoặc gọi API vai trò | Backend trả lỗi 403 | Ca lỗi |

### US-15 (UC-18, P1)

**Vai trò:** người có Q5. **Nhu cầu:** sửa ma trận phê duyệt, chứng từ khi đóng, vai trò phụ trách và tham số trong giới hạn mức sàn. **Mục đích:** hệ thống theo quy định nội bộ của cửa hàng mà không sửa mã nguồn.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-15-1 | mức của cửa hàng | hạ ngưỡng hai cấp từ 1.000.000đ xuống 500.000đ | lưu thành công, phiên bản mới được ghi nhật ký; hồ sơ 600.000đ không thay đổi sổ sách mở sau đó cần 2 cấp | Chính |
| US-15-2 | mức sàn 1.000.000đ | người có Q5 nâng ngưỡng hai cấp lên 2.000.000đ, hoặc giảm số cấp của dòng thay đổi sổ sách xuống 1 | lưu bị từ chối kèm lý do "nới lỏng hơn mức sàn" | Ca lỗi |
| US-15-3 | ma trận chỉ định một vai trò không có Q3 cho một cấp | lưu | lưu bị từ chối kèm lý do | Ca lỗi |
| US-15-4 | SC-13 | mở phần mức sàn | mức sàn hiển thị chỉ đọc | Ca biên |
| US-15-5 | hồ sơ đang "Chờ duyệt" | ma trận đổi phiên bản | hồ sơ tiếp tục theo phiên bản ma trận tại thời điểm vào "Chờ duyệt" (GA-22) | Ca biên |

### US-RM-01 (UC-RM-01, P1)

**Vai trò:** RM. **Nhu cầu:** chỉ thấy cửa hàng được phân công và đang bật đồng ý. **Mục đích:** tư vấn đúng phạm vi.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-RM-01-1 | RM phụ trách cửa hàng A và B, chỉ A đã đồng ý (`vpbank_sharing`) | mở danh sách chọn tại SC-0 (`GET /api/merchants`) | chỉ thấy A | Chính |
| US-RM-01-2 | A thu hồi đồng ý | RM tải lại | A rời danh sách và Backend từ chối mọi yêu cầu dữ liệu của A; RM không gửi được bản tóm tắt của A | Ca biên |
| US-RM-01-3 | A đã đồng ý | RM mở SC-2, SC-5, SC-10 | thấy số liệu ở chế độ chỉ xem, CS1–CS5 và xếp hạng kèm lý do; không thấy dữ liệu người mua, giao dịch chi tiết, nút thao tác ghi | Chính |
| US-RM-01-4 | tài khoản RM | gọi API ghi | Backend trả lỗi 403 `ROLE_FORBIDDEN` | Ca lỗi |

## 5. Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| UC-11, đồng ý | Hai mục đích MĐ1 `share_with_vpbank`, MĐ2 `verified_revenue_other_purpose`; hộp thoại xác nhận MĐ2 (P1) | Ba mục đích: mục đích AI `ai_explanation`, MĐ1 `vpbank_sharing` (đặc tả `share_with_vpbank`), MĐ2 `verified_revenue_other_purpose` (lộ trình); một màn hình ở lần dùng đầu; mỗi mục một công tắc; nút [Đồng ý tất cả]; lưu riêng từng mục đích | F-10, SC-6, UC-11; quyết định 19/12/2026 |
| Actor UC-11 | Người có Q5 | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) | Quyết định 19/12/2026 |
| API đồng ý | `GET /consents`; `PUT /consents/{purpose_code}` (đường dẫn cũ) | `GET /api/merchants/{merchant_id}/consent`; `PUT /api/merchants/{merchant_id}/consent` với thân `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`; chưa có bản ghi → cả hai `false` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; hợp đồng v0.2 |
| Đồng ý cho AI | Không có mục đích riêng cho AI | Cần `ai_explanation` để dùng tính năng AI; thiếu → 403 `CONSENT_REQUIRED`; thu hồi → AI dừng, 403 `CONSENT_REVOKED`, không lưu `ai_analyses`; số liệu của luật vẫn hiển thị đầy đủ | Quyết định 19/12/2026; hợp đồng v0.2 |
| Đối soát bằng luật | Không nêu | Không phụ thuộc mục đích tùy chọn; tắt đồng ý thì số liệu của luật vẫn hiển thị đầy đủ | Quyết định 19/12/2026 |
| UC-16, danh tính | Người dùng nhập tài khoản, mật khẩu tại SC-0; phiên đăng nhập; 401 `ACTOR_REQUIRED` | MVP: tài khoản demo qua `GET /api/demo-actors` và header `X-Demo-Actor-Id`, `X-Demo-Role`; 401 `ACTOR_REQUIRED`; đăng nhập thật `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session` là lộ trình | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Vai trò triển khai | Chỉ có vai trò nghiệp vụ | `SUBMITTER` = Kế toán, `APPROVER_L1` = Quản lý, `APPROVER_L2` = Chủ cửa hàng; RM và Tuân thủ chỉ xem, chưa có tài khoản demo (P1) | F-26; quyết định 19/12/2026 |
| Mã lỗi | 401 `UNAUTHENTICATED`; 403 `PERMISSION_DENIED`; 403 `CROSS_TENANT_DENIED`; 409 `INVALID_STATE`; 400 `VALIDATION_ERROR` | 401 `ACTOR_REQUIRED`; 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND`; 409 `STATE_CONFLICT`; 422 `VALIDATION_ERROR` | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Mã mục đích MĐ1 | `share_with_vpbank` | `vpbank_sharing` ở mã nguồn và API; `share_with_vpbank` giữ làm mã đặc tả | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Màn hình RM | SC-1, SC-5, SC-10 | SC-2, SC-5, SC-10 | Trang đầu sau đăng nhập là SC-2; không còn SC-1 |
| Mã mục đích MĐ2 | "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác" | "Dùng doanh thu đã xác minh cho tín dụng"; kiểm tra lại đồng ý ngay tại thời điểm dùng cho tín dụng; lộ trình, chưa có trong mã nguồn | Quyết định 19/12/2026 |
