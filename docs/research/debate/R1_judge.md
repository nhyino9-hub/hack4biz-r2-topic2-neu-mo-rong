# Vòng tranh luận 1 – TRỌNG TÀI: phán quyết về phân khúc và kênh trọng tâm

> **Hồ sơ lịch sử, đã thay thế một phần sau feedback 12/12/2026.** Tiêu chí khớp demo/phủ merchant và các kết luận loại F&B dựa trên dataset không dùng để chọn thị trường. Quyết định hiện hành và giới hạn bằng chứng ở [07_phuong_phap_chon_phan_khuc.md](../07_phuong_phap_chon_phan_khuc.md), [khách hàng mục tiêu](../../KHACH_HANG_MUC_TIEU.md) và [ROI hiện hành](../06_mo_hinh_roi.md). Giữ nội dung tranh luận bên dưới để tra cứu lịch sử.

- Dự án: Hack4Biz 2026, Vòng 2, Chủ đề 2 "AI Merchant Revenue Assurance Agent" (VPBank)
- Ngày viết: 11/12/2026. Hạn nộp bài: 23/12/2026.
- Vai trò: trọng tài, trung lập. **Không tìm nguồn web mới.**
- Đã đọc: đề bài , R1_proposer.md, R1_critic.md, các file 00 đến 04 trong research/.
- Đã tự kiểm lại các điểm tranh chấp trên file CSV của ban tổ chức và tài liệu docs/vpbank-merchant-services-snapshot.md trong gói dữ liệu. Các số kiểm lại này là **[DỮ LIỆU]**, chỉ dùng để xem ai nói đúng về bộ dữ liệu, **không phải bằng chứng thị trường**.
- Ký hiệu nguồn giữ như hai bên: [01 #25], [04 #7], [DỮ LIỆU], [GIẢ ĐỊNH], [SUY LUẬN], [ĐỀ BÀI]. W1–W6 là nguồn web mới của bên phản biện, **chưa qua kiểm chứng** của file 04.

---

## 0. Phán quyết tóm tắt (đọc phần này là đủ)

1. **Hướng đi đúng, bản viết chưa đạt.** Lõi "người bán có kênh online tự vận hành, có tiền nằm ở bên thứ ba (hãng COD, sàn)" được giữ. Nhưng bản C\* hiện tại chỉ được **3,60/5** theo trọng tài, không phải 4,45.
2. **Kết quả 5 phản biện:** 2 điểm ĐÚNG (P2 quy mô thị trường, P4 phân khúc chưa rõ và dữ liệu lẫn vào lập luận). 3 điểm ĐÚNG MỘT PHẦN (P1 giá trị VPBank, P3 hộ kinh doanh và tình huống 4, P5 bảng điểm). Không phản biện nào sai hoàn toàn, nhưng có 2 ý con SAI (mục 2).
3. **Phản biện sai ở một ý quan trọng:** kênh tại quầy **không phải** kênh duy nhất VPBank có thể làm bên chấp nhận thanh toán. Kênh web (thẻ, ví, QR qua cổng) cũng thay được bằng EcomPay. Trong dữ liệu, MCH-018 chỉ có 2 giao dịch thẻ tại quầy, nhưng có 8 giao dịch thẻ trên web; MCH-011 không có quầy [DỮ LIỆU].
4. **Điểm trọng tài:** C\* hiện tại 3,60; D sửa 3,65 (phản biện chấm 4,05 là rộng tay); C\*\* (C\* sau khi làm đủ 6 việc ở mục 4) **4,20, có điều kiện**.
5. **Vào vòng 2:** C\*\* (ứng viên chính) và D sửa (ứng viên thách đấu). A, B, C nguyên văn, D nguyên văn, E bị loại.
6. **6 việc bắt buộc sửa** ở mục 4, mỗi việc có cách kiểm tra đạt/không đạt. **10 ràng buộc** cho bản cuối ở mục 6.

---

## 1. Kiểm tra sự thật các điểm hai bên tranh chấp

| # | Điểm tranh chấp | Bên nêu | Trọng tài kiểm lại | Ai đúng |
|---|---|---|---|---|
| F1 | "Cả 40/40 cửa hàng đều có ít nhất 3 bên trung gian" | Phản biện | Bảng payments: mỗi cửa hàng nhận tiền qua **ít nhất 6** bên không phải tiền mặt [DỮ LIỆU] | Phản biện |
| F2 | MCH-030 không thỏa điều kiện "hộ trên 1 tỷ, phải dùng hóa đơn điện tử" | Phản biện | MCH-030 là hộ, vat_registered = 0. Cả 16 hộ đều vat_registered = 0, mọi đơn của hộ có hóa đơn ở trạng thái not_required [DỮ LIỆU] | Phản biện |
| F3 | ORD-01646: cần đòi 2.483.020đ, trên ngưỡng 1 triệu | Phản biện | COD qua J&T 2.532.000đ, phí hãng 48.980đ, hạn nộp dự kiến 11/11/2026, trạng thái pending. 2.532.000 − 48.980 = 2.483.020đ [DỮ LIỆU] | Phản biện |
| F4 | ORD-02191 còn trong hạn | Phản biện | Hạn dự kiến 03/12/2026, sau ngày chốt 02/12/2026 [DỮ LIỆU] | Phản biện |
| F5 | "Tại quầy là kênh duy nhất VPBank là bên chấp nhận thanh toán" | Phản biện | Tài liệu snapshot VPBank của ban tổ chức: trong sandbox **mọi** giao dịch đi qua nhà cung cấp giả lập, không qua VPBank. EcomPay ứng với kênh WEB (thẻ, ví, QR cổng); MerchantQR ứng với VietQR và chuyển khoản. MCH-018: tại quầy 2 giao dịch thẻ, trên web 8 giao dịch thẻ và 2 QR cổng. MCH-011: không có quầy [DỮ LIỆU] | **Đề xuất** (web cũng là cơ hội chấp nhận thanh toán qua EcomPay) |
| F6 | Ngân hàng nhận tiền của hai cửa hàng demo | Phản biện | MCH-018: TPBank. MCH-011: Vietcombank [DỮ LIỆU] | Phản biện |
| F7 | "Khoảng 1,33 triệu hộ trên 1 tỷ" | Đề xuất | File 04 dòng 7 xếp **LOẠI**: hai số khác cách đếm. Trần hợp lý khoảng 0,92 triệu, có thể chỉ khoảng 100 nghìn [04 #7] | Phản biện (về hướng). Số thay thế 20% của phản biện (W1) chưa kiểm chứng |
| F8 | COD chiếm 16% giá trị TMĐT | Phản biện (W2) | File 04 dòng 17 LOẠI số 16% của Antom vì URL hỏng. W2 (Worldpay qua CafeF, 25/11/2026) là nguồn khác, chưa kiểm chứng | Chưa ai đủ căn cứ. Không dùng làm số chính |
| F9 | Cả 3 file nghiên cứu khuyến nghị nhóm bán đa kênh | Phản biện | 01 (bảng phân khúc: ưu tiên 1 là hộ/DN siêu nhỏ F&B đa kênh; ưu tiên 2 là nhà bán online đa sàn có COD), 02 (mục khuyến nghị), 03 (mục khuyến nghị ý 1) đều đúng như phản biện nói. Nhưng file 03 tự ghi lựa chọn "còn phụ thuộc bộ dữ liệu của đề bài" | Phản biện, có lưu ý |
| F10 | "Ba đơn bắt buộc không thể hiện được luật 2 người duyệt" | Phản biện | Đúng với ngưỡng **trên 1 triệu** (436.000đ, 931.000đ, 134.000đ). Nhưng luật đề bài còn vế "**có thay đổi sổ sách**": nếu hoàn tiền ORD-00373 kèm bút toán thì cũng cần người duyệt thứ hai [ĐỀ BÀI, 6.4] | Đúng một phần |
| F11 | Phí MerchantQR 0% | Đề xuất (dẫn nguồn cũ) | Ưu đãi hết hạn 26/11/2026. Phí niêm yết 0,3% (VietQR Pay), 0,6% (VietQR Global), chưa VAT [04 #31, #32] | Phải dùng phí niêm yết |
| F12 | Tỷ lệ 32% sàn khấu trừ | Đề xuất | File 04 dòng 18: MỘT PHẦN. Mốc 33,8% năm 2026 là dự báo; nên ghi "khoảng 25–32% tùy nguồn" | Phản biện (về việc ghép năm) |

---

## 2. Phán quyết từng phản biện

### P1 – Giá trị cho VPBank: **ĐÚNG MỘT PHẦN**

| Ý con | Phán quyết | Lý do |
|---|---|---|
| 1a. Ba kênh "sâu" nằm ngoài dịch vụ chấp nhận thanh toán của VPBank | ĐÚNG MỘT PHẦN | Đúng với COD và sàn: đề bài ghi "ví, sàn, hãng vận chuyển: ngân hàng chỉ giúp chuẩn bị bằng chứng". Với cổng web thì chỉ đúng ở hiện tại; đây lại chính là chỗ EcomPay thay thế được (F5) |
| 1b. Tại quầy là kênh duy nhất VPBank là bên chấp nhận thanh toán, phải nâng lên "vừa" | **SAI** | Sai vì web cũng là cơ hội (F5), và MCH-011 không có quầy. Tuy vậy, việc **theo dõi hạn phản hồi tranh chấp thẻ** là ghi chú nghiệp vụ của đề bài, nên phải thêm vào mức "cơ bản" |
| 1c. "Chuyển COD sang trả trước qua MerchantQR/EcomPay" chưa có bằng chứng | ĐÚNG | Bên đề xuất không có nguồn nào. Phản chứng của phản biện yếu (W3 một nguồn; W5 năm 2023; W6 năm 2022, tài liệu nhà cung cấp), nhưng nghĩa vụ chứng minh thuộc bên đề xuất |
| 1d. Câu chuyện CASA nhắm sai đối tượng | ĐÚNG | TT 25/2025 và TT 18/2026 chỉ áp dụng cho hộ kinh doanh [01 #13, #14; 04 #26, #27]. Với công ty, lý do chuyển tài khoản về VPBank phải ghi là giả định thiết kế |
| 1e. Hạ điểm VPBank của C\* xuống 3 | ĐÚNG | Trọng tài chấm 3 cho bản hiện tại |

### P2 – Quy mô thị trường: **ĐÚNG** (phần chẩn đoán), cách sửa cần chỉnh

| Ý con | Phán quyết | Lý do |
|---|---|---|
| 2a. Áp 25% lên mọi DN nhỏ và vừa, kể cả sản xuất, xây dựng, B2B | ĐÚNG | Không có cơ sở dùng chung một tỷ lệ cho mọi ngành |
| 2b. 1,33 triệu hộ trên 1 tỷ bị tính quá cao | ĐÚNG | File 04 độc lập xếp LOẠI con số này (F7). Số thay thế 20% (W1) chưa kiểm chứng, nên chỉ ghi khoảng, không ghi một số |
| 2c. Kiểm tra chéo với nhóm đã bị định nghĩa loại | ĐÚNG | 601.800 shop sàn và 650.000 người bán video là nhóm khác. "Cùng bậc" không chứng minh gì |
| 2d. 137 nghìn tỷ là phí sàn, ghép số dự báo với số năm khác | ĐÚNG | Đây là tiền phí, không phải tiền thất thoát; tỷ lệ 32% chỉ là MỘT PHẦN [04 #18] |
| 2e. Gọi 80% × SAM là "SOM" gây hiểu nhầm | ĐÚNG | 20/50/80% là tham số Phụ lục B, không phải dự báo thị trường |
| 2f. Cách sửa: TAM theo tiền = 32 tỷ USD × 16% | ĐÚNG MỘT PHẦN | Ý tách "theo số đơn" và "theo giá trị" là đúng. Nhưng 16% chưa qua kiểm chứng (F8), nên **không được làm số chính** cho tới khi qua quy trình của file 04 |

### P3 – Hộ kinh doanh và tình huống 4: **ĐÚNG MỘT PHẦN**

| Ý con | Phán quyết | Lý do |
|---|---|---|
| 3a. Đề bài đặt hộ kinh doanh ở trung tâm | ĐÚNG MỘT PHẦN | Đề bài có nhóm "chủ hộ kinh doanh" và lấy hộ làm ví dụ cho tình huống 4. Nhưng đề bài cũng cho phép chọn trọng tâm, và cả 2 cửa hàng demo bắt buộc là **công ty**. Hộ phải có mặt (persona, tình huống 4), không bắt buộc là trung tâm |
| 3b. MCH-030 không thuộc chính định nghĩa C\* | ĐÚNG | Đã kiểm lại (F2). Đây là mâu thuẫn giám khảo đọc kỹ sẽ thấy |
| 3c. ORD-00418 không thể hiện phân khúc | ĐÚNG MỘT PHẦN | Đúng: đơn trên sàn (kênh phụ), 40.000đ, cùng loại với ORD-00655 của MCH-011. Nhưng nó thể hiện tốt ý "AI có ý nghĩa thật": phân biệt khoản trừ đúng và sai bằng **loại dòng và mốc thời gian**, không dựa câu chữ. Giữ làm phần phụ |
| 3d. Lý do bỏ tiền mặt dựa vào số của dữ liệu giả | ĐÚNG | Việc bỏ tiền mặt hợp lệ (đề bài cho phép), nhưng lý do phải dựa vào đề bài và bản chất kênh, không dựa vào "1,02 triệu so với 19,7 triệu" |
| 3e. Bỏ ngưỡng "trên 1 tỷ" khỏi điều kiện vào phân khúc | ĐÚNG | Ngưỡng này loại đúng hộ dùng cho tình huống 4. Giữ "trên 1 tỷ" làm **nhóm ưu tiên**, không dùng để loại |

### P4 – Phân khúc chưa rõ, dữ liệu lẫn vào lập luận: **ĐÚNG**

| Ý con | Phán quyết | Lý do |
|---|---|---|
| 4a. Dấu hiệu "ít nhất 3 bên trung gian" không phân biệt được ai | ĐÚNG | Đã kiểm lại: 40/40 cửa hàng đạt (F1). Ngoài đời, quán nào có QR, một ví và chuyển khoản cũng đạt |
| 4b. Phân khúc quá rộng | ĐÚNG MỘT PHẦN | Trong dữ liệu, C\* gần trùng "có website" là do cách ban tổ chức tạo dữ liệu. Ngoài đời, điều kiện "có kênh online tự vận hành + có COD hoặc sàn" vẫn loại được quán chỉ bán tại quầy, F&B qua app, người chỉ bán trên sàn. Thiếu dòng "ai không thuộc" là lỗi thật |
| 4c. Số [DỮ LIỆU] dùng để biện minh lựa chọn | ĐÚNG | Đề bài nói dữ liệu "không phản ánh thị trường". Tiêu chí BA (30%) yêu cầu tách. Dán nhãn đúng nhưng vẫn dùng làm lý do là chưa đủ |
| 4d. Gọi tên trọng tâm theo loại chênh lệch | ĐÚNG | Đề bài cho phép chọn "một loại chênh lệch". Cách gọi "tiền nằm ở bên thứ ba + tiền của khách" rõ hơn danh sách kênh |

### P5 – Bảng điểm làm D sửa bị thiệt: **ĐÚNG MỘT PHẦN**

| Ý con | Phán quyết | Lý do |
|---|---|---|
| 5a. Đi ngược khuyến nghị của 3 file mà không giải thích | ĐÚNG | Thiếu giải thích là lỗi thật (F9). Nhưng lý do lệch có sẵn: ưu tiên 1 của file 01 (F&B tại quầy + app) trượt điều kiện phủ MCH-018 và MCH-011; file 03 tự nói phụ thuộc dữ liệu |
| 5b. Điểm bằng chứng không nhất quán giữa C\* và D sửa | ĐÚNG MỘT PHẦN | C\* không nên được cộng riêng nhờ bằng chứng về sàn. Nhưng bằng chứng mạnh của D sửa chủ yếu về **hộ kinh doanh**, trong khi 2 cửa hàng demo là công ty; file 04 cũng khuyên để số về hộ cho giai đoạn mở rộng |
| 5c. Điểm MVP 2 của D sửa trái với cách tách "phạm vi" và "độ sâu" | ĐÚNG | Trọng tài chấm MVP của D sửa là 3 |
| 5d. C\* và D sửa gần như là một | ĐÚNG MỘT PHẦN | Gần trùng trong dữ liệu. Nhưng D sửa ("≥3 kênh thu tiền") **dính đúng lỗi 4a**: cũng đúng với 40/40 cửa hàng. D sửa không rõ hơn C\* |
| 5e. D sửa được 4,05, thắng C\* | **SAI** | Chấm Khớp demo 4 và VPBank 5 cho D sửa là rộng tay: MCH-011 không có quầy; MCH-018 chỉ có 2 giao dịch thẻ tại quầy; định nghĩa D sửa không giải thích vì sao 2/3 đơn bắt buộc là COD. Trọng tài chấm 3,65 |

---

## 3. Bảng điểm của trọng tài

Giữ đúng 5 tiêu chí và trọng số hai bên đã dùng: Nỗi đau 25%, Bằng chứng có ngày 20%, Khớp demo 20%, Giá trị VPBank 20%, Khả thi MVP 15%. Điểm 1 (thấp) đến 5 (cao).

| Ứng viên | Nỗi đau | Bằng chứng | Khớp demo | VPBank | MVP | **Tổng trọng tài** | Đề xuất | Phản biện | Kết luận |
|---|---|---|---|---|---|---|---|---|---|
| A. Hộ KD bán tại quầy | 2 | 4 | 1 | 4 | 4 | **2,90** | 2,90 | 3,10 | Loại (không phủ 2 cửa hàng demo) |
| B. SME đa kênh online, không trọng tâm COD | 4 | 4 | 2 | 2 | 3 | **3,05** | 3,25 | 3,05 | Loại (MCH-018 không bán sàn) |
| C. Shop online có COD (nguyên văn) | 4 | 2 | 3 | 3 | 4 | **3,20** | 4,05 | 3,20 | Gộp vào C\* (câu chữ mơ hồ) |
| C\*. Bản hiện tại của bên đề xuất | 4 | 3 | 4 | 3 | 4 | **3,60** | 4,45 | 3,60 | Không dùng nguyên trạng |
| D. Omnichannel ≥3 kênh (nguyên văn) | 4 | 3 | 2 | 4 | 2 | **3,10** | 3,55 | 3,50 | Loại (loại MCH-011, MCH-018) |
| **D sửa** (≥3 kênh thu tiền, bỏ chữ "nhỏ") | 4 | 4 | 3 | 4 | 3 | **3,65** | 3,95 | 4,05 | **Vào vòng 2 (thách đấu)** |
| E. F&B đa kênh | 4 | 3 | 1 | 3 | 4 | **3,00** | 3,20 | 3,00 | Loại |
| **C\*\*. C\* sau khi làm đủ 6 việc ở mục 4** | 4 | 4 | 5 | 4 | 4 | **4,20** (có điều kiện) | – | 4,20 | **Vào vòng 2 (chính)** |

Cách tính, ví dụ D sửa: 4×0,25 + 4×0,20 + 3×0,20 + 4×0,20 + 3×0,15 = 1,00 + 0,80 + 0,60 + 0,80 + 0,45 = **3,65**.

**Lý do những điểm trọng tài khác hai bên:**
- **C\* Nỗi đau 4 (không phải 5):** nỗi đau COD có căn cứ từ đề bài (hãng vận chuyển không phải trung gian thanh toán được cấp phép), nhưng các vụ chiếm dụng tiền COD là vụ lẻ và đã cũ [02 #17, #18]; số liệu COD vênh nhau [04 #15–#17].
- **C\* Bằng chứng 3:** TAM dựa vào số đã bị file 04 xếp LOẠI (1,33 triệu hộ) và giả định 25% chưa có nguồn.
- **C\* Khớp demo 4:** phủ đủ 3 đơn bắt buộc và 2 màn hình, nhưng tình huống 4 dùng cửa hàng nằm ngoài chính định nghĩa (F2).
- **D sửa Khớp demo 3:** MCH-018 chỉ đạt "3 kênh" khi đếm COD là một kênh thu tiền; dấu hiệu nhận biết đúng với 40/40; định nghĩa không cho thấy vì sao COD là trọng tâm của 2/3 đơn bắt buộc.
- **D sửa VPBank 4 (không phải 5):** khớp nhiều sản phẩm VPBank (POS, SoftPOS, MerchantQR, EcomPay) và chiến lược hộ kinh doanh [03 #11], nhưng 2 cửa hàng demo không nặng về quầy.
- **C\*\* là điểm có điều kiện:** chỉ được tính khi 6 việc ở mục 4 đạt phép kiểm tra.

**Độ nhạy:**
- Nếu việc 3 (VPBank) không thuyết phục, C\*\* còn 4,00. Nếu việc 5 (tình huống 4) không đạt, C\*\* còn 4,00. Nếu cả hai không đạt, còn 3,80. Nếu việc 2 (thị trường) cũng không đạt, còn 3,60, ngang C\* hiện tại.
- Mọi trường hợp trên C\*\* vẫn không thua D sửa (3,65) về điểm. **Rủi ro thật không phải là thua D sửa, mà là mất điểm BA (30%)** nếu không làm việc 2 và việc 4.
- Luật hòa của bên đề xuất (chênh dưới 0,3 thì chọn phạm vi hẹp hơn) vẫn áp dụng; C\*\* hẹp hơn D sửa.

---

## 4. Danh sách việc phải sửa cho vòng 2 (bắt buộc, 6 việc)

Bên đề xuất nộp bản C\*\* ở vòng 2. Mỗi việc có phép kiểm tra đạt/không đạt; trọng tài vòng 2 chấm theo đúng các phép này.

| # | Việc phải làm | Phép kiểm tra (đạt khi) |
|---|---|---|
| **V1** | **Định nghĩa lại phân khúc bằng tiêu chí đo được.** (i) Bán hàng hóa, có ít nhất 1 kênh online tự vận hành (website, fanpage, mạng xã hội). (ii) Có ít nhất 1 bên **giữ tiền hộ và trả theo đợt**: hãng COD hoặc sàn TMĐT. (iii) Quy mô: công ty nhỏ và vừa chưa có ERP; hộ kinh doanh có đăng ký. Ngưỡng "trên 1 tỷ" chỉ là nhóm ưu tiên. Thêm dòng **"ai KHÔNG thuộc"** và đổi dấu hiệu nhận biết thành "có ít nhất 1 hãng COD hoặc 1 sàn trả tiền theo đợt". Gọi tên trọng tâm theo loại chênh lệch: **tiền nằm ở bên thứ ba** (COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, IN_TRANSIT) **cộng tiền của khách** (DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED) | (a) Áp định nghĩa lên 40 cửa hàng: MCH-018, MCH-011 và cửa hàng của tình huống 4 đều **thuộc**; có cửa hàng **không thuộc** (trọng tài đã thử: định nghĩa trên cho 23 thuộc, 17 không thuộc [DỮ LIỆU], ghi ở phụ lục kiểm tra demo). (b) Có ít nhất 4 nhóm "không thuộc" được gọi tên. (c) Không còn câu "tiền về từ ít nhất 3 bên trung gian" làm dấu hiệu |
| **V2** | **Làm lại phần quy mô thị trường.** Bỏ: 1,33 triệu hộ; tỷ lệ 35%; kiểm tra chéo 601.800 / 650.000 như là kiểm chứng; 137 nghìn tỷ như là TAM; chữ "SOM". Số chính chỉ lấy dòng **XÁC NHẬN** của file 04; dòng MỘT PHẦN phải kèm ghi chú; dòng LOẠI cấm dùng. TAM/SAM tính ra phải để giả định ngay cạnh, có mức thấp / cơ sở / cao, nhãn [SUY LUẬN + GIẢ ĐỊNH]. COD ghi "vẫn phổ biến và đang giảm; các nguồn vênh khoảng 1/3 đến 2/3 tùy cách đo". Nguồn W1–W6 chỉ được dùng sau khi qua quy trình kiểm chứng như file 04 | (a) Tìm trong bản vòng 2 các cụm "1,33 triệu", "1,3 triệu hộ", "137 nghìn tỷ", "SOM", "Antom": **0 kết quả** trong phần nội dung. (b) Mỗi con số ở mục thị trường có đủ: nguồn, ngày xuất bản, nhãn kiểm chứng của 04. (c) Con số chính ở đầu mục là số XÁC NHẬN, không phải số nhân với giả định |
| **V3** | **Viết lại giá trị VPBank thành bảng theo từng dòng tiền** (COD; sàn; cổng web thẻ/ví/QR; chuyển khoản và VietQR; tại quầy; cho vay). Mỗi dòng ghi: ai đang giữ tiền; dịch vụ VPBank gần nhất (mục 6.3 đề bài); VPBank được gì (phí, CASA, dữ liệu); nguồn có ngày hoặc [GIẢ ĐỊNH]. Đưa "chuyển COD sang trả trước/MerchantQR" xuống lộ trình, nhãn [GIẢ ĐỊNH], kèm phản chứng. CASA: với hộ dẫn TT 25/2025 và TT 18/2026 (đã sửa bởi TT 50/2026); với công ty ghi là giả định thiết kế. Kênh tại quầy giữ mức "cơ bản" nhưng **thêm theo dõi hạn phản hồi tranh chấp thẻ** | (a) Bảng có đủ 6 dòng, mỗi ô "VPBank được gì" có nhãn nguồn. (b) Màn hình MCH-018 có phương án VPBank cho **cả** quầy (SmartPOS/SoftPOS/MerchantQR) **và** web (EcomPay). Màn hình MCH-011 có EcomPay/MerchantQR cho web, và ghi rõ với sàn "ngân hàng chỉ hỗ trợ bằng chứng". (c) Không ô nào dùng phí trong dữ liệu giả làm phí VPBank; không có "0%" cho MerchantQR như phí hiện hành |
| **V4** | **Tách số liệu dữ liệu giả khỏi lập luận.** Xóa 79,2%, 54,8%, 22/40, "1,02 triệu so với 19,7 triệu" khỏi phần bối cảnh thị trường, lý do chọn phân khúc và lý do bỏ tiền mặt. Dồn vào **phụ lục "Kiểm tra khớp demo"** có nhãn [DỮ LIỆU – không phải thị trường]. Lý do bỏ tiền mặt chỉ gồm: đề bài cho phép; không có bên thứ ba trả tiền về để đối chiếu; chống rửa tiền cần quy trình riêng. Màn hình vẫn hiện chênh két theo ngày, ghi "chưa đối soát" | (a) Ba mục "Bối cảnh thị trường", "Lý do chọn phân khúc", "Phạm vi và loại trừ" có **0 nhãn [DỮ LIỆU]**. (b) Tiêu chí "Khớp demo" chấm theo danh mục phủ (3 đơn + 2 màn hình + tình huống 4), không theo tỷ trọng tiền |
| **V5** | **Tình huống 4 và persona chủ hộ.** Mặc định: **ORD-01646 (MCH-030) làm tình huống chính**: COD qua J&T quá hạn, cần đòi 2.483.020đ sau phí hãng, trên 1 triệu nên **2 người duyệt có tên**. **ORD-00418 làm phần phụ tối đa 20 giây**: "không phải khoản trừ nào cũng là mất tiền". ORD-02191 chỉ hiện trên màn hình MCH-030 (không làm tình huống riêng vì trùng ý với ORD-02186). Thêm persona 2: **chủ hộ không có kế toán** (nhân vật giả định), kèm user story có tiêu chí nghiệm thu. Nếu đội muốn đổi tình huống 4, tình huống mới phải qua đủ 4 phép thử ở cột bên | (a) Cửa hàng thuộc phân khúc theo V1. (b) Thể hiện ít nhất 1 quy tắc mà 3 đơn bắt buộc không có (ví dụ ngưỡng trên 1 triệu). (c) Nằm trong loại chênh lệch trọng tâm. (d) Tổng thời lượng trong video không quá 60 giây. Thêm: số tiền khớp CSV; agent chỉ đề xuất, không tự gửi khiếu nại; tên người mua bị che |
| **V6** | **Đưa bảng điểm và lý do lựa chọn vào BRD.** Dùng bảng điểm trọng tài (mục 3) và phần độ nhạy. Bỏ "MVP 2" làm lý do loại D sửa. Viết 1–2 câu vì sao khác khuyến nghị của 3 file nghiên cứu: ưu tiên 1 của file 01 trượt điều kiện phủ cửa hàng demo; file 03 tự nói phụ thuộc dữ liệu; nỗi đau COD được chính đề bài nêu (hãng vận chuyển không phải trung gian thanh toán được cấp phép) | (a) BRD (hoặc phụ lục) có bảng 8 ứng viên × 5 tiêu chí và phần độ nhạy. (b) Có câu giải thích khác biệt với 3 file nghiên cứu. (c) Không còn lý do "MVP 2" cho D sửa |

---

## 5. Ứng viên còn lại cho vòng 2 (tối đa 2)

1. **C\*\* – ứng viên chính.** "Người bán hàng hóa có kênh online tự vận hành và có tiền nằm ở bên thứ ba (hãng COD hoặc sàn); công ty nhỏ và vừa và hộ kinh doanh có đăng ký; trọng tâm loại chênh lệch: tiền nằm ở bên thứ ba và tiền của khách." Phải làm đủ V1–V6.
2. **D sửa – ứng viên thách đấu.** Bên phản biện chỉ giữ được D sửa nếu ở vòng 2 chứng minh được cả hai điều: (a) có dấu hiệu nhận biết **phân biệt được** (không đúng cho 40/40); (b) mang lại giá trị VPBank cao hơn C\*\* mà **không** làm giảm điểm khớp demo của MCH-011 (không có quầy). Nếu không, D sửa đóng lại, và các phần tốt của nó (theo dõi tranh chấp thẻ, MerchantQR tại quầy, persona chủ hộ) được nhập vào C\*\* như kênh phụ.

**Bị loại, không tranh luận lại:** A, B, C nguyên văn (đã gộp vào C\*), D nguyên văn, E. E (F&B đa kênh) có thể ghi trong BRD là hướng mở rộng giai đoạn 2.

---

## 6. Ràng buộc bắt buộc cho câu trả lời cuối cùng

| # | Ràng buộc |
|---|---|
| R1 | **Phủ đủ demo bắt buộc:** ORD-00047 (MCH-018, COD chưa nộp), ORD-00373 (MCH-011, thu 2 lần = tiền của khách, ưu tiên 1), ORD-02186 (MCH-018, COD còn trong hạn, **không làm gì**), màn hình tổng quan và đề xuất kênh của MCH-018 và MCH-011, kèm phương án VPBank theo mục 6.3 |
| R2 | **Định nghĩa phân khúc phải chứa công ty nhỏ và vừa có web và COD.** Không được bắt buộc có quầy (MCH-011 không có), không được bắt buộc có sàn (MCH-018 không bán sàn), không được giới hạn "công ty nhỏ" (MCH-011 là công ty vừa) |
| R3 | **Tách 3 lớp thông tin:** số thị trường có ngày; quan sát từ dữ liệu; giả định của nhóm. **Không đưa số liệu dữ liệu giả vào phần thị trường** hoặc phần lý do chọn phân khúc |
| R4 | **Phí VPBank chỉ lấy từ nguồn công khai có ngày:** Biểu phí dịch vụ chấp nhận thanh toán hiệu lực 01/08/2026 [04 #31], ghi "chưa VAT". MerchantQR dùng 0,3% / 0,6% niêm yết (ưu đãi 0% đã hết 26/11/2026). Thời gian tiền về của VPBank không có nguồn: ghi [GIẢ ĐỊNH]. Không dùng phí trong dữ liệu giả làm phí VPBank |
| R5 | **Chỉ dùng số theo nhãn của file 04:** XÁC NHẬN dùng được; MỘT PHẦN phải kèm ghi chú; LOẠI cấm dùng (1,3 triệu hộ trên 1 tỷ; COD 16% của Antom). Cập nhật căn cứ pháp lý theo 04: NĐ 254/2026 thay NĐ 70/2025 cho hóa đơn điện tử; "TT 15/2024/TT-NHNN (đã sửa đổi)"; "NĐ 117/2025 và các văn bản sửa đổi"; Luật BVDLCN ghi đúng 3 mức phạt; Techcombank dùng số BCTN 2025 (hơn 2,3 triệu hộ) |
| R6 | **Engine vẫn tính số tiền và ngày tiền về cho đủ 2.400 đơn.** Trọng tâm phân khúc chỉ quyết định độ sâu điều tra và màn hình. Tiền mặt được loại khỏi đối soát sâu nhưng vẫn phải giải thích lý do |
| R7 | **Bảo vệ người dùng:** tiền của khách xử lý trước; tiền đang trên đường về (IN_TRANSIT) không bao giờ bị coi là mất; agent chỉ đề xuất; 1 người duyệt có tên cho mọi hành động, người duyệt thứ hai khi trên 1.000.000đ **hoặc** có thay đổi sổ sách; quy tắc dựa vào bằng chứng đối soát (loại dòng, mốc thời gian, số tiền), không dựa vào câu chữ mô tả, mã ID hay thứ tự dòng |
| R8 | **Không có dữ liệu cá nhân:** che tên và số điện thoại người mua trong tài liệu, prompt, log, video (file CSV có các trường này). Persona ghi rõ "nhân vật giả định" |
| R9 | **Tỷ lệ 20% / 50% / 80% là tham số Phụ lục B**, chỉ dùng cho slide ROI, ghi rõ "không phải dự báo thị trường" |
| R10 | **Video 3–5 phút:** tình huống 4 tối đa 60 giây (gồm cả phần phụ), để còn thời gian cho 3 đơn bắt buộc và 2 màn hình cửa hàng |

---

## 7. Những điểm tốt cần giữ (của cả hai bên)

- Bên đề xuất: dùng MCH-018, MCH-011 và 3 đơn bắt buộc làm điều kiện loại trực tiếp; gắn nhãn nguồn cẩn thận; tự liệt kê điểm yếu; xếp "tiền của khách" lên ưu tiên 1; tách "chờ" khỏi "mất tiền"; quy tắc ORD-00418 dựa vào loại dòng và mốc thời gian.
- Bên phản biện: tự kiểm lại dữ liệu và tìm ra ORD-01646 (ngưỡng 2 người duyệt); phát hiện dấu hiệu nhận biết không phân biệt được; đề xuất gọi tên trọng tâm theo loại chênh lệch; đề xuất bảng giá trị theo từng dòng tiền.
- Cả hai bên cần lưu ý: các nguồn web mới (W1–W6) và các số "một nguồn" phải đi qua kiểm chứng trước khi vào BRD.
