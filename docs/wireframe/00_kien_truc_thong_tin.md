# Kiến trúc thông tin của ứng dụng DOSANA

## 1. Phạm vi

Tài liệu mô tả kiến trúc thông tin của ứng dụng DOSANA ở trạng thái chốt ngày 19/12/2026: các màn hình, nhóm màn hình theo mục tiêu người dùng, đường đi giữa các màn hình và ba hành trình chính. Tài liệu dành cho người chưa xem wireframe; mã màn hình SC-0 đến SC-14 giữ theo `wireframe_tong_hop.md`, SC-7 không dùng từ v1.1. Thay đổi ngày 19/12/2026 theo góp ý mentor ngày 17/12/2026 ghi ở mục 6; các file đặc tả module đang cập nhật song song, tài liệu này mô tả trạng thái mới.

## 2. Sơ đồ tư duy theo mục tiêu người dùng

```mermaid
mindmap
  root((DOSANA))
    Xử lý hằng ngày
      Việc cần xử lý SC-2
      Chi tiết đơn và hồ sơ SC-3
      Hàng chờ duyệt SC-4
      Chuông cảnh báo AL-00 đến AL-04
    Nắm tình hình tiền
      Tổng quan cửa hàng SC-1
      Báo cáo đối soát theo kỳ SC-9
      Sức khỏe dòng tiền SC-10
      Lịch tiền về SC-11
    Kênh thu và VPBank
      Kênh thu và phương án VPBank SC-5
      Đồng ý và chia sẻ SC-6
    Dữ liệu
      Nạp dữ liệu SC-8
      Chạy hằng ngày
    Quản trị và kiểm soát
      Quản trị vai trò và tài khoản SC-12
      Quản trị cấu hình SC-13
      Nhật ký kiểm toán SC-14
    Đăng nhập
      Đăng nhập và chọn cửa hàng SC-0
```

Trang đầu sau đăng nhập là Việc cần xử lý (SC-2). Tổng quan cửa hàng (SC-1) vẫn có, mở từ thanh điều hướng trái.

## 3. Bản đồ điều hướng

Quy ước: cạnh nét liền là hành động; cạnh nét đứt là vào màn hình qua thanh điều hướng trái. Chuông cảnh báo và nút [Chạy hằng ngày] nằm trên thanh trên chung, có ở mọi màn hình sau đăng nhập.

```mermaid
flowchart LR
  SC0["SC-0 Đăng nhập và chọn cửa hàng"]
  SC1["SC-1 Tổng quan cửa hàng"]
  SC2["SC-2 Việc cần xử lý"]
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

  SC0 -->|"Đăng nhập, vào cửa hàng"| SC2
  BELL -->|"Bấm cảnh báo AL-00 đến AL-04"| SC3
  SC2 -->|"Mở ngoại lệ"| SC3
  SC3 -->|"Chuyển Chờ duyệt"| SC4
  SC2 -.->|"Thanh điều hướng trái"| SC1
  SC2 -.->|"Thanh điều hướng trái"| SC5
  SC2 -.->|"Thanh điều hướng trái"| SC6
  SC2 -.->|"Thanh điều hướng trái"| SC8
  SC2 -.->|"Thanh điều hướng trái"| SC9
  SC2 -.->|"Thanh điều hướng trái"| SC10
  SC2 -.->|"Thanh điều hướng trái"| SC11
  SC2 -.->|"Thanh điều hướng trái"| SC12
  SC2 -.->|"Thanh điều hướng trái"| SC13
  SC2 -.->|"Thanh điều hướng trái"| SC14
```

Ghi chú:

1. SC-0 đứng ngoài khung chung vì chưa có phiên; đăng nhập xong vào thẳng SC-2.
2. Chuông cảnh báo hiển thị cảnh báo AL-00 đến AL-04 của F-28 "Chạy tự động hằng ngày và cảnh báo"; bấm một cảnh báo mở SC-3 của hồ sơ.
3. Nút [Chạy hằng ngày] trên thanh trên chung dành cho người có Q2; MVP dùng bộ kết nối mô phỏng và đồng hồ mô phỏng.
4. SC-1, SC-5, SC-6, SC-8, SC-9, SC-10, SC-11, SC-12, SC-13, SC-14 mở qua thanh điều hướng trái; mục "Nạp dữ liệu" chỉ hiện với tài khoản có Q2.

