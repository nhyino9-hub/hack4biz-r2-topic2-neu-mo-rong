# M3. Hồ sơ xử lý – 04. Wireframe

Tài liệu đặc tả màn hình SC-3 của module M3: mục đích, quyền truy cập, bố cục khối văn bản, thành phần, hành động theo quyền và trạng thái màn hình. Dữ liệu mẫu lấy từ 4 tình huống demo tại BRD 8.4; số 300.000đ của ORD-00047 là dữ liệu kịch bản kiểm thử. SC-2 (M2) mở SC-3; dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc đọc từ GET /api/v1/orders/{order_id} (M2), dữ liệu hồ sơ đọc từ GET /api/v1/cases/{case_id} (M3, nếu có).

### SC-3. Chi tiết đơn và hồ sơ

| Thuộc tính | Giá trị |
|---|---|
| Module | M3 |
| Tầng | P0 (P1: tính lại "còn thiếu" khi nạp sao kê mới) |
| Mục đích | Xem chi tiết một đơn và hồ sơ: dòng gốc, công thức, bằng chứng, nguyên nhân, hướng xử lý, vai trò phụ trách, khung AI L1, vòng đời, phản hồi hãng, chứng từ, xác nhận "chờ" và đóng hồ sơ |
| Quyền truy cập | Q1 xem; Q2 "Sửa nháp và nhập liệu" gồm sửa nháp, tạo nháp thủ công, ghi nhận "Hãng đã phản hồi"; Q3 xác nhận "chờ" với khoản IN_TRANSIT (qua API M2) và duyệt; Q4 đóng hồ sơ; Q5 không thêm quyền trên màn hình này; RM không truy cập SC-3 (BR-26: RM chỉ xem SC-1, SC-5, SC-10) |
| API nguồn | GET /api/v1/orders/{order_id} (M2); GET /api/v1/cases/{case_id}; GET /api/v1/cases/{case_id}/documents; POST /api/v1/ai/explain-draft; PUT /api/v1/cases/{case_id}/draft; POST /api/v1/cases/{case_id}/carrier-response; POST /api/v1/cases/{case_id}/close; POST /api/v1/orders/{order_id}/hold-confirmation (M2) |

**Bố cục**

![SC-3. Chi tiết đơn và hồ sơ](../../wireframe/html/img/SC-3.png)

Bản HTML: [SC-3.html](../../wireframe/html/SC-3.html)

Trạng thái khoản còn trong hạn (ORD-02186, IN_TRANSIT; xác nhận "chờ", không mở hồ sơ):

![SC-3. Chi tiết đơn – khoản trong hạn ORD-02186](../../wireframe/html/img/SC-3b.png)

