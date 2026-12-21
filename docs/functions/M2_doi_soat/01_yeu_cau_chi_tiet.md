# M2. Đối soát – 01. Yêu cầu chi tiết

Tài liệu ghi yêu cầu nghiệp vụ, quy tắc chi tiết, dữ liệu vào và ra, ca biên và giới hạn MVP của module M2. Quy tắc đánh số R-M2-xx để lập trình viên cài đặt không cần hỏi lại; ký hiệu P-xx, C-x, BR-xx, QT-xx, GA-xx theo tài liệu quy ước chung.

## 1. Yêu cầu nghiệp vụ (BR)

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-03 | M2 | Nối khóa nhiều nguồn theo quy tắc đối soát của Ban tổ chức (mục 9.2): `settlements.bank_reference` = `bank_statement.end_to_end_id`; `settlement_lines.provider_txn_id` = `payments.provider_txn_id`; `settlement_lines.channel_order_ref` = `sales_orders.channel_order_ref` (bỏ khoảng trắng đầu, cuối); khi `payments.order_id` và `payments.provider_order_ref` trỏ hai đơn khác nhau thì mã phía cổng (`provider_order_ref`) là nguồn đúng | Must | P0 | Phụ lục C của đề bài; quy tắc đối soát của Ban tổ chức; ND-03, ND-06 | ORD-00373 nối đúng hai giao dịch cổng với một đơn; đơn có `order_id` lệch `provider_order_ref` được gán theo mã phía cổng (ORDER_MAPPING_ERROR) |
| BR-04 | M2 | Tách tiền phi doanh thu (lãi, phí tài khoản, góp vốn, điều chỉnh không gắn đơn, tiền chủ tự nạp theo tài khoản đối ứng đã khai, P-18) khỏi doanh thu. Chuyển khoản chưa rõ nguồn được ghi nhận và phân loại, không loại bỏ; tự ghép theo số tiền và cửa sổ P-17, từ hai ứng viên trở lên thì chuyển người xử lý; cờ tuân thủ chỉ ghi nhật ký nội bộ, cửa hàng không thấy | Must | P0 | Ghi chú nghiệp vụ của đề bài; ND-08, ND-11 | Khoản phi doanh thu không vào tổng thực thu; hai ứng viên cùng số tiền không bị tự ghép |
| BR-07 | M2 | Tính số thực nhận theo hợp đồng cho mọi đơn (phí, hoa hồng, khấu trừ theo tỷ lệ và mức cố định, theo ngày hiệu lực), làm tròn đến đồng | Must | P0 | Đề bài mục 6.2, Phụ lục A; ND-03, ND-04 | Khớp 50/50 đơn practice_set (KPI-01); chạy trọn 2.400 đơn |
| BR-08 | M2 | Tính ngày tiền về dự kiến từng đơn theo ngày làm việc (P-02), giờ chốt và SLA nhà cung cấp (P-04), ân hạn 1 ngày làm việc (P-03); xác định quá hạn theo ngày đánh giá | Must | P0 | Phụ lục A của đề bài; ND-01, ND-02 | Khớp ngày dự kiến của 4 tình huống và practice_set |
| BR-10 | M2 | Theo dõi theo thời gian: "ngày đánh giá" là tham số; chọn mốc ngày hoặc nạp sao kê bổ sung thì trạng thái cập nhật và có cảnh báo; chế độ ghi "Mô phỏng", không ghi đè kết quả chuẩn; chạy lại không tạo cảnh báo trùng; dòng đến trễ hoặc sửa giữ phiên bản. Phạm vi MVP gồm mốc T2 (02/12/2026, chế độ chuẩn) và T3 (04/12/2026, chế độ mô phỏng); nạp sao kê bổ sung là phần cắt đầu tiên khi trễ tiến độ (mục 6.5) | Should | P1 | Điểm nhấn B; ND-02; B3 | ORD-02186 là "Chờ" ở 02/12/2026 và "Quá hạn" khi ngày đánh giá sau 03/12/2026; chế độ chuẩn vẫn IN_TRANSIT (KPI-10) |
| BR-11 | M2 | Phân loại chênh lệch (chậm, mất, thừa, lỗi ghi sổ, còn trong hạn), gán loss_stage và mã nguyên nhân theo bộ 22 mã của Ban tổ chức, chỉ dựa vào loại dòng, mốc thời gian, số tiền, mã giao dịch; không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng; định lượng tiền đang rủi ro (không gồm IN_TRANSIT) | Must | P0 | Đề bài mục 6.2 (Đánh giá); ND-01, ND-09, ND-10 | Đổi mô tả hoặc thứ tự dòng thì kết quả không đổi; 4/4 tình huống đúng mã (KPI-07) |
| BR-14 | M2 | Xếp ưu tiên theo QT-01 đến QT-05, rồi hạn chót gần nhất (hạn khiếu nại, hạn phản hồi tranh chấp thẻ do người xử lý nhập, P-09), tuổi nợ, số tiền; tiền thu thừa của khách luôn đứng đầu; đếm ngược hạn | Must | P0 | Đề bài phần ưu tiên tiền của khách; ND-05, ND-09, ND-10 | ORD-00373 đứng đầu danh sách MCH-011; hồ sơ có hạn xếp đúng thứ tự (KPI-09) |

Yêu cầu liên quan ngoài bảng BR của module: BR-19 (một người có Q3 xác nhận "chờ" với khoản IN_TRANSIT), BR-33 (kiểm quyền ở mọi API), BR-22 (nhật ký kiểm toán), BR-31 (bảng cấu hình C1–C6), BR-21 (ma trận phê duyệt hai tầng, luật cứng 1–5).

## 2. Quy tắc nghiệp vụ chi tiết

### R-M2-01. Phạm vi dữ liệu và tách theo cửa hàng

- Nội dung: mọi phép đọc, so khớp và kết xuất lọc theo `merchant_id` của cửa hàng trong phiên đăng nhập; dữ liệu tách theo cửa hàng (F-11).
- Điều kiện: API ghi không nhận `merchant_id` từ client; bản ghi có `merchant_id` khác cửa hàng phiên bị loại; không trả dữ liệu người mua.
- Tham số, cấu hình: C1 (Q1–Q5), C2 (vai trò, tài khoản); P-01.
- BR liên quan: BR-03, BR-10, BR-33.

### R-M2-02. Nối khóa bốn khóa chuẩn

- Nội dung: nối đợt quyết toán với sao kê, dòng quyết toán với giao dịch thanh toán và đơn bán theo bảng dưới.
- Công thức, điều kiện:

