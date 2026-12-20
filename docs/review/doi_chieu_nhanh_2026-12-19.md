# Đối chiếu tài liệu nghiệp vụ với các nhánh code và tài liệu dev (19/12/2026)

Báo cáo đối chiếu đặc tả nghiệp vụ của BA với các nhánh code và tài liệu dev sau khi tải các nhánh ngày 19/12/2026. Phạm vi gồm bản đồ nhánh, nguyên tắc xử lý, kết quả đối chiếu theo 16 chủ đề DC-01 đến DC-16, ánh xạ màn hình SC và mã lỗi, mâu thuẫn nội bộ của bộ dev, yêu cầu dev DEV-01 đến DEV-13, việc BA đã làm và câu hỏi còn mở. Không gộp nhánh; kết luận theo quyết định của leader; dẫn chứng ghi theo file và số dòng trong các nhánh.

## 1. Kết luận

- `docs/prd` đã nằm trọn trong `develop` (b4b62f6, 18/12/2026). Ba nhánh `feat/p0-write-api-contract`, `feat/ui-screens-r2`, `docs/financial-model-v2` chưa gộp vào `develop` (DC-16).
- Đặc tả BA và bộ dev lệch ở 16 chủ đề, DC-01 đến DC-16 (mục 4).
- Nguyên tắc xử lý: chi tiết giao diện theo code và `backend/CONTRACT.md` v0.2; luật nghiệp vụ theo đề bài, đặc tả BA và quyết định 19/12/2026; chỗ code lệch thì dev sửa (mục 3).
- Lệch lớn nhất: luồng duyệt hai người cho hồ sơ ≤ 1.000.000đ (DC-04), AI chạy bằng nút (DC-07), thiếu bước gửi và thiếu vòng đời sau duyệt (DC-06).
- Tài liệu Prompt Engineering nộp bài là `docs/specs/PROMPT_DOC.md` vì khớp mã nguồn (`ai/app/api/schemas.py`, `ai/app/domain/models.py`). File prompt của BA là đặc tả nghiệp vụ (DC-12).
- README trên `develop` thiếu mục Testing (DC-15).
- Có 13 yêu cầu dev, DEV-01 đến DEV-13 (mục 8). BA đã cập nhật tài liệu ngày 19/12/2026 (mục 9).

## 2. Bản đồ nhánh

Nguồn: quyết định của leader ngày 19/12/2026, sau `git fetch` ngày 19/12/2026.

