# Theo dõi 11 sản phẩm phải nộp

Nguồn: docs/brd/BRD_DOSANA_v1.1.md; đối chiếu các nhánh ngày 19/12/2026 (`docs/review/doi_chieu_nhanh_2026-12-19.md`).

Bảng theo dõi 11 sản phẩm phải nộp, hạn 23:59 ngày 23/12/2026. Cập nhật cột Trạng thái và Người làm khi có thay đổi. Người phụ trách code theo `docs/HANDOFF_VA_KE_HOACH_DEV.md` (nhánh `develop`): tích hợp và chuẩn hóa Huy; Backend Thịnh; Frontend Sơn.

| STT | Sản phẩm | Yêu cầu của đề bài | Nơi lưu | Trạng thái (19/12/2026) | Ghi chú | Người làm |
|---|---|---|---|---|---|---|
| 1 | Project Overview | Tệp .pptx, 10 slide; 1–2 slide tài chính: CapEx, OpEx, lợi ích, ROI ba kịch bản | Chưa có trong repo; số tài chính lấy từ `docs/review/mo_hinh_tai_chinh_v2_2.py` | Chưa có | Slide tài chính theo mô hình v2.2 (dòng chính không phí, lỗ tối đa có cổng chặn, vì sao 7 tỷ) | Tài chính, BA |
| 2 | BRD | Tài liệu BRD | docs/brd/BRD_DOSANA_v1.1.md | Đã đồng bộ ngày 19/12/2026: mục 13, Phụ lục B (mô hình v2.2), BR-15, BR-17, BR-21, BR-35, F-28, F-29, UC-19, US-16 đến US-18, GA-23 đến GA-31, S-27 đến S-33 | Bàn giao bản Markdown theo quyết định của BA | BA |
| 3 | Business Flow Diagram | As-Is, To-Be; chỉ rõ nơi AI hành động và nơi người phê duyệt | docs/overview/img/03_as_is.png, 04_to_be.png, 05_to_be_kenh_vpbank.png; BRD Hình 2–4 | Đã có; To-Be (Hình 3) cập nhật ngày 19/12/2026: chạy hằng ngày, AI tự chạy, gán người phụ trách có tên | `docs/overview/04_vai_tro_ai.md` có sơ đồ luồng mới | BA |
| 4 | Use case và user story | Có ca "không hành động, chờ" | BRD v1.1 mục 8; chi tiết docs/functions/*/02_use_case_user_story.md | Đã có | Ca "chờ": ORD-02186 | BA |
| 5 | Wireframe / UI mockup | Bản vẽ giao diện các màn hình | docs/wireframe/00_kien_truc_thong_tin.md; docs/wireframe/wireframe_tong_hop.md; docs/wireframe/html/ | Đã có; HTML và ảnh SC-2, SC-3, SC-6 cập nhật theo luồng mới ngày 19/12/2026; thanh trên của mọi màn hình có chuông cảnh báo | Giao diện code: 9 màn hình trên `develop`, thêm ApprovalQueue, ChannelAdvice, RmView trên `feat/ui-screens-r2` | BA, Sơn |
| 6 | Sequence diagram | Sơ đồ tuần tự cho các luồng nghiệp vụ | docs/functions/*/05_so_do_tuan_tu.md; bản của dev: docs/specs/SEQUENCE_DIAGRAM.md (`develop`) | Đã có; M3, M4, N cập nhật luồng mới và API theo code ngày 19/12 | Sơ đồ của dev còn nút bấm AI và cấp 1 là Chủ cửa hàng (DEV-07) | BA, Huy |
| 7 | API Specification | Một trang | docs/overview/05_api_mot_trang.md | Đã có: bản một trang và đặc tả 7 module `06_api.md` do BA biên soạn theo mã nguồn Backend và hợp đồng v0.2 | Đặc tả theo module: docs/functions/*/06_api.md; chi tiết kỹ thuật của dev: docs/specs/API_SPEC.md, backend/CONTRACT.md v0.2 | BA, Thịnh |
| 8 | Prompt Engineering Document | Phải khớp mã nguồn | docs/specs/PROMPT_DOC.md (`develop`) | Đã có, khớp mã nguồn `ai/app/` | File prompt của BA là đặc tả nghiệp vụ; còn chênh lệch che dữ liệu, nhãn AI, kiểm ngày (DEV-05, DEV-06) | Huy |
| 9 | Source code | GitHub, kèm commit hash | `develop`; chưa gộp `feat/p0-write-api-contract`, `feat/ui-screens-r2` | Đang làm: 7 API đọc, AI service, 9 màn hình; API ghi mới có hợp đồng | Thứ tự gộp nhánh xem DC-16 | Huy, Thịnh, Sơn |
| 10 | README có mục Testing | 4 tình huống, 2 góc nhìn cửa hàng, ca biên | README.md (`develop`) | Chưa có mục Testing; BA đã soạn sẵn nội dung `docs/review/de_xuat_muc_testing_readme.md` | Dev dán vào README, điền commit hash (DEV-11) | Huy, BA |
| 11 | Video demo 3–5 phút | 3–5 phút; nêu commit hash | – | Chưa có | Kịch bản 7 cảnh trong `docs/review/ke_hoach_xu_ly_gop_y_mentor_buoi2_2026-12-19.md` mục 4 | Cả đội |

## Việc cần làm trước khi nộp

1. Gộp nhánh theo thứ tự DC-16; khóa code tối 21/12/2026.
2. Dev xử lý DEV-01 đến DEV-13 (`docs/review/doi_chieu_nhanh_2026-12-19.md` mục 8).
3. Cả đội đọc và xác nhận BRD đã đồng bộ (mô hình v2.2, quyết định 19/12/2026); dev cập nhật hợp đồng API v0.3 theo DEV-01 đến DEV-13.
4. Viết mục Testing trong README; quay video ngày 22/12/2026.