## 4. Danh mục màn hình

| Mã | Tên | Nhóm | Vai trò dùng | Mục đích | Thao tác chính | Tầng | Ảnh |
|---|---|---|---|---|---|---|---|
| SC-0 | Đăng nhập và chọn cửa hàng | Đăng nhập | Mọi tài khoản; RM chọn cửa hàng được phân công | Xác thực người dùng và lấy phạm vi cửa hàng theo phiên. | Đăng nhập; chọn cửa hàng (RM). | P0 | [SC-0.png](html/img/SC-0.png) |
| SC-1 | Tổng quan cửa hàng | Nắm tình hình tiền | Q1 xem; RM chỉ xem | Sáu chỉ số, bản đồ tiền theo bên giữ và danh sách việc của cửa hàng. | Xem chỉ số, bản đồ tiền; lọc danh sách việc; mở SC-3; [Nạp dữ liệu] cho Q2 mở SC-8. | P0 | [SC-1.png](html/img/SC-1.png) |
| SC-2 | Việc cần xử lý | Xử lý hằng ngày | Q1 xem; Q2 chạy lại đối soát | Trang đầu sau đăng nhập: danh sách ngoại lệ sắp theo ưu tiên, mỗi dòng có kết luận một dòng của AI và người phụ trách, khối cảnh báo ở đầu trang. | Xem khối cảnh báo; lọc; mở SC-3; chạy lại đối soát (Q2). | P0 | [SC-2.png](html/img/SC-2.png) |
| SC-3 | Chi tiết đơn và hồ sơ | Xử lý hằng ngày | Q1 xem; Q2 sửa nháp, ghi nhận "Hãng đã phản hồi"; Q3 duyệt, từ chối, gửi, xác nhận "chờ"; Q4 xác nhận đóng | Khối AI "Kết luận và đề xuất" ở đầu hồ sơ; khối tiền, công thức, dòng gốc, bằng chứng, lịch sử ở dưới. | AI L1 tự chạy khi mở hồ sơ; [Duyệt] [Từ chối] [Gửi] theo quyền; sửa nháp (Q2); xác nhận "chờ" (Q3); xác nhận đóng (Q4). | P0 (P1: tính lại "còn thiếu" khi nạp sao kê mới) | [SC-3.png](html/img/SC-3.png), [SC-3b.png](html/img/SC-3b.png) |
| SC-4 | Hàng chờ duyệt | Xử lý hằng ngày | Q1 xem; Q3 duyệt, từ chối, gửi | Hồ sơ đang chờ duyệt theo cấp, số cấp yêu cầu và vai trò từng cấp. | Duyệt cấp hiện tại; từ chối kèm lý do; gửi khi đủ cấp. | P0 | [SC-4.png](html/img/SC-4.png) |
| SC-5 | Kênh thu và phương án VPBank | Kênh thu và VPBank | Q1 xem, hỏi AI L3; RM chỉ xem | Điểm từng kênh thu, kết luận giữ, đổi, thêm, bỏ và phương án dịch vụ VPBank khi đủ điều kiện. | Xem điểm kênh, bảy tiêu chí, phương án VPBank; hỏi AI L3; mở liên kết bản tóm tắt tại SC-6. | P0 | [SC-5.png](html/img/SC-5.png) |
| SC-6 | Đồng ý và chia sẻ | Kênh thu và VPBank | Q5 bật, thu hồi đồng ý, gửi; Q1 xem trạng thái, lịch sử, xem trước | Một màn hình ở lần dùng đầu: mục đích bắt buộc để vận hành và các mục đích tùy chọn (kết nối dữ liệu sàn/COD; chia sẻ bản tóm tắt với VPBank; dùng doanh thu đã xác minh cho tín dụng) mặc định chưa chọn. | Chọn từng mục đích; [Đồng ý tất cả] vẫn lưu theo từng mục đích, rút lại được; xem trước, gửi mô phỏng (P1). | P0 (đồng ý); P1 (xem trước, gửi bản tóm tắt) | [SC-6.png](html/img/SC-6.png) |
| SC-7 | Không dùng từ v1.1 | – | – | – | – | – | – |
| SC-8 | Nạp dữ liệu | Dữ liệu | Q2 nạp dữ liệu; Q1 xem lịch sử nạp | Nạp tệp CSV theo bảng, báo dòng hợp lệ, lỗi, thiếu, trùng, không cộng đúp khi nạp lại. | Chọn bảng, tệp, chế độ kiểm tra trước hoặc nạp ngay; tải tệp mẫu; xem lịch sử nạp. | P0 | [SC-8.png](html/img/SC-8.png) |
| SC-9 | Báo cáo đối soát theo kỳ | Nắm tình hình tiền | Q1 xem | Báo cáo theo kỳ gồm tổng quan, vấn đề còn tồn, việc đã xử lý và tóm tắt AI 3 ý. | Chọn kỳ; xem báo cáo; tạo lại tóm tắt AI (L2). | P0 | [SC-9.png](html/img/SC-9.png) |
| SC-10 | Sức khỏe dòng tiền | Nắm tình hình tiền | Q1 xem; RM chỉ xem | Năm chỉ số CS1–CS5, xếp hạng và lý do, tóm tắt AI. | Xem CS1–CS5; tạo lại tóm tắt AI (L2); mở liên kết bản tóm tắt tại SC-6. | P1 | [SC-10.png](html/img/SC-10.png) |
| SC-11 | Lịch tiền về | Nắm tình hình tiền | Q1 xem | Lịch khoản tiền về dự kiến theo ngày hoặc tuần, tách riêng đơn quá hạn. | Chuyển ngày hoặc tuần; xem khoản dự kiến và nhóm quá hạn. | P1 | [SC-11.png](html/img/SC-11.png) |
| SC-12 | Quản trị vai trò và tài khoản | Quản trị và kiểm soát | Q5 | Tạo, sửa vai trò cửa hàng từ Q1–Q5 và gán vai trò cho tài khoản. | Thêm, sửa vai trò; gán, gỡ vai trò tài khoản. | P1 | [SC-12.png](html/img/SC-12.png) |
| SC-13 | Quản trị cấu hình | Quản trị và kiểm soát | Q5; mức sàn chỉ đọc với mọi tài khoản | Sửa cấu hình C3–C6 trong giới hạn mức sàn, kiểm hợp lệ trước khi lưu, ghi phiên bản. | Chọn thẻ C3–C6; sửa; lưu; xem khối mức sàn chỉ đọc. | P1 | [SC-13.png](html/img/SC-13.png) |
| SC-14 | Nhật ký kiểm toán | Quản trị và kiểm soát | Tuân thủ; người có Q1 | Tra cứu nhật ký kiểm toán chỉ ghi thêm: tài khoản, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình. | Lọc theo hồ sơ, tài khoản, thời gian, hành động; xem chi tiết bản ghi; không sửa, không xóa. | P0 | [SC-14.png](html/img/SC-14.png) |

