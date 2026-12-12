# Nghiên cứu thị trường và khách hàng mục tiêu

Hack4Biz 2026 · Vòng 2 · AI Merchant Revenue Assurance Agent · Bản final cho BRD và slide

**Chọn SME bán lẻ hàng hóa đa kênh làm nhóm thí điểm.** Tập trung vào doanh nghiệp có kênh bán online tự vận hành, có COD hoặc sàn quyết toán theo đợt, và còn phải ghép dữ liệu từ nhiều nguồn để biết tiền đã về đủ và đúng hạn chưa.

## Thị trường

| Bằng chứng | Hàm ý cho sản phẩm |
| --- | --- |
| Theo Bộ Công Thương, quy mô thương mại điện tử Việt Nam năm 2025 khoảng **31 tỷ USD**, tăng **25,5%** so với năm trước và chiếm khoảng **11%** tổng mức bán lẻ hàng hóa và doanh thu dịch vụ tiêu dùng. [Bộ Công Thương](https://moit.gov.vn/tin-tuc/thao-diem-nghen-mo-duong-cho-thuong-mai-dien-tu-ve-co-so.html) | Bán hàng online là bối cảnh phù hợp để tìm merchant có dòng tiền qua nhiều kênh. |
| Năm 2025, giao dịch QR tăng **50,94% về số lượng** và **124,06% về giá trị** so với 2024, theo số liệu NHNN. [Tạp chí Ngân hàng](https://tapchinganhang.gov.vn/bao-ve-du-lieu-ca-nhan-trong-dich-vu-ngan-hang-so-va-thanh-toan-dien-tu-tai-viet-nam-17257.html) | Sao kê và tham chiếu giao dịch QR là nguồn đối chiếu quan trọng khi merchant thu tiền trực tiếp bên cạnh COD hoặc sàn. |

Dùng thống nhất mốc **31 tỷ USD và 11%** theo công bố trực tiếp của Bộ Công Thương. Hai bộ research còn có mốc 32 tỷ USD và 12% từ một báo cáo thị trường nội địa được dẫn lại. Giữ nguyên định nghĩa của từng nguồn khi trích. Các mốc toàn thị trường dùng để mô tả bối cảnh. Quy mô tệp merchant đủ điều kiện pilot, mức thất thoát và mức sẵn sàng chi trả hiện chưa có số đo trực tiếp.

## Nỗi đau và giải pháp hiện có

Kế toán hoặc vận hành phải ghép đơn hàng với giao dịch, bảng kê quyết toán và sao kê. COD và sàn có thể trả gộp nhiều đơn. Phí, hoàn tiền và bù trừ làm số tiền vào tài khoản khác giá trị đơn. Khi thiếu liên kết giữa các nguồn, người xử lý phải dò lại để phân biệt tiền quá hạn, tiền bị trừ sai, tiền còn trong hạn và tiền cần hoàn khách. [Đối soát COD và phí của Sapo](https://help.sapo.vn/huong-dan-xem-doi-soat-cod-va-phi-tren-sapo) · [Đối soát tự động đơn Shopee của Sapo](https://help.sapo.vn/xem-danh-sach-doi-soat-tu-dong-kenh-shopee)

Sapo là ví dụ về giải pháp đã có báo cáo đối soát COD và đối soát thanh toán sàn. Vì vậy, demo cần chứng minh giá trị cụ thể của **một luồng điều tra xuyên nguồn** từ số tiền dự kiến đến tiền thực nhận, nguyên nhân, bằng chứng và đề xuất để người có thẩm quyền duyệt. [Đối soát thanh toán sàn của Sapo](https://help.sapo.vn/doi-soat-thanh-toan-tren-kenh-san-tmdt)

## So sánh phân khúc và quyết định

| Phân khúc | Đánh đổi khi chọn làm pilot | Quyết định |
| --- | --- | --- |
| SME bán lẻ hàng hóa đa kênh | Có tiền thu trực tiếp và tiền quyết toán qua trung gian. Tuyển được theo các tiêu chí kiểm tra được như nguồn dữ liệu, quy trình đối soát và người duyệt. | **Chọn làm pilot.** |
| Hộ kinh doanh đa kênh | Có cùng nỗi đau. Với hộ một chủ, cần giải được bài toán bố trí và cấp quyền cho người duyệt thứ hai. | Mở rộng sau khi xác nhận cơ chế duyệt. Giữ một ca giả lập để kiểm thử. |
| Cửa hàng chủ yếu bán tại quầy | Nhu cầu thường tập trung vào xác nhận QR hoặc thẻ. Ít cơ hội kiểm chứng luồng đối soát COD/sàn trong pilot này. | Ngoài phạm vi tuyển ban đầu. |
| F&B qua app giao đồ ăn | Có phí, khuyến mãi và bù trừ. Cần thêm quy tắc chuyên ngành và dữ liệu từ nền tảng. | Đưa vào lộ trình mở rộng. |

**Điều kiện tuyển.** Có kênh online tự vận hành và ít nhất một luồng COD hoặc sàn trả theo đợt. Đội vận hành còn phải đối soát xuyên nguồn bằng tay, cung cấp được đơn hàng, giao dịch, bảng kê và sao kê, đồng thời có thể bố trí người xử lý và người phê duyệt. Hai bộ research cùng đề xuất SME-first nhưng đưa ra giới hạn quy mô khác nhau. Chốt sàng lọc theo dòng tiền và khả năng vận hành, cho phép cả doanh nghiệp nhỏ và vừa khi đạt tiêu chí. [Phân tích chiến lược của nhóm](04_decision_methodology_and_final_proposal.md)

**Người dùng chính** là kế toán hoặc nhân viên vận hành muốn truy từng khoản về chứng từ gốc và biết việc nào cần xử lý trước. **Người phê duyệt** là chủ doanh nghiệp hoặc quản lý cần thấy số tiền, bằng chứng và hành động đề xuất trước khi quyết định.

## Dùng kết luận trong BRD và slide

- **BRD và demo:** lấy đơn, thanh toán và sao kê làm nền. Ưu tiên hoàn tiền khách bị thu trùng, COD hoặc sàn quá hạn, rồi chênh lệch phí. Khoản còn trong hạn cần hiện lý do chờ và ngày kiểm tra lại.
- **VPBank Alternative:** so sánh MerchantQR, SmartPOS/SoftPOS và EcomPay theo cơ cấu thanh toán, tổng phí và thời gian tiền về. NEOBiz và mô hình gắn tài khoản quyết toán vẫn là giả thuyết triển khai. [Biểu phí VPBank](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/vpbank-thong-bao-cap-nhat-bieu-phi-dich-vu-chap-nhan-thanh-toan)
- **Đo trong pilot:** ghi thời gian đối soát trước và sau, tỷ lệ cảnh báo được xác nhận, thời gian đóng vụ và số tiền thực thu hồi. Các ca và số tiền demo lấy từ dữ liệu giả lập. Ước tính quy mô tệp và lập mô hình ROI cần dữ liệu bổ sung từ merchant và VPBank.
