# Theo dõi 11 sản phẩm phải nộp

Nguồn: docs/brd/BRD_DOSANA_v1.1.md

Bảng theo dõi 11 sản phẩm phải nộp, hạn 23:59 ngày 23/12/2026. Cập nhật cột Trạng thái và Người làm khi có thay đổi.

| STT | Sản phẩm | Yêu cầu của đề bài | Nơi lưu | Trạng thái | Ghi chú | Người làm |
|---|---|---|---|---|---|---|
| 1 | Project Overview | Tệp .pptx, 10 slide; 1–2 slide tài chính: CapEx, OpEx, lợi ích, ROI ba kịch bản | Chưa có trong repo tài liệu | Chưa có | – | |
| 2 | BRD | Tài liệu BRD; đề bài yêu cầu định dạng .docx | docs/brd/BRD_DOSANA_v1.1.md | Đã có bản Markdown hoàn chỉnh | Cần xác nhận: đề bài yêu cầu định dạng .docx; hiện chỉ có bản .md | |
| 3 | Business Flow Diagram | As-Is, To-Be; chỉ rõ nơi AI hành động và nơi người phê duyệt | docs/overview/img/03_as_is.png, 04_to_be.png, 05_to_be_kenh_vpbank.png; BRD Hình 2–4 | Đã có | – | |
| 4 | Use case và user story | Có ca "không hành động, chờ" | BRD v1.1 mục 8; chi tiết docs/functions/*/02_use_case_user_story.md | Đã có: BRD mục 8 và 7 module | – | |
| 5 | Wireframe / UI mockup | Bản vẽ giao diện các màn hình | Đặc tả: docs/functions/*/04_wireframe.md, bản gộp docs/wireframe/wireframe_tong_hop.md; giao diện HTML: docs/wireframe/html/ (14 màn hình và trạng thái SC-3b) | Đã có | Ảnh chụp từ HTML chèn trong các file .md | |
| 6 | Sequence diagram | Sơ đồ tuần tự cho các luồng nghiệp vụ | docs/functions/*/05_so_do_tuan_tu.md | Đã có: 29 sơ đồ tuần tự trong 7 module | – | |
| 7 | API Specification | Một trang | docs/functions/*/06_api.md | Đã có theo module; chưa có bản tổng hợp một trang | Cần bản tổng hợp một trang và đối chiếu Backend | |
| 8 | Prompt Engineering Document | Phải khớp mã nguồn | docs/functions/M3_ho_so_xu_ly/07_prompt.md, docs/functions/M5_tong_quan_bao_cao/07_prompt.md, docs/functions/M6_kenh_thu_vpbank/07_prompt.md, docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md | Đã có bản đặc tả L1, L2, L3 và quy tắc chung | Cần đối chiếu mã nguồn | |
| 9 | Source code | GitHub, kèm commit hash | Kho mã của nhóm | Ngoài phạm vi kho tài liệu | – | |
| 10 | README có mục Testing | 4 tình huống, 2 góc nhìn cửa hàng, ca biên | Kho mã của nhóm | Chưa có | – | |
| 11 | Video demo 3–5 phút | 3–5 phút; nêu commit hash | – | Chưa có | – | |

## Việc cần làm trước khi nộp

1. Xác nhận định dạng BRD: đề bài yêu cầu .docx, hiện chỉ có bản .md.
2. Bổ sung bản tổng hợp API Specification một trang và đối chiếu Backend.
3. Đối chiếu Prompt Engineering Document với mã nguồn.
