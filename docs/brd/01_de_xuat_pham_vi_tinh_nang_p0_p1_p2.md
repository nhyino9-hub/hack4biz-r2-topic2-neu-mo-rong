# DOSANA: Đề xuất phạm vi tính năng P0 / P1 / P2

> **BẢN ĐỀ XUẤT v2 (DRAFT), CHƯA KHÓA.** Dùng để PM, BA và Tech góp ý, chốt tại buổi Freeze Scope **15/12/2026**.
> Người soạn: PM Hải Yến · Cập nhật: 14/12/2026 · Hack4Biz 2026 Vòng 2, Topic 2 (AI Merchant Revenue Assurance Agent)

---

## 1. Mục tiêu và nguyên tắc phân tầng

**Định vị đề xuất:** DOSANA đối soát để bảo vệ doanh thu, rồi dùng dữ liệu đã đối soát để theo dõi và đánh giá sức khỏe dòng tiền cho SME.

**Khách hàng Pilot (đã chốt):** SME bán lẻ hàng hóa có ít nhất 1 kênh online tự vận hành, có tiền về qua COD hoặc sàn trả theo lô, chưa có ERP đối soát chéo kênh, và tách được người lập với người duyệt.

| Tầng | Câu hỏi của chủ shop | Cam kết Vòng 2 |
|---|---|---|
| **P0** | Tiền của tôi có về đủ và đúng không? | Bắt buộc, không cắt. Mục tiêu xong hết 18/12 |
| **P1** | Dòng tiền của tôi đang khỏe hay có vấn đề? | Làm bản MVP, 19–20/12 |
| **P2** | Tôi cải thiện dòng tiền bằng cách nào? | Không code. **Chỉ đưa vào BRD & Slide tầm nhìn đầu tư** |
| **Future Scope** | Làm sao kết nối và vận hành liên tục? | Không code. **Chỉ đưa vào BRD & Slide tầm nhìn đầu tư** |

**Nguyên tắc chung: Luật tính toán, AI giải thích, con người phê duyệt.**

- Mọi phép tính tiền, trạng thái, mức ưu tiên, chỉ số và phân quyền chạy bằng luật cố định. AI không cộng trừ.
- Không gắn cứng kết quả theo mã đơn. Ngưỡng duyệt, thời hạn trả tiền, biểu phí và ngưỡng xếp hạng để trong cấu hình, dễ sửa khi có Change Request ở Chung kết.
- Ưu tiên số 1 luôn là **tiền thu thừa của khách**.
- Đơn đang trong hạn trả tiền (IN_TRANSIT) **không phải** tiền mất.
- Bộ dữ liệu BTC (2.400 đơn / 40 shop) chỉ dùng để chạy, kiểm thử và demo. Không dùng làm số liệu thị trường hay lý do chọn phân khúc.
- AI chỉ được gọi khi cần giải thích, soạn nháp hoặc tư vấn. Không đưa cả bảng giao dịch vào AI.

**Mốc kiểm soát đề xuất**

| Thời điểm | Việc phải xong |
|---|---|
| Chiều 15/12 | Khóa phạm vi và thống nhất định dạng dữ liệu trao đổi giữa Frontend, Backend, AI |
| 17/12 | Luồng AI đầu tiên được đẩy lên GitHub và gọi được từ Backend |
| Hết 18/12 | P0 chạy bằng dữ liệu thật từ Backend |
| Sáng 19/12 | Kiểm tra P0. Nếu chưa ổn, thu gọn P1 theo Mục 3 và dồn người cho P0 |
| 21–22/12 | UAT, khóa code, quay video |
| 23/12 | Nộp bài |

---

## 2. Danh sách tính năng

Hiện trạng Backend theo rà soát kho GitHub ngày 13/12: mới xong Stage 1 (đối soát và API đọc dữ liệu), **chưa có Write APIs** (API ghi: duyệt, nhật ký, đồng ý, đăng nhập tách shop).

