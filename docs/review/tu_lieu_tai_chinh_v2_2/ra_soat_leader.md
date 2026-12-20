# Phát hiện sơ bộ (leader) — bản nháp nội bộ

> Ghi chú hiệu chỉnh 19/12/2026: E5 và H3 đã được hiệu chỉnh trong báo cáo `danh_gia_mo_hinh_tai_chinh_2_0_2026-12-19.md`: nền 200.000 SME (BCTN 2025, S-22) và gần 300.000 khách Shop Thịnh Vượng (VnExpress 03/07/2026) có nguồn; vấn đề là tỷ lệ lọc và phân khúc.

## Đã kiểm chứng
- Số học v2.1 tái hiện đúng 100% (verify.py): Cơ sở −0,588; +Ops +1,211; Thấp −3,936 / −2,037; Cao +8,331; hòa vốn +98.051 đ/shop/năm; ma trận độ nhạy khớp.
- Đề bài Phụ lục B (dòng 210): "Mức áp dụng ... Năm 1: 20%, năm 2: 50%, năm 3: 80%" → lộ trình theo năm, không phải 3 kịch bản.
- Đề bài 8.2 (dòng 162): lợi ích kỳ vọng gồm "số giờ đối soát tiết kiệm, doanh thu thu hồi, tiền gửi bổ sung hoặc thu nhập dịch vụ"; "Dùng tham số mặc định ở Phụ lục B trừ khi bạn trích dẫn nguồn có ghi ngày".
- Phụ lục B (dòng 203): "Liệt kê mọi giá trị bạn thay đổi, kèm nguồn, trong phần tham số của BRD."
- Phụ lục C ghi chú ngân hàng (dòng 230): giá trị ngân hàng đo lường: thời gian xử lý yêu cầu ngắn hơn, CASA cao hơn, rời bỏ thấp hơn, chi phí phục vụ thấp hơn.
- Dòng 233: tài khoản ảo / VietQR động cho từng đơn giúp tự đối soát — dịch vụ ngân hàng hợp lệ.
- Dòng 245: tín dụng theo dòng tiền là ý tưởng lộ trình, không thuộc MVP.

## Lỗi nghiêm trọng
E1 Phụ lục B bị diễn giải sai (20/50/80 thành kịch bản). Đúng PLB: tệp 2.500 → NPV −2,33; 10.000 → +2,46 (chi phí v2.1).
E2 Cổng Stage-Gate không bảo vệ giá trị: Gate 3 "HOẶC" → qua cổng bằng Acquiring 30% NPV −4,48; CASA 40%×25tr NPV −3,03. Gate 2 CM ≥ 300k trong khi hòa vốn cần lợi ích 854.551 (CM 654.551).
E3 Chi phí thấp so với chuẩn: CapEx pilot 1,5 vs 2,0–3,2; connector 0,3 vs 0,4–0,8; OpEx cố định 0,6/0,8/1,2 vs 0,8–1,2/1,2–1,8/1,8–2,8; hỗ trợ 100k vs 200–500k; LLM 40k vs 45–120k (giá Flash tăng gấp đôi từ 01/01/2027). OpEx cố định không tăng ở kịch bản Cao (8.000 shop).
E4 Thiếu "doanh thu thu hồi" cho cửa hàng (đề bài 8.2 nêu rõ).
E5 Căn cứ tệp 10.000 (~3,3% của ~300.000 Shop Thịnh Vượng) và tệp gốc 200.000 SME: không kiểm chứng được (nguồn công khai gần nhất: hơn 74.000 người dùng Shop Thịnh Vượng sau 5 tháng, 04/2025).

## Lỗi mức cao
H1 Acquiring: doanh thu qua sàn và COD không đi qua acquiring ngân hàng; chỉ phần ngoài sàn. Người bán dùng VietQR tĩnh miễn phí. Cơ chế hợp lý: VietQR động / tài khoản ảo theo đơn để tự đối soát.
H2 CASA: chưa nêu cơ chế. Cơ chế hợp lý: chuyển tài khoản nhận tiền sàn/COD về VPBank để đối soát tự động bằng sao kê VPBank. Tiền sàn chỉ nằm lại vài ngày. Rủi ro tính trùng với khách hàng đã nhận tiền về VPBank.
H3 Nguồn không kiểm chứng: COF 4,51→6,31%, NIM 4,48→4,19% (nguồn thứ cấp ghi NIM Q3/2026 4,80%), 90,6/9,4%, bình quân CASA 26 NH 19,6%. Đúng: CASA 111 nghìn tỷ, 14,1% (Thời báo Tài chính VN 10/12/2026). Capgemini công bố 25/09/2025 (không phải 2026). Metric là "doanh số", không phải GMV; Q3/2026 Shopee 50,6% / TikTok 47,7%. 79,5% là suy ra từ 20,5% FiinGroup. Dự trữ bắt buộc: VPBank được giảm 50% từ 02/2026.
H4 Tín dụng P2: 300 triệu × 12% × 3,5% chưa trừ chi phí rủi ro, vốn; trình bày NPV +6,41 tỷ ở bảng tổng hợp dễ bị coi là tô hồng; đề bài coi là lộ trình.
H5 Tầng 2 "tiết kiệm vận hành 3h × 100k": không rõ ngân hàng tiết kiệm việc gì, không có nguồn.
H6 Đối thủ: Sapo/KiotViet/Nhanh.vn 170–750k/tháng đã có đối soát COD; ngân hàng khác tặng/giảm giá phần mềm này (Techcombank giảm 50% MISA/Sapo; MB mSeller miễn phí; VPBank NEOBiz tặng kế toán FAST). "Miễn phí" không là khác biệt; khác biệt phải ở dữ liệu sao kê ngân hàng + xử lý ngoại lệ có phê duyệt + bằng chứng khiếu nại.

## Mức trung bình
M1 Văn phong trái quy ước docs/shared/00: emoji, cường điệu ("tuyệt đối", "cực sâu", "hoàn toàn khả thi", "Kiểm chứng được 100%"), mã ASM-xx/BTC-xx thay GA-xx/S-xx, nêu tên cá nhân.
M2 Dẫn file không có trong repo: Mentor-buoi-2-H4B.md, AI_ARCHITECTURE_FLOW.md, sổ tay vòng 2 ("lệch số bị trừ 10–20 điểm" chưa kiểm chứng).
M3 Hoàn vốn "Q1 năm 4" nằm ngoài thời hạn 3 năm (ngoại suy).
M4 Hạn mức fair-use 1.500 đơn/tháng, 100 lượt AI — chưa có trong đặc tả chức năng.

## Điểm mạnh giữ lại
S1 Tách tầng lợi ích (trực tiếp / có điều kiện / quyền chọn / SME).
S2 Biên đóng góp/shop làm thước đo.
S3 Stage-Gate (ý tưởng đúng, ngưỡng sai).
S4 Phân tích hòa vốn + đòn bẩy + ma trận độ nhạy.
S5 Không cộng FTE SME vào NPV ngân hàng.
S6 Sổ đăng ký giả định có đơn vị thẩm định.
S7 Hạ CASA 100% → 50%; tách Ops khỏi cơ sở.
S8 Chi phí theo hướng nhúng (incremental) là đúng hướng.
