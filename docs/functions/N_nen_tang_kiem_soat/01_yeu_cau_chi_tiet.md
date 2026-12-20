# N. Nền tảng và kiểm soát – 01. Yêu cầu chi tiết

Tài liệu chép nguyên văn yêu cầu nghiệp vụ của module N từ BRD v1.1, chi tiết hóa thành quy tắc R-N-xx, lược đồ cấu hình C1–C6, lược đồ nhật ký kiểm toán và đồng ý, dữ liệu vào ra, ca biên và giới hạn MVP. Phạm vi gồm F-07, F-09, F-10, F-11, F-26, F-27.

## 1. Bảng yêu cầu nghiệp vụ

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-18 | N | Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; lệch thì chặn nháp của AI, thay bằng nháp theo mẫu của luật (`fallback_used`) và hiện giá trị của luật; AI không được sửa số; AI lỗi thì màn hình vẫn hiện số liệu. AI chỉ có ba luồng cố định (mục 9.5): L1 giải thích và soạn nháp theo đơn; L2 tóm tắt (báo cáo theo kỳ, sức khỏe dòng tiền, bản tóm tắt gửi VPBank, bản tin hằng ngày); L3 tư vấn phương án VPBank bằng RAG có trích nguồn. Không có chatbot tự do; không đưa cả bảng giao dịch vào AI | Must | P0 | Nguyên tắc luật tính, AI giải thích; đề bài mục 6.4 | Đổi số trong đầu ra AI thì bị chặn; tắt AI thì số liệu vẫn hiện (KPI-06) |
| BR-20 | N | AI chỉ đề xuất; Backend không cấp cho AI quyền gọi API ghi (hoàn tiền, sửa sổ, gửi khiếu nại) | Must | P0 | Đề bài mục 6.4 | Tài khoản dịch vụ của AI bị từ chối mọi API ghi |
| BR-22 | N | Nhật ký kiểm toán chỉ ghi thêm; mỗi phát hiện, hành động và quyết định chờ gắn dòng gốc, người thực hiện, thời điểm, phiên bản luật | Must | P0 | Đề bài mục 6.4 | Không có API sửa, xóa; truy ngược một hành động về dòng gốc |
| BR-29 | N | Ghi nhận đồng ý theo từng mục đích: mặc định tắt, thu hồi được, Backend chặn mọi chia sẻ khi tắt, mọi thay đổi ghi nhật ký. Khi thu hồi: chặn lần gửi mới, ẩn cửa hàng khỏi RM, vô hiệu hóa kết quả AI đã lưu cho RM | Must | P0 | Luật 91/2025/QH15; GA-14 | Tắt đồng ý thì gửi bị chặn |
| BR-30 | N | Che dữ liệu cá nhân người mua trong prompt, log, màn hình, video (tên kể cả không dấu, số điện thoại, email; địa chỉ chỉ giữ tỉnh thành; tài khoản cá nhân giữ 4 số cuối; không đưa văn bản tự do vào AI); đăng nhập và phân quyền theo cửa hàng | Must | P0 | Đề bài (bảo vệ dữ liệu người mua); Luật 91/2025/QH15 | Quét prompt, log: 0 trường dữ liệu cá nhân (KPI-05); cửa hàng A truy cập B bị từ chối |
| BR-31 | N | Sáu bảng cấu hình C1–C6 (mục 10.9) thay cho gắn cứng: quyền, vai trò và gán tài khoản, ma trận phê duyệt hai tầng, chứng từ khi đóng, mã nguyên nhân → vai trò phụ trách, tham số (ngưỡng duyệt, ân hạn, SLA, biểu phí, mốc đổi phí, trọng số chấm kênh, ngưỡng xếp hạng). Không gắn cứng theo mã đơn; mọi thay đổi ghi nhật ký kèm phiên bản | Must | P0 | Khả năng đáp ứng thay đổi yêu cầu; ND-04; P-05, P-12; C1 | Đổi giá trị cấu hình thì kết quả đổi mà không sửa mã nguồn; hạ ngưỡng của cửa hàng xuống 500.000đ thì hồ sơ 600.000đ cần 2 cấp |
| BR-33 | N | Phân quyền theo vai trò: quyền Q1–Q5 → vai trò → tài khoản; cửa hàng tự tạo vai trò từ Q1–Q5; một tài khoản có thể có nhiều vai trò; Backend kiểm quyền ở mọi API ghi; vai trò phía ngân hàng (RM, Tuân thủ) định sẵn, chỉ xem, cửa hàng không sửa | Must | P0 (bộ mẫu) | GY-1; đề bài mục 6.4 | Tài khoản thiếu Q3 gọi API duyệt nhận lỗi 403; tài khoản RM gọi API ghi nhận lỗi 403 (KPI-20) |
| BR-34 | N | Màn hình quản trị: quản lý vai trò và tài khoản (SC-12); sửa C3–C6 trong giới hạn mức sàn (SC-13), mức sàn hiển thị chỉ đọc; kiểm hợp lệ trước khi lưu; ghi nhật ký kèm phiên bản | Should | P1 | Quyết định 16/12 (C1) | Lưu ma trận nới lỏng hơn mức sàn bị từ chối, có thông báo lý do (KPI-19) |

## 2. Quy tắc nghiệp vụ chi tiết

