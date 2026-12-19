# Đánh giá khách quan bộ tài liệu DOSANA (16/12/2026)

Tài liệu ghi kết quả đánh giá độc lập bộ tài liệu so với đề bài và phần phân loại xử lý của trưởng nhóm.

| Mục | Nội dung |
|---|---|
| Người đánh giá | Mô hình DeepSeek V4.1 Flash, chế độ chỉ đọc, không tham gia viết BRD |
| Phạm vi đọc | `docs/de-bai/DE_BAI_V2_tieng_viet.md`, `docs/brd/BRD_DOSANA_v1.1.md`, `docs/overview/02_chuc_nang_scope_uu_tien.md`, `docs/overview/03_theo_doi_san_pham_nop.md`, `docs/shared/00_quy_uoc_va_danh_muc.md` |
| Ngoài phạm vi đọc | Đặc tả 7 module, wireframe, mã nguồn, slide, video |
| Ghi chú | Hai mô hình cố vấn dự kiến (Codex, Gemini Neon) không khả dụng trên máy; Gemini Hydrogen bị chặn quyền đọc file |

## A. Phân loại của trưởng nhóm

Trạng thái 17/12/2026: các mục 1–9 đã sửa trong BRD v1.1 (mục 0.2, dòng 26–34) và đặc tả module M2, M3, M6, N; quyết định áp dụng ghi tại `docs/shared/00_quy_uoc_va_danh_muc.md` mục 16 (D-12, D-15 đến D-21). Mục 10–14 thuộc nhóm phát triển, nhóm sản phẩm hoặc chủ dự án.

| # | Nhận định | Kết luận | Xử lý | Bên làm |
|---|---|---|---|---|
| 1 | Vòng đời hồ sơ chỉ phủ tiền vào; "còn thiếu" không áp dụng được cho hoàn tiền (DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED) và lỗi sổ (QT-04) | Chấp nhận, mức cao | Định nghĩa "còn thiếu" theo ba hướng dòng tiền: thu về, hoàn trả, chỉnh sổ; điều kiện đóng và chứng từ C4 cho từng hướng (BR-16, 10.8, M3) | Tài liệu |
| 2 | Đồng ý mới có một mục đích; đề bài 6.4 nêu riêng mục đích tín dụng | Chấp nhận, mức cao | Thêm mục đích "dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác", mặc định tắt, ghi nhận trong luồng (BR-29, F-10, SC-6) | Tài liệu |
| 3 | ORD-00373: 922.807đ và 931.000đ trông như mâu thuẫn | Chấp nhận | Ghi chú phí cổng 8.193đ không được hoàn ngay tại BRD 8.4 (quyết định D-12) | Tài liệu |
| 4 | Công thức 10.1 thiếu `payment_fee_bps`, giờ chốt COD, quy tắc không có ngày dự kiến; lý do dung sai P-06 | Chấp nhận | Bổ sung theo `reconciliation-rules.md` của Ban tổ chức | Tài liệu |
| 5 | Lập trường về cửa hàng một tài khoản chưa nhất quán (3.1, 10.5, 8.4, GA-07) | Chấp nhận | Chốt: cửa hàng một tài khoản dùng được hành động một cấp; hành động cần hai cấp dừng ở "Chờ duyệt cấp 2" theo đề bài 6.4; tình huống 4 minh họa giới hạn này | Tài liệu |
| 6 | Giá trị của AI chưa rõ ngoài diễn đạt lại | Chấp nhận | Thêm ví dụ ca mơ hồ (TRANSFER_UNMATCHED hai ứng viên): AI xếp hạng giả thuyết kèm bằng chứng, luật tính độ tin cậy, người quyết định; câu kiến trúc "AI trả văn bản, Backend kiểm và lưu nháp" | Tài liệu |
| 7 | P0 nhưng MoSCoW Should (F-21, BR-06); CASH_DRAWER_SHORT trong "22 mã" | Chấp nhận | P0 tương ứng Must; CASH_DRAWER_SHORT chỉ hiển thị, không mở hồ sơ trong MVP; nêu 6 mã trọng tâm có luồng đầy đủ | Tài liệu |
| 8 | Thiếu vai trò ngân hàng xử lý tranh chấp thẻ | Chấp nhận một phần | Ghi là bên ngoài hệ thống, giả lập trong MVP; không thêm vai trò mới | Tài liệu |
| 9 | 6.3 với sàn bị hiểu là né yêu cầu | Chấp nhận | Vẫn hiện dịch vụ VPBank gần nhất cho kênh web của cửa hàng, kèm câu giới hạn với dòng tiền sàn | Tài liệu |
| 10 | Khuyến nghị kênh MCH-018, MCH-011 mới định tính (11.4) | Chấp nhận | Cần số liệu chạy từ mã nguồn rồi đưa vào BRD và slide | Nhóm phát triển |
| 11 | Mô hình tài chính NPV âm cả ba kịch bản; chưa tính thu nhập phí thanh toán (KPI-17) | Chấp nhận, cần nhóm quyết định | Tách chi phí pilot, thêm thu nhập phí, nêu điều kiện dương | Nhóm sản phẩm |
| 12 | Phạm vi P1 làm loãng thời gian P0 | Chấp nhận | Khuyến nghị đóng băng P1 cho tới khi P0 chạy; tài liệu P1 giữ nguyên | Nhóm phát triển |
| 13 | BRD phải nộp dạng .docx | Chấp nhận, cần chủ dự án quyết định | Đề bài mục 8 yêu cầu .docx; quy ước hiện tại chỉ dùng .md | Chủ dự án |
| 14 | Thiếu slide, mã nguồn, README Testing, video, API một trang | Chấp nhận | Theo dõi tại `docs/overview/03_theo_doi_san_pham_nop.md` | Nhóm |

