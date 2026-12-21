# Phương pháp chọn phân khúc thí điểm

Cập nhật 12/12/2026 sau rà soát feedback. Bản này thay các bảng điểm dùng độ khớp demo, quy mô SME toàn ngân hàng hoặc giả định chưa kiểm chứng như bằng chứng quyết định thị trường. Phân khúc ưu tiên là **giả thuyết thí điểm**, cần xác nhận qua tiếp cận khách hàng và pilot.

## 1. Tách bằng chứng, giả định và yêu cầu kiểm thử

| Loại căn cứ | Dùng vào việc gì | Giới hạn |
|---|---|---|
| Thị trường và quy trình thực tế | Xác nhận có dòng tiền trung gian, lịch quyết toán, nhu cầu đối chiếu báo cáo và sao kê | Chưa tự chứng minh mức sẵn sàng dùng, trả phí hoặc lợi ích bình quân |
| Giả định của nhóm | Thu hẹp phạm vi pilot, lập kế hoạch tiếp cận và phân tích ROI | Gắn nhãn, nêu điều kiện thay đổi và đo lại |
| Đề bài và dataset giả lập | Thiết kế kiểm soát, kiểm thử số tiền, ngày và demo bắt buộc | Không dùng tỷ trọng giao dịch, số shop hoặc độ phủ demo để chọn hay loại thị trường |

Bối cảnh và các số thống kê dùng [THI_TRUONG.md §1](../THI_TRUONG.md). Tệp khoảng 200.000 SME VPBank chỉ là nền phân phối tiềm năng, khác số doanh nghiệp dùng NEOBiz. Quy mô sau lọc khoảng 2.500 là suy luận từ tỷ lệ giả định, chưa phải thống kê trực tiếp. Không suy số DNNVV toàn quốc bằng phép nhân hai số khác kỳ.

## 2. Căn cứ thực tế và điều còn thiếu

