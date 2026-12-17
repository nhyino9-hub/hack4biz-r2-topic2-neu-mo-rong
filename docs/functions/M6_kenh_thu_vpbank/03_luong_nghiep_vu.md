# M6. Kênh thu và VPBank – 03. Luồng nghiệp vụ

Tài liệu mô tả luồng nghiệp vụ chấm kênh, hiện phương án VPBank tại SC-5 (UC-10) và luồng gửi bản tóm tắt mô phỏng, góc nhìn RM (UC-12, UC-RM-01). Mỗi nút ghi rõ chủ thể thực hiện: [Luật], [AI], [Người Qx], [Người RM] hoặc [Hệ thống giả lập].

## 1. Luồng chấm kênh, kết luận và phương án VPBank (UC-10, SC-5)

```mermaid
flowchart TD
    A["Người có Q1 mở SC-5"] --> B["Backend lấy phạm vi cửa hàng từ phiên [Luật]"]
    B --> C["Đọc dữ liệu kênh, phí, SLA, tỷ lệ khớp, tiền đang rủi ro, tuổi nợ [Luật]"]
    C --> D["Chấm bảy tiêu chí, đánh dấu tiêu chí thiếu bằng chứng [Luật]"]
    D --> E{"Đủ dữ liệu để so sánh?"}
    E -- "Không" --> E1["Hiển thị chưa đủ dữ liệu để chấm [Luật]"]
    E -- "Có" --> F["Tính điểm có trọng số theo P-13 và kết luận giữ, đổi, thêm, bỏ [Luật]"]
    F --> G{"Khuyến nghị nêu dịch vụ không phải VPBank hoặc giữ cấu hình không phải VPBank?"}
    G -- "Không" --> H["Hiển thị SC-5 không có phương án VPBank [Luật]"]
    G -- "Có" --> I{"Dòng tiền và loại hành động?"}
    I -- "Hành động cấp đơn" --> H
    I -- "COD" --> I1["Gợi ý thu trước MerchantQR hoặc EcomPay cho đơn kênh web [Luật]"]
    I -- "Sàn" --> I2["Ghi sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp [Luật]"]
    I -- "Cổng web, chuyển khoản, tại quầy" --> J["Ghép dịch vụ VPBank gần nhất, lấy phí P-11, so với lựa chọn hàng đầu [Luật]"]
    J --> K{"Phí và thời gian tiền về đã công bố?"}
    K -- "Không" --> K1["Ghi Cần VPBank xác nhận; loại tiêu chí khỏi phép so [Luật]"]
    K -- "Có" --> L["So sánh trung thực; chỉ nêu tiết kiệm phí khi đủ biểu phí [Luật]"]
    K1 --> M["Gửi kết quả chấm và phương án cho AI L3 [Luật]"]
    L --> M
    M --> N{"AI phản hồi và số liệu khớp bộ luật?"}
    N -- "Có" --> O["Hiển thị điểm, kết luận, phương án, tư vấn có nguồn [AI]"]
    N -- "Không" --> P["Chặn nội dung AI; hiển thị số liệu và kết luận của luật [Luật]"]
    I1 --> Q["Người có Q1 xem SC-5; RM chỉ xem khi được phân công và đã đồng ý [Người Q1]"]
    I2 --> Q
    H --> Q
    O --> Q
    P --> Q
    E1 --> R["Lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và luật [Luật]"]
    Q --> R
```

**Giải thích từng bước**

| Bước | Nút | Chủ thể | Nội dung | BR |
|---|---|---|---|---|
| 1 | A | Người Q1 | Mở SC-5 cho cửa hàng của phiên | BR-23 |
| 2 | B | Luật | Lấy phạm vi cửa hàng từ phiên; kiểm quyền Q1; RM kiểm phạm vi được phân công và đồng ý | BR-33, BR-26 |
| 3 | C | Luật | Đọc dữ liệu kênh từ M1, M2: giá trị giao dịch, phí, SLA P-04, tỷ lệ khớp, tiền đang rủi ro, tuổi nợ P-07, mức phụ thuộc | BR-23 |
| 4 | D | Luật | Chấm bảy tiêu chí theo P-13; tiêu chí thiếu bằng chứng ghi "chưa đủ bằng chứng", không tự điền | BR-23 |
| 5 | E, E1 | Luật | Không đủ tiêu chí có bằng chứng thì hiển thị "chưa đủ dữ liệu để chấm", không kết luận | BR-23 |
| 6 | F | Luật | Tính điểm tổng có trọng số; kết luận giữ, đổi nhà cung cấp, thêm kênh hoặc bỏ kênh; P-14 là ngưỡng chênh lệch | BR-23 |
| 7 | G | Luật | Kiểm điều kiện hiện phương án VPBank: dịch vụ khuyến nghị không phải VPBank hoặc cấu hình giữ không phải VPBank | BR-24 |
| 8 | I | Luật | Phân loại theo dòng tiền và loại hành động; hành động cấp đơn không hiện phương án | BR-24 |
| 9 | I1 | Luật | Dòng tiền COD: gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web | BR-24 |
| 10 | I2 | Luật | Dòng tiền sàn: ghi "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp" | BR-24 |
| 11 | J | Luật | Ghép dịch vụ VPBank gần nhất theo dòng tiền; phí lấy từ P-11, hiệu lực 01/08/2026, chưa VAT; so với lựa chọn hàng đầu | BR-24, BR-25 |
| 12 | K, K1 | Luật | Phí hoặc thời gian chưa công bố: ghi "Cần VPBank xác nhận"; tiêu chí tương ứng loại khỏi phép so (GA-06) | BR-25 |
| 13 | L | Luật | Xếp hạng trung thực; VPBank đứng đầu cần cùng mức bằng chứng; chỉ nêu "tiết kiệm phí" khi đủ biểu phí | BR-24, BR-25 |
| 14 | M | Luật gọi AI | Gửi kết quả chấm, phương án và tài liệu VPBank còn hiệu lực cho AI L3; dữ liệu đã che theo F-07 | BR-25 |
| 15 | N, O | AI và Luật | AI L3 trả lời bằng RAG kèm nguồn; bộ luật kiểm lại số tiền, ngày, mã; khớp thì hiển thị | BR-25 |
| 16 | P | Luật | AI không phản hồi hoặc số liệu lệch: chặn nội dung AI, giữ số liệu và kết luận của luật | BR-25 |
| 17 | Q | Người Q1 / RM | Người có Q1 xem đầy đủ; RM chỉ xem cửa hàng được phân công và đang bật đồng ý, không có nút ghi | BR-26 |
| 18 | R | Luật | Lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật | BR-23, BR-31 |

