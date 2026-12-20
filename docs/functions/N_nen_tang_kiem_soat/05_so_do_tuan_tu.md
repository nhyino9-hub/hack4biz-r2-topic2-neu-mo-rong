# N. Nền tảng và kiểm soát – 05. Sơ đồ tuần tự

Tài liệu gồm sơ đồ tuần tự cho năm luồng chính của module N: đăng nhập và kiểm quyền, đồng ý và thu hồi, kiểm soát AI, xem nhật ký kiểm toán, lưu cấu hình. Sơ đồ dùng các participant Người dùng, Giao diện, Backend, Bộ luật, AI, Dữ liệu và Hệ thống giả lập khi có gửi ra ngoài.

## 1. Đăng nhập, kiểm quyền và che dữ liệu (UC-16, BR-30, BR-33)

```mermaid
sequenceDiagram
    autonumber
    participant N as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    N->>G: Chọn tài khoản demo tại SC-0
    G->>B: GET /api/demo-actors
    B->>D: Đọc roster demo actor_id, display_name, role, merchant_id
    D-->>B: Danh sách tài khoản demo
    B-->>G: Roster demo
    G-->>N: Hiển thị MCH-018, vai trò, quyền
    N->>G: Vào cửa hàng, mở SC-2 Việc cần xử lý
    G->>B: Gọi API kèm header X-Demo-Actor-Id, X-Demo-Role
    B->>D: Đối chiếu actor với roster demo
    alt Thiếu actor hoặc actor không có trong roster
        B->>D: Ghi nhật ký lỗi xác thực
        B-->>G: 401 ACTOR_REQUIRED
        G-->>N: Thông báo cần chọn tài khoản demo
    else Vai trò không khớp roster
        B->>D: Ghi nhật ký lỗi phân quyền
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>N: Thông báo không có quyền
    else Danh tính hợp lệ
        B->>L: Tính hợp quyền Q1-Q5
        L-->>B: effective_Q
        B->>B: Lấy actor_id, merchant_id từ roster demo, bỏ qua khai báo client
        B->>L: Kiểm quyền theo API và phạm vi cửa hàng
        alt Thiếu quyền hoặc khác cửa hàng
            L-->>B: Từ chối
            B->>D: Ghi nhật ký ROLE_FORBIDDEN hoặc NOT_FOUND
            B-->>G: 403 ROLE_FORBIDDEN hoặc 404 NOT_FOUND
            G-->>N: Thông báo không có quyền
        else Đủ quyền
            L-->>B: Cho phép, lọc theo merchant_id
            B->>D: Đọc dữ liệu theo merchant_id
            D-->>B: Bản ghi
            B->>L: Che dữ liệu người mua và quét lại
            alt Còn trường chưa che
                L-->>B: MASKING_FAILED
                B->>D: Ghi nhật ký lỗi che
                B-->>G: 422 MASKING_FAILED
            else Dữ liệu đã che
                L-->>B: Dữ liệu đã che
                B-->>G: 200 dữ liệu đã che
                G-->>N: Hiển thị
            end
        end
    end
```

Ghi chú: MVP xác định danh tính qua tài khoản demo, `GET /api/demo-actors` và header `X-Demo-Actor-Id`, `X-Demo-Role`. Đăng nhập thật `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session` và danh sách cửa hàng `GET /api/merchants` thuộc lộ trình.

## 2. Ghi nhận và thu hồi đồng ý, hiệu lực với RM (UC-11, BR-29)

