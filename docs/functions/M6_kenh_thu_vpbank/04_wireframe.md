# M6. Kênh thu và VPBank – 04. Wireframe

Tài liệu mô tả wireframe màn hình SC-5 (Kênh thu và phương án VPBank). Module M6 chỉ sở hữu SC-5; màn hình SC-6 (Đồng ý và chia sẻ, chứa phần xem trước và gửi bản tóm tắt F-14) do module N sở hữu.

### SC-5. Kênh thu và phương án VPBank

| Thuộc tính | Giá trị |
|---|---|
| Module | M6 |
| Tầng | P0 |
| Mục đích | Hiển thị điểm từng kênh thu, kết luận giữ, đổi, thêm hoặc bỏ kênh và phương án dịch vụ VPBank khi đủ điều kiện. |
| Quyền truy cập | Q1 xem; RM chỉ xem (P1) với cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank" |
| API nguồn | GET /api/merchants/{merchant_id}/channel-recommendations; GET /api/merchants/{merchant_id}/vpbank-alternatives; POST /api/orders/{order_id}/vpbank-suggestion |

**Bố cục**

![SC-5. Kênh thu và phương án VPBank](../../wireframe/html/img/SC-5.png)

Bản HTML: [SC-5.html](../../wireframe/html/SC-5.html)

**Mẫu theo cửa hàng**

| Cửa hàng | Mục | Giá trị mẫu |
|---|---|---|
| MCH-018 | Dòng tiền sàn khi cửa hàng có kênh web | EcomPay là dịch vụ VPBank gần nhất cho đơn tự bán ngoài sàn, so với lựa chọn hàng đầu là sàn và so với cổng hiện tại OnePay 1,76% (hợp đồng giả lập); điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: không thay vai trò kéo khách của sàn; phí và thời gian tiền về: "Cần VPBank xác nhận" |
| MCH-011 | C. Dòng tiền sàn (Shopee, TikTok Shop) | Khuyến nghị giữ kênh sàn: EcomPay (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng) là dịch vụ VPBank gần nhất, so với lựa chọn hàng đầu là sàn; điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố: "Cần VPBank xác nhận" |