| Mã | Quy tắc | Công thức hoặc điều kiện | Bảng, tham số | BR |
|---|---|---|---|---|
| R-N-01 | Danh tính và phạm vi cửa hàng do Backend xác định. Backend không nhận danh tính, vai trò hay `merchant_id` do client tự khai ở API ghi. | MVP: danh tính lấy từ tài khoản demo qua header `X-Demo-Actor-Id`, `X-Demo-Role`, đối chiếu `GET /api/demo-actors`; `actor_id`, `merchant_id`, vai trò lấy theo roster. Thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster → 401 `ACTOR_REQUIRED`; `X-Demo-Role` thiếu hoặc không khớp roster → 403 `ROLE_FORBIDDEN`. Lộ trình: đăng nhập thật `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session`; khi đó `actor_id = session.user_id`; `merchant_id = session.merchant_id`; `roles = session.role_ids`. Trường client gửi trùng tên bị bỏ qua. | C2 | BR-30, BR-33 |
| R-N-02 | Quyền hiệu lực của tài khoản là hợp quyền của các vai trò được gán. | `effective_Q = union(Q(role) for role in roles_of(account))`; một tài khoản nhiều vai trò nhận hợp quyền. | C2 | BR-33 |
| R-N-03 | Backend kiểm quyền ở mọi API ghi. Thiếu quyền trả 403 và ghi nhật ký lần bị chặn. | API ghi yêu cầu quyền tối thiểu Qx; `Qx not in effective_Q` → HTTP 403, mã `ROLE_FORBIDDEN` (mã đặc tả cũ: `PERMISSION_DENIED`), ghi `audit_log` kể cả khi bị từ chối. | C2 | BR-33, BR-22 |
| R-N-04 | Vai trò phía ngân hàng chỉ xem, cửa hàng không sửa. | RM: chỉ đọc cửa hàng được phân công và đang bật đồng ý mục đích chia sẻ với VPBank (`vpbank_sharing`); chỉ dùng SC-2, SC-5, SC-10 ở chế độ chỉ xem; không thấy dữ liệu người mua. Tuân thủ: chỉ xem SC-14 và cờ tín hiệu cần rà soát (BR-04, GA-18); không thao tác nghiệp vụ. RM và Tuân thủ chỉ xem, chưa có tài khoản demo trong MVP (P1). Mọi API ghi → 403, mã `ROLE_FORBIDDEN`. | C2 | BR-33, BR-26 |
| R-N-05 | Tài khoản dịch vụ AI chỉ đọc dữ liệu đã che; không gọi được API ghi. | `actor_type = ai_service` chỉ gọi API đọc có cờ `masked_only = true`. Gọi API ghi → 403, mã `ROLE_FORBIDDEN` (luật cứng 1), ghi nhật ký. AI không duyệt, không gửi, không hoàn tiền, không sửa sổ, không khiếu nại, không đóng hồ sơ. | C2 | BR-20, BR-33 |
| R-N-06 | Che dữ liệu cá nhân người mua trước khi đưa vào AI, ghi log, hiển thị cho RM, gửi bên thứ ba. | Áp dụng bảng 2.1 cho mọi trường; che xong quét lại, còn trường chưa che thì chặn yêu cầu. | Bảng che 2.1 | BR-30 |
| R-N-07 | Không đưa văn bản tự do vào AI. | Đầu vào AI chỉ gồm mã nguyên nhân, số liệu đã tính, mã tham chiếu (mã đơn, mã cửa hàng, mã hồ sơ); loại bỏ mô tả, ghi chú, lý do, nội dung khiếu nại tự do. | Bảng che 2.1 | BR-30, BR-18 |
| R-N-08 | Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; lệch thì chặn nháp của AI, thay bằng nháp theo mẫu của luật và hiện giá trị của luật; nháp theo mẫu vẫn vào "Chờ duyệt cấp 1" kèm nhãn "Nháp theo mẫu". | Trích mọi số tiền, ngày, mã từ đầu ra AI; so với tập giá trị luật của cùng đối tượng. Tập AI ⊄ tập luật → `rule_check = mismatch`, ẩn nháp, thay đầu ra AI bằng mẫu theo luật, cờ `fallback_used = true`, hiển thị giá trị luật. AI không được sửa số. | C6 (P-xx), phiên bản luật | BR-18 |
| R-N-09 | AI lỗi hoặc quá thời gian thì màn hình vẫn hiện số liệu của luật. | Thời gian chờ đọc từ cấu hình Backend; hết thời gian hoặc lỗi → trả dữ liệu luật kèm nhãn `ai_status = unavailable`; API AI trả 503 `AI_UNAVAILABLE`, API nghiệp vụ vẫn trả 200 với dữ liệu luật. | C6; Cần xác nhận: mã P-xx và giá trị thời gian chờ (nhóm phát triển) | BR-18 |
| R-N-10 | Kết quả AI lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật để không gọi lại khi dữ liệu không đổi. | Khóa đệm = `(merchant_id, kỳ, data_version, rule_version, flow, prompt_version, masked_input_hash)`. Trùng khóa → trả bản lưu. Thu hồi đồng ý mục đích `ai_explanation` → AI dừng, không dùng bản lưu; thu hồi MĐ1 → vô hiệu hóa bản lưu dành cho RM. | C6 phiên bản | BR-18, BR-29 |
| R-N-11 | AI chỉ chạy qua ba luồng cố định L1, L2, L3; không có chatbot tự do. | L1 giải thích và soạn nháp theo đơn (SC-3); L2 tóm tắt (SC-9, SC-10, SC-6); L3 tư vấn phương án VPBank bằng RAG có trích nguồn (SC-5). Yêu cầu ngoài ba luồng bị từ chối 422. | — | BR-18 |
| R-N-12 | Nhật ký kiểm toán chỉ ghi thêm, không có API sửa hoặc xóa. | Lưu trữ append-only; mỗi bản ghi có `audit_id`, `prev_hash`, `hash`; không tồn tại `PUT`, `PATCH`, `DELETE` trên `/api/merchants/{merchant_id}/audit-logs`. | Lược đồ 4 | BR-22 |
| R-N-13 | Ghi nhật ký mọi phát hiện, hành động, quyết định chờ, lần bị chặn quyền, thay đổi vai trò, tài khoản, cấu hình, đồng ý. | Mỗi bản ghi gắn dòng gốc, người thực hiện, thời điểm, phiên bản luật và phiên bản cấu hình. Tối thiểu các loại hành động tại bảng 2.2. | Lược đồ 4 | BR-22, BR-31, BR-29 |
| R-N-14 | Đồng ý theo từng mục đích: một màn hình đồng ý ở lần dùng đầu (SC-6); ba mục đích, mỗi mục một công tắc, lưu riêng theo mục đích, rút lại được; mặc định tắt; mọi thay đổi ghi nhật ký. | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) thực hiện tại SC-6 (UC-11) ở lần dùng đầu. Ba mục đích: (a) "Xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che", mã triển khai `ai_explanation`, cần bật để dùng tính năng AI; (b) MĐ1 "Chia sẻ bản tóm tắt với VPBank", mã đặc tả `share_with_vpbank`, mã triển khai `vpbank_sharing`, tùy chọn (F-14, phạm vi RM); (c) MĐ2 "Dùng doanh thu đã xác minh cho tín dụng", mã đặc tả `verified_revenue_other_purpose`, tùy chọn, lộ trình (chưa có trong mã nguồn; trong MVP chỉ ghi nhận đồng ý, chưa có tính năng tín dụng, F-18 là P2). Mỗi cặp `(merchant_id, purpose_code)` có trạng thái `false` khi chưa có bản ghi. Mỗi thay đổi tạo bản ghi đồng ý mới và một dòng nhật ký. Nút [Đồng ý tất cả] bật cả ba mục đích nhưng vẫn lưu riêng từng mục đích. Dịch vụ đối soát bằng luật không phụ thuộc mục đích tùy chọn. API: `GET /api/merchants/{merchant_id}/consent` (đã có mã nguồn); `PUT /api/merchants/{merchant_id}/consent` (hợp đồng v0.2, cập nhật từng phần, thân `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`, bỏ trống cả hai trường → 422 `VALIDATION_ERROR`). | Lược đồ 5 | BR-29 |
| R-N-15 | Backend chặn mọi chia sẻ hoặc sử dụng dữ liệu khi đồng ý của đúng mục đích đang tắt; tính năng AI chỉ chạy khi mục đích AI đang bật. | Mọi lần gọi tính năng AI (`POST /api/orders/{order_id}/explain`, `POST /api/orders/{order_id}/draft` và các API AI khác): kiểm `ai_explanation = true` trước khi gọi AI; nếu `false` → 403, mã `CONSENT_REQUIRED`; nếu bị thu hồi trước hoặc giữa lúc gọi AI → hủy kết quả, 403 `CONSENT_REVOKED`. Số liệu của luật vẫn hiển thị đầy đủ. Trước mọi API gửi bản tóm tắt cho VPBank (`POST /api/merchants/{merchant_id}/vpbank-summary/send`): `vpbank_sharing = true`; nếu `false` → 403, mã `CONSENT_REQUIRED`, `details.purpose_code = "vpbank_sharing"`; ghi nhật ký lần bị chặn. Trước mọi việc dùng doanh thu đã xác minh cho tín dụng: kiểm tra lại đồng ý `verified_revenue_other_purpose` ngay tại thời điểm dùng; nếu tắt → 403, mã `CONSENT_REQUIRED`, `details.purpose_code = "verified_revenue_other_purpose"`; ghi nhật ký lần bị chặn. Đọc đồng ý từ DB ở mỗi lần kiểm, không lưu đệm; đọc lỗi coi như tắt. | Lược đồ 5 | BR-29 |
| R-N-16 | Thu hồi đồng ý có hiệu lực ngay theo từng mục đích. | Trong cùng giao dịch thu hồi: cập nhật mục đích đó về `false`; ghi nhật ký. Với `ai_explanation`: AI dừng; lần gọi AI kế tiếp trả 403 `CONSENT_REQUIRED`; lời gọi AI đang chạy bị hủy kết quả, không lưu `ai_analyses`, trả 403 `CONSENT_REVOKED`; số liệu của luật vẫn hiển thị đầy đủ. Với MĐ1: ẩn cửa hàng khỏi RM, RM không thấy cửa hàng và không gửi được bản tóm tắt, đánh dấu `invalid_for_rm` mọi bản đệm AI của cửa hàng. Với MĐ2: chặn mọi yêu cầu dùng doanh thu đã xác minh cho tín dụng từ yêu cầu kế tiếp. Hủy bản tóm tắt phía VPBank: Cần xác nhận (GA-14; bên xác nhận: VPBank). | Lược đồ 5 | BR-29 |
| R-N-17 | Phạm vi RM là cửa hàng được phân công và đang bật đồng ý mục đích chia sẻ với VPBank. | `scope_RM = assigned_merchants ∩ merchants_with_consent_on(vpbank_sharing)` (mã đặc tả cũ: `share_with_vpbank`). Mỗi yêu cầu của RM kiểm lại điều kiện này; thu hồi MĐ1 thì cửa hàng rời danh sách ngay ở lần tải lại hoặc yêu cầu kế tiếp; tắt MĐ1 thì RM không thấy cửa hàng và không gửi được bản tóm tắt. | Lược đồ 5 | BR-26, BR-29, BR-33 |
| R-N-18 | C1–C6 là dữ liệu cấu hình đọc tại thời điểm chạy; không gắn cứng theo mã đơn. | Tra C3 theo `(action_type, amount_vnd, changes_books)` để lấy số cấp và vai trò từng cấp. C1 cố định, không sửa. | C1–C6 | BR-31 |
| R-N-19 | Kiểm hợp lệ cấu hình trước khi lưu tại SC-13. | Điều kiện tại bảng 2.3; vi phạm → 422 kèm lý do. `P-05` chỉ đọc; tham số lấy từ đề bài không sửa. | C3, C4, C6 | BR-21, BR-31, BR-34 |
| R-N-20 | Mỗi lần lưu cấu hình tạo phiên bản mới; phiên bản trước được giữ. | `version_new = version_old + 1`; ghi `audit_log` kèm phiên bản cũ, mới. Hồ sơ đã vào "Chờ duyệt" tiếp tục theo phiên bản C3 tại thời điểm vào trạng thái đó (GA-22). | C3–C6 | BR-31, BR-34 |
| R-N-21 | Vai trò cửa hàng tạo từ Q1–Q5; vai trò ngân hàng định sẵn, không sửa. | `permissions ⊆ {Q1,Q2,Q3,Q4,Q5}`, khác rỗng. Tên vai trò duy nhất trong một cửa hàng. Vai trò RM và Tuân thủ không sửa, không xóa, không gán thêm quyền. Tài khoản chỉ gán vai trò thuộc cửa hàng của tài khoản. | C2 | BR-33, BR-34 |
| R-N-22 | Phân công vai trò phụ trách theo mã nguyên nhân. | `reason_code → default_owner → responsible_role`; nhóm việc giữ nguyên làm nhãn. Vai trò phụ trách phải là vai trò cửa hàng thuộc C2. | C5 | BR-15, BR-31 |
| R-N-23 | Chứng từ bắt buộc khi đóng hồ sơ theo C4. | Hệ thống kiểm danh sách chứng từ bắt buộc theo cách xử lý; thiếu → chặn đóng, HTTP 422, mã `BUSINESS_RULE_VIOLATION`, `details.reason = "EVIDENCE_REQUIRED"`. Không có đường tự đóng. | C4 | BR-16, BR-31 |
| R-N-24 | Xác nhận "chờ" với khoản IN_TRANSIT nằm ngoài ma trận. | 1 tài khoản có Q3 xác nhận; ghi nhật ký tên tài khoản và thời điểm. Không phải duyệt. | C2 | BR-33, BRD 10.5.4 |
| R-N-25 | Năm luật cứng không cấu hình. | (1) AI không duyệt, không gửi, không gọi API ghi; mọi hành động thực thi có người duyệt có tên, danh tính từ roster demo (MVP) hoặc phiên (lộ trình). (2) Các cấp của cùng hồ sơ do các tài khoản khác nhau thực hiện; trùng người duyệt → 403 `DUPLICATE_APPROVER`. (3) Hồ sơ cần từ hai cấp: tài khoản đã lập hoặc sửa nháp không duyệt cấp cuối; người nộp tự duyệt → 403 `SELF_APPROVAL_FORBIDDEN`. (4) Mọi thao tác ghi nhật ký kiểm toán, chỉ ghi thêm. (5) Không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N", hiển thị trạng thái đó và vẫn nằm trong danh sách việc. | C2, C3 | BR-21, BR-33 |
| R-N-26 | Tham số dùng từ C6; mức sàn do ngân hàng đặt. | Đọc `param_code = P-xx`; `P-05` là mức sàn, chỉ đọc với cửa hàng; `P-12` mô tả ma trận hai tầng và luật cứng 1–5. | C6 | BR-31 |
| R-N-27 | Tách dữ liệu theo cửa hàng ở mọi truy vấn. | Mọi truy vấn đọc và ghi có điều kiện `merchant_id` của danh tính đang thao tác (roster demo ở MVP, phiên ở lộ trình); truy cập dữ liệu cửa hàng khác → 404 `NOT_FOUND` (không tiết lộ tài nguyên có tồn tại hay không), ghi nhật ký. | C2 | BR-30 |