| Nhánh | Nội dung | Quan hệ với `docs/prd` |
|---|---|---|
| `develop` (b4b62f6, 18/12) | Toàn bộ `docs/prd` (PR #4) + code backend (7 API đọc), AI service (`/v1/explain`, `/v1/draft`, `/v1/vpbank-suggestion`), frontend 9 màn hình, `docs/specs/API_SPEC.md`, `PROMPT_DOC.md`, `SEQUENCE_DIAGRAM*.md`, `DESIGN_SYSTEM.md`, `HANDOFF_VA_KE_HOACH_DEV.md`, `CODE_CONVENTION.md`, `HUONG_DAN_CHAY_VA_TEST.md` | `docs/prd` đã nằm trọn trong `develop` |
| `feat/p0-write-api-contract` (05d7ada, 17/12, Backend) | `backend/CONTRACT.md` v0.2: API ghi (submit, approve, reject, wait-confirmations, consent, explain, draft, demo-actors, demo/reset) | Chưa gộp vào `develop` |
| `feat/ui-screens-r2` (770add8, 17/12, Frontend) | Thêm `ApprovalQueue`, `ChannelAdvice`, `RmView`; làm lại `Overview` (5 thẻ tiền, bản đồ tiền theo bên giữ, chỉ số theo kênh), `CashflowHealth` | Tách từ `develop` cũ; chưa gộp |
| `docs/financial-model-v2` (c128e28, 18/12, Tài chính) | Đề xuất mô hình tài chính v2.1 + 4 biểu đồ | Tách từ `develop` cũ; chưa gộp; đã đánh giá ở `docs/review/danh_gia_mo_hinh_tai_chinh_2_0_2026-12-19.md` |
| `feat/b1-reconciliation-engine` | Engine đối soát, API đọc | Đã gộp vào `develop` |
| `docs/research-vpbank-credit-roi`, `docs/pm-feature-scope-p0-p1-p2` | Nghiên cứu cũ, BRD v1.0 | Đã gộp qua PR #1, #2, #5 |
| Đã xóa trên remote | `feat/f1-skeleton`, `feat/f2-f4-skeleton` | — |

Người phụ trách theo HANDOFF: tích hợp và chuẩn hóa: Huy; Backend: Thịnh; Frontend: Sơn. Tài chính: tác giả đề xuất v2.1. BA: chủ nhánh `docs/prd`.

## 3. Nguyên tắc xử lý

Nguồn: quyết định của leader ngày 19/12/2026.

| # | Nguyên tắc | Phạm vi |
|---|---|---|
| 1 | Chi tiết giao diện (đường dẫn, tên trường, mã lỗi, schema JSON, nội dung prompt) theo code và `backend/CONTRACT.md` v0.2. Tài liệu BA giữ thiết kế đích và thêm bảng ánh xạ. | API, mã lỗi, schema, prompt |
| 2 | Luật nghiệp vụ (số cấp, ai duyệt, vòng đời, mục đích đồng ý, AI tự chạy, che dữ liệu) theo đề bài, đặc tả BA và quyết định 19/12/2026. Chỗ code lệch thì dev sửa. | Luật duyệt, vòng đời, đồng ý, AI, che dữ liệu |

## 4. Kết quả đối chiếu theo chủ đề

Nguồn dẫn chứng: bản đối chiếu hợp đồng và đặc tả (hợp đồng API, luật duyệt, vòng đời, đồng ý, mã lỗi, kế hoạch dev) và bản đối chiếu prompt và sơ đồ tuần tự (prompt AI, sơ đồ tuần tự). Số sau dấu `:` là số dòng trong file được dẫn. `backend/CONTRACT.md` thuộc nhánh `feat/p0-write-api-contract`; các file còn lại của bộ dev thuộc nhánh `develop`.

| Mã | Chủ đề | Bộ dev (dẫn chứng) | Đặc tả BA (dẫn chứng) | Quyết định | Bên sửa |
|---|---|---|---|---|---|
| DC-01 | Tiền tố và tài nguyên API | `docs/specs/API_SPEC.md:25` "Prefix: `/api/*` và `/health`"; `docs/specs/API_SPEC.md:112-116` `/api/merchants/{merchant_id}/proposals`, `POST /api/orders/{order_id}/proposals`; `backend/CONTRACT.md:306` `/api/proposals/{action_id}/submit` | `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:248` `POST /api/v1/orders/{order_id}/hold-confirmation`; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:327` `case_id` "Mã hồ sơ"; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:183` `POST /api/v1/orders/{order_id}/hold-confirmation` | MVP dùng quy ước dev (`/api/...`, tài nguyên `orders`, `proposals/{action_id}`). `action_id` (đề xuất) ứng với hồ sơ của BA; mỗi đơn ngoại lệ một đề xuất đang mở. BA thêm bảng ánh xạ và trang API một trang | BA |
| DC-02 | Mã lỗi | `backend/CONTRACT.md:400` `ROLE_FORBIDDEN`; `backend/CONTRACT.md:401` `SELF_APPROVAL_FORBIDDEN`; `backend/CONTRACT.md:402` `DUPLICATE_APPROVER`; `backend/CONTRACT.md:406` `STATE_CONFLICT`; `backend/CONTRACT.md:176` chéo cửa hàng → `404 NOT_FOUND`; `backend/CONTRACT.md:383-391` khung `{"detail": {"code", "message"}}`; `docs/specs/API_SPEC.md:31` chéo cửa hàng → `403 Forbidden`; `docs/specs/API_SPEC.md:51,517` quá 65s → 504 | `docs/functions/N_nen_tang_kiem_soat/01_yeu_cau_chi_tiet.md:24` `PERMISSION_DENIED`; `docs/functions/N_nen_tang_kiem_soat/01_yeu_cau_chi_tiet.md:48` `CROSS_TENANT_DENIED`; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:190` `HARD_RULE_VIOLATION` với `details.rule` 1–5; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:179` `INVALID_STATE`; `docs/functions/N_nen_tang_kiem_soat/01_yeu_cau_chi_tiet.md:389` khung `error.code`, `error.message`, `error.details` | Dùng mã của dev; bảng ánh xạ ở `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 (mục 6). Dev tự thống nhất: chéo cửa hàng 404 (CONTRACT) hay 403 (API_SPEC); AI quá hạn 503 (CONTRACT) hay 504 (API_SPEC) | BA; dev thống nhất nội bộ |
| DC-03 | Vai trò | `backend/CONTRACT.md:186-199` "Kế toán viên demo" (`SUBMITTER`), "Kế toán trưởng demo" (`APPROVER_L1`), "Chủ cửa hàng demo" (`APPROVER_L2`); `docs/specs/API_SPEC.md:32` không có Q1–Q5; `docs/specs/SEQUENCE_DIAGRAM.md:45,145-152` "Chủ cửa hàng B (Checker)" duyệt cấp 1; `backend/CONTRACT.md:588` "kế toán hoặc trưởng vận hành duyệt cấp 1 … chủ cửa hàng duyệt cấp 2" | `docs/functions/N_nen_tang_kiem_soat/01_yeu_cau_chi_tiet.md:129` "Kế toán (Q1, Q2); Quản lý (Q1, Q3, Q4); Chủ cửa hàng (Q1, Q2, Q3, Q4, Q5). Vai trò ngân hàng: RM"; `docs/overview/02_chuc_nang_scope_uu_tien.md:20`; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:37` "mặc định Quản lý"; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:135` "Cấp 1: Quản lý; cấp 2: Chủ cửa hàng"; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:230` RM "chỉ xem SC-1, SC-5, SC-10; không có quyền truy cập SC-3" | Ánh xạ: `SUBMITTER` ↔ Kế toán (Q2); `APPROVER_L1` ↔ Quản lý (Q3), tên hiển thị đổi thành "Quản lý demo"; `APPROVER_L2` ↔ Chủ cửa hàng (Q3, Q5). RM, Tuân thủ: chỉ xem, P1 trong code. Dev sửa SEQUENCE_DIAGRAM cho cấp 1 là Quản lý | BA ánh xạ; dev đổi tên hiển thị và sơ đồ |
| DC-04 | Bước nộp và số người cho hồ sơ ≤ 1.000.000đ | `backend/CONTRACT.md:306` `POST /api/proposals/{action_id}/submit` bởi `SUBMITTER`; `backend/CONTRACT.md:317` level 1/2 chuyển `PENDING_APPROVAL`; `backend/CONTRACT.md:177` người nộp "bị cấm duyệt ở cả 2 cấp" → `403 SELF_APPROVAL_FORBIDDEN`; `backend/CONTRACT.md:343` "Client không bao giờ tự tạo proposal; `action_proposals` do engine tạo là nguồn duy nhất"; `frontend/src/domain/proposals.ts` (nhánh `feat/ui-screens-r2`) bắt buộc `maker_name` và người duyệt khác người lập | `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:121` nháp khớp kiểm lại của luật thì chuyển thẳng "Chờ duyệt cấp 1", sửa nháp của người có Q2 là tùy chọn; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:217` luật cứng 3; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:24` người sửa nháp không duyệt cấp cuối; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:135` hồ sơ 1 cấp cấp 1 Quản lý | Theo quyết định 19/12: engine và AI là bên soạn; đề xuất qua kiểm lại của luật thì vào thẳng `PENDING_APPROVAL`; bước submit thành tùy chọn (chỉ dùng khi người có Q2 sửa nháp); hồ sơ 1 cấp do một `APPROVER_L1` duyệt. Hồ sơ 2 cấp giữ hai người khác nhau và người đã sửa nháp không duyệt cấp cuối | Dev |

| DC-05 | Bảng hành động, chargeback, chống chia nhỏ | `backend/CONTRACT.md:108` chỉ nêu amount và `changes_books`; `docs/specs/API_SPEC.md:81` `ProposalActionType` gồm `"claim"`, `"refund"`, `"journal"`, `"investigate"`; `backend/CONTRACT.md:100` `CHARGEBACK` chỉ xếp nhóm "Realized/at-risk cash loss"; không có dòng về chống chia nhỏ (0 kết quả trong 3 file dev, bản đối chiếu hợp đồng và đặc tả mục Q1) | `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:46-49` bảng hành động: hoàn tiền cho khách, xóa nợ, ghép khoản báo có — "Có" — "2"; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:35` "(CHARGEBACK: 2 cấp)"; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:52` "2 cấp cho mọi mức tiền"; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:36` chống chia nhỏ trên `tong_tien_hanh_dong_cung_ho_so` và `tong_tien_cung_ben_giu_tien_trong_ngay`; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:393` E-M3-31 | Dev thêm: `CHARGEBACK` luôn 2 cấp; `changes_books = true` cho hoàn tiền, chỉnh sổ, xóa nợ, ghép báo có. Chống chia nhỏ phần "cùng hồ sơ" đã thỏa vì mỗi đơn một đề xuất đang mở; phần "cùng bên giữ tiền trong ngày" chuyển P1 | Dev; BA ghi P1 |
| DC-06 | Vòng đời | `backend/CONTRACT.md:224` `status` thuộc `"PROPOSED"`, `"PENDING_APPROVAL"`, `"APPROVED"`, `"REJECTED"`; `docs/specs/API_SPEC.md:166` tương tự; `backend/CONTRACT.md:359-360` `APPROVED`, `REJECTED` terminal; `backend/CONTRACT.md:366` `APPROVED` không tự động hoàn tiền, ghi sổ hay tạo claim; không có endpoint gửi; không có dòng về đóng hồ sơ (bản đối chiếu hợp đồng và đặc tả mục Q3) | `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:11` bảy trạng thái; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:106-114` ST-1…ST-7; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:122-128`; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:220` "Gửi" là thao tác riêng; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:29` người duyệt cấp cuối được gửi; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:170,184` đóng hồ sơ, không có đường tự đóng | MVP code: Phát hiện ↔ `PROPOSED`; Chờ duyệt cấp N ↔ `PENDING_APPROVAL`; Đã duyệt ↔ `APPROVED`; từ chối ↔ `REJECTED` (BA: về Phát hiện; dev: đề xuất mới do engine tạo, tương đương). Dev thêm `POST /api/proposals/{action_id}/send` (người duyệt cấp cuối, gửi mô phỏng) → trạng thái `SENT`. Đang theo dõi, Chờ xác nhận đóng, Đã đóng: đặc tả giữ, code P1 | Dev (send); BA ghi phạm vi MVP |
| DC-07 | AI tự chạy | `backend/CONTRACT.md:311-312` `POST /api/orders/{order_id}/explain`, `/draft`; `backend/CONTRACT.md:232` `next_actions` có "explain", "draft"; `docs/specs/SEQUENCE_DIAGRAM.md:68,87` "Bấm Giải thích bằng AI", "Bấm Soạn nháp khiếu nại sàn/ĐVVC"; `frontend/src/components/AiAssist.tsx` hàm `handleExplain` gọi khi bấm nút | `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:273` "AI luồng L1 tự chạy ngay khi hồ sơ mở … không cần bấm"; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:275` nút "Tạo lại giải thích". Ghi chú: `docs/functions/M3_ho_so_xu_ly/05_so_do_tuan_tu.md:36,77` còn mô tả nút bấm (luồng cũ, bản đối chiếu prompt và sơ đồ tuần tự mục Q7) | Frontend gọi explain khi mở SC-3 (có kết quả lưu sẵn thì dùng lại), gọi draft theo loại hành động của đề xuất; nút "Tạo lại giải thích" giữ để sinh lại | Dev (Frontend, AI) |
| DC-08 | Kiểm lại đầu ra AI | `docs/specs/PROMPT_DOC.md:25` lệch thì "chuyển về bộ sinh mẫu xác định"; `docs/specs/PROMPT_DOC.md:28` `fallback_used: true`; `docs/specs/API_SPEC.md:50` LLM lỗi hoặc sai JSON → `200 OK` với `fallback_used: true`; kiểm tiền VND, dấu, `record_id`; không nêu kiểm ngày (bản đối chiếu prompt và sơ đồ tuần tự mục Q3) | `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:98` "chặn nháp, trả rule_check = mismatch, hiển thị giá trị luật"; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:105-109` kiểm số tiền, ngày, mã; `docs/functions/M3_ho_so_xu_ly/07_prompt.md:386` trả 422 `BUSINESS_RULE_VIOLATION` | Chấp nhận cách của dev (người dùng không bao giờ thấy số sai; số hiển thị là số luật). Dev thêm kiểm ngày và hiện nhãn "Đầu ra AI lệch số liệu luật, đã thay bằng mẫu theo luật" khi `fallback_used` do lệch số; dùng cho cảnh video | BA ghi chấp nhận; dev thêm kiểm ngày và nhãn |

| DC-09 | Che dữ liệu | `backend/app/pii.py` giữ 2 ký tự đầu và 2 ký tự cuối số điện thoại, số tài khoản; `docs/specs/PROMPT_DOC.md:148-149` "liên hệ 09******78 … tài khoản ngân hàng 19**********34"; `docs/specs/PROMPT_DOC.md:24` mọi chuỗi tự do (`note`, `draft_content`, `reason`…) đi qua `mask_text()`; `docs/specs/PROMPT_DOC.md:69` "Danh sách chứng từ (đã che PII)"; `docs/specs/SEQUENCE_DIAGRAM.md:83` khóa đệm `order_id+analysis_type+rule_version+as_of_date` | `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:51-56` `[TÊN_NGƯỜI_MUA]`, `[SĐT]`, `[EMAIL]`, "Giữ 4 số cuối … ****1234"; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:58` "Loại bỏ hoàn toàn… Không gửi AI dưới mọi dạng, kể cả đã che"; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:66` chặn 422 "MASKING_FAILED"; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:142-149` khóa đệm có `merchant_id`; `docs/functions/M3_ho_so_xu_ly/05_so_do_tuan_tu.md:59` "404 khi hồ sơ không thuộc cửa hàng" | Dev đổi mẫu che theo BA (SĐT → `[SĐT]`; tài khoản → `****` + 4 số cuối) và không đưa `note`, `reason`, `draft_content` do người dùng nhập vào payload AI; tóm tắt chứng từ do hệ thống sinh được gửi sau khi che. Khóa bộ nhớ đệm AI thêm `merchant_id` | Dev |
| DC-10 | Đồng ý | `backend/CONTRACT.md:310` `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`; `docs/specs/API_SPEC.md:78` `"vpbank_sharing"`, `"ai_explanation"`; `backend/CONTRACT.md:310` `PUT /api/merchants/{merchant_id}/consent` do `APPROVER_L2`; `backend/CONTRACT.md:428` chưa có bản ghi → cả hai `false`; `backend/CONTRACT.md:435-436` thu hồi có hiệu lực ngay, `403 CONSENT_REVOKED` | `docs/functions/N_nen_tang_kiem_soat/01_yeu_cau_chi_tiet.md:35` MĐ1 `share_with_vpbank`, MĐ2 `verified_revenue_other_purpose`, "Bật hoặc thu hồi do người có Q5"; `docs/functions/N_nen_tang_kiem_soat/01_yeu_cau_chi_tiet.md:36-38` chặn theo mục đích, ẩn cửa hàng khỏi RM, vô hiệu hóa kết quả AI đã lưu cho RM; `docs/overview/02_chuc_nang_scope_uu_tien.md:105` "Mặc định tắt, thu hồi được" | Ánh xạ: `ai_explanation` ↔ mục đích bắt buộc để vận hành (xử lý dữ liệu đối soát gồm AI trên dữ liệu đã che), bật khi chủ cửa hàng chấp nhận lần đầu; `vpbank_sharing` ↔ MĐ1 (tùy chọn, mặc định tắt); MĐ2 tín dụng thuộc lộ trình, code chưa cần. `APPROVER_L2` ↔ Chủ cửa hàng (Q5) | BA ánh xạ; dev thêm màn hình một lần nếu kịp |
| DC-11 | Xác nhận "chờ" IN_TRANSIT | `backend/CONTRACT.md:309` `POST /api/orders/{order_id}/wait-confirmations`, vai trò `SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`, body `{"note": string?}`; `backend/CONTRACT.md:320` không đổi trạng thái đề xuất; đơn không `IN_TRANSIT` → `409 STATE_CONFLICT` | `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:248` một người có Q3 xác nhận nhiều đơn một lần; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:319` `cho_den_ngay`; `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:392` E-M3-30; `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:50` "Không phải hành động tiền… Một người có Q3, ngoài ma trận" | Dev giới hạn cho `APPROVER_L1`/`APPROVER_L2`; nhiều đơn một lần và `cho_den_ngay` chuyển P1 | Dev; BA ghi P1 |
| DC-12 | Prompt | `docs/specs/PROMPT_DOC.md:53,73-74` `POST /v1/explain` … `{"what_happened"…"why"…"next_step"}`; `docs/specs/PROMPT_DOC.md:77,81-83,94` `POST /v1/draft` … "claim", "refund", "journal", `{"draft_type": …, "content": "string"}`; `docs/specs/PROMPT_DOC.md:97,116-123` `POST /v1/vpbank-suggestion` … "service", "scope_note", "fee_text", "settlement_time_text", "source_text"; `ai/app/api/schemas.py`, `ai/app/domain/models.py` dùng khóa `what_happened`, `why`, `next_step`, `draft_type` (`claim`, `refund`, `journal`); không thấy luồng L2 trong 3 file dev; nhãn `docs/specs/SEQUENCE_DIAGRAM.md:85` "AiBanner tham khảo" | `docs/functions/M3_ho_so_xu_ly/07_prompt.md:72-93` "giai_thich"…"do_tin_cay"…"giai_thuyet"…"nhap"; `docs/functions/M3_ho_so_xu_ly/07_prompt.md:85` `loai_nhap` gồm `khieu_nai`, `doi_tien`, `hoan_tien`, `chinh_so`; `docs/functions/M6_kenh_thu_vpbank/07_prompt.md:9-14,54-61` L3 … "answer"…"citations"…"needs_vpbank_confirmation"…"uses_rule_data"; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:9-10` L1, L2, L3; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:27-29` nhãn "Do AI soạn, cần người duyệt"… | Tài liệu Prompt Engineering nộp bài là `docs/specs/PROMPT_DOC.md` (khớp mã nguồn). File prompt của BA là đặc tả nghiệp vụ, thêm dòng dẫn chiếu. L2 (tóm tắt) chưa có trong code: P1 | BA |

| DC-13 | Màn hình | Màn hình code: Home, Overview, Dashboard, Orders, OrderDetail, ApprovalQueue (r2), ChannelAdvice (r2), AuditConsent, ImportData, PeriodReport, CashflowHealth, RmView (r2); `docs/HANDOFF_VA_KE_HOACH_DEV.md:86` "Mở khóa chọn kỳ ở `PeriodReport` và nút gửi file ở `ImportData`"; không có dòng nào trong HANDOFF về F-28 (bản đối chiếu hợp đồng và đặc tả mục Q10); chưa có SC-11, SC-12, SC-13, chuông cảnh báo F-28 (quyết định DC-13; bản đối chiếu hợp đồng và đặc tả, bản đối chiếu prompt và sơ đồ tuần tự không có dòng đối chiếu danh sách màn hình) | `docs/functions/M3_ho_so_xu_ly/01_yeu_cau_chi_tiet.md:230` RM chỉ xem SC-1, SC-5, SC-10, không vào SC-3; `docs/overview/02_chuc_nang_scope_uu_tien.md:60` F-28 nút [Chạy hằng ngày]; `docs/functions/M3_ho_so_xu_ly/05_so_do_tuan_tu.md:188` nút Xác nhận chờ | Ánh xạ SC ↔ màn hình code (mục 5). Chấp nhận `RmView` (đã làm) làm màn hình RM chỉ xem. `Overview` là SC-1; `Dashboard` gộp vào Overview hoặc làm trang chi tiết kênh (P1). BA ghi RM không có màn hình riêng | BA ánh xạ; dev gộp nếu kịp |
| DC-14 | Kế hoạch dev (HANDOFF) | `docs/HANDOFF_VA_KE_HOACH_DEV.md:68` P0 chỉ "API ghi B2 — Phê duyệt Maker–Checker (1 cấp / 2 cấp)", ngưỡng `> 1.000.000 ₫` hoặc `changes_books = true` bắt buộc 2 người duyệt khác nhau; `docs/HANDOFF_VA_KE_HOACH_DEV.md:70` P0 "Expose `/api/orders/{order_id}/explain` và `/api/orders/{order_id}/draft`"; `docs/HANDOFF_VA_KE_HOACH_DEV.md:69` consent theo `vpbank_sharing`, `ai_explanation`; `docs/HANDOFF_VA_KE_HOACH_DEV.md:72` P1 API lọc báo cáo theo kỳ, API upload CSV; không có AI tự chạy, gửi, vòng đời sau duyệt, F-28, đồng ý một màn hình (bản đối chiếu hợp đồng và đặc tả mục Q10) | `docs/overview/02_chuc_nang_scope_uu_tien.md:51` F-01 P0; `docs/overview/02_chuc_nang_scope_uu_tien.md:83` F-21 P0; `docs/overview/02_chuc_nang_scope_uu_tien.md:68` F-04 P0; `docs/overview/02_chuc_nang_scope_uu_tien.md:69` F-05 P0; `docs/overview/02_chuc_nang_scope_uu_tien.md:60` F-28 P0; `docs/overview/02_chuc_nang_scope_uu_tien.md:76` F-08 P0 | Bổ sung vào kế hoạch đội; F-01 và F-21 giữ P0 trong đặc tả nhưng code chạy dữ liệu mẫu đã nạp sẵn là chấp nhận được cho video | Huy điều phối |
| DC-15 | README Testing | `README.md` trên `develop` chưa có mục Testing (quyết định DC-15; bản đối chiếu hợp đồng và đặc tả, bản đối chiếu prompt và sơ đồ tuần tự không có dòng đối chiếu README) | Đề bài bắt buộc: 4 tình huống, 2 góc nhìn cửa hàng, ca biên (quyết định DC-15). BA cung cấp bảng tình huống từ BRD Phụ lục B.1 | Dev viết; BA cung cấp bảng tình huống từ BRD Phụ lục B.1 | Dev, BA |
| DC-16 | Gộp nhánh | `backend/CONTRACT.md` trên nhánh `feat/p0-write-api-contract` (05d7ada, 17/12) chưa gộp vào `develop`; `frontend/src/domain/proposals.ts` trên nhánh `feat/ui-screens-r2` (770add8, 17/12) tách từ `develop` cũ, chưa gộp (bản đồ nhánh, mục 2; bản đối chiếu hợp đồng và đặc tả, bản đối chiếu prompt và sơ đồ tuần tự không có dòng đối chiếu trạng thái nhánh) | `docs/prd` đã nằm trọn trong `develop` (b4b62f6, 18/12; bản đồ nhánh, mục 2) | Thứ tự PR đề xuất: (1) `feat/p0-write-api-contract`; (2) `feat/ui-screens-r2` sau khi rebase lên `develop`; (3) từ `docs/financial-model-v2` chỉ lấy 2 commit tài liệu (9ef4019, c128e28) hoặc thay bằng mô hình v2.2; (4) tài liệu mới trên `docs/prd` (BA commit) | Huy, chủ từng nhánh |

## 5. Ánh xạ màn hình SC ↔ code

Nguồn: quyết định của leader ngày 19/12/2026.

| SC | Tên | Màn hình code | Nhánh |
|---|---|---|---|
| SC-0 | Đăng nhập và chọn cửa hàng | Chưa có màn hình đăng nhập; dùng tài khoản demo (`GET /api/demo-actors`) | p0 (hợp đồng) |
| SC-1 | Tổng quan cửa hàng | `Overview.tsx` (r2); `Dashboard.tsx` (develop) trùng một phần | r2, develop |
| SC-2 | Việc cần xử lý | `Home.tsx` "Việc cần làm"; `Orders.tsx` danh sách đơn | develop |
| SC-3 | Chi tiết đơn và hồ sơ | `OrderDetail.tsx` + `AiAssist.tsx` | develop |
| SC-4 | Hàng chờ duyệt | `ApprovalQueue.tsx` | r2 |
| SC-5 | Kênh thu và phương án VPBank | `ChannelAdvice.tsx` + `VpbankSuggestion.tsx` | r2 |
| SC-6 | Đồng ý và chia sẻ | `AuditConsent.tsx` (phần đồng ý) | develop |
| SC-8 | Nạp dữ liệu | `ImportData.tsx` (nút gửi tệp khóa, P1 theo HANDOFF) | develop |
| SC-9 | Báo cáo theo kỳ | `PeriodReport.tsx` (chọn kỳ khóa, P1 theo HANDOFF) | develop |
| SC-10 | Sức khỏe dòng tiền | `CashflowHealth.tsx` | develop, r2 |
| SC-11 | Lịch tiền về | Chưa có | — |
| SC-12, SC-13 | Quản trị vai trò, cấu hình | Chưa có (P1) | — |
| SC-14 | Nhật ký kiểm toán | `AuditConsent.tsx` (phần nhật ký) | develop |
| RM | Góc nhìn RM | `RmView.tsx` | r2 |
| F-28 | Chuông cảnh báo, nút Chạy hằng ngày | Chưa có | — |

Ghi chú: RM và Tuân thủ chỉ xem; BA ghi RM không có màn hình riêng (DC-13; quy ước tài liệu mục 11: SC-7 không dùng từ v1.1, RM dùng SC-0, SC-1, SC-5, SC-10 ở chế độ chỉ xem). Màn hình r2 thuộc nhánh `feat/ui-screens-r2`, chưa gộp vào `develop` (DC-16).

## 6. Bảng ánh xạ mã lỗi

Nguồn: quyết định của leader ngày 19/12/2026. Bảng này nằm trong `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 (BA cập nhật ngày 19/12/2026).

| Đặc tả BA | Triển khai | Ghi chú |
|---|---|---|
| 401 `UNAUTHENTICATED` | 401 `ACTOR_REQUIRED` | MVP dùng tài khoản demo qua header |
| 403 `PERMISSION_DENIED` | 403 `ROLE_FORBIDDEN` | |
| 403 `HARD_RULE_VIOLATION` rule 2 | 403 `DUPLICATE_APPROVER` | |
| 403 `HARD_RULE_VIOLATION` rule 3 | 403 `SELF_APPROVAL_FORBIDDEN` (người đã sửa nháp) | Sau DC-04: áp cho người sửa nháp, không áp cho engine |
| 403 `CROSS_TENANT_DENIED` | 404 `NOT_FOUND` (CONTRACT) | Dev thống nhất với API_SPEC (DEV-10) |
| 403 `CONSENT_REQUIRED` | 403 `CONSENT_REQUIRED`, `CONSENT_REVOKED` | |
| 409 `INVALID_STATE` | 409 `STATE_CONFLICT`, `PROPOSAL_STALE`, `ORDER_IN_TRANSIT_LOCKED` | |
| 400/422 `VALIDATION_ERROR` | 422 `VALIDATION_ERROR` | BA thống nhất 422 cho từ chối thiếu lý do |
| 422 `BUSINESS_RULE_VIOLATION` | Chưa có; đầu ra AI lệch dùng mẫu xác định (`fallback_used`) | DC-08 |
| 503 `AI_UNAVAILABLE` | 503 `AI_UNAVAILABLE` | |

## 7. Mâu thuẫn nội bộ trong bộ dev

Nguồn: mục NOT FOUND / UNSURE của bản đối chiếu hợp đồng và đặc tả, bản đối chiếu prompt và sơ đồ tuần tự mục Q5–Q7, và mã nguồn frontend nhánh `feat/ui-screens-r2`. Các mục này được xử lý ở DEV-01, DEV-07, DEV-10.

| # | Chủ đề | Bên thứ nhất | Bên thứ hai | Ghi chú |
|---|---|---|---|---|
| 1 | AI quá hạn: 503 hay 504 | `backend/CONTRACT.md:411` timeout → 503 `AI_UNAVAILABLE` | `docs/specs/API_SPEC.md:51,517` quá 65s → 504 | DEV-10 |
| 2 | AI lỗi, mạng, sai JSON: 503 hay 200 | `backend/CONTRACT.md:411` lỗi mạng, 5xx hoặc response AI không hợp lệ → 503 `AI_UNAVAILABLE` | `docs/specs/API_SPEC.md:50` LLM lỗi hoặc sai JSON → `200 OK` với `fallback_used: true` | DEV-10; `docs/specs/PROMPT_DOC.md:28` cũng ghi fallback 200 |
| 3 | Chéo cửa hàng: 404 hay 403 | `backend/CONTRACT.md:176` truy cập resource của cửa hàng khác → `404 NOT_FOUND` | `docs/specs/API_SPEC.md:31` chéo cửa hàng → `403 Forbidden` | DEV-10 |
| 4 | Maker tự duyệt: 403 hay 400 | `backend/CONTRACT.md:401` `403 SELF_APPROVAL_FORBIDDEN` | `docs/specs/API_SPEC.md:515` Maker tự duyệt → `400 Bad Request`; `docs/specs/SEQUENCE_DIAGRAM.md:213` "400 Bad Request" | DEV-01, DEV-10 |
| 5 | Vai trò cấp duyệt 1: SEQUENCE_DIAGRAM khác CONTRACT | `backend/CONTRACT.md:186-199,588` `APPROVER_L1` là "Kế toán trưởng demo"; cấp 1 do "kế toán hoặc trưởng vận hành" duyệt; `backend/CONTRACT.md:179` vai trò là generic, "đang chờ mentor và Yen xác nhận" | `docs/specs/SEQUENCE_DIAGRAM.md:45,124,145-152` "Chủ cửa hàng B (Checker)" duyệt cấp 1 | DEV-07 |
| 6 | Frontend r2 tự tạo đề xuất, so tên hiển thị, khác CONTRACT | `frontend/src/domain/proposals.ts` (nhánh `feat/ui-screens-r2`) bắt buộc `maker_name` và người duyệt khác người lập; `docs/specs/SEQUENCE_DIAGRAM.md:203` `same_approver(maker_name, approver_1)` so tên hiển thị; `docs/specs/API_SPEC.md:112-116` có `POST /api/orders/{order_id}/proposals` → 201 (`docs/specs/API_SPEC.md:114`) | `backend/CONTRACT.md:343` "Client không bao giờ tự tạo proposal; `action_proposals` do engine tạo là nguồn duy nhất"; `backend/CONTRACT.md:178` cấp 2 bắt buộc hai `actor_id` khác nhau | DEV-01 |
| 7 | Vai trò cố định hay generic trong CONTRACT | `backend/CONTRACT.md:186-199` roster 3 tài khoản cố định (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`) và `backend/CONTRACT.md:588` gán việc duyệt theo vai trò cụ thể | `backend/CONTRACT.md:179` vai trò là generic, đang chờ mentor và Yen xác nhận | Chờ chốt (mục 10) |
| 8 | Khung lỗi đọc và ghi | `backend/CONTRACT.md:395` read API giữ format lỗi chuỗi; `docs/specs/API_SPEC.md:52` FastAPI `{"detail": "..."}` | `backend/CONTRACT.md:383-391` write API `{"detail": {"code", "message"}}` | Cần thống nhất khi gộp nhánh |
| 9 | Lớp che PII phía AI | `docs/specs/PROMPT_DOC.md:24` ghi "ai/app/domain/pii.py (cần bổ sung ở tầng AI)" | `backend/app/pii.py` đã có lớp che phía Backend | UNSURE của bản đối chiếu prompt và sơ đồ tuần tự; mã nguồn AI chưa xác nhận |
| 10 | Sửa nháp của người có Q2 | `docs/specs/SEQUENCE_DIAGRAM.md:96` "Hiển thị bản nháp để Kế toán kiểm tra & chỉnh sửa"; `backend/CONTRACT.md:306` submit bởi `SUBMITTER` | `backend/CONTRACT.md:343` client không bao giờ tự tạo proposal; CONTRACT không có khái niệm sửa nháp | DEV-01 |

