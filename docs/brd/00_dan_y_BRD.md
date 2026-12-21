# DÀN Ý BRD – AI Merchant Revenue Assurance Agent
*Hack4Biz 2026 · Vòng 2 · Chủ đề 2 · Bản khung v0.1 (11/12/2026) · Hạn nộp 23/12/2026*

> Quy ước nhãn nguồn dùng trong toàn BRD:
> **[THỊ TRƯỜNG: nguồn, ngày]** chỉ dùng số được research/04 xếp XÁC NHẬN; số MỘT PHẦN phải kèm ghi chú; số LOẠI thì không được dùng ·
> **[DỮ LIỆU]** là quan sát từ bộ dữ liệu giả, không phải bằng chứng thị trường · **[GIẢ ĐỊNH]** · **[ĐỀ BÀI mục x]** · **[SUY LUẬN]**
>
> Quy ước mã: ND nỗi đau · BR yêu cầu · UC use case · US user story · P tham số · QT quy tắc · GA giả định · RR rủi ro · KPI chỉ số · SC màn hình

---

## 0. Thông tin tài liệu
- Phiên bản, ngày, người viết, người duyệt; lịch sử thay đổi
- Quy ước nhãn nguồn và quy ước mã (copy khung ở trên)
- Danh sách tài liệu đi kèm: slide, sơ đồ quy trình, wireframe, API, prompt, README

## 1. Tóm tắt điều hành *(viết sau cùng, tối đa 1 trang)*
- Vấn đề, gói trong 2 câu
- Phân khúc đã chọn và loại chênh lệch trọng tâm
- Giải pháp: 4 chức năng (Phân tích, Dự báo, Đánh giá, Đề xuất) cùng cơ chế bảo vệ người dùng
- Giá trị cho người bán và cho VPBank (3 con số chính, có nhãn nguồn)
- Kết quả trên 4 tình huống demo (1 dòng mỗi tình huống)

## 2. Bối cảnh thị trường và phát biểu vấn đề

### 2.1 Bối cảnh

