# M4. Phê duyệt – 04. Wireframe

Tài liệu đặc tả giao diện màn hình của module M4 theo danh mục màn hình BRD v1.1 mục 14.3 và quyết định ngày 19/12/2026. Module M4 có một màn hình: SC-4 Hàng chờ duyệt (P0), màn hình code `ApprovalQueue.tsx` (nhánh `feat/ui-screens-r2`).

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md); `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; `backend/CONTRACT.md` v0.2.

Vai trò triển khai: `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5). Danh tính demo qua header `X-Demo-Actor-Id`, `X-Demo-Role`; API ghi kèm `Idempotency-Key`, `expected_version` (submit, approve, reject). Hành động hợp lệ do server trả trong `next_actions`; giao diện chỉ hiển thị và khóa nút theo giá trị này.

### SC-4. Hàng chờ duyệt

| Thuộc tính | Giá trị |
|---|---|
| Module | M4 |
| Màn hình code | `ApprovalQueue.tsx` (nhánh `feat/ui-screens-r2`) |
| Tầng | P0 |
| Mục đích | Người có quyền xem hàng chờ duyệt theo cấp; xem số cấp, vai trò và người duyệt từng cấp; duyệt hoặc từ chối từng cấp; người duyệt cấp cuối gửi sau khi đủ cấp. |
| Quyền truy cập | Q1 xem; Q3 duyệt, từ chối (`APPROVER_L1` cấp 1, `APPROVER_L2` cấp 2) và gửi (người duyệt cấp cuối); Q2 sửa nháp và nộp lại là tùy chọn tại SC-3; RM không truy cập SC-4 |
| API nguồn | `GET /api/merchants/{merchant_id}/proposals`; `GET /api/orders/{order_id}` (chi tiết đơn kèm đề xuất hiện hành `action_id`); `GET /api/orders/{order_id}/proposals`; `POST /api/proposals/{action_id}/approve`; `POST /api/proposals/{action_id}/reject`; `POST /api/proposals/{action_id}/send` (v0.3); `PUT /api/proposals/{action_id}/draft` (lộ trình); `POST /api/proposals/{action_id}/submit` |

**Bố cục**

![SC-4. Hàng chờ duyệt](../../wireframe/html/img/SC-4.png)

Bản HTML: [SC-4.html](../../wireframe/html/SC-4.html)

**Mẫu theo cửa hàng**

| Cửa hàng | Hồ sơ | Cấp / vai trò | Người duyệt từng cấp | Số tiền | Trạng thái | Ghi chú |
|---|---|---|---|---|---|---|
| MCH-018 | ORD-00047 | 1/1, Quản lý (`APPROVER_L1`) | Cấp 1: Quản lý (chủ cửa hàng nếu cửa hàng một chủ) | 418.460đ | Chờ duyệt cấp 1 | Hồ sơ 1 cấp, không đổi sổ sách; người duyệt cấp 1 là người duyệt cấp cuối và gửi qua `POST /api/proposals/{action_id}/send` |
| MCH-011 | ORD-00373 | 2/2, Chủ cửa hàng (`APPROVER_L2`) | Cấp 1: Quản lý; cấp 2: Chủ cửa hàng | 931.000đ | Chờ duyệt cấp 1 (sau cấp 1 là Chờ duyệt cấp 2) | Hoàn tiền cho khách, đổi sổ sách; cần hai tài khoản khác nhau; người đã sửa nháp không duyệt cấp cuối |
| MCH-030 | ORD-01646 | 2/2, Chủ cửa hàng (`APPROVER_L2`) | Cấp 1: Quản lý; cấp 2: Chủ cửa hàng | 2.483.020đ | Chờ duyệt cấp 2 | Cửa hàng chỉ có một tài khoản Q3; hồ sơ dừng ở cấp 2, vẫn thuộc danh sách việc |

Ghi chú: khoản IN_TRANSIT ORD-02186 (MCH-018) không hiển thị trên SC-4; xác nhận "chờ" thực hiện trên SC-3 (M3) bởi một người có Q3, gọi `POST /api/orders/{order_id}/wait-confirmations` (M2, UC-06), ngoài ma trận, được xác nhận nhiều đơn một lần, ghi tên từng đơn; không mở hồ sơ, không tính cấp.

