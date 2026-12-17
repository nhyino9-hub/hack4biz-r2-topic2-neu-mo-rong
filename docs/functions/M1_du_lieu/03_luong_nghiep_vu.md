# M1. Dữ liệu – 03. Luồng nghiệp vụ

Tài liệu gồm hai sơ đồ luồng nghiệp vụ: luồng nạp và kiểm tra dữ liệu (UC-01), luồng nạp lại cùng tệp. Mỗi nút ghi chủ thể thực hiện: `[Luật]` là bộ quy tắc kiểm tra của hệ thống, `[Người Q2]` là người dùng có quyền Q2. Module M1 không có nút `[AI]`; F-07 không áp dụng.

## 1. Luồng nạp và kiểm tra dữ liệu (UC-01, BR-28)

```mermaid
flowchart TD
    A["Bắt đầu: Người Q2 mở SC-8 [Người Q2]"] --> B["Chọn bảng, tệp CSV, chế độ validate hoặc commit [Người Q2]"]
    B --> C["Kiểm quyền Q2 theo phiên đăng nhập [Luật]"]
    C --> D{"Có Q2?"}
    D -- "Không" --> D1["Trả 403, ghi nhật ký lần bị chặn [Luật]"]
    D -- "Có" --> E["Kiểm cấu trúc tệp: tiêu đề, mã hóa, số dòng [Luật]"]
    E --> F{"Tệp hợp lệ?"}
    F -- "Không" --> F1["REJECTED: từ chối cả tệp, trả 422 [Luật]"]
    F -- "Có" --> G["Lấy dòng kế tiếp trong tệp [Luật]"]
    G --> H{"Còn dòng?"}
    H -- "Hết" --> N["Kiểm tra toàn vẹn với P-06, tạo cảnh báo [Luật]"]
    H -- "Còn" --> I["Kiểm phạm vi cửa hàng, cột bắt buộc, kiểu, miền mã, khóa ngoài [Luật]"]
    I --> J{"Dòng đạt kiểm tra?"}
    J -- "Không" --> J1["Ghi dòng lỗi theo mã E_xx, không ghi bảng đích [Luật]"]
    J -- "Có" --> K{"Khóa tự nhiên đã có trong tệp hoặc dữ liệu đã nạp?"}
    K -- "Có, nội dung giống hệt" --> K1["Bỏ qua, đếm trùng E_DUP_FILE hoặc E_DUP_EXISTING [Luật]"]
    K -- "Có, nội dung khác" --> K2["Ghi dòng lỗi E_CONFLICT [Luật]"]
    K -- "Chưa có" --> L["Ghi bản ghi vào bảng đích khi mode commit [Luật]"]
    J1 --> G
    K1 --> G
    K2 --> G
    L --> G
    N --> O["Lưu kết quả lần nạp, nhãn P-01, ghi nhật ký kiểm toán [Luật]"]
    O --> P["SC-8 hiển thị hợp lệ, lỗi, thiếu, trùng và cảnh báo [Luật]"]
    D1 --> Q["Kết thúc [Luật]"]
    F1 --> Q
    P --> Q
```

### Bảng giải thích từng bước

