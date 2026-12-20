# Wireframe tổng hợp hệ thống DOSANA

## 1. Phạm vi

Tài liệu gộp đặc tả wireframe của 7 module thành một bản thống nhất cho 14 màn hình SC-0 đến SC-14, bỏ SC-7. Tài liệu gồm quy ước giao diện chung, bản đồ điều hướng, ma trận quyền và vai trò, hành trình demo, danh mục màn hình, chi tiết từng màn hình và phụ lục điểm lệch đã xử lý.

Mục 7 ghép nguyên văn từ đặc tả module và là nguồn sự thật cho các mục 1–6, 8. Quy ước hiển thị áp dụng: nhãn AI theo ba luồng L1, L2, L3 (D-10); chế độ mô phỏng đặt ở thanh trên chung (D-03); ngày đánh giá hiển thị dạng ngày "02/12/2026" (D-02); thanh điều hướng trái có mục "Nạp dữ liệu" cho tài khoản có Q2 (D-07). Quyền Q2 có tên "Sửa nháp và nhập liệu" (mục 5.1). Mã lỗi dùng bộ mã lỗi chung tại mục 13 của tài liệu quy ước.

Nguồn: docs/brd/BRD_DOSANA_v1.1.md; đặc tả gốc tại docs/functions/*/04_wireframe.md; quy ước chung tại docs/shared/00_quy_uoc_va_danh_muc.md

## 2. Quy ước giao diện chung

Khung chung áp dụng cho mọi màn hình sau đăng nhập. Mỗi màn hình gồm thanh trên, thanh điều hướng trái theo module và vùng nội dung.

![Khung chung của ứng dụng (minh họa bằng SC-1)](html/img/SC-1.png)

Bộ giao diện HTML: thư mục `docs/wireframe/html/` (mỗi màn hình một file `SC-x.html`, dùng chung `assets/app.css`; ảnh chụp trong `html/img/`). Thanh bên trái là liên kết thật giữa các màn hình.

| Thành phần trên khung chung | Nội dung |
|---|---|
| Tên hệ thống | "DOSANA", cố định bên trái thanh trên |
| Bộ chọn cửa hàng | Danh sách cửa hàng trong phạm vi phiên, hiển thị `[MCH-018 ▼]` |
| Ngày đánh giá | Ngày chốt đối soát hiển thị dạng ngày "02/12/2026" (D-02); giờ chốt 23:59:59 chỉ ghi trong định nghĩa P-01; mặc định 02/12/2026 (P-01); hiển thị theo chế độ đang xem |
| Nhãn "Mô phỏng" | Chỉ hiện khi F-12 bật; nằm cạnh bộ chọn ngày đánh giá trên thanh trên chung, áp dụng cho mọi màn hình đọc kết quả đối soát; không màn hình nào có ô chọn mô phỏng riêng; kết quả mô phỏng không ghi đè chế độ chuẩn (D-03) |
| Tài khoản và vai trò | Tên tài khoản, vai trò, tập quyền hiệu lực lấy từ phiên |
| Chế độ | "Chuẩn (P-01)" hoặc "Mô phỏng (T3 04/12/2026)" |
| Thao tác ghi ở chế độ mô phỏng | Mọi thao tác ghi (duyệt, gửi, đóng, xác nhận "chờ", nạp dữ liệu) bị vô hiệu; API trả 409 `STATE_CONFLICT` (D-03) |
| Thanh điều hướng trái | Nhóm màn hình theo module; chỉ hiện mục tài khoản được phép mở; có mục "Nạp dữ liệu" cho tài khoản có Q2, mở SC-8 (D-07) |
| Chuông cảnh báo | Số cảnh báo mới AL-00 đến AL-04 của F-28; bấm một cảnh báo mở SC-3 của hồ sơ (D-26) |
| Nút [Chạy hằng ngày] | Chỉ hiện cho tài khoản có Q2; MVP chạy bộ kết nối mô phỏng theo ngày đánh giá (F-28, D-26) |

SC-0 giữ khối đăng nhập riêng vì chưa có phiên. Các khối bố cục ở mục 7 giữ phần thân từ file gốc; thanh trên của khung từng màn hình dùng khung chung nêu trên.

**Ký hiệu dùng trong khung**

| Ký hiệu | Nghĩa |
|---|---|
| `[Nút]` | Nút bấm hoặc liên kết hành động, ví dụ `[Duyệt cấp 2]` |
| `(o)` | Ô chọn một đang được chọn |
| `( )` | Ô chọn một không được chọn |
| `[x]` | Ô chọn nhiều đang được chọn |
| `[ ]` | Ô chọn nhiều không được chọn |
| `▼` | Danh sách thả xuống |
| `[nhãn trạng thái]` | Nhãn trạng thái hồ sơ hoặc trạng thái nạp, ví dụ `[Đang theo dõi]`, `[Chờ duyệt cấp 1]` |
| `[—]` | Giá trị chưa có trong nguồn hoặc đang chờ API trả |
| `[__________]` | Ô nhập văn bản, số hoặc ngày |
| `[>]` | Dòng có thể mở rộng để xem chi tiết |
| `·` | Phân tách các mục trên cùng một dòng |
| `+---+` | Đường viền khung; độ rộng khối tối đa 80 ký tự |

**Quy ước nhãn AI (F-07, D-10)**

| Mã luồng | Dùng ở | Nhãn trong khung AI |
|---|---|---|
| L1 (nháp) | SC-3 | "Do AI soạn, cần người duyệt" |
| L2 (tóm tắt) | SC-6, SC-9, SC-10 | "Do AI tóm tắt từ số liệu của luật" |
| L3 (tư vấn VPBank) | SC-5 | "Do AI giải thích, có trích nguồn" |

1. Mọi khung AI ở trạng thái lỗi có dòng "AI không phản hồi: số liệu của luật vẫn hiển thị".
2. AI không có quyền ghi, không duyệt, không gửi. Mọi hành động thực thi do người có quyền thực hiện.
3. AI không phản hồi (503 `AI_UNAVAILABLE`) thì khung AI vẫn hiện số liệu của luật; màn hình không che khối tiền, chỉ số hay dòng gốc.
4. Đầu ra AI lệch số liệu của luật thì chặn nội dung AI và thay bằng nháp theo mẫu của luật (`fallback_used`, nhãn "Nháp theo mẫu"), giữ số liệu luật; 422 `BUSINESS_RULE_VIOLATION` chỉ dùng khi người sửa nháp nhập số lệch luật.
5. Kết quả AI lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật.

**Quy ước chỉ xem và thiếu quyền**

| Trường hợp | Hiển thị |
|---|---|
| RM | Xem SC-1, SC-5, SC-10 của cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank"; hiện nhãn "Chỉ xem"; nút ghi ẩn hoặc vô hiệu kèm lý do; không thấy dữ liệu người mua |
| Tuân thủ | Xem SC-14, không thao tác nghiệp vụ |
| Tài khoản có quyền xem nhưng thiếu quyền ghi | Nút ghi ẩn hoặc vô hiệu, kèm lý do thiếu quyền; gọi API ghi trực tiếp trả 403 `ROLE_FORBIDDEN` và ghi nhật ký |
| Tài khoản thiếu quyền xem | Thông báo không đủ quyền; không hiển thị dữ liệu của màn hình; API trả 403 `ROLE_FORBIDDEN` |
| Màn hình ngoài phạm vi vai trò | Trả 403 `ROLE_FORBIDDEN`; không hiện dữ liệu |

**Thuật ngữ thống nhất dùng trong tài liệu**

| Dùng | Không dùng |
|---|---|
| cửa hàng | shop, merchant |
| hồ sơ | ticket, case |
| Còn thiếu | còn thiếu, số thiếu |
| Hãng đã phản hồi | phản hồi hãng, carrier response |
| Chờ duyệt cấp N | chờ duyệt cấp k, pending level N |

## 3. Bản đồ điều hướng

Cạnh nét liền là chuyển màn hình theo hành động ghi trong file 04. Cạnh nét đứt là vào màn hình qua thanh điều hướng trái của khung chung mục 2. Nhãn trong ngoặc kép là nhãn nút hoặc hành động.

```mermaid
flowchart LR
  SC0["SC-0 Đăng nhập và chọn cửa hàng"]
  SC1["SC-1 Tổng quan cửa hàng"]
  SC2["SC-2 Việc cần xử lý (trang đầu)"]
  SC3["SC-3 Chi tiết đơn và hồ sơ"]
  SC4["SC-4 Hàng chờ duyệt"]
  SC5["SC-5 Kênh thu và phương án VPBank"]
  SC6["SC-6 Đồng ý và chia sẻ"]
  SC8["SC-8 Nạp dữ liệu"]
  SC9["SC-9 Báo cáo đối soát theo kỳ"]
  SC10["SC-10 Sức khỏe dòng tiền"]
  SC11["SC-11 Lịch tiền về"]
  SC12["SC-12 Quản trị vai trò và tài khoản"]
  SC13["SC-13 Quản trị cấu hình"]
  SC14["SC-14 Nhật ký kiểm toán"]
  BELL["Chuông cảnh báo trên thanh trên chung"]

  SC0 -->|"Vào cửa hàng"| SC2
  BELL -->|"Mở cảnh báo"| SC3
  SC2 -.->|"Thanh điều hướng trái"| SC1
  SC0 -->|"Chọn cửa hàng RM, chỉ xem"| SC1
  SC0 -->|"Chọn cửa hàng RM, chỉ xem"| SC5
  SC0 -->|"Chọn cửa hàng RM, chỉ xem"| SC10
  SC1 -->|"Mở chi tiết đơn"| SC3
  SC1 -->|"Nạp dữ liệu, quyền Q2"| SC8
  SC1 -.->|"Thanh điều hướng trái"| SC2
  SC1 -.->|"Thanh điều hướng trái"| SC5
  SC1 -.->|"Thanh điều hướng trái"| SC6
  SC1 -.->|"Thanh điều hướng trái"| SC9
  SC1 -.->|"Thanh điều hướng trái"| SC10
  SC1 -.->|"Thanh điều hướng trái"| SC11
  SC1 -.->|"Thanh điều hướng trái"| SC12
  SC1 -.->|"Thanh điều hướng trái"| SC13
  SC1 -.->|"Thanh điều hướng trái"| SC14
  SC2 -->|"Xem chi tiết đơn"| SC3
  SC3 -->|"Chuyển Chờ duyệt"| SC4
  SC4 -->|"Từ chối"| SC3
  SC4 -->|"Gửi"| SC3
  SC5 -->|"Liên kết xem trước, gửi tại SC-6"| SC6
  SC10 -->|"Liên kết xem trước, gửi tại SC-6"| SC6
```

Trang đầu sau đăng nhập là SC-2 "Việc cần xử lý" (D-25); SC-1 vào qua thanh điều hướng trái. SC-8, SC-9, SC-11, SC-12, SC-13, SC-14 vào qua thanh điều hướng trái. SC-1 mở SC-8 bằng nút [Nạp dữ liệu] cho tài khoản có Q2 (D-07).

## 4. Ma trận màn hình × quyền và vai trò

Quy ước ô: "Xem" là màn hình chỉ đọc với quyền hoặc vai trò đó; "Thao tác" là quyền hoặc vai trò đó mở nút hành động ghi hoặc hành động nghiệp vụ; "–" là không có quyền truy cập. Dữ liệu lấy từ mục "Quyền truy cập" và "Hành động theo quyền" của mục 7.

Tên quyền theo mục 5.1 của tài liệu quy ước: Q1 Xem; Q2 Sửa nháp và nhập liệu; Q3 Duyệt và gửi; Q4 Đóng hồ sơ; Q5 Quản trị.

| Màn hình | Q1 | Q2 | Q3 | Q4 | Q5 | RM | Tuân thủ |
|---|---|---|---|---|---|---|---|
| SC-0 | Xem | Xem | Xem | Xem | Xem | Xem | Xem |
| SC-1 | Xem | – | – | – | – | Xem | – |
| SC-2 | Xem | Thao tác (chạy lại đối soát) | – | – | – | – | – |
| SC-3 | Xem | Thao tác | Thao tác (gồm xác nhận "chờ") | Thao tác | – | – | – |
| SC-4 | Xem | – | Thao tác | – | – | – | – |
| SC-5 | Xem | – | – | – | – | Xem | – |
| SC-6 | Xem (xem trước bản tóm tắt) | – | – | – | Thao tác (bật đồng ý, gửi) | – | – |
| SC-7 | Không dùng từ v1.1 | – | – | – | – | – | – |
| SC-8 | Xem (lịch sử nạp) | Thao tác | – | – | – | – | – |
| SC-9 | Xem | – | – | – | – | – | – |
| SC-10 | Xem | – | – | – | Thao tác | Xem | – |
| SC-11 | Xem | – | – | – | – | – | – |
| SC-12 | – | – | – | – | Thao tác | – | – |
| SC-13 | – | – | – | – | Thao tác | – | – |
| SC-14 | Xem | – | – | – | – | – | Xem |

Ghi chú ma trận:

1. SC-0 mở cho mọi tài khoản ở bước đăng nhập; ô "Xem" ghi phạm vi sau đăng nhập. Hành động chọn cửa hàng của RM là chọn phạm vi xem.
2. SC-2: Q2 chạy lại đối soát (mục 5.1); Q3 không thao tác trên SC-2; xác nhận "chờ" mở tại SC-3.
3. SC-3: Q2 sửa nháp, tạo nháp thủ công, ghi nhận "Hãng đã phản hồi"; Q3 xác nhận "chờ" với khoản IN_TRANSIT tại SC-3 (D-05), không qua SC-4, không mở hồ sơ; duyệt, từ chối, gửi thực hiện tại SC-4; Q4 xác nhận đóng hồ sơ.
4. SC-5: Q1 gồm xem khuyến nghị, mở chi tiết bảy tiêu chí và hỏi AI L3; không có hành động ghi.
5. SC-6: Q1 xem trạng thái, lịch sử và xem trước bản tóm tắt (P1); Q5 bật, thu hồi đồng ý và gửi mô phỏng bản tóm tắt (P1).
6. SC-7 không dùng từ v1.1; ghi một lần tại cột Q1.
7. SC-8: Q2 nạp dữ liệu; Q1 xem lịch sử nạp ở chế độ chỉ đọc (D-07). RM và Tuân thủ không mở được SC-8.
8. SC-10: Q1 xem và xem trước bản tóm tắt tại SC-6; Q5 gửi bản tóm tắt tại SC-6 khi đồng ý chia sẻ đang bật; SC-10 chỉ có liên kết sang SC-6.
9. SC-12, SC-13: chỉ Q5; mức sàn của SC-13 chỉ đọc với mọi tài khoản.
10. SC-14: Tuân thủ hoặc người có Q1 trong cửa hàng; không có chức năng sửa, xóa.

## 5. Hành trình demo

Bốn tình huống lấy số liệu từ mục 15 của tài liệu quy ước và mục 7. Ngày theo D-01; xác nhận "chờ" theo D-05; tiền của khách theo D-12; hàng chờ hai cấp theo D-13. Thứ tự màn hình có thể lặp lại màn hình khi quay lại theo dõi.

### 5.1 Bốn tình huống demo

| Tình huống | Thứ tự màn hình | Thao tác | Người thực hiện theo quyền | Kết quả hiển thị |
|---|---|---|---|---|
| ORD-00047 / MCH-018 (COD, 418.460đ) | SC-0 → SC-1 → SC-2 → SC-3 → SC-4 → SC-3 → SC-11 → SC-9 → SC-6 → SC-14 | Đăng nhập, vào MCH-018; xem danh sách việc; mở chi tiết đơn; sửa hoặc lưu nháp; duyệt cấp 1 và gửi; theo dõi; xem lịch tiền về, báo cáo kỳ, bản tóm tắt, nhật ký | Kế toán (Q1, Q2) xem, sửa nháp, ghi nhận "Hãng đã phản hồi"; Quản lý (Q3) duyệt cấp 1 và gửi; người có Q4 xác nhận đóng; người có Q1 xem trước bản tóm tắt tại SC-6; Chủ cửa hàng (Q5) gửi bản tóm tắt tại SC-6 | SC-1: ORD-00047, J&T, COD_NOT_REMITTED, 418.460đ, Đang theo dõi, phụ trách Kế toán. SC-2: QT-03, hạn 15/09/2026, Quá hạn. SC-3: COD đã thu 436.000đ, phí hãng 17.540đ, số cần đòi 418.460đ, ngày tiền về dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026, đã về theo sao kê 300.000đ, Còn thiếu 118.460đ; đường duyệt 1 cấp, cấp 1 Quản lý. SC-4: 1/1, Quản lý, 418.460đ, Chờ duyệt cấp 1. SC-11: quá hạn, 418.460đ, dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026. SC-9: vấn đề còn tồn 418.460đ; việc đã xử lý Gửi yêu cầu J&T, Đã gửi. SC-6: ORD-00047 còn thiếu 118.460đ, trạng thái Đang theo dõi. SC-14: Duyệt cấp 1 ORD-00047; Đóng hồ sơ ORD-00047; dòng gốc sao kê ghi nhận 300.000đ trên 418.460đ |
| ORD-00373 / MCH-011 (DUPLICATE_CAPTURE, hai giao dịch 931.000đ) | SC-0 → SC-1 → SC-4 → SC-6 | Chọn MCH-011; xem hàng chờ và chi tiết hồ sơ; Quản lý duyệt cấp 1; Chủ cửa hàng duyệt cấp 2; người duyệt cấp cuối gửi; xem trước bản tóm tắt | Quản lý (Q3) duyệt cấp 1; Chủ cửa hàng (Q3) duyệt cấp 2 và gửi; người có Q1 xem trước bản tóm tắt; Chủ cửa hàng (Q5) gửi bản tóm tắt; hai cấp do hai tài khoản khác nhau, tài khoản đã duyệt cấp 1 bị chặn ở cấp 2 | SC-1: tiền của khách đang giữ 922.807đ ghi kèm ORD-00373, MCH-011; số phải hoàn khách 931.000đ. SC-4: ORD-00373, MCH-011, DUPLICATE_CAPTURE, đề xuất Hoàn tiền cho khách 931.000đ, có thay đổi sổ sách; số cấp yêu cầu 2; cấp 1 Quản lý đã duyệt; đang chờ cấp 2 Chủ cửa hàng; nút Duyệt cấp 2, Từ chối. Danh sách ghi 2/2, Chủ cửa hàng, 931.000đ, Chờ duyệt cấp 2. SC-6: ORD-00373 hoàn 931.000đ, cần duyệt hai cấp |
| ORD-02186 / MCH-018 (IN_TRANSIT tại 02/12/2026) | SC-0 → SC-1 → SC-2 → SC-3 → SC-11 → SC-9 → SC-14 | Xem đơn IN_TRANSIT; xác nhận "chờ" kèm ngày kiểm lại tại SC-3; xem lịch tiền về, báo cáo kỳ, nhật ký | Kế toán (Q1) xem; người có Q3 xác nhận "chờ" tại SC-3, không qua SC-4, không mở hồ sơ, không phải duyệt, không tính số cấp | SC-1: ORD-02186, GHTK, IN_TRANSIT, 120.990đ, Chờ; bản đồ tiền GHTK trong hạn 120.990đ, hạn 03/12/2026. SC-2: QT-05, IN_TRANSIT, 120.990đ, hạn 03/12/2026, Trong hạn – Chưa tới hạn, không đòi, không có nút khiếu nại; thanh tổng hợp 2 đơn, còn thiếu 418.460đ, tiền đang rủi ro 418.460đ, không gồm IN_TRANSIT. SC-3: nhãn Chưa tới hạn, không đòi, ghi chú không mở hồ sơ; dự kiến 02/12/2026, hạn 03/12/2026; chọn ngày kiểm lại, bấm Xác nhận chờ. SC-11: ORD-02186, dự kiến 02/12/2026, hạn 03/12/2026, COD, GHTK, 120.990đ, Trong hạn. SC-9: vấn đề còn tồn 120.990đ; việc đã xử lý Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ). SC-14: Xác nhận chờ ORD-02186. Tại T3 04/12/2026 trong chế độ mô phỏng, ORD-02186 quá hạn; thao tác ghi bị vô hiệu, API trả 409 STATE_CONFLICT |
| ORD-01646 / MCH-030 (COD J&T, 2.532.000đ, phí 48.980đ, số cần đòi 2.483.020đ, cần hai cấp) | SC-0 → SC-4 → SC-14 | Chọn MCH-030; xem hồ sơ cần hai cấp; Quản lý duyệt cấp 1; xem nhật ký | Quản lý (Q3) duyệt cấp 1; Chủ cửa hàng (Q3) duyệt cấp 2 và gửi; hai cấp do hai tài khoản khác nhau; cửa hàng chỉ có một tài khoản có Q3 thì hồ sơ dừng ở "Chờ duyệt cấp 2"; người có Q1 xem; Tuân thủ xem nhật ký | SC-4: ORD-01646, 2/2, Chủ cửa hàng, 2.483.020đ, Chờ duyệt cấp 2; cửa hàng chỉ có một tài khoản có Q3 (mang hai vai trò Quản lý và Chủ cửa hàng), tài khoản này chỉ duyệt được cấp 1 nên hồ sơ dừng ở "Chờ duyệt cấp 2", vẫn thuộc danh sách việc. SC-14: Duyệt cấp 1 ORD-01646, tài khoản Q3 Quản lý; phiên bản cấu hình 1. Tình huống chuẩn ghi COD J&T 2.532.000đ, phí 48.980đ, số cần đòi 2.483.020đ |

### 5.2 Góc nhìn cửa hàng MCH-018

| Màn hình | Nội dung và thao tác | Người thực hiện theo quyền | Kết quả hiển thị |
|---|---|---|---|
| SC-1 | Xem 6 chỉ số, bản đồ tiền theo bên giữ, danh sách việc; nút [Nạp dữ liệu] cho tài khoản có Q2 | Kế toán (Q1); người có Q2 mở SC-8; RM chỉ xem khi được phân công và đang bật đồng ý | Tiền đang rủi ro 418.460đ, kênh COD 418.460đ; tiền của khách đang giữ 0đ; tuổi nợ quá hạn từ 16/09/2026; J&T quá hạn 418.460đ, hạn 15/09/2026; GHTK trong hạn 120.990đ, hạn 03/12/2026; ORD-00047 Đang theo dõi; ORD-02186 Chờ |
| SC-2 | Lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân; mở chi tiết | Kế toán (Q1); người có Q2 chạy lại đối soát | 2 đơn: QT-03 ORD-00047 418.460đ hạn 15/09/2026 Quá hạn; QT-05 ORD-02186 120.990đ hạn 03/12/2026 Trong hạn – Chưa tới hạn, không đòi; còn thiếu 418.460đ; tiền đang rủi ro 418.460đ |
| SC-3 | Xem khối tiền, dòng gốc, công thức, bằng chứng, khung AI L1; sửa nháp; ghi nhận "Hãng đã phản hồi"; xác nhận "chờ"; xác nhận đóng | Kế toán (Q1, Q2); người có Q3 xác nhận "chờ" tại SC-3; người có Q4 xác nhận đóng | ORD-00047 Đang theo dõi, dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026, Còn thiếu 118.460đ; ORD-02186 Chưa tới hạn, không đòi, dự kiến 02/12/2026, hạn 03/12/2026 |
| SC-4 | Xem hàng chờ; duyệt, từ chối, gửi | Quản lý, Chủ cửa hàng (Q3) | ORD-00047 cấp 1/1 Quản lý 418.460đ Chờ duyệt cấp 1; ORD-02186 (IN_TRANSIT) không hiển thị trên SC-4; xác nhận "chờ" thực hiện tại SC-3 |
| SC-5 | Xem điểm kênh, kết luận giữ, đổi, thêm, bỏ; phương án VPBank cho cổng web; hỏi AI L3; mở liên kết bản tóm tắt tại SC-6 | Kế toán (Q1); RM chỉ xem | Quầy QR VietQR Giữ; quầy thẻ POS/SmartPOS Giữ; cổng web hiện tại Giữ; EcomPay so sánh; COD giữ kênh bán; EcomPay 0,7% + 1.500đ/giao dịch, OnePay 1,76%; dòng tiền COD MCH-018 |
| SC-6 | Bật hoặc thu hồi đồng ý "chia sẻ với VPBank"; xem trước bản tóm tắt; gửi mô phỏng bản tóm tắt | Chủ cửa hàng (Q5) bật, thu hồi, gửi; người có Q1 xem trạng thái, lịch sử và xem trước bản tóm tắt | Tóm tắt 3 ý: ORD-00047 còn thiếu 118.460đ, Đang theo dõi; ORD-00373 hoàn 931.000đ, cần duyệt hai cấp; ORD-02186 IN_TRANSIT tại 02/12/2026, chờ xác nhận |
| SC-8 | Chọn bảng `sales_orders`, tệp `sales_orders.csv`, kiểm tra trước hoặc nạp; xem lịch sử nạp | Kế toán, Chủ cửa hàng (Q2) nạp dữ liệu; người có Q1 xem lịch sử nạp ở chế độ chỉ đọc | IMP-0001, Hoàn tất có lỗi, Lỗi 3; cảnh báo toàn vẹn: không |
| SC-9 | Chọn kỳ 01/12/2026 đến 02/12/2026; xem báo cáo; tạo lại tóm tắt AI | Kế toán (Q1) | Tiền rủi ro 418.460đ; ORD-00047 418.460đ; ORD-02186 120.990đ; việc đã xử lý Gửi yêu cầu J&T Đã gửi; Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ) |
| SC-10 | Xem CS1–CS5, xếp hạng, lý do; tạo lại tóm tắt AI; mở liên kết bản tóm tắt tại SC-6 | Kế toán (Q1); RM chỉ xem | CS3a Đơn thu thừa 0%, Ổn định; nhóm thiếu dữ liệu ghi Chưa đủ dữ liệu |
| SC-11 | Chuyển ngày hoặc tuần; xem khoản dự kiến và nhóm quá hạn | Kế toán (Q1) | ORD-02186 120.990đ dự kiến 02/12/2026 hạn 03/12/2026 Trong hạn; ORD-00047 418.460đ dự kiến 14/09/2026 hạn 15/09/2026 Quá hạn từ 16/09/2026 |
| SC-14 | Lọc theo hồ sơ, tài khoản, thời gian, hành động; xem chi tiết bản ghi | Tuân thủ hoặc người có Q1, chỉ đọc | Duyệt cấp 1 ORD-00047; Bật đồng ý MCH-018; Xác nhận chờ ORD-02186; Duyệt cấp 1 ORD-01646; Đóng hồ sơ ORD-00047 |

### 5.3 Góc nhìn cửa hàng MCH-011

| Màn hình | Nội dung và thao tác | Người thực hiện theo quyền | Kết quả hiển thị |
|---|---|---|---|
| SC-0 | Chọn cửa hàng MCH-011 sau đăng nhập | Tài khoản của MCH-011 | Chỉ thấy cửa hàng trong phạm vi phiên |
| SC-1 | Xem bản đồ tiền và dòng tiền của khách | Người có Q1 | Tiền của khách đang giữ 922.807đ, ghi kèm ORD-00373, MCH-011; số phải hoàn khách 931.000đ |
| SC-4 | Xem hồ sơ ORD-00373; duyệt cấp 1, duyệt cấp 2, gửi | Quản lý (Q3) cấp 1; Chủ cửa hàng (Q3) cấp 2 và gửi | MCH-011, DUPLICATE_CAPTURE, Hoàn tiền cho khách 931.000đ, có thay đổi sổ sách, 2 cấp; 2/2, Chủ cửa hàng, Chờ duyệt cấp 2; cấp 1 Quản lý đã duyệt |
| SC-5 | Xem mục C dòng tiền sàn cho MCH-011 | Người có Q1; RM chỉ xem | "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp" cho Shopee, TikTok Shop |
| SC-6 | Xem trước bản tóm tắt có nội dung ORD-00373; gửi mô phỏng bản tóm tắt | Người có Q1 xem trước; Chủ cửa hàng (Q5) gửi | ORD-00373 hoàn 931.000đ, cần duyệt hai cấp |

## 6. Danh mục màn hình

| SC | Tên | Module | Tầng | File đặc tả gốc |
|---|---|---|---|---|
| SC-0 | Đăng nhập và chọn cửa hàng | N | P0 | docs/functions/N_nen_tang_kiem_soat/04_wireframe.md |
| SC-1 | Tổng quan cửa hàng | M5 | P0 | docs/functions/M5_tong_quan_bao_cao/04_wireframe.md |
| SC-2 | Việc cần xử lý | M2 | P0 | docs/functions/M2_doi_soat/04_wireframe.md |
| SC-3 | Chi tiết đơn và hồ sơ | M3 | P0 (P1: tính lại "còn thiếu" khi nạp sao kê mới) | docs/functions/M3_ho_so_xu_ly/04_wireframe.md |
| SC-4 | Hàng chờ duyệt | M4 | P0 | docs/functions/M4_phe_duyet/04_wireframe.md |
| SC-5 | Kênh thu và phương án VPBank | M6 | P0 | docs/functions/M6_kenh_thu_vpbank/04_wireframe.md |
| SC-6 | Đồng ý và chia sẻ | N | P0 (đồng ý); P1 (xem trước, gửi bản tóm tắt F-14) | docs/functions/N_nen_tang_kiem_soat/04_wireframe.md |
| SC-7 | Không dùng từ v1.1 | – | – | – (không có file đặc tả) |
| SC-8 | Nạp dữ liệu | M1 | P0 | docs/functions/M1_du_lieu/04_wireframe.md |
| SC-9 | Báo cáo đối soát theo kỳ | M5 | P0 | docs/functions/M5_tong_quan_bao_cao/04_wireframe.md |
| SC-10 | Sức khỏe dòng tiền | M5 | P1 | docs/functions/M5_tong_quan_bao_cao/04_wireframe.md |
| SC-11 | Lịch tiền về | M5 | P1 | docs/functions/M5_tong_quan_bao_cao/04_wireframe.md |
| SC-12 | Quản trị vai trò và tài khoản | N | P1 | docs/functions/N_nen_tang_kiem_soat/04_wireframe.md |
| SC-13 | Quản trị cấu hình | N | P1 | docs/functions/N_nen_tang_kiem_soat/04_wireframe.md |
| SC-14 | Nhật ký kiểm toán | N | P0 | docs/functions/N_nen_tang_kiem_soat/04_wireframe.md |

## 7. Chi tiết từng màn hình

Nội dung mục này ghép nguyên văn từ file `04_wireframe.md` của module sở hữu màn hình; khi sửa, sửa tại file của module rồi ghép lại.

### SC-0. Đăng nhập và chọn cửa hàng

![SC-0. Đăng nhập và chọn cửa hàng](html/img/SC-0.png)

Bản HTML: [SC-0.html](html/SC-0.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 |
| Mục đích | MVP: chọn tài khoản demo để xác định danh tính, vai trò và phạm vi cửa hàng qua `GET /api/demo-actors` và header `X-Demo-Actor-Id`, `X-Demo-Role`; đăng nhập thật là lộ trình; RM chọn cửa hàng đã đồng ý (P1, lộ trình). |
| Quyền truy cập | Bước chọn tài khoản demo mở cho mọi tài khoản trong roster demo; sau khi chọn, người dùng chỉ thấy dữ liệu cửa hàng của actor; RM chỉ thấy cửa hàng được phân công và đang bật đồng ý `vpbank_sharing` (P1). |
| API nguồn | GET /api/demo-actors; POST /api/auth/login; POST /api/auth/logout; GET /api/auth/session; GET /api/merchants (đăng nhập thật là lộ trình) |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Khối tài khoản demo (MVP) | Danh sách tài khoản demo, nút Vào | Roster demo: `actor_id`, `display_name`, `role` (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`), `merchant_id`; ví dụ "Kế toán viên demo", "Quản lý", "Chủ cửa hàng demo" | GET /api/demo-actors |
| Khối đăng nhập (lộ trình) | Ô tài khoản, ô mật khẩu, nút Đăng nhập | Tài khoản nội bộ của cửa hàng hoặc ngân hàng | POST /api/auth/login; POST /api/auth/logout; GET /api/auth/session |
| Khối danh tính theo tài khoản demo | Tên cửa hàng, vai trò, quyền hiệu lực | MCH-018; Kế toán; Q1, Q2 | GET /api/demo-actors |
| Khối RM (P1) | Danh sách chọn cửa hàng | MCH-018; nhãn "Chỉ xem" | GET /api/merchants |
| Thông báo | Thiếu danh tính demo, lỗi đăng nhập (lộ trình), hết phiên | "Cần chọn tài khoản demo"; "Phiên đã hết, đăng nhập lại" | GET /api/demo-actors; POST /api/auth/login |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Chọn tài khoản demo (MVP) | Tài khoản có trong roster demo | Gửi header `X-Demo-Actor-Id`, `X-Demo-Role` cho mọi yêu cầu sau; mở SC-2 "Việc cần xử lý" theo vai trò | 401 `ACTOR_REQUIRED` khi thiếu `X-Demo-Actor-Id` hoặc actor không có trong roster; 403 `ROLE_FORBIDDEN` khi `X-Demo-Role` thiếu hoặc không khớp roster |
| Đăng nhập (lộ trình) | Công khai | Tạo phiên, nạp khối cửa hàng | 401 `ACTOR_REQUIRED`, `details.reason = "INVALID_CREDENTIALS"` |
| Vào cửa hàng | Danh tính demo hợp lệ (MVP) hoặc phiên hợp lệ (lộ trình) | Mở SC-2 "Việc cần xử lý" theo vai trò (không còn SC-1) | 401 `ACTOR_REQUIRED` khi thiếu danh tính hoặc phiên hết |
| Chọn cửa hàng RM (P1) | Vai trò RM; cửa hàng được phân công và đang bật đồng ý `vpbank_sharing` | Mở SC-2, SC-5, SC-10 ở chế độ chỉ xem | 403 `CONSENT_REQUIRED` khi đồng ý đã tắt; 404 `NOT_FOUND` khi không được phân công |
| Gửi kèm vai trò hoặc mã cửa hàng tự khai | — | Bị bỏ qua; dùng danh tính, phạm vi từ roster demo (MVP) hoặc phiên (lộ trình) | Không áp dụng |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | RM chưa có cửa hàng nào đang bật đồng ý: "Không có cửa hàng trong phạm vi"; ẩn nút Vào cửa hàng. MVP: roster demo rỗng: "Chưa có tài khoản demo" |
| Đang tải | Khung xám ở khối tài khoản demo, khối cửa hàng và danh sách RM; khóa nút Vào và nút Đăng nhập |
| Lỗi | Dòng lỗi đỏ dưới danh sách tài khoản demo, dưới ô mật khẩu hoặc dưới danh sách; giữ nguyên lựa chọn |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | RM thấy nhãn "Chỉ xem"; không có nút thao tác ghi; không hiện dữ liệu người mua |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung; SC-0 không có ô chọn mô phỏng riêng |

*Đặc tả gốc: `docs/functions/N_nen_tang_kiem_soat/04_wireframe.md`.*

### SC-1. Tổng quan cửa hàng

![SC-1. Tổng quan cửa hàng](html/img/SC-1.png)

Bản HTML: [SC-1.html](html/SC-1.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P0 |
| Vai trò trang | Trang đầu sau đăng nhập là SC-2 "Việc cần xử lý" (M2); SC-1 mở từ thanh điều hướng trái. |
| Mục đích | Hiển thị 6 chỉ số theo cửa hàng và kênh, bản đồ tiền theo bên giữ, danh sách việc. |
| Quyền truy cập | Q1 xem; RM chỉ xem trên cửa hàng được phân công và đang bật đồng ý (P1) |
| API nguồn | GET /api/merchants/{merchant_id}/dashboard |
| Màn hình code | `Overview.tsx` (nhánh `feat/ui-screens-r2`) |

**Bố cục**



**Mẫu theo cửa hàng**

| Cửa hàng | Trường | Giá trị mẫu |
|---|---|---|
| MCH-011 | Tiền của khách đang giữ | 922.807đ (ORD-00373, giữ thừa sau phí, khớp `open_exposure_vnd` âm) |
| MCH-011 | Số phải hoàn khách | 931.000đ (phí cổng 8.193đ không được hoàn) |

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thanh trên chung | Bộ chọn ngày đánh giá, nhãn "Mô phỏng" (F-12, M2) | 02/12/2026; nhãn "Mô phỏng" khi chọn T3 04/12/2026 | GET /api/merchants/{merchant_id}/dashboard |
| Đầu trang | Nút [Nạp dữ liệu] | hiển thị cho tài khoản có Q2; mở SC-8 (M1) | – |
| Khối chỉ số | 6 chỉ số, hai lát cắt cửa hàng và kênh | tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa giải quyết, tiền đang rủi ro, tuổi nợ | GET /api/merchants/{merchant_id}/dashboard |
| Khối chỉ số | Ô hiện khoản phi bán hàng | lãi, phí tài khoản, góp vốn; nhãn "chưa rõ nguồn, cần ghép hoặc phân loại" | GET /api/merchants/{merchant_id}/dashboard |
| Bản đồ tiền | Bảng bên giữ | J&T, GHTK, sàn, cổng, ngân hàng; trong hạn, quá hạn, hạn; tổng đang về + quá hạn | GET /api/merchants/{merchant_id}/dashboard |
| Bản đồ tiền | Dòng tiền của khách | 0đ tại MCH-018; giá trị MCH-011 ghi ở bảng "Mẫu theo cửa hàng" dưới khung | GET /api/merchants/{merchant_id}/dashboard |
| Danh sách việc | Bộ lọc và bảng việc | trạng thái, kênh, bên giữ, mã nguyên nhân; đơn, số tiền, trạng thái, vai trò phụ trách | GET /api/merchants/{merchant_id}/dashboard |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem tổng quan | Q1 | Hiển thị số liệu theo phạm vi cửa hàng | 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` khi thiếu Q1 |
| Nạp dữ liệu | Q2 | Mở SC-8 (M1) | 403 `ROLE_FORBIDDEN`, `details.required = "Q2"` khi thiếu Q2; 409 `STATE_CONFLICT` khi đang ở chế độ mô phỏng |
| Đổi ngày đánh giá trên thanh trên chung, bật mô phỏng | Q1 | Tải lại số liệu tại mốc chọn; thanh trên chung hiện nhãn "Mô phỏng" | 422 `VALIDATION_ERROR` khi ngày sai; mô phỏng không ghi đè chế độ chuẩn; thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT` |
| Lọc danh sách việc | Q1 | Lọc theo trạng thái, kênh, bên giữ, mã nguyên nhân | – |
| Mở chi tiết đơn | Q1 | Chuyển SC-3 | 403 `ROLE_FORBIDDEN` khi thiếu Q1 |
| RM xem cửa hàng | RM | Chỉ xem, không có nút thao tác | 404 `NOT_FOUND` khi chưa phân công; 403 `CONSENT_REQUIRED` hoặc `CONSENT_REVOKED` khi cửa hàng chưa bật hoặc đã thu hồi đồng ý |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Cửa hàng chưa có dữ liệu đối soát tại ngày đánh giá"; sáu chỉ số và tổng bằng 0 |
| Đang tải | Khung chờ tại khối chỉ số, bản đồ tiền và danh sách việc |
| Lỗi | "Không tải được số liệu"; nút "Tải lại"; bất biến số liệu lệch hiện "Tổng bên giữ lệch, đã chặn hiển thị" |
| AI không phản hồi | Không áp dụng (SC-1 không gọi AI) |
| Chỉ xem (RM hoặc thiếu quyền) | RM: ẩn bộ lọc ghi và nút thao tác, hiện nhãn "Chỉ xem"; thiếu Q1: thông báo không đủ quyền; tài khoản không có Q2 không thấy nút [Nạp dữ liệu] |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; nút [Nạp dữ liệu] và mọi thao tác ghi bị vô hiệu; API trả 409 `STATE_CONFLICT` |

*Đặc tả gốc: `docs/functions/M5_tong_quan_bao_cao/04_wireframe.md`.*

### SC-2. Việc cần xử lý

![SC-2. Việc cần xử lý](html/img/SC-2.png)

Bản HTML: [SC-2.html](html/SC-2.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M2 |
| Tầng | P0 |
| Vai trò trang | Trang đầu sau đăng nhập. |
| Mục đích | Hiển thị khối cảnh báo ở đầu trang (AL-00 đến AL-04 của F-28, mới nhất trước); danh sách ngoại lệ sắp theo ưu tiên QT-01 trước, mỗi dòng có kết luận một dòng của AI (AI L1 tự chạy khi hồ sơ mở), người phụ trách có tên, số tiền, hạn, trạng thái hồ sơ; khoản IN_TRANSIT còn trong hạn giữ nhãn "Trong hạn – Chưa tới hạn, không đòi", không có thao tác khiếu nại; lọc theo trạng thái đối soát, trạng thái hồ sơ, kênh, bên giữ tiền, mã nguyên nhân; hai cột trạng thái tách riêng (D-04). |
| Quyền truy cập | Q1 xem và lọc; Q2 chạy hằng ngày bằng nút [Chạy hằng ngày] trên thanh trên chung (mục 5.1); Q3 không thao tác trên SC-2 (xác nhận "chờ" mở tại SC-3, chỉ người có Q3 với vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`); RM không có phạm vi SC-2; thiếu quyền nhận 403 `ROLE_FORBIDDEN`. |
| API nguồn | GET /api/merchants/{merchant_id}/orders; GET /api/merchants/{merchant_id}/alerts; PATCH /api/alerts/{alert_id}; POST /api/merchants/{merchant_id}/daily-runs; GET /api/merchants/{merchant_id}/daily-report |
| Màn hình code | `Home.tsx` ("Việc cần làm"); `Orders.tsx` (nhánh `develop`) |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thanh trên chung | Chuông cảnh báo, nút [Chạy hằng ngày] cho người có Q2, ngày đánh giá, nhãn chế độ | Số cảnh báo chưa xem; MCH-018; 02/12/2026; "Chuẩn" hoặc "Mô phỏng" | GET /api/merchants/{merchant_id}/alerts; POST /api/merchants/{merchant_id}/daily-runs |
| Khối cảnh báo | Khối cảnh báo ở đầu trang (F-28) | AL-00 đến AL-04, mới nhất trước; mức Cao hoặc Trung bình; nội dung mẫu; mã hồ sơ hoặc mã đơn liên quan; trạng thái Mới, Đã xem, Đã xử lý | GET /api/merchants/{merchant_id}/alerts |
| Bộ lọc | Danh sách thả trạng thái đối soát, trạng thái hồ sơ, kênh, bên giữ tiền, mã nguyên nhân; thứ tự QT | Giá trị danh mục từ dữ liệu đã nạp; mặc định "Tất cả" | GET /api/merchants/{merchant_id}/orders |
| Bảng danh sách | Cột QT, Mã đơn, Nguyên nhân, Kết luận AI L1, Người phụ trách, Số tiền, Hạn, Trạng thái đối soát, Trạng thái hồ sơ | QT-03; ORD-00047; COD_NOT_REMITTED; kết luận một dòng của AI L1; tên người phụ trách theo C5; 418.460đ; 15/09/2026; Quá hạn; Đang theo dõi; QT-05; ORD-02186; IN_TRANSIT; 120.990đ; 03/12/2026; Trong hạn – Chưa tới hạn, không đòi; – | GET /api/merchants/{merchant_id}/orders |
| Kết luận AI L1 | Dòng kết luận một dòng của AI cho mỗi ngoại lệ | AI L1 tự chạy khi hồ sơ mở; ví dụ "Đơn COD quá hạn từ 16/09/2026, cần gửi yêu cầu J&T"; nhãn "Do AI soạn, cần người duyệt" | GET /api/merchants/{merchant_id}/orders |
| Thanh tổng hợp | Số đơn, còn thiếu, tiền đang rủi ro | 2 đơn; còn thiếu 418.460đ; tiền đang rủi ro 418.460đ (không gồm IN_TRANSIT) | GET /api/merchants/{merchant_id}/orders |
| Nhãn khoản trong hạn | Thay chỗ nút khiếu nại | Khoản IN_TRANSIT còn trong hạn giữ nhãn "Trong hạn – Chưa tới hạn, không đòi"; không có thao tác khiếu nại | GET /api/merchants/{merchant_id}/orders |
| Nút chi tiết | Mở SC-3 (M3) | Mã đơn được chọn; dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc, đề xuất hiện hành `action_id` theo D-06 | GET /api/orders/{order_id} |
| Nút [Chạy hằng ngày] | Gọi chạy đối soát tại ngày đánh giá (Q2) trên thanh trên chung | Lần chạy mới, giữ phiên bản; lưu cảnh báo, cập nhật chuông, tạo bản tin; không tạo cảnh báo trùng | POST /api/merchants/{merchant_id}/daily-runs |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem việc cần xử lý | Q1 | Tải khối cảnh báo và bảng theo cửa hàng phiên và ngày đánh giá | 401 `ACTOR_REQUIRED` chưa đăng nhập; 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`) thiếu Q1 |
| Lọc danh sách | Q1 | Gọi lại API với tham số lọc; giữ thứ tự QT | 422 `VALIDATION_ERROR` tham số sai hoặc mã ngoài 22 mã; 403 `ROLE_FORBIDDEN` |
| Chạy hằng ngày | Q2 | Gọi `POST /api/merchants/{merchant_id}/daily-runs` với `as_of_date` và `mode = standard`; lưu cảnh báo, cập nhật chuông, tạo bản tin | 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`); 409 `STATE_CONFLICT` khi thanh trên chung ở chế độ mô phỏng hoặc khi yêu cầu ghi đè chế độ chuẩn |
| Chuyển trạng thái cảnh báo | Q1 cho Mới → Đã xem; người phụ trách có Q1 hoặc người có Q2 cho Đã xem → Đã xử lý | Gọi `PATCH /api/alerts/{alert_id}`; ghi nhật ký kiểm toán | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` với cảnh báo mô phỏng; 404 `NOT_FOUND` với cảnh báo cửa hàng khác |
| Mở chi tiết đơn | Q1 | Mở SC-3 (M3); dữ liệu đơn, khối tiền, nguyên nhân, dòng gốc và đề xuất hiện hành lấy từ `GET /api/orders/{order_id}` (D-06) | 404 `NOT_FOUND` (`details.resource = "order"`) đơn không thuộc cửa hàng phiên; 403 `ROLE_FORBIDDEN` |
| Khiếu nại từ SC-2 | Không có trên SC-2 | Khoản IN_TRANSIT còn trong hạn không có thao tác khiếu nại; thao tác xác nhận "chờ" mở tại SC-3 với Q3 (`APPROVER_L1` hoặc `APPROVER_L2`); xác nhận nhiều đơn một lần thuộc lộ trình | 409 `ORDER_IN_TRANSIT_LOCKED` khi gọi trực tiếp API tạo hồ sơ khiếu nại với đơn đang khóa; 403 `ROLE_FORBIDDEN` khi thiếu Q3 |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Dòng "Không có việc cần xử lý trong kỳ"; giữ nguyên bộ lọc và thanh tổng hợp bằng 0 |
| Đang tải | Khung chờ tại khối cảnh báo và bảng; khóa nút chi tiết và nút [Chạy hằng ngày] |
| Lỗi | Thông báo lỗi kèm mã lỗi và nút "Thử lại"; giữ bộ lọc đã chọn |
| AI không phản hồi | Số liệu của luật và danh sách vẫn hiển thị; dòng kết luận AI L1 ghi "AI không phản hồi" |
| Chỉ xem (RM hoặc thiếu quyền) | RM không có phạm vi SC-2; tài khoản thiếu Q1 nhận 403 `ROLE_FORBIDDEN` và chỉ thấy thông báo thiếu quyền, không thấy dữ liệu |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung (M5), SC-2 không có ô chọn mô phỏng riêng. Tiêu đề hiển thị "Mô phỏng · T3 04/12/2026"; trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT`, nút [Chạy hằng ngày] bị vô hiệu; kết quả mô phỏng lưu riêng, không ghi đè chế độ chuẩn; chọn lại T2 hiển thị kết quả chuẩn |

*Đặc tả gốc: `docs/functions/M2_doi_soat/04_wireframe.md`.*

### SC-3. Chi tiết đơn và hồ sơ

![SC-3. Chi tiết đơn và hồ sơ](html/img/SC-3.png)

Bản HTML: [SC-3.html](html/SC-3.html)

![SC-3. Chi tiết đơn – khoản trong hạn ORD-02186](html/img/SC-3b.png)

Bản HTML: [SC-3b.html](html/SC-3b.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M3 |
| Tầng | P0 (P1: tính lại "còn thiếu" khi nạp sao kê mới) |
| Mục đích | Xem chi tiết một đơn và hồ sơ: khối AI "Kết luận và đề xuất" ở đầu, khối tiền, công thức và dòng gốc, bằng chứng, lịch sử và nhật ký; người phụ trách có tên, vòng đời, phản hồi hãng, chứng từ, xác nhận "chờ" và đóng hồ sơ |
| Quyền truy cập | Q1 xem; Q2 "Sửa nháp và nhập liệu" gồm sửa nháp (tùy chọn trước khi duyệt), tạo nháp thủ công khi AI không phản hồi, ghi nhận "Hãng đã phản hồi"; Q3 xác nhận "chờ" với khoản IN_TRANSIT (qua API M2, nhiều đơn một lần) và duyệt, từ chối, gửi theo vai trò C3; Q4 đóng hồ sơ; Q5 không thêm quyền trên màn hình này; RM không truy cập SC-3 (BR-26: RM chỉ xem SC-1, SC-5, SC-10). AI không phải người duyệt, không tính là một cấp |
| API nguồn | GET /api/orders/{order_id} (M2); GET /api/orders/{order_id}; GET /api/proposals/{action_id}/documents; POST /api/orders/{order_id}/explain (AI L1 tự chạy khi hồ sơ mở hoặc dữ liệu nguồn đơn đổi; nút "Tạo lại giải thích" gọi sinh lại); PUT /api/proposals/{action_id}/draft; POST /api/proposals/{action_id}/carrier-response; POST /api/proposals/{action_id}/close; POST /api/orders/{order_id}/wait-confirmations (M2); API M4 (duyệt, từ chối, gửi) |

**Bố cục**



Trạng thái khoản còn trong hạn (ORD-02186, IN_TRANSIT; xác nhận "chờ", không mở hồ sơ):



**Bố cục theo thứ tự từ trên xuống**

1. Khối AI "Kết luận và đề xuất": kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách, mức ưu tiên, nháp (sửa được nếu có Q2), nhãn "Do AI soạn, cần người duyệt", nút [Duyệt] [Từ chối] [Gửi] theo quyền và trạng thái.
2. Khối tiền: số còn phải xử lý theo hướng, ngày dự kiến, hạn.
3. Công thức và dòng gốc (mở rộng được).
4. Bằng chứng.
5. Lịch sử và nhật ký.

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Mã màn hình, mã đơn, mã cửa hàng, kênh, ưu tiên | SC-3 · ORD-00047 · MCH-018 · COD qua J&T · Ưu tiên 1 | GET /api/orders/{order_id} (M2) |
| Đầu trang | Nhãn trạng thái, hướng xử lý, số theo dõi, ngày đánh giá | Đang theo dõi; Thu về; Còn thiếu 118.460đ; 02/12/2026 (P-01) | GET /api/orders/{order_id} |
| Khối 1 – AI "Kết luận và đề xuất" | Kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách, mức ưu tiên | Giải thích theo ORD-00047; COD_NOT_REMITTED; yêu cầu J&T nộp bảng kê; người phụ trách là tài khoản Kế toán mặc định của MCH-018 theo C5; Cao | POST /api/orders/{order_id}/explain (AI L1 tự chạy) |
| Khối 1 – AI "Kết luận và đề xuất" | Nhãn AI, độ tin cậy, nút "Tạo lại giải thích" | "Do AI soạn, cần người duyệt"; Cao; nút "Tạo lại giải thích" chỉ sinh lại | POST /api/orders/{order_id}/explain |
| Khối 1 – AI "Kết luận và đề xuất" | Nháp và trạng thái nháp; sửa được nếu có Q2 | Nháp gửi J&T: mã vận đơn (Cần xác nhận), ngày giao (Cần xác nhận), số tiền đã thu 436.000đ, đề nghị bảng kê; trạng thái Nháp; nút [Sửa nháp] hiện với Q2 trước khi duyệt | POST /api/orders/{order_id}/explain; PUT /api/proposals/{action_id}/draft |
| Khối 1 – AI "Kết luận và đề xuất" | Nút [Duyệt] [Từ chối] [Gửi] theo quyền và trạng thái | Hồ sơ 1 cấp: người có Q3 theo C3 duyệt (ORD-00047: Quản lý); hồ sơ 2 cấp: Quản lý duyệt cấp 1, Chủ cửa hàng duyệt cấp 2 (ORD-00373); [Duyệt] vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng bắt buộc; [Gửi] là thao tác riêng của người duyệt cấp cuối | API M4 (duyệt, từ chối, gửi) |
| Khối 1 – AI "Kết luận và đề xuất" | Ca mơ hồ TRANSFER_UNMATCHED (ví dụ minh họa D-18) | Hai ứng viên do luật liệt kê kèm tín hiệu (số tiền, thời điểm, tên người chuyển); AI xếp hạng giả thuyết và giải thích bằng chứng, độ tin cậy do luật tính; không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp | POST /api/orders/{order_id}/explain |
| Khối 2 – Tiền | COD đã thu, phí hãng, số cần đòi, ngày dự kiến, hạn | 436.000đ; 17.540đ; 418.460đ; 14/09/2026; hạn 15/09/2026; quá hạn từ 16/09/2026 | GET /api/orders/{order_id} (M2) |
| Khối 2 – Tiền | Đã về theo sao kê, còn thiếu (hướng Thu về), số còn phải xử lý theo hướng | 300.000đ; 118.460đ | GET /api/orders/{order_id} (M2) |
| Khối 3 – Công thức và dòng gốc (mở rộng được) | Công thức F-02a, số cần đòi, còn thiếu | 436.000đ − 17.540đ = 418.460đ; 418.460đ − 300.000đ = 118.460đ | GET /api/orders/{order_id} (M2) |
| Khối 3 – Công thức và dòng gốc (mở rộng được) | Liên kết dòng dữ liệu gốc của từng con số | Vận đơn, COD 436.000đ, phí hãng 17.540đ | GET /api/orders/{order_id} (M2) |
| Khối 4 – Bằng chứng | Danh sách bằng chứng, tham chiếu | Vận đơn J&T; dòng sao kê 300.000đ | GET /api/orders/{order_id} (M2) |
| Khối 5 – Lịch sử và nhật ký | Lịch sử trạng thái, người thao tác, thời điểm, lý do | Phát hiện → Chờ duyệt cấp 1 → Đã duyệt → Đã gửi → Đang theo dõi; gán người phụ trách; lần AI tự chạy; lần sửa nháp; lần duyệt, gửi | GET /api/orders/{order_id} |
| Nguyên nhân | Mã nguyên nhân, độ tin cậy | COD_NOT_REMITTED; Cao | GET /api/orders/{order_id} (M2) |
| Phân công | Nhóm việc (nhãn), vai trò phụ trách (C5), người phụ trách có tên | carrier_ops; Kế toán; tài khoản Kế toán mặc định của MCH-018 | GET /api/orders/{order_id} |
| Hướng xử lý | Hướng theo mã nguyên nhân, số theo dõi, ý nghĩa "Đã gửi" (D-15) | Thu về; Còn thiếu = số cần thu − số đã về theo sao kê; Đã gửi = đã gửi yêu cầu cho bên giữ tiền | GET /api/orders/{order_id} |
| Hành động | Hành động theo bảng QT, đường duyệt, mức sàn | QT-03 đối soát vận đơn, yêu cầu bảng kê nộp tiền; 1 cấp, cấp 1 Quản lý; tổng hành động cùng hồ sơ và cùng bên giữ tiền trong ngày đánh giá không vượt 1.000.000đ | GET /api/orders/{order_id} |
| Hãng đã phản hồi | Ngày, nội dung phản hồi, người ghi nhận | Chưa ghi nhận (trống) | GET /api/orders/{order_id}; POST /api/proposals/{action_id}/carrier-response |
| Vòng đời | Bảy trạng thái, cấp đang chờ | Phát hiện, Chờ duyệt cấp 1, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng | GET /api/orders/{order_id} |
| Chứng từ C4 | Danh sách chứng từ bắt buộc theo hướng và trạng thái | Chưa có (hồ sơ chưa vào "Chờ xác nhận đóng"); Thu về: dòng sao kê khớp; Hoàn trả: chứng từ hoàn tiền + quyết định đã duyệt; Chỉnh sổ: bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt; xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền | GET /api/proposals/{action_id}/documents |
| Xác nhận chờ | Nhãn IN_TRANSIT, chọn ngày chờ, nút xác nhận; xác nhận nhiều đơn một lần, ghi tên từng đơn | ORD-02186: Chưa tới hạn, không đòi; dự kiến 02/12/2026, hạn 03/12/2026 | POST /api/orders/{order_id}/wait-confirmations (M2, UC-06) |
| Hành động | Nút theo quyền | Tạo lại giải thích, Sửa nháp, Lưu sửa nháp, Tạo nháp thủ công (khi AI không phản hồi), Duyệt, Từ chối, Gửi, Ghi nhận phản hồi, Xác nhận chờ, Xác nhận đóng | Các API ghi tương ứng; API M4 |
| Ngoại lệ tranh chấp thẻ (CHARGEBACK) | Ngân hàng nhận thanh toán thẻ xử lý tranh chấp; hồ sơ bằng chứng, hạn phản hồi; cửa hàng duyệt và gửi theo ma trận | Mã CHARGEBACK; đếm ngược hạn phản hồi (P-09); không thêm vai trò mới (D-20); bảng QT xếp 2 cấp, giữ mức chặt hơn | GET /api/orders/{order_id} |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem chi tiết đơn và hồ sơ | Q1 | Hiển thị khối tiền, dòng gốc, công thức, bằng chứng, nguyên nhân, vai trò phụ trách, vòng đời | 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND`; 404 `NOT_FOUND` |
| Tạo lại giải thích | Q1, Q2 | Gọi AI L1 sinh lại; hiển thị giải thích đã kiểm lại kèm bằng chứng, độ tin cậy; không đổi mã nguyên nhân, không đổi số liệu luật, không tự gửi | 403 `ROLE_FORBIDDEN`; AI không phản hồi trả 503 `AI_UNAVAILABLE` nhưng hồ sơ vẫn mở và số liệu luật vẫn hiện |
| Tạo nháp thủ công | Q2 | Chỉ hiện khi AI không phản hồi; tạo nháp từ số liệu luật; giữ cách cũ; nháp đi qua kiểm lại | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` nếu số liệu lệch giá trị luật |
| Sửa nháp | Q2 | Lưu nội dung người sửa; tùy chọn trước khi duyệt; giữ trạng thái nháp; mỗi lần sửa đi qua kiểm lại | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` lệch số liệu luật; 409 `STATE_CONFLICT` hồ sơ đã duyệt hoặc đã đóng |
| Lưu nháp | Q2 | Luật kiểm lại số tiền, ngày, mã; khớp thì hệ thống tra ma trận C3 và chuyển "Chờ duyệt cấp 1" | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` lệch số liệu luật, hồ sơ không chuyển "Chờ duyệt"; 409 `STATE_CONFLICT` sai trạng thái |
| Duyệt | Q3 đúng vai trò cấp theo C3 | Ghi nhận duyệt cấp hiện tại; hồ sơ 1 cấp: một người có Q3 theo C3 duyệt (mặc định Quản lý; cửa hàng một chủ là chủ cửa hàng); hồ sơ 2 cấp giữ luật cứng 2 và luật cứng 3; AI không phải người duyệt, không tính cấp | Nút vô hiệu khi kiểm lại chưa khớp hoặc thiếu bằng chứng bắt buộc; 403 `ROLE_FORBIDDEN`; 403 `DUPLICATE_APPROVER` (luật cứng 2) hoặc `3`); 409 `STATE_CONFLICT`; 422 `BUSINESS_RULE_VIOLATION` khi kiểm lại chưa khớp hoặc thiếu bằng chứng |
| Từ chối | Q3 đúng vai trò cấp theo C3 | Hồ sơ về "Phát hiện"; bắt buộc có lý do; ghi nhật ký | 422 `VALIDATION_ERROR` thiếu lý do; 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` |
| Gửi | Người duyệt cấp cuối | Thao tác riêng sau khi hồ sơ "Đã duyệt"; hệ thống chuẩn bị gói gửi, không tự gửi; nhật ký ghi tên người gửi; hồ sơ "Đã gửi" rồi tự động "Đang theo dõi" | 403 `ROLE_FORBIDDEN` khi không phải người duyệt cấp cuối; 409 `STATE_CONFLICT` khi hồ sơ chưa "Đã duyệt" |
| Ghi nhận "Hãng đã phản hồi" | Q2 | Lưu ngày, nội dung; không đổi trạng thái, không đổi "còn thiếu" | 403 `ROLE_FORBIDDEN`; 422 `VALIDATION_ERROR` thiếu ngày hoặc nội dung; 409 `STATE_CONFLICT` hồ sơ "Đã đóng" |
| Xác nhận "chờ" với khoản IN_TRANSIT | Q3 | Gọi POST /api/orders/{order_id}/wait-confirmations (M2, UC-06); lưu xác nhận "chờ đến ngày X"; xác nhận nhiều đơn một lần, ghi tên từng đơn; không mở hồ sơ, không phải duyệt, ngoài ma trận | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` đơn không phải IN_TRANSIT (theo M2) |
| Xác nhận đóng | Q4 | Chuyển "Đã đóng" khi hồ sơ "Chờ xác nhận đóng" và đủ chứng từ C4 | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` sai trạng thái; 422 `BUSINESS_RULE_VIOLATION` thiếu chứng từ C4 (`details.chung_tu_con_thieu`); 404 `NOT_FOUND` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Hồ sơ không tồn tại hoặc không thuộc cửa hàng: thông báo "Không tìm thấy hồ sơ" kèm mã đơn; đơn NONE, IN_TRANSIT: hiển thị kết quả đơn, nhãn "Chưa tới hạn, không đòi" với IN_TRANSIT và ghi chú "không mở hồ sơ" |
| Đang tải | Khung xám từng vùng: khối tiền, vòng đời, chứng từ; nút hành động ở trạng thái chờ |
| Lỗi | Thông báo lỗi theo mẫu `{"error": {"code", "message", "details"}}`; nêu mã lỗi, lý do, không xóa số liệu đã hiển thị; 403, 404, 409, 422 hiển thị thông báo tương ứng |
| AI không phản hồi | Khối 1 hiển thị "AI không phản hồi: số liệu của luật vẫn hiển thị" (503 `AI_UNAVAILABLE`) và nút [Tạo nháp thủ công]; hồ sơ vẫn mở; khối tiền, công thức, dòng gốc, bằng chứng, nguyên nhân của luật vẫn hiển thị đầy đủ; người có Q2 tạo nháp thủ công theo cách cũ |
| Hồ sơ vừa mở hoặc dữ liệu nguồn đơn đổi | AI L1 tự chạy, không cần bấm; khối 1 hiển thị kết luận một dòng, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách, mức ưu tiên, nháp; nháp khớp kiểm lại thì hồ sơ chuyển thẳng "Chờ duyệt cấp 1" |
| Chờ duyệt | Khối 1 hiện nút [Duyệt] [Từ chối] [Gửi] theo quyền và trạng thái; [Duyệt] vô hiệu khi kiểm lại của luật chưa khớp hoặc thiếu bằng chứng bắt buộc; [Gửi] chỉ hiện cho người duyệt cấp cuối khi hồ sơ "Đã duyệt" |
| Chỉ xem (RM hoặc thiếu quyền) | RM: không truy cập SC-3 (BR-26). Tài khoản có Q1 nhưng thiếu quyền ghi: ẩn hoặc khóa nút Tạo lại giải thích, Sửa nháp, Lưu sửa nháp, Tạo nháp thủ công, Duyệt, Từ chối, Gửi, Ghi nhận phản hồi, Xác nhận chờ, Xác nhận đóng; gọi API ghi trực tiếp trả 403 và ghi nhật ký |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung (M2), áp dụng cho mọi màn hình đọc kết quả đối soát; SC-3 không có ô chọn mô phỏng riêng. Trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT`. Ngày đánh giá hiển thị theo chế độ đang xem, mốc T3 04/12/2026 không ghi đè chế độ chuẩn P-01 02/12/2026 |

*Đặc tả gốc: `docs/functions/M3_ho_so_xu_ly/04_wireframe.md`.*

### SC-4. Hàng chờ duyệt

![SC-4. Hàng chờ duyệt](html/img/SC-4.png)

Bản HTML: [SC-4.html](html/SC-4.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M4 |
| Màn hình code | `ApprovalQueue.tsx` (nhánh `feat/ui-screens-r2`) |
| Tầng | P0 |
| Mục đích | Người có quyền xem hàng chờ duyệt theo cấp; xem số cấp, vai trò và người duyệt từng cấp; duyệt hoặc từ chối từng cấp; người duyệt cấp cuối gửi sau khi đủ cấp. |
| Quyền truy cập | Q1 xem; Q3 duyệt, từ chối (`APPROVER_L1` cấp 1, `APPROVER_L2` cấp 2) và gửi (người duyệt cấp cuối); Q2 sửa nháp và nộp lại là tùy chọn tại SC-3; RM không truy cập SC-4 |
| API nguồn | `GET /api/merchants/{merchant_id}/proposals`; `GET /api/orders/{order_id}` (chi tiết đơn kèm đề xuất hiện hành `action_id`); `GET /api/orders/{order_id}/proposals`; `POST /api/proposals/{action_id}/approve`; `POST /api/proposals/{action_id}/reject`; `POST /api/proposals/{action_id}/send` (v0.3); `PUT /api/proposals/{action_id}/draft` (lộ trình); `POST /api/proposals/{action_id}/submit` |

**Bố cục**



**Mẫu theo cửa hàng**

| Cửa hàng | Hồ sơ | Cấp / vai trò | Người duyệt từng cấp | Số tiền | Trạng thái | Ghi chú |
|---|---|---|---|---|---|---|
| MCH-018 | ORD-00047 | 1/1, Quản lý (`APPROVER_L1`) | Cấp 1: Quản lý (chủ cửa hàng nếu cửa hàng một chủ) | 418.460đ | Chờ duyệt cấp 1 | Hồ sơ 1 cấp, không đổi sổ sách; người duyệt cấp 1 là người duyệt cấp cuối và gửi qua `POST /api/proposals/{action_id}/send` |
| MCH-011 | ORD-00373 | 2/2, Chủ cửa hàng (`APPROVER_L2`) | Cấp 1: Quản lý; cấp 2: Chủ cửa hàng | 931.000đ | Chờ duyệt cấp 1 (sau cấp 1 là Chờ duyệt cấp 2) | Hoàn tiền cho khách, đổi sổ sách; cần hai tài khoản khác nhau; người đã sửa nháp không duyệt cấp cuối |
| MCH-030 | ORD-01646 | 2/2, Chủ cửa hàng (`APPROVER_L2`) | Cấp 1: Quản lý; cấp 2: Chủ cửa hàng | 2.483.020đ | Chờ duyệt cấp 2 | Cửa hàng chỉ có một tài khoản Q3; hồ sơ dừng ở cấp 2, vẫn thuộc danh sách việc |

Ghi chú: khoản IN_TRANSIT ORD-02186 (MCH-018) không hiển thị trên SC-4; xác nhận "chờ" thực hiện trên SC-3 (M3) bởi một người có Q3, gọi `POST /api/orders/{order_id}/wait-confirmations` (M2, UC-06), ngoài ma trận, được xác nhận nhiều đơn một lần, ghi tên từng đơn; không mở hồ sơ, không tính cấp.

Ghi chú: nháp AI qua kiểm lại của luật vào thẳng "Chờ duyệt cấp 1"; không có bước bắt buộc người có Q2 xem, sửa, lưu nháp trước khi hồ sơ vào hàng chờ. Sửa nháp của người có Q2 là tùy chọn tại SC-3 (`PUT /api/proposals/{action_id}/draft`, lộ trình); khi đã sửa thì người có Q2 nộp lại qua `POST /api/proposals/{action_id}/submit`.

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Tên màn hình, tên cửa hàng, tài khoản đang đăng nhập | "Hàng chờ duyệt", MCH-011, tên tài khoản lấy từ phiên | `GET /api/merchants/{merchant_id}/proposals` |
| Bộ lọc | Chọn cấp, chọn trạng thái, ô tìm hồ sơ | Cấp 1, cấp 2; "Chờ duyệt cấp N", "Đã duyệt", "Đã gửi"; mã hồ sơ, `action_id` | `GET /api/merchants/{merchant_id}/proposals` |
| Danh sách | Bảng hồ sơ chờ theo cấp | Mã hồ sơ, `action_id`, số cấp yêu cầu, cấp hiện tại, vai trò và người duyệt từng cấp, số tiền thực thi, trạng thái "Chờ duyệt cấp N" / "Đã duyệt" / "Đã gửi" | `GET /api/merchants/{merchant_id}/proposals` |
| Chi tiết hồ sơ | Nháp, thông tin ma trận và kết quả kiểm lại | Mã đơn, cửa hàng, mã nguyên nhân, đề xuất hiện hành `action_id`, số tiền, cờ thay đổi sổ sách, số cấp yêu cầu, vai trò và người duyệt từng cấp, người đã duyệt cấp trước, phiên bản C3 (`matrix_version`), kết quả kiểm lại và bằng chứng | `GET /api/orders/{order_id}`; `GET /api/orders/{order_id}/proposals` |
| Thanh hành động | Nút [Duyệt], nút [Từ chối], ô lý do, nút [Gửi], nút [Nộp lại] | Cấp kế tiếp, vai trò cấp kế tiếp, trạng thái nút theo quyền và trạng thái hồ sơ (`next_actions` do server trả); [Duyệt] khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng; [Gửi] chỉ cho người duyệt cấp cuối; hệ thống không tự gửi | `POST /api/proposals/{action_id}/approve`; `POST /api/proposals/{action_id}/reject`; `POST /api/proposals/{action_id}/send`; `POST /api/proposals/{action_id}/submit` |
| Thông báo | Lỗi, lý do bị chặn | "Tài khoản đã duyệt cấp 1", "Tài khoản đã sửa nháp không duyệt cấp cuối", "Chờ duyệt cấp 2: không có tài khoản hợp lệ khác", "Kiểm lại chưa khớp hoặc thiếu bằng chứng" | `detail.code`, `detail.message` của API |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem hàng chờ và chi tiết hồ sơ | Q1 | Hiển thị danh sách và chi tiết; không có nút [Duyệt], [Từ chối], [Gửi] | 401 `ACTOR_REQUIRED` khi thiếu header demo; 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND` khi hồ sơ khác cửa hàng hoặc không tồn tại |
| Duyệt cấp hiện tại | Q3 và vai trò được chỉ định cho cấp hiện tại: cấp 1 `APPROVER_L1` (Quản lý; cửa hàng một chủ là chủ cửa hàng), cấp 2 `APPROVER_L2` (Chủ cửa hàng); kiểm lại đã khớp và đủ bằng chứng | Ghi nhận duyệt; còn cấp thì "Chờ duyệt cấp k+1", đủ cấp thì "Đã duyệt" | 403 `ROLE_FORBIDDEN`; 403 `DUPLICATE_APPROVER` (luật cứng 2); 403 `SELF_APPROVAL_FORBIDDEN` (luật cứng 3); 409 `STATE_CONFLICT`; 409 `PROPOSAL_STALE`; 422 `BUSINESS_RULE_VIOLATION` (kiểm lại chưa khớp hoặc thiếu bằng chứng); 422 `VALIDATION_ERROR` (thiếu `Idempotency-Key`) |
| Từ chối | Q3 và vai trò được chỉ định cho cấp hiện tại; `reason` bắt buộc | Đề xuất `REJECTED`, hồ sơ về "Phát hiện"; lý do ghi nhật ký; engine tạo đề xuất mới | 403 `ROLE_FORBIDDEN`; 422 `VALIDATION_ERROR` (thiếu lý do); 409 `STATE_CONFLICT`; 409 `PROPOSAL_STALE` |
| Gửi | Q3; tài khoản là người duyệt cấp cuối; hồ sơ "Đã duyệt" | Gửi mô phỏng tới bên thứ ba giả lập; trạng thái `SENT` ("Đã gửi") rồi "Đang theo dõi"; nhật ký ghi tên người gửi; hệ thống không tự gửi | 403 `ROLE_FORBIDDEN` (thiếu Q3 hoặc không phải người duyệt cấp cuối); 409 `STATE_CONFLICT` |
| Nộp lại sau khi sửa nháp | Q2 (`SUBMITTER`) | `POST /api/proposals/{action_id}/submit`; đưa hồ sơ vào "Chờ duyệt cấp 1"; chỉ dùng khi người có Q2 đã sửa nháp; sửa nháp qua `PUT /api/proposals/{action_id}/draft` (lộ trình) tại SC-3; không bắt buộc trước khi vào hàng chờ | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`; 409 `PROPOSAL_STALE`; 422 `VALIDATION_ERROR` |
| Xác nhận "chờ" với khoản IN_TRANSIT | Q3, một người, ngoài ma trận | Không có trên SC-4; thực hiện trên SC-3 (M3), gọi `POST /api/orders/{order_id}/wait-confirmations` (M2, UC-06); được xác nhận nhiều đơn một lần, ghi tên từng đơn; không mở hồ sơ, không tính cấp | – |
| Sửa nháp | Q2 | Không thực hiện tại SC-4; thực hiện tại SC-3 (M3) qua `PUT /api/proposals/{action_id}/draft` (lộ trình); tùy chọn, không bắt buộc trước khi vào hàng chờ | – |
| Gọi API ghi bằng tài khoản dịch vụ AI | – | Bị chặn; AI không duyệt, không tính cấp | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có hồ sơ chờ duyệt" |
| Đang tải | Khung danh sách và chi tiết ở trạng thái chờ; hiển thị "Đang tải hàng chờ duyệt" |
| Lỗi | Thông báo lỗi theo `detail.code` và `detail.message`; nút Thử lại; danh sách hiển thị dữ liệu lần tải trước nếu có; gặp 409 `PROPOSAL_STALE` hoặc `STATE_CONFLICT` thì tải lại `GET /api/orders/{order_id}` |
| Kiểm lại chưa khớp hoặc thiếu bằng chứng | Nút [Duyệt] bị khóa kèm lý do; gọi API trực tiếp trả 422 `BUSINESS_RULE_VIOLATION`; hồ sơ giữ "Chờ duyệt" |
| AI không phản hồi | Không áp dụng: SC-4 không gọi AI; số liệu và trạng thái lấy từ bộ luật và C3 vẫn hiển thị |
| Chỉ xem (RM hoặc thiếu quyền) | Chỉ có Q1: ẩn nút [Duyệt], [Từ chối], [Gửi]; RM không truy cập SC-4; tài khoản có Q3 nhưng không có vai trò cấp hiện tại: thấy chi tiết, nút duyệt bị chặn với lý do |
| Chờ duyệt cấp N không có người duyệt hợp lệ | Hiển thị "Chờ duyệt cấp 2: không có tài khoản hợp lệ khác"; không có nút [Gửi]; hồ sơ vẫn trong danh sách việc |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, áp dụng cho mọi màn hình đọc kết quả đối soát; SC-4 không có ô chọn mô phỏng riêng. Trong chế độ mô phỏng nút [Duyệt], [Từ chối], [Gửi] bị vô hiệu, API trả 409 `STATE_CONFLICT` |

*Đặc tả gốc: `docs/functions/M4_phe_duyet/04_wireframe.md`.*

### SC-5. Kênh thu và phương án VPBank

![SC-5. Kênh thu và phương án VPBank](html/img/SC-5.png)

Bản HTML: [SC-5.html](html/SC-5.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M6 |
| Tầng | P0 |
| Mục đích | Hiển thị điểm từng kênh thu, kết luận giữ, đổi, thêm hoặc bỏ kênh và phương án dịch vụ VPBank khi đủ điều kiện. |
| Quyền truy cập | Q1 xem; RM chỉ xem (P1) với cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank" |
| API nguồn | GET /api/merchants/{merchant_id}/channel-recommendations; GET /api/merchants/{merchant_id}/vpbank-alternatives; POST /api/orders/{order_id}/vpbank-suggestion |

**Bố cục**



**Mẫu theo cửa hàng**

| Cửa hàng | Mục | Giá trị mẫu |
|---|---|---|
| MCH-018 | Dòng tiền sàn khi cửa hàng có kênh web | EcomPay là dịch vụ VPBank gần nhất cho đơn tự bán ngoài sàn, so với lựa chọn hàng đầu là sàn và so với cổng hiện tại OnePay 1,76% (hợp đồng giả lập); điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: không thay vai trò kéo khách của sàn; phí và thời gian tiền về: "Cần VPBank xác nhận" |
| MCH-011 | C. Dòng tiền sàn (Shopee, TikTok Shop) | Khuyến nghị giữ kênh sàn: EcomPay (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng) là dịch vụ VPBank gần nhất, so với lựa chọn hàng đầu là sàn; điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố: "Cần VPBank xác nhận" |

Kết luận trong khung là dữ liệu mẫu theo mục 11.4 BRD (nội dung dự kiến); kết luận cuối do bộ luật chấm trên dữ liệu cửa hàng.

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu màn hình | Tên màn hình, mã cửa hàng, kỳ, chế độ | MCH-018, kỳ 12/2026, chế độ Chuẩn | GET /api/merchants/{merchant_id}/channel-recommendations |
| Thanh trên chung | Ngày đánh giá, bộ chọn cửa hàng, nhãn "Mô phỏng" (F-12, M2), phiên bản dữ liệu | 02/12/2026; danh sách cửa hàng trong phạm vi phiên; nhãn "Mô phỏng" khi chọn T3 04/12/2026 | GET /api/merchants/{merchant_id}/channel-recommendations |
| A. Kênh thu | Danh sách kênh, dòng tiền, kết luận | Quầy QR chuyển khoản/VietQR: Giữ; quầy thẻ POS/SmartPOS: Giữ; cổng web hiện tại: Giữ; EcomPay: so sánh; COD: giữ kênh bán | GET /api/merchants/{merchant_id}/channel-recommendations |
| A. Kênh thu | Nút mở chi tiết bảy tiêu chí | Từng tiêu chí: trọng số P-13 (15/15/20/20/15/5/10), điểm 0–100, trạng thái bằng chứng, nguồn bằng chứng | GET /api/merchants/{merchant_id}/channel-recommendations |
| B. Phương án VPBank | Dịch vụ gần nhất, phí, nguồn, ngày hiệu lực | EcomPay; 0,7% + 1.500đ/giao dịch; hiệu lực 01/08/2026; chưa VAT; S-20 | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| B. Phương án VPBank | So sánh với lựa chọn hàng đầu | OnePay 1,76% (hợp đồng giả lập); đơn 1.000.000đ: 8.500đ so với 17.600đ; điều làm EcomPay tốt hơn | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| B. Phương án VPBank | Trạng thái phí, thời gian tiền về | "Cần VPBank xác nhận"; tiêu chí tốc độ tiền về bị loại khỏi phép so | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| B. Phương án VPBank | Phương án cho dòng tiền sàn (D-21) | EcomPay là dịch vụ VPBank gần nhất cho đơn tự bán ngoài sàn (thanh toán trực tuyến cho kênh web hoặc mạng xã hội của chính cửa hàng), so với lựa chọn hàng đầu là sàn; điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về chưa công bố: "Cần VPBank xác nhận" | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| C. Dòng tiền COD | Gợi ý thu trước, ghi chú hành động cấp đơn | "Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD"; khiếu nại chỉ hỗ trợ bằng chứng | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| C. Dòng tiền sàn | Phương án VPBank cho dòng tiền sàn (mẫu MCH-011, D-21) | Khuyến nghị giữ kênh sàn: EcomPay là dịch vụ VPBank gần nhất cho đơn tự bán ngoài sàn, so với lựa chọn hàng đầu là sàn; điều kiện EcomPay tốt hơn: cửa hàng có lượng đơn tự bán ngoài sàn, phí EcomPay thấp hơn tổng hoa hồng và phí sàn trên đơn đó; giới hạn: EcomPay không thay vai trò kéo khách của sàn; phí và thời gian tiền về: "Cần VPBank xác nhận"; giá trị mẫu ghi ở bảng "Mẫu theo cửa hàng" dưới khung | GET /api/merchants/{merchant_id}/vpbank-alternatives |
| D. Tư vấn AI | Gợi ý theo đơn; câu hỏi chọn sẵn, không có ô gõ tự do (R-N-07); câu trả lời, nguồn trích dẫn, nhãn "Do AI giải thích, có trích nguồn" | Câu trả lời RAG kèm tên tài liệu, ngày hiệu lực; "chưa có thông tin" khi thiếu nguồn | POST /api/orders/{order_id}/vpbank-suggestion |
| Liên kết SC-6 | Mở bản tóm tắt gửi VPBank tại SC-6 | chỉ là liên kết sang SC-6 (module N); xem trước Q1; gửi Q5 tại SC-6 khi đồng ý chia sẻ đang bật | – |
| Chân màn hình | Phiên bản dữ liệu, phiên bản luật | d-2026-12-02; phiên bản luật chứa P-13, P-11, P-14 | GET /api/merchants/{merchant_id}/channel-recommendations |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem khuyến nghị kênh của cửa hàng | Q1 | Hiển thị điểm, kết luận, phương án | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"`, không hiển thị dữ liệu; cửa hàng ngoài phạm vi phiên: 404 `NOT_FOUND` |
| Mở chi tiết bảy tiêu chí | Q1 | Hiển thị tiêu chí, trọng số, bằng chứng, mục "chưa đủ bằng chứng" | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` |
| Hỏi AI L3 | Q1 | Trả lời có nguồn; kiểm lại bằng luật trước khi hiển thị | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"`; AI không phản hồi: 503 `AI_UNAVAILABLE`, giữ số liệu luật; đầu ra lệch luật: 422 `BUSINESS_RULE_VIOLATION`, chặn nội dung AI |
| Chọn cửa hàng | Q1 | Tải lại SC-5 cho cửa hàng trong phạm vi phiên | Cửa hàng ngoài phạm vi phiên: 404 `NOT_FOUND` |
| Xem ở chế độ RM | RM | Chỉ xem cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; không có nút ghi | Không được phân công: 404 `NOT_FOUND`; đồng ý đã thu hồi: 403 `CONSENT_REQUIRED`, cửa hàng rời danh sách |
| Mở bản tóm tắt gửi VPBank tại SC-6 | Q1 | Chuyển sang SC-6 (module N, liên kết); xem trước Q1, gửi Q5 tại SC-6 | Thiếu Q1: 403 `ROLE_FORBIDDEN`, `details.required = "Q1"`; thao tác gửi tại SC-6 bị chặn với 403 `CONSENT_REQUIRED` khi đồng ý chia sẻ đang tắt |
| Duyệt, gửi, sửa nháp và nhập liệu, đóng hồ sơ | – | Không có trên SC-5 | SC-5 không có hành động Q2, Q3, Q4 |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Kỳ 12/2026 chưa có dữ liệu kênh cho cửa hàng"; không hiện điểm, kết luận hay phương án |
| Đang tải | "Đang chấm kênh và lấy phương án VPBank"; khung xương cho mục A, B, C, D |
| Lỗi | "Không tải được khuyến nghị kênh; thử lại"; không hiển thị số liệu cũ của cửa hàng khác |
| AI không phản hồi | Mục D ghi "AI không phản hồi: số liệu của luật vẫn hiển thị"; mục A, B, C vẫn hiển thị đầy đủ |
| Chỉ xem (RM hoặc thiếu quyền) | RM: ẩn câu hỏi chọn sẵn, ẩn nút thao tác ghi, hiện nhãn "Chỉ xem"; thiếu Q1: trang 403, không hiển thị dữ liệu |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; hiển thị kết quả theo mốc mô phỏng, không ghi đè chế độ chuẩn; thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT` |

*Đặc tả gốc: `docs/functions/M6_kenh_thu_vpbank/04_wireframe.md`.*

### SC-6. Đồng ý và chia sẻ

![SC-6. Đồng ý và chia sẻ](html/img/SC-6.png)

Bản HTML: [SC-6.html](html/SC-6.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 (đồng ý); P1 (xem trước, gửi bản tóm tắt); lộ trình (MĐ2) |
| Mục đích | Một màn hình đồng ý ở lần dùng đầu: ba mục đích, mỗi mục một công tắc, lưu riêng theo mục đích, rút lại được; xem lịch sử; xem trước và gửi mô phỏng bản tóm tắt cho VPBank (P1). |
| Quyền truy cập | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) bật, thu hồi, gửi bản tóm tắt (P1); Q1 xem trạng thái, lịch sử và xem trước bản tóm tắt (P1); RM không có quyền |
| API nguồn | GET /api/merchants/{merchant_id}/consent; PUT /api/merchants/{merchant_id}/consent; POST /api/merchants/{merchant_id}/summaries; GET /api/merchants/{merchant_id}/vpbank-summary/preview; POST /api/merchants/{merchant_id}/vpbank-summary/send |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Mục đích đồng ý | Ba công tắc, mỗi mục đích một công tắc; nút Lưu; nút [Đồng ý tất cả] | Mục đích AI "Xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che" (`ai_explanation`): cần bật để dùng tính năng AI; MĐ1 "Chia sẻ bản tóm tắt với VPBank" (`vpbank_sharing`; mã đặc tả `share_with_vpbank`): tùy chọn; MĐ2 "Dùng doanh thu đã xác minh cho tín dụng" (`verified_revenue_other_purpose`): tùy chọn, lộ trình, chưa có trong mã nguồn, dòng chú thích nhỏ "Lộ trình; trong MVP chỉ ghi nhận đồng ý; chưa có tính năng tín dụng"; mặc định cả hai mục đích trong mã nguồn là `false`; nút [Đồng ý tất cả] bật cả ba nhưng vẫn lưu riêng từng mục đích; dịch vụ đối soát bằng luật không phụ thuộc mục đích tùy chọn | GET /api/merchants/{merchant_id}/consent; PUT /api/merchants/{merchant_id}/consent |
| Lịch sử thay đổi | Bảng lịch sử | Thời điểm, người thực hiện, mục đích, trạng thái cũ, trạng thái mới | GET /api/merchants/{merchant_id}/consent |
| Bản tóm tắt (P1) | Khung xem trước, nút Xem trước, nút Gửi mô phỏng | Ba ý tóm tắt L2 đã kiểm luật, nhãn "Do AI tóm tắt từ số liệu của luật"; trạng thái gửi | POST /api/merchants/{merchant_id}/summaries; GET /api/merchants/{merchant_id}/vpbank-summary/preview; POST /api/merchants/{merchant_id}/vpbank-summary/send |
| Thông báo | Dải trạng thái | "Đã bật đồng ý xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che"; "Đã bật chia sẻ bản tóm tắt với VPBank"; "Đã thu hồi, AI dừng; số liệu của luật vẫn hiển thị đầy đủ"; "Đã thu hồi, chặn mọi lần gửi mới"; "Đã bật đồng ý dùng doanh thu đã xác minh cho tín dụng" | PUT /api/merchants/{merchant_id}/consent |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Bật đồng ý một mục đích | Chủ cửa hàng (Q5; `APPROVER_L2`) | Ghi `true` cho đúng mục đích (`ai_explanation` hoặc `vpbank_sharing`), tăng phiên bản, ghi nhật ký; MĐ2 theo lộ trình | 403 `ROLE_FORBIDDEN`; 422 `VALIDATION_ERROR` khi thân rỗng hoặc sai kiểu; 409 `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Bật tất cả | Chủ cửa hàng (Q5; `APPROVER_L2`) | Bật cả ba mục đích nhưng vẫn lưu riêng từng mục đích; mỗi mục đích một bản ghi đồng ý và dòng nhật ký | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Thu hồi đồng ý một mục đích | Chủ cửa hàng (Q5; `APPROVER_L2`) | Ghi `false` cho đúng mục đích, tăng phiên bản, ghi nhật ký. Với `ai_explanation`: AI dừng; lần gọi AI kế tiếp trả 403 `CONSENT_REQUIRED`; lời gọi đang chạy trả 403 `CONSENT_REVOKED`; số liệu của luật vẫn hiển thị đầy đủ. Với MĐ1: chặn lần gửi mới, ẩn khỏi RM, RM không gửi được bản tóm tắt, vô hiệu hóa kết quả AI đã lưu cho RM. Với MĐ2: chặn dùng doanh thu đã xác minh cho tín dụng | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Xem lịch sử | Q1 hoặc Q5 | Hiển thị lịch sử theo mục đích của cửa hàng | 403 `ROLE_FORBIDDEN` |
| Xem trước bản tóm tắt (P1) | Q1 | Gọi L2, hiện ba ý đã kiểm luật; cần đồng ý `ai_explanation` đang bật | 403 `ROLE_FORBIDDEN`; 403 `CONSENT_REQUIRED` khi `ai_explanation` tắt; AI lỗi thì hiện chỉ số luật kèm dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| Gửi mô phỏng (P1) | Q5, đồng ý MĐ1 `vpbank_sharing` đang bật | Gửi tới hệ thống giả lập; ghi nhật ký | 403 `CONSENT_REQUIRED` khi đồng ý MĐ1 tắt, `details.purpose_code = "vpbank_sharing"`; 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT` khi đang gửi |
| Dùng doanh thu đã xác minh cho tín dụng | Lộ trình; chưa có trong mã nguồn | Trong MVP chỉ ghi nhận đồng ý MĐ2; không có màn hình hay nút thao tác; kiểm tra lại đồng ý ngay tại thời điểm dùng cho tín dụng | 403 `CONSENT_REQUIRED`, `details.purpose_code = "verified_revenue_other_purpose"` khi MĐ2 tắt |
| Gọi tính năng AI khi mục đích AI tắt | Mọi người dùng có quyền gọi AI | Không gọi AI; số liệu của luật vẫn hiển thị đầy đủ | 403 `CONSENT_REQUIRED` khi `ai_explanation` tắt; 403 `CONSENT_REVOKED` khi bị thu hồi trước hoặc giữa lúc gọi AI |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Cửa hàng mới: "Các mục đích đang tắt" (cả ba mục đích); lịch sử "Chưa có thay đổi" |
| Đang tải | Khung xám ở bảng mục đích và lịch sử; khóa nút Lưu và nút [Đồng ý tất cả] |
| Lỗi | Dải lỗi phía trên khối thao tác; giữ trạng thái trước khi lưu |
| AI không phản hồi | Khung tóm tắt hiện chỉ số luật và dòng "AI không phản hồi: số liệu của luật vẫn hiển thị"; nút Gửi mô phỏng giữ trạng thái chờ |
| Chỉ xem (RM hoặc thiếu quyền) | Người chỉ có Q1: ẩn nút Lưu, nút [Đồng ý tất cả] và nút Gửi, giữ nút Xem trước; RM: không truy cập được màn hình |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-6 bị vô hiệu, API trả 409 `STATE_CONFLICT`. Gửi bản tóm tắt là gửi mô phỏng F-14 (P1) |

*Đặc tả gốc: `docs/functions/N_nen_tang_kiem_soat/04_wireframe.md`.*

### SC-8. Nạp dữ liệu

![SC-8. Nạp dữ liệu](html/img/SC-8.png)

Bản HTML: [SC-8.html](html/SC-8.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M1 |
| Tầng | P0 |
| Mục đích | Nạp tệp CSV theo mẫu cho một bảng của cửa hàng, báo dòng hợp lệ, lỗi, thiếu, trùng và không cộng đúp khi nạp lại. |
| Quyền truy cập | Q2 nạp dữ liệu (bộ mẫu: Kế toán, Chủ cửa hàng). Q1 xem lịch sử nạp ở chế độ chỉ đọc (D-07). RM và Tuân thủ không mở được màn hình; API trả 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`). |
| API nguồn | POST /api/merchants/{merchant_id}/imports; GET /api/merchants/{merchant_id}/imports; GET /api/imports/{import_id}; GET /api/imports/{import_id}/errors; GET /api/import-templates/{table_code} |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Tên cửa hàng, vai trò, ngày đánh giá, chế độ | MCH-018; Kế toán (Q2); 02/12/2026; Chuẩn (P-01) | Phiên đăng nhập; GET /api/merchants/{merchant_id}/imports |
| 1. Chọn dữ liệu | Ô chọn bảng | Danh sách 18 bảng tại R-M1-07, ví dụ `sales_orders` | GET /api/import-templates/{table_code} |
| 1. Chọn dữ liệu | Nút "Tải tệp mẫu CSV" | Tệp tiêu đề theo `docs/data-dictionary.md` | GET /api/import-templates/{table_code} |
| 1. Chọn dữ liệu | Ô chọn tệp | Tên tệp, ví dụ `sales_orders.csv`; chỉ nhận `.csv` | – |
| 1. Chọn dữ liệu | Ô chọn chế độ | (o) Kiểm tra trước (`validate`); ( ) Nạp ngay (`commit`) | – |
| 1. Chọn dữ liệu | Nút "Kiểm tra", "Nạp" | Nút "Nạp" mờ khi chưa chọn tệp | POST /api/merchants/{merchant_id}/imports |
| 2. Kết quả | Dòng trạng thái | `import_id`, trạng thái `COMPLETED`, `COMPLETED_WITH_ERRORS`, `REJECTED` | POST /api/merchants/{merchant_id}/imports; GET /api/imports/{import_id} |
| 2. Kết quả | Bốn bộ đếm | Hợp lệ (đã ghi), Lỗi, Thiếu, Trùng | POST /api/merchants/{merchant_id}/imports |
| 2. Kết quả | Bảng dòng lỗi | Dòng, Cột, Loại, Lý do; không hiển thị giá trị cột dữ liệu người mua | GET /api/imports/{import_id}/errors |
| 2. Kết quả | Dòng cảnh báo toàn vẹn | Mã `W_ORDER_TOTAL_MISMATCH`, `W_SETTLEMENT_TOTAL_MISMATCH`, `W_GL_UNBALANCED` hoặc "không có" | GET /api/imports/{import_id} |
| 3. Lịch sử | Danh sách lần nạp gần nhất | Mã lần nạp, tên tệp, trạng thái, liên kết "Xem chi tiết" | GET /api/merchants/{merchant_id}/imports |
| 3. Lịch sử | Liên kết "Xem chi tiết" | Mở bảng kết quả của lần nạp đã chọn | GET /api/imports/{import_id}/errors |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Mở SC-8 | Q2 (bộ mẫu: Kế toán, Chủ cửa hàng); Q1 mở ở chế độ chỉ đọc khối lịch sử nạp (D-07) | Hiển thị màn hình và lịch sử nạp | Thiếu Q2 ở thao tác nạp: API trả 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`), màn hình báo "Không đủ quyền nạp dữ liệu", ghi nhật ký |
| Tải tệp mẫu theo bảng | Q2 | Trả tệp CSV mẫu đúng tiêu đề | `table_code` ngoài danh mục: 422 `VALIDATION_ERROR` (`details.reason = "TABLE_UNSUPPORTED"`) |
| Kiểm tra trước (`mode = validate`) | Q2 | Báo cáo dự kiến: hợp lệ, lỗi, thiếu, trùng; không ghi bảng đích | Thiếu Q2: 403 `ROLE_FORBIDDEN`; chưa chọn bảng hoặc tệp: nút mờ |
| Nạp dữ liệu (`mode = commit`) | Q2 | Ghi dòng hợp lệ; trả báo cáo; `valid_rows = 0` khi không có dòng hợp lệ | Thiếu Q2: 403 `ROLE_FORBIDDEN`; tệp sai cấu trúc: 422 `BUSINESS_RULE_VIOLATION`, `status = REJECTED`; thanh trên chung ở chế độ mô phỏng: 409 `STATE_CONFLICT`, thao tác nạp bị vô hiệu |
| Nạp lại cùng tệp | Q2 | Kết quả phân loại giống lần đầu; mọi dòng từng hợp lệ thành trùng; không cộng tiền | Thiếu Q2: 403 `ROLE_FORBIDDEN` |
| Xem chi tiết dòng lỗi của một lần nạp | Q1, Q2 (Q1 chỉ đọc) | Danh sách dòng lỗi theo trang | Thiếu quyền: 403 `ROLE_FORBIDDEN`; `import_id` không thuộc cửa hàng phiên: 404 `NOT_FOUND` (`details.resource = "import"`) |
| Xem lịch sử nạp | Q1, Q2 (Q1 chỉ đọc) | Danh sách lần nạp của cửa hàng | Thiếu quyền: 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Khối 1 sẵn sàng với bảng `sales_orders` mặc định; khối 3 ghi "Chưa có lần nạp nào"; khối 2 ẩn |
| Đang tải | Nút "Nạp"/"Kiểm tra" khóa, nhãn "Đang kiểm tra…"; khối 2 hiện ô chờ; khối 3 làm mờ danh sách |
| Lỗi | Thanh thông báo kèm mã lỗi và thông điệp, ví dụ `BUSINESS_RULE_VIOLATION` (`details.reason = "HEADER_MISMATCH"`): "Tiêu đề tệp không khớp tệp mẫu của bảng sales_orders"; giữ tệp đã chọn để nạp lại |
| AI không phản hồi | Không áp dụng: SC-8 không có AI, F-07 không áp dụng cho M1 |
| Chỉ xem (RM hoặc thiếu quyền) | RM và Tuân thủ không mở được SC-8. Tài khoản chỉ có Q1 xem lịch sử nạp ở chế độ chỉ đọc (D-07): ẩn nút "Kiểm tra", "Nạp", "Chọn tệp", chỉ hiện khối 3. Tài khoản thiếu quyền nhận 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`), thông báo "Không đủ quyền nạp dữ liệu" |
| Mô phỏng (F-12) | F-12 thuộc M2; bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung, không có ô chọn mô phỏng riêng trên SC-8. Trong chế độ mô phỏng thao tác nạp dữ liệu bị vô hiệu, API trả 409 `STATE_CONFLICT`; kết quả chế độ chuẩn không bị ghi đè |

Ghi chú dữ liệu trong khung: mã cửa hàng MCH-018, bảng `sales_orders`, ngày đánh giá 02/12/2026 theo P-01 và số dòng lỗi 3 lấy từ tình huống kiểm thử của BR-28. Dòng 12, 18, 19 trong bảng lỗi là số dòng minh họa. Cần xác nhận: nội dung và số dòng cụ thể của tệp kiểm thử có 3 dòng lỗi cố ý — Ban tổ chức và BA; các ô `__` là bộ đếm do API trả, chưa có giá trị trong nguồn.

*Đặc tả gốc: `docs/functions/M1_du_lieu/04_wireframe.md`.*

### SC-9. Báo cáo đối soát theo kỳ

![SC-9. Báo cáo đối soát theo kỳ](html/img/SC-9.png)

Bản HTML: [SC-9.html](html/SC-9.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P0 |
| Mục đích | Tạo báo cáo đối soát theo kỳ gồm tổng quan, vấn đề còn tồn, việc đã xử lý và tóm tắt AI 3 ý. |
| Quyền truy cập | Q1 xem; RM không thuộc phạm vi màn hình này |
| API nguồn | GET /api/merchants/{merchant_id}/reports; POST /api/merchants/{merchant_id}/summaries (lộ trình) |
| Màn hình code | `PeriodReport.tsx` |

**Bố cục**



**Mẫu theo cửa hàng**

| Cửa hàng | Đơn | Khối | Giá trị mẫu |
|---|---|---|---|
| MCH-018 | ORD-02186 | Việc đã xử lý | IN_TRANSIT đã xác nhận "chờ": "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)" |
| MCH-018 | ORD-00047 | Vấn đề còn tồn | COD_NOT_REMITTED, 418.460đ; còn thiếu 118.460đ khi sao kê 300.000đ, "Đang theo dõi" |

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Bộ chọn kỳ, nút xem báo cáo | kỳ đã chọn | GET /api/merchants/{merchant_id}/reports |
| Tổng quan | Các ô tổng | số đơn, tỷ lệ khớp, chênh lệch, tiền đang rủi ro; cờ khớp màn tổng quan | GET /api/merchants/{merchant_id}/reports |
| Vấn đề còn tồn | Bảng theo đơn | ORD-00373 DUPLICATE_CAPTURE 931.000đ; tiền của khách đang giữ 922.807đ; số phải hoàn khách 931.000đ | GET /api/merchants/{merchant_id}/reports |
| Việc đã xử lý | Bảng theo đơn | hành động, trạng thái hồ sơ; khoản IN_TRANSIT đã xác nhận "chờ" ghi "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)" | GET /api/merchants/{merchant_id}/reports |
| Tóm tắt AI | 3 ý, trạng thái AI, nút tạo lại | nhãn "Do AI tóm tắt từ số liệu của luật"; tóm tắt từ chỉ số đã tính; phiên bản dữ liệu và luật | POST /api/merchants/{merchant_id}/summaries (lộ trình) |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem báo cáo | Q1 | Hiển thị ba khối theo kỳ | 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` khi thiếu Q1 |
| Chọn kỳ khác | Q1 | Tải báo cáo kỳ mới; kỳ rỗng hiện trạng thái rỗng | 422 `VALIDATION_ERROR` khi kỳ sai định dạng |
| Tạo lại tóm tắt AI | Q1 | Gọi L2, luật kiểm lại đầu ra | AI không phản hồi: 503 `AI_UNAVAILABLE`, giữ nguyên số liệu; lệch số: đầu ra AI thay bằng mẫu theo luật, cờ `fallback_used` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Kỳ này chưa có dữ liệu đối soát"; các tổng bằng 0; phần tóm tắt để trống |
| Đang tải | Khung chờ tại ba khối báo cáo và khối tóm tắt |
| Lỗi | "Không tạo được báo cáo"; nút "Tải lại"; lệch tổng hiện "Tổng báo cáo lệch màn tổng quan cùng kỳ" |
| AI không phản hồi | Báo cáo vẫn đủ số liệu; khối tóm tắt hiện "AI không phản hồi: số liệu của luật vẫn hiển thị" và nút "Thử lại" |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q1: thông báo không đủ quyền; không có trạng thái RM cho màn hình này |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; báo cáo hiển thị theo mốc mô phỏng; không có thao tác ghi trên SC-9 |

*Đặc tả gốc: `docs/functions/M5_tong_quan_bao_cao/04_wireframe.md`.*

### SC-10. Sức khỏe dòng tiền

![SC-10. Sức khỏe dòng tiền](html/img/SC-10.png)

Bản HTML: [SC-10.html](html/SC-10.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P1 |
| Mục đích | Hiển thị CS1–CS5, xếp hạng Ổn định / Cần theo dõi / Cần xử lý kèm lý do và tóm tắt AI. |
| Quyền truy cập | Q1 xem và xem trước bản tóm tắt tại SC-6; Q5 gửi bản tóm tắt tại SC-6; RM chỉ xem (P1) |
| API nguồn | GET /api/merchants/{merchant_id}/cashflow-health; POST /api/merchants/{merchant_id}/summaries (lộ trình) |
| Màn hình code | `CashflowHealth.tsx` |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Ngày đánh giá, tên cửa hàng | 02/12/2026, MCH-011 | GET /api/merchants/{merchant_id}/cashflow-health |
| Bảng CS1–CS5 | Giá trị, xếp hạng, lý do | 5 nhóm; nhóm thiếu dữ liệu ghi "Chưa đủ dữ liệu" | GET /api/merchants/{merchant_id}/cashflow-health |
| Ghi chú ngưỡng | Ngưỡng P-10 | 98%, 95%, 0%, 2%, 5%; không phải điểm tín dụng | GET /api/merchants/{merchant_id}/cashflow-health |
| Tóm tắt AI | 3 ý | nhãn "Do AI tóm tắt từ số liệu của luật"; tóm tắt từ chỉ số đã tính | POST /api/merchants/{merchant_id}/summaries (lộ trình) |
| Liên kết SC-6 | Mở bản tóm tắt gửi VPBank tại SC-6 | chỉ là liên kết sang SC-6 (module N); xem trước Q1; gửi Q5 tại SC-6 khi đồng ý chia sẻ đang bật | – |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem sức khỏe dòng tiền | Q1 | Hiển thị CS1–CS5 và xếp hạng | 403 `ROLE_FORBIDDEN` khi thiếu Q1; 404 `NOT_FOUND` với RM chưa được phân công; 403 `CONSENT_REQUIRED` với RM khi đồng ý đã tắt |
| Tạo lại tóm tắt AI | Q1 | Gọi L2, luật kiểm lại | 503 `AI_UNAVAILABLE` khi AI không phản hồi; lệch số: đầu ra AI thay bằng mẫu theo luật, cờ `fallback_used` |
| Mở bản tóm tắt gửi VPBank tại SC-6 | Q1 | Chuyển sang SC-6 (liên kết); xem trước Q1; gửi Q5 tại SC-6 | 403 `ROLE_FORBIDDEN` khi thiếu Q1; thao tác gửi tại SC-6 bị chặn với 403 `CONSENT_REQUIRED` hoặc `CONSENT_REVOKED` khi đồng ý chia sẻ đang tắt |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Chưa đủ dữ liệu" cho nhóm không có dữ liệu; không xếp hạng nhóm đó |
| Đang tải | Khung chờ tại bảng CS1–CS5 và khối tóm tắt |
| Lỗi | "Không tải được chỉ số sức khỏe dòng tiền"; nút "Tải lại" |
| AI không phản hồi | CS1–CS5 và xếp hạng vẫn hiện; khối tóm tắt báo "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| Chỉ xem (RM hoặc thiếu quyền) | RM: ẩn nút tạo tóm tắt và liên kết thao tác ghi, hiện nhãn "Chỉ xem"; thiếu Q1: thông báo không đủ quyền |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; CS1–CS5 hiển thị theo mốc mô phỏng; không có thao tác ghi trên SC-10 |

*Đặc tả gốc: `docs/functions/M5_tong_quan_bao_cao/04_wireframe.md`.*

### SC-11. Lịch tiền về

![SC-11. Lịch tiền về](html/img/SC-11.png)

Bản HTML: [SC-11.html](html/SC-11.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | M5 |
| Tầng | P1 |
| Mục đích | Hiển thị lịch khoản tiền về dự kiến theo ngày hoặc tuần, tách riêng đơn quá hạn. |
| Quyền truy cập | Q1 xem |
| API nguồn | GET /api/merchants/{merchant_id}/payout-calendar |
| Màn hình code | Chưa có (P1; lộ trình) |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Đầu trang | Chọn ngày hoặc tuần, dải ngày | 02/12/2026 – 08/12/2026 | GET /api/merchants/{merchant_id}/payout-calendar |
| Khoản dự kiến | Bảng theo ngày hoặc tuần | ORD-02186 120.990đ, ngày dự kiến 02/12/2026, hạn 03/12/2026, trong hạn | GET /api/merchants/{merchant_id}/payout-calendar |
| Quá hạn | Bảng tách riêng | ORD-00047 418.460đ, dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026 | GET /api/merchants/{merchant_id}/payout-calendar |
| Ghi chú | Dòng giải thích | cùng công thức F-02a; không có AI | GET /api/merchants/{merchant_id}/payout-calendar |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem lịch | Q1 | Hiển thị khoản dự kiến và nhóm quá hạn | 403 `ROLE_FORBIDDEN`, `details.required = "Q1"` khi thiếu Q1 |
| Chuyển ngày hoặc tuần | Q1 | Gom lại cùng công thức F-02a | 422 `VALIDATION_ERROR` khi dải ngày sai |
| Đổi dải ngày | Q1 | Tải lịch theo dải mới | 422 `VALIDATION_ERROR` khi ngày sai định dạng |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có khoản dự kiến trong dải ngày đã chọn"; nhóm quá hạn để trống |
| Đang tải | Khung chờ tại hai bảng |
| Lỗi | "Không tải được lịch tiền về"; nút "Tải lại" |
| AI không phản hồi | Không áp dụng (SC-11 không gọi AI) |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q1: thông báo không đủ quyền; RM không thuộc phạm vi màn hình này |
| Thanh trên chung (Mô phỏng, F-12) | Nhãn "Mô phỏng" cạnh ngày đánh giá trên thanh trên chung; lịch hiển thị theo mốc mô phỏng; không có thao tác ghi trên SC-11 |

*Đặc tả gốc: `docs/functions/M5_tong_quan_bao_cao/04_wireframe.md`.*

### SC-12. Quản trị vai trò và tài khoản

![SC-12. Quản trị vai trò và tài khoản](html/img/SC-12.png)

Bản HTML: [SC-12.html](html/SC-12.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P1 |
| Mục đích | Tạo, sửa vai trò cửa hàng từ Q1–Q5 và gán vai trò cho tài khoản. |
| Quyền truy cập | Q5; thiếu Q5 bị từ chối; RM và Tuân thủ không có quyền |
| API nguồn | GET /api/roles; POST /api/roles; PATCH /api/roles/{role_id}; GET /api/roles/permissions; GET /api/accounts; PUT /api/accounts/{account_id}/roles |

**Bố cục**



Ghi chú: ánh xạ vai trò triển khai MVP: Kế toán = `SUBMITTER`, Quản lý = `APPROVER_L1`, Chủ cửa hàng = `APPROVER_L2`; RM và Tuân thủ chỉ xem, chưa có tài khoản demo (P1). Ca một tài khoản của MCH-030 (ORD-01646) dùng một tài khoản mang hai vai trò Quản lý và Chủ cửa hàng; tài khoản này chỉ duyệt được cấp 1, hồ sơ dừng ở "Chờ duyệt cấp 2".

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Ma trận vai trò | Bảng vai trò × quyền, nút Thêm vai trò | Ba vai trò mẫu của cửa hàng; RM, Tuân thủ chỉ đọc | GET /api/roles; GET /api/roles/permissions |
| Chi tiết vai trò | Ô tên, ô chọn Q1–Q5, nút Lưu | Tập quyền của vai trò đang chọn | POST /api/roles; PATCH /api/roles/{role_id} |
| Gán tài khoản | Bảng tài khoản, vai trò, nút Sửa, Gỡ | Tài khoản của cửa hàng và danh sách vai trò | GET /api/accounts; PUT /api/accounts/{account_id}/roles |
| Thông báo | Dải lỗi, dải thành công | "Đã lưu vai trò Thu ngân"; "Không sửa được vai trò ngân hàng" | Các API trên |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Tạo vai trò cửa hàng | Q5 | Tạo vai trò từ Q1–Q5, tăng phiên bản C2, ghi nhật ký | 403 `ROLE_FORBIDDEN`; 409 `STATE_CONFLICT`, `details.reason = "ROLE_NAME_EXISTS"`; 422 `VALIDATION_ERROR` khi tập quyền rỗng hoặc mã ngoài Q1–Q5 |
| Sửa vai trò cửa hàng | Q5 | Cập nhật tập quyền, tăng phiên bản, ghi nhật ký | 403 `ROLE_FORBIDDEN`, `details.reason = "BANK_ROLE_IMMUTABLE"` khi sửa RM hoặc Tuân thủ; 409 `STATE_CONFLICT`, `details.reason = "ROLE_NAME_EXISTS"` |
| Gán vai trò cho tài khoản | Q5 | Cập nhật `role_ids`, tăng phiên bản, ghi nhật ký | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_OUT_OF_MERCHANT"` |
| Gỡ vai trò khỏi tài khoản | Q5 | Cập nhật `role_ids`, tăng phiên bản, ghi nhật ký | 403 `ROLE_FORBIDDEN`; 422 `BUSINESS_RULE_VIOLATION` khi gỡ hết vai trò của tài khoản |
| Mở SC-12 | Q5 | Hiển thị ma trận và danh sách tài khoản | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Cửa hàng chưa gán tài khoản: "Chưa có tài khoản được gán"; vẫn hiển thị vai trò mẫu |
| Đang tải | Khung xám ở ma trận và bảng tài khoản; khóa nút Lưu |
| Lỗi | Dải lỗi phía trên ma trận hoặc dòng tài khoản; giữ dữ liệu đang sửa |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q5: hiện thông báo "Cần quyền Q5", ẩn toàn bộ nút thao tác; RM không vào được |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-12 bị vô hiệu, API trả 409 `STATE_CONFLICT` |

*Đặc tả gốc: `docs/functions/N_nen_tang_kiem_soat/04_wireframe.md`.*

### SC-13. Quản trị cấu hình

![SC-13. Quản trị cấu hình](html/img/SC-13.png)

Bản HTML: [SC-13.html](html/SC-13.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P1 |
| Mục đích | Sửa C3–C6 trong giới hạn mức sàn; mức sàn hiển thị chỉ đọc; kiểm hợp lệ trước khi lưu; ghi phiên bản. |
| Quyền truy cập | Q5; thiếu Q5 bị từ chối; mức sàn chỉ đọc với mọi tài khoản |
| API nguồn | GET /api/config/approval-matrix; PUT /api/config/approval-matrix; GET /api/config/close-documents; PUT /api/config/close-documents; GET /api/config/reason-owners; PUT /api/config/reason-owners; GET /api/config/parameters; PUT /api/config/parameters |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thẻ cấu hình | Thẻ C3, C4, C5, C6; nhãn phiên bản | C3 đang chọn; phiên bản 1 | GET /api/config/approval-matrix |
| Khối mức sàn | Bảng chỉ đọc | Ngưỡng 1.000.000đ; số cấp 1, 2, 2 | GET /api/config/approval-matrix |
| Khối mức cửa hàng | Bảng sửa, ô ngưỡng, ô số cấp, ô vai trò mỗi cấp, nút Lưu | Quản lý; Chủ cửa hàng | PUT /api/config/approval-matrix |
| Thẻ C4 | Bảng cách xử lý và chứng từ bắt buộc | Bốn dòng bộ mẫu: tiền về đủ, xóa nợ, hoàn tiền cho khách, chỉnh sổ | GET /api/config/close-documents; PUT /api/config/close-documents |
| Thẻ C5 | Bảng mã nguyên nhân, nhóm việc, vai trò phụ trách | 22 dòng; nhóm việc và vai trò phụ trách | GET /api/config/reason-owners; PUT /api/config/reason-owners |
| Thẻ C6 | Bảng tham số, cờ chỉ đọc | P-05 mức sàn; P-12; P-01..P-18 | GET /api/config/parameters; PUT /api/config/parameters |
| Thông báo | Dải lỗi kiểm hợp lệ | "Nới lỏng hơn mức sàn"; "Vai trò không có Q3" | PUT các bảng C3–C6 |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Lưu C3 tầng cửa hàng | Q5 | Tạo phiên bản mới, ghi nhật ký; hồ sơ mới chịu ngưỡng mới | 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MATRIX_LOOSER_THAN_FLOOR"`; 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_WITHOUT_Q3"`; 403 `ROLE_FORBIDDEN` |
| Lưu C4 | Q5 | Tạo phiên bản mới, ghi nhật ký | 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "EVIDENCE_RULE_RELAXED"` khi bớt chứng từ; 403 `ROLE_FORBIDDEN` |
| Lưu C5 | Q5 | Tạo phiên bản mới, ghi nhật ký | 422 `BUSINESS_RULE_VIOLATION` khi vai trò phụ trách không thuộc cửa hàng; 403 `ROLE_FORBIDDEN` |
| Lưu C6 | Q5 | Tạo phiên bản mới, ghi nhật ký | 403 `ROLE_FORBIDDEN`, `details.reason = "PARAMETER_READ_ONLY"` với P-05 hoặc tham số lấy từ đề bài |
| Sửa mức sàn | Không có | Mức sàn chỉ đọc | 403 `ROLE_FORBIDDEN` mọi yêu cầu ghi tầng sàn |
| Mở SC-13 | Q5 | Hiển thị C3–C6 | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Bảng chưa có dòng: "Chưa có cấu hình, dùng bộ mẫu" (Cần xác nhận: điều kiện khởi tạo bộ mẫu) |
| Đang tải | Khung xám ở cả bốn thẻ; khóa nút Lưu |
| Lỗi | Dải lỗi kèm lý do từ Backend; giữ giá trị đang sửa; nêu rõ dòng vi phạm |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q5: hiện thông báo "Cần quyền Q5", ẩn nút Lưu; khối mức sàn luôn chỉ đọc với mọi tài khoản |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-13 bị vô hiệu, API trả 409 `STATE_CONFLICT` |

*Đặc tả gốc: `docs/functions/N_nen_tang_kiem_soat/04_wireframe.md`.*

### SC-14. Nhật ký kiểm toán

![SC-14. Nhật ký kiểm toán](html/img/SC-14.png)

Bản HTML: [SC-14.html](html/SC-14.html)

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 |
| Mục đích | Tra cứu nhật ký kiểm toán chỉ ghi thêm: tài khoản, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình. |
| Quyền truy cập | Tuân thủ; người có Q1 trong cửa hàng; RM không có quyền; không có chức năng sửa, xóa |
| API nguồn | GET /api/merchants/{merchant_id}/audit-logs; GET /api/audit-logs/{audit_id} |

**Bố cục**



**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Bộ lọc | Ô hồ sơ, tài khoản, hành động, từ ngày, đến ngày, nút Lọc | ORD-00047; 02/12/2026 đến 04/12/2026 | GET /api/merchants/{merchant_id}/audit-logs |
| Bảng nhật ký | Cột thời điểm, tài khoản, hành động, hồ sơ, phiên bản luật, phiên bản cấu hình | Các bản ghi của MCH-018 | GET /api/merchants/{merchant_id}/audit-logs |
| Chi tiết bản ghi | Dòng gốc, quyết định, người thực hiện, phiên bản | Dòng gốc ORD-00047; sao kê 300.000đ; còn thiếu 118.460đ | GET /api/audit-logs/{audit_id} |
| Thông báo | Dải rỗng, dải lỗi | "Không có bản ghi khớp bộ lọc" | GET /api/merchants/{merchant_id}/audit-logs |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem danh sách nhật ký | Tuân thủ hoặc Q1 | Hiển thị bản ghi thuộc phạm vi cửa hàng | 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND` |
| Lọc theo hồ sơ, tài khoản, thời gian, hành động | Tuân thủ hoặc Q1 | Danh sách khớp bộ lọc, mới nhất trước | 422 `VALIDATION_ERROR`, `details.reason = "INVALID_TIME_RANGE"` |
| Xem chi tiết bản ghi | Tuân thủ hoặc Q1 | Dòng gốc, phiên bản luật và cấu hình | 404 `NOT_FOUND` khi bản ghi không thuộc phạm vi |
| Sửa hoặc xóa bản ghi | Không có | Không tồn tại endpoint | 403 hoặc 405 |
| RM mở SC-14 | — | Không có quyền | 403 `ROLE_FORBIDDEN` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có bản ghi khớp bộ lọc"; giữ nguyên bộ lọc và nút Lọc |
| Đang tải | Khung xám ở bảng nhật ký và khung chi tiết |
| Lỗi | Dải lỗi phía trên bảng; nêu mã lỗi, không ẩn bộ lọc |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Màn hình luôn chỉ đọc với mọi vai trò có quyền; RM bị từ chối truy cập |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; SC-14 chỉ đọc nên không có thao tác ghi bị vô hiệu |

*Đặc tả gốc: `docs/functions/N_nen_tang_kiem_soat/04_wireframe.md`.*

## 8. Phụ lục: Điểm lệch đã xử lý

Bảng ghi 22 điểm lệch giữa các file 04 hoặc trong cùng file 04 đã xử lý theo mục 7 và các quyết định đồng bộ tại mục 16 của tài liệu quy ước. Cột Căn cứ ghi mã D-xx, "mục 13" (bộ mã lỗi chung) hoặc "mục 5.1" (quyền Q1–Q5).

| STT | Màn hình | Nội dung lệch | Cách xử lý | Căn cứ |
|---|---|---|---|---|
| 1 | SC-8 | SC-1 chưa có nút "Nạp dữ liệu" dẫn tới SC-8; M1 nêu điểm vào từ nút này. | SC-1 có nút [Nạp dữ liệu] hiển thị cho tài khoản có Q2, mở SC-8; mục "Nạp dữ liệu" ở thanh điều hướng trái. | D-07 |
| 2 | SC-8, SC-4, SC-5, SC-3 | Bốn đặc tả ghi vị trí ô chọn hoặc nhãn "Mô phỏng" khác nhau: SC-5 có ô chọn riêng, SC-4 và SC-8 không có nhãn, SC-3 nêu câu hỏi. | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, áp dụng cho mọi màn hình đọc kết quả đối soát; không màn hình nào có ô chọn riêng; thao tác ghi bị vô hiệu, API trả 409 `STATE_CONFLICT`. | D-03 |
| 3 | SC-1, SC-2, SC-11 | ORD-02186: SC-1 ghi hạn 02/12/2026 và SC-11 ghi dự kiến 02/12/2026, Trong hạn; SC-2 ghi hạn 03/12/2026, trạng thái Chờ. | Thống nhất: dự kiến 02/12/2026, hạn 03/12/2026, trong hạn tại 02/12/2026, quá hạn tại T3 04/12/2026 trong chế độ mô phỏng. | D-01 |
| 4 | SC-2, SC-3, SC-11, SC-1 | ORD-00047: SC-2 ghi hạn 15/09/2026; SC-3 và SC-11 ghi dự kiến 14/09/2026, quá hạn từ 16/09/2026; SC-1 ghi hạn 14/09/2026. | Thống nhất: dự kiến 14/09/2026, hạn 15/09/2026, quá hạn từ 16/09/2026; SC-1 ghi hạn 15/09/2026. | D-01 |
| 5 | SC-2, SC-3 | SC-2 ghi khối tiền do F-02a cung cấp và nút chi tiết gọi `GET /api/orders/{order_id}`; SC-3 lấy khối tiền từ `GET /api/orders/{order_id}`; M2 ghi khối tiền của SC-3 thuộc M3. | SC-2 mở SC-3 bằng `GET /api/orders/{order_id}` (M2) cho đơn, khối tiền, nguyên nhân, dòng gốc; hồ sơ lấy từ `GET /api/orders/{order_id}` (M3) nếu có. | D-06 |
| 6 | SC-3, SC-4 | Xác nhận "chờ" với khoản IN_TRANSIT: M3 gọi `POST /api/merchants/{merchant_id}/wait-confirmations`; M4 ghi `POST /api/orders/{order_id}/wait-confirmations`. | Thao tác tại SC-3, quyền Q3, gọi `POST /api/orders/{order_id}/wait-confirmations` (M2, UC-06); không mở hồ sơ, không qua SC-4, không tính cấp. | D-05 |
| 7 | SC-5, SC-6, SC-10 | Xem trước bản tóm tắt gửi VPBank: SC-5 ghi cần Q1; SC-6 ghi cần Q5; SC-10 ghi cần Q5. | Xem trước do Q1 thực hiện; gửi do Q5 thực hiện khi đồng ý "chia sẻ với VPBank" đang bật; thao tác ở SC-6, SC-5 và SC-10 chỉ có liên kết sang SC-6. | D-08 |
| 8 | SC-4, SC-2 | SC-4 đặt tiêu đề "Cửa hàng MCH-018" nhưng danh sách có ORD-00373, ORD-01646; chi tiết ORD-00373 ghi MCH-011; SC-2 của MCH-018 chỉ có ORD-00047, ORD-02186. | Tách dữ liệu theo cửa hàng: khung SC-4 dùng MCH-011 (ORD-00373); ca MCH-030 (ORD-01646) ghi ở bảng "Mẫu theo cửa hàng" và ghi chú dưới khung. | D-09, D-13 |
| 9 | SC-12 | Tiêu đề "Quản trị vai trò và tài khoản - MCH-018" nhưng bảng gán tài khoản có dòng "[tài khoản MCH-030] Quản lý, Chủ cửa hàng". | Khung chỉ chứa dữ liệu MCH-018; ca một tài khoản của MCH-030 ghi ở ghi chú dưới khung. | D-09 |
| 10 | SC-1, SC-2 | SC-1 của MCH-018 hiển thị "Tiền của khách đang giữ 922.807đ" kèm ORD-00373, MCH-011; dữ liệu tách theo cửa hàng và SC-2 của MCH-018 chỉ có đơn MCH-018. | SC-1 của MCH-018 ghi tiền của khách đang giữ 0đ; giá trị MCH-011 đặt ở bảng "Mẫu theo cửa hàng": đang giữ 922.807đ, số phải hoàn khách 931.000đ. | D-09, D-12 |
| 11 | SC-5 | Màn hình của MCH-018 có mục C "Dòng tiền sàn (MCH-011 - Shopee, TikTok Shop)" trong khi mục A, B, D và tiêu đề dùng MCH-018. | Mục C trong khung dùng dữ liệu MCH-018; câu ghi cho dòng tiền sàn của MCH-011 đặt ở bảng "Mẫu theo cửa hàng". | D-09 |
| 12 | SC-6, SC-0, SC-5 | SC-6 thành phần ghi trạng thái mặc định của đồng ý là tắt; khung SC-6 hiển thị "(o) Đang bật", lịch sử "Tắt -> Bật"; SC-0 và SC-5 đưa MCH-018 vào phạm vi RM theo điều kiện đang bật đồng ý. | Đồng ý mặc định tắt khi tạo cửa hàng; khung mẫu SC-6 ghi rõ "Trạng thái sau khi người có Q5 bật". | D-11 |
| 13 | SC-4 | Danh sách ghi ORD-00373 "1/2, Quản lý, Chờ duyệt cấp 1"; chi tiết cùng màn hình ghi cấp 1 Quản lý đã duyệt, đang chờ cấp 2 Chủ cửa hàng, nút "[Duyệt cấp 2]". | Danh sách SC-4 ghi ORD-00373 2/2, Chủ cửa hàng, 931.000đ, Chờ duyệt cấp 2; chi tiết ghi cấp 1 Quản lý đã duyệt, đang chờ cấp 2 Chủ cửa hàng. | D-13 |
| 14 | SC-4, SC-3 | SC-4 danh sách ghi ORD-00047 "1/1, Quản lý, Chờ duyệt cấp 1"; SC-3 ghi ORD-00047 Đang theo dõi, đã qua Chờ duyệt cấp 1, Đã duyệt, Đã gửi. | Khung SC-4 dùng MCH-011 (ORD-00373); ORD-00047 ghi ở bảng "Mẫu theo cửa hàng" của SC-4: 1/1, Quản lý, 418.460đ, Chờ duyệt cấp 1, hồ sơ 1 cấp. | D-09, D-13 |
| 15 | SC-9, SC-3 | SC-9 việc đã xử lý ghi ORD-02186 "Xác nhận chờ, Đang theo dõi"; SC-3 ghi ORD-02186 IN_TRANSIT "Chưa tới hạn, không đòi", không mở hồ sơ. | SC-9 ghi việc đã xử lý cho khoản IN_TRANSIT đã xác nhận "chờ": "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)". | D-14 |
| 16 | SC-2, SC-1, SC-3 | SC-2 một cột "Trạng thái" dùng giá trị "Quá hạn", "Chờ"; SC-1 và SC-3 dùng trạng thái vòng đời "Đang theo dõi", "Chờ". | SC-2 tách hai cột "Trạng thái đối soát" (Khớp, Trong hạn, Quá hạn, Lệch tiền, Lỗi sổ) và "Trạng thái hồ sơ" (7 trạng thái vòng đời hoặc "–"); IN_TRANSIT hiển thị "Trong hạn – Chưa tới hạn, không đòi". | D-04 |
| 17 | SC-8, SC-5, SC-1, SC-2, SC-3, SC-10, SC-11 | SC-8 và SC-5 ghi ngày đánh giá kèm giờ "02/12/2026 23:59:59"; các màn hình còn lại ghi "02/12/2026". | Ngày đánh giá hiển thị dạng ngày "02/12/2026"; giờ chốt 23:59:59 chỉ ghi trong định nghĩa P-01. | D-02 |
| 18 | SC-8, SC-3 | SC-8 gán Q2 cho nạp dữ liệu; SC-3 gán Q2 cho ghi nhận "Hãng đã phản hồi"; mục 5.1 định nghĩa Q2 là "Sửa nháp". | Q2 có tên "Sửa nháp và nhập liệu": sửa nội dung nháp do AI soạn, tạo nháp thủ công, nạp dữ liệu (SC-8), chạy lại đối soát, ghi nhận "Hãng đã phản hồi". | mục 5.1 |
| 19 | SC-8, SC-4, SC-0, SC-6, SC-12, SC-13, SC-14 | SC-8 dùng `IMPORT_FORBIDDEN`; SC-4 dùng `FORBIDDEN_NO_Q1`, `FORBIDDEN_NO_Q3`, `FORBIDDEN_ROLE`; khối N dùng `ROLE_FORBIDDEN`, `NOT_FOUND`, `CONSENT_REQUIRED`. | Bỏ mã lỗi riêng; dùng bộ mã lỗi chung: 403 `ROLE_FORBIDDEN` (`details.required` ghi quyền cần), `HARD_RULE_VIOLATION`, `NOT_FOUND`, `CONSENT_REQUIRED`. | mục 13 |
| 20 | SC-3, SC-5, SC-6, SC-9, SC-10 | Nhãn AI: SC-3 "KHUNG AI (L1) — GIẢI THÍCH VÀ SOẠN NHÁP"; SC-5 "[AI đã kiểm bởi luật]"; SC-6 "Tóm tắt AI (L2) sau khi kiểm luật"; SC-9 và SC-10 "TÓM TẮT AI (3 Ý)"; không file 04 nào dùng nhãn "Do AI soạn, cần người duyệt". | Dùng ba nhãn AI theo luồng: L1 "Do AI soạn, cần người duyệt"; L2 "Do AI tóm tắt từ số liệu của luật"; L3 "Do AI giải thích, có trích nguồn"; khung AI ở trạng thái lỗi có dòng "AI không phản hồi: số liệu của luật vẫn hiển thị". | D-10 |
| 21 | SC-2 | SC-2 hành động "Chạy lại đối soát" ghi "Cần xác nhận: đề xuất Q1 cho kế toán — BA/Backend"; quyền truy cập chỉ ghi Q1 xem và lọc. | Chạy lại đối soát thuộc Q2 theo mục 5.1; SC-2 Q1 xem và lọc, Q2 chạy lại đối soát; chế độ mô phỏng trả 409 `STATE_CONFLICT`. | mục 5.1 |
| 22 | SC-8 | SC-8 quyền truy cập ghi "Cần xác nhận: Q1 có được xem lịch sử nạp hay không — BA"; hành động xem lịch sử ghi "Q2; Cần xác nhận: Q1". | Q1 xem lịch sử nạp ở chế độ chỉ đọc; Q2 nạp dữ liệu; mục "Nạp dữ liệu" ở thanh điều hướng trái hiển thị cho tài khoản có Q2. | D-07 |
