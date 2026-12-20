# Đánh giá đề xuất mô hình tài chính 2.0 (v2.1) và mô hình đề xuất v2.2

Tài liệu đánh giá đề xuất mô hình tài chính DOSANA 2.0 bản v2.1 (`docs/research/DOSANA_2_0_FINANCIAL_MODEL_PROPOSAL.md`, nhánh `docs/financial-model-v2`) và trình bày mô hình thay thế v2.2. Tài liệu phục vụ đội dự án (PM, BA, tài chính, AI) và cố vấn, ngày lập 19/12/2026, hạn nộp 23/12/2026. Mọi số của v2.2 lấy từ `tu_lieu_tai_chinh_v2_2/v22_tham_so.md` và đầu ra `tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`.

## 1. Kết luận

- Số học v2.1 tái hiện đúng 100%: Cơ sở −0,588 tỷ đồng; Cơ sở + tiết kiệm vận hành +1,211 tỷ đồng; Thấp −3,936 / −2,037 tỷ đồng; Cao +8,331 tỷ đồng; hòa vốn +98.051 đồng/cửa hàng/năm; ma trận độ nhạy khớp (`tu_lieu_tai_chinh_v2_2/ra_soat_leader.md`).
- Khung v2.1 giữ lại: tách tầng lợi ích; biên đóng góp trên cửa hàng làm thước đo; Stage-Gate; phân tích hòa vốn và độ nhạy; FTE của cửa hàng báo riêng, không cộng vào NPV ngân hàng.
- v2.1 chưa đủ điều kiện làm nguồn sự thật vì 5 lỗi nghiêm trọng: hiểu sai Phụ lục B thành 3 kịch bản (E1); cổng kiểm soát "HOẶC" không chặn được lỗ (E2), qua cổng bằng Acquiring 30% vẫn NPV −4,48 tỷ đồng; chi phí thấp so với chuẩn (E3); thiếu doanh thu thu hồi cho cửa hàng (E4); tệp 10.000 thiếu căn cứ phân khúc (E5).
- Thay v2.1 bằng v2.2: giữ khung, sửa đầu vào. Lộ trình Phụ lục B áp trên một tệp N = 10.000; kịch bản thay đổi giá trị mỗi cửa hàng và chi phí, không đổi lộ trình (`tu_lieu_tai_chinh_v2_2/v22_tham_so.md` mục 1).
- Dòng chính v2.2, N = 10.000, không thu phí: NPV Cơ sở −2,45 tỷ đồng; lỗ tối đa có cổng chặn −4,64 tỷ đồng (Thấp, dừng cuối năm 1); NPV Thấp −11,12 tỷ đồng nếu không dừng; NPV Cao +6,56 tỷ đồng.
- Sản phẩm tạo giá trị lớn cho cửa hàng: 156 giờ/cửa hàng/năm; 15.000 lượt cửa hàng-năm tương đương 1.330 FTE-năm; tiền thu hồi Cơ sở 1,8 triệu đồng/cửa hàng/năm, 27 tỷ đồng cho 15.000 lượt cửa hàng-năm. Hai khoản này báo riêng, không cộng vào NPV ngân hàng.
- Việc còn lại trước 23/12/2026: chốt v2.2 trong đội, hỏi VPBank qua kênh Q&A, cập nhật BRD, thay `roi_model.py`, làm 2 trang slide tài chính, rà nhất quán số (mục 7).

## 2. Đánh giá 7 thay đổi của v2.1

Bảng theo mục 2 của đề xuất v2.1.

