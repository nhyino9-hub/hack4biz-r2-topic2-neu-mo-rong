# M4. Phê duyệt – 02. Use case và user story

Tài liệu đặc tả use case và user story của module M4 theo BRD v1.1 và quyết định ngày 19/12/2026. Module M4 có một use case tầng P0 là UC-08 và một user story là US-07; không có use case tầng P1. Đường dẫn API, vai trò, mã lỗi và trạng thái theo `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; `backend/CONTRACT.md` v0.2.

Vai trò triển khai: `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5). Danh tính demo qua header `X-Demo-Actor-Id`, `X-Demo-Role`; API ghi kèm `Idempotency-Key`, `expected_version` (submit, approve, reject).

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md); `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; `backend/CONTRACT.md` v0.2.

## 1. Danh sách use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-08 | Duyệt theo ma trận và gửi | Người có Q3 (`APPROVER_L1`, `APPROVER_L2`) | Duyệt hoặc từ chối từng cấp; người duyệt cấp cuối gửi tới bên thứ ba (giả lập) | SC-4 | BR-21, BR-33 | P0 |

## 2. UC-08. Duyệt theo ma trận và gửi (P0)

### 2.1 Tiền điều kiện

1. Hồ sơ đang ở trạng thái "Chờ duyệt" (`PENDING_APPROVAL`) và có nháp đã qua kiểm lại số liệu của bộ luật (đầu ra M3, luồng L1). Đề xuất do AI soạn và qua kiểm lại thì vào thẳng "Chờ duyệt cấp 1"; không có bước bắt buộc người có Q2 xem, sửa, lưu nháp. Khi người có Q2 đã sửa nháp (tùy chọn, `PUT /api/proposals/{action_id}/draft`, lộ trình) thì phải nộp lại qua `POST /api/proposals/{action_id}/submit` trước khi duyệt.
2. Hồ sơ đã chốt `so_cap_ap_dung`, `vai_tro_cap[]`, `matrix_version` từ bảng cấu hình C3 tại thời điểm vào "Chờ duyệt" (R-M4-16).
3. Người dùng đã đăng nhập; tài khoản được gán vai trò theo C2; phạm vi cửa hàng lấy từ phiên (header demo `X-Demo-Actor-Id`, `X-Demo-Role`).
4. Người duyệt, người từ chối, người gửi có quyền Q3. Hồ sơ ≤ 1.000.000đ, không đổi sổ sách: 1 cấp, một người có Q3 (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng) duyệt. Hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback hoặc > 1.000.000đ: 2 cấp, hai tài khoản khác nhau (cấp 1 Quản lý `APPROVER_L1`, cấp 2 Chủ cửa hàng `APPROVER_L2`); người đã sửa nháp không duyệt cấp cuối; ngưỡng 1.000.000đ tính trên tổng cùng hồ sơ và tổng cùng bên giữ tiền trong ngày đánh giá; AI không duyệt, không tính cấp.

### 2.2 Luồng chính

1. Người có quyền xem mở SC-4; Giao diện gọi `GET /api/merchants/{merchant_id}/proposals`; Backend lọc theo cửa hàng trong phiên và trả danh sách hồ sơ "Chờ duyệt" (gồm "Chờ duyệt cấp N") và hồ sơ "Đã duyệt" chờ gửi của chính người duyệt cấp cuối.
2. Giao diện hiển thị từng hồ sơ: mã hồ sơ (`action_id`), số cấp yêu cầu, cấp hiện tại, vai trò và người duyệt từng cấp, số tiền, trạng thái.
3. Người có Q3 chọn hồ sơ (ví dụ ORD-00047 418.460đ, không đổi sổ sách, 1 cấp; ORD-00373 hoàn tiền 931.000đ, đổi sổ sách, 2 cấp).
4. Giao diện gọi `GET /api/orders/{order_id}` (chi tiết đơn kèm đề xuất hiện hành `action_id`) và hiển thị: nháp, số cấp yêu cầu, vai trò và người duyệt từng cấp, người đã duyệt cấp trước, phiên bản ma trận, kết quả kiểm lại và bằng chứng.
5. Nút [Duyệt] khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng; người có Q3 bấm [Duyệt] cấp hiện tại.
6. Backend kiểm: mã trạng thái, `expected_version`, `Idempotency-Key`; quyền Q3 và vai trò của cấp hiện tại (R-M4-05, `APPROVER_L1` hoặc `APPROVER_L2`); luật cứng 2 (R-M4-07); luật cứng 3 khi là cấp cuối của hồ sơ từ hai cấp (R-M4-08); kiểm lại của luật đã khớp và đủ bằng chứng bắt buộc (R-M4-22).
7. Gọi `POST /api/proposals/{action_id}/approve`; ghi nhận duyệt cấp `k` kèm tài khoản, thời điểm, phiên bản C3 (R-M4-11).
8. Nếu `k < so_cap_ap_dung`: hồ sơ giữ "Chờ duyệt", hiển thị "Chờ duyệt cấp `k+1`". Lặp bước 3 đến bước 7 với tài khoản khác có vai trò cấp `k+1` (cấp 1 Quản lý `APPROVER_L1`, cấp 2 Chủ cửa hàng `APPROVER_L2`).
9. Nếu `k = so_cap_ap_dung`: hồ sơ chuyển "Đã duyệt" (`APPROVED`).
10. Người duyệt cấp cuối (tài khoản vừa duyệt cấp cuối) bấm [Gửi] trên cùng màn hình SC-4; Giao diện gọi `POST /api/proposals/{action_id}/send` (đề xuất v0.3, gửi mô phỏng, trạng thái `SENT`); hệ thống không tự gửi.
11. Backend kiểm tài khoản là người duyệt cấp cuối và hồ sơ ở "Đã duyệt"; gửi yêu cầu tới bên thứ ba giả lập; hồ sơ chuyển "Đã gửi" (`SENT`) rồi tự động "Đang theo dõi".
12. Mọi bước ghi đều tạo bản ghi nhật ký kiểm toán (R-M4-09); lần gửi ghi tên người gửi.

### 2.3 Luồng thay thế

| Mã | Điều kiện | Luồng |
|---|---|---|
| A1 | Người có Q3 chọn [Từ chối] | Nhập lý do bắt buộc; Giao diện gọi `POST /api/proposals/{action_id}/reject` kèm `reason`; Backend kiểm lý do khác rỗng (thiếu trả 422 `VALIDATION_ERROR`), ghi nhật ký; đề xuất `REJECTED`, hồ sơ về "Phát hiện"; engine tạo đề xuất mới (R-M4-12) |
| A2 | Khoản IN_TRANSIT (ORD-02186) | Không đi qua SC-4: một người có Q3 xác nhận "chờ" trên SC-3 (M3) qua `POST /api/orders/{order_id}/wait-confirmations` (M2, UC-06); ngoài ma trận, được xác nhận nhiều đơn một lần, ghi tên từng đơn; không mở hồ sơ, không tính cấp (R-M4-15, D-05) |
| A3 | Tài khoản chỉ có Q1 | Xem danh sách và chi tiết ở chế độ chỉ xem; không hiện nút [Duyệt], [Từ chối], [Gửi] |
| A4 | Hồ sơ "Đã duyệt" nhưng người xem không phải người duyệt cấp cuối | Chỉ hiện thông tin; nút [Gửi] không hiện; gọi `POST /api/proposals/{action_id}/send` trả 403 `ROLE_FORBIDDEN` |
| A5 | Hồ sơ 1 cấp (ORD-00047, 418.460đ, không đổi sổ sách) | Một người có Q3 (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng) duyệt cấp 1; người duyệt cấp 1 là người duyệt cấp cuối và bấm [Gửi] |
| A6 | Hồ sơ 2 cấp (ORD-00373, hoàn tiền 931.000đ, đổi sổ sách) | Cấp 1 Quản lý `APPROVER_L1` duyệt; cấp 2 Chủ cửa hàng `APPROVER_L2` dùng tài khoản khác duyệt rồi bấm [Gửi]; người đã sửa nháp không duyệt cấp cuối |
| A7 | Người có Q2 đã sửa nháp (tùy chọn) | Sửa qua `PUT /api/proposals/{action_id}/draft` (lộ trình) rồi nộp lại qua `POST /api/proposals/{action_id}/submit`; nháp khớp kiểm lại thì vào "Chờ duyệt cấp 1"; không có bước bắt buộc lưu nháp của Q2 trước hàng chờ |
| A8 | Người có Q2 chưa sửa nháp | AI soạn nháp, kiểm lại khớp thì đề xuất vào thẳng "Chờ duyệt cấp 1"; người duyệt làm việc trực tiếp trên hàng chờ |

### 2.4 Ngoại lệ

| Mã | Tình huống | Xử lý |
|---|---|---|
| E1 | Tài khoản không có Q3 hoặc không có vai trò của cấp hiện tại gọi API duyệt, từ chối, gửi | 403 `ROLE_FORBIDDEN`; ghi nhật ký lần bị chặn |
| E2 | Tài khoản A đã duyệt cấp 1, A duyệt tiếp cấp 2 (ORD-00373) | 403 `DUPLICATE_APPROVER` (luật cứng 2); hồ sơ giữ "Chờ duyệt cấp 2"; ghi nhật ký lần bị chặn |
| E3 | Tài khoản B đã sửa nháp duyệt cấp cuối của hồ sơ cần 2 cấp | 403 `SELF_APPROVAL_FORBIDDEN` (luật cứng 3); không ghi duyệt; ghi nhật ký |
| E4 | Cửa hàng chỉ có một tài khoản có Q3, hồ sơ cần 2 cấp (ORD-01646) | Duyệt cấp 1 được ghi; không có tài khoản hợp lệ cho cấp 2; hồ sơ dừng ở "Chờ duyệt cấp 2", vẫn trong danh sách việc (luật cứng 5) |
| E5 | Từ chối không kèm lý do hoặc lý do rỗng | 422 `VALIDATION_ERROR`; hồ sơ không đổi trạng thái |
| E6 | Hồ sơ không ở "Chờ duyệt" khi gọi duyệt | 409 `STATE_CONFLICT` |
| E7 | Gửi khi hồ sơ chưa "Đã duyệt" hoặc người gửi không phải người duyệt cấp cuối | 409 `STATE_CONFLICT` hoặc 403 `ROLE_FORBIDDEN`; ghi nhật ký lần bị chặn |
| E8 | Bộ luật không tìm được dòng C3 khớp hoặc vai trò cấp thiếu Q3 | 422 `BUSINESS_RULE_VIOLATION`; hồ sơ không vào "Chờ duyệt" |
| E9 | Bên thứ ba giả lập không phản hồi khi gửi | Cần xác nhận: trạng thái hồ sơ và cách thử lại (bên xác nhận: nhóm sản phẩm) |
| E10 | Tài khoản dịch vụ AI gọi API ghi của M4 | 403 `ROLE_FORBIDDEN`; AI không duyệt, không tính cấp; ghi nhật ký |
| E11 | Nút [Duyệt] khi kiểm lại của luật chưa khớp hoặc thiếu bằng chứng bắt buộc | Nút bị khóa; gọi API trực tiếp trả 422 `BUSINESS_RULE_VIOLATION`; hồ sơ giữ "Chờ duyệt" |
| E12 | `expected_version` lệch hoặc đề xuất stale | 409 `PROPOSAL_STALE`; tải lại `GET /api/orders/{order_id}` |
| E13 | Thiếu `Idempotency-Key` ở API ghi (duyệt, từ chối, nộp lại) | 422 `VALIDATION_ERROR` |
| E14 | Tổng các hành động cùng hồ sơ hoặc tổng cùng bên giữ tiền trong ngày đánh giá vượt 1.000.000đ | Áp 2 cấp cho hành động (R-M4-20) |

### 2.5 Hậu điều kiện

1. Hồ sơ ở đúng một trạng thái: "Chờ duyệt" (kèm nhãn "Chờ duyệt cấp N" nếu chưa đủ cấp; `PENDING_APPROVAL`), "Đã duyệt" (`APPROVED`), "Đã gửi" (`SENT`) rồi "Đang theo dõi", hoặc "Phát hiện" nếu bị từ chối (đề xuất `REJECTED`, engine tạo đề xuất mới).
2. Mỗi cấp đã duyệt gắn một tài khoản khác nhau; không có cấp nào do AI duyệt; người đã sửa nháp không duyệt cấp cuối.
3. Hồ sơ "Đã gửi" có bản ghi gửi mô phỏng tới bên thứ ba giả lập và bản ghi nhật ký kèm tên người gửi; hệ thống không tự gửi.
4. Hồ sơ dừng ở "Chờ duyệt cấp N" vẫn nằm trong danh sách việc.
5. Nhật ký kiểm toán có bản ghi cho mọi thao tác và mọi lần bị chặn.

## 3. User story

**US-07** (UC-08, P0). Vai trò: người có Q3 (`APPROVER_L1`, `APPROVER_L2`). Nhu cầu: duyệt hồ sơ theo đúng số cấp và vai trò ma trận quy định; người duyệt cấp cuối gửi. Mục đích: không tài khoản nào tự duyệt; không hồ sơ nào thiếu cấp; không có bước bắt buộc người có Q2 lưu nháp trước khi hồ sơ vào hàng chờ.

Tiêu chí nghiệm thu:

| Mã | Loại | Cho trước | Khi | Thì |
|---|---|---|---|---|
| AC-1 | Thường | Nháp AI đòi 418.460đ của ORD-00047 đạt kiểm lại, không thay đổi sổ sách | Hệ thống tra ma trận | Hồ sơ vào thẳng "Chờ duyệt cấp 1", cần 1 cấp, vai trò cấp 1 là Quản lý (`APPROVER_L1`; cửa hàng một chủ là chủ cửa hàng); không có bước bắt buộc người có Q2 xem, sửa, lưu nháp; tài khoản duyệt cấp 1 là người duyệt cấp cuối và gửi qua `POST /api/proposals/{action_id}/send` |
| AC-2 | Biên | Nháp AI hoàn 931.000đ của ORD-00373 có bút toán thay đổi sổ sách | Tra ma trận | Hồ sơ cần 2 cấp (hoàn tiền thay đổi sổ sách) dù số tiền dưới 1.000.000đ: cấp 1 Quản lý `APPROVER_L1`, cấp 2 Chủ cửa hàng `APPROVER_L2`, hai tài khoản khác nhau |
| AC-3 | Lỗi | ORD-00373 đã được tài khoản A duyệt cấp 1 | Tài khoản A gọi `POST /api/proposals/{action_id}/approve` ở cấp 2 | Backend trả 403 `DUPLICATE_APPROVER` (luật cứng 2), hồ sơ giữ "Chờ duyệt cấp 2", nhật ký ghi lần bị chặn |
| AC-4 | Lỗi | Tài khoản B đã sửa nháp của một hồ sơ cần 2 cấp | B duyệt cấp cuối | Backend trả 403 `SELF_APPROVAL_FORBIDDEN` (luật cứng 3); không ghi duyệt; ghi nhật ký |
| AC-5 | Biên | ORD-01646 cần đòi 2.483.020đ tại MCH-030; cửa hàng chỉ có một tài khoản, được gán cả vai trò Quản lý và Chủ cửa hàng; tài khoản đó đã duyệt cấp 1 | Không có tài khoản hợp lệ khác cho cấp 2 | Hồ sơ dừng ở "Chờ duyệt cấp 2", SC-4 hiển thị trạng thái đó, không có nút [Gửi], hồ sơ vẫn nằm trong danh sách việc (luật cứng 5) |
| AC-6 | Lỗi | Người duyệt từ chối ở bất kỳ cấp nào | Gọi `POST /api/proposals/{action_id}/reject` không kèm `reason` hoặc `reason` rỗng | Backend trả 422 `VALIDATION_ERROR`; có lý do thì đề xuất `REJECTED`, hồ sơ về "Phát hiện", engine tạo đề xuất mới |
| AC-7 | Lỗi | Tài khoản không có Q3 hoặc sai vai trò cấp | Gọi `POST /api/proposals/{action_id}/approve` | Backend trả 403 `ROLE_FORBIDDEN`; ghi nhật ký lần bị chặn |
| AC-8 | Biên | Đơn ORD-02186 ở IN_TRANSIT (120.990đ đang về, chưa tới hạn) | Một người có Q3 xác nhận "chờ" trên SC-3 | Gọi `POST /api/orders/ORD-02186/wait-confirmations` (M2, UC-06); ngoài ma trận, không phải duyệt, không mở hồ sơ, không đi qua SC-4; một người có Q3 được xác nhận nhiều đơn một lần, ghi tên từng đơn |
| AC-9 | Lỗi | Hồ sơ "Chờ duyệt" nhưng kiểm lại của luật chưa khớp hoặc thiếu bằng chứng bắt buộc | Người có Q3 xem nút [Duyệt] hoặc gọi trực tiếp `POST /api/proposals/{action_id}/approve` | Nút [Duyệt] bị khóa; gọi trực tiếp trả 422 `BUSINESS_RULE_VIOLATION`; hồ sơ giữ "Chờ duyệt" |
| AC-10 | Lỗi | Hồ sơ chưa "Đã duyệt" hoặc người gửi không phải người duyệt cấp cuối | Gọi `POST /api/proposals/{action_id}/send` | 409 `STATE_CONFLICT` hoặc 403 `ROLE_FORBIDDEN`; hệ thống không tự gửi; ghi nhật ký lần bị chặn |
| AC-11 | Biên | Tổng các hành động cùng hồ sơ hoặc tổng các hành động gửi cùng một bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá vượt 1.000.000đ | Hệ thống tra ma trận | Hành động được áp 2 cấp (R-M4-20) |
| AC-12 | Lỗi | Tài khoản dịch vụ AI gọi API ghi của M4 | Gọi approve, reject hoặc send | Backend trả 403 `ROLE_FORBIDDEN`; AI không duyệt, không tính cấp; ghi nhật ký |
| AC-13 | Biên | Người có Q2 đã sửa nháp hợp lệ (tùy chọn) | Người có Q2 nộp lại | Gọi `POST /api/proposals/{action_id}/submit`; hồ sơ vào "Chờ duyệt cấp 1"; không có bước bắt buộc lưu nháp của Q2 trước khi vào hàng chờ |
| AC-14 | Lỗi | Đề xuất đã đổi phiên bản hoặc bị thay thế (`stale`) | Gọi approve, reject hoặc send với `expected_version` cũ | Backend trả 409 `PROPOSAL_STALE`; tải lại `GET /api/orders/{order_id}` |

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Thời điểm vào hàng chờ | Hồ sơ "Chờ duyệt" sau khi người có Q2 lưu nháp | Nháp AI khớp kiểm lại vào thẳng "Chờ duyệt cấp 1"; bỏ bước bắt buộc người có Q2 xem, sửa, lưu nháp; sửa nháp tùy chọn (`PUT /api/proposals/{action_id}/draft`, lộ trình), khi đã sửa thì nộp lại qua `POST /api/proposals/{action_id}/submit` | Quyết định 19/12/2026 |
| Số người duyệt | Nêu chung 1 hoặc 2 cấp | ≤ 1.000.000đ, không đổi sổ sách: 1 cấp (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng); hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có, chargeback hoặc > 1.000.000đ: 2 cấp, hai tài khoản khác nhau (cấp 1 Quản lý `APPROVER_L1`, cấp 2 Chủ cửa hàng `APPROVER_L2`); người đã sửa nháp không duyệt cấp cuối; AI không duyệt, không tính cấp | Quyết định 19/12/2026 |
| Chống chia nhỏ | Chưa nêu trong use case | Ngưỡng 1.000.000đ tính trên tổng cùng hồ sơ và tổng cùng bên giữ tiền trong ngày đánh giá | Quyết định 19/12/2026 |
| Nút Duyệt | Không quy định khóa nút | Nút [Duyệt] khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng; gọi trực tiếp trả 422 `BUSINESS_RULE_VIOLATION` | Quyết định 19/12/2026 |
| Gửi | Duyệt và gửi chung trong luồng | Gửi là thao tác riêng của người duyệt cấp cuối qua `POST /api/proposals/{action_id}/send` (đề xuất v0.3, gửi mô phỏng, trạng thái `SENT`); hệ thống không tự gửi; nhật ký ghi tên người gửi | Quyết định 19/12/2026 |
| Xác nhận "chờ" IN_TRANSIT | Gọi API `hold-confirmation` của M2 | Gọi `POST /api/orders/{order_id}/wait-confirmations`; một người có Q3, ngoài ma trận, được xác nhận nhiều đơn một lần, ghi tên từng đơn (ORD-02186) | Quyết định 19/12/2026 |
| Đường dẫn API | Đường dẫn cũ `approvals`, `approvals/{case_id}/decisions`, `approvals/{case_id}/send` | `GET /api/merchants/{merchant_id}/proposals`, `GET /api/orders/{order_id}`, `POST /api/proposals/{action_id}/approve`, `POST /api/proposals/{action_id}/reject` kèm `reason`, `POST /api/proposals/{action_id}/send` | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Mã lỗi | `PERMISSION_DENIED`, `HARD_RULE_VIOLATION` (`details.rule`), `VALIDATION_ERROR` 400, `INVALID_STATE` | `ROLE_FORBIDDEN`; `DUPLICATE_APPROVER` (luật cứng 2); `SELF_APPROVAL_FORBIDDEN` (luật cứng 3); 422 `VALIDATION_ERROR`; 409 `STATE_CONFLICT` / `PROPOSAL_STALE` | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Ví dụ kiểm thử | AC-1 đến AC-5 cũ | ORD-00047 (418.460đ, không đổi sổ) một người duyệt rồi gửi; ORD-00373 (hoàn tiền 931.000đ, đổi sổ) hai người; ORD-01646 (cửa hàng một tài khoản) dừng ở "Chờ duyệt cấp 2"; ORD-02186 xác nhận "chờ" | Quyết định 19/12/2026 |
