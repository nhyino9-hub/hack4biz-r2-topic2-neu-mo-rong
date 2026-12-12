# Đề bài Vòng 2 – Chủ đề 2: AI Merchant Revenue Assurance Agent
*(Trợ lý AI đảm bảo doanh thu cho người bán hàng)*

> Bản dịch từ file `Hg/H4B S1_Round 2_Topic 2_Case.pdf`. Nếu có chỗ nào khác nhau thì **bản tiếng Anh là chuẩn**.
>
> **Hạn nộp: 23:59 ngày 23/12/2026.**

---

## PHẦN A. ĐỀ BÀI

### 1. Bối cảnh

Người bán lẻ và hộ kinh doanh Việt Nam thu tiền qua nhiều kênh: tiền mặt, thẻ, QR, ví điện tử, website, thu hộ khi giao hàng (COD) và sàn thương mại điện tử. Mỗi kênh có phí, khoản khấu trừ, lịch trả tiền và báo cáo riêng.

Một cửa hàng có thể bán tốt mà vẫn mất tiền không hay biết: tiền sàn trả về bị thiếu, phí cao hơn hợp đồng, khoản hoàn tiền không được cập nhật, tiền COD hãng vận chuyển chưa nộp, hoặc két tiền mặt không khớp máy bán hàng. Có những chênh lệch lại vô hại: tiền vẫn còn trong hạn trả, hoặc một bút toán chưa ghi sổ.

Với ngân hàng, cửa hàng có doanh thu sạch, đã xác minh là khách hàng tốt hơn (thanh toán, quản lý dòng tiền, vay vốn). Nhưng giúp họ đối soát hiện đang làm thủ công và chậm.

### 2. Thử thách

> **Làm thế nào dùng AI để giúp người bán hàng Việt Nam biết họ đáng lẽ phải nhận bao nhiêu tiền, tìm ra và giải thích khoản thất thoát doanh thu trên các kênh, và xử lý một cách có trách nhiệm, đồng thời tạo giá trị bền vững cho cả người bán lẫn ngân hàng của họ?**

Giải pháp cần trả lời:
- Mỗi đơn hàng, cửa hàng được nhận bao nhiêu tiền, và khi nào?
- Đơn nào bị lệch? Đó là chậm, mất, thừa hay lỗi ghi sổ?
- Nguyên nhân là gì, ai phải sửa, bao nhiêu tiền đang bị ảnh hưởng?
- Cần làm gì, ai làm, cần bằng chứng và phê duyệt gì? Trường hợp nào **không cần làm gì**?
- Kênh thu tiền nào phục vụ cửa hàng tốt nhất?

Đây **không phải** nền tảng kế toán hay thanh toán đầy đủ. Hãy làm một giải pháp tập trung, thực tế, và cho thấy nó hỗ trợ dịch vụ người bán của ngân hàng ra sao.

### 3. Người dùng mục tiêu

| Người dùng | Nhu cầu |
|---|---|
| Chủ cửa hàng | Thấy bán được bao nhiêu so với thực nhận, và việc gì cần làm |
| Kế toán cửa hàng | Đối soát các kênh, sửa sổ, chuẩn bị hồ sơ khiếu nại |
| Chủ hộ kinh doanh | Kiểm tra đơn giản, đáng tin, không cần kế toán |
| Nhân viên ngân hàng phụ trách người bán / RM (quản lý quan hệ khách hàng) | Hiểu vấn đề thu tiền của cửa hàng, gợi ý dịch vụ phù hợp |
| Cổng thanh toán, sàn, hãng vận chuyển | Nhận khiếu nại chính xác, có bằng chứng (họ là người nhận, không phải người dùng) |

Bạn **được phép chỉ tập trung** vào một nhóm khách hàng, một nhóm kênh hoặc một loại chênh lệch, nhưng phải giải thích lý do trong BRD.

### 4. Dữ liệu được cấp

Dữ liệu giả lập gồm **40 cửa hàng** (16 hộ kinh doanh, 24 công ty) và **2.400 đơn hàng** từ 01/09 đến 02/12/2026. Lỗi được cố tình tạo nhiều hơn thực tế.

