# Khách hàng mục tiêu

Ngày 12/12/2026 · Hack4Biz Vòng 2 · AI Merchant Revenue Assurance Agent

Bản chốt về khách hàng mục tiêu, persona, ca demo và việc còn mở. Số liệu thị trường: xem [THI_TRUONG.md](THI_TRUONG.md).

## 1. Quyết định chốt

| Hạng mục | Chốt |
|---|---|
| Khách hàng thí điểm | Doanh nghiệp nhỏ và vừa bán lẻ hàng hóa, có ít nhất một kênh online tự vận hành, có ít nhất một hãng COD hoặc sàn quyết toán theo đợt, chưa có ERP bao phủ đối soát xuyên kênh. Chỉ tuyển doanh nghiệp cung cấp được dữ liệu và bố trí được người xử lý cùng hai người duyệt định danh. Khả năng phân vai phải kiểm tra ở từng doanh nghiệp. |
| Hộ kinh doanh | Thuộc thị trường mở rộng. Giữ MCH-030 làm ca kiểm thử MVP cho tình huống có khoản COD lớn. Chỉ mở thí điểm thực tế khi VPBank xác nhận chế độ một chủ: hệ thống tự áp theo loại hình khi đăng ký, chủ hộ tự duyệt, hồ sơ trên 1.000.000đ hoặc đổi sổ sách thêm xác thực lại (BRD 10.5). |
| Phát biểu vấn đề | Merchant khó xác định từng đơn đã thu đúng, đã được quyết toán đúng và đã về tài khoản đúng hạn hay chưa. Cần tách tiền phải trả lại khách, tiền quá hạn đang nằm ở bên thứ ba, tiền bị trừ thiếu/sai và tiền còn trong hạn. |
| Kênh ưu tiên | Đơn hàng, thanh toán và sao kê là nền đối chiếu. Ưu tiên COD và sàn để truy khoản tiền chưa về, QR/cổng web để phát hiện thu trùng và hoàn tiền. POS/SoftPOS phục vụ merchant có quầy. F&B và tích hợp production nằm trong lộ trình. |
| Giá trị VPBank | Đối soát xuyên kênh, đề xuất dịch vụ thanh toán phù hợp, cơ hội tăng số dư giao dịch. Giả định CASA và bán chéo tín dụng cần kiểm chứng. Ghi nhận đồng ý trước khi dùng doanh thu đã xác minh cho mục đích khác. Tích hợp NEOBiz và chính sách giá là giả thuyết triển khai cần VPBank xác nhận. |

Căn cứ lựa chọn thị trường và các giả thuyết ưu tiên nằm ở [phương pháp chọn phân khúc](research/07_phuong_phap_chon_phan_khuc.md). Các vòng [debate](research/debate/) là lịch sử nghiên cứu; lập luận dùng độ phủ demo để chọn hoặc loại thị trường đã được thay thế. Yêu cầu đề bài chỉ dùng để xác định phạm vi và kiểm thử MVP.

## 2. Phân khúc và quy mô

**Chốt:** doanh nghiệp nhỏ và vừa bán lẻ hàng hóa, có ít nhất một kênh online tự vận hành, có ít nhất một hãng COD hoặc sàn quyết toán theo đợt, chưa có ERP bao phủ đối soát xuyên kênh, và bố trí được người xử lý cùng người duyệt.

### 2.1 So sánh và chọn phân khúc

Đánh giá dưới đây dựa trên nghiên cứu tài liệu và giả thuyết triển khai của nhóm, chưa có khảo sát mức sẵn sàng chi trả. Không dùng cấu trúc, tỷ trọng giao dịch hoặc độ phủ các shop demo để xếp hạng thị trường.

