# M4. Phê duyệt – 02. Use case và user story

Tài liệu đặc tả use case và user story của module M4 theo BRD v1.1. Module M4 có một use case tầng P0 là UC-08 và một user story là US-07; không có use case tầng P1.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md).

## 1. Danh sách use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-08 | Duyệt theo ma trận và gửi | Người có Q3 | Duyệt hoặc từ chối từng cấp; người duyệt cấp cuối gửi tới bên thứ ba (giả lập) | SC-4 | BR-21, BR-33 | P0 |

## 2. UC-08. Duyệt theo ma trận và gửi (P0)

### 2.1 Tiền điều kiện

1. Hồ sơ đang ở trạng thái "Chờ duyệt" và có nháp đã qua kiểm số liệu của bộ luật (đầu ra M3, luồng L1).
2. Hồ sơ đã chốt `so_cap_ap_dung`, `vai_tro_cap[]`, `matrix_version` từ bảng cấu hình C3 tại thời điểm vào "Chờ duyệt" (R-M4-16).
3. Người dùng đã đăng nhập; tài khoản được gán vai trò theo C2; phạm vi cửa hàng lấy từ phiên.
4. Người duyệt, người từ chối, người gửi có quyền Q3.

### 2.2 Luồng chính

1. Người có quyền xem mở SC-4; Giao diện gọi `GET /api/v1/approvals`; Backend lọc theo cửa hàng trong phiên và trả danh sách hồ sơ "Chờ duyệt", gồm "Chờ duyệt cấp N".
2. Giao diện hiển thị từng hồ sơ: mã hồ sơ, số cấp yêu cầu, cấp hiện tại, vai trò của cấp hiện tại, số tiền, trạng thái.
3. Người có Q3 chọn hồ sơ (ví dụ ORD-00047 cần 1 cấp; ORD-00373 cần 2 cấp).
4. Giao diện hiển thị chi tiết: nháp, số cấp yêu cầu, vai trò từng cấp, người đã duyệt cấp trước, phiên bản ma trận.
5. Người có Q3 bấm Duyệt cấp hiện tại.
6. Backend kiểm quyền Q3; kiểm tài khoản có vai trò của cấp hiện tại (R-M4-05); kiểm luật cứng 2 (R-M4-07); kiểm luật cứng 3 khi là cấp cuối của hồ sơ từ hai cấp (R-M4-08).
7. Bộ luật ghi nhận duyệt cấp `k` kèm tài khoản, thời điểm, phiên bản C3 (R-M4-11).
8. Nếu `k < so_cap_ap_dung`: hồ sơ giữ "Chờ duyệt", hiển thị "Chờ duyệt cấp `k+1`". Lặp bước 3 đến bước 7 với tài khoản khác có vai trò cấp `k+1`.
9. Nếu `k = so_cap_ap_dung`: hồ sơ chuyển "Đã duyệt".
10. Người duyệt cấp cuối (tài khoản vừa duyệt cấp cuối) bấm Gửi.
11. Backend kiểm tài khoản là người duyệt cấp cuối và hồ sơ ở "Đã duyệt"; gửi yêu cầu tới bên thứ ba giả lập; hồ sơ chuyển "Đã gửi" rồi tự động "Đang theo dõi".
12. Mọi bước ghi đều tạo bản ghi nhật ký kiểm toán (R-M4-09).

### 2.3 Luồng thay thế

| Mã | Điều kiện | Luồng |
|---|---|---|
| A1 | Người có Q3 chọn Từ chối | Nhập lý do bắt buộc; Backend kiểm lý do khác rỗng; ghi nhật ký; hồ sơ chuyển "Phát hiện" (R-M4-12) |
| A2 | Khoản IN_TRANSIT (ORD-02186) | Không đi qua SC-4: người có Q3 xác nhận "chờ" trên SC-3 (M3) qua `POST /api/v1/orders/{order_id}/hold-confirmation` (M2, UC-06); không mở hồ sơ, không tính cấp (R-M4-15, D-05) |
| A3 | Tài khoản chỉ có Q1 | Xem danh sách và chi tiết ở chế độ chỉ xem; không hiện nút Duyệt, Từ chối, Gửi |
| A4 | Hồ sơ "Đã duyệt" nhưng người xem không phải người duyệt cấp cuối | Chỉ hiện thông tin; nút Gửi không hiện; gọi API gửi trả 403 |

### 2.4 Ngoại lệ