- **COD:** GHN có các phiên chuyển tiền và thông tin đối soát; trường hợp hãng báo đã chuyển nhưng shop chưa nhận cần kiểm tra thông tin ngân hàng, sao kê và gửi hỗ trợ. Điều này xác nhận nhu cầu nối vận đơn, phiên trả tiền và tài khoản nhận. [Hỏi đáp COD của GHN](https://ghn.vn/blogs/tien-thu-ho-cod) (đọc 12/12/2026).
- **F&B:** ShopeeFood hướng dẫn quán cộng tổng thực thu trên báo cáo rồi đối chiếu với tiền nhận ở ngân hàng. Đây là bằng chứng F&B có nhu cầu đối soát thực tế. [Hướng dẫn đối soát doanh thu ShopeeFood](https://merchant.shopeefood.vn/edu/article/huong-dan-doi-soat-doanh-thu) (đọc 12/12/2026).
- **Bán lẻ online và sàn:** quy mô, độ tập trung và thay đổi phí tạo bối cảnh cho bài toán đối soát. Chỉ dùng đúng phạm vi đo, kỳ và mức xác nhận tại [04_kiem_chung.md](04_kiem_chung.md). Quy mô GMV lớn hơn không đủ để kết luận phân khúc có nhu cầu đối soát mạnh hơn.
- **Khoảng trống cần đo:** số khách thỏa tiêu chí, số giờ đối soát thực tế, tần suất sai lệch, chi phí tích hợp, khả năng bố trí người duyệt, mức sẵn sàng tham gia và trả phí. Chưa có khảo sát so sánh trực tiếp SME bán hàng hóa với F&B hoặc hộ.

## 3. Quyết định thí điểm và điều kiện áp dụng

**Ưu tiên:** SME bán lẻ hàng hóa có ít nhất một kênh online tự vận hành, có COD hoặc sàn trả theo đợt, còn khoảng trống đối soát xuyên nguồn. Tuyển từng doanh nghiệp có dữ liệu, người xử lý và hai người duyệt định danh. Điều kiện online tự vận hành là giả thuyết giới hạn phạm vi, không phải dấu hiệu đã chứng minh nhu cầu cao hơn nhóm chỉ bán sàn.

| Ứng viên | Căn cứ và điều kiện | Quyết định làm việc |
|---|---|---|
| SME bán hàng hóa có online và COD/sàn | Có dòng tiền trung gian và nhiều báo cáo cần nối. Cần xác nhận nhu cầu, dữ liệu và phân vai ở từng doanh nghiệp. | Ưu tiên tuyển pilot theo giả thuyết phạm vi hẹp |
| Hộ kinh doanh có COD/sàn | Có thể có cùng nhu cầu. Không mặc định hộ thiếu người duyệt hoặc SME luôn đủ người duyệt. | Lộ trình mở rộng sau khi xác nhận cách cấp, thu hồi quyền và tuyển được hộ đáp ứng kiểm soát |
| F&B qua app giao đồ ăn | Có bằng chứng thực tế về đối soát. Nhóm cần bổ sung hợp đồng, cấu trúc báo cáo và phỏng vấn chuyên ngành. | Chưa ưu tiên pilot đầu, chưa đủ bằng chứng kết luận nhu cầu thấp hơn bán hàng hóa |
| Chỉ bán tại quầy hoặc chỉ bán trên sàn | Có thể có nhu cầu khác với phạm vi đang chọn. | Chưa ưu tiên, mở lại nếu phỏng vấn cho thấy nhu cầu và khả năng tiếp cận tốt hơn |
| Doanh nghiệp có ERP bao phủ đối soát | Cần kiểm tra phần thiếu và chi phí tích hợp riêng. | Ngoài trọng tâm tuyển ban đầu |

**Lý do giữ hướng SME:** nhóm chọn một phạm vi bán hàng hóa/COD/sàn để kiểm chứng bài toán nối dữ liệu xuyên nguồn với merchant có nhân sự phù hợp. Đây là quyết định triển khai có điều kiện. Chưa có bằng chứng đủ mạnh để tuyên bố SME là thị trường tốt nhất, F&B kém hấp dẫn hoặc pilot chắc chắn sinh lời.

Không dùng bảng điểm của debate làm bằng chứng xếp hạng thị trường. Kiểm soát hai người duyệt xuất phát từ yêu cầu MVP; khả năng đáp ứng cần kiểm tra thực tế, không suy từ loại hình pháp nhân. NEOBiz, định giá và kênh phân phối đều là giả thuyết cần VPBank xác nhận.

## 4. Điều kiện mở lại quyết định

1. VPBank cung cấp tệp khách phù hợp, đầu mối tiếp cận và dữ liệu; cập nhật số sau lọc thay cho giả định.
2. Phỏng vấn cho thấy F&B, hộ hoặc nhóm chỉ bán sàn có nhu cầu cấp thiết hơn và dễ cấp dữ liệu hơn; so lại phạm vi pilot bằng cùng tiêu chí.
3. Xác nhận cơ chế người duyệt thứ hai ở từng merchant. Nếu hộ đáp ứng được thì không loại chỉ vì là hộ.
4. Lập dự toán pilot riêng. Mô hình thương mại trên tệp 2.500 hiện NPV âm, chưa đủ căn cứ phê duyệt mở rộng. [Mô hình ROI](06_mo_hinh_roi.md)

## 5. Kiểm thử tách khỏi quyết định thị trường

Các merchant MCH-018, MCH-011 và ca ORD-01646/MCH-030 chỉ dùng để kiểm yêu cầu đề bài. Mã lỗi, tỷ lệ sai lệch và cơ cấu giao dịch dataset không suy rộng ra thị trường. Danh mục và kết quả mong đợi ở [KHACH_HANG_MUC_TIEU.md §3](../KHACH_HANG_MUC_TIEU.md#3-demo-và-luồng-kiểm-soát). Giữ biểu phí VPBank hiệu lực 01/08/2026 và ca ORD-01646 theo bản chốt nghiệp vụ.
