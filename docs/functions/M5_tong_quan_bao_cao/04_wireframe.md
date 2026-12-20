# M5. Tổng quan và báo cáo – 04. Wireframe

File đặc tả wireframe bốn màn hình module M5: SC-1, SC-9, SC-10, SC-11. Mỗi màn hình gồm thuộc tính, bố cục khối văn bản, thành phần, hành động theo quyền, trạng thái. Dữ liệu mẫu lấy từ 4 tình huống demo.

### SC-1. Tổng quan cửa hàng

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P0 |
| Vai trò trang | Trang đầu sau đăng nhập là SC-2 "Việc cần xử lý" (M2); SC-1 mở từ thanh điều hướng trái. |
| Mục đích | Hiển thị 6 chỉ số theo cửa hàng và kênh, bản đồ tiền theo bên giữ, danh sách việc. |
| Quyền truy cập | Q1 xem; RM chỉ xem trên cửa hàng được phân công và đang bật đồng ý (P1) |
| API nguồn | GET /api/merchants/{merchant_id}/dashboard |
| Màn hình code | `Overview.tsx` (nhánh `feat/ui-screens-r2`) |

**Bố cục**

![SC-1. Tổng quan cửa hàng](../../wireframe/html/img/SC-1.png)

Bản HTML: [SC-1.html](../../wireframe/html/SC-1.html)

**Mẫu theo cửa hàng**

| Cửa hàng | Trường | Giá trị mẫu |
|---|---|---|
| MCH-011 | Tiền của khách đang giữ | 922.807đ (ORD-00373, giữ thừa sau phí, khớp `open_exposure_vnd` âm) |
| MCH-011 | Số phải hoàn khách | 931.000đ (phí cổng 8.193đ không được hoàn) |

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thanh trên chung | Bộ chọn ngày đánh giá, nhãn "Mô phỏng" (F-12, M2) | 02/12/2026; nhãn "Mô phỏng" khi chọn T3 04/12/2026 | GET /api/merchants/{merchant_id}/dashboard |
| Đầu trang | Nút [Nạp dữ liệu] | hiển thị cho tài khoản có Q2; mở SC-8 (M1) | – |
| Khối chỉ số | 6 chỉ số, hai lát cắt cửa hàng và kênh | tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa giải quyết, tiền đang rủi ro, tuổi nợ | GET /api/merchants/{merchant_id}/dashboard |
| Khối chỉ số | Ô hiện khoản phi bán hàng | lãi, phí tài khoản, góp vốn; nhãn "chưa rõ nguồn, cần ghép hoặc phân loại" | GET /api/merchants/{merchant_id}/dashboard |
| Bản đồ tiền | Bảng bên giữ | J&T, GHTK, sàn, cổng, ngân hàng; trong hạn, quá hạn, hạn; tổng đang về + quá hạn | GET /api/merchants/{merchant_id}/dashboard |
| Bản đồ tiền | Dòng tiền của khách | 0đ tại MCH-018; giá trị MCH-011 ghi ở bảng "Mẫu theo cửa hàng" dưới khung | GET /api/merchants/{merchant_id}/dashboard |
| Danh sách việc | Bộ lọc và bảng việc | trạng thái, kênh, bên giữ, mã nguyên nhân; đơn, số tiền, trạng thái, vai trò phụ trách | GET /api/merchants/{merchant_id}/dashboard |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem tổng quan | Q1 | Hiển thị số liệu theo phạm vi cửa hàng | 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` khi thiếu Q1 |
| Nạp dữ liệu | Q2 | Mở SC-8 (M1) | 403 `ROLE_FORBIDDEN`, `details.required = "Q2"` khi thiếu Q2; 409 `STATE_CONFLICT` khi đang ở chế độ mô phỏng |
| Đổi ngày đánh giá trên thanh trên chung, bật mô phỏng | Q1 | Tải lại số liệu tại mốc chọn; thanh trên chung hiện nhãn "Mô phỏng" | 422 `VALIDATION_ERROR` khi ngày sai; mô phỏng không ghi đè chế độ chuẩn; thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT` |
| Lọc danh sách việc | Q1 | Lọc theo trạng thái, kênh, bên giữ, mã nguyên nhân | – |
| Mở chi tiết đơn | Q1 | Chuyển SC-3 | 403 `ROLE_FORBIDDEN` khi thiếu Q1 |
| RM xem cửa hàng | RM | Chỉ xem, không có nút thao tác | 404 `NOT_FOUND` khi chưa phân công; 403 `CONSENT_REQUIRED` hoặc `CONSENT_REVOKED` khi cửa hàng chưa bật hoặc đã thu hồi đồng ý |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Cửa hàng chưa có dữ liệu đối soát tại ngày đánh giá"; sáu chỉ số và tổng bằng 0 |
| Đang tải | Khung chờ tại khối chỉ số, bản đồ tiền và danh sách việc |
| Lỗi | "Không tải được số liệu"; nút "Tải lại"; bất biến số liệu lệch hiện "Tổng bên giữ lệch, đã chặn hiển thị" |
| AI không phản hồi | Không áp dụng (SC-1 không gọi AI) |
| Chỉ xem (RM hoặc thiếu quyền) | RM: ẩn bộ lọc ghi và nút thao tác, hiện nhãn "Chỉ xem"; thiếu Q1: thông báo không đủ quyền; tài khoản không có Q2 không thấy nút [Nạp dữ liệu] |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; nút [Nạp dữ liệu] và mọi thao tác ghi bị vô hiệu; API trả 409 `STATE_CONFLICT` |

