# M3. Hồ sơ xử lý – 03. Luồng nghiệp vụ

Tài liệu mô tả luồng nghiệp vụ của module M3 bằng hai sơ đồ Mermaid: vòng đời hồ sơ từ phát hiện đến đóng và luồng AI L1. Mỗi nút ghi rõ vai trò thực hiện: `[Luật]`, `[AI]` hoặc `[Người Qx]`. Nguồn: BRD v1.1; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 7 và mục 12.

## 1. Sơ đồ vòng đời hồ sơ

```mermaid
flowchart TD
    N1["[Luật] M2 xác định ngoại lệ is_exception = 1"] --> N2["[Luật] Mở hồ sơ Phát hiện, gán hướng xử lý theo mã nguyên nhân và người phụ trách có tên theo C5 (mã nguyên nhân, kênh → vai trò → tài khoản mặc định; vai trò chưa có tài khoản thì gán chủ cửa hàng); ghi nhật ký"]
    N2 --> N3["[AI] L1 tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn đổi: kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, mức ưu tiên, nháp"]
    N3 --> N4{"[Luật] Kiểm lại số tiền, ngày, mã"}
    N4 -- "lệch" --> N5["[Luật] Chặn nháp, hiện giá trị của luật"]
    N5 --> N3
    N4 -- "khớp" --> N7["[Luật] Tra ma trận C3 ra số cấp và vai trò từng cấp (AI không phải người duyệt, không tính cấp)"]
    N7 --> N8["Hồ sơ Chờ duyệt cấp 1"]
    N8 -. "người có Q2 sửa nháp trước khi duyệt (tùy chọn)" .-> N6["[Người Q2] Sửa nháp; mỗi lần sửa đi qua kiểm lại"]
    N6 --> N4
    N8 --> N9{"[Người Q3] Duyệt cấp hiện tại? Nút Duyệt vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng bắt buộc"}
    N9 -- "từ chối, kèm lý do" --> N2
    N9 -- "duyệt, chưa đủ số cấp" --> N8
    N9 -- "duyệt, đủ số cấp" --> N10["Hồ sơ Đã duyệt"]
    N10 --> N11["[Người Q3] Người duyệt cấp cuối bấm gửi theo hướng: yêu cầu bên giữ tiền, lệnh hoàn cổng thanh toán hoặc bút toán đề xuất cho người ghi sổ; hệ thống chỉ chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi"]
    N11 --> N12["[Luật] Hồ sơ Đã gửi"]
    N12 --> N13["[Luật] Hồ sơ Đang theo dõi"]
    N13 --> N14["[Người Q2] Ghi nhận Hãng đã phản hồi, không đổi trạng thái, không đổi số theo dõi"]
    N14 --> N13
    N13 --> N15["[Luật] Tính số theo dõi theo hướng: Còn thiếu / Còn phải hoàn / Còn chênh sổ"]
    N15 -- "số theo dõi lớn hơn 0" --> N13
    N15 -- "số theo dõi bằng 0" --> N16["[Luật] Hồ sơ Chờ xác nhận đóng"]
    N13 -. "quyết định xử lý phần còn lại đã duyệt theo ma trận" .-> N16
    N16 --> N17["[Người Q4] Xác nhận đóng"]
    N17 --> N18{"[Luật] Đủ chứng từ theo C4 theo hướng?"}
    N18 -- "thiếu" --> N19["[Luật] Từ chối 422, nêu chứng từ còn thiếu"]
    N19 --> N16
    N18 -- "đủ" --> N20["Hồ sơ Đã đóng, số theo dõi rời danh sách việc"]
```

### Giải thích từng bước

