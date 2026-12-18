# BRD – DOSANA: AI Merchant Revenue Assurance Agent

*Hack4Biz 2026 · Vòng 2 · Chủ đề 2 (VPBank x BUV) · Tài liệu yêu cầu nghiệp vụ (BRD) · Phiên bản 1.0*

## Mục lục

- **0. Thông tin tài liệu**
- **1. Tóm tắt điều hành**
- **2. Bối cảnh thị trường và phát biểu vấn đề**
  - 2.1 Bối cảnh
  - 2.2 Quy mô tệp và giới hạn ước tính
  - 2.3 Phát biểu vấn đề
  - 2.4 Nỗi đau theo dòng tiền
- **3. Khách hàng và kênh trọng tâm**
  - 3.1 Định nghĩa phân khúc
  - 3.2 Các nhóm ngoài thí điểm đầu
  - 3.3 Trọng tâm theo loại chênh lệch
  - 3.4 Lý do chọn và giới hạn bằng chứng
  - 3.5 Persona (nhân vật giả định)
- **4. Các bên liên quan và nhu cầu**
- **5. Quy trình As-Is và To-Be**
  - 5.1 As-Is: 8 giai đoạn hiện tại
  - 5.2 To-Be: luật, AI và người duyệt
  - 5.3 So sánh As-Is và To-Be
- **6. Phạm vi MVP và phần loại trừ**
- **7. Yêu cầu nghiệp vụ và độ ưu tiên**
- **8. Use case và User story**
  - 8.1 Actor và sơ đồ use case
  - 8.2 Danh sách use case
  - 8.3 User story và tiêu chí nghiệm thu
  - 8.4 Gắn 4 tình huống demo
- **9. Phương pháp đối soát và vai trò của AI**
  - 9.1 Thứ tự đối chiếu
  - 9.2 Nối khóa
  - 9.3 Phân loại
  - 9.4 Gán nguyên nhân chỉ bằng bằng chứng đối soát
  - 9.5 Phân vai luật và AI
  - 9.6 Khi AI sai hoặc có hại
  - 9.7 Tiền không phải doanh thu
- **10. Quy tắc nghiệp vụ và tham số**
  - 10.1 Công thức (theo Phụ lục A của đề bài, viết lại dễ hiểu)
  - 10.2 Bảng tham số
  - 10.3 Quy tắc ưu tiên (QT)
  - 10.4 Bảng quyết định theo 22 mã nguyên nhân
  - 10.5 Ma trận phê duyệt (maker-checker)
  - 10.6 Lưu vết
  - 10.7 Bảo vệ dữ liệu
- **11. Đề xuất kênh thu tiền và phương án VPBank**
  - 11.1 Phương pháp chấm kênh
  - 11.2 Giá trị VPBank theo 6 dòng tiền
  - 11.3 Điều kiện hiển thị và quy tắc về phí
  - 11.4 Khung màn hình cho 2 cửa hàng demo
  - 11.5 CASA theo loại hình
- **12. Giả định, ràng buộc và rủi ro**
  - 12.1 Giả định (GA)
  - 12.2 Ràng buộc
  - 12.3 Rủi ro (RR)
- **13. Chỉ số thành công và lợi ích kỳ vọng**
- **14. Ma trận truy vết**
- **Phụ lục**
  - Phụ lục A. Căn cứ chọn phân khúc
  - Phụ lục B. Kiểm thử demo và tham số tài chính
  - Phụ lục C. Danh mục nguồn
  - Phụ lục D. Thuật ngữ Việt – Anh

## 0. Thông tin tài liệu

| Mục | Nội dung |
|---|---|
| Tên tài liệu | Business Requirements Document: DOSANA, AI Merchant Revenue Assurance Agent |
| Phiên bản | 1.0 (bản nộp) |
| Ngày | 15/12/2026 |
| Người viết | Nhóm DOSANA |
| Người duyệt | Đại diện nhóm DOSANA |
| Đối tượng đọc | Ban tổ chức, VPBank |
| Hạn nộp | 23:59, 23/12/2026 |

| Phiên bản | Ngày | Thay đổi |
|---|---|---|
| 1.0 | 15/12/2026 | Bản nộp đầy đủ |

**Quy ước mã:** ND nỗi đau · F tính năng · BR yêu cầu nghiệp vụ · UC use case · US user story · P tham số · QT quy tắc · GA giả định · RR rủi ro · KPI chỉ số · SC màn hình · S nguồn. Tầng phạm vi: P0 bắt buộc, P1 bản MVP bổ sung, P2 tầm nhìn, Future là lộ trình dài hạn.

**Quy ước trình bày:** số liệu thị trường ghi dạng (Nguồn: tên, ngày) kèm mã S-xx tra ở Phụ lục C. Điều chưa xác nhận được nói rõ trong câu ("giả định", "ước tính") và liệt kê ở mục 12 (GA-xx). Phụ lục của tài liệu này viết tắt PL-A đến PL-D; phụ lục của đề bài luôn ghi "của đề bài".

**Tài liệu đi kèm:** slide Project Overview; sơ đồ quy trình As-Is và To-Be (mục 5); wireframe (mục 14, SC-1 đến SC-7); đặc tả API; tài liệu Prompt Engineering; mã nguồn và README.

## 1. Tóm tắt điều hành

- **Vấn đề.** Người bán nhận tiền qua nhiều bên giữ tiền (hãng vận chuyển thu hộ COD, sàn, cổng thanh toán, ngân hàng), mỗi bên trả theo chu kỳ, phí và mã riêng. Chủ shop và kế toán khó biết từng đơn đã về đủ và đúng hạn chưa: khách chờ hoàn tiền, khoản quá hạn bị bỏ sót, khoản đang về bị đòi nhầm.
- **Phân khúc.** SME bán lẻ hàng hóa có kênh online tự vận hành và có hãng COD hoặc sàn trả theo đợt, chưa có ERP đối soát xuyên kênh; ước tính khoảng 2.500 trong 200.000 SME của VPBank (giả định, GA-01). Chênh lệch trọng tâm: tiền của khách (thu hai lần, hủy chưa hoàn) và tiền ở bên thứ ba quá hạn (COD chưa nộp, quyết toán trễ, bị giữ, bù trừ).
- **Giải pháp.** Bốn chức năng: Phân tích (chỉ số theo cửa hàng và kênh, bản đồ tiền), Dự báo (số thực nhận và ngày tiền về từng đơn), Đánh giá (ngoại lệ, nguyên nhân, tiền đang rủi ro), Đề xuất (hành động, khuyến nghị kênh, phương án VPBank). Bảo vệ người dùng: luật tính, AI giải thích, người duyệt quyết định; AI không tự hoàn tiền, sửa sổ hay gửi khiếu nại; trên 1.000.000đ hoặc có sửa sổ cần hai người duyệt khác tên; dữ liệu người mua được che.
- **Giá trị.** Người bán: tiết kiệm khoảng 156 giờ đối soát mỗi năm nếu giảm 50% (giả định, trên mặc định 6 giờ/tuần của đề). VPBank: giả thuyết CASA tăng thêm 35 triệu đồng mỗi cửa hàng (giả định). Mô hình 3 năm cho NPV −10,91 tỷ đồng (cơ sở, tệp 2.500 SME), chỉ dương từ khoảng 9.700 SME (mục 13).
- **Bốn tình huống demo** (chi tiết mục 8.4):
1. ORD-00047: COD quá hạn, cần đòi 418.460đ, một người duyệt.
2. ORD-00373: thu hai lần, hoàn 931.000đ, ưu tiên 1, hai người duyệt.
3. ORD-02186: còn trong hạn, không đòi, hẹn ngày kiểm lại.
4. ORD-01646: COD của hộ kinh doanh, 2.483.020đ, hai người duyệt.

## 2. Bối cảnh thị trường và phát biểu vấn đề

### 2.1 Bối cảnh

- Bán lẻ trực tuyến Việt Nam năm 2025 khoảng 32 tỷ USD, chiếm khoảng 12% tổng mức bán lẻ. Sàn trả tiền theo đợt, sau khi trừ phí và hàng hoàn. (Nguồn: Bộ Công Thương qua Báo Đại biểu Nhân dân, 03/01/2026; S-06)
- Thanh toán QR năm 2025 tăng 50,94% về số lượng và 124,06% về giá trị. Khi báo có thiếu mã đơn, kế toán phải tìm giao dịch tương ứng. (Nguồn: NHNN qua VnEconomy, 02/02/2026; S-07)
- Shopee chiếm 56,04% và TikTok Shop 41,31% doanh thu bốn sàn lớn năm 2025, nên quyết toán gộp theo đợt đến chủ yếu từ hai bên. Số của Metric là dữ liệu thu thập và ước tính bên ngoài. (Nguồn: Metric qua VnEconomy, 31/01/2026; S-08) Phí sàn đổi liên tục: TikTok Shop tăng hoa hồng gian hàng thường từ 3–4% lên 10–12% từ 18/07/2025. (Nguồn: Tuổi Trẻ, 06/08/2025; S-10)
- COD vẫn phổ biến và đang giảm dần. Các nguồn ước từ khoảng một phần ba đến hai phần ba tùy cách đo, chưa đủ để chốt một tỷ lệ chung, nên tài liệu không dùng tỷ lệ COD toàn thị trường. (Nguồn: PCMI, 2024 và tổng hợp, mới xác nhận một phần; S-09) Quy trình COD thực tế có phiên chuyển tiền và tra soát với sao kê. (Nguồn: GHN, đọc 12/12/2026; S-25)
- Bỏ thuế khoán với hộ kinh doanh từ 01/01/2026 làm tăng nhu cầu tách khoản thu bán hàng khỏi tiền chủ tự nạp (ND-11). (Nguồn: VCCI, 19/05/2025; S-12)
- Nền VPBank: khoảng 200.000 khách SME cuối 2025 (Nguồn: VPBank, Báo cáo thường niên 2025; S-22); hơn 100.000 doanh nghiệp dùng NEOBiz theo VPBank tự công bố (Nguồn: CafeF, 15/11/2025; S-23); tỷ lệ CASA 14% (Nguồn: VPBank, Performance Pack 2Q26; S-24).

Khung pháp lý tác động đến thiết kế (văn bản sửa đổi cần pháp chế VPBank đối chiếu, GA-13):

| Văn bản | Nội dung | Tác động đến sản phẩm |
|---|---|---|
| NQ 198/2025/QH15; NĐ 141/2026/NĐ-CP (S-12, S-13) | Bỏ thuế khoán từ 01/01/2026; ngưỡng miễn thuế 1 tỷ đồng/năm | Hộ cần tách tiền bán với tiền tự nạp; phân nhóm hộ khi mở rộng |
| NĐ 117/2025/NĐ-CP (S-11) | Sàn khấu trừ và nộp thuế thay hộ, cá nhân bán hàng từ 01/07/2025 | Quyết toán sàn có thêm dòng khấu trừ thuế; luật tính phải tách dòng |
| TT 25/2025/TT-NHNN; TT 18/2026/TT-BTC (S-14, S-15) | Tài khoản hộ đúng tên hộ từ 01/03/2026; hộ thông báo tài khoản, ví dùng kinh doanh cho cơ quan thuế | Nhận diện tài khoản hộ khi đối chiếu sao kê; lý do gom tiền về một tài khoản |
| Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15; NĐ 330/2026/NĐ-CP (S-17, S-18) | Hiệu lực 01/01/2026; xử phạt vi phạm dữ liệu cá nhân từ 19/08/2026 | Che dữ liệu người mua, ghi nhận đồng ý theo mục đích, phân quyền theo cửa hàng |
| TT 15/2024/TT-NHNN, đã sửa đổi (S-19) | Ít nhất 60 ngày yêu cầu tra soát; bên nhận trả lời trong 4 ngày làm việc | Nhắc hạn khiếu nại; phạm vi theo loại thanh toán cần xác nhận (P-09, GA-05) |

### 2.2 Quy mô tệp và giới hạn ước tính

- Nền VPBank khoảng 200.000 khách SME (cuối 2025). Bốn tỷ lệ lọc dưới đây là giả định, chưa có thống kê, áp theo thứ tự lên số còn lại.

| Bước lọc hoặc kết quả | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Bán hàng hóa | 10% | 20% | 30% |
| Có kênh online tự vận hành | 5% | 15% | 25% |
| Có COD hoặc sàn trả theo đợt | 50% | 65% | 80% |
| Chưa có ERP đối soát xuyên kênh | 50% | 65% | 80% |
| SME VPBank sau lọc (làm tròn) | ~250 | ~2.500 | ~9.600 |

- Công thức cơ sở: 200.000 × 20% × 15% × 65% × 65% = 2.535, làm tròn khoảng 2.500. Đây là độ nhạy quy mô, chưa tính tỷ lệ đủ dữ liệu, đủ người duyệt và đồng ý tham gia, nên tệp thực tế có thể nhỏ hơn (GA-01).
- Toàn quốc: 859.048 doanh nghiệp hoạt động cuối 2025 (S-01) và khoảng 97% là DNNVV cuối 2024 (S-02) là hai số khác kỳ, không nhân chéo. Hộ kinh doanh có ba số theo ba phạm vi: gần 5,3 triệu cơ sở cá thể (S-03), khoảng 3,83 triệu hộ do ngành thuế quản lý (S-04), khoảng 6,1 triệu hộ theo ước tính của VCCI (S-05). Hộ thuộc lộ trình mở rộng, không thuộc tệp thí điểm.

### 2.3 Phát biểu vấn đề

- Chủ doanh nghiệp biết đơn đã giao. Kế toán thấy một khoản báo có gộp. Thiếu chi tiết theo đơn, cả hai khó xác định bên nào đang giữ tiền, số thực nhận sau phí và ngày đến hạn.
- Hệ quả là khách chờ hoàn tiền, khoản quá hạn bị bỏ sót hoặc kế toán gửi khiếu nại khi tiền còn đang về.
- Thành công khi kế toán truy được từng khoản về đơn và chứng từ, ưu tiên tiền của khách, đòi đúng khoản quá hạn và hẹn ngày kiểm lại khoản còn trong hạn. Chủ doanh nghiệp theo dõi được kết quả đến khi tiền thực về.

### 2.4 Nỗi đau theo dòng tiền

| Mã | Dòng tiền / kênh | Nỗi đau | Người chịu |
|---|---|---|---|
| ND-01 | COD | Hãng đã thu hộ nhưng qua hạn vẫn chưa nộp, chủ shop thiếu tiền hàng (ví dụ ORD-00047) | Chủ shop |
| ND-02 | COD | Tiền còn trong ân hạn bị ghi là thất thoát, dẫn đến đòi hãng quá sớm (ví dụ ORD-02186) | Kế toán |
| ND-03 | Sàn | Sàn trả gộp nhiều đơn, một khoản báo có khó chỉ ra đơn nào còn thiếu | Kế toán |
| ND-04 | Sàn | Phí đổi theo kỳ, tiền hàng hoàn bị khấu trừ; áp sai điều khoản sẽ tính sai số sàn còn nợ | Kế toán sàn |
| ND-05 | Cổng web / thẻ | Hồ sơ tranh chấp thẻ có hạn phản hồi; gom chứng từ chậm có thể làm cửa hàng mất tiền | Nhân viên thanh toán |
| ND-06 | Cổng web | Mã giao dịch của cổng khác mã đơn, khó lần từ tiền cổng trả về đơn gốc | Kế toán |
| ND-07 | Chuyển khoản / QR | Khách chuyển đúng số tiền nhưng thiếu mã đơn, thu ngân khó xác nhận đơn nào đã trả | Thu ngân, người mua |
| ND-08 | Chuyển khoản | Khoản chuyển chưa rõ nguồn dễ bị gán nhầm vào đơn bán hàng | Kế toán |
| ND-09 | Tiền của khách / cổng web | Một đơn bị thu hai lần, khách chờ hoàn khoản bị trừ thừa (ví dụ ORD-00373) | Người mua, nhân viên thanh toán |
| ND-10 | Tiền của khách / đơn trả trước | Đơn đã hủy nhưng khách chưa nhận lại tiền | Người mua |
| ND-11 | Sổ sách / tài khoản ngân hàng | Tiền chủ tự nạp lẫn với tiền bán, ghi cả vào doanh thu làm sai sổ | Chủ shop, kế toán |
| ND-12 | Sổ sách / công nợ | Kế toán đóng khoản phải thu khi mới gửi khiếu nại, khoản còn thiếu biến khỏi danh sách theo dõi | Kế toán công nợ |

Tần suất và mức tổn thất bình quân của từng nỗi đau chưa có số đo trực tiếp; sẽ đo trong thí điểm (KPI-13 đến KPI-15).

## 3. Khách hàng và kênh trọng tâm

### 3.1 Định nghĩa phân khúc

- Doanh nghiệp nhỏ và vừa bán lẻ hàng hóa, có ít nhất một kênh online tự vận hành và ít nhất một hãng COD hoặc sàn trả tiền theo đợt.
- ERP hiện có chưa bao phủ đối soát xuyên kênh, hoặc doanh nghiệp chưa dùng ERP.
- Doanh nghiệp cung cấp được dữ liệu đơn, quyết toán, sao kê và bố trí được hai người duyệt định danh khác nhau; khả năng này được kiểm tra ở từng doanh nghiệp.
- Người dùng gồm phía cửa hàng (chủ shop, kế toán, người duyệt) và phía VPBank (RM, tức nhân viên dịch vụ merchant, và vai trò tuân thủ). Hãng vận chuyển, sàn, cổng là bên nhận khiếu nại, không phải người dùng.

