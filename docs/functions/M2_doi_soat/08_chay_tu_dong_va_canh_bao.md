# M2. Đối soát – 08. Chạy tự động hằng ngày và cảnh báo

Tài liệu đặc tả F-28 "Chạy tự động hằng ngày và cảnh báo" (M2, P0, Must) và F-29 "Máy chủ MCP chỉ đọc để theo dõi hằng ngày" (N, P2, Won't trong MVP, lộ trình). Nội dung gồm phạm vi, luồng, quy tắc cảnh báo AL-00 đến AL-04, bản tin hằng ngày, dữ liệu cảnh báo, quyền, API và tiêu chí chấp nhận. F-29 chỉ nêu ở mục 11, không thuộc MVP.

## 1. Phạm vi

F-28 gom một lần chạy hằng ngày theo ngày đánh giá: kéo dữ liệu qua bộ kết nối mô phỏng, kiểm tra dữ liệu (F-01), đối soát (F-02a, F-02b), mở hồ sơ và gán người phụ trách (M3), chạy AI L1 (M3), đánh giá quy tắc cảnh báo, lưu cảnh báo, cập nhật chuông trên thanh trên chung và tạo bản tin hằng ngày. Cảnh báo chỉ là thông báo đọc, không thay thế quy trình duyệt, gửi, đóng hồ sơ. F-29 là máy chủ MCP chỉ đọc, thuộc lộ trình P2.

## 2. Mục tiêu và nguồn yêu cầu

| Mục tiêu | Nội dung | Căn cứ |
|---|---|---|
| MT-28-01 | Mỗi ngày đánh giá có một lần chạy thống nhất: kéo dữ liệu, phân tích, sinh cảnh báo và bản tin | Góp ý mentor 17/12/2026; BR-10 |
| MT-28-02 | Cảnh báo xuất hiện ngay khi luật phát hiện vấn đề; không chờ người dùng mở màn hình | Góp ý mentor 17/12/2026 |
| MT-28-03 | Cảnh báo dựa trên kết quả luật của F-02a, F-02b; không tự kết luận thất thoát | BR-11; đề bài mục 6.4; Phụ lục A |
| MT-28-04 | Cảnh báo, chuông và bản tin tách theo cửa hàng; dữ liệu người mua đã che | BR-33; F-11; đề bài mục 6.4 |
| MT-28-05 | F-29 cho phép trợ lý AI của chủ cửa hàng hoặc RM theo dõi hằng ngày qua MCP chỉ đọc | Góp ý mentor 17/12/2026; đề bài mục 6.4 |

| Nguồn | Nội dung | Ảnh hưởng đến đặc tả |
|---|---|---|
| Góp ý mentor 17/12/2026 | "hằng ngày hệ thống tự kéo dữ liệu từ các nguồn và tự phân tích; nếu thấy vấn đề thì cảnh báo ngay; ngoài API, nếu có thể thì viết MCP để tự động theo dõi hằng ngày" | Sinh F-28 và F-29 |
| Đề bài mục 6.1 | Cho phép mô phỏng tích hợp nhà cung cấp, sàn, đơn vị vận chuyển, ngân hàng | Bộ kết nối mô phỏng đọc dữ liệu mẫu theo ngày; kết nối API thật thuộc F-19, lộ trình |
| Đề bài mục 6.4 | Agent không thực thi hành động; dữ liệu người mua phải che; dữ liệu cửa hàng này không hiện cho cửa hàng khác | Cảnh báo chỉ đọc; bản tin, API, MCP che dữ liệu người mua; lọc theo `merchant_id` phiên |
| Phụ lục A | Đơn quá hạn khi ngày cut-off muộn hơn ngày thanh toán dự kiến cộng một ngày làm việc ân hạn | Điều kiện AL-02; ân hạn P-03 là định nghĩa quá hạn, không đổi ngày dự kiến |
| Tiêu chí chấm | Trừ điểm nặng khi trình bày tiền đang trên đường về như khoản mất | Khoản IN_TRANSIT còn trong hạn hiển thị "Đang về – trong hạn", không cảnh báo |
| BR liên quan | BR-10, BR-11, BR-14, BR-19, BR-22, BR-31, BR-33 | Chạy theo ngày đánh giá; phân loại; ưu tiên; xác nhận "chờ"; nhật ký; cấu hình; quyền |
| Ràng buộc mã | R-M2-07, R-M2-10, R-M2-12, R-M2-14, R-M2-15, R-M2-16, R-M2-17, R-M2-18 | Quy tắc nghiệp vụ nền của M2 |

## 3. Phạm vi MVP và lộ trình

| Hạng mục | MVP (F-28, P0, Must) | Lộ trình | Ghi chú |
|---|---|---|---|
| Kích hoạt | Nút [Chạy hằng ngày] cho người có Q2 | Lịch chạy thật, ví dụ 06:00 hằng ngày, chạy không cần người bấm | Lịch chạy dùng cùng API, không tạo cơ chế cảnh báo khác |
| Nguồn dữ liệu | Bộ kết nối mô phỏng đọc dữ liệu mẫu theo ngày đánh giá | Kết nối API thật (thuộc F-19) | Đề bài mục 6.1 cho phép mô phỏng |
| Thời gian | Đồng hồ mô phỏng chạy theo ngày đánh giá, dùng chế độ mô phỏng F-12 để minh họa ngày T2 02/12/2026 (chế độ chuẩn) và T3 04/12/2026 (chế độ mô phỏng) | Lịch chạy theo ngày thật | Không ghi đè chế độ chuẩn (R-M2-16) |
| Kênh cảnh báo | Cảnh báo trong ứng dụng: chuông trên thanh trên chung và khối cảnh báo ở trang "Việc cần xử lý" | Gửi email hoặc Zalo | MVP không gửi ra ngoài ứng dụng |
| Bản tin | Bản tin hằng ngày xem trong ứng dụng | Gửi email hoặc Zalo; đưa vào bản tóm tắt F-14 | Mỗi bản tin một cửa hàng |
| Theo dõi bằng trợ lý AI | – | F-29 Máy chủ MCP chỉ đọc | P2, Won't trong MVP; mục 11 |
| Ngưỡng cảnh báo | Lưu ở bảng cấu hình C6 | Màn hình SC-13 (F-27, P1) | Đổi ngưỡng không sửa mã nguồn |

## 4. Luồng

Sơ đồ một lần chạy hằng ngày. Vai trò mỗi nút ghi trong nhãn nút.

```mermaid
flowchart TD
    A["Kích hoạt: nút Chạy hằng ngày hoặc lịch chạy<br/>[Người Q2] / [Hệ thống]"] --> B["Kéo dữ liệu qua bộ kết nối theo ngày đánh giá<br/>[Hệ thống]"]
    B --> C{"Kéo đủ các nguồn?<br/>[Hệ thống]"}
    C -- "Không: một nguồn lỗi" --> E["Sinh cảnh báo AL-00, giữ kết quả lần chạy trước, dừng luồng<br/>[Luật]"]
    C -- "Có" --> D["Kiểm tra dữ liệu F-01<br/>[Luật]"]
    D --> F["Đối soát tại ngày đánh giá F-02a, F-02b<br/>[Luật]"]
    F --> G["Mở hồ sơ và gán người phụ trách M3<br/>[Hệ thống]"]
    G --> H["AI L1 tự chạy soạn nháp M3<br/>[AI]"]
    H --> I["Đánh giá quy tắc cảnh báo AL-01 đến AL-04<br/>[Luật]"]
    I --> J["Lưu cảnh báo, cập nhật chuông, tạo bản tin<br/>[Hệ thống]"]
    J --> K["AI L2 tóm tắt bản tin<br/>[AI]"]
    K --> L["Xem cảnh báo và bản tin, xử lý theo hồ sơ<br/>[Người Q1]"]
```

| Bước | Nút | Vai trò | Đầu vào | Đầu ra | Ghi chú |
|---|---|---|---|---|---|
| 1 | Kích hoạt | [Người Q2] khi bấm nút [Chạy hằng ngày]; [Hệ thống] khi lịch chạy (lộ trình) | Cửa hàng phiên; ngày đánh giá; chế độ chuẩn hoặc mô phỏng | `run_id` | Thiếu Q2 trả 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`). Chế độ mô phỏng không ghi đè chế độ chuẩn |
| 2 | Kéo dữ liệu | [Hệ thống] | Ngày đánh giá; bộ kết nối mô phỏng | Bộ dữ liệu mẫu của ngày đánh giá và bản ghi kéo theo nguồn | Nguồn: bán hàng, thanh toán, quyết toán, sao kê, vận đơn COD, hoàn tiền, sổ, tiền mặt, bảng tham chiếu |
| 3 | Kiểm tra dữ liệu | [Luật] (F-01) | Bộ dữ liệu vừa kéo | Dòng hợp lệ, lỗi, thiếu, trùng | Không có kiểm tra kiểu AI |
| 4 | Đối soát | [Luật] (F-02a, F-02b) | Dữ liệu hợp lệ; P-01 đến P-09 | `is_exception`, `root_cause_code`, `loss_stage`, `open_exposure_vnd`, `expected_payout_date`, `grace_until`, `is_overdue`, thứ tự QT | Dùng đúng luật của 01_yeu_cau_chi_tiet.md; không sửa kết quả đối soát |
| 5 | Mở hồ sơ, gán người phụ trách | [Hệ thống] (M3) | Ngoại lệ `is_exception = 1`, trừ CASH_DRAWER_SHORT trong MVP | Hồ sơ; `case_id`; người phụ trách theo C5 | Một hồ sơ cho một ngoại lệ; chạy lại không mở hồ sơ trùng |
| 6 | AI L1 tự chạy | [AI] (M3, F-05) | Kết quả đã che dữ liệu | Nháp đề xuất cho hồ sơ, nhãn "Do AI soạn, cần người duyệt" | AI không duyệt, không gửi, không gọi API ghi. AI không phản hồi: hồ sơ và số liệu của luật vẫn hiển thị; không chặn các bước sau |
| 7 | Đánh giá quy tắc cảnh báo | [Luật] | Kết quả bước 4, 5, 6; `deadline_at`; bảng cấu hình | Danh sách cảnh báo dự kiến theo bảng mục 5 | Chỉ đọc kết quả luật; không tính lại số tiền, ngày |
| 8 | Lưu cảnh báo, cập nhật chuông, tạo bản tin | [Hệ thống] | Danh sách cảnh báo dự kiến; số liệu tổng hợp | Bản ghi cảnh báo; số đếm chuông; bản tin hằng ngày | Chạy lại cùng ngày đánh giá, cùng phiên bản dữ liệu không tạo cảnh báo trùng |
| 9 | AI L2 tóm tắt bản tin | [AI] (F-07) | Bản tin đã che dữ liệu người mua | Đoạn tóm tắt, nhãn "Do AI tóm tắt từ số liệu của luật" | AI không phản hồi: bản tin vẫn hiện số liệu của luật |
| 10 | Xem và xử lý | [Người Q1] xem; người phụ trách xử lý theo hồ sơ | Cảnh báo; bản tin; hồ sơ | Trạng thái cảnh báo; nhật ký kiểm toán | Cảnh báo không mở đường ghi mới; mọi hành động thực thi đi theo hồ sơ, M3 và M4 |

Nhánh lỗi:

| Tình huống | Xử lý | Kết quả |
|---|---|---|
| Không kéo được một nguồn | Sinh cảnh báo AL-00; giữ nguyên kết quả đối soát, cảnh báo và bản tin của lần chạy trước; không đối soát trên dữ liệu thiếu | Lần chạy ghi `status = "failed_source"`, `failed_sources` ghi mã nguồn lỗi; API trả 200 kèm AL-00 |
| Không kéo được toàn bộ nguồn | Sinh một cảnh báo AL-00 gom các nguồn lỗi | Như trên |
| Chạy lại cùng ngày đánh giá, cùng phiên bản dữ liệu | Không tạo cảnh báo trùng; giữ một kết quả theo phiên bản | Trả lại `run_id` và số cảnh báo đã có |
| Chạy mô phỏng | Lưu riêng, gắn nhãn "Mô phỏng"; không ghi đè chế độ chuẩn; cảnh báo mô phỏng chỉ đọc | API ghi trong chế độ mô phỏng trả 409 `STATE_CONFLICT` |

## 5. Quy tắc cảnh báo

Bảng quy tắc. Mã cảnh báo có tiền tố AL; quy tắc đánh số AL-00 đến AL-04. Mức dùng hai giá trị: Cao, Trung bình.

| Mã | Điều kiện | Mức | Người nhận | Nội dung mẫu | Không cảnh báo khi |
|---|---|---|---|---|---|
| AL-00 | Kéo dữ liệu thất bại ở một hoặc nhiều nguồn trong lần chạy hằng ngày | Cao (Cần xác nhận: BA) | Người có Q2 của cửa hàng | "Không kéo được dữ liệu nguồn GHTK ngày đánh giá 04/12/2026. Hệ thống giữ kết quả lần chạy trước và không đối soát trên dữ liệu thiếu." | Nguồn kéo thành công nhưng không có bản ghi mới (không phải lỗi kéo); đã có cảnh báo AL-00 cho cùng nguồn và cùng ngày đánh giá |
| AL-01 | Phát hiện mới ngoại lệ nhóm tiền của khách: mã nguyên nhân `DUPLICATE_CAPTURE` (thu hai lần) hoặc `CANCEL_NOT_REFUNDED` (hủy chưa hoàn); bậc QT-01 | Cao | Chủ cửa hàng và người phụ trách hồ sơ | "Tiền của khách: đơn ORD-00373 (MCH-011) thu hai lần 931.000đ. Cửa hàng đang giữ thừa 922.807đ sau phí; số phải hoàn khách 931.000đ. Ưu tiên 1, xử lý trước." | Đơn đã có cảnh báo AL-01 cho cùng ngày đánh giá; mã nguyên nhân ngoài hai mã trên; đơn có `is_exception = 0` |
| AL-02 | Đơn chuyển từ "trong hạn" sang "quá hạn" tại ngày đánh giá theo Phụ lục A: ngày đánh giá muộn hơn ngày tiền về dự kiến cộng một ngày làm việc ân hạn (P-03), so theo ngày; khoản trước đó là IN_TRANSIT | Trung bình; Cao nếu số tiền cần thu ≥ ngưỡng nâng mức (mặc định 1.000.000đ, dùng P-05) | Người phụ trách hồ sơ theo C5 | "Đơn ORD-02186 (GHTK) quá hạn từ 04/12/2026, chậm về 120.990đ; ngày dự kiến 02/12/2026, hạn 03/12/2026. Hồ sơ đã mở, đề xuất gửi yêu cầu cho GHTK." | IN_TRANSIT còn trong hạn (ngày đánh giá ≤ hạn, ví dụ ORD-02186 tại 02/12/2026); đơn chưa có ngày tiền về dự kiến; đơn chưa từng ở trạng thái trong hạn; đã có cảnh báo AL-02 cho cùng đơn và cùng ngày đánh giá |
| AL-03 | Hồ sơ chưa đóng có hạn chót `deadline_at` (P-09: hạn khiếu nại, hạn phản hồi tranh chấp thẻ) và số ngày từ ngày đánh giá đến hạn ≤ 7 ngày | Cao | Người phụ trách hồ sơ | "Hồ sơ CASE-xxxx còn 5 ngày đến hạn khiếu nại 20/12/2026. Cần gửi trước hạn." | Hồ sơ đã đóng; `deadline_at` rỗng; còn hơn 7 ngày đến hạn; đã có cảnh báo AL-03 cho cùng hồ sơ và cùng `deadline_at` |
| AL-04 | Tiền đang rủi ro của một hồ sơ (`open_exposure_vnd` > 0) ≥ ngưỡng cấu hình, mặc định 1.000.000đ | Trung bình | Quản lý (vai trò Quản lý, C2) | "Hồ sơ CASE-xxxx có tiền đang rủi ro 2.483.020đ, vượt ngưỡng 1.000.000đ. Bên giữ tiền: J&T." | Khoản IN_TRANSIT (`open_exposure_vnd` = 0, không gồm IN_TRANSIT theo R-M2-12); `open_exposure_vnd` âm (giữ thừa, thuộc AL-01); dưới ngưỡng; đã có cảnh báo AL-04 cho cùng hồ sơ và cùng ngưỡng |

Ghi chú từng quy tắc:

- AL-01: nhóm tiền của khách gồm đúng hai mã `DUPLICATE_CAPTURE` và `CANCEL_NOT_REFUNDED` theo bảng quyết định 22 mã (QT-01, hướng xử lý hoàn trả, D-15). Ví dụ chuẩn: ORD-00373 (MCH-011), 931.000đ, xem D-12.
- AL-02: "quá hạn" xác định theo R-M2-07 và Phụ lục A. Ngày 04/12/2026 là mốc T3 (mô phỏng, F-12); ORD-02186 có ngày dự kiến 02/12/2026, hạn 03/12/2026, quá hạn từ 04/12/2026. Mã nguyên nhân của ORD-02186 sau khi quá hạn tại T3 đề xuất `COD_NOT_REMITTED` theo 06_api mục 2 (Cần xác nhận: BA).
- AL-03: dùng tham số hạn chót P-09 đã có, không tạo tham số hạn mới. Tham khảo TT 15/2024/TT-NHNN, S-19: ít nhất 60 ngày yêu cầu tra soát; bên nhận trả lời trong 4 ngày làm việc; quy tắc từng mạng thẻ chưa xác nhận (GA-05). Số ngày cảnh báo trước hạn (7) lưu ở bảng cấu hình.
- AL-04: ngưỡng mặc định 1.000.000đ bằng mức sàn P-05; hồ sơ có `open_exposure_vnd` dương. Cảnh báo không thay đổi số cấp duyệt; số cấp vẫn theo C3 và ma trận mục 6 tài liệu quy ước.

Bảng cấu hình ngưỡng (bảng C6, tham số; đổi giá trị thì kết quả đổi mà không sửa mã nguồn; mọi thay đổi ghi nhật ký kèm phiên bản theo BR-31):

| Khóa đề xuất | Ý nghĩa | Mặc định | Dùng cho | Ghi chú |
|---|---|---|---|---|
| `alert_deadline_days` | Số ngày cảnh báo trước hạn chót | 7 ngày | AL-03 | Cần xác nhận: BA cấp mã P-xx |
| `alert_amount_threshold_vnd` | Ngưỡng tiền đang rủi ro của một hồ sơ | 1.000.000đ | AL-04 | Dùng giá trị mức sàn P-05; cửa hàng chỉ được hạ ngưỡng, không nâng |
| `alert_overdue_high_threshold_vnd` | Ngưỡng nâng AL-02 lên mức Cao | 1.000.000đ | AL-02 | Dùng giá trị mức sàn P-05 |
| `daily_run_schedule` | Giờ chạy lịch | 06:00 hằng ngày | Lộ trình | Không dùng trong MVP |

Quy tắc từ ngữ và hiển thị:

| Quy tắc | Nội dung |
|---|---|
| Từ dùng | "quá hạn", "chậm về", "trong hạn", "đang về", "tiền đang rủi ro", "tiền của khách đang giữ" |
| Từ không dùng | "mất" cho khoản chưa xác nhận mất; "thất thoát" cho chênh lệch chưa đủ bằng chứng |
| Khoản trên đường về | Khoản IN_TRANSIT còn trong hạn hiển thị "Đang về – trong hạn" trong khối cảnh báo và bản tin, không có cảnh báo; trên SC-2 giữ nhãn "Trong hạn – Chưa tới hạn, không đòi" theo D-04 |
| Ân hạn | Ân hạn một ngày làm việc (P-03) là định nghĩa quá hạn của Phụ lục A, không đổi ngày tiền về dự kiến; "hạn" = ngày dự kiến cộng ân hạn (D-01) |
| Ngày | Hiển thị dạng ngày "02/12/2026" theo D-02 |

## 6. Bản tin hằng ngày

Mỗi bản tin chỉ một cửa hàng, một ngày đánh giá, một chế độ (chuẩn hoặc mô phỏng). Bản tin của cửa hàng này không hiện cho cửa hàng khác.

| Trường | Nội dung | Nguồn |
|---|---|---|
| `merchant_id` | Mã cửa hàng phiên | Phiên đăng nhập |
| `as_of_date` | Ngày đánh giá | Tham số lần chạy |
| `mode`, `label` | `standard` – "Chuẩn" hoặc `simulation` – "Mô phỏng" | F-12 |
| `new_exceptions_count` | Số ngoại lệ mới trong lần chạy so với lần chạy trước cùng chế độ | Kết quả F-02b |
| `alerts_by_severity` | Số cảnh báo theo mức: Cao, Trung bình | Bảng cảnh báo mục 7 |
| `top_actions` | 3 việc ưu tiên: xếp theo QT-01 đến QT-05, rồi hạn chót, tuổi nợ, số tiền, mã đơn (R-M2-14); mỗi việc gồm `order_id`, `case_id`, mã nguyên nhân, nhãn, số tiền, bên giữ tiền | Kết quả F-02b, hồ sơ M3 |
| `total_at_risk_vnd` | Tổng tiền đang rủi ro: tổng `open_exposure_vnd` dương của cửa hàng; không gồm IN_TRANSIT; không trừ khoản giữ thừa (ghi riêng "Tiền của khách đang giữ") | R-M2-12 |
| `ai_summary` | Đoạn tóm tắt của AI L2; nhãn "Do AI tóm tắt từ số liệu của luật" (D-10); trường `grounded` cho biết luật đã kiểm lại mọi số tiền, ngày, mã | F-07 |
| `ai_unavailable_note` | "AI không phản hồi: số liệu của luật vẫn hiển thị" khi AI L2 không phản hồi | D-10, F-07 |
| `buyer_data_masked` | Luôn `true`; bản tin không chứa tên, số điện thoại, địa chỉ, số tài khoản của người mua; chỉ có mã đơn, mã hồ sơ | F-11; đề bài mục 6.4 |

Ghi chú: AI L2 chỉ tóm tắt từ số liệu của luật; mọi số tiền, ngày, mã trong đoạn tóm tắt được luật kiểm lại; lệch thì chặn đoạn tóm tắt và vẫn hiện số liệu của luật (F-07). Bản tin không tạo hành động ghi; nút trên bản tin chỉ là liên kết sang SC-2, SC-3 của hồ sơ.

## 7. Dữ liệu cảnh báo

| Tên trường | Kiểu | Mô tả |
|---|---|---|
| `alert_id` | string | Mã cảnh báo, duy nhất toàn hệ thống; ví dụ `ALT-20261204-MCH018-001` |
| `merchant_id` | string | Mã cửa hàng; lấy từ phiên, không nhận từ client ở API ghi |
| `rule_code` | enum `AL-00`, `AL-01`, `AL-02`, `AL-03`, `AL-04` | Mã quy tắc cảnh báo theo mục 5 |
| `case_id` | string hoặc null | Mã hồ sơ liên quan (M3); null với AL-00 |
| `order_id` | string hoặc null | Mã đơn liên quan; null với AL-00, AL-04 khi hồ sơ không gắn một đơn |
| `severity` | enum `high`, `medium` | Mức: `high` = Cao, `medium` = Trung bình |
| `as_of_date` | date | Ngày đánh giá sinh cảnh báo; định dạng ISO 8601 |
| `message` | string | Nội dung hiển thị; che dữ liệu người mua; theo quy tắc từ ngữ mục 5 |
| `status` | enum `new`, `seen`, `resolved` | Trạng thái: Mới, Đã xem, Đã xử lý |
| `assignee_account_id` | string hoặc null | Tài khoản người phụ trách; gán theo vai trò phụ trách C5 cho người đầu tiên trong nhóm việc của cửa hàng; với AL-00 là người có Q2 đã chạy; với AL-04 gán nhóm Quản lý |
| `created_at` | timestamp | Thời điểm tạo cảnh báo theo đồng hồ Backend; giờ Việt Nam |

Ghi chú dữ liệu:

- Cảnh báo gắn thêm `mode` (`standard`, `simulation`) và `label` để tách kết quả mô phỏng khỏi chế độ chuẩn; cảnh báo mô phỏng chỉ đọc. Hai trường này thuộc nhóm phân tách theo F-12, không thay đổi danh sách trường chính.
- Chạy lại cùng ngày đánh giá, cùng phiên bản dữ liệu: khóa tự nhiên (`merchant_id`, `rule_code`, `as_of_date`, `order_id`, `case_id`, `mode`) đã tồn tại thì cập nhật bản ghi cũ, không tạo bản ghi mới.
- Xóa cảnh báo: không có API xóa; cảnh báo chỉ chuyển trạng thái; mọi thay đổi ghi nhật ký kiểm toán (BR-22).
- Cảnh báo không chứa dữ liệu người mua và không hiện cho cửa hàng khác.

## 8. Quyền

Dùng đúng mã quyền Q1–Q5 của tài liệu quy ước chung, mục 5.1. Mọi API ghi kiểm quyền (BR-33) và ghi nhật ký kiểm toán (BR-22).

| Hành động | Quyền hoặc vai trò | Trường hợp bị từ chối | Ghi chú |
|---|---|---|---|
| Xem cảnh báo, số đếm chuông, bản tin | Q1 | Thiếu Q1: 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`) | Chỉ dữ liệu cửa hàng phiên |
| Chạy hằng ngày bằng nút [Chạy hằng ngày] | Q2 | Thiếu Q2: 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`); nút ẩn với tài khoản không có Q2 | Chạy ra kết quả chế độ chuẩn |
| Chạy mô phỏng ngày T3 (F-12) | Q1 (D-03) | Thiếu Q1: 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`) | Kết quả lưu riêng, nhãn "Mô phỏng"; không ghi đè chế độ chuẩn |
| Chuyển cảnh báo Mới → Đã xem | Q1 | Thiếu Q1: 403; cảnh báo mô phỏng: 409 `STATE_CONFLICT` | Ghi nhật ký tài khoản, thời điểm |
| Chuyển cảnh báo Đã xem → Đã xử lý | Người phụ trách (`assignee_account_id`) có Q1, hoặc người có Q2 | Không phải người phụ trách và không có Q2: 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`) | Đã xử lý là đánh dấu đọc; không đóng hồ sơ; hồ sơ chỉ đóng theo M3, M4 |
| Sửa ngưỡng cảnh báo | Q5 | Thiếu Q5: 403; giá trị nới lỏng hơn mức sàn: 422 `BUSINESS_RULE_VIOLATION` | Theo bảng cấu hình C6; ghi nhật ký kèm phiên bản |
| RM | Không nhận cảnh báo của cửa hàng | Không có quyền xem cảnh báo, chuông, bản tin của M2 | RM chỉ dùng SC-1, SC-5, SC-10 ở chế độ chỉ xem theo F-26; F-29 ở mục 11 |
| Tuân thủ | Xem nhật ký kiểm toán có cảnh báo | Không thao tác nghiệp vụ | SC-14 |
| Cửa hàng khác | Không áp dụng | Gọi cảnh báo, bản tin, hồ sơ của cửa hàng khác: 404 `NOT_FOUND` | `details.resource` ghi loại tài nguyên |

## 9. API

Bốn endpoint dưới đây là đề xuất v0.3, cần đội dev thêm vào hợp đồng. Đường dẫn theo bảng ánh xạ API ngày 19/12/2026 (`docs/shared/00_quy_uoc_va_danh_muc.md` mục 13), tiền tố `/api/*`, không dùng tiền tố cũ. Quy ước: REST, JSON; tiền là số nguyên VND; ngày ISO 8601 giờ Việt Nam; danh tính demo qua header `X-Demo-Actor-Id`, `X-Demo-Role`; API ghi theo hợp đồng v0.2 dùng `Idempotency-Key` và khung lỗi `{"detail": {"code", "message"}}`; API đọc giữ `{"detail": "..."}` dạng chuỗi. Vai trò: `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5); quyền đọc Q1 có ở cả ba vai trò demo. Phạm vi cửa hàng lấy từ `merchant_id` trên đường dẫn và actor, khác cửa hàng trả `404 NOT_FOUND`. Tên trường theo đặc tả nghiệp vụ F-28, cần đội dev chốt khi thêm vào hợp đồng.

Tổng hợp endpoint:

| # | Phương thức, đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| 1 | `POST /api/merchants/{merchant_id}/daily-runs` | `SUBMITTER` (Q2) với `mode = standard`; vai trò có Q1 với `mode = simulation` | Chạy hằng ngày tại ngày đánh giá |
| 2 | `GET /api/merchants/{merchant_id}/alerts` | Q1 | Danh sách cảnh báo của cửa hàng |
| 3 | `PATCH /api/alerts/{alert_id}` | Q1; người phụ trách hoặc người có Q2 để chuyển "Đã xử lý" | Đổi trạng thái cảnh báo |
| 4 | `GET /api/merchants/{merchant_id}/daily-report` | Q1 | Bản tin hằng ngày của cửa hàng |

### 9.1 `POST /api/merchants/{merchant_id}/daily-runs`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `POST /api/merchants/{merchant_id}/daily-runs` |
| Quyền | `SUBMITTER` (Q2) với `mode = standard`; vai trò có Q1 với `mode = simulation` (D-03); thiếu quyền trả `403 ROLE_FORBIDDEN` |
| Mô tả | Chạy đủ luồng mục 4 tại ngày đánh giá: kéo dữ liệu, kiểm tra F-01, đối soát F-02a và F-02b, mở hồ sơ và gán người phụ trách M3, AI L1, đánh giá AL-00 đến AL-04, lưu cảnh báo, cập nhật chuông, tạo bản tin. Lỗi một nguồn sinh AL-00, giữ kết quả lần chạy trước, không đối soát trên dữ liệu thiếu. Ở chế độ mô phỏng kết quả lưu riêng, gắn nhãn "Mô phỏng", không ghi đè chế độ chuẩn |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | string | Có | Định danh demo theo hợp đồng v0.2 |
| Header | `Idempotency-Key` | string | Không theo v0.2; đề xuất bắt buộc | Khóa chống ghi trùng |
| Body | `as_of_date` | date | Không | Ngày đánh giá; mặc định 2026-12-02 theo P-01 |
| Body | `mode` | enum | Không | `standard` (mặc định) hoặc `simulation`; `simulation` chạy theo F-12 và không ghi đè chế độ chuẩn |
| Body | `overwrite_standard` | bool | Không | Mặc định `false`; `true` bị từ chối |

**Ví dụ yêu cầu**

```json
{
  "as_of_date": "2026-12-04",
  "mode": "simulation",
  "overwrite_standard": false
}
```

**Ví dụ trả về (200)**

```json
{
  "run_id": "RUN-20261204-T3-SIM",
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-04",
  "mode": "simulation",
  "label": "Mô phỏng",
  "status": "completed",
  "failed_sources": [],
  "overwrites_standard": false,
  "alerts_created": {
    "high": 0,
    "medium": 1
  },
  "alert_ids": ["ALT-20261204-MCH018-001"],
  "bulletin_id": "BUL-20261204-MCH018-SIM",
  "buyer_data_masked": true
}
```

Ví dụ lỗi một nguồn (200, luồng dừng ở bước 2):

```json
{
  "run_id": "RUN-20261204-MCH018-002",
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-04",
  "mode": "standard",
  "label": "Chuẩn",
  "status": "failed_source",
  "failed_sources": ["GHTK"],
  "alerts_created": {
    "high": 1,
    "medium": 0
  },
  "alert_ids": ["ALT-20261204-MCH018-001"],
  "previous_result_kept": true,
  "bulletin_id": "BUL-20261202-MCH018"
}
```

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id`, actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | Thiếu Q2 với `mode = standard`; thiếu Q1 với `mode = simulation` |
| 404 | `NOT_FOUND` | `merchant_id` không tồn tại hoặc khác phạm vi cửa hàng |
| 409 | `STATE_CONFLICT` | `overwrite_standard = true` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng yêu cầu khác |
| 422 | `VALIDATION_ERROR` | `as_of_date` sai định dạng hoặc `mode` không hợp lệ |

### 9.2 `GET /api/merchants/{merchant_id}/alerts`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `GET /api/merchants/{merchant_id}/alerts` |
| Quyền | Q1; thiếu Q1 trả `403 ROLE_FORBIDDEN` |
| Mô tả | Danh sách cảnh báo của cửa hàng; lọc theo trạng thái và mức; thứ tự mức Cao trước, rồi ngày đánh giá mới nhất, rồi mã đơn |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Query | `status` | enum | Không | `new` (Mới), `seen` (Đã xem), `resolved` (Đã xử lý) |
| Query | `severity` | enum | Không | `high` (Cao), `medium` (Trung bình) |
| Query | `rule_code` | enum | Không | `AL-00` đến `AL-04` |
| Query | `as_of_date` | date | Không | Lọc theo ngày đánh giá |
| Query | `mode` | enum | Không | `standard` (mặc định) hoặc `simulation` |
| Query | `page`, `page_size` | int | Không | Phân trang |

**Ví dụ trả về (200) cho MCH-018 tại ngày đánh giá 04/12/2026, chế độ mô phỏng**

```json
{
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-04",
  "mode": "simulation",
  "label": "Mô phỏng",
  "unseen_count": 1,
  "items": [
    {
      "alert_id": "ALT-20261204-MCH018-001",
      "merchant_id": "MCH-018",
      "rule_code": "AL-02",
      "case_id": "CASE-000128",
      "order_id": "ORD-02186",
      "severity": "medium",
      "as_of_date": "2026-12-04",
      "message": "Đơn ORD-02186 (GHTK) quá hạn từ 04/12/2026, chậm về 120.990đ; ngày dự kiến 02/12/2026, hạn 03/12/2026. Hồ sơ đã mở, đề xuất gửi yêu cầu cho GHTK.",
      "status": "new",
      "assignee_account_id": "acc_lead_01",
      "created_at": "2026-12-04T06:00:00+07:00"
    }
  ]
}
```

Ghi chú: `case_id` và `assignee_account_id` trong ví dụ là giá trị minh họa; đối chiếu dữ liệu M3 trước khi nộp. Cảnh báo mô phỏng trả `mode = simulation`, `label = "Mô phỏng"`, chỉ đọc. Phản hồi trả JSON trực tiếp theo quy ước hợp đồng v0.2.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu Q1 |
| 404 | `NOT_FOUND` | `merchant_id` không tồn tại hoặc khác phạm vi cửa hàng |
| 422 | `VALIDATION_ERROR` | `status`, `severity`, `rule_code`, `mode` ngoài danh mục hoặc `as_of_date` sai định dạng |

### 9.3 `PATCH /api/alerts/{alert_id}`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng. Hợp đồng v0.2 mục 14.12 chỉ mở CORS `GET`, `POST`, `PUT`; cần đội dev bổ sung `PATCH` khi hiện thực.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `PATCH /api/alerts/{alert_id}` |
| Quyền | Q1 cho Mới → Đã xem; người phụ trách (`assignee_account_id`) có Q1 hoặc người có Q2 cho Đã xem → Đã xử lý; thiếu quyền trả `403 ROLE_FORBIDDEN` |
| Mô tả | Đổi trạng thái cảnh báo; ghi nhật ký kiểm toán; cảnh báo của cửa hàng khác trả `404 NOT_FOUND`; cảnh báo mô phỏng chỉ đọc |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `alert_id` | string | Có | Mã cảnh báo trong phạm vi cửa hàng |
| Header | `X-Demo-Actor-Id`, `X-Demo-Role` | string | Có (đề xuất) | Định danh actor để kiểm quyền và ghi nhật ký |
| Body | `status` | enum | Có | `seen` (Đã xem) hoặc `resolved` (Đã xử lý) |

**Ví dụ yêu cầu**

```json
{
  "status": "seen"
}
```

**Ví dụ trả về (200)**

```json
{
  "alert_id": "ALT-20261204-MCH018-001",
  "merchant_id": "MCH-018",
  "status": "seen",
  "updated_by": "acc_lead_01",
  "updated_at": "2026-12-04T08:15:00+07:00",
  "audit_logged": true
}
```

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu quyền; không phải người phụ trách khi chuyển "Đã xử lý" và không có Q2 |
| 404 | `NOT_FOUND` | Cảnh báo không tồn tại hoặc khác cửa hàng |
| 409 | `STATE_CONFLICT` | Chuyển trạng thái không hợp lệ (ví dụ Đã xử lý → Mới) hoặc cảnh báo mô phỏng, thao tác ghi bị vô hiệu |
| 422 | `VALIDATION_ERROR` | `status` ngoài danh mục hoặc body sai schema |

### 9.4 `GET /api/merchants/{merchant_id}/daily-report`

Đề xuất v0.3, cần đội dev thêm vào hợp đồng.

| Thuộc tính | Giá trị |
|---|---|
| Phương thức, đường dẫn | `GET /api/merchants/{merchant_id}/daily-report` |
| Quyền | Q1; thiếu Q1 trả `403 ROLE_FORBIDDEN` |
| Mô tả | Bản tin hằng ngày của cửa hàng tại ngày đánh giá; mỗi bản tin chỉ một cửa hàng; không trả dữ liệu người mua |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Đường dẫn | `merchant_id` | string | Có | Mã cửa hàng, ví dụ `MCH-018` |
| Query | `as_of_date` | date | Không | Ngày đánh giá; mặc định ngày đánh giá đang xem, mặc định 02/12/2026 (P-01) |
| Query | `mode` | enum | Không | `standard` (mặc định) hoặc `simulation` |

**Ví dụ trả về (200) cho MCH-018 tại ngày đánh giá 02/12/2026, chế độ chuẩn**

```json
{
  "bulletin_id": "BUL-20261202-MCH018",
  "merchant_id": "MCH-018",
  "as_of_date": "2026-12-02",
  "mode": "standard",
  "label": "Chuẩn",
  "new_exceptions_count": 1,
  "alerts_by_severity": {
    "high": 0,
    "medium": 0
  },
  "top_actions": [
    {
      "rank": 1,
      "order_id": "ORD-00047",
      "case_id": "CASE-000101",
      "root_cause_code": "COD_NOT_REMITTED",
      "label": "Quá hạn",
      "amount_vnd": 418460,
      "holder": "JNT"
    }
  ],
  "in_time_items": [
    {
      "order_id": "ORD-02186",
      "holder": "GHTK",
      "expected_payout_date": "2026-12-02",
      "grace_until": "2026-12-03",
      "label": "Đang về – trong hạn",
      "alert": null
    }
  ],
  "total_at_risk_vnd": 418460,
  "excludes_in_transit": true,
  "ai_summary": {
    "label": "Do AI tóm tắt từ số liệu của luật",
    "text": "Bản tóm tắt theo số liệu của luật; luật đã kiểm lại số tiền, ngày và mã.",
    "grounded": true
  },
  "buyer_data_masked": true
}
```

Ghi chú: `top_actions` tối đa 3 phần tử; `in_time_items` chỉ gồm khoản IN_TRANSIT còn trong hạn, không có cảnh báo, hiển thị "Đang về – trong hạn"; `total_at_risk_vnd` không gồm IN_TRANSIT. ORD-02186 tại 02/12/2026 không sinh cảnh báo AL-02. Phản hồi trả JSON trực tiếp theo quy ước hợp đồng v0.2.

**Mã lỗi**

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc không hợp lệ `X-Demo-Actor-Id` |
| 403 | `ROLE_FORBIDDEN` | Thiếu Q1 |
| 404 | `NOT_FOUND` | Cửa hàng không tồn tại, khác phạm vi hoặc chưa có bản tin tại ngày đánh giá |
| 422 | `VALIDATION_ERROR` | `as_of_date` sai định dạng hoặc `mode` không hợp lệ |

## 10. Tiêu chí chấp nhận

Mẫu: Cho trước – Khi – Thì. Mỗi tiêu chí kiểm được bằng giao diện hoặc API.

| Mã | Cho trước | Khi | Thì |
|---|---|---|---|
| AC-28-01 | Tài khoản có Q2 của MCH-018 tại ngày đánh giá 02/12/2026, chế độ chuẩn | Mở thanh trên chung | Nút [Chạy hằng ngày] hiển thị; bấm nút trả `run_id`, lưu cảnh báo và tạo bản tin. Tài khoản không có Q2 không thấy nút; gọi API nhận 403 `ROLE_FORBIDDEN` (`details.required = "Q2"`) |
| AC-28-02 | Cửa hàng MCH-018, ngày đánh giá 02/12/2026, chế độ chuẩn | Chạy hằng ngày | ORD-02186 (GHTK, 120.990đ, dự kiến 02/12/2026, hạn 03/12/2026) hiển thị "Đang về – trong hạn"; trạng thái đối soát "Trong hạn"; không có cảnh báo AL-02; `total_at_risk_vnd` không gồm 120.990đ |
| AC-28-03 | Cửa hàng MCH-018, ORD-02186 còn trong hạn tại 02/12/2026 | Chạy hằng ngày tại ngày đánh giá 04/12/2026 (mô phỏng T3), `overwrite_standard = false` | ORD-02186 chuyển "Quá hạn", sinh cảnh báo AL-02 mức Trung bình (120.990đ < 1.000.000đ); hồ sơ mở, có nháp đề xuất của AI L1 gửi yêu cầu cho GHTK; kết quả gắn nhãn "Mô phỏng"; kết quả chế độ chuẩn tại 02/12/2026 không đổi |
| AC-28-04 | Đơn có `root_cause_code = IN_TRANSIT`, ngày đánh giá ≤ hạn | Chạy hằng ngày | Không sinh cảnh báo AL-02, AL-03, AL-04 cho đơn; đơn không bị ghi "mất"; hiển thị "Đang về – trong hạn" |
| AC-28-05 | MCH-011, ngày đánh giá 02/12/2026 | Chạy hằng ngày; xem cảnh báo và bản tin | Sinh cảnh báo AL-01 mức Cao cho ORD-00373 với nội dung nêu "thu hai lần 931.000đ"; người nhận gồm chủ cửa hàng và người phụ trách; bản tin không chứa tên, số điện thoại, địa chỉ của người mua |
| AC-28-06 | Cảnh báo và bản tin của MCH-011 tồn tại | Tài khoản của MCH-018 xem chuông, danh sách cảnh báo, bản tin; gọi API cảnh báo của MCH-011 | Không thấy cảnh báo, bản tin của MCH-011; gọi trực tiếp trả 404 `NOT_FOUND`; RM không nhận cảnh báo của cửa hàng |
| AC-28-07 | Bộ kết nối mô phỏng lỗi nguồn GHTK; đã có kết quả lần chạy trước tại 02/12/2026 | Chạy hằng ngày | Sinh đúng một cảnh báo AL-00 cho người có Q2 của cửa hàng; không đối soát trên dữ liệu thiếu; kết quả đối soát, cảnh báo và bản tin lần chạy trước giữ nguyên; `failed_sources` ghi `GHTK` |
| AC-28-08 | Đã chạy hằng ngày tại 02/12/2026, cùng phiên bản dữ liệu | Chạy lại cùng ngày đánh giá, cùng chế độ | Không tạo cảnh báo trùng; số bản ghi cảnh báo và số hồ sơ không tăng |
| AC-28-09 | Hồ sơ chưa đóng có `deadline_at` còn 5 ngày đến hạn tại ngày đánh giá; hồ sơ khác còn 10 ngày | Chạy hằng ngày | Hồ sơ còn 5 ngày sinh AL-03 mức Cao cho người phụ trách; hồ sơ còn 10 ngày không sinh cảnh báo; hồ sơ đã đóng không sinh cảnh báo |
| AC-28-10 | Hồ sơ có `open_exposure_vnd` = 2.483.020đ; hồ sơ khác có `open_exposure_vnd` = 0đ (IN_TRANSIT) hoặc âm | Chạy hằng ngày | Hồ sơ 2.483.020đ sinh AL-04 mức Trung bình cho Quản lý; hồ sơ 0đ và hồ sơ âm không sinh AL-04; đổi ngưỡng cấu hình xuống 500.000đ thì hồ sơ 418.460đ sinh AL-04 mà không sửa mã nguồn |
| AC-28-11 | Cảnh báo AL-02 mới sinh tại ngày đánh giá 04/12/2026 (mô phỏng) | Người có Q1 mở cảnh báo và bấm đánh dấu đã xem | Cảnh báo mô phỏng chỉ đọc; API PATCH trả 409 `STATE_CONFLICT`; cảnh báo chế độ chuẩn chuyển Mới → Đã xem ghi nhật ký tài khoản, thời điểm |
| AC-28-12 | Không có kết nối mạng hoặc AI L1, AI L2 không phản hồi | Chạy hằng ngày với dữ liệu mô phỏng đủ nguồn | Kết quả đối soát, cảnh báo và số liệu của luật trong bản tin vẫn hiển thị; nháp và tóm tắt AI ghi trạng thái không có; không có thông báo "mất" cho khoản IN_TRANSIT |

## 11. F-29 Máy chủ MCP chỉ đọc (lộ trình, không thuộc MVP)

F-29 thuộc module N, tầng P2, MoSCoW Won't trong MVP; không có endpoint, mã nguồn hay công cụ MCP nào trong MVP. Mục này ghi mục đích, danh mục công cụ và ràng buộc để phát triển ở lộ trình.

**Mục đích:** trợ lý AI của chủ cửa hàng hoặc RM được phân công gọi công cụ chỉ đọc để theo dõi hằng ngày: tình hình ngoại lệ, cảnh báo, hồ sơ đang mở. Máy chủ MCP trả dữ liệu đã che cho trợ lý; trợ lý không thực hiện hành động thay người dùng.

**Công cụ:**

| Công cụ | Đầu vào | Trả về | Quyền tương đương | Ghi chú |
|---|---|---|---|---|
| `get_daily_summary` | `merchant_id`, `as_of_date` | Kết quả một bản tin hằng ngày (mục 6): số ngoại lệ mới, số cảnh báo theo mức, 3 việc ưu tiên, tổng tiền đang rủi ro, đoạn tóm tắt AI kèm nhãn "Do AI tóm tắt từ số liệu của luật" | Q1 | Một cửa hàng; không gồm dữ liệu người mua |
| `list_alerts` | `merchant_id`, `status` | Danh sách cảnh báo theo trường mục 7, lọc theo trạng thái Mới, Đã xem, Đã xử lý | Q1 | Không có tham số ghi |
| `get_case` | `case_id` | Hồ sơ: trạng thái vòng đời, mã nguyên nhân, số còn thiếu, người phụ trách, hạn chót, bằng chứng đã che | Q1 | Chỉ hồ sơ thuộc cửa hàng được phép; không có dữ liệu người mua |
| `list_open_cases` | `merchant_id` | Danh sách hồ sơ chưa đóng, xếp theo thứ tự QT và hạn chót | Q1 | Không có tham số ghi |

**Ràng buộc:**

| Ràng buộc | Nội dung | Căn cứ |
|---|---|---|
| Chỉ đọc | Không có công cụ ghi: không tạo, sửa, duyệt, gửi, đóng hồ sơ, không đổi trạng thái cảnh báo, không chạy đối soát, không sửa cấu hình | Đề bài mục 6.4; luật cứng 1 |
| Xác thực | Theo tài khoản; phiên có định danh tài khoản và cửa hàng; mọi lần gọi ghi nhật ký kiểm toán | BR-22, BR-33 |
| Phạm vi cửa hàng | `merchant_id` trong tham số phải thuộc phạm vi tài khoản; khác cửa hàng bị từ chối, trả `NOT_FOUND` (403) hoặc `NOT_FOUND` (404), không trả dữ liệu | F-11; R-M2-01 |
| Kiểm quyền | Mỗi công cụ kiểm quyền như API đọc tương ứng (Q1); thiếu quyền trả `ROLE_FORBIDDEN` (403) | BR-33 |
| Dữ liệu người mua | Đã che trước khi trả; không có tên, số điện thoại, địa chỉ, số tài khoản của người mua | F-11; đề bài mục 6.4 |
| RM | Chỉ dùng khi cửa hàng được phân công và đang bật đồng ý mục đích "Chia sẻ bản tóm tắt với VPBank" (MĐ1, D-16); chưa bật thì từ chối, trả `CONSENT_REQUIRED` (403) | F-26; BR-26; D-16 |
| Chế độ mô phỏng | Chỉ đọc kết quả mô phỏng đã lưu, gắn nhãn "Mô phỏng"; không gọi công cụ ghi vì không có | F-12 |
| Không thay nghiệp vụ | Công cụ MCP không thay thế API của M2, M3, M5; không tạo luồng cảnh báo mới | Góp ý mentor 17/12/2026 |

Cần xác nhận: giao thức MCP, phiên bản, phạm vi công cụ và bên phê duyệt cho F-29 — BA và Ban tổ chức. F-29 không thuộc phạm vi nghiệm thu MVP; không ảnh hưởng AC-28-01 đến AC-28-12.

## 12. Thay đổi ngày 19/12/2026

| Tài liệu | Thay đổi | Lý do |
|---|---|---|
| `08_chay_tu_dong_va_canh_bao.md` | Tạo mới: F-28 và F-29 | Góp ý mentor 17/12/2026 |
| `README.md` | Thêm file 08 vào danh sách tài liệu của module | Theo cấu trúc tài liệu module |
| `docs/shared/00_quy_uoc_va_danh_muc.md` mục 4 | Thêm F-28 (M2, P0, Must) và F-29 (N, P2, Won't) | Danh mục tính năng đầy đủ |
| `docs/overview/02_chuc_nang_scope_uu_tien.md` | Thêm F-28 vào bảng M2 và F-29 vào bảng N | Tổng quan chức năng khớp danh mục |

Cần xác nhận: BA cấp mã P-xx cho `alert_deadline_days`; mức cảnh báo của AL-00; mã nguyên nhân của ORD-02186 sau khi quá hạn tại T3 (`COD_NOT_REMITTED` theo 06_api); giá trị `case_id` và `assignee_account_id` trong ví dụ API theo dữ liệu M3.

Đã đối chiếu Backend ngày 19/12/2026: đường dẫn theo quy ước mã nguồn (`/api/*`); các endpoint F-28 là Đề xuất v0.3, đội dev bổ sung vào hợp đồng API (DEV-09, `docs/review/doi_chieu_nhanh_2026-12-19.md`).