| Bước | Nút | Chủ thể | Nội dung | Quy tắc |
|---|---|---|---|---|
| 1 | A, B | Người Q2 | Mở SC-8, chọn bảng trong 18 bảng, chọn tệp CSV và chế độ `validate` hoặc `commit` | R-M1-01, R-M1-19 |
| 2 | C, D | Luật | Kiểm quyền Q2 theo phiên; thiếu quyền sang D1 | R-M1-15 |
| 3 | D1 | Luật | Trả 403 `PERMISSION_DENIED`, ghi nhật ký lần bị chặn, kết thúc | R-M1-15, R-M1-16 |
| 4 | E, F | Luật | Kiểm tiêu đề, mã hóa, số dòng; không đạt sang F1 | R-M1-01, R-M1-02 |
| 5 | F1 | Luật | Trạng thái `REJECTED`, không dòng nào được ghi, kết thúc | R-M1-11 |
| 6 | G, H | Luật | Lặp từng dòng theo thứ tự tệp; hết dòng sang bước 12 | R-M1-11 |
| 7 | I, J | Luật | Kiểm phạm vi cửa hàng, cột bắt buộc, kiểu, miền mã, khóa ngoài; không đạt sang J1 | R-M1-03 đến R-M1-06 |
| 8 | J1 | Luật | Ghi dòng lỗi với một mã theo thứ tự ưu tiên; không ghi bảng đích; quay lại bước 6 | R-M1-11 |
| 9 | K | Luật | So khóa tự nhiên với khóa trong tệp và dữ liệu đã nạp | R-M1-07 đến R-M1-09 |
| 10 | K1, K2 | Luật | Khóa trùng, nội dung giống hệt: đếm trùng, bỏ qua. Khóa trùng, nội dung khác: lỗi `E_CONFLICT`. Quay lại bước 6 | R-M1-08, R-M1-09 |
| 11 | L | Luật | Khóa chưa có: ghi bản ghi vào bảng đích khi `mode = commit`; ở `mode = validate` chỉ đếm dự kiến; quay lại bước 6 | R-M1-11 |
| 12 | N | Luật | Kiểm tra toàn vẹn với sai số P-06, tạo cảnh báo, không chặn lần nạp | R-M1-12 |
| 13 | O | Luật | Lưu kết quả lần nạp với `import_id`, nhãn ngày đánh giá P-01; ghi nhật ký kiểm toán; chỉ ghi thêm | R-M1-14, R-M1-16, R-M1-20 |
| 14 | P, Q | Luật | SC-8 hiển thị bốn bộ đếm, danh sách lỗi, cảnh báo; kết thúc | R-M1-11, R-M1-17 |

## 2. Luồng nạp lại cùng tệp và chống cộng đúp (US-01 ca biên)

```mermaid
flowchart LR
    A["Nạp tệp F lần đầu [Người Q2]"] --> B["Kiểm tra từng dòng theo bộ luật [Luật]"]
    B --> C["Ghi dòng hợp lệ vào bảng đích [Luật]"]
    C --> D["Tổng bản ghi và tổng tiền sau lần 1 [Luật]"]
    A2["Nạp lại tệp F [Người Q2]"] --> E["So khóa tự nhiên với dữ liệu đã nạp [Luật]"]
    E --> F["Khóa đã có, nội dung giống hệt: E_DUP_EXISTING [Luật]"]
    F --> G["Không ghi bản ghi, không cộng tiền, không cảnh báo mới [Luật]"]
    G --> H["Tổng bản ghi và tổng tiền sau lần 2 bằng lần 1 [Luật]"]
    D --> H
    A2 --> I["Khóa đã có, nội dung khác: E_CONFLICT [Luật]"]
    I --> J["Không ghi đè dữ liệu cũ [Luật]"]
```

### Bảng giải thích từng bước

| Bước | Nút | Chủ thể | Nội dung | Quy tắc |
|---|---|---|---|---|
| 1 | A, B, C | Người Q2, Luật | Nạp lần đầu; dòng hợp lệ được ghi vào bảng đích | R-M1-09, R-M1-11 |
| 2 | D | Luật | Ghi nhận tổng bản ghi và tổng tiền của bảng đích sau lần đầu | R-M1-10 |
| 3 | A2, E | Người Q2, Luật | Nạp lại cùng tệp F; so khóa tự nhiên với dữ liệu đã nạp | R-M1-07, R-M1-10 |
| 4 | F, G | Luật | Khóa trùng, nội dung giống hệt: `E_DUP_EXISTING`; không tạo bản ghi, cảnh báo hay số tiền mới | R-M1-09, R-M1-10 |
| 5 | H | Luật | Kết quả phép so: tổng sau lần 2 bằng tổng sau lần 1; kết quả phân loại giống lần đầu | R-M1-10; BR-28 "chạy hai lần cho cùng kết quả" |
| 6 | I, J | Luật | Khóa trùng nhưng nội dung khác: `E_CONFLICT`; không ghi đè bản ghi cũ | R-M1-09, R-M1-20 |
