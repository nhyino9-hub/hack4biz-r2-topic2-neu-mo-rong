# Bức tranh tổng thể hệ thống

Tài liệu mô tả DOSANA ở mức logic: người dùng, nguồn dữ liệu, các lớp, quy trình As-Is và To-Be. Nội dung dựng từ BRD mục 4, 5, 8.1, 9.5, 10.4, 10.5 và các quyết định ngày 16/12 (`docs/brd/02_chot_brainstorm_gop_y_mentor.md`); công nghệ, cơ sở dữ liệu và triển khai do nhóm kỹ thuật quyết định. Sơ đồ là ảnh PNG độ phân giải 2x để chèn BRD và slide; bản SVG cùng tên nằm trong `img/`.

Quy ước màu dùng chung cho mọi sơ đồ:

| Màu viền | Ý nghĩa |
|---|---|
| Xanh dương | Hệ thống, bộ luật |
| Tím | AI (không có quyền ghi) |
| Xanh lá | Người, thao tác theo quyền của vai trò |
| Xám, nét đứt | Bên thứ ba (giả lập ở Vòng 2) |
| Đỏ | Điểm đau (As-Is), cảnh báo |
| Nhãn cam "P1" | Phần làm ở tầng P1 |

## 1. Sơ đồ ngữ cảnh: ai dùng, dữ liệu từ đâu, gửi đi đâu

![Sơ đồ ngữ cảnh DOSANA: vai trò người dùng, nguồn dữ liệu, bên thứ ba, tài liệu VPBank](img/01_ngu_canh.png)

Vai trò của cửa hàng là dữ liệu cấu hình: bộ mẫu gồm Chủ cửa hàng, Kế toán, Quản lý; cửa hàng tự tạo vai trò và gán quyền Q1–Q5 (`docs/shared/00_quy_uoc_va_danh_muc.md` mục 5). Vai trò phía ngân hàng (RM, Tuân thủ) định sẵn, chỉ xem. Yêu cầu tới bên thứ ba chỉ được gửi sau khi duyệt đủ cấp; bản tóm tắt chỉ tới RM khi cửa hàng bật đồng ý (P1).

## 2. Các lớp logic và ranh giới AI

![Các lớp logic: giao diện, backend kiểm soát, bộ luật đối soát, AI không có quyền ghi](img/02_cac_lop.png)

Backend (module nền N) kiểm quyền ở mọi API ghi, tra ma trận phê duyệt, ghi đồng ý và nhật ký. AI chỉ nhận dữ liệu đã che qua API đọc, tra kho tài liệu VPBank và trả nháp về bộ luật để kiểm số; sơ đồ không có đường ghi từ AI vào dữ liệu.

Quy tắc ranh giới: luật quyết định mọi con số; AI chỉ giải thích, soạn nháp, tóm tắt; Backend không cấp cho AI quyền gọi API ghi (BR-18, BR-20). AI lỗi thì màn hình vẫn hiện số liệu của luật.

## 3. Quy trình As-Is: 8 giai đoạn hiện tại

![Quy trình As-Is 8 giai đoạn: người làm, công cụ thủ công, điểm đau theo mã ND](img/03_as_is.png)

Tám giai đoạn theo Phụ lục C của đề bài và BRD mục 5.1; mã ND theo BRD mục 2.4. MVP phủ giai đoạn 3–7 (dải nền xám); giai đoạn 1–2 cung cấp dữ liệu; giai đoạn 8 thuộc lộ trình.

## 4. Quy trình To-Be: luật, AI và người duyệt

![Quy trình To-Be theo làn quyền: Sửa nháp, Duyệt và gửi, Đóng hồ sơ, AI, bộ luật, bên thứ ba](img/04_to_be.png)

Sơ đồ này là sản phẩm nộp số 3 (Business Flow Diagram). Mỗi làn người là một quyền, không phải chức danh: vai trò nào có quyền thì thực hiện bước trong làn đó. AI hành động ở một bước duy nhất (giải thích, soạn nháp); con người phê duyệt ở làn Duyệt và gửi và làn Đóng hồ sơ.

Các điểm đọc trên sơ đồ:

