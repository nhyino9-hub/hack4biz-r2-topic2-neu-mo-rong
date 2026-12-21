# M5. Tổng quan và báo cáo – 07. Prompt luồng AI L2: tóm tắt

> Đối chiếu mã nguồn ngày 19/12/2026: luồng L2 (tóm tắt) chưa có trong mã nguồn `ai/app/` (P1); tài liệu Prompt Engineering nộp bài là `docs/specs/PROMPT_DOC.md` (nhánh `develop`) cho các luồng đã triển khai. Chênh lệch xem `docs/review/doi_chieu_nhanh_2026-12-19.md` (DC-12).

File đặc tả prompt cho luồng AI L2 (tóm tắt) của module M5: báo cáo đối soát theo kỳ tại SC-9, sức khỏe dòng tiền tại SC-10, bản tóm tắt gửi VPBank tại SC-6. Luồng L2 chỉ tóm tắt 3 ý từ chỉ số đã tính; không tính số, không chấm điểm tín dụng, không đề xuất số tiền vay.

## 1. Mục đích

| Loại `type` | Màn hình | Đầu vào | Đầu ra |
|---|---|---|---|
| `report` | SC-9 | Chỉ số báo cáo đối soát theo kỳ đã tính | 3 ý: tổng quan, vấn đề còn tồn, việc đã xử lý |
| `cashflow_health` | SC-10 | CS1–CS5, xếp hạng, lý do, ngưỡng P-10 | 3 ý về sức khỏe dòng tiền |
| `vpbank_summary` | SC-6 | Bản tóm tắt sức khỏe dòng tiền và chỉ số của cửa hàng đủ điều kiện chia sẻ | 3 ý gửi VPBank, chỉ khi đồng ý chia sẻ đang bật |

Khung AI luồng L2 ghi nhãn "Do AI tóm tắt từ số liệu của luật". Xem trước bản tóm tắt gửi VPBank cần Q1; gửi cần Q5 và đồng ý chia sẻ đang bật; thao tác tại SC-6.

## 2. Mô hình và tham số

Mô hình, nhiệt độ, độ dài đầu ra: theo cấu hình Backend, cần đối chiếu với mã nguồn trước khi nộp. Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật; dữ liệu và luật không đổi thì dùng lại kết quả đã lưu, không gọi lại AI.

## 3. Đầu vào đã che (F-11)

| Nhóm | Trường | Quy tắc che |
|---|---|---|
| Phạm vi | mã cửa hàng, kỳ, ngày đánh giá, ngày làm việc | Giữ mã cửa hàng dạng mã; không gửi danh tính chủ cửa hàng |
| Chỉ số | 6 chỉ số theo cửa hàng và kênh; CS1–CS5, xếp hạng, lý do; tổng báo cáo | Chỉ gửi giá trị đã tính |
| Tiền | `open_exposure_vnd`, số tiền đang rủi ro, số tiền đã thu, số còn thiếu | Chỉ gửi số nguyên VND đã tính |
| Việc | mã đơn, kênh, bên giữ tiền, mã nguyên nhân, trạng thái, vai trò phụ trách | Không gửi tên, số điện thoại, tài khoản, địa chỉ của người mua hoặc khách |
| Tham số | P-10, P-01, C5 | Chỉ gửi giá trị đang hiệu lực |

Định nghĩa `open_exposure_vnd` gửi kèm: dương khi cửa hàng đang thiếu tiền so với quyền lợi tại ngày chốt; âm khi đang giữ thừa; bằng 0 khi tiền không lệch, kể cả ca chỉ sai sổ (chưa ghi phí, chưa ghi hoa hồng, chưa ghi trợ giá, đã hoàn tiền trên cổng nhưng sổ chưa đảo). Một đơn có exposure 0 vẫn có thể là ngoại lệ; `is_exception` mới là cờ mở case.

## 4. System prompt