| Bước | Nút | Loại | Nội dung | BR |
|---|---|---|---|---|
| 1 | N1 | Luật | M2 phân loại đơn, gán mã nguyên nhân; chỉ đơn `is_exception = 1`, không gồm `NONE`, `IN_TRANSIT`, mới mở hồ sơ | BR-16, BR-15 |
| 2 | N2 | Luật | Tạo hồ sơ trạng thái "Phát hiện"; gán hướng xử lý theo mã nguyên nhân (D-15), hành động và số cấp mức sàn theo bảng QT; gán ngay một tài khoản phụ trách có tên theo C5 (mã nguyên nhân, kênh → vai trò → tài khoản mặc định của cửa hàng); vai trò chưa có tài khoản thì gán chủ cửa hàng; ghi nhật ký | BR-15, BR-16; R-M3-18 |
| 3 | N3 | AI | Hồ sơ vừa mở hoặc dữ liệu nguồn của đơn đổi: hệ thống tự gọi luồng L1, không cần bấm; đầu ra gồm kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, mức ưu tiên, nháp. Ca mơ hồ giữ cách cũ: xếp hạng giả thuyết, không đổi mã, không tự ghép | BR-17, BR-18; R-M3-19 |
| 4 | N4 | Luật | Kiểm lại mọi số tiền, ngày, mã trong đầu ra AI so với giá trị luật | BR-17, BR-18 |
| 5 | N5 | Luật | Lệch thì chặn nháp của AI, thay bằng nháp theo mẫu của luật (`fallback_used`), hiển thị giá trị của luật; AI không được sửa số; AI không phản hồi thì hồ sơ vẫn mở, số liệu luật vẫn hiện, người phụ trách tạo nháp thủ công | BR-17 |
| 6 | N6 | Người Q2 | Sửa nháp trước khi duyệt là tùy chọn, không bắt buộc; mỗi lần sửa đi qua kiểm lại của luật; nháp khớp thì hồ sơ chuyển thẳng "Chờ duyệt cấp 1" | BR-17, BR-15; R-M3-20 |
| 7 | N7 | Luật | Tra ma trận C3 tại phiên bản hiện hành: số cấp, vai trò từng cấp; ghi theo phiên bản ma trận khi hồ sơ vào "Chờ duyệt"; AI không bao giờ là người duyệt và không được tính là một cấp | BR-21, BR-31 |
| 8 | N8 | Hệ thống | Hiển thị "Chờ duyệt cấp N"; nếu không đủ người duyệt hợp lệ thì hồ sơ dừng tại đây | BR-21 |
| 9 | N9 | Người Q3 | Duyệt hoặc từ chối kèm lý do; hồ sơ 1 cấp do một người có Q3 theo C3 duyệt (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng); hồ sơ 2 cấp giữ luật cứng 2 và luật cứng 3; nút Duyệt vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng bắt buộc | BR-21; R-M3-21, R-M3-22 |
| 10 | N10 | Hệ thống | Đủ số cấp theo ma trận và thỏa 5 luật cứng | BR-21 |
| 11 | N11 | Người Q3 | Người duyệt cấp cuối bấm gửi theo hướng dòng tiền: Thu về gửi yêu cầu cho bên giữ tiền; Hoàn trả gửi lệnh hoàn cho cổng thanh toán; Chỉnh sổ chuyển bút toán đề xuất cho người ghi sổ; hệ thống chỉ chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi | BR-21, BR-16; R-M3-22 |
| 12 | N12 | Luật | Trạng thái "Đã gửi"; nội dung gửi theo hướng dòng tiền | BR-16 |
| 13 | N13 | Luật | Tự động sang "Đang theo dõi"; theo dõi số theo dõi của hướng | BR-16 |
| 14 | N14 | Người Q2 | Ghi ngày, nội dung phản hồi của bên giữ tiền; trường "Hãng đã phản hồi"; không đổi trạng thái, không đổi số theo dõi | BR-16 |
| 15 | N15 | Luật | Số theo dõi theo hướng (R-M3-06): Thu về `còn thiếu = số cần thu − số đã về theo sao kê`; Hoàn trả `còn phải hoàn = số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn`; Chỉnh sổ `còn chênh sổ` = chênh lệch giữa sổ và số theo luật. P1: tính lại khi nạp dữ liệu mới | BR-16 |
| 16 | N16 | Luật | Chỉ chuyển "Chờ xác nhận đóng" khi số theo dõi = 0 hoặc có quyết định xử lý phần còn lại (xóa nợ, hoàn tiền, chỉnh sổ) đã duyệt tại dòng thay đổi sổ sách | BR-16 |
| 17 | N17 | Người Q4 | Xác nhận đóng; không có đường tự đóng | BR-16 |
| 18 | N18 | Luật | Kiểm chứng từ theo C4 theo hướng: Thu về → dòng sao kê khớp; Hoàn trả → chứng từ hoàn tiền + quyết định đã duyệt; Chỉnh sổ → bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt; xóa nợ → quyết định đã duyệt + phản hồi bên giữ tiền | BR-16 |
| 19 | N19 | Luật | Thiếu chứng từ: 422 kèm danh sách chứng từ còn thiếu; hồ sơ giữ "Chờ xác nhận đóng" | BR-16 |
| 20 | N20 | Hệ thống | Trạng thái "Đã đóng"; số theo dõi rời danh sách việc | BR-16 |