Ghi chú: ảnh chụp trong `html/img/` đã chụp lại ngày 19/12/2026 theo bản HTML mới (SC-2, SC-3, SC-6 theo luồng mới; mọi màn hình sau đăng nhập có chuông cảnh báo và nút [Chạy hằng ngày]). SC-3b là ảnh trạng thái khoản IN_TRANSIT còn trong hạn (ORD-02186).

## 5. Ba hành trình chính

### 5.1. Hành trình (a): xem cảnh báo và xử lý một ngoại lệ ≤ 1.000.000đ

Ví dụ: ORD-00047, MCH-018, 418.460đ, 1 người duyệt.

1. **SC-0** — Đăng nhập tài khoản cửa hàng; phiên mở cửa hàng MCH-018; hệ thống vào trang đầu SC-2.
2. **SC-2** — Mở "Việc cần xử lý": khối cảnh báo ở đầu trang; chuông cảnh báo trên thanh trên chung hiển thị cảnh báo AL-00 đến AL-04; danh sách ngoại lệ sắp theo ưu tiên; dòng ORD-00047 (COD_NOT_REMITTED, 418.460đ, hạn 15/09/2026, Quá hạn) có kết luận một dòng của AI và người phụ trách.
3. **Chuông cảnh báo → SC-3** — Bấm một cảnh báo mở SC-3 của hồ sơ; hoặc bấm dòng ORD-00047 tại SC-2.
4. **SC-3** — Khối AI "Kết luận và đề xuất" ở đầu tự hiện do AI L1 chạy ngay khi mở hồ sơ: kết luận, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách có tên (Kế toán), mức ưu tiên, nháp. Không có bước bấm "giải thích và soạn nháp". Dưới khối AI: khối tiền (cần thu 418.460đ, sao kê 300.000đ, còn thiếu 118.460đ), công thức, dòng gốc, bằng chứng, lịch sử.
5. **SC-3** — Kiểm đường duyệt: 418.460đ ≤ 1.000.000đ và không đổi sổ nên cần 1 người duyệt có tên (Quản lý, Q3); không có bước bắt buộc người có Q2 lưu nháp.
6. **SC-3** — Người có Q3 bấm [Duyệt]; hồ sơ đủ cấp 1/1, chuyển Đã duyệt.
7. **SC-4** — Hàng chờ duyệt hiển thị ORD-00047 1/1, Quản lý, 418.460đ, Đã duyệt; người có Q3 là người duyệt cấp cuối bấm [Gửi]; hồ sơ chuyển Đã gửi rồi Đang theo dõi và rời hàng chờ.
8. **SC-2** — Dòng ORD-00047 hiển thị trạng thái hồ sơ Đang theo dõi. Tổng: 2 thao tác (duyệt, gửi), 1 người; AI không duyệt, không gửi.