### 2.1 Bảng che dữ liệu (R-N-06, R-N-07)

| Trường | Quy tắc che | Kết quả trong prompt, log, màn hình RM, video | Áp dụng |
|---|---|---|---|
| Tên người mua, kể cả viết hoa không dấu | Nhận diện theo trường `buyer_name` và mẫu họ tên; thay toàn bộ | `[TÊN_NGƯỜI_MUA]` | Prompt, log, màn hình, video, hồ sơ gửi bên thứ ba |
| Tên người mua viết không dấu | Cùng quy tắc, bỏ dấu trước khi so mẫu | `[TÊN_NGƯỜI_MUA]` | Như trên |
| Số điện thoại | Mọi chuỗi số dạng số điện thoại Việt Nam | `[SĐT]` | Như trên |
| Email | Mọi chuỗi dạng địa chỉ email | `[EMAIL]` | Như trên |
| Tên tài khoản cá nhân | Nhận diện trường tài khoản cá nhân của người mua | `[TÊN_TK]` | Như trên |
| Số tài khoản cá nhân | Giữ 4 số cuối, che phần trước | `****1234` | Như trên |
| Địa chỉ | Chỉ giữ tỉnh thành | `[TỈNH_THÀNH]` | Như trên |
| Văn bản tự do: mô tả, ghi chú, lý do | Loại bỏ hoàn toàn, không gửi AI | Không có trường trong đầu vào AI | Prompt, AI |
| Mã đơn, mã cửa hàng, mã nguyên nhân, số tiền, ngày | Không che | Giữ nguyên | Prompt, log, màn hình |

### 2.2 Loại hành động bắt buộc ghi nhật ký (R-N-13)

| Nhóm | Hành động | Dữ liệu bắt buộc |
|---|---|---|
| Phát hiện | Luật xác định ngoại lệ; gán mã nguyên nhân | `source_row_ref`, `case_id`, `rule_version`, `decision` |
| Đề xuất | AI soạn nháp; người có Q2 sửa nháp; chặn nháp do lệch số | `case_id`, `flow`, `rule_version`, `ai_status`, `mismatch_fields` |
| Duyệt | Duyệt một cấp; từ chối kèm lý do; gửi; dừng ở "Chờ duyệt cấp N" | `case_id`, cấp, `config_version`, người thực hiện |
| Theo dõi | Ghi nhận "Hãng đã phản hồi"; xác nhận "chờ" với IN_TRANSIT; tính lại "còn thiếu" | `case_id`, `source_row_ref`, người thực hiện |
| Đóng | Xác nhận "Chờ xác nhận đóng" → "Đã đóng"; chặn đóng thiếu chứng từ | `case_id`, danh sách chứng từ, người thực hiện |
| Quyền | Lần bị chặn quyền ở API ghi; đổi vai trò; đổi gán tài khoản | `actor_id`, quyền thiếu, đối tượng, kết quả |
| Cấu hình | Lưu C3–C6; từ chối lưu do nới lỏng mức sàn hoặc thiếu Q3 | bảng, phiên bản cũ, phiên bản mới, lý do |
| Đồng ý | Bật; thu hồi (mục đích AI, MĐ1, MĐ2); lần chia sẻ hoặc sử dụng bị chặn | `purpose_code` (`ai_explanation`, MĐ1 `vpbank_sharing`, MĐ2 `verified_revenue_other_purpose`), trạng thái cũ, trạng thái mới, hiệu lực |
| AI | Gọi AI; gọi AI bị chặn do thiếu hoặc thu hồi đồng ý; AI lỗi hoặc quá thời gian; tài khoản AI gọi API ghi | `flow`, `actor_type`, `status`, `masked_input_hash` |

### 2.3 Điều kiện kiểm hợp lệ khi lưu cấu hình (R-N-19)

| Mã | Điều kiện | Áp dụng | Khi vi phạm | BR |
|---|---|---|---|---|
| V-01 | Ma trận tầng cửa hàng không nới lỏng hơn mức sàn ở bất kỳ điều kiện nào: ngưỡng tiền của cửa hàng ≤ ngưỡng sàn; số cấp của cửa hàng ≥ số cấp sàn; không bỏ dòng thay đổi sổ sách. | C3 | 422, mã `BUSINESS_RULE_VIOLATION`, `details.reason = "MATRIX_LOOSER_THAN_FLOOR"`, thông báo "nới lỏng hơn mức sàn" | BR-21, BR-34 |
| V-02 | Vai trò được chỉ định cho một cấp phải có Q3. | C3 | 422, mã `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_WITHOUT_Q3"` | BR-21 |
| V-03 | Vai trò phía ngân hàng và bảng C1 không sửa từ phía cửa hàng. | C1, C2 | 403, mã `ROLE_FORBIDDEN`, `details.reason = "BANK_ROLE_IMMUTABLE"` | BR-33, BR-34 |
| V-04 | Mỗi lần lưu tạo phiên bản mới; phiên bản trước được giữ để đối chiếu. | C3–C6 | Luôn áp dụng | BR-31, BR-34 |
| V-05 | Hồ sơ đã vào "Chờ duyệt" tiếp tục theo phiên bản ma trận tại thời điểm vào trạng thái đó (GA-22). | C3, hồ sơ | Luôn áp dụng | BR-34 |
| V-06 | C4 chỉ được thêm yêu cầu, không bớt chứng từ của bộ mẫu. | C4 | 422, mã `BUSINESS_RULE_VIOLATION`, `details.reason = "EVIDENCE_RULE_RELAXED"` | BR-34 |
| V-07 | Không sửa `P-05` (mức sàn) và tham số lấy từ đề bài. | C6 | 403, mã `ROLE_FORBIDDEN`, `details.reason = "PARAMETER_READ_ONLY"` | BR-31 |

## 3. Lược đồ sáu bảng cấu hình C1–C6

Mọi bảng có cột `version` kiểu số nguyên, tăng 1 mỗi lần lưu; phiên bản cũ được giữ. P0 đọc bộ mẫu; P1 sửa qua SC-12, SC-13.

### 3.1 C1 – Quyền

| Trường | Kiểu | Ràng buộc hợp lệ |
|---|---|---|
| `permission_code` | CHAR(2) | Khóa chính; chỉ nhận `Q1`, `Q2`, `Q3`, `Q4`, `Q5` |
| `name` | NVARCHAR(50) | Không rỗng; duy nhất |
| `allows` | NVARCHAR(255) | Mô tả thao tác được phép |
| `version` | INT | ≥ 1; C1 không sửa nên không đổi |

Bộ mẫu: Q1 Xem; Q2 Sửa nháp và nhập liệu; Q3 Duyệt và gửi; Q4 Đóng hồ sơ; Q5 Quản trị. Q2 gồm sửa nội dung nháp do AI soạn, tạo nháp thủ công, nạp dữ liệu, chạy lại đối soát, ghi nhận "Hãng đã phản hồi". Q5 gồm quản lý vai trò, tài khoản, cấu hình trong giới hạn mức sàn; bật, thu hồi đồng ý ba mục đích tại SC-6; gửi bản tóm tắt cho VPBank (khi đồng ý `vpbank_sharing` đang bật; xem trước bản tóm tắt do người có Q1).

### 3.2 C2 – Vai trò và gán tài khoản

Bảng `role`:

| Trường | Kiểu | Ràng buộc hợp lệ |
|---|---|---|
| `role_id` | VARCHAR(32) | Khóa chính |
| `merchant_id` | VARCHAR(16) | NULL với vai trò ngân hàng; bắt buộc với vai trò cửa hàng |
| `name` | NVARCHAR(50) | Không rỗng; duy nhất trong cùng `merchant_id` |
| `role_type` | ENUM | `store` hoặc `bank` |
| `permission_codes` | JSON | Tập con khác rỗng của C1; với `bank` do hệ thống định sẵn |
| `version` | INT | ≥ 1 |
| `status` | ENUM | `active`, `inactive` |

Bảng `account_assignment`:

| Trường | Kiểu | Ràng buộc hợp lệ |
|---|---|---|
| `account_id` | VARCHAR(32) | Khóa chính cùng `merchant_id` |
| `merchant_id` | VARCHAR(16) | Khóa ngoại cửa hàng |
| `role_ids` | JSON | Danh sách vai trò thuộc cùng cửa hàng; cho phép nhiều vai trò |
| `version` | INT | ≥ 1 |
| `status` | ENUM | `active`, `inactive` |