## B. Bản đánh giá gốc

**Trọng tâm có đặt sai không?** Có, một phần. Mục tiêu là vào Top 4, nhưng 5 tệp được cung cấp chỉ cho thấy BRD và 3 tài liệu dẫn xuất; không có mã nguồn, slide, README, video hay wireframe để kiểm. Theo đề bài, BRD chỉ là 1 trong 11 sản phẩm; 25% điểm là chất lượng MVP, 20% là tài liệu kỹ thuật và trình bày. Đánh giá BRD là điều kiện cần nhưng không đủ để kết luận Top 4, và việc tiếp tục "sửa BRD trước khi đóng băng" có thể đang tiêu thời gian của P0. Bản đánh giá dưới đây vẫn soi BRD nghiêm khắc, nhưng phải đọc cùng thực tế: 4 sản phẩm chưa có (1, 9, 10, 11), 3 sản phẩm dở/thiếu bằng chứng (2, 7, 8), P0 còn 2 ngày.

---

## 1. Kết luận tổng quát và mức sẵn sàng nộp

- **Chất lượng nội dung BRD: 7/10.** Bao phủ rất tốt 6.2, 6.3, 6.4 và 7; truy vết BR–UC–US–SC–KPI dày; tách bạch nghiên cứu thị trường, dữ liệu và giả định (mục 2.2, 3.4, Phụ lục A, GA-01…GA-22); các chốt kỹ thuật như không đòi IN_TRANSIT, không tự đóng hồ sơ, AI không ghi đều nhất quán.
- **Mức sẵn sàng nộp: 3,5/10. Mức sẵn sàng Top 4: 2,5/10** nếu thực trạng đúng như `03_theo_doi_san_pham_nop.md`. Lý do: BRD chưa có `.docx`; slide, mã nguồn, commit hash, README có mục Testing và video chưa tồn tại; API mới theo module, chưa có bản một trang; Prompt chưa đối chiếu mã nguồn; P0 phải chạy xong 18/12, tức chỉ còn 2 ngày.
- BRD hiện là một tài liệu rất dài (1.394 dòng, 34 BR, 18 UC, 15 US, 7 hình). Nội dung tốt nhưng **chi phí đọc cao**; nếu để nguyên trong `.docx`, giám khảo khó thấy ngay các mục bắt buộc của 8.1. Đây là rủi ro "trình bày", không phải thiếu nội dung.

## 2. Đối chiếu yêu cầu bắt buộc