### 3.2 Các nhóm ngoài thí điểm đầu

- Cửa hàng chỉ bán tại quầy: thiếu luồng đơn online cần đối chiếu.
- F&B qua ứng dụng giao đồ ăn: cần đối chiếu phí và voucher theo hợp đồng riêng, cần thêm dữ liệu và nghiên cứu chuyên ngành. Có bằng chứng nhu cầu đối soát thực tế (Nguồn: ShopeeFood, đọc 12/12/2026; S-26).
- Doanh nghiệp chỉ bán trên sàn: thiếu kênh online tự vận hành.
- Doanh nghiệp lớn hoặc đã có ERP đối soát xuyên kênh; ngành dịch vụ và B2B có chu kỳ thanh toán khác.
- Hộ kinh doanh đăng ký: lộ trình mở rộng, vì hộ một chủ cần làm rõ cách đăng ký người duyệt thứ hai (GA-07). Giữ MCH-030 làm ca kiểm thử luật hai người duyệt.

Việc chưa ưu tiên một nhóm không chứng minh nhóm đó thiếu nhu cầu.

### 3.3 Trọng tâm theo loại chênh lệch

- **Tiền của khách** (web, QR) xử lý trước: giao dịch thu trùng (DUPLICATE_CAPTURE) và đơn hủy chưa hoàn (CANCEL_NOT_REFUNDED).
- **Tiền ở bên thứ ba:** COD chưa nộp (COD_NOT_REMITTED), quyết toán trễ (SETTLEMENT_LATE), tiền bị giữ (PROVIDER_HOLD), khoản bù trừ (PAYOUT_NETTING).
- **Khoản còn trong hạn (IN_TRANSIT)** có ngày kiểm lại. Chỉ lập khiếu nại khi đủ bằng chứng và đã qua hạn.
- Các kênh còn lại xử lý ở mức cơ bản trên cùng bộ luật.

### 3.4 Lý do chọn và giới hạn bằng chứng

- Nối vận đơn COD, đợt quyết toán và sao kê là bài toán có thật. (Nguồn: GHN, đọc 12/12/2026; S-25)
- Nhóm chọn SME bán hàng hóa có COD hoặc sàn làm giả thuyết phạm vi thí điểm hẹp. Chưa có khảo sát so sánh để kết luận nhóm này có nhu cầu hoặc mức sẵn sàng trả phí cao nhất; điều kiện xem xét lại ở PL-A.
- Bộ dữ liệu của Ban tổ chức chỉ dùng để chạy, kiểm thử và trình diễn, không dùng làm căn cứ chọn hoặc loại thị trường.

### 3.5 Persona (nhân vật giả định)

Persona hình thành từ nghiên cứu tài liệu, chưa qua phỏng vấn người dùng thật (GA-10).

| Vai trò | Mục tiêu | Nỗi đau | Hành vi | Cần gì từ sản phẩm |
|---|---|---|---|---|
| Chủ SME bán online (kèm COD) | Biết tiền khả dụng để nhập hàng | COD quá hạn, sàn trả thiếu chi tiết (ND-01, ND-03) | Xem sao kê, hỏi kế toán khoản lớn | Tổng tiền theo bên giữ, hạn và chứng từ để duyệt đòi |
| Kế toán cửa hàng | Chốt công nợ đúng từng đơn | Phí sàn đổi, mã cổng lệch, dễ đóng nợ sớm (ND-04, ND-06, ND-12) | Ghép file đơn, quyết toán, sao kê, khoảng 6 giờ/tuần | Truy đến dòng gốc, lập hồ sơ, theo dõi đến khi tiền về |
| Chủ hộ chưa có kế toán (lộ trình) | Biết hôm nay cần xử lý việc nào | Dễ đòi sớm hoặc lẫn tiền tự nạp (ND-02, ND-11) | Tự kiểm tra tài khoản trên điện thoại | Danh sách việc bằng tiếng Việt đơn giản, ngày kiểm lại, bước mời người duyệt thứ hai |
| RM VPBank | Tư vấn kênh thu và dịch vụ phù hợp cho cửa hàng phụ trách | Báo có thiếu tham chiếu, doanh thu lẫn tiền tự nạp (ND-07, ND-11) | Trao đổi với chủ shop về khoản khó khớp; chỉ xem khi cửa hàng đồng ý | Bảng điều khiển: cửa hàng đã đồng ý, sức khỏe dòng tiền, tóm tắt AI, gợi ý sản phẩm có nguồn, kết nối tư vấn |

## 4. Các bên liên quan và nhu cầu

| Bên | Vai trò | Nhu cầu | Mối quan tâm / rủi ro | Ảnh hưởng · Quan tâm | Sản phẩm phục vụ thế nào |
|---|---|---|---|---|---|
| Chủ shop / chủ hộ | Người dùng chính | Biết bán được bao nhiêu so với thực nhận | Mất tiền, tốn thời gian | Cao · Cao | Tổng quan, bản đồ tiền, việc cần làm (SC-1) |
| Kế toán | Người lập đề xuất | Đối soát, sửa sổ, làm hồ sơ khiếu nại | Sai sổ, thiếu bằng chứng | Trung bình · Cao | Chi tiết đơn, bằng chứng, nháp hồ sơ (SC-3) |
| Người duyệt cấp 1 và cấp 2 | Kiểm soát; hai người định danh khác nhau | Đủ bằng chứng để duyệt đúng thẩm quyền | Duyệt sai, bị coi là tự duyệt | Cao · Cao | Hàng chờ duyệt (SC-4) |
| RM VPBank | Người dùng (P1) | Hiểu vấn đề thu tiền của cửa hàng đã đồng ý, gợi ý dịch vụ, kết nối tư vấn | Chỉ thấy cửa hàng được phân công và đã đồng ý; gợi ý sản phẩm sai | Cao · Trung bình | Góc nhìn RM (SC-7), khuyến nghị kênh (SC-5) |
| Cổng / sàn / hãng vận chuyển | Bên nhận khiếu nại | Khiếu nại chính xác, có bằng chứng | Khiếu nại sai | Thấp · Thấp | Gói bằng chứng chuẩn |
| Tuân thủ / pháp chế VPBank | Kiểm soát | Lưu vết, che dữ liệu, ghi nhận đồng ý | Phạt theo Luật Bảo vệ dữ liệu cá nhân | Cao · Trung bình | Nhật ký kiểm toán, đồng ý (SC-6) |
| Người mua | Chủ thể dữ liệu | Được hoàn tiền, không lộ dữ liệu | Tiền bị giữ | Thấp · Cao | Ưu tiên tiền của khách, che dữ liệu |

## 5. Quy trình As-Is và To-Be

Làn bơi (swimlane): Chủ shop/Kế toán · Agent AI · Bộ luật đối soát · Người duyệt 1 · Người duyệt 2 · Bên thứ ba (giả lập) · RM. Sơ đồ chi tiết ở tài liệu đi kèm; mục này nêu bằng bảng.

### 5.1 As-Is: 8 giai đoạn hiện tại

MVP chủ yếu phủ giai đoạn 3 đến 7; giai đoạn 1, 2 cung cấp dữ liệu; giai đoạn 8 thuộc lộ trình.

| Giai đoạn | Người bán làm gì hiện nay | Khó khăn | Nỗi đau |
|---|---|---|---|
| 1. Bán và thu tiền | Ghi đơn trên POS, phần mềm bán hàng hoặc sàn; tiền về ngân hàng, ví, số dư sàn, số dư COD của hãng | Mỗi kênh có mã đơn và lịch trả riêng; ngân hàng chỉ thấy tiền, không thấy chi tiết đơn | ND-06, ND-07 |
| 2. Chốt cuối ngày | Đếm tiền mặt, xem thông báo ngân hàng | Chỉ tiền mặt và chuyển khoản tức thời đối chiếu được trong ngày; tiền tự nạp lẫn tiền bán | ND-11 |
| 3. Đối soát | Kế toán ghép đơn, đợt trả tiền, sao kê trên bảng tính hằng tuần hoặc tháng (khoảng 6 giờ/cửa hàng/tuần) | Tiền về một cục; mã khác nhau giữa hệ thống; phí đổi theo thời gian | ND-03, ND-04, ND-06, ND-08 |
| 4. Phát hiện chênh lệch | Phát hiện khi chốt ngày hoặc đối soát | Phát hiện muộn; tiền đang về bị nhầm với tiền mất | ND-02 |
| 5. Tìm nguyên nhân | Gọi hoặc nhắn ngân hàng, cổng, sàn, hãng | Chậm, thủ công; dễ bỏ lỡ hạn phản hồi tranh chấp | ND-01, ND-05 |
| 6. Xử lý | Gửi email, phiếu, nhóm chat; khiếu nại, hoàn tiền, chỉnh sổ | Không rõ ai hành động; bằng chứng gom thủ công; khoản thu hai lần, đơn hủy chờ lâu | ND-09, ND-10 |
| 7. Theo dõi và đóng | Theo dõi khiếu nại còn mở | Vấn đề bị bỏ hoặc đóng trước khi tiền về | ND-12 |
| 8. Báo cáo, thuế (lộ trình) | Kê khai doanh thu | Sổ không khớp tiền làm doanh thu và GTGT sai | ND-11 |

### 5.2 To-Be: luật, AI và người duyệt

Bộ luật chạy tự động; AI giải thích và soạn nháp; người dùng quyết định. Mọi bước ghi nhật ký kiểm toán.

| Bước | Làm bởi | Việc |
|---|---|---|
| 1 | Chủ shop / Kế toán | Nạp dữ liệu; luật kiểm dòng lỗi, trùng, thiếu |
| 2 | Bộ luật | Che dữ liệu người mua trước khi đưa vào AI; chuẩn hóa mã, nối khóa |
| 3 | Bộ luật | Tính số thực nhận và ngày tiền về dự kiến từng đơn; so khớp đơn, thanh toán, quyết toán, sao kê, sổ; tách khoản phi bán hàng; gán mã nguyên nhân |
| 4 | Bộ luật | Xếp ưu tiên; khoản còn trong hạn thì chờ, hẹn ngày kiểm lại, khóa khiếu nại |
| 5 | Chủ shop / Kế toán | Xem chỉ số, bản đồ tiền, danh sách việc; xác nhận "chờ đến ngày X" với khoản còn trong hạn |
| 6 | Agent AI + Bộ luật | AI giải thích, đưa giả thuyết cho ca mơ hồ, soạn nháp từ dữ kiện đã tính; luật kiểm lại số tiền, ngày, mã |
| 7 | Kế toán + Bộ luật | Gửi đề xuất đi duyệt; luật xác định số cấp duyệt, chặn một người duyệt hai cấp |
| 8 | Người duyệt 1, Người duyệt 2 | Duyệt cấp 1; duyệt cấp 2 nếu trên 1.000.000đ hoặc có sửa sổ |
| 9 | Bên thứ ba (giả lập) | Hoàn tiền, nộp tiền, phản hồi theo bản đã duyệt |
| 10 | Bộ luật, người có thẩm quyền | Theo dõi hồ sơ; khi tiền về thì cảnh báo (P1), người có thẩm quyền xác nhận đóng |
| 11 | Agent AI + Bộ luật | Khuyến nghị kênh; tư vấn dịch vụ VPBank bằng RAG khi điều kiện áp dụng |
| 12 | Chủ shop, RM | Chủ shop bật đồng ý và gửi bản tóm tắt; RM xem cửa hàng đã đồng ý, đề xuất kết nối tư vấn (P1) |

Các nhánh xử lý:

1. Tiền của khách được xử lý trước (QT-01).
2. Còn trong hạn thì chờ: hiện "Chưa tới hạn, không đòi", khóa nút khiếu nại, hẹn ngày kiểm lại; một người có tên xác nhận chờ (GA-16).
3. Trên 1.000.000đ hoặc có sửa sổ thì cần hai người duyệt khác tên.
4. Che dữ liệu người mua trước khi đưa vào AI, log và video.
5. Ghi nhận đồng ý của cửa hàng trước khi dùng doanh thu đã xác minh cho mục đích khác, kể cả khi RM xem số liệu.

### 5.3 So sánh As-Is và To-Be

| Giai đoạn | Ai làm (As-Is → To-Be) | Thời gian | Rủi ro giảm được |
|---|---|---|---|
| 1–2. Bán, thu tiền, chốt ngày | Kế toán, thu ngân → kế toán nạp file, luật kiểm tra | Bớt công ghép file | Lẫn tiền phi doanh thu (ND-11); mã lệch (ND-06, ND-07) |
| 3. Đối soát | Kế toán → luật nối khóa và tính theo hợp đồng | Chiếm nhiều giờ nhất trong 6 giờ/tuần; mức giảm 50% là giả định (GA-02) | Khớp nhầm, bỏ sót đơn (ND-03, ND-04, ND-08) |
| 4–5. Phát hiện, tìm nguyên nhân | Kế toán → luật phân loại, gán mã; AI giải thích | Tức thời khi chạy | Coi đang về là mất (ND-02); bỏ lỡ hạn (ND-01, ND-05) |
| 6. Xử lý | Kế toán → hệ thống lập đề xuất, AI soạn nháp, 1–2 người duyệt | Thêm bước duyệt có chủ đích | Tự duyệt, hoàn nhầm, đòi nhầm (ND-09, ND-10) |
| 7. Theo dõi và đóng | Kế toán → hồ sơ có vòng đời, người có thẩm quyền đóng | Theo dõi liên tục | Đóng sớm khi mới gửi khiếu nại (ND-12) |
| 8. Báo cáo, thuế (lộ trình) | Kế toán → báo cáo đối soát theo kỳ làm đầu vào | Ngoài MVP | Sổ lệch tiền (ND-11) |

Thời gian từng bước chưa có số đo; giờ tiết kiệm đo ở thí điểm (KPI-13).

## 6. Phạm vi MVP và phần loại trừ

Tầng P0 (bắt buộc, trả lời "tiền của tôi có về đủ và đúng không"), P1 (bản MVP bổ sung, mô phỏng ở chỗ cần dữ liệu ngoài, trả lời "dòng tiền đang khỏe hay có vấn đề"), P2 và Future (tầm nhìn, không phát triển trong Vòng 2).

| Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|
| F-01 Nạp và kiểm tra dữ liệu | P0 | Một định dạng CSV mẫu; xử lý dòng lỗi, thiếu, trùng; nạp lại không cộng đúp |
| F-02 Đối soát: số thực nhận, ngày tiền về dự kiến từng đơn (Dự báo), phân loại, xếp ưu tiên | P0 | Đủ 2.400 đơn, 40 cửa hàng |
| F-03 Merchant view: chỉ số theo kênh, bản đồ tiền theo bên giữ (điểm nhấn A), danh sách việc | P0 | MVP: khung trên màn tổng quan, dùng lại kết quả đối soát |
| F-04 Chi tiết đơn và hồ sơ xử lý đến khi đóng, đếm ngược hạn (điểm nhấn C, vòng khép kín) | P0 | Vòng đời đến "Chờ xác nhận đóng"; tự đối chiếu khi tiền về là P1 |
| F-05 AI giải thích và soạn nháp | P0 | Làm đủ; AI lỗi vẫn hiện số liệu |
| F-07 AI chỉ đề xuất, không có quyền ghi | P0 | Bắt buộc |
| F-08 Duyệt 1–2 cấp | P0 | Bắt buộc |
| F-09 Nhật ký kiểm toán | P0 | Bắt buộc |
| F-10 Ghi nhận đồng ý | P0 | Bắt buộc; mặc định tắt, thu hồi được |
| F-11 Che dữ liệu người mua, tách dữ liệu theo cửa hàng | P0 | Bắt buộc |
| F-24 Khuyến nghị kênh thu tiền theo merchant | P0 | Bắt buộc cho MCH-018 và MCH-011 |
| F-06 VPBank alternative (có điều kiện) | P0 | Bắt buộc khi điều kiện áp dụng |
| F-21 Báo cáo đối soát theo kỳ | P0 | Dùng lại luồng AI giải thích, công nhỏ |
| F-12 Theo dõi theo mốc ngày đánh giá (điểm nhấn B, UC-14) | P1 | MVP, mô phỏng, tách khỏi chế độ chuẩn |
| F-13 Sức khỏe dòng tiền CS1–CS5 (điểm nhấn D) | P1 | MVP; không phải điểm tín dụng |
| F-14 Bản tóm tắt gửi VPBank (điểm nhấn D, UC-12) | P1 | MVP; việc gửi là mô phỏng |
| F-23 Lịch tiền về dự kiến theo ngày, tuần | P1 | MVP nhỏ, chỉ dùng luật |
| F-22 Bảng điều khiển RM và kết nối nhu cầu tư vấn | P1 | MVP nhỏ; thông báo, liên hệ là mô phỏng |
| F-15 Dự báo nhiều kỳ; F-16 tối ưu kênh nâng cao; F-17 đo hiệu quả thu hồi; F-18 kết nối nhu cầu tài chính sâu (vay vốn); F-25 tín hiệu gian lận | P2 | Tầm nhìn (BR-32); không đề xuất số tiền vay, không chấm điểm tín dụng |
| F-19 Kết nối API 24/7, ERP, kế toán; F-20 mở rộng hộ kinh doanh và F&B | Future | Tầm nhìn |