| Mã | Tình huống | Xử lý |
|---|---|---|
| E1 | Tài khoản không có Q3 gọi API duyệt, từ chối, gửi | 403 `PERMISSION_DENIED` (`details.required = Q3`); ghi nhật ký lần bị chặn |
| E2 | Tài khoản A đã duyệt cấp 1, A duyệt tiếp cấp 2 (ORD-00373) | 403 `HARD_RULE_VIOLATION` (`details.rule = 2`, luật cứng 2); hồ sơ giữ "Chờ duyệt cấp 2" |
| E3 | Tài khoản B đã sửa nháp duyệt cấp cuối của hồ sơ cần 2 cấp | 403 `HARD_RULE_VIOLATION` (`details.rule = 3`, luật cứng 3) |
| E4 | Cửa hàng chỉ có một tài khoản có Q3, hồ sơ cần 2 cấp (ORD-01646) | Duyệt cấp 1 được ghi; không có tài khoản hợp lệ cho cấp 2; hồ sơ dừng ở "Chờ duyệt cấp 2", vẫn trong danh sách việc (luật cứng 5) |
| E5 | Từ chối không kèm lý do | 400 `VALIDATION_ERROR`; hồ sơ không đổi trạng thái |
| E6 | Hồ sơ không ở "Chờ duyệt" khi gọi duyệt | 409 `INVALID_STATE` |
| E7 | Gửi khi hồ sơ chưa "Đã duyệt" hoặc người gửi không phải người duyệt cấp cuối | 409 `INVALID_STATE` hoặc 403 `PERMISSION_DENIED` |
| E8 | Bộ luật không tìm được dòng C3 khớp hoặc vai trò cấp thiếu Q3 | 422 `BUSINESS_RULE_VIOLATION`; hồ sơ không vào "Chờ duyệt" |
| E9 | Bên thứ ba giả lập không phản hồi khi gửi | Cần xác nhận: trạng thái hồ sơ và cách thử lại (bên xác nhận: nhóm sản phẩm) |
| E10 | Tài khoản dịch vụ AI gọi API ghi của M4 | 403 `HARD_RULE_VIOLATION` (`details.rule = 1`, luật cứng 1) |

### 2.5 Hậu điều kiện

1. Hồ sơ ở đúng một trạng thái: "Chờ duyệt" (kèm nhãn "Chờ duyệt cấp N" nếu chưa đủ cấp), "Đã duyệt", "Đã gửi" rồi "Đang theo dõi", hoặc "Phát hiện" nếu bị từ chối.
2. Mỗi cấp đã duyệt gắn một tài khoản khác nhau; không có cấp nào do AI duyệt.
3. Hồ sơ "Đã gửi" có bản ghi gửi tới bên thứ ba giả lập và bản ghi nhật ký.
4. Hồ sơ dừng ở "Chờ duyệt cấp N" vẫn nằm trong danh sách việc.
5. Nhật ký kiểm toán có bản ghi cho mọi thao tác và mọi lần bị chặn.

## 3. User story

**US-07** (UC-08, P0). Vai trò: người có Q3. Nhu cầu: duyệt hồ sơ theo đúng số cấp và vai trò ma trận quy định; người duyệt cấp cuối gửi. Mục đích: không tài khoản nào tự duyệt; không hồ sơ nào thiếu cấp.

Tiêu chí nghiệm thu:

| Mã | Loại | Cho trước | Khi | Thì |
|---|---|---|---|---|
| AC-1 | Thường | Nháp đòi 418.460đ của ORD-00047 đạt kiểm, không thay đổi sổ sách | Hệ thống tra ma trận | Hồ sơ cần 1 cấp, vai trò cấp 1 là Quản lý; tài khoản duyệt cấp 1 là người duyệt cấp cuối và thực hiện gửi |
| AC-2 | Biên | Nháp hoàn 931.000đ của ORD-00373 có bút toán thay đổi sổ sách | Tra ma trận | Hồ sơ cần 2 cấp (dòng thay đổi sổ sách của mức sàn) dù số tiền dưới 1.000.000đ |
| AC-3 | Lỗi | ORD-00373 đã được tài khoản A duyệt cấp 1 | Tài khoản A duyệt cấp 2 | Backend trả lỗi 403 `HARD_RULE_VIOLATION` (`details.rule = 2`, luật cứng 2), hồ sơ giữ "Chờ duyệt cấp 2", nhật ký ghi lần bị chặn |
| AC-4 | Lỗi | Tài khoản B đã sửa nháp của một hồ sơ cần 2 cấp | B duyệt cấp cuối | Backend trả lỗi 403 `HARD_RULE_VIOLATION` (`details.rule = 3`, luật cứng 3) |
| AC-5 | Biên | ORD-01646 cần đòi 2.483.020đ tại MCH-030; cửa hàng chỉ có một tài khoản, được gán cả vai trò Quản lý và Chủ cửa hàng; tài khoản đó đã duyệt cấp 1 | Không có tài khoản hợp lệ khác cho cấp 2 | Hồ sơ dừng ở "Chờ duyệt cấp 2", SC-4 hiển thị trạng thái đó, hồ sơ vẫn nằm trong danh sách việc (luật cứng 5) |
| AC-6 | Lỗi | Người duyệt từ chối ở bất kỳ cấp nào | Gửi từ chối không kèm lý do | Backend từ chối với lỗi 400 `VALIDATION_ERROR`; có lý do thì hồ sơ về "Phát hiện" |
| AC-7 | Lỗi | Tài khoản không có Q3 | Gọi API duyệt | Backend trả lỗi 403 |
