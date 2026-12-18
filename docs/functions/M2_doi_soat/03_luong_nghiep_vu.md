# M2. Đối soát – 03. Luồng nghiệp vụ

Tài liệu ghi hai luồng nghiệp vụ chính của module M2: luồng chạy đối soát và phân loại ngoại lệ, luồng theo dõi theo ngày đánh giá và xác nhận "chờ". Mỗi nút ghi rõ loại tác nhân [Luật], [AI] hoặc [Người Qx]; sau mỗi sơ đồ là bảng giải thích từng bước.

## 1. Luồng chạy đối soát và phân loại ngoại lệ

```mermaid
flowchart TD
    A["Đọc lô dữ liệu đã kiểm hợp lệ từ M1 [Luật]"] --> B["Chốt ngày đánh giá và chế độ: P-01 hoặc mốc T3 [Luật]"]
    B --> C["Nối bốn khóa: bank_reference, provider_txn_id, channel_order_ref, provider_order_ref [Luật]"]
    C --> D["Tính số thực nhận theo hợp đồng và ngày tiền về dự kiến [Luật]"]
    D --> E{"Có ngày tiền về dự kiến? [Luật]"}
    E -- "Không" --> F["Không có ngày dự kiến; dùng lịch nội bộ nếu cần [Luật]"]
    E -- "Có" --> G{"Ngày đánh giá vượt ngày dự kiến cộng ân hạn? [Luật]"}
    G -- "Không" --> H["IN_TRANSIT; is_exception = 0; nhãn Chờ [Luật]"]
    G -- "Có" --> I["Phân loại chênh lệch, gán mã trong 22 mã và loss_stage [Luật]"]
    F --> I
    I --> J["Tính open_exposure_vnd, không gồm IN_TRANSIT [Luật]"]
    J --> K["Xếp ưu tiên QT-01 đến QT-05, hạn chót, tuổi nợ, số tiền [Luật]"]
    K --> L["Lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật [Luật]"]
    L --> M["Người có Q1 xem SC-2, lọc và mở SC-3 [Người Q1]"]
    H --> M
    M --> N["Người có Q3 xác nhận chờ đến ngày X với khoản IN_TRANSIT [Người Q3]"]
    L --> O["AI L1 tại M3 đọc kết quả đã che dữ liệu; không ghi [AI]"]
    L --> P["M3 mở hồ sơ; M4 tra số cấp; M5 và M6 đọc chỉ số [Luật]"]
```

| Nút | Bước | Loại | Điều kiện hoặc kết quả | BR | Tham số |
|---|---|---|---|---|---|
| A | Đọc dữ liệu | Luật | Chỉ bản ghi của cửa hàng phiên; dữ liệu do M1 đã kiểm hợp lệ | BR-03, BR-33 | C1, C2 |
| B | Chốt ngày đánh giá | Luật | Mặc định T2 02/12/2026 theo P-01; T3 04/12/2026 gắn nhãn mô phỏng | BR-10 | P-01 |
| C | Nối khóa | Luật | Bốn khóa chuẩn; cắt khoảng trắng; `provider_order_ref` thắng khi lệch | BR-03 | – |
| D | Tính tiền và ngày | Luật | Số thực nhận theo hợp đồng còn hiệu lực; ngày dự kiến theo ngày làm việc và SLA | BR-07, BR-08 | P-02, P-04, P-08 |
| E | Kiểm ngày dự kiến | Luật | Không có thanh toán thành công và chưa xác nhận hãng thu COD thì không có ngày dự kiến | BR-08 | P-04 |
| F | Thiếu ngày dự kiến | Luật | Dùng lịch dự kiến nội bộ để đánh giá giao dịch bị giữ | BR-08 | – |
| G | Kiểm quá hạn | Luật | Quá hạn khi ngày đánh giá muộn hơn ngày dự kiến cộng 1 ngày làm việc | BR-08 | P-03 |
| H | Còn trong hạn | Luật | IN_TRANSIT, không đòi, không khiếu nại; không tính tiền đang rủi ro | BR-08, BR-19 | P-03 |
| I | Phân loại và gán mã | Luật | Chỉ dựa loại dòng, mốc thời gian, số tiền, mã giao dịch; 22 mã; vai trò phụ trách từ C5 | BR-11 | P-05, P-06; C5 |
| J | Tiền đang rủi ro | Luật | Dương thiếu, âm thừa, 0 không lệch; `is_exception` mới là cờ mở hồ sơ | BR-11 | P-06 |
| K | Xếp ưu tiên | Luật | QT-01 đến QT-05 → hạn chót → tuổi nợ → số tiền → mã đơn | BR-14 | P-07, P-09 |
| L | Lưu kết quả | Luật | Theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; chạy lại không cảnh báo trùng | BR-10 | – |
| M | Xem danh sách | Người Q1 | SC-2; khoản IN_TRANSIT nhãn "Chờ", không có nút khiếu nại | BR-14, BR-19 | – |
| N | Xác nhận "chờ" | Người Q3 | Ghi nhật ký tên tài khoản và thời điểm; không cần cấp duyệt thứ hai | BR-19 | P-05 |
| O | Đọc cho AI | AI | AI L1 tại M3 chỉ đọc kết quả đã che dữ liệu; không có quyền ghi | BR-18 | – |
| P | Kết xuất cho module khác | Luật | M3 mở hồ sơ; M4 tra số cấp; M5, M6 đọc chỉ số | BR-15, BR-21 | C3, C5 |