| Hạng mục | Trong MVP | Ngoài MVP / Lộ trình | Lý do |
|---|---|---|---|
| Tính tiền và ngày tiền về | Đủ 2.400 đơn | – | Đề bài mục 6.2 |
| Điều tra sâu | Kênh và loại chênh lệch trọng tâm (mục 3.3) | Các kênh còn lại ở mức cơ bản | Phân khúc |
| Tiền mặt | Hiện chênh két theo ngày, nhãn "chưa đối soát" | Đối soát sâu | Đề bài cho phép bỏ; không có bên thứ ba trả tiền về để đối chiếu; chống rửa tiền cần quy trình riêng |
| Kết nối cổng, sàn, hãng vận chuyển | Giả lập | Gọi API thật (F-19) | Đề bài mục 6.1 |
| Cập nhật dữ liệu theo thời gian | Mức 1: mô phỏng theo ngày đánh giá (T1 01/12, T2 02/12, T3 04/12/2026); mức 2: nạp bổ sung (P1) | Mức 3: API tự động | Cần từng bên xác nhận (GA-11, GA-15) |
| Nhúng vào kênh số VPBank (NEOBiz) | Ứng dụng web độc lập; luật tách khỏi giao diện | Lộ trình | Cần VPBank đồng ý (GA-08) |
| Cho vay theo doanh thu đã xác minh | Chỉ bước ghi nhận đồng ý | Lộ trình | Cần thẩm định riêng của ngân hàng |
| VietQR động, tài khoản ảo theo từng đơn | – | Lộ trình | Ghi chú nghiệp vụ của đề bài |

## 7. Yêu cầu nghiệp vụ và độ ưu tiên

