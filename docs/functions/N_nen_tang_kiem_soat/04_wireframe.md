# N. Nền tảng và kiểm soát – 04. Wireframe

Tài liệu đặc tả năm màn hình thuộc module N: SC-0, SC-6, SC-12, SC-13, SC-14. Dữ liệu mẫu dùng mã cửa hàng và mã đơn của bốn tình huống demo; ngày dùng mốc T2 02/12/2026 và T3 04/12/2026, phần giờ cụ thể lấy theo dữ liệu demo khi đối chiếu.

### SC-0. Đăng nhập và chọn cửa hàng

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 |
| Mục đích | Xác thực người dùng, lấy danh tính và phạm vi cửa hàng từ phiên; RM chọn cửa hàng đã đồng ý (P1). |
| Quyền truy cập | Bước đăng nhập mở cho mọi tài khoản; sau đăng nhập chỉ thấy cửa hàng trong phạm vi phiên; RM chỉ thấy cửa hàng được phân công và đang bật đồng ý (P1). |
| API nguồn | POST /api/v1/auth/login; GET /api/v1/auth/session; GET /api/v1/auth/merchants |

**Bố cục**

![SC-0. Đăng nhập và chọn cửa hàng](../../wireframe/html/img/SC-0.png)

Bản HTML: [SC-0.html](../../wireframe/html/SC-0.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Khối đăng nhập | Ô tài khoản, ô mật khẩu, nút Đăng nhập | Tài khoản nội bộ của cửa hàng hoặc ngân hàng | POST /api/v1/auth/login |
| Khối cửa hàng theo phiên | Tên cửa hàng, vai trò, quyền hiệu lực | MCH-018; Kế toán; Q1, Q2 | GET /api/v1/auth/session |
| Khối RM (P1) | Danh sách chọn cửa hàng | MCH-018; nhãn "Chỉ xem" | GET /api/v1/auth/merchants |
| Thông báo | Lỗi đăng nhập, hết phiên | "Phiên đã hết, đăng nhập lại" | POST /api/v1/auth/login |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Đăng nhập | Công khai | Tạo phiên, nạp khối cửa hàng | 401 `UNAUTHENTICATED`, `details.reason = "INVALID_CREDENTIALS"` |
| Vào cửa hàng | Phiên hợp lệ | Mở SC-1 theo vai trò | 401 `UNAUTHENTICATED` khi phiên hết |
| Chọn cửa hàng RM (P1) | Vai trò RM; cửa hàng được phân công và đang bật đồng ý | Mở SC-1, SC-5, SC-10 ở chế độ chỉ xem | 403 `CONSENT_REQUIRED` khi đồng ý đã tắt; 403 `CROSS_TENANT_DENIED` khi không được phân công |
| Gửi kèm vai trò hoặc mã cửa hàng tự khai | — | Bị bỏ qua; dùng danh tính, phạm vi từ phiên | Không áp dụng |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | RM chưa có cửa hàng nào đang bật đồng ý: "Không có cửa hàng trong phạm vi"; ẩn nút Vào cửa hàng |
| Đang tải | Khung xám ở khối cửa hàng và danh sách RM; khóa nút Đăng nhập |
| Lỗi | Dòng lỗi đỏ dưới ô mật khẩu hoặc dưới danh sách; giữ nguyên dữ liệu đã nhập |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | RM thấy nhãn "Chỉ xem"; không có nút thao tác ghi; không hiện dữ liệu người mua |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung; SC-0 không có ô chọn mô phỏng riêng |

### SC-6. Đồng ý và chia sẻ

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 (đồng ý); P1 (xem trước, gửi bản tóm tắt) |
| Mục đích | Bật hoặc thu hồi đồng ý theo từng mục đích; xem lịch sử; xem trước và gửi mô phỏng bản tóm tắt cho VPBank (P1). |
| Quyền truy cập | Q5 bật, thu hồi, gửi bản tóm tắt (P1); Q1 xem trạng thái, lịch sử và xem trước bản tóm tắt (P1); RM không có quyền |
| API nguồn | GET /api/v1/consents; PUT /api/v1/consents/{purpose_code}; POST /api/v1/ai/summarize; POST /api/v1/vpbank-summary/preview; POST /api/v1/vpbank-summary/send |

**Bố cục**

![SC-6. Đồng ý và chia sẻ](../../wireframe/html/img/SC-6.png)

Bản HTML: [SC-6.html](../../wireframe/html/SC-6.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Mục đích chia sẻ | Danh sách mục đích MĐ1, MĐ2, nút bật/thu hồi, nút Lưu | MĐ1 "Chia sẻ bản tóm tắt với VPBank" đang bật; MĐ2 "Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác" đang tắt, có nút Bật, dòng chú thích nhỏ "Trong MVP chỉ ghi nhận đồng ý; chưa có tính năng tín dụng"; mặc định tắt cả hai khi tạo cửa hàng; khung mẫu hiển thị trạng thái sau khi người có Q5 bật | GET /api/v1/consents; PUT /api/v1/consents/{purpose_code} |
| Lịch sử thay đổi | Bảng lịch sử | Thời điểm, người thực hiện, mục đích, trạng thái cũ, trạng thái mới | GET /api/v1/consents |
| Bản tóm tắt (P1) | Khung xem trước, nút Xem trước, nút Gửi mô phỏng | Ba ý tóm tắt L2 đã kiểm luật, nhãn "Do AI tóm tắt từ số liệu của luật"; trạng thái gửi | POST /api/v1/ai/summarize; POST /api/v1/vpbank-summary/preview; POST /api/v1/vpbank-summary/send |
| Hộp thoại xác nhận MĐ2 (P1) | Hộp thoại ghi nhận đồng ý MĐ2 khi lần đầu tạo bản tóm tắt | Câu xác nhận ghi nhận đồng ý MĐ2; mặc định tắt; chỉ ghi nhận đồng ý, chưa có tính năng tín dụng | PUT /api/v1/consents/{purpose_code} |
| Thông báo | Dải trạng thái | "Đã bật chia sẻ bản tóm tắt với VPBank"; "Đã thu hồi, chặn mọi lần gửi mới"; "Đã bật đồng ý dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác" | PUT /api/v1/consents/{purpose_code} |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Bật đồng ý | Q5 | Với MĐ1 hoặc MĐ2: ghi bản ghi đồng ý `on` cho đúng `purpose_code`, tăng phiên bản, ghi nhật ký | 403 `PERMISSION_DENIED`; 409 `INVALID_STATE`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Thu hồi đồng ý | Q5 | Với MĐ1: ghi `off`, chặn lần gửi mới, ẩn khỏi RM, vô hiệu hóa kết quả AI đã lưu cho RM; với MĐ2: ghi `off`, chặn dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác; ghi nhật ký | 403 `PERMISSION_DENIED`; 409 `INVALID_STATE`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Ghi nhận MĐ2 tại hộp thoại xác nhận (P1) | Q5 | Ghi bản ghi đồng ý `on` hoặc giữ `off` cho MĐ2, tăng phiên bản khi đổi, ghi nhật ký | 403 `PERMISSION_DENIED`; 409 `INVALID_STATE`, `details.reason = "CONSENT_VERSION_CONFLICT"` |
| Xem lịch sử | Q1 hoặc Q5 | Hiển thị lịch sử theo mục đích của cửa hàng | 403 `PERMISSION_DENIED` |
| Xem trước bản tóm tắt (P1) | Q1 | Gọi L2, hiện ba ý đã kiểm luật | 403 `PERMISSION_DENIED`; AI lỗi thì hiện chỉ số luật kèm dòng "AI không phản hồi: số liệu của luật vẫn hiển thị" |
| Gửi mô phỏng (P1) | Q5, đồng ý MĐ1 đang bật | Gửi tới hệ thống giả lập; ghi nhật ký | 403 `CONSENT_REQUIRED` khi đồng ý MĐ1 tắt, `details.purpose_code = "share_with_vpbank"`; 403 `PERMISSION_DENIED`; 409 `INVALID_STATE` khi đang gửi |
| Dùng doanh thu đã xác minh cho tín dụng hoặc mục đích khác | Không có tính năng trong MVP | Trong MVP chỉ ghi nhận đồng ý MĐ2; không có màn hình hay nút thao tác | 403 `CONSENT_REQUIRED`, `details.purpose_code = "verified_revenue_other_purpose"` khi MĐ2 tắt |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Cửa hàng mới: "Các mục đích đang tắt" (MĐ1, MĐ2); lịch sử "Chưa có thay đổi" |
| Đang tải | Khung xám ở bảng mục đích và lịch sử; khóa nút Lưu |
| Lỗi | Dải lỗi phía trên khối thao tác; giữ trạng thái trước khi lưu |
| AI không phản hồi | Khung tóm tắt hiện chỉ số luật và dòng "AI không phản hồi: số liệu của luật vẫn hiển thị"; nút Gửi mô phỏng giữ trạng thái chờ |
| Chỉ xem (RM hoặc thiếu quyền) | Người chỉ có Q1: ẩn nút Lưu và Gửi, giữ nút Xem trước; RM: không truy cập được màn hình |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-6 bị vô hiệu, API trả 409 `INVALID_STATE`. Gửi bản tóm tắt là gửi mô phỏng F-14 (P1) |

### SC-12. Quản trị vai trò và tài khoản

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P1 |
| Mục đích | Tạo, sửa vai trò cửa hàng từ Q1–Q5 và gán vai trò cho tài khoản. |
| Quyền truy cập | Q5; thiếu Q5 bị từ chối; RM và Tuân thủ không có quyền |
| API nguồn | GET /api/v1/roles; POST /api/v1/roles; PATCH /api/v1/roles/{role_id}; GET /api/v1/roles/permissions; GET /api/v1/accounts; PUT /api/v1/accounts/{account_id}/roles |

**Bố cục**

![SC-12. Quản trị vai trò và tài khoản](../../wireframe/html/img/SC-12.png)

Bản HTML: [SC-12.html](../../wireframe/html/SC-12.html)

Ghi chú: ca một tài khoản của MCH-030 (ORD-01646) dùng một tài khoản mang hai vai trò Quản lý và Chủ cửa hàng; tài khoản này chỉ duyệt được cấp 1, hồ sơ dừng ở "Chờ duyệt cấp 2".

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Ma trận vai trò | Bảng vai trò × quyền, nút Thêm vai trò | Ba vai trò mẫu của cửa hàng; RM, Tuân thủ chỉ đọc | GET /api/v1/roles; GET /api/v1/roles/permissions |
| Chi tiết vai trò | Ô tên, ô chọn Q1–Q5, nút Lưu | Tập quyền của vai trò đang chọn | POST /api/v1/roles; PATCH /api/v1/roles/{role_id} |
| Gán tài khoản | Bảng tài khoản, vai trò, nút Sửa, Gỡ | Tài khoản của cửa hàng và danh sách vai trò | GET /api/v1/accounts; PUT /api/v1/accounts/{account_id}/roles |
| Thông báo | Dải lỗi, dải thành công | "Đã lưu vai trò Thu ngân"; "Không sửa được vai trò ngân hàng" | Các API trên |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Tạo vai trò cửa hàng | Q5 | Tạo vai trò từ Q1–Q5, tăng phiên bản C2, ghi nhật ký | 403 `PERMISSION_DENIED`; 409 `INVALID_STATE`, `details.reason = "ROLE_NAME_EXISTS"`; 400 `VALIDATION_ERROR` khi tập quyền rỗng hoặc mã ngoài Q1–Q5 |
| Sửa vai trò cửa hàng | Q5 | Cập nhật tập quyền, tăng phiên bản, ghi nhật ký | 403 `PERMISSION_DENIED`, `details.reason = "BANK_ROLE_IMMUTABLE"` khi sửa RM hoặc Tuân thủ; 409 `INVALID_STATE`, `details.reason = "ROLE_NAME_EXISTS"` |
| Gán vai trò cho tài khoản | Q5 | Cập nhật `role_ids`, tăng phiên bản, ghi nhật ký | 403 `PERMISSION_DENIED`; 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_OUT_OF_MERCHANT"` |
| Gỡ vai trò khỏi tài khoản | Q5 | Cập nhật `role_ids`, tăng phiên bản, ghi nhật ký | 403 `PERMISSION_DENIED`; 422 `BUSINESS_RULE_VIOLATION` khi gỡ hết vai trò của tài khoản |
| Mở SC-12 | Q5 | Hiển thị ma trận và danh sách tài khoản | 403 `PERMISSION_DENIED` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Cửa hàng chưa gán tài khoản: "Chưa có tài khoản được gán"; vẫn hiển thị vai trò mẫu |
| Đang tải | Khung xám ở ma trận và bảng tài khoản; khóa nút Lưu |
| Lỗi | Dải lỗi phía trên ma trận hoặc dòng tài khoản; giữ dữ liệu đang sửa |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q5: hiện thông báo "Cần quyền Q5", ẩn toàn bộ nút thao tác; RM không vào được |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-12 bị vô hiệu, API trả 409 `INVALID_STATE` |

### SC-13. Quản trị cấu hình

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P1 |
| Mục đích | Sửa C3–C6 trong giới hạn mức sàn; mức sàn hiển thị chỉ đọc; kiểm hợp lệ trước khi lưu; ghi phiên bản. |
| Quyền truy cập | Q5; thiếu Q5 bị từ chối; mức sàn chỉ đọc với mọi tài khoản |
| API nguồn | GET /api/v1/config/approval-matrix; PUT /api/v1/config/approval-matrix; GET /api/v1/config/close-documents; PUT /api/v1/config/close-documents; GET /api/v1/config/reason-owners; PUT /api/v1/config/reason-owners; GET /api/v1/config/parameters; PUT /api/v1/config/parameters |

**Bố cục**

![SC-13. Quản trị cấu hình](../../wireframe/html/img/SC-13.png)

Bản HTML: [SC-13.html](../../wireframe/html/SC-13.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Thẻ cấu hình | Thẻ C3, C4, C5, C6; nhãn phiên bản | C3 đang chọn; phiên bản 1 | GET /api/v1/config/approval-matrix |
| Khối mức sàn | Bảng chỉ đọc | Ngưỡng 1.000.000đ; số cấp 1, 2, 2 | GET /api/v1/config/approval-matrix |
| Khối mức cửa hàng | Bảng sửa, ô ngưỡng, ô số cấp, ô vai trò mỗi cấp, nút Lưu | Quản lý; Chủ cửa hàng | PUT /api/v1/config/approval-matrix |
| Thẻ C4 | Bảng cách xử lý và chứng từ bắt buộc | Bốn dòng bộ mẫu: tiền về đủ, xóa nợ, hoàn tiền cho khách, chỉnh sổ | GET /api/v1/config/close-documents; PUT /api/v1/config/close-documents |
| Thẻ C5 | Bảng mã nguyên nhân, nhóm việc, vai trò phụ trách | 22 dòng; nhóm việc và vai trò phụ trách | GET /api/v1/config/reason-owners; PUT /api/v1/config/reason-owners |
| Thẻ C6 | Bảng tham số, cờ chỉ đọc | P-05 mức sàn; P-12; P-01..P-18 | GET /api/v1/config/parameters; PUT /api/v1/config/parameters |
| Thông báo | Dải lỗi kiểm hợp lệ | "Nới lỏng hơn mức sàn"; "Vai trò không có Q3" | PUT các bảng C3–C6 |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Lưu C3 tầng cửa hàng | Q5 | Tạo phiên bản mới, ghi nhật ký; hồ sơ mới chịu ngưỡng mới | 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "MATRIX_LOOSER_THAN_FLOOR"`; 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "ROLE_WITHOUT_Q3"`; 403 `PERMISSION_DENIED` |
| Lưu C4 | Q5 | Tạo phiên bản mới, ghi nhật ký | 422 `BUSINESS_RULE_VIOLATION`, `details.reason = "EVIDENCE_RULE_RELAXED"` khi bớt chứng từ; 403 `PERMISSION_DENIED` |
| Lưu C5 | Q5 | Tạo phiên bản mới, ghi nhật ký | 422 `BUSINESS_RULE_VIOLATION` khi vai trò phụ trách không thuộc cửa hàng; 403 `PERMISSION_DENIED` |
| Lưu C6 | Q5 | Tạo phiên bản mới, ghi nhật ký | 403 `PERMISSION_DENIED`, `details.reason = "PARAMETER_READ_ONLY"` với P-05 hoặc tham số lấy từ đề bài |
| Sửa mức sàn | Không có | Mức sàn chỉ đọc | 403 `PERMISSION_DENIED` mọi yêu cầu ghi tầng sàn |
| Mở SC-13 | Q5 | Hiển thị C3–C6 | 403 `PERMISSION_DENIED` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | Bảng chưa có dòng: "Chưa có cấu hình, dùng bộ mẫu" (Cần xác nhận: điều kiện khởi tạo bộ mẫu) |
| Đang tải | Khung xám ở cả bốn thẻ; khóa nút Lưu |
| Lỗi | Dải lỗi kèm lý do từ Backend; giữ giá trị đang sửa; nêu rõ dòng vi phạm |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Thiếu Q5: hiện thông báo "Cần quyền Q5", ẩn nút Lưu; khối mức sàn luôn chỉ đọc với mọi tài khoản |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; trong chế độ mô phỏng thao tác ghi trên SC-13 bị vô hiệu, API trả 409 `INVALID_STATE` |

### SC-14. Nhật ký kiểm toán

| Thuộc tính | Giá trị |
|---|---|
| Module | N |
| Tầng | P0 |
| Mục đích | Tra cứu nhật ký kiểm toán chỉ ghi thêm: tài khoản, hành động, thời điểm, dòng gốc, phiên bản luật và cấu hình. |
| Quyền truy cập | Tuân thủ; người có Q1 trong cửa hàng; RM không có quyền; không có chức năng sửa, xóa |
| API nguồn | GET /api/v1/audit-logs; GET /api/v1/audit-logs/{audit_id} |

**Bố cục**

![SC-14. Nhật ký kiểm toán](../../wireframe/html/img/SC-14.png)

Bản HTML: [SC-14.html](../../wireframe/html/SC-14.html)

**Thành phần**

| Vùng | Thành phần | Dữ liệu hiển thị | Nguồn API |
|---|---|---|---|
| Bộ lọc | Ô hồ sơ, tài khoản, hành động, từ ngày, đến ngày, nút Lọc | ORD-00047; 02/12/2026 đến 04/12/2026 | GET /api/v1/audit-logs |
| Bảng nhật ký | Cột thời điểm, tài khoản, hành động, hồ sơ, phiên bản luật, phiên bản cấu hình | Các bản ghi của MCH-018 | GET /api/v1/audit-logs |
| Chi tiết bản ghi | Dòng gốc, quyết định, người thực hiện, phiên bản | Dòng gốc ORD-00047; sao kê 300.000đ; còn thiếu 118.460đ | GET /api/v1/audit-logs/{audit_id} |
| Thông báo | Dải rỗng, dải lỗi | "Không có bản ghi khớp bộ lọc" | GET /api/v1/audit-logs |

**Hành động theo quyền**

| Hành động | Quyền cần | Kết quả | Lỗi khi không đủ quyền hoặc sai trạng thái |
|---|---|---|---|
| Xem danh sách nhật ký | Tuân thủ hoặc Q1 | Hiển thị bản ghi thuộc phạm vi cửa hàng | 403 `PERMISSION_DENIED`; 403 `CROSS_TENANT_DENIED` |
| Lọc theo hồ sơ, tài khoản, thời gian, hành động | Tuân thủ hoặc Q1 | Danh sách khớp bộ lọc, mới nhất trước | 400 `VALIDATION_ERROR`, `details.reason = "INVALID_TIME_RANGE"` |
| Xem chi tiết bản ghi | Tuân thủ hoặc Q1 | Dòng gốc, phiên bản luật và cấu hình | 404 `NOT_FOUND` khi bản ghi không thuộc phạm vi |
| Sửa hoặc xóa bản ghi | Không có | Không tồn tại endpoint | 403 hoặc 405 |
| RM mở SC-14 | — | Không có quyền | 403 `PERMISSION_DENIED` |

**Trạng thái màn hình**

| Trạng thái | Hiển thị |
|---|---|
| Rỗng | "Không có bản ghi khớp bộ lọc"; giữ nguyên bộ lọc và nút Lọc |
| Đang tải | Khung xám ở bảng nhật ký và khung chi tiết |
| Lỗi | Dải lỗi phía trên bảng; nêu mã lỗi, không ẩn bộ lọc |
| AI không phản hồi | Không áp dụng |
| Chỉ xem (RM hoặc thiếu quyền) | Màn hình luôn chỉ đọc với mọi vai trò có quyền; RM bị từ chối truy cập |
| Mô phỏng (F-12) | Bộ chọn ngày đánh giá và nhãn "Mô phỏng" ở thanh trên chung, không có ô chọn riêng; SC-14 chỉ đọc nên không có thao tác ghi bị vô hiệu |
