# AI ở đâu trong hệ thống và giá trị cụ thể của AI

## 1. Phạm vi

Tài liệu mô tả vị trí của AI trong hệ thống DOSANA và giá trị đo được của AI ở trạng thái chốt ngày 19/12/2026. Nội dung gồm nguyên tắc phân vai AI, bộ luật, người; ba luồng AI chính và bước nhận dữ liệu; số thao tác của người; chỉ số giá trị, chi phí và gợi ý cảnh quay video. Mã chức năng và quy tắc theo F-07, F-28; số liệu theo dữ liệu mẫu 2.400 đơn, 40 cửa hàng.

## 2. Nguyên tắc: AI đề xuất, bộ luật tính tiền, người duyệt

| Thành phần | Làm gì | Không làm gì |
|---|---|---|
| Bộ luật | Đối soát; tính số tiền ròng, số cần đòi, còn thiếu, ngày tiền về, hạn; xác định mã nguyên nhân, người phụ trách theo C5, số cấp duyệt; kiểm lại đầu ra AI; tính độ tin cậy | Không dựa vào câu chữ AI để ra số |
| AI (L1, L2, L3) | Kết luận, giải thích nguyên nhân, đề xuất hành động, soạn nháp, tóm tắt, tư vấn có trích nguồn | Không tính số tiền, ngày; không sửa số; không duyệt, không gửi; không gọi API ghi |
| Người | Đọc kết luận, kiểm chứng khi cần, duyệt 1 hoặc 2 cấp theo quyền, gửi | Không bị buộc lưu nháp trước khi duyệt |

**Vì sao không để AI tính số tiền và ngày**

| Lý do | Hệ quả thiết kế |
|---|---|
| Đề bài chấm "tính toán hợp đồng và ngày thanh toán đúng theo Phụ lục A". | Điểm nằm ở kết quả tính của bộ luật; mọi số tiền, ngày do luật tính và đối chiếu Phụ lục A. |
| Quy tắc dựa vào diễn đạt mô tả không được tính điểm. | Luật cài bằng công thức, tham số, bảng dữ liệu; không suy ra quy tắc từ câu chữ của AI. |
| Cần dấu vết kiểm toán. | Mỗi con số truy được về công thức, dòng gốc, phiên bản luật, phiên bản dữ liệu; ghi nhật ký kiểm toán. |
| AI không được tự sửa số. | AI chỉ nhận kết quả luật của một đơn; đầu ra bị trích xuất số tiền, ngày, mã và đối chiếu tập giá trị luật. |
| Phải xử lý được đầu ra sai. | Lệch số thì chặn nháp (`rule_check = mismatch`), hiện số liệu luật; AI lỗi thì hiện dòng "AI không phản hồi: số liệu của luật vẫn hiển thị". |

## 3. Luồng: dữ liệu, luật, AI, luật, người duyệt, người gửi

```mermaid
flowchart LR
  DATA["Dữ liệu: nạp tệp (SC-8) hoặc chạy hằng ngày (F-28)"]
  RULE1["Bộ luật: đối soát, tính số tiền ròng và ngày"]
  AI["AI L1 tự chạy khi mở hồ sơ: kết luận, nguyên nhân dễ hiểu, hành động đề xuất, nháp, mức ưu tiên"]
  RULE2["Bộ luật: kiểm lại số tiền, ngày, mã"]
  PASS["Nháp đạt kiểm luật: hiện kết luận và nháp"]
  BLOCK["Chặn nháp: hiện số tiền, ngày, mã của luật"]
  FALLBACK["AI không phản hồi: hiện số liệu của luật"]
  HUMAN1["Người: duyệt 1 hoặc 2 cấp theo quyền"]
  HUMAN2["Người: gửi"]

  DATA --> RULE1 --> AI --> RULE2
  RULE2 -->|"khớp"| PASS --> HUMAN1
  RULE2 -->|"lệch số"| BLOCK --> HUMAN1
  AI -.->|"lỗi hoặc quá thời gian"| FALLBACK --> HUMAN1
  HUMAN1 --> HUMAN2
```