| STT | Khóa nối | Liên kết | Xử lý khi lệch |
|---|---|---|---|
| 1 | `settlements.bank_reference` = `bank_statement.end_to_end_id` | Đợt quyết toán ↔ dòng báo có trên sao kê (dòng payout) | Không nối được thì đợt và dòng là hai bản ghi chờ kiểm tra, giữ bằng chứng |
| 2 | `settlement_lines.provider_txn_id` = `payments.provider_txn_id` | Dòng quyết toán ↔ giao dịch thanh toán | Không nối được theo khóa 2 thì thử khóa 3 |
| 3 | `settlement_lines.channel_order_ref` = `sales_orders.channel_order_ref` sau khi bỏ khoảng trắng đầu và cuối | Dòng quyết toán ↔ đơn bán | Cắt khoảng trắng hai đầu trước khi so; mã OMS cố tình có khoảng trắng |
| 4 | `payments.provider_order_ref` thắng `payments.order_id` khi lệch | Giao dịch thanh toán ↔ đơn đúng | Hai mã trỏ hai đơn khác nhau thì dùng `provider_order_ref`; căn cứ phát hiện ORDER_MAPPING_ERROR |

- Lưu dòng gốc và khóa đã nối làm bằng chứng cho từng ngoại lệ.
- Tham số, cấu hình: không dùng P-xx; danh mục trường theo từ điển dữ liệu của Ban tổ chức.
- BR liên quan: BR-03.

### R-M2-03. Liên kết bổ sung

- Nội dung: dùng các liên kết sau trong đối soát.
- Công thức, điều kiện:

| Liên kết | Khóa | Dùng cho |
|---|---|---|
| Vận đơn COD ↔ đơn bán | `cod_shipments.order_id` → `sales_orders` (kèm `tracking_no`, `expected_remit_date`, `remittance_status`) | COD_NOT_REMITTED, IN_TRANSIT của COD |
| Hoàn tiền ↔ giao dịch | `refunds.payment_id` → `payments` | CANCEL_NOT_REFUNDED, REFUND_NOT_SYNCED |
| Sổ cái, sổ phải thu ↔ đơn | `gl_journal`, `ar_subledger` theo `order_id` | Nhóm lỗi ghi sổ (accounting) |
| Tiền mặt | `cash_drawer_daily` so với tổng thanh toán `CASH` cùng cửa hàng, cùng ngày (không có payout) | Chênh két, nhãn "chưa đối soát" (mục 6.4) |

- Tham số, cấu hình: P-06 (dung sai 0đ).
- BR liên quan: BR-03, BR-11.

### R-M2-04. Số thực nhận theo hợp đồng

- Nội dung: tính số thực nhận (số tiền ròng theo hợp đồng) cho mọi đơn.
- Công thức, điều kiện:

```text
seller_basis     = gmv_vnd − discount_merchant_vnd
customer_payable = seller_basis − discount_platform_vnd + shipping_customer_vnd
net_hd           = seller_basis + discount_platform_vnd + shipping_customer_vnd
                   − fee_processing − commission − payout_withholding − shipping_merchant_vnd
```

- Phí theo tỷ lệ: `phí = (số_tiền × bps + 5000) // 10000`; mọi số tiền là VND nguyên, làm tròn bằng cùng công thức số nguyên.
- `fee_processing` (phí xử lý) = `percent_bps` và `fixed_fee_vnd` tính trên số khách trả (`customer_payable`), cộng `payment_fee_bps` nếu là sàn: `(customer_payable × percent_bps + 5000) // 10000 + fixed_fee_vnd`, cộng `(customer_payable × payment_fee_bps + 5000) // 10000` nếu là sàn.
- `commission` (hoa hồng) = `(seller_basis × commission_bps + 5000) // 10000`; `payout_withholding` (khấu trừ) = `(seller_basis × withholding_bps + 5000) // 10000`.
- Khấu trừ 1,5% (150 bps) của hộ trên sàn là điều khoản giả lập, không phải thuế suất theo luật.
- VAT (chỉ cửa hàng `vat_registered = 1`): `vat = (cơ_sở × vat_rate_bps) // (10000 + vat_rate_bps)`; cơ sở VAT kênh trực tiếp là `customer_payable_vnd`, của sàn là `seller_basis_vnd`; VAT không trừ khỏi `net_hd`.
- Trợ giá sàn không cộng vào cơ sở VAT nhưng vẫn là doanh thu và vẫn cộng vào `net_hd`.
- Tham số, cấu hình: hợp đồng `merchant_provider_contracts` theo ngày hiệu lực; P-08.
- BR liên quan: BR-07.

### R-M2-05. Làm tròn và biểu phí theo ngày hiệu lực

- Nội dung: chọn dòng hợp đồng còn hiệu lực tại ngày giao dịch; làm tròn phí phần trăm đến đồng.
- Công thức, điều kiện: `phí = (số_tiền × bps + 5000) // 10000`; với MoMo: 110 bps đến hết 14/10/2026, 150 bps từ 15/10/2026 (P-08).
- Thẻ: đối chiếu phí đã thu với biểu nội địa và quốc tế; khớp rail nào dùng rail đó; không khớp thì dùng nội địa và ghi rõ giả định.
- Không suy phí từ biểu phí thị trường; chỉ dùng hợp đồng theo ngày.
- Tham số, cấu hình: P-08; bảng hợp đồng `merchant_provider_contracts`; GA-05.
- BR liên quan: BR-07.

### R-M2-06. Ngày tiền về dự kiến

- Nội dung: tính ngày tiền về dự kiến từng đơn.
- Công thức, điều kiện:

```text
ngày_gốc = ngày giao dịch nếu là ngày làm việc và trước cutoff_hour
         = ngày làm việc kế tiếp nếu là ngày nghỉ hoặc từ cutoff_hour trở đi
ngày_tiền_về_dự_kiến = ngày_gốc + sla_business_days ngày làm việc
hạn = ngày_tiền_về_dự_kiến + ân hạn 1 ngày làm việc (P-03)
```

- Ngày làm việc: thứ Hai đến thứ Sáu, trừ 02/09/2026 (P-02). `cutoff_hour` và `sla_business_days`: P-04.
- Thời điểm dùng: `payments.completed_at` (thời điểm thanh toán hoàn tất); thiếu thì dùng `payments.initiated_at` (thời điểm khởi tạo).
- COD: dùng thời điểm đặt đơn, SLA 7 ngày làm việc, cùng quy tắc giờ chốt; số cần truy với COD là số ròng sau phí hãng.
- Không có ngày tiền về dự kiến khi chưa có thanh toán thành công hoặc chưa có xác nhận hãng đã thu COD; lịch dự kiến nội bộ được dùng để đánh giá giao dịch đang bị giữ.
- Ví dụ ORD-00047: đặt 02/09/2026 (ngày nghỉ) → ngày gốc 03/09/2026; đếm 7 ngày làm việc được 14/09/2026.
- Tham số, cấu hình: P-02, P-04; `reference/sla_policies.csv`; `cod_shipments.expected_remit_date`.
- BR liên quan: BR-08.