Bộ mẫu vai trò cửa hàng: Kế toán (Q1, Q2); Quản lý (Q1, Q3, Q4); Chủ cửa hàng (Q1, Q2, Q3, Q4, Q5). Vai trò ngân hàng: RM (chỉ đọc phạm vi R-N-04, R-N-17), Tuân thủ (chỉ đọc SC-14 và cờ tín hiệu). Hợp quyền tính theo R-N-02.

**Ánh xạ vai trò triển khai MVP (quyết định 19/12/2026):**

| Vai trò triển khai | Vai trò nghiệp vụ | Quyền | Ghi chú |
|---|---|---|---|
| `SUBMITTER` | Kế toán | Q1, Q2 | Người nộp; sửa nháp, chạy lại đối soát |
| `APPROVER_L1` | Quản lý | Q1, Q3, Q4 | Người duyệt cấp 1 |
| `APPROVER_L2` | Chủ cửa hàng | Q1, Q2, Q3, Q4, Q5 | Người duyệt cấp 2; thực hiện đồng ý tại SC-6 |
| — | RM, Tuân thủ | Chỉ xem | Chưa có tài khoản demo (P1) |

MVP xác định danh tính bằng tài khoản demo qua header `X-Demo-Actor-Id`, `X-Demo-Role` và `GET /api/demo-actors` (roster gồm `actor_id`, `display_name`, `role`, `merchant_id`). Đăng nhập thật (`POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session`) thuộc lộ trình. Bộ mẫu Q1–Q5 và năm vai trò giữ nguyên; bảng ánh xạ chỉ dùng cho triển khai MVP.

### 3.3 C3 – Ma trận phê duyệt

| Trường | Kiểu | Ràng buộc hợp lệ |
|---|---|---|
| `row_id` | VARCHAR(32) | Khóa chính |
| `layer` | ENUM | `floor` hoặc `store` |
| `action_type` | ENUM | `collect_claim` gửi khiếu nại, đòi tiền; `refund_customer` hoàn tiền cho khách; `adjust_books` chỉnh sổ; `write_off` xóa nợ; `confirm_wait` xác nhận chờ IN_TRANSIT; `send_vpbank_summary` gửi bản tóm tắt cho VPBank. Cần xác nhận: mã loại hành động dùng chung với M3, M4 (bên xác nhận: nhóm phát triển) |
| `threshold_vnd` | BIGINT | Số nguyên VND, ≥ 0; dòng "mọi mức tiền" dùng `null` |
| `changes_books` | BOOLEAN | Có hoặc không thay đổi sổ sách |
| `levels` | TINYINT | Số cấp ≥ 1 với `floor`; ≥ số cấp sàn với `store`; MVP chỉ nhận 1 hoặc 2, lớn hơn 2 trả 422 `BUSINESS_RULE_VIOLATION` (cấp 3 trở lên thuộc lộ trình) |
| `level_roles` | JSON | Mảng độ dài `levels`, mỗi phần tử là `role_id`; vai trò phải có Q3 |
| `effective_from` | DATE | Ngày hiệu lực |
| `version` | INT | ≥ 1 |
| `status` | ENUM | `active`, `inactive` |

Quy tắc tra ma trận: lọc dòng `active` của tầng `store` theo `action_type`, `changes_books`, `amount_vnd ≤ threshold_vnd` (hoặc `threshold_vnd = null`); không có dòng phù hợp thì trả 422 `BUSINESS_RULE_VIOLATION`, hồ sơ không vào "Chờ duyệt" (M4/01 mục 6), vì dòng tầng `floor` không khai vai trò từng cấp. `confirm_wait` và `send_vpbank_summary` nằm ngoài ma trận: `confirm_wait` do 1 tài khoản có Q3 xác nhận; `send_vpbank_summary` do người có Q5 thực hiện khi đồng ý `vpbank_sharing` đang bật, xem trước bản tóm tắt do người có Q1.

**Bộ mẫu P0 tầng sàn (ngân hàng đặt, chỉ đọc):**

| Điều kiện | Loại hành động | Ngưỡng tiền | Thay đổi sổ sách | Số cấp tối thiểu | Vai trò mỗi cấp |
|---|---|---|---|---|---|
| Hành động thực thi ≤ 1.000.000đ, không thay đổi sổ sách | `collect_claim` | 1.000.000 | Không | 1 | Theo bảng cửa hàng |
| Hành động thực thi > 1.000.000đ | `collect_claim` | vô hạn | Không | 2 | Theo bảng cửa hàng |
| Mọi thay đổi sổ sách, mọi mức tiền | `refund_customer` | mọi mức | Có | 2 | Theo bảng cửa hàng |
| Mọi thay đổi sổ sách, mọi mức tiền | `adjust_books` | mọi mức | Có | 2 | Theo bảng cửa hàng |
| Mọi thay đổi sổ sách, kể cả xóa nợ, mọi mức tiền | `write_off` | mọi mức | Có | 2 | Theo bảng cửa hàng |
| Xác nhận "chờ" với khoản IN_TRANSIT | `confirm_wait` | — | Không | Ngoài ma trận | 1 người có Q3 xác nhận, không phải duyệt |
| Gửi bản tóm tắt cho VPBank (P1) | `send_vpbank_summary` | — | Không | Ngoài ma trận | Người có Q5, đồng ý `vpbank_sharing` đang bật; xem trước: Q1 |

**Mức sàn theo hành động tại BRD 10.4:**

| Hành động (gửi cho) | Mã nguyên nhân | Sửa sổ | Số cấp duyệt (mức sàn) |
|---|---|---|---|
| Khớp; không mở hồ sơ | `NONE` | Không | 0 |
| Theo dõi, chưa truy thu; một người có Q3 xác nhận "chờ đến ngày X" | `IN_TRANSIT` | Không | 0 duyệt; 1 người có Q3 xác nhận "chờ" |
| Hoàn hoặc hủy một giao dịch, hạch toán khoản phải trả (cổng thanh toán) | `DUPLICATE_CAPTURE` | Có | 2 |
| Hoàn tiền cho khách; phí cổng có thể không được trả lại (cổng thanh toán) | `CANCEL_NOT_REFUNDED` | Có | 2 |
| Đối soát vận đơn, yêu cầu bảng kê nộp tiền; số truy là tiền COD sau phí hãng (hãng vận chuyển) | `COD_NOT_REMITTED` | Không | 1; 2 nếu vượt P-05 |
| Mở tra soát, theo dõi đến khi tiền về hoặc có biên bản nợ (nhà cung cấp) | `SETTLEMENT_LATE` | Không | 1; 2 nếu vượt P-05 |
| Bổ sung chứng từ theo lý do giữ tiền, theo dõi ngày nhả (nhà cung cấp) | `PROVIDER_HOLD` | Không | 1; 2 nếu vượt P-05 |
| Khiếu nại kèm mốc giờ giao hàng, yêu cầu hoàn phạt (sàn) | `PAYOUT_NETTING` | Không (có nếu ghi nhận chi phí khi bị từ chối) | 1; 2 nếu vượt P-05 hoặc sửa sổ |
| Tách phần phí đúng hợp đồng và phần vượt; khiếu nại phần vượt | `FEE_OVERCHARGE` | Không | 1; 2 nếu vượt P-05 |
| Yêu cầu trả bổ sung đúng phí vận chuyển đã thu | `SHIPPING_OMITTED` | Không | 1; 2 nếu vượt P-05 |
| Công nợ khách: thu nốt phần thiếu, hoặc xuất điều chỉnh nếu chấp nhận giảm giá | `PARTIAL_PAYMENT` | Có nếu điều chỉnh | 1; 2 nếu điều chỉnh sổ hoặc vượt P-05 |
| Đối chiếu nhật ký máy với cổng; thu lại khách hoặc ghi nhận thất thoát | `FALSE_PAYMENT_SUCCESS` | Có nếu ghi nhận thất thoát | 1; 2 nếu ghi nhận thất thoát hoặc vượt P-05 |
| Lập hồ sơ giao hàng và hóa đơn, khiếu nại trong hạn phản hồi, dự phòng số tiền đã bị trừ (ngân hàng nhận thanh toán, mạng thẻ) | `CHARGEBACK` | Có (dự phòng) | 2 |
| Khớp theo số tiền, thời điểm, tên người chuyển (P-17); cấn công nợ; không thu khách lần hai | `TRANSFER_UNMATCHED` | Có | 2 |
| Sửa liên kết theo mã tham chiếu của cổng, mở lại công nợ đúng đơn chưa được trả | `ORDER_MAPPING_ERROR` | Có | 2 |
| Hạch toán phí theo đợt quyết toán, cấn công nợ; không khiếu nại | `FEE_NOT_ACCRUED` | Có | 2 |
| Hạch toán hoa hồng theo dòng quyết toán, đóng công nợ | `COMMISSION_NOT_ACCRUED` | Có | 2 |
| Hạch toán khoản khấu trừ theo dòng quyết toán (biểu trong dữ liệu là giả lập) | `WITHHOLDING_NOT_ACCRUED` | Có | 2 |
| Ghi nhận doanh thu trợ giá sàn, kết chuyển khoản thừa | `PLATFORM_SUBSIDY_MISSING` | Có | 2 |
| Ghi nhận hoàn tiền, giảm doanh thu và VAT, đối chiếu phần phí không được hoàn | `REFUND_NOT_SYNCED` | Có | 2 |
| Cập nhật biểu phí nội bộ từ 15/10/2026, hạch toán phần chênh; không khiếu nại MoMo | `STALE_FEE_SCHEDULE` | Có | 2 |
| Truy ca thu ngân, bồi hoàn hoặc ghi nhận thiếu quỹ; trong MVP chỉ hiện chênh két, nhãn "chưa đối soát" | `CASH_DRAWER_SHORT` | Không (trong MVP) | 0 trong MVP |

