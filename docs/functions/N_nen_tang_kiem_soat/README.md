# N. Nền tảng và kiểm soát

Phạm vi: đặc tả nền tảng dùng chung của DOSANA gồm phân quyền theo vai trò, ma trận phê duyệt hai tầng, sáu bảng cấu hình C1–C6, ghi nhận và thu hồi đồng ý, nhật ký kiểm toán chỉ ghi thêm, che dữ liệu người mua và bộ quy tắc AI chung F-07. Module N không sở hữu nghiệp vụ đối soát, hồ sơ, phê duyệt hay báo cáo; module cung cấp quyền, cấu hình, kiểm soát và bộ luật dùng chung cho M1–M6.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md).

## Tính năng

| Mã | Tính năng | Tầng |
|---|---|---|
| F-07 | Bộ quy tắc AI chung | P0 |
| F-09 | Nhật ký kiểm toán | P0 |
| F-10 | Ghi nhận và thu hồi đồng ý | P0 |
| F-11 | Che dữ liệu người mua, tách dữ liệu theo cửa hàng | P0 |
| F-26 | Phân quyền theo vai trò (RBAC) | P0 (bộ mẫu); P1 (màn hình SC-12) |
| F-27 | Bảng cấu hình | P0 (bộ mẫu); P1 (màn hình SC-13) |

## Truy vết

| Loại | Mã |
|---|---|
| Yêu cầu nghiệp vụ | BR-18, BR-20, BR-22, BR-29, BR-30, BR-31, BR-33, BR-34 (liên quan: BR-21, BR-26) |
| Use case | UC-11, UC-15, UC-16 (P0); UC-17, UC-18, UC-RM-01 (P1) |
| User story | US-08, US-11, US-12 (P0); US-14, US-15, US-RM-01 (P1) |
| Màn hình | SC-0, SC-14 (P0); SC-6 (P0 phần đồng ý, P1 phần gửi bản tóm tắt); SC-12, SC-13 (P1) |

## Phụ thuộc với module khác

| Module | N cung cấp cho module | Module cung cấp cho N |
|---|---|---|
| M1 Dữ liệu | Kiểm quyền, ghi nhật ký, che dữ liệu trước khi lưu và ghi log | Danh mục cửa hàng, tài khoản, dữ liệu đơn gốc |
| M2 Đối soát | Tham số C6 (P-xx), ghi nhật ký phát hiện, che dữ liệu | 22 mã nguyên nhân, dòng gốc, phiên bản luật đối soát |
| M3 Hồ sơ xử lý | C4 (chứng từ khi đóng), C5 (mã nguyên nhân → vai trò phụ trách), kiểm quyền ghi, nhật ký, quy tắc AI chung cho L1 | Vòng đời hồ sơ, trường "Hãng đã phản hồi", trạng thái "Chờ duyệt" |
| M4 Phê duyệt | C3 (ma trận phê duyệt hai tầng), luật cứng, kiểm quyền Q3, nhật ký quyết định duyệt | Yêu cầu duyệt, kết quả duyệt để ghi nhật ký |
| M5 Tổng quan và báo cáo | Kiểm quyền xem, nhật ký, quy tắc AI chung cho L2 | Chỉ số đã tính, phiên bản dữ liệu cho bộ nhớ đệm AI |
| M6 Kênh thu và VPBank | Điều kiện đồng ý, phạm vi RM, quy tắc AI chung cho L3, nhật ký gửi bản tóm tắt | Kết quả chấm kênh, trạng thái gửi bản tóm tắt |
| Hệ thống ngoài | Điều kiện đồng ý trước mọi chia sẻ | VPBank (gửi bản tóm tắt ở chế độ mô phỏng, P1) |

## Danh sách file

| File | Nội dung |
|---|---|
| `README.md` | Phạm vi, tính năng, truy vết, phụ thuộc, danh sách file |
| `01_yeu_cau_chi_tiet.md` | Bảng BR, quy tắc R-N-xx, lược đồ C1–C6, nhật ký kiểm toán, đồng ý, dữ liệu vào/ra, ca biên, giới hạn MVP |
| `02_use_case_user_story.md` | Bảng UC, luồng từng UC, user story kèm tiêu chí "Cho trước – Khi – Thì" |
| `03_luong_nghiep_vu.md` | Sơ đồ luồng nghiệp vụ truy cập, kiểm quyền, đồng ý và AI |
| `04_wireframe.md` | Đặc tả màn hình SC-0, SC-6, SC-12, SC-13, SC-14 |
| `05_so_do_tuan_tu.md` | Sơ đồ tuần tự các luồng chính |
| `06_api.md` | Endpoint nhóm `/auth`, `/roles`, `/accounts`, `/config`, `/consents`, `/audit-logs` |
| `07_quy_tac_ai.md` | Bộ quy tắc AI chung F-07 cho L1, L2, L3 |
