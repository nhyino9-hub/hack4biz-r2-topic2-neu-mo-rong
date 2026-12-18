# N. Nền tảng và kiểm soát – 02. Use case và user story

Tài liệu liệt kê use case của module N theo BRD v1.1, mô tả luồng cho các use case tầng P0, mô tả gọn cho tầng P1 và chép user story kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Phạm vi gồm UC-11, UC-15, UC-16, UC-17, UC-18, UC-RM-01.

## 1. Bảng use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-11 | Ghi nhận và thu hồi đồng ý | Người có Q5 | Bật hoặc thu hồi đồng ý theo mục đích | SC-6 | BR-29 | P0 |
| UC-15 | Xem nhật ký kiểm toán | Tuân thủ; người có Q1 | Tài khoản, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình | SC-14 | BR-22 | P0 |
| UC-16 | Đăng nhập, phân quyền, che dữ liệu | Hệ thống | Danh tính và phạm vi cửa hàng lấy từ phiên; kiểm quyền mọi API ghi; che dữ liệu người mua trước AI, log, video | SC-0 | BR-30, BR-33 | P0 |
| UC-17 | Quản lý vai trò và tài khoản | Người có Q5 | Tạo vai trò từ Q1–Q5; gán vai trò cho tài khoản | SC-12 | BR-33, BR-34 | P1 |
| UC-18 | Cấu hình ma trận phê duyệt, chứng từ, vai trò phụ trách, tham số | Người có Q5 | Sửa C3–C6 trong giới hạn mức sàn; kiểm hợp lệ trước khi lưu | SC-13 | BR-21, BR-31, BR-34 | P1 |
| UC-RM-01 | RM xem cửa hàng đã đồng ý | RM | Chọn cửa hàng tại SC-0; xem SC-1, SC-5, SC-10 chế độ chỉ xem | SC-0, SC-1, SC-5, SC-10 | BR-26 | P1 |

## 2. Use case tầng P0

### UC-11. Ghi nhận và thu hồi đồng ý

- **Actor chính:** người có Q5.
- **Màn hình:** SC-6.
- **Tiền điều kiện:** tài khoản đã đăng nhập; có Q5 trong cửa hàng đang chọn; SC-6 tải được danh sách mục đích.
- **Luồng chính (bật đồng ý):**
  1. Người có Q5 mở SC-6.
  2. Backend lấy danh tính, `merchant_id` từ phiên; kiểm Q5; trả danh sách hai mục đích (MĐ1 `share_with_vpbank` "Chia sẻ bản tóm tắt với VPBank"; MĐ2 `verified_revenue_other_purpose` "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác") và trạng thái hiện tại (mặc định tắt).
  3. SC-6 hiển thị trạng thái từng mục đích và lịch sử bật, tắt.
  4. Người có Q5 bật mục đích MĐ1 "Chia sẻ bản tóm tắt với VPBank".
  5. Backend kiểm Q5; tạo bản ghi đồng ý `purpose_code = share_with_vpbank`, `status = on`, `version = version + 1`; ghi nhật ký kèm phiên bản đồng ý; trả trạng thái mới.
  6. SC-6 hiển thị trạng thái bật; lịch sử có dòng mới.
  7. Hệ thống đưa cửa hàng vào danh sách RM được phép xem ở lần tải danh sách kế tiếp.
  8. Với MĐ2: người có Q5 bật hoặc thu hồi tại SC-6; hệ thống chỉ ghi nhận đồng ý (mặc định tắt), không có tính năng tín dụng (F-18 là P2); điểm ghi nhận thêm ở hộp thoại xác nhận khi lần đầu tạo bản tóm tắt (P1).
