# Mô hình tài chính v2.2 — tham số và quyết định chốt (leader, 19/12/2026)

Kết quả số lấy từ `v22_final.txt` (chạy `mo_hinh_tai_chinh_v2_2.py`). Mọi số không có nguồn là giả định, mã GA.

## 1. Tệp mục tiêu và lộ trình
- Lộ trình theo Phụ lục B: năm 1 = 20%, năm 2 = 50%, năm 3 = 80% của tệp N. Kịch bản Thấp/Cơ sở/Cao thay đổi giá trị mỗi cửa hàng và chi phí, không đổi lộ trình.
- Định nghĩa tệp N (quan sát được): khách SME và hộ kinh doanh của VPBank bán hàng hóa đa kênh (sàn, COD, ví; ≥ 2 kênh), dòng tiền bán hàng ≥ 100 triệu đồng/tháng. Sàn doanh thu giữ hồ sơ kinh tế đồng nhất. Tệp hẹp, đủ điều kiện làm cho mức 80% năm 3 hợp lý.
- Dòng chính: N = 10.000 (giả định GA-01 sửa đổi) = SME theo phễu GA-01 ≈ 2.500 (nền 200.000 SME, BCTN 2025, S-22) + hộ kinh doanh đạt sàn doanh thu ≈ 7.500 (khoảng 2,5% của gần 300.000 khách Shop Thịnh Vượng, VnExpress 03/07/2026; tỷ lệ 2,5% là giả định). Cần xác nhận: VPBank đếm tệp thật trước khi chi CapEx (cổng 0).
- Độ nhạy: N = 2.500 (chỉ SME).
- Năm 1 (2.000 cửa hàng hoạt động) là đợt thí điểm. Số cửa hàng là bình quân năm.

## 2. Lợi ích ngân hàng (chỉ phần tăng thêm ròng, cùng cách tính với chi phí tăng thêm)
| Tham số | Thấp | Cơ sở | Cao | Cơ chế / căn cứ |
|---|---:|---:|---:|---|
| Tỷ lệ cửa hàng chuyển dòng tiền sàn/COD về tài khoản VPBank | 20% | 50% | 65% | Đối soát tự động chạy trên sao kê VPBank; ngân hàng khác phải tải sao kê thủ công. Đo so với nhóm đối chứng |
| Số dư tăng thêm/cửa hàng chuyển (triệu đồng) | 15 | 35 | 50 | = dòng tiền chuyển từ ngân hàng khác/tháng × số ngày giữ ÷ 30; cơ sở 150 triệu × 7 ngày |
| Spread CASA ròng | 3,0% | 3,5% | 3,5% | Giả định, cần Ban ALCO/FTP xác nhận; không dùng COF 6,31% |
| Tỷ lệ dùng VietQR động/tài khoản ảo theo đơn cho phần bán ngoài sàn | 10% | 20% | 30% | Doanh thu sàn và COD không đi qua acquiring; v2.1 dùng 40% |
| Doanh số ngoài sàn qua VPBank/tháng (triệu đồng) | 20 | 30 | 40 | Giả định |
| Biên ròng acquiring | 0,08% | 0,10% | 0,12% | Sau phí chuyển mạch, thiết bị, ưu đãi; biểu phí gộp 0,3–0,7% (S-20) |
| Lợi ích ngân hàng/cửa hàng hoạt động/năm (đồng) | 109.200 | 684.500 | 1.310.300 | |
- Tiết kiệm vận hành VPBank (3 giờ × 100.000đ) và tín dụng (12% × 300 triệu × 3,5%) không vào bảng NPV: tiết kiệm vận hành chỉ đo ở thí điểm (KPI-18); tín dụng là lộ trình, cần trừ tổn thất dự kiến và vốn.

## 3. Giả thuyết phí theo lượng dùng (góp ý mentor 17/12/2026) — dòng giả thuyết, không phải dòng chính
- Miễn phí đến 300 đơn đối soát/tháng; vượt mức 200 đồng/đơn (gồm AI). Miễn toàn bộ phí cho cửa hàng đã chuyển dòng tiền về VPBank ("trả bằng CASA hoặc trả phí").
- Tỷ lệ cửa hàng chưa chuyển CASA có đơn vượt mức: 60%/80%/90%; số đơn tính phí bình quân: 100/200/400 đơn/tháng. Phí bình quân/cửa hàng hoạt động/năm: 115.200/192.000/302.400 đồng.
- Phí làm giảm 10% số cửa hàng hoạt động. Mức sẵn lòng trả là KPI thí điểm. So sánh: phần mềm bán hàng đa kênh 170–750 nghìn đồng/tháng.