**Bộ mẫu P0 tầng cửa hàng (chỉ được chặt hơn mức sàn):**

| Điều kiện | Loại hành động | Ngưỡng tiền | Thay đổi sổ sách | Số cấp | Vai trò cấp 1 | Vai trò cấp 2 |
|---|---|---|---|---|---|---|
| Hành động thực thi ≤ 1.000.000đ, không thay đổi sổ sách | `collect_claim` | 1.000.000 | Không | 1 | Quản lý | – |
| Hành động thực thi > 1.000.000đ | `collect_claim` | vô hạn | Không | 2 | Quản lý | Chủ cửa hàng |
| Hoàn tiền cho khách, mọi mức tiền | `refund_customer` | mọi mức | Có | 2 | Quản lý | Chủ cửa hàng |
| Chỉnh sổ, mọi mức tiền | `adjust_books` | mọi mức | Có | 2 | Quản lý | Chủ cửa hàng |
| Xóa nợ, mọi mức tiền | `write_off` | mọi mức | Có | 2 | Quản lý | Chủ cửa hàng |
| Xác nhận "chờ" với khoản IN_TRANSIT | `confirm_wait` | — | Không | Ngoài ma trận | 1 người có Q3 | – |
| Gửi bản tóm tắt cho VPBank (P1) | `send_vpbank_summary` | — | Không | Ngoài ma trận | Người có Q5, đồng ý `vpbank_sharing` đang bật; xem trước: Q1 | – |

Áp dụng cho bốn tình huống demo: ORD-00047 đòi 418.460đ, không thay đổi sổ sách → 1 cấp, Quản lý duyệt và gửi; ORD-00373 hoàn 931.000đ, có thay đổi sổ sách → 2 cấp, Quản lý cấp 1, Chủ cửa hàng cấp 2 và gửi; ORD-02186 IN_TRANSIT → 0 cấp, 1 người có Q3 xác nhận "chờ"; ORD-01646 đòi 2.483.020đ (> 1.000.000đ) → 2 cấp, cửa hàng một tài khoản chỉ duyệt được cấp 1, hồ sơ dừng ở "Chờ duyệt cấp 2".

### 3.4 C4 – Chứng từ khi đóng

| Trường | Kiểu | Ràng buộc hợp lệ |
|---|---|---|
| `rule_id` | VARCHAR(32) | Khóa chính |
| `handling_type` | ENUM | `paid_in_full`, `write_off`, `refund_customer`, `adjust_books` |
| `required_documents` | JSON | Mảng loại chứng từ bắt buộc, không rỗng |
| `version` | INT | ≥ 1 |

Bộ mẫu P0:

| Cách xử lý | Loại chứng từ bắt buộc | Ghi chú |
|---|---|---|
| Tiền về đủ (`paid_in_full`) | Dòng sao kê khớp | Hệ thống tự gắn |
| Xóa nợ (`write_off`) | Quyết định đã duyệt; phản hồi của bên giữ tiền | Hai chứng từ |
| Hoàn tiền cho khách (`refund_customer`) | Chứng từ hoàn tiền; quyết định đã duyệt | Hai chứng từ |
| Chỉnh sổ (`adjust_books`) | Bút toán đã ghi khớp (dòng `gl_journal` mới); quyết định đã duyệt | Hai chứng từ |

P1: người có Q5 chỉ được thêm yêu cầu, không bớt chứng từ của bộ mẫu (V-06). Cần xác nhận: các cách xử lý khác ngoài bốn dòng trên (bên xác nhận: nhóm sản phẩm, M3).

### 3.5 C5 – Mã nguyên nhân → vai trò phụ trách

| Trường | Kiểu | Ràng buộc hợp lệ |
|---|---|---|
| `reason_code` | VARCHAR(40) | Khóa chính; mã nguyên nhân của M2 |
| `reason_name` | NVARCHAR(100) | Không rỗng |
| `default_owner` | ENUM | `carrier_ops`, `payment_ops`, `marketplace_ops`, `bank_recon`, `merchant_finance`, `store_ops` |
| `responsible_role_id` | VARCHAR(32) | Vai trò cửa hàng trong C2; không nhận vai trò ngân hàng |
| `version` | INT | ≥ 1 |

Bộ mẫu nhóm việc (`default_owner`) → vai trò phụ trách:

| Nhóm việc `default_owner` | Vai trò phụ trách |
|---|---|
| `carrier_ops` | Kế toán |
| `payment_ops` | Kế toán |
| `marketplace_ops` | Kế toán |
| `bank_recon` | Kế toán |
| `merchant_finance` | Kế toán |
| `store_ops` | Quản lý |

Bộ mẫu P0 gồm 22 dòng mã nguyên nhân theo BRD v1.1 mục 10.4 (`root_causes.csv`). `NONE` và `IN_TRANSIT` không mở hồ sơ: nhóm việc và vai trò phụ trách là `–`. Nhóm việc giữ làm nhãn; vai trò phụ trách lấy theo quy tắc C5 ở bảng trên.

| STT | Mã nguyên nhân | loss_stage | Nhóm việc `default_owner` | Vai trò phụ trách |
|---|---|---|---|---|
| 1 | `NONE` | `none` | – | – |
| 2 | `IN_TRANSIT` | `in_transit` | – | – |
| 3 | `DUPLICATE_CAPTURE` | `excess` | `payment_ops` | Kế toán |
| 4 | `CANCEL_NOT_REFUNDED` | `excess` | `merchant_finance` | Kế toán |
| 5 | `COD_NOT_REMITTED` | `at_risk` | `carrier_ops` | Kế toán |
| 6 | `SETTLEMENT_LATE` | `at_risk` | `payment_ops` | Kế toán |
| 7 | `PROVIDER_HOLD` | `at_risk` | `payment_ops` | Kế toán |
| 8 | `PAYOUT_NETTING` | `at_risk` | `marketplace_ops` | Kế toán |
| 9 | `FEE_OVERCHARGE` | `at_risk` | `payment_ops` | Kế toán |
| 10 | `SHIPPING_OMITTED` | `at_risk` | `payment_ops` | Kế toán |
| 11 | `PARTIAL_PAYMENT` | `at_risk` | `merchant_finance` | Kế toán |
| 12 | `FALSE_PAYMENT_SUCCESS` | `at_risk` | `payment_ops` | Kế toán |
| 13 | `CHARGEBACK` | `realized` | `payment_ops` | Kế toán |
| 14 | `TRANSFER_UNMATCHED` | `unapplied` | `bank_recon` | Kế toán |
| 15 | `ORDER_MAPPING_ERROR` | `allocation` | `payment_ops` | Kế toán |
| 16 | `FEE_NOT_ACCRUED` | `accounting` | `merchant_finance` | Kế toán |
| 17 | `COMMISSION_NOT_ACCRUED` | `accounting` | `merchant_finance` | Kế toán |
| 18 | `WITHHOLDING_NOT_ACCRUED` | `accounting` | `merchant_finance` | Kế toán |
| 19 | `PLATFORM_SUBSIDY_MISSING` | `accounting` | `merchant_finance` | Kế toán |
| 20 | `REFUND_NOT_SYNCED` | `accounting` | `merchant_finance` | Kế toán |
| 21 | `STALE_FEE_SCHEDULE` | `accounting` | `merchant_finance` | Kế toán |
| 22 | `CASH_DRAWER_SHORT` | `realized` | `store_ops` | Quản lý |

Nguồn: BRD v1.1 mục 10.4 (cột mã kèm `loss_stage`, nhóm việc mặc định, hành động mặc định); vai trò phụ trách áp dụng quy tắc C5 tại bảng trên.

### 3.6 C6 – Tham số

| Trường | Kiểu | Ràng buộc hợp lệ |
|---|---|---|
| `param_code` | CHAR(4) | Khóa chính; `P-01` đến `P-18` |
| `value` | VARCHAR(100) | Giá trị theo kiểu của tham số |
| `unit` | VARCHAR(20) | Đơn vị: VND, ngày, %, điểm, giờ |
| `source` | VARCHAR(100) | Nguồn: BRD, đề bài, cấu hình ngân hàng |
| `effective_from` | DATE | Ngày hiệu lực |
| `version` | INT | ≥ 1 |
| `editable` | BOOLEAN | `false` với `P-05` và tham số lấy từ đề bài |

Bộ mẫu P0: danh sách 18 tham số `P-01` đến `P-18` (BRD v1.1 mục 10.2). Bảng dưới giữ đủ 18 dòng; giá trị, đơn vị, nguồn chép theo BRD v1.1 mục 10.2.

