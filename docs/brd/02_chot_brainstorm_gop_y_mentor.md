# Chốt brainstorm sau góp ý mentor (16/12/2026)

Nguồn: góp ý của mentor Văn Hảo khi đọc BRD v1.0 (BR-16, BR-21, US-09, mục 10.5, sơ đồ).
Trạng thái: đang brainstorm. Phần nào đã chốt ghi rõ "Đã chốt".

## Phần 1. Phân quyền và phê duyệt (Đã chốt)

Pattern: **RBAC** (Quyền → Vai trò → Tài khoản) cộng **ma trận phê duyệt** (điều kiện → số cấp → vai trò duyệt từng cấp). Toàn bộ là dữ liệu cấu hình, không viết cứng trong code. Không thêm tính năng riêng cho từng loại shop: shop 1, 2 hay nhiều người chỉ là cách điền cấu hình khác nhau.

**Luồng xử lý (cố định):** AI lập nháp → người duyệt (1 hoặc nhiều cấp) → người duyệt cấp cuối bấm gửi → theo dõi → đóng. Người có quyền Sửa nháp được sửa nháp của AI trước khi duyệt.

**Bảng 1. Quyền** (hệ thống định sẵn): Xem · Sửa nháp · Duyệt và gửi · Đóng hồ sơ · Quản trị.

**Bảng 2. Vai trò** (shop tự tạo, tích quyền, gắn tài khoản; một tài khoản có thể có nhiều vai trò). Bộ mẫu:

| Vai trò | Xem | Sửa nháp | Duyệt và gửi | Đóng | Quản trị |
|---|---|---|---|---|---|
| Kế toán | ✓ | ✓ | | | |
| Quản lý | ✓ | | ✓ | ✓ | |
| Chủ shop | ✓ | ✓ | ✓ | ✓ | ✓ |

**Bảng 3. Ma trận phê duyệt** (shop tự thêm dòng, đổi ngưỡng, đổi số cấp). Bộ mẫu:

| Điều kiện | Cấp 1 | Cấp 2 |
|---|---|---|
| Dưới 1.000.000đ | Quản lý | – |
| Từ 1.000.000đ | Quản lý | Chủ shop |
| Có sửa sổ sách | Quản lý | Chủ shop |

**Luật cứng (không cấu hình được):**
1. AI không tự gửi. Phải có người thật có tên duyệt.
2. Hai cấp duyệt của cùng một hồ sơ phải là hai người khác nhau.
3. Mọi thao tác ghi nhật ký, chỉ ghi thêm.

**Tầng:**
- P0: hệ thống đọc 3 bảng và chạy đúng; dữ liệu cấu hình điền sẵn bộ mẫu.
- P1: màn hình để shop tự sửa 3 bảng.

**Đã loại:** mời người duyệt ngoài qua link, cảnh báo thiếu người duyệt, tính năng riêng cho shop 1 người.

**Cần sửa trong BRD:** BR-21, mục 10.5 (thêm bảng vai trò và quyền, ghi luật cứng thành dòng riêng).

## Phần 2. Khi nào hồ sơ được đóng (BR-16, US-09) (Đã chốt)

Pattern: **máy trạng thái**. Trạng thái giữ như BR-16; chỉ ghi rõ điều kiện chuyển.

**Hồ sơ có thêm 2 ô thông tin:**
- **Hãng đã phản hồi**: người dùng ghi nhận; chỉ để theo dõi, không làm đổi trạng thái.
- **Còn thiếu**: hệ thống tự tính = cần thu − đã về (theo sao kê).

**Điều kiện chuyển trạng thái:**

| Từ | Sang | Điều kiện |
|---|---|---|
| Đang theo dõi | Đang theo dõi (giữ nguyên) | Còn thiếu > 0 |
| Đang theo dõi | Chờ xác nhận đóng | Còn thiếu = 0, hoặc có quyết định xử lý phần còn thiếu đã được duyệt |
| Chờ xác nhận đóng | Đã đóng | Người có quyền "Đóng hồ sơ" xác nhận, có chứng từ đính kèm |

**Ví dụ ORD-00047** (cần thu 418.460đ): hãng trả lời → còn thiếu 418.460đ, Đang theo dõi; sao kê về 300.000đ → còn thiếu 118.460đ, Đang theo dõi; về đủ → 0đ, Chờ xác nhận đóng; người có quyền Đóng xác nhận → Đã đóng. Nếu hãng từ chối phần còn lại, quyết định xóa nợ đi qua ma trận phê duyệt ở Phần 1 (dòng "có sửa sổ sách"), duyệt xong mới sang Chờ xác nhận đóng.