| Mã | Tầng | Tên tính năng | Người dùng làm gì → Nhận được gì | Luật cứng vs AI/RAG | Hiện trạng code team | Mức độ làm ở Round 2 |
|---|---|---|---|---|---|---|
| F-01 | P0 | Nạp và kiểm tra dữ liệu | Nạp file CSV mẫu → biết dòng lỗi, dòng trùng; nạp lại không cộng đúp | Luật 100% | Backend **đã có** chống trùng khi chạy lại (đã có test). Frontend chưa có màn tải file | Sơn làm màn tải file, 1 định dạng mẫu; Thịnh xác nhận API nhận file. Thịnh chốt định dạng file mẫu và quy tắc xử lý dòng lỗi, thiếu, trùng |
| F-02 | P0 | Đối soát doanh thu | Chạy đối soát → biết phải nhận, đã nhận, chênh lệch, đang về | Luật 100% | **Đã xong:** 15 bộ test, pass 2.400 đơn / 40 shop và 4 ca demo | Giữ nguyên, nối API |
| F-03 | P0 | Dashboard và danh sách việc cần làm | Mở trang → thấy việc ưu tiên, lọc theo trạng thái, kênh | Luật 100% | Đã có khung web, đang dùng dữ liệu giả lập | Nối API thật |
| F-04 | P0 | Chi tiết đơn và hồ sơ xử lý | Mở đơn → thấy bằng chứng, nguyên nhân, trạng thái hồ sơ | Luật 100%. Đơn đang trong hạn bị khóa nút khiếu nại | Đã có khung màn hình, chưa nối API | Làm đủ |
| F-05 | P0 | AI giải thích và soạn nháp | Bấm hỏi → được giải thích và có nháp khiếu nại, hoàn tiền hoặc chỉnh sổ | Luật đưa số và hành động được phép. AI viết lời | **Chưa có code** | Làm đủ. AI lỗi thì vẫn hiện số liệu |
| F-06 | P0 | **Mục 6.3: VPBank Alternative** | Xem gợi ý → **luôn** có dịch vụ VPBank gần nhất: MerchantQR, POS/SmartPOS, SoftPOS hoặc EcomPay | Luật chọn dịch vụ và tính phí. RAG trích tài liệu, AI giải thích | **Chưa có.** Nguồn biểu phí đã kiểm chứng ghi tại `04_kiem_chung.md` | Bắt buộc. Nạp biểu phí VPBank hiệu lực **01/08/2026** đó vào RAG. **Cần kiểm lại với COD và sàn** (xem Mục 2.1 điểm 2) |
| F-07 | P0 | 6.4 Lớp 1: AI chỉ đề xuất (quy tắc ràng buộc cho mọi tính năng) | Người dùng quyết định → AI không tự hoàn tiền, sửa sổ hay gửi khiếu nại | Backend không cấp cho AI quyền thực hiện | Chưa có luồng AI và Write APIs | Bắt buộc; Write APIs không cho AI gọi |
| F-08 | P0 | 6.4 Lớp 2: Duyệt 1–2 cấp | Gửi duyệt → đơn trên 1.000.000đ **hoặc** có sửa sổ cần 2 người khác tên duyệt; còn lại 1 cấp | Backend chặn tự duyệt và chặn một người duyệt 2 lần | Có form duyệt trên 1 triệu ở web | **Backend cần làm Write APIs (15–18/12)** |
| F-09 | P0 | 6.4 Lớp 3: Nhật ký kiểm toán | Xem lịch sử → biết ai làm gì, lúc nào | Chỉ ghi thêm, không sửa, không xóa | Có màn hình web. **Backend cần làm Write APIs (15–18/12)** | Bắt buộc |
| F-10 | P0 | 6.4 Lớp 4: **Consent Gate** | Bật hoặc tắt đồng ý theo từng mục đích → chỉ chia sẻ khi đang bật | Mặc định tắt, thu hồi được, Backend chặn khi tắt | Có màn hình web. **Backend cần làm Write APIs (15–18/12)** | Bắt buộc |
| F-11 | P0 | 6.4 Lớp 5: Che thông tin người mua, tách dữ liệu shop | Shop chỉ thấy dữ liệu của mình; thông tin cá nhân người mua được che 100% | Luật ở Backend, theo Luật BVDLCN 91/2025/QH15 | **Đã có** lớp che PII. Đăng nhập tách shop: **Backend cần làm Write APIs (15–18/12)** | Bắt buộc |
| F-21 | P0 (**bổ sung, chờ chốt**) | Báo cáo đối soát theo kỳ | Chọn kỳ → xem báo cáo gồm tổng quan, vấn đề còn tồn, việc đã xử lý | Luật tổng hợp số liệu. AI viết tóm tắt 3 ý | Chưa có | Đề xuất làm vì mentor yêu cầu (MoM 13/12, "AI Report Generation"). Dùng lại luồng AI số 1 nên công nhỏ |
| F-12 | P1 | Theo dõi dòng tiền liên tục | Chọn mốc ngày hoặc nạp sao kê mới → trạng thái tự cập nhật, có cảnh báo | Luật 100%. AI chỉ giải thích khi được hỏi | Chưa có | MVP, mô phỏng. Làm mốc T2 và T3 trước; nạp sao kê bổ sung là phần cắt đầu tiên |
| F-13 | P1 | Sức khỏe Dòng tiền | Mở tab → thấy 5 nhóm chỉ số (CS1–CS5) và mức xếp hạng | Luật tính và xếp hạng. AI tóm tắt | Chưa có | MVP |
| F-14 | P1 | Bản tóm tắt gửi VPBank | Bật đồng ý → xem trước và gửi báo cáo | Luật kiểm soát nội dung và Consent | Chưa có | MVP, **mô phỏng việc gửi** |
| F-23 | P1 (**bổ sung, chờ đề bài**) | Lịch tiền về dự kiến (dự báo đơn giản) | Mở trang → thấy các khoản dự kiến về theo ngày hoặc tuần → chủ động ngân sách ngắn hạn | Luật 100%: ngày đặt hoặc giao cộng hạn nhà cung cấp theo ngày làm việc. AI không tham gia | Chưa có. Dùng lại cách tính hạn tiền về đã có ở F-02 | MVP nhỏ. Làm nếu đề bài bắt buộc "Dự báo"; nếu không thì chỉ giữ F-15 ở P2 |
| F-22 | P2 (cần chốt) | Góc nhìn RM VPBank | RM xem số liệu đã xác minh của các shop mình phụ trách → tư vấn kênh thu | Luật phân quyền theo shop phụ trách | Chưa có | Chỉ đưa vào BRD & Slide tầm nhìn đầu tư. Nâng lên nếu đề bài yêu cầu |
| F-15 | P2 | Dự báo tiền về nhiều kỳ | Xem lịch tiền dự kiến → chủ động ngân sách | Luật tính, AI giải thích | Không làm | Chỉ đưa vào BRD & Slide tầm nhìn đầu tư. Bản đơn giản cho ngắn hạn xem F-23 |
| F-16 | P2 | Tối ưu kênh thanh toán | So sánh các kênh → chọn cách thu tiền phù hợp | Luật tính, RAG tư vấn | Không làm | Chỉ đưa vào BRD & Slide tầm nhìn đầu tư |
| F-17 | P2 | Đo hiệu quả thu hồi | Xem báo cáo → biết đã thu về, hoàn trả được bao nhiêu | Luật tính, AI tóm tắt nguyên nhân | Không làm | Chỉ đưa vào BRD & Slide tầm nhìn đầu tư |
| F-18 | P2 | Kết nối nhu cầu với VPBank | Chủ shop gửi nhu cầu tư vấn → chuyên viên VPBank liên hệ (gồm hướng vay vốn, thấu chi mà mentor nêu) | Luật kiểm Consent, AI hỗ trợ soạn hồ sơ | Không làm | Chỉ đưa vào BRD & Slide tầm nhìn đầu tư. Không đề xuất số tiền vay, không chấm điểm tín dụng |
| F-19 | Future | Kết nối API 24/7, ERP, kế toán | Không cần nạp file thủ công | Luật đồng bộ | Không làm | Chỉ đưa vào BRD & Slide tầm nhìn đầu tư |
| F-20 | Future | Mở rộng hộ kinh doanh, F&B | Thêm nhóm khách hàng được phục vụ | Bộ luật riêng theo mô hình | Không làm | Chỉ đưa vào BRD & Slide tầm nhìn đầu tư |

