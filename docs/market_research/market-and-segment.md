# Nghiên cứu thị trường và phân khúc MVP

Đầu vào bàn giao cho BRD, slide và demo Hack4Biz Vòng 2. Phạm vi dưới đây là phương án làm việc để nhóm tiếp tục triển khai và xác nhận tại pilot.

## Căn cứ thị trường và định vị

- **Bán lẻ trực tuyến đã có quy mô đáng kể.** Báo cáo thị trường nội địa của Bộ Công Thương ước khoảng **32 tỷ USD năm 2025**, tương đương **12% tổng mức bán lẻ**. [Nguồn dẫn báo cáo Bộ Công Thương](https://daibieunhandan.vn/thuong-mai-dien-tu-tru-cot-tang-truong-cua-thi-truong-ban-le-10402507.html)
- **QR tăng nhanh và cần được nối với đơn hàng.** Giá trị giao dịch QR năm 2025 tăng **124,06% so với 2024**, theo số liệu NHNN được báo chí dẫn. Với merchant vừa thu QR vừa bán qua COD hoặc sàn, mỗi nguồn có tham chiếu và lịch tiền về riêng. [Nguồn dẫn số liệu NHNN](https://vneconomy.vn/gia-tri-thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp.htm)
- **Định vị sản phẩm:** phần mềm bán hàng, cổng thanh toán và ngân hàng đã hỗ trợ xác nhận giao dịch hoặc báo cáo theo kênh. MVP tập trung vào bước kế tiếp, nối bằng chứng từ nhiều nguồn để giải thích chênh lệch từng đơn và đưa việc cần xử lý cho đúng người duyệt. [Hồ sơ nghiên cứu thị trường và giải pháp](01_raw_market_and_vpbank_research.md)

## So sánh và chốt khách hàng mục tiêu

| Phân khúc | Nhu cầu và khả năng triển khai | Quyết định |
| --- | --- | --- |
| SME bán lẻ đa kênh, có online và COD/sàn | Nhiều nguồn quyết toán, có thể truy chênh lệch theo đơn và bố trí người xử lý, người duyệt. | **Ưu tiên pilot.** Tuyển theo độ phức tạp dòng tiền và khả năng cung cấp dữ liệu. |
| Hộ kinh doanh đa kênh | Cùng nỗi đau nhưng thường ít người vận hành, cần làm rõ cơ chế duyệt thứ hai. | Mở rộng sau pilot, giữ một ca kiểm thử. |
| Cửa hàng chỉ bán tại quầy | Nhu cầu tập trung vào xác nhận QR/POS, ít nguồn quyết toán hơn. | Ngoài trọng tâm pilot. |
| F&B qua app giao đồ ăn | Có phí và khấu trừ nhưng cần dữ liệu, hợp đồng và quy tắc riêng. | Nghiên cứu ở giai đoạn mở rộng. |

**Người dùng chính** là kế toán hoặc nhân viên vận hành đang ghép đơn, bảng kê và sao kê. Họ cần biết khoản nào phải hoàn cho khách, khoản nào cần tra soát và khoản nào còn trong hạn. **Người quyết định** là chủ doanh nghiệp hoặc quản lý phụ trách dòng tiền. Họ cần thấy số tiền, bằng chứng và hành động đề xuất trước khi duyệt.

**Giới hạn bằng chứng.** Hai số liệu thị trường mô tả quy mô bán lẻ online và tăng trưởng QR. Tệp SME đáp ứng tiêu chí pilot, mức thất thoát và mức sẵn sàng chi trả cần đo qua phỏng vấn và pilot. [Căn cứ chọn SME-first](04_decision_methodology_and_final_proposal.md)

## Phạm vi pilot

- **Pilot:** SME bán lẻ hàng hóa đa kênh, có kênh online tự vận hành và ít nhất một hãng COD hoặc sàn quyết toán theo đợt. Ưu tiên doanh nghiệp còn phải đối soát thủ công xuyên kênh và có thể bố trí hai người duyệt định danh.

COD và sàn thường gom nhiều đơn vào một lần quyết toán. Phí, hoàn tiền và bù trừ làm số tiền nhận khác số bán. Vì vậy MVP cần nối từng đơn với thanh toán, bảng kê quyết toán và sao kê.

## Phạm vi bàn giao cho demo

| Ca giả lập | Kết quả cần thấy |
| --- | --- |
| ORD-00373 · MCH-011 | Phát hiện thu trùng, truy vết giao dịch và đề xuất hoàn 931.000đ cho khách. |
| ORD-00047 · MCH-018 | Nhận diện 418.460đ COD quá hạn sau phí và đề xuất lập hồ sơ tra soát. |
| ORD-02186 · MCH-018 | Hiển thị 120.990đ đang về trong ân hạn và mốc kiểm tra lại. |
| ORD-01646 · MCH-030 | Hiển thị 2.483.020đ COD quá hạn và trạng thái chờ người duyệt thứ hai. |

Dùng đơn hàng, thanh toán và sao kê làm nền đối chiếu. Ưu tiên COD/sàn cho khoản tiền chưa về và QR/cổng web cho luồng thu trùng, hoàn tiền. Trên màn hình MCH-018 và MCH-011, so sánh MerchantQR, SmartPOS/SoftPOS hoặc EcomPay theo nhu cầu, tổng phí và SLA. Giữ COD và sàn theo hợp đồng của từng kênh. [Biểu phí VPBank công bố](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/vpbank-thong-bao-cap-nhat-bieu-phi-dich-vu-chap-nhan-thanh-toan)

Theo đề bài mục 6.4, agent đưa đề xuất kèm bằng chứng để người có tên phê duyệt. Khoản trên 1 triệu đồng hoặc có thay đổi sổ sách cần người duyệt thứ hai. Lưu vết quyết định, che dữ liệu người mua, tách dữ liệu theo merchant và ghi nhận đồng ý theo mục đích. Các mã đơn và số tiền trong bảng lấy từ bộ dữ liệu giả lập và cần được Dev/QA đối chiếu khi chạy demo.

## Đo pilot và xác nhận trước triển khai

- **Đo hiệu quả:** giờ đối soát, cảnh báo đúng/sai, số tiền thu hồi thực tế và thời gian đóng vụ việc. Dùng mức 6 giờ/shop/tuần và tỷ lệ sử dụng 20% / 50% / 80% theo năm 1 / 2 / 3 làm đầu vào minh họa theo Phụ lục B. Kiểm chứng các giả định CASA, tín dụng và chi phí trước khi dùng ROI trên slide.
- **Xác nhận với VPBank:** SLA tiền về, tổng phí theo cơ cấu giao dịch, cấu hình EcomPay và người duyệt thứ hai đối với hộ kinh doanh. Nhúng NEOBiz và gắn tài khoản quyết toán là giả thuyết thương mại hóa.