Bản HTML: [SC-3b.html](../../wireframe/html/SC-3b.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Mã màn hình, mã đơn, mã cửa hàng, kênh, ưu tiên | SC-3 · ORD-00047 · MCH-018 · COD qua J&T · Ưu tiên 1 | GET /api/v1/orders/{order_id} (M2) |
| Đầu trang | Nhãn trạng thái, hướng xử lý, số theo dõi, ngày đánh giá | Đang theo dõi; Thu về; Còn thiếu 118.460đ; 02/12/2026 (P-01) | GET /api/v1/cases/{case_id} |
| Khối tiền | COD đã thu, phí hãng, số cần đòi, ngày tiền về dự kiến, hạn | 436.000đ; 17.540đ; 418.460đ; 14/09/2026; hạn 15/09/2026; quá hạn từ 16/09/2026 | GET /api/v1/orders/{order_id} (M2) |
| Khối tiền | Đã về theo sao kê, còn thiếu (hướng Thu về) | 300.000đ; 118.460đ | GET /api/v1/orders/{order_id} (M2) |
| Dòng gốc | Liên kết dòng dữ liệu gốc của từng con số | Vận đơn, COD 436.000đ, phí hãng 17.540đ | GET /api/v1/orders/{order_id} (M2) |
| Công thức | Công thức F-02a, số cần đòi, còn thiếu | 436.000đ − 17.540đ = 418.460đ; 418.460đ − 300.000đ = 118.460đ | GET /api/v1/orders/{order_id} (M2) |
| Nguyên nhân | Mã nguyên nhân, độ tin cậy | COD_NOT_REMITTED; Cao | GET /api/v1/orders/{order_id} (M2) |
| Bằng chứng | Danh sách bằng chứng, tham chiếu | Vận đơn J&T; dòng sao kê 300.000đ | GET /api/v1/orders/{order_id} (M2) |
| Phân công | Nhóm việc (nhãn), vai trò phụ trách (C5) | carrier_ops; Kế toán | GET /api/v1/cases/{case_id} |
| Hướng xử lý | Hướng theo mã nguyên nhân, số theo dõi, ý nghĩa "Đã gửi" (D-15) | Thu về; Còn thiếu = số cần thu − số đã về theo sao kê; Đã gửi = đã gửi yêu cầu cho bên giữ tiền | GET /api/v1/cases/{case_id} |
| Hành động | Hành động theo bảng QT, đường duyệt | QT-03 đối soát vận đơn, yêu cầu bảng kê nộp tiền; 1 cấp, cấp 1 Quản lý | GET /api/v1/cases/{case_id} |
| Khung AI (L1) | Nhãn AI, giải thích tiếng Việt, bằng chứng, độ tin cậy | "Do AI soạn, cần người duyệt"; giải thích theo ORD-00047; Cao | POST /api/v1/ai/explain-draft |
| Khung AI (L1) | Nháp và trạng thái nháp | Nháp gửi J&T: mã vận đơn (Cần xác nhận), ngày giao (Cần xác nhận), số tiền đã thu 436.000đ, đề nghị bảng kê; trạng thái Nháp | POST /api/v1/ai/explain-draft; PUT /api/v1/cases/{case_id}/draft |
| Khung AI (L1) | Ca mơ hồ TRANSFER_UNMATCHED (ví dụ minh họa D-18) | Hai ứng viên do luật liệt kê kèm tín hiệu (số tiền, thời điểm, tên người chuyển); AI xếp hạng giả thuyết và giải thích bằng chứng, độ tin cậy do luật tính; không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp | POST /api/v1/ai/explain-draft |
| Hãng đã phản hồi | Ngày, nội dung phản hồi, người ghi nhận | Chưa ghi nhận (trống) | GET /api/v1/cases/{case_id}; POST /api/v1/cases/{case_id}/carrier-response |
| Vòng đời | Bảy trạng thái, cấp đang chờ | Phát hiện, Chờ duyệt cấp 1, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng | GET /api/v1/cases/{case_id} |
| Chứng từ C4 | Danh sách chứng từ bắt buộc theo hướng và trạng thái | Chưa có (hồ sơ chưa vào "Chờ xác nhận đóng"); Thu về: dòng sao kê khớp; Hoàn trả: chứng từ hoàn tiền + quyết định đã duyệt; Chỉnh sổ: bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt; xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền | GET /api/v1/cases/{case_id}/documents |
| Xác nhận chờ | Nhãn IN_TRANSIT, chọn ngày chờ, nút xác nhận | ORD-02186: Chưa tới hạn, không đòi; dự kiến 02/12/2026, hạn 03/12/2026 | POST /api/v1/orders/{order_id}/hold-confirmation (M2, UC-06) |
| Hành động | Nút theo quyền | Giải thích, Soạn nháp, Ghi nhận phản hồi, Xác nhận chờ, Xác nhận đóng | Các API ghi tương ứng |
| Ngoại lệ tranh chấp thẻ (CHARGEBACK) | Ngân hàng nhận thanh toán thẻ xử lý tranh chấp; hồ sơ bằng chứng, hạn phản hồi; cửa hàng duyệt và gửi theo ma trận | Mã CHARGEBACK; đếm ngược hạn phản hồi (P-09); không thêm vai trò mới (D-20) | GET /api/v1/cases/{case_id} |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem chi tiết đơn và hồ sơ | Q1 | Hiển thị khối tiền, dòng gốc, công thức, bằng chứng, nguyên nhân, vai trò phụ trách, vòng đời | 403 `PERMISSION_DENIED`; 403 `CROSS_TENANT_DENIED`; 404 `NOT_FOUND` |
| Bấm giải thích | Q1 | Gọi AI L1; hiển thị giải thích đã kiểm lại kèm bằng chứng, độ tin cậy | 403 `PERMISSION_DENIED`; AI không phản hồi trả 503 `AI_UNAVAILABLE` nhưng số liệu luật vẫn hiện |
| Soạn nháp | Q2 | AI L1 soạn nháp từ kết quả luật; lưu ở trạng thái nháp; không gửi | 403 `PERMISSION_DENIED`; 422 `BUSINESS_RULE_VIOLATION` nếu số liệu đầu ra lệch giá trị luật (`details.gia_tri_luat`, `details.gia_tri_ai`; chặn nháp) |
| Sửa nháp | Q2 | Lưu nội dung người sửa; giữ trạng thái nháp | 403 `PERMISSION_DENIED`; 409 `INVALID_STATE` hồ sơ không còn ở "Phát hiện" hoặc nháp đã chuyển duyệt |
| Lưu nháp | Q2 | Luật kiểm lại số tiền, ngày, mã; khớp thì hệ thống tra ma trận C3 và chuyển "Chờ duyệt" kèm cấp đang chờ | 403 `PERMISSION_DENIED`; 422 `BUSINESS_RULE_VIOLATION` lệch số liệu luật, hồ sơ không chuyển "Chờ duyệt"; 409 `INVALID_STATE` sai trạng thái |
| Ghi nhận "Hãng đã phản hồi" | Q2 | Lưu ngày, nội dung; không đổi trạng thái, không đổi "còn thiếu" | 403 `PERMISSION_DENIED`; 400 `VALIDATION_ERROR` thiếu ngày hoặc nội dung; 409 `INVALID_STATE` hồ sơ "Đã đóng" |
| Xác nhận "chờ" với khoản IN_TRANSIT | Q3 | Gọi POST /api/v1/orders/{order_id}/hold-confirmation (M2, UC-06); lưu xác nhận "chờ đến ngày X"; không mở hồ sơ, không phải duyệt | 403 `PERMISSION_DENIED`; 422 `BUSINESS_RULE_VIOLATION` đơn không phải IN_TRANSIT (theo M2) |
| Xác nhận đóng | Q4 | Chuyển "Đã đóng" khi hồ sơ "Chờ xác nhận đóng" và đủ chứng từ C4 | 403 `PERMISSION_DENIED`; 409 `INVALID_STATE` sai trạng thái; 422 `BUSINESS_RULE_VIOLATION` thiếu chứng từ C4 (`details.chung_tu_con_thieu`); 404 `NOT_FOUND` |
| Duyệt, từ chối, gửi | – | Không có trên SC-3; thực hiện tại SC-4 (M4) | – |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Hồ sơ không tồn tại hoặc không thuộc cửa hàng: thông báo "Không tìm thấy hồ sơ" kèm mã đơn; đơn NONE, IN_TRANSIT: hiển thị kết quả đơn, nhãn "Chưa tới hạn, không đòi" với IN_TRANSIT và ghi chú "không mở hồ sơ" |
| Đang tải | Khung xám từng vùng: khối tiền, vòng đời, chứng từ; nút hành động ở trạng thái chờ |
| Lỗi | Thông báo lỗi theo mẫu `{"error": {"code", "message", "details"}}`; nêu mã lỗi, lý do, không xóa số liệu đã hiển thị; 403, 404, 409, 422 hiển thị thông báo tương ứng |
| AI không phản hồi | Khung AI hiển thị "AI không phản hồi: số liệu của luật vẫn hiển thị" (503 `AI_UNAVAILABLE`); khối tiền, dòng gốc, công thức, bằng chứng, nguyên nhân của luật vẫn hiển thị đầy đủ; nút Soạn nháp chuyển sang tạo nháp thủ công cho người có Q2 |
| Chỉ xem (RM hoặc thiếu quyền) | RM: không truy cập SC-3 (BR-26). Tài khoản có Q1 nhưng thiếu quyền ghi: ẩn hoặc khóa nút Soạn nháp, Sửa nháp, Lưu nháp, Ghi nhận phản hồi, Xác nhận chờ, Xác nhận đóng; gọi API ghi trực tiếp trả 403 và ghi nhật ký |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung (M2), áp dụng cho mọi màn hình đọc kết quả đối soát; SC-3 không có ô chọn mô phỏng riêng. Trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả 409 `INVALID_STATE`. Ngày đánh giá hiển thị theo chế độ đang xem, mốc T3 04/12/2026 không ghi đè chế độ chuẩn P-01 02/12/2026 |