1. Khoản còn trong hạn (IN_TRANSIT): một người có quyền Duyệt và gửi xác nhận "chờ", hẹn ngày kiểm lại, không đòi (BR-19).
2. Khoản quá hạn: luật mở hồ sơ, xếp tiền của khách lên trước (QT-01), gán vai trò phụ trách theo bảng C5.
3. Luật kiểm lại số tiền, ngày, mã trong nháp và tra ma trận phê duyệt hai tầng ra số cấp. Mức sàn (P-05): hành động trên 1.000.000đ hoặc thay đổi sổ sách cần 2 cấp; mức của cửa hàng chỉ được chặt hơn.
4. Người duyệt cấp cuối bấm gửi. Luật theo dõi "còn thiếu" đến khi bằng 0 hoặc có quyết định xử lý đã duyệt; người có quyền Đóng hồ sơ xác nhận đóng kèm chứng từ (bảng C4).
5. Mọi bước ghi nhật ký kiểm toán, chỉ ghi thêm. Hồ sơ không bao giờ tự đóng.

## 5. Nhánh To-Be: kênh thu và phương án VPBank (M6)

![Nhánh khuyến nghị kênh thu và phương án VPBank, phần P1 gồm bản tóm tắt và góc nhìn RM](img/05_to_be_kenh_vpbank.png)

Luật chấm điểm kênh và chọn dịch vụ VPBank gần nhất khi đề xuất nêu dịch vụ không phải VPBank (F-24, F-06). Với COD, gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web; với sàn, ghi "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp" (BR-24). AI giải thích bằng RAG có trích nguồn; phí chưa công bố ghi "Cần VPBank xác nhận". Phần P1: bản tóm tắt gửi VPBank (F-14) và vai trò RM chỉ xem cửa hàng đã đồng ý (F-22).

## 6. Người dùng và giá trị nhận được

| Bên | Loại vai trò | Quyền (bộ mẫu) | Nhận được gì | Màn hình |
|---|---|---|---|---|
| Chủ cửa hàng | Vai trò của cửa hàng | Q1–Q5 | Biết bán được bao nhiêu so với thực nhận, tiền đang nằm ở bên nào; bật, thu hồi đồng ý | SC-1, SC-5, SC-6 |
| Kế toán | Vai trò của cửa hàng | Q1, Q2 | Nạp dữ liệu, đối soát nhanh, bằng chứng, nháp hồ sơ để sửa | SC-8, SC-2, SC-3 |
| Quản lý | Vai trò của cửa hàng | Q1, Q3, Q4 | Đủ bằng chứng để duyệt đúng cấp, gửi, đóng hồ sơ | SC-4, SC-3 |
| RM VPBank | Vai trò phía ngân hàng (P1) | Chỉ xem; chỉ cửa hàng được phân công và đang bật đồng ý | Hiểu vấn đề thu tiền của cửa hàng, gợi ý dịch vụ có nguồn | SC-1, SC-5, SC-10 chế độ chỉ xem |
| Tuân thủ | Vai trò phía ngân hàng | Chỉ xem | Nhật ký kiểm toán, cờ tín hiệu cần rà soát | SC-14 |
| Bên thứ ba | Bên nhận (giả lập) | – | Yêu cầu chính xác, có bằng chứng | – |
| Người mua | Chủ thể dữ liệu | – | Được hoàn tiền, không lộ dữ liệu | – |

Người duyệt cấp 1, cấp 2 không phải vai trò cố định: ma trận phê duyệt (bảng C3) chỉ định vai trò được duyệt từng cấp; bộ mẫu là cấp 1 Quản lý, cấp 2 Chủ cửa hàng. Cửa hàng chỉ có một tài khoản thì hồ sơ cần 2 cấp dừng ở "Chờ duyệt cấp 2" (ORD-01646).

## 7. Phạm vi và mức ưu tiên

Xem `02_chuc_nang_scope_uu_tien.md`.

## 8. Sơ đồ chi tiết ở tài liệu khác

- Vòng đời hồ sơ (máy trạng thái, ví dụ ORD-00047): [vong_doi_ho_so.png](../functions/M3_ho_so_xu_ly/img/vong_doi_ho_so.png), mô tả tại `docs/functions/M3_ho_so_xu_ly/README.md`.
- Liên kết dữ liệu (bảng, khóa nối, thứ tự đối chiếu): [lien_ket_du_lieu.png](../shared/img/lien_ket_du_lieu.png), mô tả tại `docs/brd/BRD_DOSANA_v1.1.md` mục 9.2.
