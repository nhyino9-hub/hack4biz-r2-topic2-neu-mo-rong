# M3. Hồ sơ xử lý – 04. Wireframe

Tài liệu đặc tả màn hình SC-3 của module M3: mục đích, quyền truy cập, bố cục khối văn bản, thành phần, hành động theo quyền và trạng thái màn hình. Dữ liệu mẫu lấy từ 4 tình huống demo tại BRD 8.4; số 300.000đ của ORD-00047 là dữ liệu kịch bản kiểm thử. SC-2 (M2) mở SC-3; dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc đọc từ GET /api/orders/{order_id} (M2), dữ liệu hồ sơ đọc từ GET /api/orders/{order_id} (M3, nếu có).

### SC-3. Chi tiết đơn và hồ sơ

| Thuộc tính | Giá trị |
|---|---|
| Module | M3 |
| Tầng | P0 (P1: tính lại "còn thiếu" khi nạp sao kê mới) |
| Mục đích | Xem chi tiết một đơn và hồ sơ: khối AI "Kết luận và đề xuất" ở đầu, khối tiền, công thức và dòng gốc, bằng chứng, lịch sử và nhật ký; người phụ trách có tên, vòng đời, phản hồi hãng, chứng từ, xác nhận "chờ" và đóng hồ sơ |
| Quyền truy cập | Q1 xem; Q2 "Sửa nháp và nhập liệu" gồm sửa nháp (tùy chọn trước khi duyệt), tạo nháp thủ công khi AI không phản hồi, ghi nhận "Hãng đã phản hồi"; Q3 xác nhận "chờ" với khoản IN_TRANSIT (qua API M2, nhiều đơn một lần) và duyệt, từ chối, gửi theo vai trò C3; Q4 đóng hồ sơ; Q5 không thêm quyền trên màn hình này; RM không truy cập SC-3 (BR-26: RM chỉ xem SC-1, SC-5, SC-10). AI không phải người duyệt, không tính là một cấp |
| API nguồn | GET /api/orders/{order_id} (M2); GET /api/orders/{order_id}; GET /api/proposals/{action_id}/documents; POST /api/orders/{order_id}/explain (AI L1 tự chạy khi hồ sơ mở hoặc dữ liệu nguồn đơn đổi; nút "Tạo lại giải thích" gọi sinh lại); PUT /api/proposals/{action_id}/draft; POST /api/proposals/{action_id}/carrier-response; POST /api/proposals/{action_id}/close; POST /api/orders/{order_id}/wait-confirmations (M2); API M4 (duyệt, từ chối, gửi) |

**Bố cục**

![SC-3. Chi tiết đơn và hồ sơ](../../wireframe/html/img/SC-3.png)

Bản HTML: [SC-3.html](../../wireframe/html/SC-3.html)

Trạng thái khoản còn trong hạn (ORD-02186, IN_TRANSIT; xác nhận "chờ", không mở hồ sơ):

![SC-3. Chi tiết đơn – khoản trong hạn ORD-02186](../../wireframe/html/img/SC-3b.png)

Bản HTML: [SC-3b.html](../../wireframe/html/SC-3b.html)

**Bố cục theo thứ tự từ trên xuống**