| # | Thay đổi trong v2.1 | Đánh giá | Lý do (kèm số) | Sửa trong v2.2 |
| :-: | :--- | :--- | :--- | :--- |
| 1 | CASA: tỷ lệ chuyển đổi 100% → 50%; 50% × 35 triệu × 3,5% = 612.500 đồng/cửa hàng/năm | Chấp nhận có sửa | Đúng hướng siết giả định, nhưng v2.1 không nêu cơ chế. 50% không có cơ chế chuyển dòng tiền sàn/COD về VPBank là con số rời. Rủi ro tính trùng với khách đã nhận tiền về VPBank (`tu_lieu_tai_chinh_v2_2/ra_soat_leader.md` H2). Lợi ích phải là phần tăng thêm ròng so với nhóm đối chứng (`tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 3). | Giữ 50% × 35 triệu × 3,5% = 612.500 đồng (Cơ sở); Thấp 20% × 15 triệu × 3,0% = 90.000 đồng; Cao 65% × 50 triệu × 3,5% = 1.137.500 đồng. Cơ chế: chuyển dòng tiền sàn/COD về tài khoản VPBank để đối soát tự động bằng sao kê; số dư tăng thêm là phần chuyển từ ngân hàng khác; đo so với nhóm đối chứng ngẫu nhiên. Cần xác nhận: spread 3,5% (Ban ALCO/FTP) |
| 2 | Acquiring: thêm 40% × 30 triệu/tháng × 12 × 0,10% = 144.000 đồng/cửa hàng/năm | Chấp nhận có sửa | Đúng là bù khoảng trống Mục 6.3 đề bài, nhưng 40% áp cho toàn bộ doanh thu. Doanh thu qua sàn và COD không đi qua acquiring ngân hàng; chỉ phần bán ngoài sàn mới là cơ hội. Người bán quen VietQR tĩnh miễn phí (`tu_lieu_tai_chinh_v2_2/ra_soat_leader.md` H1; `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 2). | Chỉ tính phần bán ngoài sàn: Cơ sở 20% × 30 triệu × 12 × 0,10% = 72.000 đồng; Thấp 10% × 20 triệu × 12 × 0,08% = 19.200 đồng; Cao 30% × 40 triệu × 12 × 0,12% = 172.800 đồng. Cơ chế: VietQR động hoặc tài khoản ảo theo đơn để tự đối soát (đề bài ghi chú ngân hàng). Cần xác nhận: tỷ lệ dùng và doanh số ngoài sàn (Trung tâm Thẻ & Thanh toán) |
| 3 | Tách tiết kiệm vận hành VPBank (+300.000 đồng) và tín dụng (+1.260.000 đồng) khỏi Cơ sở, đưa thành tầng 2 và tầng 3 | Chấp nhận và làm triệt để hơn | Đúng hướng tách tầng. Chưa triệt để: v2.1 vẫn đưa NPV +1,21 tỷ đồng (có tiết kiệm vận hành) và +6,41 tỷ đồng (có tín dụng) vào bảng tổng hợp (mục 5.6). Tín dụng chưa trừ tổn thất dự kiến, vốn và xác suất (H4). Tiết kiệm vận hành không nêu ngân hàng tiết kiệm việc gì, không có nguồn (H5). | Cả hai ra khỏi bảng NPV và mọi bảng kết quả. Tiết kiệm vận hành chỉ đo ở thí điểm (KPI-18). Tín dụng là lộ trình, cần trừ tổn thất dự kiến và vốn; đề bài coi là ý tưởng lộ trình, không thuộc MVP (ghi chú ngân hàng) |
| 4 | CapEx 7,5 tỷ → 1,5 tỷ (năm 0) + 0,5 tỷ (năm 2) = 2,0 tỷ; hướng nhúng lên hạ tầng VPBank | Chấp nhận hướng nhúng, không chấp nhận mức | Hướng nhúng đúng. Mức thấp so với chuẩn: CapEx thí điểm 2,0–3,2 tỷ; kết nối 6 nguồn 0,4–0,8 tỷ; 12 MM thiếu BA/QA/PM/DevOps so với 16–24 MM (`tu_lieu_tai_chinh_v2_2/research_chi_phi.md`; E3). Mốc 7,5 tỷ của BRD v1.1 nằm trong khoảng phương án độc lập thuê ngoài 5,1–7,8 tỷ. | Thí điểm 2,5 tỷ (bóc tách: 18 MM × 65 triệu = 1,17 tỷ; tích hợp 0,6 tỷ; an toàn thông tin cấp độ 3, pentest, DPIA, Luật AI, UAT 0,4 tỷ; hạ tầng 0,15 tỷ; triển khai, đào tạo 0,15 tỷ). Mở rộng 0,8 tỷ (kết nối 6 nguồn 0,6 tỷ; nâng tải 0,2 tỷ), chi tại t = 1, quyết định tại cổng. Tổng 3,3 tỷ. Điều kiện: VPBank cho dùng chung hạ tầng (GA-08) |
| 5 | OpEx cố định co giãn 600 / 800 / 1.200 triệu đồng/năm; biến phí 200.000 đồng/cửa hàng (40k AI + 60k cloud + 100k hỗ trợ) | Chấp nhận hướng co giãn, không chấp nhận mức | Hướng co giãn theo quy mô đúng. Mức thấp so với chuẩn: OpEx cố định 800–1.200 / 1.200–1.800 / 1.800–2.800 triệu đồng; FTE vận hành 1 → 2–3 so với 0,4 → 1,0; hỗ trợ 200–500 nghìn đồng; LLM 45–120 nghìn đồng, giá Flash tăng gấp đôi từ 01/01/2027 (`tu_lieu_tai_chinh_v2_2/research_chi_phi.md`; E3). OpEx cố định không tăng ở kịch bản Cao (8.000 cửa hàng). | OpEx cố định = phần nền + phần theo cửa hàng hoạt động: Thấp 1,0 tỷ + 180.000 đồng; Cơ sở 0,8 tỷ + 150.000 đồng; Cao 0,7 tỷ + 120.000 đồng. Biến phí: 350.000 / 300.000 / 250.000 đồng. Cơ sở 300.000 đồng gồm LLM 80.000 + cloud 60.000 + hỗ trợ 160.000 |
| 6 | Tệp Pilot 2.500 và Scale-up 10.000; dùng 20% / 50% / 80% làm 3 kịch bản (Thấp/Cơ sở/Cao) | Không chấp nhận | Phụ lục B ghi "Năm 1: 20%, năm 2: 50%, năm 3: 80%" là lộ trình áp dụng theo năm trên tệp mục tiêu, không phải 3 kịch bản (E1; `tu_lieu_tai_chinh_v2_2/ra_soat_leader.md`). Tệp 10.000 ≈ 3,3% của gần 300.000 khách Shop Thịnh Vượng (VnExpress 03/07/2026) là tỷ lệ trên toàn bộ khách hộ kinh doanh, không phải trên phân khúc đủ điều kiện; hộ kinh doanh nhỏ không cùng hồ sơ kinh tế với SME; tệp 10.000 trùng mức Cao (khoảng 9.600) của phễu GA-01 (E5). | Một tệp N = 10.000, lộ trình 20% / 50% / 80% (2.000 / 5.000 / 8.000 cửa hàng năm 1/2/3; số cửa hàng là bình quân năm). Kịch bản Thấp/Cơ sở/Cao thay đổi giá trị mỗi cửa hàng và chi phí. Độ nhạy N = 2.500 (chỉ SME). Định nghĩa tệp: khách SME và hộ kinh doanh bán đa kênh (≥ 2 kênh), dòng tiền bán hàng ≥ 100 triệu đồng/tháng; N = 2.500 SME theo phễu GA-01 + 7.500 hộ ≈ 2,5% của gần 300.000 khách (giả định). Cần xác nhận: VPBank đếm tệp đủ điều kiện (cổng 0) |
| 7 | Biên đóng góp trên cửa hàng, FTE SME tách riêng (156 giờ × 1.760 giờ/FTE); Stage-Gate 4 cổng | Chấp nhận; cổng phải thiết kế lại | Biên đóng góp và FTE tách riêng đúng. Cổng sai: Gate 3 "HOẶC" cho qua bằng Acquiring 30% mà NPV −4,48 tỷ đồng; Gate 2 yêu cầu biên đóng góp ≥ 300.000 đồng trong khi hòa vốn cần lợi ích 854.551 đồng (biên 654.551 đồng); Gate 2 và Gate 3 vòng tròn (E2). Cổng cuối năm 1 nhưng năm 2 đã bằng 5 lần thí điểm; CapEx mở rộng quyết định ở t = 1 nhưng chiết khấu ở t = 2 (`tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 3). | Một quy tắc cổng nhìn về phía trước, bỏ "HOẶC": giá trị ngân hàng tăng thêm ≥ 648.494 đồng/cửa hàng hoạt động/năm (biên đóng góp ≥ 348.494 đồng), đo so với nhóm đối chứng ngẫu nhiên từ ngày đầu. Cổng 1 tại tháng 9 năm 1, trên 6 tháng dữ liệu. CapEx mở rộng chi tại t = 1. Thêm cổng 0 trước CapEx. Biên đóng góp v2.2: −240.800 / +384.500 / +1.060.300 đồng |

## 3. Lỗi và rủi ro bổ sung

Mã L-xx dùng trong báo cáo này; nguồn ghi theo `tu_lieu_tai_chinh_v2_2/ra_soat_leader.md` (E, H, M), `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` (phản biện vòng 1, vòng 2) và `tu_lieu_tai_chinh_v2_2/research_chi_phi.md`.

| Mã | Mức độ | Mô tả | Bằng chứng | Hệ quả |
| :--- | :--- | :--- | :--- | :--- |
| L-01 | Nghiêm trọng | Cổng Gate 3 dùng "HOẶC": qua cổng chỉ bằng Acquiring 30%, hoặc CASA 40% × 25 triệu; Gate 2 và Gate 3 vòng tròn | E2; v2.1 mục 7.1; phản biện vòng 1. NPV −4,48 tỷ đồng khi chỉ đạt Acquiring 30%; −3,03 tỷ đồng khi CASA 40% × 25 triệu | Cổng không chặn lỗ; giải ngân 0,5 tỷ mở rộng khi dự án vẫn lỗ |
| L-02 | Nghiêm trọng | Hiểu sai Phụ lục B: 20% / 50% / 80% là lộ trình theo năm, không phải 3 kịch bản | E1; `docs/de-bai/DE_BAI_V2_tieng_viet.md` Phụ lục B ("Năm 1: 20%, năm 2: 50%, năm 3: 80%"); v2.1 mục 2 dòng #6 | Kịch bản Thấp/Cao không có cơ sở đề bài; với chi phí v2.1, tệp 2.500 cho NPV −2,33 tỷ đồng và tệp 10.000 cho +2,46 tỷ đồng |
| L-03 | Nghiêm trọng | Chi phí thấp so với chuẩn thị trường | E3; `tu_lieu_tai_chinh_v2_2/research_chi_phi.md`: CapEx thí điểm 2,0–3,2 tỷ so với 1,5 tỷ; kết nối 0,4–0,8 tỷ so với 0,3 tỷ; OpEx cố định 800–1.200 / 1.200–1.800 / 1.800–2.800 triệu so với 600 / 800 / 1.200; hỗ trợ 200–500 nghìn so với 100 nghìn; LLM 45–120 nghìn so với 40 nghìn, giá Flash tăng từ 01/01/2027 | NPV bị đánh giá cao hơn thực tế; rủi ro vỡ dự toán khi triển khai |
| L-04 | Nghiêm trọng | Thiếu doanh thu thu hồi cho cửa hàng; đề bài 8.2 nêu "doanh thu thu hồi" trong lợi ích kỳ vọng | E4; `docs/de-bai/DE_BAI_V2_tieng_viet.md` mục 8.2 | Hồ sơ nộp thiếu một cấu phần lợi ích được chấm; mô tả giá trị sản phẩm không đủ |
| L-05 | Nghiêm trọng | Tệp 10.000 thiếu căn cứ phân khúc: 3,3% tính trên toàn bộ gần 300.000 khách Shop Thịnh Vượng, không trên phân khúc đủ điều kiện; dùng thông số SME cho hộ kinh doanh; trùng mức Cao của phễu GA-01 | E5; nền 200.000 SME (BCTN 2025, S-22) và gần 300.000 khách Shop Thịnh Vượng (VnExpress 03/07/2026) có nguồn (`tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 1); tỷ lệ lọc là giả định | Quy mô dự án không đủ cơ sở; dấu NPV phụ thuộc tệp |
| L-06 | Cao | Acquiring tính trên toàn bộ doanh thu: doanh thu sàn và COD không đi qua acquiring; người bán dùng VietQR tĩnh miễn phí | H1; `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 2 | 144.000 đồng/cửa hàng/năm bị tính cao; chỉ phần bán ngoài sàn là cơ hội |
| L-07 | Cao | CASA 50% không có cơ chế; tiền sàn chỉ nằm lại vài ngày; rủi ro tính trùng với khách đã nhận tiền về VPBank | H2; `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 2: tiền vào số dư sau 2–4 ngày làm việc | 612.500 đồng/cửa hàng/năm chưa có cơ chế kiểm chứng; rủi ro tính trùng lợi ích |
| L-08 | Cao | Nguồn không kiểm chứng: COF 4,51% → 6,31%; NIM 4,48% → 4,19%; tín chấp 9,4%; bình quân CASA 19,6% | H3; `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 1: không tìm thấy nguồn hoặc không kiểm chứng được; nguồn thứ cấp ghi NIM 4,80%; báo cáo ghi 5,27% là COF bình quân | Mất độ tin cậy phần đặt vấn đề; rủi ro bị gắn lỗi dẫn nguồn |
| L-09 | Cao | Tín dụng P2 trình bày NPV +6,41 tỷ đồng, chưa trừ tổn thất dự kiến, vốn, xác suất | H4; phản biện vòng 1; `docs/de-bai/DE_BAI_V2_tieng_viet.md` ghi chú ngân hàng coi tín dụng là ý tưởng lộ trình | Bị coi là tô hồng; vượt phạm vi MVP |
| L-10 | Cao | Tiết kiệm vận hành 3 giờ × 100.000 đồng không rõ ngân hàng tiết kiệm việc gì, không có nguồn | H5; phản biện vòng 1; +1,21 tỷ đồng trong v2.1 mục 5.3 | Lợi ích không kiểm chứng được; làm đẹp NPV Cơ sở |
| L-11 | Cao | Cạnh tranh: phần mềm bán hàng đã có đối soát COD/sàn; ngân hàng khác tặng hoặc giảm giá phần mềm | H6; `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 2: Sapo 170–449 nghìn, KiotViet 250–490 nghìn, Nhanh.vn 250–750 nghìn đồng/tháng; MB mSeller miễn phí; Techcombank giảm 50% MISA/Sapo | Luận điểm "miễn phí" không phải khác biệt; định vị sản phẩm phải dựa trên dữ liệu sao kê, xử lý ngoại lệ có phê duyệt, bằng chứng khiếu nại |
| L-12 | Cao | Lợi ích tính gộp trong khi chi phí tính phần tăng thêm | Phản biện vòng 1; v2.1 mục 4 và 5 | Lệch nguyên tắc; NPV bị đánh giá cao |
| L-13 | Cao | Thời điểm: cổng cuối năm 1 nhưng năm 2 đã bằng 5 lần thí điểm; CapEx mở rộng quyết định ở t = 1 nhưng chiết khấu ở t = 2 | Phản biện vòng 1; v2.1 mục 5.2 và 7.1 | Dòng tiền năm 2 không khớp thời điểm quyết định cổng |
| L-14 | Trung bình | Mâu thuẫn định vị với GA-08 của BRD: BRD coi nhúng NEOBiz là lộ trình, v2.1 lấy làm cơ sở tính CapEx thấp | GA-08 trong BRD; v2.1 mục 4.1 và 7.2 | Cơ sở CapEx mâu thuẫn tài liệu nộp; rủi ro phải quay về phương án độc lập |
| L-15 | Trung bình | Trùng chức năng với Shop Thịnh Vượng Pro; phạm vi đối soát của sản phẩm này chưa kiểm chứng | Shop Thịnh Vượng Pro quảng bá "đối soát thời gian thực" (`tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 2); v2.1 không nêu khác biệt | Bị hỏi về trùng lặp; cần nêu phần DOSANA bổ sung |
| L-16 | Trung bình | Văn phong trái quy ước: emoji, từ cường điệu ("tuyệt đối", "cực sâu", "hoàn toàn khả thi", "kiểm chứng được 100%"), mã ASM-xx/BTC-xx thay GA-xx/S-xx, nêu tên cá nhân | M1; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 1 và 2; đề xuất v2.1 mục 0, 3, 8 | Trừ điểm trình bày; khó đối chiếu mã định danh |
| L-17 | Trung bình | Dẫn file không có trong repo: `Mentor-buoi-2-H4B.md`, `AI_ARCHITECTURE_FLOW.md`; "lệch số bị trừ 10–20 điểm" chưa kiểm chứng | M2; `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 1 | Nguồn không kiểm tra được; nội dung góp ý mentor cần dẫn đúng nội dung, không dẫn tên file |
| L-18 | Trung bình | Hoàn vốn "Q1 năm 4" nằm ngoài thời hạn 3 năm | M3; v2.1 mục 5.2 | Ngoại suy ngoài khung phân tích |
| L-19 | Trung bình | Hạn mức fair-use 1.500 đơn/tháng, 100 lượt AI chưa có trong đặc tả chức năng | M4; đề xuất v2.1 mục 4.3 | Tham số vận hành không truy vết được vào BRD |
| L-20 | Trung bình | Lỗ tối đa ghi "khóa ở 1,5 tỷ" trong khi NPV dừng là −2,04 tỷ đồng | Phản biện vòng 1; v2.1 mục 8 câu 1 | Trình bày sai mức lỗ |

## 4. Kiểm chứng nguồn số liệu

Nguồn: `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 1 (kiểm chứng 18/12/2026).

| Số liệu v2.1 | Kết quả | Xử lý |
| :--- | :--- | :--- |
| CASA ngân hàng mẹ 111.000 tỷ đồng, +15% YTD, tỷ lệ 14,1% (Q3/2026) | Đúng (Thời báo Tài chính Việt Nam, 10/12/2026). TCBS cùng kỳ ghi 12,3% | Ghi rõ phạm vi (ngân hàng mẹ hay hợp nhất); không dùng làm tham số mô hình v2.2 |
| Bình quân CASA 26 ngân hàng niêm yết 19,6% | Không tìm thấy nguồn; bài báo ghi 5,27% là COF bình quân | Bỏ khỏi phần đặt vấn đề |
| COF 4,51% → 6,31%; NIM 4,48% → 4,19% | Không kiểm chứng được; một nguồn thứ cấp ghi NIM Q3/2026 4,80% | Bỏ; v2.2 không dùng COF 6,31%; spread 3,5% ghi là giả định, cần Ban ALCO/FTP xác nhận |
| Tín chấp 9,4%, có tài sản bảo đảm 90,6%; nợ nhóm 2 +28 bps | Không kiểm chứng được; nguồn tìm được ghi nợ nhóm 2 đạt 43.182 tỷ đồng (vnbusiness, 27/10/2026) | Bỏ khỏi mô hình |
| Khoảng 200.000 SME | Có nguồn (BRD S-22: Báo cáo thường niên VPBank 2025) | Dùng làm nền phễu GA-01 (2.500 SME) |
| NEOBiz > 100.000 doanh nghiệp | Một phần (BRD S-23: CafeF 15/11/2025, VPBank tự công bố) | Không dùng làm tham số |
| Gần 300.000 khách Shop Thịnh Vượng | Có nguồn (VnExpress 03/07/2026). Nguồn khác: hơn 74.000 người dùng sau 5 tháng ra mắt (04/2025) | Dùng cho 7.500 hộ kinh doanh ≈ 2,5% (giả định); Cần xác nhận: VPBank (cổng 0) |
| Biểu phí 01/08/2026: VietQR Pay 0,3%; Global 0,6%; thẻ ghi nợ nội địa 0,7%; SmartPOS 200.000 đồng/tháng (miễn ≥ 60 triệu); SoftPOS 50.000 đồng/tháng (miễn ≥ 100 triệu); EcomPay nội địa 0,7% + 1.500 đồng/giao dịch | Đúng (PDF biểu phí VPBank, thông báo 24/07/2026). Mốc "ưu đãi 0% hết 26/11/2026" chỉ thấy trên báo | Dùng biên ròng 0,10% (giả định) sau phí chuyển mạch, thiết bị, ưu đãi; không dùng phí gộp |
| Dự trữ bắt buộc 3% | Ghi chú: VPBank được giảm 50% từ 02/2026 do nhận chuyển giao bắt buộc | Không dùng 3% cho VPBank |
| NQ 198/2025/QH15; Luật 91/2025/QH15 + NĐ 356/2025; Luật AI 134/2025/QH15 (hiệu lực 01/03/2026) + NĐ 142/2026; NĐ 117/2025; NĐ 141/2026; TT 25/2025; TT 15/2024 | Đúng (nguồn thứ cấp: PwC, EY, Tilleke, luatvietnam) | Giữ ở phần pháp lý; không đưa vào mô hình |
| MAS SAFR (03/07/2026), MAS AI Risk Management Guidelines (07/10/2026), Fed SR 26-2 (17/04/2026), MAS FEAT (2018) | Đúng | Chỉ giữ ở phần kiểm soát AI |
| Bán lẻ trực tuyến ~32 tỷ USD (~12% bán lẻ 2025) | Đúng (Bộ Công Thương) | Giữ ở phần thị trường |
| Shopee 56,04% + TikTok Shop 41,31% = 97,35% | Đúng, sửa cách gọi: metric cả năm 2025 là "doanh số", không phải GMV; Q3/2026 là 50,6% và 47,7% | Sửa thuật ngữ và kỳ |
| QR +50,94% số lượng, +124,06% giá trị | Đúng (NHNN, 2025 so với 2024; vneconomy 02/02/2026) | Giữ |
| 79,5% SME chưa vay chính thức | Suy ra từ FiinGroup 08/2026: 20,5% doanh nghiệp nhỏ và vừa tiếp cận vốn vay | Ghi là số suy ra, không ghi là khảo sát |
| 66% merchant tin ngân hàng hơn PayTech | Đúng, sửa năm: Capgemini World Payments Report, công bố 25/09/2025 | Sửa năm |
| "Lệch số giữa tài liệu bị trừ 10–20 điểm" | Không kiểm chứng được; không có sổ tay vòng 2 trong repo | Bỏ câu này |
| File dẫn chiếu `Mentor-buoi-2-H4B.md`, `AI_ARCHITECTURE_FLOW.md` | Không có trong repo; góp ý mentor 17/12 có thật: hỏi "vì sao là 7 tỷ" và gợi ý thu phí theo lượng dùng | Dẫn nội dung, không dẫn tên file; ghi rõ tài liệu không có trong repo |

## 5. Mô hình v2.2

### 5.1. Tệp và lộ trình

- Tệp mục tiêu chính N = 10.000. Định nghĩa: khách SME và hộ kinh doanh của VPBank bán hàng hóa đa kênh (sàn, COD, ví; ≥ 2 kênh), dòng tiền bán hàng ≥ 100 triệu đồng/tháng. Sàn doanh thu tạo hồ sơ kinh tế đồng nhất (`tu_lieu_tai_chinh_v2_2/v22_tham_so.md` mục 1).
- Thành phần tệp: 2.500 SME theo phễu GA-01 (nền 200.000 SME, Báo cáo thường niên 2025, S-22) + 7.500 hộ kinh doanh ≈ 2,5% của gần 300.000 khách Shop Thịnh Vượng (VnExpress 03/07/2026; tỷ lệ 2,5% là giả định). Cần xác nhận: VPBank đếm tệp đủ điều kiện (cổng 0).
- Lộ trình theo Phụ lục B: năm 1 = 20%, năm 2 = 50%, năm 3 = 80% của N; tương ứng 2.000 / 5.000 / 8.000 cửa hàng. Số cửa hàng là bình quân năm. Năm 1 là đợt thí điểm.
- Thời hạn 3 năm sau go-live, chiết khấu 12%/năm. Kịch bản Thấp/Cơ sở/Cao thay đổi giá trị mỗi cửa hàng và chi phí, không đổi lộ trình.
- Độ nhạy tệp: N = 2.500 (chỉ SME).
- Tệp: `docs/review/mo_hinh_tai_chinh_v2_2.py`; đầu ra `tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`; tham số và quyết định `tu_lieu_tai_chinh_v2_2/v22_tham_so.md` (nguồn sự thật mọi số của v2.2).

### 5.2. Lợi ích ngân hàng

Chỉ tính phần tăng thêm ròng, cùng cách tính với chi phí tăng thêm.

| Tham số | Thấp | Cơ sở | Cao | Cơ chế / căn cứ |
| :--- | ---: | ---: | ---: | :--- |
| Tỷ lệ cửa hàng chuyển dòng tiền sàn/COD về tài khoản VPBank | 20% | 50% | 65% | Đối soát tự động chạy trên sao kê VPBank; ngân hàng khác phải tải sao kê thủ công. Đo so với nhóm đối chứng |
| Số dư tăng thêm/cửa hàng chuyển (triệu đồng) | 15 | 35 | 50 | = dòng tiền chuyển từ ngân hàng khác/tháng × số ngày giữ ÷ 30; cơ sở 150 triệu × 7 ngày |
| Spread CASA ròng | 3,0% | 3,5% | 3,5% | Giả định; Cần xác nhận: Ban ALCO/FTP. Không dùng COF 6,31% |
| Tỷ lệ dùng VietQR động/tài khoản ảo theo đơn cho phần bán ngoài sàn | 10% | 20% | 30% | Doanh thu sàn và COD không đi qua acquiring; v2.1 dùng 40% |
| Doanh số ngoài sàn qua VPBank/tháng (triệu đồng) | 20 | 30 | 40 | Giả định |
| Biên ròng acquiring | 0,08% | 0,10% | 0,12% | Sau phí chuyển mạch, thiết bị, ưu đãi; biểu phí gộp 0,3–0,7% (S-20) |
| CASA: tỷ lệ × số dư × spread (đồng/cửa hàng/năm) | 90.000 | 612.500 | 1.137.500 | Tính từ 3 dòng trên |
| Acquiring: tỷ lệ × doanh số × 12 × biên (đồng/cửa hàng/năm) | 19.200 | 72.000 | 172.800 | Tính từ 3 dòng trên |
| Tổng lợi ích ngân hàng/cửa hàng hoạt động/năm (đồng) | 109.200 | 684.500 | 1.310.300 | Tổng hai dòng trên |
| Biến phí/cửa hàng/năm (đồng) | 350.000 | 300.000 | 250.000 | Mục 5.3 |
| Biên đóng góp/cửa hàng/năm (đồng) | −240.800 | +384.500 | +1.060.300 | Lợi ích − biến phí |

- Tiết kiệm vận hành VPBank (3 giờ × 100.000 đồng) và tín dụng (12% × 300 triệu × 3,5%) không vào bảng NPV: tiết kiệm vận hành chỉ đo ở thí điểm (KPI-18); tín dụng là lộ trình, cần trừ tổn thất dự kiến và vốn.
- Kịch bản Thấp có biên đóng góp âm (−240.800 đồng/cửa hàng): càng mở rộng càng lỗ, nên bắt buộc dừng ở cổng.

### 5.3. Chi phí và bóc tách CapEx

| Hạng mục | Thấp | Cơ sở | Cao |
| :--- | ---: | ---: | ---: |
| CapEx thí điểm, t = 0 (tỷ đồng) | 3,0 | 2,5 | 2,0 |
| CapEx mở rộng, quyết định ở cổng, chi t = 1 (tỷ đồng) | 1,0 | 0,8 | 0,6 |
| OpEx cố định: phần nền (tỷ đồng/năm) | 1,0 | 0,8 | 0,7 |
| OpEx cố định: phần theo cửa hàng hoạt động (đồng/cửa hàng/năm) | 180.000 | 150.000 | 120.000 |
| Biến phí/cửa hàng hoạt động/năm (đồng) | 350.000 | 300.000 | 250.000 |

Bóc tách CapEx thí điểm 2,5 tỷ đồng (Cơ sở):

| Hạng mục | Giá trị | Cơ sở |
| :--- | ---: | :--- |
| Lõi đối soát + AI + giao diện | 1,17 tỷ đồng | 18 man-month × 65 triệu đồng (trưởng nhóm/AI 4, BE 5, FE 4, BA 2, QA 3) |
| Tích hợp SSO/RBAC, API sao kê, bộ nạp dữ liệu | 0,6 tỷ đồng | 9 man-month |
| An toàn thông tin cấp độ 3 (TT 50/2024/TT-NHNN), pentest, DPIA, Luật AI, UAT | 0,4 tỷ đồng | Yêu cầu an toàn thông tin cấp độ 3 trở lên |
| Hạ tầng khởi tạo | 0,15 tỷ đồng | Môi trường thí điểm |
| Triển khai, đào tạo | 0,15 tỷ đồng | Kích hoạt và hướng dẫn |
| Tổng | 2,5 tỷ đồng | |

- CapEx mở rộng 0,8 tỷ đồng: kết nối 6 nguồn (Shopee, TikTok Shop, GHTK, GHN/VNPAY, Sapo, KiotViet) 0,6 tỷ đồng + nâng tải 0,2 tỷ đồng.
- Biến phí Cơ sở 300.000 đồng: LLM 80.000 đồng (bảng giá Gemini API đọc 18/12/2026: Flash-Lite 0,25–0,30 USD/1 triệu token vào; Flash 0,75 USD đến 31/12/2026, tăng 1,50 USD từ 01/01/2027) + đám mây 60.000 đồng + hỗ trợ 160.000 đồng.
- Đơn giá man-month: nội bộ 60–80 triệu đồng (ITviec 2025–2026: Tech Lead trung vị 51,8 triệu đồng gộp; hệ số chi phí 1,35–1,55 là ước tính); thuê ngoài 4.500–6.500 USD/MM (Second Talent, Incorp).

### 5.4. Vì sao 7 tỷ

Câu hỏi của mentor 17/12/2026: vì sao là 7 tỷ đồng. Câu trả lời dùng hai phương án cùng khối lượng 27 man-month.

| Phương án | Cấu phần | Kết quả | Trạng thái |
| :--- | :--- | ---: | :--- |
| Nhúng vào kênh số VPBank, nhân sự nội bộ | Thí điểm 2,5 tỷ + mở rộng 0,8 tỷ (18 MM và 9 MM nội bộ; CapEx mở rộng gồm kết nối 6 nguồn và nâng tải) | 3,3 tỷ đồng | Chọn |
| Độc lập, thuê ngoài | 27 MM × 115–170 triệu + hạ tầng, bảo mật riêng 1,0–1,5 tỷ + kiểm thử, pháp lý 0,4–0,6 tỷ + kết nối 0,4–0,8 tỷ + triển khai 0,15–0,3 tỷ | 5,1–7,8 tỷ đồng | Loại |

- Con số 7,5 tỷ đồng của BRD v1.1 nằm trong khoảng phương án độc lập, thuê ngoài.
- Điều kiện phương án chọn: VPBank cho dùng chung hạ tầng (GA-08). Nếu không, dự toán quay về phương án độc lập.
- Cần xác nhận: cho phép dùng chung hạ tầng và phân bổ nhân sự nội bộ (VPBank, Ban CNTT và Ban Tài chính).

### 5.5. Kết quả dòng chính

Dòng chính: N = 10.000, không thu phí, đơn vị tỷ đồng, chiết khấu 12%, 3 năm sau go-live.

| Chỉ tiêu | Thấp | Cơ sở | Cao |
| :--- | ---: | ---: | ---: |
| Tổng lợi ích ngân hàng 3 năm | 1,64 | 10,27 | 19,65 |
| Tổng chi phí 3 năm (gồm CapEx) | 14,95 | 12,45 | 10,25 |
| ROI 3 năm (chưa chiết khấu) | −89,0% | −17,5% | +91,8% |
| NPV | −11,12 | −2,45 | +6,56 |
| NPV nếu dừng ở cổng cuối năm 1 | −4,64 | −2,80 | — |
| Dòng tiền năm 0 / 1 / 2 / 3 | −3,00 / −2,84 / −3,10 / −4,37 | −2,50 / −1,13 / +0,37 / +1,08 | −2,00 / +0,58 / +4,00 / +6,82 |

Dòng tiền năm kịch bản Cơ sở (tỷ đồng):

| Chỉ tiêu | Năm 0 | Năm 1 (2.000 cửa hàng) | Năm 2 (5.000 cửa hàng) | Năm 3 (8.000 cửa hàng) | Tổng |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Lợi ích ngân hàng (684.500 đồng × cửa hàng) | — | 1,37 | 3,42 | 5,48 | 10,27 |
| CapEx | 2,50 | 0,80 | — | — | 3,30 |
| OpEx cố định (0,8 tỷ + 150.000 đồng × cửa hàng) | — | 1,10 | 1,55 | 2,00 | 4,65 |
| Biến phí (300.000 đồng × cửa hàng) | — | 0,60 | 1,50 | 2,40 | 4,50 |
| Tổng chi phí | 2,50 | 2,50 | 3,05 | 4,40 | 12,45 |
| Dòng tiền ròng | −2,50 | −1,13 | +0,37 | +1,08 | −2,18 |
| Dòng tiền chiết khấu 12% | −2,50 | −1,01 | +0,30 | +0,77 | NPV −2,45 |

- Hòa vốn toàn dự án Cơ sở: lợi ích ngân hàng ≥ 897.914 đồng/cửa hàng/năm, hoặc tệp ≥ 19.101 cửa hàng.
- Cổng cuối năm 1 (nhìn về phía trước, chi phí thí điểm coi là đã chi): giá trị ngân hàng tăng thêm đo được ≥ 648.494 đồng/cửa hàng hoạt động/năm (biên đóng góp ≥ 348.494 đồng). Cơ sở 684.500 đồng qua cổng. NPV toàn dự án vẫn −2,45 tỷ đồng vì chi phí thí điểm đã chi.
- Lỗ tối đa có cổng chặn: −4,64 tỷ đồng (Thấp, dừng cuối năm 1). Kịch bản Thấp có biên đóng góp âm (−240.800 đồng/cửa hàng).

### 5.6. Giả thuyết phí theo lượng dùng

Đây là dòng giả thuyết, không phải dòng chính. Nguồn: góp ý mentor 17/12/2026.

- Cách tính: miễn phí đến 300 đơn đối soát/tháng; vượt mức 200 đồng/đơn (gồm AI). Miễn toàn bộ phí cho cửa hàng đã chuyển dòng tiền về VPBank ("trả bằng CASA hoặc trả phí").
- Tham số: tỷ lệ cửa hàng chưa chuyển CASA có đơn vượt mức 60% / 80% / 90%; số đơn tính phí bình quân 100 / 200 / 400 đơn/tháng; phí bình quân 115.200 / 192.000 / 302.400 đồng/cửa hàng hoạt động/năm. Phí làm giảm 10% số cửa hàng hoạt động. Mức sẵn lòng trả là KPI thí điểm. So sánh: phần mềm bán hàng đa kênh 170–750 nghìn đồng/tháng (`tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 2).

