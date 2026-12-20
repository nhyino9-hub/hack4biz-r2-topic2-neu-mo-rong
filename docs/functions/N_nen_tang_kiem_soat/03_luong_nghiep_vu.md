# N. Nền tảng và kiểm soát – 03. Luồng nghiệp vụ

Tài liệu mô tả hai luồng nghiệp vụ nền: truy cập, kiểm quyền và tách dữ liệu; đồng ý, chia sẻ và kiểm soát AI. Mỗi nút ghi rõ tác nhân hoặc cơ chế thực hiện: [Luật], [AI] hoặc [Người Qx].

## 1. Luồng truy cập, kiểm quyền và che dữ liệu

```mermaid
flowchart TD
    A["Người dùng mở SC-0 [Người Q1–Q5]"] --> B["Backend xác thực và tạo phiên [Luật]"]
    B --> C{"Phiên hợp lệ? [Luật]"}
    C -->|"Không"| C1["Trả 401 ACTOR_REQUIRED [Luật]"]
    C -->|"Có"| D["Lấy actor_id, merchant_id, role_ids từ phiên [Luật]"]
    D --> E{"Loại vai trò? [Luật]"}
    E -->|"RM"| F["Lọc cửa hàng được phân công và đang bật đồng ý [Luật]"]
    E -->|"Tuân thủ"| G["Chỉ mở SC-14 và cờ tín hiệu, chỉ đọc [Luật]"]
    E -->|"Cửa hàng"| H["Tính hợp quyền từ bảng C2 [Luật]"]
    F --> I["Mở SC-1, SC-5, SC-10 ở chế độ chỉ xem [Người RM]"]
    H --> J["Tập quyền Q1–Q5 của tài khoản [Luật]"]
    J --> K{"Yêu cầu là API ghi? [Luật]"}
    K -->|"Có"| L{"Có quyền tối thiểu? [Luật]"}
    L -->|"Không"| M["Trả 403, ghi nhật ký lần bị chặn [Luật]"]
    L -->|"Có"| N["Lọc dữ liệu theo merchant_id của phiên [Luật]"]
    K -->|"Không"| O["Lọc dữ liệu theo merchant_id của phiên [Luật]"]
    N --> P["Che dữ liệu người mua trước khi trả hoặc ghi log [Luật]"]
    O --> P
    G --> P
    P --> Q{"Còn trường chưa che? [Luật]"}
    Q -->|"Có"| R["Chặn 422 MASKING_FAILED, ghi nhật ký [Luật]"]
    Q -->|"Không"| S["Trả dữ liệu đã che cho màn hình [Luật]"]
```

| Bước | Khối | Loại | Nội dung | BR, UC |
|---|---|---|---|---|
| 1 | A | Người | Người dùng nhập thông tin tại SC-0 | UC-16 |
| 2 | B, C | Luật | Xác thực, tạo phiên; phiên không hợp lệ trả 401 | BR-30, UC-16 |
| 3 | D | Luật | Danh tính, phạm vi cửa hàng, vai trò lấy từ phiên; bỏ qua khai báo của client | BR-30, BR-33 |
| 4 | E, F, I | Luật, Người RM | RM chỉ thấy cửa hàng được phân công và đang bật đồng ý mục đích "Chia sẻ với VPBank"; xem SC-1, SC-5, SC-10 ở chế độ chỉ xem | BR-26, BR-29 |
| 5 | E, G | Luật | Tuân thủ chỉ xem SC-14 và cờ tín hiệu; không thao tác nghiệp vụ | BR-33 |
| 6 | H, J | Luật | Hợp quyền các vai trò trong C2 thành tập Q1–Q5 | BR-33 |
| 7 | K, L, M | Luật | API ghi kiểm quyền tối thiểu; thiếu quyền trả 403, ghi nhật ký lần bị chặn | BR-33, BR-22 |
| 8 | N, O | Luật | Mọi truy vấn lọc theo cửa hàng của phiên | BR-30 |
| 9 | P, Q, R | Luật | Che dữ liệu người mua; quét lại; còn trường chưa che thì chặn | BR-30 |
| 10 | S | Luật | Trả dữ liệu đã che cho màn hình, log hoặc AI | BR-30, BR-18 |

## 2. Luồng đồng ý, chia sẻ và kiểm soát AI