**Bảng 4. Chứng từ cần có khi đóng** (cấu hình, bộ mẫu):

| Cách xử lý | Chứng từ cần có |
|---|---|
| Tiền về đủ | Dòng sao kê khớp (hệ thống tự gắn) |
| Xóa nợ | Quyết định đã duyệt + phản hồi của hãng |
| Hoàn tiền cho khách | Chứng từ hoàn tiền + quyết định đã duyệt |

**Luật cứng:** hồ sơ không bao giờ tự đóng; khoản còn thiếu không biến khỏi danh sách cho đến khi đóng.

**Tầng:**
- P0: hai ô thông tin, điều kiện chuyển trạng thái, bảng 4 điền sẵn bộ mẫu.
- P1: tự cập nhật "Còn thiếu" khi nạp sao kê mới; màn hình sửa bảng 4.

**Cần sửa trong BRD:** BR-16, US-09 (tiêu chí nghiệm thu thêm ca tiền về một phần).

## Phần 3. Sơ đồ cho BRD (Đã thống nhất, việc vẽ giao cho agent khác sau khi chốt Phần 4)

BRD nộp dạng .docx (đề bài mục 8) nên vẽ thành ảnh (SVG/PNG) để chèn Word, không dùng Mermaid trần. Sơ đồ To-Be cũng là sản phẩm nộp số 3 (Business Flow Diagram: As-Is, To-Be, chỉ rõ chỗ AI làm và chỗ người duyệt).

| Sơ đồ | Loại | Đặt ở đâu |
|---|---|---|
| As-Is (8 giai đoạn, Phụ lục C đề bài; BRD mục 5.1) | Tổng quan | overview/01, mục mới trước To-Be |
| To-Be theo làn; mỗi làn là một quyền (Sửa nháp, Duyệt và gửi, Đóng hồ sơ), cộng AI, Hệ thống (bộ luật), Bên thứ ba (giả lập) | Tổng quan | overview/01 mục 3, thay sơ đồ cũ (sơ đồ cũ ghi cứng "Kế toán gửi duyệt", "trên 1 triệu thì 2 cấp") |
| Vòng đời hồ sơ (Phần 2) | Chi tiết | functions/G5_de_xuat_phe_duyet_theo_doi; overview chỉ dẫn link |
| Liên kết dữ liệu | Chi tiết | BRD v1.1 mục 9.2 (Hình 5); ảnh tại shared/img/; overview chỉ dẫn link |

Cũng sửa nhẹ overview/01 mục 1 (sơ đồ ngữ cảnh) và mục 4 (bảng người dùng) để không ghi chức danh cứng.

**Ghi chú cho người vẽ:** màu riêng cho Luật, AI, Người; nhãn trên mũi tên; mọi bước ghi nhật ký. Khóa nối thật trong dữ liệu BTC (`Hg/.../docs/reconciliation-rules.md`):
- `sales_orders.channel_order_ref` = `settlement_lines.channel_order_ref` (bỏ khoảng trắng đầu/cuối)
- `payments.provider_txn_id` = `settlement_lines.provider_txn_id`; mã phía cổng thắng khi `payments.order_id` và `provider_order_ref` lệch
- `settlement_lines.settlement_id` → `settlements`; `settlements.bank_reference` = `bank_statement.end_to_end_id`
- `cod_shipments.order_id` → `sales_orders` (tracking_no, expected_remit_date, remittance_status)
- `refunds.payment_id` → `payments`; `gl_journal`, `ar_subledger` theo `order_id`
- Tiền mặt: `cash_drawer_daily` so với tổng payment CASH cùng ngày (không có payout)

## Phần 4. Chia module (Đã chốt)

Pattern: module theo nghiệp vụ, mỗi module trả lời một câu hỏi của người dùng; phần dùng chung để ở một module nền. AI không là module riêng: tính năng AI nằm trong từng module, bên dưới dùng chung một bộ quy tắc AI (thuộc module nền).

- 6 module nghiệp vụ: M1 Dữ liệu · M2 Đối soát · M3 Hồ sơ xử lý · M4 Phê duyệt · M5 Tổng quan và báo cáo · M6 Kênh thu và VPBank.
- 1 module nền: N Nền tảng và kiểm soát (phân quyền, cấu hình, nhật ký, đồng ý, che dữ liệu, bộ quy tắc AI chung).
- M3 và M4 giữ riêng: phê duyệt là bộ máy cấu hình dùng cho cả khiếu nại lẫn quyết định xóa nợ.
- Bảng tính năng theo module: `docs/overview/02_chuc_nang_scope_uu_tien.md`.

