# Thị trường

Ngày 12/12/2026 · Hack4Biz Vòng 2 · AI Merchant Revenue Assurance Agent

Bản chốt về thị trường. Mỗi số liệu có một giá trị duy nhất kèm định nghĩa, lấy từ các nhận định đã xác nhận ở [04_kiem_chung.md](research/04_kiem_chung.md) (#n là dòng trong file đó). Khách hàng mục tiêu: xem [KHACH_HANG_MUC_TIEU.md](KHACH_HANG_MUC_TIEU.md).

## 1. Số liệu và bối cảnh

### 1.1 Số liệu chốt

| Chủ đề | Số dùng | Nguồn | Ghi chú khi trích |
|---|---|---|---|
| Doanh nghiệp | **859.048** DN hoạt động có kết quả SXKD cuối 2025. Khoảng **97%** là DNNVV (siêu nhỏ và nhỏ 93,7%, vừa 3,7%, số cuối 2024) | #2, #3, Cục Thống kê 07/2026 | Hai số khác kỳ, không nhân chéo |
| Hộ kinh doanh | Gần **5,3 triệu** cơ sở SXKD cá thể cuối 2025 (sơ bộ). Ngành thuế quản lý khoảng 3,83 triệu hộ (10/2025). VCCI ước 6,1 triệu | #1, #4, #5 | Ba số, ba phạm vi. Nói rõ phạm vi mỗi lần trích. Không dùng "1,3 triệu hộ trên 1 tỷ" (#7, đã loại) |
| Bán lẻ online | Khoảng **32 tỷ USD**, khoảng **12%** tổng mức bán lẻ năm 2025 (Bộ Công Thương, báo chí dẫn) | #11 | Không đặt cạnh 25 tỷ USD của e-Conomy SEA (#12), khác cách đo |
| Thanh toán QR | 2025 so với 2024: số lượng **+50,94%**, giá trị **+124,06%** | #8, NHNN | Dùng làm bối cảnh |
| Sàn TMĐT | Shopee 56,04%, TikTok Shop 41,31% doanh thu bốn sàn lớn năm 2025 | #13, Metric | Tập trung cao, kéo theo quyết toán theo đợt |
| COD | Vẫn phổ biến, các nguồn vênh từ khoảng 1/3 đến 2/3 tùy cách đo. **Không dùng một tỷ lệ duy nhất** | #15–17 | Tỷ lệ COD của dataset giả ghi riêng là [DỮ LIỆU] |
| Phí VPBank | Biểu phí hiệu lực **01/08/2026**: MerchantQR 0,3% (nội địa) và 0,6% (quốc tế), chưa VAT. Ưu đãi 0% đã hết hạn 26/11/2026 | #31, #32, PDF VPBank | SLA tiền về và MDR từng dịch vụ còn lại: chưa công khai, cần hỏi VPBank |
| Tệp VPBank | Khoảng **200.000** khách SME (cuối 2025); NEOBiz hơn 100.000 DN | #33, #34 | Số VPBank tự công bố trong báo cáo thường niên |
| Pháp lý chính | Bỏ thuế khoán từ 01/01/2026 (#23); tài khoản hộ phải đúng tên hộ từ 01/03/2026 (#26); hộ khai báo tài khoản và ví với cơ quan thuế (#27); sàn khấu trừ thuế thay hộ (#22); tra soát giao dịch tối thiểu 60 ngày (#30) | #22–30 | Hóa đơn điện tử dùng NĐ 254/2026, không dùng NĐ 70/2025. Phạm vi tra soát theo từng loại thanh toán cần kiểm trước khi trích |

### 1.2 Nỗi đau theo dòng tiền

| Nỗi đau | Đối tượng chịu ảnh hưởng | Hệ quả nghiệp vụ | Nhu cầu ưu tiên |
|---|---|---|---|
| Khách trả hai lần hoặc đơn hủy chưa hoàn | Khách mua, merchant, nhân viên thanh toán | Giữ tiền của khách, phát sinh khiếu nại | Tìm giao dịch thu/hoàn theo đơn, ưu tiên đề xuất hoàn và duyệt. |
| COD đã thu nhưng hãng chưa nộp | Chủ shop, kế toán, nhân viên phụ trách vận chuyển | Tiền hàng chưa về, công nợ tồn lâu | Tính tiền sau phí, hạn và ân hạn, truy bằng chứng rồi soạn yêu cầu. |
| Sàn quyết toán sau phí, trợ giá, hoàn và khấu trừ | Chủ shop, kế toán | Khó xác định khoản bị trừ đúng và khoản cần tra soát | Tách dòng quyết toán, áp hợp đồng theo ngày hiệu lực. |
| Tiền đang về bị coi là tiền mất | Kế toán và vận hành | Đòi tiền sớm, tăng công xử lý | Hiển thị “Chờ”, ngày kiểm tra lại và lý do. |
| Một khoản báo có gộp nhiều đơn, tiền phi doanh thu lẫn tiền bán | Kế toán | Khớp nhầm hoặc ghi nhận thiếu | Đối chiếu theo nhiều khóa và truy từ tổng về dòng gốc. |

Tài liệu nỗi đau có bằng chứng thị trường theo kênh. Các mã nguyên nhân và ca demo lấy từ bộ dữ liệu BTC. Mức độ phổ biến và tổn thất bình quân của từng vấn đề cần đo qua phỏng vấn hoặc pilot. [Nghiên cứu nỗi đau](research/02_noi_dau_doi_soat.md) · [Quan sát dataset](research/00_quan_sat_dataset.md)

**Quy trình As-Is tham chiếu** — Xuất đơn hàng và báo cáo từng cổng/sàn/hãng → tải sao kê → ghép trên bảng tính → kiểm phí và ngày tiền về → hỏi bên giữ tiền → đề xuất hoàn/đòi/sửa sổ → cập nhật kết quả. Mốc khoảng 6 giờ/shop/tuần dùng theo Phụ lục B của đề bài. Đây là baseline mô hình, cần đo lại ở từng merchant.

**Quy trình To-Be đề xuất** — Nạp dữ liệu → chuẩn hóa tham chiếu → tính số nhận và ngày dự kiến bằng quy tắc → đối chiếu các nguồn → phân loại và giải thích chênh lệch → đề xuất hành động hoặc chờ → người có tên duyệt → theo dõi và lưu kết quả. AI hỗ trợ diễn giải và soạn hồ sơ. Công thức tiền, SLA và điều kiện duyệt đi theo quy tắc có thể kiểm tra. Đề bài

### 1.3 Đối thủ và khoảng trống

Bảng này tóm tắt phạm vi đã được mô tả trong tài liệu nhà cung cấp ở hồ sơ research. Tính năng và điều kiện cần kiểm tra trực tiếp khi lựa chọn tích hợp.

| Nhóm và ví dụ | Năng lực đã tìm thấy trong hồ sơ | Hàm ý định vị |
|---|---|---|
| Phần mềm bán hàng đa kênh — Sapo, Haravan, Nhanh.vn, MISA eShop | Có công nợ COD, báo cáo hoặc phiếu đối soát sàn tùy sản phẩm. Một số luồng cần nhập file và xử lý tiếp bằng tay. | Nối với dữ liệu các phần mềm hiện có, tập trung giải thích chênh lệch và theo dõi hành động. |
| Quản lý bán hàng/QR — KiotViet | Có QR liên kết đơn và tích hợp thanh toán VPBank trong tài liệu đã đọc. | Tận dụng tham chiếu đơn để tăng chất lượng đối chiếu. |
| Kết nối ngân hàng/QR — Casso, payOS, SePay, Tingee | Webhook, QR động hoặc tài khoản định danh hỗ trợ xác nhận thanh toán theo phạm vi từng bên. | Dùng làm nguồn hoặc đầu nối giao dịch khi có quyền truy cập phù hợp. |
| Ngân hàng — VPBank, Techcombank, MB, ACB và các bên khác | Có QR/POS/SoftPOS, công cụ merchant, báo cáo giao dịch và quản lý thu chi theo sản phẩm. | Giá trị thêm cần thể hiện ở dữ liệu xuyên cổng, sàn, COD và sổ. |
| Ví/cổng — VNPAY, MoMo, ZaloPay | Có dữ liệu thanh toán và quyết toán của chính kênh đó. | Cần hợp nhất thêm sao kê, đơn, hợp đồng và công nợ để điều tra xuyên nguồn. |

**Khoảng trống sản phẩm chọn theo đuổi** — Một luồng theo đơn từ dự kiến → tiền thực nhận → nguyên nhân → bằng chứng → hành động → duyệt → kết quả, có ưu tiên tiền của khách và trạng thái chờ đúng hạn. Đây là định vị đề xuất dựa trên tài liệu đã khảo sát. Năng lực thực tế của đối thủ cần demo sản phẩm để đối chiếu đầy đủ. [Ma trận đối thủ và URL nhà cung cấp](research/03_doi_thu_vpbank.md)

### 1.4 Kết luận thị trường

- Dòng tiền của merchant bán online đi qua nhiều bên giữ tiền (hãng COD, sàn, cổng thanh toán, ngân hàng) và mỗi bên trả theo chu kỳ riêng, trừ phí riêng. Nỗi đau là không biết từng đơn đã về đủ và đúng hạn chưa.
- Giải pháp hiện có (phần mềm bán hàng, kết nối ngân hàng, báo cáo của cổng/sàn) mỗi bên giải một mảng. Chưa thấy luồng điều tra xuyên nguồn từ số dự kiến đến tiền thực nhận, nguyên nhân, bằng chứng, hành động và người duyệt.
- Quy mô nhóm "online tự vận hành + COD/sàn + chưa có ERP" chưa có số đo trực tiếp. [KHACH_HANG_MUC_TIEU.md mục 2.2](KHACH_HANG_MUC_TIEU.md#22-ước-tính-quy-mô-suy-luận--giả-định) ước tính bằng giả định ghi rõ.

## 2. VPBank Alternative cho hai màn hình

VPBank công bố biểu phí cho POS/SoftPOS, MerchantQR và EcomPay, hiệu lực từ 01/08/2026 đến thông báo mới. Các mức dưới đây trước VAT. Ghi riêng “Cần VPBank xác nhận” cho thời gian tiền về, phí ví/QR qua cổng EcomPay, cấu hình cổng và số MID thực tế. [Thông báo VPBank](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/vpbank-thong-bao-cap-nhat-bieu-phi-dich-vu-chap-nhan-thanh-toan) · [Biểu phí VPBank](https://www.vpbank.com.vn/-/media/tin-tuc/2026/BIEU-PHI-CAC-DICH-VU-THANH-TOAN-CHAP-NHAN-THE.pdf) · [Đối chiếu từng mức phí](research/debate/R2_judge.md#2-biểu-phí-vpbank-đã-kiểm-lại-pdf-đọc-12122026-mọi-mức-chưa-vat)

| Merchant và kênh | Nội dung đề xuất hiển thị |
|---|---|
| MCH-018 · Quầy QR | Giữ chuyển khoản/VietQR hiện tại nếu ưu tiên phí theo hợp đồng giả lập 0%. MerchantQR VietQR Pay **0,3%** đáng xem xét khi QR động theo đơn giảm công dò sao kê, hoặc khi thay QR qua cổng có phí **0,88%** theo hợp đồng giả lập. |
| MCH-018 · Quầy thẻ | So sánh với SmartPOS **200.000đ/tháng**, miễn từ **60 triệu đồng/tháng** giao dịch qua máy, hoặc SoftPOS thông thường **50.000đ/tháng**, miễn từ **100 triệu đồng/tháng**. Phí thẻ ghi nợ nội địa **0,7%**. Với sản lượng thẻ thấp trong demo, giữ phương án hiện tại cho tới khi lợi ích chấp nhận thẻ bù khoản phí thuê. |
| MCH-018 và MCH-011 · Web | Giữ cổng hiện tại trong demo, đưa EcomPay vào so sánh. Thẻ ghi nợ nội địa **0,7%**, cộng **1.500đ/giao dịch** khi dùng cổng nội địa. Với cổng quốc tế thông thường, tính cả phí xử lý **2.500đ hoặc 3.000đ/giao dịch**, **700.000đ/MID/tháng** và phí tokenization nếu dùng. Tách phí thẻ quốc tế phát hành trong nước **1,4–2,2%** và ở nước ngoài **3,5–3,8%**. Đổi khi tổng chi phí theo cơ cấu giao dịch và SLA xác nhận tốt hơn. |
| Hai merchant · COD và sàn của MCH-011 | Giữ kênh bán/COD. Sao kê tài khoản VPBank có thể hỗ trợ đối chiếu bằng chứng, hãng và sàn tiếp tục chịu trách nhiệm quyết toán theo hợp đồng. |

## 3. Số liệu tài chính chuyển sang slide

**Mô hình minh họa, chưa phải dự báo kinh doanh hoặc ngân sách pilot được duyệt.** Dùng cùng phạm vi với [khách hàng mục tiêu §2.2](KHACH_HANG_MUC_TIEU.md#22-ước-tính-quy-mô-suy-luận--giả-định): tệp làm việc cố định **2.500 SME**, làm tròn từ 2.535 theo bốn tỷ lệ lọc giả định. Không coi toàn bộ 200.000 khách SME của VPBank là tệp phù hợp. Chưa lượng hóa khả năng cấp dữ liệu, bố trí người duyệt và đồng ý tham gia.

**Tách ba trục:** quy mô tệp giữ ở 2.500; adoption **năm 3** là **20% / 50% / 80%** theo ba kịch bản; tiến độ năm 1/2/3 đạt **40% / 75% / 100%** số hoạt động năm 3. Mọi tỷ lệ là giả định làm việc. Hồ sơ nội bộ đang diễn giải khác nhau về 20%/50%/80%; **chưa có đề bài gốc trong repository để xác nhận cách dùng Phụ lục B**. Cần đối chiếu trước khi khóa bài. Không gán ba mức adoption này lần lượt cho ba năm.

Giữ dự toán thương mại từ bản nháp: **CapEx năm 0 7,5 tỷ**, **OpEx cố định 3 tỷ/năm**, biến đổi **200.000đ/merchant hoạt động/năm**. Giữ cùng mức lợi ích mỗi merchant để tách ảnh hưởng adoption: **CASA 35 triệu**, spread **3,5%**; chuyển đổi tín dụng **12%**, dư nợ tăng thêm bình quân **300 triệu**, biên sau rủi ro **3,5%**; tiết kiệm Ops **3 giờ × 100.000đ/năm**. Tổng lợi ích **2,785 triệu đồng/merchant hoạt động/năm**. Đây đều là giả định, chưa được VPBank xác nhận. Dùng chiết khấu **12%**, baseline **6 giờ/shop/tuần**, **52 tuần/năm**, **1.760 giờ/FTE-năm** và giả định giảm **50%** giờ merchant; các tham số trích từ hồ sơ đề bài cũng cần đối chiếu bản gốc.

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

Số merchant từng năm làm tròn half-up trước khi tính tiền (cơ sở năm 2: 937,5 thành 938). Lợi ích VPBank/năm = số hoạt động × 2,785 triệu. OpEx/năm = 3 tỷ + số hoạt động × 200.000đ. ROI = (tổng lợi ích − tổng chi phí gồm CapEx) / tổng chi phí. NPV = −7,5 tỷ + tổng (lợi ích − OpEx) từng năm / (1 + 12%)^năm. [Mô hình chi tiết và dòng tiền](research/06_mo_hinh_roi.md) · [Mã tính lại](research/roi_model.py) · [Kết quả máy đọc](research/roi_results.json)

**Hàm ý:** NPV âm ở cả ba mức adoption với dự toán hiện tại. Chưa đủ căn cứ phê duyệt triển khai thương mại trên tệp cơ sở. Cần dự toán riêng pilot giới hạn, đo giờ tiết kiệm, CASA tăng thêm thực, chuyển đổi tín dụng có đồng ý, chi phí tích hợp và tỷ lệ duy trì. Không giảm chi phí hoặc nâng lợi ích chỉ để làm ROI dương. Tiết kiệm giờ merchant trình bày riêng, không cộng vào dòng tiền VPBank. Tiền thu hồi và phí dịch vụ tăng thêm giữ bằng 0 vì chưa đủ dữ liệu.

**Mở rộng 10.000 merchant:** chỉ giữ trong phân tích có điều kiện tại mô hình chi tiết, tách khỏi bảng chính. Quy mô này vượt mức cao 9.600 của phép lọc hiện tại và cần VPBank xác nhận tệp bổ sung cùng chi phí. Không tự cộng hộ kinh doanh hoặc toàn bộ SME để bù quy mô.
