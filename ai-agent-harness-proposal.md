# DOSANA — Đề xuất Contextual AI Assistant và Agent Harness

> Cập nhật 18/12/2026. Đề xuất mở rộng kiến trúc và trải nghiệm sản phẩm dành cho nhóm DOSANA. Thiết kế này cần được tích hợp vào BRD và kiến trúc AI khi nhóm thống nhất phạm vi triển khai.
>
> Tài liệu nền gồm [kiến trúc AI hiện tại](../AI_ARCHITECTURE_FLOW.md), [BRD DOSANA v1.0](../BRD_DOSANA_v1.0.md) và [Customer Journey xử lý sai lệch doanh thu](customer-journey-to-be.md).

## 1. Định hướng sản phẩm

Một chủ shop hoặc kế toán khi sử dụng phần mềm mới phải học ý nghĩa các chỉ số, cách lọc dữ liệu, cách tìm chứng từ và quy trình xử lý sai lệch. DOSANA nên có một **AI Assistant hiểu ngữ cảnh ứng dụng**, giúp người dùng hỏi trực tiếp bằng tiếng Việt ngay tại màn hình đang làm việc và tiếp tục cuộc hội thoại khi chuyển sang công việc khác.

Ý tưởng lấy cảm hứng từ Rovo Chat của Atlassian, nơi người dùng có thể bổ sung nội dung đang xem vào ngữ cảnh, tham chiếu nội dung khác và đặt câu hỏi tiếp nối. DOSANA có thể áp dụng trải nghiệm này cho dữ liệu doanh thu, đối soát, hồ sơ xử lý và quy trình của merchant. [Tài liệu Rovo Chat](https://support.atlassian.com/rovo/docs/using-rovo-chat/).

Trợ lý nên đáp ứng bốn nhu cầu chính.

- **Hiểu trang hiện tại.** Trợ lý biết người dùng đang ở cửa hàng nào, màn hình nào, đơn/hồ sơ nào và đang áp dụng bộ lọc gì. Ví dụ người dùng hỏi “Tại sao đơn này vẫn bị báo thiếu tiền?” ngay ở màn hình chi tiết đơn.
- **Hỏi đáp tiếp nối.** Người dùng có thể yêu cầu giải thích rõ hơn về kết quả AI, hỏi căn cứ của một con số, yêu cầu tìm thêm chứng từ hoặc phản biện một kết luận.
- **Truy vấn xuyên màn hình.** Người dùng đang xem chi tiết một đơn vẫn có thể hỏi số hồ sơ mới hoặc đã giải quyết trong tháng, hoặc yêu cầu tổng hợp chỉ số của một kênh bán hàng. Trợ lý lấy số liệu từ chức năng tương ứng của DOSANA và đính kèm liên kết để xem chi tiết.
- **Điều tra lại khi có nghi vấn.** Khi người dùng cho rằng kết quả đối soát của Backend hoặc lời giải thích của AI chưa đúng, System 2 có thể sử dụng công cụ tính toán, truy vết dữ liệu và nhiều Agent điều tra độc lập để tìm bằng chứng bổ sung.

Lợi thế sản phẩm nằm ở việc giúp merchant hiểu và giải quyết vấn đề dòng tiền ngay trong quy trình nghiệp vụ. Nhóm có thể sử dụng LLM sẵn có và Agent Harness mã nguồn mở, tập trung công sức vào data integration, luật đối soát, công cụ nghiệp vụ, kiểm chứng dữ liệu và trải nghiệm người dùng.

MVP có thể triển khai trợ lý trong giao diện DOSANA độc lập. Nếu DOSANA được tích hợp thành module trong Shop Thịnh Vượng hoặc VPBank NEOBiz ở giai đoạn tiếp theo, cùng một kiến trúc Backend và Assistant có thể phục vụ trải nghiệm nhúng sau khi VPBank xác nhận phương án tích hợp.

## 2. Trải nghiệm người dùng đề xuất

### 2.1 Vị trí và ngữ cảnh của trợ lý

Thêm nút **Hỏi AI** trên các màn hình DOSANA. Khi mở, người dùng có một bảng hội thoại bên cạnh nội dung chính, nhìn được ngữ cảnh mà AI đang sử dụng, chẳng hạn cửa hàng `MCH-011`, trang Chi tiết đơn, đơn `ORD-00373`, ngày đánh giá 02/12/2026.

Người dùng có thể giữ cuộc hội thoại khi chuyển trang, chọn một đơn hoặc hồ sơ khác để tham chiếu, hoặc chỉ định một phạm vi như “Danh sách vấn đề, tháng 11/2026”. Mỗi câu trả lời có các chỉ số, kỳ thống kê, nguồn bằng chứng và liên kết mở màn hình tương ứng khi dữ liệu đó cần được kiểm tra.

| Màn hình | Câu hỏi người dùng có thể đặt | AI cần biết hoặc lấy gì |
|---|---|---|
| SC-1 · Tổng quan | “Tháng này còn bao nhiêu tiền quá hạn? Bên nào đang giữ nhiều nhất?” | Số liệu tổng hợp đã được Backend tính theo merchant, kỳ, kênh, bên giữ tiền. |
| SC-2 · Danh sách đơn lệch | “Từ 01/11 đến 30/11 có bao nhiêu hồ sơ mới, bao nhiêu đã giải quyết?” | Lịch sử tạo/đóng hồ sơ, kỳ và các bộ lọc áp dụng. |
| SC-3 · Chi tiết đơn | “Vì sao đơn này bị thiếu tiền?”, “Phí này tính theo hợp đồng nào?”, “Em kiểm tra lại giúp anh.” | Đơn đang xem, dữ liệu đối soát, phiên bản hợp đồng, chứng từ, giải thích trước đó và yêu cầu điều tra lại nếu có. |
| SC-4 · Hàng chờ duyệt | “Hồ sơ này còn thiếu cấp duyệt nào? Vì sao cần hai người?” | Trạng thái duyệt, ma trận phê duyệt, lý do và vai trò được phép xem. |
| SC-5 · Đề xuất kênh và VPBank | “Căn cứ nào cho thấy kênh này phù hợp hơn? Biểu phí đang dùng có hiệu lực từ ngày nào?” | Kết quả chấm kênh từ Backend và tài liệu còn hiệu lực trong RAG. |
| SC-6 · Ghi nhận đồng ý | “Nếu tắt chia sẻ dữ liệu, RM sẽ xem được những gì?” | Phạm vi đồng ý hiện tại, quy định phân quyền và hướng dẫn sử dụng. |
| SC-7 · Góc nhìn RM (P1) | “Những cửa hàng được phân công có vấn đề dòng tiền nào đáng chú ý?” | Chỉ số tổng hợp của các merchant mà RM được phân công và đã đồng ý chia sẻ. |

### 2.2 Hội thoại xuyên màn hình và phản biện AI

Ví dụ tại SC-3, người dùng đang xem đơn `ORD-00373`.

1. Người dùng hỏi “Vì sao phải hoàn 931.000đ trong khi màn hình ghi đang giữ thừa 922.807đ?”. Trợ lý lấy hai giao dịch thu thành công, phí và exposure đã được Backend tính, sau đó giải thích khoản hoàn cho khách theo số tiền thu trùng và khoản giữ thừa ròng sau phí.
2. Người dùng hỏi tiếp “Anh nghĩ khoản này đã hoàn rồi, kiểm tra lại giao dịch và sao kê giúp anh”. Trợ lý đọc các bằng chứng liên quan ở dữ liệu mới nhất được phép sử dụng. Nếu có nghi vấn về việc ghép giao dịch hoặc kết luận đối soát, người dùng có thể kích hoạt phiên điều tra System 2 ngay trong hội thoại.
3. Người dùng hỏi “Thế trong tháng 11 shop này có bao nhiêu vấn đề đã được xử lý?”. Trợ lý giữ ngữ cảnh cửa hàng, chuyển sang công cụ thống kê hồ sơ của SC-2, trả kết quả cùng phạm vi thời gian và liên kết mở danh sách tương ứng.

Như vậy, người dùng có thể học cách sử dụng DOSANA thông qua công việc thực tế và yêu cầu AI kiểm tra sâu hơn ngay khi phát hiện điểm bất thường. Những thao tác xem bằng chứng, kiểm tra nháp, duyệt, gửi và xác nhận đóng tiếp tục đi qua quy trình nghiệp vụ của ứng dụng.

## 3. Kiến trúc tổng thể

Kiến trúc hiện tại có ba luồng AI nghiệp vụ với System 1 nhanh, System 2 suy luận sâu bằng RAG và cổng hậu kiểm chung. Đề xuất bổ sung một lớp hội thoại nhận ngữ cảnh trang ở phía trên các luồng đó, một nhóm công cụ đọc dữ liệu thống nhất và một Agent Harness điều tra chuyên sâu trong System 2. Backend tiếp tục là nơi xác lập số liệu, kết quả đối soát, quyền hạn và trạng thái hồ sơ chính thức.

```mermaid
flowchart TB
    USER["Chủ shop / Kế toán / RM"] --> UI["DOSANA UI - Hỏi AI<br/>Trang, đơn, hồ sơ, bộ lọc, hội thoại"]
    UI --> BE["Backend<br/>Auth, quyền, consent, context, audit"]
    BE --> ROUTER{"Điều phối yêu cầu"}
    ROUTER -->|Thống kê, trạng thái, tra cứu| TOOLS["Công cụ đọc dữ liệu nghiệp vụ"]
    ROUTER -->|Giải thích, hỏi tiếp, tư vấn, nháp| S1["System 1 / System 2 hiện tại<br/>Các luồng AI có cấu trúc"]
    ROUTER -->|Nghi vấn hoặc yêu cầu kiểm tra lại| HARNESS["System 2 - Agent Harness<br/>Codex CLI + sandbox + context"]
    S1 --> TOOLS
    S1 --> RAG[("RAG<br/>Playbook, hướng dẫn, tài liệu VPBank")]
    HARNESS --> AGENTS["Agent A / Agent B<br/>Điều tra độc lập, reflection, voting"]
    HARNESS -->|Công cụ qua gateway| TOOLS
    AGENTS --> SNAP[("Snapshot dữ liệu được cấp quyền<br/>Read-only + phiên bản + nguồn gốc")]
    AGENTS --> RAG
    SOURCE["CSV, ngân hàng, sàn, POS, cổng thanh toán, COD"] --> INGEST["Ingestion<br/>Chuẩn hóa, kiểm lỗi, trùng, che PII"]
    INGEST --> POOL[("Data Pool<br/>Dữ liệu giao dịch, hợp đồng, chứng từ")]
    POOL --> RULE["Backend Reconciliation Engine"]
    RULE --> CASES[("Kết quả đối soát, hồ sơ, lịch sử sự kiện")]
    POOL --> SNAP
    CASES --> SNAP
    BE -.->|Cấp phạm vi và phiên bản| SNAP
    POOL --> TOOLS
    CASES --> TOOLS
    TOOLS --> VERIFY["Backend kiểm chứng số liệu, nguồn, quyền và chính sách"]
    S1 --> VERIFY
    AGENTS --> VERIFY
    VERIFY -->|Câu trả lời, nguồn, liên kết, báo cáo điều tra| UI
    VERIFY -->|Nếu có đề xuất sửa dữ liệu hoặc luật| REVIEW["Người phụ trách kiểm tra và xác nhận"]
    REVIEW --> RULE
```

### 3.1 Điều phối theo độ phức tạp

| Nhóm yêu cầu | Cách xử lý | Ví dụ |
|---|---|---|
| Số liệu và trạng thái rõ ràng | Backend chạy truy vấn xác định. System 1 có thể nhận diện ý định, chọn công cụ và diễn đạt kết quả. | Bao nhiêu hồ sơ mới, bao nhiêu đã đóng, bao nhiêu đang chờ duyệt. |
| Giải thích và tư vấn theo ngữ cảnh | Tận dụng System 1 và System 2 hiện tại, gọi công cụ lấy dữ kiện và RAG khi cần. | Giải thích phí, nguyên nhân chênh lệch, căn cứ khuyến nghị kênh, hỏi tiếp về bản nháp. |
| Điều tra phức tạp hoặc người dùng yêu cầu tính lại | System 2 mở phiên Agent Harness với snapshot dữ liệu, công cụ tính toán, reflection và các Agent điều tra. | Nghi ngờ ghép nhầm giao dịch, phí sai biểu, kết quả Backend thiếu bằng chứng. |

Các yêu cầu thống kê thông thường nên được xử lý bằng truy vấn trực tiếp vì có kết quả xác định và chi phí thấp. Agent Harness được dành cho các ca thực sự cần nghiên cứu nhiều nguồn hoặc kiểm tra giả thuyết.

### 3.2 Data Pool kết hợp công cụ nghiệp vụ

| Thành phần | Thiết kế đề xuất |
|---|---|
| Data Pool | Tập trung dữ liệu đơn hàng, payment, refund, COD, settlement, sao kê, hợp đồng, sổ và kết quả đối soát theo mô hình dữ liệu chung. Mỗi bản ghi giữ ID nguồn, phiên bản dữ liệu, thời điểm nghiệp vụ, thời điểm nạp và liên kết về chứng từ. |
| API và connector | Lớp ingestion nhận CSV trong MVP. Về sau lấy dữ liệu từ API, webhook hoặc báo cáo của từng nhà cung cấp theo quyền merchant, đưa về Data Pool và xử lý nạp lại idempotent. |
| Công cụ đọc dữ liệu | Các API/backend service lấy số liệu đã tính, trạng thái hồ sơ, phiên bản hợp đồng, chứng từ và chạy các hàm tài chính đã kiểm chứng. Backend áp quyền truy cập cho từng lần gọi. |
| Agent snapshot | Khi cần điều tra, Backend tạo một tập dữ liệu có phạm vi đủ cho đơn/hồ sơ được hỏi, cùng mốc đánh giá, phiên bản luật và ID nguồn. Dữ liệu cá nhân được che hoặc loại bỏ trước khi snapshot được đưa vào sandbox. |
| RAG | Tra cứu sổ tay quy tắc, định nghĩa nghiệp vụ, hướng dẫn sử dụng và tài liệu/biểu phí VPBank theo ngày hiệu lực. Số liệu giao dịch, phép tính và thống kê lấy từ công cụ có cấu trúc. |

Với bộ dữ liệu cuộc thi gồm 2.400 đơn và 40 merchant, SQLite hiện có hoặc Postgres của ứng dụng cùng lớp xuất snapshot SQLite/DuckDB/Parquet là đủ để xây dựng prototype. Data Lake/Lakehouse có thể là bước phát triển khi số merchant, lịch sử và số nguồn dữ liệu tăng mạnh. Ngay từ đầu nên thiết kế chuẩn dữ liệu, lineage, phiên bản và connector để có thể mở rộng tầng lưu trữ.

Phương án hợp lý cho DOSANA là **Data Pool dùng chung + công cụ nghiệp vụ có kiểm soát + sandbox tính toán theo yêu cầu**. Công cụ gọi API phục vụ số liệu chính thức và lấy chứng từ cần thiết. Sandbox cho phép Agent tự triển khai các phép lọc, nối bảng, lập giả thuyết và kiểm tra bằng những cách độc lập trên cùng bản dữ liệu đã cấp quyền. Khi cần dữ liệu mới từ bên ngoài, Backend tiếp nhận qua connector hợp lệ rồi tạo snapshot phiên bản mới cho phiên điều tra.

## 4. Quản lý ngữ cảnh và công cụ cho AI Assistant

### 4.1 Page context và conversation context

Frontend đăng ký ngữ cảnh có cấu trúc cho từng màn hình. Mỗi lần gửi câu hỏi, thông tin trang hiện tại được cập nhật để trợ lý phân biệt đối tượng đang xem và đối tượng được nhắc đến trong hội thoại.

| Ngữ cảnh | Dữ liệu |
|---|---|
| Phiên người dùng | Danh tính, vai trò, quyền, merchant được cấp quyền và trạng thái đồng ý do Backend xác định từ phiên đăng nhập. |
| Trang hiện tại | `screen_id`, `order_id` hoặc `case_id` nếu có, bộ lọc đang áp dụng, kỳ dữ liệu, ngày đánh giá, chế độ chuẩn/mô phỏng. |
| Hội thoại | `thread_id`, các đối tượng đã tham chiếu, câu hỏi tiếp nối, kết quả và bằng chứng đã xác minh, tóm tắt phiên trước khi rút gọn context. |
| Trang hoặc đối tượng được hỏi | Tham chiếu do người dùng chọn hoặc nêu rõ trong câu hỏi, ví dụ danh sách hồ sơ toàn cửa hàng trong tháng 11. Backend giải quyết tham chiếu bằng các công cụ được phép. |
| Phiên bản dữ liệu | `snapshot_id` hoặc `data_version`, ngày đánh giá, `rule_version`, thời điểm có dữ liệu mới nhất. |

Khi người dùng nhắc đến một màn hình, đơn, hồ sơ hoặc kỳ cụ thể, trợ lý sẽ ưu tiên tham chiếu được nêu rõ. Các câu như “đơn này” hoặc “theo bộ lọc hiện tại” sử dụng page context trước. Thông tin từ cuộc hội thoại giúp hiểu các câu hỏi tiếp nối. Khi còn nhiều đối tượng có thể được hiểu theo câu hỏi, trợ lý đề nghị người dùng xác định đối tượng.

Backend kiểm tra mỗi tham chiếu và phạm vi công cụ. Khi đổi merchant, đổi quyền hoặc thu hồi đồng ý, phạm vi phiên và dữ liệu đã nhớ được đánh giá lại. Hội thoại của RM chỉ sử dụng dữ liệu tổng hợp được phép xem. Các trường dữ liệu có cấu trúc và đã che PII được sử dụng thay cho việc đưa toàn bộ nội dung DOM hoặc bảng giao dịch vào prompt.

### 4.2 API hội thoại đề xuất

Bổ sung `POST /api/assistant/query` ở Backend để tiếp nhận câu hỏi, phân giải context, điều phối công cụ và tận dụng sáu endpoint `/v1/*` hiện tại của AI Service. Đây là giao diện API đề xuất cho nhóm triển khai, có thể điều chỉnh theo API spec thực tế.

```json
{
  "thread_id": "thread-example-01",
  "question": "Từ 01/11 đến 30/11/2026 có bao nhiêu hồ sơ mới và đã giải quyết?",
  "page_context": {
    "screen_id": "SC-3",
    "merchant_id": "MCH-011",
    "order_id": "ORD-00373",
    "as_of_date": "2026-12-02",
    "mode": "standard"
  },
  "target_context": {
    "screen_id": "SC-2",
    "period": { "from": "2026-11-01", "to": "2026-11-30" }
  }
}
```

`merchant_id` trong yêu cầu là merchant mà người dùng đang đề cập. Backend xác thực quyền bằng phiên đăng nhập và tự cấp phạm vi khi gọi công cụ. `target_context` là tùy chọn, được phân giải từ bộ chọn tham chiếu hoặc ý định người dùng. Một nút “Kiểm tra lại” có thể gửi ý định điều tra tường minh cùng đơn/hồ sơ đang xem.

Đầu ra nên có `status` (`answered`, `needs_clarification`, `needs_review`, `investigating`, `denied`), `answer`, `facts` có kiểu dữ liệu, `filters_used`, `evidence_refs`, liên kết `navigation`, phiên bản dữ liệu và `investigation_id` nếu yêu cầu cần điều tra nền. Frontend lấy các chỉ số hiển thị từ `facts` đã được kiểm chứng.

### 4.3 Danh mục công cụ đề xuất

| Công cụ | Chức năng |
|---|---|
| `get_case_stats` | Đếm hồ sơ tạo mới, đã đóng, còn mở tại một thời điểm theo cửa hàng, ngày và bộ lọc. |
| `get_case_detail` | Lấy trạng thái, nguyên nhân, số tiền, hành động và các sự kiện của hồ sơ/đơn được phép xem. |
| `get_period_metrics` | Lấy chỉ số tổng quan, bản đồ tiền, số đang về, số quá hạn và báo cáo theo kỳ do Backend tính. |
| `get_approval_status` | Lấy số cấp duyệt cần thiết, cấp đang chờ và điều kiện phê duyệt. |
| `get_channel_metrics` | Lấy kết quả chấm kênh, cơ sở so sánh và các tiêu chí thiếu bằng chứng. |
| `get_contract_rule`, `calculate_expected_payout` | Tra hợp đồng theo hiệu lực và sử dụng hàm tính số tiền/ngày dự kiến trong thư viện luật của Backend. |
| `get_evidence`, `find_payment_candidates`, `trace_settlement_bank` | Truy vết bản ghi payment, refund, settlement, sao kê hoặc dữ liệu liên quan đến case. |
| `search_knowledge` | Tra cứu quy tắc, tài liệu VPBank và hướng dẫn tính năng theo ngữ cảnh. |
| `python_exec` và truy vấn DuckDB/SQL trong sandbox | Phân tích sâu trên snapshot read-only, kiểm tra phép nối, bản ghi trùng, chênh lệch và giả thuyết. |

Tên công cụ mang tính đề xuất. Ưu tiên tái sử dụng service và hàm hiện hữu trong Backend. Tool gateway kiểm tra schema, merchant scope, chế độ dữ liệu, quyền, consent và giới hạn kết quả ở mỗi lần gọi. Trong một investigation job, công cụ tra cứu và tính toán phải sử dụng dữ liệu và luật tương ứng với snapshot của job. Agent chỉ nhận các công cụ đọc/điều tra và kết quả phù hợp với vai trò người dùng.

### 4.4 Quy ước thống kê hồ sơ

Để trả lời chính xác câu hỏi “trong khoảng thời gian ABC–XYZ có bao nhiêu vấn đề mới và bao nhiêu đã được resolved”, Backend cần lịch sử sự kiện vòng đời hồ sơ, gồm `case_id`, loại sự kiện, thời điểm, người thực hiện, trạng thái và phiên bản dữ liệu tương ứng. Nhật ký chỉ ghi thêm tại BR-22 là nguồn có thể tái sử dụng. Thống kê vòng đời DOSANA dựa vào các sự kiện phát sinh trong chính hệ thống. Để demo, nhóm có thể tạo và đóng một số hồ sơ qua quy trình MVP, hoặc chuẩn bị lịch sử vòng đời có đánh dấu mô phỏng. Dữ liệu `ops_tickets.csv` cần được diễn giải theo nghiệp vụ nguồn.

- **Mới tạo (`new_created`)** là số `case_id` khác nhau được mở lần đầu trong kỳ.
- **Đã giải quyết (`resolved`)** là số `case_id` khác nhau được chuyển sang `Đã đóng` trong kỳ sau khi Q4 xác nhận bằng chứng. Chỉ số bao gồm hồ sơ đã mở từ kỳ trước. Các trạng thái `Đã duyệt`, `Đã gửi`, `Đang theo dõi` và `Chờ xác nhận đóng` vẫn thuộc vòng đời chưa kết thúc.
- **Còn mở cuối kỳ (`open_at_end`)** là số hồ sơ đã được mở trước hoặc trong kỳ và chưa đóng tính đến hết ngày cuối kỳ, xác định từ lịch sử trạng thái tại thời điểm đó.
- Kỳ ngày được tính theo múi giờ Việt Nam (+07:00), từ 00:00 ngày bắt đầu đến trước 00:00 ngày sau ngày kết thúc. Thống kê vòng đời sử dụng thời điểm sự kiện hồ sơ, độc lập với ngày đặt đơn và ngày đánh giá payout. Kết quả mô phỏng có phạm vi dữ liệu/lịch sử riêng.
- Bộ lọc về cửa hàng, kênh, loại nguyên nhân và đội phụ trách được áp dụng theo ý định. Với câu hỏi so sánh mới tạo và đã giải quyết, hai chỉ số sử dụng định nghĩa trạng thái tương ứng. Trợ lý hiển thị kỳ và bộ lọc thực sự dùng, kể cả khi truy vấn một trang khác.
- Khi dữ liệu lịch sử chưa đủ để xác định kết quả, công cụ trả thông tin về mức độ bao phủ hoặc `needs_review`. Giá trị 0 chỉ được xác nhận khi có dữ liệu đầy đủ cho phạm vi truy vấn. `NONE` và `IN_TRANSIT` không phát sinh hồ sơ sai lệch để đưa vào số đếm.

**Ví dụ minh họa cách đếm** với ba hồ sơ giả định, kỳ 01/11–30/11/2026.

| Hồ sơ | Ngày tạo | Ngày đóng |
|---|---|---|
| A | 20/10/2026 | 02/11/2026 |
| B | 10/11/2026 | Còn mở |
| C | 15/11/2026 | 20/11/2026 |

Kết quả minh họa của kỳ là **2 hồ sơ mới (B, C), 2 hồ sơ đã giải quyết (A, C), 1 hồ sơ còn mở cuối kỳ (B)**. Trong số hồ sơ được tạo riêng trong tháng 11, có 1 hồ sơ đã đóng trước khi kết thúc kỳ (C).

## 5. Nâng cấp System 2 bằng Agent Harness

### 5.1 Tận dụng Codex CLI làm runtime cho Agent Harness

Đề xuất sử dụng một fork của **OpenAI Codex CLI** làm runtime cho Agent điều tra. Codex CLI đã có vòng lặp model–tool, điều phối phiên, quản lý context, compaction và cơ chế chạy headless. Nhóm có thể khởi đầu với một phiên bản được pin, gọi `codex exec` theo từng investigation job rồi bổ sung các thành phần cần thiết của DOSANA vào fork. Codex CLI mã nguồn mở được cấp phép Apache 2.0. Khi phân phối bản sửa đổi, cần giữ các thông báo bản quyền, giấy phép và NOTICE áp dụng, đồng thời ghi nhận thay đổi theo điều khoản giấy phép. [Codex CLI LICENSE](https://github.com/openai/codex/blob/main/LICENSE), [tài liệu chạy non-interactive](https://developers.openai.com/codex/noninteractive).

Trên runtime này, DOSANA phát triển domain prompt, các tool nghiệp vụ, snapshot dữ liệu, Python kernel trong sandbox và pipeline multi-agent voting theo yêu cầu đối soát. Agent tận dụng vòng lặp sử dụng công cụ và quản lý context của Codex CLI để điều tra, còn kết quả nghiệp vụ chính thức được xác lập qua các phép kiểm và bộ luật Backend.

### 5.2 Phân tích các cơ chế tối ưu trong mã nguồn Codex CLI

Phân tích này dựa trên việc đọc trực tiếp mã nguồn upstream tại commit `c52c62b` ngày 18/12/2026. Các cơ chế dưới đây là những thành phần cụ thể có thể tái sử dụng hoặc điều chỉnh cho bài toán điều tra dữ liệu. Phiên bản triển khai thực tế cần được pin và kiểm tra các feature/provider tương ứng. [Mã nguồn Codex CLI tại phiên bản đối chiếu](https://github.com/openai/codex/tree/c52c62b6ba14fa7ff487096c9dab5fe525b551d2).

| Cơ chế | Codex CLI triển khai như thế nào | Áp dụng cho DOSANA |
|---|---|---|
| Vòng lặp model–tool và streaming | `session/turn.rs` chuẩn bị prompt, lấy kết quả streaming, đưa tool call vào hàng future và ghi kết quả trở lại history để tiếp tục lấy mẫu khi cần. `stream_events_utils.rs` xử lý từng tool call đã nhận xong, có thể bắt đầu xử lý công cụ trước khi toàn bộ phản hồi hoàn tất, tùy chế độ xử lý. [Agent loop](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/session/turn.rs#L3681-L3699), [dispatch](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/stream_events_utils.rs#L392-L430). | Tái sử dụng vòng lặp này để Agent tự tìm bằng chứng, gọi công cụ, kiểm tra và tiếp tục truy vấn. UI có thể hiện tiến độ thông qua sự kiện thay vì đợi toàn bộ cuộc điều tra kết thúc. |
| Chạy tool song song | `ToolCallRuntime` kiểm tra `tool_supports_parallel`. Các tool được đánh dấu hỗ trợ song song nhận shared read lock, nhóm cần độc quyền nhận write lock. Kết quả được thu qua `FuturesOrdered`. [Parallel runtime](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/parallel.rs#L325-L359), [thu kết quả](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/session/turn.rs#L3182-L3193). | Sau khi xác định đơn, tra hợp đồng, danh sách payment/refund và trạng thái hồ sơ đồng thời. Những phép ghép phụ thuộc dữ liệu chạy sau khi có đủ đầu vào. Các lần gọi dùng chung phạm vi và phiên bản snapshot. |
| Context theo từng lớp và cập nhật phần thay đổi | `WorldStateSection` lưu snapshot có kiểu của từng phần ngữ cảnh. Ví dụ `AgentsMdSection.render_diff` bỏ qua phần giống phiên trước và phát thông báo cập nhật hoặc gỡ bỏ chỉ dẫn khi thay đổi. Codex có thể giữ các chỉ dẫn nền tách khỏi context động của phiên. [World state](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/context/world_state/mod.rs#L376-L444), [AGENTS.md diff](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/context/world_state/agents_md.rs#L44-L79). | Giữ domain prompt, catalog, quyền và luật phiên bản ổn định. Khi người dùng chuyển trang, chỉ bổ sung context trang/đơn/bộ lọc mới và đánh dấu phạm vi cũ hết hiệu lực. Giảm nội dung lặp lại trong lịch sử của trợ lý. |
| Giới hạn đầu ra tool và lịch sử | `ContextManager` áp dụng truncation cho kết quả tool lưu trong lịch sử đang hoạt động, duy trì cặp tool call/output hợp lệ. Lượng token được kết hợp từ usage đã báo và ước lượng phần mới. Hàm ước lượng chuỗi hiện dùng khoảng 4 byte/token. Dữ liệu rollout đầy đủ có thể được lưu riêng khỏi history đã cắt. [History](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/context_manager/history.rs#L897-L958), [token accounting](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/context_manager/history.rs#L1392-L1434), [ước lượng token](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/utils/string/src/truncate.rs#L91-L105). | Giới hạn `tool_output_token_limit`, lọc dữ liệu tại tool và trả các trường thực sự cần thiết. Với tiếng Việt, ID và số tiền, nên kiểm tra/đếm bằng tokenizer của model thực tế. Giữ chứng từ ở Data Pool, tool trả số liệu tóm tắt và ID nguồn. Nhật ký điều tra của DOSANA lưu bằng chứng có kiểm soát thay vì sao nguyên rollout. |
| Context compaction có ngân sách | `context_window.rs` hỗ trợ phạm vi tính ngưỡng trên tổng context hoặc phần thân sau prefix (`BodyAfterPrefix`), đồng thời kiểm giới hạn context đầy đủ của model. Luồng compaction thường tạo tóm tắt, giữ các tin nhắn được chọn và lắp lại context hiện hành. Template compaction yêu cầu ghi tiến độ, quyết định, ràng buộc, việc còn lại và dữ liệu thiết yếu. Mã nguồn cũng có chế độ token-budget tạo cửa sổ context mới qua lifecycle compaction, bỏ qua lượt sinh tóm tắt của model. [Ngưỡng context](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/session/context_window.rs#L117-L173), [compact](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/compact.rs#L754-L800), [template](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/prompts/templates/compact/prompt.md), [token-budget compaction](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/compact_token_budget.rs#L16-L39). | Cấu hình `model_context_window`, `model_auto_compact_token_limit` theo model thật. Giữ checkpoint có cấu trúc theo case gồm bằng chứng đã kiểm, giả thuyết, phép tính, phiên bản và việc cần làm tiếp. Có thể dùng vòng đời compaction để bắt đầu cửa sổ mới từ checkpoint khi dữ liệu điều tra đã được lưu bằng cấu trúc xác định. |
| Prompt cache và request gia tăng | `ModelClient` giữ trạng thái phiên, gửi `prompt_cache_key` và tái sử dụng kết nối. Với Responses WebSocket tương thích, Codex prewarm bằng request `generate=false` và chỉ gửi phần input tăng thêm cùng `previous_response_id` khi phần lịch sử cũ khớp và cấu hình liên quan giữ nguyên. Khi không thỏa điều kiện, client quay về payload đầy đủ. [Model client](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/client.rs#L1-L26), [cache key](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/client.rs#L858-L879), [incremental request](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/client.rs#L1983-L2047). | Giữ prefix chung (domain prompt, tool schema, catalog) ổn định và nối câu hỏi/context mới ở cuối. Tái sử dụng phiên cho các lần hỏi tiếp của cùng người dùng và phạm vi quyền. Prefix caching giúp giảm prefill nếu inference server hỗ trợ. Kiểm tra cache hit/cached tokens để xác định hiệu quả thực tế. |
| Nạp tool theo nhu cầu | Khi bật tool search, Codex đăng ký MCP tools ở chế độ `Deferred`, giữ mô tả namespace trong ngân sách ký tự và tìm các schema cần dùng theo truy vấn. Handler xây chỉ mục tìm kiếm khi cần và tái sử dụng những định nghĩa tool còn tương đương. [MCP tool exposure](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/mcp_tool_exposure.rs#L150-L202), [tool search](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/handlers/tool_search.rs#L362-L414), [schema budget](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/context/world_state/tools_budget.rs#L1-L31). | MVP có thể nạp sẵn vài tool thiết yếu. Khi có nhiều connector/kênh, chỉ đưa catalog ngắn vào context và nạp schema của nhóm `reconciliation`, `case_stats`, `approval` hoặc `knowledge` theo ý định. Giảm kích thước prompt và số lựa chọn gây nhiễu cho model nhỏ. |
| Thực thi code và quản lý phiên công cụ | Upstream có unified exec với giới hạn đầu ra và process ID, MCP runtime có prewarm/cache tool catalog. Code Mode, một bề mặt công cụ thử nghiệm trong phiên bản đối chiếu, chạy code JavaScript trong cell, gọi các tool lồng nhau qua runtime và giới hạn đầu ra của cell. [Unified exec](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs#L227-L288), [MCP prewarm](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/session/mcp_prewarm.rs#L36-L88), [Code Mode](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/code_mode/execute_handler.rs#L128-L164), [phiên và tool lồng](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/code_mode/mod.rs#L247-L363). | Cung cấp Python/DuckDB kernel qua MCP để giữ biến và bảng trung gian trong cùng job. Cho Agent chạy một đoạn phân tích rồi chỉ gửi số hàng, chênh lệch và ID kết quả về model. Các phép lọc, join, group-by có thể hoàn tất trong một lần tool call. Cân nhắc Code Mode nếu cần điều phối nhiều API bên trong một tool call. |
| Sandbox và kiểm soát thực thi | Backend sandbox Linux của Codex dùng Bubblewrap, mặc định filesystem chỉ đọc, cấp thêm thư mục ghi và có thể tách network namespace bằng `--unshare-net`. [Linux sandbox](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/linux-sandbox/src/bwrap.rs#L1-L11), [network namespace](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/linux-sandbox/src/bwrap.rs#L322-L334). | Tạo sandbox riêng theo job, mount một snapshot đã che dữ liệu tại `/data`, cấp `/work` cho tệp tạm, giới hạn tài nguyên và tắt mạng của Python kernel. Agent đọc công cụ nghiệp vụ qua gateway được cấp quyền. |
| Multi-agent và điều phối độc lập | Codex có các tool spawn/wait/message và cấu hình giới hạn phiên Agent đồng thời. Với MultiAgent V2, `fork_turns` cho phép chọn kế thừa lịch sử hoặc một phiên bắt đầu từ nhiệm vụ mới. [Agent tool spec](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/handlers/multi_agents_spec.rs#L120-L182), [fork policy](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs#L239-L255), [agent config](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/config/src/config_toml.rs#L829-L843). | Dùng các phiên độc lập với `fork_turns=none` hoặc tạo hai job riêng, cấp cùng snapshot và task riêng cho mỗi Agent. Giới hạn số Agent, reasoning effort và ngân sách. DOSANA bổ sung bộ chuẩn hóa lời giải, voting có kiểm chứng và điều kiện dừng ở mục 6. |
| Review độc lập và reflection | `ReviewTask` của Codex khởi chạy phiên sub-agent riêng, cấp review rubric, giới hạn tool và hỗ trợ chọn review model. Rubric yêu cầu phát hiện lỗi có căn cứ, chỉ vị trí bằng chứng, mức độ ảnh hưởng và kết luận theo JSON schema. [Review task](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tasks/review.rs#L62-L119), [Review rubric](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/prompts/templates/review/rubric.md#L10-L25), [Review output](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/prompts/templates/review/rubric.md#L67-L89). | Tận dụng mẫu reviewer độc lập để đánh giá báo cáo điều tra. Reviewer kiểm tra giả thuyết, phép tính, nguồn nào xác nhận được, phần còn thiếu và tác động nghiệp vụ. Dùng model phù hợp mức độ khó. Kết quả vẫn phải qua verifier xác định trước khi phát hành. |
| Job headless và đo hiệu năng | `codex exec` hỗ trợ stream event JSONL, JSON Schema cho câu trả lời cuối và chế độ ephemeral. Mã nguồn còn ghi token usage (cached input, output, reasoning tokens) và thời gian inference, tool, overhead theo critical path khi tính năng tương ứng được bật. [Exec CLI](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/exec/src/cli.rs#L88-L137), [turn timing](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/turn_timing.rs#L38-L64), [token usage](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/protocol/src/protocol.rs#L2657-L2674). | Backend chạy worker `codex exec --json --output-schema ...` để nhận sự kiện có cấu trúc, hiển thị tiến độ và kiểm schema trước khi trả kết quả. Đo cụ thể lượt model, token, cache hit, thời gian tool và compaction để tối ưu theo từng loại case. |

Các tối ưu trên tác động vào những phần chi phí khác nhau. Tool filtering và compaction giảm kích thước context. Prefix cache và request gia tăng giảm phần xử lý/truyền context lặp lại khi được provider hỗ trợ. Parallel tools và thực thi code tập trung giảm thời gian đợi và số lượt model–tool. Điều phối nhiều Agent cho phép phân bổ thêm ngân sách đúng lúc cần điều tra. Có thể tận dụng các cơ chế này ngay cả khi thay model ở tầng inference.

### 5.3 Các thành phần DOSANA cần bổ sung trên nền runtime

| Thành phần | Phương án |
|---|---|
| Runtime / orchestration | Dùng một phiên Codex CLI cho từng investigation, quản lý worker và ngân sách chung của job tại Backend. Pin runtime, môi trường thực thi và tool schema. Dùng JSONL/JSON Schema để kết nối vào hệ thống hiện tại. |
| Sandbox | Mỗi Agent có tiến trình/phiên và thư mục làm việc riêng. Dùng sandbox hệ điều hành hoặc container giới hạn tài nguyên, mount `/data` read-only và cho phép ghi tệp tạm vào `/work`. Python kernel chạy với network tắt và môi trường đã loại credential. Runtime giữ kết nối model ở lớp điều phối được quản lý. Chỉ cấp các công cụ đã được duyệt, vô hiệu hóa shell tổng quát khi dùng Python kernel/MCP. |
| Persistent Python kernel | Expose công cụ thực thi Python qua MCP, chẳng hạn MCP stdio. Agent dùng được Pandas, DuckDB/SQL và giữ biến/kết quả trung gian giữa các lần gọi tool trong cùng phiên. Các hàm tính đã kiểm chứng của DOSANA được cung cấp khi cần đối chiếu quy tắc. |
| Data catalog | Mô tả bảng, kiểu dữ liệu, quan hệ khóa, ý nghĩa trường, ngày hiệu lực, các điều kiện thiếu dữ liệu và phiên bản của snapshot. Agent dùng catalog để truy vết đúng bảng và khóa nghiệp vụ đã được cấp. |
| Context management | Tái sử dụng context manager và lifecycle compaction, bổ sung page context, checkpoint điều tra có kiểu và điều chỉnh token budget theo tokenizer tiếng Việt/model local. Mỗi investigation giữ cùng `snapshot_id` và `rule_version`. |
| Reasoning và reflection | Agent lập kế hoạch tra cứu, chạy công cụ, kiểm tra kết quả, thử giả thuyết khác và tự đánh giá mức đủ bằng chứng trước khi nộp kết luận. Reflection tập trung vào nguồn dữ liệu, các phép nối, tính toán và sai sót có thể có. |
| Verification | Code và các hàm Backend kiểm lại nguồn, điều khoản, số tiền, ngày, điều kiện khớp và giới hạn nghiệp vụ. Kết quả điều tra có schema riêng, có thể truy về phép kiểm và bản ghi nguồn. |

Model được chọn phải hỗ trợ giao thức, tool calling và cơ chế sử dụng của phiên bản Codex CLI. Mã nguồn upstream cho phép cấu hình provider và endpoint riêng qua `model_provider`, `model_providers`, `base_url` và `wire_api`. Adapter Gemini REST trong kiến trúc hiện tại cần được đánh giá riêng nếu muốn dùng chung với runtime này. Một điểm cần chú ý khi dùng model local là metadata fallback của Codex tại phiên bản đối chiếu đặt context window 272.000 token. DOSANA phải cấp giá trị `model_context_window`, ngưỡng compaction và tool-output budget phù hợp model thực tế. Cấu hình OSS provider mặc định có `supports_websockets = false`, nên cần đánh giá riêng khả năng transport gia tăng và prefix caching của inference server. [Model provider](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/model-provider-info/src/lib.rs#L122-L165), [model config overrides](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/models-manager/src/model_info.rs#L20-L51), [fallback model metadata](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/models-manager/src/model_info.rs#L118-L137), [OSS provider](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/model-provider-info/src/lib.rs#L946-L970).

### 5.4 Phân tích và tùy biến prompt của Codex

Các prompt của Codex nằm trong `models-manager/prompt.md`, `models-manager/models.json` và các template theo chức năng. Prompt tổ chức công việc thành việc hiểu ngữ cảnh, lập kế hoạch khi nhiều bước, sử dụng công cụ, kiểm tra kết quả, xử lý lỗi và tiếp tục đến khi đạt mục tiêu. Prompt riêng theo model và các template chuyên biệt hỗ trợ khả năng thực thi của từng chế độ. Từ đó, DOSANA có thể giữ cách làm việc dựa trên bằng chứng và chuyển các chỉ dẫn về coding sang chỉ dẫn điều tra giao dịch. Mã nguồn cho phép override base prompt qua `model_instructions_file`, khai báo `compact_prompt` và thiết lập `model_reasoning_effort` theo model hỗ trợ. [Prompt nền](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/models-manager/prompt.md), [model-specific prompts](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/models-manager/models.json), [cấu hình](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/config/src/config_toml.rs#L284-L289), [reasoning effort](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/config/src/config_toml.rs#L418).

| Nhóm chỉ dẫn | Nội dung cần có |
|---|---|
| Domain system prompt | Thuật ngữ gross/net/exposure, quy tắc chọn hợp đồng, SLA/ân hạn, mã nguyên nhân, nguồn nào là căn cứ, quyền tư vấn, điều kiện duyệt, giới hạn PII. |
| Context prompt | Merchant được cấp quyền, đối tượng hiện tại, câu hỏi, kết quả Backend đang nghi vấn, ngày đánh giá, catalog và dữ liệu được phép đọc. |
| Solver prompt | Giao một cách tiếp cận hoặc giả thuyết điều tra cụ thể cho từng Agent, yêu cầu phép kiểm độc lập và trích ID nguồn. |
| Reflection prompt | Chuyển các nguyên tắc xác minh và hoàn thành công việc trong prompt Codex thành checklist điều tra bắt buộc cho kết quả đề xuất. Kiểm tra bản ghi trùng, cardinality của phép join, thiếu dữ liệu, kỳ hiệu lực, gross/net, dấu âm/dương, điều kiện payout và giả thuyết đối lập. Verifier của DOSANA đối chiếu kết quả bằng code/tool đã kiểm chứng. |
| Compaction prompt | Áp dụng cấu trúc checkpoint trong template compaction của Codex, thêm các trường `snapshot_id`, `rule_version`, danh sách `evidence_refs`, phép kiểm đã hoàn tất, giả định chưa xác minh và việc cần làm tiếp. |
| Output schema | Kết luận/giả thuyết, `facts`, `evidence_refs`, phép kiểm, phần thiếu bằng chứng, đề xuất bước tiếp theo và trạng thái xác minh. |

Prompt yêu cầu Agent kiểm tra dữ liệu bằng công cụ trước khi đưa ra kết luận. Nhật ký điều tra lưu được bằng chứng và các phép kiểm có ý nghĩa đối với người kiểm soát, cùng thông tin phiên bản và trạng thái xác minh. Điều này giúp người dùng hiểu kết luận được hình thành dựa trên căn cứ nào.

### 5.5 Ví dụ tối ưu một phiên điều tra

1. Khi người dùng yêu cầu kiểm tra lại `ORD-00373`, Backend tạo snapshot theo đúng merchant và cấp cho Agent prompt nền cùng context của đơn, kết quả đối soát và ID snapshot.
2. Agent lấy payment/refund, hợp đồng và dữ liệu hồ sơ bằng các tool đủ điều kiện chạy song song. Chỉ những kết quả liên quan tới đơn được đưa vào history.
3. Agent gọi một tool Python/DuckDB để kiểm tra số dòng thu thành công, liên kết các giao dịch theo mã cổng, đối chiếu tổng gross/net và phí. Tool trả các số liệu, phép kiểm và ID nguồn cần thiết. Bảng trung gian tiếp tục nằm trong sandbox cho lần truy vấn sau.
4. Nếu cần thêm một lượt model, runtime tiếp tục từ phiên đã có. Các prompt và schema ổn định có thể được cache. Khi context đạt ngưỡng, checkpoint lưu hai bản ghi thu trùng và các phép kiểm đã làm để phiên sau tập trung vào phần còn thiếu.
5. Verifier sử dụng nguồn và bộ luật để đánh giá giả thuyết. Nếu cần multi-agent voting, các Agent khác thực hiện điều tra độc lập theo cùng phạm vi và nộp kết quả có cấu trúc.

Nhờ vậy, phần dữ liệu lớn và phép tính được xử lý ở công cụ, lượng thông tin đưa vào mỗi lượt model được kiểm soát và các Agent chỉ tiêu tốn thêm lượt khi cần xác minh. Đây là cách tận dụng Codex CLI để nâng cao hiệu quả của hệ thống điều tra, cần được đo trên dữ liệu thực tế của DOSANA.

## 6. Multi-agent, Voting và vòng lặp điều tra lại

### 6.1 Khi nào kích hoạt

**Multi-agent được kích hoạt khi người dùng yêu cầu kiểm tra lại kết quả đối soát hoặc lời giải thích của AI, khi Backend có dấu hiệu ghép dữ liệu sai, hoặc khi các bằng chứng mâu thuẫn/chưa đủ để kết luận.** Mỗi Agent điều tra bằng một phương pháp hoặc giả thuyết khác nhau và có thể sử dụng sandbox để tính toán độc lập.

Ví dụ một Agent đi từ đơn hàng → payment → settlement → sao kê để kiểm tra tiền thực nhận. Agent còn lại bắt đầu từ sao kê và các lô settlement, truy ngược về đơn rồi đối chiếu hợp đồng. Có thể sử dụng Pandas cho một Agent và DuckDB/SQL cho Agent còn lại để kiểm tra những lỗi khác nhau trong phép nối và tổng hợp.

### 6.2 Luồng xử lý

```mermaid
flowchart TD
    A["Người dùng yêu cầu kiểm tra lại / phát hiện bất thường"] --> B["Backend kiểm quyền và tạo investigation<br/>Chốt snapshot, ngày đánh giá, rule_version"]
    B --> C["Agent A<br/>Điều tra theo phương pháp A trong sandbox"]
    B --> D["Agent B<br/>Điều tra theo phương pháp B trong sandbox"]
    C --> E["Reflection và kết quả có cấu trúc A"]
    D --> F["Reflection và kết quả có cấu trúc B"]
    E --> G["Verifier<br/>Kiểm ID nguồn, phép tính, giả thuyết, luật"]
    F --> G
    G --> H{"Có kết luận được bằng chứng hỗ trợ?"}
    H -->|Hai Agent đồng thuận, đạt kiểm chứng| I["Kết luận điều tra / đề xuất có căn cứ"]
    H -->|Mâu thuẫn còn có thể kiểm tra| J["Agent C hoặc phép kiểm bổ sung<br/>Trong ngân sách job"]
    J --> G
    H -->|Thiếu bằng chứng hoặc hết ngân sách| K["Needs review<br/>Nêu phần chưa xác định và chứng từ cần bổ sung"]
    I --> L{"Có sai khác với Backend?"}
    L -->|Có| M["Báo sai khác, dẫn chứng và đề xuất chỉnh sửa"]
    L -->|Kết quả phù hợp| N["Giải thích đã kiểm chứng cho người dùng"]
    M --> O["Người có quyền kiểm tra dữ liệu / luật"]
    O --> P["Backend chạy đối soát lại theo phiên bản được xác nhận"]
    P --> N
    K --> N
```

### 6.3 Voting và kiểm chứng

1. **Điều tra độc lập.** Khởi đầu với hai Agent trên cùng snapshot và cùng phiên bản quy tắc, mỗi Agent có session riêng và phương pháp kiểm tra khác nhau. Các Agent nộp kết quả trước khi đọc lời giải của nhau.
2. **Reflection.** Mỗi Agent kiểm tra lại phép tính, tính toàn vẹn của phép ghép, giả định và chứng từ còn thiếu. Kết quả trả về theo schema gồm giả thuyết, ID bằng chứng, số liệu đối chiếu và mức đủ căn cứ.
3. **Verification và Voting.** Chuẩn hóa các giả thuyết để so sánh, kiểm tra phép tính và nguồn bằng công cụ xác định. Điều kiện đề xuất kết luận là có ít nhất hai lời giải độc lập đồng thuận (2/2 hoặc 2/3), với các căn cứ thiết yếu đạt kiểm chứng.
4. **Xử lý bất đồng.** Nếu còn khả năng tìm thêm căn cứ, chạy một Agent thứ ba độc lập hoặc một lượt kiểm chứng tập trung vào điểm tranh chấp. Chỉ tính phiếu từ các lượt điều tra độc lập. Một lượt kiểm chứng bổ sung có nhiệm vụ xác minh bằng chứng. Các giả thuyết có đa số phiếu vẫn phải vượt qua kiểm chứng nguồn và quy tắc. Khi bằng chứng thiết yếu còn thiếu hoặc mâu thuẫn, trả `needs_review` cùng các khả năng và chứng từ cần bổ sung.

Voting phục vụ lựa chọn giả thuyết điều tra được hỗ trợ bởi bằng chứng. Số tiền thực nhận, số phải hoàn, ngày payout, mã lỗi chính thức và số cấp duyệt được xác lập bởi công cụ và bộ luật Backend. Log kết quả điều tra ghi các kiểm tra đã thực hiện, kết luận, ID nguồn, số lượt/phiếu hợp lệ và lý do cần người kiểm tra.

### 6.4 Vòng lặp sửa kết quả đối soát

Nếu hai Agent tìm thấy sai khác có căn cứ với kết quả Backend, hệ thống trả báo cáo chênh lệch cho người dùng, gồm kết quả hiện tại, bằng chứng mới, phép kiểm độc lập và đề xuất xác minh/sửa nguồn hoặc quy tắc. Người có quyền hoặc nhóm phụ trách nghiệp vụ xác nhận điều chỉnh. Backend chạy lại đối soát với phiên bản dữ liệu/quy tắc đã được chấp thuận, lưu vết kết quả cũ và mới, đồng thời đánh giá lại các giải thích/nháp/phê duyệt bị ảnh hưởng trước khi hồ sơ tiếp tục quy trình.

Một yêu cầu “kiểm tra lại” là một job điều tra tư vấn. Các hành động hoàn tiền, khiếu nại, ghi sổ, gửi và đóng hồ sơ vẫn sử dụng các quyền, khóa nghiệp vụ, chứng từ và luồng duyệt trong BRD.

### 6.5 Ví dụ điều tra ca mơ hồ trong bộ dữ liệu

Đơn `ORD-00223` của `MCH-028` là một tình huống có thể dùng để minh họa System 2 khi người dùng hỏi “Vì sao phí thẻ cao như vậy? Có chắc đã chọn đúng tuyến thẻ không?”.

| Bằng chứng | Giá trị từ bộ dữ liệu giả lập |
|---|---|
| Payment `PAY-000219` (OnePay, giao dịch `TXN-000217`) | Thu 286.000đ, phí thực thu 25.034đ. |
| Hợp đồng nội địa `CTR-0324` | 176 bps, phí tỷ lệ sau làm tròn 5.034đ. |
| Hợp đồng quốc tế `CTR-0325` | 275 bps, phí tỷ lệ 7.865đ. |
| Dòng phí settlement `STL-00166-002` | `payment_fee = -25034` theo hướng dòng quyết toán. |

Agent A tính phí theo hai biểu hợp đồng rồi đối chiếu với payment. Agent B kiểm tra từ settlement và giao dịch cổng về hợp đồng hiệu lực, xác minh số phí thực tế. Cả hai có thể phát hiện phí quan sát được chưa khớp biểu nội địa hoặc quốc tế. Tuyến thẻ thực tế vẫn cần chứng từ xác nhận từ nhà cung cấp. Theo quy tắc bộ đề, Backend có thể sử dụng tuyến nội địa như giả định để tính exposure và hiển thị rõ giả định ấy. Tập luyện tập để trống `contractual_net_vnd` của đơn này. [Quy tắc đối soát](reconciliation-rules.md), [tập luyện tập](../practice_set/practice_t2_payouts.csv), [payment](../data/payments.csv), [dòng settlement](../data/settlement_lines.csv), [hợp đồng](../reference/merchant_provider_contracts.csv).

Đây là trường hợp cần điều tra có kiểm chứng, vì nhiều Agent cùng đưa ra một đáp án về tuyến thẻ vẫn cần bằng chứng xác nhận tuyến thực tế. Giá trị của System 2 là tìm ra phần dữ liệu còn thiếu, định lượng sai khác có căn cứ và hướng dẫn người dùng kiểm tra bước tiếp theo.

## 7. Quyền hạn, độ trễ và vận hành

### 7.1 Kiểm soát quyền và nghiệp vụ

- Backend thực thi xác thực, phân quyền merchant, phạm vi RM, `ai_explanation` và `vpbank_sharing` theo BR-29/BR-30. Thu hồi đồng ý hoặc thay đổi quyền dẫn đến việc dừng/khóa truy cập phù hợp, kể cả đối với job đang chạy và kết quả đã lưu. Kiểm lại quyền khi trả kết quả cho UI.
- AI sử dụng tài khoản công cụ đọc dữ liệu, phạm vi sandbox và snapshot được giới hạn. Dữ liệu đầu vào, chứng từ và kết quả tool được xử lý như dữ liệu nghiệp vụ. Bộ điều phối giữ quyền cấp công cụ và kiểm tra tham số, kể cả khi dữ liệu chứa văn bản có nội dung giống chỉ dẫn cho AI.
- Kết quả `NONE` và `IN_TRANSIT` được xử lý theo khóa cứng của bộ luật. Nếu người dùng yêu cầu điều tra, Agent có thể kiểm tra bằng chứng và giả định trong phạm vi được phép. Mọi đề xuất hành động vẫn chịu điều kiện còn hạn, số tiền đã xác minh và phân loại chính thức.
- Mọi hành động thực thi sử dụng ma trận duyệt hiện hành, yêu cầu một người duyệt có tên, hai người khác nhau nếu trên 1.000.000đ hoặc có thay đổi sổ sách, áp dụng quy tắc maker-checker và khóa ở Backend. Q4 xác nhận đóng bằng chứng từ.
- Audit lưu `investigation_id`, người yêu cầu, phạm vi, phiên bản nguồn/luật, ID bằng chứng, phép kiểm, kết quả xác minh và các quyết định được cấp quyền. Dùng các trường quan sát cho phép trong `trace_meta`, thời lượng và trạng thái. Bảo vệ prompt, văn bản trả lời, chứng từ, khóa API và PII khỏi log quan sát theo kiến trúc hiện tại.

### 7.2 Thời gian phản hồi và chi phí

Giữ cách xử lý đồng bộ nhanh cho các luồng hiện tại có ngân sách System 1 ≤ 5 giây, System 2 ≤ 20 giây và tổng ≤ 25 giây ở tầng AI. Các chỉ số thống kê rõ ràng có thể trả bằng tool và mẫu diễn đạt. Hạ tầng Agent Harness nhiều lượt có độ trễ cần đo riêng.

Đề xuất triển khai phiên điều tra sâu dưới dạng job nền nếu khó bảo đảm thời hạn đồng bộ. Assistant trả trạng thái `investigating` và mã job, hiển thị kết quả đối soát đã xác minh hiện có, cho phép xem kết quả kiểm tra khi job hoàn thành. Backend kiểm tra lại phiên bản dữ liệu và quyền trước khi phát hành báo cáo. Nếu có dữ liệu hoặc luật mới, báo cáo cần ghi rõ snapshot đã dùng và cho phép kiểm tra lại trên phiên bản mới.

Khởi đầu với hai Agent song song và tối đa một lượt điều tra/kiểm chứng bổ sung cho mỗi job. Thiết lập ngân sách thời gian, model token, tool calls, dung lượng đầu ra, CPU, RAM và số job đồng thời. Khi gặp lỗi model, thiếu bằng chứng hoặc hết ngân sách, hệ thống trả kết quả đã kiểm chứng được và trạng thái cần xem xét. Cách này giới hạn chi phí điều tra và giữ tính sẵn sàng của các luồng đối soát thông thường.

## 8. Phạm vi phát triển đề xuất

| Giai đoạn | Hạng mục | Giá trị |
|---|---|---|
| Bổ sung MVP hướng sản phẩm | Nút Hỏi AI tại SC-2 và SC-3, page context, hội thoại tiếp nối, hỏi thống kê qua trang khác, tool đọc dữ liệu và cách hiển thị bằng chứng. Tận dụng các API hiện có. | Giảm công học và tìm kiếm trong phần mềm, demo trực tiếp ở các case có sẵn. |
| Prototype System 2 | Fork/pin Codex CLI, cấu hình domain prompt, tool Python/DuckDB sandbox, snapshot theo case, reflection, kết quả có bằng chứng. | Cho thấy Agent có khả năng điều tra dữ liệu và kiểm tra kết quả Backend. |
| Multi-agent có kiểm chứng | Hai Agent độc lập, voting, xử lý bất đồng, job điều tra, báo cáo sai khác, nối quy trình xác nhận và chạy lại Backend. | Tăng khả năng phát hiện lỗi đối soát và đưa ra giả thuyết cho ca mơ hồ theo yêu cầu người dùng. |
| Mở rộng sản phẩm | Context cho SC-1, SC-4–SC-7 theo BRD, connector API thật, mở rộng data pool, tích hợp module vào hệ sinh thái số VPBank khi khả thi. | Sử dụng trợ lý xuyên suốt quy trình và theo dữ liệu cập nhật. |
| Future · Local LLM và tối ưu inference | Triển khai Agent Harness, model inference và RAG trên hạ tầng nội bộ, kiểm soát đường truyền dữ liệu, tối ưu context, tool, quantization, batching, prefix cache và speculative decoding theo tải thực tế. | Giữ dữ liệu giao dịch và ngữ cảnh AI trong môi trường do DOSANA/VPBank kiểm soát, đồng thời tăng quyền chủ động về chi phí và công suất inference. |
| Tầm nhìn UI interaction | Agent có thể điều hướng trang, đặt bộ lọc, mở hồ sơ, chuẩn bị thao tác hoặc điền thông tin thông qua các công cụ ứng dụng được cấp quyền. | Hỗ trợ người dùng thao tác trực tiếp từ hội thoại. Các bước thực thi tài chính căn cứ vào quyền và phê duyệt của người dùng. |

Phạm vi ưu tiên của cuộc thi là trải nghiệm hỏi đáp có ngữ cảnh, thống kê chính xác và một số ca điều tra có bằng chứng. Đưa phần UI interaction mở rộng vào roadmap. Các yêu cầu P0 bắt buộc của đề bài và BRD vẫn là điều kiện trước khi mở rộng tính năng. [Đề bài Hack4Biz](<../H4B S1_Round 2_Topic 2_Case.pdf>).

### 8.1 Điểm cần cập nhật khi tích hợp vào kiến trúc hiện tại

| Phần hiện có | Bổ sung đề xuất |
|---|---|
| Frontend SC-2, SC-3, các màn hình khác theo giai đoạn | Component Assistant dùng chung, page context registry, bộ chọn tham chiếu và liên kết màn hình có bộ lọc. |
| Backend | API hội thoại, bộ phân giải context, tool đọc dữ liệu, thống kê từ case events, snapshot theo quyền, quản lý investigation job và audit. |
| FastSlowHarness / AI Service | Giữ các workflow JSON hiện tại, sử dụng chúng cho hội thoại theo ngữ cảnh, bổ sung đường gọi agent runtime cho yêu cầu điều tra. |
| System 2 | Agent Harness dựa trên Codex CLI, sandbox, tool nghiệp vụ, prompt theo miền, context management, reflection, multi-agent và verification. |
| BRD BR-18, AI Architecture mục 0 | Mở rộng phạm vi từ ba luồng AI cố định thành trợ lý hội thoại có công cụ và ngữ cảnh, giới hạn câu hỏi trong nghiệp vụ DOSANA. Duy trì hậu kiểm số liệu, chỉ cấp công cụ đọc/điều tra và giới hạn dữ liệu gửi model. |

### 8.2 Future — Local LLM và tối ưu inference

**Mục tiêu ưu tiên của local LLM là giữ dữ liệu giao dịch, sao kê, hợp đồng, chứng từ và nội dung hội thoại trong hạ tầng do DOSANA hoặc VPBank quản lý.** Với mô hình inference qua API, ngữ cảnh và kết quả tool cần được truyền tới endpoint của nhà cung cấp model theo phạm vi dữ liệu được phép. Hướng mở rộng self-host cho phép toàn bộ quá trình đọc bằng chứng, lập giả thuyết, tính toán và sinh câu trả lời diễn ra trong mạng nội bộ, giảm việc đưa dữ liệu doanh nghiệp ra ngoài hệ thống.

Phần lớn các ca truy vết doanh thu có mục tiêu nghiệp vụ rõ ràng, chẳng hạn tìm payment của một đơn, nối payment với settlement và sao kê, kiểm tra biểu phí theo ngày hiệu lực, tính chênh lệch hoặc phát hiện giao dịch thu trùng. Khi Data Pool đã chuẩn hóa tốt và Backend cung cấp các công cụ phù hợp, Agent chủ yếu cần chọn đúng công cụ, thực hiện các bước điều tra và diễn giải kết quả. Đây là nhóm tác vụ phù hợp để thử nghiệm LLM có kích thước nhỏ hơn, tự triển khai trên máy chủ của DOSANA hoặc hạ tầng riêng của VPBank. Các ca thiếu chứng từ, liên kết mơ hồ và sai khác giữa nguồn vẫn cần kiểm tra nhiều giả thuyết và có thể cần người phụ trách xác nhận.

Codex CLI có hỗ trợ provider cho model local qua `--oss` và lựa chọn local provider, cùng khả năng cấu hình endpoint riêng bằng `model_providers.<name>.base_url` và `wire_api = "responses"`. Mã nguồn các OSS provider sử dụng endpoint localhost theo mặc định và có thể nhận cấu hình URL khác. DOSANA có thể chạy cùng fork Codex CLI với inference server tương thích trong mạng riêng. Khả năng gọi tool, schema đầu ra, context window và các tính năng transport cần được kiểm tra với model/server đã chọn. [Chọn local provider](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/exec/src/lib.rs#L647-L688), [cấu hình OSS endpoint](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/model-provider-info/src/lib.rs#L927-L970).

#### Kiến trúc triển khai nội bộ đề xuất

```mermaid
flowchart LR
    USER["Người dùng DOSANA"] --> BE
    SOURCES["Nguồn dữ liệu bán hàng / ngân hàng"] --> INGEST
    subgraph PRIVATE["Hạ tầng riêng DOSANA / VPBank"]
        INGEST["Ingestion theo quyền"] --> POOL[("Data Pool và chứng từ")]
        BE["Backend<br/>Context, consent, phân quyền, đối soát"] --> POOL
        BE --> AGENT["Codex CLI Agent Harness<br/>Điều phối và quản lý context"]
        AGENT <-->|Responses API nội bộ| LOCAL["Local LLM / inference server"]
        AGENT --> TOOLS["Tool gateway và RAG nội bộ"]
        TOOLS --> POOL
        TOOLS --> SNAP[("Snapshot đã lọc và che PII")]
        SNAP --> BOX["Python / DuckDB sandbox<br/>Read-only, network off"]
        BOX --> TOOLS
        AGENT --> VERIFY["Kiểm chứng và audit nội bộ"]
        VERIFY --> BE
    end
```

Các kiểm soát cần triển khai đồng thời khi đưa model vào hạ tầng này.

| Thành phần | Thiết kế giữ dữ liệu nội bộ |
|---|---|
| Model và RAG | Chạy model inference, cache, kho tri thức và embedding nếu cần trên hạ tầng nội bộ. Prompt, context, kết quả tool và các lượt compaction đi qua endpoint nội bộ. Cấp quyền truy cập model qua gateway máy chủ. |
| Agent Harness | Áp dụng egress allowlist ở tầng tiến trình/container và mạng, chỉ cho phép kết nối đến các dịch vụ nội bộ cần thiết. Tắt web search, ứng dụng/connector MCP bên ngoài và các endpoint model bên ngoài trong profile vận hành dữ liệu thật. Các connector bán hàng/ngân hàng đã được cấp quyền hoạt động tại lớp ingestion. |
| Sandbox tính toán | Dùng quyền filesystem và network isolation của runtime, cấp snapshot tối thiểu theo case/merchant. Môi trường Python chạy riêng, network tắt, thư mục nguồn chỉ đọc và credential được giữ tại gateway. |
| Phiên và nhật ký | Codex có thể giữ payload rollout đầy đủ ngay cả khi tool output đã bị cắt khỏi context, nên cần giới hạn cả dữ liệu gửi tool lẫn cách lưu phiên. Với job headless, xem xét `--ephemeral` để tránh lưu session file, giữ checkpoint/audit có cấu trúc do DOSANA quản lý. Chỉ lưu ID nguồn, phép kiểm và các trường được phép. Dùng cấu hình analytics/feedback, OTEL và log nội bộ phù hợp với chính sách dữ liệu. [Quản lý history](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/context_manager/history.rs#L801-L819), [ephemeral](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/exec/src/cli.rs#L88-L90), [analytics/feedback](https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/config/src/config_toml.rs#L560-L578). |
| Điều phối model | Đánh dấu job chứa dữ liệu merchant là local-only tại Backend. Router có thể dùng model nhỏ và chuyển tiếp sang model mạnh hơn cùng hạ tầng riêng. Nếu công suất hoặc bằng chứng chưa đủ, sử dụng trạng thái cần xem xét hoặc hàng chờ nội bộ. |

Phạm vi kiểm soát bao gồm cả request từ chính Agent runtime, các tool lồng nhau, data snapshot, prompt, kết quả, cache, log và telemetry. Cần kiểm chứng bằng đo lưu lượng mạng trong môi trường triển khai để xác nhận dữ liệu nghiệp vụ được giữ trong phạm vi hạ tầng đã cấu hình. Quyền truy cập theo merchant, RM và consent tiếp tục được kiểm tra tại Backend.

#### Tối ưu công suất và chi phí inference

Khi phần lớn phép tính nằm ở Backend và sandbox, model có thể tập trung vào việc lựa chọn tool, theo dõi giả thuyết và diễn giải bằng chứng. Tới giai đoạn local LLM, tận dụng trước các tối ưu context và agent loop ở mục 5.2, sau đó đánh giá các kỹ thuật serving theo nút thắt thực tế.

| Kỹ thuật | Phương án áp dụng cho DOSANA |
|---|---|
| Data preparation và công cụ xác định | Chuẩn hóa bảng, catalog, khóa, giá trị trạng thái và các lỗi dữ liệu trùng/thiếu. Chuẩn bị các hàm truy vết và tính tiền có thể tái sử dụng, giúp model tập trung vào điều phối điều tra và kiểm chứng. |
| Context và tool-output budget | Đếm token theo tokenizer của model, giới hạn nội dung trả về từ tool, giữ Python kernel và các biến trung gian. Khi compaction, lưu các dữ kiện đã xác minh và giữ phần prompt/tool schema ổn định để tận dụng prefix cache. |
| Adaptive voting và scheduling | Tái sử dụng kết quả xác định, dành thêm lượt điều tra cho những ca còn nghi vấn, dừng sớm khi kết luận đạt điều kiện đồng thuận và kiểm chứng. Xếp hàng các job sâu và điều phối số phiên đồng thời để bảo đảm ngân sách. |
| Quantization và model serving | Thử lượng tử hóa trọng số và KV cache ở mức phù hợp như FP8 để giảm sử dụng VRAM và tăng throughput. Chọn inference runtime, kernel và cấu hình theo GPU, model, khả năng gọi tool và kết quả benchmark. |
| Prefix cache và batching | Tận dụng cache phần prompt nền có tính lặp lại, cache phân tầng GPU/host RAM và batching nhiều yêu cầu khi có tải. Tách phạm vi dữ liệu cache theo quyền truy cập merchant. Đo đồng thời thời gian phản hồi từng hội thoại và tổng throughput. |
| Speculative decoding | Dùng một drafter nhẹ để đề xuất nhiều token, sau đó model chính kiểm tra và chấp nhận các token phù hợp. Thử cơ chế speculative decoding sẵn có khi khâu sinh token trở thành nút thắt, rồi cân nhắc tối ưu drafter riêng nếu có căn cứ về hiệu quả. |

Lộ trình hợp lý là giữ kiến trúc model adapter và tool schema chung, trước mắt hoàn thiện nghiệp vụ với dữ liệu cuộc thi và model API đã lựa chọn. Khi chuyển sang xử lý dữ liệu thực trong hạ tầng riêng, thử các model open-weight cỡ nhỏ cho tác vụ đủ dữ kiện, model nội bộ mạnh hơn cho ca cần điều tra sâu và Multi-agent cho ca có nghi vấn. Có thể sử dụng cùng model local cho nhiều Agent độc lập khi công suất máy chủ cho phép. Ưu tiên chính sách định tuyến giữ trọn dữ liệu và toàn bộ phiên điều tra trong hạ tầng nội bộ của đơn vị triển khai.

Việc chọn model và GPU cần dựa trên độ chính xác của tool calling, tiếng Việt, tỷ lệ kết luận có bằng chứng, tỷ lệ kết luận sai, p95 latency, throughput, VRAM và chi phí mỗi hồ sơ được xử lý, bao gồm chi phí GPU và vận hành. So sánh trực tiếp với cấu hình API trên cùng tập ca đối soát và điều kiện kiểm chứng. Các tối ưu inference nêu trên là phương án Future, ưu tiên khi có tải sử dụng thực tế và kết quả thử nghiệm phù hợp.

## 9. Tiêu chí kiểm chứng đề xuất

| Nội dung | Cách đánh giá |
|---|---|
| Hiểu đúng context | Hỏi “đơn này”, chuyển đơn/trang, hỏi tiếp, chỉ định trang khác. Đối chiếu tham chiếu và bộ lọc có đúng đối tượng người dùng muốn hay không. |
| Thống kê chính xác | Kiểm số hồ sơ mới, đóng và còn mở với lịch sử sự kiện, bao gồm hồ sơ tạo trước kỳ, mốc ngày, trùng sự kiện và phạm vi thiếu lịch sử. |
| Giải thích nghiệp vụ | Kiểm `ORD-00047` COD quá hạn, `ORD-00373` thu trùng và phân biệt gross/net, `ORD-02186` còn trong hạn, `ORD-01646` cần hai cấp duyệt. |
| Điều tra lại | Sử dụng ca `ORD-00223` và các ca có lỗi ghép, thiếu nguồn hoặc thay đổi hợp đồng. So sánh Backend + giải thích hiện tại, một Agent có sandbox, hai Agent + verification. Đo độ đúng của giả thuyết, bằng chứng và khả năng phát hiện kết quả Backend sai. |
| Độ chắc chắn | Khi thiếu chứng từ hoặc Agent bất đồng, kiểm chất lượng `needs_review`. Đo tỷ lệ ca có thể kết luận và tỷ lệ kết luận sai trên cùng tập đánh giá. |
| Phân quyền và an toàn | Merchant A/B, RM ngoài phạm vi, consent bị thu hồi, snapshot cũ, tool params không hợp lệ, PII và điều kiện không đòi tiền khi đang trong hạn. Kiểm hậu kiểm số tiền, quy tắc hai cấp và đóng hồ sơ. |
| Hiệu quả sử dụng | Đo thời gian/tác vụ để người dùng tìm một chỉ số, hiểu sai lệch và yêu cầu kiểm tra lại. Đo p50/p95 thời gian trả lời, tỷ lệ thành công, số tool calls và chi phí model theo từng loại yêu cầu. |
| Hiệu quả Agent Harness | Đo input/output/reasoning tokens, cached-input tokens khi provider cung cấp, số lượt gọi model, số tool load, dung lượng tool output, số lần compaction, thời gian tool và inference. So sánh trước/sau khi giới hạn context, chạy song song các tool và giữ checkpoint. |
| Future · Model local | Đối chiếu model tự triển khai và API trên cùng tập ca đơn giản/mơ hồ, cùng tool và quy tắc kiểm chứng. Đo độ đúng, độ bao phủ, tỷ lệ lỗi tool, độ trễ khi có tải đồng thời và tổng chi phí trên mỗi hồ sơ được xử lý. Kiểm egress của model, Agent runtime, RAG, MCP và telemetry bằng dữ liệu thử để xác minh toàn bộ request nghiệp vụ được xử lý trong hạ tầng riêng. |

Đề xuất này chưa có kết quả benchmark trên DOSANA. Cần chạy đánh giá thực tế để xác nhận lợi ích của Agent Harness, multi-agent voting và trải nghiệm hội thoại có ngữ cảnh trước khi chốt cấu hình mở rộng.
