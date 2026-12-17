# M3. Hồ sơ xử lý – 01. Yêu cầu chi tiết

Tài liệu đặc tả yêu cầu chi tiết của module M3: bảng BR v1.1, quy tắc nghiệp vụ R-M3-xx, dữ liệu vào và ra, ca biên, xử lý lỗi, giới hạn MVP. Nguồn nội dung: BRD v1.1 và `docs/shared/00_quy_uoc_va_danh_muc.md`.

## 1. Yêu cầu nghiệp vụ (BRD v1.1)

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-05 | M3 | Chi tiết đơn có dòng dữ liệu gốc, công thức, bằng chứng, nguyên nhân; mọi con số bấm xem được dòng gốc | Must | P0 | ND-03, ND-06 | Kiểm trên 4 tình huống demo |
| BR-15 | M3 | Với mỗi ngoại lệ, đưa hành động, vai trò phụ trách, đường duyệt và bằng chứng theo bảng quyết định 22 mã (mục 10.4). Vai trò phụ trách lấy từ bảng cấu hình C5 (khởi tạo từ `default_owner` của bộ mã Ban tổ chức); nhóm việc giữ làm nhãn | Must | P0 | Đề bài mục 6.2 (Đề xuất); A4 | 4 tình huống có đủ hành động, vai trò phụ trách, đường duyệt, bằng chứng; đổi vai trò phụ trách trong C5 thì hồ sơ mở sau đó gán theo vai trò mới |
| BR-16 | M3 | Vòng đời hồ sơ theo mục 10.8: bảy trạng thái Phát hiện, Chờ duyệt, Đã duyệt, Đã gửi, Đang theo dõi, Chờ xác nhận đóng, Đã đóng. Hồ sơ có hai trường: "Hãng đã phản hồi" (ngày, nội dung; người có Q2 ghi nhận; không đổi trạng thái) và số theo dõi theo hướng dòng tiền (D-15): Thu về "Còn thiếu" = số cần thu − số đã về theo sao kê; Hoàn trả "Còn phải hoàn" = số phải hoàn cho khách − số đã hoàn theo chứng từ hoàn (bảng `refunds` hoặc giao dịch hoàn trên cổng); Chỉnh sổ "Còn chênh sổ" = chênh lệch giữa sổ và số theo luật. "Đã gửi" theo hướng: Thu về = đã gửi yêu cầu cho bên giữ tiền; Hoàn trả = đã gửi lệnh hoàn cho cổng thanh toán; Chỉnh sổ = đã chuyển bút toán đề xuất cho người ghi sổ (hệ thống và AI không ghi sổ), hệ thống đối chiếu lại ở lần nạp dữ liệu sau. Chuyển "Chờ xác nhận đóng" chỉ khi số theo dõi = 0, hoặc có quyết định xử lý phần còn lại (ví dụ xóa nợ, hoàn tiền, chỉnh sổ) đã duyệt theo ma trận ở dòng thay đổi sổ sách. Chuyển "Đã đóng" khi người có Q4 xác nhận và đủ chứng từ theo bảng C4. Tiền về một phần, hoàn một phần hoặc chênh sổ còn lại giữ "Đang theo dõi". Không có đường tự đóng; số theo dõi không rời danh sách việc trước khi "Đã đóng". P1: nạp dữ liệu mới thì số theo dõi được tính lại tự động | Must | P0, P1 | Điểm nhấn C; ND-12; GY-2, GY-3 | ORD-00047 (kịch bản 300.000đ về): còn thiếu 118.460đ, "Đang theo dõi"; ghi nhận "Hãng đã phản hồi" không đổi trạng thái; đóng thiếu chứng từ C4 bị chặn; không có đường tự đóng (KPI-15) |
| BR-17 | M3 | AI giải thích nguyên nhân bằng tiếng Việt dễ hiểu và soạn nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng từ dữ kiện đã tính; ca mơ hồ thì đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy; nháp không có tên, số điện thoại người mua; nháp chỉ được lưu, không được gửi | Must | P0 | Đề bài mục 6.2, 6.4; ND-01, ND-09 | Nháp ORD-00047 đủ trường bằng chứng; quét nháp không thấy dữ liệu cá nhân |

## 2. Bảng cấu hình và tham số sử dụng

| Mã | Tên | Giá trị dùng trong module M3 | Nguồn |
|---|---|---|---|
| C3 | Ma trận phê duyệt | Mức sàn: ≤ 1.000.000đ và không thay đổi sổ sách → 1 cấp; > 1.000.000đ → 2 cấp; mọi thay đổi sổ sách (kể cả xóa nợ) → 2 cấp. Mức cửa hàng (bộ mẫu): cấp 1 Quản lý, cấp 2 Chủ cửa hàng. Số cấp và vai trò từng cấp đọc tại thời điểm hồ sơ vào "Chờ duyệt" (phiên bản ma trận) | Mục 6 quy ước; BRD 10.5.4 |
| C4 | Chứng từ khi đóng | Tiền về đủ: dòng sao kê khớp (hệ thống tự gắn). Xóa nợ: quyết định đã duyệt + phản hồi của bên giữ tiền. Hoàn tiền cho khách: chứng từ hoàn tiền + quyết định đã duyệt | Mục 8 quy ước; BRD 10.9 |
| C5 | Mã nguyên nhân → vai trò phụ trách | `carrier_ops`, `payment_ops`, `marketplace_ops`, `bank_recon`, `merchant_finance` → Kế toán; `store_ops` → Quản lý. Nhóm việc giữ làm nhãn | Mục 8 quy ước; BRD 10.9 |
| P-01 | Ngày đánh giá chuẩn | 02/12/2026 (chế độ chuẩn); mốc mô phỏng T3: 04/12/2026 (F-12, P1) | BRD 8.4, 6.3 |
| P-05 | Mức sàn ngưỡng phê duyệt | 1.000.000đ (ngân hàng đặt; cửa hàng không sửa) | Mục 6 quy ước |
| P-12 | Ma trận phê duyệt hai tầng | Theo mục 6 quy ước; luật cứng 1–5 | Mục 9 quy ước |
| P-17 | Khớp chuyển khoản | Tiêu chí khớp: số tiền, thời điểm, tên người chuyển; dùng cho TRANSFER_UNMATCHED (QT-04) | BRD 10.4 |