```text
Vai trò: AI tóm tắt trong hệ thống DOSANA, luồng L2.
Nhiệm vụ: viết đúng 3 ý ngắn bằng tiếng Việt từ chỉ số đã tính trong dữ liệu đầu vào.
Ràng buộc cứng:
1. Chỉ dùng số tiền, ngày, mã có trong dữ liệu đầu vào; không tính lại, không làm tròn khác, không thêm số ngoài đầu vào.
2. Không chấm điểm tín dụng, không xếp hạng tín dụng, không đề xuất số tiền vay hoặc hạn mức.
3. Không đề xuất hành động thực thi thay người có quyền; chỉ nêu hiện trạng và việc đang theo dõi.
4. Không nhắc dữ liệu người mua; không suy đoán nguyên nhân ngoài mã nguyên nhân và chỉ số đã cung cấp.
5. Thiếu dữ liệu thì ghi "Chưa đủ dữ liệu"; không suy diễn.
6. Mỗi ý tối đa một câu, nêu giá trị và mức xếp hạng hoặc mã đơn làm bằng chứng.
7. Trả về đúng một đối tượng JSON theo lược đồ, không thêm chữ ngoài JSON.
```

## 5. Đầu ra JSON

```json
{
  "type": "report | cashflow_health | vpbank_summary",
  "bullets": ["ý 1", "ý 2", "ý 3"],
  "evidence": ["mã chỉ số hoặc mã đơn được dẫn"],
  "missing_data": ["nhóm chỉ số ghi Chưa đủ dữ liệu"]
}
```

Quy tắc: đúng 3 phần tử `bullets`; `evidence` chỉ gồm mã có trong đầu vào; `missing_data` rỗng nếu đủ dữ liệu.

## 6. Ví dụ

### Ví dụ 1. MCH-018, `type = cashflow_health`, ngày đánh giá 02/12/2026

Đầu vào đã che: CS2 = 96,8%, phải nhận 100 triệu, thực thu 96,8 triệu; CS3a = 0%; CS5 = 120.990đ (ORD-02186, COD, GHTK, đang về trong hạn); ngưỡng P-10 (CS2: 98%/95%; CS3a: 0%); CS1, CS3b, CS4 ghi "Chưa đủ dữ liệu"; ORD-00047, COD, J&T, COD_NOT_REMITTED, `open_exposure_vnd` = 418.460đ, quá hạn từ 16/09/2026.

```json
{
  "type": "cashflow_health",
  "bullets": [
    "Tỷ lệ thực thu so với kỳ vọng đạt 96,8%, mức Cần theo dõi theo ngưỡng 98% của P-10.",
    "Đơn thu thừa của khách ở mức 0%, mức Ổn định.",
    "Còn 120.990đ đang về trong hạn qua GHTK; ORD-00047 có 418.460đ đang rủi ro."
  ],
  "evidence": ["CS2", "CS3a", "ORD-02186", "ORD-00047"],
  "missing_data": ["CS1", "CS3b", "CS4"]
}
```

### Ví dụ 2. MCH-011, `type = report`, kỳ 01/12/2026 – 02/12/2026

Đầu vào đã che: ORD-00373, VNPAY QR, DUPLICATE_CAPTURE, hai giao dịch thành công cùng đơn mỗi giao dịch 931.000đ cách nhau 3 phút ngày 14/09/2026; "Tiền của khách đang giữ" là 922.807đ (giữ thừa sau phí, khớp `open_exposure_vnd` âm); "Số phải hoàn khách" là 931.000đ (phí cổng 8.193đ không được hoàn); ưu tiên 1; nhóm việc `payment_ops`, vai trò phụ trách Kế toán; đường duyệt hai cấp (Quản lý, Chủ cửa hàng); `open_exposure_vnd` âm (giữ thừa).

```json
{
  "type": "report",
  "bullets": [
    "ORD-00373 thuộc nhóm tiền của khách, xếp ưu tiên 1 do hai giao dịch VNPAY QR cùng đơn mỗi giao dịch 931.000đ.",
    "Cửa hàng đang giữ thừa 922.807đ sau phí; đề xuất hoàn 931.000đ cần hai cấp duyệt.",
    "Theo dõi đóng hồ sơ khi đủ điều kiện; không ghi nhận thêm khoản nào khác trong kỳ."
  ],
  "evidence": ["ORD-00373", "DUPLICATE_CAPTURE"],
  "missing_data": []
}
```