## 8. Yêu cầu dev

Nguồn: quyết định của leader ngày 19/12/2026.

| Mã | Việc | Người | Hạn | Xong khi |
|---|---|---|---|---|
| DEV-01 | DC-04: đề xuất qua kiểm lại vào thẳng chờ duyệt; submit tùy chọn; 1 cấp = 1 người duyệt; bỏ ràng buộc "người duyệt khác người lập" khi người lập là engine; frontend `proposals.ts` bỏ bắt buộc `maker_name` của người | Thịnh, Sơn | 21/12 | ORD-00047 do 1 người duyệt; ORD-00373 cần 2 người khác nhau |
| DEV-02 | DC-05: CHARGEBACK 2 cấp; `changes_books` cho hoàn tiền, chỉnh sổ, xóa nợ, ghép báo có | Thịnh | 21/12 | Kiểm thử bảng hành động qua |
| DEV-03 | DC-06: endpoint send, trạng thái SENT, nút Gửi ở SC-4 | Thịnh, Sơn | 21/12 | Video cảnh 4 chạy được |
| DEV-04 | DC-07: explain tự chạy khi mở SC-3; draft theo loại hành động | Sơn, Huy | 21/12 | Mở SC-3 đã có kết luận AI |
| DEV-05 | DC-08: kiểm ngày trong hậu kiểm; nhãn khi thay bằng mẫu | Huy | 21/12 | Video cảnh 6 chạy được |
| DEV-06 | DC-09: mẫu che theo BA; bỏ ghi chú tự do khỏi payload AI; khóa đệm có `merchant_id` | Huy, Thịnh | 21/12 | Kiểm thử che dữ liệu qua |
| DEV-07 | DC-03: đổi "Kế toán trưởng demo" thành "Quản lý demo"; sửa SEQUENCE_DIAGRAM cấp 1 | Thịnh, Huy | 20/12 | Tên vai trò khớp BRD |
| DEV-08 | DC-11: `wait-confirmations` chỉ cho vai trò duyệt | Thịnh | 21/12 | Kế toán gọi bị 403 |
| DEV-09 | F-28 bản rút gọn theo `docs/functions/M2_doi_soat/08_chay_tu_dong_va_canh_bao.md`, đường dẫn theo mục 5 | Thịnh, Sơn | 21/12 | AC-28-02, AC-28-03 qua |
| DEV-10 | DC-02: thống nhất 404/403 chéo cửa hàng và 503/504 AI giữa CONTRACT và API_SPEC | Thịnh, Huy | 20/12 | Hai tài liệu dev không mâu thuẫn |
| DEV-11 | DC-15: mục Testing trong README | Huy | 22/12 | Có 4 tình huống, 2 góc nhìn, ca biên, commit hash |
| DEV-12 | DC-16: gộp nhánh theo thứ tự | Huy | 20/12 | `develop` có contract và màn hình r2 |
| DEV-13 | DC-10: màn hình đồng ý một lần (mục đích bắt buộc ↔ `ai_explanation`; tùy chọn ↔ `vpbank_sharing`) | Sơn | 21/12, nếu kịp | Video cảnh 7 chạy được |