### 5.2. Hành trình (b): duyệt hoàn tiền cho khách 931.000đ cần 2 cấp

Ví dụ: ORD-00373, MCH-011, DUPLICATE_CAPTURE, hai giao dịch 931.000đ; cấp 1 Quản lý, cấp 2 Chủ cửa hàng.

1. **SC-0** — Đăng nhập và chọn cửa hàng MCH-011.
2. **SC-2** — Mở "Việc cần xử lý": dòng ORD-00373 (DUPLICATE_CAPTURE, 931.000đ) có kết luận một dòng của AI và người phụ trách; bấm mở SC-3.
3. **SC-3** — Khối AI "Kết luận và đề xuất" tự hiện: kết luận hai giao dịch 931.000đ trùng; hành động đề xuất hoàn tiền cho khách 931.000đ; người phụ trách; mức ưu tiên; nháp. Khối tiền ở dưới: tiền của khách đang giữ 922.807đ, số phải hoàn khách 931.000đ.
4. **SC-3** — Luật xác định cần 2 người duyệt có tên: 931.000đ không vượt 1.000.000đ nhưng hoàn tiền làm đổi sổ sách nên cần 2 cấp (cấp 1 Quản lý, cấp 2 Chủ cửa hàng).
5. **SC-3** — Người có Q3 là Quản lý bấm [Duyệt] cấp 1; hồ sơ chuyển Chờ duyệt cấp 2 và vào SC-4.
6. **SC-4** — Hàng chờ duyệt hiển thị ORD-00373 2/2, Chủ cửa hàng, 931.000đ, Chờ duyệt cấp 2; cấp 1 Quản lý đã duyệt.
7. **SC-4** — Chủ cửa hàng (Q3, tài khoản khác tài khoản đã duyệt cấp 1) bấm [Duyệt cấp 2]; đủ 2 cấp, hồ sơ chuyển Đã duyệt.
8. **SC-4** — Chủ cửa hàng là người duyệt cấp cuối bấm [Gửi]; hồ sơ chuyển Đã gửi. AI không duyệt, không gửi.

### 5.3. Hành trình (c): đơn đang về trong hạn, không cần hành động, chuyển quá hạn và sinh cảnh báo

Ví dụ: ORD-02186, MCH-018, GHTK, IN_TRANSIT, 120.990đ; ngày đánh giá 02/12/2026, hạn 03/12/2026.

