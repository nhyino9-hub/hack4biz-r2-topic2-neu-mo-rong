# M5. Tổng quan và báo cáo – 06. API

Tài liệu đặc tả API của module M5 do BA biên soạn, đối chiếu mã nguồn Backend nhánh `develop` và hợp đồng API v0.2 (`backend/CONTRACT.md`) ngày 19/12/2026. Bản một trang: `docs/overview/05_api_mot_trang.md`. Bốn trạng thái của endpoint: **Đã có code** (có trên nhánh `develop`); **Hợp đồng v0.2** (đã ghi trong `backend/CONTRACT.md` hoặc `docs/specs/API_SPEC.md`, chưa code); **Đề xuất v0.3** (bổ sung theo quyết định 19/12/2026); **Lộ trình** (thiết kế nghiệp vụ, chưa có trong MVP). M5 không có API ghi nghiệp vụ; mọi endpoint đều đọc kết quả đối soát của M2, M3, M4 và không nhận `merchant_id` từ body hay query.

## 1. Quy ước chung

| Quy ước | Nội dung |
|---|---|
| Tiền tố | `/api/*`; đường dẫn không có dấu `/` cuối. |
| Phạm vi cửa hàng | `merchant_id` trên đường dẫn phải khớp phạm vi cửa hàng của phiên; khác phạm vi trả `404 NOT_FOUND` (không tiết lộ tài nguyên). |
| Danh tính demo | Header `X-Demo-Actor-Id` (actor trong roster) và `X-Demo-Role` (`SUBMITTER` \| `APPROVER_L1` \| `APPROVER_L2`); thiếu actor trả `401 ACTOR_REQUIRED`; sai role trả `403 ROLE_FORBIDDEN`. API đọc B1 hiện chưa bắt buộc hai header này; phân quyền theo phiên là yêu cầu nghiệp vụ cần bổ sung. |
| Ánh xạ vai trò | `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5). |
| API ghi | Theo hợp đồng v0.2: kèm `Idempotency-Key` và `expected_version` cho `submit`, `approve`, `reject`; M5 không có API ghi. |
| Tiền | Số nguyên VND; không dùng số thực. |
| Thời gian | ISO 8601, múi giờ `+07:00`; ngày dạng `YYYY-MM-DD`. |
| Khung lỗi | API ghi trả `{"detail": {"code", "message"}}` theo hợp đồng v0.2 mục 14.7. API đọc hiện trả `{"detail": "..."}`; mã lỗi trong file dùng mã của hợp đồng để đối chiếu. |
| AI | Chỉ tư vấn (`advisory_only = true`); không tự ghi, không tự gửi, không tự thực thi. |
| Che dữ liệu | Không trả tên, số điện thoại, số tài khoản người mua; chỉ số liệu tổng hợp; dữ liệu gửi AI đã che theo F-11. |

## 2. Danh sách endpoint

| Mã | Phương thức | Đường dẫn | Vai trò | Mục đích | Trạng thái | Quy tắc nghiệp vụ (BR/R) | UC/US/SC |
|---|---|---|---|---|---|---|---|
| API-M5-01 | GET | `/api/merchants/{merchant_id}/dashboard` | Q1; RM chỉ xem với cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank" | Tổng quan cửa hàng: chỉ số theo kênh, tuổi nợ, khoản phi bán hàng tách riêng | Đã có code | BR-01, BR-02, BR-16, BR-26, BR-33; R-M5-01, R-M5-02, R-M5-03, R-M5-04, R-M5-10, R-M5-11, R-M5-12 | SC-1 |
| API-M5-02 | GET | `/api/merchants/{merchant_id}/reports` | Q1 | Báo cáo đối soát theo kỳ: tổng quan, vấn đề còn tồn, việc đã xử lý | Lộ trình | BR-06; R-M5-05, R-M5-12 | SC-9 |
| API-M5-03 | GET | `/api/merchants/{merchant_id}/cashflow-health` | Q1; RM chỉ xem với cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank" | Sức khỏe dòng tiền CS1–CS5, xếp hạng theo P-10 kèm lý do | Lộ trình | BR-12; R-M5-08, R-M5-09, R-M5-11 | SC-10 |
| API-M5-04 | GET | `/api/merchants/{merchant_id}/payout-calendar` | Q1 | Lịch tiền về dự kiến theo ngày hoặc tuần; đơn quá hạn tách riêng | Lộ trình | BR-09; R-M5-07, R-M5-12 | SC-11 |
| API-M5-05 | POST | `/api/merchants/{merchant_id}/summaries` | Q1 | Gọi AI luồng L2 tóm tắt 3 ý từ chỉ số đã tính cho báo cáo, sức khỏe dòng tiền và bản tóm tắt gửi VPBank | Lộ trình | BR-06, BR-12; R-M5-06, R-M5-12 | SC-9, SC-10, SC-6 |

## 3. Chi tiết endpoint MVP

### 3.1 API-M5-01 `GET /api/merchants/{merchant_id}/dashboard` — Đã có code

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `merchant_id` | path | chuỗi | Có | Mã cửa hàng; phải khớp phạm vi cửa hàng của phiên. |
| `X-Demo-Actor-Id`, `X-Demo-Role` | header | chuỗi | Không với API đọc B1 | Danh tính demo theo quy ước chung; dùng khi bật xác thực demo và phân quyền theo actor. |

Hợp đồng v0.2 chưa có tham số query cho dashboard; bộ lọc theo trạng thái, kênh, bên giữ tiền, mã nguyên nhân và tham số ngày đánh giá/chế độ mô phỏng thuộc thiết kế cũ và phần lộ trình.

**Trường phản hồi chính**

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `merchant_id` | chuỗi | Mã cửa hàng. |
| `channels[]` | mảng `DashboardChannelSummary` | Chỉ số theo kênh. |
| `channels[].channel_code` | chuỗi | Mã kênh. |
| `channels[].orders` | số nguyên | Số đơn bán của kênh. |
| `channels[].match_rate` | số thập phân | Tỷ lệ khớp (`NONE / orders`); `IN_TRANSIT` không tính vào tỷ lệ khớp. |
| `channels[].matched_vnd` | số nguyên | Tổng `customer_payable_vnd` của các đơn đã khớp (`root_cause_code = 'NONE'`) theo phiên bản luật mới nhất; `0` khi không có. |
| `channels[].gross_vnd` | số nguyên | Tổng giá trị khách phải trả. |
| `channels[].deductions_vnd` | số nguyên | Tổng khấu trừ: phí xử lý, hoa hồng, khấu trừ, phí giao cửa hàng và phạt nếu có. |
| `channels[].effective_fee_rate` | số thập phân hoặc `null` | Tỷ lệ phí hiệu dụng = `deductions_vnd / seller_basis`; `null` khi cơ sở bằng 0. |
| `channels[].avg_settlement_days` | số thập phân hoặc `null` | Số ngày làm việc trung bình đến khi tiền về; `null` khi chưa có dữ liệu. |
| `channels[].open_discrepancies` | số nguyên | Số đơn có ngoại lệ (`is_exception`). |
| `channels[].open_exposure_vnd` | số nguyên | Tổng chênh lệch còn mở; dương: cửa hàng thiếu tiền phải thu; âm: cửa hàng giữ thừa tiền của khách; `0`: khớp hoặc không lệch. |
| `ageing[]` | mảng `DashboardAgeingBucket` | Phân bố tuổi nợ quá hạn sau ân hạn. |
| `ageing[].bucket` | chuỗi | `0-7`, `8-14`, `15-30`, `>30`; thứ tự cố định. |
| `ageing[].exposure_vnd` | số nguyên | Chênh lệch quá hạn dương trong nhóm; chênh lệch âm không bù trừ. |
| `non_revenue_credits[]` | mảng `DashboardNonRevenueCredit` | Khoản phi bán hàng tách riêng khỏi chỉ số bán hàng. |
| `non_revenue_credits[].kind` | chuỗi | `interest`, `account_fee`, `owner_capital`. |
| `non_revenue_credits[].label` | chuỗi | Nhãn hiển thị. |
| `non_revenue_credits[].amount_vnd` | số nguyên | Số tiền VND. |

**Quy tắc nghiệp vụ backend phải kiểm**

- Chỉ đọc; không có thao tác ghi, không nhận `merchant_id` từ body/query.
- Phân quyền: người có Q1 được xem; RM chỉ xem khi cửa hàng được phân công và đang bật đồng ý mục đích "chia sẻ với VPBank"; thu hồi đồng ý thì cửa hàng rời phạm vi ngay. Thiếu quyền trả `403 ROLE_FORBIDDEN`; cửa hàng ngoài phạm vi trả `404 NOT_FOUND`.
- Mọi số liệu lấy từ kết quả bộ luật M2, M3, M4 tại ngày đánh giá; M5 không tính lại công thức tiền và không tạo nguồn số liệu riêng (R-M5-01, R-M5-12).
- Chỉ số bán hàng chỉ tính từ đơn; lãi, phí tài khoản, vốn chủ tự nạp và dòng điều chỉnh không gắn đơn tách vào `non_revenue_credits` (R-M5-02).
- `open_exposure_vnd` giữ dấu gốc; tuổi nợ chỉ lấy chênh lệch quá hạn dương, khoản `IN_TRANSIT` không tính là ngoại lệ (R-M5-03, R-M5-04).
- Bất biến hiển thị: tổng chênh lệch mở theo kênh khớp tổng chênh lệch theo tuổi nợ; lệch thì dừng hiển thị và trả `409 STATE_CONFLICT`.
- Kiểm quyền và ghi nhật ký theo BR-22, BR-33; không trả dữ liệu cá nhân người mua.

**Mã lỗi**

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu hoặc sai `X-Demo-Actor-Id` khi endpoint yêu cầu danh tính demo. |
| 403 | `ROLE_FORBIDDEN` | Tài khoản không có Q1 hoặc RM không thuộc vai trò chỉ xem hợp lệ. |
| 403 | `CONSENT_REQUIRED` | RM mở cửa hàng đang tắt đồng ý mục đích "chia sẻ với VPBank"; không đọc được consent được coi là tắt. |
| 403 | `CONSENT_REVOKED` | Đồng ý bị thu hồi trong phiên; cửa hàng rời phạm vi ngay. |
| 404 | `NOT_FOUND` | Cửa hàng không tồn tại hoặc ngoài phạm vi cửa hàng của phiên. |
| 409 | `STATE_CONFLICT` | Kết quả đối soát không đủ điều kiện hiển thị (bất biến tổng chênh lệch/tuổi nợ lệch). |
| 422 | `VALIDATION_ERROR` | `merchant_id` sai định dạng hoặc tham số lọc không hợp lệ khi bộ lọc được bổ sung. |

**Ví dụ trả về (MCH-018, ngày đánh giá 02/12/2026)**

```json
{
  "merchant_id": "MCH-018",
  "channels": [
    {
      "channel_code": "COD",
      "orders": 128,
      "match_rate": 0.91,
      "matched_vnd": 43850000,
      "gross_vnd": 48200000,
      "deductions_vnd": 1240000,
      "effective_fee_rate": 0.026,
      "avg_settlement_days": 7.4,
      "open_discrepancies": 6,
      "open_exposure_vnd": 418460
    },
    {
      "channel_code": "ONEPAY",
      "orders": 214,
      "match_rate": 0.97,
      "matched_vnd": 93510000,
      "gross_vnd": 96400000,
      "deductions_vnd": 2310000,
      "effective_fee_rate": 0.024,
      "avg_settlement_days": 1.8,
      "open_discrepancies": 2,
      "open_exposure_vnd": 0
    }
  ],
  "ageing": [
    {"bucket": "0-7", "exposure_vnd": 0},
    {"bucket": "8-14", "exposure_vnd": 0},
    {"bucket": "15-30", "exposure_vnd": 0},
    {"bucket": ">30", "exposure_vnd": 418460}
  ],
  "non_revenue_credits": [
    {"kind": "interest", "label": "Lãi tiền gửi", "amount_vnd": 12500},
    {"kind": "owner_capital", "label": "Chủ cửa hàng tự nạp", "amount_vnd": 5000000}
  ]
}
```

Ghi chú: `418460` là khoản còn thiếu của ORD-00047, đã quá hạn vào nhóm `>30`. ORD-02186 còn trong hạn (`120990`, `IN_TRANSIT`) không tính vào tuổi nợ quá hạn và không phải ngoại lệ. Số liệu các kênh và khoản phi bán hàng trong ví dụ là số minh họa từ dữ liệu demo MCH-018.

## 4. Endpoint lộ trình

| Đường dẫn mới | Mục đích | Quy tắc nghiệp vụ giữ từ thiết kế cũ | Lý do chưa có trong MVP |
|---|---|---|---|
| `GET /api/merchants/{merchant_id}/reports` | Báo cáo đối soát theo kỳ SC-9: tổng quan, vấn đề còn tồn, việc đã xử lý. | Dùng lại kết quả đối soát cùng kỳ; tổng khớp màn tổng quan cùng kỳ (KPI-08); khoản IN_TRANSIT đã xác nhận "chờ" ghi "Đã xác nhận chờ đến <ngày kiểm lại> (không mở hồ sơ)"; kỳ rỗng trả tổng bằng 0, trạng thái rỗng. | Chưa có code Backend và hợp đồng v0.2; màn hình hiện dùng dữ liệu tổng quan cùng kỳ. |
| `GET /api/merchants/{merchant_id}/cashflow-health` | Sức khỏe dòng tiền CS1–CS5, xếp hạng kèm lý do SC-10. | CS1 quy mô tiền thực nhận đã xác minh; CS2 thực thu ÷ phải nhận đã đến hạn (ngưỡng P-10: ổn định từ 98%, theo dõi 95% đến dưới 98%, xử lý dưới 95%); CS3a đơn thu thừa: 0% ổn định, trên 0% cần xử lý; CS3b sai lệch khác: đến 2% ổn định, trên 2% đến 5% theo dõi, trên 5% xử lý; CS4 phụ thuộc kênh và COD; CS5 tiền đang về trong hạn; thiếu dữ liệu ghi "Chưa đủ dữ liệu"; không chấm điểm tín dụng, không đề xuất số tiền vay. | Màn hình hiện tính từ dữ liệu dashboard; công thức CS1, CS3b, CS4, CS5 còn cần xác nhận; chưa có endpoint trong hợp đồng v0.2. |
| `GET /api/merchants/{merchant_id}/payout-calendar` | Lịch tiền về dự kiến theo ngày hoặc tuần SC-11, quá hạn tách riêng. | Dùng đúng công thức F-02a của M2: ngày tiền về dự kiến = ngày gốc + SLA (P-04) theo ngày làm việc P-02; COD dùng thời điểm đặt đơn, SLA 7 ngày làm việc; quá hạn khi ngày đánh giá sau hạn (dự kiến + ân hạn P-03); đơn đã có dòng tiền không còn là "dự kiến"; AI không tham gia. | Chưa có code và hợp đồng; chờ F-02a của M2 làm nguồn. |
| `POST /api/merchants/{merchant_id}/summaries` | Gọi AI luồng L2 tóm tắt 3 ý từ chỉ số đã tính cho SC-9, SC-10, SC-6. | AI không tính số, không thêm số ngoài chỉ số; luật kiểm lại mọi số tiền, ngày, mã; lệch thì thay bằng mẫu theo luật và đặt `fallback_used`; AI không phản hồi thì màn hình vẫn hiện số liệu luật; kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu, phiên bản luật, dữ liệu và luật không đổi thì không gọi lại; dữ liệu gửi AI đã che theo F-11. | Luồng L2 chưa có trong code; AI service hiện chỉ có các luồng giải thích và soạn nháp cho đơn. |

## 5. Luật nghiệp vụ theo quyết định 19/12/2026

| Luật áp dụng cho M5 | Chỗ hợp đồng v0.2 còn khác và yêu cầu cập nhật |
|---|---|
| AI chỉ tư vấn; đầu ra AI lệch số liệu luật thì thay bằng mẫu theo luật và đặt `fallback_used = true`, không chặn màn hình. | `docs/specs/API_SPEC.md` xử lý lệch bằng trạng thái `BLOCKED`/`422 BUSINESS_RULE_VIOLATION`; hợp đồng v0.2 chưa có `fallback_used`. Dev cập nhật theo DEV-04 (AI tự chạy, có phương án dự phòng) và DEV-06 (che dữ liệu). |
| AI tự chạy khi mở màn hình/chi tiết; người dùng không phải gọi riêng API tóm tắt. | Hợp đồng v0.2 chưa có endpoint tóm tắt L2; khi bổ sung, dev cần để màn hình gọi tự động theo khóa dữ liệu và tự lấy bản lưu, không bắt người dùng bấm gọi (DEV-04). |
| Xác nhận "chờ" chỉ do vai trò duyệt thực hiện; M5 chỉ hiển thị trạng thái "Chờ" trên danh sách việc và báo cáo, không có thao tác xác nhận. | Hợp đồng v0.2 cho cả `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2` gọi `POST /api/orders/{order_id}/wait-confirmations`; dev sửa theo DEV-08. |
| Đề xuất do engine tạo và qua kiểm lại thì vào thẳng chờ duyệt; `submit` chỉ dùng khi người có Q2 sửa nháp. M5 đọc trạng thái đề xuất để hiển thị. | Hợp đồng v0.2 bắt buộc `submit` cho mọi đề xuất `PROPOSED`; dev sửa luồng theo DEV-03; M5 hiển thị trạng thái sau khi sửa. |
| Ngày đánh giá mặc định P-01 (02/12/2026); mốc mô phỏng T3 (04/12/2026) không ghi đè chế độ chuẩn; ngày đánh giá phải được kiểm định dạng và mốc hợp lệ. | Hợp đồng v0.2 chưa có tham số ngày đánh giá/chế độ mô phỏng cho dashboard; dev bổ sung kiểm ngày và nhãn mô phỏng theo DEV-05. |
| Che dữ liệu: không trả dữ liệu cá nhân người mua; dữ liệu gửi AI đi qua bộ che trước khi gửi và không chứa PII. | Hợp đồng v0.2 đã nêu nguyên tắc không PII; dev cần xác nhận áp dụng cho dashboard, báo cáo và payload AI tóm tắt L2 theo DEV-06. |

Ghi chú: luật duyệt một người cho hồ sơ ≤ 1.000.000đ và không đổi sổ, hai cấp cho hoàn tiền/chỉnh sổ/xóa nợ/ghép khoản báo có/chargeback, người đã sửa nháp không duyệt cấp cuối thuộc M4; M5 chỉ phản ánh trạng thái và số liệu do M4 cung cấp.

## 6. Ánh xạ mã lỗi

| Mã đặc tả cũ | Mã triển khai |
|---|---|
| `UNAUTHENTICATED` | `ACTOR_REQUIRED` (401) |
| `PERMISSION_DENIED` | `ROLE_FORBIDDEN` (403) |
| `CROSS_TENANT_DENIED` | `NOT_FOUND` (404) |
| `CONSENT_REQUIRED` | `CONSENT_REQUIRED` hoặc `CONSENT_REVOKED` (403) |
| `VALIDATION_ERROR` (400) | `VALIDATION_ERROR` (422) |
| `BUSINESS_RULE_VIOLATION` (bất biến bản đồ tiền/tuổi nợ) | `STATE_CONFLICT` (409) |
| `BUSINESS_RULE_VIOLATION` (đầu ra AI lệch số) | Không trả lỗi; thay bằng mẫu theo luật, cờ `fallback_used` |
| `AI_UNAVAILABLE` | `AI_UNAVAILABLE` (503) |

## Lịch sử thay đổi

| Ngày | Nội dung |
|---|---|
| 19/12/2026 | Viết lại theo mã nguồn Backend và hợp đồng v0.2; đổi đường dẫn cũ theo bảng ánh xạ; thêm trạng thái triển khai |
