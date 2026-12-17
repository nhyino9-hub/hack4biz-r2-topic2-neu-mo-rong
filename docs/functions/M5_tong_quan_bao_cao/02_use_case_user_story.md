# M5. Tổng quan và báo cáo – 02. Use case và user story

File đặc tả use case và user story module M5: bảng UC, luồng của từng UC P0, UC P1 viết gọn, user story kèm tiêu chí nghiệm thu "Cho trước – Khi – Thì". Nguồn: trích BRD v1.1 cho module M5.

## 1. Bảng use case

| Mã | Use case | Actor chính | Màn hình | BR | Tầng |
|---|---|---|---|---|---|
| UC-02 | Xem tổng quan, chỉ số và bản đồ tiền | Người có Q1 | SC-1 | BR-01, BR-02 | P0 |
| UC-03 | Xem dự báo tiền về | Người có Q1 | SC-3; SC-11 | BR-07, BR-08, BR-09 | P0, P1 |
| UC-12 | Xem sức khỏe dòng tiền và gửi bản tóm tắt cho VPBank | Người có Q1; người có Q5 (gửi); AI (L2) | SC-10; SC-6 | BR-12, BR-13 | P1 |
| UC-13 | Tạo báo cáo đối soát theo kỳ | Người có Q1; AI (L2) | SC-9 | BR-06 | P0 |

Phần UC-03 thuộc M5 là lịch theo ngày, tuần tại SC-11 (P1); phần từng đơn tại SC-3 thuộc M3, M5 chỉ cung cấp lại công thức F-02a. Phần gửi bản tóm tắt tại SC-6 thuộc N/M6.

## 2. UC-02. Xem tổng quan, chỉ số và bản đồ tiền (P0)

- **Actor chính:** người có Q1 (Kế toán, Quản lý, Chủ cửa hàng). RM xem chỉ đọc trên SC-1 (P1).
- **Tiền điều kiện:** tài khoản đăng nhập; phạm vi cửa hàng lấy từ phiên; có kết quả đối soát tại ngày đánh giá P-01; cấu hình C5, C6 đọc được.
- **Luồng chính:**
  1. Người dùng mở SC-1.
  2. Backend kiểm quyền Q1 và phạm vi cửa hàng từ phiên.
  3. Backend đọc kết quả đối soát M2 tại ngày đánh giá P-01 và kết quả F-12 nếu đang mô phỏng.
  4. Hệ thống tính 6 chỉ số theo cửa hàng và theo kênh từ dữ liệu M2; tách khoản phi bán hàng.
  5. Hệ thống dựng bản đồ tiền theo bên giữ: trong hạn, quá hạn, kèm hạn và số tiền; tiền của khách đang giữ hiển thị riêng.
  6. Hệ thống kiểm bất biến: tổng các bên giữ bằng tổng đang về cộng quá hạn.
  7. Hệ thống dựng danh sách việc theo thứ tự QT, gắn vai trò phụ trách từ C5.
  8. Giao diện hiển thị số liệu, bộ lọc trạng thái, kênh, bên giữ tiền, mã nguyên nhân; thanh trên chung hiển thị nhãn "Mô phỏng" nếu áp dụng; nút [Nạp dữ liệu] hiển thị cho tài khoản có Q2 và mở SC-8.
- **Luồng thay thế:**
  - 2a. Tài khoản thiếu Q1: trả 403 `PERMISSION_DENIED`, giao diện hiện thông báo không đủ quyền.
  - 4a. Cửa hàng chưa có dữ liệu đối soát: hiển thị trạng thái rỗng, tổng bằng 0.
  - 6a. Bất biến lệch: chặn hiển thị, trả 422, ghi nhật ký.
  - 8a. Người dùng đổi bộ lọc: gọi lại API kèm tham số lọc, không đổi số liệu gốc.
- **Ngoại lệ:** mất kết nối Backend: giao diện hiện trạng thái lỗi, có nút tải lại. Khoản IN_TRANSIT nằm trong nhóm trong hạn, nhãn "Chờ", không có nút khiếu nại.
- **Hậu điều kiện:** người dùng thấy đủ 6 chỉ số, bản đồ tiền và danh sách việc; không có thao tác ghi nào được thực hiện.