Độ ưu tiên theo MoSCoW (Must bắt buộc, Should nên có, Could có thể có, Won't không làm trong Vòng 2). Tầng P0, P1, P2 cho biết thời điểm phát triển. Số tính năng F ở mục 6.

| Mã | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|
| **Phân tích** | | | | | |
| BR-01 | Hiển thị chỉ số theo cửa hàng và theo kênh: tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa giải quyết, tiền đang rủi ro, tuổi nợ; tách tiền bán với khoản phi bán hàng; có danh sách việc, lọc theo trạng thái, kênh, bên giữ tiền | Must | P0 | Đề bài mục 6.2 (Phân tích); ND-01 đến ND-12 | Chỉ số của MCH-018, MCH-011 đủ nhóm; tổng khớp đối soát (KPI-08) |
| BR-02 | Bản đồ tiền: tổng tiền theo bên giữ (hãng vận chuyển, sàn, cổng, ngân hàng) kèm hạn và số tiền, tách trong hạn với quá hạn; tiền của khách đang giữ hiển thị riêng | Must | P0 | Điểm nhấn A; ND-01, ND-02, ND-03 | Tổng các bên giữ bằng tổng đang về cộng quá hạn; ORD-02186 ở nhóm trong hạn |
| BR-03 | Nối khóa nhiều nguồn: bank_reference với end_to_end_id; provider_txn_id; channel_order_ref (bỏ khoảng trắng đầu cuối); khi mã đơn hai bên lệch thì tin mã phía cổng | Must | P0 | Phụ lục C của đề bài; ND-03, ND-06 | ORD-00373 nối đúng hai giao dịch cổng với một đơn |
| BR-04 | Tách tiền phi doanh thu (lãi, phí tài khoản, góp vốn, điều chỉnh không gắn đơn, tiền chủ tự nạp theo tài khoản đối ứng đã khai, P-18) khỏi doanh thu. Chuyển khoản chưa rõ nguồn được ghi nhận và phân loại, không loại bỏ; tự ghép theo số tiền và cửa sổ P-17, từ hai ứng viên trở lên thì chuyển người xử lý; cờ tuân thủ chỉ ghi nhật ký nội bộ, cửa hàng không thấy | Must | P0 | Ghi chú nghiệp vụ của đề bài; ND-08, ND-11 | Khoản phi doanh thu không vào tổng thực thu; hai ứng viên cùng số tiền không bị tự ghép |
| BR-05 | Chi tiết đơn có dòng dữ liệu gốc, công thức, bằng chứng, nguyên nhân; mọi con số bấm xem được dòng gốc | Must | P0 | ND-03, ND-06 | Kiểm trên 4 tình huống demo |
| BR-06 | Báo cáo đối soát theo kỳ: tổng quan, vấn đề còn tồn, việc đã xử lý; AI viết tóm tắt 3 ý | Should | P0 | Nhu cầu báo cáo định kỳ | Tổng báo cáo trùng màn tổng quan cùng kỳ (KPI-08) |
| **Dự báo** | | | | | |
| BR-07 | Tính số thực nhận theo hợp đồng cho mọi đơn (phí, hoa hồng, khấu trừ theo tỷ lệ và mức cố định, theo ngày hiệu lực), làm tròn đến đồng | Must | P0 | Đề bài mục 6.2, Phụ lục A; ND-03, ND-04 | Khớp 50/50 đơn practice_set (KPI-01); chạy trọn 2.400 đơn |
| BR-08 | Tính ngày tiền về dự kiến từng đơn theo ngày làm việc (P-02), giờ chốt và SLA nhà cung cấp (P-04), ân hạn 1 ngày làm việc (P-03); xác định quá hạn theo ngày đánh giá | Must | P0 | Phụ lục A của đề bài; ND-01, ND-02 | Khớp ngày dự kiến của 4 tình huống và practice_set |
| BR-09 | Lịch tiền về dự kiến theo ngày hoặc tuần bằng cùng công thức; đơn quá hạn tách riêng; đơn đã có dòng tiền không còn là "dự kiến"; AI không tham gia | Should | P1 | Mở rộng chức năng Dự báo; ND-02 | ORD-02186 nằm trong lịch, không bị coi là mất |
| BR-10 | Theo dõi theo thời gian: "ngày đánh giá" là tham số; chọn mốc ngày hoặc nạp sao kê bổ sung thì trạng thái cập nhật và có cảnh báo; chế độ ghi "Mô phỏng", không ghi đè kết quả chuẩn; chạy lại không tạo cảnh báo trùng; dòng đến trễ hoặc sửa giữ phiên bản | Should | P1 | Điểm nhấn B; ND-02 | ORD-02186 là "Chờ" ở 02/12/2026 và "Quá hạn" khi ngày đánh giá sau 03/12/2026; chế độ chuẩn vẫn IN_TRANSIT (KPI-10) |
| **Đánh giá** | | | | | |
| BR-11 | Phân loại chênh lệch (chậm, mất, thừa, lỗi ghi sổ, còn trong hạn), gán loss_stage và mã nguyên nhân theo bộ 22 mã của Ban tổ chức, chỉ dựa vào loại dòng, mốc thời gian, số tiền, mã giao dịch; không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng; định lượng tiền đang rủi ro (không gồm IN_TRANSIT) | Must | P0 | Đề bài mục 6.2 (Đánh giá); ND-01, ND-09, ND-10 | Đổi mô tả hoặc thứ tự dòng thì kết quả không đổi; 4/4 tình huống đúng mã (KPI-07) |
| BR-12 | Sức khỏe dòng tiền: năm nhóm CS1 đến CS5 (quy mô tiền thực nhận đã xác minh; tỷ lệ thực thu so với kỳ vọng; đơn thu thừa và sai lệch khác; phụ thuộc kênh và COD; tiền đang về trong hạn); xếp hạng Ổn định / Cần theo dõi / Cần xử lý theo ngưỡng P-10, luôn kèm lý do; thiếu dữ liệu ghi "Chưa đủ dữ liệu"; AI chỉ tóm tắt ba ý từ chỉ số đã tính | Should | P1 | Điểm nhấn D; ND-11 | Chạy 40 cửa hàng; khớp ví dụ kiểm (KPI-11); đổi ngưỡng thì xếp hạng đổi |
| BR-13 | Bản tóm tắt gửi VPBank: xem trước, chỉ gửi khi cửa hàng bật đồng ý đúng mục đích, gửi mô phỏng, ghi nhật ký; có mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng kèm lý do, tóm tắt AI; không có dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng hay đề xuất số tiền vay | Should | P1 | Điểm nhấn D | Đồng ý tắt thì bị chặn; kiểm nội dung theo danh sách có và không có |
| **Đề xuất** | | | | | |
| BR-14 | Xếp ưu tiên theo QT-01 đến QT-05, rồi hạn chót gần nhất (hạn khiếu nại, hạn phản hồi tranh chấp thẻ do người xử lý nhập, P-09), tuổi nợ, số tiền; tiền thu thừa của khách luôn đứng đầu; đếm ngược hạn | Must | P0 | Đề bài phần ưu tiên tiền của khách; ND-05, ND-09, ND-10 | ORD-00373 đứng đầu danh sách MCH-011; hồ sơ có hạn xếp đúng thứ tự (KPI-09) |
| BR-15 | Với mỗi ngoại lệ, đưa hành động, đội chịu trách nhiệm, đường duyệt và bằng chứng theo bảng quyết định 22 mã (mục 10.4) | Must | P0 | Đề bài mục 6.2 (Đề xuất) | 4 tình huống ra đúng hành động, đội, số người duyệt |
| BR-16 | Vòng khép kín: hồ sơ đi qua Phát hiện, Chờ duyệt, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng. Hồ sơ không tự đóng, chỉ người có thẩm quyền xác nhận đóng; khoản chưa về không biến khỏi danh sách. P1: khi tiền về khớp hồ sơ đã duyệt thì cảnh báo và chuyển "Chờ xác nhận đóng" | Must | P0, P1 | Điểm nhấn C; ND-12 | Không có đường tự đóng; hồ sơ đã gửi vẫn nằm trong danh sách (KPI-15) |
| BR-17 | AI giải thích nguyên nhân bằng tiếng Việt dễ hiểu và soạn nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng từ dữ kiện đã tính; ca mơ hồ thì đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy; nháp không có tên, số điện thoại người mua; nháp chỉ được lưu, không được gửi | Must | P0 | Đề bài mục 6.2, 6.4; ND-01, ND-09 | Nháp ORD-00047 đủ trường bằng chứng; quét nháp không thấy dữ liệu cá nhân |
| BR-18 | Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; lệch thì chặn nháp và hiện giá trị của luật; AI không được sửa số; AI lỗi thì màn hình vẫn hiện số liệu. AI chỉ có ba luồng cố định (giải thích và soạn nháp theo đơn; tư vấn dịch vụ VPBank bằng RAG; tóm tắt sức khỏe dòng tiền), không có chatbot tự do, không đưa cả bảng giao dịch vào AI | Must | P0 | Nguyên tắc luật tính, AI giải thích | Đổi số trong đầu ra AI thì bị chặn; tắt AI thì số liệu vẫn hiện (KPI-06) |
| **Bảo vệ người dùng** | | | | | |
| BR-19 | Không bao giờ coi khoản IN_TRANSIT là mất: hiện "Chưa tới hạn, không đòi", khóa nút khiếu nại, không tính vào tiền đang rủi ro, hiện ngày kiểm lại. Quyết định "chờ" do một người dùng có tên xác nhận, nhật ký ghi tên và thời điểm | Must | P0 | Phần C của đề bài (lỗi bị trừ nặng); ND-02 | 0 đề xuất đòi tiền cho đơn còn trong hạn (KPI-02); ORD-02186 bị khóa nút khiếu nại |
| BR-20 | AI chỉ đề xuất; Backend không cấp cho AI quyền gọi API ghi (hoàn tiền, sửa sổ, gửi khiếu nại) | Must | P0 | Đề bài mục 6.4 | Tài khoản dịch vụ của AI bị từ chối mọi API ghi |
| BR-21 | Mọi hành động thực thi cần một người duyệt có tên; khi trên 1.000.000đ hoặc có sửa sổ cần người duyệt thứ hai, hai người khác tên. Backend lấy danh tính từ phiên đăng nhập; không ai duyệt cả hai cấp; người gửi duyệt và người sửa nội dung đề xuất không được là người duyệt thứ hai; chưa đủ người thì dừng ở "chờ người duyệt thứ hai" | Must | P0 | Đề bài mục 6.4; ND-09 | 100% hành động có người duyệt (KPI-03); ORD-00373, ORD-01646 cần hai người, một tài khoản duyệt hai cấp bị chặn (KPI-04) |
| BR-22 | Nhật ký kiểm toán chỉ ghi thêm; mỗi phát hiện, hành động và quyết định chờ gắn dòng gốc, người thực hiện, thời điểm, phiên bản luật | Must | P0 | Đề bài mục 6.4 | Không có API sửa, xóa; truy ngược một hành động về dòng gốc |
| **Đề xuất kênh và VPBank** | | | | | |
| BR-23 | Khuyến nghị kênh thu tiền theo merchant (giữ, đổi nhà cung cấp, thêm, bỏ kênh) bằng chấm bảy tiêu chí có trọng số (mục 11.1); chỉ so trên tiêu chí có bằng chứng ở cả hai phía, tiêu chí thiếu bằng chứng được đánh dấu, không tự điền | Must | P0 | Đề bài mục 6.2 (Đề xuất); ND-04, ND-07 | MCH-018, MCH-011 có điểm theo tiêu chí và kết luận một trong bốn loại; đổi trọng số thì điểm đổi |
| BR-24 | VPBank alternative có điều kiện: khi khuyến nghị kênh nêu dịch vụ không phải của VPBank, hoặc giữ cấu hình không phải VPBank, hiện dịch vụ VPBank gần nhất (EcomPay, MerchantQR, POS/SmartPOS, SoftPOS), so với lựa chọn hàng đầu và nêu điều gì tốt hơn; không áp dụng cho hành động cấp đơn; với COD và sàn, khiếu nại cấp đơn chỉ hỗ trợ bằng chứng | Must | P0 | Đề bài mục 6.3; ND-07 | SC-5 của MCH-018, MCH-011 hiện phương án VPBank chỉ ở dòng tiền thỏa điều kiện |
| BR-25 | Biểu phí VPBank (P-11, hiệu lực 01/08/2026, chưa VAT) do Backend giữ và tính phí; RAG chỉ trích tài liệu còn hiệu lực kèm nguồn, không có nguồn thì "chưa có thông tin"; chưa công bố thì "Cần VPBank xác nhận"; không dùng phí trong dữ liệu giả gán cho VPBank; chỉ nói "tiết kiệm phí" khi đủ biểu phí để so | Must | P0 | Đề bài mục 6.3; S-20 | Phí hiển thị khớp biểu phí công bố; câu hỏi ngoài tài liệu trả lời "chưa có thông tin" |
| BR-26 | Bảng điều khiển RM: RM chỉ thấy cửa hàng được phân công và đã đồng ý (thu hồi đồng ý thì biến khỏi danh sách ngay); xem sức khỏe dòng tiền ở mức tổng hợp, không có giao dịch chi tiết hay dữ liệu cá nhân; xem tóm tắt AI ba ý và gợi ý sản phẩm VPBank bằng RAG kèm nguồn và chỉ số kích hoạt, không bịa phí | Should | P1 | Vai trò RM; ND-07, ND-11 | RM gọi dữ liệu cửa hàng chưa đồng ý hoặc chưa phân công thì bị từ chối (KPI-12) |
| BR-27 | Kết nối nhu cầu tư vấn: cửa hàng gửi yêu cầu (khi bật đồng ý) hoặc RM đề xuất liên hệ; ghi trạng thái (đã gửi, đã tiếp nhận, đã liên hệ) và nhật ký; thông báo, liên hệ là mô phỏng; không đề xuất số tiền vay, không chấm điểm tín dụng | Should | P1 | Vai trò RM | Yêu cầu khi đồng ý tắt bị chặn; yêu cầu hợp lệ có trạng thái và nhật ký |
| **Dữ liệu và bảo mật** | | | | | |
| BR-28 | Nạp file CSV theo mẫu; báo dòng lỗi, thiếu, trùng, sai định dạng; một dòng lỗi không dừng cả lần nạp; chạy lại hoặc nạp lại cùng dữ liệu không tạo bản ghi, cảnh báo, số tiền trùng | Must | P0 | Đề bài mục 6.1 | File có 3 dòng lỗi cố ý báo đúng 3 dòng; chạy hai lần cho cùng kết quả |
| BR-29 | Ghi nhận đồng ý theo từng mục đích: mặc định tắt, thu hồi được, Backend chặn mọi chia sẻ khi tắt, mọi thay đổi ghi nhật ký. Khi thu hồi: chặn lần gửi mới, ẩn cửa hàng khỏi RM, vô hiệu hóa kết quả AI đã lưu cho RM | Must | P0 | Luật 91/2025/QH15; GA-14 | Tắt đồng ý thì gửi bị chặn |
| BR-30 | Che dữ liệu cá nhân người mua trong prompt, log, màn hình, video (tên kể cả không dấu, số điện thoại, email; địa chỉ chỉ giữ tỉnh thành; tài khoản cá nhân giữ 4 số cuối; không đưa văn bản tự do vào AI); đăng nhập và phân quyền theo cửa hàng | Must | P0 | Đề bài (bảo vệ dữ liệu người mua); Luật 91/2025/QH15 | Quét prompt, log: 0 trường dữ liệu cá nhân (KPI-05); cửa hàng A truy cập B bị từ chối |
| BR-31 | Ngưỡng duyệt, ân hạn, SLA, biểu phí, mốc đổi phí, trọng số chấm kênh, ngưỡng xếp hạng nằm trong cấu hình, không gắn cứng theo mã đơn | Must | P0 | Khả năng đáp ứng thay đổi yêu cầu; ND-04 | Đổi ngưỡng 1.000.000đ trong cấu hình thì số cấp duyệt đổi, không sửa mã nguồn |
| BR-32 | Phạm vi tầm nhìn: F-15 đến F-20 và F-25 (mục 6) | Won't | P2, Future | Mục 6 | Không phát triển trong Vòng 2 |

## 8. Use case và User story

### 8.1 Actor và sơ đồ use case

| Actor | Vai trò | Use case |
|---|---|---|
| Chủ shop / chủ hộ | Người dùng chính, bật đồng ý, xác nhận đóng hồ sơ | UC-02 đến UC-06, UC-09 đến UC-14 |
| Kế toán (người gửi duyệt) | Nạp dữ liệu, điều tra, gửi duyệt, theo dõi hồ sơ | UC-01 đến UC-07, UC-09, UC-13, UC-14 |
| Người duyệt cấp 1, cấp 2 | Duyệt có tên; cấp 2 khác cấp 1 và khác người gửi | UC-08 |
| Bộ luật đối soát | Tính tiền, ngày, phân loại, xếp ưu tiên, chấm điểm kênh | UC-03, UC-04, UC-10 |
| Agent AI | Giải thích, soạn nháp, tóm tắt; không có quyền ghi | UC-05, UC-07, UC-RM-02 |
| Bên thứ ba (giả lập) | Nhận yêu cầu đối soát, hoàn tiền, nộp tiền | UC-07, UC-09 |
| RM VPBank | Xem cửa hàng đã đồng ý; đề xuất hoặc tiếp nhận kết nối tư vấn (P1) | UC-RM-01 đến UC-RM-03 |
| Tuân thủ / pháp chế | Xem nhật ký, đồng ý | UC-15 |

Sơ đồ use case theo các actor trên nằm trong tài liệu sơ đồ đi kèm.

### 8.2 Danh sách use case

| Mã | Use case | Actor chính | Mô tả ngắn | BR |
|---|---|---|---|---|
| UC-01 | Nạp và kiểm tra dữ liệu | Kế toán | Nạp CSV theo mẫu, báo dòng lỗi, thiếu, trùng; nạp lại không cộng đúp | BR-28 |
| UC-02 | Xem tổng quan, chỉ số và bản đồ tiền | Chủ shop | Mở SC-1: chỉ số theo kênh, tiền theo bên giữ, việc cần làm | BR-01, BR-02 |
| UC-03 | Xem dự báo tiền về | Chủ shop, kế toán | Số thực nhận và ngày tiền về dự kiến từng đơn; lịch tổng hợp theo ngày, tuần (P1) | BR-07, BR-08, BR-09 |
| UC-04 | Xem danh sách đơn lệch | Chủ shop, kế toán | Mở SC-2, lọc theo trạng thái, kênh, bên giữ tiền | BR-01, BR-14 |
| UC-05 | Điều tra một đơn | Kế toán | Mở SC-3: dòng gốc, công thức, bằng chứng, nguyên nhân; AI giải thích | BR-05, BR-11, BR-17 |
| UC-06 | Xử lý đơn còn trong hạn | Chủ shop, kế toán | Hiện "Chưa tới hạn, không đòi", khóa khiếu nại, người có tên xác nhận chờ | BR-19 |
| UC-07 | Lập đề xuất và gửi duyệt | Kế toán | Chọn nháp do hệ thống và AI soạn, gửi duyệt; hệ thống xác định số cấp | BR-15, BR-17, BR-18, BR-20 |
| UC-08 | Duyệt một hoặc hai cấp | Người duyệt 1, 2 | Mở SC-4, duyệt hoặc từ chối; cấp 2 khi trên 1.000.000đ hoặc có sửa sổ | BR-21 |
| UC-09 | Theo dõi đến khi đóng | Chủ shop, kế toán | Hồ sơ đi qua Đã gửi, Đang theo dõi, Chờ xác nhận đóng; người có thẩm quyền đóng | BR-16 |
| UC-10 | Xem khuyến nghị kênh và phương án VPBank | Chủ shop, kế toán | Mở SC-5: điểm từng kênh, kết luận giữ, đổi, thêm, bỏ; VPBank alternative khi đủ điều kiện | BR-23, BR-24, BR-25 |
| UC-11 | Ghi nhận và thu hồi đồng ý | Chủ shop | Bật hoặc tắt đồng ý theo mục đích tại SC-6 | BR-29 |
| UC-12 | Xem sức khỏe dòng tiền và gửi bản tóm tắt cho VPBank (P1) | Chủ shop | CS1–CS5, xếp hạng kèm lý do; xem trước và gửi khi đã đồng ý | BR-12, BR-13 |
| UC-13 | Tạo báo cáo đối soát theo kỳ | Chủ shop, kế toán | Chọn kỳ; tổng quan, vấn đề còn tồn, việc đã xử lý | BR-06 |
| UC-14 | Theo dõi theo ngày đánh giá (P1) | Chủ shop, kế toán | Chọn mốc ngày hoặc nạp sao kê bổ sung; so trạng thái trước và sau | BR-10 |
| UC-15 | Xem nhật ký kiểm toán | Tuân thủ, kế toán | Ai làm gì, lúc nào, dòng gốc, phiên bản luật | BR-22 |
| UC-16 | Đăng nhập, phân quyền theo cửa hàng, che dữ liệu | Hệ thống | Danh tính lấy từ phiên; che dữ liệu người mua trước AI, log, video | BR-30, BR-31 |
| UC-RM-01 | RM xem cửa hàng đã đồng ý và sức khỏe dòng tiền (P1) | RM | SC-7: chỉ cửa hàng được phân công và đã đồng ý; chỉ số tổng hợp | BR-26 |
| UC-RM-02 | RM xem tóm tắt AI và gợi ý sản phẩm VPBank (P1) | RM, Agent AI | Tóm tắt ba ý; gợi ý bằng RAG kèm nguồn và chỉ số kích hoạt | BR-26 |
| UC-RM-03 | Kết nối nhu cầu tư vấn (P1) | Chủ shop, RM | Ghi yêu cầu, trạng thái, nhật ký; thông báo là mô phỏng | BR-27 |

### 8.3 User story và tiêu chí nghiệm thu

Mẫu "Là … tôi muốn … để …"; tiêu chí theo Cho trước – Khi – Thì. Chỉ viết cho tính năng P0 và RM. Số liệu demo là kết quả mong đợi theo luật, kiểm khi chạy.

**US-01** (UC-01). Là kế toán, tôi muốn nạp file và biết dòng nào lỗi hoặc trùng, để không phải dò thủ công.
- Cho trước file CSV đúng mẫu có 3 dòng lỗi cố ý; Khi tôi nạp; Thì hệ thống báo đúng 3 dòng kèm lý do và vẫn xử lý các dòng hợp lệ.
- Cho trước file đã nạp; Khi tôi nạp lại; Thì không có bản ghi, cảnh báo hay số tiền nào bị cộng đúp.

**US-02** (UC-03). Là kế toán, tôi muốn biết mỗi đơn phải nhận bao nhiêu và ngày tiền về dự kiến, để biết đơn nào quá hạn.
- Cho trước ORD-00047 (đặt 02/09/2026, COD qua J&T thu 436.000đ, hợp đồng 1,5% + 11.000đ, SLA 7 ngày làm việc); Khi chạy đối soát tại ngày chốt 02/12/2026; Thì số cần đòi là 418.460đ, ngày dự kiến 14/09/2026 và đơn quá hạn.
- Cho trước đơn đặt vào ngày nghỉ hoặc sau giờ chốt của hợp đồng; Khi tính ngày dự kiến; Thì ngày bắt đầu là ngày làm việc kế tiếp.

**US-03** (UC-02). Là chủ shop, tôi muốn thấy tiền đang nằm ở bên nào, bao nhiêu, hạn khi nào, để biết nên nhắc ai.
- Cho trước MCH-018 sau đối soát; Khi tôi mở màn tổng quan; Thì thấy chỉ số theo kênh và tổng tiền theo từng bên giữ kèm hạn, tách trong hạn với quá hạn.
- Cho trước bản đồ tiền; Khi đối chiếu với kết quả đối soát; Thì tổng các bên giữ bằng tổng đang về cộng quá hạn, ORD-02186 ở nhóm trong hạn.

**US-04** (UC-04, UC-05). Là chủ shop, tôi muốn việc được xếp theo ưu tiên và có nguyên nhân dựa trên bằng chứng, để xử lý tiền của khách trước.
- Cho trước MCH-011 có ORD-00373 (hai giao dịch thành công, mỗi giao dịch 931.000đ); Khi chạy đối soát; Thì đơn được gán DUPLICATE_CAPTURE và đứng đầu danh sách.
- Cho trước hai dòng chỉ khác câu chữ mô tả hoặc thứ tự dòng; Khi chạy đối soát; Thì kết quả phân loại giống nhau.
- Cho trước sao kê có lãi, phí tài khoản và khoản chưa rõ nguồn; Khi chạy đối soát; Thì khoản phi doanh thu không vào tổng thực thu, khoản chưa rõ nguồn hiện nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại".

**US-05** (UC-06). Là kế toán, tôi muốn hệ thống nói rõ khoản COD nào chỉ đang trên đường về, để không đòi nhầm. Đây là ca "không làm gì, chờ".
- Cho trước ORD-02186, ngày đánh giá 02/12/2026, chưa có dòng tiền; Khi tôi mở đơn; Thì hiện "Chưa tới hạn, không đòi", nút khiếu nại bị khóa, ngày kiểm lại sau 03/12/2026.
- Cho trước khoản còn trong hạn cộng ân hạn; Khi hệ thống tính tiền đang rủi ro; Thì khoản đó không được tính vào.
- Cho trước khoản đang chờ; Khi tôi bấm "Xác nhận chờ đến ngày X"; Thì nhật ký ghi tên và thời điểm; không cần hai cấp duyệt vì đây là theo dõi, không thực thi gì.

**US-06** (UC-05). Là kế toán, tôi muốn có giải thích dễ hiểu và nháp kèm bằng chứng cho một đơn, để lập hồ sơ nhanh và đúng.
- Cho trước ORD-00047 đã có kết quả của luật; Khi tôi bấm giải thích và soạn nháp; Thì AI nêu đúng bên giữ tiền, số tiền, ngày, nguyên nhân; nháp gửi J&T có mã vận đơn, ngày giao, số tiền đã thu, đề nghị bảng kê; không có tên, số điện thoại người mua; trạng thái là nháp.
- Cho trước đầu ra của AI có số tiền khác giá trị luật; Khi luật kiểm lại; Thì nháp bị chặn và màn hình hiện giá trị của luật.
- Cho trước dịch vụ AI không phản hồi; Khi tôi bấm hỏi; Thì màn hình vẫn hiện số liệu của luật.

**US-07** (UC-07, UC-08). Là kế toán và người duyệt, tôi muốn gửi đề xuất đi duyệt đúng thẩm quyền, để không ai tự duyệt.
- Cho trước đề xuất đòi 418.460đ của ORD-00047, không sửa sổ; Khi gửi duyệt; Thì cần một người duyệt có tên.
- Cho trước đề xuất hoàn 931.000đ của ORD-00373 có bút toán sửa sổ, dưới 1.000.000đ; Khi gửi duyệt; Thì cần hai người duyệt khác tên, người gửi duyệt không là người duyệt thứ hai.
- Cho trước đề xuất 2.483.020đ của ORD-01646 và hộ chỉ có một tài khoản; Khi cùng tài khoản đó cố duyệt cấp 2; Thì Backend từ chối và hồ sơ dừng ở "chờ người duyệt thứ hai".

**US-08** (UC-15). Là cán bộ tuân thủ, tôi muốn AI không thể tự thực hiện và mọi hành động có dấu vết, để kiểm tra ai đã làm gì.
- Cho trước đề xuất do AI soạn; Khi xem thao tác khả dụng; Thì AI không có thao tác hoàn tiền, sửa sổ hay gửi khiếu nại.
- Cho trước các hành động trên ORD-00047; Khi mở nhật ký; Thì thấy người thực hiện, hành động, thời điểm, dòng gốc, phiên bản luật và không có chức năng sửa, xóa.

**US-09** (UC-09). Là kế toán công nợ, tôi muốn theo dõi hồ sơ đến khi tiền về và được xác nhận đóng, để khoản thiếu không biến mất.
- Cho trước hồ sơ ORD-00047 đã gửi, chưa có tiền về; Khi tôi mở danh sách theo dõi; Thì hồ sơ vẫn ở "Đang theo dõi".
- Cho trước hồ sơ đã nhận phản hồi hoặc tiền; Khi tôi cập nhật; Thì hồ sơ sang "Chờ xác nhận đóng" và chỉ người có thẩm quyền mới chuyển được sang "Đã đóng".
- Cho trước hồ sơ tranh chấp thẻ đã nhập hạn phản hồi; Khi tôi mở danh sách; Thì thấy đếm ngược và hồ sơ xếp theo hạn.

**US-10** (UC-10). Là chủ shop, tôi muốn biết nên giữ, đổi, thêm hay bỏ kênh nào và vì sao, để chọn kênh phù hợp.
- Cho trước khuyến nghị kênh web của MCH-018 có lựa chọn hàng đầu không phải VPBank; Khi mở phương án VPBank; Thì thấy EcomPay với phí thẻ ghi nợ nội địa 0,7% + 1.500đ/giao dịch (biểu phí hiệu lực 01/08/2026, chưa VAT), so với lựa chọn hàng đầu và điều làm nó tốt hơn.
- Cho trước một đơn COD hoặc sàn của MCH-011 cần khiếu nại; Khi xem đề xuất cấp đơn; Thì không hiện phương án VPBank, chỉ ghi ngân hàng hỗ trợ bằng chứng.
- Cho trước một tiêu chí hoặc mức phí VPBank chưa có nguồn; Khi hệ thống chấm điểm hoặc trả lời; Thì ghi "chưa đủ bằng chứng" hoặc "Cần VPBank xác nhận", không tự đoán.

**US-11** (UC-11). Là chủ shop, tôi muốn bật hoặc thu hồi đồng ý theo mục đích, để chỉ chia sẻ khi tôi cho phép.
- Cho trước cửa hàng mới; Khi tôi chưa thao tác; Thì mọi mục đích đồng ý đang tắt.
- Cho trước đồng ý đang bật; Khi tôi thu hồi; Thì mọi lần chia sẻ mới bị Backend chặn và thay đổi được ghi nhật ký.

**US-12** (UC-16). Là người mua, tôi muốn tên và số điện thoại không bị lộ, và chủ shop chỉ thấy dữ liệu cửa hàng mình.
- Cho trước đơn có tên và số điện thoại người mua; Khi dữ liệu đưa vào AI hoặc ghi log; Thì hai trường này đã được che.
- Cho trước tài khoản của MCH-018; Khi truy cập dữ liệu MCH-011, hoặc gửi kèm vai trò tự khai; Thì Backend từ chối và dùng danh tính từ phiên đăng nhập.

**US-13** (UC-13). Là chủ shop, tôi muốn có báo cáo đối soát theo kỳ, để báo cáo cho đối tác hoặc kế toán.
- Cho trước kỳ đã chọn; Khi tạo báo cáo; Thì có tổng quan, vấn đề còn tồn, việc đã xử lý, số trùng màn tổng quan cùng kỳ.
- Cho trước dịch vụ AI lỗi; Khi tạo báo cáo; Thì báo cáo vẫn đủ số liệu, chỉ thiếu phần tóm tắt.

**US-RM-01** (UC-RM-01). Là RM, tôi muốn chỉ thấy cửa hàng tôi phụ trách và đã đồng ý, cùng sức khỏe dòng tiền của họ, để tư vấn đúng người đúng phạm vi.
- Cho trước RM phụ trách cửa hàng A và B, chỉ A đã đồng ý; Khi mở bảng điều khiển; Thì chỉ thấy A.
- Cho trước A thu hồi đồng ý; Khi RM tải lại; Thì A biến khỏi danh sách và Backend từ chối mọi yêu cầu dữ liệu của A.
- Cho trước A đã đồng ý; Khi RM mở chi tiết; Thì thấy CS1–CS5 và xếp hạng kèm lý do, không có giao dịch chi tiết hay dữ liệu cá nhân người mua.

**US-RM-02** (UC-RM-02). Là RM, tôi muốn có tóm tắt ba ý và gợi ý sản phẩm VPBank có nguồn, để tư vấn nhanh mà không bịa phí.
- Cho trước chỉ số đã tính của một cửa hàng; Khi xem tóm tắt AI; Thì có ba ý (đang có chuyện gì, vì sao đáng quan tâm, nên xử lý gì trước), không chứa số ngoài chỉ số.
- Cho trước gợi ý sản phẩm; Khi mở gợi ý; Thì có trích nguồn tài liệu VPBank còn hiệu lực, phí lấy từ Backend; câu hỏi ngoài tài liệu trả lời "chưa có thông tin".

**US-RM-03** (UC-RM-03). Là chủ shop hoặc RM, tôi muốn ghi nhận yêu cầu kết nối tư vấn và theo dõi trạng thái, để việc liên hệ không bị bỏ sót.
- Cho trước chủ shop đã bật đồng ý; Khi gửi yêu cầu tư vấn; Thì có trạng thái "đã gửi" và nhật ký; RM tiếp nhận thì trạng thái đổi theo.
- Cho trước đồng ý đang tắt; Khi gửi yêu cầu; Thì Backend chặn, và yêu cầu không chứa đề xuất số tiền vay hay điểm tín dụng.

### 8.4 Gắn 4 tình huống demo

Số liệu từ bộ dữ liệu của Ban tổ chức; ngày chốt hết 02/12/2026 (P-01). Đây là kết quả mong đợi theo luật, không thay thế kết quả chạy thực tế.

| Tình huống | Đơn · cửa hàng | Story | Kết quả mong đợi | Hành động · người duyệt |
|---|---|---|---|---|
| 1. Tiền đang rủi ro | ORD-00047 · MCH-018 | US-02, US-06, US-07 | COD qua J&T thu 436.000đ, phí hãng 17.540đ; ngày dự kiến 14/09/2026, quá hạn từ 16/09/2026; số cần đòi 418.460đ; COD_NOT_REMITTED; giao carrier_ops | Soạn yêu cầu đối soát gửi J&T; 1 người duyệt (dưới 1.000.000đ, không sửa sổ) |
| 2. Tiền của khách | ORD-00373 · MCH-011 | US-04, US-07 | Hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ, cách nhau 3 phút ngày 14/09/2026; DUPLICATE_CAPTURE; cửa hàng giữ thừa 922.807đ sau phí; ưu tiên 1 | Đề xuất hoàn 931.000đ cho khách; payment_ops lập; 2 người duyệt vì có bút toán sửa sổ |
| 3. Không làm gì, chờ | ORD-02186 · MCH-018 | US-05 | COD qua GHTK thu 134.000đ, phí hãng 13.010đ, 120.990đ đang về; ngày dự kiến 02/12/2026, ân hạn đến hết 03/12/2026; IN_TRANSIT; nhãn "Chưa tới hạn, không đòi" | Không đòi, không khiếu nại; một người có tên xác nhận chờ. Ngày đánh giá sau 03/12/2026 mà chưa có tiền thì chuyển Quá hạn (mô phỏng) |
| 4. Tự chọn: hộ kinh doanh (ca kiểm thử hai người duyệt, thuộc lộ trình) | ORD-01646 · MCH-030 | US-07 | COD qua J&T thu 2.532.000đ, phí hãng 48.980đ; ngày dự kiến 11/11/2026; quá hạn; số cần đòi 2.483.020đ; COD_NOT_REMITTED | Trên 1.000.000đ nên 2 người duyệt; chưa đủ hai tài khoản khác tên thì dừng ở "chờ người duyệt thứ hai" |

## 9. Phương pháp đối soát và vai trò của AI

### 9.1 Thứ tự đối chiếu

Đơn → thanh toán, hoàn tiền, vận đơn COD → đợt quyết toán → sao kê ngân hàng → sổ cái và sổ phải thu. Ở mỗi bước so số thực tế với số kỳ vọng theo hợp đồng (mục 10.1) và ghi dòng dữ liệu gốc làm bằng chứng.

### 9.2 Nối khóa

- bank_reference nối với end_to_end_id; provider_txn_id nối giao dịch của cổng, sàn với đợt quyết toán.
- channel_order_ref nối đơn với bản ghi của kênh, đã bỏ khoảng trắng đầu và cuối.
- Khi mã đơn hai bên lệch nhau thì tin mã phía cổng (provider_txn_id).

### 9.3 Phân loại

Chênh lệch chia thành chậm, mất, thừa, lỗi ghi sổ, còn trong hạn; ánh xạ sang loss_stage (giai đoạn mất tiền) và bộ 22 mã nguyên nhân của Ban tổ chức (mục 10.4). Chênh lệch còn lại sau dung sai P-06 được đưa ra kiểm tra kèm bằng chứng, không tự kết luận thất thoát.

### 9.4 Gán nguyên nhân chỉ bằng bằng chứng đối soát

Dựa vào loại dòng, mốc thời gian, số tiền và mã giao dịch của nhà cung cấp. Không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng.

### 9.5 Phân vai luật và AI

- **Luật làm:** tính tiền, tính ngày, so khớp, xếp ưu tiên, tính chỉ số, chấm điểm kênh, xác định số cấp duyệt.
- **AI làm:** giải thích dễ hiểu; xử lý ca mơ hồ có nhiều nguyên nhân khả dĩ (đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy); soạn hồ sơ khiếu nại kèm bằng chứng; tóm tắt cho chủ shop và RM; tư vấn dịch vụ VPBank bằng RAG (truy xuất tài liệu VPBank còn hiệu lực, có trích nguồn).
- **Không bao giờ:** duyệt, hoàn tiền, sửa sổ, gửi khiếu nại. AI chỉ có ba luồng cố định (BR-18); kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật để không gọi lại khi dữ liệu không đổi.

### 9.6 Khi AI sai hoặc có hại

1. Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra của AI; lệch thì chặn.
2. AI không được sửa số; chỉ luật quyết định số.
3. Mỗi giải thích kèm bằng chứng và độ tin cậy do luật tính (Cao, Vừa, Thấp); thiếu bằng chứng thì nói thiếu.
4. AI không có quyền ghi; người duyệt quyết định cuối; AI không phản hồi thì màn hình vẫn hiện số liệu của luật.
5. Giới hạn: DOSANA không chấm điểm tín dụng và không đề xuất số tiền vay; chỉ số sức khỏe dòng tiền không thay thế thẩm định của ngân hàng.

### 9.7 Tiền không phải doanh thu

- Tách lãi, phí tài khoản, góp vốn, tiền chủ tự nạp và dòng điều chỉnh không gắn đơn khỏi doanh thu bán hàng.
- Chuyển khoản chưa rõ nguồn được ghi nhận và phân loại, không loại bỏ. Cửa hàng chỉ thấy nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại"; cờ tín hiệu cần rà soát tuân thủ chỉ ghi nhật ký nội bộ và hiện cho vai trò tuân thủ (GA-18).

## 10. Quy tắc nghiệp vụ và tham số

### 10.1 Công thức (theo Phụ lục A của đề bài, viết lại dễ hiểu)

- **Ngày tiền về dự kiến:** lấy ngày giao dịch; nếu trùng hoặc sau giờ chốt của hợp đồng (cutoff_hour) hoặc không phải ngày làm việc thì dời sang ngày làm việc kế tiếp; rồi cộng số ngày làm việc theo SLA. Với COD, bắt đầu từ ngày đặt hàng, SLA 7 ngày làm việc.
- **Quá hạn:** ngày chốt muộn hơn ngày dự kiến cộng 1 ngày làm việc ân hạn (so theo ngày).
- **Số thực nhận theo hợp đồng** = cơ sở người bán + trợ giá của sàn + phí vận chuyển khách trả − phí xử lý − hoa hồng − khấu trừ khi trả tiền − phí vận chuyển người bán chịu. Cơ sở người bán = giá niêm yết − giảm giá do người bán chịu. Phí xử lý = tỷ lệ phí × số tiền khách trả + phí cố định; hoa hồng và khấu trừ tính trên cơ sở người bán; mọi khoản làm tròn đến đồng. Khấu trừ 1,5% của hộ trên sàn là điều khoản giả lập, không phải thuế suất theo luật.
- **COD:** số cần đòi = tiền hãng đã thu − phí hãng (phí hãng = tỷ lệ × tiền thu + phí cố định).
- **Thẻ:** dùng đường nội địa hoặc quốc tế có mức phí khớp với phí thực tế đã bị tính; không có thì dùng nội địa.

**Ví dụ (ORD-00047, dữ liệu của Ban tổ chức).** Đơn COD qua J&T, đặt ngày 02/09/2026 (ngày nghỉ nên tính từ ngày làm việc kế tiếp 03/09), hãng thu 436.000đ, hợp đồng phí 1,5% + 11.000đ, SLA 7 ngày làm việc. Ngày dự kiến: đếm 7 ngày làm việc từ 03/09 được 14/09/2026. Ân hạn đến hết 15/09, quá hạn từ 16/09. Phí hãng = 436.000 × 1,5% + 11.000 = 17.540đ. Số cần đòi = 436.000 − 17.540 = 418.460đ.

### 10.2 Bảng tham số

Mọi tham số nằm trong cấu hình, có phiên bản.

| Mã | Tham số | Giá trị | Lý do hoặc nguồn |
|---|---|---|---|
| P-01 | Ngày chốt | 02/12/2026 23:59:59 (giờ Việt Nam) | Phụ lục A của đề bài |
| P-02 | Ngày làm việc | Thứ Hai đến thứ Sáu, nghỉ 02/09/2026 | Lịch giả lập của đề bài; triển khai thật dùng lịch nghỉ lễ chính thức |
| P-03 | Ân hạn | 1 ngày làm việc | Phụ lục A của đề bài |
| P-04 | SLA (ngày làm việc) / giờ chốt theo nhà cung cấp | COD qua GHN, GHTK, J&T 7 / 17h; Shopee 2 / 17h; TikTok Shop 3 / 17h; Lazada 2 / 17h; OnePay (thẻ) 2 / 17h; MoMo, ZaloPay (ví), VNPAY (QR cổng), VietQR 1 / 17h; chuyển khoản ngân hàng 0 / 15h; tiền mặt 0 / 24h; ShopeeFood 1 / 17h; GrabFood 7 / 17h | Bảng sla_policies của Ban tổ chức; triển khai thật dùng chu kỳ trả tiền theo hợp đồng từng bên |
| P-05 | Ngưỡng cần người duyệt thứ hai | Trên 1.000.000đ hoặc có thay đổi sổ sách | Đề bài mục 6.4 |
| P-06 | Sai số cho phép khi so tiền | 0đ sau làm tròn cùng cơ sở tính | Phụ lục A của đề bài làm tròn đến đồng |
| P-07 | Nhóm tuổi nợ | 0–7 / 8–30 / trên 30 ngày | Giả định của nhóm |
| P-08 | Mốc đổi phí MoMo | 110 bps lên 150 bps từ 15/10/2026 | Hợp đồng giả lập; minh họa luật theo ngày hiệu lực |
| P-09 | Hạn phản hồi tranh chấp thẻ; thời hạn khiếu nại, tra soát | Hạn tranh chấp thẻ do người xử lý nhập theo thông báo của ngân hàng nhận thanh toán hoặc mạng thẻ; hệ thống đếm ngược. Tham khảo: ít nhất 60 ngày yêu cầu tra soát, bên nhận trả lời trong 4 ngày làm việc (TT 15/2024/TT-NHNN, S-19) | Quy tắc từng mạng thẻ chưa xác nhận (GA-05) |
| P-10 | Ngưỡng xếp hạng sức khỏe dòng tiền | CS2 (thực thu ÷ phải nhận đã đến hạn): Ổn định từ 98%, Cần theo dõi 95% đến dưới 98%, Cần xử lý dưới 95%. CS3a (đơn thu thừa): 0% là Ổn định, trên 0% là Cần xử lý. CS3b (sai lệch khác): đến 2% Ổn định, trên 2% đến 5% Cần theo dõi, trên 5% Cần xử lý | Do nhóm đề xuất, VPBank điều chỉnh (GA-09). Ví dụ: phải nhận 100 triệu, thu 96,8 triệu thì CS2 = 96,8%, mức Cần theo dõi |
| P-11 | Biểu phí VPBank | Hiệu lực 01/08/2026, chưa VAT: MerchantQR VietQR Pay 0,3%, VietQR Global 0,6%; thẻ ghi nợ nội địa 0,7%; thanh toán trực tuyến thẻ nội địa 0,7% + 1.500đ/giao dịch; thuê SmartPOS 200.000đ/tháng (miễn từ 60 triệu đồng/tháng qua máy), SoftPOS 50.000đ/tháng (miễn từ 100 triệu đồng/tháng) | VPBank (S-20); thời gian tiền về chưa công bố (GA-06) |
| P-12 | Quy tắc duyệt | 1 người duyệt có tên; thêm người duyệt thứ hai khác tên khi vượt P-05; người sửa nội dung không duyệt đề xuất đó; người gửi duyệt không là người duyệt thứ hai; không ai duyệt cả hai cấp | Đề bài mục 6.4; cấu hình được |
| P-13 | Trọng số chấm kênh (tổng 100) | Phí so với hợp đồng 15; phí hiệu dụng tuyệt đối 15; tốc độ tiền về 20; tỷ lệ khớp 20; tiền đang rủi ro 15; tuổi nợ 5; mức phụ thuộc bên thứ ba 10 | Phương pháp của nhóm (GA-17) |
| P-14 | Chênh lệch điểm tối thiểu để đề xuất đổi kênh | 10 điểm trên thang 100 | Tránh đổi kênh vì chênh lệch nhỏ |
| P-15 | Tham số mô hình tài chính mặc định của đề | 3 năm sau vận hành; chiết khấu 12%/năm; 1.760 giờ/FTE-năm; tỷ lệ áp dụng năm 1/2/3 là 20%/50%/80%; đối soát hiện nay khoảng 6 giờ/cửa hàng/tuần | Phụ lục B của đề bài |
| P-16 | Tham số nhóm bổ sung cho mô hình tài chính | Xem Phụ lục B | Giả định (GA-01 đến GA-04) |
| P-17 | Cửa sổ ghép chuyển khoản không mã đơn | Từ 1 ngày làm việc trước đến 3 ngày làm việc sau ngày thu dự kiến; số tiền khớp tuyệt đối; từ 2 ứng viên trở lên thì không tự ghép; tên người chuyển chỉ là tín hiệu phụ | Phương pháp của nhóm |
| P-18 | Nhận diện tiền chủ tự nạp | Khoản vào từ tài khoản đối ứng thuộc danh sách chủ cửa hàng đã khai; không dựa vào chữ trong nội dung chuyển khoản | Phương pháp của nhóm |

### 10.3 Quy tắc ưu tiên (QT)

| Mã | Quy tắc |
|---|---|
| QT-01 | Tiền của khách xử lý trước (thu hai lần, đơn hủy chưa hoàn) |
| QT-02 | Khoản có hạn chót (khiếu nại, phản hồi tranh chấp thẻ) xếp ngay sau |
| QT-03 | Tiền đang rủi ro, xếp theo số tiền và tuổi nợ |
| QT-04 | Lỗi sổ (không mất tiền, chỉ sai đối ứng hoặc sai sổ) |
| QT-05 | IN_TRANSIT và NONE: không làm gì, theo dõi |

Thuật toán xếp: bậc QT (1 đến 5) → hạn chót gần nhất → tuổi nợ giảm dần → số tiền giảm dần → mã đơn (chỉ để ổn định thứ tự).

### 10.4 Bảng quyết định theo 22 mã nguyên nhân

Lấy từ bộ mã của Ban tổ chức (root_causes.csv): loss_stage, đội xử lý và hành động mặc định. Đội: carrier_ops làm việc với hãng vận chuyển; payment_ops thanh toán; marketplace_ops sàn; merchant_finance tài chính cửa hàng; bank_recon đối chiếu ngân hàng; store_ops vận hành cửa hàng.

| QT | Mã (loss_stage) | Hành động (gửi cho) | Đội xử lý | Sửa sổ | Người duyệt |
|---|---|---|---|---|---|
| QT-05 | NONE (none) | Khớp; không mở hồ sơ | – | Không | 0 |
| QT-05 | IN_TRANSIT (in_transit) | Theo dõi, chưa truy thu; một người có tên xác nhận "chờ đến ngày X" | – | Không | 0 duyệt; 1 người xác nhận chờ |
| QT-01 | DUPLICATE_CAPTURE (excess) | Hoàn hoặc hủy một giao dịch, hạch toán khoản phải trả (cổng thanh toán) | payment_ops | Có | 2 |
| QT-01 | CANCEL_NOT_REFUNDED (excess) | Hoàn tiền cho khách; phí cổng có thể không được trả lại (cổng thanh toán) | merchant_finance | Có | 2 |
| QT-03 | COD_NOT_REMITTED (at_risk) | Đối soát vận đơn, yêu cầu bảng kê nộp tiền; số truy là tiền COD sau phí hãng (hãng vận chuyển) | carrier_ops | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SETTLEMENT_LATE (at_risk) | Mở tra soát, theo dõi đến khi tiền về hoặc có biên bản nợ (nhà cung cấp) | payment_ops | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PROVIDER_HOLD (at_risk) | Bổ sung chứng từ theo lý do giữ tiền, theo dõi ngày nhả (nhà cung cấp) | payment_ops | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PAYOUT_NETTING (at_risk) | Khiếu nại kèm mốc giờ giao hàng, yêu cầu hoàn phạt (sàn) | marketplace_ops | Không (có nếu ghi nhận chi phí khi bị từ chối) | 1; 2 nếu vượt P-05 hoặc sửa sổ |
| QT-03 | FEE_OVERCHARGE (at_risk) | Tách phần phí đúng hợp đồng và phần vượt; khiếu nại phần vượt | payment_ops | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SHIPPING_OMITTED (at_risk) | Yêu cầu trả bổ sung đúng phí vận chuyển đã thu | payment_ops | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PARTIAL_PAYMENT (at_risk) | Công nợ khách: thu nốt phần thiếu, hoặc xuất điều chỉnh nếu chấp nhận giảm giá | merchant_finance | Có nếu điều chỉnh | 1; 2 nếu điều chỉnh sổ hoặc vượt P-05 |
| QT-03 | FALSE_PAYMENT_SUCCESS (at_risk) | Đối chiếu nhật ký máy với cổng; thu lại khách hoặc ghi nhận thất thoát | payment_ops | Có nếu ghi nhận thất thoát | 1; 2 nếu ghi nhận thất thoát hoặc vượt P-05 |
| QT-02 | CHARGEBACK (realized) | Lập hồ sơ giao hàng và hóa đơn, khiếu nại trong hạn phản hồi, dự phòng số tiền đã bị trừ (ngân hàng nhận thanh toán, mạng thẻ) | payment_ops | Có (dự phòng) | 2 |
| QT-04 | TRANSFER_UNMATCHED (unapplied) | Khớp theo số tiền, thời điểm, tên người chuyển (P-17); cấn công nợ; không thu khách lần hai | bank_recon | Có | 2 |
| QT-04 | ORDER_MAPPING_ERROR (allocation) | Sửa liên kết theo mã tham chiếu của cổng, mở lại công nợ đúng đơn chưa được trả | payment_ops | Có | 2 |
| QT-04 | FEE_NOT_ACCRUED (accounting) | Hạch toán phí theo đợt quyết toán, cấn công nợ; không khiếu nại | merchant_finance | Có | 2 |
| QT-04 | COMMISSION_NOT_ACCRUED (accounting) | Hạch toán hoa hồng theo dòng quyết toán, đóng công nợ | merchant_finance | Có | 2 |
| QT-04 | WITHHOLDING_NOT_ACCRUED (accounting) | Hạch toán khoản khấu trừ theo dòng quyết toán (biểu trong dữ liệu là giả lập) | merchant_finance | Có | 2 |
| QT-04 | PLATFORM_SUBSIDY_MISSING (accounting) | Ghi nhận doanh thu trợ giá sàn, kết chuyển khoản thừa | merchant_finance | Có | 2 |
| QT-04 | REFUND_NOT_SYNCED (accounting) | Ghi nhận hoàn tiền, giảm doanh thu và VAT, đối chiếu phần phí không được hoàn | merchant_finance | Có | 2 |
| QT-04 | STALE_FEE_SCHEDULE (accounting) | Cập nhật biểu phí nội bộ từ 15/10/2026, hạch toán phần chênh; không khiếu nại MoMo | merchant_finance | Có | 2 |
| Ngoài đối soát sâu | CASH_DRAWER_SHORT (realized) | Truy ca thu ngân, bồi hoàn hoặc ghi nhận thiếu quỹ; trong MVP chỉ hiện chênh két, nhãn "chưa đối soát" | store_ops | Không (trong MVP) | 0 trong MVP |

### 10.5 Ma trận phê duyệt (maker-checker)

| Hành động | Người duyệt cấp 1 | Người duyệt cấp 2 |
|---|---|---|
| Đòi tiền, khiếu nại, hoàn tiền từ 1.000.000đ trở xuống, không sửa sổ | Có | Không |
| Trên 1.000.000đ | Có | Có; khác cấp 1, khác người gửi duyệt |
| Có thay đổi sổ sách (mọi mức tiền), gồm xóa nợ | Có | Có |
| "Chờ" với khoản IN_TRANSIT | Một người có tên xác nhận, ghi nhật ký | Không |
| Gửi bản tóm tắt cho VPBank | Chủ shop bật đồng ý và bấm gửi | Không |

Người lập khác người duyệt; ngưỡng và số cấp là cấu hình (P-05, P-12).

### 10.6 Lưu vết

Mỗi phát hiện và mỗi hành động gắn dòng dữ liệu gốc, người duyệt, thời điểm và phiên bản luật; nhật ký chỉ ghi thêm. Quyết định "không làm gì, chờ" cũng được ghi.

### 10.7 Bảo vệ dữ liệu

- Cửa hàng là chủ dữ liệu của mình; DOSANA xử lý theo ủy quyền; VPBank và RM chỉ nhận dữ liệu khi cửa hàng đồng ý theo mục đích. RM chỉ thấy cửa hàng đã đồng ý, không mặc định thấy khách hiện hữu của VPBank.
- Che hoặc không đưa vào AI: tên và số điện thoại người mua (kể cả tên viết hoa không dấu), email, tên và số tài khoản cá nhân (giữ 4 số cuối), địa chỉ (chỉ giữ tỉnh thành), mọi văn bản tự do (mô tả, ghi chú, lý do); chỉ đưa mã nguyên nhân, số liệu và mã tham chiếu. Áp dụng cho prompt, log, màn hình, video, hồ sơ gửi bên thứ ba.
- Thu hồi đồng ý: chặn lần gửi mới, ẩn cửa hàng khỏi RM ngay, vô hiệu hóa kết quả AI đã lưu cho RM. Việc VPBank hủy bản tóm tắt đã nhận cần VPBank xác nhận (GA-14).
- Phân quyền theo cửa hàng; tối thiểu hóa dữ liệu khi gửi bên thứ ba.

## 11. Đề xuất kênh thu tiền và phương án VPBank

### 11.1 Phương pháp chấm kênh

Với mỗi merchant, luật chấm điểm từng kênh và từng nhà cung cấp đang dùng, so với phương án thay thế có bằng chứng, rồi kết luận một trong bốn loại: giữ, đổi nhà cung cấp, thêm kênh, bỏ kênh. AI chỉ giải thích.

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
| COD · hãng vận chuyển | Khiếu nại cấp đơn: ngân hàng chỉ hỗ trợ bằng chứng | CASA nếu hãng trả COD về tài khoản VPBank; dữ liệu khoản phải thu khi cửa hàng đồng ý | Giả định (GA-04) |
| Sàn · sàn | Khiếu nại cấp đơn: chỉ hỗ trợ bằng chứng; doanh thu thu qua kênh khác của cửa hàng vẫn xét EcomPay, MerchantQR, POS | CASA nếu tài khoản rút tiền sàn ở VPBank; dữ liệu | Ghi chú nghiệp vụ của đề bài |
| Cổng web (thẻ, ví, QR) · cổng thanh toán | EcomPay | Phí thẻ nội địa 0,7% + 1.500đ/giao dịch; thẻ quốc tế phát hành trong nước 1,4–2,2%, ở nước ngoài 3,5–3,8%; CASA | S-20; phí ví và thời gian tiền về chưa công bố (GA-06) |
| Chuyển khoản, VietQR · ngân hàng | MerchantQR (QR động theo đơn) | Phí 0,3% (VietQR Pay), 0,6% (VietQR Global); CASA; QR động giúp tự đối soát | S-20; ưu đãi 0% đã hết hạn 26/11/2026 (S-21) |
| Tại quầy · đơn vị chấp nhận thẻ | POS, SmartPOS, SoftPOS, MerchantQR | Thẻ ghi nợ nội địa 0,7%; thuê SmartPOS 200.000đ/tháng, SoftPOS 50.000đ/tháng (có miễn theo doanh số); VPBank là bên chấp nhận thẻ, tự xử lý tranh chấp | S-20 |
| Cho vay · – | Cho vay theo doanh thu đã xác minh | Lãi vay; cần đồng ý của cửa hàng | Lộ trình, không thuộc MVP |

### 11.3 Điều kiện hiển thị và quy tắc về phí

- Hiển thị VPBank alternative khi khuyến nghị kênh của merchant nêu dịch vụ không phải của VPBank, hoặc giữ cấu hình không phải VPBank. Không hiển thị cho hành động cấp đơn như khiếu nại, hoàn tiền.
- Khi hiển thị: dịch vụ VPBank gần nhất, so với lựa chọn hàng đầu, và điều gì tốt hơn (ví dụ tiền về tài khoản VPBank thì đọc sao kê trực tiếp và tự khớp đơn). Ghép: EcomPay cho thẻ, ví, QR cổng trên web; MerchantQR cho VietQR và chuyển khoản; POS, SmartPOS, SoftPOS cho thẻ tại quầy.
- Phí VPBank chỉ lấy từ nguồn công khai có ngày; không dùng mức 0% đã hết hạn; không dùng phí trong dữ liệu giả làm phí VPBank; thời gian tiền về chưa công bố thì ghi "Cần VPBank xác nhận".
- Dịch vụ VPBank đứng đầu cần cùng mức bằng chứng như dịch vụ khác; nếu phí VPBank cao hơn thì ghi đúng như vậy. Chỉ nói "tiết kiệm phí" khi đủ biểu phí và điều kiện so sánh.

### 11.4 Khung màn hình cho 2 cửa hàng demo

Kết luận cuối do luật chấm khi chạy trên dữ liệu; dưới đây là nội dung dự kiến theo biểu phí công bố.

- **MCH-018, quầy và web:** quầy QR giữ chuyển khoản hoặc VietQR hiện tại nếu ưu tiên phí hợp đồng giả lập, MerchantQR 0,3% đáng xem khi QR động giảm công dò sao kê; quầy thẻ so với SmartPOS hoặc SoftPOS, với sản lượng thẻ thấp thì giữ phương án hiện tại; web giữ cổng hiện tại và đưa EcomPay vào so sánh.
- **MCH-011, web:** cùng cách so sánh EcomPay với cổng hiện tại; đổi khi tổng chi phí theo cơ cấu giao dịch và SLA đã xác nhận tốt hơn.
- **COD và sàn của cả hai:** giữ kênh bán; khiếu nại cấp đơn ghi "ngân hàng chỉ hỗ trợ bằng chứng".

### 11.5 CASA theo loại hình

- **Hộ kinh doanh:** có lý do pháp lý để gom tiền về một tài khoản đúng tên hộ, đã khai với cơ quan thuế (TT 25/2025/TT-NHNN, TT 18/2026/TT-BTC đã sửa bởi TT 50/2026/TT-BTC; S-14, S-15).
- **Công ty:** không có quy định tương tự. Lý do chuyển tài khoản nhận tiền về VPBank là giả định thiết kế: tiền về VPBank thì hệ thống đọc sao kê trực tiếp và đối soát hằng ngày (GA-12). Cả hai cửa hàng demo đang nhận tiền ở ngân hàng khác.

## 12. Giả định, ràng buộc và rủi ro

### 12.1 Giả định (GA)

| Mã | Giả định | Tác động nếu sai | Cách kiểm lại |
|---|---|---|---|
| GA-01 | Tệp làm việc khoảng 2.500 SME từ bốn tỷ lệ lọc 20% × 15% × 65% × 65% trên 200.000 SME; chưa có thống kê trực tiếp | Quy mô lợi ích và ROI đổi theo tệp thực | VPBank xác nhận số cửa hàng thỏa tiêu chí, đủ dữ liệu, đủ người duyệt, đồng ý tham gia |
| GA-02 | Kịch bản thấp (áp dụng 10/25/40%, CASA 15 triệu, chi phí +20%) và cao (30/65/85%, CASA 50 triệu, chi phí −10%) do nhóm đặt; giảm 50% giờ đối soát; baseline 6 giờ/tuần là mặc định của đề | Giờ tiết kiệm và NPV sai lệch | Đo giờ trước và sau ở thí điểm; VPBank cung cấp dữ liệu CASA thực |
| GA-03 | CapEx 7,5 tỷ, OpEx cố định 3 tỷ/năm, OpEx biến đổi 200.000đ/cửa hàng hoạt động/năm; chưa có báo giá | NPV đổi mạnh (PL-B) | Dự toán pilot riêng cùng VPBank |
| GA-04 | Lợi ích VPBank: CASA tăng thêm 35 triệu/cửa hàng, spread 3,5%; 3 giờ vận hành × 100.000đ; lợi ích tín dụng có điều kiện (12% chuyển đổi, dư nợ 300 triệu, biên 3,5%) | Lợi ích có thể thấp hơn hoặc bằng 0 | Đo CASA tăng thêm thực, dư nợ sau thẩm định, giờ tiết kiệm trong thí điểm |
| GA-05 | Hạn phản hồi tranh chấp thẻ theo từng mạng thẻ và thời hạn khiếu nại, tra soát của NHNN chưa xác nhận; TT 15/2024/TT-NHNN đã sửa đổi | Hạn nhắc sai | Pháp chế VPBank xác nhận; chưa có hạn thì không hiện đếm ngược |
| GA-06 | SLA, thời gian tiền về, phí ví và QR qua EcomPay, cấu hình cổng của VPBank chưa công bố | Khuyến nghị kênh thiếu tiêu chí | Hỏi VPBank; trong lúc chờ ghi "Cần VPBank xác nhận" |
| GA-07 | Cách VPBank cấp, đăng ký, thu hồi quyền người duyệt thứ hai cho hộ một chủ chưa được xác nhận | Chưa tuyển được hộ một chủ | VPBank xác nhận; trong lúc chờ hộ chỉ là ca kiểm thử |
| GA-08 | Nhúng bộ luật vào kênh số VPBank (NEOBiz) chỉ là lộ trình, cần VPBank đồng ý về kỹ thuật, pháp lý, chi phí | Sản phẩm vẫn chạy độc lập nhưng thiếu kênh phân phối | VPBank xác nhận tích hợp, đăng nhập một lần, an toàn thông tin |
| GA-09 | Ngưỡng xếp hạng sức khỏe (98%, 95%, 0%, 2%, 5%) do nhóm đề xuất, không có ngưỡng công khai | Xếp hạng không khớp thực tế | VPBank điều chỉnh qua cấu hình; chạy thử trên 40 cửa hàng |
| GA-10 | Persona là nhân vật giả định, chưa phỏng vấn người dùng thật; baseline 6 giờ/tuần chưa đo | Nhu cầu và hành vi thực có thể khác | Phỏng vấn 10–20 cửa hàng; đo giờ và tần suất lệch ở pilot |
| GA-11 | Bộ dữ liệu có đủ ngày đặt, giao, tiền về để mô phỏng theo thời gian | Mô phỏng không chạy được | Kiểm dữ liệu; thiếu thì dùng file kịch bản riêng và công bố |
| GA-12 | Công ty chuyển tài khoản nhận tiền về VPBank nếu được đối soát tự động hằng ngày | Lợi ích CASA thấp | Hỏi khi phỏng vấn; đo ở pilot |
| GA-13 | Các văn bản pháp lý đã sửa đổi (NĐ 117/2025, TT 15/2024, TT 18/2026) vẫn đúng như nêu; mẫu đồng ý đáp ứng Luật 91/2025/QH15 | Tác động pháp lý lệch; chia sẻ dữ liệu có thể không hợp lệ | Pháp chế VPBank đối chiếu văn bản hợp nhất và rà soát mẫu đồng ý |
| GA-14 | Sau khi cửa hàng thu hồi đồng ý, VPBank hủy hoặc ẩn bản tóm tắt đã nhận theo thỏa thuận chia sẻ dữ liệu | Dữ liệu đã gửi vẫn nằm ở VPBank | VPBank xác nhận điều khoản hủy, ẩn, thời hạn lưu; pháp chế rà soát |
| GA-15 | Kết nối API thật cần thỏa thuận và đồng ý của từng bên (ngân hàng, sàn, hãng, phần mềm bán hàng, ERP) | Chỉ dùng được nạp file | Thỏa thuận từng bên trước khi lên mức dữ liệu 3 |
| GA-16 | Quyết định "chờ" với IN_TRANSIT là theo dõi, không phải hành động thực thi, nên một người có tên xác nhận, không cần hai cấp | Nếu bị hiểu là hành động thì thiếu cấp duyệt | Có thể nâng lên cấp duyệt qua cấu hình P-12 |
| GA-17 | Trọng số P-13 và chênh lệch tối thiểu P-14 do nhóm đề xuất | Khuyến nghị đổi theo trọng số | Chạy độ nhạy; điều chỉnh qua cấu hình |
| GA-18 | VPBank phân công RM với cửa hàng; cờ tín hiệu tuân thủ chỉ hiện cho vai trò tuân thủ, RM chỉ xem khi quy định cho phép | RM không có danh sách; rủi ro tuân thủ nếu cửa hàng thấy cờ | VPBank, pháp chế, tuân thủ xác nhận phạm vi |

### 12.2 Ràng buộc

| Loại | Ràng buộc |
|---|---|
| Đề bài | Bám hợp đồng và phụ lục của đề; MVP có giao diện, chạy toàn bộ quy trình trên mọi đơn và bốn tình huống; tích hợp có thể giả lập; mọi hành động có người duyệt; bảo vệ dữ liệu người mua |
| Dữ liệu | 40 cửa hàng, 2.400 đơn từ 01/09/2026 đến 02/12/2026 là dữ liệu giả, tỷ lệ ngoại lệ cao hơn thực tế; không phải bằng chứng thị trường |
| Phí VPBank | Biểu phí và thời gian tiền về không có trong gói dữ liệu; phải dẫn nguồn có ngày hoặc ghi giả định |
| Pháp lý | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15; thời hạn tra soát, khiếu nại theo NHNN; mọi chia sẻ cần đồng ý |
| Thời gian | Hạn nộp 23:59 ngày 23/12/2026 |
| Kỹ thuật | AI không có quyền ghi; phí do Backend tính; ba luồng AI cố định |

### 12.3 Rủi ro (RR)

| Mã | Rủi ro | Khả năng | Ảnh hưởng | Cách giảm | Người phụ trách |
|---|---|---|---|---|---|
| RR-01 | AI giải thích sai nguyên nhân hoặc soạn nháp sai số | Trung bình | Cao | Luật kiểm lại mọi số, ngày, mã; có độ tin cậy; có người duyệt | Phát triển, nghiệp vụ |
| RR-02 | Đòi nhầm khoản còn trong hạn | Trung bình | Cao | Chặn cứng: khóa nút khiếu nại, ân hạn P-03; kiểm thử ORD-02186 | Phát triển |
| RR-03 | Lộ dữ liệu người mua, giữa các cửa hàng, hoặc RM xem cửa hàng chưa đồng ý | Thấp | Rất cao | Che dữ liệu, phân quyền theo cửa hàng và vai trò, kiểm thử truy cập chéo (KPI-05, KPI-12) | Phát triển |
| RR-04 | Phụ thuộc VPBank xác nhận (phí, thời gian tiền về, người duyệt thứ hai, NEOBiz, phân công RM) | Cao | Trung bình | Ghi rõ giả định; thiết kế cấu hình được; sản phẩm chạy độc lập | Nghiệp vụ, VPBank |
| RR-05 | Dữ liệu đến trễ hoặc sửa lại làm kết quả đổi | Trung bình | Trung bình | Quy tắc dòng mới, sửa, thay thế; giữ phiên bản; cảnh báo hồ sơ đã duyệt khi tiền về | Phát triển |
| RR-06 | Hộ một chủ không đủ người duyệt thứ hai | Cao | Trung bình | Hộ thuộc lộ trình; hồ sơ dừng ở "chờ người duyệt thứ hai" | Nghiệp vụ |
| RR-07 | NPV mô hình tài chính âm ở cả ba kịch bản | Cao | Cao | Trình bày trung thực; nêu điều kiện dương; đề xuất dự toán pilot riêng | Nghiệp vụ |
| RR-08 | Chức năng P1 chỉ ở mức mô phỏng nên chưa phản ánh vận hành thật | Trung bình | Trung bình | Ghi "mô phỏng" trên màn hình và tài liệu; P0 chạy bằng dữ liệu thật | Phát triển |
| RR-09 | Giá trị VPBank ở COD và sàn chỉ là CASA và dữ liệu, chưa có phí | Cao | Trung bình | Nói thẳng ở mục 11.2; phí nằm ở cổng web và quầy | Nghiệp vụ |
| RR-10 | Văn bản pháp lý tiếp tục thay đổi | Thấp đến trung bình | Trung bình | Ghi "và các văn bản sửa đổi"; đối chiếu văn bản hợp nhất | Nghiệp vụ |
| RR-11 | Persona và nhu cầu chưa kiểm chứng bằng người dùng thật; phần mềm bán hàng, cổng thêm tính năng tương tự | Cao | Trung bình | Phỏng vấn và pilot; điều kiện xem xét lại phạm vi (PL-A); định vị là lớp phân tích xuyên nguồn | Nghiệp vụ |
| RR-12 | Gợi ý sản phẩm VPBank của AI sai hoặc bịa phí | Trung bình | Cao | RAG chỉ trích tài liệu còn hiệu lực; phí do Backend tính; không nguồn thì "chưa có thông tin" | Phát triển |

## 13. Chỉ số thành công và lợi ích kỳ vọng

| Mã | Nhóm | Chỉ số | Công thức | Mục tiêu | Nguồn đo |
|---|---|---|---|---|---|
| KPI-01 | Agent | Độ chính xác số tiền và ngày | Số đơn đúng ÷ 50 đơn practice_set (ô để trống đúng chỗ) | 50/50 | practice_set |
| KPI-02 | Agent | Đòi nhầm khoản IN_TRANSIT | Số đề xuất đòi tiền cho đơn còn trong hạn | 0 | Log, nhật ký |
| KPI-03 | Agent | Hành động có người duyệt | Hành động thực thi có người duyệt ÷ tổng hành động thực thi | 100% | Nhật ký kiểm toán |
| KPI-04 | Agent | Tuân thủ duyệt hai cấp | Hành động vượt P-05 có đủ hai người khác nhau ÷ tổng; số trường hợp một người duyệt cả hai cấp | 100%; 0 | Nhật ký kiểm toán |
| KPI-05 | Agent | Lộ dữ liệu cá nhân | Số trường dữ liệu cá nhân người mua trong prompt, log, màn hình, video, màn RM | 0 | Quét log và bản ghi |
| KPI-06 | AI | Nháp khớp luật; AI lỗi vẫn hiện số | Nháp có số, ngày, mã trùng luật ÷ tổng nháp; số lần màn hình mất số liệu khi AI lỗi | 100%; 0 | Log AI, kiểm thử lỗi |
| KPI-07 | Agent | Gán mã nguyên nhân đúng | Số tình huống demo đúng mã ÷ 4 | 4/4 | Chạy 4 tình huống |
| KPI-08 | Agent | Nhất quán số liệu | Chênh lệch giữa màn tổng quan, bản đồ tiền, báo cáo kỳ | 0đ | Kiểm thử |
| KPI-09 | Agent | Cảnh báo hạn chót | Hồ sơ có hạn đã nhập được cảnh báo trước hạn ÷ tổng hồ sơ có hạn | 100% | Kiểm thử |
| KPI-10 | Theo dõi | Theo dõi theo thời gian (P1) | ORD-02186 chuyển Chờ sang Quá hạn đúng ngày đánh giá; số lần ghi đè chế độ chuẩn | Đúng; 0 | Chạy mô phỏng |
| KPI-11 | Đánh giá | Sức khỏe dòng tiền tính đúng (P1) | Kết quả khớp bộ ví dụ kiểm; chạy được trên 40 cửa hàng | 100%; 40/40 | Kiểm thử |
| KPI-12 | RM | Phân quyền RM (P1) | Số truy cập dữ liệu ngoài phân công hoặc chưa đồng ý | 0 | Kiểm thử, nhật ký |
| KPI-13 | Người bán | Giờ đối soát tiết kiệm | 6 giờ × 52 tuần × % giảm, mỗi cửa hàng mỗi năm | Chỉ số đo; mô hình giả định giảm 50% (156 giờ/năm) | Đo thí điểm |
| KPI-14 | Người bán | Tiền thu hồi và hoàn trả | Số tiền đã về ÷ số tiền đã duyệt | Đo ở pilot | Hệ thống |
| KPI-15 | Người bán | Thời gian từ phát hiện đến đóng | Số ngày trung bình từ phát hiện đến Đã đóng | Đo ở pilot | Hệ thống |
| KPI-16 | Ngân hàng | CASA tăng thêm | Số dư tăng thêm do giải pháp trên mỗi cửa hàng hoạt động | Đo; 35 triệu chỉ dùng cho độ nhạy NPV (GA-04) | Pilot cùng VPBank |
| KPI-17 | Ngân hàng | Phí dịch vụ thanh toán tăng thêm | Giá trị giao dịch chuyển × tỷ lệ chuyển × mức phí; số cửa hàng bật đồng ý, yêu cầu tư vấn | Đo ở pilot | Hệ thống |
| KPI-18 | Ngân hàng | Khách rời bỏ và chi phí phục vụ | Tỷ lệ còn dùng sau 6 và 12 tháng so với nhóm đối chứng; giờ vận hành tiết kiệm | Đo ở pilot | Pilot |

Chỉ số an toàn được kiểm bằng kiểm thử tự động; kết quả không phải bảo đảm tuyệt đối. Kết quả tại commit nộp bài xem mục Testing của README.

**Mô hình tài chính.** Dùng tham số mặc định của Phụ lục B của đề bài (3 năm, chiết khấu 12%, 1.760 giờ/FTE-năm, áp dụng 20%/50%/80%, 6 giờ/tuần) trên tệp 2.500 SME; công thức và dòng tiền năm ở PL-B. Mọi giá trị là giả định minh họa, chưa được VPBank xác nhận.

| Chỉ tiêu (tỷ đồng) | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Tổng lợi ích VPBank 3 năm | 1,55 | 5,72 | 9,23 |
| Tổng chi phí 3 năm (gồm CapEx) | 18,75 | 17,25 | 16,41 |
| ROI 3 năm | −91,7% | −66,8% | −43,8% |
| NPV 3 năm, chiết khấu 12% | −15,31 | −10,91 | −7,48 |
| NPV nếu có lợi ích tín dụng có điều kiện | −13,50 | −7,30 | −3,10 |
| Hoàn vốn | Không trong 3 năm | Không trong 3 năm | Không trong 3 năm |

- Lợi ích mỗi cửa hàng hoạt động ở kịch bản cơ sở: CASA 35 triệu × 3,5% = 1,225 triệu, cộng tiết kiệm vận hành 0,3 triệu, tổng 1,525 triệu đồng/năm. Giờ đối soát tiết kiệm của cửa hàng (585.000 giờ trong 3 năm, khoảng 332 FTE-năm) báo riêng, không cộng vào dòng tiền VPBank.
- Lợi ích tín dụng (12% × 300 triệu × 3,5% = 1,26 triệu/cửa hàng/năm) chỉ phát sinh từ thẩm định riêng của VPBank sau khi cửa hàng đồng ý; cho vay là lộ trình nên không nằm trong kết quả chính.
- **Kết luận thẳng:** NPV âm ở cả ba kịch bản, kể cả khi có lợi ích tín dụng. Với tệp và dự toán hiện có, chưa đủ căn cứ phê duyệt triển khai thương mại; cần dự toán pilot riêng.
- **NPV dương khi:** lợi ích mỗi cửa hàng đạt khoảng 5,34 triệu/năm (gấp khoảng 3,5 lần mức cơ sở); hoặc tệp từ khoảng 9.700 SME (khoảng 5.000 nếu có tín dụng); hoặc chi phí hạ tầng giảm mạnh (CapEx 1 tỷ và OpEx cố định 0,5 tỷ/năm cho NPV cơ sở +1,60). Với tệp 10.000 SME, kịch bản cơ sở có NPV +0,49 và hoàn vốn khoảng 2,6 năm; tệp này vượt mức cao 9.600 nên cần VPBank xác nhận.

## 14. Ma trận truy vết

| Nỗi đau | Yêu cầu | Tính năng · Màn hình | User story | Tình huống demo · test | KPI |
|---|---|---|---|---|---|
| ND-01 COD bị giữ | BR-02, BR-07, BR-08, BR-11, BR-15, BR-16 | F-02, F-04, F-08 · SC-1, SC-3, SC-4 | US-02, US-07, US-09 | ORD-00047, ORD-01646 | KPI-01, KPI-13, KPI-14 |
| ND-02 Nhầm tiền đang về | BR-08, BR-10, BR-19 | F-02, F-04, F-12 · SC-2, SC-3 | US-05 | ORD-02186 | KPI-02, KPI-10 |
| ND-03 Sàn trả gộp | BR-01, BR-02, BR-03, BR-05, BR-07 | F-02, F-03, F-04 · SC-1, SC-3 | US-02, US-03 | Merchant view MCH-011 (Shopee, TikTok Shop) | KPI-01, KPI-08 |
| ND-04 Phí đổi theo kỳ | BR-07, BR-23, BR-31 | F-02, F-24 · SC-3, SC-5 | US-02, US-10 | Mốc đổi phí P-08 (MoMo) | KPI-01 |
| ND-05 Hạn tranh chấp thẻ | BR-14 | F-04 · SC-2, SC-3 | US-04, US-09 | Hồ sơ CHARGEBACK nhập hạn tay | KPI-09 |
| ND-06 Mã cổng khác mã đơn | BR-03, BR-05 | F-02, F-04 · SC-3 | US-04 | ORD-00373 (nối hai giao dịch cổng) | KPI-01, KPI-07 |
| ND-07 Chuyển khoản thiếu mã đơn | BR-03, BR-23, BR-24 | F-02, F-06, F-24 · SC-5 | US-10 | Khuyến nghị kênh MCH-018 | KPI-07, KPI-17 |
| ND-08 Chuyển khoản chưa rõ nguồn | BR-04 | F-02 · SC-2 | US-04 | Dòng sao kê chưa rõ nguồn trong dữ liệu | KPI-07 |
| ND-09 Thu hai lần | BR-11, BR-14, BR-21 | F-02, F-08 · SC-1, SC-4 | US-04, US-07 | ORD-00373 | KPI-04, KPI-07 |
| ND-10 Đơn hủy chưa hoàn | BR-11, BR-14 | F-02 · SC-2 | US-04 | Các đơn CANCEL_NOT_REFUNDED trong dữ liệu | KPI-07 |
| ND-11 Tiền tự nạp lẫn tiền bán | BR-04, BR-12, BR-26 | F-02, F-13, F-22 · SC-1, SC-7 | US-04, US-RM-01 | Dòng phi doanh thu trong sao kê | KPI-08, KPI-11 |
| ND-12 Đóng công nợ sớm | BR-16 | F-04, F-12 · SC-3 | US-09 | ORD-00047 (hồ sơ đến Chờ xác nhận đóng) | KPI-15 |
| Yêu cầu nền tảng, không gắn riêng một nỗi đau | BR-06, BR-09, BR-13, BR-17, BR-18, BR-20, BR-22, BR-25, BR-27, BR-28, BR-29, BR-30, BR-32 | F-01, F-05, F-07, F-09, F-10, F-11, F-14, F-21, F-23 · SC-1, SC-3, SC-6, SC-7 | US-01, US-06, US-08, US-10, US-11, US-12, US-13, US-RM-02, US-RM-03 | ORD-00047 (nháp), nạp lại cùng file, quét dữ liệu cá nhân, đồng ý tắt | KPI-03, KPI-05, KPI-06, KPI-12, KPI-16, KPI-18 |

Danh sách màn hình:

| Mã | Màn hình | Nội dung chính | Tính năng |
|---|---|---|---|
| SC-1 | Tổng quan cửa hàng | Đầu trang có tên cửa hàng, ngày đánh giá, nút "Nạp dữ liệu"; chỉ số theo kênh; năm thẻ Phải nhận, Đã nhận, Chênh lệch, Đang về, Quá hạn; bản đồ tiền; việc cần làm (tiền thu thừa của khách luôn đứng đầu); tab báo cáo kỳ và tab P1 | F-01, F-03, F-21 |
| SC-2 | Danh sách đơn lệch | Lọc theo trạng thái, kênh, bên giữ tiền; bảng đơn xếp theo QT; khoản còn trong hạn mang nhãn "Chờ" và không có nút khiếu nại | F-03 |
| SC-3 | Chi tiết đơn | Khối tiền và công thức, dòng dữ liệu gốc, bằng chứng, nguyên nhân, đếm ngược hạn; nút giải thích và soạn nháp của AI; gửi duyệt; vòng đời hồ sơ và nhật ký | F-04, F-05, F-07, F-09 |
| SC-4 | Hàng chờ duyệt | Đề xuất chờ duyệt kèm bằng chứng, số cấp cần; duyệt hoặc từ chối (lý do bắt buộc); trạng thái "chờ người duyệt thứ hai" | F-08, F-09 |
| SC-5 | Đề xuất kênh và VPBank | Điểm từng kênh theo bảy tiêu chí, kết luận một trong bốn loại, bằng chứng; phương án VPBank khi đủ điều kiện, kèm nguồn và ngày hiệu lực; nút hỏi AI (RAG) | F-24, F-06 |
| SC-6 | Ghi nhận đồng ý | Công tắc theo mục đích (mặc định tắt), lịch sử, thu hồi; xem trước và gửi bản tóm tắt cho VPBank (mô phỏng) | F-10, F-14 |
| SC-7 | Góc nhìn RM | Danh sách cửa hàng đã đồng ý kèm xếp hạng; CS1–CS5; tóm tắt AI; gợi ý sản phẩm VPBank có nguồn; yêu cầu tư vấn và trạng thái | F-22 |

## Phụ lục

### Phụ lục A. Căn cứ chọn phân khúc

| Loại căn cứ | Dùng vào việc gì | Giới hạn |
|---|---|---|
| Thị trường và quy trình thực tế | Xác nhận có dòng tiền trung gian, lịch quyết toán, nhu cầu đối chiếu báo cáo với sao kê | Chưa tự chứng minh mức sẵn sàng dùng, trả phí hay lợi ích bình quân |
| Giả định của nhóm | Thu hẹp phạm vi thí điểm, lập kế hoạch tiếp cận, phân tích ROI | Ghi rõ là giả định (mục 12.1), nêu điều kiện thay đổi và đo lại |
| Đề bài và bộ dữ liệu giả lập | Thiết kế kiểm soát, kiểm thử số tiền, ngày và demo bắt buộc | Không dùng tỷ trọng giao dịch, số cửa hàng hay độ phủ demo để chọn hoặc loại thị trường |

| Ứng viên | Căn cứ và điều kiện | Phạm vi |
|---|---|---|
| SME bán hàng hóa có online và COD hoặc sàn | Có dòng tiền trung gian và nhiều báo cáo cần nối; cần xác nhận nhu cầu, dữ liệu, phân vai ở từng doanh nghiệp | Thí điểm ưu tiên (giả thuyết phạm vi hẹp) |
| Hộ kinh doanh có COD hoặc sàn | Có thể cùng nhu cầu; không mặc định hộ thiếu người duyệt | Lộ trình, sau khi xác nhận cách cấp quyền người duyệt thứ hai |
| F&B qua ứng dụng giao đồ ăn | Có bằng chứng nhu cầu đối soát (S-26); cần thêm hợp đồng, cấu trúc báo cáo, phỏng vấn | Chưa ưu tiên thí điểm đầu |
| Chỉ bán tại quầy hoặc chỉ bán trên sàn | Có thể có nhu cầu khác | Xem xét lại khi phỏng vấn cho thấy nhu cầu tốt hơn |
| Doanh nghiệp có ERP bao phủ đối soát | Cần kiểm tra phần thiếu và chi phí tích hợp | Ngoài trọng tâm ban đầu |

Điều kiện xem xét lại phạm vi thí điểm: (1) VPBank cung cấp tệp khách, đầu mối tiếp cận và dữ liệu, thay cho giả định; (2) phỏng vấn cho thấy F&B, hộ hoặc nhóm chỉ bán sàn có nhu cầu cấp thiết hơn thì so lại bằng cùng tiêu chí; (3) xác nhận cơ chế người duyệt thứ hai ở từng cửa hàng; (4) lập dự toán pilot riêng (mục 13).

### Phụ lục B. Kiểm thử demo và tham số tài chính

**B.1 Kiểm thử demo.** Số liệu đếm trên bộ dữ liệu giả của Ban tổ chức (40 cửa hàng, 2.400 đơn, 01/09/2026 đến 02/12/2026); chỉ dùng để kiểm thử, không dùng làm bằng chứng thị trường.

| Kiểm thử | Nội dung | Tham chiếu |
|---|---|---|
| ORD-00047 · MCH-018 | Tiền đang rủi ro; COD quá hạn; 418.460đ; 1 người duyệt | Mục 8.4, US-02, US-06, US-07 |
| ORD-00373 · MCH-011 | Tiền của khách; thu hai lần; hoàn 931.000đ; 2 người duyệt | Mục 8.4, US-04, US-07 |
| ORD-02186 · MCH-018 | Không mất, không đòi; IN_TRANSIT; khóa khiếu nại | Mục 8.4, US-05 |
| ORD-01646 · MCH-030 | Ca tự chọn: hai người duyệt với hộ một chủ, 2.483.020đ | Mục 8.4, US-07 |
| Merchant view, khuyến nghị kênh MCH-018, MCH-011 | Chỉ số theo kênh; điểm kênh; VPBank alternative khi đủ điều kiện | Mục 11.4, US-03, US-10 |
| Kiểm thử cạnh | Phân quyền chéo cửa hàng; AI lỗi; nạp lại cùng file; thu hồi đồng ý; RM chưa được phân công | US-01, US-06, US-11, US-12, US-RM-01 |

**B.2 Tham số tài chính.** Mặc định của đề: P-15. Tham số nhóm thay đổi hoặc bổ sung (P-16, GA-01 đến GA-04): tệp 2.500 SME ở cả ba kịch bản; CapEx 7,5 tỷ năm 0 (GA-03; lõi đối soát và giao diện 3,0; tích hợp API 1,5; kiểm thử, an toàn thông tin, rà soát pháp lý 1,0; hạ tầng ban đầu 1,0; triển khai thí điểm, đào tạo 1,0); OpEx cố định cơ sở 3,0 tỷ/năm (đám mây 1,2; vận hành 1,0; an toàn thông tin, bảo trì 0,5; dịch vụ mô hình ngôn ngữ và RAG 0,3); spread CASA 3,5%; tiết kiệm vận hành VPBank 3 giờ × 100.000đ; giảm 50% giờ đối soát.

| Tham số | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Tỷ lệ áp dụng năm 1 / 2 / 3 | 10% / 25% / 40% | 20% / 50% / 80% | 30% / 65% / 85% |
| CASA tăng thêm (triệu đồng/cửa hàng) | 15 | 35 | 50 |
| OpEx cố định (tỷ đồng/năm) | 3,6 | 3,0 | 2,7 |
| OpEx biến đổi (đồng/cửa hàng hoạt động/năm) | 240.000 | 200.000 | 180.000 |

Kịch bản thấp: cửa hàng chậm đồng ý, thiếu người duyệt, tích hợp vượt dự toán. Kịch bản cao: phân phối qua kênh số VPBank, dùng chung hạ tầng.

**B.3 Dòng tiền kịch bản cơ sở** (tỷ đồng; năm 0: CapEx −7,50).

| Năm | Cửa hàng hoạt động | Lợi ích (chưa tín dụng) | OpEx | Dòng tiền ròng | Giá trị chiết khấu 12% |
|---:|---:|---:|---:|---:|---:|
| 1 | 500 | 0,76 | 3,10 | −2,34 | −2,09 |
| 2 | 1.250 | 1,91 | 3,25 | −1,34 | −1,07 |
| 3 | 2.000 | 3,05 | 3,40 | −0,35 | −0,25 |

Công thức: cửa hàng hoạt động = làm tròn (tệp × tỷ lệ áp dụng của năm); lợi ích năm = số hoạt động × 1,525 triệu; OpEx năm = OpEx cố định + số hoạt động × OpEx biến đổi; ROI = (tổng lợi ích − tổng chi phí gồm CapEx) ÷ tổng chi phí; NPV = −CapEx + Σ (lợi ích − OpEx) ÷ 1,12^t với t = 1, 2, 3, tức −7,50 − 2,09 − 1,07 − 0,25 = −10,91; FTE-năm = giờ tiết kiệm ÷ 1.760.

### Phụ lục C. Danh mục nguồn

Mức kiểm chứng: Xác nhận (từ hai nguồn khớp hoặc nguồn chính thức đã đọc); Một phần (một nguồn, đã cũ hoặc phạm vi lệch, dùng kèm ghi chú); Tham chiếu (chỉ để mô tả quy trình, không phải số liệu thị trường).

| Mã | Nội dung | Đơn vị phát hành, ngày | URL | Mức kiểm chứng | Dùng ở |
|---|---|---|---|---|---|
| S-01 | 859.048 doanh nghiệp hoạt động có kết quả SXKD cuối 2025 | Cục Thống kê qua VietnamPlus, 13/07/2026 | https://www.vietnamplus.vn/ca-nuoc-co-859048-doanh-nghiep-dang-hoat-dong-san-xuat-kinh-doanh-post1123945.vnp | Xác nhận | 2.2 |
| S-02 | Khoảng 97% DNNVV (siêu nhỏ và nhỏ 93,7%, vừa 3,7%), số cuối 2024 | Sách trắng doanh nghiệp Việt Nam 2026 qua Báo Pháp luật Việt Nam, 10/10/2026 | https://doanhnhan.baophapluat.vn/khoi-doanh-nghiep-vua-boc-lo-khoang-trong-quy-mo-chi-chiem-3-7-tong-so-luong-toan-nganh.html | Xác nhận | 2.2 |
| S-03 | Gần 5,3 triệu cơ sở SXKD cá thể cuối 2025 (sơ bộ) | Cục Thống kê qua VnEconomy, 13/07/2026 | https://vneconomy.vn/ca-nuoc-co-63-trieu-co-so-kinh-te-dang-hoat-dong-va-co-ket-qua-san-xuat-kinh-doanh.htm | Xác nhận | 2.2 |
| S-04 | Khoảng 3,83 triệu hộ do ngành thuế quản lý (10/2025) | VCCI đăng lại Thời báo Tài chính, 18/11/2025; VnBusiness dẫn Cục Thuế, 13/11/2025 | https://www.vcci.com.vn/en/news/giam-ganh-nang-hanh-chinh-cho-ho-kinh-doanh-chuyen-doi-khi-xoa-bo-thue-khoan | Xác nhận | 2.2 |
| S-05 | Khoảng 6,1 triệu hộ kinh doanh (ước tính sơ bộ của VCCI) | VCCI, 04/05/2026 | https://en.vcci.com.vn/vcci-news/over-80-of-household-businesses-see-revenue-declines-legal-pressure-emerges-as-the-biggest-barrier-117182 | Xác nhận (ước tính sơ bộ) | 2.2 |
| S-06 | Bán lẻ online 2025 khoảng 32 tỷ USD, khoảng 12% tổng bán lẻ | Bộ Công Thương qua Báo Đại biểu Nhân dân, 03/01/2026 | https://daibieunhandan.vn/thuong-mai-dien-tu-tru-cot-tang-truong-cua-thi-truong-ban-le-10402507.html | Xác nhận | 2.1 |
| S-07 | Thanh toán QR 2025: +50,94% số lượng, +124,06% giá trị | NHNN qua VnEconomy, 02/02/2026 | https://vneconomy.vn/gia-tri-thanh-toan-khong-dung-tien-mat-nam-2025-gap-khoang-28-lan-gdp.htm | Xác nhận | 2.1 |
| S-08 | Shopee 56,04% và TikTok Shop 41,31% doanh thu bốn sàn lớn 2025 | Metric qua VnEconomy (tiếng Anh), 31/01/2026 | https://en.vneconomy.vn/2025-revenue-for-top-4-e-commerce-giants-estimated-at-165-bln.htm | Xác nhận (Metric là dữ liệu thu thập và ước tính bên ngoài) | 2.1 |
| S-09 | COD vẫn phổ biến, nguồn ước khoảng hai phần ba số đơn, các nguồn khác khác nhau tùy cách đo | PCMI, 24/10/2024; Cổng TTĐT Bộ Công Thương, 15/03/2024; VCCI đăng lại báo cáo SHS, 28/05/2026 | https://paymentscmi.com/insights/vietnam-ecommerce-market-data/; https://vcci.com.vn/tin-tuc/shopee-tiktok-shop-tang-manh-phi-san-nhieu-shop-cang-ban-cang-lo | Một phần | 2.1 |
| S-10 | TikTok Shop tăng hoa hồng gian hàng thường từ 3–4% lên 10–12% từ 18/07/2025 | Tuổi Trẻ, 06/08/2025 | https://tuoitre.vn/tiktok-shop-tang-phi-300-san-thanh-loc-nhieu-nguoi-ban-hang-lao-dao-20250805230653437.htm | Xác nhận | 2.1 |
| S-11 | NĐ 117/2025/NĐ-CP: sàn khấu trừ và nộp thuế thay, hiệu lực 01/07/2025 (văn bản sửa đổi chưa đối chiếu) | VCCI, 13/06/2025; EY Việt Nam, 19/06/2025 | https://www.vcci.com.vn/tin-tuc/san-giao-dich-thuong-mai-dien-tu-nop-thue-thay-cho-ho-kinh-doanh-tu-ngay-1-7 | Xác nhận | 2.1 |
| S-12 | NQ 198/2025/QH15: bỏ thuế khoán từ 01/01/2026 | VCCI đăng lại Thời báo Tài chính, 19/05/2025; LuatVietnam, 21/05/2025 | https://www.vcci.com.vn/tin-tuc/bo-thue-khoan-voi-ho-kinh-doanh-tu-1-1-2026 | Xác nhận | 2.1 |
| S-13 | NĐ 141/2026/NĐ-CP: ngưỡng 1 tỷ đồng/năm từ 01/01/2026 | Báo Nhân Dân, 29/04/2026; Tạp chí Công Thương, 01/05/2026 | https://nhandan.vn/ho-kinh-doanh-co-doanh-thu-hon-1-ty-dong-phai-dung-hoa-don-dien-tu-post959209.html | Xác nhận | 2.1 |
| S-14 | TT 25/2025/TT-NHNN: tài khoản hộ đúng tên hộ từ 01/03/2026 | Cổng TTĐT Hà Tĩnh, 03/02/2026 | https://hatinh.gov.vn/vi/bai-viet/ho-kinh-doanh-phai-dung-tai-khoan-ngan-hang-dung-ten-dang-ky-tu-13 | Xác nhận | 2.1, 11.5 |
| S-15 | TT 18/2026/TT-BTC (sửa bởi TT 50/2026/TT-BTC): thông báo tài khoản, ví dùng kinh doanh | LuatVietnam, 16/04/2026 | https://luatvietnam.vn/tin-van-ban-moi/truoc-20-4-2026-ho-kinh-doanh-phai-thong-bao-tai-khoan-ngan-hang-vi-dien-tu-cho-co-quan-thue-186-107554-article.html | Xác nhận | 2.1, 11.5 |
| S-17 | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15, hiệu lực 01/01/2026; mức phạt theo Điều 8: 5% doanh thu chỉ với chuyển dữ liệu ra nước ngoài, mua bán dữ liệu tới 10 lần khoản thu trái phép, vi phạm khác tối đa 3 tỷ đồng | VCCI, 15/01/2026; LSVN, 15/07/2025; VnEconomy, 26/06/2025 | https://www.vcci.com.vn/tin-tuc/luat-bao-ve-du-lieu-ca-nhan-luu-y-ve-hanh-lang-phap-ly-moi-cho-doanh-nghiep; https://lsvn.vn/mua-ban-du-lieu-ca-nhan-trai-phep-co-the-bi-phat-toi-10-lan-doanh-thu-a160473.html | Một phần | 2.1 |
| S-18 | NĐ 330/2026/NĐ-CP xử phạt vi phạm về an ninh mạng và dữ liệu cá nhân, hiệu lực 19/08/2026 | Cổng TTĐT Bộ Tư pháp; EY Việt Nam, 19/08/2026 | https://moj.gov.vn/portal/tin-tuc/infographic/phat-en-70-trieu-ong-oi-voi-cac-hanh-vi-vi-pham-quy-inh-ve-bao-ve-du-lieu-vi-tri-ca-nhan-va-du-lieu-sinh-trac-hoc-tl2xdh718f.html | Xác nhận | 2.1 |
| S-19 | TT 15/2024/TT-NHNN: ít nhất 60 ngày yêu cầu tra soát, 4 ngày làm việc trả lời; đã sửa đổi bởi TT 30/2025 và TT 21/2026, cần đối chiếu văn bản hợp nhất | LuatVietnam, 17/10/2024 | https://luatvietnam.vn/linh-vuc-khac/quy-trinh-xu-ly-sai-sot-trong-giao-dich-chuyen-tien-theo-quy-dinh-moi-nhat-883-99502-article.html | Một phần | 2.1, 10.2 |
| S-20 | Biểu phí dịch vụ chấp nhận thanh toán của VPBank, hiệu lực 01/08/2026, chưa VAT | VPBank, 24/07/2026 | https://www.vpbank.com.vn/-/media/tin-tuc/2026/BIEU-PHI-CAC-DICH-VU-THANH-TOAN-CHAP-NHAN-THE.pdf; https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2026/vpbank-thong-bao-cap-nhat-bieu-phi-dich-vu-chap-nhan-thanh-toan | Xác nhận | 10.2, 11 |
| S-21 | Ưu đãi MerchantQR 0% hết hạn 26/11/2026; dùng mức niêm yết | Báo Đầu tư, 03/09/2026 | https://baodautu.vn/mot-ma-qr-da-dang-dau-vao-vpbank-sme-mo-co-hoi-don-khach-quoc-te-cho-doanh-nghiep-viet-d693148.html | Một phần | 11.2 |
| S-22 | Khoảng 200.000 khách hàng SME cuối 2025, số khách tăng 30% | VPBank, Báo cáo thường niên 2025 | https://static2.vietstock.vn/vietstock/2026/3/30/20260330___vpb___bao_cao_thuong_nien_2025.pdf | Xác nhận | 2.1, 2.2 |
| S-23 | VPBank NEOBiz: hơn 100.000 doanh nghiệp dùng (VPBank tự công bố, chưa có nguồn độc lập) | CafeF, 15/11/2025 | https://cafef.vn/tri-an-khach-hang-doanh-nghiep-voi-vpbank-neobiz-partner-gathering-2025-18825111514104648.chn | Một phần | 2.1 |
| S-24 | CASA 103 nghìn tỷ đồng, tỷ lệ CASA 14% (2Q26) | VPBank, Performance Pack 2Q26 | https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/tai-lieu-danh-cho-nha-dau-tu/bao-cao-ket-qua-hoat-dong/2026/Performance-Pack-2Q26.pdf | Xác nhận | 2.1 |
| S-25 | Quy trình COD của hãng vận chuyển: phiên chuyển tiền, đối soát với sao kê | GHN, đọc 12/12/2026 | https://ghn.vn/blogs/tien-thu-ho-cod | Tham chiếu | 2.1, 3.4 |
| S-26 | Hướng dẫn đối soát doanh thu F&B với tiền nhận ngân hàng | ShopeeFood, đọc 12/12/2026 | https://merchant.shopeefood.vn/edu/article/huong-dan-doi-soat-doanh-thu | Tham chiếu | 3.2, PL-A |

### Phụ lục D. Thuật ngữ Việt – Anh

| Việt | Anh |
|---|---|
| Đối soát | Reconciliation |
| Thu hộ khi giao hàng | COD (cash on delivery) |
| Tiền đang về | In transit |
| Ân hạn | Grace period |
| Thu trùng | Duplicate capture |
| Tiền đang rủi ro | Open exposure |
| Tuổi nợ | Ageing |
| Hai người duyệt | Maker-checker, two-person approval |
| Nhật ký kiểm toán | Audit trail |
| Ghi nhận đồng ý | Consent |
| Số thực nhận theo hợp đồng | Contractual net amount |
| Phí hiệu dụng | Effective fee |
| Tỷ lệ khớp | Match rate |
| Tranh chấp thẻ | Chargeback |
| Tài khoản không kỳ hạn | CASA |
| Nhân viên dịch vụ merchant | Relationship manager (RM) |
| Truy xuất tài liệu để hỗ trợ trả lời | RAG (retrieval-augmented generation) |
| Cam kết thời gian xử lý | SLA (service level agreement) |
| Giờ chốt trong ngày | cutoff_hour |
| Giai đoạn mất tiền | loss_stage |
| Điểm cơ bản (1 bps = 0,01%) | bps (basis point) |
| Phần mềm quản lý doanh nghiệp | ERP |
| Bảng điều khiển; khung nhìn theo cửa hàng | Dashboard; merchant view |
