# Vòng tranh luận 1 – Bên PHẢN BIỆN: kiểm tra đề xuất chọn phân khúc C\*

> **Hồ sơ lịch sử, đã thay thế một phần sau feedback 12/12/2026.** Tiêu chí khớp demo/phủ merchant và các kết luận loại F&B dựa trên dataset không dùng để chọn thị trường. Quyết định hiện hành và giới hạn bằng chứng ở [07_phuong_phap_chon_phan_khuc.md](../07_phuong_phap_chon_phan_khuc.md), [khách hàng mục tiêu](../../KHACH_HANG_MUC_TIEU.md) và [ROI hiện hành](../06_mo_hinh_roi.md). Giữ nội dung tranh luận bên dưới để tra cứu lịch sử.

- Dự án: Hack4Biz 2026, Vòng 2, Chủ đề 2 "AI Merchant Revenue Assurance Agent" (VPBank)
- Ngày viết: 11/12/2026. Hạn nộp bài: 23/12/2026.
- Vai trò: bên phản biện, vòng 1. Đóng vai giám khảo mảng dịch vụ người bán của VPBank kiêm giám khảo chấm BA.
- Đã đọc: đề bài, 4 file nghiên cứu (`00` đến `03`), đề xuất `R1_proposer.md`. Đã tự kiểm tra lại bộ dữ liệu của ban tổ chức (file CSV). Đã tìm thêm 6 nguồn web để phản bác (mục 4), truy cập ngày 11/12/2026.