Cần xác nhận: giá trị số của P-05 và P-17 trong bảng C6 bộ mẫu (bên xác nhận: nhóm Backend) — tài liệu trích chỉ nêu ngưỡng và tiêu chí, không nêu mã phiên bản.

## 3. Quy tắc nghiệp vụ chi tiết

### R-M3-01 — Mở hồ sơ cho ngoại lệ

- Nội dung: Hệ thống mở hồ sơ khi kết quả luật M2 xác định `is_exception = 1`. Đơn `NONE` và `IN_TRANSIT` không mở hồ sơ.
- Điều kiện: `is_exception = 1` và `loss_stage` khác `NONE`, `IN_TRANSIT`.
- Dữ liệu gắn vào hồ sơ khi mở: mã đơn, mã cửa hàng, mã nguyên nhân (`loss_stage`), hướng xử lý (`huong_xu_ly` do M2 gán theo D-15), nhóm việc (`default_owner`), vai trò phụ trách theo C5, số cần thu/số phải hoàn/số theo luật, hành động theo bảng QT, số cấp theo C3.
- Trạng thái đầu tiên: "Phát hiện" (ST-1), do hệ thống chuyển.
- BR liên quan: BR-16, BR-15; QT-05; C5.
- Ví dụ: ORD-00047 → `COD_NOT_REMITTED`, hướng Thu về, nhóm việc `carrier_ops`, vai trò phụ trách Kế toán. ORD-00373 → `DUPLICATE_CAPTURE`, hướng Hoàn trả, `payment_ops`, Kế toán. ORD-02186 → `IN_TRANSIT`, không mở hồ sơ.

### R-M3-02 — Chi tiết đơn hiển thị được dòng gốc

- Nội dung: Màn hình SC-3 hiển thị dòng dữ liệu gốc, công thức tính, bằng chứng, mã nguyên nhân cho mọi con số của đơn.
- Điều kiện: mọi số tiền, ngày, mã hiển thị phải có tham chiếu tới dòng gốc (tệp nạp hoặc dòng sao kê) và công thức của bộ luật.
- Dữ liệu: số tiền ròng; ngày tiền về dự kiến (F-02a); số cần thu/đòi; ưu tiên.
- BR liên quan: BR-05; F-02a.
- Ví dụ: ORD-00047: COD thu 436.000đ, phí hãng 17.540đ → số cần đòi 418.460đ; ngày tiền về dự kiến 14/09/2026, hạn 15/09/2026 (dự kiến + ân hạn P-03), quá hạn từ 16/09/2026.

### R-M3-03 — Vai trò phụ trách theo C5

- Nội dung: Hồ sơ gán vai trò phụ trách từ C5 theo nhóm việc của mã nguyên nhân; nhóm việc giữ nguyên làm nhãn hiển thị.
- Công thức: `vai_tro_phu_trach = C5[nhom_viec]`.
- Bảng tra bộ mẫu:

| Nhóm việc (`default_owner`) | Vai trò phụ trách (C5) |
|---|---|
| `carrier_ops` | Kế toán |
| `payment_ops` | Kế toán |
| `marketplace_ops` | Kế toán |
| `bank_recon` | Kế toán |
| `merchant_finance` | Kế toán |
| `store_ops` | Quản lý |

- Hiệu lực thay đổi C5: hồ sơ mở sau thời điểm đổi gán theo vai trò mới.
- BR liên quan: BR-15; C5.
- Cần xác nhận: hồ sơ đã mở trước thời điểm đổi C5 giữ vai trò đã gán hay cập nhật theo giá trị mới (bên xác nhận: nhóm sản phẩm).

### R-M3-04 — Hành động, đường duyệt và bằng chứng theo bảng 22 mã

- Nội dung: Với mỗi ngoại lệ, hệ thống lấy hành động mặc định, nhóm việc, có thay đổi sổ sách hay không, số cấp mức sàn từ bảng quyết định QT; vai trò phụ trách lấy từ C5; số cấp thực tế lấy từ C3.
- Bảng quyết định (nguồn BRD 10.4):