```mermaid
sequenceDiagram
    autonumber
    participant N as Chủ cửa hàng Q5, APPROVER_L2
    participant R as RM
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    participant S as Hệ thống giả lập
    N->>G: Mở SC-6 của MCH-018 ở lần dùng đầu
    G->>B: GET /api/merchants/MCH-018/consent
    B-->>G: vpbank_sharing = false, ai_explanation = false
    G-->>N: Hiển thị ba mục đích đang tắt: mục đích AI, MĐ1, MĐ2
    N->>G: P1 - bấm Gửi mô phỏng bản tóm tắt
    G->>B: POST /api/merchants/MCH-018/vpbank-summary/send
    B->>L: Kiểm đồng ý mục đích vpbank_sharing
    L-->>B: Đang tắt
    B->>D: Ghi nhật ký lần chia sẻ bị chặn
    B-->>G: 403 CONSENT_REQUIRED
    G-->>N: Thông báo chưa đồng ý
    N->>G: Bật công tắc Chia sẻ với VPBank
    G->>B: PUT /api/merchants/MCH-018/consent, thân vpbank_sharing = true
    B->>L: Kiểm Q5
    alt Không có Q5
        L-->>B: Từ chối
        B->>D: Ghi nhật ký ROLE_FORBIDDEN
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>N: Thông báo thiếu quyền
    else Có Q5
        L-->>B: Cho phép
        B->>D: Ghi vpbank_sharing = true, tăng version
        B->>D: Ghi nhật ký thay đổi đồng ý
        B-->>G: 200 ConsentRecord, cả hai mục đích
        G-->>N: Hiển thị đang bật
    end
    N->>G: Bật công tắc mục đích AI Xử lý dữ liệu đối soát bằng AI trên dữ liệu đã che
    G->>B: PUT /api/merchants/MCH-018/consent, thân ai_explanation = true
    B->>D: Ghi ai_explanation = true, tăng version, ghi nhật ký
    B-->>G: 200 ConsentRecord, cả hai mục đích
    G-->>N: Hiển thị đang bật
    N->>G: P1 - xem trước và gửi mô phỏng bản tóm tắt
    G->>B: POST /api/merchants/MCH-018/vpbank-summary/send
    B->>L: Kiểm đồng ý vpbank_sharing, kiểm bản tóm tắt đã kiểm luật
    L-->>B: Đồng ý đang bật, hợp lệ
    B->>S: Gửi bản tóm tắt mô phỏng
    S-->>B: Đã nhận
    B->>D: Ghi nhật ký gửi bản tóm tắt
    B-->>G: 200 đã gửi
    N->>G: Thu hồi đồng ý một mục đích
    G->>B: PUT /api/merchants/MCH-018/consent, thân vpbank_sharing = false
    B->>D: Ghi vpbank_sharing = false, revoked_at, tăng version
    B->>D: Chặn mọi lần gửi mới của MCH-018
    B->>D: Ẩn MCH-018 khỏi danh sách RM
    B->>D: Vô hiệu hóa kết quả AI đã lưu cho RM
    B->>D: Ghi nhật ký thu hồi
    B-->>G: 200 ConsentRecord, cả hai mục đích
    G-->>N: Hiển thị đã thu hồi
    R->>G: Tải lại danh sách cửa hàng tại SC-0
    G->>B: GET /api/merchants
    B->>L: Lọc cửa hàng được phân công và đang bật vpbank_sharing
    L-->>B: MCH-018 không còn trong phạm vi
    B-->>G: Danh sách rỗng hoặc không chứa MCH-018
    G-->>R: Không hiển thị MCH-018
```

Ghi chú: `PUT /api/merchants/{merchant_id}/consent` cập nhật từng phần, bỏ trống cả hai trường → 422 `VALIDATION_ERROR`; nút [Đồng ý tất cả] bật cả ba mục đích nhưng vẫn lưu riêng từng mục đích. MĐ2 `verified_revenue_other_purpose` thuộc lộ trình, chưa có trong mã nguồn. Tắt MĐ1 thì RM không thấy cửa hàng và không gửi được bản tóm tắt.

## 3. Kiểm soát AI cho L1, L2, L3 (F-07, BR-18, BR-20, BR-30)