## 9. Việc BA đã làm trong tài liệu ngày 19/12/2026

| # | Việc | Tài liệu | Nội dung |
|---|---|---|---|
| 1 | Trang API một trang | `docs/overview/05_api_mot_trang.md` | Trang API một trang theo DC-01 |
| 2 | Bảng ánh xạ mã lỗi và quy ước triển khai | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 | Bảng ánh xạ mã lỗi BA → triển khai (mục 6) và quy ước triển khai |
| 3 | Dòng đối chiếu Backend | Cuối mỗi file `06_api.md` | Dòng "Cần đối chiếu với Backend" theo quy ước tài liệu mục 13 |
| 4 | Dòng dẫn chiếu PROMPT_DOC | Các file prompt: `docs/functions/M3_ho_so_xu_ly/07_prompt.md`, `docs/functions/M6_kenh_thu_vpbank/07_prompt.md` (và file prompt L2 của M5 theo quy ước tài liệu mục 12) | Dẫn chiếu `docs/specs/PROMPT_DOC.md` là tài liệu Prompt nộp bài; file prompt BA là đặc tả nghiệp vụ (DC-12) |
| 5 | Sơ đồ tuần tự M3 | `docs/functions/M3_ho_so_xu_ly/05_so_do_tuan_tu.md` | Cập nhật luồng AI tự chạy khi mở hồ sơ (DC-07) |
| 6 | Cột màn hình code | `docs/wireframe/00_kien_truc_thong_tin.md` | Thêm cột màn hình code (DC-13) |
| 7 | Cập nhật theo dõi sản phẩm nộp | `docs/overview/03_theo_doi_san_pham_nop.md` | Cập nhật theo kết quả đối chiếu |
| 8 | Cập nhật kế hoạch đội | Kế hoạch đội | Cập nhật theo quyết định 19/12/2026 |

