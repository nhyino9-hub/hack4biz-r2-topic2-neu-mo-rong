# Mô hình ROI 3 năm

Cập nhật 12/12/2026 sau rà soát feedback. Bản này thay mô hình nháp dùng tệp 10.000 merchant làm nền chính. [Thị trường §3](../THI_TRUONG.md#3-số-liệu-tài-chính-chuyển-sang-slide) và slide phải lấy cùng bộ kết quả tại đây.

## 1. Phạm vi và nguồn đầu vào

- **Bằng chứng thị trường:** tệp khoảng 200.000 khách SME VPBank là nền thống kê, khác với số doanh nghiệp dùng NEOBiz. Nguồn và kỳ thống kê tại [THI_TRUONG.md §1.1](../THI_TRUONG.md).
- **Suy luận từ giả định:** bốn tỷ lệ lọc tại [KHACH_HANG_MUC_TIEU.md §2.2](../KHACH_HANG_MUC_TIEU.md#22-ước-tính-quy-mô-suy-luận--giả-định) cho 2.535 SME ở kịch bản quy mô cơ sở, làm tròn 2.500 làm tệp làm việc. Chưa trừ tỷ lệ thiếu dữ liệu, người duyệt hoặc không đồng ý tham gia.
- **Giả định triển khai:** adoption năm 3 20%/50%/80%; tiến độ năm 1/2/3 bằng 40%/75%/100% quy mô hoạt động năm 3. Ba kịch bản thay đổi adoption, giữ cùng tệp và lợi ích mỗi merchant.
- **Đầu vào cần đối chiếu đề bài gốc:** 3 năm, 12% chiết khấu, 6 giờ/shop/tuần, 1.760 giờ/FTE-năm đang dẫn từ hồ sơ nội bộ. Các bản nội bộ diễn giải 20%/50%/80% khác nhau. Repository chưa có bản gốc Phụ lục B, nên chưa xác nhận cách chia kịch bản này đáp ứng Phụ lục B. Cần đối chiếu trước khi khóa bài.
- **Dữ liệu giả lập BTC:** không dùng để suy ra quy mô thị trường, adoption, mức thất thoát, lợi ích hoặc chi phí.

## 2. Giả định giữ cố định

| Đầu vào | Giá trị | Trạng thái |
|---|---:|---|
| Tệp làm việc mô hình chính | 2.500 SME | Làm tròn từ 2.535, các tỷ lệ lọc chưa kiểm chứng |
| CapEx năm 0 | 7,5 tỷ đồng | Giữ dự toán thương mại bản nháp, chưa phải ngân sách pilot |
| OpEx cố định | 3 tỷ đồng/năm | Giả định bản nháp: hạ tầng 1,2 tỷ và vận hành/tích hợp 1,8 tỷ, cần dự toán lại |
| OpEx biến đổi | 200.000đ/merchant hoạt động/năm | Giả định ngân sách, chưa phải báo giá API hoặc đơn giá đã xác nhận |
| CASA tăng thêm bình quân | 35 triệu đồng/merchant hoạt động | Cần đo phần tăng thêm do giải pháp, tránh tính số dư sẵn có |
| Spread CASA | 3,5%/năm | Giả định VPBank cần xác nhận |
| Chuyển đổi tín dụng có đồng ý | 12% | Giả định chuyển đổi sang dư nợ tăng thêm bình quân trong năm |
| Dư nợ tăng thêm bình quân | 300 triệu đồng/khách chuyển đổi | Cần đo phần tăng thêm sau thẩm định |
| Biên tín dụng sau rủi ro | 3,5%/năm | Giả định, chưa phải cam kết lợi nhuận |
| Giờ Ops VPBank tiết kiệm | 3 giờ/merchant hoạt động/năm | Chỉ thành tiết kiệm tiền khi giảm được chi phí thực |
| Đơn giá Ops VPBank | 100.000đ/giờ | Giả định chi phí quy đổi |
| Giờ merchant tiết kiệm | 6 × 52 × 50% = 156 giờ/năm | Giả định tác động merchant, báo riêng khỏi P&L ngân hàng |

Lợi ích VPBank/merchant/năm = 35 triệu × 3,5% + 12% × 300 triệu × 3,5% + 3 × 100.000đ = **2,785 triệu đồng**. Phí dịch vụ tăng thêm và tiền thu hồi đặt 0 vì chưa đủ dữ liệu. Không cộng tiết kiệm giờ merchant vào NPV VPBank. CASA năm 3 là số dư, không phải doanh thu.

## 3. Kết quả mô hình chính: tệp 2.500 SME

| Giả định và kết quả | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Adoption năm 3 [GIẢ ĐỊNH] | 20,0% | 50,0% | 80,0% |
| Merchant hoạt động năm 1 / 2 / 3 | 200 / 375 / 500 | 500 / 938 / 1.250 | 800 / 1.500 / 2.000 |
| Giờ merchant tiết kiệm 3 năm (giảm 50%) | 167.700 | 419.328 | 670.800 |
| CASA tăng thêm năm 3 | 17,50 tỷ | 43,75 tỷ | 70,00 tỷ |
| Lợi ích trực tiếp VPBank 3 năm | 2,99 tỷ | 7,49 tỷ | 11,98 tỷ |
| Tổng chi phí danh nghĩa 3 năm (gồm CapEx) | 16,72 tỷ | 17,04 tỷ | 17,36 tỷ |
| ROI danh nghĩa 3 năm | -82,1% | -56,1% | -31,0% |
| NPV 3 năm, chiết khấu 12% | -12,55 tỷ | -9,32 tỷ | -6,09 tỷ |

Số hoạt động = làm tròn half-up (tệp × adoption năm 3 × tiến độ năm). Làm tròn số merchant trước khi tính lợi ích và chi phí. Cơ sở năm 2 là 938 merchant. Tiền trong bảng làm tròn đến 0,01 tỷ; ROI đến 0,1 điểm phần trăm.

### Dòng tiền theo năm

CapEx năm 0: **−7,50 tỷ** cho mỗi kịch bản.

| Kịch bản | Năm | Merchant hoạt động | Lợi ích (tỷ) | OpEx (tỷ) | Dòng tiền ròng (tỷ) | Giá trị chiết khấu (tỷ) |
|---|---:|---:|---:|---:|---:|---:|
| Thấp | 1 | 200 | 0,56 | 3,04 | -2,48 | -2,22 |
| Thấp | 2 | 375 | 1,04 | 3,08 | -2,03 | -1,62 |
| Thấp | 3 | 500 | 1,39 | 3,10 | -1,71 | -1,22 |
| Cơ sở | 1 | 500 | 1,39 | 3,10 | -1,71 | -1,52 |
| Cơ sở | 2 | 938 | 2,61 | 3,19 | -0,58 | -0,46 |
| Cơ sở | 3 | 1.250 | 3,48 | 3,25 | 0,23 | 0,16 |
| Cao | 1 | 800 | 2,23 | 3,16 | -0,93 | -0,83 |
| Cao | 2 | 1.500 | 4,18 | 3,30 | 0,88 | 0,70 |
| Cao | 3 | 2.000 | 5,57 | 3,40 | 2,17 | 1,54 |

ROI danh nghĩa = (tổng lợi ích 3 năm − CapEx − tổng OpEx 3 năm) / (CapEx + tổng OpEx 3 năm).

NPV = −CapEx + Σ [(lợi ích năm t − OpEx năm t) / 1,12^t], với t = 1, 2, 3.

**Kết luận:** cả ba mức adoption đều chưa hoàn vốn theo dự toán thương mại hiện có. Đây là phân tích độ nhạy bằng giả định. Chưa có đủ dữ liệu để kết luận hiệu quả thực tế của một pilot, vì pilot cần dự toán riêng theo phạm vi tích hợp và số merchant tuyển được.

## 4. Kịch bản mở rộng có điều kiện: tệp 10.000 merchant

Bảng này giữ cùng lợi ích/merchant, chi phí và tiến độ để so ảnh hưởng quy mô. **Không dùng làm mô hình chính, số thị trường đã xác nhận hoặc mục tiêu pilot.** Tệp 10.000 vượt cả mức cao 9.600 của phép lọc hiện tại. Phải có dữ liệu VPBank xác nhận tệp bổ sung, năng lực tiếp cận và chi phí tích hợp trước khi sử dụng. Hộ kinh doanh chưa tự động nhập vào tệp này.

| Kịch bản mở rộng [GIẢ ĐỊNH] | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Merchant năm 1 / 2 / 3 | 800 / 1.500 / 2.000 | 2.000 / 3.750 / 5.000 | 3.200 / 6.000 / 8.000 |
| ROI danh nghĩa | -31,0% | 60,5% | 140,2% |
| NPV 3 năm | -6,09 tỷ | 6,84 tỷ | 19,76 tỷ |

Các NPV dương ở quy mô mở rộng chỉ cho biết mô hình có thể hoàn vốn nếu các giả định đồng thời đúng. Không dùng tỷ lệ trên toàn bộ 200.000 SME để chứng minh khả năng tiếp cận phân khúc hẹp.

## 5. Điều kiện cập nhật và cách chạy lại

1. Đối chiếu Phụ lục B gốc để khóa ý nghĩa 20%/50%/80%, kỳ phân tích và baseline. Nếu khác mô hình làm việc, sửa công thức rồi đồng bộ tài liệu và slide.
2. VPBank xác nhận số SME thỏa từng tiêu chí, đủ dữ liệu, đủ người duyệt và đồng ý tham gia. Phỏng vấn để so sánh nhu cầu SME bán hàng hóa, F&B và hộ.
3. Dự toán pilot riêng, đo giờ đối soát, cảnh báo đúng/sai, chi phí xử lý một merchant và chi phí tích hợp. Không giảm CapEx/OpEx chỉ để tạo ROI dương.
4. Đo CASA tăng thêm thực, dư nợ tăng thêm bình quân sau thẩm định và biên sau rủi ro. Khi chưa có đồng ý hoặc chuyển đổi, lợi ích tín dụng tương ứng bằng 0.
5. Chạy lệnh **python docs/research/roi_model.py** theo môi trường của nhóm. Mã chỉ dùng thư viện chuẩn, xuất JSON ra stdout. [Kết quả lưu cùng bản tài liệu](roi_results.json) phải trùng với lần chạy lại.