| Mã | Giá trị P0 | Đơn vị | Nguồn | Sửa được (P1) |
|---|---|---|---|---|
| P-01 | 02/12/2026 23:59:59 (giờ Việt Nam); chế độ chuẩn chạy tại mốc này; chế độ mô phỏng (F-12) dùng mốc khác và không ghi đè chế độ chuẩn | ngày | Phụ lục A của đề bài | Có |
| P-02 | Thứ Hai đến thứ Sáu, nghỉ 02/09/2026 | ngày | Lịch giả lập của đề bài; triển khai thật dùng lịch nghỉ lễ chính thức | Có |
| P-03 | 1 ngày làm việc | ngày làm việc | Phụ lục A của đề bài | Có |
| P-04 | COD qua GHN, GHTK, J&T 7 / 17h; Shopee 2 / 17h; TikTok Shop 3 / 17h; Lazada 2 / 17h; OnePay (thẻ) 2 / 17h; MoMo, ZaloPay (ví), VNPAY (QR cổng), VietQR 1 / 17h; chuyển khoản ngân hàng 0 / 15h; tiền mặt 0 / 24h; ShopeeFood 1 / 17h; GrabFood 7 / 17h | ngày làm việc / giờ | Bảng sla_policies của Ban tổ chức; triển khai thật dùng chu kỳ trả tiền theo hợp đồng từng bên | Có |
| P-05 | Mức sàn: hành động thực thi trên 1.000.000đ cần 2 cấp; mọi thay đổi sổ sách (kể cả xóa nợ) cần 2 cấp ở mọi mức tiền; còn lại tối thiểu 1 cấp. Ngân hàng đặt; cửa hàng không sửa | VND | Đề bài mục 6.4; A1 | Không |
| P-06 | 0đ sau làm tròn cùng cơ sở tính | VND | Phụ lục A của đề bài làm tròn đến đồng | Có |
| P-07 | 0–7 / 8–30 / trên 30 ngày | ngày | Giả định của nhóm | Có |
| P-08 | 110 bps lên 150 bps từ 15/10/2026 | bps | Hợp đồng giả lập; minh họa luật theo ngày hiệu lực | Có |
| P-09 | Hạn tranh chấp thẻ do người xử lý nhập theo thông báo của ngân hàng nhận thanh toán hoặc mạng thẻ; hệ thống đếm ngược. Tham khảo: ít nhất 60 ngày yêu cầu tra soát, bên nhận trả lời trong 4 ngày làm việc (TT 15/2024/TT-NHNN, S-19) | ngày | Quy tắc từng mạng thẻ chưa xác nhận (GA-05) | Có |
| P-10 | CS2 (thực thu ÷ phải nhận đã đến hạn): Ổn định từ 98%, Cần theo dõi 95% đến dưới 98%, Cần xử lý dưới 95%. CS3a (đơn thu thừa): 0% là Ổn định, trên 0% là Cần xử lý. CS3b (sai lệch khác): đến 2% Ổn định, trên 2% đến 5% Cần theo dõi, trên 5% Cần xử lý | % | Do nhóm đề xuất, VPBank điều chỉnh (GA-09). Ví dụ: phải nhận 100 triệu, thu 96,8 triệu thì CS2 = 96,8%, mức Cần theo dõi | Có |
| P-11 | Hiệu lực 01/08/2026, chưa VAT: MerchantQR VietQR Pay 0,3%, VietQR Global 0,6%; thẻ ghi nợ nội địa 0,7%; thanh toán trực tuyến thẻ nội địa 0,7% + 1.500đ/giao dịch; thuê SmartPOS 200.000đ/tháng (miễn từ 60 triệu đồng/tháng qua máy), SoftPOS 50.000đ/tháng (miễn từ 100 triệu đồng/tháng) | % ; VND | VPBank (S-20); thời gian tiền về chưa công bố (GA-06) | Có |
| P-12 | Ma trận phê duyệt hai tầng theo mục 10.5: mức sàn P-05; mức của cửa hàng chỉ được chặt hơn (hạ ngưỡng, thêm cấp, thu hẹp vai trò được duyệt); mỗi cấp chỉ định vai trò; người duyệt cấp cuối gửi; luật cứng 1–5 không cấu hình | – | Đề bài mục 6.4; GY-1; A1; bảng C3 | Có (trừ luật cứng) |
| P-13 | Phí so với hợp đồng 15; phí hiệu dụng tuyệt đối 15; tốc độ tiền về 20; tỷ lệ khớp 20; tiền đang rủi ro 15; tuổi nợ 5; mức phụ thuộc bên thứ ba 10 | điểm | Phương pháp của nhóm (GA-17) | Có |
| P-14 | 10 điểm trên thang 100 | điểm | Tránh đổi kênh vì chênh lệch nhỏ | Có |
| P-15 | 3 năm sau vận hành; chiết khấu 12%/năm; 1.760 giờ/FTE-năm; tỷ lệ áp dụng năm 1/2/3 là 20%/50%/80%; đối soát hiện nay khoảng 6 giờ/cửa hàng/tuần | năm; %; giờ | Phụ lục B của đề bài | Có |
| P-16 | Xem Phụ lục B | – | Giả định (GA-01 đến GA-04) | Có |
| P-17 | Từ 1 ngày làm việc trước đến 3 ngày làm việc sau ngày thu dự kiến; số tiền khớp tuyệt đối; từ 2 ứng viên trở lên thì không tự ghép; tên người chuyển chỉ là tín hiệu phụ | ngày làm việc | Phương pháp của nhóm | Có |
| P-18 | Khoản vào từ tài khoản đối ứng thuộc danh sách chủ cửa hàng đã khai; không dựa vào chữ trong nội dung chuyển khoản | – | Phương pháp của nhóm | Có |

Ghi chú: ngưỡng chỉ số CS3a giữ 0% là giá trị cố định của chỉ số sức khỏe dòng tiền, thuộc `P-10`. `P-05` là mức sàn do ngân hàng đặt; `P-12` theo ma trận hai tầng tại mục 10.5.

## 4. Lược đồ bản ghi nhật ký kiểm toán

| Trường | Kiểu | Ràng buộc | Ghi chú |
|---|---|---|---|
| `audit_id` | UUID | Khóa chính | Sinh tăng dần theo thời gian |
| `occurred_at` | TIMESTAMP | Không null, ISO 8601 giờ Việt Nam | Thời điểm hành động |
| `actor_id` | VARCHAR(32) | Không null | Tài khoản thực hiện; `system` với bước tự động |
| `actor_type` | ENUM | `store_user`, `bank_user`, `ai_service`, `system` | |
| `role_ids` | JSON | Có thể rỗng | Vai trò tại thời điểm hành động |
| `merchant_id` | VARCHAR(16) | Không null | Cửa hàng phạm vi |
| `action` | VARCHAR(40) | Không null | Theo bảng 2.2 |
| `object_type` | VARCHAR(30) | Không null | `case`, `order`, `consent`, `config`, `role`, `account`, `ai_result` |
| `object_id` | VARCHAR(40) | Có thể null | Mã đối tượng |
| `case_id` | VARCHAR(30) | Có thể null | Hồ sơ liên quan |
| `source_row_ref` | VARCHAR(64) | Có thể null | Dòng dữ liệu gốc để truy ngược |
| `decision` | VARCHAR(30) | Có thể null | `approved`, `rejected`, `wait`, `blocked`, `saved`, `sent`, `closed` |
| `reason_code` | VARCHAR(40) | Có thể null | Mã nguyên nhân hoặc mã lý do từ chối |
| `rule_version` | VARCHAR(30) | Có thể null | Phiên bản luật đối soát |
| `config_version` | JSON | Có thể rỗng | Phiên bản C1–C6 đang dùng |
| `consent_version` | INT | Có thể null | Phiên bản đồng ý liên quan |
| `detail` | JSON | Chỉ chứa dữ liệu đã che | Không chứa văn bản tự do, tên, số điện thoại, email, địa chỉ đầy đủ, số tài khoản đầy đủ |
| `request_id` | UUID | Không null | Mã yêu cầu để đối chiếu log |
| `prev_hash` | CHAR(64) | Không null | Băm bản ghi liền trước |
| `hash` | CHAR(64) | Không null | Băm nội dung bản ghi và `prev_hash` |
| `version` | INT | Cố định | Luôn 1; bản ghi chỉ ghi thêm, không sửa |

Ràng buộc bổ sung: không có API sửa hoặc xóa; bản ghi chưa che không được ghi; truy vấn theo `case_id`, `actor_id`, `merchant_id`, khoảng thời gian, `action`; mọi lần truy vấn nhật ký của Tuân thủ hoặc người có Q1 không ghi lại vào chính nhật ký nghiệp vụ.

## 5. Lược đồ bản ghi đồng ý

| Trường | Kiểu | Ràng buộc | Ghi chú |
|---|---|---|---|
| `consent_id` | UUID | Khóa chính | Mỗi lần đổi trạng thái tạo một bản ghi |
| `merchant_id` | VARCHAR(16) | Không null | Cửa hàng |
| `purpose_code` | VARCHAR(40) | Không null | Ba mục đích: mục đích AI "Xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che" (mã triển khai `ai_explanation`, bắt buộc để dùng tính năng AI); MĐ1 "Chia sẻ bản tóm tắt với VPBank" (mã đặc tả `share_with_vpbank`, mã triển khai `vpbank_sharing`, tùy chọn, F-14, phạm vi RM); MĐ2 "Dùng doanh thu đã xác minh cho tín dụng" (mã đặc tả `verified_revenue_other_purpose`, tùy chọn, lộ trình, chưa có trong mã nguồn; trong MVP chỉ ghi nhận đồng ý; chưa có tính năng tín dụng) |
| `purpose_name` | NVARCHAR(100) | Không null | Tên mục đích theo `purpose_code` |
| `status` | ENUM | `on`, `off` | Mặc định `off` (API trả `false`) khi chưa có bản ghi |
| `changed_by` | VARCHAR(32) | Không null | Tài khoản có Q5 (vai trò triển khai `APPROVER_L2`) |
| `changed_at` | TIMESTAMP | Không null, ISO 8601 giờ Việt Nam | |
| `reason` | NVARCHAR(255) | Có thể null; không đưa vào AI | Lý do bật hoặc thu hồi |
| `effective_at` | TIMESTAMP | Không null | Bằng `changed_at` |
| `version` | INT | Tăng 1 mỗi thay đổi của cặp `(merchant_id, purpose_code)` | |
| `revoked_at` | TIMESTAMP | Có khi `status = off` do thu hồi | |
| `audit_id` | UUID | Không null | Dòng nhật ký tương ứng |
| `invalidated_ai_results` | JSON | Có khi thu hồi | Danh sách khóa bản đệm AI bị vô hiệu hóa cho RM |

