# M6. Kênh thu và VPBank – 01. Yêu cầu chi tiết

Tài liệu đặc tả yêu cầu nghiệp vụ của module M6: chấm điểm kênh thu tiền theo cửa hàng (F-24), hiện phương án dịch vụ VPBank có điều kiện (F-06), tư vấn bằng AI luồng L3 (SC-5) và bản tóm tắt gửi VPBank mô phỏng (F-14). Nội dung bám BRD v1.1 và tài liệu quy ước chung.

## 1. Bảng yêu cầu nghiệp vụ (BR) của module

Chép nguyên văn từ BRD v1.1.

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-13 | M6 | Bản tóm tắt gửi VPBank: xem trước, chỉ gửi khi cửa hàng bật đồng ý đúng mục đích, gửi mô phỏng, ghi nhật ký; có mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng kèm lý do, tóm tắt AI; không có dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng hay đề xuất số tiền vay | Should | P1 | Điểm nhấn D | Đồng ý tắt thì bị chặn; kiểm nội dung theo danh sách có và không có |
| BR-23 | M6 | Khuyến nghị kênh thu tiền theo cửa hàng (giữ, đổi nhà cung cấp, thêm, bỏ kênh) bằng chấm bảy tiêu chí có trọng số (mục 11.1); chỉ so trên tiêu chí có bằng chứng ở cả hai phía, tiêu chí thiếu bằng chứng được đánh dấu, không tự điền | Must | P0 | Đề bài mục 6.2 (Đề xuất); ND-04, ND-07 | MCH-018, MCH-011 có điểm theo tiêu chí và kết luận một trong bốn loại; đổi trọng số thì điểm đổi |
| BR-24 | M6 | Phương án VPBank có điều kiện: khi khuyến nghị kênh nêu dịch vụ không phải của VPBank, hoặc giữ cấu hình không phải VPBank, hiện dịch vụ VPBank gần nhất (EcomPay, MerchantQR, POS/SmartPOS, SoftPOS), so với lựa chọn hàng đầu và nêu điều gì làm nó tốt hơn; không áp dụng cho hành động cấp đơn. Với COD: gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD. Với sàn (D-21): khi khuyến nghị giữ kênh sàn, vẫn hiện EcomPay là dịch vụ VPBank gần nhất (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn và nêu điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; ghi rõ EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận". Phí chưa công bố ghi "Cần VPBank xác nhận" | Must | P0 | Đề bài mục 6.3; ND-07; A5; D-21 | SC-5 của MCH-018, MCH-011 hiện đúng theo điều kiện; dòng COD có gợi ý thu trước; dòng sàn hiện EcomPay so với sàn đúng D-21 |
| BR-25 | M6 | Biểu phí VPBank (P-11, hiệu lực 01/08/2026, chưa VAT) do Backend giữ và tính phí; RAG chỉ trích tài liệu còn hiệu lực kèm nguồn, không có nguồn thì "chưa có thông tin"; chưa công bố thì "Cần VPBank xác nhận"; không dùng phí trong dữ liệu giả gán cho VPBank; chỉ nói "tiết kiệm phí" khi đủ biểu phí để so | Must | P0 | Đề bài mục 6.3; S-20 | Phí hiển thị khớp biểu phí công bố; câu hỏi ngoài tài liệu trả lời "chưa có thông tin" |
| BR-27 | M6 | Kết nối nhu cầu tư vấn: chuyển sang tầm nhìn, thuộc F-18; không chấm điểm tín dụng, không đề xuất số tiền vay | Won't | P2 | Quyết định 16/12 (A6, B4) | Không phát triển trong Vòng 2 |

## 2. Quy tắc nghiệp vụ chi tiết

### R-M6-01. Phạm vi dữ liệu, tách cửa hàng và thời điểm chấm

| Mục | Nội dung |
|---|---|
| Nội dung | Mọi số liệu chấm kênh lọc theo cửa hàng của phiên. API đọc lấy phạm vi cửa hàng từ phiên; API ghi không nhận `merchant_id` từ client. Số tiền là số nguyên VND; ngày theo ISO 8601 giờ Việt Nam. Ngày đánh giá mặc định là P-01, hiển thị dạng ngày 02/12/2026. Bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung (F-12, M2), áp dụng cho mọi màn hình đọc kết quả đối soát; SC-5 không có ô chọn mô phỏng riêng. Chế độ mô phỏng dùng mốc khác và không ghi đè chế độ chuẩn; trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả `STATE_CONFLICT`. |
| Công thức / Điều kiện | `merchant_id = phạm vi phiên`; `ngày đánh giá = P-01` khi không truyền tham số; nhãn "Mô phỏng" trên thanh trên chung khi ngày đánh giá khác P-01 hoặc khi chạy F-12. |
| Tham số / Bảng | P-01; C2 |
| BR | BR-23, BR-33 |

### R-M6-02. Bảy tiêu chí chấm kênh và trọng số

| Mục | Nội dung |
|---|---|
| Nội dung | Mỗi kênh và nhà cung cấp đang dùng được chấm trên bảy tiêu chí. Trọng số lấy từ C6 (P-13), tổng 100. Không gắn cứng trọng số theo mã kênh hay mã đơn. |
| Công thức / Điều kiện | Bảy tiêu chí: (1) Phí so với hợp đồng – 15; (2) Phí hiệu dụng tuyệt đối – 15; (3) Tốc độ tiền về – 20; (4) Tỷ lệ khớp – 20; (5) Tiền đang rủi ro – 15; (6) Tuổi nợ – 5; (7) Mức phụ thuộc bên thứ ba – 10. |
| Tham số / Bảng | P-13; C6 |
| BR | BR-23, BR-31 |

Cách đo từng tiêu chí (mục 11.1 BRD):

| Tiêu chí | Đo bằng |
|---|---|
| Phí so với hợp đồng | Phí, hoa hồng, khấu trừ thực tế so với hợp đồng |
| Phí hiệu dụng tuyệt đối | Tổng phí (gồm phần cố định) ÷ giá trị khách trả |
| Tốc độ tiền về | Số ngày làm việc từ giao dịch đến khi tiền về, so với SLA |
| Tỷ lệ khớp | Tỷ lệ đơn khớp đủ giữa dự kiến và thực tế |
| Tiền đang rủi ro | Tổng chênh lệch quá hạn của kênh |
| Tuổi nợ | Phân bố theo P-07 (0–7 / 8–30 / trên 30 ngày) |
| Mức phụ thuộc bên thứ ba | Tỷ trọng giá trị đơn của kênh hoặc nhà cung cấp lớn nhất |

### R-M6-03. Quy đổi điểm từng tiêu chí về thang 0–100

| Mục | Nội dung |
|---|---|
| Nội dung | Mỗi tiêu chí quy về thang 0–100 theo cùng một công thức, hướng tốt hơn nhận điểm cao hơn. |
| Công thức / Điều kiện | Đề xuất để chốt: với tiêu chí càng thấp càng tốt, `điểm = 100 × (giá trị lớn nhất – giá trị kênh) ÷ (giá trị lớn nhất – giá trị nhỏ nhất)` trên tập kênh có bằng chứng; tiêu chí càng cao càng tốt đảo chiều. Mẫu số bằng 0 thì các kênh cùng nhận 100 điểm. Cần xác nhận: công thức quy đổi chuẩn cho từng tiêu chí và tập so sánh (BA cùng nhóm phát triển). |
| Tham số / Bảng | P-13; P-07 |
| BR | BR-23 |

### R-M6-04. Chỉ so trên tiêu chí có bằng chứng ở cả hai phía

| Mục | Nội dung |
|---|---|
| Nội dung | Tiêu chí chỉ được dùng khi có bằng chứng ở cả kênh hiện tại và phương án thay thế. Tiêu chí thiếu bằng chứng ghi "chưa đủ bằng chứng", không tự điền, không dùng để nâng hay hạ thứ hạng. |
| Công thức / Điều kiện | `trạng thái tiêu chí = "chưa đủ bằng chứng"` nếu thiếu `evidence_ref` ở một trong hai phía; tiêu chí bị loại khỏi phép so và khỏi tổng điểm. |
| Tham số / Bảng | C6; P-13 |
| BR | BR-23, BR-25 |

### R-M6-05. Điểm tổng hợp có trọng số

| Mục | Nội dung |
|---|---|
| Nội dung | Điểm tổng của kênh là tổng có trọng số các tiêu chí đủ bằng chứng. So sánh giữa kênh hiện tại, phương án thay thế và dịch vụ VPBank trên cùng tập tiêu chí đủ bằng chứng. |
| Công thức / Điều kiện | `điểm tổng = Σ(điểm tiêu chí × trọng số P-13 của tiêu chí) ÷ Σ(trọng số các tiêu chí đủ bằng chứng) × 100`. Cần xác nhận: quy tắc chuẩn hóa trọng số khi loại tiêu chí thiếu bằng chứng (BA). Không đủ tiêu chí để so sánh thì hiển thị "chưa đủ dữ liệu để chấm", không kết luận. |
| Tham số / Bảng | P-13; P-14 |
| BR | BR-23 |

### R-M6-06. Bốn loại kết luận khuyến nghị

| Mục | Nội dung |
|---|---|
| Nội dung | Kết luận khuyến nghị thuộc đúng một trong bốn loại: giữ, đổi nhà cung cấp, thêm kênh, bỏ kênh. |
| Công thức / Điều kiện | **Giữ:** kênh hiện tại điểm cao nhất, hoặc chênh lệch với phương án thay thế nhỏ hơn P-14 (10 điểm). **Đổi nhà cung cấp:** có nhà cung cấp cùng loại dòng tiền hơn ít nhất P-14 điểm. **Thêm kênh:** dòng tiền có tỷ lệ khớp thấp hoặc thiếu mã đơn (ví dụ ND-07) và có kênh tự đối soát được (QR động theo đơn). **Bỏ kênh:** điểm thấp kéo dài, tiền đang rủi ro cao so với giá trị giao dịch. Cần xác nhận: ngưỡng "tỷ lệ khớp thấp", "kéo dài", "tiền đang rủi ro cao" và thứ tự ưu tiên khi cùng thỏa nhiều kết luận (BA). |
| Tham số / Bảng | P-14; P-13; P-07 |
| BR | BR-23 |

### R-M6-07. Phí hiệu dụng và biểu phí VPBank

| Mục | Nội dung |
|---|---|
| Nội dung | Backend giữ và tính phí theo biểu phí P-11 (hiệu lực 01/08/2026, chưa VAT). Phí hiệu dụng lấy tổng phí gồm phần cố định chia giá trị khách trả. Phí VPBank chỉ lấy từ biểu phí công bố có ngày (P-11, S-20). |
| Công thức / Điều kiện | `phí hiệu dụng = tổng phí (gồm phần cố định) ÷ giá trị khách trả`. Ví dụ: đơn 1.000.000đ trả bằng thẻ ghi nợ nội địa; EcomPay theo biểu phí niêm yết 0,7% + 1.500đ = 8.500đ (chưa VAT); hợp đồng giả lập thẻ nội địa của OnePay 1,76% = 17.600đ. Thời gian tiền về của EcomPay chưa công bố nên tiêu chí tốc độ tiền về bị loại khỏi phép so. |
| Tham số / Bảng | P-11; P-06; S-20 |
| BR | BR-23, BR-25 |

Biểu phí P-11 (hiệu lực 01/08/2026, chưa VAT):

| Dịch vụ | Phí |
|---|---|
| MerchantQR – VietQR Pay | 0,3% |
| MerchantQR – VietQR Global | 0,6% |
| Thẻ ghi nợ nội địa | 0,7% |
| Thanh toán trực tuyến thẻ nội địa | 0,7% + 1.500đ/giao dịch |
| Thuê SmartPOS | 200.000đ/tháng (miễn từ 60 triệu đồng/tháng qua máy) |
| Thuê SoftPOS | 50.000đ/tháng (miễn từ 100 triệu đồng/tháng) |

### R-M6-08. Điều kiện hiển thị phương án VPBank

| Mục | Nội dung |
|---|---|
| Nội dung | Hiện phương án VPBank khi khuyến nghị kênh của cửa hàng nêu dịch vụ không phải của VPBank, hoặc cửa hàng giữ cấu hình không phải VPBank. Với dòng tiền sàn, khi khuyến nghị giữ kênh sàn, vẫn hiện EcomPay là dịch vụ VPBank gần nhất theo R-M6-12 (D-21). Không hiện phương án VPBank cho hành động cấp đơn (khiếu nại, hoàn tiền, chỉnh sổ). |
| Công thức / Điều kiện | `hiện phương án = (dịch vụ trong khuyến nghị không phải VPBank) OR (giữ cấu hình không phải VPBank)`; với `dòng tiền = sàn` và khuyến nghị giữ kênh sàn: hiện `vpbank_plan` theo R-M6-12; `loại hành động ∈ {khiếu nại, hoàn tiền, chỉnh sổ}` thì `không hiện`. |
| Tham số / Bảng | C6; P-11 |
| BR | BR-24 |

### R-M6-09. Ghép dịch vụ VPBank theo dòng tiền

| Mục | Nội dung |
|---|---|
| Nội dung | Dịch vụ VPBank gần nhất được ghép theo dòng tiền và bên giữ tiền. |
| Công thức / Điều kiện | EcomPay cho thẻ, ví, QR cổng trên web và đơn tự bán ngoài sàn (kênh web hoặc mạng xã hội của chính cửa hàng). MerchantQR cho VietQR và chuyển khoản. POS, SmartPOS, SoftPOS cho thẻ tại quầy. Dòng tiền COD theo R-M6-11; dòng tiền sàn theo R-M6-12. |
| Tham số / Bảng | P-11 |
| BR | BR-24 |

### R-M6-10. Nội dung phương án VPBank và xếp hạng trung thực

| Mục | Nội dung |
|---|---|
| Nội dung | Phương án VPBank nêu dịch vụ VPBank gần nhất, so với lựa chọn hàng đầu và điều gì làm dịch vụ tốt hơn (ví dụ tiền về tài khoản VPBank thì hệ thống đọc được sao kê hằng ngày khi cửa hàng đồng ý kết nối, GA-15, và tự khớp đơn). Xếp hạng trung thực: dịch vụ VPBank đứng đầu cần cùng mức bằng chứng như dịch vụ khác; phí VPBank cao hơn thì ghi đúng; chỉ nêu "tiết kiệm phí" khi đủ biểu phí và điều kiện so sánh. |
| Công thức / Điều kiện | Không dùng mức 0% đã hết hạn 26/11/2026 (S-21). Không dùng phí trong dữ liệu giả lập làm phí VPBank. Phí, thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận" và tiêu chí tương ứng loại khỏi phép so (GA-06). |
| Tham số / Bảng | P-11; S-20; S-21; GA-06 |
| BR | BR-24, BR-25 |

### R-M6-11. Dòng tiền COD

| Mục | Nội dung |
|---|---|
| Nội dung | VPBank không có dịch vụ thay thế trực tiếp cho thu hộ COD. Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD. Khiếu nại cấp đơn: ngân hàng chỉ hỗ trợ bằng chứng. |
| Công thức / Điều kiện | `dòng tiền = COD` và `đơn thuộc kênh web` → hiển thị câu gợi ý thu trước qua MerchantQR hoặc EcomPay; `hành động = khiếu nại cấp đơn` → không hiện phương án VPBank. |
| Tham số / Bảng | P-11; GA-04 |
| BR | BR-24 |

### R-M6-12. Dòng tiền sàn

| Mục | Nội dung |
|---|---|
| Nội dung | Với dòng tiền sàn, khi khuyến nghị giữ kênh sàn, vẫn hiện dịch vụ VPBank gần nhất là EcomPay (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn. Nêu điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn; phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó. Ghi rõ giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận". Doanh thu thu qua kênh khác của cửa hàng vẫn xét EcomPay, MerchantQR, POS. |
| Công thức / Điều kiện | `dòng tiền = sàn` → hiện `vpbank_plan` với `service = EcomPay`, `compare_to_top = sàn`, `better_reason` nêu điều kiện EcomPay tốt hơn, `limit_note` ghi EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận"; không ghép dịch vụ thay thế trực tiếp cho sàn. |
| Tham số / Bảng | P-11; S-20 |
| BR | BR-24 |

### R-M6-13. Phí hoặc thời gian chưa công bố và nguồn phí

| Mục | Nội dung |
|---|---|
| Nội dung | Phí hoặc thời gian tiền về của dịch vụ chưa công bố ghi "Cần VPBank xác nhận"; tiêu chí tương ứng bị loại khỏi phép so. Chỉ dùng tài liệu và biểu phí còn hiệu lực có ngày. |
| Công thức / Điều kiện | `thời gian tiền về EcomPay = chưa công bố` → ghi "Cần VPBank xác nhận"; loại tiêu chí tốc độ tiền về cho EcomPay. Không dùng ưu đãi 0% đã hết hạn. Không dùng phí dữ liệu giả lập làm phí VPBank. |
| Tham số / Bảng | P-11; S-20; S-21; GA-06 |
| BR | BR-25, BR-24 |

### R-M6-14. Tư vấn AI luồng L3 bằng RAG

| Mục | Nội dung |
|---|---|
| Nội dung | AI luồng L3 tư vấn phương án VPBank tại SC-5 bằng RAG. Đầu vào là kết quả chấm kênh của bộ luật và tài liệu VPBank còn hiệu lực. RAG chỉ trích tài liệu VPBank còn hiệu lực, trả lời kèm nguồn (tên tài liệu, ngày hiệu lực). Không có nguồn thì trả lời "chưa có thông tin". Phí lấy từ Backend (P-11). Khung AI ghi nhãn "Do AI giải thích, có trích nguồn". |
| Công thức / Điều kiện | AI không tính phí, không sửa số, không tự bịa phí; không có quyền ghi, duyệt, gửi. Mô hình và tham số theo cấu hình Backend. Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; dữ liệu không đổi thì không gọi lại. |
| Tham số / Bảng | P-11; C6 |
| BR | BR-25, BR-24 |

### R-M6-15. Kiểm lại đầu ra AI và dự phòng khi AI không phản hồi

| Mục | Nội dung |
|---|---|
| Nội dung | Bộ luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; lệch thì chặn nội dung AI. AI không phản hồi thì màn hình vẫn hiện số liệu và kết luận của bộ luật, khung AI ghi "AI không phản hồi: số liệu của luật vẫn hiển thị". AI không có quyền ghi; mọi hành động thực thi do người có quyền thực hiện. |
| Công thức / Điều kiện | `nếu số tiền/ngày/mã trong đầu ra AI ≠ kết quả bộ luật` thì `trạng thái AI = bị chặn`, ghi nhật ký, API trả 422 `BUSINESS_RULE_VIOLATION`; trả mã 503 `AI_UNAVAILABLE` ở API AI khi AI không phản hồi, màn hình dùng dữ liệu luật. |
| Tham số / Bảng | C6; P-11; P-06 |
| BR | BR-23, BR-25, BR-33 |

### R-M6-16. Bản tóm tắt gửi VPBank (F-14)

| Mục | Nội dung |
|---|---|
| Nội dung | Bản tóm tắt có xem trước. Chỉ gửi khi cửa hàng đang bật đồng ý đúng mục đích "chia sẻ với VPBank". Gửi mô phỏng và ghi nhật ký. Người có Q5 thực hiện gửi theo UC-12; người có Q1 xem trước. Thao tác nằm tại SC-6 (module N); SC-5 và SC-10 chỉ có liên kết sang SC-6. |
| Công thức / Điều kiện | Nội dung có: mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng kèm lý do, tóm tắt AI (L2, M5). Nội dung không có: dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng, đề xuất số tiền vay. Điều kiện gửi: `đồng ý mục đích "chia sẻ với VPBank" = bật` AND `người gọi có Q5` AND `đã xem trước`; thiếu điều kiện thì chặn: thiếu Q5 trả 403 `ROLE_FORBIDDEN` (`details.required = "Q5"`); đồng ý đang tắt trả 403 `CONSENT_REQUIRED`. Cần xác nhận: tập trường "số tiền" cụ thể trong bản tóm tắt (BA). |
| Tham số / Bảng | C2; C6; C5 |
| BR | BR-13, BR-12 |

### R-M6-17. Vai trò RM chỉ xem

| Mục | Nội dung |
|---|---|
| Nội dung | RM chỉ thấy cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank". RM xem SC-1, SC-5, SC-10 ở chế độ chỉ xem; không thấy dữ liệu người mua, giao dịch chi tiết; không có nút thao tác ghi. Không có màn hình riêng cho RM. |
| Công thức / Điều kiện | `RM thấy cửa hàng` ⇔ `cửa hàng được phân công` AND `đồng ý "chia sẻ với VPBank" = bật`. Thu hồi đồng ý thì cửa hàng rời phạm vi ngay; Backend từ chối mọi yêu cầu dữ liệu của cửa hàng đó với RM. Tài khoản RM gọi API ghi nhận lỗi 403 `ROLE_FORBIDDEN`. |
| Tham số / Bảng | C2; C1 |
| BR | BR-26, BR-33 |

### R-M6-18. Phân quyền, nhật ký và cấu hình

| Mục | Nội dung |
|---|---|
| Nội dung | Backend kiểm quyền ở mọi API ghi. M6 dùng C1–C6; trọng số P-13, biểu phí P-11 và các tham số nằm trong C6. Người có Q5 sửa cấu hình tại SC-13 (module N), có kiểm hợp lệ trước khi lưu; mọi thay đổi ghi nhật ký kèm phiên bản. Cấu hình nới lỏng hơn mức sàn bị từ chối. |
| Công thức / Điều kiện | `Q1` xem SC-5; `Q5` sửa cấu hình và gửi F-14 theo R-M6-16; không có quyền Q2, Q3, Q4 trong nghiệp vụ M6. Mọi thay đổi P-13 làm điểm chấm lại theo R-M6-05 mà không sửa mã nguồn. |
| Tham số / Bảng | C1–C6; P-11; P-13; P-05 |
| BR | BR-31, BR-33, BR-34 |

### R-M6-19. Phạm vi không thực hiện trong Vòng 2

| Mục | Nội dung |
|---|---|
| Nội dung | Không phát triển F-16 (tối ưu kênh nâng cao), F-18 (kết nối nhu cầu tài chính, vay vốn, thấu chi) và BR-27. Không chấm điểm tín dụng, không đề xuất số tiền vay. Chỉ số sức khỏe dòng tiền không thay thế thẩm định của ngân hàng. |
| Công thức / Điều kiện | Không có API, màn hình hoặc trường dữ liệu cho F-16, F-18 trong Vòng 2. |
| Tham số / Bảng | – |
| BR | BR-27, BR-32 |

### R-M6-20. Lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và luật

| Mục | Nội dung |
|---|---|
| Nội dung | Kết quả chấm kênh, phương án VPBank và tư vấn AI lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật. Dữ liệu và cấu hình không đổi thì trả lại kết quả đã lưu, không gọi lại AI. |
| Công thức / Điều kiện | Khóa lưu: `merchant_id + kỳ + data_version + rules_version`. Đổi P-13 hoặc nạp dữ liệu mới thì `rules_version`/`data_version` đổi và tính lại. |
| Tham số / Bảng | C6; P-13; P-11 |
| BR | BR-23, BR-25, BR-31 |

## 3. Dữ liệu vào

| Trường | Kiểu | Nguồn | Mô tả |
|---|---|---|---|
| `merchant_id` | chuỗi | Phiên đăng nhập | Cửa hàng đang xem; RM lấy từ danh sách cửa hàng được phân công và đã đồng ý |
| `period` | chuỗi `YYYY-MM` | Yêu cầu | Kỳ chấm kênh và kỳ bản tóm tắt |
| `assessment_date` | ISO 8601 | P-01 | Ngày đánh giá; mặc định P-01, hiển thị dạng ngày 02/12/2026 |
| `channel_id`, `channel_name` | chuỗi | M2, M1 | Kênh thu tiền (ví dụ quầy QR, cổng web, COD, sàn Shopee, TikTok Shop) |
| `flow_type` | enum | M2 | `COD`, `MARKETPLACE`, `WEB_GATEWAY`, `BANK_TRANSFER`, `COUNTER`, `LOAN` |
| `provider_name`, `is_vpbank` | chuỗi, logic | M2, cấu hình | Nhà cung cấp/cổng/ngân hàng; cờ dịch vụ VPBank |
| `is_current_config` | logic | Cấu hình cửa hàng | Kênh/cấu hình đang dùng |
| `transaction_value_vnd` | số nguyên | M2 | Giá trị giao dịch của kênh |
| `customer_paid_vnd` | số nguyên | M2 | Giá trị khách trả |
| `fee_actual_vnd`, `fee_contract_vnd`, `fee_fixed_vnd` | số nguyên | M1, M2, hợp đồng | Phí thực tế, phí hợp đồng, phần cố định |
| `days_to_settle`, `sla_days` | số nguyên | M2, P-04 | Số ngày làm việc tiền về và SLA kênh |
| `matched_orders`, `total_orders` | số nguyên | M2 | Số đơn khớp đủ và tổng đơn để tính tỷ lệ khớp |
| `overdue_exposure_vnd` | số nguyên | M2 | Tổng chênh lệch quá hạn của kênh (tiền đang rủi ro) |
| `ageing_buckets` | đối tượng | M2, P-07 | Phân bố tuổi nợ 0–7 / 8–30 / trên 30 ngày |
| `concentration_share` | số thập phân | M2 | Tỷ trọng giá trị đơn của kênh hoặc nhà cung cấp lớn nhất |
| `evidence_refs` | danh sách | M1, M2 | Bằng chứng cho từng tiêu chí; rỗng thì tiêu chí "chưa đủ bằng chứng" |
| `vpbank_tariff` | đối tượng | P-11, Backend | Biểu phí VPBank hiệu lực 01/08/2026, chưa VAT |
| `rag_documents` | danh sách | Kho tài liệu VPBank | Tài liệu còn hiệu lực: mã, tên, ngày hiệu lực, nội dung |
| `consent_share_vpbank` | logic | N (F-10) | Cửa hàng đang bật đồng ý mục đích "chia sẻ với VPBank" |
| `user_permissions` | danh sách | Phiên, C1, C2 | Quyền Q1–Q5 của tài khoản |
| `cs1`–`cs5` | đối tượng | M5 (F-13) | Chỉ số sức khỏe dòng tiền và xếp hạng kèm lý do cho F-14 |
| `action_type` | enum | M3 | Loại hành động (khiếu nại, hoàn tiền, chỉnh sổ) để loại phương án VPBank |

## 4. Dữ liệu ra

| Trường | Kiểu | Mô tả |
|---|---|---|
| `recommendation_id` | chuỗi | Mã lần chấm |
| `merchant_id`, `period`, `assessment_date` | chuỗi/ngày | Phạm vi và thời điểm chấm |
| `data_version`, `rules_version` | chuỗi | Phiên bản dữ liệu và phiên bản luật/cấu hình |
| `channels[]` | danh sách | Từng kênh: mã, tên, nhà cung cấp, dòng tiền, cờ hiện tại, điểm tổng, hạng, kết luận |
| `channels[].criteria[]` | danh sách | Bảy tiêu chí: mã, tên, trọng số P-13, giá trị đo, điểm 0–100, trạng thái bằng chứng, `evidence_ref` |
| `channels[].excluded_criteria[]` | danh sách | Tiêu chí thiếu bằng chứng và lý do "chưa đủ bằng chứng" |
| `channels[].conclusion` | enum | `KEEP`, `SWITCH_PROVIDER`, `ADD_CHANNEL`, `DROP_CHANNEL`; nhãn tiếng Việt: Giữ, Đổi nhà cung cấp, Thêm kênh, Bỏ kênh |
| `channels[].top_choice`, `delta_vs_top` | chuỗi, số | Lựa chọn hàng đầu và chênh lệch điểm so với lựa chọn hàng đầu |
| `channels[].fee_effective_vnd`, `fee_effective_rate` | số nguyên, số thập phân | Phí hiệu dụng (VND và tỷ lệ) |
| `vpbank_plan` | đối tượng | `shown`, `service`, `flow_type`, `source`, `effective_date`, `fee_display`, `fee_status`, `settlement_time_status`, `compare_to_top`, `better_reason`, `better_condition`, `limit_note`, `text` |
| `vpbank_plan.fee_status` | enum | `PUBLISHED`, `UNPUBLISHED` (hiển thị "Cần VPBank xác nhận") |
| `cod_guidance` | chuỗi | Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web |
| `marketplace_note` | chuỗi | Ghi chú dòng tiền sàn: "EcomPay là dịch vụ gần nhất cho đơn tự bán ngoài sàn; so với sàn; không thay vai trò kéo khách của sàn; phí và thời gian tiền về: Cần VPBank xác nhận" |
| `advice` | đối tượng | `answer`, `citations[]` (tài liệu, ngày hiệu lực), `status` (`OK`, `NO_SOURCE`, `BLOCKED`, `UNAVAILABLE`), `model_config_version`, `generated_at` |
| `summary_preview` | đối tượng | Bản tóm tắt F-14: `merchant_code`, `period`, `amount`, `cs1`–`cs5`, `ranking[]`, `ai_summary`, `included_fields[]`, `excluded_fields[]`, `consent_checked` |
| `send_result` | đối tượng | `sent` (mô phỏng), `sent_at`, `sent_by`, `destination` (VPBank giả lập), `audit_log_id` |

## 5. Ca biên và xử lý lỗi

| Mã | Tình huống | Xử lý | BR |
|---|---|---|---|
| `CHANNEL_NO_EVIDENCE` | Một tiêu chí thiếu bằng chứng ở một phía | Đánh dấu "chưa đủ bằng chứng", loại khỏi phép so và tổng điểm, không tự điền | BR-23 |
| `CHANNEL_INSUFFICIENT_DATA` | Không đủ tiêu chí có bằng chứng để so sánh | Hiển thị "chưa đủ dữ liệu để chấm", không kết luận | BR-23 |
| `VPBANK_FEE_UNPUBLISHED` | Phí hoặc thời gian tiền về VPBank chưa công bố | Ghi "Cần VPBank xác nhận"; loại tiêu chí tương ứng khỏi phép so (GA-06) | BR-24, BR-25 |
| `VPBANK_PROMO_EXPIRED` | Biểu phí chỉ có ưu đãi 0% đã hết hạn 26/11/2026 | Không dùng mức 0%; dùng biểu phí P-11 hiệu lực 01/08/2026 | BR-25 |
| `COD_NO_DIRECT_SERVICE` | Dòng tiền COD | Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web; khiếu nại chỉ hỗ trợ bằng chứng | BR-24 |
| `MARKETPLACE_NO_REPLACEMENT` | Dòng tiền sàn, khuyến nghị giữ kênh sàn | Vẫn hiện EcomPay là dịch vụ VPBank gần nhất (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn; nêu điều kiện EcomPay tốt hơn (cửa hàng có lượng đơn tự bán ngoài sàn; phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó); ghi giới hạn EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận" | BR-24 |
| `ORDER_ACTION_NOT_ELIGIBLE` | Hành động cấp đơn (khiếu nại, hoàn tiền, chỉnh sổ) | Không hiện phương án VPBank | BR-24 |
| `CONSENT_REQUIRED` | Gửi bản tóm tắt F-14 khi đồng ý mục đích "chia sẻ với VPBank" đang tắt | Chặn gửi, trả lỗi 403 `CONSENT_REQUIRED`, ghi nhật ký | BR-13 |
| `SENDER_NOT_Q5` | Tài khoản không có Q5 gọi gửi bản tóm tắt | Trả lỗi 403 `ROLE_FORBIDDEN`, `details.required = "Q5"` | BR-13, BR-33 |
| `RM_NOT_ASSIGNED` | RM mở cửa hàng không được phân công hoặc đã thu hồi đồng ý | Trả lỗi 404 `NOT_FOUND` khi chưa phân công hoặc 403 `CONSENT_REQUIRED` khi đồng ý đã tắt; cửa hàng rời danh sách chọn ngay | BR-26 |
| `RM_WRITE_ATTEMPT` | Tài khoản RM gọi API ghi | Trả lỗi 403 `ROLE_FORBIDDEN`; ghi nhật ký | BR-26, BR-33 |
| `AI_UNAVAILABLE` | AI L3 không phản hồi hoặc quá thời gian | Trả 503 `AI_UNAVAILABLE` ở API AI; màn hình vẫn hiện số liệu và kết luận của bộ luật | BR-25 |
| `AI_OUTPUT_MISMATCH` | Số tiền, ngày, mã trong đầu ra AI lệch kết quả bộ luật | Chặn nội dung AI, hiện số liệu luật, ghi nhật ký; API trả 422 `BUSINESS_RULE_VIOLATION` | BR-25 |
| `AI_NO_SOURCE` | Câu hỏi hoặc tiêu chí không có tài liệu VPBank còn hiệu lực | Trả lời "chưa có thông tin", không suy đoán | BR-25 |
| `AI_FEE_INVENTED` | Đầu ra AI chứa mức phí không có trong P-11 hoặc tài liệu | Chặn câu trả lời; chỉ dùng phí Backend | BR-25 |
| `NO_DATA_PERIOD` | Kỳ chọn không có dữ liệu kênh | Trả danh sách rỗng, hiển thị trạng thái rỗng; không bịa số | BR-23 |
| `CONFIG_BELOW_FLOOR` | Cấu hình C3–C6 nới lỏng hơn mức sàn | Bị từ chối khi lưu tại SC-13 (module N), trả 422 `BUSINESS_RULE_VIOLATION` kèm lý do | BR-31, BR-34 |
| `CLIENT_MERCHANT_ID` | Client gửi `merchant_id` khác phạm vi phiên cho API ghi | Bỏ qua giá trị client; từ chối 404 `NOT_FOUND` nếu cố truy cập cửa hàng khác | BR-33 |

## 6. Giới hạn MVP

| Hạng mục | Giới hạn |
|---|---|
| Phạm vi P0 | F-24 và F-06 bắt buộc cho MCH-018 và MCH-011; hai cửa hàng demo có điểm theo tiêu chí và kết luận một trong bốn loại |
| Phạm vi P1 | F-14 xem trước và gửi mô phỏng khi đồng ý đang bật; F-22 vai trò RM chỉ xem, dùng lại SC-1, SC-5, SC-10 |
| Không làm | F-16, F-18, BR-27 trong Vòng 2; không chấm điểm tín dụng; không đề xuất số tiền vay |
| Dữ liệu | Bảy tiêu chí; bảy trọng số P-13; biểu phí P-11; tài liệu VPBank còn hiệu lực |
| AI | Chỉ luồng L3 cho SC-5; AI không ghi, không duyệt, không gửi; kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật |
| Phương án VPBank | Chỉ cho dòng tiền COD, sàn, cổng web, chuyển khoản/VietQR, tại quầy; không cho hành động cấp đơn; không có dịch vụ thay thế trực tiếp cho COD thu hộ; với sàn, hiện EcomPay cho đơn tự bán ngoài sàn theo D-21 |
| Thông tin chưa công bố | Thời gian tiền về EcomPay và phí ví: ghi "Cần VPBank xác nhận" (GA-06) |
| Cấu hình | Đọc C1–C6 từ bộ mẫu P0; sửa tại SC-12, SC-13 (module N, P1) |

## 7. Nội dung mục 11 BRD (11.1–11.5)

### 11.1 Phương pháp chấm kênh

Với mỗi cửa hàng, luật chấm điểm từng kênh và từng nhà cung cấp đang dùng, so với phương án thay thế có bằng chứng, rồi kết luận một trong bốn loại: giữ, đổi nhà cung cấp, thêm kênh, bỏ kênh. AI chỉ giải thích.

| Tiêu chí | Trọng số (P-13) | Đo bằng | Lý do |
|---|---:|---|---|
| Phí so với hợp đồng | 15 | Phí, hoa hồng, khấu trừ thực tế so với hợp đồng | Đo mức tuân thủ của nhà cung cấp đã có hợp đồng |
| Phí hiệu dụng tuyệt đối | 15 | Tổng phí (gồm phần cố định) ÷ giá trị khách trả | So được với dịch vụ chưa có hợp đồng, kể cả VPBank |
| Tốc độ tiền về | 20 | Số ngày làm việc từ giao dịch đến khi tiền về, so với SLA | Ảnh hưởng vốn lưu động |
| Tỷ lệ khớp | 20 | Tỷ lệ đơn khớp đủ giữa dự kiến và thực tế | Phản ánh công đối soát và độ sạch dữ liệu của kênh |
| Tiền đang rủi ro | 15 | Tổng chênh lệch quá hạn của kênh | Rủi ro mất tiền đang hiện hữu |
| Tuổi nợ | 5 | Phân bố theo P-07 | Phần lớn đã phản ánh qua tiền đang rủi ro |
| Mức phụ thuộc bên thứ ba | 10 | Tỷ trọng giá trị đơn của kênh hoặc nhà cung cấp lớn nhất | Rủi ro tập trung; nhẹ hơn vì không có ngưỡng công khai |

- Mỗi tiêu chí quy về thang 0–100 theo cùng công thức. Chỉ so trên tiêu chí có bằng chứng ở cả hai phía; tiêu chí thiếu bằng chứng ghi "chưa đủ bằng chứng", không tự điền, không dùng để nâng hay hạ thứ hạng.
- **Giữ:** kênh hiện tại điểm cao nhất, hoặc chênh lệch với phương án thay thế nhỏ hơn P-14. **Đổi nhà cung cấp:** có nhà cung cấp cùng loại dòng tiền hơn ít nhất P-14 điểm. **Thêm kênh:** dòng tiền có tỷ lệ khớp thấp hoặc thiếu mã đơn (ví dụ ND-07) và có kênh tự đối soát được (QR động theo đơn). **Bỏ kênh:** điểm thấp kéo dài, tiền đang rủi ro cao so với giá trị giao dịch.
- Ví dụ so phí hiệu dụng: đơn 1.000.000đ trả bằng thẻ ghi nợ nội địa. EcomPay theo biểu phí niêm yết: 0,7% + 1.500đ = 8.500đ (chưa VAT). Hợp đồng giả lập thẻ nội địa của OnePay: 1,76% = 17.600đ. Thời gian tiền về của EcomPay chưa công bố nên tiêu chí tốc độ bị loại khỏi phép so.

### 11.2 Giá trị VPBank theo 6 dòng tiền

| Dòng tiền · bên giữ tiền | Dịch vụ VPBank gần nhất | VPBank được gì | Ghi chú nguồn |
|---|---|---|---|
| COD · hãng vận chuyển | Không có dịch vụ thay thế trực tiếp cho thu hộ; gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD; khiếu nại cấp đơn: ngân hàng chỉ hỗ trợ bằng chứng | CASA nếu hãng trả COD về tài khoản VPBank; phí thu trước theo biểu phí MerchantQR, EcomPay (P-11); dữ liệu khoản phải thu khi cửa hàng đồng ý | Giả định (GA-04); BR-24 v1.1 |
| Sàn · sàn | Khuyến nghị giữ kênh sàn: EcomPay là dịch vụ VPBank gần nhất (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với sàn; EcomPay tốt hơn khi cửa hàng có lượng đơn tự bán ngoài sàn và phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về: Cần VPBank xác nhận; doanh thu thu qua kênh khác của cửa hàng vẫn xét EcomPay, MerchantQR, POS | CASA nếu tài khoản rút tiền sàn ở VPBank; dữ liệu khi cửa hàng đồng ý | D-21; BR-24 v1.1 |
| Cổng web (thẻ, ví, QR) · cổng thanh toán | EcomPay | Phí thẻ nội địa 0,7% + 1.500đ/giao dịch; thẻ quốc tế phát hành trong nước 1,4–2,2%, ở nước ngoài 3,5–3,8%; CASA | S-20; phí ví và thời gian tiền về chưa công bố (GA-06) |
| Chuyển khoản, VietQR · ngân hàng | MerchantQR (QR động theo đơn) | Phí 0,3% (VietQR Pay), 0,6% (VietQR Global); CASA; QR động giúp tự đối soát | S-20; ưu đãi 0% đã hết hạn 26/11/2026 (S-21) |
| Tại quầy · đơn vị chấp nhận thẻ | POS, SmartPOS, SoftPOS, MerchantQR | Thẻ ghi nợ nội địa 0,7%; thuê SmartPOS 200.000đ/tháng, SoftPOS 50.000đ/tháng (có miễn theo doanh số); VPBank là bên chấp nhận thẻ, tự xử lý tranh chấp | S-20 |
| Cho vay · – | Cho vay theo doanh thu đã xác minh | Lãi vay; cần đồng ý của cửa hàng | Lộ trình, không thuộc MVP |

### 11.3 Điều kiện hiển thị và quy tắc về phí

Mục này áp dụng BR-24 v1.1 và BR-25.

| Quy tắc | Nội dung |
|---|---|
| Điều kiện hiển thị | Hiện phương án VPBank khi khuyến nghị kênh của cửa hàng nêu dịch vụ không phải của VPBank, hoặc giữ cấu hình không phải VPBank (đề bài mục 6.3) |
| Không hiển thị | Hành động cấp đơn như khiếu nại, hoàn tiền, chỉnh sổ |
| Nội dung khi hiển thị | Dịch vụ VPBank gần nhất; so với lựa chọn hàng đầu; điều gì làm nó tốt hơn (ví dụ tiền về tài khoản VPBank thì hệ thống đọc được sao kê hằng ngày khi cửa hàng đồng ý kết nối, GA-15, và tự khớp đơn) |
| Ghép dịch vụ | EcomPay cho thẻ, ví, QR cổng trên web; MerchantQR cho VietQR và chuyển khoản; POS, SmartPOS, SoftPOS cho thẻ tại quầy |
| Dòng tiền COD | Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD; khiếu nại cấp đơn chỉ hỗ trợ bằng chứng |
| Dòng tiền sàn | Khi khuyến nghị giữ kênh sàn, vẫn hiện EcomPay là dịch vụ VPBank gần nhất (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn; nêu điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; ghi rõ EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố ghi "Cần VPBank xác nhận" (D-21) |
| Nguồn phí | Phí VPBank chỉ lấy từ nguồn công khai có ngày (P-11, S-20); không dùng mức 0% đã hết hạn (S-21); không dùng phí trong dữ liệu giả lập làm phí VPBank |
| Phí, thời gian tiền về chưa công bố | Ghi "Cần VPBank xác nhận"; tiêu chí tương ứng loại khỏi phép so (GA-06) |
| Xếp hạng trung thực | Dịch vụ VPBank đứng đầu cần cùng mức bằng chứng như dịch vụ khác; phí VPBank cao hơn thì ghi đúng như vậy; chỉ nêu "tiết kiệm phí" khi đủ biểu phí và điều kiện so sánh |

### 11.4 Khung màn hình cho 2 cửa hàng demo

Kết luận cuối do luật chấm khi chạy trên dữ liệu; dưới đây là nội dung dự kiến theo biểu phí công bố.

- **MCH-018, quầy và web:** quầy QR giữ chuyển khoản hoặc VietQR hiện tại nếu ưu tiên phí hợp đồng giả lập, MerchantQR 0,3% đáng xem khi QR động giảm công dò sao kê; quầy thẻ so với SmartPOS hoặc SoftPOS, với sản lượng thẻ thấp thì giữ phương án hiện tại; web giữ cổng hiện tại và đưa EcomPay vào so sánh.
- **MCH-011, web:** cùng cách so sánh EcomPay với cổng hiện tại; đổi khi tổng chi phí theo cơ cấu giao dịch và SLA đã xác nhận tốt hơn.
- **COD và sàn của cả hai cửa hàng:** giữ kênh bán. Dòng COD kênh web hiện gợi ý thu trước qua MerchantQR hoặc EcomPay để giảm tỷ trọng COD. Dòng sàn (Shopee, TikTok Shop của MCH-011) khi khuyến nghị giữ kênh sàn vẫn hiện EcomPay là dịch vụ VPBank gần nhất cho đơn tự bán ngoài sàn, so với lựa chọn hàng đầu là sàn; nêu điều kiện EcomPay tốt hơn (cửa hàng có lượng đơn tự bán ngoài sàn; phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó); EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về ghi "Cần VPBank xác nhận". Khiếu nại cấp đơn không hiện phương án VPBank.

### 11.5 CASA theo loại hình

- **Hộ kinh doanh:** có lý do pháp lý để gom tiền về một tài khoản đúng tên hộ, đã khai với cơ quan thuế (TT 25/2025/TT-NHNN, TT 18/2026/TT-BTC đã sửa bởi TT 50/2026/TT-BTC; S-14, S-15).
- **Công ty:** không có quy định tương tự. Lý do chuyển tài khoản nhận tiền về VPBank là giả định thiết kế: tiền về VPBank thì hệ thống đọc sao kê và đối soát hằng ngày khi cửa hàng đồng ý kết nối (GA-12, GA-15). Cả hai cửa hàng demo đang nhận tiền ở ngân hàng khác.