## 3. UC-03. Xem dự báo tiền về (P0, P1)

- **Actor chính:** người có Q1.
- **Phần P0 (SC-3):** thuộc M3; M5 không có màn hình riêng. Công thức ngày tiền về dự kiến và số tiền ròng do M2 (F-02a) tính.
- **Phần P1 (SC-11):**
  - **Tiền điều kiện:** có kết quả F-02a; ngày đánh giá P-01; tham số P-02, P-03, P-04.
  - **Luồng chính:**
    1. Người dùng mở SC-11.
    2. Backend kiểm Q1 và phạm vi cửa hàng.
    3. Backend lấy khoản dự kiến từ F-02a, gom theo ngày hoặc theo tuần.
    4. Hệ thống tách đơn quá hạn thành nhóm riêng; loại đơn đã có dòng tiền khỏi nhóm "dự kiến".
    5. Giao diện hiển thị bảng theo ngày hoặc tuần, nhóm quá hạn tách riêng.
  - **Luồng thay thế:** 3a. Không có khoản dự kiến: trạng thái rỗng. 4a. Chọn chế độ tuần: gom lại theo tuần bằng cùng công thức.
  - **Ngoại lệ:** ngày dự kiến rơi vào ngày nghỉ (P-02, nghỉ 02/09/2026): ngày gốc là ngày làm việc kế tiếp. Thiếu quyền Q1: 403.
  - **Hậu điều kiện:** lịch hiển thị đúng, quá hạn tách riêng, không có phần AI.

## 4. UC-13. Tạo báo cáo đối soát theo kỳ (P0)

- **Actor chính:** người có Q1; AI luồng L2.
- **Tiền điều kiện:** người dùng có Q1; phiên đăng nhập hợp lệ; kết quả đối soát của kỳ đã có.
- **Luồng chính:**
  1. Người dùng mở SC-9 và chọn kỳ báo cáo.
  2. Backend kiểm Q1, phạm vi cửa hàng; kiểm kỳ hợp lệ.
  3. Backend lấy kết quả đối soát của kỳ từ M2, hồ sơ và trạng thái duyệt từ M3, M4.
  4. Hệ thống dựng ba khối: tổng quan, vấn đề còn tồn, việc đã xử lý; kiểm tổng khớp màn tổng quan cùng kỳ (KPI-08).
  5. Backend gửi chỉ số đã tính, dữ liệu đã che cho AI (L2), yêu cầu tóm tắt 3 ý.
  6. Bộ luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; khớp thì nhận, lệch thì chặn.
  7. Giao diện hiển thị báo cáo và tóm tắt 3 ý; lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật.
- **Luồng thay thế:**
  - 2a. Thiếu Q1: trả 403.
  - 2b. Kỳ sai định dạng: trả 400.
  - 3a. Kỳ không có dữ liệu: hiển thị trạng thái rỗng, tổng bằng 0.
  - 5a. Dữ liệu và luật không đổi so với lần lưu: dùng lại tóm tắt đã lưu, không gọi lại AI.
  - 6a. AI không phản hồi: báo cáo vẫn đủ số liệu, chỉ thiếu phần tóm tắt; API AI trả 503.
  - 6b. Đầu ra AI lệch số: chặn tóm tắt, giữ số liệu luật, ghi nhật ký.
- **Ngoại lệ:** tổng báo cáo lệch màn tổng quan cùng kỳ: chặn, trả 422. Mất kết nối: hiện trạng thái lỗi.
- **Hậu điều kiện:** báo cáo có ba khối; tổng khớp màn tổng quan cùng kỳ; tóm tắt 3 ý khi AI phản hồi hợp lệ.

## 5. UC-12. Xem sức khỏe dòng tiền và gửi bản tóm tắt cho VPBank (P1 — viết gọn)