Ghi chú: nhánh "-.->" từ N13 sang N16 là quyết định xóa nợ, hoàn tiền hoặc chỉnh sổ tại M4 (đã duyệt đủ số cấp ở dòng thay đổi sổ sách, bộ mẫu 2 cấp); khi đó hồ sơ sang "Chờ xác nhận đóng" dù số theo dõi > 0. Ba hướng dòng tiền giữ nguyên 7 trạng thái. Nhánh N9 "duyệt, chưa đủ số cấp" quay lại N8 với cấp kế tiếp. Hồ sơ 1 cấp do một người có Q3 theo C3 duyệt (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng); hồ sơ 2 cấp giữ luật cứng 2 (người duyệt cấp trước không duyệt cấp sau) và luật cứng 3 (người đã sửa nháp không duyệt cấp cuối); AI không phải người duyệt, không tính là một cấp, đóng vai bên soạn. Nháp khớp kiểm lại chuyển thẳng "Chờ duyệt cấp 1"; bước bắt buộc "người có Q2 xem, sửa, lưu nháp" đã bỏ, sửa nháp là tùy chọn của người có Q2 trước khi duyệt. CHARGEBACK (D-20): ngân hàng nhận thanh toán thẻ xử lý tranh chấp; DOSANA chuẩn bị hồ sơ bằng chứng, đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận; không thêm vai trò mới. ORD-00373 (Hoàn trả): còn phải hoàn 931.000đ; đóng khi có chứng từ hoàn tiền và quyết định đã duyệt.

## 2. Sơ đồ luồng AI L1 và kiểm lại

```mermaid
flowchart LR
    A["[Luật] Hồ sơ vừa mở hoặc dữ liệu đơn đổi: tự gọi L1"] --> B["[Luật] Lấy kết quả luật của đơn, che dữ liệu người mua"]
    B --> C["[AI] Luồng L1 giải thích và soạn nháp"]
    R["[Người Q1/Q2] Bấm Tạo lại giải thích (chỉ sinh lại)"] --> C
    C --> D{"[Luật] Kiểm lại số tiền, ngày, mã"}
    C -- "ca mơ hồ D-18 (ví dụ minh họa): TRANSFER_UNMATCHED có hai ứng viên" --> L["[AI] Xếp hạng giả thuyết, giải thích bằng chứng, không đổi mã, không tự ghép"]
    L --> D
    D -- "khớp" --> E["[Luật] Lưu nháp hợp lệ, chuyển thẳng Chờ duyệt cấp 1"]
    D -- "lệch" --> F["[Luật] Chặn nháp, hiển thị giá trị của luật"]
    C -- "không phản hồi" --> G["[Luật] Hồ sơ vẫn mở; trả 503; màn hình vẫn hiện số liệu luật"]
    G --> H["[Người Q2] Tạo nháp thủ công (giữ cách cũ)"]
    H --> D
    I["[Người Q2] Sửa nội dung nháp (tùy chọn)"] --> J["[Luật] Kiểm lại khi lưu"]
    J --> D
    E --> K["[Luật] Tra ma trận C3, chuyển Chờ duyệt khi đủ điều kiện"]
```

### Giải thích từng bước

