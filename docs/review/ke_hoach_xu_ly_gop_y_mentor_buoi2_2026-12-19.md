# Kế hoạch xử lý góp ý mentor buổi 2 và đề xuất mô hình tài chính 2.0

Tài liệu chốt quyết định cho sáu góp ý của mentor buổi 2 (17/12/2026) và cho đề xuất mô hình tài chính DOSANA 2.0 (v2.1, nhánh `docs/financial-model-v2`), kèm phạm vi làm trong 4 ngày và phân công đến hạn nộp 23:59 ngày 23/12/2026. Thứ tự ưu tiên khi mâu thuẫn: đề bài, góp ý mentor, tài liệu cũ (`docs/shared/00_quy_uoc_va_danh_muc.md`). Các quyết định đã qua hai vòng phản biện độc lập.

## 1. Quyết định theo từng góp ý

| # | Góp ý mentor | Ràng buộc đề bài | Quyết định | Tài liệu cập nhật |
|---|---|---|---|---|
| G1 | Hằng ngày tự kéo dữ liệu, tự phân tích, cảnh báo ngay; nếu được viết MCP theo dõi hằng ngày | 6.1: được mô phỏng tích hợp. Mục C: trình bày tiền đang về như khoản mất bị trừ điểm nặng | Tính năng mới F-28 "Chạy tự động hằng ngày và cảnh báo" (M2, P0): nút [Chạy hằng ngày] và đồng hồ mô phỏng, bộ kết nối mô phỏng, 5 quy tắc cảnh báo AL-00 đến AL-04, chuông trong ứng dụng, bản tin hằng ngày xem trong ứng dụng. Không cảnh báo IN_TRANSIT còn trong hạn; dùng từ "quá hạn", không dùng "mất". F-29 "Máy chủ MCP chỉ đọc" (N, P2): chỉ đặc tả, thuộc lộ trình | `docs/functions/M2_doi_soat/08_chay_tu_dong_va_canh_bao.md`; danh mục tính năng mục 4 của `docs/shared/00`; `docs/overview/02` |
| G2 | Luồng duyệt dài, kiểm chứng hai lần; AI giải thích đưa lên đầu; Maker/Checker chỉ là kiểm thêm; giao dịch đến là biết người phụ trách | 6.4: mọi hành động có một người duyệt có tên; người thứ hai có tên khi trên 1.000.000đ hoặc thay đổi sổ sách; agent không thực thi | Giữ đúng mức tối thiểu của đề bài, bỏ phần dư: AI là bên soạn; hồ sơ tự gán người phụ trách có tên theo C5; bỏ bước bắt buộc người có Q2 lưu nháp; hồ sơ ≤ 1.000.000đ không đổi sổ chỉ cần 1 người duyệt; hoàn tiền, chỉnh sổ, xóa nợ, ghép khoản báo có luôn 2 cấp; ngưỡng tính trên tổng để chống chia nhỏ; nút Duyệt khóa khi luật chưa khớp; "Gửi" vẫn do người thực hiện | `docs/functions/M3_ho_so_xu_ly/01`, `03`, `04`; `docs/functions/M4_phe_duyet/01`, `03` |
| G3 | Wireframe tối ưu; sơ đồ tư duy, bản đồ điều hướng, danh sách màn hình, chi tiết, hình minh họa, thao tác | 6.1: giao diện đơn giản là đủ | Tài liệu kiến trúc thông tin 1–2 trang. Trang đầu sau đăng nhập đổi thành "Việc cần xử lý" (SC-2). SC-3 đặt khối AI lên đầu | `docs/wireframe/00_kien_truc_thong_tin.md` |
| G4 | Thu phí theo lượng dùng; trả lời vì sao 7 tỷ | 8.2 và Phụ lục B | Mô hình v2.2: dòng chính không thu phí; phí theo lượng dùng là dòng giả thuyết có điều kiện (miễn cho cửa hàng chuyển dòng tiền về VPBank). Bảng "vì sao 7 tỷ": phương án nhúng 3,3 tỷ được chọn; phương án độc lập thuê ngoài 5,1–7,8 tỷ (chứa mức 7,5 tỷ của BRD v1.1) bị loại | `docs/review/danh_gia_mo_hinh_tai_chinh_2_0_2026-12-19.md`; `docs/review/mo_hinh_tai_chinh_v2_2.py` |
| G5 | AI tham gia từ đầu, AI đề xuất hết, người chỉ duyệt; nêu giá trị và vị trí của AI; đồng ý một lần; người dùng chỉ cần quan tâm phần đối soát | Mục C: chấm tính đúng theo Phụ lục A; quy tắc dựa vào diễn đạt mô tả không được điểm; AI phải có giá trị vượt diễn đạt lại và xử lý đầu ra sai. 6.4: đồng ý trước khi dùng doanh thu cho tín dụng | AI L1 tự chạy ngay khi có ngoại lệ, đề xuất nguyên nhân, hành động, nháp, người phụ trách, ưu tiên; người chỉ duyệt hoặc sửa. Số tiền và ngày vẫn do bộ luật tính (AI đứng đầu trải nghiệm, luật là lưới an toàn). Năm chỉ số giá trị AI đo trên toàn bộ dữ liệu mẫu. Đồng ý: một màn hình, mục đích tùy chọn mặc định chưa chọn, "Đồng ý tất cả" vẫn lưu theo mục đích, kiểm tra lại khi dùng cho tín dụng | `docs/overview/04_vai_tro_ai.md`; `docs/wireframe/00_kien_truc_thong_tin.md` (SC-6) |
| G6 | token.md: trường nào dùng CSS như thế nào | — | Bảng token → biến CSS → lớp → trường/thành phần, kèm 15 chỗ dùng màu cứng cần sửa | `docs/token.md` |