| QT | Mã (`loss_stage`) | Hành động (gửi cho) | Nhóm việc | Vai trò (C5) | Sửa sổ | Số cấp mức sàn |
|---|---|---|---|---|---|---|
| QT-05 | NONE | Khớp; không mở hồ sơ | – | – | Không | 0 |
| QT-05 | IN_TRANSIT | Theo dõi, chưa truy thu; một người có Q3 xác nhận "chờ đến ngày X" | – | – | Không | 0 duyệt; 1 người Q3 xác nhận "chờ" |
| QT-01 | DUPLICATE_CAPTURE | Hoàn hoặc hủy một giao dịch, hạch toán khoản phải trả (cổng thanh toán) | `payment_ops` | Kế toán | Có | 2 |
| QT-01 | CANCEL_NOT_REFUNDED | Hoàn tiền cho khách; phí cổng có thể không được trả lại (cổng thanh toán) | `merchant_finance` | Kế toán | Có | 2 |
| QT-03 | COD_NOT_REMITTED | Đối soát vận đơn, yêu cầu bảng kê nộp tiền; số truy là tiền COD sau phí hãng (hãng vận chuyển) | `carrier_ops` | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SETTLEMENT_LATE | Mở tra soát, theo dõi đến khi tiền về hoặc có biên bản nợ (nhà cung cấp) | `payment_ops` | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PROVIDER_HOLD | Bổ sung chứng từ theo lý do giữ tiền, theo dõi ngày nhả (nhà cung cấp) | `payment_ops` | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PAYOUT_NETTING | Khiếu nại kèm mốc giờ giao hàng, yêu cầu hoàn phạt (sàn) | `marketplace_ops` | Kế toán | Không (có nếu ghi nhận chi phí khi bị từ chối) | 1; 2 nếu vượt P-05 hoặc sửa sổ |
| QT-03 | FEE_OVERCHARGE | Tách phần phí đúng hợp đồng và phần vượt; khiếu nại phần vượt | `payment_ops` | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SHIPPING_OMITTED | Yêu cầu trả bổ sung đúng phí vận chuyển đã thu | `payment_ops` | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PARTIAL_PAYMENT | Công nợ khách: thu nốt phần thiếu, hoặc xuất điều chỉnh nếu chấp nhận giảm giá | `merchant_finance` | Kế toán | Có nếu điều chỉnh | 1; 2 nếu điều chỉnh sổ hoặc vượt P-05 |
| QT-03 | FALSE_PAYMENT_SUCCESS | Đối chiếu nhật ký máy với cổng; thu lại khách hoặc ghi nhận thất thoát | `payment_ops` | Kế toán | Có nếu ghi nhận thất thoát | 1; 2 nếu ghi nhận thất thoát hoặc vượt P-05 |
| QT-02 | CHARGEBACK | Lập hồ sơ giao hàng và hóa đơn, khiếu nại trong hạn phản hồi, dự phòng số tiền đã bị trừ (ngân hàng nhận thanh toán, mạng thẻ) | `payment_ops` | Kế toán | Có (dự phòng) | 2 |
| QT-04 | TRANSFER_UNMATCHED | Khớp theo số tiền, thời điểm, tên người chuyển (P-17); cấn công nợ; không thu khách lần hai | `bank_recon` | Kế toán | Có | 2 |
| QT-04 | ORDER_MAPPING_ERROR | Sửa liên kết theo mã tham chiếu của cổng, mở lại công nợ đúng đơn chưa được trả | `payment_ops` | Kế toán | Có | 2 |
| QT-04 | FEE_NOT_ACCRUED | Hạch toán phí theo đợt quyết toán, cấn công nợ; không khiếu nại | `merchant_finance` | Kế toán | Có | 2 |
| QT-04 | COMMISSION_NOT_ACCRUED | Hạch toán hoa hồng theo dòng quyết toán, đóng công nợ | `merchant_finance` | Kế toán | Có | 2 |
| QT-04 | WITHHOLDING_NOT_ACCRUED | Hạch toán khoản khấu trừ theo dòng quyết toán (biểu trong dữ liệu là giả lập) | `merchant_finance` | Kế toán | Có | 2 |
| QT-04 | PLATFORM_SUBSIDY_MISSING | Ghi nhận doanh thu trợ giá sàn, kết chuyển khoản thừa | `merchant_finance` | Kế toán | Có | 2 |
| QT-04 | REFUND_NOT_SYNCED | Ghi nhận hoàn tiền, giảm doanh thu và VAT, đối chiếu phần phí không được hoàn | `merchant_finance` | Kế toán | Có | 2 |
| QT-04 | STALE_FEE_SCHEDULE | Cập nhật biểu phí nội bộ từ 15/10/2026, hạch toán phần chênh; không khiếu nại MoMo | `merchant_finance` | Kế toán | Có | 2 |
| Ngoài đối soát sâu | CASH_DRAWER_SHORT | Truy ca thu ngân, bồi hoàn hoặc ghi nhận thiếu quỹ; trong MVP chỉ hiện chênh két, nhãn "chưa đối soát" | `store_ops` | Quản lý | Không (trong MVP) | 0 trong MVP |

- Hướng xử lý theo mã nguyên nhân: gán theo D-15 và tính số theo dõi tại R-M3-06.
- CHARGEBACK (D-20): ngân hàng nhận thanh toán thẻ (acquirer) xử lý tranh chấp; trong MVP là bên ngoài hệ thống, giả lập như bên thứ ba. DOSANA chuẩn bị hồ sơ bằng chứng, đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận; không thêm vai trò mới.
- BR liên quan: BR-15; C3, C5; P-05.

### R-M3-05 — Vòng đời bảy trạng thái

- Nội dung: Hồ sơ chỉ chuyển trạng thái theo bảng dưới; mọi chuyển trạng thái do người thực hiện phải kiểm mã trạng thái hiện tại (lệch trả 409).
- Mã trạng thái:

| Mã | Trạng thái hiển thị | Ghi chú |
|---|---|---|
| ST-1 | Phát hiện | Hồ sơ vừa mở |
| ST-2 | Chờ duyệt | Hiển thị kèm cấp: "Chờ duyệt cấp 1", "Chờ duyệt cấp 2" |
| ST-3 | Đã duyệt | Đủ số cấp theo ma trận |
| ST-4 | Đã gửi | Người duyệt cấp cuối bấm gửi; nội dung gửi theo hướng dòng tiền (R-M3-06) |
| ST-5 | Đang theo dõi | Tự động sau khi gửi; theo dõi số theo dõi của hướng |
| ST-6 | Chờ xác nhận đóng | Số theo dõi = 0 hoặc có quyết định xử lý phần còn lại đã duyệt |
| ST-7 | Đã đóng | Người có Q4 xác nhận, đủ chứng từ C4 |

- Bảng chuyển trạng thái:

| Từ | Sang | Điều kiện | Người thực hiện |
|---|---|---|---|
| – | Phát hiện | Luật xác định ngoại lệ (không gồm NONE, IN_TRANSIT; CASH_DRAWER_SHORT không mở hồ sơ trong MVP) | Hệ thống |
| Phát hiện | Chờ duyệt | Có nháp (AI soạn; người có Q2 sửa nếu cần); luật đã kiểm lại số liệu; hệ thống tra ma trận ra số cấp | Hệ thống |
| Chờ duyệt | Phát hiện | Từ chối ở bất kỳ cấp nào, kèm lý do | Người có Q3 |
| Chờ duyệt | Đã duyệt | Đủ số cấp theo ma trận, thỏa luật cứng | Người có Q3 |
| Đã duyệt | Đã gửi | Người duyệt cấp cuối bấm gửi theo hướng: Thu về gửi yêu cầu cho bên giữ tiền; Hoàn trả gửi lệnh hoàn cho cổng thanh toán; Chỉnh sổ chuyển bút toán đề xuất cho người ghi sổ | Người có Q3 |
| Đã gửi | Đang theo dõi | Tự động sau khi gửi | Hệ thống |
| Đang theo dõi | Đang theo dõi | Số theo dõi > 0 (kể cả tiền về một phần, hoàn một phần, chênh sổ còn lại; kể cả khi đã có "Hãng đã phản hồi") | Hệ thống |
| Đang theo dõi | Chờ xác nhận đóng | Số theo dõi = 0, hoặc có quyết định xử lý phần còn lại đã duyệt theo ma trận (dòng thay đổi sổ sách) | Hệ thống |
| Chờ xác nhận đóng | Đã đóng | Người có Q4 xác nhận; đủ chứng từ theo C4 theo hướng dòng tiền | Người có Q4 |

