# M4. Phê duyệt – 03. Luồng nghiệp vụ

Tài liệu mô tả luồng nghiệp vụ của module M4: tra ma trận phê duyệt hai tầng để xác định số cấp, vai trò từng cấp; duyệt, từ chối, gửi; dừng ở "Chờ duyệt cấp N". M4 không gọi AI; nháp đầu vào do M3 soạn bằng luồng L1. AI đóng vai bên soạn, không phải người duyệt, không được tính là một cấp.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md); Góp ý mentor 17/12/2026; đề bài mục 6.4.

## 1. Luồng tra ma trận và phân cấp

```mermaid
flowchart TD
    A["Nháp AI L1 từ M3 đã qua kiểm lại số liệu [Luật]"] --> B["Hồ sơ vào Chờ duyệt: đọc hành động thực thi, số tiền, cờ thay đổi sổ sách [Luật]"]
    AI["[AI] AI là bên soạn, không phải người duyệt, không tính là một cấp"] -.-> A
    B --> C["Tính mức sàn theo bảng hành động; cộng dồn số tiền cùng hồ sơ và cùng bên giữ tiền của cửa hàng trong ngày đánh giá [Luật]"]
    C --> D["Đọc mức cửa hàng trong C3, lấy mức chặt hơn [Luật]"]
    D --> E{"Cấu hình hợp lệ?"}
    E -->|"Không"| X["Báo lỗi cấu hình, không vào Chờ duyệt [Luật]"]
    E -->|"Có"| F["Gán vai trò từng cấp từ C3, kiểm vai trò có Q3 [Luật]"]
    F --> G{"Số cấp áp dụng?"}
    G -->|"1 cấp"| H["Một người có Q3 theo C3 duyệt cấp 1: mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng [Người Q3]"]
    G -->|"2 cấp"| I["Quản lý duyệt cấp 1 [Người Q3]"]
    I --> J{"Còn tài khoản khác có vai trò cấp 2?"}
    J -->|"Có"| K["Chủ cửa hàng dùng tài khoản khác duyệt cấp 2 [Người Q3]"]
    J -->|"Không"| L["Dừng ở Chờ duyệt cấp 2, vẫn trong danh sách việc [Luật]"]
```

| Bước | Nút | Loại | Nội dung | BR / quy tắc |
|---|---|---|---|---|
| 1 | A | AI (M3), Luật | Nháp do AI soạn theo L1 đã qua bộ luật kiểm lại số tiền, ngày, mã; AI là bên soạn, không duyệt, không gửi, không được tính là một cấp | BR-21 luật cứng 1; R-M4-06; R-M4-21 |
| 2 | B | Luật | Hồ sơ chuyển từ "Phát hiện" sang "Chờ duyệt"; đọc loại hành động, số tiền thực thi, cờ thay đổi sổ sách | R-M4-01 |
| 3 | C | Luật | Mức sàn theo bảng hành động (R-M4-19): không thay đổi sổ sách 1 cấp nếu ≤ 1.000.000đ, 2 cấp nếu > 1.000.000đ; thay đổi sổ sách 2 cấp; cộng dồn tổng số tiền các hành động của cùng hồ sơ và tổng các hành động gửi cùng một bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá; vượt ngưỡng thì áp 2 cấp (R-M4-20) | BR-21; P-05; R-M4-01, R-M4-19, R-M4-20 |
| 4 | D | Luật | Chọn dòng C3 tầng cửa hàng khớp điều kiện; `so_cap_ap_dung = max(mức sàn, mức cửa hàng)` | R-M4-02, R-M4-03 |
| 5 | E, X | Luật | Thiếu dòng khớp, thiếu vai trò, vai trò không có Q3, hoặc cấu hình nới lỏng hơn mức sàn: dừng, trả 422 | R-M4-04 |
| 6 | F | Luật | Gán `vai_tro_cap[1..so_cap_ap_dung]` từ C3; chốt `matrix_version` (GA-22) | R-M4-05, R-M4-16 |
| 7 | G, H | Người Q3 | Hồ sơ 1 cấp: một người có Q3 theo C3 duyệt cấp 1 (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng), một người duyệt có tên; đó là người duyệt cấp cuối | R-M4-14, R-M4-21 |
| 8 | I | Người Q3 | Hồ sơ 2 cấp: Quản lý duyệt cấp 1 | R-M4-11 |
| 9 | J, K | Người Q3 | Còn tài khoản khác có vai trò cấp 2: Chủ cửa hàng dùng tài khoản khác duyệt cấp 2; giữ luật cứng 2 và luật cứng 3 | R-M4-07, R-M4-08, R-M4-11 |
| 10 | J, L | Luật | Không còn tài khoản hợp lệ khác: hồ sơ dừng "Chờ duyệt cấp 2", vẫn thuộc danh sách việc (ORD-01646) | R-M4-10; luật cứng 5 |