- **Luồng thay thế:**
  - A1. Người có Q5 thu hồi đồng ý: Backend đặt `status = off`, `revoked_at`, tăng phiên bản của đúng `purpose_code`. Với MĐ1: trong cùng giao dịch chặn mọi lần chia sẻ mới, ẩn cửa hàng khỏi RM, đánh dấu vô hiệu hóa kết quả AI đã lưu cho RM. Với MĐ2: chặn mọi việc dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác từ yêu cầu kế tiếp. Ghi nhật ký; trả trạng thái mới.
  - A2. Người có Q5 xem lịch sử: SC-6 hiển thị bản ghi mới nhất trước, kèm mục đích, người thực hiện và thời điểm.
  - A3. P1-F-14: người có Q1 xem trước bản tóm tắt gửi VPBank; người có Q5 gửi mô phỏng khi đồng ý MĐ1 "Chia sẻ bản tóm tắt với VPBank" đang bật; nếu MĐ1 tắt thì gửi bị chặn (`CONSENT_REQUIRED`, `details.purpose_code = "share_with_vpbank"`). Lần đầu tạo bản tóm tắt, SC-6 hiện hộp thoại xác nhận để ghi nhận đồng ý MĐ2; MĐ2 mặc định tắt và không phải điều kiện gửi bản tóm tắt.
- **Ngoại lệ:**
  - E1. Tài khoản không có Q5 gọi API đổi đồng ý → 403 `PERMISSION_DENIED`, ghi nhật ký.
  - E2. Chưa đăng nhập → 401.
  - E3. Hai yêu cầu cùng đổi trạng thái → yêu cầu sau nhận 409 `INVALID_STATE`, `details.reason = "CONSENT_VERSION_CONFLICT"`.
  - E4. Hủy bản tóm tắt đã gửi phía VPBank: Cần xác nhận (GA-14; bên xác nhận: VPBank).
  - E5. Gửi bản tóm tắt khi MĐ1 tắt hoặc dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác khi MĐ2 tắt → 403 `CONSENT_REQUIRED`, `details.purpose_code` ghi mục đích chưa được đồng ý, ghi nhật ký.
- **Hậu điều kiện:** bản ghi đồng ý mới theo đúng `purpose_code` (MĐ1 hoặc MĐ2) có `status`, `version`, `changed_by`, `changed_at`; một dòng nhật ký; trạng thái chia sẻ hoặc trạng thái dùng doanh thu đã xác minh của cửa hàng đổi ngay.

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
  - E1. Thiếu quyền Q1 và không phải Tuân thủ → 403 `PERMISSION_DENIED`, ghi nhật ký.
  - E2. Tài khoản MCH-018 lọc nhật ký của MCH-011 → 403 `CROSS_TENANT_DENIED`, ghi nhật ký.
  - E3. Yêu cầu gọi API sửa hoặc xóa nhật ký → không có endpoint; từ chối 403 hoặc 405.
  - E4. Khoảng thời gian không hợp lệ (từ > đến) → 400 `VALIDATION_ERROR`, `details.reason = "INVALID_TIME_RANGE"`.
- **Hậu điều kiện:** không thay đổi dữ liệu; nhật ký giữ nguyên chỉ ghi thêm; kết quả lọc chỉ thuộc cửa hàng của phiên.

### UC-16. Đăng nhập, phân quyền, che dữ liệu

- **Actor chính:** Hệ thống; người dùng tại SC-0.
- **Màn hình:** SC-0.
- **Tiền điều kiện:** tài khoản tồn tại; vai trò và quyền đã khai trong C2; cửa hàng đã có trong dữ liệu.
- **Luồng chính:**
  1. Người dùng nhập thông tin đăng nhập tại SC-0.
  2. Backend xác thực; tạo phiên chứa `user_id`, `merchant_id`, `role_ids`, `actor_type`.
  3. Backend tính quyền hiệu lực `effective_Q` là hợp quyền các vai trò trong C2 (R-N-02) và trả về SC-0.
  4. Người dùng chọn cửa hàng trong phạm vi phiên.
  5. Với mỗi yêu cầu sau đó, Backend lấy danh tính và phạm vi từ phiên; bỏ qua vai trò hoặc mã cửa hàng do client tự khai.
  6. Với mọi API ghi, Backend kiểm quyền tối thiểu; thiếu quyền trả 403 và ghi nhật ký.
  7. Trước khi đưa dữ liệu vào AI, ghi log, hiển thị cho RM, gửi bên thứ ba hoặc ghi video, Backend che dữ liệu người mua theo bảng 2.1 của tài liệu 01; quét lại để bảo đảm không còn trường chưa che.
  8. Tài khoản cửa hàng chỉ thấy dữ liệu có `merchant_id` bằng phạm vi phiên; tài khoản dịch vụ AI chỉ đọc dữ liệu đã che.