| Dữ liệu | Nội dung |
|---|---|
| Cửa hàng và đơn hàng | Hồ sơ cửa hàng, đơn bán, chi tiết đơn |
| Thanh toán và hoàn tiền | Giao dịch thu tiền theo phương thức/nhà cung cấp; hoàn tiền |
| Vận đơn COD | Đơn vận chuyển, tiền thu hộ, tiền đã nộp |
| Quyết toán | Các đợt trả tiền của cổng thanh toán và sàn |
| Ngân hàng và sổ sách | Sao kê; sổ cái; sổ phải thu |
| Tiền mặt và vận hành | Kiểm két hằng ngày; phiếu kiểm tra thủ công (không phải đáp án) |
| Tham chiếu | Hợp đồng phí theo ngày hiệu lực, cam kết thời gian trả tiền (SLA), hệ thống tài khoản, danh mục mã nguyên nhân |

Có sẵn: từ điển dữ liệu (`docs/data-dictionary.md`), quy tắc đối soát (`docs/reconciliation-rules.md`), ví dụ có lời giải (`samples/worked_examples.md`), **50 đơn luyện tập** có đáp án để tự kiểm tra, và tóm tắt dịch vụ của VPBank.

Toàn bộ dữ liệu là giả. Tên nhà cung cấp chỉ là nhãn, phí không phải phí thật (cũng không phải của VPBank). Dữ liệu không phản ánh thị trường, bạn phải **tự nghiên cứu thị trường**. Được thêm dữ liệu ngoài nếu ghi rõ nguồn và mục đích.

### 5. Quy tắc nghiệp vụ

**5.1. Quy tắc hợp đồng (bắt buộc):** hợp đồng phí (`merchant_provider_contracts.csv`), lịch giả lập và quy tắc ở Phụ lục A quyết định cửa hàng được nhận gì, khi nào. Nếu dùng giả định khác (ví dụ phí thật ngoài đời) phải ghi rõ đó là "cấu hình thị trường".

**5.2. Phương pháp của bạn:** bạn tự chọn và giải thích cách khớp dữ liệu, ngưỡng sai số, cách điều tra, tìm nguyên nhân, độ ưu tiên, cách xử lý và cách dùng AI. Kết luận khác nhau vẫn được chấp nhận nếu hợp lý, có bằng chứng, đúng quy tắc hợp đồng và nhất quán với phương pháp bạn viết ra.

---

## PHẦN B. YÊU CẦU NỘP BÀI

**Mọi mục trong phần này đều bắt buộc. Thiếu là bị trừ điểm.**

### 6. Sản phẩm MVP

**6.1. Phạm vi:** một AI Agent **có giao diện**, chạy trọn quy trình từ đầu đến cuối. Giao diện đơn giản là được. Kết nối với cổng thanh toán, sàn, hãng vận chuyển, ngân hàng được phép giả lập.

**6.2. Chức năng bắt buộc:**

| Chức năng | MVP phải làm được |
|---|---|
| **Phân tích** (Analyze) | Chỉ số theo từng cửa hàng và kênh: tỷ lệ khớp, các khoản khấu trừ và phí thực tế, tốc độ nhận tiền, chênh lệch chưa giải quyết, số tiền đang rủi ro và tuổi nợ. Tách tiền bán hàng khỏi tiền không phải bán hàng nếu được |
| **Dự báo** (Forecast) | Mỗi đơn: tính số tiền thực nhận theo hợp đồng và ngày dự kiến tiền về (Phụ lục A) |
| **Đánh giá** (Evaluate) | So dự kiến với thực tế qua thanh toán, quyết toán, ngân hàng, sổ sách; xác định đơn bất thường; gán nguyên nhân theo `root_causes.csv` (hoặc phân loại riêng ánh xạ về đó); tính số tiền đang lệch kèm dấu vết kiểm tra được |
| **Đề xuất** (Recommend) | Mỗi đơn lỗi: hành động tương xứng, người chịu trách nhiệm, luồng phê duyệt và bằng chứng (khiếu nại, hoàn tiền, sửa sổ, hoặc chỉ chờ); **ưu tiên các ca liên quan tiền của khách hàng**. Mỗi cửa hàng: đề xuất kênh thu tiền (giữ, đổi nhà cung cấp, thêm hoặc bỏ kênh) |

