# Tài liệu dự án

AI Merchant Revenue Assurance Agent (DOSANA) · Hack4Biz 2026 Vòng 2 · Chủ đề 2. Mục lục tài liệu nghiệp vụ do BA quản lý; cập nhật ngày 19/12/2026.

## Đọc trước

| Tài liệu | Nội dung |
|---|---|
| [brd/BRD_DOSANA_v1.1.md](brd/BRD_DOSANA_v1.1.md) | BRD bản hiện hành, đã đồng bộ quyết định 19/12/2026 và mô hình tài chính v2.2 |
| [shared/00_quy_uoc_va_danh_muc.md](shared/00_quy_uoc_va_danh_muc.md) | Quy ước, danh mục mã (F, SC, quyền), quy ước API theo code (mục 13), quyết định D-22 đến D-32 (mục 17) |
| [overview/](overview/README.md) | Bức tranh hệ thống, phạm vi theo module, theo dõi 11 sản phẩm nộp, vai trò AI, API một trang |
| [review/ke_hoach_xu_ly_gop_y_mentor_buoi2_2026-12-19.md](review/ke_hoach_xu_ly_gop_y_mentor_buoi2_2026-12-19.md) | Quyết định theo góp ý mentor buổi 2, phạm vi 4 ngày, phân công, kịch bản video |

## Thư mục

| Thư mục | Nội dung |
|---|---|
| [brd/](brd/) | BRD v1.1 (hiện hành), BRD v1.0, dàn ý, đề xuất phạm vi, chốt góp ý mentor 16/12 |
| [functions/](functions/) | Đặc tả 7 module M1–M6 và N: yêu cầu, use case, luồng, wireframe, sơ đồ tuần tự, API theo code, prompt |
| [wireframe/](wireframe/00_kien_truc_thong_tin.md) | Kiến trúc thông tin, wireframe tổng hợp, giao diện HTML 14 màn hình và ảnh chụp |
| [overview/](overview/README.md) | Tài liệu tổng quan; API một trang: [05_api_mot_trang.md](overview/05_api_mot_trang.md) |
| [specs/](specs/API_SPEC.md) | Đặc tả kỹ thuật của đội Dev: [API Spec và khung JSON](specs/API_SPEC.md), [Sequence Diagram (#06)](specs/SEQUENCE_DIAGRAM.md) ([diễn giải bằng lời](specs/SEQUENCE_DIAGRAM_GIAI_THICH.md)), [Prompt Doc](specs/PROMPT_DOC.md) |
| [review/](review/) | Đánh giá mô hình tài chính 2.0 và mô hình v2.2, đối chiếu tài liệu với code, kế hoạch đội, đề xuất mục Testing cho README |
| [research/](research/README.md) | Hồ sơ nghiên cứu nền (00–08), kiểm chứng nguồn, phản biện |
| [de-bai/](de-bai/DE_BAI_V2_tieng_viet.md) | Đề bài vòng 2 (bản tiếng Việt) |
| [slides/](slides/workshop_mentor.pdf) | Slide workshop mentor |

## Tài liệu theo sản phẩm nộp

| Sản phẩm | Tài liệu |
|---|---|
| Mô hình tài chính | BRD mục 13 và Phụ lục B; [review/danh_gia_mo_hinh_tai_chinh_2_0_2026-12-19.md](review/danh_gia_mo_hinh_tai_chinh_2_0_2026-12-19.md); chạy lại: `python docs/review/mo_hinh_tai_chinh_v2_2.py` |
| API Specification | [specs/API_SPEC.md](specs/API_SPEC.md) (đội Dev, khung JSON); [overview/05_api_mot_trang.md](overview/05_api_mot_trang.md); chi tiết theo module: `functions/*/06_api.md` |
| Prompt Engineering | [specs/PROMPT_DOC.md](specs/PROMPT_DOC.md) (khớp mã nguồn); đặc tả nghiệp vụ: `functions/*/07_prompt.md` |
| Sequence Diagram | [specs/SEQUENCE_DIAGRAM.md](specs/SEQUENCE_DIAGRAM.md), diễn giải: [specs/SEQUENCE_DIAGRAM_GIAI_THICH.md](specs/SEQUENCE_DIAGRAM_GIAI_THICH.md); theo module: `functions/*/05_so_do_tuan_tu.md` |
| Wireframe | [wireframe/00_kien_truc_thong_tin.md](wireframe/00_kien_truc_thong_tin.md), [wireframe/wireframe_tong_hop.md](wireframe/wireframe_tong_hop.md) |
| Token giao diện | [token.md](token.md) (áp dụng cho mã giao diện trên nhánh code) |
| README Testing | [review/de_xuat_muc_testing_readme.md](review/de_xuat_muc_testing_readme.md) (bản BA soạn để dev dán vào README) |
| Theo dõi nộp bài | [overview/03_theo_doi_san_pham_nop.md](overview/03_theo_doi_san_pham_nop.md) |

Tài liệu thị trường và khách hàng: [THI_TRUONG.md](THI_TRUONG.md), [KHACH_HANG_MUC_TIEU.md](KHACH_HANG_MUC_TIEU.md). Mô hình ROI cũ (`research/06_mo_hinh_roi.md`, `research/roi_model.py`) chỉ còn giá trị lịch sử; số tài chính dùng mô hình v2.2.