| Chỉ tiêu (N = 10.000, tỷ đồng) | Thấp | Cơ sở | Cao |
| :--- | ---: | ---: | ---: |
| Lợi ích ngân hàng/cửa hàng/năm (gồm phí, đồng) | 224.400 | 876.500 | 1.612.700 |
| Phí bình quân/cửa hàng/năm (đồng) | 115.200 | 192.000 | 302.400 |
| Biên đóng góp/cửa hàng/năm (đồng) | −125.600 | +576.500 | +1.362.700 |
| Tổng lợi ích 3 năm | 3,03 | 11,83 | 21,77 |
| Tổng chi phí 3 năm | 14,15 | 11,78 | 9,70 |
| ROI 3 năm (chưa chiết khấu) | −78,6% | +0,5% | +124,6% |
| NPV | −9,45 | −0,73 | +8,61 |
| Dòng tiền năm 0 / 1 / 2 / 3 | −3,00 / −2,55 / −2,38 / −3,20 | −2,50 / −0,83 / +1,12 / +2,27 | −2,00 / +0,94 / +4,89 / +8,25 |
| NPV nếu dừng ở cổng cuối năm 1 | −4,38 | −2,53 | — |
| Tệp hòa vốn | Không | 11.669 | 3.288 |

- Lý do không đưa vào dòng chính: (1) phí theo lượng dùng được nêu sau khi mentor hỏi, đưa vào dòng chính làm NPV đổi dấu, dễ bị coi là chỉnh số (phản biện vòng 2); (2) phí chỉ đánh vào nhóm chưa chuyển CASA nên chồng lấn cơ chế CASA; (3) mức sẵn lòng trả chưa đo, chỉ đo ở thí điểm; (4) dòng chính phản ánh hướng VPBank miễn phí phần lõi để kéo CASA và bán chéo.
- Giả thuyết này vẫn làm NPV Cơ sở âm (−0,73 tỷ đồng) và không thay đổi kết luận về cổng.