- **Actor chính:** người có Q1; người có Q5 (gửi); AI (L2). RM xem chỉ đọc trên SC-10 (P1).
- **Luồng chính:**
  1. Người dùng mở SC-10.
  2. Backend kiểm Q1, phạm vi cửa hàng, đọc dữ liệu M2 và tham số P-10.
  3. Hệ thống tính CS1–CS5, xếp hạng Ổn định / Cần theo dõi / Cần xử lý kèm lý do; nhóm thiếu dữ liệu ghi "Chưa đủ dữ liệu".
  4. Backend gửi chỉ số đã tính cho AI (L2) tóm tắt 3 ý; luật kiểm lại đầu ra.
  5. Người dùng xem kết quả; người có Q1 xem trước bản tóm tắt, người có Q5 gửi bản tóm tắt mô phỏng cho VPBank tại SC-6 khi đồng ý chia sẻ đang bật (F-14); SC-10 chỉ có liên kết sang SC-6.
- **Luồng thay thế:** AI không phản hồi: vẫn hiện CS1–CS5 và xếp hạng. Ngưỡng P-10 đổi: xếp hạng đổi theo. Đồng ý chia sẻ đang tắt: không gửi. Thiếu Q1: 403.
- **Hậu điều kiện:** người dùng thấy CS1–CS5, xếp hạng kèm lý do; bản tóm tắt chỉ gửi mô phỏng khi đồng ý bật.

## 6. User story và tiêu chí nghiệm thu

### US-02 (UC-03, P0)

Vai trò: người có Q1. Nhu cầu: biết số tiền ròng và ngày tiền về dự kiến của từng đơn. Mục đích: xác định đơn quá hạn.

- Cho trước ORD-00047 (đặt 02/09/2026, COD qua J&T thu 436.000đ, hợp đồng 1,5% + 11.000đ, SLA 7 ngày làm việc); Khi chạy đối soát tại ngày đánh giá 02/12/2026; Thì số cần đòi là 418.460đ, ngày dự kiến 14/09/2026, đơn quá hạn.
- Cho trước đơn đặt vào ngày nghỉ hoặc sau giờ chốt của hợp đồng; Khi tính ngày dự kiến; Thì ngày bắt đầu là ngày làm việc kế tiếp. (ca biên)
- Cho trước ORD-02186 có ngày dự kiến 02/12/2026; Khi chạy đối soát tại ngày đánh giá 02/12/2026; Thì đơn chưa quá hạn vì ân hạn kéo dài đến hết 03/12/2026. (ca biên)

### US-03 (UC-02, P0)

Vai trò: người có Q1. Nhu cầu: thấy tiền đang nằm ở bên nào, số tiền và hạn. Mục đích: biết cần nhắc bên giữ tiền nào.

- Cho trước MCH-018 sau đối soát; Khi mở SC-1; Thì thấy đủ 6 chỉ số (tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa xử lý, tiền đang rủi ro, tuổi nợ) theo cửa hàng và theo kênh, và tổng tiền theo từng bên giữ kèm hạn, tách trong hạn với quá hạn.
- Cho trước bản đồ tiền; Khi đối chiếu với kết quả đối soát; Thì tổng các bên giữ bằng tổng đang về cộng quá hạn; ORD-02186 nằm ở nhóm trong hạn. (ca biên)
- Cho trước tài khoản chỉ có Q1; Khi mở SC-1; Thì xem được số liệu và không có nút thao tác ghi. (ca biên)

Bổ sung điều kiện thiếu quyền: Cho trước tài khoản không có Q1; Khi gọi API tổng quan; Thì trả 403 và không hiện số liệu. (ca lỗi)

### US-13 (UC-13, P0)

Vai trò: người có Q1. Nhu cầu: báo cáo đối soát theo kỳ. Mục đích: báo cáo cho đối tác hoặc kế toán.

- Cho trước kỳ đã chọn; Khi tạo báo cáo tại SC-9; Thì có tổng quan, vấn đề còn tồn, việc đã xử lý; số trùng màn tổng quan cùng kỳ (KPI-08).
- Cho trước dịch vụ AI lỗi; Khi tạo báo cáo; Thì báo cáo vẫn đủ số liệu, chỉ thiếu phần tóm tắt (L2). (ca lỗi)

Bổ sung điều kiện lệch số AI: Cho trước đầu ra AI chứa số tiền khác chỉ số của luật; Khi kiểm lại; Thì chặn phần tóm tắt, giữ số liệu luật, ghi nhật ký. (ca lỗi)