Ghi chú: nháp AI qua kiểm lại của luật vào thẳng "Chờ duyệt cấp 1"; không có bước bắt buộc người có Q2 xem, sửa, lưu nháp trước khi hồ sơ vào hàng chờ. Sửa nháp của người có Q2 là tùy chọn tại SC-3 (`PUT /api/proposals/{action_id}/draft`, lộ trình); khi đã sửa thì người có Q2 nộp lại qua `POST /api/proposals/{action_id}/submit`.

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Tên màn hình, tên cửa hàng, tài khoản đang đăng nhập | "Hàng chờ duyệt", MCH-011, tên tài khoản lấy từ phiên | `GET /api/merchants/{merchant_id}/proposals` |
| Bộ lọc | Chọn cấp, chọn trạng thái, ô tìm hồ sơ | Cấp 1, cấp 2; "Chờ duyệt cấp N", "Đã duyệt", "Đã gửi"; mã hồ sơ, `action_id` | `GET /api/merchants/{merchant_id}/proposals` |
| Danh sách | Bảng hồ sơ chờ theo cấp | Mã hồ sơ, `action_id`, số cấp yêu cầu, cấp hiện tại, vai trò và người duyệt từng cấp, số tiền thực thi, trạng thái "Chờ duyệt cấp N" / "Đã duyệt" / "Đã gửi" | `GET /api/merchants/{merchant_id}/proposals` |
| Chi tiết hồ sơ | Nháp, thông tin ma trận và kết quả kiểm lại | Mã đơn, cửa hàng, mã nguyên nhân, đề xuất hiện hành `action_id`, số tiền, cờ thay đổi sổ sách, số cấp yêu cầu, vai trò và người duyệt từng cấp, người đã duyệt cấp trước, phiên bản C3 (`matrix_version`), kết quả kiểm lại và bằng chứng | `GET /api/orders/{order_id}`; `GET /api/orders/{order_id}/proposals` |
| Thanh hành động | Nút [Duyệt], nút [Từ chối], ô lý do, nút [Gửi], nút [Nộp lại] | Cấp kế tiếp, vai trò cấp kế tiếp, trạng thái nút theo quyền và trạng thái hồ sơ (`next_actions` do server trả); [Duyệt] khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng; [Gửi] chỉ cho người duyệt cấp cuối; hệ thống không tự gửi | `POST /api/proposals/{action_id}/approve`; `POST /api/proposals/{action_id}/reject`; `POST /api/proposals/{action_id}/send`; `POST /api/proposals/{action_id}/submit` |
| Thông báo | Lỗi, lý do bị chặn | "Tài khoản đã duyệt cấp 1", "Tài khoản đã sửa nháp không duyệt cấp cuối", "Chờ duyệt cấp 2: không có tài khoản hợp lệ khác", "Kiểm lại chưa khớp hoặc thiếu bằng chứng" | `detail.code`, `detail.message` của API |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem hàng chờ và chi tiết hồ sơ | Q1 | Hiển thị danh sách và chi tiết; không có nút [Duyệt], [Từ chối], [Gửi] | 401 `ACTOR_REQUIRED` khi thiếu header demo; 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND` khi hồ sơ khác cửa hàng hoặc không tồn tại |
| Duyệt cấp hiện tại | Q3 và vai trò được chỉ định cho cấp hiện tại: cấp 1 `APPROVER_L1` (Quản lý; cửa hàng một chủ là chủ cửa hàng), cấp 2 `APPROVER_L2` (Chủ cửa hàng); kiểm lại đã khớp và đủ bằng chứng | Ghi nhận duyệt; còn cấp thì "Chờ duyệt cấp k+1", đủ cấp thì "Đã duyệt" | 403 `ROLE_FORBIDDEN`; 403 `DUPLICATE_APPROVER` (luật cứng 2); 403 `SELF_APPROVAL_FORBIDDEN` (luật cứng 3); 409 `STATE_CONFLICT`; 409 `PROPOSAL_STALE`; 422 `BUSINESS_RULE_VIOLATION` (kiểm lại chưa khớp hoặc thiếu bằng chứng); 422 `VALIDATION_ERROR` (thiếu `Idempotency-Key`) |
| Từ chối | Q3 và vai trò được chỉ định cho cấp hiện tại; `reason` bắt buộc | Đề xuất `REJECTED`, hồ sơ về "Phát hiện"; lý do ghi nhật ký; engine tạo đề xuất mới | 403 `ROLE_FORBIDDEN`; 422 `VALIDATION_ERROR` (thiếu lý do); 409 `STATE_CONFLICT`; 409 `PROPOSAL_STALE` |
| Gửi | Q3; tài khoản là người duyệt cấp cuối; hồ sơ "Đã duyệt" | Gửi mô phỏng tới bên thứ ba giả lập; trạng thái `SENT` ("Đã gửi") rồi "Đang theo dõi"; nhật ký ghi tên người gửi; hệ thống không tự gửi | 403 `ROLE_FORBIDDEN` (thiếu Q3 hoặc không phải người duyệt cấp cuối); 409 `STATE_CONFLICT` |
| Nộp lại sau khi sửa nháp | Q2 (`SUBMITTER`) | `POST /api/proposals/{action_id}/submit`; đưa hồ sơ vào "Chờ duyệt cấp 1"; chỉ dùng khi người có Q2 đã sửa nháp; sửa nháp qua `PUT /api/proposals/{action_id}/draft` (lộ trình) tại SC-3; không bắt buộc trước khi vào hàng chờ | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`; 409 `PROPOSAL_STALE`; 422 `VALIDATION_ERROR` |
| Xác nhận "chờ" với khoản IN_TRANSIT | Q3, một người, ngoài ma trận | Không có trên SC-4; thực hiện trên SC-3 (M3), gọi `POST /api/orders/{order_id}/wait-confirmations` (M2, UC-06); được xác nhận nhiều đơn một lần, ghi tên từng đơn; không mở hồ sơ, không tính cấp | – |
| Sửa nháp | Q2 | Không thực hiện tại SC-4; thực hiện tại SC-3 (M3) qua `PUT /api/proposals/{action_id}/draft` (lộ trình); tùy chọn, không bắt buộc trước khi vào hàng chờ | – |
| Gọi API ghi bằng tài khoản dịch vụ AI | – | Bị chặn; AI không duyệt, không tính cấp | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có hồ sơ chờ duyệt" |
| Đang tải | Khung danh sách và chi tiết ở trạng thái chờ; hiển thị "Đang tải hàng chờ duyệt" |
| Lỗi | Thông báo lỗi theo `detail.code` và `detail.message`; nút Thử lại; danh sách hiển thị dữ liệu lần tải trước nếu có; gặp 409 `PROPOSAL_STALE` hoặc `STATE_CONFLICT` thì tải lại `GET /api/orders/{order_id}` |
| Kiểm lại chưa khớp hoặc thiếu bằng chứng | Nút [Duyệt] bị khóa kèm lý do; gọi API trực tiếp trả 422 `BUSINESS_RULE_VIOLATION`; hồ sơ giữ "Chờ duyệt" |
| AI không phản hồi | Không áp dụng: SC-4 không gọi AI; số liệu và trạng thái lấy từ bộ luật và C3 vẫn hiển thị |
| Chỉ xem (RM hoặc thiếu quyền) | Chỉ có Q1: ẩn nút [Duyệt], [Từ chối], [Gửi]; RM không truy cập SC-4; tài khoản có Q3 nhưng không có vai trò cấp hiện tại: thấy chi tiết, nút duyệt bị chặn với lý do |
| Chờ duyệt cấp N không có người duyệt hợp lệ | Hiển thị "Chờ duyệt cấp 2: không có tài khoản hợp lệ khác"; không có nút [Gửi]; hồ sơ vẫn trong danh sách việc |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, áp dụng cho mọi màn hình đọc kết quả đối soát; SC-4 không có ô chọn mô phỏng riêng. Trong chế độ mô phỏng nút [Duyệt], [Từ chối], [Gửi] bị vô hiệu, API trả 409 `STATE_CONFLICT` |

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Màn hình code | Chỉ nêu SC-4 | Gắn `ApprovalQueue.tsx` (nhánh `feat/ui-screens-r2`) | Quyết định 19/12/2026 |
| Cấp và người duyệt | Nêu vai trò cấp hiện tại | Hiện số cấp, vai trò và người duyệt từng cấp; hồ sơ 1 cấp (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng), hồ sơ 2 cấp (`APPROVER_L1`, `APPROVER_L2`) | Quyết định 19/12/2026 |
| Nút hành động | Nút duyệt, từ chối, gửi theo quyền | Nút [Duyệt], [Từ chối], [Gửi] theo quyền và trạng thái (`next_actions`); [Duyệt] khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng; [Gửi] chỉ cho người duyệt cấp cuối | Quyết định 19/12/2026 |
| Bước lưu nháp của Q2 | Mô tả cần người có Q2 lưu nháp trước khi vào hàng chờ | Bỏ mọi mô tả bước bắt buộc của Q2; nháp AI qua kiểm lại vào thẳng "Chờ duyệt cấp 1"; sửa nháp tùy chọn tại SC-3 (`PUT /api/proposals/{action_id}/draft`, lộ trình) và nộp lại qua `POST /api/proposals/{action_id}/submit` | Quyết định 19/12/2026 |
| Mẫu theo cửa hàng | ORD-00047 và ORD-01646 | Thêm ORD-00373 (hoàn tiền 931.000đ, 2 cấp, hai tài khoản khác nhau); nêu ORD-00047 một người duyệt rồi gửi; ORD-01646 dừng ở "Chờ duyệt cấp 2" | Quyết định 19/12/2026 |
| Xác nhận "chờ" IN_TRANSIT | Gọi API `hold-confirmation` của M2 | Gọi `POST /api/orders/{order_id}/wait-confirmations`; một người có Q3, ngoài ma trận, xác nhận nhiều đơn một lần, ghi tên từng đơn (ORD-02186) | Quyết định 19/12/2026 |
| API nguồn và mã lỗi | Đường dẫn `approvals`; mã lỗi theo bộ chung trước 19/12/2026 | `GET /api/merchants/{merchant_id}/proposals`, `GET /api/orders/{order_id}`, `POST /api/proposals/{action_id}/approve`, `/reject`, `/send`, `/submit`, `PUT /draft`; `ROLE_FORBIDDEN`, `DUPLICATE_APPROVER`, `SELF_APPROVAL_FORBIDDEN`, `STATE_CONFLICT`, `PROPOSAL_STALE`, 422 `VALIDATION_ERROR`, 422 `BUSINESS_RULE_VIOLATION` | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