**Quy tắc riêng cho Mục 6.3**

- Không lấy phí trong dữ liệu sandbox gán cho VPBank.
- Phí hoặc thời gian tiền về chưa công khai (ví dụ SLA tiền về, phí ví/QR của EcomPay) ghi rõ **"Cần VPBank xác nhận"**.
- Chỉ nói "tiết kiệm phí" khi đủ biểu phí và điều kiện để so sánh.
- Không tự đăng ký dịch vụ, không tự chuyển thông tin cho ngân hàng.
- RAG chỉ tra tài liệu còn hiệu lực, trả lời kèm nguồn; không tìm thấy nguồn thì nói chưa có thông tin, không đoán.

### 2.1 Các điểm cần làm rõ thêm (bổ sung 14/12, sau họp mentor 13/12)

Đây là các chỗ chưa khớp giữa bản đề xuất, dàn ý BRD (`00_dan_y_BRD.md`) và MoM 13/12. Cột "Đề xuất tạm" chỉ là gợi ý để họp 15/12 có cái để chốt.

| # | Chủ đề | Vấn đề | Đề xuất tạm | Người chốt |
|---|---|---|---|---|
| 1 | **"Dự báo" có bắt buộc không** | Dàn ý BRD ghi 4 chức năng gồm Dự báo, nhưng F-15 đang ở P2, không code | Chị Gấm kiểm đề bài. Nếu bắt buộc, làm bản đơn giản (lịch tiền về dự kiến theo hạn, chỉ dùng luật) và đưa lên P1 | Chị Gấm, Hải Yến |
| 2 | **F-06 với COD và sàn** | Cột F-06 ghi "**luôn** có dịch vụ VPBank gần nhất", nhưng dàn ý BRD Mục 11.2 ghi COD và sàn chỉ hỗ trợ bằng chứng | Kiểm lại nguyên văn đề bài Mục 6.3. Với COD và sàn, gợi ý dịch vụ cho phần doanh thu web, quầy, chuyển khoản của shop | Hải Yến, Huy |
| 3 | **F-12 có quá phức tạp không** | 3 mốc T1/T2/T3 cộng nạp sao kê bổ sung | Làm T2 và T3 trước. Nạp bổ sung là phần cắt đầu tiên | Thịnh |
| 4 | **F-13: CS3a quá khắt** | Chỉ 1 đơn thu thừa là cả shop xếp "Cần xử lý" | Cân nhắc ngưỡng theo tỷ lệ. Ghi chú trong báo cáo đã có | Chị Gấm, Hải Yến |
| 5 | **F-16 lệch với dàn ý BRD** | Dàn ý BRD Mục 11.1 mô tả chấm điểm kênh như phần chính, còn F-16 xếp P2 | Giữ F-16 ở P2. Mục 11.1 chỉ trình bày phương pháp | Chị Gấm |
| 6 | **Vay vốn và thấu chi** | MoM 13/12 ghi "AI Financial Recommendation" là hướng tạo khác biệt. F-18 chưa nói rõ vay vốn. Dữ liệu không có giá vốn, dư nợ | Chỉ ở tầm nhìn: slide và mockup. Không đề xuất số tiền vay, không chấm điểm tín dụng | Hải Yến |  
| 7 | **F-22 Góc nhìn RM** | Dàn ý BRD có SC-7, đề xuất chưa có | Chưa đưa vào P0. Hỏi lại nếu đề bài yêu cầu | Chị Gấm |
| 8 | Tạo báo cáo đối soát theo kỳ | Báo cáo tổng quan, vấn đề còn tồn, việc đã xử lý, số liệu khớp Dashboard | F-21 | MCH-018 |
| 8 | **Ca demo 4 là hộ kinh doanh** | MoM loại hộ kinh doanh khỏi Pilot, nhưng ORD-01646 thuộc MCH-030 (hộ) | Ghi rõ trong BRD là ca kiểm thử luật 2 người duyệt, không phải khách Pilot | Chị Gấm |
| 9 | **Thêm F-21 vào P0** | Mentor yêu cầu báo cáo đối soát | Thêm vào P0 nếu Huy và Sơn xác nhận công nhỏ | Cả nhóm |
| 10 | **Một số dòng gộp nhiều việc** | F-02 gộp tính tiền, phân loại, xếp ưu tiên. F-05 gộp giải thích, soạn nháp. F-11 gộp che thông tin người mua và đăng nhập tách shop. F-07 là ràng buộc hơn là tính năng | Giữ nguyên bảng. Khi viết BRD thì tách thành use case riêng | Chị Gấm |
| 11 | **Chưa có "Done khi" cho từng tính năng** | Cột "Mức độ làm" chưa nói xong thì kiểm bằng gì | Sau họp 15/12, viết user story và tiêu chí nghiệm thu (Cho trước – Khi – Thì) cho P0 vào BRD Mục 8 | Chị Gấm |
| 12 | **F-01 chưa có định dạng file mẫu** | MoM mục 2.3 hỏi cách xử lý dòng thiếu, trùng, sai định dạng | Thịnh chốt định dạng mẫu và quy tắc xử lý dòng lỗi | Thịnh |