- **Luồng thay thế:**
  - A1. Người dùng có vai trò RM: SC-0 hiển thị danh sách cửa hàng được phân công và đang bật đồng ý mục đích "Chia sẻ bản tóm tắt với VPBank"; mở SC-1, SC-5, SC-10 ở chế độ chỉ xem.
  - A2. Người dùng có nhiều vai trò: `effective_Q` là hợp quyền các vai trò; luật cứng 2 và 3 vẫn áp dụng trên từng hồ sơ.
  - A3. Tài khoản dịch vụ AI gọi API đọc: chỉ nhận dữ liệu đã che.
- **Ngoại lệ:**
  - E1. Sai thông tin đăng nhập → 401 `UNAUTHENTICATED`, `details.reason = "INVALID_CREDENTIALS"`.
  - E2. Yêu cầu không có phiên → 401 `UNAUTHENTICATED`.
  - E3. Tài khoản MCH-018 truy cập dữ liệu MCH-011 hoặc gửi kèm mã cửa hàng/vai trò tự khai → Backend từ chối 403 `CROSS_TENANT_DENIED`; dùng danh tính, phạm vi từ phiên.
  - E4. Tài khoản dịch vụ AI gọi API ghi → 403 `HARD_RULE_VIOLATION`, `details.rule = 1`, ghi nhật ký.
  - E5. Dữ liệu sau khi che vẫn còn trường người mua → 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MASKING_FAILED"`, ghi nhật ký, không gửi AI, không ghi log thô.
- **Hậu điều kiện:** phiên hợp lệ; quyền hiệu lực được xác định; mọi yêu cầu ghi có nhật ký; dữ liệu người mua đã che trước khi ra khỏi phạm vi cho phép.

## 3. Use case tầng P1 (mô tả gọn)

### UC-17. Quản lý vai trò và tài khoản

- **Actor chính:** người có Q5. **Màn hình:** SC-12. **BR:** BR-33, BR-34.
- **Tiền điều kiện:** tài khoản có Q5; đăng nhập trong cửa hàng.
- **Luồng chính:** mở SC-12 → xem ma trận vai trò × Q1–Q5 và danh sách gán tài khoản → tạo hoặc sửa vai trò cửa hàng từ Q1–Q5 → gán vai trò cho tài khoản → lưu → Backend kiểm tên duy nhất, tập quyền, vai trò thuộc cùng cửa hàng; tạo phiên bản mới; ghi nhật ký.
- **Ngoại lệ:** thiếu Q5 → 403 `PERMISSION_DENIED`; sửa vai trò RM hoặc Tuân thủ → 403 `PERMISSION_DENIED`, `details.reason = "BANK_ROLE_IMMUTABLE"`; tên trùng → 409 `INVALID_STATE`, `details.reason = "ROLE_NAME_EXISTS"`; vai trò khác cửa hàng → 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_OUT_OF_MERCHANT"`; tài khoản nhiều vai trò nhận hợp quyền.
- **Hậu điều kiện:** C2 có phiên bản mới; quyền hiệu lực của tài khoản đổi; nhật ký ghi nhận.

### UC-18. Cấu hình ma trận phê duyệt, chứng từ, vai trò phụ trách, tham số