### 9.1 Hoàn thiện tài liệu BA theo mã nguồn (lượt 2, ngày 19/12/2026)

| Hạng mục | Nội dung |
|---|---|
| Đặc tả API | Viết lại 7 file `docs/functions/*/06_api.md`: BA biên soạn theo mã nguồn Backend và hợp đồng v0.2; mỗi endpoint ghi trạng thái Đã có code, Hợp đồng v0.2, Đề xuất v0.3 hoặc Lộ trình; mục luật nghiệp vụ 19/12/2026 nêu chỗ hợp đồng còn khác và mã DEV-xx |
| Đường dẫn và mã lỗi | Đổi toàn bộ đường dẫn `/api/v1` cũ (khoảng 770 chỗ) và mã lỗi cũ (196 chỗ) trong use case, wireframe, sơ đồ tuần tự, quy ước sang quy ước của mã nguồn; giữ mã cũ chỉ trong bảng ánh xạ và lịch sử thay đổi; `BUSINESS_RULE_VIOLATION`, `MASKING_FAILED` là mã đề xuất v0.3 cho endpoint lộ trình |
| Quy ước | `docs/shared/00_quy_uoc_va_danh_muc.md`: mục 11 (SC-2, SC-3, SC-4, SC-6, SC-7), mục 12 (AI tự chạy, PROMPT_DOC), mục 13 viết lại theo code, mục 17 quyết định D-22 đến D-32 |
| Module | M2: SC-2 "Việc cần xử lý", UC-19, US-16 đến US-18 (F-28); M3, M4: use case, SC-4, sơ đồ tuần tự theo luồng mới; N: đồng ý một màn hình ba mục đích, ánh xạ vai trò triển khai, tài khoản demo |
| BRD | Đồng bộ mục 0.2, 1, 2.2, 3.2, 5.2–5.3, 6.2–6.5, 7, 8.1–8.4, 9.5, 10.2, 10.5, 10.8, 10.9, 12.1, 12.3, 13, 14.2–14.3, Phụ lục B, Phụ lục C; mã mới F-28, F-29, BR-35, UC-19, US-16 đến US-18, P-19, P-20, GA-23 đến GA-31, S-27 đến S-33 |
| Wireframe | Wireframe tổng hợp đồng bộ mục 2, 3, 6, 7 với 7 file module; HTML SC-2, SC-3, SC-6 theo luồng mới; chuông cảnh báo và nút [Chạy hằng ngày] trên mọi màn hình sau đăng nhập; chụp lại 14 ảnh |
| Sơ đồ To-Be | `docs/overview/img/04_to_be.svg` và `.png` (BRD Hình 3): chạy hằng ngày, AI tự chạy, gán người phụ trách có tên |
| README Testing | `docs/review/de_xuat_muc_testing_readme.md`: lệnh chạy theo tài liệu dev, 4 tình huống, 2 góc nhìn cửa hàng, 14 ca biên |
| Tài liệu tổng quan | `docs/README.md`, `docs/THI_TRUONG.md` mục 3 (số tài chính v2.2), `docs/overview/03_theo_doi_san_pham_nop.md` |