- Bán lẻ trực tuyến Việt Nam năm 2025 đạt khoảng 32 tỷ USD, chiếm khoảng 12% tổng mức bán lẻ. Sàn trả tiền theo đợt sau khi trừ phí và hàng hoàn. [THỊ TRƯỜNG: Bộ Công Thương qua Báo Đại biểu Nhân dân, 03/01/2026] [ĐỀ BÀI mục Phụ lục C]
- Thanh toán QR năm 2025 tăng 50,94% về số lượng và 124,06% về giá trị so với 2024. Khi báo có thiếu mã đơn, kế toán phải tìm giao dịch tương ứng. [THỊ TRƯỜNG: NHNN qua VnEconomy, 02/02/2026] [ĐỀ BÀI mục Phụ lục C bước 3]
- COD vẫn phổ biến và đang giảm dần. Các nguồn ước từ khoảng 1/3 đến 2/3 tùy cách đo. Bằng chứng được xác nhận một phần, chưa đủ để chốt tỷ lệ chung. [THỊ TRƯỜNG: tổng hợp kiểm chứng #15–17, 12/12/2026]
- Với hộ kinh doanh thuộc lộ trình mở rộng, việc bỏ thuế khoán từ 01/01/2026 làm tăng nhu cầu tách khoản thu bán hàng khỏi tiền chủ tự nạp. [THỊ TRƯỜNG: bảng 1.1, 12/12/2026] [SUY LUẬN]
- Nguồn số liệu và phạm vi đo nằm ở [Thị trường, bảng 1.1](../THI_TRUONG.md).

### 2.2 Quy mô tệp và giới hạn ước tính

- Bối cảnh toàn quốc: 859.048 DN hoạt động có kết quả SXKD cuối 2025 và khoảng 97% DNNVV cuối 2024 là hai số khác kỳ. Giữ riêng, chưa định lượng số DNNVV hoặc tệp sau lọc toàn quốc.
- Nền VPBank: khoảng 200.000 khách SME cuối 2025, khác số doanh nghiệp dùng NEOBiz. Áp bốn tỷ lệ lọc giả định theo thứ tự, chưa tính tỷ lệ đủ dữ liệu, đủ người duyệt hoặc đồng ý tham gia. [Khách hàng mục tiêu §2.2](../KHACH_HANG_MUC_TIEU.md#22-ước-tính-quy-mô-suy-luận--giả-định)

| Bước lọc hoặc kết quả | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Bán hàng hóa [GIẢ ĐỊNH] | 10% | 20% | 30% |
| Có online tự vận hành [GIẢ ĐỊNH] | 5% | 15% | 25% |
| Có COD hoặc sàn trả theo đợt [GIẢ ĐỊNH] | 50% | 65% | 80% |
| Chưa có ERP bao phủ đối soát [GIẢ ĐỊNH] | 50% | 65% | 80% |
| Tệp SME VPBank sau lọc, trước làm tròn | 250 | 2.535 | 9.600 |
| Quy mô làm tròn để thảo luận | ~250 | ~2.500 | ~9.600 |

Đây là độ nhạy quy mô tệp, chưa phải thống kê trực tiếp hoặc mục tiêu khách hàng chắc chắn đạt được. ROI chính giữ tệp làm việc 2.500 SME, thay đổi adoption năm 3 20%/50%/80% trong ba kịch bản, tương ứng 500/1.250/2.000 hoạt động. Các tỷ lệ adoption và tiến độ là giả định cần đối chiếu Phụ lục B gốc.

### 2.3 Phát biểu vấn đề

- Chủ doanh nghiệp biết đơn đã giao. Kế toán thấy một khoản báo có gộp. Thiếu chi tiết theo đơn, cả hai khó xác định bên nào đang giữ tiền, số thực nhận sau phí và ngày đến hạn.
- Hệ quả là khách chờ hoàn tiền, khoản quá hạn bị bỏ sót hoặc kế toán gửi khiếu nại khi tiền còn đang về. [ĐỀ BÀI mục Phụ lục C bước 3–7]
- Thành công khi kế toán truy được từng khoản về đơn và chứng từ, ưu tiên tiền của khách, đòi đúng khoản quá hạn và hẹn ngày kiểm lại khoản còn trong hạn. Chủ doanh nghiệp theo dõi được kết quả đến khi tiền thực về.

### 2.4 Nỗi đau theo dòng tiền

| Mã | Dòng tiền / kênh | Nỗi đau | Người chịu |
|---|---|---|---|
| ND-01 | COD | Hãng đã thu hộ nhưng qua hạn vẫn chưa nộp. Chủ shop thiếu tiền hàng. [DỮ LIỆU] ORD-00047 | Chủ shop |
| ND-02 | COD | Tiền còn trong ân hạn bị ghi là thất thoát, dẫn đến đòi hãng quá sớm. [DỮ LIỆU] ORD-02186 · [ĐỀ BÀI mục Phụ lục C bước 4] | Kế toán |
| ND-03 | Sàn | Sàn trả gộp nhiều đơn. Một khoản báo có khó chỉ ra đơn nào còn thiếu. [ĐỀ BÀI mục Phụ lục C bước 3] | Kế toán |
| ND-04 | Sàn | Phí đổi theo kỳ, tiền hàng hoàn bị khấu trừ. Áp sai điều khoản sẽ tính sai số sàn còn nợ. [ĐỀ BÀI mục Ghi chú nghiệp vụ ngân hàng] | Kế toán sàn |
| ND-05 | Cổng web / thẻ | Hồ sơ tranh chấp thẻ có hạn phản hồi. Gom chứng từ chậm có thể làm cửa hàng mất tiền. [ĐỀ BÀI mục Ghi chú nghiệp vụ ngân hàng] | Nhân viên thanh toán |
| ND-06 | Cổng web | Mã giao dịch của cổng và mã đơn khác nhau. Kế toán khó lần từ tiền cổng trả về đơn gốc. [ĐỀ BÀI mục Phụ lục C bước 1–3] | Kế toán |
| ND-07 | Chuyển khoản / QR | Khách chuyển đúng số tiền nhưng thiếu mã đơn. Thu ngân khó xác nhận đơn nào đã trả. [GIẢ ĐỊNH] | Thu ngân, người mua |
| ND-08 | Chuyển khoản | Khoản chuyển chưa rõ nguồn dễ bị gán nhầm vào đơn bán hàng. [ĐỀ BÀI mục Ghi chú nghiệp vụ ngân hàng] | Kế toán |
| ND-09 | Tiền của khách / cổng web | Một đơn bị thu hai lần. Khách chờ hoàn khoản bị trừ thừa. [DỮ LIỆU] ORD-00373 | Người mua, nhân viên thanh toán |
| ND-10 | Tiền của khách / đơn trả trước | Đơn đã hủy nhưng khách chưa nhận lại tiền. [ĐỀ BÀI mục Ghi chú nghiệp vụ ngân hàng] | Người mua |
| ND-11 | Sổ sách / tài khoản ngân hàng | Tiền chủ tự nạp lẫn với tiền bán. Ghi cả vào doanh thu làm sai sổ. [ĐỀ BÀI mục Ghi chú nghiệp vụ ngân hàng] | Chủ shop, kế toán |
| ND-12 | Sổ sách / công nợ | Kế toán đóng khoản phải thu khi mới gửi khiếu nại. Khoản còn thiếu biến khỏi danh sách theo dõi. [ĐỀ BÀI mục Phụ lục C bước 7] | Kế toán công nợ |

## 3. Khách hàng và kênh trọng tâm

### 3.1 Định nghĩa phân khúc

- Tuyển doanh nghiệp nhỏ và vừa bán lẻ hàng hóa, có ít nhất một kênh online tự vận hành và có hãng COD hoặc sàn trả tiền theo đợt.
- ERP hiện có chưa bao phủ đối soát xuyên kênh hoặc doanh nghiệp chưa dùng ERP. Doanh nghiệp cung cấp được dữ liệu đơn, quyết toán, sao kê và bố trí được người lập, người duyệt. Ưu tiên nơi có hai người duyệt định danh. [Khách hàng mục tiêu, mục 2.1](../KHACH_HANG_MUC_TIEU.md)

### 3.2 Các nhóm ngoài thí điểm

- Cửa hàng chỉ bán tại quầy thiếu luồng đơn online cần đối chiếu.
- F&B qua ứng dụng giao đồ ăn cần đối chiếu phí và voucher theo hợp đồng riêng.
- Doanh nghiệp chỉ bán trên sàn thiếu kênh online tự vận hành.
- Doanh nghiệp lớn hoặc đã có ERP đối soát xuyên kênh nằm ngoài phạm vi tuyển.
- Ngành dịch vụ và B2B có chu kỳ nghiệm thu, thanh toán khác bán lẻ hàng hóa.
- Hộ kinh doanh đăng ký thuộc lộ trình mở rộng. Giữ MCH-030 làm ca kiểm thử hai người duyệt. [DỮ LIỆU]

### 3.3 Trọng tâm theo loại chênh lệch

- Tiền của khách qua web/QR được xử lý trước. Kiểm tra giao dịch thu trùng (DUPLICATE_CAPTURE) và đơn hủy chưa hoàn (CANCEL_NOT_REFUNDED).
- Tiền qua hãng COD, sàn hoặc cổng. Đối chiếu tiền COD chưa nộp (COD_NOT_REMITTED), quyết toán trễ (SETTLEMENT_LATE), tiền bị giữ (PROVIDER_HOLD) và khoản bù trừ (PAYOUT_NETTING) với chứng từ.
- Khoản còn trong hạn (IN_TRANSIT) có ngày kiểm tra lại. Chỉ lập khiếu nại khi đủ bằng chứng và đã qua hạn áp dụng.

### 3.4 Lý do chọn và giới hạn bằng chứng

- Quy trình COD thực tế có phiên trả tiền và tra soát với sao kê, xác nhận bài toán nối dữ liệu vận đơn, quyết toán và ngân hàng. [GHN](https://ghn.vn/blogs/tien-thu-ho-cod)
- Nhóm chọn SME bán hàng hóa/COD/sàn làm giả thuyết phạm vi thí điểm hẹp. Khả năng cung cấp dữ liệu, bố trí người xử lý và hai người duyệt phải kiểm tra ở từng doanh nghiệp. Chưa có khảo sát so sánh đủ để kết luận nhóm này có nhu cầu hoặc mức sẵn sàng trả phí cao nhất.
- F&B có nhu cầu đối chiếu báo cáo doanh thu với tiền nhận ngân hàng theo [hướng dẫn ShopeeFood](https://merchant.shopeefood.vn/edu/article/huong-dan-doi-soat-doanh-thu). Chưa ưu tiên pilot đầu vì cần bổ sung hợp đồng, dữ liệu và nghiên cứu chuyên ngành. Không dùng việc thiếu shop F&B trong demo làm lý do loại thị trường.
- Yêu cầu demo nằm riêng ở §8.4 và phụ lục B, không tham gia xếp hạng thị trường. [Phương pháp chọn phân khúc](../research/07_phuong_phap_chon_phan_khuc.md)

### 3.5 Persona (nhân vật giả định)

| Vai trò | Mục tiêu | Nỗi đau | Hành vi | Cần gì từ sản phẩm |
|---|---|---|---|---|
| Chủ SME bán online | Biết tiền khả dụng để nhập hàng | COD quá hạn, sàn trả thiếu chi tiết (ND-01, ND-03) | Xem sao kê, hỏi kế toán khoản lớn | Tổng tiền theo bên giữ, hạn và chứng từ để duyệt đòi |
| Kế toán cửa hàng | Chốt công nợ đúng từng đơn | Phí sàn đổi, mã cổng lệch, dễ đóng nợ sớm (ND-04, ND-06, ND-12) | Ghép file đơn, quyết toán và sao kê | Truy đến dòng gốc, lập hồ sơ và theo dõi tới khi tiền về |
| Chủ hộ chưa có kế toán (lộ trình) | Biết hôm nay cần xử lý việc nào | Dễ đòi sớm hoặc lẫn tiền tự nạp (ND-02, ND-11) | Tự kiểm tra tài khoản trên điện thoại | Danh sách việc bằng tiếng Việt, ngày kiểm lại và bước mời người duyệt thứ hai |
| RM VPBank | Tư vấn kênh thu phù hợp cho cửa hàng phụ trách | Báo có thiếu tham chiếu, doanh thu lẫn tiền tự nạp (ND-07, ND-11) | Trao đổi với chủ shop về khoản khó khớp | Số liệu đã xác minh trong phạm vi được phép và lý do đề xuất kênh |

**Cần người xác nhận**

- BA/PO và VPBank kiểm lại nền DNNVV cùng kỳ và bốn tỷ lệ lọc cho từng tệp. Phỏng vấn cửa hàng để đo tần suất lệch, thời gian xử lý và mức sẵn sàng trả phí.
- VPBank xác nhận cách đăng ký, cấp và thu hồi quyền của người duyệt thứ hai trước khi tuyển hộ một chủ.

## 4. Các bên liên quan và nhu cầu
| Bên | Vai trò | Nhu cầu | Mối quan tâm / rủi ro | Ảnh hưởng · Quan tâm | Sản phẩm phục vụ thế nào |
|---|---|---|---|---|---|
| Chủ shop / chủ hộ | Người dùng chính | Biết bán được bao nhiêu so với thực nhận | Mất tiền, tốn thời gian | Cao · Cao | Màn tổng quan, việc cần làm |
| Kế toán | Người lập đề xuất | Đối soát, sửa sổ, làm hồ sơ khiếu nại | Sai sổ, thiếu bằng chứng | Trung bình · Cao | Chi tiết đơn, bằng chứng |
| RM VPBank | Người dùng | Hiểu vấn đề thu tiền, gợi ý dịch vụ | Chỉ thấy cửa hàng mình phụ trách | Cao · Trung bình | Màn RM, đề xuất kênh |
| Cổng / sàn / hãng vận chuyển | Bên nhận khiếu nại | Khiếu nại chính xác, có bằng chứng | Khiếu nại sai | Thấp · Thấp | Gói bằng chứng chuẩn |
| Tuân thủ / AML, pháp chế VPBank | Kiểm soát | Lưu vết, che dữ liệu, ghi nhận đồng ý | Phạt theo Luật BVDLCN | Cao · Trung bình | Audit trail, consent |
| Người mua | Chủ thể dữ liệu | Được hoàn tiền, không lộ dữ liệu | Tiền bị giữ | Thấp · Cao | Ưu tiên tiền của khách, che dữ liệu |

## 5. Quy trình As-Is và To-Be *(chi tiết ở file sơ đồ riêng)*
- **Làn bơi (swimlane):** Chủ shop/Kế toán · Agent AI · Bộ luật đối soát · Người duyệt 1 · Người duyệt 2 · Bên thứ ba (giả lập) · RM
- 5.1 **As-Is:** 8 bước theo Phụ lục C, mỗi bước gắn điểm đau (mã ND)
- 5.2 **To-Be:** ghi rõ bước nào luật làm, bước nào AI làm, bước nào người duyệt. Có các nhánh:
  - Tiền của khách được xử lý trước
  - **Còn trong hạn → chờ, hẹn ngày kiểm tra lại**
  - Trên 1 triệu đồng hoặc có sửa sổ → cần 2 người duyệt
  - Che dữ liệu người mua trước khi đưa vào AI
  - Ghi nhận đồng ý của cửa hàng trước khi dùng doanh thu đã xác minh
- 5.3 **Bảng so sánh As-Is và To-Be:** bước · ai làm · thời gian · rủi ro giảm được

## 6. Phạm vi MVP và phần loại trừ
| Hạng mục | Trong MVP | Ngoài MVP / Lộ trình | Lý do |
|---|---|---|---|
| Tính tiền và ngày tiền về | Đủ 2.400 đơn (R6) | – | Đề bài 6.2 |
| Điều tra sâu | Kênh và loại chênh lệch trọng tâm | Các kênh còn lại chỉ ở mức cơ bản | Phân khúc |
| Tiền mặt | Hiện chênh két theo ngày, gắn nhãn "chưa đối soát" | Đối soát sâu | Đề bài cho phép bỏ; không có bên thứ ba trả tiền về để đối chiếu; chống rửa tiền cần quy trình riêng (V4) |
| Kết nối với cổng / sàn / hãng vận chuyển | Giả lập | Gọi API thật | Đề bài 6.1 |
| Cho vay theo doanh thu đã xác minh | Chỉ có bước ghi nhận đồng ý | Lộ trình | Đề bài |
| VietQR động / tài khoản ảo theo từng đơn | – | Lộ trình | Ghi chú nghiệp vụ |

## 7. Yêu cầu nghiệp vụ và độ ưu tiên
- Đánh độ ưu tiên theo **MoSCoW** (Must / Should / Could / Won't)
- Nhóm yêu cầu: Phân tích · Dự báo · Đánh giá · Đề xuất · Bảo vệ người dùng · Đề xuất kênh và VPBank · Dữ liệu và bảo mật

| Mã | Yêu cầu | Ưu tiên | Căn cứ | Cách kiểm |
|---|---|---|---|---|
| BR-01 | Tính số tiền thực nhận theo hợp đồng cho mọi đơn | Must | ĐỀ BÀI 6.2, Phụ lục A | Khớp practice_set 50/50 đơn |
| BR-0x | Không bao giờ coi tiền IN_TRANSIT là mất | Must | Phần C (lỗi bị trừ nặng) | 0 đề xuất đòi tiền cho đơn còn trong hạn |
| BR-0x | Mọi hành động cần 1 người duyệt có tên; cần người thứ 2 khi trên 1 triệu đồng hoặc có sửa sổ | Must | ĐỀ BÀI 6.4 | 100% hành động có người duyệt |

## 8. Use case và User story
- 8.1 **Actor và sơ đồ use case**
- 8.2 **UC-xx:** xem tổng quan · dự báo tiền về · danh sách đơn lệch · điều tra một đơn · lập đề xuất · duyệt 1 hoặc 2 cấp · theo dõi đến khi đóng · đề xuất kênh · màn RM · ghi nhận đồng ý
- 8.3 **US-xx:** viết "Là … tôi muốn … để …", tiêu chí nghiệm thu theo mẫu **Cho trước – Khi – Thì**
- 8.4 **Gắn 4 tình huống demo:**

| Tình huống | Đơn / Cửa hàng | Story | Kết quả mong đợi |
|---|---|---|---|
| 1. Tiền đang rủi ro | ORD-00047 / MCH-018 | Đòi tiền COD quá hạn | Đã quá hạn chưa, số tiền sau phí hãng, giao carrier_ops *(dev xác nhận số)* |
| 2. Tiền của khách | ORD-00373 / MCH-011 | Thu 2 lần hoặc hoàn tiền | Ưu tiên 1, hoàn tiền cho khách, kèm người duyệt |
| 3. **Không làm gì, chờ** | ORD-02186 / MCH-018 | Đơn COD còn trong hạn | "Chưa tới hạn, không đòi"; khóa nút khiếu nại; hiện ngày kiểm tra lại |
| 4. Tự chọn | ORD-01646 / MCH-030 (ca kiểm thử hộ kinh doanh) | COD quá hạn | Đề xuất đòi 2.483.020đ; trên 1 triệu nên cần **2 người duyệt** |

## 9. Phương pháp đối soát và vai trò của AI
- 9.1 **Thứ tự đối chiếu:** đơn → thanh toán / hoàn tiền / vận đơn COD → quyết toán → sao kê → sổ cái và sổ phải thu
- 9.2 **Nối khóa:**
  - bank_reference = end_to_end_id
  - provider_txn_id
  - channel_order_ref (đã bỏ khoảng trắng đầu/cuối)
  - Khi mã đơn hai bên lệch nhau thì tin mã phía cổng
- 9.3 **Phân loại:** chậm / mất / thừa / lỗi ghi sổ / còn trong hạn → ánh xạ sang loss_stage và 22 mã nguyên nhân
- 9.4 **Gán nguyên nhân chỉ bằng bằng chứng đối soát:** loại dòng, mốc thời gian, số tiền. **Không** dựa vào câu chữ mô tả, mã ID hay thứ tự dòng
- 9.5 **Phân vai:**
  - **Luật** làm: tính tiền, tính ngày, so khớp
  - **AI** làm: giải thích dễ hiểu, xử lý ca mơ hồ có nhiều nguyên nhân, soạn hồ sơ khiếu nại kèm bằng chứng, tóm tắt cho chủ hộ và RM, gợi ý kênh
- 9.6 **Khi AI sai:** luật kiểm lại đầu ra của AI · AI không được sửa số tiền · có độ tin cậy · người duyệt quyết định cuối
- 9.7 **Tiền không phải doanh thu:**
  - Tách lãi, phí tài khoản, góp vốn, dòng adjustment không gắn đơn
  - Chuyển khoản không rõ nguồn thì ghi nhận và phân loại làm tín hiệu chống rửa tiền, không loại bỏ

## 10. Quy tắc nghiệp vụ và tham số
- 10.1 **Công thức Phụ lục A** viết lại dễ hiểu, kèm 1 ví dụ có số

**10.2 Bảng tham số**

| Mã | Tham số | Giá trị | Lý do / nguồn |
|---|---|---|---|
| P-01 | Ngày chốt | 02/12/2026 23:59:59 | ĐỀ BÀI Phụ lục A |
| P-02 | Ngày làm việc | Thứ Hai–thứ Sáu, nghỉ 02/09/2026 | ĐỀ BÀI Phụ lục A |
| P-03 | Ân hạn | 1 ngày làm việc | ĐỀ BÀI Phụ lục A |
| P-04 | SLA theo nhà cung cấp | COD 7, Shopee 2, TikTok 3, OnePay 2, ví/QR 1… | sla_policies.csv |
| P-05 | Ngưỡng 2 người duyệt | Trên 1.000.000đ hoặc có sửa sổ | ĐỀ BÀI 6.4 |
| P-06 | Sai số cho phép khi so tiền | 0đ sau làm tròn cùng cơ sở tính | Phụ lục A làm tròn đến đồng. Chênh lệch còn lại cần được kiểm tra kèm bằng chứng. |
| P-07 | Nhóm tuổi nợ | 0–7 / 8–30 / trên 30 ngày | GIẢ ĐỊNH |
| P-08 | Mốc đổi phí MoMo | 110 bps → 150 bps từ 15/10/2026 | reconciliation-rules.md |
| P-09 | Hạn phản hồi tranh chấp thẻ / thời hạn khiếu nại NHNN | *Cần nguồn* | [01/04] hoặc GIẢ ĐỊNH |

**10.3 Quy tắc ưu tiên (QT):**
1. Tiền của khách
2. Khoản có hạn chót
3. Tiền đang rủi ro (xếp theo số tiền và tuổi nợ)
4. Lỗi sổ
5. IN_TRANSIT và NONE: không làm gì

**10.4 Bảng quyết định theo đủ 22 mã nguyên nhân** (từ root_causes.csv)

| Mã | Ngoại lệ? | Hành động | Đội xử lý | Sửa sổ? | Số người duyệt | Bằng chứng | Gửi cho |
|---|---|---|---|---|---|---|---|
| IN_TRANSIT | Không | Chờ, hẹn kiểm tra lại | – | Không | 0 (chỉ theo dõi) | Ngày dự kiến tiền về | – |
| COD_NOT_REMITTED | Có | Đòi tiền COD sau phí hãng | carrier_ops | Không | 1, hoặc 2 nếu trên 1 triệu | Vận đơn, ngày giao, bảng kê | Hãng vận chuyển |
| DUPLICATE_CAPTURE | Có | Hoàn / void 1 giao dịch | payment_ops | Có | 2 | 2 giao dịch thành công | Cổng thanh toán |

- 10.5 **Ma trận phê duyệt (maker-checker):** người lập khác người duyệt; ngưỡng tiền theo từng cấp
- 10.6 **Lưu vết:** mỗi phát hiện và mỗi hành động đều gắn dòng dữ liệu gốc, người duyệt và thời điểm
- 10.7 **Bảo vệ dữ liệu:**
  - Che tên và số điện thoại người mua trong prompt, log, video
  - Phân quyền theo cửa hàng
  - Ghi nhận đồng ý của cửa hàng

## 11. Đề xuất kênh thu tiền và phương án VPBank
- 11.1 **Phương pháp chấm kênh:**
  - Tiêu chí: phí thực tế so với hợp đồng · tốc độ tiền về · tỷ lệ khớp · tiền đang rủi ro · tuổi nợ · mức phụ thuộc bên thứ ba
  - Mỗi tiêu chí có trọng số và lý do
  - Kết luận một trong 4 loại: giữ / đổi nhà cung cấp / thêm / bỏ kênh
- 11.2 **Bảng giá trị VPBank theo 6 dòng tiền (V3)**

| Dòng tiền | Ai đang giữ tiền | Dịch vụ VPBank gần nhất | VPBank được gì | Nguồn |
|---|---|---|---|---|
| COD | Hãng vận chuyển | (chỉ hỗ trợ bằng chứng) | Dữ liệu, giữ chân khách | GIẢ ĐỊNH |
| Sàn | Sàn | (chỉ hỗ trợ bằng chứng) | Dữ liệu | ĐỀ BÀI ghi chú |
| Cổng web (thẻ / ví / QR) | Cổng thanh toán | EcomPay | Phí, CASA | [04 #31] |
| Chuyển khoản / VietQR | Ngân hàng | MerchantQR 0,3% / 0,6% (chưa VAT) | Phí, CASA | [04 #31, #32] |
| Tại quầy | Đơn vị chấp nhận thẻ | POS / SmartPOS / SoftPOS | Phí; theo dõi tranh chấp thẻ | [04 #31] |
| Cho vay | – | Vay theo doanh thu đã xác minh | Lãi vay | Lộ trình |

- 11.3 **Quy tắc R4:**
  - Phí VPBank chỉ lấy từ nguồn công khai có ngày
  - Thời gian tiền về của VPBank ghi [GIẢ ĐỊNH]
  - Không có "0%" (ưu đãi đã hết hạn 26/11/2026)
  - Không dùng phí trong dữ liệu giả làm phí VPBank
- 11.4 **Khung màn hình cho 2 cửa hàng demo:**
  - MCH-018: phương án VPBank cho **cả quầy và web**
  - MCH-011: phương án cho web; với sàn ghi rõ "ngân hàng chỉ hỗ trợ bằng chứng"
- 11.5 **CASA:**
  - Với hộ kinh doanh: dẫn TT 25/2025, TT 18/2026 (đã sửa bởi TT 50/2026)
  - Với công ty: ghi là giả định thiết kế

## 12. Giả định, ràng buộc và rủi ro
- **GA-xx:** giả định · lý do · cách kiểm lại
- **Ràng buộc:** đề bài, pháp lý, dữ liệu, thời gian

| Mã | Rủi ro | Khả năng | Ảnh hưởng | Cách giảm | Người phụ trách |
|---|---|---|---|---|---|
| RR-01 | AI giải thích sai nguyên nhân | TB | Cao | Luật kiểm lại; có người duyệt | Dev + BA |
| RR-02 | Đòi nhầm tiền còn trong hạn | TB | Cao | Chặn cứng IN_TRANSIT | Dev |
| RR-03 | Lộ dữ liệu người mua hoặc giữa các cửa hàng | Thấp | Rất cao | Che dữ liệu, phân quyền | Dev |

## 13. Chỉ số thành công và lợi ích kỳ vọng
| Nhóm | KPI | Công thức | Mục tiêu | Nguồn đo |
|---|---|---|---|---|
| Người bán | Giờ đối soát tiết kiệm | 6 giờ/cửa hàng/tuần × % giảm | GIẢ ĐỊNH | Phụ lục B |
| Người bán | Tiền thu hồi | Tổng số tiền đã duyệt đòi rồi đòi được | – | Hệ thống |
| Ngân hàng | CASA, phí dịch vụ, khách rời bỏ, chi phí phục vụ | – | – | Ghi chú nghiệp vụ |
| Agent | Độ chính xác số tiền và ngày | Số đơn đúng / 50 đơn practice_set | 100% | practice_set |
| Agent | Đòi nhầm IN_TRANSIT | Số lần | 0 | Log |
| Agent | Hành động có người duyệt | % | 100% | Audit trail |

- **Nối sang slide tài chính 8.2:**
  - Tham số đang dẫn theo hồ sơ nội bộ: 3 năm, chiết khấu 12%, 1.760 giờ/FTE-năm. Cần đối chiếu đề bài gốc trước khi khóa bài.
  - Mô hình làm việc: tệp 2.500 SME, adoption năm 3 20%/50%/80% theo ba kịch bản; tiến độ năm 1/2/3 bằng 40%/75%/100% số hoạt động năm 3. Giữ dự toán thương mại hiện có và lợi ích 2,785 triệu/merchant/năm; NPV lần lượt −12,55/−9,32/−6,09 tỷ. Các tỷ lệ là giả định, cần đối chiếu nguyên văn Phụ lục B. Dự toán pilot riêng chưa có. [Bảng ROI tính lại](../THI_TRUONG.md#3-số-liệu-tài-chính-chuyển-sang-slide)

## 14. Ma trận truy vết
| Nỗi đau | Yêu cầu | Tính năng / Màn hình | User story | Tình huống demo / test | KPI |
|---|---|---|---|---|---|
| ND-01 COD bị giữ | BR-.. | SC-3 Chi tiết đơn | US-.. | ORD-00047, ORD-01646 | Tiền thu hồi |
| ND-02 Nhầm tiền đang về | BR-.. | SC-2 Danh sách đơn lệch | US-.. | ORD-02186 | Đòi nhầm = 0 |

- **Danh sách màn hình:**
  - SC-1 Tổng quan cửa hàng
  - SC-2 Danh sách đơn lệch
  - SC-3 Chi tiết đơn
  - SC-4 Hàng chờ duyệt
  - SC-5 Đề xuất kênh và VPBank
  - SC-6 Ghi nhận đồng ý
  - SC-7 Góc nhìn RM

## Phụ lục
- **A.** Căn cứ thị trường, giả thuyết phạm vi và điều kiện mở lại quyết định (research/07). Bảng điểm debate có tiêu chí khớp demo là lịch sử đã thay thế.
- **B.** Kiểm thử demo [DỮ LIỆU]: kiểm 3 đơn bắt buộc, 2 màn hình merchant và ca ORD-01646 theo §8.4. Không dùng kết quả phủ demo để suy nhu cầu hoặc xếp hạng thị trường.
- **C.** Danh mục nguồn: mã · tên · đơn vị · ngày · URL · nhãn của file 04 · dùng ở mục nào
- **D.** Thuật ngữ Việt – Anh

---

## Việc cần chốt với nhóm
1. BA/PO xác nhận phạm vi pháp lý của thời hạn tra soát, điều kiện người duyệt thứ hai cho hộ và các khoản phí/SLA VPBank còn mở.
2. Dev/QA xác nhận số tiền và ngày cho 4 tình huống, gồm ORD-01646 là ca 4 đã chọn.
