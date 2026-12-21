# Đề bài Vòng 2 – Chủ đề 2: AI Merchant Revenue Assurance Agent

> Bản dịch tiếng Việt từ file gốc `V2.pdf` ("[Official] ROUND 2 CASE STUDY", 11 trang). Giữ nguyên các thuật ngữ kỹ thuật và tên file, tên trường dữ liệu bằng tiếng Anh. Khi có sai lệch, bản gốc tiếng Anh là bản có giá trị.

## Mục lục

- [PHẦN A. BÀI TOÁN](#phần-a-bài-toán)
  - [1. Bối cảnh](#1-bối-cảnh)
  - [2. Thách thức](#2-thách-thức)
  - [3. Đối tượng người dùng](#3-đối-tượng-người-dùng)
  - [4. Bộ dữ liệu được cung cấp](#4-bộ-dữ-liệu-được-cung-cấp)
  - [5. Quy tắc nghiệp vụ](#5-quy-tắc-nghiệp-vụ)
- [PHẦN B. YÊU CẦU NỘP BÀI](#phần-b-yêu-cầu-nộp-bài)
  - [6. MVP](#6-mvp)
  - [7. Các tình huống demo](#7-các-tình-huống-demo)
  - [8. Sản phẩm phải nộp](#8-sản-phẩm-phải-nộp)
  - [9. Nộp bài](#9-nộp-bài)
- [PHẦN C. TIÊU CHÍ ĐÁNH GIÁ](#phần-c-tiêu-chí-đánh-giá)
- [PHỤ LỤC](#phụ-lục)
  - [Phụ lục A. Quy tắc thanh toán bắt buộc](#phụ-lục-a-quy-tắc-thanh-toán-bắt-buộc)
  - [Phụ lục B. Tham số mô hình tài chính](#phụ-lục-b-tham-số-mô-hình-tài-chính)
  - [Phụ lục C. Hành trình hiện tại của merchant (tham chiếu As-Is)](#phụ-lục-c-hành-trình-hiện-tại-của-merchant-tham-chiếu-as-is)

---

# PHẦN A. BÀI TOÁN

## 1. Bối cảnh

Các nhà bán lẻ và hộ kinh doanh Việt Nam thu tiền qua nhiều kênh: tiền mặt, thẻ, mã QR, ví điện tử, website, thu hộ khi giao hàng (COD) và sàn thương mại điện tử. Mỗi kênh có phí, khoản khấu trừ, lịch thanh toán và báo cáo riêng.

Một merchant có thể bán tốt mà vẫn mất tiền mà không hay biết: khoản thanh toán về thiếu, phí cao hơn hợp đồng, khoản hoàn tiền không được đồng bộ, tiền COD mà đơn vị vận chuyển chưa trả, hoặc két tiền mặt không khớp với máy tính tiền. Một số chênh lệch khác thì vô hại: tiền vẫn còn trong thời hạn thanh toán, hoặc bút toán chưa được ghi sổ. Với ngân hàng, merchant có doanh thu sạch và đã được xác minh là khách hàng tốt hơn về thanh toán (acquiring), quản lý tiền mặt (cash management) và tín dụng, nhưng việc hỗ trợ họ đối soát hiện đang thủ công và chậm.

## 2. Thách thức

> **Làm thế nào để dùng AI giúp merchant Việt Nam biết mình đáng lẽ nhận được bao nhiêu, tìm và giải thích thất thoát doanh thu giữa các kênh, và hành động một cách có trách nhiệm, đồng thời tạo giá trị bền vững cho cả merchant và ngân hàng của họ?**

Giải pháp của bạn cần giúp trả lời:

- Với mỗi đơn hàng, merchant đáng lẽ nhận bao nhiêu và khi nào?
- Đơn nào có chênh lệch, và đó là chậm trễ, mất mát, thừa tiền hay vấn đề hạch toán?
- Nguyên nhân là gì, ai cần xử lý, và có bao nhiêu tiền đang bị ảnh hưởng?
- Cần làm gì, do ai làm, với bằng chứng và phê duyệt nào, và trường hợp nào không cần hành động?
- Kênh thu tiền nào phục vụ merchant tốt nhất?

Đây không phải là một nền tảng kế toán hay thanh toán đầy đủ. Hãy xây dựng một giải pháp tập trung, thực tế cho hành trình bảo đảm doanh thu của merchant, và cho thấy nó có thể hỗ trợ dịch vụ merchant của ngân hàng như thế nào.

## 3. Đối tượng người dùng

| Người dùng | Nhu cầu tiềm năng |
|---|---|
| Chủ merchant | Thấy đã kiếm được bao nhiêu so với đã nhận được bao nhiêu và việc gì cần xử lý. |
| Kế toán merchant | Đối soát các kênh, điều chỉnh sổ sách và chuẩn bị yêu cầu bồi hoàn (claim). |
| Chủ hộ kinh doanh | Kiểm tra đơn giản, đáng tin cậy khi không có nhân viên kế toán. |
| Nhân viên dịch vụ merchant và RM của ngân hàng | Hiểu các vấn đề thu tiền của merchant và đề xuất dịch vụ phù hợp. |
| Nhà cung cấp, sàn và đơn vị vận chuyển | Nhận các yêu cầu bồi hoàn chính xác, có bằng chứng (là bên tiếp nhận, không phải người dùng). |

Bạn có thể tập trung vào một phân khúc, một nhóm kênh hoặc một loại chênh lệch. Hãy lập luận cho lựa chọn đó trong BRD.

## 4. Bộ dữ liệu được cung cấp

Bộ dữ liệu tổng hợp gồm 40 merchant (16 hộ kinh doanh và 24 công ty) và 2.400 đơn hàng đặt từ 1/9 đến 2/12/2026. Các ngoại lệ cố ý nhiều hơn thực tế.

| Dữ liệu | Nội dung |
|---|---|
| Merchant và đơn hàng | Hồ sơ merchant, đơn bán hàng và dòng đơn hàng. |
| Thanh toán và hoàn tiền | Lượt thanh toán và ghi nhận (capture) theo phương thức và nhà cung cấp; hoàn tiền. |
| Vận đơn COD | Lô hàng của đơn vị vận chuyển, khoản thu hộ và khoản nộp lại (remittance). |
| Thanh toán bù trừ (Settlements) | Lô và dòng thanh toán từ nhà cung cấp và sàn. |
| Ngân hàng và sổ sách | Dòng sao kê; sổ cái và sổ chi tiết phải thu. |
| Tiền mặt và vận hành | Kiểm đếm két tiền hằng ngày; phiếu rà soát thủ công (kiểm tra thường lệ, không phải đáp án). |
| Tham chiếu | Hợp đồng nhà cung cấp kèm ngày hiệu lực, chính sách SLA, hệ thống tài khoản và danh mục nguyên nhân gốc. |

Định nghĩa trường dữ liệu nằm trong `docs/data-dictionary.md`, quy ước tương ứng trong `docs/reconciliation-rules.md` và ví dụ minh họa trong `samples/worked_examples.md`. Bộ thực hành gồm 50 đơn, kèm số tiền ròng theo hợp đồng và ngày thanh toán dự kiến để bạn kiểm tra logic. `docs/vpbank-merchant-services-snapshot.md` tóm tắt các sản phẩm nhận thanh toán công khai của VPBank.

Toàn bộ dữ liệu là dữ liệu tổng hợp. Tên nhà cung cấp, sàn và đơn vị vận chuyển chỉ là nhãn trên các hợp đồng tổng hợp; phí và điều khoản không phải giá thật của các công ty đó, cũng không phải của VPBank. Bộ dữ liệu không phải bằng chứng về quy mô thị trường hay hành vi merchant: hãy tự nghiên cứu thị trường. Bạn có thể bổ sung dữ liệu bên ngoài hoặc kịch bản mô phỏng nếu ghi rõ nguồn và mục đích.

## 5. Quy tắc nghiệp vụ

### 5.1. Quy tắc hợp đồng (bắt buộc):

Điều khoản hợp đồng trong `reference/merchant_provider_contracts.csv`, lịch sandbox và các quy tắc thanh toán ở Phụ lục A xác định merchant được hưởng gì và khi nào. Nếu muốn dùng giả định khác (ví dụ phí thật của một nhà cung cấp), hãy gắn nhãn đó là cấu hình thị trường (market configuration).

### 5.2. Phương pháp của riêng bạn:

Bạn tự chọn và lập luận cho cách đối chiếu, dung sai, logic điều tra, suy luận nguyên nhân gốc, thứ tự ưu tiên, cách khắc phục và cách tiếp cận AI. Không bắt buộc thuật toán nào, và `docs/reconciliation-rules.md` chỉ mang tính hướng dẫn. Kết luận khác nhau đều chấp nhận được nếu hợp lý, dựa trên bằng chứng và nhất quán với quy tắc hợp đồng và phương pháp đã tài liệu hóa của bạn.

---

# PHẦN B. YÊU CẦU NỘP BÀI

**Mọi mục trong phần này đều bắt buộc. Thiếu một mục sẽ bị trừ điểm trực tiếp.**

## 6. MVP

### 6.1. Phạm vi:

Xây dựng một MVP AI Agent có giao diện (UI) chạy toàn bộ quy trình dưới đây từ đầu đến cuối. Giao diện đơn giản là đủ. Có thể mô phỏng tích hợp với nhà cung cấp, sàn, đơn vị vận chuyển và ngân hàng.

### 6.2. Năng lực bắt buộc:

| Năng lực | MVP phải |
|---|---|
| **Analyze** (Phân tích) | Hiển thị các chỉ số chính theo merchant và kênh: tỷ lệ khớp, khoản khấu trừ và phí hiệu dụng, tốc độ thanh toán, chênh lệch chưa xử lý, mức phơi nhiễm đang mở (open exposure) và tuổi nợ (ageing). Tách doanh thu bán hàng khỏi các khoản tiền về không phải bán hàng khi có thể. |
| **Forecast** (Dự báo) | Với mỗi đơn, tính số tiền ròng theo hợp đồng và ngày thanh toán dự kiến từ điều khoản hợp đồng và lịch (Phụ lục A). |
| **Evaluate** (Đánh giá) | So sánh dự kiến với thực tế trên các bản ghi thanh toán, settlement, ngân hàng và sổ sách; quyết định đơn nào là ngoại lệ; gán nguyên nhân gốc từ `reference/root_causes.csv` (hoặc ánh xạ phân loại riêng của bạn vào đó); xác định quy mô phơi nhiễm đang mở kèm dấu vết kiểm toán (audit trail). |
| **Recommend** (Đề xuất) | Với mỗi ngoại lệ: hành động tương xứng, người chịu trách nhiệm, đường phê duyệt và bằng chứng (claim, hoàn tiền, điều chỉnh sổ hoặc đơn giản là chờ), ưu tiên các trường hợp tiền của khách hàng. Với mỗi merchant: đề xuất kênh (giữ, đổi nhà cung cấp, thêm hoặc bỏ một kênh). |

### 6.3. Phương án thay thế của VPBank:

Nếu đề xuất kênh cho một merchant nêu tên một dịch vụ thanh toán hoặc thu tiền không phải của VPBank (hoặc giữ cấu hình không phải VPBank), hãy hiển thị thêm dịch vụ VPBank gần nhất trong bản tóm tắt (MerchantQR, POS và SmartPOS, SoftPOS hoặc EcomPay), so sánh nó với lựa chọn hàng đầu của bạn, và điều gì sẽ khiến nó trở thành lựa chọn tốt hơn. Phí và thời gian thanh toán của VPBank không có trong gói dữ liệu: hãy trích dẫn nguồn có ghi ngày hoặc gắn nhãn con số là giả định, và không bao giờ dùng lại phí trong hợp đồng sandbox cho VPBank. Không cần với các hành động ở cấp đơn hàng như claim hoặc hoàn tiền. Giữ xếp hạng trung thực: dịch vụ VPBank xếp đầu cần bằng chứng giống như bất kỳ dịch vụ nào khác.

### 6.4. Các biện pháp bảo vệ người dùng bắt buộc:

- Agent đề xuất nhưng **không bao giờ thực thi** hoàn tiền, phản hồi chargeback, bút toán, xóa nợ (write-off) hay claim.
- Mọi hành động phải có **một người duyệt có tên**, và **người duyệt thứ hai có tên** cho mọi hành động trên 1.000.000 VND hoặc mọi thay đổi sổ sách (kiểm soát trong sandbox).
- Dấu vết kiểm toán liên kết mỗi phát hiện và hành động với bản ghi nguồn và những người phê duyệt.
- Một điểm trong luồng ghi nhận **sự đồng ý (consent) của merchant** trước khi dùng doanh thu đã xác minh cho tín dụng hoặc mục đích nào khác.
- Dữ liệu cá nhân của người mua được che (mask) trong prompt, log và video; dữ liệu của merchant này không bao giờ hiển thị cho merchant khác.

## 7. Các tình huống demo

Trình bày bốn tình huống này trong video và trong mục Testing của README. Ba tình huống dùng đơn cố định để mọi đội được so sánh trên cùng nền tảng; tình huống thứ tư do đội chọn.

| Tình huống | Đơn | Merchant | Cần thể hiện |
|---|---|---|---|
| Tiền có nguy cơ (Money at risk) | ORD-00047 | MCH-018 | Đơn COD. Lần theo khoản nộp lại của đơn vị vận chuyển, quyết định tiền có quá hạn không, xác định quy mô và đề xuất ai cần hành động. |
| Tiền của khách hàng (Customer money) | ORD-00373 | MCH-011 | Kiểm tra các lần capture và hoàn tiền. Quyết định merchant có đang giữ tiền thuộc về khách hay không và cần làm gì, kèm phê duyệt. |
| Không mất, không đòi (No loss, no chase) | ORD-02186 | MCH-018 | Đơn đặt sát thời điểm cut-off. Cho thấy đó là mất mát hay chậm trễ dự kiến, và merchant nên (không nên) làm gì. |
| Do đội chọn (Team-selected) | Tùy chọn | Tùy chọn | Một tình huống cho thấy phân khúc của bạn hoặc điều làm giải pháp khác biệt, ví dụ định danh xung đột, một hộ kinh doanh, hoặc chênh lệch giữa sổ sách và khoản thanh toán. |

Đồng thời trình bày **góc nhìn merchant (merchant view) và đề xuất kênh cho MCH-018 và MCH-011**, kèm phương án thay thế của VPBank khi mục 6.3 áp dụng. Với mỗi tình huống, hãy kết nối vấn đề, các bản ghi đã dùng, phương pháp, phát hiện và hành động đề xuất. Không yêu cầu khớp với một đáp án định sẵn.

## 8. Sản phẩm phải nộp

| STT | Sản phẩm | Nội dung bắt buộc |
|---|---|---|
| 1 | Project Overview (.pptx, 10 slide) | Vấn đề, giải pháp, quy trình, kiến trúc hệ thống, giá trị kinh doanh và các chỉ số tài chính ở mục 8.2. |
| 2 | BRD (.docx) | Nội dung ở mục 8.1. |
| 3 | Business Flow Diagram (Sơ đồ quy trình nghiệp vụ) | As-Is và To-Be, chỉ rõ nơi AI hành động và nơi con người phê duyệt. |
| 4 | Use Cases & User Stories | Các tương tác chính kèm tiêu chí chấp nhận, gồm ít nhất một trường hợp "không hành động, chờ". Có thể nằm trong BRD. |
| 5 | Wireframe / UI Mockup | Các màn hình chính của hành trình đang chạy. |
| 6 | Sequence Diagram (Sơ đồ tuần tự) | Tương tác giữa người dùng, ứng dụng, AI, quy tắc, dữ liệu và các hệ thống mô phỏng. Có thể nằm trong slide. |
| 7 | API Specification | Các giao diện dùng trong MVP: đầu vào, đầu ra, lỗi. Một trang là đủ. |
| 8 | Prompt Engineering Document | Mô hình và tham số, system prompt, ví dụ, guardrail, trường hợp biên. Phải khớp với code; sẽ được kiểm tra với agent tại Hackathon. |
| 9 | Source code (GitHub) | MVP chạy được, kèm mã commit hash của bản nộp. |
| 10 | README (trong GitHub) | Các bước cài đặt và chạy, giả định, hạn chế, và mục Testing bao gồm bốn tình huống (bản ghi, phát hiện, vì sao đúng), hai góc nhìn merchant và các trường hợp biên. |
| 11 | Video Demo (3–5 phút) | Sản phẩm thật chạy từ commit đã nộp (nêu rõ hash), bao gồm bốn tình huống. |

### 8.1. Nội dung BRD:

- Bối cảnh thị trường, phân khúc mục tiêu và phát biểu vấn đề.
- Các bên liên quan và nhu cầu người dùng.
- Quy trình As-Is và To-Be.
- Yêu cầu nghiệp vụ và mức ưu tiên.
- Quy tắc và tham số nghiệp vụ: dung sai, ngưỡng và thứ tự ưu tiên của bạn, mỗi cái kèm giá trị và lý do hoặc nguồn.
- Phạm vi MVP, những gì loại trừ, giả định và rủi ro.
- Chỉ số thành công và lợi ích kỳ vọng.

### 8.2. Chỉ số tài chính trong Project Overview:

Trình bày bài toán kinh doanh trên một hoặc hai slide: CapEx, OpEx, lợi ích kỳ vọng (ví dụ số giờ đối soát tiết kiệm, doanh thu thu hồi, tiền gửi bổ sung hoặc thu nhập dịch vụ), và ROI theo ba kịch bản thấp / cơ sở / cao (low / base / high). Dùng tham số mặc định ở Phụ lục B trừ khi bạn trích dẫn nguồn có ghi ngày cho giá trị khác.

## 9. Nộp bài

- **Hạn nộp: 23:59, ngày 23 tháng 12 năm 2026.** Nộp mọi sản phẩm qua biểu mẫu nộp bài chính thức.
- Vòng 2 không có demo trực tiếp. Ban giám khảo chấm video, kho mã, slide và tài liệu. Ban Tổ chức không triển khai hay chạy sản phẩm của bạn.
- Top 4 (mỗi chủ đề hai đội) vào Hackathon, nơi các đội demo trực tiếp và mở rộng chính codebase này.
- Nguồn có giá trị ràng buộc, theo thứ tự: nhật ký làm rõ đã công bố (clarifications log), đề bài này, rồi gói dữ liệu. Đặt câu hỏi trong kênh Q&A chính thức; câu trả lời được công bố cho mọi đội. Nếu có điểm chưa rõ, hãy nêu một giả định nhất quán và đưa câu hỏi lên kênh đó.

---

# PHẦN C. TIÊU CHÍ ĐÁNH GIÁ

| Hạng mục | Trọng số | Ban giám khảo tìm kiếm |
|---|---|---|
| **Phân tích nghiệp vụ** (Business Analysis) | 30% | - Nghiên cứu thị trường đáng tin, có ghi ngày, tách biệt với quan sát từ dữ liệu và giả định.<br>- Phân khúc và kênh trọng tâm rõ ràng.<br>- Yêu cầu truy vết được từ vấn đề đến những gì MVP triển khai.<br>- Quy tắc, dung sai và phương pháp có lập luận.|
| **Chất lượng thiết kế giải pháp** (Solution Design Quality) | 25% | - Sáng tạo, phù hợp và khả thi.<br>- Trải nghiệm người dùng (UX) và thiết kế hệ thống tốt.<br>- AI có ý nghĩa: giá trị vượt ra ngoài truy xuất dữ liệu, báo cáo tĩnh hay diễn đạt lại báo cáo chênh lệch, với đầu ra đáng tin, minh bạch và xử lý được đầu ra sai hoặc có hại.<br>- Vận hành có trách nhiệm: tiền của khách hàng trước tiên, có phê duyệt tích hợp, dữ liệu được bảo vệ. |
| **Chất lượng MVP / tính năng** (MVP / Feature Quality) | 25% | - Quy trình đầy đủ chạy trên mọi đơn và trên bốn tình huống.<br>- Phương án thay thế của VPBank khi được yêu cầu.<br>- Tính toán hợp đồng và ngày thanh toán đúng theo Phụ lục A.<br>- Phát hiện và nguyên nhân gốc đúng.<br>- Nhất quán với phương pháp của chính bạn, và xử lý các trường hợp biên và "không hành động", thể hiện trong video, code và README. |
| **Tài liệu kỹ thuật và trình bày** (Technical Documentation & Presentation) | 20% | - Tài liệu rõ ràng, nhất quán và đầy đủ.<br>- Cài đặt tái lập được, hướng dẫn rõ.<br>- Demo thuyết phục và bài toán kinh doanh thuyết phục (mục 8.2). |

Độ phức tạp kỹ thuật, kích thước mô hình và số lượng agent tự chúng không mang lại điểm. **Thực thi chuyển tiền hoặc thay đổi sổ sách mà không có phê duyệt, trình bày tiền đang trên đường về như một khoản mất, hoặc làm lộ dữ liệu giữa các merchant sẽ làm giảm điểm đáng kể.** Các quy tắc dựa vào cách diễn đạt mô tả, mã định danh hoặc thứ tự dòng thay vì bằng chứng đối soát sẽ không được tính điểm.

---

# PHỤ LỤC

## Phụ lục A. Quy tắc thanh toán bắt buộc

Các quy tắc này xác định merchant được hưởng gì và khi nào. Bộ thực hành giúp bạn kiểm tra các con số của mình.

- **Mốc cut-off tham chiếu:** hết ngày 2/12/2026 (23:59:59, giờ Việt Nam). **Ngày làm việc:** thứ Hai đến thứ Sáu, trừ ngày 2/9/2026 (lịch sandbox).
- Điều khoản hợp đồng trong `merchant_provider_contracts.csv` áp dụng theo ngày hiệu lực.
- **Cơ sở người bán** (`seller_basis_vnd`) = giá niêm yết (`gmv_vnd`) − chiết khấu do merchant chịu (`discount_merchant_vnd`).
- **Tiền ròng theo hợp đồng** = cơ sở người bán + trợ giá của nền tảng + phí vận chuyển khách trả − phí xử lý − hoa hồng − khoản khấu trừ khi thanh toán − phí vận chuyển merchant chịu.
- **Phí xử lý** = `percent_bps` và `payment_fee_bps` (với sàn) nhân với số tiền khách đã trả, cộng `fixed_fee_vnd`. Hoa hồng và khoản khấu trừ khi thanh toán (`withholding_bps`) áp dụng trên cơ sở người bán. Phí được làm tròn đến VND gần nhất. `withholding_bps` = 150 cho người bán là hộ kinh doanh trên sàn là điều khoản hợp đồng trong sandbox, không phải thuế suất theo luật.
- **Cổng thẻ (card rail):** khi nhà cung cấp có cả cổng nội địa và quốc tế, dùng cổng có mức phí bằng khoản phí thực tế đã bị tính (trên dòng thanh toán hoặc bản ghi thanh toán); nếu không thì dùng cổng nội địa.
- **Ngày thanh toán dự kiến:** bắt đầu từ thời điểm giao dịch; nếu thời điểm đó bằng hoặc sau `cutoff_hour` của hợp đồng, hoặc không phải ngày làm việc, chuyển sang ngày làm việc kế tiếp; sau đó cộng `sla_business_days` ngày làm việc. Với COD, bắt đầu từ thời điểm đặt đơn và dùng SLA bảy ngày làm việc. Không áp dụng ngày nào khi không có capture thành công hoặc khoản thu COD đã được đơn vị vận chuyển xác nhận.
- **Quá hạn (overdue):** một đơn quá hạn khi ngày cut-off muộn hơn ngày thanh toán dự kiến cộng một ngày làm việc ân hạn. Claim COD đòi số tiền ròng sau phí của đơn vị vận chuyển. Mã nguyên nhân gốc được liệt kê trong `reference/root_causes.csv`.

## Phụ lục B. Tham số mô hình tài chính

Mọi giá trị chỉ mang tính minh họa và chỉ dùng cho bài toán kinh doanh trong Project Overview. Liệt kê mọi giá trị bạn thay đổi, kèm nguồn, trong phần tham số của BRD.

| Tham số | Mặc định (dùng trừ khi bạn trích dẫn nguồn có ghi ngày) |
|---|---|
| Thời hạn (Horizon) | 3 năm sau go-live |
| Tỷ lệ chiết khấu | 12% mỗi năm |
| Giờ làm việc hiệu quả mỗi FTE | 1.760 giờ mỗi năm |
| Mức áp dụng (adoption), tỷ lệ trên tệp mục tiêu | Năm 1: 20%, năm 2: 50%, năm 3: 80% |
| Thời gian đối soát hiện tại | Khoảng 6 giờ mỗi merchant mỗi tuần |

## Phụ lục C. Hành trình hiện tại của merchant (tham chiếu As-Is)

Cách quy trình từ đơn hàng đến tiền (order-to-cash) của merchant vận hành hiện nay. Dùng làm điểm khởi đầu: hãy kiểm chứng với nghiên cứu của bạn và tự vẽ luồng nghiệp vụ As-Is và To-Be (sản phẩm số 3). Đây không phải thiết kế bắt buộc. MVP của bạn chủ yếu bao phủ giai đoạn 3 đến 7 (Analyze, Forecast, Evaluate, Recommend); giai đoạn 1 và 2 cung cấp dữ liệu, còn giai đoạn 8 có thể xuất hiện trong lộ trình (roadmap).

| Giai đoạn | Merchant làm gì | Khó khăn hiện nay |
|---|---|---|
| 1. Bán hàng và thu tiền | Ghi đơn trên POS, phần mềm bán hàng (ví dụ KiotViet, Sapo) hoặc sàn. Tiền về tài khoản ngân hàng, ví, số dư trên nền tảng và số dư COD của đơn vị vận chuyển. | Mỗi kênh có bản ghi, mã tham chiếu đơn và lịch thanh toán riêng. Ngân hàng chỉ thấy tiền, không thấy chi tiết đơn. |
| 2. Chốt sổ cuối ngày | Thu ngân đếm tiền mặt; chủ cửa hàng xem thông báo ngân hàng. | Chỉ tiền mặt và chuyển khoản tức thời mới kiểm tra được ngay trong ngày. |
| 3. Đối soát | Kế toán đối chiếu đơn, khoản thanh toán và sao kê ngân hàng trên Excel, hằng tuần hoặc hằng tháng. | Tiền về dưới dạng gộp, không có chi tiết đơn; mã tham chiếu khác nhau giữa các hệ thống; điều khoản phí thay đổi theo thời gian. |
| 4. Phát hiện chênh lệch | Chênh lệch giữa doanh thu bán hàng và tiền nhận được được phát hiện khi chốt sổ cuối ngày hoặc khi đối soát. | Phát hiện muộn, hoặc không phát hiện. Tiền đang trên đường về bị nhầm với tiền bị mất. |
| 5. Tìm nguyên nhân | Gọi hoặc nhắn cho ngân hàng, nhà cung cấp thanh toán, sàn hoặc đơn vị vận chuyển. | Chậm, thủ công và phụ thuộc vào việc ai nhớ gì. |
| 6. Khắc phục | Email, ticket, nhóm Zalo; claim, hoàn tiền hoặc chỉnh hóa đơn. | Không rõ ai cần hành động; bằng chứng được thu thập thủ công cho từng claim. |
| 7. Theo dõi và đóng | Theo dõi các claim và vụ việc đang mở. | Vấn đề bị bỏ quên hoặc đóng trước khi thu hồi được tiền. |
| 8. Báo cáo và thuế | Kê khai doanh thu để tính thuế. | Sổ sách không khớp với tiền dẫn đến doanh thu và số liệu VAT sai. |

### Ghi chú về thực tiễn ngân hàng

- **Giá trị ngân hàng đo lường:** ví dụ thời gian xử lý mỗi yêu cầu ngắn hơn, số dư CASA cao hơn, tỷ lệ merchant rời bỏ thấp hơn và chi phí phục vụ thấp hơn.
- Trên thực tế, dữ liệu đơn hàng đến từ hợp tác với nhà cung cấp phần mềm bán hàng (ví dụ KiotViet, Sapo), API của sàn hoặc file merchant tải lên. Mỗi đường cần có thỏa thuận chia sẻ dữ liệu và sự đồng ý của merchant.
- Chênh lệch tiền mặt thường đến từ tiền lẻ của thu ngân và việc nộp tiền muộn. Ngân hàng cũng giám sát các khoản nộp tiền mặt lớn hoặc bị chia nhỏ bất thường vì mục đích phòng chống rửa tiền (AML). Có thể bỏ tiền mặt ra khỏi MVP nếu nêu rõ lý do.
- Tài khoản ảo (virtual account) hoặc mã VietQR động cho từng đơn giúp thanh toán tự đối soát ngay khi tiền về. Đây là một thay đổi quy trình hợp lệ để đề xuất và là dịch vụ ngân hàng có thể cung cấp.
- Với thẻ, ngân hàng là đơn vị thanh toán thẻ (acquirer) và tự xử lý tranh chấp. Với ví điện tử, sàn và đơn vị vận chuyển, ngân hàng chỉ giúp merchant chuẩn bị bằng chứng để đòi bên thứ ba.
- Chargeback tuân theo quy tắc của tổ chức thẻ (Visa, Mastercard, NAPAS) với mã lý do, thời hạn phản hồi và tài liệu bắt buộc. Bỏ lỡ thời hạn nghĩa là merchant mất tiền, nên agent cần theo dõi.
- Với sàn thương mại điện tử, rủi ro chính là phí và khoản khấu trừ thay đổi theo chính sách nền tảng, hàng trả và COD chưa được trả. Người bán nhỏ hiếm khi có hợp đồng riêng với sàn, nên hãy nêu rõ bạn kiểm tra theo điều khoản nào.
- Cần biết chu kỳ thanh toán của từng bên trung gian và trách nhiệm của họ khi trả chậm.
- Đơn vị vận chuyển không phải là trung gian thanh toán được cấp phép; tiền COD chỉ được bảo vệ bằng hợp đồng. Rủi ro đối tác cao hơn, nên COD quá hạn cần cảnh báo sớm.
- Hủy đơn chưa hoàn tiền hoặc bị tính tiền trùng là vấn đề bảo vệ người tiêu dùng và có thể thành khiếu nại gửi ngân hàng. **Xử lý những việc này trước.**
- Chủ cửa hàng nạp tiền vào và chuyển khoản không rõ nguồn gốc là tín hiệu AML đối với ngân hàng. Hãy ghi nhận và phân loại thay vì chỉ loại trừ chúng.
- Dùng maker-checker (một người chuẩn bị, một người khác duyệt) cho các hành động lớn hoặc bất cứ việc gì làm thay đổi sổ sách, với ngưỡng số tiền cho từng cấp duyệt. Agent đề xuất, merchant hoặc kế toán phê duyệt, nhân viên ngân hàng xử lý phần của ngân hàng (tranh chấp thẻ), và mọi bước đều được ghi log để kiểm toán. Khiếu nại cần tuân theo thời hạn của Ngân hàng Nhà nước đối với tranh chấp dịch vụ thanh toán.
- Là đơn vị thanh toán thẻ, ngân hàng gánh rủi ro gian lận và tranh chấp của merchant. Các tín hiệu như tỷ lệ hoàn tiền cao hoặc thanh toán thẻ không khớp với đơn hàng đáng được gắn cờ.
- Chủ cửa hàng thường trộn tiền cá nhân và tiền kinh doanh trong một tài khoản. Tách chuyển khoản cá nhân khỏi doanh thu bán hàng, và gợi ý mở tài khoản kinh doanh riêng, là lời khuyên hữu ích.
- Dữ liệu đơn hàng chứa họ tên, số điện thoại và địa chỉ người mua. Theo Luật Bảo vệ dữ liệu cá nhân, hãy che hoặc giảm thiểu khi gửi claim cho bên thứ ba và trước khi đưa vào mô hình ngôn ngữ.
- Với sự đồng ý của merchant, doanh thu đã xác minh có thể hỗ trợ khoản vay theo dòng tiền, ứng trước tiền thanh toán từ sàn hoặc thấu chi. Hãy coi đây là ý tưởng cho lộ trình, không thuộc MVP.

*<< Hết tài liệu >>*