- **Actor chính:** người có Q5. **Màn hình:** SC-13. **BR:** BR-21, BR-31, BR-34.
- **Tiền điều kiện:** tài khoản có Q5; C3–C6 đã có bộ mẫu; mức sàn hiển thị chỉ đọc.
- **Luồng chính:** mở SC-13 → chọn bảng C3, C4, C5 hoặc C6 → sửa giá trị trong giới hạn mức sàn → gửi lưu → Backend kiểm V-01 đến V-07 → hợp lệ thì tạo phiên bản mới, ghi nhật ký; không hợp lệ thì trả 422 kèm lý do, giữ nguyên dữ liệu.
- **Ngoại lệ:** nới lỏng mức sàn; vai trò cấp không có Q3; sửa C1, vai trò ngân hàng, `P-05`; bớt chứng từ C4 → từ chối theo mã tại tài liệu 01; hồ sơ đang "Chờ duyệt" giữ phiên bản C3 cũ (GA-22).
- **Hậu điều kiện:** phiên bản mới được lưu; phiên bản cũ giữ để đối chiếu; nhật ký có phiên bản cũ và mới.

### UC-RM-01. RM xem cửa hàng đã đồng ý

- **Actor chính:** RM. **Màn hình:** SC-0, SC-1, SC-5, SC-10. **BR:** BR-26. **Tầng:** P1.
- **Tiền điều kiện:** RM được phân công tối thiểu một cửa hàng; cửa hàng đang bật đồng ý mục đích "Chia sẻ bản tóm tắt với VPBank".
- **Luồng chính:** đăng nhập → SC-0 chỉ hiển thị cửa hàng phân công và đang bật đồng ý → chọn cửa hàng → xem SC-1, SC-5, SC-10 ở chế độ chỉ xem, không thấy dữ liệu người mua và giao dịch chi tiết.
- **Ngoại lệ:** cửa hàng thu hồi đồng ý → rời danh sách ngay; yêu cầu dữ liệu của cửa hàng đó bị từ chối; RM gọi API ghi → 403; RM không thấy cửa hàng chưa đồng ý.
- **Hậu điều kiện:** chỉ đọc; không thay đổi dữ liệu; không thấy dữ liệu người mua.

## 4. User story

### US-08 (UC-15, P0)

**Vai trò:** Tuân thủ. **Nhu cầu:** AI không thể tự thực hiện; mọi hành động có dấu vết. **Mục đích:** kiểm tra tài khoản nào đã làm gì.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-08-1 | đề xuất do AI soạn | xem thao tác khả dụng | AI không có thao tác duyệt, gửi, hoàn tiền, sửa sổ hay khiếu nại | Chính |
| US-08-2 | các hành động trên ORD-00047 | mở SC-14 | thấy tài khoản thực hiện, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình; không có chức năng sửa, xóa | Chính |
| US-08-3 | tài khoản dịch vụ của AI | gọi API ghi | Backend trả lỗi 403 và ghi nhật ký | Ca lỗi |
| US-08-4 | tài khoản cửa hàng chưa đăng nhập | gọi API nhật ký | Backend trả lỗi 401, không trả bản ghi | Ca lỗi |
| US-08-5 | tài khoản Tuân thủ | lọc nhật ký theo hồ sơ, tài khoản, khoảng thời gian | chỉ thấy bản ghi khớp phạm vi cửa hàng; không có nút sửa, xóa | Ca biên |

### US-11 (UC-11, P0)