| Mục đề bài | Trạng thái | Bằng chứng | Việc cần làm |
|---|---|---|---|
| 6.2 Analyze | Đạt | BR-01, BR-02, F-03, SC-1, mục 9.7, BR-04 | Chốt công thức hiển thị cho "phí hiệu dụng", "tỷ lệ khớp", "open exposure"; kiểm tổng bản đồ tiền = trong hạn + quá hạn |
| 6.2 Forecast | **Yếu** | BR-07, BR-08, 10.1, ví dụ 10.1, 8.4 | 10.1 chưa nêu `payment_fee_bps` của sàn, chưa nêu giờ chốt cho COD, chưa nêu quy tắc "không có ngày khi không capture/không xác nhận COD"; phải chứng minh 50/50 practice_set |
| 6.2 Evaluate | Đạt | BR-11, 9.1–9.4, 10.3, 10.4 | Bổ sung điều kiện bằng chứng cho từng mã nguyên nhân; chốt ca mơ hồ và mã thứ 22 |
| 6.2 Recommend từng ngoại lệ | Đạt | BR-14, BR-15, 10.4, QT-01…05 | Làm rõ đường duyệt cho lỗi sổ nội bộ; bổ sung vai trò ngân hàng xử lý chargeback |
| 6.2 Recommend kênh | **Yếu** | BR-23, 11.1, P-13, P-14 | 11.4 chỉ mô tả định tính; cần đầu ra tính sẵn cho MCH-018, MCH-011 và biện luận trọng số |
| 6.3 Phương án VPBank | Đạt, có rủi ro diễn giải | BR-24, BR-25, P-11, 11.3, S-20, GA-06 | Với sàn, vẫn hiển thị dịch vụ VPBank gần nhất cho kênh khác và câu "không có dịch vụ thay thế trực tiếp"; nêu rõ nguồn, ngày hiệu lực, VAT |
| 6.4 Không thực thi | Đạt | BR-20, luật cứng 1, 9.5 | Có test 403 cho tài khoản dịch vụ AI trong README |
| 6.4 Người duyệt có tên, hai cấp | Đạt | BR-21, 10.5.4, luật cứng 2–3 | Ghi rõ hồ sơ 1 cấp: người duyệt cũng là người gửi; hồ sơ 2 cấp phải hai tài khoản |
| 6.4 Dấu vết kiểm toán | Đạt | BR-22, 10.6, F-09, SC-14 | Đưa ảnh SC-14 và một bản ghi thật vào slide/README |
| 6.4 Đồng ý | **Đạt một phần** | BR-29, UC-11, SC-6, F-10 | Chỉ thấy mục đích "chia sẻ với VPBank"; chưa tách mục đích "dùng doanh thu xác minh cho tín dụng" và điểm ghi nhận trong luồng |
| 6.4 Che dữ liệu, tách cửa hàng | Đạt | BR-30, BR-33, US-12 | Cần kết quả quét prompt/log/video thực tế; chính sách lưu dữ liệu của nhà cung cấp AI |
| 7 Bốn tình huống | Đạt 3/4 | 8.4, US-02/04/05/06/07/09 | Tình huống 4 (ORD-01646) là hộ ngoài phân khúc, cùng mã COD_NOT_REMITTED; điểm khác biệt chỉ là tắc phê duyệt |
| 7 Góc nhìn merchant, kênh MCH-018/011 | **Yếu** | 11.4 | 11.4 tự nhận là "dự kiến"; cần kết quả chạy cụ thể, gồm so sánh VPBank |
| 8.1 Nội dung BRD | Đạt nội dung | Mục 2–7, 10.1–10.2, 10.3, 12, 13 | Thiếu định dạng `.docx`; bổ sung mục lục, đánh số trang, hình nhúng |
| 8.2 Chỉ số tài chính | Có nhưng **yếu** | PL-B, mục 13, GA-03 | NPV âm cả ba kịch bản; xem mục 4 và 6 |
| 8 Sản phẩm 2 (BRD) | **Thiếu .docx** | Tệp chỉ có `.md`; quy ước nội bộ còn ghi "không xuất .docx" | Xuất `.docx` ngay; bỏ quy ước trái đề |
| 8 Sản phẩm 1, 7, 9, 10, 11 | **Thiếu/dở** | `03_theo_doi_san_pham_nop.md` | Slide, API một trang, code + commit, README Testing, video |