**Đã áp dụng vào bảng tính năng (14/12):** thêm F-21 (báo cáo đối soát, P0 chờ chốt), F-22 (góc nhìn RM, P2 cần chốt) và F-23 (lịch tiền về dự kiến, P1 chờ đề bài); F-07 ghi rõ là quy tắc ràng buộc; F-12 ghi thứ tự cắt khi trễ; F-15 đổi thành dự báo nhiều kỳ; F-18 nêu rõ hướng vay vốn và thấu chi kèm giới hạn; F-01 và F-06 ghi việc cần kiểm lại. Hành trình người dùng (Mục 5) có thêm F-21 và F-23.

**Ghi chú cho BA: ánh xạ với `00_dan_y_BRD.md`**

Chị Gấm điền mã nỗi đau (ND-01..12) và nguyên tắc (P-01..09) cho từng tính năng. Sau đó rà ngược: ND hoặc P nào chưa có tính năng thì bổ sung hoặc ghi rõ lý do để ngoài phạm vi.

| Nhóm tính năng | Nỗi đau (ND) | Nguyên tắc (P) |
|---|---|---|
| F-01, F-02 (dữ liệu, đối soát) | | |
| F-03, F-04 (Dashboard, chi tiết đơn) | | |
| F-05, F-06 (AI, VPBank Alternative) | | |
| F-07, F-08, F-09 (con người duyệt, nhật ký) | | |
| F-10, F-11 (đồng ý, bảo vệ dữ liệu) | | |
| F-12, F-13, F-14 (theo dõi, sức khỏe, báo cáo) | | |

---

## 3. Thiết kế nghiệp vụ hai mũi nhọn P1

### P1.1. Theo dõi dòng tiền liên tục (mô phỏng)