1. **SC-0** — Đăng nhập và chọn cửa hàng MCH-018.
2. **SC-2** — Mở "Việc cần xử lý": dòng ORD-02186 ghi "Trong hạn – Chưa tới hạn, không đòi"; không có thao tác khiếu nại; ngày đánh giá 02/12/2026.
3. **SC-3** — Mở ORD-02186: khối AI "Kết luận và đề xuất" ghi khoản đang về trong hạn, không cần hành động, không mở hồ sơ; khối tiền: dự kiến 02/12/2026, hạn 03/12/2026. Người có Q3 có thể xác nhận "chờ" kèm ngày kiểm lại tại SC-3, không qua SC-4, không tính cấp.
4. **SC-11** — Lịch tiền về: ORD-02186 dự kiến 02/12/2026, hạn 03/12/2026, Trong hạn; không thuộc nhóm quá hạn.
5. **SC-2, thanh trên chung** — Người có Q2 bấm [Chạy hằng ngày]; MVP chạy trên bộ kết nối mô phỏng với đồng hồ mô phỏng ở ngày 04/12/2026.
6. **Chuông cảnh báo** — Luật đối soát lại tại 04/12/2026; ORD-02186 chuyển quá hạn; chuông trên thanh trên chung hiện cảnh báo mới thuộc AL-00 đến AL-04.
7. **SC-3** — Bấm cảnh báo mở SC-3 của ORD-02186: ngày đánh giá 04/12/2026, trạng thái Quá hạn, quá hạn từ 04/12/2026; khối AI "Kết luận và đề xuất" nêu việc cần làm.
8. **SC-2** — ORD-02186 vào diện cần xử lý, sắp theo ưu tiên cùng ORD-00047; **SC-11** chuyển ORD-02186 sang nhóm quá hạn.
9. **SC-14** — Nhật ký ghi lần chạy hằng ngày và cảnh báo đã sinh (nếu mở Nhật ký kiểm toán).

## 6. Thay đổi so với wireframe v1.1

| Màn hình | Trước | Sau | Lý do |
|---|---|---|---|
| SC-0 → SC-2, SC-1 | Sau đăng nhập vào SC-1 Tổng quan; SC-2 tên "Danh sách đơn lệch". | Trang đầu sau đăng nhập là SC-2 "Việc cần xử lý"; SC-1 mở từ thanh điều hướng trái. | Người dùng mở ứng dụng để xử lý việc; tổng quan là màn hình tra cứu. |
| SC-2 | Bảng đơn lệch sắp theo thứ tự QT; không có khối cảnh báo; không có kết luận AI. | Danh sách ngoại lệ sắp theo ưu tiên; mỗi dòng có kết luận một dòng của AI và người phụ trách; khối cảnh báo ở đầu trang. | Đưa việc cần làm lên trang đầu, xếp theo ưu tiên để quyết định nhanh. |
| Thanh trên chung (mọi màn hình sau đăng nhập) | Không có chuông cảnh báo; không có nút chạy hằng ngày. | Chuông cảnh báo hiển thị cảnh báo AL-00 đến AL-04 của F-28; bấm cảnh báo mở SC-3 của hồ sơ; nút [Chạy hằng ngày] cho người có Q2. | Cảnh báo đến từ chạy tự động hằng ngày; người dùng thấy cảnh báo ở mọi màn hình. |
| SC-3, khối AI | Khung AI L1 giải thích và soạn nháp phải bấm nút mới chạy; khối tiền, công thức, dòng gốc, bằng chứng ở trên; khung AI ở dưới. | Khối AI "Kết luận và đề xuất" ở đầu: kết luận, nguyên nhân dễ hiểu, hành động đề xuất, người phụ trách, mức ưu tiên, nháp, nút [Duyệt] [Từ chối] [Gửi] theo quyền; khối tiền, công thức, dòng gốc, bằng chứng, lịch sử ở dưới. | Người duyệt đọc kết luận trước, kiểm chứng số liệu khi cần. |
| SC-3, luồng AI L1 | Bấm Giải thích, Soạn nháp mới có đầu ra AI; hồ sơ gán nhóm việc và vai trò phụ trách, chưa có tên người. | AI L1 tự chạy ngay khi hồ sơ mở, không còn bước bấm "giải thích và soạn nháp"; hồ sơ tự gán người phụ trách có tên. | Bỏ thao tác chờ; mỗi hồ sơ có người chịu trách nhiệm cụ thể. |
| SC-3, SC-4, duyệt và gửi | Người có Q2 xem và lưu nháp bắt buộc; người có Q3 duyệt; người duyệt cấp cuối gửi: 4 thao tác, 2 người. | Bỏ bước bắt buộc Q2 lưu nháp; hồ sơ ≤ 1.000.000đ và không đổi sổ cần 1 người duyệt có tên; trên 1.000.000đ hoặc đổi sổ (hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có) cần 2 người duyệt có tên; người có Q3 duyệt và gửi: 2 thao tác, 1 người; AI không duyệt, không tự gửi. | Đề bài mục 6.4; giảm thao tác, giữ 2 cấp cho giá trị lớn và đổi sổ. |
| SC-6 | Chỉ có MĐ1, MĐ2 bật tắt riêng, mặc định tắt; chưa có mục đích bắt buộc và nút [Đồng ý tất cả]. | Một màn hình ở lần dùng đầu: mục đích bắt buộc để vận hành và các mục đích tùy chọn (kết nối dữ liệu sàn/COD; chia sẻ bản tóm tắt với VPBank; dùng doanh thu đã xác minh cho tín dụng) mặc định chưa chọn; [Đồng ý tất cả] bật toàn bộ nhưng vẫn lưu theo từng mục đích, rút lại được; dịch vụ chính không phụ thuộc mục đích tùy chọn; kiểm tra lại đồng ý tại thời điểm dùng cho tín dụng. | Tách mục đích bắt buộc khỏi tùy chọn; đồng ý một lần, vẫn rút lại theo từng mục đích. |