## 4. Chi phí (từ dưới lên, đủ vai trò, co giãn theo quy mô)
| Hạng mục | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| CapEx thí điểm, t = 0 (tỷ) | 3,0 | 2,5 | 2,0 |
| CapEx mở rộng, quyết định ở cổng, chi t = 1 (tỷ) | 1,0 | 0,8 | 0,6 |
| OpEx cố định = phần nền (tỷ/năm) + phần theo cửa hàng hoạt động (đồng) | 1,0 + 180.000 | 0,8 + 150.000 | 0,7 + 120.000 |
| Biến phí/cửa hàng hoạt động/năm (đồng) | 350.000 | 300.000 | 250.000 |
- Biến phí cơ sở: LLM 80.000 (bảng giá Gemini API đọc 18/12/2026: Flash-Lite 0,25–0,30 USD/1 triệu token vào; Flash 0,75 USD đến 31/12/2026, tăng 1,50 USD từ 01/01/2027) + đám mây 60.000 + hỗ trợ 160.000.
- Bóc tách CapEx thí điểm 2,5 tỷ: lõi đối soát + AI + giao diện 18 MM × 65 triệu = 1,17 tỷ (trưởng nhóm/AI 4, BE 5, FE 4, BA 2, QA 3); tích hợp SSO/RBAC, API sao kê, bộ nạp dữ liệu 9 MM ≈ 0,6 tỷ; an toàn thông tin cấp độ 3 (TT 50/2024/TT-NHNN), pentest, DPIA, Luật AI, UAT 0,4 tỷ; hạ tầng khởi tạo 0,15 tỷ; triển khai, đào tạo 0,15 tỷ.
- CapEx mở rộng 0,8 tỷ: kết nối 6 nguồn (Shopee, TikTok Shop, GHTK, GHN/VNPAY, Sapo, KiotViet) 0,6 tỷ + nâng tải 0,2 tỷ.
- Vì sao 7 tỷ: cùng khối lượng 27 MM theo đơn giá thuê ngoài 115–170 triệu/MM, cộng hạ tầng và bảo mật riêng 1,0–1,5 tỷ, kiểm thử, pháp lý 0,4–0,6 tỷ, kết nối 0,4–0,8 tỷ, triển khai 0,15–0,3 tỷ → 5,1–7,8 tỷ. Con số 7,5 tỷ của BRD v1.1 nằm trong khoảng của phương án độc lập, thuê ngoài. Phương án chọn: nhúng vào kênh số VPBank, nhân sự nội bộ: 3,3 tỷ (2,5 + 0,8). Điều kiện: VPBank cho dùng chung hạ tầng (GA-08); nếu không, dự toán quay về phương án độc lập.
- Đơn giá MM: nội bộ 60–80 triệu (ITviec 2025–2026: Tech Lead trung vị 51,8 triệu gộp, hệ số chi phí 1,35–1,55 là ước tính); thuê ngoài 4.500–6.500 USD/MM (Second Talent, Incorp).