**Vai trò:** người có Q5. **Nhu cầu:** bật hoặc thu hồi đồng ý theo mục đích. **Mục đích:** chỉ chia sẻ dữ liệu khi cửa hàng cho phép.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-11-1 | cửa hàng mới | chưa thao tác | hai mục đích đồng ý MĐ1, MĐ2 đang tắt | Chính |
| US-11-2 | đồng ý MĐ1 đang bật | thu hồi | mọi lần chia sẻ mới bị Backend chặn (`CONSENT_REQUIRED`), cửa hàng rời phạm vi của RM ngay, thay đổi được ghi nhật ký | Ca biên |
| US-11-3 | tài khoản không có Q5 | bật đồng ý MĐ1 hoặc MĐ2 | Backend trả lỗi 403 | Ca lỗi |
| US-11-4 | P1-F-14: đồng ý MĐ1 đang tắt | gửi bản tóm tắt cho VPBank | Backend chặn, trả 403 `CONSENT_REQUIRED`, `details.purpose_code = "share_with_vpbank"`, ghi nhật ký | Ca lỗi |
| US-11-5 | đồng ý MĐ1 đang bật và có kết quả AI đã lưu cho RM | thu hồi đồng ý MĐ1 | bản đệm AI cho RM bị vô hiệu hóa; RM tải lại không còn thấy cửa hàng | Ca biên |
| US-11-6 | cửa hàng mới, lần đầu tạo bản tóm tắt (P1) | mở hộp thoại xác nhận MĐ2 | hộp thoại ghi nhận đồng ý MĐ2; trạng thái MĐ2 mặc định tắt; trong MVP chỉ ghi nhận đồng ý, chưa có tính năng tín dụng | Ca biên |
| US-11-7 | MĐ2 đang tắt | gọi dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác | Backend chặn, trả 403 `CONSENT_REQUIRED`, `details.purpose_code = "verified_revenue_other_purpose"`, ghi nhật ký | Ca lỗi |
| US-11-8 | MĐ2 đang bật | thu hồi MĐ2 tại SC-6 | Backend ghi `off`, tăng phiên bản, chặn mọi việc dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác từ yêu cầu kế tiếp; ghi nhật ký | Ca biên |

### US-12 (UC-16, P0)

**Vai trò:** người mua (chủ thể dữ liệu). **Nhu cầu:** tên và số điện thoại không bị lộ; mỗi cửa hàng chỉ thấy dữ liệu của chính cửa hàng đó. **Mục đích:** bảo vệ dữ liệu cá nhân.

| Mã | Cho trước | Khi | Thì | Loại |
|---|---|---|---|---|
| US-12-1 | đơn có tên và số điện thoại người mua | dữ liệu đưa vào AI hoặc ghi log | hai trường này đã được che | Chính |
| US-12-2 | tài khoản của MCH-018 | truy cập dữ liệu MCH-011, hoặc gửi kèm vai trò, mã cửa hàng tự khai | Backend từ chối và dùng danh tính, phạm vi từ phiên đăng nhập | Ca lỗi |
| US-12-3 | tên người mua viết hoa không dấu, email, địa chỉ, số tài khoản cá nhân | dữ liệu đưa vào AI hoặc ghi log | tên không dấu bị che; email bị che; địa chỉ chỉ giữ tỉnh thành; số tài khoản giữ 4 số cuối; văn bản tự do không được đưa vào AI | Ca biên |
| US-12-4 | dữ liệu sau che còn trường người mua chưa che | gửi AI hoặc ghi log | Backend chặn, trả 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MASKING_FAILED"`, ghi nhật ký | Ca lỗi |
| US-12-5 | tài khoản RM | gọi API ghi | Backend trả 403 `PERMISSION_DENIED`, ghi nhật ký | Ca lỗi |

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
| US-RM-01-1 | RM phụ trách cửa hàng A và B, chỉ A đã đồng ý | mở danh sách chọn tại SC-0 | chỉ thấy A | Chính |
| US-RM-01-2 | A thu hồi đồng ý | RM tải lại | A rời danh sách và Backend từ chối mọi yêu cầu dữ liệu của A | Ca biên |
| US-RM-01-3 | A đã đồng ý | RM mở SC-1, SC-5, SC-10 | thấy số liệu ở chế độ chỉ xem, CS1–CS5 và xếp hạng kèm lý do; không thấy dữ liệu người mua, giao dịch chi tiết, nút thao tác ghi | Chính |
| US-RM-01-4 | tài khoản RM | gọi API ghi | Backend trả lỗi 403 | Ca lỗi |