```mermaid
sequenceDiagram
    autonumber
    participant N as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant AI as AI
    participant D as Dữ liệu
    N->>G: Yêu cầu giải thích, soạn nháp, tóm tắt hoặc tư vấn
    G->>B: Gọi POST /api/orders/{order_id}/explain, POST /api/orders/{order_id}/draft, POST /api/merchants/{merchant_id}/summaries hoặc POST /api/orders/{order_id}/vpbank-suggestion
    B->>L: Lấy số liệu luật và chỉ số đã tính
    L-->>B: Dữ liệu luật, phiên bản dữ liệu, phiên bản luật
    B->>L: Che dữ liệu người mua, bỏ văn bản tự do
    alt Còn trường chưa che
        L-->>B: MASKING_FAILED
        B->>D: Ghi nhật ký lỗi che
        B-->>G: 422 MASKING_FAILED, kèm số liệu luật
        G-->>N: Hiển thị số liệu luật
    else Dữ liệu đã che
        B->>D: Đọc đồng ý mục đích ai_explanation từ DB, không lưu đệm
        D-->>B: ai_explanation = true hoặc false
        alt ai_explanation = false
            B->>D: Ghi nhật ký AI_REQUEST_BLOCKED
            B-->>G: 403 CONSENT_REQUIRED kèm số liệu luật
            G-->>N: Hiển thị số liệu luật đầy đủ
        else ai_explanation = true
            B->>D: Tra bộ nhớ đệm theo cửa hàng, kỳ, phiên bản dữ liệu, phiên bản luật
            alt Có bản đệm hợp lệ
                D-->>B: Kết quả đã kiểm luật
                B-->>G: 200 kèm cờ cached
                G-->>N: Hiển thị kết quả đã lưu
            else Không có bản đệm
                B->>AI: Gọi đúng một luồng L1, L2 hoặc L3 với dữ liệu đã che
                alt AI lỗi hoặc quá thời gian
                    AI-->>B: Lỗi hoặc hết thời gian chờ
                    B->>D: Ghi nhật ký AI_UNAVAILABLE
                    B-->>G: 503 AI_UNAVAILABLE kèm số liệu luật
                    G-->>N: Hiển thị số liệu luật và nhãn AI không phản hồi
                else AI phản hồi
                    AI-->>B: Giải thích, nháp hoặc tóm tắt
                    B->>D: Đọc lại đồng ý ai_explanation sau lời gọi AI
                    alt Đã bị thu hồi giữa lúc gọi
                        B->>D: Ghi nhật ký AI_REQUEST_BLOCKED, không lưu ai_analyses
                        B-->>G: 403 CONSENT_REVOKED kèm số liệu luật
                        G-->>N: Hiển thị số liệu luật đầy đủ
                    else Đồng ý vẫn bật
                        B->>L: Trích số tiền, ngày, mã và so với tập giá trị luật
                        alt Lệch giá trị luật
                            L-->>B: AI_OUTPUT_MISMATCH
                            B->>D: Ghi nhật ký, thay đầu ra AI bằng mẫu theo luật, fallback_used = true
                            B-->>G: 200 fallback_used, kèm giá trị luật
                            G-->>N: Hiển thị mẫu theo luật và giá trị luật
                        else Khớp giá trị luật
                            L-->>B: rule_check passed
                            B->>D: Lưu bản đệm, ai_analyses và nhật ký đã che
                            B-->>G: 200 kết quả đã kiểm luật
                            G-->>N: Hiển thị kết quả
                        end
                    end
                end
            end
        end
    end
    AI->>B: Tài khoản dịch vụ AI gọi API ghi
    B->>L: Kiểm actor_type ai_service
    L-->>B: Không được phép ghi
    B->>D: Ghi nhật ký `ROLE_FORBIDDEN` (luật cứng 1)
    B-->>AI: 403 `ROLE_FORBIDDEN` (luật cứng 1)
```

## 4. Xem nhật ký kiểm toán (UC-15, BR-22)