1. Khối AI "Kết luận và đề xuất": kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách, mức ưu tiên, nháp (sửa được nếu có Q2), nhãn "Do AI soạn, cần người duyệt", nút [Duyệt] [Từ chối] [Gửi] theo quyền và trạng thái.
2. Khối tiền: số còn phải xử lý theo hướng, ngày dự kiến, hạn.
3. Công thức và dòng gốc (mở rộng được).
4. Bằng chứng.
5. Lịch sử và nhật ký.

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Mã màn hình, mã đơn, mã cửa hàng, kênh, ưu tiên | SC-3 · ORD-00047 · MCH-018 · COD qua J&T · Ưu tiên 1 | GET /api/orders/{order_id} (M2) |
| Đầu trang | Nhãn trạng thái, hướng xử lý, số theo dõi, ngày đánh giá | Đang theo dõi; Thu về; Còn thiếu 118.460đ; 02/12/2026 (P-01) | GET /api/orders/{order_id} |
| Khối 1 – AI "Kết luận và đề xuất" | Kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách, mức ưu tiên | Giải thích theo ORD-00047; COD_NOT_REMITTED; yêu cầu J&T nộp bảng kê; người phụ trách là tài khoản Kế toán mặc định của MCH-018 theo C5; Cao | POST /api/orders/{order_id}/explain (AI L1 tự chạy) |
| Khối 1 – AI "Kết luận và đề xuất" | Nhãn AI, độ tin cậy, nút "Tạo lại giải thích" | "Do AI soạn, cần người duyệt"; Cao; nút "Tạo lại giải thích" chỉ sinh lại | POST /api/orders/{order_id}/explain |
| Khối 1 – AI "Kết luận và đề xuất" | Nháp và trạng thái nháp; sửa được nếu có Q2 | Nháp gửi J&T: mã vận đơn (Cần xác nhận), ngày giao (Cần xác nhận), số tiền đã thu 436.000đ, đề nghị bảng kê; trạng thái Nháp; nút [Sửa nháp] hiện với Q2 trước khi duyệt | POST /api/orders/{order_id}/explain; PUT /api/proposals/{action_id}/draft |
| Khối 1 – AI "Kết luận và đề xuất" | Nút [Duyệt] [Từ chối] [Gửi] theo quyền và trạng thái | Hồ sơ 1 cấp: người có Q3 theo C3 duyệt (ORD-00047: Quản lý); hồ sơ 2 cấp: Quản lý duyệt cấp 1, Chủ cửa hàng duyệt cấp 2 (ORD-00373); [Duyệt] vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng bắt buộc; [Gửi] là thao tác riêng của người duyệt cấp cuối | API M4 (duyệt, từ chối, gửi) |
| Khối 1 – AI "Kết luận và đề xuất" | Ca mơ hồ TRANSFER_UNMATCHED (ví dụ minh họa D-18) | Hai ứng viên do luật liệt kê kèm tín hiệu (số tiền, thời điểm, tên người chuyển); AI xếp hạng giả thuyết và giải thích bằng chứng, độ tin cậy do luật tính; không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp | POST /api/orders/{order_id}/explain |
| Khối 2 – Tiền | COD đã thu, phí hãng, số cần đòi, ngày dự kiến, hạn | 436.000đ; 17.540đ; 418.460đ; 14/09/2026; hạn 15/09/2026; quá hạn từ 16/09/2026 | GET /api/orders/{order_id} (M2) |
| Khối 2 – Tiền | Đã về theo sao kê, còn thiếu (hướng Thu về), số còn phải xử lý theo hướng | 300.000đ; 118.460đ | GET /api/orders/{order_id} (M2) |
| Khối 3 – Công thức và dòng gốc (mở rộng được) | Công thức F-02a, số cần đòi, còn thiếu | 436.000đ − 17.540đ = 418.460đ; 418.460đ − 300.000đ = 118.460đ | GET /api/orders/{order_id} (M2) |
| Khối 3 – Công thức và dòng gốc (mở rộng được) | Liên kết dòng dữ liệu gốc của từng con số | Vận đơn, COD 436.000đ, phí hãng 17.540đ | GET /api/orders/{order_id} (M2) |
| Khối 4 – Bằng chứng | Danh sách bằng chứng, tham chiếu | Vận đơn J&T; dòng sao kê 300.000đ | GET /api/orders/{order_id} (M2) |
| Khối 5 – Lịch sử và nhật ký | Lịch sử trạng thái, người thao tác, thời điểm, lý do | Phát hiện → Chờ duyệt cấp 1 → Đã duyệt → Đã gửi → Đang theo dõi; gán người phụ trách; lần AI tự chạy; lần sửa nháp; lần duyệt, gửi | GET /api/orders/{order_id} |
| Nguyên nhân | Mã nguyên nhân, độ tin cậy | COD_NOT_REMITTED; Cao | GET /api/orders/{order_id} (M2) |
| Phân công | Nhóm việc (nhãn), vai trò phụ trách (C5), người phụ trách có tên | carrier_ops; Kế toán; tài khoản Kế toán mặc định của MCH-018 | GET /api/orders/{order_id} |
| Hướng xử lý | Hướng theo mã nguyên nhân, số theo dõi, ý nghĩa "Đã gửi" (D-15) | Thu về; Còn thiếu = số cần thu − số đã về theo sao kê; Đã gửi = đã gửi yêu cầu cho bên giữ tiền | GET /api/orders/{order_id} |
| Hành động | Hành động theo bảng QT, đường duyệt, mức sàn | QT-03 đối soát vận đơn, yêu cầu bảng kê nộp tiền; 1 cấp, cấp 1 Quản lý; tổng hành động cùng hồ sơ và cùng bên giữ tiền trong ngày đánh giá không vượt 1.000.000đ | GET /api/orders/{order_id} |
| Hãng đã phản hồi | Ngày, nội dung phản hồi, người ghi nhận | Chưa ghi nhận (trống) | GET /api/orders/{order_id}; POST /api/proposals/{action_id}/carrier-response |
| Vòng đời | Bảy trạng thái, cấp đang chờ | Phát hiện, Chờ duyệt cấp 1, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng | GET /api/orders/{order_id} |
| Chứng từ C4 | Danh sách chứng từ bắt buộc theo hướng và trạng thái | Chưa có (hồ sơ chưa vào "Chờ xác nhận đóng"); Thu về: dòng sao kê khớp; Hoàn trả: chứng từ hoàn tiền + quyết định đã duyệt; Chỉnh sổ: bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt; xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền | GET /api/proposals/{action_id}/documents |
| Xác nhận chờ | Nhãn IN_TRANSIT, chọn ngày chờ, nút xác nhận; xác nhận nhiều đơn một lần, ghi tên từng đơn | ORD-02186: Chưa tới hạn, không đòi; dự kiến 02/12/2026, hạn 03/12/2026 | POST /api/orders/{order_id}/wait-confirmations (M2, UC-06) |
| Hành động | Nút theo quyền | Tạo lại giải thích, Sửa nháp, Lưu sửa nháp, Tạo nháp thủ công (khi AI không phản hồi), Duyệt, Từ chối, Gửi, Ghi nhận phản hồi, Xác nhận chờ, Xác nhận đóng | Các API ghi tương ứng; API M4 |
| Ngoại lệ tranh chấp thẻ (CHARGEBACK) | Ngân hàng nhận thanh toán thẻ xử lý tranh chấp; hồ sơ bằng chứng, hạn phản hồi; cửa hàng duyệt và gửi theo ma trận | Mã CHARGEBACK; đếm ngược hạn phản hồi (P-09); không thêm vai trò mới (D-20); bảng QT xếp 2 cấp, giữ mức chặt hơn | GET /api/orders/{order_id} |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem chi tiết đơn và hồ sơ | Q1 | Hiển thị khối tiền, dòng gốc, công thức, bằng chứng, nguyên nhân, vai trò phụ trách, vòng đời | 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND`; 404 `NOT_FOUND` |
| Tạo lại giải thích | Q1, Q2 | Gọi AI L1 sinh lại; hiển thị giải thích đã kiểm lại kèm bằng chứng, độ tin cậy; không đổi mã nguyên nhân, không đổi số liệu luật, không tự gửi | 403 `ROLE_FORBIDDEN`; AI không phản hồi trả 503 `AI_UNAVAILABLE` nhưng hồ sơ vẫn mở và số liệu luật vẫn hiện |
| Tạo nháp thủ công | Q2 | Chỉ hiện khi AI không phản hồi; tạo nháp từ số liệu luật; giữ cách cũ; nháp đi qua kiểm lại | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` nếu số liệu lệch giá trị luật |
| Sửa nháp | Q2 | Lưu nội dung người sửa; tùy chọn trước khi duyệt; giữ trạng thái nháp; mỗi lần sửa đi qua kiểm lại | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` lệch số liệu luật; 409 `STATE_CONFLICT` hồ sơ đã duyệt hoặc đã đóng |
| Lưu nháp | Q2 | Luật kiểm lại số tiền, ngày, mã; khớp thì hệ thống tra ma trận C3 và chuyển "Chờ duyệt cấp 1" | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` lệch số liệu luật, hồ sơ không chuyển "Chờ duyệt"; 409 `STATE_CONFLICT` sai trạng thái |
| Duyệt | Q3 đúng vai trò cấp theo C3 | Ghi nhận duyệt cấp hiện tại; hồ sơ 1 cấp: một người có Q3 theo C3 duyệt (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng); hồ sơ 2 cấp giữ luật cứng 2 và luật cứng 3; AI không phải người duyệt, không tính cấp | Nút vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng bắt buộc; 403 `ROLE_FORBIDDEN`; 403 `DUPLICATE_APPROVER` (luật cứng 2) hoặc `3`); 409 `STATE_CONFLICT`; 422 `BUSINESS_RULE_VIOLATION` khi kiểm lại chưa khớp hoặc thiếu bằng chứng |
| Từ chối | Q3 đúng vai trò cấp theo C3 | Hồ sơ về "Phát hiện"; bắt buộc có lý do; ghi nhật ký | 422 `VALIDATION_ERROR` thiếu lý do; 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` |
| Gửi | Người duyệt cấp cuối | Thao tác riêng sau khi hồ sơ "Đã duyệt"; hệ thống chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi; hồ sơ "Đã gửi" rồi tự động "Đang theo dõi" | 403 `ROLE_FORBIDDEN` khi không phải người duyệt cấp cuối; 409 `STATE_CONFLICT` khi hồ sơ chưa "Đã duyệt" |
| Ghi nhận "Hãng đã phản hồi" | Q2 | Lưu ngày, nội dung; không đổi trạng thái, không đổi "còn thiếu" | 403 `ROLE_FORBIDDEN`; 422 `VALIDATION_ERROR` thiếu ngày hoặc nội dung; 409 `STATE_CONFLICT` hồ sơ "Đã đóng" |
| Xác nhận "chờ" với khoản IN_TRANSIT | Q3 | Gọi POST /api/orders/{order_id}/wait-confirmations (M2, UC-06); lưu xác nhận "chờ đến ngày X"; xác nhận nhiều đơn một lần, ghi tên từng đơn; không mở hồ sơ, không phải duyệt, ngoài ma trận | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` đơn không phải IN_TRANSIT (theo M2) |
| Xác nhận đóng | Q4 | Chuyển "Đã đóng" khi hồ sơ "Chờ xác nhận đóng" và đủ chứng từ C4 | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` sai trạng thái; 422 `BUSINESS_RULE_VIOLATION` thiếu chứng từ C4 (`details.chung_tu_con_thieu`); 404 `NOT_FOUND` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Hồ sơ không tồn tại hoặc không thuộc cửa hàng: thông báo "Không tìm thấy hồ sơ" kèm mã đơn; đơn NONE, IN_TRANSIT: hiển thị kết quả đơn, nhãn "Chưa tới hạn, không đòi" với IN_TRANSIT và ghi chú "không mở hồ sơ" |
| Đang tải | Khung xám từng vùng: khối tiền, vòng đời, chứng từ; nút hành động ở trạng thái chờ |
| Lỗi | Thông báo lỗi theo mẫu `{"error": {"code", "message", "details"}}`; nêu mã lỗi, lý do, không xóa số liệu đã hiển thị; 403, 404, 409, 422 hiển thị thông báo tương ứng |
| AI không phản hồi | Khối 1 hiển thị "AI không phản hồi: số liệu của luật vẫn hiển thị" (503 `AI_UNAVAILABLE`) và nút [Tạo nháp thủ công]; hồ sơ vẫn mở; khối tiền, công thức, dòng gốc, bằng chứng, nguyên nhân của luật vẫn hiển thị đầy đủ; người có Q2 tạo nháp thủ công theo cách cũ |
| Hồ sơ vừa mở hoặc dữ liệu nguồn đơn đổi | AI L1 tự chạy, không cần bấm; khối 1 hiển thị kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách, mức ưu tiên, nháp; nháp khớp kiểm lại thì hồ sơ chuyển thẳng "Chờ duyệt cấp 1" |
| Chờ duyệt | Khối 1 hiện nút [Duyệt] [Từ chối] [Gửi] theo quyền và trạng thái; [Duyệt] vô hiệu khi kiểm lại của luật chưa khớp hoặc thiếu bằng chứng bắt buộc; [Gửi] chỉ hiện cho người duyệt cấp cuối khi hồ sơ "Đã duyệt" |
| Chỉ xem (RM hoặc thiếu quyền) | RM: không truy cập SC-3 (BR-26). Tài khoản có Q1 nhưng thiếu quyền ghi: ẩn hoặc khóa nút Tạo lại giải thích, Sửa nháp, Lưu sửa nháp, Tạo nháp thủ công, Duyệt, Từ chối, Gửi, Ghi nhận phản hồi, Xác nhận chờ, Xác nhận đóng; gọi API ghi trực tiếp trả 403 và ghi nhật ký |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung (M2), áp dụng cho mọi màn hình đọc kết quả đối soát; SC-3 không có ô chọn mô phỏng riêng. Trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT`. Ngày đánh giá hiển thị theo chế độ đang xem, mốc T3 04/12/2026 không ghi đè chế độ chuẩn P-01 02/12/2026 |

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Bố cục SC-3 | Khối tiền, dòng gốc, công thức, nguyên nhân, bằng chứng, khung AI, vòng đời, chứng từ ở các vị trí rời | Thứ tự từ trên xuống: (1) khối AI "Kết luận và đề xuất"; (2) khối tiền; (3) công thức và dòng gốc (mở rộng được); (4) bằng chứng; (5) lịch sử và nhật ký | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Kích hoạt AI L1 | Nút "Bấm giải thích", "Soạn nháp" | AI L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn đơn đổi; nút "Tạo lại giải thích" chỉ sinh lại; AI lỗi hiện "AI không phản hồi: số liệu của luật vẫn hiển thị" và nút [Tạo nháp thủ công] | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Người phụ trách | Chỉ hiện nhóm việc và vai trò | Hiện người phụ trách có tên theo C5 (mã nguyên nhân, kênh → vai trò → tài khoản mặc định); vai trò chưa có tài khoản thì gán chủ cửa hàng | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Nháp và bước người có Q2 | Bắt buộc Q2 xem, sửa, lưu nháp rồi mới chuyển duyệt | Nháp khớp kiểm lại chuyển thẳng "Chờ duyệt cấp 1"; sửa nháp là tùy chọn của Q2 trước khi duyệt, mỗi lần sửa qua kiểm lại | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Nút Duyệt, Từ chối, Gửi | Không có trên SC-3; thực hiện tại SC-4 | Hiện trên khối 1 theo quyền và trạng thái; hồ sơ 1 cấp do một người có Q3 theo C3 duyệt; [Duyệt] vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng; [Gửi] là thao tác riêng của người duyệt cấp cuối, hệ thống chỉ chuẩn bị gói gửi; nhật ký ghi tên người gửi | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Xác nhận "chờ" IN_TRANSIT | Từng đơn | Một người có Q3 xác nhận nhiều đơn một lần, ghi tên từng đơn | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