### 5.7. Độ nhạy

Độ nhạy tệp (N = 2.500, chỉ SME, không phí):

| Kịch bản | Lợi ích/cửa hàng/năm (đồng) | NPV (tỷ đồng) | Tổng lợi ích 3 năm | Tổng chi phí 3 năm | ROI 3 năm |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Thấp | 109.200 | −7,50 | 0,41 | 8,99 | −95,4% |
| Cơ sở | 684.500 | −4,46 | 2,57 | 7,39 | −65,3% |
| Cao | 1.310.300 | −1,52 | 4,91 | 6,09 | −19,3% |

- Với N = 2.500, hòa vốn cần lợi ích ≥ 2.241.657 đồng/cửa hàng/năm; cổng cuối năm 1 cần ≥ 1.243.976 đồng (biên đóng góp ≥ 943.976 đồng); dừng ở cổng: Thấp −4,08 tỷ đồng, Cơ sở −3,11 tỷ đồng.
- Độ nhạy một biến, Cơ sở, N = 10.000, không phí:

| Thay đổi | NPV (tỷ đồng) |
| :--- | ---: |
| Spread CASA 2,5% | −4,45 |
| Tỷ lệ chuyển CASA 40% | −3,85 |
| Số dư tăng thêm 25 triệu đồng | −4,45 |
| CapEx thí điểm 3,2 tỷ đồng | −3,15 |
| Biến phí 200.000 đồng/cửa hàng/năm | −1,30 |