**6.3. Phương án VPBank:** nếu đề xuất một dịch vụ không phải của VPBank (hoặc giữ nguyên dịch vụ không phải VPBank), phải nêu thêm **dịch vụ VPBank gần nhất** (MerchantQR, POS/SmartPOS, SoftPOS hoặc EcomPay), so sánh với lựa chọn số 1, và điều gì sẽ làm nó tốt hơn. Phí và thời gian trả tiền của VPBank không có trong dữ liệu: phải trích nguồn có ngày hoặc ghi là giả định; không dùng phí trong dữ liệu giả làm phí VPBank. Không cần cho các hành động cấp đơn hàng (khiếu nại, hoàn tiền). Xếp hạng trung thực: VPBank đứng đầu thì cũng phải có bằng chứng như bất kỳ ai.

**6.4. Cơ chế bảo vệ người dùng (bắt buộc):**
- Agent chỉ **đề xuất**, không bao giờ tự thực hiện hoàn tiền, phản hồi tranh chấp thẻ, ghi sổ, xóa nợ hay gửi khiếu nại.
- Mọi hành động cần **một người duyệt có tên**; hành động **trên 1.000.000 VND** hoặc **có thay đổi sổ sách** cần **người duyệt thứ hai**.
- Lưu vết (audit trail): mỗi phát hiện và hành động gắn với dữ liệu gốc và người duyệt.
- Có bước **ghi nhận sự đồng ý của cửa hàng** trước khi dùng doanh thu đã xác minh để cho vay hay mục đích khác.
- **Che thông tin người mua** trong prompt, log và video; không để cửa hàng này thấy dữ liệu cửa hàng khác.

### 7. Bốn tình huống phải trình diễn

Phải có trong video và phần Testing của README.

| Tình huống | Đơn | Cửa hàng | Cần cho thấy |
|---|---|---|---|
| 1. Tiền đang rủi ro | ORD-00047 | MCH-018 | Đơn COD. Theo dõi việc hãng vận chuyển nộp tiền, quyết định đã quá hạn chưa, bao nhiêu tiền, ai nên xử lý |
| 2. Tiền của khách | ORD-00373 | MCH-011 | Kiểm tra các lần thu và hoàn tiền. Cửa hàng có đang giữ tiền của khách không, xử lý thế nào, ai duyệt |
| 3. Không mất, đừng đòi | ORD-02186 | MCH-018 | Đơn đặt sát ngày chốt số liệu. Là mất tiền hay chỉ chưa tới hạn, cửa hàng nên (không nên) làm gì |
| 4. Tự chọn | Bạn chọn | Bất kỳ | Tình huống thể hiện nhóm khách hàng hoặc điểm khác biệt của bạn, ví dụ: mã đơn mâu thuẫn, hộ kinh doanh, sổ lệch với tiền về |

Ngoài ra phải cho thấy **màn hình tổng quan cửa hàng và đề xuất kênh** cho MCH-018 và MCH-011, kèm phương án VPBank nếu mục 6.3 áp dụng. Với mỗi tình huống: nêu vấn đề → dữ liệu dùng → phương pháp → phát hiện → hành động đề xuất. Không cần khớp một đáp án định sẵn.

### 8. Sản phẩm phải nộp

