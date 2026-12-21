# Vòng tranh luận 1 – Bên ĐỀ XUẤT: chọn nhóm khách hàng và kênh trọng tâm

> **Hồ sơ lịch sử, đã thay thế một phần sau feedback 12/12/2026.** Tiêu chí khớp demo/phủ merchant và các kết luận loại F&B dựa trên dataset không dùng để chọn thị trường. Quyết định hiện hành và giới hạn bằng chứng ở [07_phuong_phap_chon_phan_khuc.md](../07_phuong_phap_chon_phan_khuc.md), [khách hàng mục tiêu](../../KHACH_HANG_MUC_TIEU.md) và [ROI hiện hành](../06_mo_hinh_roi.md). Giữ nội dung tranh luận bên dưới để tra cứu lịch sử.

- Dự án: Hack4Biz 2026, Vòng 2, Chủ đề 2 "AI Merchant Revenue Assurance Agent" (VPBank)
- Ngày viết: 11/12/2026. Hạn nộp bài: 23/12/2026.
- Vai trò: bên đề xuất, vòng 1. Không tìm thêm nguồn web mới. Chỉ dùng 4 file nghiên cứu trong `research/`, đề bài và kiểm tra nhanh bộ dữ liệu của ban tổ chức.

**Cách ghi nguồn trong tài liệu này** (giám khảo yêu cầu tách rõ 3 loại thông tin):

