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
    N->>G: Nhập tài khoản và mật khẩu tại SC-0
    G->>B: POST /api/v1/auth/login
    B->>D: Kiểm tài khoản, vai trò, cửa hàng trong C2
    D-->>B: user_id, merchant_id, role_ids
    B->>L: Tính hợp quyền Q1-Q5
    L-->>B: effective_Q
    B-->>G: Phiên và danh sách cửa hàng trong phạm vi
    G-->>N: Hiển thị MCH-018, vai trò, quyền
    N->>G: Mở dữ liệu cửa hàng
    G->>B: Gọi API kèm phiên
    B->>B: Lấy actor_id, merchant_id từ phiên, bỏ qua khai báo client
    B->>L: Kiểm quyền theo API và phạm vi cửa hàng
    alt Thiếu quyền hoặc khác cửa hàng
        L-->>B: Từ chối
        B->>D: Ghi nhật ký PERMISSION_DENIED hoặc CROSS_TENANT_DENIED
        B-->>G: 403 PERMISSION_DENIED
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
```

## 2. Ghi nhận và thu hồi đồng ý, hiệu lực với RM (UC-11, BR-29)

```mermaid
sequenceDiagram
    autonumber
    participant N as Người có Q5
    participant R as RM
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    participant S as Hệ thống giả lập
    N->>G: Mở SC-6 của MCH-018
    G->>B: GET /api/v1/consents
    B-->>G: Mục đích share_with_vpbank đang tắt
    G-->>N: Hiển thị trạng thái mặc định tắt
    N->>G: P1 - bấm Gửi mô phỏng bản tóm tắt
    G->>B: POST /api/v1/vpbank-summary/send
    B->>L: Kiểm đồng ý mục đích share_with_vpbank
    L-->>B: Đang tắt
    B->>D: Ghi nhật ký lần chia sẻ bị chặn
    B-->>G: 403 CONSENT_REQUIRED
    G-->>N: Thông báo chưa đồng ý
    N->>G: Bật Chia sẻ với VPBank
    G->>B: PUT /api/v1/consents/share_with_vpbank
    B->>L: Kiểm Q5
    alt Không có Q5
        L-->>B: Từ chối
        B->>D: Ghi nhật ký PERMISSION_DENIED
        B-->>G: 403 PERMISSION_DENIED
        G-->>N: Thông báo thiếu quyền
    else Có Q5
        L-->>B: Cho phép
        B->>D: Ghi bản ghi đồng ý on, tăng version
        B->>D: Ghi nhật ký thay đổi đồng ý
        B-->>G: 200 trạng thái on
        G-->>N: Hiển thị đang bật
    end
    N->>G: P1 - xem trước và gửi mô phỏng bản tóm tắt
    G->>B: POST /api/v1/vpbank-summary/send
    B->>L: Kiểm đồng ý, kiểm bản tóm tắt đã kiểm luật
    L-->>B: Đồng ý đang bật, hợp lệ
    B->>S: Gửi bản tóm tắt mô phỏng
    S-->>B: Đã nhận
    B->>D: Ghi nhật ký gửi bản tóm tắt
    B-->>G: 200 đã gửi
    N->>G: Thu hồi đồng ý
    G->>B: PUT /api/v1/consents/share_with_vpbank
    B->>D: Ghi bản ghi off, revoked_at, tăng version
    B->>D: Chặn mọi lần gửi mới của MCH-018
    B->>D: Ẩn MCH-018 khỏi danh sách RM
    B->>D: Vô hiệu hóa kết quả AI đã lưu cho RM
    B->>D: Ghi nhật ký thu hồi
    B-->>G: 200 trạng thái off
    G-->>N: Hiển thị đã thu hồi
    R->>G: Tải lại danh sách cửa hàng tại SC-0
    G->>B: GET /api/v1/auth/merchants
    B->>L: Lọc cửa hàng được phân công và đang bật đồng ý
    L-->>B: MCH-018 không còn trong phạm vi
    B-->>G: Danh sách rỗng hoặc không chứa MCH-018
    G-->>R: Không hiển thị MCH-018
```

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
    N->>G: Yêu cầu giải thích, tóm tắt hoặc tư vấn
    G->>B: Gọi /api/v1/ai/explain-draft, /ai/summarize hoặc /ai/vpbank-advice
    B->>L: Lấy số liệu luật và chỉ số đã tính
    L-->>B: Dữ liệu luật, phiên bản dữ liệu, phiên bản luật
    B->>L: Che dữ liệu người mua, bỏ văn bản tự do
    alt Còn trường chưa che
        L-->>B: MASKING_FAILED
        B->>D: Ghi nhật ký lỗi che
        B-->>G: 422 MASKING_FAILED, kèm số liệu luật
        G-->>N: Hiển thị số liệu luật
    else Dữ liệu đã che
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
                B->>L: Trích số tiền, ngày, mã và so với tập giá trị luật
                alt Lệch giá trị luật
                    L-->>B: AI_OUTPUT_MISMATCH
                    B->>D: Ghi nhật ký bản nháp bị chặn
                    B-->>G: 200 rule_check mismatch, kèm giá trị luật
                    G-->>N: Chặn nháp, hiện giá trị luật
                else Khớp giá trị luật
                    L-->>B: rule_check passed
                    B->>D: Lưu bản đệm và nhật ký đã che
                    B-->>G: 200 kết quả đã kiểm luật
                    G-->>N: Hiển thị kết quả
                end
            end
        end
    end
    AI->>B: Tài khoản dịch vụ AI gọi API ghi
    B->>L: Kiểm actor_type ai_service
    L-->>B: Không được phép ghi
    B->>D: Ghi nhật ký AI_WRITE_FORBIDDEN
    B-->>AI: 403 AI_WRITE_FORBIDDEN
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
    G->>B: GET /api/v1/audit-logs?case_id=ORD-00047
    B->>L: Lấy danh tính, phạm vi cửa hàng từ phiên, kiểm quyền Tuân thủ hoặc Q1
    alt Thiếu quyền
        L-->>B: Từ chối
        B->>D: Ghi nhật ký PERMISSION_DENIED
        B-->>G: 403 PERMISSION_DENIED
        G-->>N: Thông báo không có quyền
    else Khác cửa hàng
        L-->>B: CROSS_TENANT_DENIED
        B->>D: Ghi nhật ký CROSS_TENANT_DENIED
        B-->>G: 403 CROSS_TENANT_DENIED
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
            G->>B: GET /api/v1/audit-logs/audit_id
            B->>D: Đọc chi tiết và dòng gốc
            D-->>B: Bản ghi kèm source_row_ref
            B-->>G: 200 chi tiết
            G-->>N: Hiển thị dòng gốc, phiên bản luật và cấu hình
        end
    end
    N->>G: Yêu cầu sửa hoặc xóa bản ghi
    G->>B: PUT hoặc DELETE /api/v1/audit-logs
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
    G->>B: PUT /api/v1/config/approval-matrix
    B->>L: Kiểm Q5, kiểm phiên bản và điều kiện V-01 đến V-07
    alt Không có Q5
        L-->>B: Từ chối
        B->>D: Ghi nhật ký PERMISSION_DENIED
        B-->>G: 403 PERMISSION_DENIED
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