AI không có đường ghi vào dữ liệu cửa hàng; AI không duyệt, không gửi. Mọi hành động thực thi do người có quyền thực hiện qua SC-3, SC-4.

## 4. AI ở đâu

| Luồng | Trước 19/12 | Sau 19/12 | AI làm gì | Luật làm gì | Người làm gì | Nhãn AI |
|---|---|---|---|---|---|---|
| Đối soát giao dịch (L1) | Luật đối soát và tạo hồ sơ; AI L1 chỉ chạy khi người dùng bấm Giải thích, Soạn nháp tại SC-3; người có Q2 phải xem và lưu nháp để chuyển duyệt; người có Q3 duyệt; gửi: 4 thao tác, 2 người. | AI L1 tự chạy ngay khi hồ sơ mở; SC-3 đặt khối "Kết luận và đề xuất" lên đầu; mỗi dòng SC-2 có kết luận một dòng của AI; hồ sơ tự gán người phụ trách có tên; bỏ bước bắt buộc Q2 lưu nháp; người có Q3 duyệt, gửi: 2 thao tác, 1 người (hồ sơ ≤ 1.000.000đ, không đổi sổ). | Kết luận một dòng cho từng ngoại lệ ở SC-2; kết luận, nguyên nhân dễ hiểu, hành động đề xuất, nháp và mức ưu tiên ở SC-3. | Đối soát; tính số tiền ròng, số cần đòi, còn thiếu, ngày tiền về, hạn; xác định mã nguyên nhân, người phụ trách, số cấp duyệt; kiểm lại số tiền, ngày, mã trong đầu ra AI. | Người có Q3 đọc kết luận, kiểm chứng số liệu khi cần, bấm [Duyệt], [Gửi] hoặc [Từ chối]; người có Q2 sửa nháp khi cần. | L1: "Do AI soạn, cần người duyệt" |
| Giải thích vì sao lệch (L1) | Giải thích chỉ có sau khi bấm Giải thích tại SC-3; khung AI nằm dưới khối tiền, công thức, bằng chứng; người đọc số liệu trước rồi mới đọc giải thích. | Giải thích có ngay khi mở hồ sơ, nằm ở đầu khối "Kết luận và đề xuất": kết luận, nguyên nhân dễ hiểu, hành động đề xuất; bằng chứng, độ tin cậy, công thức, dòng gốc ở phía dưới để kiểm chứng. | Diễn giải mã nguyên nhân bằng tiếng Việt dễ hiểu; nêu bằng chứng; không suy đoán khi thiếu bằng chứng. | Xác định mã nguyên nhân, số liệu, bằng chứng, độ tin cậy (Cao, Vừa, Thấp); kiểm mọi số tiền, ngày, mã trong lời giải thích; chặn nội dung lệch. | Đọc kết luận; mở bằng chứng, công thức, dòng gốc khi cần; quyết định duyệt hoặc từ chối. | L1: "Do AI soạn, cần người duyệt" |
| Chia sẻ dữ liệu cho VPBank (L2, L3) | SC-6 chỉ có MĐ1, MĐ2 bật tắt riêng, mặc định tắt; chưa có mục đích bắt buộc và nút [Đồng ý tất cả]; bản tóm tắt gửi VPBank (P1) gửi khi MĐ1 đang bật; AI L2 tóm tắt tại SC-6, SC-9, SC-10; AI L3 trả lời tại SC-5. | SC-6 là một màn hình ở lần dùng đầu: mục đích bắt buộc để vận hành và các mục đích tùy chọn (kết nối dữ liệu sàn/COD, giả lập trong MVP; chia sẻ bản tóm tắt với VPBank; dùng doanh thu đã xác minh cho tín dụng) mặc định chưa chọn; [Đồng ý tất cả] bật toàn bộ nhưng vẫn lưu theo từng mục đích, rút lại được; dịch vụ chính không phụ thuộc mục đích tùy chọn; kiểm tra lại đồng ý tại thời điểm dùng cho tín dụng. | Tóm tắt 3 ý từ chỉ số đã tính (L2); giải thích phương án VPBank có trích nguồn, ngày hiệu lực (L3); không gửi. | Tính chỉ số, phí, kết quả chấm kênh; kiểm mọi số tiền, ngày, mã trong tóm tắt và câu trả lời; kiểm nguồn trích dẫn tồn tại; kiểm đồng ý trước khi gửi, trả `CONSENT_REQUIRED` khi mục đích tắt; vô hiệu hóa kết quả AI đã lưu cho RM khi thu hồi đồng ý. | Q5 chọn từng mục đích hoặc [Đồng ý tất cả], thu hồi, gửi mô phỏng (P1); Q1 xem trạng thái, lịch sử, xem trước bản tóm tắt; RM chỉ xem khi cửa hàng đang bật đồng ý chia sẻ. | L2: "Do AI tóm tắt từ số liệu của luật"; L3: "Do AI giải thích, có trích nguồn" |
| Bước nhận dữ liệu (P1, nếu kịp) | SC-8 không có AI (F-07 không áp dụng cho M1); người có Q2 tự khớp cột theo tệp mẫu, tự tìm các đơn nằm trong một khoản chi trả gộp. | P1: khi nạp tệp, AI đề xuất ánh xạ cột; AI đề xuất các đơn nằm trong một khoản chi trả gộp; người có Q2 xác nhận; luật xác nhận bằng số tiền, ngày, phí, không bằng mô tả. | Đề xuất ánh xạ cột của tệp vào trường dữ liệu; đề xuất nhóm đơn nằm trong một khoản chi trả gộp; nêu căn cứ đề xuất. | Xác nhận ánh xạ và nhóm đơn bằng số tiền, ngày, phí; không chấp nhận căn cứ là mô tả; kiểm lại mọi giá trị AI nêu. | Người có Q2 xem đề xuất, xác nhận hoặc sửa trước khi nạp; không có bước ghi tự động từ AI. | L1 (đề xuất, người xác nhận): "Do AI soạn, cần người duyệt" |