## 2. Luồng gửi bản tóm tắt mô phỏng và góc nhìn RM (UC-12, UC-RM-01)

```mermaid
flowchart TD
    A["Người có Q1 mở bản tóm tắt tại SC-6"] --> B["Dựng bản tóm tắt từ M5 và M6: mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng, tóm tắt AI L2 [Luật]"]
    B --> C{"Nội dung có trường ngoài danh sách cho phép?"}
    C -- "Có" --> C1["Chặn, báo lỗi kiểm nội dung [Luật]"]
    C -- "Không" --> D["Hiển thị xem trước [Luật]"]
    D --> E["Người có Q5 bấm gửi [Người Q5]"]
    E --> F{"Có quyền Q5?"}
    F -- "Không" --> F1["Từ chối 403, ghi nhật ký [Luật]"]
    F -- "Có" --> G{"Đồng ý mục đích chia sẻ với VPBank đang bật?"}
    G -- "Không" --> G1["Chặn 409 CONSENT_NOT_ACTIVE, ghi nhật ký [Luật]"]
    G -- "Có" --> H["Gửi mô phỏng tới VPBank giả lập [Luật]"]
    H --> I["Ghi nhật ký kiểm toán [Luật]"]
    I --> J["Hiển thị kết quả gửi [Người Q5]"]
    K["RM mở SC-0 chọn cửa hàng [Người Q1]"] --> L{"Cửa hàng được phân công và đang bật đồng ý?"}
    L -- "Có" --> M["Xem SC-1, SC-5, SC-10 chỉ xem; không có dữ liệu người mua [Người Q1]"]
    L -- "Không" --> N["Không có trong danh sách chọn; gọi API trả 403 [Luật]"]
    M --> O{"RM gọi API ghi?"}
    O -- "Có" --> P["Từ chối 403, ghi nhật ký [Luật]"]
    O -- "Không" --> M
```

**Giải thích từng bước**

| Bước | Nút | Chủ thể | Nội dung | BR |
|---|---|---|---|---|
| 1 | A | Người Q1 | Mở phần xem trước bản tóm tắt tại SC-6 (module N) | BR-13 |
| 2 | B | Luật | Dựng bản tóm tắt từ chỉ số M5 và khuyến nghị M6; tóm tắt AI L2 ba ý | BR-13 |
| 3 | C, C1 | Luật | Kiểm danh sách nội dung: không có dữ liệu cá nhân người mua, giao dịch chi tiết, điểm tín dụng, đề xuất số tiền vay | BR-13 |
| 4 | D | Luật | Hiển thị bản xem trước cho người có Q1 | BR-13 |
| 5 | E, F, F1 | Người Q5, Luật | Chỉ người có Q5 gửi; thiếu quyền trả 403, ghi nhật ký | BR-13, BR-33 |
| 6 | G, G1 | Luật | Chỉ gửi khi đồng ý mục đích "chia sẻ với VPBank" đang bật; tắt thì chặn 409, ghi nhật ký | BR-13 |
| 7 | H | Hệ thống giả lập | Gửi mô phỏng tới VPBank giả lập | BR-13 |
| 8 | I, J | Luật | Ghi nhật ký kiểm toán và hiển thị kết quả gửi | BR-13, BR-22 |
| 9 | K, L, N | Người RM, Luật | RM chỉ chọn được cửa hàng được phân công và đang bật đồng ý; thu hồi đồng ý thì cửa hàng rời danh sách ngay | BR-26 |
| 10 | M, O, P | Người RM, Luật | RM xem SC-1, SC-5, SC-10 ở chế độ chỉ xem; gọi API ghi bị từ chối 403 | BR-26, BR-33 |