- Ba hướng dòng tiền (Thu về, Hoàn trả, Chỉnh sổ) giữ nguyên 7 trạng thái.
- Khoản còn trong hạn IN_TRANSIT và NONE không mở hồ sơ; CASH_DRAWER_SHORT chỉ hiển thị chênh két, không mở hồ sơ trong MVP.

- BR liên quan: BR-16; mục 7 quy ước.

### R-M3-06 — Số theo dõi theo hướng dòng tiền

- Nội dung: Hồ sơ có trường "Hướng xử lý" (Thu về, Hoàn trả, Chỉnh sổ) do M2 gán theo mã nguyên nhân (D-15); luật tính số theo dõi theo hướng.
- Công thức:
  - Thu về (`con_thieu`): `con_thieu = so_can_thu − so_da_ve_theo_sao_ke`. "Đã gửi" = đã gửi yêu cầu cho bên giữ tiền. Áp dụng cho COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, FEE_OVERCHARGE, SHIPPING_OMITTED, PARTIAL_PAYMENT, FALSE_PAYMENT_SUCCESS, CHARGEBACK.
  - Hoàn trả (`con_phai_hoan`): `con_phai_hoan = so_phai_hoan_cho_khach − so_da_hoan_theo_chung_tu`. Chứng từ hoàn là bảng `refunds` hoặc giao dịch hoàn trên cổng. "Đã gửi" = đã gửi lệnh hoàn cho cổng thanh toán. Áp dụng cho DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED.
  - Chỉnh sổ (`con_chenh_so`): `con_chenh_so` = chênh lệch giữa sổ và số theo luật. "Đã gửi" = đã chuyển bút toán đề xuất cho người ghi sổ (hệ thống và AI không ghi sổ); hệ thống đối chiếu lại ở lần nạp dữ liệu sau. Áp dụng cho TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED, STALE_FEE_SCHEDULE.
- Điều kiện áp dụng: hồ sơ ở "Đã gửi", "Đang theo dõi", "Chờ xác nhận đóng" (sau khi gửi).
- Kết quả: số theo dõi > 0 → giữ "Đang theo dõi" (kể cả tiền về một phần, hoàn một phần, chênh sổ còn lại); số theo dõi = 0 → "Chờ xác nhận đóng" (cùng R-M3-08).
- P1: nạp dữ liệu mới (M1) → hệ thống tính lại số theo dõi tự động, không cần thao tác người.
- Ví dụ ORD-00047 (Thu về): cần thu 418.460đ; sao kê ghi 0đ → 418.460đ; ghi 300.000đ → 118.460đ, "Đang theo dõi"; ghi đủ → 0đ, "Chờ xác nhận đóng".
- Ví dụ ORD-00373 (Hoàn trả): số phải hoàn cho khách 931.000đ (D-12; phí cổng 8.193đ không được hoàn); chưa có chứng từ hoàn → còn phải hoàn 931.000đ, "Đang theo dõi"; có chứng từ hoàn tiền và quyết định hoàn tiền đã duyệt → "Chờ xác nhận đóng".
- BR liên quan: BR-16; US-09.
- Cần xác nhận: xử lý khi `so_da_ve_theo_sao_ke > so_can_thu` (kẹp 0 hay mở ngoại lệ thừa) (bên xác nhận: nhóm bộ luật).

### R-M3-07 — Trường "Hãng đã phản hồi"

- Nội dung: Hồ sơ lưu ngày và nội dung phản hồi của bên giữ tiền; người có Q2 ghi nhận.
- Dữ liệu: `ngay_phan_hoi` (ISO 8601), `noi_dung_phan_hoi`.
- Ảnh hưởng trạng thái: không đổi trạng thái, không đổi số theo dõi.
- Không cho ghi khi hồ sơ ở "Đã đóng" (409).
- BR liên quan: BR-16; QT-03 `COD_NOT_REMITTED`.
- Ví dụ: J&T phản hồi sau khi hồ sơ ORD-00047 ở "Đang theo dõi"; lưu trường, trạng thái giữ "Đang theo dõi", còn thiếu giữ 418.460đ.

### R-M3-08 — Chuyển "Chờ xác nhận đóng"

- Nội dung: Hồ sơ rời "Đang theo dõi" sang "Chờ xác nhận đóng" chỉ khi số theo dõi = 0 hoặc có quyết định xử lý phần còn lại đã duyệt. Ba hướng dòng tiền giữ nguyên 7 trạng thái.
- Điều kiện 1 (số theo dõi = 0): Thu về `con_thieu = 0` theo sao kê; Hoàn trả `con_phai_hoan = 0` theo chứng từ hoàn; Chỉnh sổ `con_chenh_so = 0` theo đối chiếu lại sổ. Chứng từ C4 tương ứng được hệ thống tự gắn khi đủ.
- Điều kiện 2 (xử lý phần còn lại): quyết định xóa nợ, hoàn tiền cho khách hoặc quyết định chỉnh sổ đã duyệt theo ma trận ở dòng thay đổi sổ sách; bộ mẫu 2 cấp; quyết định gửi qua M4.
- Ví dụ ORD-00047 (Thu về): còn thiếu 118.460đ; J&T từ chối phần còn lại; quyết định xóa nợ 118.460đ đủ 2 cấp → "Chờ xác nhận đóng" (còn thiếu hiển thị 118.460đ kèm nhãn "đã có quyết định xử lý").
- Ví dụ ORD-00373 (Hoàn trả): còn phải hoàn 931.000đ; có chứng từ hoàn tiền và quyết định hoàn tiền đã duyệt đủ 2 cấp → "Chờ xác nhận đóng"; đóng khi người có Q4 xác nhận (R-M3-09).
- BR liên quan: BR-16, BR-21; C3, C4.