**Lộ trình:** Giai đoạn 1 nạp dữ liệu BTC và file có kiểm tra lỗi, trùng. **Giai đoạn 2 (MVP Vòng 2)** mô phỏng cập nhật theo ngày/tuần. Giai đoạn 3 (Future) nối API thật.

**Kịch bản 3 mốc**

| Mốc | Ý nghĩa | Điều người dùng thấy |
|---|---|---|
| T1: trước mốc chuẩn | Một số đơn chưa đến hạn | Tiền đang về, chưa cảnh báo quá hạn |
| T2: **mốc chuẩn BTC** | Kết quả chính thức | 4 ca demo đúng như đã chốt |
| T3: sau mốc chuẩn (mô phỏng) | Thời gian trôi qua | Đơn hết hạn mà chưa có tiền chuyển sang quá hạn, có cảnh báo |

**Khóa an toàn:** T3 **chỉ chạy trong chế độ "Mô phỏng theo dõi liên tục"**. Chế độ đối soát chuẩn tại mốc T2 của BTC giữ nguyên tuyệt đối: **ORD-02186 vẫn là IN_TRANSIT**. Kết quả mô phỏng không ghi đè trạng thái, hồ sơ hay số liệu của chế độ chuẩn.

**Cách hoạt động**

1. Người dùng chọn "ngày đánh giá".
2. Hệ thống chỉ xét đơn và dòng sao kê đã phát sinh đến ngày đó.
3. Chạy lại đúng bộ luật đối soát đang có.
4. Hiển thị trạng thái trước và sau, kèm danh sách cảnh báo mới.

**Nạp sao kê bổ sung:** dùng một bản sao dữ liệu riêng cho demo, giữ lại một số dòng sao kê cuối kỳ rồi nạp sau. Khi tiền khớp, trạng thái đối soát tự cập nhật; việc đóng hồ sơ khiếu nại vẫn do người xác nhận. Nạp lại lần 2 phải bị chặn.

**Điều kiện đạt**

- Có ít nhất 2 mốc cho thấy trạng thái thay đổi.
- Không báo đã thanh toán khi không có dòng tiền xác nhận.
- Chạy lại cùng một mốc không tạo cảnh báo trùng.
- Không sửa dữ liệu gốc. Màn hình ghi rõ "Mô phỏng".
- Tên trạng thái dùng đúng bộ mã của BTC.

**Cần Thịnh kiểm tra trước:** dữ liệu có đủ ngày đặt, ngày giao, ngày tiền về hay không. Nếu thiếu, dùng file kịch bản riêng và công bố giả định.

**Nếu trễ:** chỉ giữ 2 mốc (T2, T3) và bỏ phần nạp bổ sung.

### P1.2. Sức khỏe Dòng tiền

Đây **không phải** điểm tín dụng. Dữ liệu chỉ có tiền bán hàng và các khoản khấu trừ, không có giá vốn, chi phí, dư nợ. Vì vậy không tính lợi nhuận, khả năng trả nợ hay mức hạn mức.

**Góc nhìn ngân hàng:** VPBank cần thấy quy mô và chất lượng tiền thực về, và shop phụ thuộc vào đâu, không chỉ thấy lỗi đối soát.

| Chỉ số | Công thức | Ổn định | Cần theo dõi | Cần xử lý |
|---|---|---|---|---|
| **CS1. Quy mô tiền thực nhận đã xác minh** | Tổng tiền khớp được với đơn trong kỳ, mỗi đơn tính tối đa bằng số phải nhận. Loại tiền phi doanh thu (tự chuyển, vay, thu thừa) | Chỉ hiển thị | | |
| **CS2. Tỷ lệ thực thu / kỳ vọng** | Tiền khớp của các đơn đã đến hạn (tính như CS1) ÷ Tổng phải nhận đã đến hạn. Hiện kèm số tiền quá hạn | ≥ 98% | 95% đến dưới 98% | Dưới 95% |
| **CS3a (R2). Đơn thu thừa của khách** | Số đơn còn thu thừa ÷ Số đơn hợp lệ, kèm tổng tiền | 0% | Không áp dụng | Trên 0% |
| **CS3b (R3). Sai lệch khác** | Số đơn còn sai lệch khác ÷ Số đơn đủ điều kiện đánh giá | ≤ 2% | Trên 2% đến 5% | Trên 5% |
| **CS4. Phụ thuộc kênh và COD** | Tỷ trọng giá trị đơn của kênh lớn nhất; tỷ trọng đơn COD theo giá trị | Chỉ hiển thị, không loại trừ shop | | |
| **CS5. Tiền đang về trong hạn** | Tổng tiền chờ nhận, chưa quá hạn | Chỉ hiển thị | | |

*Ví dụ minh họa (không lấy từ dữ liệu BTC):* phải nhận 100 triệu đã đến hạn, thu được 96,8 triệu thì CS2 = 96,8%, mức "Cần theo dõi".