API đồng ý trong MVP: `GET /api/merchants/{merchant_id}/consent` (đã có mã nguồn) và `PUT /api/merchants/{merchant_id}/consent` (hợp đồng v0.2; cập nhật từng phần; thân `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`; bắt buộc có ít nhất một trường, sai kiểu hoặc rỗng → 422 `VALIDATION_ERROR`). Phản hồi gồm `merchant_id`, `vpbank_sharing`, `ai_explanation`, `updated_at`, `updated_by`. Chưa có bản ghi → cả hai mục đích `false`, `updated_at = null`, `updated_by = null`; không trả 404. Mục đích `ai_explanation` mặc định `false`, cần bật để dùng tính năng AI; dịch vụ đối soát bằng luật không phụ thuộc mục đích tùy chọn. MĐ2 `verified_revenue_other_purpose` chưa có trong mã nguồn (lộ trình); kiểm tra lại đồng ý ngay tại thời điểm dùng cho tín dụng. Đọc đồng ý từ DB ở mỗi lần kiểm, không lưu đệm; đọc lỗi coi như tắt. Thu hồi `true → false` có hiệu lực ngay.

## 6. Dữ liệu vào và dữ liệu ra

### 6.1 Dữ liệu vào

| Nhóm | Trường | Kiểu | Bắt buộc | Nguồn | Ghi chú |
|---|---|---|---|---|---|
| Danh tính demo | `X-Demo-Actor-Id`, `X-Demo-Role` | Chuỗi | Có trong MVP | Header yêu cầu | Đối chiếu `GET /api/demo-actors`; thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster → 401 `ACTOR_REQUIRED`; `X-Demo-Role` thiếu hoặc không khớp → 403 `ROLE_FORBIDDEN` |
| Phiên | `session_id` | UUID | Lộ trình | Hệ thống | Đăng nhập thật qua `POST /api/auth/login`; MVP không dùng |
| Phiên | `user_id` | VARCHAR(32) | Có | Roster demo hoặc phiên | Danh tính tài khoản |
| Phiên | `merchant_id` | VARCHAR(16) | Có | Roster demo hoặc phiên | Phạm vi cửa hàng |
| Phiên | `role_ids` | JSON | Có | C2, roster demo | Vai trò được gán |
| Phiên | `actor_type` | ENUM | Có | Hệ thống | `store_user`, `bank_user`, `ai_service`, `system` |
| Yêu cầu | `path`, `method` | Chuỗi | Có | Client | Thuộc nhóm đường dẫn N |
| Yêu cầu | `body` | JSON | Tùy endpoint | Client | Không nhận danh tính, vai trò, mã cửa hàng |
| Đồng ý | `purpose_code`, trạng thái | Chuỗi, ENUM/bool | Có khi đổi | SC-6 | Ba mục đích: `ai_explanation`, MĐ1 `vpbank_sharing` (mã đặc tả `share_with_vpbank`), MĐ2 `verified_revenue_other_purpose` (lộ trình); `PUT /api/merchants/{merchant_id}/consent` nhận `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`; mặc định `false` |
| Vai trò | `name`, `permission_codes` | Chuỗi, JSON | Có khi tạo | SC-12 | Tập con Q1–Q5 |
| Gán tài khoản | `account_id`, `role_ids` | Chuỗi, JSON | Có | SC-12 | Vai trò thuộc cửa hàng |
| Cấu hình | `layer`, `action_type`, `threshold_vnd`, `changes_books`, `levels`, `level_roles` | Hỗn hợp | Có | SC-13 | Chỉ tầng `store` được ghi |
| Cấu hình | `required_documents` | JSON | Có | SC-13 | C4, chỉ thêm |
| Cấu hình | `reason_code`, `default_owner`, `responsible_role_id` | Hỗn hợp | Có | SC-13 | C5 |
| Cấu hình | `param_code`, `value`, `unit` | Hỗn hợp | Có | SC-13 | C6; `P-05` không nhận ghi |
| AI | Đầu vào đã che của đơn hoặc chỉ số | JSON | Có khi gọi AI | M3, M5, M6 | Chỉ trường cho phép tại 2.1 |
| Nhật ký | Yêu cầu lọc | Chuỗi, thời gian | Không | SC-14 | `case_id`, `actor_id`, `from`, `to`, `action` |

### 6.2 Dữ liệu ra

| Nhóm | Trường | Kiểu | Ghi chú |
|---|---|---|---|
| Phiên | `user`, `roles`, `effective_permissions`, `merchant`, `actor_type` | JSON | Trả cho SC-0; MVP trả danh sách tài khoản demo `GET /api/demo-actors`; không trả dữ liệu người mua |
| Danh sách cửa hàng của RM | `merchants[]` | JSON | `GET /api/merchants`; chỉ cửa hàng phân công và đang bật đồng ý `vpbank_sharing` |
| Kiểm quyền | `allowed` | BOOLEAN | Nội bộ Backend; sai quyền trả 403 `ROLE_FORBIDDEN` |
| Đồng ý | `merchant_id`, `vpbank_sharing`, `ai_explanation`, `updated_at`, `updated_by` | JSON | `GET /api/merchants/{merchant_id}/consent`; chưa có bản ghi → cả hai `false`; lịch sử thay đổi hiển thị tại SC-6 |
| Vai trò | `role_id`, `name`, `perm_codes`, `role_type`, `version`, `status` | JSON | Vai trò ngân hàng chỉ đọc |
| Cấu hình | `layer`, `rows`, `version`, `effective_from` | JSON | Kèm cờ `read_only` cho mức sàn |
| Kết quả AI đã kiểm | `flow`, `explanation`, `draft`, `citations`, `ai_status`, `rule_check`, `cached` | JSON | `rule_check` ghi `passed` hoặc `mismatch` |
| Bản ghi nhật ký | Theo lược đồ 4 | JSON | Chỉ trả qua API đọc |
| Mã lỗi | `detail.code`, `detail.message` | JSON | Khung `{"detail": {"code", "message"}}` theo hợp đồng v0.2 |
| Dữ liệu che | `[TÊN_NGƯỜI_MUA]`, `[SĐT]`, `[EMAIL]`, `****1234`, `[TỈNH_THÀNH]` | Chuỗi | Áp dụng ở mọi đầu ra |

## 7. Ca biên và xử lý lỗi