| Ký hiệu | Nghĩa |
|---|---|
| **[01 #25]** | Dòng 25 trong bảng của file `01_thi_truong_phap_ly.md`. Tương tự cho file 02, 03. Ngày xuất bản nằm trong file gốc |
| **[DỮ LIỆU]** | Quan sát từ bộ dữ liệu giả lập của ban tổ chức (file `00` hoặc bên đề xuất tự đếm). Lỗi trong dữ liệu bị tăng cố ý, nên **không phải bằng chứng thị trường**, chỉ dùng để kiểm tra phân khúc có khớp demo hay không |
| **[GIẢ ĐỊNH]** | Con số nhóm tự đặt vì chưa có nguồn. Phải kiểm chứng trước khi đưa vào pitch |
| **[SUY LUẬN]** | Phép tính của nhóm dựa trên các số có nguồn |
| **[ĐỀ BÀI]** | Tham số hoặc quy tắc do ban tổ chức cho (ví dụ Phụ lục B), không phải số liệu thị trường |

---

## 1. Kết luận đề xuất (đọc phần này là đủ)

1. **Chọn phân khúc C\*: "Người bán online có giao hàng thu hộ (COD), quy mô nhỏ và vừa".** Gồm công ty nhỏ và vừa, cùng hộ kinh doanh doanh thu trên 1 tỷ đồng/năm. Họ tự bán qua website hoặc mạng xã hội, giao hàng COD qua hãng vận chuyển, nhận tiền qua cổng thanh toán, ví, QR. Họ có thể bán thêm trên sàn hoặc tại cửa hàng. C\* là cách viết chính xác của ứng viên C.
2. **Điểm có trọng số: C\* = 4,45/5**, cao nhất. Xếp sau là C viết nguyên văn (4,05) và D sau khi sửa định nghĩa (3,95). A, B, E và D viết nguyên văn bị loại vì không phủ được MCH-018 hoặc MCH-011.
3. **Kênh trọng tâm: những khoản tiền đang do bên thứ ba giữ hộ.** Làm sâu cho COD qua hãng vận chuyển, thanh toán trên website (cổng, ví, QR, chuyển khoản) và sàn TMĐT. Thanh toán không dùng tiền mặt tại quầy chỉ làm ở mức cơ bản. **Tiền mặt nằm ngoài phạm vi đối soát sâu**. Agent vẫn tính tiền và ngày tiền về cho đủ 2.400 đơn như đề bài yêu cầu.
4. **Quy mô thị trường ước tính:** TAM khoảng 540.000 người bán (khoảng 325.000–760.000). SAM mà VPBank chạm được qua kênh sẵn có khoảng 76.000. Cả hai đều dựa trên một giả định chưa có nguồn: 25% số người bán có bán online kèm COD. Chi tiết ở mục 6.
5. **Tình huống demo thứ 4 đề xuất: ORD-00418 của MCH-030** (hộ kinh doanh bán web, Shopee, Lazada và có COD). Sàn trừ 40.000đ "phạt giao trễ" dù đơn giao sớm 20 phút. Agent tách từng khoản trong đợt tiền sàn trả về, cho thấy 3 khoản trừ đúng hợp đồng và 1 khoản trừ sai, rồi soạn khiếu nại để người duyệt ký.

---

## 2. Điều kiện loại trực tiếp (knock-out): phải phủ MCH-018 và MCH-011

Kiểm tra trên dữ liệu **[DỮ LIỆU]**:

| Điểm kiểm tra | MCH-018 Organic Góc Bếp | MCH-011 Denim Dust Studio |
|---|---|---|
| Loại hình, quy mô | Công ty, nhỏ, tạp hóa | Công ty, **vừa**, thời trang |
| Kênh bán (cột `channels`) | Quầy (POS) + Web: **chỉ 2 kênh, không bán trên sàn** | Web + Shopee + TikTok: 3 kênh, **không có quầy** |
| Số đơn theo kênh | Web 32, quầy 27 | Web 28, TikTok 20, Shopee 11 (sàn chiếm 31/59 đơn) |
| Hãng COD | J&T, GHN, GHTK | GHN, J&T |
| Số bên trung gian trả tiền | 10 (3 hãng COD, OnePay, VNPAY, MoMo, ZaloPay, VietQR, chuyển khoản, tiền mặt) | 10 (2 sàn, 2 hãng COD, VNPAY, OnePay, MoMo, ZaloPay, VietQR, chuyển khoản) |

**Cả 3 đơn bắt buộc đều thuộc kênh Web** **[DỮ LIỆU]**:
- ORD-00047 (MCH-018): COD qua J&T, khách trả 436.000đ, hãng đã thu nhưng chưa nộp tiền, hạn dự kiến 14/09/2026.
- ORD-00373 (MCH-011): khách trả qua cổng VNPAY QR, **bị thu 2 lần** 931.000đ cách nhau 3 phút.
- ORD-02186 (MCH-018): COD qua GHTK, hạn dự kiến đúng ngày chốt 02/12/2026, vẫn còn trong hạn.

**Hệ quả:** phân khúc phải chứa **công ty có website và COD**. Định nghĩa không được buộc người bán phải có quầy (vì MCH-011 không có quầy), không được buộc phải bán trên sàn (vì MCH-018 không bán sàn), và không được chỉ giới hạn ở "công ty nhỏ" (vì MCH-011 là công ty vừa).

---

## 3. Bảng chấm điểm

**Tiêu chí và trọng số:**
- Mức độ nỗi đau thất thoát và đối soát: 25%
- Bằng chứng thị trường có ngày: 20%
- Khớp dữ liệu và 4 tình huống demo: 20%
- Giá trị cho VPBank (CASA, acquiring, cho vay): 20%
- Khả thi xây MVP trước 23/12: 15%

Điểm mỗi tiêu chí từ 1 (thấp) đến 5 (cao).

| Ứng viên | Nỗi đau (25%) | Bằng chứng (20%) | Khớp demo (20%) | VPBank (20%) | MVP (15%) | **Tổng** | Knock-out |
|---|---|---|---|---|---|---|---|
| A. Hộ KD bán tại quầy (POS/QR/tiền mặt), ăn uống/tạp hóa | 2 | 4 | 1 | 4 | 4 | **2,90** | **Loại.** MCH-018 và MCH-011 đều là công ty có online và COD |
| B. SME đa kênh online (web + sàn), không trọng tâm COD | 4 | 4 | 2 | 3 | 3 | **3,25** | **Không đạt.** MCH-018 không bán sàn; 2/3 đơn bắt buộc là COD |
| C. Shop online có COD (viết nguyên văn) | 5 | 3 | 4 | 4 | 4 | **4,05** | Đạt nếu hiểu rộng; nếu hiểu chặt ("chỉ bán online") thì MCH-018 (có quầy) và MCH-011 (bán sàn) bị loại |
| **C\*. Người bán online có COD, quy mô nhỏ và vừa (C viết chính xác)** | **5** | **4** | **5** | **4** | **4** | **4,45** | **Đạt** |
| D. Người bán nhỏ omnichannel ≥3 kênh (viết nguyên văn) | 5 | 3 | 2 | 5 | 2 | **3,55** | **Không đạt.** "Công ty nhỏ" loại MCH-011 (công ty vừa); "quầy + web + sàn" loại MCH-018 (2 kênh) |
| D sửa lại ("≥3 kênh **thu tiền**", bỏ chữ "nhỏ") | 5 | 3 | 4 | 5 | 2 | **3,95** | Đạt |
| E. Quán ăn F&B đa kênh (quầy + GrabFood/ShopeeFood) | 4 | 4 | 1 | 3 | 4 | **3,20** | **Loại.** Hai cửa hàng demo không bán đồ ăn, không dùng app giao đồ ăn |

Cách tính, ví dụ C\*: 5×0,25 + 4×0,20 + 5×0,20 + 4×0,20 + 4×0,15 = 1,25 + 0,80 + 1,00 + 0,80 + 0,60 = **4,45**.

### 3.1. Lý do cho từng điểm

**A. Hộ KD bán tại quầy**
- *Nỗi đau 2:* tiền QR và ví về gần như ngay lập tức [02 #22, #23]. Rủi ro chính là ảnh chuyển khoản giả [02 #24, dữ liệu cũ] và trộn tiền cá nhân với tiền kinh doanh [02 #33]. Đây chủ yếu là nỗi lo thuế, ít khoản tiền "biến mất" ở bên thứ ba.
- *Bằng chứng 4:* rất nhiều nguồn mới về chính sách 2026 [01 #10–#14] và khảo sát hộ kinh doanh của VCCI [02 #28, #29].
- *VPBank 4:* tài khoản đúng tên hộ mang lại CASA [01 #14], MerchantQR và SoftPOS [03 #2, #3]. Nhưng thị trường đã đông: Techcombank phục vụ hơn 2,5 triệu hộ [03 #15], các ngân hàng khác tặng app miễn phí [03 #16].
- *Knock-out:* không phủ hai cửa hàng demo.

**B. SME đa kênh online, không trọng tâm COD**
- *Nỗi đau 4:* sàn trừ khoảng 32% doanh thu trước khi trả tiền [02 #7], phí đổi nhiều lần trong năm [02 #1–#6], sàn khấu trừ thuế tại nguồn [02 #11, #12].
- *Khớp demo 2:* hai trong ba đơn bắt buộc là COD trên web. MCH-018 không bán trên sàn.
- *VPBank 3:* tiền sàn đi qua ví của sàn, không qua dịch vụ chấp nhận thanh toán của VPBank. VPBank chỉ được CASA nếu tài khoản nhận tiền mở tại VPBank.

**C. Shop online có COD (viết nguyên văn)**
- *Nỗi đau 5:* tiền COD nằm ở hãng vận chuyển, mà hãng không phải trung gian thanh toán được cấp phép [ĐỀ BÀI, ghi chú nghiệp vụ]. Hãng trả tiền theo lịch, đã trừ phí [02 #15, #16]. Đã có vụ nhân viên giao hàng khai "giao không thành công" để giữ tiền [02 #17], và vụ hãng phá sản sau khi lạm dụng 5,5 tỷ tiền thu hộ [02 #18, dữ liệu cũ]. Tỷ lệ hoàn hàng 15–20% [01 #26].
- *Bằng chứng 3:* số liệu COD vừa cũ vừa vênh nhau: hơn 80% (2022), 67% (2024), 35% người mua ưa thích (2025) [01 #26, #27]. Antom còn ước chỉ 16% nhưng chưa xác minh được [02 mục 4]. Chưa có số người bán qua web hoặc mạng xã hội.
- *Khớp demo 4:* khớp cả 3 đơn bắt buộc. Nhưng câu chữ không nhắc sàn (31/59 đơn của MCH-011) và quầy (27/59 đơn của MCH-018) [DỮ LIỆU].

**C\*. Người bán online có COD, quy mô nhỏ và vừa**
- *Bằng chứng 4:* ngoài bằng chứng của C, C\* được dùng thêm nhóm bằng chứng về phí sàn năm 2025–2026 [02 #1–#8, #11, #12], quy mô sàn [01 #25] và nghĩa vụ của hộ trên 1 tỷ đồng [01 #11–#14]. Điểm vẫn chưa đạt 5 vì phần COD yếu (như trên) và nhiều dòng chỉ có 1 nguồn.
- *Khớp demo 5:* trong dữ liệu có 22/40 cửa hàng có COD. Tất cả đều có website, gồm 19 công ty (12 nhỏ, 7 vừa) và 3 hộ kinh doanh. Nhóm này chiếm 1.315/2.400 đơn (54,8%) và **79,2% tổng tiền khách trả** [DỮ LIỆU]. Nhóm phủ cả 3 đơn bắt buộc, cả 2 màn hình cửa hàng, và có hộ kinh doanh để làm tình huống thứ 4.
- *VPBank 4:* có thể đề xuất chuyển một phần COD sang trả trước qua EcomPay hoặc MerchantQR động theo đơn [03 #3, #4], và đưa tài khoản nhận tiền về VPBank để tăng CASA [03 #12]. Chưa đạt 5 vì tiền sàn không đi qua dịch vụ chấp nhận thanh toán của VPBank.
- *MVP 4:* quy tắc COD đơn giản (7 ngày làm việc, đòi số tiền sau phí hãng) [ĐỀ BÀI, Phụ lục A]. Đề bài đã bắt chạy hết mọi đơn, nên khối lượng tính toán như nhau ở mọi phân khúc. C\* chỉ làm sâu thêm phần sàn, mà công thức hợp đồng đã có sẵn.

**D. Omnichannel ≥3 kênh**
- *VPBank 5:* liên quan tới mọi sản phẩm của VPBank: POS, SoftPOS, MerchantQR, EcomPay [03 #1–#4].
- *Bằng chứng 3:* chưa có số liệu về tỷ lệ người bán từ 3 kênh trở lên [03 mục 4, "Tỷ lệ hộ kinh doanh bán đa kênh: chưa tìm"].
- *MVP 2:* phải làm sâu cả tiền mặt, app giao đồ ăn, thẻ tại quầy, sàn và COD trong 12 ngày.
- *Nếu sửa định nghĩa:* D sẽ đạt knock-out, nhưng khi đó D thực chất là C\* cộng thêm tiền mặt và app giao đồ ăn. Phạm vi rộng hơn mà không thêm điểm khớp demo.

**E. F&B đa kênh**
- *Nỗi đau 4:* app chiết khấu 20–30%, cộng 10–20% phí ẩn [02 #25]. ShopeeFood đối soát theo tháng, chỉ cho 2 ngày làm việc để phản hồi [02 #26].
- *Knock-out:* không phủ hai cửa hàng demo. Nên để làm hướng mở rộng giai đoạn 2.

### 3.2. Áp luật hòa (chênh dưới 0,3 thì chọn phạm vi hẹp hơn)
- C\* (4,45) so với D sửa lại (3,95): chênh 0,50. Không hòa, chọn C\*.
- C\* so với C nguyên văn (4,05): chênh 0,40. Không hòa. Hơn nữa, C hiểu theo nghĩa chặt thì bị loại (xem mục 2), còn hiểu theo nghĩa rộng thì chính là C\*. C\* cũng **hẹp hơn C** ở một điểm: loại hộ doanh thu dưới 1 tỷ và cá nhân bán online nhỏ lẻ.
- **Thử độ nhạy:** nếu bên phản biện hạ điểm bằng chứng của C\* xuống 3, C\* còn 4,25, vẫn hơn D sửa lại 0,30. Nếu bên phản biện nâng điểm MVP của D lên 3, D sửa lại thành 4,10, vẫn kém C\* 0,35. C\* chỉ mất vị trí đầu khi có ít nhất hai tiêu chí cùng bị đổi điểm theo hướng bất lợi.

---

## 4. Định nghĩa phân khúc được chọn (để đưa vào BRD)

**Tên:** Người bán online có giao hàng thu hộ (COD), quy mô nhỏ và vừa.

| Tiêu chí | Đưa vào | Loại ra | Lý do / nguồn |
|---|---|---|---|
| Loại hình, quy mô | Công ty nhỏ và vừa; hộ kinh doanh doanh thu trên 1 tỷ đồng/năm | Hộ dưới 1 tỷ; cá nhân bán nhỏ lẻ; chuỗi lớn và nhà bán Mall đã có ERP | Hộ trên 1 tỷ phải dùng hóa đơn điện tử, tự kê khai và khai báo mọi tài khoản/ví [01 #11–#13]. Nhóm doanh thu 500 triệu–3 tỷ có 77,1% thấy gánh nặng thời gian tuân thủ lớn, nhóm trên 3 tỷ là 87,3% [02 #29]. Hộ dưới 1 tỷ được miễn thuế GTGT/TNCN [01 #12] và đã có app miễn phí của ngân hàng [03 #16] |
| Kênh bắt buộc | Có bán online tự vận hành (website, fanpage, mạng xã hội) **và** giao COD qua ít nhất 1 hãng vận chuyển | Người bán chỉ có quầy; người bán chỉ trên sàn, không tự giao COD | Đây là điểm chung của cả 3 đơn bắt buộc [DỮ LIỆU] |
| Kênh phụ (được phép có) | Sàn TMĐT, cửa hàng tại quầy | Không có | MCH-011 có 31/59 đơn trên sàn; MCH-018 có 27/59 đơn tại quầy [DỮ LIỆU] |
| Dấu hiệu nhận biết | Tiền về từ **ít nhất 3 bên trung gian** (hãng vận chuyển, cổng/ví, sàn) | Không có | Mỗi bên có lịch trả tiền, cách trừ phí và báo cáo riêng [ĐỀ BÀI, mục 1] |

---

## 5. Kênh và loại chênh lệch trọng tâm trong MVP

**Nguyên tắc:** engine vẫn tính **số tiền được nhận theo hợp đồng và ngày tiền về cho đủ 2.400 đơn**, vì giám khảo chấm "chạy trọn quy trình trên mọi đơn" [ĐỀ BÀI, mục C]. Việc chọn trọng tâm chỉ quyết định **độ sâu**: phần nào có quy tắc điều tra riêng, kịch bản hành động riêng và màn hình được làm kỹ.

### 5.1. Theo kênh

| Kênh / nhóm kênh | Mức trong MVP | Lý do |
|---|---|---|
| **COD qua hãng vận chuyển** (J&T, GHN, GHTK) | **Sâu** | 2/3 đơn bắt buộc. Tiền nằm ở bên không có giấy phép trung gian thanh toán, chỉ được hợp đồng bảo vệ [ĐỀ BÀI]. Hãng trả tiền theo lịch, đã trừ phí [02 #15, #16]. Đã có vụ gian lận [02 #17] |
| **Thanh toán trên website** (cổng thẻ, VNPAY, ví MoMo/ZaloPay, VietQR, chuyển khoản) | **Sâu** | ORD-00373 (bị thu 2 lần) thuộc nhóm này. Đây cũng là nơi VPBank có sản phẩm thay thế trực tiếp: EcomPay, MerchantQR [03 #3, #4] |
| **Sàn TMĐT** (Shopee, TikTok Shop, Lazada) | **Sâu** | Màn hình MCH-011 (53% đơn trên sàn) và tình huống demo thứ 4. Sàn trừ khoảng 32% trước khi trả tiền và đổi phí liên tục [02 #1–#7] |
| Thẻ, QR, ví **tại quầy** | **Cơ bản**: tính tiền, gắn mã nguyên nhân, đề xuất hành động chuẩn | Cần cho màn hình MCH-018 (27 đơn tại quầy). Tiền QR về gần như tức thời nên ít điểm rò rỉ [02 #22, #23] |
| App giao đồ ăn (GrabFood, ShopeeFood) | **Cơ bản** (dùng chung công thức hợp đồng) | Không có trong 2 cửa hàng demo. Để dành cho phân khúc F&B ở giai đoạn 2 [02 #25, #26] |
| **Tiền mặt** | **Ngoài phạm vi đối soát sâu.** Chỉ hiển thị số chênh két theo ngày, ghi rõ "chưa đối soát" | Xem lý do bên dưới |

**Vì sao bỏ tiền mặt khỏi phần đối soát sâu:**
1. Đề bài cho phép bỏ tiền mặt nếu giải thích lý do [ĐỀ BÀI, ghi chú nghiệp vụ].
2. Tiền mặt không có bên thứ ba trả tiền về, nên không có dữ liệu "tiền về" để đối chiếu. Thiếu quỹ là việc của quy trình kiểm két tại cửa hàng (đội `store_ops`), không phải bài toán tiền nằm ở bên thứ ba của phân khúc này.
3. Nộp tiền mặt lớn hoặc chia nhỏ bất thường là tín hiệu chống rửa tiền [ĐỀ BÀI]. Muốn làm đúng cần quy trình riêng, không kịp trong 12 ngày.
4. Trong dữ liệu, chênh két chỉ có 15 ngày thiếu quỹ, tổng khoảng 1,02 triệu đồng [DỮ LIỆU]. Đây là phần nhỏ so với khoảng 19,7 triệu đồng tiền COD có dấu hiệu quá hạn (25 vận đơn) [DỮ LIỆU, bên đề xuất kiểm tra nhanh, chưa phải kết quả của agent].

### 5.2. Theo loại chênh lệch (thứ tự ưu tiên xử lý)

Mã nguyên nhân lấy từ `root_causes.csv`.

| Ưu tiên | Nhóm | Mã nguyên nhân | Đơn demo |
|---|---|---|---|
| 1 | **Tiền của khách** (bảo vệ người tiêu dùng, xử lý trước) [ĐỀ BÀI] | DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED | ORD-00373 |
| 2 | **Tiền đang ở bên thứ ba và đã quá hạn** | COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD | ORD-00047 |
| 3 | **Bị trừ sai hoặc trả thiếu** | PAYOUT_NETTING, FEE_OVERCHARGE, SHIPPING_OMITTED, PARTIAL_PAYMENT | ORD-00418 (đề xuất) |
| 4 | **Tiền không mất, chỉ sai đối ứng hoặc sai sổ** | TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED, STALE_FEE_SCHEDULE | (màn hình cửa hàng) |
| 5 | **Không làm gì, chờ** | IN_TRANSIT, NONE | ORD-02186 |
| Cơ bản | Kênh tại quầy | CHARGEBACK, FALSE_PAYMENT_SUCCESS | (màn hình MCH-018) |
| Ngoài phạm vi sâu | Tiền mặt | CASH_DRAWER_SHORT | Không có |

### 5.3. Truy vết từ nỗi đau đến tính năng (rút gọn, để làm khung cho BRD)

| Nỗi đau (nguồn) | Tính năng MVP | Demo |
|---|---|---|
| Tiền COD về theo lịch, đã trừ phí, có rủi ro bị giữ [02 #15–#18] | Theo dõi hạn nộp COD của từng vận đơn, tính số tiền cần đòi sau phí hãng | ORD-00047, ORD-02186 |
| Tiền về một cục không kèm chi tiết đơn; phí đổi theo thời gian [ĐỀ BÀI, Phụ lục C; 02 #1–#6] | Tách đợt tiền về thành từng dòng, so với hợp đồng còn hiệu lực tại ngày giao dịch | ORD-00418 |
| Hoàn tiền là vấn đề bị khiếu nại nhiều nhất (19%) [02 #27] | Ưu tiên ca tiền của khách, đề xuất hoàn tiền có 2 người duyệt | ORD-00373 |
| Nhầm tiền đang trên đường về với tiền mất [ĐỀ BÀI, Phụ lục C bước 4] | Áp hạn trả tiền theo hợp đồng cộng 1 ngày ân hạn, ghi rõ "không làm gì" | ORD-02186 |
| Thời hạn tra soát tối thiểu 60 ngày [01 #31]; ShopeeFood chỉ cho 2 ngày làm việc để phản hồi [02 #26] | Cảnh báo trước khi hết hạn khiếu nại | Màn hình cửa hàng |

---

## 6. Quy mô thị trường (TAM / SAM / SOM)

### 6.1. Đầu vào

| # | Đầu vào | Giá trị | Loại | Nguồn, ngày |
|---|---|---|---|---|
| a | Doanh nghiệp hoạt động có kết quả sản xuất kinh doanh, cuối 2025 | 859.048 | NGUỒN | [01 #2], Cục Thống kê qua VietnamPlus, 13/07/2026 |
| b | Tỷ trọng DN siêu nhỏ + nhỏ + vừa | 93,7% + 3,7% = 97,4% | NGUỒN | [01 #4b], Sách trắng DN 2026, 10/10/2026 |
| c | Hộ kinh doanh do ngành thuế quản lý | khoảng 3,83 triệu | NGUỒN [1 nguồn] | [01 #6], 18/11/2025 |
| d | Hộ doanh thu dưới 1 tỷ đồng/năm | hơn 2,5 triệu | NGUỒN [1 nguồn] | [01 #7], Bộ Tài chính qua Nhân Dân, 01/05/2026 |
| e | Tỷ lệ người bán (trong a×b và c−d) có bán online kèm COD | 25% (khoảng 15–35%) | **GIẢ ĐỊNH** | Chưa có nguồn. File 03 mục 4 ghi rõ đây là khoảng trống |
| f | Shop có doanh thu trên 4 sàn lớn, năm 2025 | 601.800 | NGUỒN [1 nguồn] | [01 #25], Metric qua VnEconomy, 31/01/2026 |
| g | Người bán video commerce, năm 2025 | 650.000 | NGUỒN (dự báo) | [01 #22], e-Conomy SEA, 26/11/2025 |
| h | Doanh thu 4 sàn lớn, năm 2025 | 429,66 nghìn tỷ đồng | NGUỒN [1 nguồn] | [01 #25], 31/01/2026 |
| i | Tỷ lệ doanh thu bị sàn khấu trừ | khoảng 32% | NGUỒN [1 nguồn, dự báo] | [02 #7], SHS qua VCCI, 28/05/2026 |
| j | Khách hàng SME của VPBank | khoảng 200.000 | NGUỒN | [03 #8], BCTN 2025, 30/03/2026 |
| k | Người dùng Shop Thịnh Vượng (kênh hộ kinh doanh) | gần 300.000 | NGUỒN (VPBank tự công bố) | [03 #10], VnExpress, 03/07/2026 |
| l | Tỷ lệ hộ có doanh thu trên 1 tỷ | 35% | **GIẢ ĐỊNH** (lấy theo tỷ lệ (c−d)/c) | Suy ra từ [01 #6, #7] |
| m | Tỷ lệ khách hàng sử dụng năm 1/2/3 | 20% / 50% / 80% | **ĐỀ BÀI** | Phụ lục B |

### 6.2. Phép tính

**Bước 1. Tổng số người bán có nghĩa vụ đối soát** [SUY LUẬN]
- Doanh nghiệp nhỏ và vừa: 859.048 × 97,4% ≈ **836.700**.
- Hộ kinh doanh trên 1 tỷ: 3,83 triệu − 2,5 triệu ≈ **tối đa 1,33 triệu**. Hai con số này khác thời điểm và có thể khác phạm vi đếm, nên đây là mức trần.
- Cộng lại: ≈ **2,17 triệu người bán**.

**Bước 2. TAM** (người bán online có COD) [SUY LUẬN + GIẢ ĐỊNH e]
- 2,17 triệu × 25% ≈ **540.000 người bán**.
- Khoảng dao động: 2,17 triệu × 15% ≈ 325.000; 2,17 triệu × 35% ≈ 760.000.
- **Kiểm tra chéo:** có 601.800 shop có doanh thu trên 4 sàn [f] và 650.000 người bán video commerce [g]. Hai số này cùng bậc với 540.000. Đây chỉ là đối chiếu độ lớn: một người bán có thể có nhiều shop, nhiều shop là cá nhân nhỏ lẻ, và hai tập này chồng lên nhau.

**Bước 3. TAM tính theo tiền** (chỉ phần sàn, chưa có số COD đáng tin) [SUY LUẬN]
- 429,66 nghìn tỷ đồng × 32% ≈ **137 nghìn tỷ đồng/năm** là các khoản sàn trừ trước khi trả tiền cho người bán.
- Mỗi 0,1% sai lệch trên doanh thu sàn tương đương khoảng **430 tỷ đồng/năm** (429,66 nghìn tỷ × 0,1%). Con số này chỉ để minh họa độ lớn.

**Bước 4. SAM** (khách hàng VPBank chạm được qua kênh sẵn có) [SUY LUẬN + GIẢ ĐỊNH]
- Doanh nghiệp: 200.000 × 25% ≈ **50.000**.
- Hộ kinh doanh: 300.000 × 35% × 25% ≈ **26.000**.
- SAM ≈ **76.000 người bán** (khoảng 46.000–107.000 nếu e = 15–35%). Chưa trừ phần trùng giữa hai tập.

**Bước 5. SOM** (theo tỷ lệ sử dụng mặc định của đề bài) [ĐỀ BÀI]
- Năm 1: 76.000 × 20% ≈ **15.000**.
- Năm 2: 76.000 × 50% ≈ **38.000**.
- Năm 3: 76.000 × 80% ≈ **61.000**.
- Lưu ý: 80% là tham số đề bài cho, không phải dự báo thị trường. Slide tài chính nên ghi rõ điều này.

### 6.3. Hạn chế của phần quy mô
- Giả định **e = 25%** quyết định cả TAM lẫn SAM. Nếu có thời gian, nên tìm báo cáo của Sapo/KiotViet hoặc làm khảo sát nhanh để thay giả định này.
- Không dùng số liệu trong dữ liệu (22/40 cửa hàng có COD) để thay cho e. Dữ liệu là giả lập.

---

## 7. Persona (nhân vật giả định, ghép từ nghiên cứu)

**Chị Thảo, 36 tuổi (nhân vật giả định)**, đồng sở hữu một công ty TNHH nhỏ bán thực phẩm sạch ở một thành phố lớn. Doanh thu khoảng 5–8 tỷ đồng/năm [GIẢ ĐỊNH]. Chị có một cửa hàng nhỏ, nhưng hơn nửa đơn đến từ website và fanpage, giao COD qua 3 hãng vận chuyển. Gần đây chị mở thêm gian hàng Shopee. Tiền về từ khoảng 10 nguồn khác nhau: hãng vận chuyển trả COD vài lần mỗi tuần, đã trừ phí [02 #15]; sàn trả theo đợt, đã trừ hoa hồng, phí và đôi khi tiền phạt [02 #6, #10]; cổng thẻ và ví trả sau 1–2 ngày; khách chuyển khoản thì ghi nội dung tùy ý. Một kế toán làm bán thời gian đối chiếu bằng Excel mỗi cuối tuần, mất khoảng 6 giờ/tuần [ĐỀ BÀI, Phụ lục B]. Chị lo ba điều: tiền COD "treo" ở hãng mà không ai nhắc; khách bị trừ tiền hai lần rồi để lại đánh giá xấu; cơ quan thuế đối chiếu dòng tiền tài khoản với doanh thu kê khai sau khi bỏ thuế khoán [02 #32, #33]. Tài khoản nhận tiền của chị đang ở một ngân hàng khác VPBank [GIẢ ĐỊNH, để thể hiện cơ hội kéo CASA]. Chị không cần thêm một phần mềm "AI". Chị cần mỗi sáng mở điện thoại thấy: "Hôm nay có 3 việc, tổng X đồng, việc nào cần chị duyệt, khoản nào chỉ cần chờ." Điều này khớp với khảo sát: chỉ 24,9% nhà bán kỳ vọng AI giúp vận hành đa kênh, và rào cản lớn nhất là thiếu kiến thức [03 #30].

---

## 8. Tình huống demo thứ 4 (do đội chọn)

### 8.1. Đề xuất chính: ORD-00418, cửa hàng MCH-030 (hộ kinh doanh, bán web + Shopee + Lazada, có COD)

**Tên tình huống:** "Không phải khoản trừ nào cũng là mất tiền: sàn trừ 4 khoản, chỉ 1 khoản sai."

Mọi số liệu dưới đây là **[DỮ LIỆU]**, đã kiểm tra trên các file CSV.

| Bước | Nội dung |
|---|---|
| **Vấn đề** | Ngày 18/09/2026 tài khoản nhận 3.807.075đ từ Shopee cho một đơn khách trả 4.159.000đ. Sổ phải thu còn treo 40.000đ. Câu hỏi: khoản chênh này là phí đúng hợp đồng, là thuế, hay là tiền bị trừ sai? |
| **Dữ liệu dùng** | `sales_orders`: hạn giao cam kết 10:53, giao thực tế 10:33 ngày 16/09, tức **sớm 20 phút**. `payments`: số thực nhận theo cổng là 3.847.075đ. `settlement_lines` của đợt STL-00331 gồm 5 dòng: tiền hàng +4.159.000; hoa hồng −187.155; phí thanh toán −62.385; khoản khấu trừ −62.385; **phạt giao trễ −40.000**. `bank_statement`: báo có 3.807.075đ ngày 18/09. `ar_subledger`: còn mở 40.000đ. `merchant_provider_contracts`: hợp đồng Shopee của MCH-030 có hoa hồng 4,5%, phí thanh toán 1,5% và khấu trừ 1,5% (áp dụng cho hộ kinh doanh) |
| **Phương pháp** | Tính số được nhận theo hợp đồng: 4.159.000 − 187.155 − 62.385 − 62.385 = **3.847.075đ**. So từng dòng của đợt tiền về với hợp đồng. Ba khoản trừ đầu đúng hợp đồng. Dòng phạt không có trong hợp đồng, và mốc giao hàng chứng minh đơn không trễ. Quy tắc dựa vào **loại dòng và mốc thời gian**, không dựa vào câu chữ mô tả |
| **Phát hiện** | Mã PAYOUT_NETTING. Cửa hàng đang **thiếu 40.000đ**. Người xử lý: `marketplace_ops`. Khoản khấu trừ 1,5% là điều khoản giả lập của đề bài, không phải thuế thật [ĐỀ BÀI, Phụ lục A], và nó **đúng hợp đồng nên không phải thất thoát**. Ngoài đời, cơ chế tương tự là sàn khấu trừ GTGT và TNCN thay hộ kinh doanh theo NĐ 117/2025 [01 #15; 02 #11] |
| **Hành động đề xuất** | Agent soạn sẵn hồ sơ khiếu nại gửi sàn, kèm mốc hạn giao và giờ giao thực tế. Cần **1 người duyệt có tên**, vì số tiền dưới 1 triệu và chưa sửa sổ. Nếu sàn từ chối, agent đề xuất ghi nhận chi phí. Bước này có thay đổi sổ sách nên cần **người duyệt thứ hai**. Agent không tự gửi khiếu nại |

**Vì sao tình huống này thể hiện phân khúc tốt:**
- Cho thấy **hộ kinh doanh** cũng nằm trong phân khúc. Đề bài nêu hộ kinh doanh làm ví dụ cho tình huống 4. Ba đơn bắt buộc đều thuộc công ty.
- Đúng nỗi đau lớn nhất của người bán online theo nghiên cứu: **sàn trừ tiền trước khi trả** [02 #6, #7, #10].
- Cùng với 3 đơn bắt buộc, bộ demo phủ đủ 4 loại khác nhau: tiền ở bên thứ ba quá hạn (ORD-00047), tiền của khách (ORD-00373), chỉ cần chờ (ORD-02186), bị trừ sai (ORD-00418). Không có loại nào lặp lại.
- Thể hiện ý "biết mình đáng nhận bao nhiêu" trong câu hỏi thử thách: agent phân biệt khoản trừ đúng với khoản trừ sai, thay vì báo động mọi khoản chênh.

**Phần phụ (khoảng 20 giây, cùng màn hình MCH-030):** ORD-01646 là COD qua J&T đã quá hạn, số cần đòi sau phí hãng là 2.483.020đ. Số này **trên 1 triệu nên cần 2 người duyệt**. Ba đơn bắt buộc đều dưới ngưỡng tiền này, nên đây là chỗ duy nhất demo được luật 2 người duyệt theo số tiền. Ngay cạnh đó, ORD-02191 là COD còn trong hạn, agent ghi "chờ".

### 8.2. Phương án dự phòng
- **ORD-00655 (MCH-011, Shopee):** cùng loại PAYOUT_NETTING, phạt 15.000đ dù giao sớm 20 phút. Ưu điểm: dùng lại cửa hàng bắt buộc. Nhược điểm: không thể hiện hộ kinh doanh, số tiền nhỏ.
- **ORD-01646 (MCH-030) làm tình huống chính:** thể hiện luật 2 người duyệt rõ nhất. Nhược điểm: trùng loại COD_NOT_REMITTED với ORD-00047.

---

## 9. Giá trị cho VPBank khi chọn phân khúc C\*

| Mảng | Cơ chế | Nguồn |
|---|---|---|
| **CASA** | Tiền COD, tiền sàn và tiền cổng đều đổ về tài khoản của người bán. Agent đối soát tốt nhất khi tài khoản nhận tiền mở tại VPBank, nên đây là lý do để người bán chuyển tài khoản nhận tiền về VPBank. VPBank tự nêu ưu tiên tăng CASA nhờ giải pháp thanh toán; tỷ lệ CASA hiện 14% | [03 #12]; tài khoản đúng tên hộ từ 01/03/2026 [01 #14; 03 #11] |
| **Chấp nhận thanh toán (acquiring)** | Màn hình "đề xuất kênh" gợi ý chuyển một phần đơn COD sang trả trước qua EcomPay (web) hoặc MerchantQR động theo đơn. Cách này giảm tiền nằm ở hãng vận chuyển và giúp tự khớp đơn. NHNN cũng định hướng chuyển từ QR chuyển tiền sang QR thanh toán có đối soát | [03 #3, #4]; [01 #21]. Ưu đãi MerchantQR 0% nội địa đã hết hạn 26/11/2026 và chưa thấy gia hạn [03 mục 4] |
| **Cho vay** | Khoản phải thu COD và tiền sàn đã xác minh là dữ liệu dòng tiền tốt cho cho vay hộ kinh doanh, mảng đang tăng 17,4% trong 6 tháng đầu 2026. Phần này để ở lộ trình, cần người bán đồng ý | [03 #11]; [ĐỀ BÀI, ghi chú nghiệp vụ] |
| **Khác biệt** | Chưa sản phẩm nào vừa đối soát nhiều kênh, vừa chỉ ra nguyên nhân, vừa đề xuất hành động. Sapo, Haravan, Nhanh.vn, MISA eShop chỉ đối soát COD và sàn một phần, phải nhập file tay. Nên định vị agent là lớp phân tích đặt trên các phần mềm này | [03 #5, #8, #19–#23, bảng 2b] |

---

## 10. Điểm yếu đã biết của đề xuất (để bên phản biện kiểm tra)

1. **Bằng chứng về COD yếu nhất trong bộ nghiên cứu.** Các số liệu cũ (2022), vênh nhau (80% / 67% / 35%), và Antom ước chỉ 16% nhưng chưa xác minh [01 #26, #27; 02 mục 4]. BRD chỉ nên nói "COD vẫn phổ biến nhưng đang giảm", không dùng một con số duy nhất.
2. **TAM và SAM dựa trên giả định 25%** người bán có bán online kèm COD. Chưa có nguồn cho tỷ lệ này.
3. **COD đang giảm.** Phản biện có thể hỏi "phân khúc này còn đau bao lâu?". Trả lời đề xuất: COD giảm dần chính là cơ hội để VPBank chuyển các đơn đó sang trả trước qua EcomPay và MerchantQR (mục 9).
4. **Đối thủ phần mềm đã đối soát COD và sàn một phần** [03 #19–#23]. Điểm khác biệt phải nằm ở phần giải thích nguyên nhân, đề xuất hành động có người duyệt, và gắn với dịch vụ ngân hàng.
5. **Tiền sàn không đi qua dịch vụ chấp nhận thanh toán của VPBank.** Với kênh sàn, VPBank chỉ thu được giá trị qua CASA.
6. **Dữ liệu chỉ có 3 hộ kinh doanh trong phân khúc** [DỮ LIỆU]. Vì vậy tình huống thứ 4 nên dùng một hộ kinh doanh để bù phần này.
7. **Nhiều nguồn về chu kỳ trả tiền COD là tài liệu của chính hãng vận chuyển** [02 #15, #16, ký hiệu NCC]. Chu kỳ trả tiền của J&T và Viettel Post chưa tìm được [02 mục 4].