**Xếp hạng chung:** lấy mức xấu nhất trong CS2, CS3a, CS3b, luôn ghi kèm lý do. Thiếu dữ liệu hoặc mẫu số bằng 0 thì ghi "Chưa đủ dữ liệu"; cảnh báo vẫn hiển thị.

**Thu thừa (R2 > 0):** luôn đứng đầu **"Việc cần xử lý, ưu tiên #1"** ở màn vận hành.

**Ngưỡng:** các mốc 98%, 95%, 0%, 2%, 5% là **tham số cấu hình do đội đề xuất, chờ VPBank xác nhận**. Theo nghiên cứu của đội, không có ngưỡng công khai cho các chỉ số này. Ngưỡng của sàn (Shopee, TikTok Shop) và mạng thẻ đo việc khác (đơn không thành công, tranh chấp) nên không áp vào đây.

**Cơ sở chọn chỉ số** (nguồn hỗ trợ việc chọn loại dữ liệu, không xác nhận công thức hay ngưỡng của đội):

| Chỉ số | Tham chiếu ngành |
|---|---|
| CS1 | [FinRegLab, 2019](https://finreglab.org/wp-content/uploads/2023/12/FinRegLab_2019-09-06_Research-Report_Small-Business-Spotlight_The-Use-of-Cash-Flow-Data-in-Underwriting-Credit.pdf): dòng tiền vào trên sao kê; [Square, 2025–2026](https://squareup.com/help/us/en/article/8544-review-loan-eligibility-requirements): phát hiện dòng tiền ảo |
| CS1, CS2 | [IFC, 2025](https://www.ifc.org/content/dam/ifc/doc/2025/msme-banking-in-the-digital-era.pdf): độ ổn định dòng tiền vào; [Techcombank, 2026](https://www.sggp.org.vn/du-lieu-so-mo-rong-co-hoi-vay-von-cho-ho-kinh-doanh-post886643.html): tiền thực về tài khoản |
| CS3 | [Stripe, 2026](https://docs.stripe.com/capital/how-capital-for-platforms-works): tỷ lệ tranh chấp; [Shopify, 2026](https://help.shopify.com/en/manual/finance/shopify-capital/eligibility): hoàn trả, tranh chấp |
| CS4 | Không có ngưỡng công khai ([CSSF 22/824](https://www.cssf.lu/wp-content/uploads/cssf22_824eng.pdf) để tổ chức tín dụng tự đặt giới hạn). Shopee và TikTok Shop chiếm 97,35% thị phần sàn TMĐT (Shopee 56,04% + TikTok Shop 41,31%, đã kiểm chứng tại 04_kiem_chung.md), nên không dùng để loại shop |

Độ ổn định và xu hướng nhiều tháng để sang P2, vì chưa xác nhận dữ liệu đủ dài. Thịnh kiểm tra dữ liệu có đủ để tách tiền phi doanh thu và chạy thử trên 40 shop.

**AI tóm tắt 3 ý:** đang có chuyện gì, vì sao đáng quan tâm, nên xử lý gì trước. AI chỉ nhận các chỉ số đã tính.

### P1.3. Lịch tiền về dự kiến (F-23, dự báo đơn giản)

*Chờ xác nhận đề bài có bắt buộc "Dự báo" hay không (Mục 2.1 điểm 1).*

- **Cách tính:** với mỗi đơn chưa có tiền về, ngày dự kiến = ngày đặt hoặc giao cộng hạn của nhà cung cấp theo ngày làm việc, cộng ân hạn. Dùng đúng công thức hạn tiền về đã có ở F-02, không thêm luật mới.
- **Hiển thị:** tổng tiền dự kiến về theo ngày hoặc tuần; đơn đã quá hạn tách riêng, không tính vào "dự kiến".
- **Điều kiện đạt:** không báo "dự kiến về" cho đơn đã có dòng tiền xác nhận; ORD-02186 nằm trong lịch dự kiến, không bị coi là mất; AI không tham gia.
- **Ngoài phạm vi:** dự báo nhiều kỳ dựa trên lịch sử (F-15, P2).
- **Nếu trễ:** bỏ, chỉ giữ F-15 ở P2.


### Bản tóm tắt gửi VPBank

**Luồng:** Xem trước báo cáo → Bật đồng ý đúng mục đích → Bấm gửi (mô phỏng) → Ghi nhật ký.

**Mục đích ghi trên màn hình đồng ý:** chia sẻ tình hình dòng tiền để VPBank cân nhắc tăng hạn mức hoặc ngân sách.

| Có trong báo cáo | Không có trong báo cáo |
|---|---|
| Mã shop, kỳ báo cáo, ngày đánh giá | Thông tin cá nhân người mua |
| Số đơn được đánh giá, dữ liệu còn thiếu | Danh sách giao dịch chi tiết |
| Tiền phải nhận, đã nhận, quá hạn, đang về | Điểm tín dụng, đề xuất số tiền vay |
| CS1–CS5, xếp hạng kèm lý do, vấn đề còn tồn | Kết luận do AI tự suy diễn |
| Tóm tắt của AI, bản ghi đồng ý | |

**Ghi chú cố định trong báo cáo khi R2 > 0:** "Shop đang có khoản thu thừa cần hoàn cho người mua. Đây là việc đối soát cần xử lý, tự nó không cho thấy shop mất khả năng thanh toán hay có nguy cơ phá sản."

**Điều kiện đạt:** Consent tắt thì Backend chặn gửi. Thu hồi đồng ý thì chặn mọi lần gửi mới. Không làm cổng cho nhân viên ngân hàng và không làm quy trình xét duyệt vay.

---

## 4. Tầng P2: Mở rộng kinh doanh

> **Chỉ đưa vào BRD & Slide tầm nhìn đầu tư. Không code trong Vòng 2.** Lợi ích dưới đây là kỳ vọng, chưa được kiểm chứng.

| Hướng mở rộng | SME được gì | VPBank được gì | Cần thêm điều kiện gì |
|---|---|---|---|
| **Dự báo tiền về** (F-15) | Chuẩn bị ngân sách sớm | Nhận biết nhu cầu vốn lưu động | Lịch sử tiền về nhiều kỳ |
| **Tối ưu kênh thanh toán** (F-16) | Chọn kênh hợp chi phí và tốc độ | Cơ hội tăng dùng MerchantQR, POS, SoftPOS, EcomPay | Biểu phí và SLA được xác nhận |
| **Đo hiệu quả thu hồi** (F-17) | Thấy giá trị thật DOSANA mang lại | Khách hàng gắn bó hơn | Bằng chứng tiền đã thu về hoặc hoàn trả |
| **Kết nối nhu cầu tài chính** (F-18) | Được tư vấn đúng nhu cầu | Khách tiềm năng cho chuyên viên, cơ hội tăng tiền gửi thanh toán (CASA) và bán chéo | Consent và phối hợp chính thức với VPBank |

**Câu chuyện đầu tư:** đối soát tạo dữ liệu đáng tin → theo dõi và đánh giá dòng tiền → SME hành động tốt hơn → VPBank có cơ hội phục vụ đúng nhu cầu.

**Future Scope**

- Nối API ngân hàng (ví dụ NEOBiz), sàn, đơn vị vận chuyển, phần mềm kế toán và bán hàng. Khả năng kết nối cần từng bên xác nhận.
- Mở rộng hộ kinh doanh 1 chủ khi có người duyệt độc lập thứ hai (ví dụ kế toán dịch vụ). Xác thực lại bởi chính chủ hộ không được coi là người duyệt thứ hai.
- Mở rộng F&B qua app giao đồ ăn, chuỗi nhiều điểm bán.

---

## 5. Hành trình người dùng từ đầu đến cuối

| Bước | Người dùng làm | Hệ thống trả lại | Tính năng | Ca demo |
|---|---|---|---|---|
| 1 | Đăng nhập, nạp dữ liệu | Báo cáo dòng lỗi, dòng trùng | F-01, F-11 | |
| 2 | Mở Dashboard | Tiền thu thừa đứng đầu, sau đó là các việc cần làm | F-02, F-03 | **ORD-00373** (MCH-011): tiền thừa của khách, ưu tiên 1 |
| 3 | Mở một đơn | Bằng chứng và trạng thái; đơn trong hạn bị khóa khiếu nại | F-04 | **ORD-02186** (MCH-018): đang về trong hạn |
| 4 | Nhờ AI giải thích, soạn nháp; xem gợi ý VPBank | Nội dung nháp và dịch vụ gần nhất, có nguồn | F-05, F-06 | **ORD-00047** (MCH-018): 1 cấp duyệt |
| 5 | Gửi duyệt | Kiểm tra số cấp, ghi nhật ký | F-07, F-08, F-09 | **ORD-00373**: 2 cấp do sửa sổ. **ORD-01646** (MCH-030): J&T COD quá hạn, trên 1 triệu, 2 cấp |
| 6 | Chuyển mốc ngày hoặc nạp sao kê mới | Trạng thái đổi, có cảnh báo mới | F-12 | |
| 7 | Xem Sức khỏe Dòng tiền, bật đồng ý, gửi | 5 nhóm chỉ số (CS1–CS5), xếp hạng, báo cáo (mô phỏng gửi) | F-10, F-13, F-14 | |

Đăng nhập từng shop khi demo để thể hiện dữ liệu được tách riêng.

---

## 6. Sáu điểm cần chốt ngày 15/12

### Điểm 1. Cách làm Mục 6.3 (Huy, Thịnh)

- **A (đề xuất):** Backend giữ biểu phí trong file cấu hình và tính phí. RAG trích tài liệu, AI giải thích.
- **B:** Đưa biểu phí vào RAG để AI tự đọc và tự tính.
- **Vì sao A:** B giao AI tính tiền, vi phạm luật cứng.
- Chốt: ☐ A ☐ B

### Điểm 2. Cách mô phỏng theo dõi liên tục (Thịnh, Sơn)

- **A (đề xuất):** Chọn ngày đánh giá trên 3 mốc, thêm nút nạp sao kê bổ sung.
- **B:** Chạy tiến trình nền tự sinh giao dịch theo thời gian thực.
- **Vì sao A:** dùng lại lõi đã có, dễ kiểm thử, ít rủi ro khi quay video.
- Chốt: ☐ A ☐ B

### Điểm 3. Cách xếp hạng sức khỏe dòng tiền (chị Gấm, Hải Yến)

- **A (đề xuất):** 3 mức Ổn định / Cần theo dõi / Cần xử lý, như Mục 3.
- **B:** Điểm 0–100 theo trọng số của nhiều chỉ số.
- **Vì sao A:** dễ giải thích. Trọng số ở B chưa có căn cứ để bảo vệ trước giám khảo.
- Chốt: ☐ A ☐ B

### Điểm 4. Vai trò khi duyệt 2 cấp (chị Gấm, Thịnh, Sơn)

| | 4A: 1 người lập + 2 người duyệt | 4B: Hệ thống/AI lập nháp + 2 người duyệt khác tên |
|---|---|---|
| Số người cần | 3 | 2 (ví dụ Kế toán và Chủ doanh nghiệp) |
| Được | Tách vai rõ, khó bị bắt bẻ về tự duyệt | Hợp với SME 2 người |
| Mất | Có thể loại bớt SME siêu nhỏ trong tệp Pilot | Nếu Kế toán sửa nháp hoặc bấm gửi rồi tự duyệt thì dễ bị coi là tự duyệt |

- **Cần làm trước khi chốt:** kiểm tra đúng câu chữ Mục 6.4 của BTC và xác nhận với VPBank.
- **Đề xuất tạm:** Backend để quy tắc dạng cấu hình, mặc định 4A cho đến khi có xác nhận.
- **Dù chọn phương án nào:** Backend xác định người dùng từ phiên đăng nhập, không tin vai trò do giao diện gửi lên; một người không được duyệt cả 2 cấp.
- Chốt: ☐ 4A ☐ 4B

### Điểm 5. Phạm vi AI (Huy, chị Gấm)

- **A (đề xuất):** đúng 3 luồng, dữ liệu vào ra cố định: (1) giải thích và soạn nháp theo đơn; (2) tư vấn VPBank bằng RAG; (3) tóm tắt sức khỏe dòng tiền. Lưu lại kết quả theo shop, kỳ, phiên bản dữ liệu và phiên bản luật để không gọi AI lại.
- **B:** Thêm chatbot hỏi đáp tự do trên toàn bộ dữ liệu.
- **Vì sao A:** kịp tiến độ, ít tốn token, dễ viết tài liệu Prompt Engineering.
- Chốt: ☐ A ☐ B

### Điểm 6. Quy mô dùng để tính ROI (Hải Yến, chị Gấm)

- **A:** Giữ tệp hẹp khoảng 2.500 SME nội bộ VPBank, rà lại giả định chi phí hạ tầng nhúng NEOBiz. Hiện NPV đang âm ở cả 3 kịch bản.
- **B:** Đặt lộ trình mở rộng khoảng 10.000 SME toàn quốc; NPV kịch bản cơ sở dương +6,84 tỷ.
- **Đề xuất:** rà chi phí theo A trước. Nếu trình B, vẫn trình kèm A và nêu cách tiếp cận SME chưa là khách hàng VPBank, để không bị hiểu là tăng quy mô chỉ để NPV dương.
- Chốt: ☐ A ☐ B

---

### Việc cần chuẩn bị trước buổi họp

- [ ] Thịnh: ước lượng công Write APIs (15–18/12); xác nhận API nhận file; kiểm tra các trường ngày và tiền phi doanh thu cho P1.
- [ ] Sơn: ước lượng công nối API và thêm 2 màn P1.
- [ ] Huy: báo ngày đẩy code từng luồng AI; liệt kê tài liệu VPBank đã có.
- [ ] Chị Gấm: góp ý file này, sau đó viết BRD, Business Flow, Use Cases, Wireframe.
- [ ] Hải Yến: tổng hợp các thông tin cần VPBank xác nhận; kiểm tra câu chữ Mục 6.4; rà giả định ROI.
- [ ] Chị Gấm: mở lại các link nguồn ở Mục 3 trước khi đưa vào BRD.