## 5. Số thao tác của người cho một hồ sơ ≤ 1.000.000đ

| Bước của người | Trước 19/12 | Sau 19/12 |
|---|---|---|
| Gọi AI | 1 thao tác: bấm AI (Giải thích, Soạn nháp) | 0: AI L1 tự chạy ngay khi hồ sơ mở |
| Xem và lưu nháp | 1 thao tác: người có Q2 xem, lưu nháp (bắt buộc) | 0: bỏ bước bắt buộc; người có Q3 đọc nháp ngay tại khối AI |
| Duyệt | 1 thao tác: người có Q3 duyệt | 1 thao tác: người có Q3 duyệt |
| Gửi | 1 thao tác: người duyệt cấp cuối bấm gửi | 1 thao tác: người có Q3 (người duyệt cấp cuối) bấm gửi |
| Tổng | 4 thao tác, 2 người | 2 thao tác, 1 người |

Bảng áp dụng cho hồ sơ ≤ 1.000.000đ và không đổi sổ. Hồ sơ trên 1.000.000đ hoặc đổi sổ (hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có) cần 2 người duyệt có tên; sau 19/12 vẫn 2 người nhưng bỏ bước bắt buộc Q2 lưu nháp. AI không duyệt, không gửi.

## 6. Chỉ số giá trị AI

Phạm vi đo chung: toàn bộ ngoại lệ của dữ liệu mẫu (2.400 đơn, 40 cửa hàng), không chỉ 4 tình huống demo. Mục tiêu chưa có số đo ghi "Cần xác nhận: đo trên dữ liệu mẫu (PO/AI)".