### R-M2-07. Ân hạn và quá hạn

- Nội dung: xác định còn trong hạn hay quá hạn tại ngày đánh giá.
- Điều kiện: quá hạn khi ngày đánh giá muộn hơn ngày dự kiến cộng 1 ngày làm việc (P-03), so theo ngày; ngày đánh giá bằng ngày hết ân hạn vẫn còn trong hạn.
- ORD-00047: ngày dự kiến 14/09/2026, ân hạn đến hết 15/09/2026, quá hạn từ 16/09/2026.
- ORD-02186: ngày dự kiến 02/12/2026, ân hạn đến hết 03/12/2026; ngày đánh giá 02/12/2026 chưa quá hạn; ngày đánh giá sau 03/12/2026 là quá hạn.
- Khoản còn trong hạn: `is_exception = 0`, mã IN_TRANSIT; không bị coi là mất; công nợ sổ vẫn có thể mở vì phí chưa ghi, chưa phải lỗi.
- Tham số, cấu hình: P-01, P-02, P-03.
- BR liên quan: BR-08, BR-10.

### R-M2-08. COD: phí hãng và số cần đòi

- Nội dung: với đơn COD, số cần đòi là tiền hãng đã thu trừ phí hãng.
- Công thức, điều kiện: `số_cần_đòi = tiền_hãng_thu − phí_hãng`; `phí_hãng = tỷ_lệ × tiền_hãng_thu + phí_cố_định` theo hợp đồng hãng; hợp đồng không có phí thì số truy là toàn bộ COD.
- Số liệu 3 tình huống demo:

| Đơn | Hãng | Tiền hãng thu | Phí hãng | Số cần đòi |
|---|---|---|---|---|
| ORD-00047 | J&T | 436.000đ | 17.540đ (436.000 × 1,5% + 11.000đ) | 418.460đ |
| ORD-02186 | GHTK | 134.000đ | 13.010đ | 120.990đ |
| ORD-01646 | J&T | 2.532.000đ | 48.980đ | 2.483.020đ |

- Tham số, cấu hình: `cod_shipments.carrier_fee_vnd`, `cod_amount_vnd`; P-06.
- BR liên quan: BR-07, BR-08, BR-11.

### R-M2-09. Tiền mặt và chênh két

- Nội dung: tiền mặt không có payout; so `cash_drawer_daily` với tổng thanh toán `CASH` cùng cửa hàng, cùng ngày.
- Điều kiện: `variance_vnd` = đếm được − kỳ vọng; âm là thiếu quỹ; theo dõi thiếu hụt ở cấp cửa hàng và ngày kiểm quỹ.
- Trong file cấp đơn, gán toàn bộ thiếu hụt cho đơn tiền mặt có `customer_payable_vnd` lớn nhất trong ngày; bằng nhau thì dùng `order_id` lớn nhất; quy ước này xác định dòng báo cáo.
- MVP: chỉ hiện chênh két theo ngày với nhãn "chưa đối soát"; CASH_DRAWER_SHORT không mở hồ sơ, số cấp duyệt 0 trong MVP (bảng quyết định 22 mã).
- Tham số, cấu hình: C5 (`store_ops` → Quản lý).
- BR liên quan: BR-04, BR-11.

### R-M2-10. Phân loại chênh lệch và gán mã nguyên nhân

- Nội dung: chênh lệch sau đối soát chia chậm, mất, thừa, lỗi ghi sổ, còn trong hạn; ánh xạ `loss_stage` (accounting, at_risk, realized, excess, unapplied, allocation, in_transit, none) và gán mã trong bộ 22 mã của Ban tổ chức.
- Điều kiện: chỉ dựa vào loại dòng, mốc thời gian, số tiền, mã giao dịch; không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng.
- Chênh lệch còn lại sau dung sai P-06 (0đ) đưa ra kiểm tra kèm bằng chứng, không tự kết luận thất thoát.
- Vai trò phụ trách lấy từ bảng C5; nhóm việc `default_owner` giữ nguyên làm nhãn. Cột số cấp ghi mức sàn P-05; mức của cửa hàng chỉ được chặt hơn.
- Bảng quyết định 22 mã (nguồn: BRD v1.1 mục 10.4):