Ghi chú: ảnh chụp trong `docs/wireframe/html/img/` đã cập nhật ngày 19/12/2026.

## 7. Màn hình trong mã nguồn (đối chiếu 19/12/2026)

| SC | Màn hình code | Nhánh | Ghi chú |
|---|---|---|---|
| SC-0 | Chưa có màn hình đăng nhập; tài khoản demo qua `GET /api/demo-actors` | `feat/p0-write-api-contract` (hợp đồng) | MVP dùng tài khoản demo |
| SC-1 | `Overview.tsx`; `Dashboard.tsx` trùng một phần | `feat/ui-screens-r2`; `develop` | Overview là SC-1; Dashboard gộp hoặc làm trang chi tiết kênh (P1) |
| SC-2 | `Home.tsx` "Việc cần làm"; `Orders.tsx` | `develop` | Trang đầu sau đăng nhập |
| SC-3 | `OrderDetail.tsx`, `AiAssist.tsx` | `develop` | AI còn chạy bằng nút; cần tự chạy (DEV-04) |
| SC-4 | `ApprovalQueue.tsx` | `feat/ui-screens-r2` | Thiếu nút Gửi (DEV-03) |
| SC-5 | `ChannelAdvice.tsx`, `VpbankSuggestion.tsx` | `feat/ui-screens-r2` | |
| SC-6 | `AuditConsent.tsx` (phần đồng ý) | `develop` | Màn hình đồng ý một lần (DEV-13, nếu kịp) |
| SC-8 | `ImportData.tsx` | `develop` | Nút gửi tệp khóa (P1 theo kế hoạch dev) |
| SC-9 | `PeriodReport.tsx` | `develop` | Chọn kỳ khóa (P1 theo kế hoạch dev) |
| SC-10 | `CashflowHealth.tsx` | `develop`; `feat/ui-screens-r2` | |
| SC-11 | Chưa có | — | P1 |
| SC-12, SC-13 | Chưa có | — | P1 |
| SC-14 | `AuditConsent.tsx` (phần nhật ký) | `develop` | |
| Góc nhìn RM | `RmView.tsx` | `feat/ui-screens-r2` | Chấp nhận màn hình riêng chỉ xem cho RM (DC-13) |
| Chuông cảnh báo, [Chạy hằng ngày] | Chưa có | — | F-28 (DEV-09) |

Nguồn: `docs/wireframe/wireframe_tong_hop.md` (bản v1.1); thay đổi chốt ngày 19/12/2026 theo góp ý mentor ngày 17/12/2026; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md`.