## 5. Kết quả (tỷ đồng, chiết khấu 12%, 3 năm sau go-live)
Dòng chính, N = 10.000, không phí:
| Chỉ tiêu | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Tổng lợi ích ngân hàng 3 năm | 1,64 | 10,27 | 19,65 |
| Tổng chi phí 3 năm (gồm CapEx) | 14,95 | 12,45 | 10,25 |
| ROI 3 năm (chưa chiết khấu) | −89,0% | −17,5% | +91,8% |
| NPV | −11,12 | −2,45 | +6,56 |
| NPV nếu dừng ở cổng cuối năm 1 | −4,64 | −2,80 | — |
| Dòng tiền năm 0/1/2/3 | −3,00/−2,84/−3,10/−4,37 | −2,50/−1,13/+0,37/+1,08 | −2,00/+0,58/+4,00/+6,82 |
- Hòa vốn (Cơ sở): lợi ích ngân hàng ≥ 897.914 đồng/cửa hàng/năm, hoặc tệp ≥ 19.101.
- Cổng cuối năm 1 (nhìn về phía trước, chi phí thí điểm coi là đã chi): giá trị ngân hàng tăng thêm đo được ≥ 648.494 đồng/cửa hàng hoạt động/năm (biên đóng góp ≥ 348.494). Cơ sở (684.500) qua cổng; NPV toàn dự án vẫn −2,45 vì chi phí thí điểm đã chi.
- Lỗ tối đa có cổng chặn: −4,64 tỷ (Thấp + dừng). Kịch bản Thấp có biên đóng góp âm (−240.800 đồng/cửa hàng): càng mở rộng càng lỗ, nên bắt buộc dừng.
Giả thuyết phí có điều kiện, N = 10.000: Thấp −9,45; Cơ sở −0,73 (ROI +0,5%); Cao +8,61; tệp hòa vốn Cơ sở 11.669.
Độ nhạy N = 2.500, không phí: Thấp −7,50; Cơ sở −4,46; Cao −1,52.
Độ nhạy Cơ sở N = 10.000, không phí: spread 2,5% → −4,45; tỷ lệ chuyển CASA 40% → −3,85; số dư 25 triệu → −4,45; CapEx thí điểm 3,2 tỷ → −3,15; biến phí 200.000 → −1,30.

## 6. Cổng kiểm soát
| Cổng | Thời điểm | Điều kiện GO | Nếu không đạt |
|---|---|---|---|
| Cổng 0 | Trước CapEx thí điểm | VPBank đếm được tệp đủ điều kiện ≥ 10.000 theo định nghĩa mục 1; VPBank đồng ý dùng chung hạ tầng (GA-08) | Thu nhỏ thí điểm theo tệp thật hoặc không làm |
| Cổng 1 | Tháng 9 năm 1, trên 6 tháng dữ liệu; nhóm đối chứng ngẫu nhiên từ ngày đầu | (i) giá trị ngân hàng tăng thêm ≥ 648.494 đồng/cửa hàng/năm so với nhóm đối chứng (tính lại theo số hoạt động thật); (ii) 0 sai lệch số tiền vượt hậu kiểm, 0 rò rỉ dữ liệu, đồng ý fail-closed; (iii) giữ chân 90 ngày ≥ 60% | Không chi CapEx mở rộng; dừng |
- Nhóm đối chứng: khách Shop Thịnh Vượng Pro/NEOBiz không dùng DOSANA.

## 7. Lợi ích cửa hàng (báo riêng, không cộng vào NPV ngân hàng)
- Giờ đối soát tiết kiệm: 6 giờ/tuần (Phụ lục B) × giảm 50% (giả định) = 156 giờ/cửa hàng/năm; N = 10.000: 15.000 lượt cửa hàng-năm → 2.340.000 giờ ≈ 1.330 FTE-năm (÷ 1.760).
- Tiền thu hồi: chỉ khoản mất đã xác nhận (phí sai, COD quá hạn đã xác nhận, hoàn thiếu), không gồm tiền đang về trong hạn. Giả định 0,05%/0,1%/0,2% doanh thu tháng 150 triệu → Cơ sở 1,8 triệu/cửa hàng/năm; 27 tỷ đồng cho 15.000 lượt cửa hàng-năm. Đo ở thí điểm bằng KPI-14.

## 8. Định vị so với Shop Thịnh Vượng Pro
DOSANA là bộ xử lý ngoại lệ và khiếu nại bên trong Shop Thịnh Vượng Pro/NEOBiz, không phải sản phẩm cạnh tranh: sản phẩm sẵn có khớp tiền vào tài khoản VPBank; DOSANA bổ sung số tiền ròng và ngày tiền về theo hợp đồng (Phụ lục A), tách khoản chi trả gộp của sàn, COD, ví theo đơn, nguyên nhân gốc, bằng chứng khiếu nại và phê duyệt. Định vị này cũng là căn cứ dùng chung hạ tầng (CapEx thấp) và tiếp cận khách qua kênh sẵn có.