## 2. Luồng theo dõi theo ngày đánh giá và xác nhận "chờ"

```mermaid
flowchart LR
    A["Chọn mốc ngày đánh giá tại SC-1 [Người Q1]"] --> B{"Mốc nào? [Luật]"}
    B -- "T2 02/12/2026" --> C["Chế độ chuẩn tại P-01; đọc kết quả đã lưu [Luật]"]
    B -- "T3 04/12/2026" --> D["Chế độ mô phỏng F-12; gắn nhãn Mô phỏng [Luật]"]
    D --> E["Chạy lại bộ luật tại ngày 04/12/2026 [Luật]"]
    E --> F["Lưu kết quả riêng; không ghi đè chế độ chuẩn [Luật]"]
    C --> G["ORD-02186 là Chờ tại 02/12/2026 [Luật]"]
    F --> H["ORD-02186 là Quá hạn khi ngày đánh giá sau 03/12/2026 [Luật]"]
    H --> I["Cảnh báo thay đổi trạng thái so với trước [Luật]"]
    G --> J["Người có Q1 so sánh trạng thái trước và sau [Người Q1]"]
    I --> J
    G --> K["Người có Q3 xác nhận chờ đến ngày X trên SC-3 [Người Q3]"]
    K --> L["Ghi nhật ký tên tài khoản và thời điểm; không cần cấp duyệt thứ hai [Luật]"]
```

| Nút | Bước | Loại | Điều kiện hoặc kết quả | BR | Tham số |
|---|---|---|---|---|---|
| A | Chọn mốc | Người Q1 | Bộ chọn ngày đánh giá tại SC-1 (M5) | BR-10 | P-01 |
| B | Rẽ nhánh mốc | Luật | T2 là chế độ chuẩn; T3 là chế độ mô phỏng | BR-10 | P-01 |
| C | Đọc kết quả chuẩn | Luật | Kết quả đã lưu tại T2; không tính lại khác đi | BR-10 | P-01 |
| D | Gắn nhãn mô phỏng | Luật | Nhãn "Mô phỏng" trên kết quả T3 | BR-10 | P-01 |
| E | Chạy lại bộ luật | Luật | Cùng bộ luật, ngày đánh giá 04/12/2026 | BR-10 | P-01, P-03 |
| F | Lưu riêng | Luật | Không ghi đè chế độ chuẩn; giữ phiên bản | BR-10 | – |
| G | Trạng thái T2 | Luật | ORD-02186 còn trong hạn, IN_TRANSIT, nhãn "Chờ" | BR-08, BR-10 | P-03 |
| H | Trạng thái T3 | Luật | Ngày đánh giá sau 03/12/2026 thì chuyển "Quá hạn" | BR-10 | P-03 |
| I | Cảnh báo | Luật | Chỉ báo thay đổi trạng thái; chạy lại không tạo cảnh báo trùng | BR-10 | – |
| J | So sánh | Người Q1 | Xem trạng thái trước và sau | BR-10 | – |
| K | Xác nhận chờ | Người Q3 | Chỉ áp dụng khoản còn trong hạn; thiếu Q3 trả 403 | BR-19 | P-05 |
| L | Ghi nhật ký | Luật | Ghi tên tài khoản, thời điểm; không phải cấp duyệt | BR-19, BR-22 | – |

Cần xác nhận: mã nguyên nhân của ORD-02186 khi vượt ân hạn tại T3 (đề xuất COD_NOT_REMITTED theo bảng quyết định 22 mã ở mục 10.4 BRD v1.1) — BA xác nhận.