### 5.8. Cổng kiểm soát

| Cổng | Thời điểm | Điều kiện GO | Nếu không đạt |
| :--- | :--- | :--- | :--- |
| Cổng 0 | Trước CapEx thí điểm | VPBank đếm được tệp đủ điều kiện ≥ 10.000 theo định nghĩa mục 5.1; VPBank đồng ý dùng chung hạ tầng (GA-08) | Thu nhỏ thí điểm theo tệp thật hoặc không làm |
| Cổng 1 | Tháng 9 năm 1, trên 6 tháng dữ liệu; nhóm đối chứng ngẫu nhiên từ ngày đầu | (i) giá trị ngân hàng tăng thêm ≥ 648.494 đồng/cửa hàng/năm so với nhóm đối chứng (tính lại theo số hoạt động thật); (ii) 0 sai lệch số tiền vượt hậu kiểm, 0 rò rỉ dữ liệu, đồng ý fail-closed; (iii) giữ chân 90 ngày ≥ 60% | Không chi CapEx mở rộng; dừng |

- Nhóm đối chứng: khách Shop Thịnh Vượng Pro/NEOBiz không dùng DOSANA.
- Kết quả dừng ở cổng: Thấp −4,64 tỷ đồng; Cơ sở −2,80 tỷ đồng. Lỗ tối đa −4,64 tỷ đồng.
- Cổng bỏ quy tắc "HOẶC" của v2.1; điều kiện đo trên giá trị tăng thêm so với nhóm đối chứng, không dùng chỉ tiêu nội bộ vòng tròn.

### 5.9. Lợi ích cửa hàng

Báo riêng, không cộng vào NPV ngân hàng.

| Chỉ tiêu | Thấp | Cơ sở | Cao | Căn cứ |
| :--- | ---: | ---: | ---: | :--- |
| Giờ đối soát tiết kiệm/cửa hàng/năm | 156 | 156 | 156 | 6 giờ/tuần (Phụ lục B) × giảm 50% (giả định) |
| Tổng giờ tiết kiệm, N = 10.000 (15.000 lượt cửa hàng-năm) | — | 2.340.000 giờ | — | 15.000 × 156 |
| FTE-năm, N = 10.000 | 1.330 | 1.330 | 1.330 | 2.340.000 ÷ 1.760 giờ/FTE-năm |
| Tỷ lệ tiền thu hồi trên doanh thu tháng | 0,05% | 0,1% | 0,2% | Giả định |
| Tiền thu hồi/cửa hàng/năm (triệu đồng) | 0,9 | 1,8 | 3,6 | Doanh thu tháng 150 triệu đồng |
| Tổng tiền thu hồi, N = 10.000 (tỷ đồng) | 13,5 | 27,0 | 54,0 | 15.000 lượt cửa hàng-năm |