### R-M3-09 — Đóng hồ sơ bằng xác nhận của người có Q4

- Nội dung: Hồ sơ chỉ đóng khi người có Q4 xác nhận tại trạng thái "Chờ xác nhận đóng" và đủ chứng từ C4.
- Điều kiện: trạng thái = "Chờ xác nhận đóng"; phiên có Q4; đủ chứng từ theo bảng C4.
- Chứng từ theo C4:

| Trường hợp được đóng | Điều kiện vào "Chờ xác nhận đóng" | Chứng từ bắt buộc (C4, bộ mẫu) |
|---|---|---|
| Thu về: tiền về đủ | Còn thiếu = 0 theo sao kê | Dòng sao kê khớp (hệ thống tự gắn) |
| Thu về: xóa nợ phần còn thiếu | Quyết định xóa nợ đã duyệt theo ma trận (2 cấp) | Quyết định đã duyệt + phản hồi của bên giữ tiền |
| Hoàn trả: hoàn tiền cho khách (ví dụ ORD-00373) | Số còn phải hoàn = 0 theo chứng từ hoàn, hoặc quyết định hoàn tiền đã duyệt theo ma trận (2 cấp) | Chứng từ hoàn tiền + quyết định đã duyệt |
| Chỉnh sổ | Số còn chênh sổ = 0 theo đối chiếu lại, hoặc quyết định chỉnh sổ đã duyệt theo ma trận (2 cấp) | Bút toán đã ghi khớp (dòng `gl_journal` mới) + quyết định đã duyệt |

- ORD-00373 (Hoàn trả): còn phải hoàn 931.000đ; đóng khi có chứng từ hoàn tiền và quyết định hoàn tiền đã duyệt, người có Q4 xác nhận.

- Thiếu chứng từ: từ chối, trả 422, nêu danh sách chứng từ còn thiếu.
- Không có đường tự đóng ở mọi trường hợp, kể cả khi còn thiếu = 0 và không có tài khoản nào xác nhận.
- Khoản còn thiếu không rời danh sách việc trước khi hồ sơ "Đã đóng".
- BR liên quan: BR-16; C4; US-09.

### R-M3-10 — AI luồng L1: giải thích và soạn nháp

- Nội dung: Tại SC-3, AI giải thích nguyên nhân bằng tiếng Việt dễ hiểu và soạn nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng từ dữ kiện do luật tính.
- Đầu vào: kết quả luật của một đơn, dữ liệu đã che (không tên, không số điện thoại người mua).
- Đầu ra: giải thích; nháp; bằng chứng; độ tin cậy do luật tính (Cao, Vừa, Thấp).
- Ca mơ hồ nhiều nguyên nhân: đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy; không khẳng định một nguyên nhân duy nhất.
- Ví dụ minh họa D-18 (không lấy từ dữ liệu của Ban tổ chức): khoản báo có chưa gắn đơn (TRANSFER_UNMATCHED) khớp số tiền với hai đơn trong cửa sổ P-17, luật không tự ghép. Luật liệt kê ứng viên và tín hiệu (số tiền, thời điểm, tên người chuyển); AI L1 xếp hạng giả thuyết và giải thích bằng chứng; độ tin cậy Cao, Vừa, Thấp do luật tính theo số tín hiệu khớp; người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên đi qua ma trận hai cấp; AI không đổi mã nguyên nhân, không tự ghép.
- Thiếu bằng chứng: nêu rõ thiếu bằng chứng.
- Nháp chỉ được lưu, không được gửi; không có đường gửi tự động.
- Nhãn khung AI L1: "Do AI soạn, cần người duyệt"; trạng thái lỗi hiển thị dòng "AI không phản hồi: số liệu của luật vẫn hiển thị".
- AI không phản hồi: màn hình vẫn hiện số liệu của luật; API AI trả 503, số liệu luật vẫn trả bình thường.
- AI không có quyền ghi: tài khoản dịch vụ AI không gọi được API ghi.
- BR liên quan: BR-17, BR-18, BR-20; F-05, F-07; US-06.

### R-M3-11 — Luật kiểm lại đầu ra AI và nháp người sửa

- Nội dung: Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra AI; mọi giá trị phải khớp giá trị luật của đơn.
- Đầu ra AI lệch: chặn nháp, không lưu thành nháp hợp lệ, màn hình hiện giá trị của luật.
- Người có Q2 sửa nháp làm số tiền khác giá trị luật: lần lưu bị chặn; hồ sơ không chuyển "Chờ duyệt".
- Nháp hợp lệ: được lưu; khi đủ điều kiện, hệ thống tra ma trận (C3) và chuyển "Chờ duyệt" (ST-2) kèm số cấp.
- BR liên quan: BR-17, BR-18, BR-20; F-07; US-06, US-09.
- Cần xác nhận: danh sách trường được phép sửa trong nháp mà không bị coi là lệch số liệu (bên xác nhận: nhóm bộ luật).

### R-M3-12 — Duyệt theo ma trận và gửi

- Nội dung: Hồ sơ "Chờ duyệt" cần đủ số cấp theo phiên bản ma trận tại thời điểm vào trạng thái; mỗi cấp do một tài khoản khác nhau thực hiện.
- Số cấp bộ mẫu: ≤ 1.000.000đ không thay đổi sổ sách → 1 cấp (Quản lý); > 1.000.000đ hoặc mọi thay đổi sổ sách → 2 cấp (Quản lý, Chủ cửa hàng).
- Luật cứng: AI không duyệt, không gửi; các cấp cùng hồ sơ do tài khoản khác nhau; tài khoản đã sửa nháp không duyệt cấp cuối; không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N".
- Người duyệt cấp cuối bấm gửi theo hướng dòng tiền (R-M3-06): Thu về gửi yêu cầu cho bên giữ tiền; Hoàn trả gửi lệnh hoàn cho cổng thanh toán; Chỉnh sổ chuyển bút toán đề xuất cho người ghi sổ (hệ thống và AI không ghi sổ); sau gửi tự chuyển "Đang theo dõi".
- Từ chối bất kỳ cấp nào kèm lý do → quay về "Phát hiện".
- Ví dụ: ORD-00047 → 1 cấp, Quản lý; ORD-00373 → 2 cấp (Quản lý, Chủ cửa hàng); ORD-01646 (2.483.020đ) → 2 cấp, cửa hàng chỉ có một tài khoản Q3 → dừng "Chờ duyệt cấp 2".
- BR liên quan: BR-21; mục 6 quy ước; US-07.