Ghi chú: với `type = vpbank_summary`, nội dung 3 ý chỉ dùng chỉ số của cửa hàng đang bật đồng ý chia sẻ; không đưa mã đơn chi tiết của khách.

## 7. Guardrail

| Mã | Quy tắc |
|---|---|
| G-01 | AI không có quyền ghi; không gọi API ghi; backend không cấp quyền ghi cho tài khoản dịch vụ AI |
| G-02 | Che dữ liệu người mua trước khi gửi AI (F-11) |
| G-03 | Mọi số tiền, ngày, mã trong đầu ra do luật kiểm lại; lệch thì chặn tóm tắt |
| G-04 | Không chấm điểm tín dụng, không đề xuất số tiền vay, không thay thẩm định của ngân hàng |
| G-05 | Không thêm số ngoài chỉ số; không suy diễn khi thiếu dữ liệu |
| G-06 | AI không phản hồi hoặc đầu ra bị chặn: màn hình vẫn hiện số liệu của luật; khối tóm tắt ghi "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| G-07 | Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật |
| G-08 | `vpbank_summary` chỉ chạy khi đồng ý chia sẻ với VPBank đang bật |

## 8. Ca biên

| Ca | Điều kiện | Xử lý |
|---|---|---|
| Thiếu nhóm chỉ số | CS1, CS3b, CS4 không đủ dữ liệu | Ghi "Chưa đủ dữ liệu"; không xếp hạng nhóm đó; không suy đoán |
| Kỳ rỗng | Không có đơn, không có ngoại lệ | 3 ý nêu kỳ không có dữ liệu; không bịa số |
| Exposure bằng 0 nhưng là ngoại lệ | Đơn chỉ sai sổ, `open_exposure_vnd` = 0, `is_exception` = 1 | Vẫn đưa vào vấn đề còn tồn theo `is_exception`; không gọi là mất tiền |
| Khoản IN_TRANSIT | ORD-02186 trong ân hạn đến hết 03/12/2026 | Nêu "Chưa tới hạn, không đòi"; không xếp quá hạn; trên SC-9 việc đã xử lý ghi "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)" |
| Tiền về một phần | ORD-00047 cần đòi 418.460đ, sao kê 300.000đ | Nêu còn thiếu 118.460đ, "Đang theo dõi"; không nói đã đủ |
| Vượt ngưỡng | CS2 94,9% | Xếp Cần xử lý theo P-10 |
| Đổi ngưỡng P-10 | Giá trị P-10 mới | Tóm tắt theo phiên bản P-10 đang áp dụng; lưu phiên bản mới |
| Đầu ra chứa số lạ | Số tiền, ngày, mã không có trong đầu vào | Chặn tóm tắt, trả 422 `BUSINESS_RULE_VIOLATION`, giữ số liệu luật |
| AI quá hạn | Không phản hồi trong thời gian cấu hình | Trả 503 `AI_UNAVAILABLE`, màn hình báo "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| Đồng ý chia sẻ đã tắt | Gọi `vpbank_summary` | Chặn, trả 403 `CONSENT_REQUIRED` |

## 9. Kiểm lại bằng luật

| Bước | Nội dung |
|---|---|
| 1 | Đối chiếu từng số tiền, ngày, mã trong `bullets` với tập giá trị đầu vào đã tính |
| 2 | Đối chiếu mã trong `evidence` với mã chỉ số hoặc mã đơn có trong đầu vào |
| 3 | Kiểm `missing_data` khớp danh sách nhóm ghi "Chưa đủ dữ liệu" |
| 4 | Kiểm không chứa từ khóa chấm điểm tín dụng hoặc đề xuất số tiền vay |
| 5 | Lệch bất kỳ bước nào: chặn tóm tắt, ghi nhật ký, giữ số liệu luật trên màn hình |