## Phần 5. Các câu hỏi đã chốt (đồng ý toàn bộ đề xuất, 16/12)

**Phát hiện sửa Phần 1:** đề bài mục 6.4 bắt buộc người duyệt thứ hai cho hành động trên 1.000.000đ hoặc sửa sổ sách. Vì vậy ma trận phê duyệt có **2 tầng**: *mức sàn* do ngân hàng đặt (shop không sửa được) và *mức của shop* (chỉ được chặt hơn mức sàn: hạ ngưỡng, thêm cấp).

| # | Chủ đề | Đã chốt |
|---|---|---|
| A1 | Cấu hình duyệt | 2 tầng như trên |
| A2 | Dự báo | P0: mỗi đơn có số tiền ròng và ngày tiền về dự kiến (F-02a), đúng định nghĩa Forecast của đề bài 6.2. P1: lịch tiền về theo ngày, tuần (F-23). P2: dự báo nhiều kỳ (F-15) |
| A3 | Chỉ số tổng quan | Đủ 6 chỉ số đề bài 6.2: tỷ lệ khớp, khấu trừ và phí hiệu dụng, tốc độ tiền về, chênh lệch chưa xử lý, open exposure, tuổi nợ; theo shop và theo kênh; tách tiền không phải bán hàng |
| A4 | Người chịu trách nhiệm từng ngoại lệ | Bảng cấu hình "mã nguyên nhân → vai trò phụ trách", khởi tạo từ `root_causes.default_owner` |
| A5 | VPBank alternative với COD và sàn | COD: gợi ý thu trước bằng MerchantQR hoặc EcomPay cho đơn web để giảm COD. Sàn: ghi trung thực "sàn tự thu tiền, VPBank không thay được". Phí chưa công khai ghi "cần VPBank xác nhận". Không áp dụng cho hành động cấp đơn |
| A6 | RM | P1, làm nhẹ: vai trò "RM" trong RBAC, chỉ xem, chỉ thấy shop đã bật đồng ý; dùng lại màn M5, M6 |
| B1 | Module | 6 nghiệp vụ + 1 nền; M3, M4 riêng |
| B2 | Báo cáo theo kỳ F-21 | P0 |
| B3 | Theo dõi theo ngày đánh giá F-12 | P1, 2 mốc T2, T3; nạp sao kê bổ sung là phần cắt đầu tiên |
| B4 | Vay vốn, thấu chi F-18 | P2, chỉ slide; không chấm tín dụng, không đề xuất số tiền vay |
| B5 | Tiền mặt | Chỉ hiện chênh két theo ngày, nhãn "chưa đối soát" |
| C1 | Bảng cấu hình | 6 bảng: quyền · vai trò · ma trận phê duyệt 2 tầng · chứng từ khi đóng · mã nguyên nhân → vai trò phụ trách · tham số (dung sai, ngưỡng chỉ số, hạn tiền về). P0 đọc từ cấu hình (bộ mẫu), P1 có màn hình sửa |
| C2 | Chỉ số thu thừa của khách (CS3a) | Giữ nghiêm 0% (tiền của khách xử lý trước); ngưỡng nằm trong bảng tham số |
| C3 | Quyết định "chờ" với khoản còn trong hạn | 1 người có quyền Duyệt xác nhận, không cần cấp 2 |
| D1 | Ca demo 4 ORD-01646 (hộ, 2.532.000đ) | Giữ, dùng để thể hiện phân quyền: hộ 1 người thì hồ sơ dừng ở "chờ người duyệt thứ hai" |
| D2 | Tiêu chí nghiệm thu | Viết "Cho trước – Khi – Thì" cho từng tính năng P0 |
| D3 | File mẫu F-01 | Chốt 1 định dạng CSV mẫu và quy tắc xử lý dòng lỗi, thiếu, trùng |

## Việc tiếp theo

1. Đồng bộ BRD: BR-16, US-09 (tiền về một phần), BR-21 và mục 10.5 (RBAC, ma trận 2 tầng, luật cứng), thêm bảng cấu hình vào mục quy tắc và tham số.
2. Vẽ sơ đồ (Phần 3).
3. ~~Đổi tên thư mục `functions/G1..G9`~~: đã làm 16/12, thư mục mới M1–M6 và N.