### R-M3-13 — Phân quyền và phạm vi cửa hàng

- Nội dung: Backend kiểm quyền tại mọi API ghi; phạm vi cửa hàng lấy từ phiên đăng nhập, không nhận `merchant_id` từ client.
- Quyền dùng ở M3: Q1 xem; Q2 "Sửa nháp và nhập liệu" gồm sửa nháp, tạo nháp thủ công, ghi nhận "Hãng đã phản hồi"; Q3 xác nhận "chờ" với IN_TRANSIT trên SC-3 qua API M2 (không phải duyệt), duyệt và gửi; Q4 đóng hồ sơ.
- Vai trò mẫu: Kế toán (Q1, Q2); Quản lý (Q1, Q3, Q4); Chủ cửa hàng (Q1–Q5).
- RM: chỉ xem SC-1, SC-5, SC-10; không có quyền truy cập SC-3.
- Thiếu quyền gọi API ghi: 403; ghi nhật ký lần bị chặn.
- BR liên quan: BR-33, BR-26; mục 5 quy ước.

### R-M3-14 — Nhật ký kiểm toán

- Nội dung: Mọi thao tác ghi của M3 (lưu nháp, ghi nhận "Hãng đã phản hồi", xác nhận "chờ", xác nhận đóng, lần bị chặn quyền) ghi nhật ký kiểm toán chỉ ghi thêm.
- Dữ liệu nhật ký: thời điểm, tài khoản từ phiên, cửa hàng, mã hồ sơ, hành động, trạng thái trước – sau, lý do (nếu có).
- BR liên quan: BR-22; F-09; mục 6 luật cứng 4.

### R-M3-15 — Ngày đánh giá và chế độ mô phỏng

- Nội dung: Số liệu hồ sơ phản ánh lần chạy đối soát theo ngày đánh giá P-01 (02/12/2026, chế độ chuẩn). Chế độ mô phỏng F-12 (mốc T3: 04/12/2026) không ghi đè chế độ chuẩn.
- Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung (M2), áp dụng cho mọi màn hình đọc kết quả đối soát; SC-3 không có ô chọn mô phỏng riêng. Trong chế độ mô phỏng mọi thao tác ghi bị vô hiệu, API trả 409 `INVALID_STATE`.
- BR liên quan: BR-16; BRD 6.3 (F-12, P1).

### R-M3-16 — Xác nhận "chờ" với khoản IN_TRANSIT

- Nội dung: Khoản IN_TRANSIT không mở hồ sơ và không bị truy thu trước hạn; một người có Q3 xác nhận "chờ đến ngày X" trên SC-3 (không phải duyệt, không đi qua SC-4), gọi `POST /api/v1/orders/{order_id}/hold-confirmation` của module M2 (UC-06).
- Dữ liệu: mã đơn, ngày chờ đến, ghi chú; lưu vết nhật ký.
- Ví dụ: ORD-02186 (GHTK, COD 134.000đ, phí hãng 13.010đ, 120.990đ đang về; ngày tiền về dự kiến 02/12/2026, hạn 03/12/2026) → nhãn "Chưa tới hạn, không đòi"; sau 03/12/2026 chưa có tiền thì M2 chuyển Quá hạn khi chạy mô phỏng F-12 (T3: 04/12/2026).
- BR liên quan: BR-19; QT-05.

### R-M3-17 — Trạng thái theo tầng P0 và P1