## 3. Điểm lệch hướng hoặc phình phạm vi

- **P1 đang là gánh nặng không cần thiết.** F-12 (hai mốc T2/T3), F-13 (CS1–CS5), F-14 (gửi VPBank), F-22 (RM), F-23 (lịch tiền về), F-21 (báo cáo kỳ), SC-12, SC-13, UC-14/17/18 đều là bổ sung. Mục 6.5 có thứ tự cắt nhưng chưa kích hoạt. Từ 16/12, nên **đóng băng P1 ở mức 0** cho đến khi P0 chạy; đừng làm SC-12/SC-13.
- **RBAC và ma trận hai tầng là yêu cầu của mentor và 6.4, nên giữ**, nhưng đang bị kéo thành hệ thống cấu hình đầy đủ: 5 quyền, 3 lớp, 6 bảng C1–C6, 5 luật cứng, phiên bản ma trận, màn hình quản trị. P0 chỉ cần bộ mẫu đọc từ cấu hình; phần admin là P1.
- **22 mã nguyên nhân** được gán ở P0 (F-02b) trong khi phạm vi điều tra sâu chỉ 6 mã (3.3). Cần định nghĩa rõ: 6 mã trọng tâm có luồng hành động đầy đủ, 16 mã còn lại chỉ phân loại và hành động mặc định.
- **Phân khúc đang được định nghĩa theo ràng buộc thiết kế, không theo nhu cầu:** 3.1 đòi "ít nhất hai tài khoản có Q3" trong khi dữ liệu có 16/40 hộ kinh doanh và đề bài nêu rõ "Chủ hộ kinh doanh" là người dùng. Hộ một chủ vừa bị loại khỏi phân khúc (3.1, 3.2), vừa được dùng làm tình huống demo 4 (8.4), vừa được nói "chỉ khác cách điền cấu hình" (10.5). Đây là mâu thuẫn định vị, không chỉ là chi tiết.
- **Mô hình tài chính đang tự bác bỏ mình:** CapEx 7,5 tỷ, OpEx cố định 3 tỷ/năm cho tệp 2.500; NPV âm cả ba kịch bản; ngưỡng dương 9.700 SME lại cao hơn kịch bản cao 9.600. Nếu giữ, phải trình bày như một bài toán đầu tư có lộ trình, không phải "lợi ích kỳ vọng". Cũng nên xem lại việc bỏ hoàn toàn thu nhập phí thanh toán (KPI-17) khỏi dòng lợi ích.
- **Không có vai trò người của ngân hàng xử lý tranh chấp thẻ.** Đề bài và Phụ lục C nói ngân hàng là acquirer, tự xử lý tranh chấp; BRD chỉ có RM và Tuân thủ, đều chỉ xem. Nếu để ngoài MVP thì phải nói rõ đây là giả lập.

## 4. Mâu thuẫn và lỗ hổng logic trong BRD

