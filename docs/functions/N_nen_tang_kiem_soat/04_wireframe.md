# N. Nền tảng và kiểm soát – 04. Wireframe

Tài liệu đặc tả năm màn hình thuộc module N: SC-0, SC-6, SC-12, SC-13, SC-14. Dữ liệu mẫu dùng mã cửa hàng và mã đơn của bốn tình huống demo; ngày dùng mốc T2 02/12/2026 và T3 04/12/2026, phần giờ cụ thể lấy theo dữ liệu demo khi đối chiếu.

## Thanh trên chung và trang đầu

| Thành phần | Hiển thị | Quyền | Nguồn API |
|---|---|---|---|
| Chuông cảnh báo (F-28) | Số cảnh báo chưa xem; mở danh sách cảnh báo | Mọi tài khoản đã xác định danh tính | GET /api/merchants/{merchant_id}/alerts (V0.3) |
| Nút [Chạy hằng ngày] | Kích hoạt chạy đối soát hằng ngày | Người có Q2 (vai trò triển khai `SUBMITTER`) | POST /api/merchants/{merchant_id}/daily-runs (V0.3) |
| Bộ chọn ngày đánh giá, nhãn "Mô phỏng" (F-12) | Ngày đánh giá; nhãn khi ở chế độ mô phỏng | Người dùng | POST /api/merchants/{merchant_id}/daily-runs với `mode = simulation` (V0.3) |

Trang đầu sau đăng nhập là SC-2 "Việc cần xử lý" (không còn SC-1). Màn hình SC-0 chỉ dùng để chọn tài khoản demo (MVP) hoặc chọn cửa hàng cho RM (P1).

### SC-0. Đăng nhập và chọn cửa hàng

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 |
| Mục đích | MVP: chọn tài khoản demo để xác định danh tính, vai trò và phạm vi cửa hàng qua `GET /api/demo-actors` và header `X-Demo-Actor-Id`, `X-Demo-Role`; đăng nhập thật là lộ trình; RM chọn cửa hàng đã đồng ý (P1, lộ trình). |
| Quyền truy cập | Bước chọn tài khoản demo mở cho mọi tài khoản trong roster demo; sau khi chọn, người dùng chỉ thấy dữ liệu cửa hàng của actor; RM chỉ thấy cửa hàng được phân công và đang bật đồng ý `vpbank_sharing` (P1). |
| API nguồn | GET /api/demo-actors; POST /api/auth/login; POST /api/auth/logout; GET /api/auth/session; GET /api/merchants (đăng nhập thật là lộ trình) |

**Bố cục**

![SC-0. Đăng nhập và chọn cửa hàng](../../wireframe/html/img/SC-0.png)