## 2. Luồng duyệt, từ chối và gửi

```mermaid
flowchart TD
    S["Hồ sơ ở Chờ duyệt cấp k [Luật]"] --> DEC{"Người có Q3 chọn hành động?"}
    DEC -->|"Từ chối"| REJ{"Có lý do?"}
    REJ -->|"Không"| E422["Trả 422, giữ nguyên trạng thái [Luật]"]
    REJ -->|"Có"| BACK["Hồ sơ về Phát hiện, ghi nhật ký [Luật]"]
    DEC -->|"Duyệt"| V{"Kiểm lại của luật khớp và đủ bằng chứng bắt buộc?"}
    V -->|"Không"| DIS["Nút Duyệt vô hiệu, giữ Chờ duyệt cấp k [Luật]"]
    V -->|"Có"| Q{"Có Q3 và đúng vai trò cấp k?"}
    Q -->|"Không"| E403["Trả 403, ghi nhật ký lần bị chặn [Luật]"]
    Q -->|"Có"| R2{"Tài khoản đã duyệt cấp trước?"}
    R2 -->|"Có"| E403B["Trả 403 luật cứng 2, giữ Chờ duyệt cấp k [Luật]"]
    R2 -->|"Không"| R3{"Cấp cuối của hồ sơ từ 2 cấp và tài khoản đã lập hoặc sửa nháp?"}
    R3 -->|"Có"| E403C["Trả 403 luật cứng 3, giữ Chờ duyệt cấp k [Luật]"]
    R3 -->|"Không"| AP["Ghi nhận duyệt cấp k, ghi nhật ký [Luật]"]
    AP --> MORE{"Còn cấp chưa duyệt?"}
    MORE -->|"Có"| WAIT["Chờ duyệt cấp k+1 [Luật]"]
    MORE -->|"Không"| DONE["Hồ sơ Đã duyệt [Luật]"]
    DONE --> SEND["Người duyệt cấp cuối bấm Gửi, thao tác riêng [Người Q3]"]
    SEND --> PREP["Hệ thống chỉ chuẩn bị gói gửi, không tự gửi; ghi nhật ký tên người gửi [Luật]"]
    PREP --> SIM["Gửi tới bên thứ ba giả lập [Luật]"]
    SIM --> TRACK["Đã gửi, rồi tự động Đang theo dõi [Luật]"]
    IT["Hồ sơ IN_TRANSIT, ví dụ ORD-02186 [Luật]"] --> ITW["Một người có Q3 xác nhận chờ, ngoài ma trận, không tính cấp; được xác nhận nhiều đơn một lần, ghi tên từng đơn [Người Q3]"]
    ITW --> ITL["Ghi nhật ký tài khoản, thời điểm và tên từng đơn [Luật]"]
```

