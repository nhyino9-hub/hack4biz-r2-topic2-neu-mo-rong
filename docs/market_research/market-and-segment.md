# Nghiên cứu thị trường và phân khúc MVP

Đầu vào bàn giao cho BRD, slide và demo Hack4Biz Vòng 2. Phạm vi dưới đây là phương án làm việc để nhóm tiếp tục triển khai và xác nhận tại pilot.

## Phân khúc và vấn đề

- **Pilot:** SME bán lẻ hàng hóa đa kênh, có kênh online tự vận hành và ít nhất một hãng COD hoặc sàn quyết toán theo đợt. Ưu tiên doanh nghiệp còn phải đối soát thủ công xuyên kênh và có thể bố trí hai người duyệt định danh.
- **Người dùng chính:** kế toán hoặc vận hành cần biết đơn nào đã thu đúng, khoản nào quá hạn, khoản nào bị khấu trừ sai và khoản nào còn trong hạn. Chủ hoặc quản lý xem bằng chứng và duyệt hành động.
- **Mở rộng:** hộ kinh doanh sau khi xác nhận được cơ chế người duyệt thứ hai. Giữ một ca hộ kinh doanh trong demo để kiểm tra luồng này. F&B thuộc lộ trình sau pilot.

COD và sàn thường gom nhiều đơn vào một lần quyết toán. Phí, hoàn tiền và bù trừ làm số tiền nhận khác số bán. Vì vậy MVP cần nối từng đơn với thanh toán, bảng kê quyết toán và sao kê. Chưa có phép đo trực tiếp về mức thất thoát hoặc số merchant đủ điều kiện pilot. [Hồ sơ nghiên cứu thị trường](01_raw_market_and_vpbank_research.md) · [Căn cứ chọn SME-first](04_decision_methodology_and_final_proposal.md)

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