## 10. Câu hỏi còn mở

| # | Câu hỏi | Dẫn chứng |
|---|---|---|
| 1 | Cần xác nhận: ánh xạ vai trò thật của dev (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`) sang vai trò bộ mẫu BA; CONTRACT mục 14.16 đang chờ mentor và Yen xác nhận (mentor, Yen) | `backend/CONTRACT.md:179` "đang chờ mentor và Yen xác nhận"; `backend/CONTRACT.md:588` |
| 2 | Cần xác nhận: dùng mã đơn hay mã hồ sơ riêng làm `case_id` (BA) | `docs/functions/M4_phe_duyet/01_yeu_cau_chi_tiet.md:143` "Cần xác nhận: dùng mã đơn làm `case_id` hay mã hồ sơ riêng" |
| 3 | Cần xác nhận: thời điểm gộp nhánh `feat/ui-screens-r2` sau khi rebase lên `develop` (Huy, Sơn) | DC-16; bản đồ nhánh (mục 2); `frontend/src/domain/proposals.ts` |
| 4 | Cần xác nhận: `action_type` dùng chung giữa M3, M4 (BA) | `docs/functions/N_nen_tang_kiem_soat/01_yeu_cau_chi_tiet.md:137` |
| 5 | Cần xác nhận: các hạng mục F-02a, F-02b, F-03, F-06, F-09, F-11, F-24, F-26, F-27, F-28 đã hoàn thành hay chưa; HANDOFF không ánh xạ các mã này vào phần "đã hoàn thành 16/12" hay kế hoạch (Huy) | bản đối chiếu hợp đồng và đặc tả mục NOT FOUND / UNSURE |
| 6 | Cần xác nhận: tên model, nhiệt độ, giới hạn token, thời gian chờ, số lần thử lại của AI (Backend) | `docs/functions/M3_ho_so_xu_ly/07_prompt.md:19-20`; `docs/functions/N_nen_tang_kiem_soat/07_quy_tac_ai.md:19,135` |