| # | Sản phẩm | Nội dung |
|---|---|---|
| 1 | Slide giới thiệu dự án (.pptx, tối đa 10 slide) | Vấn đề, giải pháp, quy trình, kiến trúc hệ thống, giá trị kinh doanh, chỉ số tài chính (8.2) |
| 2 | BRD – Tài liệu yêu cầu nghiệp vụ (.docx) | Theo mục 8.1 |
| 3 | Sơ đồ quy trình nghiệp vụ | As-Is (hiện tại) và To-Be (tương lai), chỉ rõ AI làm ở đâu, người duyệt ở đâu |
| 4 | Use Case & User Story | Các tương tác chính kèm tiêu chí nghiệm thu, **ít nhất một ca "không làm gì, chờ"**. Được gộp vào BRD |
| 5 | Wireframe / Mockup giao diện | Các màn hình chính |
| 6 | Sequence Diagram (sơ đồ tuần tự) | Tương tác giữa người dùng, ứng dụng, AI, luật, dữ liệu, hệ thống giả lập. Được đưa vào slide |
| 7 | Đặc tả API | Các giao tiếp dùng trong MVP: đầu vào, đầu ra, lỗi. 1 trang là được |
| 8 | Tài liệu Prompt Engineering | Model và tham số, system prompt, ví dụ, rào chắn an toàn, trường hợp biên. **Phải khớp với code** (sẽ bị kiểm tra ở vòng Hackathon) |
| 9 | Mã nguồn (GitHub) | MVP chạy được, kèm mã commit của bản nộp |
| 10 | README (trong GitHub) | Cách cài và chạy, giả định, hạn chế, phần Testing (4 tình huống, 2 màn hình cửa hàng, trường hợp biên) |
| 11 | Video demo (3–5 phút) | Sản phẩm thật chạy từ đúng bản commit đã nộp (đọc mã commit), có đủ 4 tình huống |

**8.1. BRD phải có:**
- Bối cảnh thị trường, nhóm khách hàng mục tiêu, phát biểu vấn đề
- Các bên liên quan và nhu cầu
- Quy trình As-Is và To-Be
- Yêu cầu nghiệp vụ và độ ưu tiên
- Quy tắc và tham số: ngưỡng sai số, ngưỡng tiền, độ ưu tiên, mỗi cái có giá trị và lý do/nguồn
- Phạm vi MVP, phần loại trừ, giả định, rủi ro
- Chỉ số thành công và lợi ích kỳ vọng

**8.2. Chỉ số tài chính (1–2 slide):** CapEx (chi phí đầu tư), OpEx (chi phí vận hành), lợi ích kỳ vọng (giờ đối soát tiết kiệm, tiền thu hồi, tiền gửi/phí dịch vụ tăng thêm), ROI với 3 kịch bản thấp / cơ sở / cao. Dùng tham số Phụ lục B trừ khi có nguồn khác ghi ngày.

### 9. Nộp bài
- **Hạn: 23:59 ngày 23/12/2026**, nộp qua form chính thức.
- Vòng 2 không demo trực tiếp. Giám khảo chấm video, mã nguồn, slide, tài liệu. Ban tổ chức không tự chạy sản phẩm.
- **Top 4** (mỗi chủ đề 2 đội) vào vòng Hackathon, demo trực tiếp và phát triển tiếp trên cùng mã nguồn.
- Thứ tự ưu tiên khi tài liệu mâu thuẫn: bản làm rõ đã công bố → đề bài này → gói dữ liệu. Chưa rõ thì nêu giả định và hỏi trên kênh Q&A chính thức.

---

## PHẦN C. TIÊU CHÍ CHẤM

| Hạng mục | Trọng số | Giám khảo tìm gì |
|---|---|---|
| **Phân tích nghiệp vụ (BA)** | **30%** | Nghiên cứu thị trường đáng tin, có ngày, tách khỏi quan sát từ dữ liệu và giả định; chọn rõ nhóm khách hàng và kênh; yêu cầu truy vết được từ vấn đề đến tính năng; quy tắc, ngưỡng, phương pháp có lý do |
| Chất lượng thiết kế giải pháp | 25% | Sáng tạo, phù hợp, khả thi; UX và thiết kế hệ thống tốt; AI có ý nghĩa thật (không chỉ tra dữ liệu hay diễn đạt lại báo cáo lệch), minh bạch, xử lý được kết quả sai; ưu tiên tiền khách, có phê duyệt, bảo vệ dữ liệu |
| Chất lượng MVP / tính năng | 25% | Chạy trọn quy trình trên mọi đơn và 4 tình huống; có phương án VPBank; tính tiền và ngày đúng Phụ lục A; phát hiện và nguyên nhân hợp lý; xử lý được trường hợp biên và ca không cần làm gì |
| Tài liệu kỹ thuật & thuyết trình | 20% | Tài liệu rõ, nhất quán, đầy đủ; cài đặt lại được; demo và bài toán kinh doanh thuyết phục |