| Phương án | Mức phù hợp với bài toán | Điều kiện vận hành | Quyết định đề xuất |
|---|---|---|---|
| SME bán lẻ hàng hóa có online và COD/sàn | Có dòng tiền COD/sàn và sao kê cần đối chiếu. Nhu cầu thực tế có căn cứ từ quy trình nhà cung cấp; mức độ đau và khả năng tiếp cận cần kiểm chứng. | Tuyển doanh nghiệp có người chịu trách nhiệm đối soát và bố trí được hai người duyệt. | **Thí điểm ưu tiên.** Gồm doanh nghiệp nhỏ và vừa. |
| Hộ kinh doanh có online và COD/sàn | Cùng nỗi đau, cần trải nghiệm đơn giản và ít thao tác. | Hộ một chủ dùng chế độ một chủ, không phải mời thêm người duyệt (cần VPBank xác nhận); chi phí sử dụng cần làm rõ. | **Lộ trình mở rộng**, giữ ca kiểm thử hộ trong MVP. |
| Cửa hàng chỉ bán tại quầy | Nhu cầu xác nhận QR/POS đã có nhiều công cụ cung cấp. | Cần chứng minh thêm lợi ích của đối soát xuyên nguồn. | Ngoài trọng tâm tuyển pilot ban đầu. |
| F&B qua app giao đồ ăn | Có nhu cầu đối chiếu doanh thu, phí và tiền về ngân hàng theo hướng dẫn ShopeeFood. | Nhóm cần bổ sung hợp đồng, dữ liệu và phỏng vấn chuyên ngành. | Chưa ưu tiên pilot đầu; chưa đủ bằng chứng để kết luận nhu cầu thấp hơn bán lẻ hàng hóa. |
| Doanh nghiệp có ERP bao phủ đối soát | Có bài toán chuyên sâu nhưng khả năng trùng năng lực và yêu cầu tích hợp cao. | Đòi hỏi nguồn lực triển khai, bảo mật và kết nối riêng. | Ngoài trọng tâm pilot ban đầu. |

**Tiêu chí tuyển merchant** — Bán hàng hóa, có online tự vận hành, có COD hoặc sàn trả tiền theo đợt, còn khoảng trống đối soát xuyên kênh, cung cấp được dữ liệu liên quan và bố trí được người xử lý/duyệt. Ngưỡng doanh thu và doanh số miễn phí thuê POS chỉ là thông tin tham khảo cho từng dịch vụ. Điều kiện “online tự vận hành” là lựa chọn giới hạn phạm vi, sẽ được rà lại nếu phỏng vấn cho thấy nhóm chỉ bán sàn có nhu cầu cao hơn.

**Điều kiện mở lại quyết định** — Mentor/VPBank xác nhận ưu tiên hộ và giải được cơ chế hai người duyệt, hoặc pilot cho thấy SME thiếu dữ liệu/khó tiếp cận hơn dự kiến. Khi đó BA/PO cập nhật phân khúc, persona và kênh tiếp cận cùng nhau.

### 2.2 Ước tính quy mô [SUY LUẬN + GIẢ ĐỊNH]