## 2. Phạm vi trong 4 ngày

| Nhóm | Nội dung | Lý do |
|---|---|---|
| P0 code và video | (1) Định tuyến 1 cấp / 2 cấp theo bảng hành động; (2) AI L1 tự chạy khi mở hồ sơ, khối AI ở đầu SC-3, luật chặn đầu ra lệch; (3) F-28 bản rút gọn: nút [Chạy hằng ngày] hoặc đồng hồ mô phỏng, 4 quy tắc cảnh báo, chuông; (4) công tắc đồng ý theo mục đích | MVP và thiết kế chiếm 50% điểm; đây là các điểm mentor sẽ xem trong video |
| Chỉ tài liệu | Kiến trúc thông tin; "AI ở đâu"; phí theo lượng dùng và "vì sao 7 tỷ" trong BRD và slide; F-29 MCP; token.md | Không cần code để chấm |
| P1 nếu kịp | AI đề xuất ánh xạ cột khi nạp file; sửa 15 chỗ màu cứng theo token.md; chụp lại ảnh SC-2, SC-3, SC-6 | Tăng điểm nhưng không chặn nộp bài |
| Cắt | Xây máy chủ MCP; lịch chạy thật; gửi email hoặc Zalo thật | Rủi ro tiến độ; đề bài cho phép mô phỏng |

## 3. Phân công