| Bước | Nút | Loại | Nội dung | BR / quy tắc |
|---|---|---|---|---|
| 1 | S, DEC | Luật, Người Q3 | Người có Q3 mở SC-4, chọn hồ sơ "Chờ duyệt", chọn Duyệt hoặc Từ chối | UC-08; R-M4-17 |
| 2 | REJ, E422 | Người Q3, Luật | Từ chối thiếu lý do: trả 422, hồ sơ không đổi trạng thái | R-M4-12 |
| 3 | REJ, BACK | Người Q3, Luật | Từ chối có lý do: hồ sơ về "Phát hiện", ghi nhật ký | R-M4-12 |
| 4 | V, DIS | Luật | Nút Duyệt vô hiệu khi kiểm lại của luật chưa khớp hoặc thiếu bằng chứng bắt buộc; hồ sơ giữ "Chờ duyệt cấp k" | R-M4-22 |
| 5 | Q, E403 | Luật | Thiếu Q3 hoặc sai vai trò cấp: trả 403, ghi nhật ký lần bị chặn | R-M4-05, R-M4-18 |
| 6 | R2, E403B | Luật | Luật cứng 2: tài khoản đã duyệt cấp trước không duyệt cấp sau; trả 403 | R-M4-07 |
| 7 | R3, E403C | Luật | Luật cứng 3: tài khoản đã lập hoặc sửa nháp không duyệt cấp cuối của hồ sơ từ 2 cấp; trả 403 | R-M4-08 |
| 8 | AP | Luật | Ghi nhận duyệt cấp `k` kèm tài khoản, thời điểm, phiên bản C3 | R-M4-11 |
| 9 | MORE, WAIT | Luật | Còn cấp: hồ sơ giữ "Chờ duyệt", hiển thị "Chờ duyệt cấp k+1" | R-M4-11 |
| 10 | DONE | Luật | Đủ cấp: hồ sơ "Đã duyệt" | R-M4-11 |
| 11 | SEND | Người Q3 | Người duyệt cấp cuối bấm Gửi; thao tác riêng, có thể ngay sau khi duyệt trên cùng màn hình; tài khoản khác bị trả 403 | R-M4-13, R-M4-14, R-M4-22 |
| 12 | PREP, SIM, TRACK | Luật | Hệ thống chỉ chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi; gửi bên thứ ba giả lập; hồ sơ "Đã gửi" rồi tự động "Đang theo dõi" | R-M4-13, R-M4-22; BR-16 |
| 13 | IT, ITW, ITL | Luật, Người Q3 | Hồ sơ IN_TRANSIT (ORD-02186): một người có Q3 xác nhận "chờ" ngoài ma trận, không tính cấp; được xác nhận nhiều đơn một lần, ghi tên từng đơn, tài khoản, thời điểm | R-M4-15; BR-19 |

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Mức sàn | Theo cờ thay đổi sổ sách hoặc ngưỡng đơn lẻ | Theo bảng hành động → số cấp mức sàn; hành động đã xếp chặt hơn giữ mức chặt hơn (CHARGEBACK 2 cấp); thêm bước cộng dồn chống chia nhỏ | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Chống chia nhỏ | Chưa có | Ngưỡng 1.000.000đ áp trên tổng hành động cùng hồ sơ và tổng hành động gửi cùng một bên giữ tiền của cùng cửa hàng trong cùng ngày đánh giá; vượt ngưỡng thì 2 cấp | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Người duyệt hồ sơ 1 cấp | Quản lý duyệt cấp 1 | Một người có Q3 theo C3 duyệt (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng), một người duyệt có tên; AI là bên soạn, không phải người duyệt, không tính cấp | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Nút Duyệt và Gửi | Duyệt rồi gửi tới bên thứ ba giả lập | Nút Duyệt vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng bắt buộc; Gửi là thao tác riêng của người duyệt cấp cuối; hệ thống chỉ chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Xác nhận "chờ" IN_TRANSIT | Một người có Q3 xác nhận từng đơn | Một người có Q3 xác nhận nhiều đơn một lần, ghi tên từng đơn | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