Kết luận trong khung là dữ liệu mẫu theo mục 11.4 BRD (nội dung dự kiến); kết luận cuối do bộ luật chấm trên dữ liệu cửa hàng.

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu màn hình | Tên màn hình, mã cửa hàng, kỳ, chế độ | MCH-018, kỳ 12/2026, chế độ Chuẩn | GET /api/merchants/{merchant_id}/channel-recommendations |
| Thanh trên chung | Ngày đánh giá, bộ chọn cửa hàng, nhãn "Mô phỏng" (F-12, M2), phiên bản dữ liệu | 02/12/2026; danh sách cửa hàng trong phạm vi phiên; nhãn "Mô phỏng" khi chọn T3 04/12/2026 | GET /api/merchants/{merchant_id}/channel-recommendations |
| A. Kênh thu | Danh sách kênh, dòng tiền, kết luận | Quầy QR chuyển khoản/VietQR: Giữ; quầy thẻ POS/SmartPOS: Giữ; cổng web hiện tại: Giữ; EcomPay: so sánh; COD: giữ kênh bán | GET /api/merchants/{merchant_id}/channel-recommendations |
| A. Kênh thu | Nút mở chi tiết bảy tiêu chí | Từng tiêu chí: trọng số P-13 (15/15/20/20/15/5/10), điểm 0–100, trạng thái bằng chứng, nguồn bằng chứng | GET /api/merchants/{merchant_id}/channel-recommendations |
| B. Phương án VPBank | Dịch vụ gần nhất, phí, nguồn, ngày hiệu lực | EcomPay; 0,7% + 1.500đ/giao dịch; hiệu lực 01/08/2026; chưa VAT; S-20 | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| B. Phương án VPBank | So sánh với lựa chọn hàng đầu | OnePay 1,76% (hợp đồng giả lập); đơn 1.000.000đ: 8.500đ so với 17.600đ; điều làm EcomPay tốt hơn | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| B. Phương án VPBank | Trạng thái phí, thời gian tiền về | "Cần VPBank xác nhận"; tiêu chí tốc độ tiền về bị loại khỏi phép so | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| B. Phương án VPBank | Phương án cho dòng tiền sàn (D-21) | EcomPay là dịch vụ VPBank gần nhất cho đơn tự bán ngoài sàn (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn; điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố: "Cần VPBank xác nhận" | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| C. Dòng tiền COD | Gợi ý thu trước, ghi chú hành động cấp đơn | "Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD"; khiếu nại chỉ hỗ trợ bằng chứng | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| C. Dòng tiền sàn | Phương án VPBank cho dòng tiền sàn (mẫu MCH-011, D-21) | Khuyến nghị giữ kênh sàn: EcomPay là dịch vụ VPBank gần nhất cho đơn tự bán ngoài sàn, so với lựa chọn hàng đầu là sàn; điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về: "Cần VPBank xác nhận"; giá trị mẫu ghi ở bảng "Mẫu theo cửa hàng" dưới khung | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| D. Tư vấn AI | Gợi ý theo đơn; câu hỏi chọn sẵn, không có ô gõ tự do (R-N-07); câu trả lời, nguồn trích dẫn, nhãn "Do AI giải thích, có trích nguồn" | Câu trả lời RAG kèm tên tài liệu, ngày hiệu lực; "chưa có thông tin" khi thiếu nguồn | POST /api/orders/{order_id}/vpbank-suggestion |
| Liên kết SC-6 | Mở bản tóm tắt gửi VPBank tại SC-6 | chỉ là liên kết sang SC-6 (module N); xem trước Q1; gửi Q5 tại SC-6 khi đồng ý chia sẻ đang bật | – |
| Chân màn hình | Phiên bản dữ liệu, phiên bản luật | d-2026-12-02; phiên bản luật chứa P-13, P-11, P-14 | GET /api/merchants/{merchant_id}/channel-recommendations |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem khuyến nghị kênh của cửa hàng | Q1 | Hiển thị điểm, kết luận, phương án | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"`, không hiển thị dữ liệu; cửa hàng ngoài phạm vi phiên: 404 `NOT_FOUND` |
| Mở chi tiết bảy tiêu chí | Q1 | Hiển thị tiêu chí, trọng số, bằng chứng, mục "chưa đủ bằng chứng" | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` |
| Hỏi AI L3 | Q1 | Trả lời có nguồn; kiểm lại bằng luật trước khi hiển thị | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"`; AI không phản hồi: 503 `AI_UNAVAILABLE`, giữ số liệu luật; đầu ra lệch luật: 422 `BUSINESS_RULE_VIOLATION`, chặn nội dung AI |
| Chọn cửa hàng | Q1 | Tải lại SC-5 cho cửa hàng trong phạm vi phiên | Cửa hàng ngoài phạm vi phiên: 404 `NOT_FOUND` |
| Xem ở chế độ RM | RM | Chỉ xem cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; không có nút ghi | Không được phân công: 404 `NOT_FOUND`; đồng ý đã thu hồi: 403 `CONSENT_REQUIRED`, cửa hàng rời danh sách |
| Mở bản tóm tắt gửi VPBank tại SC-6 | Q1 | Chuyển sang SC-6 (module N, liên kết); xem trước Q1, gửi Q5 tại SC-6 | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"`; thao tác gửi tại SC-6 bị chặn với 403 `CONSENT_REQUIRED` khi đồng ý chia sẻ đang tắt |
| Duyệt, gửi, sửa nháp và nhập liệu, đóng hồ sơ | – | Không có trên SC-5 | SC-5 không có hành động Q2, Q3, Q4 |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Kỳ 12/2026 chưa có dữ liệu kênh cho cửa hàng"; không hiện điểm, kết luận hay phương án |
| Đang tải | "Đang chấm kênh và lấy phương án VPBank"; khung xương cho mục A, B, C, D |
| Lỗi | "Không tải được khuyến nghị kênh; thử lại"; không hiển thị số liệu cũ của cửa hàng khác |
| AI không phản hồi | Mục D ghi "AI không phản hồi: số liệu của luật vẫn hiển thị"; mục A, B, C vẫn hiển thị đầy đủ |
| Chỉ xem (RM hoặc thiếu quyền) | RM: ẩn câu hỏi chọn sẵn, ẩn nút thao tác ghi, hiện nhãn "Chỉ xem"; thiếu Q1: trang 403, không hiển thị dữ liệu |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; hiển thị kết quả theo mốc mô phỏng, không ghi đè chế độ chuẩn; thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT` |