### SC-9. Báo cáo đối soát theo kỳ

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P0 |
| Mục đích | Tạo báo cáo đối soát theo kỳ gồm tổng quan, vấn đề còn tồn, việc đã xử lý và tóm tắt AI 3 ý. |
| Quyền truy cập | Q1 xem; RM không thuộc phạm vi màn hình này |
| API nguồn | GET /api/merchants/{merchant_id}/reports; POST /api/merchants/{merchant_id}/summaries (lộ trình) |
| Màn hình code | `PeriodReport.tsx` |

**Bố cục**

![SC-9. Báo cáo đối soát theo kỳ](../../wireframe/html/img/SC-9.png)

Bản HTML: [SC-9.html](../../wireframe/html/SC-9.html)

**Mẫu theo cửa hàng**

| Cửa hàng | Đơn | Khối | Giá trị mẫu |
|---|---|---|---|
| MCH-018 | ORD-02186 | Việc đã xử lý | IN_TRANSIT đã xác nhận "chờ": "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)" |
| MCH-018 | ORD-00047 | Vấn đề còn tồn | COD_NOT_REMITTED, 418.460đ; còn thiếu 118.460đ khi sao kê 300.000đ, "Đang theo dõi" |

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Bộ chọn kỳ, nút xem báo cáo | kỳ đã chọn | GET /api/merchants/{merchant_id}/reports |
| Tổng quan | Các ô tổng | số đơn, tỷ lệ khớp, chênh lệch, tiền đang rủi ro; cờ khớp màn tổng quan | GET /api/merchants/{merchant_id}/reports |
| Vấn đề còn tồn | Bảng theo đơn | ORD-00373 DUPLICATE_CAPTURE 931.000đ; tiền của khách đang giữ 922.807đ; số phải hoàn khách 931.000đ | GET /api/merchants/{merchant_id}/reports |
| Việc đã xử lý | Bảng theo đơn | hành động, trạng thái hồ sơ; khoản IN_TRANSIT đã xác nhận "chờ" ghi "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)" | GET /api/merchants/{merchant_id}/reports |
| Tóm tắt AI | 3 ý, trạng thái AI, nút tạo lại | nhãn "Do AI tóm tắt từ số liệu của luật"; tóm tắt từ chỉ số đã tính; phiên bản dữ liệu và luật | POST /api/merchants/{merchant_id}/summaries (lộ trình) |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem báo cáo | Q1 | Hiển thị ba khối theo kỳ | 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` khi thiếu Q1 |
| Chọn kỳ khác | Q1 | Tải báo cáo kỳ mới; kỳ rỗng hiện trạng thái rỗng | 422 `VALIDATION_ERROR` khi kỳ sai định dạng |
| Tạo lại tóm tắt AI | Q1 | Gọi L2, luật kiểm lại đầu ra | AI không phản hồi: 503 `AI_UNAVAILABLE`, giữ nguyên số liệu; lệch số: đầu ra AI thay bằng mẫu theo luật, cờ `fallback_used` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Kỳ này chưa có dữ liệu đối soát"; các tổng bằng 0; phần tóm tắt để trống |
| Đang tải | Khung chờ tại ba khối báo cáo và khối tóm tắt |
| Lỗi | "Không tạo được báo cáo"; nút "Tải lại"; lệch tổng hiện "Tổng báo cáo lệch màn tổng quan cùng kỳ" |
| AI không phản hồi | Báo cáo vẫn đủ số liệu; khối tóm tắt hiện "AI không phản hồi: số liệu của luật vẫn hiển thị" và nút "Thử lại" |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q1: thông báo không đủ quyền; không có trạng thái RM cho màn hình này |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; báo cáo hiển thị theo mốc mô phỏng; không có thao tác ghi trên SC-9 |

### SC-10. Sức khỏe dòng tiền

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P1 |
| Mục đích | Hiển thị CS1–CS5, xếp hạng Ổn định / Cần theo dõi / Cần xử lý kèm lý do và tóm tắt AI. |
| Quyền truy cập | Q1 xem và xem trước bản tóm tắt tại SC-6; Q5 gửi bản tóm tắt tại SC-6; RM chỉ xem (P1) |
| API nguồn | GET /api/merchants/{merchant_id}/cashflow-health; POST /api/merchants/{merchant_id}/summaries (lộ trình) |
| Màn hình code | `CashflowHealth.tsx` |

**Bố cục**

![SC-10. Sức khỏe dòng tiền](../../wireframe/html/img/SC-10.png)

Bản HTML: [SC-10.html](../../wireframe/html/SC-10.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Ngày đánh giá, tên cửa hàng | 02/12/2026, MCH-011 | GET /api/merchants/{merchant_id}/cashflow-health |
| Bảng CS1–CS5 | Giá trị, xếp hạng, lý do | 5 nhóm; nhóm thiếu dữ liệu ghi "Chưa đủ dữ liệu" | GET /api/merchants/{merchant_id}/cashflow-health |
| Ghi chú ngưỡng | Ngưỡng P-10 | 98%, 95%, 0%, 2%, 5%; không phải điểm tín dụng | GET /api/merchants/{merchant_id}/cashflow-health |
| Tóm tắt AI | 3 ý | nhãn "Do AI tóm tắt từ số liệu của luật"; tóm tắt từ chỉ số đã tính | POST /api/merchants/{merchant_id}/summaries (lộ trình) |
| Liên kết SC-6 | Mở bản tóm tắt gửi VPBank tại SC-6 | chỉ là liên kết sang SC-6 (module N); xem trước Q1; gửi Q5 tại SC-6 khi đồng ý chia sẻ đang bật | – |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem sức khỏe dòng tiền | Q1 | Hiển thị CS1–CS5 và xếp hạng | 403 `ROLE_FORBIDDEN` khi thiếu Q1; 404 `NOT_FOUND` với RM chưa được phân công; 403 `CONSENT_REQUIRED` với RM khi đồng ý đã tắt |
| Tạo lại tóm tắt AI | Q1 | Gọi L2, luật kiểm lại | 503 `AI_UNAVAILABLE` khi AI không phản hồi; lệch số: đầu ra AI thay bằng mẫu theo luật, cờ `fallback_used` |
| Mở bản tóm tắt gửi VPBank tại SC-6 | Q1 | Chuyển sang SC-6 (liên kết); xem trước Q1; gửi Q5 tại SC-6 | 403 `ROLE_FORBIDDEN` khi thiếu Q1; thao tác gửi tại SC-6 bị chặn với 403 `CONSENT_REQUIRED` hoặc `CONSENT_REVOKED` khi đồng ý chia sẻ đang tắt |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Chưa đủ dữ liệu" cho nhóm không có dữ liệu; không xếp hạng nhóm đó |
| Đang tải | Khung chờ tại bảng CS1–CS5 và khối tóm tắt |
| Lỗi | "Không tải được chỉ số sức khỏe dòng tiền"; nút "Tải lại" |
| AI không phản hồi | CS1–CS5 và xếp hạng vẫn hiện; khối tóm tắt báo "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| Chỉ xem (RM hoặc thiếu quyền) | RM: ẩn nút tạo tóm tắt và liên kết thao tác ghi, hiện nhãn "Chỉ xem"; thiếu Q1: thông báo không đủ quyền |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; CS1–CS5 hiển thị theo mốc mô phỏng; không có thao tác ghi trên SC-10 |

### SC-11. Lịch tiền về

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P1 |
| Mục đích | Hiển thị lịch khoản tiền về dự kiến theo ngày hoặc tuần, tách riêng đơn quá hạn. |
| Quyền truy cập | Q1 xem |
| API nguồn | GET /api/merchants/{merchant_id}/payout-calendar |
| Màn hình code | Chưa có (P1; lộ trình) |

**Bố cục**

![SC-11. Lịch tiền về](../../wireframe/html/img/SC-11.png)

Bản HTML: [SC-11.html](../../wireframe/html/SC-11.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Chọn ngày hoặc tuần, dải ngày | 02/12/2026 – 08/12/2026 | GET /api/merchants/{merchant_id}/payout-calendar |
| Khoản dự kiến | Bảng theo ngày hoặc tuần | ORD-02186 120.990đ, ngày dự kiến 02/12/2026, hạn 03/12/2026, trong hạn | GET /api/merchants/{merchant_id}/payout-calendar |
| Quá hạn | Bảng tách riêng | ORD-00047 418.460đ, dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026 | GET /api/merchants/{merchant_id}/payout-calendar |
| Ghi chú | Dòng giải thích | cùng công thức F-02a; không có AI | GET /api/merchants/{merchant_id}/payout-calendar |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem lịch | Q1 | Hiển thị khoản dự kiến và nhóm quá hạn | 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` khi thiếu Q1 |
| Chuyển ngày hoặc tuần | Q1 | Gom lại cùng công thức F-02a | 422 `VALIDATION_ERROR` khi dải ngày sai |
| Đổi dải ngày | Q1 | Tải lịch theo dải mới | 422 `VALIDATION_ERROR` khi ngày sai định dạng |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có khoản dự kiến trong dải ngày đã chọn"; nhóm quá hạn để trống |
| Đang tải | Khung chờ tại hai bảng |
| Lỗi | "Không tải được lịch tiền về"; nút "Tải lại" |
| AI không phản hồi | Không áp dụng (SC-11 không gọi AI) |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q1: thông báo không đủ quyền; RM không thuộc phạm vi màn hình này |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; lịch hiển thị theo mốc mô phỏng; không có thao tác ghi trên SC-11 |

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Trang đầu sau đăng nhập | Chưa nêu | Trang đầu là SC-2 "Việc cần xử lý"; SC-1 mở từ thanh điều hướng trái | Quyết định 19/12/2026 |
| Màn hình code | Không ghi | SC-1 `Overview.tsx` (nhánh `feat/ui-screens-r2`); SC-9 `PeriodReport.tsx`; SC-10 `CashflowHealth.tsx`; SC-11 chưa có (P1) | Quyết định 19/12/2026 |
| Đường dẫn API | Đường dẫn cũ có tiền tố phiên bản: GET dashboard; GET reports; POST ai/summarize; GET cashflow-health; GET payout-calendar | GET `/api/merchants/{merchant_id}/dashboard`; GET `/api/merchants/{merchant_id}/reports`; POST `/api/merchants/{merchant_id}/summaries`; GET `/api/merchants/{merchant_id}/cashflow-health`; GET `/api/merchants/{merchant_id}/payout-calendar` | Bảng ánh xạ API 19/12/2026 |
| Mã lỗi | Mã lỗi cũ theo bộ chung trước 19/12/2026 | `ROLE_FORBIDDEN`, `NOT_FOUND`, `STATE_CONFLICT`, `VALIDATION_ERROR` 422; đầu ra AI lệch số thay bằng mẫu theo luật, cờ `fallback_used` | Bảng ánh xạ mã lỗi 19/12/2026 |
| Không đổi | Số liệu mẫu, công thức và các khối nội dung | Giữ nguyên | Quyết định 19/12/2026 |