Nền VPBank khoảng **200.000 khách SME** (#33, báo cáo thường niên 2025), khác với số doanh nghiệp dùng NEOBiz. Bốn tỷ lệ lọc dưới đây **chưa có nguồn thống kê**, áp tuần tự lên số còn lại. Các cột là độ nhạy của **quy mô tệp**, độc lập với ba kịch bản adoption của mô hình ROI.

| Bước lọc | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Thuộc ngành bán hàng hóa [GIẢ ĐỊNH] | 10% | 20% | 30% |
| Có kênh online tự vận hành [GIẢ ĐỊNH] | 5% | 15% | 25% |
| Có COD hoặc sàn trả theo đợt [GIẢ ĐỊNH] | 50% | 65% | 80% |
| Chưa có ERP bao phủ đối soát [GIẢ ĐỊNH] | 50% | 65% | 80% |
| **Trong tệp 200.000 SME VPBank, trước làm tròn** | **250** | **2.535** | **9.600** |
| **Quy mô làm tròn dùng để thảo luận** | **~250** | **~2.500** | **~9.600** |

Công thức cơ sở: 200.000 × 20% × 15% × 65% × 65% = **2.535 SME**, làm tròn khoảng **2.500**. Đây là ước tính phục vụ lập kế hoạch, chưa phải số khách đủ điều kiện được VPBank xác nhận. Chưa lượng hóa tỷ lệ cung cấp đủ dữ liệu, có hai người duyệt và đồng ý tham gia, nên tệp triển khai thực tế có thể nhỏ hơn.

**Chưa định lượng tệp DNNVV toàn quốc sau lọc:** 859.048 DN là số cuối 2025, tỷ trọng khoảng 97% DNNVV là số cuối 2024. Không nhân hai số khác kỳ để suy ra 833.000 DNNVV hoặc các quy mô toàn quốc sau lọc. Hai số chỉ dùng làm bối cảnh riêng cho đến khi có thống kê cùng kỳ và cùng định nghĩa.

**Liên kết với ROI:** mô hình chính giữ cố định tệp làm việc **2.500 SME**, xét adoption năm 3 ở **20% / 50% / 80%**, tương ứng **500 / 1.250 / 2.000 merchant hoạt động**. Đây là giả định mô hình, cần đối chiếu nguyên văn Phụ lục B. Tệp **10.000 merchant** chỉ là kịch bản mở rộng có điều kiện, vượt cả mức cao 9.600 của phép lọc hiện tại; không gộp hộ kinh doanh để bù quy mô mà chưa có dữ liệu. [Mô hình ROI](research/06_mo_hinh_roi.md)

**Ngoài pilot đầu:** cửa hàng chỉ bán tại quầy, F&B qua app giao đồ ăn, doanh nghiệp chỉ bán trên sàn, doanh nghiệp lớn đã có ERP, ngành dịch vụ và B2B. Đây là giới hạn phạm vi thí điểm. Hộ kinh doanh thuộc lộ trình mở rộng. Việc chưa ưu tiên một nhóm không chứng minh nhóm đó thiếu nhu cầu.

### 2.3 Persona và thứ tự ưu tiên

Các persona là nhân vật giả định để thiết kế và kiểm thử, hình thành từ nghiên cứu tài liệu.

| Persona | Bối cảnh và nhu cầu | Thành công mong muốn |
|---|---|---|
| Chủ SME bán online kèm COD | Cần biết tổng tiền chưa về, bên đang giữ, khoản nào phải xử lý trước và lý do đổi/giữ kênh thanh toán. | Xem được danh sách ưu tiên và bằng chứng, duyệt đúng thẩm quyền. |
| Kế toán/nhân viên thanh toán | Đang ghép file đơn, quyết toán và sao kê, xử lý thu trùng, phí và công nợ. | Truy từng con số về dữ liệu gốc, soạn hồ sơ nhanh, giảm công đối chiếu lặp lại. |
| Chủ hộ trong lộ trình | Tự quản lý thu chi, cần tiếng Việt dễ hiểu và ít thao tác. | Biết số việc cần làm, tiền đang chờ và chế độ duyệt đang áp dụng. |
| RM/người quản lý quan hệ VPBank | Cần trao đổi dịch vụ dựa trên dòng tiền đã xác minh và sự đồng ý theo mục đích. | Nhìn được chỉ số phù hợp quyền truy cập và lý do đề xuất dịch vụ. |

Ưu tiên nghiệp vụ theo thứ tự **tiền của khách → khoản quá hạn → phí/khấu trừ cần kiểm → khoản đang chờ**. Nhu cầu đo ở pilot gồm giờ đối soát, số cảnh báo đúng/sai, số tiền thu hồi thực tế và thời gian đóng vụ việc. [Persona nền và user story](research/debate/R2_proposer.md)

## 3. Demo và luồng kiểm soát

Các merchant và đơn dưới đây là dữ liệu giả lập, chỉ phục vụ thiết kế và kiểm thử yêu cầu. MCH-018 là công ty nhỏ, MCH-011 là công ty vừa; giữ MCH-030 làm ca kiểm thử hộ. Việc phủ các ca này không phải căn cứ chọn phân khúc hoặc ước tính nhu cầu thị trường.

Dùng ngày chốt **02/12/2026**, giờ Việt Nam. Phí làm tròn đến đồng theo Phụ lục A. Chọn **P-06 = 0đ sau làm tròn** cho đối chiếu số tiền đã cùng cơ sở tính. Đưa chênh lệch còn lại ra kiểm tra kèm bằng chứng và nguyên nhân, tránh tự động kết luận thất thoát. Dev xác nhận lại số và ngày từ dữ liệu khi chạy MVP. Đề bài và công thức · [Dữ liệu và phương pháp từng ca](research/debate/R2_proposer.md)

| Ca | Kết luận cần thấy trên màn hình | Hành động |
|---|---|---|
| 1 · ORD-00047 / MCH-018 | COD J&T quá hạn, dự kiến 14/09, còn **418.460đ** sau phí. | NV phụ trách hãng lập yêu cầu đối soát, 1 người duyệt có tên. |
| 2 · ORD-00373 / MCH-011 | Thu hai lần. Khách bị trừ thừa **931.000đ**, merchant nhận thêm **922.807đ** sau phí. | Ưu tiên 1. Đề xuất hoàn **931.000đ** và ghi nhận khoản phải trả. Luồng có sửa sổ cần người duyệt thứ hai. |
| 3 · ORD-02186 / MCH-018 | **120.990đ** đang về, dự kiến 02/12 và còn ân hạn đến hết 03/12. | Ghi vết quyết định chờ. Khóa hành động khiếu nại và hiện mốc kiểm tra lại. |
| 4 · ORD-01646 / MCH-030 | COD J&T quá hạn, dự kiến 11/11, còn **2.483.020đ** sau phí. | Demo trạng thái chờ người duyệt thứ hai. Có thể mô phỏng hai tài khoản định danh nhưng chỉ mở luồng khi đủ duyệt. |

Mọi đề xuất hành động cần một người duyệt có tên. Trên 1 triệu đồng hoặc có thay đổi sổ sách cần người thứ hai. Đây là quy tắc của mục 6.4. Agent chỉ đề xuất và lưu vết bằng chứng. Dữ liệu người mua được che trong prompt, log và video. Khóa chia sẻ chéo merchant và ghi nhận đồng ý theo mục đích trước khi sử dụng doanh thu xác minh. Yêu cầu đề bài

## 4. Bàn giao và việc còn mở

| Nơi nhận | Dùng nội dung | Người phụ trách đề xuất |
|---|---|---|
| BRD §2–3, §6, §9–13 | Phát biểu vấn đề, phân khúc, kênh, P-06, kiểm soát và giới hạn của số liệu. | BA rà vào [dàn ý BRD](brd/00_dan_y_BRD.md). |
| Slide vấn đề, giải pháp và 1–2 slide tài chính | Dùng luận điểm mục 2, giá trị VPBank và ba kịch bản adoption tại THI_TRUONG.md §3. Gắn nhãn giả định ngay trên slide. | Người phụ trách slide/ROI xác nhận đầu vào trước khi khóa slide. |
| Wireframe, README, video | Hai màn hình merchant và bốn ca. Hiện lý do xếp hạng, chờ đúng hạn và bằng chứng duyệt. | Dev/QA đối chiếu theo lần chạy MVP trước khi quay. |
| Q&A Mentor/VPBank 13–14/12 | Xác nhận người duyệt thứ hai cho hộ một chủ, SLA kênh VPBank, phí ví/QR EcomPay và cấu hình MID. Hỏi dữ liệu có thể cấp để đo giờ tiết kiệm, tỷ lệ thu hồi, CASA và nhu cầu tín dụng. | BA/PO mang câu hỏi đi workshop và cập nhật quyết định theo câu trả lời. |

Phạm vi thủ tục tra soát theo từng loại thanh toán và các khẳng định pháp lý cần được tra theo văn bản hiện hành trước khi trích cụ thể lên slide. Demo sử dụng SLA hợp đồng giả lập và quy tắc phê duyệt của đề bài.
