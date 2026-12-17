# M3. Hồ sơ xử lý

Module M3 quản lý hồ sơ theo dõi từng ngoại lệ từ lúc phát hiện đến khi đóng: chi tiết đơn (dòng gốc, công thức, bằng chứng, nguyên nhân, vai trò phụ trách), vòng đời bảy trạng thái, trường "Hãng đã phản hồi", "Còn thiếu", chứng từ khi đóng và AI giải thích – soạn nháp theo đơn (luồng L1). Module trả lời câu hỏi: khoản lệch đang được xử lý đến đâu, ai phụ trách.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md); quy ước chung tại `docs/shared/00_quy_uoc_va_danh_muc.md`.

## Tính năng thuộc module

| Mã | Tính năng | Tầng | Mức làm trong Vòng 2 |
|---|---|---|---|
| F-04 | Chi tiết đơn và vòng đời hồ sơ đến khi đóng (điểm nhấn C) | P0 | Bảy trạng thái, "Hãng đã phản hồi", "Còn thiếu", vai trò phụ trách (C5), chứng từ khi đóng (C4) |
| F-04 | Tự tính lại "còn thiếu" khi nạp sao kê mới | P1 | Nạp sao kê mới thì "còn thiếu" tính lại tự động |
| F-05 | AI giải thích và soạn nháp (L1) | P0 | Làm đủ; AI không phản hồi thì màn hình vẫn hiện số liệu của luật |
| F-17 | Đo hiệu quả thu hồi | P2 | Won't (tầm nhìn) |

## Truy vết

| Loại | Mã | Ghi chú |
|---|---|---|
| Yêu cầu nghiệp vụ | BR-05, BR-15, BR-16, BR-17 | BR-05 chi tiết đơn; BR-15 hành động, vai trò phụ trách, đường duyệt, bằng chứng theo bảng 22 mã; BR-16 vòng đời; BR-17 AI giải thích và soạn nháp |
| Yêu cầu liên quan | BR-11, BR-18, BR-20, BR-21, BR-22, BR-31, BR-33 | BR-11 che dữ liệu người mua; BR-18 ba luồng AI; BR-20 AI không ghi; BR-21 ma trận phê duyệt; BR-22 nhật ký kiểm toán; BR-31 bảng cấu hình; BR-33 phân quyền theo vai trò |
| Use case | UC-05, UC-07, UC-09 | UC-05 điều tra một đơn; UC-07 chuẩn bị đề xuất; UC-09 theo dõi đến khi đóng |
| User story | US-04, US-06, US-09 | US-04 thuộc danh sách việc (M2), dùng chung UC-05; US-06 P0; US-09 P0, P1 |
| Màn hình | SC-3 | Chi tiết đơn và hồ sơ, gồm khung AI L1 |
| Bảng cấu hình | C4, C5 | C4 chứng từ khi đóng; C5 mã nguyên nhân → vai trò phụ trách |
| Tham số | P-01, P-05, P-12, P-17 | P-01 ngày đánh giá; P-05 mức sàn; P-12 ma trận phê duyệt; P-17 khớp chuyển khoản |

## Vòng đời hồ sơ

![Vòng đời hồ sơ: bảy trạng thái, điều kiện chuyển, ví dụ ORD-00047](img/vong_doi_ho_so.png)

Bảy trạng thái theo BR-16 (v1.1) và `docs/shared/00_quy_uoc_va_danh_muc.md` mục 7. Nhãn viền xanh dương là bước hệ thống tự chuyển; nhãn viền xanh lá là bước người có quyền thực hiện. "Đang theo dõi" giữ nguyên khi còn thiếu > 0, kể cả tiền về một phần; chuyển sang "Chờ xác nhận đóng" khi còn thiếu = 0 hoặc quyết định xóa nợ đã duyệt qua ma trận phê duyệt (dòng thay đổi sổ sách). Ô "Hãng đã phản hồi" không đổi trạng thái. Không có đường tự đóng.

## Phụ thuộc với module khác

| Module | Quan hệ | Dữ liệu hoặc kết quả |
|---|---|---|
| M1 Dữ liệu | M1 cung cấp | Đơn, dòng gốc, sao kê đã nạp; nạp sao kê mới kích hoạt tính lại "còn thiếu" (P1) |
| M2 Đối soát | M2 cung cấp | Kết quả luật của đơn: phân loại, mã nguyên nhân, số cần thu/đòi, ngày tiền về dự kiến, ưu tiên, ngoại lệ `is_exception = 1` |
| M4 Phê duyệt | M4 cung cấp | Số cấp và vai trò từng cấp (tra từ C3); kết quả duyệt, từ chối, gửi; quyết định xóa nợ/hoàn tiền đã duyệt |
| M5 Tổng quan và báo cáo | M5 dùng | Trạng thái hồ sơ, "còn thiếu", danh sách việc, chỉ số thu hồi |
| M6 Kênh thu và VPBank | M6 dùng | Bên giữ tiền, hành động đề xuất làm đầu vào phương án kênh |
| N Nền tảng và kiểm soát | N cung cấp | Phiên đăng nhập, quyền Q1–Q5 và vai trò (C2), ma trận (C3), chứng từ (C4), vai trò phụ trách (C5), tham số (C6), che dữ liệu người mua, nhật ký kiểm toán, bộ quy tắc AI F-07 |

Module M3 không sở hữu API duyệt (M4) và không sở hữu API nạp dữ liệu (M1). AI chỉ đọc dữ liệu đã che; module M3 không cấp quyền ghi cho tài khoản dịch vụ AI (BR-20).

## Danh sách file

| File | Nội dung |
|---|---|
| `README.md` | Phạm vi, tính năng, truy vết, phụ thuộc, vòng đời hồ sơ |
| `01_yeu_cau_chi_tiet.md` | Bảng BR v1.1, quy tắc nghiệp vụ R-M3-xx, dữ liệu vào/ra, ca biên, giới hạn MVP |
| `02_use_case_user_story.md` | Bảng UC, luồng UC-05/UC-07/UC-09, user story US-04/US-06/US-09 kèm tiêu chí "Cho trước – Khi – Thì" |
| `03_luong_nghiep_vu.md` | Sơ đồ Mermaid luồng nghiệp vụ, đánh dấu Luật, AI, Người |
| `04_wireframe.md` | Đặc tả màn hình SC-3 |
| `05_so_do_tuan_tu.md` | Sơ đồ tuần tự Mermaid cho các luồng chính |
| `06_api.md` | Endpoint module M3, đầu vào, đầu ra, mã lỗi |
| `07_prompt.md` | Đặc tả prompt luồng L1 (giải thích và soạn nháp theo đơn) |
