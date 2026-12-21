# M5. Tổng quan và báo cáo – 03. Luồng nghiệp vụ

File mô tả luồng nghiệp vụ module M5 bằng sơ đồ Mermaid, đánh dấu bước do luật, AI hoặc người thực hiện. Hai luồng: tổng quan cửa hàng tại SC-1 (UC-02) và báo cáo theo kỳ, sức khỏe dòng tiền tại SC-9, SC-10 (UC-13, UC-12).

## 1. Luồng tổng quan cửa hàng (SC-1, UC-02)

```mermaid
flowchart TD
    A["Người Q1 mở SC-1"] --> B["Backend kiểm quyền Q1 và phạm vi cửa hàng từ phiên"]
    B --> C["Luật M2 lấy 6 chỉ số, tiền đang rủi ro, tuổi nợ tại ngày đánh giá P-01"]
    C --> D["Luật dựng bản đồ tiền theo bên giữ, tách trong hạn và quá hạn"]
    D --> E{"Tổng bên giữ bằng đang về cộng quá hạn?"}
    E -- "Không" --> F["Chặn hiển thị, trả 422, ghi nhật ký"]
    E -- "Có" --> G["Luật dựng danh sách việc theo QT, gắn vai trò phụ trách C5"]
    G --> H["Giao diện hiển thị số liệu, bộ lọc, nhãn Mô phỏng nếu có"]
```

| Bước | Chủ thể | Nội dung | Căn cứ |
|---|---|---|---|
| 1 | Người Q1 | Mở SC-1 | UC-02, BR-33 |
| 2 | Luật | Kiểm quyền Q1, lấy phạm vi cửa hàng từ phiên; thiếu quyền trả 403 | BR-33 |
| 3 | Luật | Đọc kết quả M2 tại ngày đánh giá P-01: 6 chỉ số, tiền đang rủi ro, tuổi nợ | BR-01, R-M5-01 |
| 4 | Luật | Dựng bản đồ tiền theo bên giữ; tách trong hạn, quá hạn; tiền của khách hiển thị riêng | BR-02, R-M5-03 |
| 5 | Luật | Kiểm bất biến tổng các bên giữ bằng tổng đang về cộng quá hạn; lệch thì trả 422 | BR-02 |
| 6 | Luật | Dựng danh sách việc theo thứ tự QT; gắn vai trò phụ trách từ C5; khoản trong hạn nhãn "Chờ" | BR-01, R-M5-04 |
| 7 | Người Q1 | Xem số liệu, lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân | UC-02 |

## 2. Luồng báo cáo kỳ và sức khỏe dòng tiền (SC-9, SC-10, UC-13, UC-12)

```mermaid
flowchart TD
    A["Người Q1 chọn kỳ tại SC-9 hoặc mở SC-10"] --> B["Backend kiểm quyền Q1 và phạm vi cửa hàng"]
    B --> C["Luật dựng báo cáo kỳ hoặc tính CS1 đến CS5 theo P-10"]
    C --> D["Luật gửi chỉ số đã tính, dữ liệu đã che cho AI L2"]
    D --> E["AI L2 tóm tắt 3 ý"]
    E --> F{"AI phản hồi?"}
    F -- "Không" --> G["Màn hình hiện số liệu luật, báo không có tóm tắt"]
    F -- "Có" --> H{"Luật kiểm lại số tiền, ngày, mã khớp?"}
    H -- "Lệch" --> I["Chặn tóm tắt, giữ số liệu luật, ghi nhật ký"]
    H -- "Khớp" --> J["Hiển thị tóm tắt 3 ý kèm số liệu luật"]
    G --> K["Người Q5 xem trước và gửi mô phỏng tại SC-6 khi đồng ý bật"]
    J --> K
```

| Bước | Chủ thể | Nội dung | Căn cứ |
|---|---|---|---|
| 1 | Người Q1 | Chọn kỳ tại SC-9 hoặc mở SC-10 | UC-12, UC-13 |
| 2 | Luật | Kiểm quyền Q1, phạm vi cửa hàng; kỳ sai định dạng trả 400 | BR-33 |
| 3 | Luật | SC-9: dựng tổng quan, vấn đề còn tồn, việc đã xử lý từ M2, M3, M4; kiểm tổng khớp màn tổng quan cùng kỳ (KPI-08). SC-10: tính CS1–CS5, xếp hạng theo P-10 kèm lý do; thiếu dữ liệu ghi "Chưa đủ dữ liệu" | BR-06, BR-12, R-M5-05, R-M5-08, R-M5-09 |
| 4 | Luật | Che dữ liệu theo F-11, gửi chỉ số đã tính cho AI; lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật | BR-18, F-07 |
| 5 | AI L2 | Viết tóm tắt 3 ý, không thêm số ngoài chỉ số | BR-06, BR-12 |
| 6 | Luật | AI không phản hồi: vẫn hiện số liệu của luật | F-07, R-M5-06 |
| 7 | Luật | Kiểm lại số tiền, ngày, mã trong đầu ra AI; lệch thì chặn tóm tắt, ghi nhật ký | BR-18, R-M5-06 |
| 8 | Người Q1 | Xem số liệu và tóm tắt hợp lệ | UC-12, UC-13 |
| 9 | Người Q5 | Xem trước và gửi bản tóm tắt mô phỏng tại SC-6 khi đồng ý chia sẻ đang bật (P1, F-14) | BR-13 |
