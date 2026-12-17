# M6. Kênh thu và VPBank – 02. Use case và user story

Tài liệu mô tả use case và user story của module M6: xem khuyến nghị kênh và phương án VPBank tại SC-5 (UC-10), xem sức khỏe dòng tiền và gửi bản tóm tắt cho VPBank (UC-12), góc nhìn RM chỉ xem (UC-RM-01, UC-RM-02). Tiêu chí nghiệm thu viết theo mẫu "Cho trước – Khi – Thì".

## 1. Bảng use case

| Mã | Use case | Actor chính | Mô tả ngắn | Màn hình | BR | Tầng |
|---|---|---|---|---|---|---|
| UC-10 | Xem khuyến nghị kênh và phương án VPBank | Người có Q1; AI (L3) | Điểm từng kênh; kết luận giữ, đổi, thêm, bỏ; phương án VPBank khi đủ điều kiện | SC-5 | BR-23, BR-24, BR-25 | P0 |
| UC-12 | Xem sức khỏe dòng tiền và gửi bản tóm tắt cho VPBank | Người có Q1; người có Q5 (gửi); AI (L2) | CS1–CS5, xếp hạng kèm lý do; xem trước và gửi mô phỏng khi đồng ý đang bật | SC-10; SC-6 | BR-12, BR-13 | P1 |
| UC-RM-01 | RM xem cửa hàng đã đồng ý | RM | Chọn cửa hàng tại SC-0; xem SC-1, SC-5, SC-10 chế độ chỉ xem | SC-0, SC-1, SC-5, SC-10 | BR-26 | P1 |
| UC-RM-02 | RM xem tóm tắt AI và gợi ý sản phẩm VPBank | RM; AI (L2, L3) | Tóm tắt ba ý; gợi ý bằng RAG kèm nguồn, trên SC-5 và SC-10 chế độ chỉ xem | SC-5, SC-10 | BR-26 | P1 |
| UC-RM-03 | Kết nối nhu cầu tư vấn | – | Chuyển sang tầm nhìn (F-18) | – | BR-27 | P2 |

## 2. UC-10. Xem khuyến nghị kênh và phương án VPBank (P0)

| Mục | Nội dung |
|---|---|
| Mã | UC-10 |
| Tầng | P0 |
| Actor chính | Người có Q1 |
| Actor phụ | AI luồng L3; bộ luật; Backend |
| Màn hình | SC-5 |
| BR | BR-23, BR-24, BR-25 |
| Tính năng | F-24, F-06 |

**Tiền điều kiện**

1. Tài khoản đã đăng nhập, có quyền Q1, thuộc cửa hàng đang chọn (C1, C2).
2. Có ngày đánh giá hợp lệ (mặc định P-01) và dữ liệu kênh của cửa hàng cho kỳ chọn.
3. Cấu hình C6 có P-13 (trọng số), P-11 (biểu phí VPBank), P-14 (chênh lệch tối thiểu).
4. Đối với RM: cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank".

**Luồng chính**