| Mã tình huống | Điều kiện | Hành vi hệ thống | HTTP, mã lỗi | BR |
|---|---|---|---|---|
| E-N-01 | Yêu cầu thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster demo | Từ chối, không trả dữ liệu | 401, `ACTOR_REQUIRED` | BR-30 |
| E-N-02 | Tài khoản thiếu quyền gọi API ghi | Từ chối, ghi nhật ký lần bị chặn | 403, `ROLE_FORBIDDEN` | BR-33 |
| E-N-03 | Tài khoản cửa hàng MCH-018 truy cập dữ liệu MCH-011 | Từ chối, dùng phạm vi từ danh tính đang thao tác, ghi nhật ký | 404, `NOT_FOUND` | BR-30 |
| E-N-04 | Tài khoản RM hoặc Tuân thủ gọi API ghi | Từ chối, ghi nhật ký | 403, `ROLE_FORBIDDEN` | BR-33 |
| E-N-05 | Tài khoản dịch vụ AI gọi API ghi | Từ chối, ghi nhật ký | 403, `ROLE_FORBIDDEN` (luật cứng 1) | BR-20 |
| E-N-06 | Client gửi kèm vai trò hoặc mã cửa hàng tự khai | Bỏ qua trường; dùng danh tính, phạm vi từ roster demo (MVP) hoặc phiên (lộ trình) | Không lỗi | BR-30, BR-33 |
| E-N-07 | Đầu ra AI chứa số tiền, ngày hoặc mã lệch giá trị luật | Chặn nháp, thay đầu ra AI bằng mẫu theo luật, hiển thị giá trị luật, ghi nhật ký | Nháp có `rule_check = mismatch`, `fallback_used = true` | BR-18 |
| E-N-08 | AI lỗi hoặc quá thời gian | Màn hình hiện số liệu luật; API nghiệp vụ vẫn trả 200 | API AI trả 503, `AI_UNAVAILABLE` | BR-18 |
| E-N-09 | AI nhận yêu cầu ngoài L1, L2, L3 | Từ chối | 422, `BUSINESS_RULE_VIOLATION`, `details.reason = "AI_FLOW_NOT_ALLOWED"` | BR-18 |
| E-N-10 | Prompt hoặc log còn trường người mua chưa che | Chặn yêu cầu, ghi nhật ký lỗi che | 422, `BUSINESS_RULE_VIOLATION`, `details.reason = "MASKING_FAILED"` | BR-30 |
| E-N-11 | Gọi tính năng AI khi đồng ý mục đích AI đang tắt; chia sẻ bản tóm tắt (MĐ1) hoặc dùng doanh thu đã xác minh cho tín dụng (MĐ2) khi đồng ý của mục đích đó đang tắt | Chặn, ghi nhật ký kèm `purpose_code`; số liệu của luật vẫn hiển thị đầy đủ | 403, `CONSENT_REQUIRED`, `details.purpose_code` là `ai_explanation`, `vpbank_sharing` hoặc `verified_revenue_other_purpose` | BR-29 |
| E-N-12 | Cửa hàng thu hồi đồng ý MĐ1 (`vpbank_sharing`) trong khi RM đang xem | Cửa hàng rời danh sách chọn; RM không thấy cửa hàng và không gửi được bản tóm tắt; yêu cầu dữ liệu kế tiếp của RM bị từ chối; bản đệm AI cho RM bị vô hiệu hóa | 403, `CONSENT_REQUIRED`, `details.purpose_code = "vpbank_sharing"` | BR-29 |
| E-N-13 | Lưu ma trận nới lỏng hơn mức sàn: nâng ngưỡng hai cấp lên 2.000.000đ hoặc giảm số cấp dòng thay đổi sổ sách xuống 1 | Từ chối kèm lý do "nới lỏng hơn mức sàn" | 422, `BUSINESS_RULE_VIOLATION`, `details.reason = "MATRIX_LOOSER_THAN_FLOOR"` | BR-21, BR-34 |
| E-N-14 | Ma trận chỉ định vai trò không có Q3 cho một cấp | Từ chối kèm lý do | 422, `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_WITHOUT_Q3"` | BR-21 |
| E-N-15 | Người có Q5 sửa vai trò RM hoặc Tuân thủ, hoặc sửa C1 | Từ chối | 403, `ROLE_FORBIDDEN`, `details.reason = "BANK_ROLE_IMMUTABLE"` | BR-33, BR-34 |
| E-N-16 | Người có Q5 sửa `P-05` hoặc tham số lấy từ đề bài | Từ chối | 403, `ROLE_FORBIDDEN`, `details.reason = "PARAMETER_READ_ONLY"` | BR-31 |
| E-N-17 | Hồ sơ 600.000đ mở sau khi hạ ngưỡng cửa hàng xuống 500.000đ | Áp dụng ngưỡng mới, hồ sơ cần 2 cấp | Không lỗi | BR-31 |
| E-N-18 | Hồ sơ đang "Chờ duyệt" khi ma trận đổi phiên bản | Hồ sơ giữ phiên bản C3 tại thời điểm vào "Chờ duyệt" (GA-22) | Không lỗi | BR-34 |
| E-N-19 | Người có Q5 đổi tên vai trò trùng tên đã có trong cửa hàng | Từ chối | 409, `STATE_CONFLICT`, `details.reason = "ROLE_NAME_EXISTS"` | BR-33 |
| E-N-20 | Gán vai trò của cửa hàng khác cho tài khoản | Từ chối | 422, `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_OUT_OF_MERCHANT"` | BR-33 |
| E-N-21 | Tên người mua viết hoa không dấu | Che như tên có dấu | Không lỗi | BR-30 |
| E-N-22 | Đóng hồ sơ khi thiếu chứng từ theo C4 | Chặn đóng | 422, `BUSINESS_RULE_VIOLATION`, `details.reason = "EVIDENCE_REQUIRED"` | BR-16 |
| E-N-23 | Yêu cầu sửa hoặc xóa bản ghi nhật ký | Không tồn tại endpoint; từ chối | 403 hoặc 405 | BR-22 |
| E-N-24 | Hai yêu cầu cùng đổi trạng thái đồng ý | Kiểm phiên bản; yêu cầu sau nhận xung đột | 409, `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"` | BR-29 |
| E-N-25 | Bản đệm AI trùng khóa cửa hàng, kỳ, phiên bản dữ liệu, phiên bản luật | Trả kết quả đã lưu, không gọi lại AI | Không lỗi | BR-18 |
| E-N-26 | Thao tác ghi của nhóm N trong chế độ mô phỏng (F-12) | Vô hiệu thao tác ghi; giữ số liệu luật | 409, `STATE_CONFLICT`, `details.reason = "SIMULATION_READ_ONLY"` | BR-18 |
| E-N-27 | Đồng ý mục đích AI (`ai_explanation`) bị thu hồi trước hoặc giữa lúc gọi AI | Trước khi gọi: không gọi AI; giữa lúc gọi: hủy kết quả, không lưu `ai_analyses`; AI dừng; số liệu của luật vẫn hiển thị đầy đủ; ghi nhật ký | 403, `CONSENT_REQUIRED` khi đang tắt; 403, `CONSENT_REVOKED` khi bị thu hồi giữa lúc gọi | BR-29, BR-18 |

## 8. Giới hạn MVP

1. P0 chạy bằng bộ mẫu C1–C6 và vai trò mẫu; màn hình quản trị SC-12, SC-13 chỉ làm ở P1.
2. C1 cố định, không có màn hình sửa; vai trò ngân hàng RM và Tuân thủ định sẵn.
3. MVP xác định danh tính bằng tài khoản demo qua header `X-Demo-Actor-Id`, `X-Demo-Role` và `GET /api/demo-actors`; đăng nhập thật (`POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session`) và tài khoản RM, Tuân thủ thuộc lộ trình.
4. P0 chưa có tự tính lại "còn thiếu" khi nạp sao kê mới (P1 của M3); N chỉ cung cấp kiểm quyền và nhật ký cho bước này.
5. Chưa có kênh thông báo cho RM; RM chỉ thấy thay đổi khi tải lại danh sách.
6. Hủy bản tóm tắt đã gửi phía VPBank không thực hiện được từ DOSANA; Cần xác nhận (GA-14; bên xác nhận: VPBank).
7. Bộ quy tắc AI chung không bao gồm huấn luyện mô hình; mô hình và tham số ghi theo cấu hình Backend; Cần đối chiếu với mã nguồn trước khi nộp.
8. Tầng P2 (F-25 tín hiệu gian lận, F-17 đo hiệu quả thu hồi, BR-27, BR-32) không thuộc phạm vi module N trong Vòng 2; Tuân thủ chỉ xem cờ tín hiệu khi có dữ liệu từ M2.
9. Trong MVP, MĐ2 `verified_revenue_other_purpose` chưa có trong mã nguồn (lộ trình); chỉ là điểm ghi nhận đồng ý; chưa có tính năng tín dụng (F-18 là P2).
10. MVP có ba mục đích đồng ý; API đồng ý chỉ lưu `ai_explanation` và `vpbank_sharing` qua `GET` và `PUT /api/merchants/{merchant_id}/consent`; chưa có bản ghi thì cả hai mục đích `false`.
11. Trang đầu sau đăng nhập là SC-2 "Việc cần xử lý" (không còn SC-1).

## 9. Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Danh tính | Lấy từ phiên đăng nhập; thiếu phiên trả 401 `ACTOR_REQUIRED` | MVP dùng tài khoản demo qua header `X-Demo-Actor-Id`, `X-Demo-Role` và `GET /api/demo-actors`; thiếu actor trả 401 `ACTOR_REQUIRED`; đăng nhập thật là lộ trình | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Vai trò triển khai MVP | Chỉ có bộ mẫu Q1–Q5 và vai trò nghiệp vụ | Thêm bảng ánh xạ: `SUBMITTER` = Kế toán (Q2), `APPROVER_L1` = Quản lý (Q3), `APPROVER_L2` = Chủ cửa hàng (Q3, Q5); RM, Tuân thủ chưa có tài khoản demo (P1) | F-26; quyết định 19/12/2026 |
| Mục đích đồng ý | Hai mục đích MĐ1, MĐ2; một mục đích ghi nhận tại hộp thoại P1 | Ba mục đích: mục đích AI `ai_explanation`, MĐ1 `vpbank_sharing` (đặc tả `share_with_vpbank`), MĐ2 `verified_revenue_other_purpose` (lộ trình); một màn hình ở lần dùng đầu; nút [Đồng ý tất cả]; lưu riêng từng mục đích | F-10, SC-6, UC-11; quyết định 19/12/2026 |
| Đồng ý cho AI | Không có mục đích riêng cho AI | Cần bật `ai_explanation` để dùng tính năng AI; thiếu → 403 `CONSENT_REQUIRED`; thu hồi → AI dừng, 403 `CONSENT_REVOKED`, hủy kết quả; số liệu của luật vẫn hiển thị đầy đủ | Quyết định 19/12/2026; hợp đồng v0.2 |
| Người thực hiện đồng ý | Người có Q5 | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) | Quyết định 19/12/2026 |
| API đồng ý | `GET` và `PUT` đường dẫn cũ `/consents`, `/consents/{purpose_code}` | `GET /api/merchants/{merchant_id}/consent`; `PUT /api/merchants/{merchant_id}/consent` với thân `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`; chưa có bản ghi → cả hai `false` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; hợp đồng v0.2 |
| Mã lỗi xác thực và phân quyền | 401 `UNAUTHENTICATED`; 403 `PERMISSION_DENIED`; 403 `CROSS_TENANT_DENIED` | 401 `ACTOR_REQUIRED`; 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND` | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Mã lỗi xung đột và dữ liệu | 409 `INVALID_STATE`; 400 `VALIDATION_ERROR` | 409 `STATE_CONFLICT`; 422 `VALIDATION_ERROR` | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Luật cứng 2, 3 | Ghi bằng lời trong R-N-25 | Bổ sung mã 403 `DUPLICATE_APPROVER` và 403 `SELF_APPROVAL_FORBIDDEN` | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Đầu ra AI lệch số | Ẩn nháp, hiển thị giá trị luật | Thay đầu ra AI bằng mẫu theo luật, cờ `fallback_used = true`, hiển thị giá trị luật | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Khung lỗi | `error.code`, `error.message`, `error.details` | `{"detail": {"code", "message"}}` | Hợp đồng v0.2, mục 14.7 |
| Phạm vi RM | Xem SC-1, SC-5, SC-10 | Xem SC-2, SC-5, SC-10 | Trang đầu sau đăng nhập là SC-2; không còn SC-1 |