| Hạng mục | P0 | P1 |
|---|---|---|
| Chi tiết đơn, 7 trạng thái, "Hãng đã phản hồi", số theo dõi theo hướng dòng tiền, vai trò phụ trách C5, chứng từ C4 | Có | Có |
| Tính lại "còn thiếu" tự động khi nạp sao kê mới | Không (tính khi mở hồ sơ) | Có |
| AI L1 | Có | Có |
| F-17 đo hiệu quả thu hồi | Không | Không (P2, Won't) |

## 4. Dữ liệu vào

| Hành động | Trường | Kiểu | Bắt buộc | Nguồn | Ghi chú |
|---|---|---|---|---|---|
| Mở hồ sơ | `order_id` | chuỗi | Có | M2 | Mã đơn |
| Mở hồ sơ | `loss_stage` | chuỗi | Có | M2 | Một trong 22 mã; NONE, IN_TRANSIT không mở |
| Mở hồ sơ | `default_owner` | chuỗi | Có | M2 | Nhóm việc, giữ làm nhãn |
| Mở hồ sơ | `so_can_thu` | số nguyên VND | Có | M2 | Số cần thu/đòi của hồ sơ (hướng Thu về) |
| Mở hồ sơ | `huong_xu_ly` | chuỗi | Có | M2 | `thu_ve`, `hoan_tra`, `chinh_so`; gán theo mã nguyên nhân (D-15) |
| Mở hồ sơ | `so_phai_hoan_cho_khach` | số nguyên VND | Có với hướng Hoàn trả | M2 | Số phải hoàn cho khách; ví dụ ORD-00373: 931.000đ (D-12) |
| Xem chi tiết | `case_id` | chuỗi | Có | Đường dẫn | Phạm vi cửa hàng từ phiên |
| Gọi AI L1 | `case_id`, `order_id` | chuỗi | Có | SC-3 | Chỉ đọc dữ liệu đã che |
| Lưu nháp | `tieu_de`, `noi_dung`, `so_tien` | chuỗi, chuỗi, số nguyên VND | Có | Người Q2 hoặc AI | Số tiền phải khớp giá trị luật |
| Lưu nháp | `loai_nhap` | chuỗi | Có | Người Q2 | `khieu_nai`, `doi_tien`, `hoan_tien`, `chinh_so` |
| Lưu nháp | `bang_chung` | mảng tham chiếu | Có | Luật | Tham chiếu dòng gốc, sao kê, chứng từ |
| Ghi "Hãng đã phản hồi" | `ngay_phan_hoi` | ngày ISO 8601 | Có | Người Q2 | Giờ Việt Nam |
| Ghi "Hãng đã phản hồi" | `noi_dung_phan_hoi` | chuỗi | Có | Người Q2 | Tối đa 2.000 ký tự (Cần xác nhận: giới hạn độ dài, nhóm Backend) |
| Xác nhận "chờ" | `order_id`, `cho_den_ngay` | chuỗi, ngày | Có | Người Q3 | Chỉ IN_TRANSIT; không mở hồ sơ; gửi tới POST /api/v1/orders/{order_id}/hold-confirmation (M2) |
| Xác nhận đóng | `case_id`, `ghi_chu` | chuỗi, chuỗi | Có, không | Người Q4 | Không nhận `merchant_id` từ client |

## 5. Dữ liệu ra

| Trường | Kiểu | Nguồn | Ghi chú |
|---|---|---|---|
| `case_id` | chuỗi | Hệ thống | Mã hồ sơ |
| `order_id` | chuỗi | M2 | Ví dụ ORD-00047 |
| `merchant_id` | chuỗi | Phiên/M2 | Ví dụ MCH-018 |
| `trang_thai` | chuỗi | R-M3-05 | ST-1…ST-7 |
| `cap_cho_duyet` | số nguyên | C3 | Chỉ khi `trang_thai` = "Chờ duyệt"; hiển thị "Chờ duyệt cấp N" |
| `so_cap` | số nguyên | C3 | 1 hoặc 2 theo ma trận |
| `ma_nguyen_nhan` | chuỗi | M2 | Ví dụ COD_NOT_REMITTED |
| `nhom_viec` | chuỗi | M2 | `default_owner`, giữ làm nhãn |
| `vai_tro_phu_trach` | chuỗi | C5 | Kế toán hoặc Quản lý |
| `hanh_dong` | chuỗi | QT | Theo bảng 22 mã |
| `so_can_thu` | số nguyên VND | M2 | Ví dụ 418.460 |
| `so_da_ve_theo_sao_ke` | số nguyên VND | M1 | Ví dụ 300.000 |
| `huong_xu_ly` | chuỗi | M2 | `thu_ve`, `hoan_tra`, `chinh_so` (D-15) |
| `so_theo_doi` | số nguyên VND | R-M3-06 | Giá trị theo dõi của hướng đang áp dụng |
| `con_thieu` | số nguyên VND | R-M3-06 | Hướng Thu về: `so_can_thu − so_da_ve_theo_sao_ke`; ví dụ 118.460 |
| `so_phai_hoan_cho_khach` | số nguyên VND | M2 | Hướng Hoàn trả; ví dụ ORD-00373: 931.000đ (D-12) |
| `so_da_hoan_theo_chung_tu` | số nguyên VND | M1 | Hướng Hoàn trả; theo bảng `refunds` hoặc giao dịch hoàn trên cổng |
| `con_phai_hoan` | số nguyên VND | R-M3-06 | `so_phai_hoan_cho_khach − so_da_hoan_theo_chung_tu` |
| `con_chenh_so` | số nguyên VND | R-M3-06 | Chênh lệch giữa sổ và số theo luật (hướng Chỉnh sổ) |
| `co_quyet_dinh_xu_ly` | đúng/sai | M4 | Quyết định xóa nợ/hoàn tiền đã duyệt |
| `hang_da_phan_hoi` | đối tượng | R-M3-07 | `ngay_phan_hoi`, `noi_dung_phan_hoi`; rỗng nếu chưa có |
| `chung_tu` | mảng | C4 | Loại, trạng thái (đã có/thiếu), tham chiếu |
| `dong_goc` | mảng | M1/M2 | Dòng dữ liệu gốc của mọi con số |
| `cong_thuc` | mảng | Bộ luật | Công thức tính của F-02a, số cần thu, còn thiếu |
| `bang_chung` | mảng | Bộ luật | Tham chiếu và độ tin cậy (Cao, Vừa, Thấp) |
| `nhap` | đối tượng | AI/người Q2 | Nội dung, người sửa cuối, trạng thái lưu; không chứa dữ liệu cá nhân người mua |
| `giai_thich_ai` | đối tượng | AI L1 | Văn bản giải thích, giả thuyết xếp hạng, độ tin cậy |
| `lich_su` | mảng | Nhật ký | Trạng thái, thời điểm, tài khoản, lý do |

## 6. Ca biên và xử lý lỗi

| Mã | Tình huống | Kết quả mong đợi | BR/UC |
|---|---|---|---|
| E-M3-01 | Đầu ra AI có số tiền khác giá trị luật | Chặn nháp; màn hình hiện giá trị của luật; không lưu thành nháp hợp lệ | BR-17, BR-18; US-06 |
| E-M3-02 | Dịch vụ AI không phản hồi | Màn hình vẫn hiện số liệu của luật; API AI trả 503 | BR-17; US-06 |
| E-M3-03 | Người có Q2 sửa số tiền trong nháp khác giá trị luật rồi lưu | Từ chối lưu (422 `BUSINESS_RULE_VIOLATION`, `details.gia_tri_luat`); hồ sơ không chuyển "Chờ duyệt" | BR-17; US-06 |
| E-M3-04 | Ghi nhận "Hãng đã phản hồi" khi hồ sơ "Đang theo dõi" | Lưu trường; trạng thái và còn thiếu không đổi | BR-16; US-09 |
| E-M3-05 | Sao kê về một phần 300.000đ trên 418.460đ | Còn thiếu 118.460đ; giữ "Đang theo dõi"; vẫn trong danh sách việc | BR-16; US-09 |
| E-M3-06 | Sao kê ghi đủ phần còn lại | Còn thiếu 0đ; chuyển "Chờ xác nhận đóng"; dòng sao kê khớp tự gắn làm chứng từ C4 | BR-16; US-09 |
| E-M3-07 | Xóa nợ phần còn thiếu chưa đủ 2 cấp | Hồ sơ chưa chuyển "Chờ xác nhận đóng" | BR-16, BR-21; US-09 |
| E-M3-08 | Xác nhận đóng khi thiếu chứng từ C4 (ví dụ thiếu "phản hồi của bên giữ tiền") | Từ chối 422 `BUSINESS_RULE_VIOLATION`; nêu chứng từ còn thiếu ở `details.chung_tu_con_thieu` | BR-16; US-09 |
| E-M3-09 | Tài khoản không có Q4 bấm xác nhận đóng | Từ chối 403 `PERMISSION_DENIED` (`details.required = Q4`); ghi nhật ký lần bị chặn | BR-33; US-09 |
| E-M3-10 | Còn thiếu = 0 và không tài khoản nào xác nhận | Hồ sơ giữ "Chờ xác nhận đóng" vô thời hạn; không có đường tự đóng | BR-16; US-09 |
| E-M3-11 | Hồ sơ "Chờ duyệt" cần 2 cấp nhưng cửa hàng chỉ có một tài khoản Q3 | Dừng ở "Chờ duyệt cấp 2"; hiển thị trạng thái đó | BR-21; luật cứng 2, 5; ORD-01646 |
| E-M3-12 | Một tài khoản duyệt hai cấp cùng hồ sơ | Từ chối 403 `HARD_RULE_VIOLATION` (`details.rule = 2`) | BR-21 |
| E-M3-13 | Tài khoản đã sửa nháp duyệt cấp cuối | Từ chối 403 `HARD_RULE_VIOLATION` (`details.rule = 3`) | BR-21 |
| E-M3-14 | Từ chối duyệt không kèm lý do | Từ chối 400 `VALIDATION_ERROR` | BR-21; SC-4 |
| E-M3-15 | AI hoặc tài khoản dịch vụ AI gọi API ghi | Từ chối 403 `HARD_RULE_VIOLATION` (`details.rule = 1`, AI không có quyền ghi) | BR-20 |
| E-M3-16 | Gọi API ghi với `merchant_id` khác cửa hàng trong phiên | Từ chối 403 `CROSS_TENANT_DENIED`; không nhận `merchant_id` từ client cho API ghi | BR-33 |
| E-M3-17 | Hồ sơ không tồn tại hoặc khác cửa hàng | 404 `NOT_FOUND` hoặc 403 `CROSS_TENANT_DENIED` | BR-33 |
| E-M3-18 | Thao tác trên hồ sơ sai trạng thái (ví dụ đóng khi "Đang theo dõi") | 409 | BR-16 |
| E-M3-19 | Đơn IN_TRANSIT chưa tới hạn | Không mở hồ sơ; nhãn "Chưa tới hạn, không đòi"; người Q3 xác nhận "chờ" (không phải duyệt) | BR-19; QT-05 |
| E-M3-20 | Hồ sơ có nhiều nguyên nhân khả dĩ | AI đưa giả thuyết xếp hạng kèm bằng chứng và độ tin cậy; luật vẫn giữ kết quả phân loại | BR-17 |
| E-M3-21 | Bằng chứng không đủ | AI nêu rõ thiếu bằng chứng; không bịa số | BR-17; mục 9.6 |
| E-M3-22 | Đổi C5 sau khi hồ sơ đã mở | Hồ sơ mở sau đó gán vai trò mới | BR-15 |
| E-M3-23 | Hồ sơ tranh chấp thẻ (CHARGEBACK, D-20) đã nhập hạn phản hồi | Ngân hàng nhận thanh toán thẻ xử lý tranh chấp; DOSANA chuẩn bị hồ sơ bằng chứng, đếm ngược hạn phản hồi (P-09); cửa hàng duyệt và gửi theo ma trận; danh sách việc hiển thị đếm ngược, xếp theo hạn | US-09 |
| E-M3-24 | Nạp sao kê mới (P1) | "Còn thiếu" tính lại tự động | BR-16; US-09 |
| E-M3-25 | Chứng từ C4 bị đòi bớt hoặc cấu hình C4 nới lỏng | Cần xác nhận: giới hạn "chỉ thêm yêu cầu" (nhóm sản phẩm, VPBank) | BRD 10.9 |
| E-M3-26 | Hồ sơ hoàn trả ORD-00373 chưa có chứng từ hoàn | Còn phải hoàn 931.000đ; giữ "Đang theo dõi"; đóng khi có chứng từ hoàn tiền và quyết định đã duyệt, người có Q4 xác nhận | BR-16; US-09 |

## 7. Giới hạn MVP

1. P0 gồm: chi tiết đơn (BR-05), hành động/vai trò/đường duyệt/bằng chứng theo bảng 22 mã (BR-15), vòng đời 7 trạng thái với "Hãng đã phản hồi" và "Còn thiếu" (BR-16), AI L1 (BR-17, F-05), đóng hồ sơ theo C4.
2. P1 gồm: tự tính lại "còn thiếu" khi nạp sao kê mới.
3. Không phát triển trong Vòng 2: F-17 (đo hiệu quả thu hồi, P2, Won't).
4. Không có đường tự đóng; không có chatbot tự do; AI không duyệt, không gửi, không sửa số.
5. CASH_DRAWER_SHORT trong MVP chỉ hiện chênh két với nhãn "chưa đối soát", không mở luồng truy thu.
6. Chế độ mô phỏng F-12 thuộc M2; M3 chỉ đọc kết quả theo ngày đánh giá, không ghi đè chế độ chuẩn.
7. Số liệu kiểm thử dùng 4 tình huống demo: ORD-00047/MCH-018, ORD-00373/MCH-011, ORD-02186/MCH-018, ORD-01646/MCH-030. Số 300.000đ của ORD-00047 là dữ liệu kịch bản kiểm thử, không có trong bộ dữ liệu Ban tổ chức.
8. Chưa có trong nguồn: trường mã vận đơn của ORD-00047, ORD-00373, ORD-01646 (Cần xác nhận: giá trị trong bộ dữ liệu Ban tổ chức, nhóm dữ liệu); ngưỡng gán độ tin cậy Cao/Vừa/Thấp (Cần xác nhận: nhóm bộ luật).