**Lưu ý:**
- Độ phức tạp kỹ thuật, model to hay nhiều agent **không** tự được điểm.
- **Bị trừ điểm nặng:** tự chuyển tiền/sửa sổ khi chưa duyệt; coi tiền đang trên đường về là tiền mất; lộ dữ liệu giữa các cửa hàng.
- Luật dựa vào câu chữ mô tả, mã ID hay thứ tự dòng (thay vì bằng chứng đối soát) **không được điểm**.

---

## PHỤ LỤC

### A. Quy tắc tính tiền (bắt buộc)
- **Ngày chốt:** hết ngày 02/12/2026 (23:59:59 giờ Việt Nam). Ngày làm việc: thứ Hai–thứ Sáu, trừ 02/09/2026.
- Hợp đồng áp dụng theo ngày hiệu lực.
- **Tiền gốc người bán** = giá niêm yết − giảm giá do shop chịu.
- **Số thực nhận theo hợp đồng** = tiền gốc + trợ giá của sàn + phí ship khách trả − phí xử lý − hoa hồng − khoản khấu trừ − phí ship shop chịu.
- **Phí xử lý** = phần trăm (`percent_bps`, và `payment_fee_bps` với sàn) trên số khách trả + phí cố định. Hoa hồng và khấu trừ tính trên tiền gốc người bán. Làm tròn đến đồng. Mức khấu trừ 1,5% với hộ kinh doanh trên sàn là điều khoản giả lập, không phải thuế thật.
- **Thẻ:** nếu có biểu phí nội địa và quốc tế, chọn loại khớp với phí thực thu; không khớp thì dùng nội địa.
- **Ngày dự kiến tiền về:** bắt đầu từ lúc giao dịch; nếu sau giờ chốt hoặc rơi vào ngày nghỉ thì tính từ ngày làm việc kế tiếp; cộng số ngày SLA. COD: tính từ lúc đặt hàng, SLA 7 ngày làm việc. Không có ngày dự kiến nếu chưa thu tiền thành công hoặc hãng chưa xác nhận đã thu COD.
- **Quá hạn** khi ngày chốt muộn hơn ngày dự kiến cộng 1 ngày làm việc ân hạn. COD thì đòi số tiền sau khi trừ phí hãng.

### B. Tham số tài chính mặc định

| Tham số | Giá trị |
|---|---|
| Thời gian tính | 3 năm sau khi triển khai |
| Tỷ lệ chiết khấu | 12%/năm |
| Giờ làm việc 1 nhân viên | 1.760 giờ/năm |
| Tỷ lệ khách hàng sử dụng | Năm 1: 20%, năm 2: 50%, năm 3: 80% |
| Thời gian đối soát hiện nay | Khoảng 6 giờ/cửa hàng/tuần |

### C. Quy trình hiện tại của người bán (tham khảo)

MVP chủ yếu làm bước 3–7. Bước 1–2 cung cấp dữ liệu, bước 8 có thể để trong lộ trình sau.