| Bước | Nút | Loại | Nội dung | BR |
|---|---|---|---|---|
| 1 | A | Luật | Hồ sơ vừa mở hoặc dữ liệu nguồn của đơn thay đổi: hệ thống tự gọi L1, không cần bấm; kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật | BR-17; R-M3-19 |
| 2 | B | Luật | Lấy kết quả luật đã tính; che tên, số điện thoại người mua trước khi gửi AI | BR-11, BR-17 |
| 3 | C | AI | Sinh kết luận một dòng, nguyên nhân tiếng Việt dễ hiểu, hành động đề xuất, mức ưu tiên và nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng; ca mơ hồ đưa giả thuyết xếp hạng, không đổi mã, không tự ghép; thiếu bằng chứng thì nói thiếu | BR-17, BR-18; R-M3-19 |
| 4 | D | Luật | Đối chiếu mọi số tiền, ngày, mã trong đầu ra với giá trị luật | BR-17, BR-18 |
| 5 | E | Luật | Khớp: lưu nháp hợp lệ và hồ sơ chuyển thẳng "Chờ duyệt cấp 1"; bỏ bước bắt buộc người có Q2 xem, sửa, lưu nháp; nháp chỉ được lưu, không được gửi | BR-17; R-M3-20 |
| 6 | F | Luật | Lệch: chặn nháp của AI, thay bằng nháp theo mẫu của luật (`fallback_used`); màn hình hiện giá trị của luật; AI không được sửa số | BR-17 |
| 7 | G | Luật | AI không phản hồi: hồ sơ vẫn mở; API AI trả 503; số liệu luật vẫn hiển thị; nút [Tạo nháp thủ công] hiện cho người có Q2 | BR-17, BR-18; R-M3-19 |
| 8 | H | Người Q2 | Tạo nháp thủ công (giữ cách cũ) rồi đi qua kiểm lại của luật | BR-17 |
| 9 | I | Người Q2 | Sửa nội dung nháp do AI soạn; tùy chọn trước khi duyệt; mỗi lần sửa đi qua kiểm lại | BR-17; R-M3-20 |
| 10 | J | Luật | Kiểm lại khi lưu; lệch thì chặn, hồ sơ không chuyển "Chờ duyệt" | BR-17 |
| 11 | K | Luật | Nháp hợp lệ: tra ma trận C3, xác định số cấp, chuyển "Chờ duyệt cấp 1" khi đủ điều kiện | BR-15, BR-21 |
| 12 | L | AI | Ví dụ minh họa D-18 (không lấy từ dữ liệu của Ban tổ chức): khoản báo có chưa gắn đơn (TRANSFER_UNMATCHED) khớp số tiền với hai đơn trong cửa sổ P-17; luật liệt kê ứng viên và tín hiệu (số tiền, thời điểm, tên người chuyển); AI xếp hạng giả thuyết, giải thích bằng chứng; không đổi mã nguyên nhân, không tự ghép; độ tin cậy Cao, Vừa, Thấp do luật tính theo số tín hiệu khớp; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp | BR-17, BR-18 |
| 13 | R | Người Q1/Q2 | Bấm "Tạo lại giải thích": chỉ sinh lại kết quả AI, không đổi mã nguyên nhân, không đổi số liệu luật, không tự gửi | BR-17; R-M3-19 |

Ghi chú: AI không có quyền gọi API ghi; tài khoản dịch vụ AI chỉ đọc dữ liệu đã che (BR-20). AI tự chạy khi hồ sơ mở và khi dữ liệu nguồn của đơn thay đổi; kết quả AI lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật để không gọi lại khi dữ liệu không đổi. Nút "Tạo lại giải thích" chỉ để sinh lại. AI không phản hồi: hồ sơ vẫn mở, số liệu luật vẫn hiển thị, người phụ trách tạo nháp thủ công theo cách cũ. Ca mơ hồ D-18 là ví dụ minh họa theo D-18, không lấy từ dữ liệu của Ban tổ chức: AI không đổi mã nguyên nhân và không tự ghép; người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên đi qua ma trận hai cấp.

## Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Gán người phụ trách khi mở hồ sơ | Gán vai trò theo C5 | Gán ngay tài khoản phụ trách có tên theo C5 (mã nguyên nhân, kênh → vai trò → tài khoản mặc định); vai trò chưa có tài khoản thì gán chủ cửa hàng; ghi nhật ký | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Thời điểm chạy AI L1 | Người dùng bấm "giải thích và soạn nháp" tại SC-3 | Tự chạy khi hồ sơ mở và khi dữ liệu nguồn đơn đổi; nút "Tạo lại giải thích" chỉ sinh lại | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Bước người có Q2 xem, sửa, lưu nháp | Bắt buộc trước khi vào "Chờ duyệt" | Bỏ bước bắt buộc; nháp khớp kiểm lại chuyển thẳng "Chờ duyệt cấp 1"; sửa nháp là tùy chọn, mỗi lần sửa đi qua kiểm lại | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Duyệt và gửi | Không có trên SC-3; người duyệt cấp cuối bấm gửi | Hồ sơ 1 cấp do một người có Q3 theo C3 duyệt; AI không phải người duyệt, không tính cấp; nút Duyệt vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng; hệ thống chỉ chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
| Xác nhận "chờ" IN_TRANSIT | Một người có Q3 xác nhận từng đơn | Một người có Q3 xác nhận nhiều đơn một lần, ghi tên từng đơn | Góp ý mentor 17/12/2026; đề bài mục 6.4 |