| QT | Mã (loss_stage) | Hành động (gửi cho) | Nhóm việc (default_owner) | Vai trò phụ trách (C5) | Sửa sổ | Số cấp duyệt (mức sàn) |
|---|---|---|---|---|---|---|
| QT-05 | NONE (none) | Khớp; không mở hồ sơ | – | – | Không | 0 |
| QT-05 | IN_TRANSIT (in_transit) | Theo dõi, chưa truy thu; người có Q3 (vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`) xác nhận "chờ đến ngày X"; xác nhận nhiều đơn một lần thuộc lộ trình | – | – | Không | 0 duyệt; 1 người có Q3 xác nhận "chờ" |
| QT-01 | DUPLICATE_CAPTURE (excess) | Hoàn hoặc hủy một giao dịch, hạch toán khoản phải trả (cổng thanh toán) | payment_ops | Kế toán | Có | 2 |
| QT-01 | CANCEL_NOT_REFUNDED (excess) | Hoàn tiền cho khách; phí cổng có thể không được trả lại (cổng thanh toán) | merchant_finance | Kế toán | Có | 2 |
| QT-03 | COD_NOT_REMITTED (at_risk) | Đối soát vận đơn, yêu cầu bảng kê nộp tiền; số truy là tiền COD sau phí hãng (hãng vận chuyển) | carrier_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SETTLEMENT_LATE (at_risk) | Mở tra soát, theo dõi đến khi tiền về hoặc có biên bản nợ (nhà cung cấp) | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PROVIDER_HOLD (at_risk) | Bổ sung chứng từ theo lý do giữ tiền, theo dõi ngày nhả (nhà cung cấp) | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PAYOUT_NETTING (at_risk) | Khiếu nại kèm mốc giờ giao hàng, yêu cầu hoàn phạt (sàn) | marketplace_ops | Kế toán | Không (có nếu ghi nhận chi phí khi bị từ chối) | 1; 2 nếu vượt P-05 hoặc sửa sổ |
| QT-03 | FEE_OVERCHARGE (at_risk) | Tách phần phí đúng hợp đồng và phần vượt; khiếu nại phần vượt | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | SHIPPING_OMITTED (at_risk) | Yêu cầu trả bổ sung đúng phí vận chuyển đã thu | payment_ops | Kế toán | Không | 1; 2 nếu vượt P-05 |
| QT-03 | PARTIAL_PAYMENT (at_risk) | Công nợ khách: thu nốt phần thiếu, hoặc xuất điều chỉnh nếu chấp nhận giảm giá | merchant_finance | Kế toán | Có nếu điều chỉnh | 1; 2 nếu điều chỉnh sổ hoặc vượt P-05 |
| QT-03 | FALSE_PAYMENT_SUCCESS (at_risk) | Đối chiếu nhật ký máy với cổng; thu lại khách hoặc ghi nhận thất thoát | payment_ops | Kế toán | Có nếu ghi nhận thất thoát | 1; 2 nếu ghi nhận thất thoát hoặc vượt P-05 |
| QT-02 | CHARGEBACK (realized) | Lập hồ sơ giao hàng và hóa đơn, khiếu nại trong hạn phản hồi, dự phòng số tiền đã bị trừ (ngân hàng nhận thanh toán, mạng thẻ) | payment_ops | Kế toán | Có (dự phòng) | 2 |
| QT-04 | TRANSFER_UNMATCHED (unapplied) | Khớp theo số tiền, thời điểm, tên người chuyển (P-17); cấn công nợ; không thu khách lần hai | bank_recon | Kế toán | Có | 2 |
| QT-04 | ORDER_MAPPING_ERROR (allocation) | Sửa liên kết theo mã tham chiếu của cổng, mở lại công nợ đúng đơn chưa được trả | payment_ops | Kế toán | Có | 2 |
| QT-04 | FEE_NOT_ACCRUED (accounting) | Hạch toán phí theo đợt quyết toán, cấn công nợ; không khiếu nại | merchant_finance | Kế toán | Có | 2 |
| QT-04 | COMMISSION_NOT_ACCRUED (accounting) | Hạch toán hoa hồng theo dòng quyết toán, đóng công nợ | merchant_finance | Kế toán | Có | 2 |
| QT-04 | WITHHOLDING_NOT_ACCRUED (accounting) | Hạch toán khoản khấu trừ theo dòng quyết toán (biểu trong dữ liệu là giả lập) | merchant_finance | Kế toán | Có | 2 |
| QT-04 | PLATFORM_SUBSIDY_MISSING (accounting) | Ghi nhận doanh thu trợ giá sàn, kết chuyển khoản thừa | merchant_finance | Kế toán | Có | 2 |
| QT-04 | REFUND_NOT_SYNCED (accounting) | Ghi nhận hoàn tiền, giảm doanh thu và VAT, đối chiếu phần phí không được hoàn | merchant_finance | Kế toán | Có | 2 |
| QT-04 | STALE_FEE_SCHEDULE (accounting) | Cập nhật biểu phí nội bộ từ 15/10/2026, hạch toán phần chênh; không khiếu nại MoMo | merchant_finance | Kế toán | Có | 2 |
| Ngoài đối soát sâu | CASH_DRAWER_SHORT (realized) | Truy ca thu ngân, bồi hoàn hoặc ghi nhận thiếu quỹ; trong MVP chỉ hiện chênh két, nhãn "chưa đối soát" | store_ops | Quản lý | Không (trong MVP) | 0 trong MVP |

- Phạm vi F-02b (D-19): gán đủ 22 mã của Ban tổ chức; 21 mã ngoại lệ mở hồ sơ, trừ CASH_DRAWER_SHORT chỉ hiển thị chênh két trong MVP (không mở hồ sơ). Sáu mã trọng tâm có luồng hành động đầy đủ kèm nháp gửi bên thứ ba: DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED, COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING; các mã còn lại dùng hành động mặc định theo BRD 10.4.
- Hướng xử lý (D-15): M2 gán trường `huong_xu_ly` theo mã nguyên nhân và truyền cho M3 khi mở hồ sơ. Thu về: COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, FEE_OVERCHARGE, SHIPPING_OMITTED, PARTIAL_PAYMENT, FALSE_PAYMENT_SUCCESS, CHARGEBACK. Hoàn trả: DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED. Chỉnh sổ: TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED, STALE_FEE_SCHEDULE. NONE, IN_TRANSIT không mở hồ sơ; CASH_DRAWER_SHORT chỉ hiển thị chênh két, không mở hồ sơ trong MVP.
- Tham số, cấu hình: P-05, P-06, P-07; C3, C5; `reference/root_causes.csv`.
- BR liên quan: BR-11, BR-14.

### R-M2-11. Dung sai khi so tiền

- Nội dung: so số tiền sau khi làm tròn trên cùng cơ sở tính; dung sai cho phép P-06 = 0đ. Dung sai bằng 0đ vì mọi số tiền là VND nguyên và phí làm tròn bằng cùng công thức số nguyên `(số tiền × bps + 5000) // 10000`.
- Điều kiện: chênh khác 0đ sau làm tròn là chênh lệch, phải kèm bằng chứng dòng gốc; không tự kết luận thất thoát khi chưa đủ bằng chứng.
- Phép so tiền mặt với tổng `CASH` không có khóa nối; kết quả mang nhãn "chưa đối soát".
- Tham số, cấu hình: P-06.
- BR liên quan: BR-11.

### R-M2-12. Tiền đang rủi ro

- Nội dung: định lượng `open_exposure_vnd` tại ngày chốt.
- Điều kiện: dương khi cửa hàng đang thiếu tiền so với quyền lợi; âm khi đang giữ thừa; bằng 0 khi tiền không lệch, kể cả các ca chỉ sai sổ (chưa ghi phí, chưa ghi hoa hồng, chưa ghi trợ giá, đã hoàn tiền trên cổng nhưng sổ chưa đảo).
- Không gồm IN_TRANSIT. `is_exception = 1` mới là cờ mở hồ sơ; đơn có exposure 0 vẫn có thể là ngoại lệ.
- ORD-00047: 418.460đ dương. ORD-00373: cửa hàng giữ thừa 922.807đ sau phí, exposure âm.
- Tham số, cấu hình: P-06.
- BR liên quan: BR-11, BR-14.

### R-M2-13. Tiền không phải doanh thu

- Nội dung: tách lãi (`TRA LAI TIEN GUI`), phí tài khoản (`PHI DICH VU TAI KHOAN`), góp vốn (`BO SUNG VON LUU DONG`), dòng điều chỉnh không gắn đơn và tiền chủ tự nạp (P-18) khỏi doanh thu.
- Điều kiện: dòng `adjustment` không có mã đơn là chi phí kỳ (quảng cáo), không đổ vào từng đơn khớp trong đợt.
- Chuyển khoản chưa rõ nguồn: ghi nhận và phân loại, không loại bỏ; tự ghép theo số tiền và cửa sổ P-17 (từ 1 ngày làm việc trước đến 3 ngày làm việc sau ngày thu dự kiến); khớp số tiền tuyệt đối; tên người chuyển chỉ là tín hiệu phụ; từ hai ứng viên trở lên không tự ghép, chuyển người xử lý.
- Nhận diện tiền chủ tự nạp theo tài khoản đối ứng thuộc danh sách chủ cửa hàng đã khai (P-18); không dựa vào chữ trong nội dung chuyển khoản.
- Cửa hàng chỉ thấy nhãn trung tính "chưa rõ nguồn, cần ghép hoặc phân loại"; cờ tuân thủ chỉ ghi nhật ký nội bộ, hiện cho vai trò Tuân thủ (GA-18).
- Tham số, cấu hình: P-17, P-18.
- BR liên quan: BR-04.

### R-M2-14. Xếp ưu tiên và đếm ngược hạn

- Nội dung: xếp thứ tự danh sách và hồ sơ theo bậc ưu tiên QT-01 đến QT-05.
- Quy tắc:

| Mã | Quy tắc |
|---|---|
| QT-01 | Tiền của khách xử lý trước (thu hai lần, đơn hủy chưa hoàn) |
| QT-02 | Khoản có hạn chót (khiếu nại, phản hồi tranh chấp thẻ) xếp ngay sau |
| QT-03 | Tiền đang rủi ro, xếp theo số tiền và tuổi nợ |
| QT-04 | Lỗi sổ (không mất tiền, chỉ sai đối ứng hoặc sai sổ) |
| QT-05 | IN_TRANSIT và NONE: không làm gì, theo dõi |

- Thuật toán xếp: bậc QT (1 đến 5) → hạn chót gần nhất → tuổi nợ giảm dần → số tiền giảm dần → mã đơn (chỉ để ổn định thứ tự).
- Tiền thu thừa của khách luôn đứng đầu; ORD-00373 đứng đầu danh sách MCH-011.
- Tuổi nợ: số ngày từ ngày tiền về dự kiến đến ngày đánh giá; nhóm tuổi nợ P-07: 0–7 / 8–30 / trên 30 ngày.
- Hạn chót (P-09): hạn khiếu nại và hạn phản hồi tranh chấp thẻ do người xử lý nhập theo thông báo của ngân hàng nhận thanh toán hoặc mạng thẻ; hệ thống đếm ngược. Tham khảo TT 15/2024/TT-NHNN, S-19: ít nhất 60 ngày yêu cầu tra soát, bên nhận trả lời trong 4 ngày làm việc; quy tắc từng mạng thẻ chưa xác nhận (GA-05).
- Tham số, cấu hình: P-07, P-09; bảng QT-01 đến QT-05.
- BR liên quan: BR-14.

### R-M2-15. Khoản còn trong hạn và xác nhận "chờ"

- Nội dung: khoản IN_TRANSIT chưa tới hạn không đòi, không khiếu nại; người có Q3 (vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`) xác nhận "chờ đến ngày X".
- Điều kiện: đơn còn trong hạn theo R-M2-07; nút khiếu nại bị khóa; SC-3 hiện "Chưa tới hạn, không đòi"; ngày kiểm lại sau ngày ân hạn.
- Xác nhận "chờ" là ghi nhận, không phải một cấp duyệt; không cần cấp duyệt thứ hai; nhật ký ghi tên tài khoản và thời điểm; ma trận mức sàn ghi "1 người có quyền Q3 xác nhận (không phải duyệt)".
- Chỉ người có Q3 được xác nhận "chờ": vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`; người có Q2 nhưng không có Q3 (`SUBMITTER`) không được xác nhận. Đường dẫn một đơn: `POST /api/orders/{order_id}/wait-confirmations`. Xác nhận nhiều đơn một lần thuộc lộ trình: `POST /api/merchants/{merchant_id}/wait-confirmations` (chưa có trong code).
- Tài khoản không có Q3 bấm "Xác nhận chờ": Backend trả 403 `ROLE_FORBIDDEN` (`details.required = "Q3"`). Gọi trực tiếp API tạo hồ sơ khiếu nại khi đơn đang khóa: Backend từ chối 409 `ORDER_IN_TRANSIT_LOCKED`.
- Ví dụ ORD-02186: ngày đánh giá 02/12/2026, hiện "Chưa tới hạn, không đòi", ngày kiểm lại sau 03/12/2026.
- Tham số, cấu hình: P-03, P-05; C3 (dòng xác nhận "chờ").
- BR liên quan: BR-19, BR-08.

### R-M2-16. Ngày đánh giá, chế độ mô phỏng và phiên bản

- Nội dung: ngày đánh giá là tham số; chế độ mô phỏng F-12 chạy tại mốc khác và không ghi đè chế độ chuẩn.
- Điều kiện: chế độ chuẩn chạy tại P-01 (02/12/2026); chế độ mô phỏng ghi nhãn "Mô phỏng"; kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và phiên bản luật. Bộ chọn ngày đánh giá và nhãn "Mô phỏng" nằm ở thanh trên chung, không màn hình nào có ô chọn mô phỏng riêng; trong chế độ mô phỏng mọi thao tác ghi (duyệt, gửi, đóng, xác nhận "chờ", nạp dữ liệu) bị vô hiệu, API trả 409 `STATE_CONFLICT`. Chạy hằng ngày và mô phỏng dùng `POST /api/merchants/{merchant_id}/daily-runs` với `mode` = `standard` hoặc `simulation` (F-28, file 08).
- Chọn mốc ngày hoặc nạp sao kê bổ sung: trạng thái cập nhật và có cảnh báo.
- Chạy lại không tạo cảnh báo trùng; dòng đến trễ hoặc dòng sửa giữ phiên bản.
- Phạm vi MVP: mốc T2 (02/12/2026, chế độ chuẩn) và T3 (04/12/2026, chế độ mô phỏng); nạp sao kê bổ sung là phần cắt đầu tiên khi trễ tiến độ.
- ORD-02186: "Trong hạn – Chưa tới hạn, không đòi" ở 02/12/2026; "Quá hạn" khi ngày đánh giá sau 03/12/2026; chế độ chuẩn vẫn IN_TRANSIT (KPI-10).
- Tham số, cấu hình: P-01.
- BR liên quan: BR-10.

### R-M2-17. Cấu hình và tham số

- Nội dung: đọc C1–C6 thay cho gắn cứng; không gắn cứng theo mã đơn.
- M2 dùng: C3 (ma trận, số cấp), C5 (vai trò phụ trách), C6 (P-01 đến P-04, P-06 đến P-09, P-17, P-18); P-05 là mức sàn ngân hàng đặt, cửa hàng không sửa.
- Đổi giá trị cấu hình thì kết quả đổi mà không sửa mã nguồn; mọi thay đổi cấu hình ghi nhật ký kèm phiên bản.
- Lưu cấu hình nới lỏng hơn mức sàn bị từ chối.
- Tham số, cấu hình: C1–C6.
- BR liên quan: BR-31, BR-21, BR-34.

### R-M2-18. Quyền, nhật ký và AI

- Nội dung: Q1 đọc danh sách và dự báo; Q2 nạp dữ liệu và chạy lại đối soát (mục 5.1); Q3 xác nhận "chờ" (vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`); mọi API ghi kiểm quyền (403 `ROLE_FORBIDDEN` khi thiếu quyền, `details.required` ghi quyền cần) và ghi nhật ký kiểm toán, chỉ ghi thêm.
- AI không duyệt, không gửi, không có quyền gọi API ghi; M2 không gọi AI; AI L1 tại M3 chỉ đọc kết quả đã che dữ liệu (F-07, F-11).
- RM không xem SC-2; Tuân thủ xem nhật ký và cờ GA-18. SC-2 "Việc cần xử lý" là trang đầu sau đăng nhập.
- Tham số, cấu hình: C1, C2.
- BR liên quan: BR-33, BR-22, BR-19.

## 3. Dữ liệu vào

| Nguồn | Bảng / trường chính | Dùng cho quy tắc | BR |
|---|---|---|---|
| Bán hàng | `sales_orders`: `order_id`, `merchant_id`, `channel_code`, `channel_order_ref`, `order_time`, `gmv_vnd`, `discount_merchant_vnd`, `discount_platform_vnd`, `shipping_customer_vnd`, `shipping_merchant_vnd`, `seller_basis_vnd`, `customer_payable_vnd`, `vat_rate_bps`, `vat_base_vnd` | R-M2-02, R-M2-04, R-M2-06, R-M2-10 | BR-03, BR-07, BR-08, BR-11 |
| Giao dịch thanh toán | `payments`: `payment_id`, `order_id`, `provider_order_ref`, `provider_txn_id`, `status`, `amount_vnd`, `fee_vnd`, `initiated_at`, `completed_at` | R-M2-02, R-M2-04, R-M2-06 | BR-03, BR-07, BR-08 |
| Quyết toán | `settlements`, `settlement_lines`: `settlement_id`, `bank_reference`, `provider_txn_id`, `channel_order_ref`, `line_type`, `amount_vnd` | R-M2-02, R-M2-04 | BR-03, BR-07 |
| Sao kê | `bank_statement`: `statement_line_id`, `booking_date`, `amount_vnd`, `description`, `end_to_end_id` | R-M2-02, R-M2-13 | BR-03, BR-04 |
| Vận đơn COD | `cod_shipments`: `order_id`, `carrier`, `tracking_no`, `cod_amount_vnd`, `carrier_fee_vnd`, `expected_remit_date`, `remittance_status`, `remitted_at` | R-M2-07, R-M2-08 | BR-08 |
| Hoàn tiền | `refunds`: `refund_id`, `payment_id`, `status`, `amount_vnd` | R-M2-03, R-M2-10 | BR-11 |
| Sổ | `gl_journal`, `ar_subledger`: `order_id`, `account_code`, `debit_vnd`, `credit_vnd`, `fee_booked_vnd`, `commission_booked_vnd`, `withholding_booked_vnd`, `bank_booked_vnd`, `cash_booked_vnd` | R-M2-03, R-M2-10 | BR-11 |
| Tiền mặt | `cash_drawer_daily`: `merchant_id`, `business_date`, `expected_cash_vnd`, `counted_cash_vnd`, `variance_vnd` | R-M2-09 | BR-04 |
| Tham chiếu | `merchant_provider_contracts`, `sla_policies`, `root_causes` | R-M2-04, R-M2-05, R-M2-06, R-M2-10 | BR-07, BR-08, BR-11 |
| Cấu hình | C3, C5, C6 | R-M2-10, R-M2-14, R-M2-17 | BR-21, BR-31 |
| Ngày đánh giá | P-01; mốc T2 02/12/2026, T3 04/12/2026 | R-M2-07, R-M2-16 | BR-10 |

Tên trường đầu ra trong mục 4 là tên đề xuất; Backend đối chiếu trước khi nộp.

## 4. Dữ liệu ra

| Trường | Kiểu | Mô tả | BR |
|---|---|---|---|
| `order_id` | string | Mã đơn | BR-03 |
| `merchant_id` | string | Mã cửa hàng từ phiên | BR-03, BR-33 |
| `eval_date` | date | Ngày đánh giá | BR-10 |
| `mode` | enum `standard`, `simulation` | Chế độ chuẩn hoặc mô phỏng | BR-10 |
| `run_id` | string | Mã lần chạy | BR-10 |
| `contract_net_vnd` | int | Số thực nhận theo hợp đồng, VND | BR-07 |
| `expected_payout_date` | date hoặc null | Ngày tiền về dự kiến; null khi không đủ điều kiện tính | BR-08 |
| `grace_until` | date hoặc null | Ngày cuối ân hạn | BR-08 |
| `is_overdue` | bool | Quá hạn tại ngày đánh giá | BR-08 |
| `root_cause_code` | enum 22 mã | Mã nguyên nhân | BR-11 |
| `loss_stage` | enum | accounting, at_risk, realized, excess, unapplied, allocation, in_transit, none | BR-11 |
| `is_exception` | 0 hoặc 1 | Cờ mở hồ sơ | BR-11 |
| `open_exposure_vnd` | int | Tiền đang rủi ro; dương thiếu, âm thừa; không gồm IN_TRANSIT | BR-11, BR-14 |
| `priority_quadrant` | enum QT-01 đến QT-05 | Bậc ưu tiên | BR-14 |
| `deadline_at` | timestamp hoặc null | Hạn chót khiếu nại hoặc phản hồi tranh chấp | BR-14 |
| `ageing_days` | int hoặc null | Số ngày từ ngày dự kiến đến ngày đánh giá | BR-14 |
| `ageing_bucket` | enum P-07 | 0–7, 8–30, trên 30 ngày | BR-14 |
| `owner_team` | string | Nhóm việc `default_owner` | BR-11 |
| `owner_role` | string | Vai trò phụ trách từ C5 | BR-11 |
| `huong_xu_ly` | enum `thu_ve`, `hoan_tra`, `chinh_so` | Hướng xử lý gán theo mã nguyên nhân (D-15); M2 truyền cho M3 | BR-11 |
| `label` | string | Nhãn hiển thị: "Quá hạn", "Trong hạn – Chưa tới hạn, không đòi", "Thừa tiền", "chưa rõ nguồn, cần ghép hoặc phân loại" | BR-04, BR-19 |
| `reconciliation_status` | enum | Trạng thái đối soát trên SC-2: Khớp, Trong hạn, Quá hạn, Lệch tiền, Lỗi sổ (D-04) | BR-11, BR-14 |
| `case_status` | enum hoặc "–" | Trạng thái hồ sơ: một trong 7 trạng thái vòng đời hoặc "–" khi không mở hồ sơ (D-04) | BR-11 |
| `cash_variance_vnd` | int | Chênh két tiền mặt theo cửa hàng, ngày; âm là thiếu quỹ | BR-04 |
| `data_version`, `rule_version` | string | Phiên bản dữ liệu và phiên bản luật | BR-10 |

Giá trị ví dụ từ 4 tình huống demo tại ngày đánh giá 02/12/2026:

| Đơn · cửa hàng | `contract_net_vnd` | `expected_payout_date` | `root_cause_code` | `is_exception` | `open_exposure_vnd` |
|---|---|---|---|---|---|
| ORD-00047 · MCH-018 | 418.460đ | 14/09/2026 | COD_NOT_REMITTED | 1 | 418.460đ |
| ORD-02186 · MCH-018 | 120.990đ | 02/12/2026 | IN_TRANSIT | 0 | 0đ |
| ORD-00373 · MCH-011 | 922.807đ cho một giao dịch hợp lệ (931.000đ − phí 8.193đ; bảng `payments`) | 15/09/2026 (VNPAY QR, SLA 1 ngày làm việc, hoàn tất 11:12 thứ Hai 14/09/2026, trước giờ chốt 17h; quyết toán thực tế STL-00203 ngày 15/09/2026 gồm hai dòng `sale`) | DUPLICATE_CAPTURE | 1 | −922.807đ (giữ thừa sau phí) |
| ORD-01646 · MCH-030 | 2.483.020đ | 11/11/2026 | COD_NOT_REMITTED | 1 | 2.483.020đ |

## 5. Ca biên và xử lý lỗi

| Tình huống | Điều kiện | Xử lý | Mã lỗi HTTP | BR |
|---|---|---|---|---|
| Giao dịch đúng giờ chốt | Thời điểm giao dịch trùng `cutoff_hour` | Ngày gốc là ngày làm việc kế tiếp | – | BR-08 |
| Giao dịch ngày nghỉ | 02/09/2026 (P-02) | Ngày gốc là 03/09/2026 | – | BR-08 |
| Ngày đánh giá bằng ngày hết ân hạn | ORD-02186, ngày đánh giá 02/12/2026 | Còn trong hạn, IN_TRANSIT, "Trong hạn – Chưa tới hạn, không đòi" | – | BR-08, BR-10 |
| Ngày đánh giá sau ngày ân hạn | Ngày đánh giá sau 03/12/2026 | Chuyển "Quá hạn" | – | BR-10 |
| Mã OMS có khoảng trắng | `channel_order_ref` có khoảng trắng đầu hoặc cuối | Cắt khoảng trắng trước khi so | – | BR-03 |
| Lệch `order_id` và `provider_order_ref` | Hai mã trỏ hai đơn khác nhau | Dùng `provider_order_ref`; gán ORDER_MAPPING_ERROR | – | BR-03, BR-11 |
| Chưa có thanh toán thành công hoặc chưa xác nhận hãng thu COD | Thiếu mốc thời gian hợp lệ | Không có ngày dự kiến; dùng lịch dự kiến nội bộ nếu cần đánh giá giao dịch bị giữ | – | BR-08 |
| Thẻ không khớp biểu phí | Phí thực tế không khớp rail nội địa và quốc tế | Dùng rail nội địa, ghi rõ giả định | – | BR-07 |
| Chuyển khoản chưa rõ nguồn, từ 2 ứng viên trở lên | Hai ứng viên cùng số tiền trong cửa sổ P-17 | Không tự ghép; chuyển người xử lý; nhãn "chưa rõ nguồn, cần ghép hoặc phân loại" | – | BR-04 |
| Khoản phi doanh thu | Lãi, phí tài khoản, góp vốn, chủ tự nạp | Không vào tổng thực thu | – | BR-04 |
| Lệch sau dung sai | Chênh khác 0đ sau làm tròn cùng cơ sở (P-06 = 0đ) | Ghi nhận chênh lệch kèm bằng chứng, không tự kết luận thất thoát | – | BR-11 |
| Tiền mặt chênh két | `variance_vnd` âm | Thiếu quỹ; nhãn "chưa đối soát"; không mở hồ sơ trong MVP | – | BR-04 |
| Chạy lại đối soát cùng ngày | Cùng `eval_date` và cùng phiên bản dữ liệu | Không tạo cảnh báo trùng; giữ một kết quả theo phiên bản | – | BR-10 |
| Yêu cầu ghi đè chế độ chuẩn bằng mô phỏng | Gọi chạy mô phỏng với ý định ghi đè T2 | Bị chặn; kết quả mô phỏng lưu riêng, gắn nhãn "Mô phỏng" | 409 `STATE_CONFLICT` (`details.reason = "OVERWRITE_STANDARD_FORBIDDEN"`) | BR-10 |
| Thao tác ghi trong chế độ mô phỏng | Duyệt, gửi, đóng, xác nhận "chờ", nạp dữ liệu khi thanh trên chung ở chế độ mô phỏng | Vô hiệu thao tác ghi | 409 `STATE_CONFLICT` | BR-10 |
| Tài khoản thiếu Q1 gọi API đọc | Không có Q1 | Từ chối | 401 `ACTOR_REQUIRED` nếu chưa đăng nhập; 403 `ROLE_FORBIDDEN` (`details.required = "Q1"`) nếu thiếu quyền | BR-33 |
| Tài khoản thiếu Q3 bấm "Xác nhận chờ" | Không có Q3 | Từ chối, không ghi nhận | 403 `ROLE_FORBIDDEN` (`details.required = "Q3"`) | BR-19, BR-33 |
| Tạo hồ sơ khiếu nại với đơn IN_TRANSIT đang khóa | Gọi trực tiếp API tạo hồ sơ khiếu nại | Từ chối | 409 `ORDER_IN_TRANSIT_LOCKED` | BR-19 |
| Đơn đã quá hạn nhưng gọi xác nhận chờ | Không còn trong hạn | Từ chối | 409 `STATE_CONFLICT` (`details.reason = "NOT_IN_TRANSIT"`) | BR-19 |
| Tham số lọc sai hoặc mã nguyên nhân ngoài 22 mã | Giá trị không hợp lệ | Từ chối, nêu trường lỗi | 422 `VALIDATION_ERROR` | BR-33 |
| Đơn không thuộc cửa hàng phiên | `order_id` thuộc cửa hàng khác | Từ chối | 404 `NOT_FOUND` (`details.resource = "order"`) | BR-33 |
| Cấu hình nới lỏng hơn mức sàn | Lưu C3/C6 trái mức sàn P-05 | Từ chối, nêu lý do; ghi nhật ký | 422 `VALIDATION_ERROR` | BR-21, BR-34 |

Ghi chú: quyền chạy lại đối soát là Q2 (mục 5.1: "Sửa nháp và nhập liệu", gồm nạp dữ liệu, chạy lại đối soát, ghi nhận "Hãng đã phản hồi"); quyền chạy mô phỏng là Q1 (D-03). Mã lỗi khi yêu cầu ghi đè chế độ chuẩn là 409 `STATE_CONFLICT` theo bảng ánh xạ mã lỗi ngày 19/12/2026. Chạy hằng ngày dùng `POST /api/merchants/{merchant_id}/daily-runs`.

## 6. Giới hạn MVP

1. F-02a và F-02b ở P0: đủ 2.400 đơn, 40 cửa hàng; đủ 6 khóa nối theo R-M2-02, R-M2-03.
2. F-12 ở P1: chỉ hai mốc T2 (02/12/2026, chế độ chuẩn) và T3 (04/12/2026, chế độ mô phỏng); không ghi đè chế độ chuẩn.
3. Nạp sao kê bổ sung là phần cắt đầu tiên khi trễ tiến độ (BR-10, mục 6.5).
4. F-25 Tín hiệu gian lận ở P2, không phát triển trong Vòng 2.
5. Tiền mặt: chỉ hiện chênh két theo ngày, nhãn "chưa đối soát"; CASH_DRAWER_SHORT không mở hồ sơ.
6. Hoàn tiền, void giao dịch, khiếu nại sang cổng, ghi sổ, xóa công nợ đều là đề xuất; người trong nhóm việc của mã nguyên nhân xác nhận trước khi thực hiện.
7. M2 không gọi AI; mọi tính năng AI dùng bộ quy tắc chung F-07 ở module N; AI L1 tại M3 chỉ đọc kết quả đã che dữ liệu.
8. Không làm tự động đóng hồ sơ; mọi thay đổi cấu hình ghi nhật ký kèm phiên bản.

## 7. F-28. Chạy tự động hằng ngày và cảnh báo (M2, P0)

Mục tóm tắt; đặc tả đầy đủ tại `08_chay_tu_dong_va_canh_bao.md`.

- Mục tiêu: mỗi ngày đánh giá có một lần chạy thống nhất gồm kéo dữ liệu, kiểm tra dữ liệu, đối soát, mở hồ sơ, AI L1, đánh giá cảnh báo AL-00 đến AL-04, lưu cảnh báo, cập nhật chuông và tạo bản tin hằng ngày. Cảnh báo chỉ là thông báo đọc, không thay thế quy trình duyệt, gửi, đóng hồ sơ.
- Phạm vi MVP: nút [Chạy hằng ngày] cho người có Q2 trên thanh trên chung; chuông cảnh báo trên thanh trên chung; khối cảnh báo ở đầu SC-2 "Việc cần xử lý"; bộ kết nối mô phỏng đọc dữ liệu mẫu theo ngày đánh giá; đồng hồ mô phỏng theo T2 02/12/2026 (chế độ chuẩn) và T3 04/12/2026 (chế độ mô phỏng); bản tin hằng ngày xem trong ứng dụng. Lịch chạy thật, gửi email hoặc Zalo, F-29 MCP thuộc lộ trình.
- API: `POST /api/merchants/{merchant_id}/daily-runs` (tham số `as_of_date`, `mode`: `standard` | `simulation`); `GET /api/merchants/{merchant_id}/alerts`; `PATCH /api/alerts/{alert_id}`; `GET /api/merchants/{merchant_id}/daily-report`.
- Quy tắc cảnh báo:

| Mã | Tóm tắt một dòng |
|---|---|
| AL-00 | Kéo dữ liệu thất bại ở một hoặc nhiều nguồn; giữ kết quả lần chạy trước, không đối soát trên dữ liệu thiếu. |
| AL-01 | Phát hiện mới ngoại lệ tiền của khách (`DUPLICATE_CAPTURE`, `CANCEL_NOT_REFUNDED`), bậc QT-01; gửi chủ cửa hàng và người phụ trách. |
| AL-02 | Đơn IN_TRANSIT chuyển từ "trong hạn" sang "quá hạn" tại ngày đánh giá theo Phụ lục A; mức Trung bình, nâng Cao khi số tiền cần thu đạt ngưỡng. |
| AL-03 | Hồ sơ chưa đóng có hạn chót `deadline_at` còn không quá 7 ngày đến hạn; gửi người phụ trách. |
| AL-04 | Tiền đang rủi ro của một hồ sơ (`open_exposure_vnd` dương) đạt ngưỡng cấu hình, mặc định 1.000.000đ; gửi Quản lý. |

- Không đổi: tính toán Phụ lục A, 22 mã nguyên nhân, số liệu ví dụ, quy tắc không coi tiền đang về là mất.

## 8. Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Tên và vai trò SC-2 | Danh sách đơn lệch | Việc cần xử lý; trang đầu sau đăng nhập | Quyết định 19/12/2026 |
| Bố cục SC-2 | Chỉ danh sách đơn lệch | Khối cảnh báo đầu trang (AL-00 đến AL-04, mới nhất trước); danh sách ngoại lệ xếp ưu tiên QT-01 trước, mỗi dòng có kết luận một dòng của AI L1, người phụ trách, số tiền, hạn, trạng thái hồ sơ; khoản IN_TRANSIT còn trong hạn giữ nhãn "Trong hạn – Chưa tới hạn, không đòi", không có thao tác khiếu nại; bộ lọc giữ như cũ | Quyết định 19/12/2026 |
| Thanh trên chung | Chưa có chuông cảnh báo và nút chạy hằng ngày | Có chuông cảnh báo và nút [Chạy hằng ngày] cho người có Q2 | F-28 |
| F-28 | Chưa có trong tài liệu 01 | Thêm mục 7 tóm tắt F-28, dẫn chiếu file 08 | Quyết định 19/12/2026 |
| Xác nhận "chờ" IN_TRANSIT | Một người có Q3 | Chỉ người có Q3 (vai trò triển khai `APPROVER_L1` hoặc `APPROVER_L2`); xác nhận nhiều đơn một lần thuộc lộ trình | Quyết định 19/12/2026 |
| Đường dẫn API | Đường dẫn cũ có tiền tố phiên bản: orders/exceptions, reconciliation/*, orders/{order_id}/hold-confirmation | `/api/merchants/{merchant_id}/orders`, `/api/merchants/{merchant_id}/daily-runs`, `/api/orders/{order_id}/wait-confirmations`; nhiều đơn: `/api/merchants/{merchant_id}/wait-confirmations` (lộ trình) | Bảng ánh xạ API 19/12/2026 |
| Mã lỗi | Mã lỗi cũ theo bộ chung trước 19/12/2026 | `ACTOR_REQUIRED`, `ROLE_FORBIDDEN`, `STATE_CONFLICT`, `ORDER_IN_TRANSIT_LOCKED`, `VALIDATION_ERROR` 422 | Bảng ánh xạ mã lỗi 19/12/2026 |
| Không đổi | Phụ lục A, 22 mã nguyên nhân, số liệu ví dụ, quy tắc không coi tiền đang về là mất | Giữ nguyên | Quyết định 19/12/2026 |