| Bước | Người bán làm gì | Khó khăn |
|---|---|---|
| 1. Bán và thu tiền | Ghi đơn trên POS, phần mềm bán hàng (KiotViet, Sapo) hoặc sàn. Tiền về tài khoản ngân hàng, ví, số dư sàn, hãng COD | Mỗi kênh một sổ, một mã đơn, một lịch trả tiền. Ngân hàng chỉ thấy tiền, không thấy đơn |
| 2. Chốt ngày | Thu ngân đếm tiền; chủ xem thông báo ngân hàng | Chỉ tiền mặt và chuyển khoản tức thì kiểm được trong ngày |
| 3. Đối soát | Kế toán khớp đơn, tiền sàn trả, sao kê bằng Excel, theo tuần/tháng | Tiền về một cục không kèm chi tiết đơn; mã tham chiếu khác nhau; phí thay đổi theo thời gian |
| 4. Phát hiện lệch | Thấy lệch khi chốt ngày hoặc đối soát | Phát hiện muộn, hoặc không phát hiện. Nhầm tiền đang về với tiền mất |
| 5. Tìm nguyên nhân | Gọi/nhắn ngân hàng, cổng, sàn, hãng vận chuyển | Chậm, thủ công, phụ thuộc trí nhớ |
| 6. Xử lý | Email, ticket, nhóm Zalo; khiếu nại, hoàn tiền, sửa hóa đơn | Không rõ ai làm; gom bằng chứng bằng tay |
| 7. Theo dõi và đóng | Theo dõi khiếu nại | Bị bỏ quên hoặc đóng trước khi lấy lại tiền |
| 8. Báo cáo, thuế | Khai doanh thu | Sổ lệch tiền dẫn đến sai doanh thu và VAT |

### Ghi chú nghiệp vụ ngân hàng (gợi ý rất đáng dùng)
- Ngân hàng đo giá trị bằng: xử lý yêu cầu nhanh hơn, số dư tiền gửi không kỳ hạn (CASA) cao hơn, ít khách rời bỏ, chi phí phục vụ thấp hơn.
- Dữ liệu đơn hàng thực tế đến từ hợp tác với phần mềm bán hàng, API sàn hoặc file cửa hàng tải lên; đều cần thỏa thuận chia sẻ dữ liệu và sự đồng ý.
- Chênh tiền mặt thường do tiền lẻ đầu ca và nộp trễ. Nộp tiền mặt lớn/chia nhỏ bất thường bị theo dõi chống rửa tiền. **Được phép bỏ tiền mặt khỏi MVP nếu giải thích lý do.**
- Tài khoản ảo hoặc mã VietQR động cho từng đơn giúp tự động đối soát: một đề xuất cải tiến và là dịch vụ ngân hàng có thể bán.
- Thẻ: ngân hàng là bên chấp nhận thanh toán, tự xử lý tranh chấp. Ví, sàn, hãng vận chuyển: ngân hàng chỉ giúp chuẩn bị bằng chứng.
- Tranh chấp thẻ (chargeback) có hạn phản hồi; trễ là mất tiền, nên agent cần theo dõi hạn.
- Sàn: rủi ro chính là phí thay đổi theo chính sách, hàng hoàn, COD chưa trả. Nêu rõ bạn đối chiếu theo điều khoản nào.
- Biết chu kỳ trả tiền của từng bên trung gian và trách nhiệm khi trả trễ.
- Hãng vận chuyển không phải trung gian thanh toán được cấp phép; tiền COD chỉ được hợp đồng bảo vệ, nên cần cảnh báo sớm.
- Đơn hủy chưa hoàn tiền hoặc trừ tiền 2 lần là vấn đề bảo vệ người tiêu dùng: **xử lý trước**.
- Chủ tự nạp tiền hoặc chuyển khoản không rõ nguồn là tín hiệu chống rửa tiền: ghi nhận và phân loại, đừng chỉ loại bỏ.
- Dùng maker-checker (một người lập, người khác duyệt), có ngưỡng tiền cho từng cấp. Khiếu nại theo thời hạn của Ngân hàng Nhà nước.
- Tỷ lệ hoàn tiền cao hoặc giao dịch thẻ không khớp đơn là tín hiệu rủi ro nên cảnh báo.
- Chủ hay trộn tiền cá nhân và kinh doanh: nên tách và gợi ý mở tài khoản kinh doanh riêng.
- Thông tin người mua phải che/giảm tối đa theo Luật Bảo vệ dữ liệu cá nhân trước khi gửi bên thứ ba hoặc đưa vào AI.
- Cho vay dựa trên doanh thu đã xác minh (có đồng ý) là ý tưởng lộ trình, không thuộc MVP.