| Mã | Việc | Vai trò | Hạn | Xong khi |
|---|---|---|---|---|
| V1 | Cả đội đọc và chốt quyết định mục 1 và mô hình v2.2 | Cả đội | 19/12 tối | Không còn phản đối mở |
| V2 | Gửi câu hỏi lên kênh Q&A chính thức: tệp khách đủ điều kiện, spread CASA nội bộ, khả năng dùng chung hạ tầng NEOBiz/Shop Thịnh Vượng | BA | 19/12 | Câu hỏi đã gửi; câu trả lời ghi vào BRD khi có |
| V3 | Backend + Frontend: đề xuất qua kiểm lại vào thẳng chờ duyệt, submit tùy chọn, 1 cấp = 1 người duyệt (`backend/CONTRACT.md` v0.2 mục 14; `frontend/src/domain/proposals.ts`); CHARGEBACK 2 cấp; endpoint Gửi (DEV-01, DEV-02, DEV-03) | Thịnh (Backend), Sơn (Frontend) | 21/12 | ORD-00047 do 1 người duyệt rồi gửi; ORD-00373 cần 2 người khác nhau |
| V4 | AI tự chạy khi mở SC-3 (`AiAssist.tsx` gọi explain khi mở, không chờ bấm); kiểm ngày trong hậu kiểm, nhãn khi thay bằng mẫu; mẫu che dữ liệu theo BA (DEV-04, DEV-05, DEV-06) | Huy, Sơn | 21/12 | Mở SC-3 đã có kết luận AI; cảnh đầu ra AI lệch số có nhãn |
| V5 | Backend: F-28 rút gọn (chạy hằng ngày, 4 quy tắc cảnh báo, API cảnh báo theo đường dẫn `docs/overview/05_api_mot_trang.md`) (DEV-09) | Thịnh | 21/12 | AC-28-02, AC-28-03 (ORD-02186 ngày 02/12 và 04/12) qua |
| V6 | Frontend: `Home.tsx` làm trang đầu "Việc cần xử lý", chuông cảnh báo, SC-3 khối AI lên đầu, nút Gửi ở `ApprovalQueue.tsx`, màn hình đồng ý một lần nếu kịp (DEV-13) | Sơn | 21/12 | Đi hết 3 hành trình trong `00_kien_truc_thong_tin.md` |
| V3a | Gộp nhánh theo thứ tự: `feat/p0-write-api-contract` → `feat/ui-screens-r2` (rebase) → tài liệu tài chính → tài liệu `docs/prd` (DEV-12); đổi "Kế toán trưởng demo" thành "Quản lý demo", sửa sơ đồ tuần tự của dev (DEV-07); thống nhất 403/404, 503/504 giữa CONTRACT và API_SPEC (DEV-10) | Huy, Thịnh | 20/12 | `develop` có hợp đồng và màn hình r2; tài liệu dev không tự mâu thuẫn |
| V7 | Đo 5 chỉ số giá trị AI trên toàn bộ dữ liệu mẫu | PO/AI | 22/12 | Có số đo điền vào `04_vai_tro_ai.md` |
| V8 | Cập nhật BRD: mục 2.2 phân khúc, mục 13, Phụ lục B, GA-01/03/04/08, BR-17, BR-21, F-20, F-28, F-29, danh mục nguồn; theo Phụ lục A của báo cáo tài chính. Đồng bộ `docs/wireframe/wireframe_tong_hop.md` (mục 3, 6, 7 cho SC-2, SC-3, SC-6) và bản HTML `SC-2.html`, `SC-3.html`, `SC-6.html` theo đặc tả M3, M4 đã sửa | BA | 20/12 | Đã xong ngày 19/12/2026 (BRD, wireframe tổng hợp, HTML); cả đội rà lại |
| V9 | Thay `roi_model.py` và `roi_results.json` bằng script v2.2; bảng tính Excel/Google Sheets | Tài chính | 20/12 | Một nguồn số duy nhất |
| V10 | Slide tài chính 2 trang: dòng chính không phí, lỗ tối đa có cổng chặn, cổng 0 và cổng 1, giá trị cho cửa hàng, giả thuyết phí, vì sao 7 tỷ | Tài chính, BA | 21/12 | Số khớp BRD và script |
| V11 | Video: kịch bản mục 4 | Cả đội | 22/12 | Video hoàn chỉnh |
| V12 | Rà nhất quán số và tên giữa BRD, slide, script, README, video | BA | 23/12 sáng | Không còn điểm lệch |
| V13 | Mục Testing trong README trên `develop`: 4 tình huống, 2 góc nhìn cửa hàng, ca biên, commit hash (DEV-11) | Huy, BA | 22/12 | BA đã soạn `docs/review/de_xuat_muc_testing_readme.md`; dev dán vào README, điền commit hash |
| V14 | `wait-confirmations` chỉ cho vai trò duyệt (DEV-08) | Thịnh | 21/12 | Kế toán gọi bị 403 |