1. **Vòng đời hồ sơ không phủ hoàn tiền và lỗi sổ.** BR-16/10.8 định nghĩa "còn thiếu = số cần thu − số đã về", chuyển "Chờ xác nhận đóng" khi còn thiếu = 0. Nhưng DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED là tiền đi ra; các mã QT-04 (FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED…) không có bên thứ ba trả tiền. Không có bước "gửi" cho lỗi sổ nội bộ, và không có điều kiện chuyển trạng thái dựa trên "giao dịch hoàn đã ghi nhận", dù C4 có nhắc. Phải có vòng đời theo hướng dòng tiền: thu hộ / hoàn trả / chỉnh sổ.
2. **AI soạn nháp nhưng AI không có quyền ghi.** BR-17 nói nháp được lưu; BR-20 nói AI không được gọi API ghi. Cần một câu kiến trúc: AI trả văn bản cho Backend, Backend kiểm rồi lưu nháp; AI không chạm kho dữ liệu.
3. **Công thức 10.1 thiếu biến.** Phụ lục A nêu phí xử lý gồm `percent_bps` và `payment_fee_bps` (với sàn); 10.1 chỉ nói "tỷ lệ phí". Chưa nói COD có áp giờ chốt hay không. P-06 đặt dung sai 0đ nhưng lý do chỉ là "làm tròn đến đồng"; nếu practice_set lệch 1đ do cách làm tròn, mô hình sẽ tạo ngoại lệ giả.
4. **ORD-00373 nhìn như mâu thuẫn số.** 8.4 ghi "giữ thừa 922.807đ" và "đề xuất hoàn 931.000đ". Lời giải thích (phí cổng 8.193đ không được hoàn) chỉ nằm ở D-12 của tài liệu quy ước, không nằm trong BRD. Phải thêm chú thích ngay tại 8.4, nếu không giám khảo sẽ đánh dấu là tự mâu thuẫn.
5. **Một tài khoản vừa được hỗ trợ vừa bị loại.** 10.5 nói cửa hàng một người chỉ khác cách điền cấu hình; 3.1 loại khỏi phân khúc; GA-07 hoãn cách cấp tài khoản thứ hai; 8.4 lại dùng ca này. Chọn một lập trường.
6. **P0 "không cắt" nhưng có mục MoSCoW Should.** F-21 và BR-06 là P0 nhưng Should; F-12 là P1 và Should. Hai hệ ưu tiên chồng nhau gây khó khi giải trình.
7. **"22 mã" và CASH_DRAWER_SHORT.** 10.4 có 22 dòng, dòng cuối ghi "ngoài đối soát sâu, 0 cấp trong MVP"; F-02b lại nhận "gán 22 mã". Cần nói rõ mã này chỉ hiển thị hay không gán.
8. **Đồng ý mới có một mục đích.** BR-29 nói "theo từng mục đích" nhưng chỉ nêu "chia sẻ với VPBank"; yêu cầu 6.4 nêu tín dụng là mục đích riêng. Thiếu mục đích thứ hai và thời điểm bật.
9. **AI có giá trị gì ngoài diễn đạt lại?** 9.5 giao cho AI "ca mơ hồ, xếp hạng giả thuyết", nhưng BR-11 bắt gán mã chỉ bằng bằng chứng, 9.6 lại nói "độ tin cậy do luật tính". Chưa rõ đầu ra giả thuyết được dùng thế nào, có đổi mã không, ai duyệt. Nếu không làm rõ, giám khảo sẽ kết luận AI chỉ tóm tắt.
10. **Mô hình tài chính bỏ KPI-17.** Doanh thu phí thanh toán được nêu ở 11.2 và KPI-17 nhưng không vào lợi ích; lợi ích 1,525 triệu/cửa hàng chủ yếu là spread CASA. Ngoài ra CapEx/OpEx là GA-03 không có báo giá, nhưng lại là biến quyết định toàn bộ kết luận âm.

## 5. Câu hỏi khó giám khảo có thể hỏi