```mermaid
sequenceDiagram
    autonumber
    participant N as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    N->>G: Mở SC-14 và nhập bộ lọc
    G->>B: GET /api/merchants/MCH-018/audit-logs?case_id=ORD-00047
    B->>L: Lấy danh tính, phạm vi từ roster demo hoặc phiên, kiểm quyền Tuân thủ hoặc Q1
    alt Thiếu quyền
        L-->>B: Từ chối
        B->>D: Ghi nhật ký ROLE_FORBIDDEN
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>N: Thông báo không có quyền
    else Khác cửa hàng
        L-->>B: NOT_FOUND
        B->>D: Ghi nhật ký NOT_FOUND
        B-->>G: 404 NOT_FOUND
        G-->>N: Thông báo không có quyền
    else Hợp lệ
        L-->>B: Cho phép
        B->>D: Truy vấn nhật ký chỉ ghi thêm theo merchant_id và bộ lọc
        alt Không có bản ghi khớp
            D-->>B: Tập rỗng
            B-->>G: 200 danh sách rỗng
            G-->>N: Hiển thị trạng thái rỗng
        else Có bản ghi
            D-->>B: Danh sách bản ghi
            B-->>G: 200 danh sách
            G-->>N: Hiển thị bảng nhật ký
            N->>G: Chọn một bản ghi ORD-00047
            G->>B: GET /api/audit-logs/audit_id
            B->>D: Đọc chi tiết và dòng gốc
            D-->>B: Bản ghi kèm source_row_ref
            B-->>G: 200 chi tiết
            G-->>N: Hiển thị dòng gốc, phiên bản luật và cấu hình
        end
    end
    N->>G: Yêu cầu sửa hoặc xóa bản ghi
    G->>B: PUT hoặc DELETE /api/merchants/MCH-018/audit-logs
    B-->>G: 405 METHOD_NOT_ALLOWED
    G-->>N: Không có chức năng sửa, xóa
```

## 5. Lưu cấu hình C3–C6 (UC-18, BR-21, BR-31, BR-34)

```mermaid
sequenceDiagram
    autonumber
    participant N as Người có Q5
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    N->>G: Sửa ngưỡng hai cấp tại SC-13
    G->>B: PUT /api/config/approval-matrix
    B->>L: Kiểm Q5, kiểm phiên bản và điều kiện V-01 đến V-07
    alt Không có Q5
        L-->>B: Từ chối
        B->>D: Ghi nhật ký ROLE_FORBIDDEN
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>N: Thông báo thiếu quyền
    else Nới lỏng hơn mức sàn
        L-->>B: MATRIX_LOOSER_THAN_FLOOR
        B->>D: Ghi nhật ký lưu bị từ chối
        B-->>G: 422 kèm lý do nới lỏng hơn mức sàn
        G-->>N: Hiển thị lý do, giữ dữ liệu đang sửa
    else Vai trò cấp không có Q3
        L-->>B: ROLE_WITHOUT_Q3
        B->>D: Ghi nhật ký lưu bị từ chối
        B-->>G: 422 kèm lý do
        G-->>N: Hiển thị lý do
    else Hợp lệ
        L-->>B: Cho phép
        B->>D: Lưu phiên bản mới, giữ phiên bản cũ
        B->>D: Ghi nhật ký kèm phiên bản cũ và mới
        Note over B,D: Hồ sơ đang Chờ duyệt giữ phiên bản C3 tại thời điểm vào trạng thái đó
        B-->>G: 200 phiên bản mới
        G-->>N: Hiển thị lưu thành công và phiên bản mới
    end
```