Đối chiếu các nhánh ngày 19/12/2026 và danh sách DEV-01 đến DEV-13: `docs/review/doi_chieu_nhanh_2026-12-19.md`.

Khóa code tối 21/12. Ngày 22/12 quay video và đo chỉ số. Ngày 23/12 dự phòng.

## 4. Kịch bản video gợi ý

| Cảnh | Nội dung | Góp ý được trả lời |
|---|---|---|
| 1 | Đăng nhập vào trang "Việc cần xử lý": mỗi ngoại lệ đã có kết luận AI và người phụ trách | G3, G5 |
| 2 | Ngày đánh giá 02/12/2026: ORD-02186 "Đang về – trong hạn", không có cảnh báo, không hồ sơ | G1; tiêu chí không coi tiền đang về là mất |
| 3 | Bấm [Chạy hằng ngày] ở ngày mô phỏng 04/12/2026: ORD-02186 chuyển "Quá hạn", chuông báo AL-02, AI đề xuất yêu cầu GHTK | G1, G5 |
| 4 | ORD-00047: một người duyệt rồi gửi (≤ 1.000.000đ, không đổi sổ) | G2 |
| 5 | ORD-00373: hoàn tiền 931.000đ cần 2 người duyệt có tên; người đã sửa nháp không duyệt được cấp cuối | G2; đề bài 6.4 |
| 6 | Một đầu ra AI lệch số bị luật chặn; màn hình vẫn hiện số liệu luật | G5; tiêu chí xử lý đầu ra sai |
| 7 | Màn hình đồng ý: mục đích tùy chọn chưa chọn; rút lại đồng ý chặn bản tóm tắt gửi VPBank | G5; đề bài 6.4 |

## 5. Rủi ro

| Mã | Rủi ro | Xử lý |
|---|---|---|
| RK-01 | Không kịp code F-28 đầy đủ | Giữ bản rút gọn: nút chạy + đồng hồ mô phỏng + 4 quy tắc; cảnh báo hiện trong ứng dụng |
| RK-02 | Tệp N = 10.000 bị giám khảo hỏi căn cứ | Trình bày định nghĩa quan sát được, cổng 0 (VPBank đếm trước khi chi), độ nhạy N = 2.500 |
| RK-03 | NPV cơ sở âm bị hỏi "vì sao VPBank nên làm" | Lỗ tối đa có cổng chặn; dòng tiền năm 3 dương; điều kiện hòa vốn; giá trị cho cửa hàng; phí theo lượng dùng là giả thuyết kiểm chứng ở thí điểm |
| RK-04 | Mentor vẫn muốn bỏ người duyệt thứ hai | Dẫn nguyên văn đề bài mục 6.4 |
| RK-05 | Trùng với Shop Thịnh Vượng Pro (đã có đối soát thời gian thực) | Định vị là bộ xử lý ngoại lệ và khiếu nại bên trong Shop Thịnh Vượng Pro/NEOBiz |

## 6. Cần xác nhận

- Cần xác nhận: đưa hộ kinh doanh có dòng tiền ≥ 100 triệu đồng/tháng vào tệp mục tiêu, nghĩa là F-20 "Mở rộng hộ kinh doanh" chuyển một phần từ Future vào phạm vi thí điểm (BA).
- Cần xác nhận: số tệp khách đủ điều kiện, spread CASA nội bộ, dùng chung hạ tầng (VPBank, qua kênh Q&A).
- Cần xác nhận: tác giả đề xuất v2.1 đồng ý thay bằng v2.2 trước khi đồng bộ BRD và slide (Tài chính).