1. Người dùng mở SC-5.
2. Giao diện gọi API lấy khuyến nghị kênh; Backend lấy phạm vi cửa hàng từ phiên và kiểm quyền Q1.
3. Backend đọc dữ liệu kênh của cửa hàng từ M1, M2: giá trị giao dịch, phí thực tế và phí hợp đồng, ngày tiền về so với SLA P-04, tỷ lệ khớp, tiền đang rủi ro, tuổi nợ theo P-07, mức phụ thuộc bên thứ ba.
4. Bộ luật chấm bảy tiêu chí theo P-13, quy về thang 0–100; tiêu chí thiếu bằng chứng ở một phía bị đánh dấu "chưa đủ bằng chứng" và loại khỏi phép so.
5. Bộ luật tính điểm tổng có trọng số, so kênh hiện tại với phương án thay thế cùng loại dòng tiền và kết luận một trong bốn loại: giữ, đổi nhà cung cấp, thêm kênh, bỏ kênh.
6. Bộ luật kiểm điều kiện hiện phương án VPBank: khuyến nghị nêu dịch vụ không phải VPBank hoặc cấu hình đang giữ không phải VPBank; hành động cấp đơn thì không hiện.
7. Khi đủ điều kiện, bộ luật ghép dịch vụ VPBank gần nhất theo dòng tiền, lấy phí từ P-11 (hiệu lực 01/08/2026, chưa VAT), so với lựa chọn hàng đầu và nêu điều làm dịch vụ tốt hơn; phí hoặc thời gian chưa công bố ghi "Cần VPBank xác nhận".
8. Với dòng tiền COD, bộ luật hiển thị gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web. Với dòng tiền sàn, khi khuyến nghị giữ kênh sàn, bộ luật vẫn hiện EcomPay là dịch vụ VPBank gần nhất (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn, nêu điều kiện EcomPay tốt hơn và giới hạn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận".
9. Giao diện gọi AI L3 để tư vấn phương án VPBank bằng RAG trên tài liệu VPBank còn hiệu lực; câu trả lời kèm nguồn, phí lấy từ Backend.
10. Bộ luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; khớp thì hiển thị, lệch thì chặn nội dung AI.
11. SC-5 hiển thị điểm từng kênh theo bảy tiêu chí, kết luận, phương án VPBank (hoặc câu ghi cho COD, sàn), phần tư vấn AI kèm nguồn và ngày hiệu lực.
12. Backend lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật.

**Luồng thay thế**

| Mã | Điều kiện | Kết quả |
|---|---|---|
| A1 | Tiêu chí thiếu bằng chứng ở một phía | Hiển thị "chưa đủ bằng chứng"; tiêu chí không dùng để nâng hoặc hạ hạng; không tự điền |
| A2 | Dòng tiền COD | Hiện gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD; nêu khiếu nại cấp đơn chỉ hỗ trợ bằng chứng |
| A3 | Dòng tiền sàn (MCH-011: Shopee, TikTok Shop), khuyến nghị giữ kênh sàn | Vẫn hiện EcomPay là dịch vụ VPBank gần nhất (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn; nêu điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; ghi rõ EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận"; doanh thu kênh khác vẫn xét dịch vụ VPBank |
| A4 | Hành động cấp đơn (khiếu nại, hoàn tiền, chỉnh sổ) | Không hiện phương án VPBank |
| A5 | Phí hoặc thời gian tiền về VPBank chưa công bố | Ghi "Cần VPBank xác nhận"; loại tiêu chí tương ứng khỏi phép so (GA-06) |
| A6 | Câu hỏi của người dùng ngoài tài liệu VPBank còn hiệu lực | AI trả lời "chưa có thông tin"; không suy đoán |
| A7 | Người dùng là RM | Chỉ hiển thị số liệu chỉ xem của cửa hàng được phân công và đang bật đồng ý; không có nút thao tác ghi |
| A8 | Dữ liệu và cấu hình không đổi so với lần chấm trước | Trả kết quả đã lưu theo `merchant_id`, kỳ, `data_version`, `rules_version`; không gọi lại AI |

**Ngoại lệ**

| Mã | Tình huống | Xử lý |
|---|---|---|
| E1 | Tài khoản không có Q1 hoặc truy cập cửa hàng ngoài phạm vi phiên | Backend trả 403; không hiển thị dữ liệu |
| E2 | AI L3 không phản hồi hoặc quá thời gian | API AI trả 503; SC-5 vẫn hiển thị điểm, kết luận và phương án VPBank của bộ luật |
| E3 | Đầu ra AI chứa số tiền, ngày hoặc mã lệch kết quả bộ luật | Chặn nội dung AI, hiển thị số liệu luật, ghi nhật ký |
| E4 | Kỳ chọn không có dữ liệu kênh | Trả danh sách rỗng; SC-5 hiển thị trạng thái rỗng, không bịa số |
| E5 | Không đủ tiêu chí có bằng chứng để so sánh | Hiển thị "chưa đủ dữ liệu để chấm"; không kết luận |
| E6 | Cấu hình P-13 hoặc P-11 bị thay đổi | Tính lại theo phiên bản luật mới; ghi nhật ký theo N (F-09) |

**Hậu điều kiện**

1. SC-5 hiển thị đủ bảy tiêu chí, kết luận một trong bốn loại và phương án VPBank đúng điều kiện.
2. Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu, phiên bản luật.
3. Không thay đổi trạng thái đơn, hồ sơ hay cấu hình; không có hành động ghi nghiệp vụ từ SC-5.

## 3. Các use case P1 (viết gọn)

### 3.1 UC-12. Xem sức khỏe dòng tiền và gửi bản tóm tắt cho VPBank (P1)

| Mục | Nội dung |
|---|---|
| Actor chính | Người có Q1 (xem trước); người có Q5 (gửi); AI L2 (tóm tắt) |
| Màn hình | SC-10 (M5, xem CS1–CS5); SC-6 (N, xem trước và gửi F-14) |
| BR | BR-12, BR-13 |
| Tiền điều kiện | Đã đăng nhập; cửa hàng có CS1–CS5 và xếp hạng kèm lý do; bản tóm tắt dựng từ dữ liệu M5 và M6 |

**Luồng chính**

1. Người có Q1 xem CS1–CS5 và xếp hạng kèm lý do tại SC-10.
2. Người có Q1 mở phần xem trước bản tóm tắt tại SC-6; hệ thống dựng bản tóm tắt gồm mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng kèm lý do, tóm tắt AI L2.
3. Hệ thống kiểm danh sách nội dung bắt buộc và danh sách loại trừ: không có dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng, đề xuất số tiền vay.
4. Người có Q5 bấm gửi; Backend kiểm quyền Q5 và kiểm cửa hàng đang bật đồng ý mục đích "chia sẻ với VPBank".
5. Hệ thống gửi mô phỏng tới VPBank giả lập, ghi nhật ký và hiển thị kết quả gửi.

**Luồng thay thế và ngoại lệ**

| Mã | Điều kiện | Xử lý |
|---|---|---|
| A1 | Người dùng chỉ có Q1 | Xem trước được; nút gửi không hiển thị hoặc bị từ chối 403 `PERMISSION_DENIED`, `details.required = "Q5"` |
| A2 | Đồng ý mục đích "chia sẻ với VPBank" đang tắt | Chặn gửi, trả 403 `CONSENT_REQUIRED`, ghi nhật ký; hiển thị lý do |
| A3 | Người gửi không có Q5 | Trả 403 `PERMISSION_DENIED`, `details.required = "Q5"` |
| A4 | AI L2 không phản hồi | Bản tóm tắt vẫn hiển thị số liệu CS1–CS5 và xếp hạng của luật |
| A5 | Bản tóm tắt chứa trường ngoài danh sách cho phép | Chặn gửi, ghi nhật ký, thông báo lỗi kiểm nội dung |

**Hậu điều kiện**

1. Bản gửi mô phỏng có bản ghi nhật ký: người gửi, thời điểm, cửa hàng, kỳ, phiên bản dữ liệu.
2. Không có dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng hay đề xuất số tiền vay trong bản gửi.
3. Trạng thái đồng ý của cửa hàng không đổi.

### 3.2 UC-RM-01. RM xem cửa hàng đã đồng ý (P1)

| Mục | Nội dung |
|---|---|
| Actor chính | RM |
| Màn hình | SC-0 chọn cửa hàng; SC-1, SC-5, SC-10 chế độ chỉ xem |
| BR | BR-26 |

**Luồng gọn**

1. RM đăng nhập; SC-0 hiển thị danh sách cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank".
2. RM chọn cửa hàng.
3. RM xem SC-1, SC-5, SC-10 ở chế độ chỉ xem: số liệu, CS1–CS5, khuyến nghị kênh, phương án VPBank, xếp hạng kèm lý do.
4. Hệ thống không hiển thị dữ liệu người mua, giao dịch chi tiết và nút thao tác ghi.

**Ngoại lệ**

- Cửa hàng không được phân công hoặc đồng ý đang tắt: không có trong danh sách chọn; gọi trực tiếp API trả 403.
- Cửa hàng thu hồi đồng ý khi RM đang xem: lần tải tiếp theo trả 403, cửa hàng rời danh sách ngay.
- RM gọi API ghi: trả 403, ghi nhật ký.

### 3.3 UC-RM-02. RM xem tóm tắt AI và gợi ý sản phẩm VPBank (P1)

| Mục | Nội dung |
|---|---|
| Actor chính | RM; AI (L2, L3) |
| Màn hình | SC-5, SC-10 chế độ chỉ xem |
| BR | BR-26 |

**Luồng gọn**

1. RM xem tóm tắt AI L2 ba ý: vấn đề hiện tại, lý do cần quan tâm, việc nên xử lý trước; tóm tắt không chứa số ngoài chỉ số đã tính.
2. RM xem gợi ý sản phẩm VPBank L3 bằng RAG có trích nguồn tài liệu VPBank còn hiệu lực và phí lấy từ Backend.
3. Câu hỏi ngoài tài liệu: AI trả lời "chưa có thông tin".

**Ngoại lệ**

- AI không phản hồi: hiển thị số liệu và xếp hạng của luật.
- Phí chưa công bố: ghi "Cần VPBank xác nhận".

### 3.4 UC-RM-03. Kết nối nhu cầu tư vấn (P2)

Chuyển sang tầm nhìn (F-18, BR-27). Không phát triển trong Vòng 2; không chấm điểm tín dụng, không đề xuất số tiền vay.

## 4. User story

### 4.1 US-10 (UC-10, P0)

Vai trò: người có Q1. Nhu cầu: biết nên giữ, đổi, thêm hay bỏ kênh nào và lý do. Mục đích: chọn kênh thu phù hợp.

| Mã | Cho trước | Khi | Thì |
|---|---|---|---|
| US-10-1 | Khuyến nghị kênh web của MCH-018 có lựa chọn hàng đầu không phải VPBank | Mở phương án VPBank | Thấy EcomPay với phí thẻ ghi nợ nội địa 0,7% + 1.500đ/giao dịch (biểu phí hiệu lực 01/08/2026, chưa VAT), so với lựa chọn hàng đầu và điều làm nó tốt hơn |
| US-10-2 | Dòng tiền COD kênh web của MCH-018 | Mở SC-5 | Hiện gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD |
| US-10-3 | Dòng tiền sàn của MCH-011 (Shopee, TikTok Shop), khuyến nghị giữ kênh sàn | Mở SC-5 | Thấy EcomPay là dịch vụ VPBank gần nhất (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng) so với lựa chọn hàng đầu là sàn; điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận" (ca biên) |
| US-10-4 | Một đơn COD hoặc sàn cần khiếu nại | Xem đề xuất cấp đơn | Không hiện phương án VPBank (ca biên) |
| US-10-5 | Một tiêu chí hoặc mức phí VPBank chưa có nguồn | Chấm điểm hoặc trả lời | Ghi "chưa đủ bằng chứng" hoặc "Cần VPBank xác nhận", không tự đoán (ca lỗi) |
| US-10-6 | Trọng số P-13 trong C6 được đổi | Chấm lại kênh | Điểm các kênh và kết luận thay đổi theo trọng số mới; không sửa mã nguồn (bổ sung theo BR-23) |

### 4.2 US-RM-01 (UC-RM-01, P1)

Vai trò: RM. Nhu cầu: chỉ thấy cửa hàng được phân công và đang bật đồng ý. Mục đích: tư vấn đúng phạm vi.

| Cho trước | Khi | Thì |
|---|---|---|
| RM phụ trách cửa hàng A và B, chỉ A đã đồng ý | Mở danh sách chọn tại SC-0 | Chỉ thấy A |
| A thu hồi đồng ý | RM tải lại | A rời danh sách và Backend từ chối mọi yêu cầu dữ liệu của A (ca biên) |
| A đã đồng ý | RM mở SC-1, SC-5, SC-10 | Thấy số liệu ở chế độ chỉ xem, CS1–CS5 và xếp hạng kèm lý do; không thấy dữ liệu người mua, giao dịch chi tiết, nút thao tác ghi |
| Tài khoản RM | Gọi API ghi | Backend trả lỗi 403 `PERMISSION_DENIED` (ca lỗi) |

### 4.3 US-RM-02 (UC-RM-02, P1)

Vai trò: RM. Nhu cầu: tóm tắt ba ý và gợi ý sản phẩm VPBank có nguồn. Mục đích: tư vấn nhanh, không bịa phí.

| Cho trước | Khi | Thì |
|---|---|---|
| Chỉ số đã tính của một cửa hàng | Xem tóm tắt AI (L2) | Có ba ý (vấn đề hiện tại, lý do cần quan tâm, việc nên xử lý trước), không chứa số ngoài chỉ số |
| Gợi ý sản phẩm (L3) | Mở gợi ý | Có trích nguồn tài liệu VPBank còn hiệu lực, phí lấy từ Backend; câu hỏi ngoài tài liệu trả lời "chưa có thông tin" |

### 4.4 US-RM-03 (UC-RM-03, P2)

Kết nối nhu cầu tư vấn chuyển sang tầm nhìn (F-18, BR-27); không viết tiêu chí nghiệm thu cho Vòng 2.

### 4.5 Tiêu chí nghiệm thu cho F-14 trong UC-12

F-14 không có US riêng trong nguồn BRD v1.1; tiêu chí dưới đây mô tả UC-12.

| Mã | Cho trước | Khi | Thì |
|---|---|---|---|
| F14-1 | Cửa hàng đang bật đồng ý mục đích "chia sẻ với VPBank"; người dùng có Q5 | Gửi bản tóm tắt | Hệ thống gửi mô phỏng; bản gửi có mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng kèm lý do, tóm tắt AI; ghi nhật ký |
| F14-2 | Cửa hàng tắt đồng ý mục đích "chia sẻ với VPBank" | Gửi bản tóm tắt | Bị chặn, trả 403 `CONSENT_REQUIRED`, ghi nhật ký (ca lỗi) |
| F14-3 | Bản tóm tắt có trường dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng hoặc đề xuất số tiền vay | Xem trước hoặc gửi | Hệ thống chặn, thông báo lỗi kiểm nội dung; API trả 422 `BUSINESS_RULE_VIOLATION` (ca biên) |
| F14-4 | Người dùng chỉ có Q1 | Mở SC-6 | Chỉ xem trước; không gửi được |
| F14-5 | Người dùng có Q5 nhưng không phải người gửi hợp lệ theo phiên | Gọi API gửi | Trả 403 `PERMISSION_DENIED`, ghi nhật ký |