Bản HTML: [SC-0.html](../../wireframe/html/SC-0.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Khối tài khoản demo (MVP) | Danh sách tài khoản demo, nút Vào | Roster demo: `actor_id`, `display_name`, `role` (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`), `merchant_id`; ví dụ "Kế toán viên demo", "Quản lý", "Chủ cửa hàng demo" | GET /api/demo-actors |
| Khối đăng nhập (lộ trình) | Ô tài khoản, ô mật khẩu, nút Đăng nhập | Tài khoản nội bộ của cửa hàng hoặc ngân hàng | POST /api/auth/login; POST /api/auth/logout; GET /api/auth/session |
| Khối danh tính theo tài khoản demo | Tên cửa hàng, vai trò, quyền hiệu lực | MCH-018; Kế toán; Q1, Q2 | GET /api/demo-actors |
| Khối RM (P1) | Danh sách chọn cửa hàng | MCH-018; nhãn "Chỉ xem" | GET /api/merchants |
| Thông báo | Thiếu danh tính demo, lỗi đăng nhập (lộ trình), hết phiên | "Cần chọn tài khoản demo"; "Phiên đã hết, đăng nhập lại" | GET /api/demo-actors; POST /api/auth/login |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Chọn tài khoản demo (MVP) | Tài khoản có trong roster demo | Gửi header `X-Demo-Actor-Id`, `X-Demo-Role` cho mọi yêu cầu sau; mở SC-2 "Việc cần xử lý" theo vai trò | 401 `ACTOR_REQUIRED` khi thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster; 403 `ROLE_FORBIDDEN` khi `X-Demo-Role` thiếu hoặc không khớp roster |
| Đăng nhập (lộ trình) | Công khai | Tạo phiên, nạp khối cửa hàng | 401 `ACTOR_REQUIRED`, `details.reason = "INVALID_CREDENTIALS"` |
| Vào cửa hàng | Danh tính demo hợp lệ (MVP) hoặc phiên hợp lệ (lộ trình) | Mở SC-2 "Việc cần xử lý" theo vai trò (không còn SC-1) | 401 `ACTOR_REQUIRED` khi thiếu danh tính hoặc phiên hết |
| Chọn cửa hàng RM (P1) | Vai trò RM; cửa hàng được phân công và đang bật đồng ý `vpbank_sharing` | Mở SC-2, SC-5, SC-10 ở chế độ chỉ xem | 403 `CONSENT_REQUIRED` khi đồng ý đã tắt; 404 `NOT_FOUND` khi không được phân công |
| Gửi kèm vai trò hoặc mã cửa hàng tự khai | — | Bị bỏ qua; dùng danh tính, phạm vi từ roster demo (MVP) hoặc phiên (lộ trình) | Không áp dụng |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | RM chưa có cửa hàng nào đang bật đồng ý: "Không có cửa hàng trong phạm vi"; ẩn nút Vào cửa hàng. MVP: roster demo rỗng: "Chưa có tài khoản demo" |
| Đang tải | Khung xám ở khối tài khoản demo, khối cửa hàng và danh sách RM; khóa nút Vào và nút Đăng nhập |
| Lỗi | Dòng lỗi đỏ dưới danh sách tài khoản demo, dưới ô mật khẩu hoặc dưới danh sách; giữ nguyên lựa chọn |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | RM thấy nhãn "Chỉ xem"; không có nút thao tác ghi; không hiện dữ liệu người mua |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung; SC-0 không có ô chọn mô phỏng riêng |

### SC-6. Đồng ý và chia sẻ

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 (đồng ý); P1 (xem trước, gửi bản tóm tắt); lộ trình (MĐ2) |
| Mục đích | Một màn hình đồng ý ở lần dùng đầu: ba mục đích, mỗi mục một công tắc, lưu riêng theo mục đích, rút lại được; xem lịch sử; xem trước và gửi mô phỏng bản tóm tắt cho VPBank (P1). |
| Quyền truy cập | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) bật, thu hồi, gửi bản tóm tắt (P1); Q1 xem trạng thái, lịch sử và xem trước bản tóm tắt (P1); RM không có quyền |
| API nguồn | GET /api/merchants/{merchant_id}/consent; PUT /api/merchants/{merchant_id}/consent; POST /api/merchants/{merchant_id}/summaries; GET /api/merchants/{merchant_id}/vpbank-summary/preview; POST /api/merchants/{merchant_id}/vpbank-summary/send |

**Bố cục**

![SC-6. Đồng ý và chia sẻ](../../wireframe/html/img/SC-6.png)

Bản HTML: [SC-6.html](../../wireframe/html/SC-6.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Mục đích đồng ý | Ba công tắc, mỗi mục đích một công tắc; nút Lưu; nút [Đồng ý tất cả] | Mục đích AI "Xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che" (`ai_explanation`): cần bật để dùng tính năng AI; MĐ1 "Chia sẻ bản tóm tắt với VPBank" (`vpbank_sharing`; mã đặc tả `share_with_vpbank`): tùy chọn; MĐ2 "Dùng doanh thu đã xác minh cho tín dụng" (`verified_revenue_other_purpose`): tùy chọn, lộ trình, chưa có trong mã nguồn, dòng chú thích nhỏ "Lộ trình; trong MVP chỉ ghi nhận đồng ý; chưa có tính năng tín dụng"; mặc định cả hai mục đích trong mã nguồn là `false`; nút [Đồng ý tất cả] bật cả ba nhưng vẫn lưu riêng từng mục đích; dịch vụ đối soát bằng luật không phụ thuộc mục đích tùy chọn | GET /api/merchants/{merchant_id}/consent; PUT /api/merchants/{merchant_id}/consent |
| Lịch sử thay đổi | Bảng lịch sử | Thời điểm, người thực hiện, mục đích, trạng thái cũ, trạng thái mới | GET /api/merchants/{merchant_id}/consent |
| Bản tóm tắt (P1) | Khung xem trước, nút Xem trước, nút Gửi mô phỏng | Ba ý tóm tắt L2 đã kiểm luật, nhãn "Do AI tóm tắt từ số liệu của luật"; trạng thái gửi | POST /api/merchants/{merchant_id}/summaries; GET /api/merchants/{merchant_id}/vpbank-summary/preview; POST /api/merchants/{merchant_id}/vpbank-summary/send |
| Thông báo | Dải trạng thái | "Đã bật đồng ý xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che"; "Đã bật chia sẻ bản tóm tắt với VPBank"; "Đã thu hồi, AI dừng; số liệu của luật vẫn hiển thị đầy đủ"; "Đã thu hồi, chặn mọi lần gửi mới"; "Đã bật đồng ý dùng doanh thu đã xác minh cho tín dụng" | PUT /api/merchants/{merchant_id}/consent |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Bật đồng ý một mục đích | Chủ cửa hàng (Q5; `APPROVER_L2`) | Ghi `true` cho đúng mục đích (`ai_explanation` hoặc `vpbank_sharing`), tăng phiên bản, ghi nhật ký; MĐ2 theo lộ trình | 403 `ROLE_FORBIDDEN`; 422 `VALIDATION_ERROR` khi thân rỗng hoặc sai kiểu; 409 `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Bật tất cả | Chủ cửa hàng (Q5; `APPROVER_L2`) | Bật cả ba mục đích nhưng vẫn lưu riêng từng mục đích; mỗi mục đích một bản ghi đồng ý và dòng nhật ký | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Thu hồi đồng ý một mục đích | Chủ cửa hàng (Q5; `APPROVER_L2`) | Ghi `false` cho đúng mục đích, tăng phiên bản, ghi nhật ký. Với `ai_explanation`: AI dừng; lần gọi AI kế tiếp trả 403 `CONSENT_REQUIRED`; lời gọi đang chạy trả 403 `CONSENT_REVOKED`; số liệu của luật vẫn hiển thị đầy đủ. Với MĐ1: chặn lần gửi mới, ẩn khỏi RM, RM không gửi được bản tóm tắt, vô hiệu hóa kết quả AI đã lưu cho RM. Với MĐ2: chặn dùng doanh thu đã xác minh cho tín dụng | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Xem lịch sử | Q1 hoặc Q5 | Hiển thị lịch sử theo mục đích của cửa hàng | 403 `ROLE_FORBIDDEN` |
| Xem trước bản tóm tắt (P1) | Q1 | Gọi L2, hiện ba ý đã kiểm luật; cần đồng ý `ai_explanation` đang bật | 403 `ROLE_FORBIDDEN`; 403 `CONSENT_REQUIRED` khi `ai_explanation` tắt; AI lỗi thì hiện chỉ số luật kèm dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| Gửi mô phỏng (P1) | Q5, đồng ý MĐ1 `vpbank_sharing` đang bật | Gửi tới hệ thống giả lập; ghi nhật ký | 403 `CONSENT_REQUIRED` khi đồng ý MĐ1 tắt, `details.purpose_code = "vpbank_sharing"`; 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` khi đang gửi |
| Dùng doanh thu đã xác minh cho tín dụng | Lộ trình; chưa có trong mã nguồn | Trong MVP chỉ ghi nhận đồng ý MĐ2; không có màn hình hay nút thao tác; kiểm tra lại đồng ý ngay tại thời điểm dùng cho tín dụng | 403 `CONSENT_REQUIRED`, `details.purpose_code = "verified_revenue_other_purpose"` khi MĐ2 tắt |
| Gọi tính năng AI khi mục đích AI tắt | Mọi người dùng có quyền gọi AI | Không gọi AI; số liệu của luật vẫn hiển thị đầy đủ | 403 `CONSENT_REQUIRED` khi `ai_explanation` tắt; 403 `CONSENT_REVOKED` khi bị thu hồi trước hoặc giữa lúc gọi AI |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Cửa hàng mới: "Các mục đích đang tắt" (cả ba mục đích); lịch sử "Chưa có thay đổi" |
| Đang tải | Khung xám ở bảng mục đích và lịch sử; khóa nút Lưu và nút [Đồng ý tất cả] |
| Lỗi | Dải lỗi phía trên khối thao tác; giữ trạng thái trước khi lưu |
| AI không phản hồi | Khung tóm tắt hiện chỉ số luật và dòng "AI không phản hồi: số liệu của luật vẫn hiển thị"; nút Gửi mô phỏng giữ trạng thái chờ |
| Chỉ xem (RM hoặc thiếu quyền) | Người chỉ có Q1: ẩn nút Lưu, nút [Đồng ý tất cả] và nút Gửi, giữ nút Xem trước; RM: không truy cập được màn hình |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-6 bị vô hiệu, API trả 409 `STATE_CONFLICT`. Gửi bản tóm tắt là gửi mô phỏng F-14 (P1) |

### SC-12. Quản trị vai trò và tài khoản

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P1 |
| Mục đích | Tạo, sửa vai trò cửa hàng từ Q1–Q5 và gán vai trò cho tài khoản. |
| Quyền truy cập | Q5; thiếu Q5 bị từ chối; RM và Tuân thủ không có quyền |
| API nguồn | GET /api/roles; POST /api/roles; PATCH /api/roles/{role_id}; GET /api/roles/permissions; GET /api/accounts; PUT /api/accounts/{account_id}/roles |

**Bố cục**

![SC-12. Quản trị vai trò và tài khoản](../../wireframe/html/img/SC-12.png)

Bản HTML: [SC-12.html](../../wireframe/html/SC-12.html)

Ghi chú: ánh xạ vai trò triển khai MVP: Kế toán = `SUBMITTER`, Quản lý = `APPROVER_L1`, Chủ cửa hàng = `APPROVER_L2`; RM và Tuân thủ chỉ xem, chưa có tài khoản demo (P1). Ca một tài khoản của MCH-030 (ORD-01646) dùng một tài khoản mang hai vai trò Quản lý và Chủ cửa hàng; tài khoản này chỉ duyệt được cấp 1, hồ sơ dừng ở "Chờ duyệt cấp 2".

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Ma trận vai trò | Bảng vai trò × quyền, nút Thêm vai trò | Ba vai trò mẫu của cửa hàng; RM, Tuân thủ chỉ đọc | GET /api/roles; GET /api/roles/permissions |
| Chi tiết vai trò | Ô tên, ô chọn Q1–Q5, nút Lưu | Tập quyền của vai trò đang chọn | POST /api/roles; PATCH /api/roles/{role_id} |
| Gán tài khoản | Bảng tài khoản, vai trò, nút Sửa, Gỡ | Tài khoản của cửa hàng và danh sách vai trò | GET /api/accounts; PUT /api/accounts/{account_id}/roles |
| Thông báo | Dải lỗi, dải thành công | "Đã lưu vai trò Thu ngân"; "Không sửa được vai trò ngân hàng" | Các API trên |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Tạo vai trò cửa hàng | Q5 | Tạo vai trò từ Q1–Q5, tăng phiên bản C2, ghi nhật ký | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`, `details.reason = "ROLE_NAME_EXISTS"`; 422 `VALIDATION_ERROR` khi tập quyền rỗng hoặc mã ngoài Q1–Q5 |
| Sửa vai trò cửa hàng | Q5 | Cập nhật tập quyền, tăng phiên bản, ghi nhật ký | 403 `ROLE_FORBIDDEN`, `details.reason = "BANK_ROLE_IMMUTABLE"` khi sửa RM hoặc Tuân thủ; 409 `STATE_CONFLICT`, `details.reason = "ROLE_NAME_EXISTS"` |
| Gán vai trò cho tài khoản | Q5 | Cập nhật `role_ids`, tăng phiên bản, ghi nhật ký | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_OUT_OF_MERCHANT"` |
| Gỡ vai trò khỏi tài khoản | Q5 | Cập nhật `role_ids`, tăng phiên bản, ghi nhật ký | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` khi gỡ hết vai trò của tài khoản |
| Mở SC-12 | Q5 | Hiển thị ma trận và danh sách tài khoản | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Cửa hàng chưa gán tài khoản: "Chưa có tài khoản được gán"; vẫn hiển thị vai trò mẫu |
| Đang tải | Khung xám ở ma trận và bảng tài khoản; khóa nút Lưu |
| Lỗi | Dải lỗi phía trên ma trận hoặc dòng tài khoản; giữ dữ liệu đang sửa |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q5: hiện thông báo "Cần quyền Q5", ẩn toàn bộ nút thao tác; RM không vào được |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-12 bị vô hiệu, API trả 409 `STATE_CONFLICT` |

### SC-13. Quản trị cấu hình

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P1 |
| Mục đích | Sửa C3–C6 trong giới hạn mức sàn; mức sàn hiển thị chỉ đọc; kiểm hợp lệ trước khi lưu; ghi phiên bản. |
| Quyền truy cập | Q5; thiếu Q5 bị từ chối; mức sàn chỉ đọc với mọi tài khoản |
| API nguồn | GET /api/config/approval-matrix; PUT /api/config/approval-matrix; GET /api/config/close-documents; PUT /api/config/close-documents; GET /api/config/reason-owners; PUT /api/config/reason-owners; GET /api/config/parameters; PUT /api/config/parameters |

**Bố cục**

![SC-13. Quản trị cấu hình](../../wireframe/html/img/SC-13.png)

Bản HTML: [SC-13.html](../../wireframe/html/SC-13.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thẻ cấu hình | Thẻ C3, C4, C5, C6; nhãn phiên bản | C3 đang chọn; phiên bản 1 | GET /api/config/approval-matrix |
| Khối mức sàn | Bảng chỉ đọc | Ngưỡng 1.000.000đ; số cấp 1, 2, 2 | GET /api/config/approval-matrix |
| Khối mức cửa hàng | Bảng sửa, ô ngưỡng, ô số cấp, ô vai trò mỗi cấp, nút Lưu | Quản lý; Chủ cửa hàng | PUT /api/config/approval-matrix |
| Thẻ C4 | Bảng cách xử lý và chứng từ bắt buộc | Bốn dòng bộ mẫu: tiền về đủ, xóa nợ, hoàn tiền cho khách, chỉnh sổ | GET /api/config/close-documents; PUT /api/config/close-documents |
| Thẻ C5 | Bảng mã nguyên nhân, nhóm việc, vai trò phụ trách | 22 dòng; nhóm việc và vai trò phụ trách | GET /api/config/reason-owners; PUT /api/config/reason-owners |
| Thẻ C6 | Bảng tham số, cờ chỉ đọc | P-05 mức sàn; P-12; P-01..P-18 | GET /api/config/parameters; PUT /api/config/parameters |
| Thông báo | Dải lỗi kiểm hợp lệ | "Nới lỏng hơn mức sàn"; "Vai trò không có Q3" | PUT các bảng C3–C6 |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Lưu C3 tầng cửa hàng | Q5 | Tạo phiên bản mới, ghi nhật ký; hồ sơ mới chịu ngưỡng mới | 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MATRIX_LOOSER_THAN_FLOOR"`; 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_WITHOUT_Q3"`; 403 `ROLE_FORBIDDEN` |
| Lưu C4 | Q5 | Tạo phiên bản mới, ghi nhật ký | 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "EVIDENCE_RULE_RELAXED"` khi bớt chứng từ; 403 `ROLE_FORBIDDEN` |
| Lưu C5 | Q5 | Tạo phiên bản mới, ghi nhật ký | 422 `BUSINESS_RULE_VIOLATION` khi vai trò phụ trách không thuộc cửa hàng; 403 `ROLE_FORBIDDEN` |
| Lưu C6 | Q5 | Tạo phiên bản mới, ghi nhật ký | 403 `ROLE_FORBIDDEN`, `details.reason = "PARAMETER_READ_ONLY"` với P-05 hoặc tham số lấy từ đề bài |
| Sửa mức sàn | Không có | Mức sàn chỉ đọc | 403 `ROLE_FORBIDDEN` mọi yêu cầu ghi tầng sàn |
| Mở SC-13 | Q5 | Hiển thị C3–C6 | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Bảng chưa có dòng: "Chưa có cấu hình, dùng bộ mẫu" (Cần xác nhận: điều kiện khởi tạo bộ mẫu) |
| Đang tải | Khung xám ở cả bốn thẻ; khóa nút Lưu |
| Lỗi | Dải lỗi kèm lý do từ Backend; giữ giá trị đang sửa; nêu rõ dòng vi phạm |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q5: hiện thông báo "Cần quyền Q5", ẩn nút Lưu; khối mức sàn luôn chỉ đọc với mọi tài khoản |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-13 bị vô hiệu, API trả 409 `STATE_CONFLICT` |

### SC-14. Nhật ký kiểm toán

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 |
| Mục đích | Tra cứu nhật ký kiểm toán chỉ ghi thêm: tài khoản, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình. |
| Quyền truy cập | Tuân thủ; người có Q1 trong cửa hàng; RM không có quyền; không có chức năng sửa, xóa |
| API nguồn | GET /api/merchants/{merchant_id}/audit-logs; GET /api/audit-logs/{audit_id} |

**Bố cục**

![SC-14. Nhật ký kiểm toán](../../wireframe/html/img/SC-14.png)

Bản HTML: [SC-14.html](../../wireframe/html/SC-14.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Bộ lọc | Ô hồ sơ, tài khoản, hành động, từ ngày, đến ngày, nút Lọc | ORD-00047; 02/12/2026 đến 04/12/2026 | GET /api/merchants/{merchant_id}/audit-logs |
| Bảng nhật ký | Cột thời điểm, tài khoản, hành động, hồ sơ, phiên bản luật, phiên bản cấu hình | Các bản ghi của MCH-018 | GET /api/merchants/{merchant_id}/audit-logs |
| Chi tiết bản ghi | Dòng gốc, quyết định, người thực hiện, phiên bản | Dòng gốc ORD-00047; sao kê 300.000đ; còn thiếu 118.460đ | GET /api/audit-logs/{audit_id} |
| Thông báo | Dải rỗng, dải lỗi | "Không có bản ghi khớp bộ lọc" | GET /api/merchants/{merchant_id}/audit-logs |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem danh sách nhật ký | Tuân thủ hoặc Q1 | Hiển thị bản ghi thuộc phạm vi cửa hàng | 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND` |
| Lọc theo hồ sơ, tài khoản, thời gian, hành động | Tuân thủ hoặc Q1 | Danh sách khớp bộ lọc, mới nhất trước | 422 `VALIDATION_ERROR`, `details.reason = "INVALID_TIME_RANGE"` |
| Xem chi tiết bản ghi | Tuân thủ hoặc Q1 | Dòng gốc, phiên bản luật và cấu hình | 404 `NOT_FOUND` khi bản ghi không thuộc phạm vi |
| Sửa hoặc xóa bản ghi | Không có | Không tồn tại endpoint | 403 hoặc 405 |
| RM mở SC-14 | — | Không có quyền | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có bản ghi khớp bộ lọc"; giữ nguyên bộ lọc và nút Lọc |
| Đang tải | Khung xám ở bảng nhật ký và khung chi tiết |
| Lỗi | Dải lỗi phía trên bảng; nêu mã lỗi, không ẩn bộ lọc |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Màn hình luôn chỉ đọc với mọi vai trò có quyền; RM bị từ chối truy cập |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; SC-14 chỉ đọc nên không có thao tác ghi bị vô hiệu |

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Trang đầu sau đăng nhập | SC-0 dẫn tới SC-1 theo vai trò; chọn cửa hàng RM mở SC-1, SC-5, SC-10 | SC-0 dẫn tới SC-2 "Việc cần xử lý" theo vai trò; RM mở SC-2, SC-5, SC-10 | Trang đầu sau đăng nhập là SC-2; không còn SC-1 |
| Thanh trên chung | Chỉ có bộ chọn ngày đánh giá và nhãn "Mô phỏng" (F-12) | Thêm chuông cảnh báo (F-28) và nút [Chạy hằng ngày] cho người có Q2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" giữ nguyên | Quyết định 19/12/2026 |
| SC-0 danh tính | Ô tài khoản, ô mật khẩu; API đăng nhập, phiên, danh sách cửa hàng theo đường dẫn cũ có tiền tố phiên bản; 401 `ACTOR_REQUIRED` | MVP: danh sách tài khoản demo `GET /api/demo-actors`, header `X-Demo-Actor-Id`, `X-Demo-Role`; đăng nhập thật `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session` là lộ trình; danh sách cửa hàng `GET /api/merchants`; 401 `ACTOR_REQUIRED`, 403 `ROLE_FORBIDDEN`, 404 `NOT_FOUND` | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| SC-6 mục đích đồng ý | Hai mục đích MĐ1, MĐ2; hộp thoại xác nhận MĐ2 (P1) | Ba mục đích: mục đích AI `ai_explanation`, MĐ1 `vpbank_sharing` (đặc tả `share_with_vpbank`), MĐ2 `verified_revenue_other_purpose` (lộ trình); mỗi mục một công tắc; nút [Đồng ý tất cả]; một màn hình đồng ý ở lần dùng đầu | F-10, SC-6, UC-11; quyết định 19/12/2026 |
| SC-6 người thực hiện | Q5 | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) | Quyết định 19/12/2026 |
| SC-6 API nguồn | `GET`, `PUT` đường dẫn cũ `/consents`, `/consents/{purpose_code}`; `POST /ai/summarize`; `POST /vpbank-summary/preview`; `POST /vpbank-summary/send` | `GET`, `PUT /api/merchants/{merchant_id}/consent`; `POST /api/merchants/{merchant_id}/summaries`; `GET /api/merchants/{merchant_id}/vpbank-summary/preview`; `POST /api/merchants/{merchant_id}/vpbank-summary/send` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; hợp đồng v0.2 |
| SC-6 đồng ý cho AI | Không có mục đích riêng cho AI | Cần bật `ai_explanation` để dùng tính năng AI; thiếu → 403 `CONSENT_REQUIRED`; thu hồi → AI dừng, 403 `CONSENT_REVOKED`; số liệu của luật vẫn hiển thị đầy đủ; đối soát bằng luật không phụ thuộc mục đích tùy chọn | Quyết định 19/12/2026; hợp đồng v0.2 |
| Mã lỗi | 401 `UNAUTHENTICATED`; 403 `PERMISSION_DENIED`; 403 `CROSS_TENANT_DENIED`; 409 `INVALID_STATE`; 400 `VALIDATION_ERROR` | 401 `ACTOR_REQUIRED`; 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND`; 409 `STATE_CONFLICT`; 422 `VALIDATION_ERROR` | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| SC-12, SC-13 API nguồn | Đường dẫn vai trò, tài khoản, cấu hình theo đường dẫn cũ có tiền tố phiên bản | `/api/roles`, `/api/roles/permissions`, `/api/roles/{role_id}`, `/api/accounts`, `/api/accounts/{account_id}/roles`, `/api/config/approval-matrix`, `/api/config/close-documents`, `/api/config/reason-owners`, `/api/config/parameters` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| SC-14 API nguồn | Danh sách và chi tiết nhật ký theo đường dẫn cũ có tiền tố phiên bản | `GET /api/merchants/{merchant_id}/audit-logs`; `GET /api/audit-logs/{audit_id}` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| SC-12 vai trò triển khai | Ba vai trò mẫu của cửa hàng; RM, Tuân thủ chỉ đọc | Bổ sung ghi chú ánh xạ: Kế toán = `SUBMITTER`, Quản lý = `APPROVER_L1`, Chủ cửa hàng = `APPROVER_L2`; RM và Tuân thủ chỉ xem, chưa có tài khoản demo (P1) | F-26; quyết định 19/12/2026 |