```mermaid
flowchart TD
    A["Người có Q5 mở SC-6 [Người Q5]"] --> B{"Bật hay thu hồi đồng ý? [Luật]"}
    B -->|"Bật"| C["Kiểm Q5, ghi bản ghi đồng ý on, tăng phiên bản [Luật]"]
    B -->|"Thu hồi"| D["Kiểm Q5, ghi bản ghi đồng ý off [Luật]"]
    D --> E["Chặn mọi lần gửi mới [Luật]"]
    E --> F["Ẩn cửa hàng khỏi RM ngay [Luật]"]
    F --> G["Vô hiệu hóa kết quả AI đã lưu cho RM [Luật]"]
    C --> H["Ghi nhật ký thay đổi đồng ý [Luật]"]
    G --> H
    H --> I{"Có yêu cầu chia sẻ hoặc gọi AI? [Luật]"}
    I -->|"Không"| Z["Kết thúc [Luật]"]
    I -->|"Có"| J{"Đồng ý mục đích chia sẻ đang bật? [Luật]"}
    J -->|"Không"| K["Chặn 403 CONSENT_REQUIRED, ghi nhật ký [Luật]"]
    J -->|"Có"| L["Che dữ liệu và loại bỏ văn bản tự do [Luật]"]
    L --> M{"Dữ liệu đã sạch? [Luật]"}
    M -->|"Không"| N["Chặn 422 MASKING_FAILED [Luật]"]
    M -->|"Có"| O{"Có bản đệm AI trùng khóa? [Luật]"}
    O -->|"Có"| P["Trả kết quả AI đã lưu [Luật]"]
    O -->|"Không"| Q["Gọi AI theo luồng cố định L1, L2 hoặc L3 [AI]"]
    Q --> R{"AI phản hồi trong thời gian? [AI]"}
    R -->|"Không"| S["Hiện số liệu luật; API AI trả 503 [Luật]"]
    R -->|"Có"| T["Luật kiểm lại số tiền, ngày, mã [Luật]"]
    T --> U{"Khớp tập giá trị luật? [Luật]"}
    U -->|"Không"| V["Chặn nháp, hiện giá trị luật [Luật]"]
    U -->|"Có"| W["Lưu bản đệm theo cửa hàng, kỳ, phiên bản dữ liệu, phiên bản luật [Luật]"]
    W --> X["Người có Q3 duyệt theo ma trận C3 [Người Q3]"]
    V --> Y["Hiển thị số liệu luật cho màn hình [Luật]"]
    S --> Y
    P --> Y
```

| Bước | Khối | Loại | Nội dung | BR, UC |
|---|---|---|---|---|
| 1 | A, B | Người Q5, Luật | Người có Q5 chọn bật hoặc thu hồi đồng ý tại SC-6 | BR-29, UC-11 |
| 2 | C, D | Luật | Kiểm Q5; tạo bản ghi đồng ý mới, tăng phiên bản | BR-29, BR-33 |
| 3 | E, F, G | Luật | Thu hồi: chặn lần gửi mới, ẩn cửa hàng khỏi RM, vô hiệu hóa kết quả AI đã lưu cho RM | BR-29 |
| 4 | H | Luật | Ghi nhật ký mọi thay đổi đồng ý | BR-22, BR-29 |
| 5 | I, J, K | Luật | Mọi chia sẻ kiểm trạng thái đồng ý; đang tắt thì chặn 403 và ghi nhật ký | BR-29 |
| 6 | L, M, N | Luật | Che dữ liệu người mua, bỏ văn bản tự do; quét lại, lỗi thì chặn | BR-30 |
| 7 | O, P | Luật | Bản đệm trùng khóa cửa hàng, kỳ, phiên bản dữ liệu, phiên bản luật thì trả kết quả cũ | BR-18 |
| 8 | Q, R | AI | Gọi đúng một trong ba luồng cố định; AI lỗi hoặc quá thời gian thì không chặn số liệu luật | BR-18, BR-20 |
| 9 | T, U, V | Luật | Luật kiểm lại mọi số tiền, ngày, mã; lệch thì chặn nháp của AI, thay bằng nháp theo mẫu của luật (`fallback_used`) và hiện giá trị luật | BR-18 |
| 10 | W | Luật | Kết quả hợp lệ lưu kèm phiên bản dữ liệu và phiên bản luật | BR-18 |
| 11 | X | Người Q3 | Hành động thực thi do người có Q3 duyệt theo ma trận C3; AI không duyệt, không gửi | BR-20, BR-21 |
| 12 | Y, Z | Luật | Trả kết quả hoặc kết thúc; màn hình luôn có số liệu luật | BR-18 |