- Tiền thu hồi chỉ gồm khoản mất đã xác nhận (phí sai, COD quá hạn đã xác nhận, hoàn thiếu), không gồm tiền đang về trong hạn. Đo ở thí điểm bằng KPI-14.
- Với N = 2.500: 332 FTE-năm; tiền thu hồi 3,4 / 6,8 / 13,5 tỷ đồng (Thấp/Cơ sở/Cao).
- Cần xác nhận: tỷ lệ thu hồi và doanh thu tháng của cửa hàng (Đo ở thí điểm, KPI-14).

### 5.10. Định vị so với Shop Thịnh Vượng Pro

- DOSANA là bộ xử lý ngoại lệ và khiếu nại bên trong Shop Thịnh Vượng Pro/NEOBiz, không phải sản phẩm cạnh tranh.
- Sản phẩm sẵn có khớp tiền vào tài khoản VPBank. DOSANA bổ sung: số tiền ròng và ngày tiền về theo hợp đồng (Phụ lục A); tách khoản chi trả gộp của sàn, COD, ví theo đơn; nguyên nhân gốc; bằng chứng khiếu nại; phê duyệt.
- Định vị này là căn cứ dùng chung hạ tầng (CapEx thấp) và tiếp cận khách qua kênh sẵn có.
- Cần xác nhận: phạm vi đối soát hiện tại của Shop Thịnh Vượng Pro (VPBank); nguồn công khai ghi sản phẩm quảng bá "đối soát thời gian thực", phạm vi chưa kiểm chứng (`tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 2).

## 6. Tác động lên sản phẩm nộp

| Sản phẩm | Phần bị ảnh hưởng | Thay đổi cần làm |
| :--- | :--- | :--- |
| BRD v1.1 | Mục 2.2 phân khúc và phễu GA-01 | Phễu GA-01 giữ 2.500 SME; bổ sung tệp hộ kinh doanh đủ điều kiện (dòng tiền ≥ 100 triệu đồng/tháng, ≥ 2 kênh) và tệp N = 10.000; nêu cổng 0 |
| BRD v1.1 | Mục 13 (Mô hình tài chính) | Thay bằng Phụ lục A.1 của báo cáo này |
| BRD v1.1 | Phụ lục B | Thay Phụ lục B.2–B.3 bằng Phụ lục A.2; giữ lộ trình 20% / 50% / 80% của đề bài |
| BRD v1.1 | GA-01, GA-03, GA-04, GA-08 | GA-01 sửa định nghĩa tệp; GA-03, GA-04 thay bằng tham số chi phí v2.2 (nhân sự nội bộ 65 triệu đồng/MM, OpEx cố định theo nền + cửa hàng); GA-08 ghi điều kiện dùng chung hạ tầng là cổng 0 |
| BRD v1.1 | RR-04 | Cập nhật rủi ro chi phí và rủi ro tệp: nêu chuẩn chi phí, điều kiện GA-08, cổng 0 và cổng 1 |
| BRD v1.1 | Danh mục nguồn | Bỏ nguồn không kiểm chứng (COF, NIM, 19,6%, 90,6/9,4); thêm nguồn có ngày: Thời báo Tài chính Việt Nam 10/12/2026, VnExpress 03/07/2026, biểu phí 24/07/2026, bảng giá Gemini API 18/12/2026; bỏ dẫn file không có trong repo |
| Slide Project Overview 1–2 trang tài chính (`docs/de-bai/DE_BAI_V2_tieng_viet.md` mục 8.2) | CapEx, OpEx, lợi ích kỳ vọng, ROI 3 kịch bản | Dùng bảng kết quả 3 kịch bản dòng chính không phí; nêu lỗ tối đa có cổng −4,64 tỷ đồng; báo riêng giờ tiết kiệm 1.330 FTE-năm và tiền thu hồi 27 tỷ đồng; ghi tham số Phụ lục B và các giá trị thay đổi |
| `roi_model.py` và `roi_results.json` | Toàn bộ | Thay bằng `docs/review/mo_hinh_tai_chinh_v2_2.py` và `tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`; không giữ hai mô hình song song |
| Bảng tính Excel/Google Sheets | Tab tham số, kết quả, độ nhạy, cổng | Dựng lại theo tham số v2.2; một nguồn số; ghi nguồn và nhãn giả định cho từng ô |
| Business Model Canvas | Khối Doanh thu, Chi phí, Giá trị | Doanh thu: CASA và acquiring phần tăng thêm ròng; chi phí: 3,3 tỷ đồng CapEx, OpEx nền + theo cửa hàng; giá trị: ngoại lệ, bằng chứng khiếu nại, giờ tiết kiệm, tiền thu hồi; phí lượng dùng ghi là giả thuyết |
| M6 (F-24, F-06) | Khuyến nghị kênh, phương án VPBank | Acquiring chỉ tính phần bán ngoài sàn; nêu VietQR động/tài khoản ảo theo đơn; không tính doanh thu sàn/COD qua acquiring; giữ câu "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp" |
| KPI-14 | Đo hiệu quả thu hồi | Gắn với tiền thu hồi 1,8 triệu đồng/cửa hàng/năm (Cơ sở); chỉ khoản mất đã xác nhận |
| KPI-16 | Chuyển đổi CASA | Đo tỷ lệ chuyển dòng tiền sàn/COD về VPBank so với nhóm đối chứng; ngưỡng cổng 1: 648.494 đồng/cửa hàng/năm |
| KPI-17 | Acquiring ngoài sàn | Đo tỷ lệ dùng VietQR động/tài khoản ảo theo đơn ở phần bán ngoài sàn (Cơ sở 20%) |
| KPI-18 | Tiết kiệm vận hành VPBank | Chỉ đo ở thí điểm; không đưa vào NPV |

- Cần xác nhận: mã KPI-14, KPI-16, KPI-17, KPI-18 có trong BRD v1.1 hay cần tạo mới (BA).

## 7. Việc cần làm

| Việc | Vai trò phụ trách | Hạn |
| :--- | :--- | :--- |
| Chốt v2.2 trong đội; không sửa tham số sau khi chốt | Cả đội | 19/12/2026 |
| Hỏi VPBank qua kênh Q&A chính thức: định nghĩa và số lượng tệp đủ điều kiện; spread CASA; cho phép dùng chung hạ tầng; phạm vi Shop Thịnh Vượng Pro | PO/AI | 19/12/2026 |
| Thay `roi_model.py` và `roi_results.json` bằng `docs/review/mo_hinh_tai_chinh_v2_2.py`, `tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`; kiểm tra chạy lại | Dev | 20/12/2026 |
| Cập nhật BRD v1.1: mục 2.2, mục 13, Phụ lục B, GA-01, GA-03, GA-04, GA-08, RR-04, danh mục nguồn; dùng Phụ lục A | BA | 20/12/2026 |
| Làm 2 trang slide tài chính theo mục 8.2 đề bài | Tài chính | 21/12/2026 |
| Cập nhật bảng tính Excel/Google Sheets, Business Model Canvas, M6, KPI-14, KPI-16, KPI-17, KPI-18 | Tài chính, BA | 21/12/2026 |
| Rà nhất quán số giữa BRD, slide, script, bảng tính; kiểm tra không còn số của v2.1 | Cả đội | 22/12/2026 |
| Nộp bài | Cả đội | 23/12/2026 |
| Cập nhật tham số theo trả lời Q&A | BA, Tài chính | Sau khi có trả lời, trước 23/12/2026 |

## 8. Nhật ký phản biện 2 vòng

Nguồn: `tu_lieu_tai_chinh_v2_2/nguon_va_phan_bien.md` mục 3 và 4.

Phản biện vòng 1:

| Điểm | Xử lý trong v2.2 |
| :--- | :--- |
| Tệp mục tiêu không phải tham số Phụ lục B; Phụ lục B chỉ quy định lộ trình 20% / 50% / 80% theo năm | Áp đúng lộ trình trên một tệp; tệp do đội chứng minh và VPBank đếm |
| Cổng Gate 3 dùng "HOẶC": qua cổng chỉ bằng Acquiring 30% vẫn NPV −4,48 tỷ đồng; Gate 2 và Gate 3 vòng tròn | Một quy tắc cổng nhìn về phía trước, đo giá trị tăng thêm so với nhóm đối chứng ngẫu nhiên |
| Chi phí tính phần tăng thêm nhưng lợi ích tính gộp | Lợi ích ngân hàng định nghĩa là phần tăng thêm ròng |
| Thời điểm: cổng cuối năm 1 nhưng năm 2 đã 5 lần thí điểm; CapEx mở rộng quyết định ở t = 1 nhưng chiết khấu ở t = 2 | CapEx mở rộng chi ở t = 1; cổng tháng 9 với 6 tháng dữ liệu |
| Lỗ tối đa ghi "khóa ở 1,5 tỷ" trong khi NPV dừng là −2,04 tỷ đồng | Nêu đúng mức lỗ tối đa: −4,64 tỷ đồng |
| Tín dụng +6,41 tỷ đồng không trừ tổn thất, vốn, không xác suất | Ra khỏi bảng NPV |
| Tiết kiệm vận hành 300.000 đồng áp cho mọi cửa hàng | Ra khỏi bảng NPV, chỉ đo ở thí điểm (KPI-18) |
| Không dựng lại từ đầu 5 ngày trước hạn; sinh mọi bảng từ một script | Giữ khung v2.1, sửa đầu vào; script `docs/review/mo_hinh_tai_chinh_v2_2.py` |

Phản biện vòng 2:

| Điểm | Xử lý trong v2.2 |
| :--- | :--- |
| Tệp 10.000 định nghĩa theo dòng tiền đã về VPBank mâu thuẫn cơ chế CASA "chuyển dòng tiền về VPBank" | Tệp định nghĩa theo hồ sơ khách hàng và doanh thu, không theo dòng tiền đã về; số dư tăng thêm là phần chuyển từ ngân hàng khác |
| 7.500 hộ kinh doanh dùng thông số SME; với hồ sơ hộ nhỏ (50 triệu đồng/tháng) mỗi hộ lỗ | Thêm sàn doanh thu: chỉ tính cửa hàng có dòng tiền sàn/COD/ví ≥ 100 triệu đồng/tháng |
| Phí theo lượng dùng làm NPV đổi dấu ngay sau khi mentor hỏi: dễ bị coi là chỉnh số; phí đánh vào nhóm chuyển CASA | Phí có điều kiện: miễn cho cửa hàng đã chuyển dòng tiền về VPBank; giảm 10% số cửa hàng hoạt động; chỉ là dòng giả thuyết, không là dòng chính |
| Cổng phụ thuộc N và lộ trình; đếm tệp đủ điều kiện nên làm trước CapEx | Cổng 0 trước CapEx: VPBank đếm tệp; cổng cuối năm 1 tính theo số hoạt động thật |
| "Vì sao 7 tỷ": dùng một con số thống nhất | Chọn phương án nhúng 3,3 tỷ đồng; phương án độc lập thuê ngoài 5,1–7,8 tỷ đồng bị loại |
| Spread 3,5% mất căn cứ khi bỏ COF | Ghi là giả định, thêm độ nhạy 2,5% |
| Đội dồn sức lật dấu NPV trong khi MVP và thiết kế chiếm 50% điểm | Dòng chính giữ NPV âm trung thực, lỗ tối đa có cổng chặn; ưu tiên công sức cho MVP |

## Phụ lục A. Nội dung đề xuất thay thế BRD mục 13 và Phụ lục B.2–B.3

Văn phong theo BRD. BA chép nguyên văn và đánh số mục theo BRD v1.1.

### A.1. Thay mục 13 — Mô hình tài chính

**13.1. Tham số.**

Mô hình dùng tham số mặc định tại Phụ lục B của đề bài: thời hạn 3 năm sau go-live; tỷ lệ chiết khấu 12%/năm; 1.760 giờ/FTE-năm; mức áp dụng năm 1: 20%, năm 2: 50%, năm 3: 80% của tệp mục tiêu; thời gian đối soát hiện tại 6 giờ/cửa hàng/tuần. Mọi giá trị thay đổi so với mặc định được liệt kê tại bảng 13-5 kèm nguồn hoặc mã giả định. Tệp mục tiêu chính N = 10.000 cửa hàng: khách SME và hộ kinh doanh của VPBank bán hàng hóa đa kênh (từ 2 kênh trở lên; sàn, COD, ví), dòng tiền bán hàng từ 100 triệu đồng/tháng. Tệp gồm khoảng 2.500 SME theo phễu GA-01 và khoảng 7.500 hộ kinh doanh (khoảng 2,5% của gần 300.000 khách Shop Thịnh Vượng; tỷ lệ 2,5% là giả định GA-01). Năm 1 là đợt thí điểm 2.000 cửa hàng. Số cửa hàng là bình quân năm. Kịch bản Thấp, Cơ sở, Cao thay đổi giá trị mỗi cửa hàng và chi phí; không thay đổi lộ trình.

**13.2. Kết quả dòng chính (không thu phí).**

| Chỉ tiêu (N = 10.000, tỷ đồng) | Thấp | Cơ sở | Cao |
| :--- | ---: | ---: | ---: |
| Tổng lợi ích ngân hàng 3 năm | 1,64 | 10,27 | 19,65 |
| Tổng chi phí 3 năm (gồm CapEx) | 14,95 | 12,45 | 10,25 |
| ROI 3 năm (chưa chiết khấu) | −89,0% | −17,5% | +91,8% |
| NPV (chiết khấu 12%) | −11,12 | −2,45 | +6,56 |
| NPV khi dừng ở cổng cuối năm 1 | −4,64 | −2,80 | — |

Nguồn: `tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`, khối "DONG CHINH: KHONG THU PHI", N = 10.000.

**13.3. Dòng giả thuyết phí theo lượng dùng.**

Mô hình có một dòng giả thuyết phí theo lượng dùng, không thuộc dòng chính. Cách tính: miễn phí đến 300 đơn đối soát/tháng; vượt mức thu 200 đồng/đơn (gồm AI); miễn phí cho cửa hàng đã chuyển dòng tiền về VPBank; giả định phí làm giảm 10% số cửa hàng hoạt động. Kết quả N = 10.000: NPV Thấp −9,45 tỷ đồng; Cơ sở −0,73 tỷ đồng (ROI +0,5%); Cao +8,61 tỷ đồng; tệp hòa vốn Cơ sở 11.669 cửa hàng. Dòng này không thay thế dòng chính vì mức sẵn lòng trả chưa được đo và phí chồng lấn cơ chế CASA. Mức sẵn lòng trả là KPI thí điểm.

**13.4. Lợi ích cửa hàng (báo riêng, không cộng vào NPV ngân hàng).**

- Giờ đối soát tiết kiệm: 6 giờ/tuần × giảm 50% = 156 giờ/cửa hàng/năm. Với 15.000 lượt cửa hàng-năm (N = 10.000, lộ trình 20%/50%/80%): 2.340.000 giờ ≈ 1.330 FTE-năm (chia 1.760 giờ/FTE-năm).
- Tiền thu hồi: chỉ khoản mất đã xác nhận (phí sai, COD quá hạn đã xác nhận, hoàn thiếu), không gồm tiền đang về trong hạn. Tỷ lệ giả định 0,05% / 0,1% / 0,2% doanh thu tháng 150 triệu đồng: 0,9 / 1,8 / 3,6 triệu đồng/cửa hàng/năm; tổng 13,5 / 27,0 / 54,0 tỷ đồng cho 15.000 lượt cửa hàng-năm. Đo ở thí điểm bằng KPI-14.
- Với N = 2.500: 332 FTE-năm; tiền thu hồi 3,4 / 6,8 / 13,5 tỷ đồng.

**13.5. Kết luận có điều kiện.**

- Cổng 0 (trước CapEx thí điểm): VPBank đếm được tệp đủ điều kiện từ 10.000 cửa hàng theo định nghĩa mục 13.1 và đồng ý dùng chung hạ tầng (GA-08). Không đạt: thu nhỏ thí điểm theo tệp thật hoặc không làm.
- Cổng 1 (tháng 9 năm 1, trên 6 tháng dữ liệu, nhóm đối chứng ngẫu nhiên từ ngày đầu): giá trị ngân hàng tăng thêm từ 648.494 đồng/cửa hàng hoạt động/năm (biên đóng góp từ 348.494 đồng), đo so với nhóm đối chứng; 0 sai lệch số tiền vượt hậu kiểm; 0 rò rỉ dữ liệu; đồng ý fail-closed; giữ chân 90 ngày từ 60%. Không đạt: không chi CapEx mở rộng; dừng. Lỗ tối đa có cổng chặn: −4,64 tỷ đồng.
- Hòa vốn toàn dự án Cơ sở: lợi ích ngân hàng từ 897.914 đồng/cửa hàng/năm, hoặc tệp từ 19.101 cửa hàng. Cơ sở 684.500 đồng/cửa hàng/năm vượt ngưỡng cổng 1 và thấp hơn ngưỡng hòa vốn toàn dự án; NPV Cơ sở −2,45 tỷ đồng.
- Kịch bản Thấp có biên đóng góp âm (−240.800 đồng/cửa hàng/năm); mở rộng ở kịch bản này làm tăng lỗ. Bắt buộc dừng ở cổng 1.
- Tiết kiệm vận hành VPBank và tín dụng không thuộc dòng NPV. Tiết kiệm vận hành đo ở thí điểm (KPI-18). Tín dụng là lộ trình, cần đồng ý của cửa hàng, trừ tổn thất dự kiến và vốn; không thuộc MVP.

**Bảng 13-5. Tham số thay đổi so với mặc định Phụ lục B.**

| Nhóm tham số | Giá trị Thấp / Cơ sở / Cao | Nguồn hoặc mã giả định |
| :--- | :--- | :--- |
| Tệp mục tiêu N | 10.000 (độ nhạy 2.500) | GA-01 (sửa đổi); 2.500 SME từ S-22 (Báo cáo thường niên VPBank 2025); 7.500 hộ ≈ 2,5% của gần 300.000 khách Shop Thịnh Vượng (VnExpress 03/07/2026; tỷ lệ 2,5% là giả định); Cần xác nhận: VPBank đếm tệp (cổng 0) |
| Lộ trình áp dụng | 20% / 50% / 80% | Phụ lục B đề bài (giữ mặc định) |
| Tỷ lệ chuyển dòng tiền sàn/COD về VPBank | 20% / 50% / 65% | Giả định (mã tạm GA-22-01); đo so nhóm đối chứng; Cần xác nhận: Khối VPBankSME |
| Số dư tăng thêm/cửa hàng chuyển | 15 / 35 / 50 triệu đồng | Giả định (GA-22-02); dòng tiền 150 triệu × 7 ngày ÷ 30 |
| Spread CASA ròng | 3,0% / 3,5% / 3,5% | Giả định (GA-22-03); Cần xác nhận: Ban ALCO/FTP; không dùng COF 6,31% |
| Tỷ lệ dùng VietQR động/tài khoản ảo phần ngoài sàn | 10% / 20% / 30% | Giả định (GA-22-04); Cần xác nhận: Trung tâm Thẻ & Thanh toán |
| Doanh số ngoài sàn qua VPBank/tháng | 20 / 30 / 40 triệu đồng | Giả định (GA-22-05) |
| Biên ròng acquiring | 0,08% / 0,10% / 0,12% | Giả định (GA-22-06); biểu phí gộp 0,3–0,7% (S-20, PDF biểu phí 24/07/2026) |
| CapEx thí điểm (t = 0) | 3,0 / 2,5 / 2,0 tỷ đồng | GA-03 (sửa đổi); 18 MM × 65 triệu đồng; Cần xác nhận: Ban CNTT và Ban Tài chính |
| CapEx mở rộng (t = 1) | 1,0 / 0,8 / 0,6 tỷ đồng | GA-04 (sửa đổi); kết nối 6 nguồn 0,6 tỷ + nâng tải 0,2 tỷ |
| OpEx cố định | Nền 1,0/0,8/0,7 tỷ + 180/150/120 nghìn đồng/cửa hàng | GA-04 (sửa đổi) |
| Biến phí/cửa hàng/năm | 350.000 / 300.000 / 250.000 đồng | GA-04 (sửa đổi); Cơ sở: LLM 80.000 (bảng giá Gemini API 18/12/2026) + đám mây 60.000 + hỗ trợ 160.000 |
| Giảm thời gian đối soát | 50% của 6 giờ/tuần = 156 giờ/cửa hàng/năm | GA-22-07; Phụ lục B (6 giờ/tuần), 1.760 giờ/FTE-năm |
| Tỷ lệ tiền thu hồi trên doanh thu tháng | 0,05% / 0,1% / 0,2% | Giả định (GA-22-08); doanh thu tháng 150 triệu đồng; đo bằng KPI-14 |
| Phí lượng dùng (dòng giả thuyết) | Miễn 300 đơn/tháng; 200 đồng/đơn vượt; giảm 10% cửa hàng | GA-22-09; góp ý mentor 17/12/2026; chỉ là dòng giả thuyết |

- Mã GA tạm GA-22-xx do chưa có mã chính thức; BA gán mã GA kế tiếp trong BRD v1.2.
- Đơn giá man-month: nội bộ 60–80 triệu đồng (ITviec 2025–2026; hệ số chi phí 1,35–1,55 là ước tính); thuê ngoài 4.500–6.500 USD/MM (Second Talent, Incorp).
- Điều kiện GA-08: nếu VPBank không cho dùng chung hạ tầng, dự toán quay về phương án độc lập thuê ngoài 5,1–7,8 tỷ đồng.

**Công thức.**

- Lợi ích ngân hàng/cửa hàng/năm = tỷ lệ chuyển CASA × số dư tăng thêm × spread + tỷ lệ dùng ngoài sàn × doanh số/tháng × 12 × biên ròng acquiring.
- Biên đóng góp/cửa hàng/năm = lợi ích ngân hàng/cửa hàng/năm − biến phí/cửa hàng/năm.
- Số cửa hàng năm t = N × mức áp dụng năm t (20%, 50%, 80%).
- Chi phí năm t: t = 0 gồm CapEx thí điểm; t ≥ 1 gồm CapEx mở rộng (chỉ t = 1) + OpEx nền + số cửa hàng hoạt động × (150.000 đồng cố định theo cửa hàng + biến phí).
- Dòng tiền năm t = số cửa hàng hoạt động × lợi ích/cửa hàng − chi phí năm t.
- NPV = tổng của dòng tiền năm t chia (1 + 12%)^t, t = 0 đến 3.
- ROI 3 năm = (tổng lợi ích 3 năm − tổng chi phí 3 năm) ÷ tổng chi phí 3 năm.
- Ngưỡng lợi ích hòa vốn = lợi ích/cửa hàng hiện tại − NPV ÷ tổng cửa hàng-năm chiết khấu.
- Ngưỡng biên đóng góp cổng 1 = [CapEx mở rộng + (OpEx nền + phần theo cửa hàng × n₂) ÷ 1,12 + (OpEx nền + phần theo cửa hàng × n₃) ÷ 1,12²] ÷ (n₂ ÷ 1,12 + n₃ ÷ 1,12²); ngưỡng lợi ích = ngưỡng biên đóng góp + biến phí.
- FTE-năm của cửa hàng = tổng cửa hàng-năm × 156 ÷ 1.760.
- Tiền thu hồi = tổng cửa hàng-năm × 150 triệu đồng × 12 × tỷ lệ tiền thu hồi.

### A.2. Thay Phụ lục B.2–B.3

**B.2. Tham số.**

Tham số mặc định: thời hạn 3 năm sau go-live; tỷ lệ chiết khấu 12%/năm; 1.760 giờ/FTE-năm; mức áp dụng năm 1: 20%, năm 2: 50%, năm 3: 80%; thời gian đối soát hiện tại 6 giờ/cửa hàng/tuần. Tham số thay đổi: bảng 13-5 mục 13. Nguồn số: `tu_lieu_tai_chinh_v2_2/v22_tham_so.md`, `tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`, script `docs/review/mo_hinh_tai_chinh_v2_2.py`.

**B.3. Dòng tiền cơ sở theo năm (N = 10.000, không thu phí, tỷ đồng).**

| Chỉ tiêu | Năm 0 | Năm 1 (2.000 cửa hàng) | Năm 2 (5.000 cửa hàng) | Năm 3 (8.000 cửa hàng) | Tổng |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Lợi ích ngân hàng (684.500 đồng/cửa hàng) | — | 1,37 | 3,42 | 5,48 | 10,27 |
| CapEx | 2,50 | 0,80 | — | — | 3,30 |
| OpEx cố định (0,8 tỷ + 150.000 đồng × cửa hàng) | — | 1,10 | 1,55 | 2,00 | 4,65 |
| Biến phí (300.000 đồng × cửa hàng) | — | 0,60 | 1,50 | 2,40 | 4,50 |
| Tổng chi phí | 2,50 | 2,50 | 3,05 | 4,40 | 12,45 |
| Dòng tiền ròng | −2,50 | −1,13 | +0,37 | +1,08 | −2,18 |
| Hệ số chiết khấu 12% | 1,0000 | 0,8929 | 0,7972 | 0,7118 | |
| Dòng tiền chiết khấu | −2,50 | −1,01 | +0,30 | +0,77 | NPV −2,45 |

- Kết quả: NPV Cơ sở −2,45 tỷ đồng; ROI 3 năm −17,5%; lỗ tối đa có cổng chặn −4,64 tỷ đồng.
- Dòng tiền các kịch bản Thấp và Cao: Thấp −3,00 / −2,84 / −3,10 / −4,37; Cao −2,00 / +0,58 / +4,00 / +6,82.
- Giờ tiết kiệm: 2.340.000 giờ ≈ 1.330 FTE-năm. Tiền thu hồi Cơ sở: 1,8 triệu đồng/cửa hàng/năm, 27,0 tỷ đồng cho 15.000 lượt cửa hàng-năm.

## Phụ lục B. Cách chạy lại mô hình

- Lệnh chạy: `python docs/review/mo_hinh_tai_chinh_v2_2.py`.
- Tham số nằm ở đầu file: `R`, `RAMP`, `HOURS_SAVED`, `FTE_H`, `SCEN`, `REV_MONTH`, `FEE`, `FEE_ADOPT`, `PR`.
- Đầu ra chuẩn: `tu_lieu_tai_chinh_v2_2/ket_qua_mo_hinh_v2_2.txt`. Khi sửa tham số, chạy lại và so đầu ra với `tu_lieu_tai_chinh_v2_2/v22_tham_so.md`.
- Script chỉ dùng thư viện chuẩn Python; không đọc dữ liệu ngoài.