## 6. Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Luồng 1, danh tính | Nhập tài khoản, mật khẩu; `POST /api/auth/login`; phiên đăng nhập; 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND` | MVP: chọn tài khoản demo qua `GET /api/demo-actors`, gửi header `X-Demo-Actor-Id`, `X-Demo-Role`; 401 `ACTOR_REQUIRED`, 403 `ROLE_FORBIDDEN`, 404 `NOT_FOUND`; mở SC-2 "Việc cần xử lý"; đăng nhập thật là lộ trình | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Luồng 2, người thực hiện đồng ý | Người có Q5 | Chủ cửa hàng (Q5; vai trò triển khai `APPROVER_L2`) | Quyết định 19/12/2026 |
| Luồng 2, API đồng ý | `GET` và `PUT` đường dẫn cũ `/consents`, `/consents/{purpose_code}`; `POST` đường dẫn cũ `/vpbank-summary/send` | `GET` và `PUT /api/merchants/MCH-018/consent` với thân `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}`; `POST /api/merchants/MCH-018/vpbank-summary/send` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; hợp đồng v0.2 |
| Luồng 2, mục đích đồng ý | Hai mục đích MĐ1, MĐ2; mã `share_with_vpbank`; mặc định `off` | Ba mục đích: mục đích AI `ai_explanation`, MĐ1 `vpbank_sharing`, MĐ2 `verified_revenue_other_purpose` (lộ trình); mặc định `false`; nút [Đồng ý tất cả] vẫn lưu riêng từng mục đích | F-10, SC-6, UC-11; quyết định 19/12/2026 |
| Luồng 2, mã lỗi | 403 `PERMISSION_DENIED` | 403 `ROLE_FORBIDDEN`; 422 `VALIDATION_ERROR` khi thân rỗng | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Luồng 2, danh sách RM | `GET` đường dẫn cũ `/auth/merchants` | `GET /api/merchants`; lọc theo `vpbank_sharing` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Luồng 3, API AI | Gọi `/ai/explain-draft`, `/ai/summarize` hoặc `/ai/vpbank-advice` theo đường dẫn cũ | Gọi `POST /api/orders/{order_id}/explain`, `POST /api/orders/{order_id}/draft`, `POST /api/merchants/{merchant_id}/summaries` hoặc `POST /api/orders/{order_id}/vpbank-suggestion` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Luồng 3, kiểm đồng ý AI | Không có bước kiểm đồng ý trước và sau lời gọi AI | Đọc `ai_explanation` từ DB trước khi gọi AI: tắt → 403 `CONSENT_REQUIRED`; đọc lại sau khi AI trả về: bị thu hồi → 403 `CONSENT_REVOKED`, không lưu `ai_analyses`; số liệu của luật vẫn hiển thị đầy đủ | Quyết định 19/12/2026; hợp đồng v0.2 |
| Luồng 3, đầu ra AI lệch số | Chặn nháp, trả `rule_check mismatch` | Thay đầu ra AI bằng mẫu theo luật, cờ `fallback_used = true`, kèm giá trị luật | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Luồng 3, tài khoản AI gọi API ghi | 403 `AI_WRITE_FORBIDDEN` | 403 `ROLE_FORBIDDEN` (luật cứng 1) | Quy định mã lỗi luật cứng 1 của module N |
| Luồng 4, nhật ký | `GET` đường dẫn cũ `/audit-logs`, `/audit-logs/audit_id`; mã lỗi theo bộ chung trước 19/12/2026 | `GET /api/merchants/MCH-018/audit-logs`; `GET /api/audit-logs/audit_id`; `PUT` hoặc `DELETE /api/merchants/MCH-018/audit-logs` trả 405; 403 `ROLE_FORBIDDEN`; 404 `NOT_FOUND` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; mục "Ánh xạ mã lỗi" |
| Luồng 5, cấu hình | `PUT` đường dẫn cũ `/config/approval-matrix`; mã lỗi theo bộ chung trước 19/12/2026 | `PUT /api/config/approval-matrix`; 403 `ROLE_FORBIDDEN` | `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; mục "Ánh xạ mã lỗi" |
| Mã trạng thái, mã lỗi chung | 409 `INVALID_STATE`; 400 `VALIDATION_ERROR` | 409 `STATE_CONFLICT`; 422 `VALIDATION_ERROR` | Mục "Ánh xạ mã lỗi", `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