**Cách ghi nguồn:** giữ nguyên ký hiệu của bên đề xuất (**[01 #25]**, **[DỮ LIỆU]**, **[GIẢ ĐỊNH]**, **[SUY LUẬN]**, **[ĐỀ BÀI]**). Thêm ký hiệu **[W1]** đến **[W6]** cho nguồn web mới, chi tiết ở mục 4.

---

## 0. Kết luận của bên phản biện (đọc phần này là đủ)

1. **Hướng chọn "người bán online có COD" không sai, nhưng bản viết hiện tại chưa đứng vững.** Khi chấm lại bằng đúng 5 tiêu chí và trọng số của bên đề xuất, C\* chỉ được **3,60/5**, không phải 4,45. Như vậy C\* **thua D sửa lại (4,05)**.
2. **Nếu sửa đủ 5 điểm dưới đây** (gọi là C\*\*), điểm lên khoảng **4,20**. C\*\* hơn D sửa 0,15 điểm, tức là hòa theo luật hòa của bên đề xuất. Khi hòa thì chọn phạm vi hẹp hơn, nên C\*\* được chọn. Nếu không sửa thì nên chuyển sang D sửa.
3. **Hai lỗi nghiêm trọng nhất:**
   - Câu chuyện giá trị cho VPBank bị lệch. Ba kênh làm sâu đều là kênh tiền không đi qua dịch vụ chấp nhận thanh toán của VPBank. Còn kênh tại quầy, nơi VPBank đúng là bên chấp nhận thanh toán, lại bị hạ xuống mức "cơ bản".
   - Phép tính TAM/SAM dựa vào giả định 25%, dùng tỷ lệ hộ trên 1 tỷ cao gần gấp đôi số Bộ Tài chính công bố, và kiểm tra chéo với chính nhóm người bán mà định nghĩa đã loại ra.
4. **Ba lỗi mức vừa:**
   - Hộ kinh doanh bị đẩy ra rìa. Hộ dùng cho tình huống 4 (MCH-030) **không thỏa chính định nghĩa phân khúc**.
   - Phân khúc chưa "rõ": dấu hiệu nhận biết đúng với cả 40/40 cửa hàng trong dữ liệu, và số liệu từ dữ liệu giả bị dùng để biện minh cho lựa chọn.
   - Cách chấm điểm làm D sửa lại bị thiệt, và đi ngược khuyến nghị của cả 3 file nghiên cứu mà không giải thích.

---

## 1. Bảng tóm tắt 5 phản biện

| # | Mức | Nhắm vào | Bên đề xuất phải làm gì (rút gọn) |
|---|---|---|---|
| 1 | **NGHIÊM TRỌNG** | Giá trị cho VPBank (mục 3.1, 5.1, 9) | Viết lại mục 9 thành bảng theo từng dòng tiền. Nâng kênh tại quầy lên mức "vừa". Bỏ lời hứa "chuyển COD sang MerchantQR" khỏi lợi ích chính. Tự hạ điểm VPBank xuống 3 cho đến khi sửa xong |
| 2 | **NGHIÊM TRỌNG** | TAM/SAM/SOM (mục 6) | Lấy TAM tính theo tiền làm số chính, từ 2 nguồn có ngày, không cần 25%. Thay tỷ lệ 35% bằng 20% của Bộ Tài chính. Bỏ phần kiểm tra chéo sai nhóm. Bỏ con số 137 nghìn tỷ. Đổi tên "SOM" |
| 3 | VỪA | Hộ kinh doanh, tiền mặt, tình huống 4 (mục 4, 5.1, 7, 8) | Bỏ ngưỡng "trên 1 tỷ" khỏi điều kiện vào phân khúc. Thêm persona chủ hộ không có kế toán. Đảo tình huống 4: lấy COD quá hạn trên 1 triệu của hộ làm trọng tâm |
| 4 | VỪA | Phân khúc chưa rõ, dữ liệu lẫn vào lập luận (mục 3.1, 4, 5.1) | Định nghĩa bằng 3 tiêu chí đo được, kèm dòng "ai KHÔNG thuộc". Đổi dấu hiệu nhận biết. Xóa số liệu [DỮ LIỆU] khỏi phần lý do |
| 5 | VỪA | Bảng điểm, loại D sửa (mục 3, 3.2) | Chấm lại D sửa cùng thước đo. Giải thích vì sao khác khuyến nghị của 3 file nghiên cứu. Đưa phân tích độ nhạy mới vào BRD |

---

## 2. Chi tiết từng phản biện

### Phản biện 1 – NGHIÊM TRỌNG: Phân khúc làm sâu đúng những kênh mà VPBank không thu được phí chấp nhận thanh toán

**Câu bị phản biện:**
> "*VPBank 4:* có thể đề xuất chuyển một phần COD sang trả trước qua EcomPay hoặc MerchantQR động theo đơn [03 #3, #4], và đưa tài khoản nhận tiền về VPBank để tăng CASA [03 #12]." (mục 3.1)

> "Thẻ, QR, ví **tại quầy** | **Cơ bản**: tính tiền, gắn mã nguyên nhân, đề xuất hành động chuẩn" (mục 5.1)

**Vì sao yếu:**
1. **Ba kênh "sâu" đều nằm ngoài dịch vụ chấp nhận thanh toán của VPBank.** Tiền COD nằm ở hãng vận chuyển. Tiền sàn nằm trong ví của sàn. Cổng thanh toán web của hai cửa hàng demo là OnePay và VNPAY [DỮ LIỆU]. Đề bài ghi rõ: "Ví, sàn, hãng vận chuyển: ngân hàng chỉ giúp chuẩn bị bằng chứng" [ĐỀ BÀI]. Chính bên đề xuất cũng thừa nhận điều này ở mục 10, ý 5.
2. **Kênh duy nhất mà VPBank đúng là bên chấp nhận thanh toán lại bị hạ xuống "cơ bản".** Đó là thẻ và QR tại quầy (POS, SoftPOS, MerchantQR). Theo đề bài, với thẻ thì "ngân hàng là bên chấp nhận thanh toán, tự xử lý tranh chấp", và tranh chấp thẻ có hạn phản hồi [ĐỀ BÀI]. MCH-018 có 27/59 đơn tại quầy [DỮ LIỆU]. Màn hình đề xuất kênh của MCH-018 bắt buộc phải có phương án VPBank (mục 6.3 đề bài), và phương án đó nằm đúng ở kênh bị làm sơ sài.
3. **Ý "chuyển COD sang trả trước" chưa có bằng chứng, còn có bằng chứng ngược lại.**
   - Cục trưởng Cục TMĐT và Kinh tế số nói 77,5% người tiêu dùng TMĐT chọn trả tiền mặt khi nhận hàng [W3, 15/06/2025].
   - Khi người nhận quét QR lúc giao hàng, tiền vẫn về hãng vận chuyển, không về người bán: "tiền thu hộ đơn COD được chuyển thẳng về bộ phận tài chính của BEST" [W5, 01/12/2023, CŨ].
   - Hợp tác COD duy nhất của VPBank mà bên phản biện tìm được là cho tài xế Ship60 nộp tiền mặt qua máy CDM [W6, 22/04/2022, CŨ]. Tức là VPBank phục vụ hãng vận chuyển, không phục vụ người bán.
4. **Câu chuyện CASA nhắm sai đối tượng.** Hai quy định mạnh nhất buộc người bán mở hoặc gom tài khoản là TT 25/2025 (tài khoản đúng tên hộ từ 01/03/2026) và TT 18/2026 (khai báo mọi tài khoản/ví) [01 #13, #14]. Cả hai **chỉ áp dụng cho hộ kinh doanh**. Trong khi đó:
   - Trong dữ liệu, C\* gồm 19 công ty và chỉ 3 hộ [DỮ LIỆU]. Persona cũng là chủ một công ty TNHH.
   - VPBank đang dồn lực vào hộ: ngày 06/03/2026 VPBank ký hợp tác với Cục Thuế, làm bộ giải pháp "all-in-one" cho "hơn 5,4 triệu hộ kinh doanh", gồm "ghi nhận doanh thu và dòng tiền minh bạch qua tài khoản" [W4, 09/03/2026]. Dư nợ hộ kinh doanh tăng 17,4% [03 #11].
   - MCH-018 mở tài khoản ở TPBank, MCH-011 ở Vietcombank [DỮ LIỆU]. Bài phải trả lời được câu hỏi "vì sao một công ty lại chuyển tài khoản sang VPBank".

**Giám khảo VPBank sẽ hỏi:** "Phân khúc này mang về cho VPBank khoản phí chấp nhận thanh toán nào?" Câu trả lời hiện tại thực chất là "gần như không, trừ khi khách bỏ COD". Mà khách lại không muốn bỏ COD (77,5%).

**Bên đề xuất phải sửa:**
1. Viết lại mục 9 thành **bảng giá trị theo từng dòng tiền**, mỗi dòng ghi rõ là có nguồn hay là giả định:

   | Dòng tiền | Ai đang giữ tiền | VPBank được gì | Loại |
   |---|---|---|---|
   | COD | Hãng vận chuyển | CASA (tiền hãng trả về tài khoản VPBank) và cảnh báo sớm | CASA: [GIẢ ĐỊNH]; cảnh báo: [ĐỀ BÀI] |
   | Sàn | Ví sàn | CASA | [GIẢ ĐỊNH] |
   | Cổng web | OnePay/VNPAY | Đề xuất EcomPay, so phí với biểu phí VPBank 01/08/2026 [03 #4]. Phí cổng hiện tại ghi là "cấu hình thị trường" | Có nguồn + [GIẢ ĐỊNH] |
   | Tại quầy | Ngân hàng khác | POS, SoftPOS, MerchantQR | [03 #1–#3] |
   | Cho vay | – | Dữ liệu dòng tiền đã đối soát, có sự đồng ý của người bán | Lộ trình |

2. Nâng kênh tại quầy từ "cơ bản" lên **"vừa"**: theo dõi hạn phản hồi tranh chấp thẻ, và đề xuất chuyển từ QR chuyển tiền hoặc tiền mặt sang MerchantQR. Đây là chỗ VPBank là bên chấp nhận thanh toán thật.
3. Bỏ ý "chuyển COD sang MerchantQR động theo đơn" khỏi lợi ích chính. Đưa vào lộ trình, ghi là [GIẢ ĐỊNH] "cần hợp tác với hãng vận chuyển", và nêu luôn phản chứng 77,5%.
4. Với công ty, lý do chuyển tài khoản phải được viết như một giả định thiết kế: "agent đọc trực tiếp sao kê VPBank, không phải tải file lên" [GIẢ ĐỊNH]. Với hộ, dùng TT 25/2025 và TT 18/2026.
5. Hạ điểm VPBank của C\* xuống **3** cho đến khi làm xong 4 việc trên.

---

### Phản biện 2 – NGHIÊM TRỌNG: Phép tính TAM/SAM/SOM dựa trên giả định, có số cũ đã bị nguồn mới phản bác, và tự mâu thuẫn với định nghĩa

**Câu bị phản biện:**
> "TAM khoảng 540.000 người bán ... SAM mà VPBank chạm được qua kênh sẵn có khoảng 76.000. Cả hai đều dựa trên một giả định chưa có nguồn: 25%" (mục 1)

> "Hộ kinh doanh trên 1 tỷ: 3,83 triệu − 2,5 triệu ≈ **tối đa 1,33 triệu**." (mục 6.2)

> "**Kiểm tra chéo:** có 601.800 shop có doanh thu trên 4 sàn [f] và 650.000 người bán video commerce [g]. Hai số này cùng bậc với 540.000." (mục 6.2)

> "429,66 nghìn tỷ đồng × 32% ≈ **137 nghìn tỷ đồng/năm**" (mục 6.2)

**Vì sao yếu:**
1. **Áp tỷ lệ 25% lên cả 836.700 doanh nghiệp nhỏ và vừa thuộc mọi ngành.** Con số này gồm cả sản xuất, xây dựng, vận tải và dịch vụ B2B, là những doanh nghiệp không bán hàng COD cho người tiêu dùng. Không có cơ sở để dùng chung một tỷ lệ cho hộ kinh doanh và cho doanh nghiệp mọi ngành.
2. **Số hộ trên 1 tỷ bị tính quá cao, trong khi đã có nguồn tốt hơn.** Bộ Tài chính, khi trả lời cử tri TP.HCM, cho biết "chỉ có khoảng 20% hộ kinh doanh đạt mức doanh thu trên 1 tỷ đồng/năm" (theo dữ liệu kê khai 6 tháng đầu 2026) [W1, 30/07/2026]. Từ đó suy ra [SUY LUẬN]:
   - 20% × 3,83 triệu ≈ 0,77 triệu hộ; hoặc
   - 2,5 triệu ÷ 80% × 20% ≈ 0,63 triệu hộ.

   Bên đề xuất dùng 1,33 triệu, tức gấp khoảng 2 lần. Tỷ lệ l = 35% dùng trong SAM cũng gần gấp đôi mức 20%.
3. **Phần kiểm tra chéo đối chiếu với đúng nhóm mà định nghĩa đã loại.** Mục 4 ghi rõ loại "người bán chỉ trên sàn, không tự giao COD". Vậy mà phần kiểm tra chéo lại dùng số shop trên sàn (601.800) và số người bán video commerce (650.000, phần lớn bán trên TikTok Shop). Hai số "cùng bậc" với 540.000 không chứng minh được gì.
4. **Con số "TAM theo tiền" 137 nghìn tỷ thực chất là phí sàn, không phải tiền thất thoát.** Thêm nữa, sàn chỉ là "kênh phụ" của C\*. Và 32% là **dự báo cho năm 2026** [02 #7] nhưng lại nhân với doanh thu sàn **năm 2025**, tức là ghép hai năm khác nhau.
5. **SOM 80% × SAM = 61.000 người bán.** Bên đề xuất đã ghi rằng 80% là tham số của đề bài. Nhưng khi nằm dưới tên "SOM" trên slide, con số này trông như một dự báo thị trường, trong khi cả hai cửa hàng demo đều chưa mở tài khoản ở VPBank.
6. **Bằng chứng về COD bị trình bày thiếu.** Con số 16% mà file 02 ghi là "chưa xác minh" nay đã có nguồn báo chí ghi ngày: theo Worldpay, COD chiếm **16% giá trị TMĐT năm 2025**, dự báo giảm còn 12% vào năm 2030 [W2, 25/11/2026]. Trong khi đó, 77,5% người tiêu dùng **chọn** COD [W3]. Vậy cần nói rõ: **tính theo số người mua thì COD cao, tính theo giá trị thì khoảng 16%**.

**Giám khảo BA sẽ hỏi:** "540.000 lấy từ đâu?" Nếu câu trả lời là "từ một giả định 25%", nhóm mất điểm ở đúng phần "nghiên cứu đáng tin, tách khỏi giả định" của tiêu chí BA (chiếm 30%).

**Bên đề xuất phải sửa:**
1. **Lấy TAM tính theo tiền làm số chính**, từ 2 nguồn có ngày và không cần giả định 25%: bán lẻ trực tuyến 2025 khoảng 32 tỷ USD [01 #23] × 16% giá trị trả bằng COD [W2] ≈ **5,1 tỷ USD/năm tiền COD đi qua bên thứ ba** [SUY LUẬN]. Ghi rõ đây là mức trần, vì có cả COD của đơn trên sàn. Làm thêm độ nhạy với tỷ lệ 12%.
2. Với TAM tính theo số người bán: thay "1,33 triệu" và "l = 35%" bằng tỷ lệ 20% của Bộ Tài chính, ghi là [1 NGUỒN]. Chỉ giữ 25% trong **bảng độ nhạy** (15% / 25% / 35%), không đưa lên làm con số chính.
3. Xóa phần kiểm tra chéo với 601.800 và 650.000, hoặc ghi rõ "đây là nhóm khác, không dùng để kiểm chứng".
4. Bỏ con số 137 nghìn tỷ. Nếu muốn giữ, chỉ để câu minh họa "mỗi 0,1% sai lệch trên 429,66 nghìn tỷ ≈ 430 tỷ đồng" [SUY LUẬN].
5. Đổi tên "SOM" thành "số người bán dùng sản phẩm theo tham số Phụ lục B (không phải dự báo)", và chỉ dùng con số này trong slide ROI.
6. Ghi kế hoạch kiểm chứng giả định 25%, ví dụ phỏng vấn nhanh 10–20 người bán trước 20/12, rồi đưa kết quả vào BRD dưới dạng [GIẢ ĐỊNH đã kiểm tra một phần].

---

### Phản biện 3 – VỪA: Hộ kinh doanh bị đẩy ra rìa, và tình huống 4 dùng một hộ không thuộc phân khúc

**Câu bị phản biện:**
> "Công ty nhỏ và vừa; hộ kinh doanh doanh thu trên 1 tỷ đồng/năm | Hộ dưới 1 tỷ; ..." (mục 4)

> "Cho thấy **hộ kinh doanh** cũng nằm trong phân khúc." (mục 8.1, nói về ORD-00418 của MCH-030)

> "**Tiền mặt nằm ngoài phạm vi đối soát sâu**" (mục 1)

**Vì sao yếu:**
1. **Đề bài đặt hộ kinh doanh ở trung tâm**: câu mở đầu nói về "Người bán lẻ và hộ kinh doanh"; có hẳn nhóm người dùng "Chủ hộ kinh doanh: kiểm tra đơn giản, đáng tin, không cần kế toán"; và "hộ kinh doanh" được nêu làm ví dụ cho tình huống 4 [ĐỀ BÀI]. Trong khi đó:
   - Ngưỡng "trên 1 tỷ" loại khoảng 80% số hộ [W1].
   - Persona là một công ty có kế toán bán thời gian, nên nhu cầu "không cần kế toán" không có ai đại diện.
2. **Mâu thuẫn ngay trong bài.** Bên đề xuất lấy lý do "hộ trên 1 tỷ phải dùng hóa đơn điện tử" [01 #11, #12]. Nhưng trong dữ liệu [DỮ LIỆU]:
   - MCH-030 có `einvoice_status = not_required` ở cả 60/60 đơn, và `vat_registered = 0`.
   - Cả 16 hộ trong dữ liệu đều như vậy.
   - Doanh thu mẫu của MCH-030 quy ra cả năm khoảng 0,68 tỷ đồng. Con số này chỉ để tham khảo, vì dữ liệu là mẫu.

   Nghĩa là **theo đúng định nghĩa của C\*, không có hộ nào trong dữ liệu thuộc phân khúc**. Tình huống 4 được dùng để "chứng minh hộ thuộc phân khúc" lại dùng một hộ bị chính định nghĩa loại ra. Dù dữ liệu là giả, giám khảo đọc kỹ vẫn sẽ thấy mâu thuẫn này.
3. **ORD-00418 không thể hiện được phân khúc:**
   - Đơn nằm trên sàn Shopee, là kênh mà mục 4 xếp vào "kênh phụ".
   - VPBank không có vai trò gì ở kênh này.
   - Số tiền chỉ 40.000đ.
   - Loại lỗi PAYOUT_NETTING cũng có ở MCH-011 (ORD-00655, chính bên đề xuất nêu ở mục 8.2), nên không phải đặc trưng của hộ.
   - Yếu tố riêng của hộ là khoản khấu trừ 1,5%, nhưng bài kết luận khoản này "đúng hợp đồng". Như vậy phần "hộ kinh doanh" chỉ là bối cảnh, không phải nội dung của tình huống.
4. **Lý do bỏ tiền mặt chưa tốt.** Đề bài cho phép bỏ tiền mặt, nên việc bỏ không sai. Nhưng tiền mặt vẫn chiếm 33% giá trị giao dịch tại quầy ở Việt Nam năm 2025 [W2]. Đây cũng là chỗ VPBank có thể bán MerchantQR. Thêm nữa, lý do bỏ lại dựa trên con số trong dữ liệu giả (xem phản biện 4).

**Bên đề xuất phải sửa:**
1. **Bỏ ngưỡng "trên 1 tỷ" khỏi điều kiện vào phân khúc.** Thay bằng: "hộ kinh doanh có bán online qua hãng COD hoặc qua sàn". Lý do: sàn khấu trừ thuế thay cho mọi hộ [01 #15], và mọi hộ phải khai báo tài khoản/ví [01 #13]. Có thể giữ "trên 1 tỷ" làm **nhóm ưu tiên thu phí**, nhưng không dùng để loại.
2. **Thêm persona thứ hai:** chủ hộ không có kế toán, bán qua web và 2 sàn. Kèm user story: "Mỗi sáng thấy hôm nay có mấy việc, bao nhiêu tiền, việc nào chỉ cần chờ", có tiêu chí nghiệm thu.
3. **Đảo trọng tâm tình huống 4, vẫn dùng MCH-030:**
   - **Trọng tâm: ORD-01646.** COD qua J&T, đã quá hạn, số cần đòi sau phí hãng là 2.483.020đ [DỮ LIỆU, bên phản biện đã kiểm lại]. Số này trên 1 triệu nên **cần 2 người duyệt có tên**, là quy tắc mà cả 3 đơn bắt buộc đều không thể hiện được.
   - **Kèm theo: ORD-02191.** COD còn trong hạn (hạn dự kiến 03/12/2026, ngày chốt 02/12/2026), agent ghi "chờ".
   - **Phần phụ khoảng 20 giây: ORD-00418**, với ý "không phải khoản trừ nào cũng là mất tiền".

   Cách này đặt tình huống 4 trên **kênh chính** của phân khúc (COD), với số tiền đủ lớn, có quy tắc 2 người duyệt, có ca "không làm gì" và có màn hình của chủ hộ.
4. **Tiền mặt:** vẫn để ngoài phần đối soát sâu. Nhưng màn hình chủ hộ hiển thị chênh lệch két theo ngày, kèm gợi ý chuyển sang MerchantQR. Lý do bỏ chỉ dựa vào đề bài và bản chất của tiền mặt: không có bên thứ ba trả tiền về để đối chiếu.

---

### Phản biện 4 – VỪA: Phân khúc chưa "rõ", và số liệu từ dữ liệu giả bị dùng để lập luận

**Câu bị phản biện:**
> "Dấu hiệu nhận biết | Tiền về từ **ít nhất 3 bên trung gian** (hãng vận chuyển, cổng/ví, sàn)" (mục 4)

> "Nhóm này chiếm 1.315/2.400 đơn (54,8%) và **79,2% tổng tiền khách trả** [DỮ LIỆU]." (mục 3.1, dùng để chấm "Khớp demo 5")

> "Trong dữ liệu, chênh két chỉ có 15 ngày thiếu quỹ, tổng khoảng 1,02 triệu đồng [DỮ LIỆU]. Đây là phần nhỏ so với khoảng 19,7 triệu đồng tiền COD có dấu hiệu quá hạn" (mục 5.1)

**Vì sao yếu:**
1. **Dấu hiệu nhận biết không phân biệt được ai.** Trong dữ liệu, **cả 40/40 cửa hàng**, kể cả quán chỉ bán tại quầy, đều nhận tiền qua ít nhất 6 bên không phải tiền mặt: chuyển khoản, VietQR, OnePay, VNPAY, MoMo, ZaloPay [DỮ LIỆU]. Ngoài đời cũng vậy: hộ nào dùng QR, một ví và chuyển khoản là đã đạt "3 bên trung gian".
2. **Phân khúc quá rộng.**
   - Trong dữ liệu, C\* gần như trùng với "mọi cửa hàng có website": 22 trên 23 cửa hàng có kênh WEB, chỉ trừ MCH-010. Nhóm này trải 7 ngành (ăn uống, thời trang, tạp hóa, mỹ phẩm, nhà thuốc, điện máy, mẹ và bé), gồm cả công ty nhỏ, công ty vừa và hộ [DỮ LIỆU].
   - Có 3 trên 6 nhóm kênh được làm "sâu".
   - Giám khảo sẽ hỏi: "Ngoài quán chỉ bán tại quầy, còn ai KHÔNG thuộc phân khúc của bạn?"
3. **Số liệu từ dữ liệu giả lọt vào lập luận chọn phân khúc.** Đề bài nói lỗi trong dữ liệu được "cố tình tạo nhiều hơn thực tế", và dữ liệu "không phản ánh thị trường" [ĐỀ BÀI]. Vậy mà bài lại dùng:
   - "79,2% tổng tiền" để chấm điểm khớp demo;
   - "1,02 triệu so với 19,7 triệu" để biện minh cho việc bỏ tiền mặt.

   Đây đúng là kiểu trộn lẫn mà tiêu chí BA yêu cầu tách ra. Bên đề xuất đã gắn nhãn [DỮ LIỆU] cẩn thận, nhưng vẫn dùng những số này làm lý do cho quyết định.

**Bên đề xuất phải sửa:**
1. **Định nghĩa bằng 3 tiêu chí đo được, mỗi tiêu chí có nguồn:**
   - (i) Bán **hàng hóa** qua ít nhất 2 kênh, trong đó có kênh online tự vận hành.
   - (ii) Có ít nhất **một bên giữ tiền hộ và trả theo đợt**, tức hãng COD hoặc sàn. Đây là điểm khác với người chỉ nhận QR hoặc chuyển khoản, vì tiền QR về gần như ngay lập tức [02 #22, #23].
   - (iii) Quy mô: hộ kinh doanh có đăng ký, và công ty nhỏ hoặc vừa chưa có ERP.
2. **Viết thêm dòng "Ai KHÔNG thuộc phân khúc":** quán ăn chỉ bán tại quầy và qua app giao đồ ăn; người chỉ bán trên sàn, không tự giao; thương hiệu Mall đã có ERP; cá nhân bán hàng không đăng ký kinh doanh.
3. **Đổi dấu hiệu nhận biết** thành "có ít nhất 1 hãng COD hoặc 1 sàn trả tiền theo đợt".
4. **Gọi tên trọng tâm theo loại chênh lệch** (đề bài cho phép chọn trọng tâm theo cách này): **"Tiền đang nằm ở bên thứ ba"**, gồm COD_NOT_REMITTED, SETTLEMENT_LATE, PROVIDER_HOLD, PAYOUT_NETTING, IN_TRANSIT, cộng với nhóm tiền của khách (bắt buộc). Cách gọi này rõ hơn một danh sách kênh.
5. **Xóa mọi số [DỮ LIỆU] khỏi phần lý do chọn phân khúc và lý do bỏ tiền mặt.** Chỉ để chúng ở mục "Kiểm tra khớp demo". Điểm "Khớp demo" nên chấm theo việc phủ được 3 đơn bắt buộc, 2 màn hình cửa hàng và tình huống 4, không chấm theo tỷ trọng tiền trong dữ liệu.

---

### Phản biện 5 – VỪA: Bảng điểm làm D sửa lại bị thiệt, và đi ngược khuyến nghị của cả 3 file nghiên cứu

**Câu bị phản biện:**
> "*MVP 2:* phải làm sâu cả tiền mặt, app giao đồ ăn, thẻ tại quầy, sàn và COD trong 12 ngày." (mục 3.1, mục D)

> "*Bằng chứng 4:* ngoài bằng chứng của C, C\* được dùng thêm nhóm bằng chứng về phí sàn năm 2025–2026" (mục 3.1, mục C\*)

> "D sửa lại ('≥3 kênh **thu tiền**', bỏ chữ 'nhỏ') | 5 | 3 | 4 | 5 | 2 | **3,95**" (mục 3)

**Vì sao yếu:**
1. **Cả 3 file nghiên cứu đều khuyến nghị nhóm bán đa kênh. Không file nào lấy COD làm điều kiện bắt buộc:**
   - File 01: ưu tiên 1 là hộ kinh doanh và doanh nghiệp siêu nhỏ bán đa kênh. Ưu tiên 2 mới là nhà bán online đa sàn có COD.
   - File 02: "hộ kinh doanh và SME bán đa kênh có thanh toán đi qua bên thứ ba, doanh thu khoảng 500 triệu đến vài chục tỷ đồng/năm".
   - File 03: "hộ kinh doanh và SME siêu nhỏ bán từ 3 kênh trở lên, doanh số khoảng 60 triệu đồng/tháng trở lên".

   Bên đề xuất không giải thích vì sao đi ngược cả 3 khuyến nghị.
2. **Điểm bằng chứng không nhất quán.**
   - D sửa có nền bằng chứng mạnh nhất trong bộ nghiên cứu: văn bản pháp lý 2025–2026 cho hộ [01 #9–#15], khảo sát của VCCI năm 2026 [02 #28, #29], chiến lược của VPBank cho hộ [03 #10, #11], và nay có thêm [W1], [W4].
   - C\* được cộng điểm nhờ bằng chứng về phí sàn. Nhưng D sửa cũng dùng được đúng nhóm bằng chứng đó.
   - Khoảng trống của D ("chưa có tỷ lệ người bán đa kênh") giống hệt khoảng trống của C\* ("chưa có nguồn cho 25%").

   Vì vậy chấm D 3 điểm và C\* 4 điểm là không công bằng.
3. **Điểm MVP 2 của D sửa không khớp với chính cách làm của bên đề xuất.** Mục 5 của bên đề xuất đã tách "phân khúc" khỏi "độ sâu từng kênh": engine vẫn tính đủ 2.400 đơn, phân khúc chỉ quyết định phần nào làm kỹ. Như vậy D sửa không bắt buộc phải làm sâu tiền mặt và app giao đồ ăn. Chấm MVP 2 là bắt D gánh một phạm vi mà chính C\* cũng không tự gánh.
4. **C\* và D sửa gần như là một.** Dấu hiệu nhận biết của C\* ("ít nhất 3 bên trung gian") chính là định nghĩa của D sửa ("≥3 kênh thu tiền"). Khác biệt thật duy nhất là "COD bắt buộc", mà COD lại là phần có bằng chứng yếu nhất theo chính mục 10, ý 1 của bên đề xuất.

**Bên đề xuất phải sửa:**
1. Chấm lại D sửa bằng cùng thước đo. Trong BRD, nêu lý do thật cho việc không chọn D sửa, ví dụ: "đề bài yêu cầu cảnh báo sớm tiền COD, vì hãng vận chuyển không phải trung gian thanh toán được cấp phép"; "chọn trọng tâm theo loại chênh lệch 'tiền ở bên thứ ba' thì hẹp hơn". Không dùng điểm MVP 2 làm lý do.
2. Giữ C\* làm lõi nhưng sửa theo phản biện 1–4 (gọi là C\*\*), rồi đưa bảng điểm mới và phân tích độ nhạy (mục 3) vào BRD.
3. Viết 1–2 câu trong BRD giải thích vì sao lựa chọn khác với khuyến nghị của 3 file nghiên cứu.

---

## 3. Bảng chấm điểm của bên phản biện

Dùng đúng 5 tiêu chí và trọng số của bên đề xuất. Điểm từ 1 (thấp) đến 5 (cao).

| Ứng viên | Nỗi đau (25%) | Bằng chứng (20%) | Khớp demo (20%) | VPBank (20%) | MVP (15%) | **Tổng (phản biện)** | Tổng (đề xuất) | Knock-out |
|---|---|---|---|---|---|---|---|---|
| A. Hộ KD bán tại quầy | 2 | 4 | 1 | 5 | 4 | **3,10** | 2,90 | Loại (không phủ 2 cửa hàng demo) |
| B. SME đa kênh online, không trọng tâm COD | 4 | 4 | 2 | 2 | 3 | **3,05** | 3,25 | Không đạt (MCH-018 không bán trên sàn) |
| C. Shop online có COD (nguyên văn) | 4 | 2 | 3 | 3 | 4 | **3,20** | 4,05 | Hiểu thế nào cũng được, giám khảo sẽ thấy là mơ hồ |
| **C\*. Bản hiện tại của bên đề xuất** | 4 | 3 | 4 | 3 | 4 | **3,60** | 4,45 | Đạt |
| D. Omnichannel ≥3 kênh (nguyên văn) | 4 | 4 | 2 | 5 | 2 | **3,50** | 3,55 | Không đạt |
| **D sửa lại** (≥3 kênh thu tiền, bỏ chữ "nhỏ", tách phạm vi khỏi độ sâu) | 4 | 4 | 4 | 5 | 3 | **4,05** | 3,95 | Đạt |
| E. F&B đa kênh | 4 | 3 | 1 | 3 | 4 | **3,00** | 3,20 | Loại |
| **C\*\*. C\* sau khi sửa đủ 5 phản biện** | 4 | 4 | 5 | 4 | 4 | **4,20** | – | Đạt |

Cách tính, ví dụ C\* bản hiện tại: 4×0,25 + 3×0,20 + 4×0,20 + 3×0,20 + 4×0,15 = 1,00 + 0,60 + 0,80 + 0,60 + 0,60 = **3,60**.

**Lý do những điểm khác với bên đề xuất:**
- **C\* – Nỗi đau 4 (đề xuất cho 5):** tính theo giá trị, COD chỉ chiếm khoảng 16% TMĐT và đang giảm [W2]. Các vụ chiếm dụng tiền COD là vụ lẻ, phần lớn đã cũ [02 #17, #18]. Nỗi đau ở sàn rất mạnh, nhưng sàn chỉ là kênh phụ của C\*.
- **C\* – Bằng chứng 3 (đề xuất cho 4):** bị cộng hai lần phần bằng chứng về sàn; số liệu COD mâu thuẫn nhau; TAM dựa trên 25% và 35% (phản biện 2).
- **C\* – Khớp demo 4 (đề xuất cho 5):** hộ dùng cho tình huống 4 không thuộc phân khúc theo đúng định nghĩa (phản biện 3).
- **C\* – VPBank 3 (đề xuất cho 4):** xem phản biện 1.
- **A – VPBank 5:** kênh tại quầy là nơi VPBank là bên chấp nhận thanh toán; hộ kinh doanh là trọng tâm chiến lược của VPBank [W4], [03 #11]. A vẫn bị loại vì không phủ cửa hàng demo.
- **B – VPBank 2:** tiền sàn đi qua ví sàn; đề bài nói ngân hàng chỉ giúp chuẩn bị bằng chứng.
- **D sửa – Bằng chứng 4 và MVP 3:** xem phản biện 5. Khớp demo chỉ được 4 vì MCH-018 phải hiểu theo "kênh thu tiền" (quầy, web, COD) mới đạt "3 kênh". Giám khảo có thể thấy cách hiểu này hơi gượng.
- **C\*\* – Bằng chứng 4, Khớp demo 5, VPBank 4:** chỉ đạt được khi bên đề xuất làm đủ phần sửa của phản biện 1–4.

**Áp luật hòa của bên đề xuất (chênh dưới 0,3 điểm thì chọn phạm vi hẹp hơn):**
- C\* bản hiện tại (3,60) so với D sửa (4,05): chênh 0,45, **D sửa thắng**.
- C\*\* (4,20) so với D sửa (4,05): chênh 0,15, tính là hòa. Chọn phạm vi hẹp hơn, tức **C\*\***.
- **Độ nhạy:**
  - Nếu phần sửa về VPBank không thuyết phục (VPBank vẫn 3), C\*\* còn 4,00. Vẫn hòa với D sửa, và C\*\* vẫn được chọn.
  - Nếu không sửa phản biện 2–4 (Bằng chứng vẫn 3, Khớp demo vẫn 4), C\*\* chỉ còn khoảng 3,60–3,80, và **D sửa thắng**.
  - **Kết luận: phải sửa phản biện 2, 3 và 4. Đây không phải việc tùy chọn.**

---

## 4. Nguồn web mới của bên phản biện (truy cập 11/12/2026)

| Mã | Nhận định | Con số | Nguồn | Ngày xuất bản | URL | Trích dẫn | Độ tin cậy |
|---|---|---|---|---|---|---|---|
| W1 | Bộ Tài chính (trả lời cử tri TP.HCM): chỉ khoảng 20% hộ kinh doanh có doanh thu trên 1 tỷ đồng | 80% / 20% (dữ liệu kê khai 6 tháng đầu 2026) | Doanh nghiệp Hội nhập | 30/07/2026 | https://doanhnghiephoinhap.vn/tang-nguong-len-1-ty-dong-80-ho-kinh-doanh-chinh-thuc-khong-phai-nop-thue-144740.html | "chỉ có khoảng 20% hộ kinh doanh đạt mức doanh thu trên 1 tỷ đồng/năm phải thực hiện kê khai và nộp thuế" | [1 NGUỒN]. Trích dẫn lấy qua công cụ đọc tự động, cần mở lại trang để đối chiếu. Bài không ghi mẫu số là tổng số hộ hay số hộ đã kê khai |
| W2 | Worldpay (Báo cáo Thanh toán toàn cầu 2026): COD chiếm 16% giá trị TMĐT năm 2025, giảm còn 12% năm 2030. Tiền mặt chiếm 33% giá trị giao dịch tại quầy năm 2025 | 16% → 12%; 33% → 26% | CafeF đăng lại Thời báo Ngân hàng | 25/11/2026 | https://cafef.vn/vi-dien-tu-tang-toc-trong-cuoc-dua-thanh-toan-ban-le-188261125070951151.chn | "thanh toán khi nhận hàng (COD) cũng được dự báo giảm tỷ trọng từ 16% năm 2025 xuống 12% vào năm 2030" | Nguồn thứ cấp dẫn Worldpay. Trang hướng dẫn của Antom và blog của Xendit cũng ghi 16% (chỉ thấy qua kết quả tìm kiếm, [CHƯA XÁC MINH]) |
| W3 | Cục trưởng Cục TMĐT và Kinh tế số: 77,5% người tiêu dùng TMĐT chọn trả tiền mặt khi nhận hàng | 77,5% | VietnamBiz (đăng lại từ Doanh Nghiệp & Kinh Doanh) | 15/06/2025 | https://vietnambiz.vn/nghich-ly-tmdt-viet-nam-775-nguoi-tieu-dung-van-chon-thanh-toan-bang-tien-mat-khi-nhan-hang-2025615192910833.htm | "có tới 77,5% người tiêu dùng trong TMĐT Việt Nam lựa chọn phương thức thanh toán tiền mặt" | [1 NGUỒN]. Bài không nêu khảo sát gốc. Đây là tỷ lệ người chọn, không phải tỷ trọng giá trị |
| W4 | VPBank ký hợp tác với Cục Thuế, làm giải pháp "all-in-one" cho hộ kinh doanh | Hơn 5,4 triệu hộ; ký ngày 06/03/2026 | Tạp chí Luật sư Việt Nam (lsvn.vn) | 09/03/2026 | https://lsvn.vn/vpbank-hop-tac-cuc-thue-ho-tro-5-4-trieu-ho-kinh-doanh-bang-giai-phap-so-all-in-one-a170179.html | "VPBank phát triển bộ giải pháp số 'all-in-one' hỗ trợ toàn diện cho hơn 5,4 triệu hộ kinh doanh"; "Ghi nhận doanh thu và dòng tiền minh bạch qua tài khoản" | [1 NGUỒN]. VnExpress có bài cùng chủ đề (chỉ thấy tiêu đề trong kết quả tìm kiếm) |
| W5 | Khi người nhận quét QR thanh toán đơn COD, tiền về hãng vận chuyển chứ không về người bán | – | VnExpress (bài về BEST Express) | 01/12/2023 | https://vnexpress.net/cach-best-dam-bao-tien-thu-ho-don-hang-cod-4683377.html | "tiền thu hộ đơn COD được chuyển thẳng về bộ phận tài chính của BEST" | [1 NGUỒN] [CŨ] |
| W6 | Hợp tác COD của VPBank là phục vụ hãng vận chuyển: tài xế nộp tiền mặt qua máy CDM | 49 điểm CDM | Blog Ship60 | 22/04/2022 | https://ship60.com/cong-nghe-hoa-qua-trinh-thanh-toan-cod-tiet-kiem-xang-xe-cho-tai-xe/ | "Nộp tiền COD tại các máy CDM VPBank vào tài khoản" | [NCC] [CŨ]. Chưa rõ mô hình còn hoạt động hay không |

---

## 5. Bên phản biện đã tự kiểm tra trên dữ liệu (KHÔNG phải bằng chứng thị trường)

Các số dưới đây chỉ dùng để kiểm tra tính nhất quán giữa phân khúc và phần demo.

| Kiểm tra | Kết quả [DỮ LIỆU] |
|---|---|
| Số bên nhận tiền không phải tiền mặt của mỗi cửa hàng | Thấp nhất là 6, và cả 40/40 cửa hàng đều đạt "≥3 bên trung gian" |
| Cửa hàng có COD | 22 cửa hàng: 19 công ty (12 nhỏ, 7 vừa) và 3 hộ (MCH-021, MCH-030, MCH-034). Khớp với số của bên đề xuất |
| Cửa hàng có kênh WEB | 23. Chỉ MCH-010 có WEB mà không có COD |
| Hộ kinh doanh trong dữ liệu | Cả 16 hộ có `vat_registered = 0` và hóa đơn điện tử ở trạng thái `not_required` ở mọi đơn. MCH-030: 60/60 đơn |
| Hộ bán từ 3 kênh trở lên | 6 hộ: MCH-008, 010, 021, 022, 030, 034 |
| Ngân hàng nhận tiền của 2 cửa hàng demo | MCH-018: TPBank. MCH-011: Vietcombank |
| ORD-01646 (MCH-030) | COD qua J&T 2.532.000đ, phí hãng 48.980đ, hạn nộp dự kiến 11/11/2026, trạng thái "pending" → cần đòi 2.483.020đ, trên ngưỡng 1 triệu |
| ORD-02191 (MCH-030) | COD qua J&T, hạn dự kiến 03/12/2026, sau ngày chốt → còn trong hạn, ghi "chờ" |
| Ứng viên dự phòng cho hộ | ORD-00358 (MCH-034, GHN, 549.000đ, hạn 23/09/2026, "pending"): COD quá hạn của hộ, dưới 1 triệu nên chỉ cần 1 người duyệt |

---

## 6. Những điểm bên đề xuất làm tốt, nên giữ

- Dùng 3 đơn bắt buộc và 2 cửa hàng demo làm điều kiện loại trực tiếp là đúng, và đã kiểm tra trên dữ liệu thật.
- Gắn nhãn nguồn rõ ràng; tự liệt kê điểm yếu (mục 10); có luật hòa và phân tích độ nhạy.
- Xếp nhóm "tiền của khách" lên ưu tiên số 1, và tách bạch "chờ" với "mất tiền".
- Ý tưởng "không phải khoản trừ nào cũng là mất tiền" của ORD-00418 cho thấy AI làm được việc thật, không chỉ tra dữ liệu. Nên giữ ý này làm phần phụ của tình huống 4.