| Mã | Chỉ số | Công thức | Cách đo | Mục tiêu |
|---|---|---|---|---|
| KPI-AI-01 | Tỷ lệ ngoại lệ có đề xuất AI hợp lệ tự động | Số ngoại lệ có đề xuất AI tự chạy và qua kiểm luật / Tổng số ngoại lệ × 100% | Nhật ký AI: `ai_status = ok`, `rule_check = passed`, không có thao tác gọi AI của người; trên toàn bộ ngoại lệ của dữ liệu mẫu (2.400 đơn, 40 cửa hàng), không chỉ 4 tình huống demo. | Cần xác nhận: đo trên dữ liệu mẫu (PO/AI) |
| KPI-AI-02 | Thời gian từ phát hiện đến quyết định duyệt | Thời điểm duyệt cấp cuối − thời điểm ngoại lệ được phát hiện (giờ); báo trung vị và phân vị 90 | Nhật ký kiểm toán của hồ sơ; trên toàn bộ ngoại lệ đã duyệt của dữ liệu mẫu (2.400 đơn, 40 cửa hàng), không chỉ 4 tình huống demo. | Cần xác nhận: đo trên dữ liệu mẫu (PO/AI) |
| KPI-AI-03 | Tỷ lệ nháp được duyệt không sửa | Số nháp AI được duyệt nguyên trạng / Tổng số nháp AI được duyệt × 100% | So nháp AI với bản được duyệt; trên toàn bộ ngoại lệ có nháp được duyệt của dữ liệu mẫu (2.400 đơn, 40 cửa hàng), không chỉ 4 tình huống demo. | Cần xác nhận: đo trên dữ liệu mẫu (PO/AI) |
| KPI-AI-04 | Tỷ lệ đầu ra AI bị luật chặn và không có số sai lọt tới người duyệt | Tỷ lệ chặn = Số đầu ra AI có `rule_check = mismatch` / Tổng đầu ra AI × 100%; số sai lọt = số giá trị sai lọt tới người duyệt | Nhật ký AI (`rule_check = mismatch`, `mismatch_fields`) và rà soát màn hình duyệt; trên toàn bộ ngoại lệ của dữ liệu mẫu (2.400 đơn, 40 cửa hàng), không chỉ 4 tình huống demo. | 0 số sai lọt tới người duyệt; tỷ lệ chặn: Cần xác nhận: đo trên dữ liệu mẫu (PO/AI) |
| KPI-AI-05 | Độ khớp giữa nguyên nhân AI giải thích và mã nguyên nhân của luật | Số trường hợp nguyên nhân AI nêu khớp mã nguyên nhân của luật / Tổng số trường hợp có giải thích AI × 100% | Đối chiếu lời giải thích L1 với mã nguyên nhân của luật trên từng đơn; trên toàn bộ ngoại lệ của dữ liệu mẫu (2.400 đơn, 40 cửa hàng), không chỉ 4 tình huống demo. | Cần xác nhận: đo trên dữ liệu mẫu (PO/AI) |

## 7. Chi phí AI

| Hạng mục | Giá trị | Căn cứ |
|---|---|---|
| Chi phí AI cho một cửa hàng | Khoảng 80.000 đồng/cửa hàng/năm | Mô hình tài chính v2.2; giả định từ bảng giá Gemini API đọc ngày 18/12/2026 |

Đây là giả định chi phí trong mô hình tài chính v2.2, không phải báo giá.

## 8. Gợi ý cảnh quay video

1. Mở SC-3 của ORD-00047 (MCH-018): khối AI "Kết luận và đề xuất" ở đầu, số liệu luật ở dưới gồm cần thu 418.460đ, sao kê 300.000đ, còn thiếu 118.460đ.
2. Đầu ra thử của AI ghi "ORD-00047 còn thiếu 100.000đ" (lệch số, ca KT-01).
3. Luật kiểm lại, chặn nháp (`rule_check = mismatch`); màn hình không hiện số của AI.
4. Màn hình giữ số liệu luật: còn thiếu 118.460đ, kèm công thức, dòng gốc, bằng chứng; nhãn L1 "Do AI soạn, cần người duyệt".
5. Điểm nhấn: AI đề xuất, luật tính số, người duyệt; đầu ra sai không tới người duyệt.

## 9. Tham chiếu

- Mã chức năng: F-05, F-07, F-28.
- Bộ quy tắc AI chung F-07: `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md`.
- Prompt luồng L1: `docs/functions/M3_ho_so_xu_ly/07_prompt.md`.