1. **"Cho xem 50/50 practice_set; sai một đơn thì sao?"** BRD chỉ nêu mục tiêu KPI-01, chưa có bằng chứng chạy. Trả lời yếu nếu code chưa có; đây là 25% điểm MVP.
2. **"NPV âm cả ba kịch bản, vì sao VPBank nên đầu tư?"** Câu "trung thực, cần pilot riêng" đúng nhưng không thuyết phục về giá trị kinh doanh. Cần bài toán pilot, phí thanh toán, lộ trình dương.
3. **"AI của bạn có gì hơn một báo cáo tĩnh?"** 9.5 hạn chế AI ở giải thích, soạn nháp, tóm tắt; câu trả lời mạnh nhất là "ca mơ hồ", nhưng BR-11/9.6 chưa chứng minh AI quyết định được gì.
4. **"Hoàn 931.000đ nhưng khách chỉ bị giữ thừa 922.807đ, vì sao?"** Nếu không thấy D-12 ngay trong BRD, câu hỏi này rất khó; phải chữa trước.
5. **"Một khoản hoàn tiền được theo dõi bằng 'còn thiếu' thế nào?"** Chưa có câu trả lời trong 10.8.
6. **"Bạn loại hộ kinh doanh nhưng dữ liệu có 16 hộ và đề bài nêu chủ hộ là người dùng; vì sao?"** 3.4 thừa nhận chưa có khảo sát, GA-10; trả lời sẽ rơi vào "giả thuyết".
7. **"Phân khúc của bạn đòi hai tài khoản Q3 — đây là nhu cầu hay là ràng buộc của giải pháp?"** Rất khó trả lời thuyết phục nếu không tách "hai người duyệt" khỏi "hai tài khoản".
8. **"Với sàn, 6.3 yêu cầu hiển thị dịch vụ VPBank gần nhất; bạn ghi 'không có dịch vụ thay thế'. Có phải bạn né yêu cầu?"** Cần giải thích EcomPay/MerchantQR cho kênh web khác và ghi rõ giới hạn.
9. **"Ai ở VPBank xử lý tranh chấp thẻ?"** BRD không có vai trò này; trả lời "giả lập" là yếu.
10. **"Trong 3–5 phút video, làm sao thể hiện bốn tình huống, hai góc nhìn, VPBank và phân quyền?"** Chưa có kịch bản video; rủi ro bỏ sót 6.2–6.4.
11. **"BRD 1.394 dòng, tìm mục dung sai ở đâu?"** Rủi ro trình bày; cần mục lục và một trang tóm tắt yêu cầu.

## 6. Mười việc ưu tiên trước 23/12

1. **Dừng mở rộng BRD; khóa phạm vi P0 ngay hôm nay.** Đảm bảo P0 chạy được và có commit hash trước 18/12; cắt toàn bộ P1 (đặc biệt SC-12/13, F-13, F-14, F-22). Không có code thì mọi điểm BRD vô nghĩa.
2. **Xuất BRD `.docx`** có mục lục, đánh số trang, hình nhúng, kiểm tra mọi đường dẫn Hình 1–7; bỏ quy ước "không xuất .docx". Đây là hạng mục bị trừ trực tiếp.
3. **Viết README mục Testing và API Specification một trang**, gắn với commit thật: bốn tình huống, hai góc nhìn, ca biên, kết quả test (403, luật cứng, 300.000đ về một phần).
4. **Làm 10 slide, trong đó 1–2 slide tài chính.** Sửa mô hình: tách chi phí pilot khỏi chi phí nền, thêm thu nhập phí thanh toán (KPI-17), giữ ba kịch bản trung thực nhưng chỉ rõ điều kiện dương; không để "âm cả ba" mà không có đường đi.
5. **Quay video 3–5 phút từ đúng commit hash**, kịch bản ưu tiên: ORD-00047, ORD-00373, ORD-02186, ORD-01646, SC-5/SC-10 của MCH-018/011, một lần chặn 403 và một lần AI lỗi vẫn hiện số liệu.
6. **Chữa lỗ hổng vòng đời:** thêm hướng dòng tiền (thu hộ / hoàn trả / chỉnh sổ), điều kiện đóng cho hoàn tiền và lỗi sổ vào BR-16, 10.8, C4.
7. **Chốt công thức Dự báo:** bổ sung `payment_fee_bps`, giờ chốt COD, quy tắc không có ngày; ghi rõ dung sai 0đ là kết quả của tính số nguyên; kiểm 50/50.
8. **Làm rõ giá trị AI:** một ví dụ ca mơ hồ cụ thể (đầu vào, giả thuyết xếp hạng, độ tin cậy do luật tính, đầu ra, người quyết định), và câu "Backend lưu nháp, AI không ghi".
9. **Dọn mâu thuẫn nội bộ:** 922.807đ/931.000đ ngay tại 8.4; một tài khoản Q3; P0/MoSCoW; mã thứ 22; mục đích đồng ý tín dụng; vai trò chargeback phía ngân hàng.
10. **Tập trả lời 11 câu hỏi khó và chuẩn bị phụ lục bằng chứng** (practice_set, KPI test, ảnh SC-14, ảnh che dữ liệu). Nếu thời gian không đủ, thà bỏ P1 và giữ P0 + video + `.docx` còn hơn giữ một BRD dài mà không có sản phẩm chạy.
