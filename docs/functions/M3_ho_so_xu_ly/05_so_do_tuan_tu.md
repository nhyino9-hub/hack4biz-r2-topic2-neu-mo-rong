# M3. Hồ sơ xử lý – 05. Sơ đồ tuần tự

Tài liệu mô tả bốn luồng chính của module M3 bằng sơ đồ tuần tự Mermaid: điều tra một đơn (UC-05), chuẩn bị đề xuất (UC-07), theo dõi và đóng hồ sơ (UC-09), xác nhận "chờ" với khoản IN_TRANSIT. Participant: Người dùng, Giao diện, Backend, Bộ luật, AI, Dữ liệu, Hệ thống giả lập. Nguồn: BRD v1.1; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13.

## 1. Bảng participant

| Participant | Vai trò trong module M3 |
|---|---|
| Người dùng | Người có Q1, Q2, Q3 hoặc Q4 theo từng luồng |
| Giao diện | Màn hình SC-3 |
| Backend | Kiểm phiên, phạm vi cửa hàng, quyền; gọi bộ luật và AI; ghi nhật ký |
| Bộ luật | Tính toán, kiểm lại số tiền, ngày, mã; tra C3, C4, C5 |
| AI | Dịch vụ AI luồng L1; chỉ đọc dữ liệu đã che; không có quyền ghi |
| Dữ liệu | Hồ sơ, đơn, sao kê, nhật ký kiểm toán |
| Hệ thống giả lập | Bên thứ ba nhận gửi mô phỏng: J&T, GHTK, cổng thanh toán |

## 2. UC-05 — Điều tra một đơn và gọi AI L1

```mermaid
sequenceDiagram
    autonumber
    actor N as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant AI as AI
    participant D as Dữ liệu
    N->>G: Mở SC-3 của đơn ORD-00047
    G->>B: GET /api/orders/{order_id} (M3) và GET /api/orders/ORD-00047 (M2)
    B->>D: Đọc hồ sơ, đơn, kết quả luật, C5, C3
    D-->>B: Đơn và hồ sơ Đang theo dõi, đã về 300.000đ
    B->>L: Lấy dòng gốc, công thức, bằng chứng
    L-->>B: Số cần đòi 418.460đ, còn thiếu 118.460đ
    B->>D: Tự gán người phụ trách có tên theo C5
    B->>D: Đọc kết quả AI L1 đã lưu của hồ sơ
    alt Chưa có kết quả AI đã lưu
        Note over B,AI: Backend gọi AI ngay sau khi mở hồ sơ, không chờ người dùng bấm
        B->>AI: Gửi kết quả luật của đơn đã che tên và số điện thoại người mua
        alt AI phản hồi
            AI-->>B: Giải thích tiếng Việt, bằng chứng, độ tin cậy
            B->>L: Kiểm lại số tiền, ngày, mã
            alt Số liệu khớp
                L-->>B: Hợp lệ
                B->>D: Lưu giải thích đã kiểm
                B-->>G: Chi tiết đơn và hồ sơ, giải thích đã kiểm, người phụ trách
                G-->>N: Khối tiền, dòng gốc, nguyên nhân, vai trò Kế toán, giải thích, độ tin cậy Cao
            else Số liệu lệch
                L-->>B: Chặn, trả giá trị của luật
                B->>D: Lưu giải thích bị chặn kèm giá trị của luật
                B-->>G: Chi tiết đơn và hồ sơ, số liệu của luật, người phụ trách
                G-->>N: Hiện số liệu của luật, không hiện số lệch của AI
            end
        else AI không phản hồi
            AI--xB: Quá thời gian
            B-->>G: 503 AI_UNAVAILABLE kèm số liệu luật
            G-->>N: Khung AI báo không phản hồi, số liệu luật vẫn hiện
        end
    else Đã có kết quả AI đã lưu
        D-->>B: Giải thích đã kiểm của hồ sơ
        B-->>G: Chi tiết đơn và hồ sơ, giải thích đã lưu, người phụ trách
        G-->>N: Khối tiền, dòng gốc, nguyên nhân, vai trò Kế toán, giải thích đã lưu
    end
    opt Người dùng muốn sinh lại
        N->>G: Bấm Tạo lại giải thích
        G->>B: POST /api/orders/{order_id}/explain
        B->>AI: Gửi lại kết quả luật của đơn đã che tên và số điện thoại người mua
        AI-->>B: Giải thích mới, bằng chứng, độ tin cậy
        B->>L: Kiểm lại số tiền, ngày, mã
        alt Số liệu khớp
            L-->>B: Hợp lệ
            B->>D: Ghi đè giải thích đã kiểm
            B-->>G: Giải thích mới đã kiểm
            G-->>N: Hiển thị giải thích, bằng chứng, độ tin cậy Cao
        else Số liệu lệch
            L-->>B: Chặn, trả giá trị của luật
            B->>D: Giữ giải thích cũ, ghi nhật ký lần sinh lại bị chặn
            B-->>G: Kết quả sinh lại bị chặn kèm số liệu của luật
            G-->>N: Hiện số liệu của luật, không hiện số lệch của AI
        end
    end
```

Ghi chú: API đọc trả 403 khi thiếu Q1, 404 khi hồ sơ không thuộc cửa hàng. Tài khoản dịch vụ AI không có đường gọi API ghi (BR-20). AI L1 tự chạy khi mở hồ sơ và khi dữ liệu nguồn của đơn đổi; nút "Tạo lại giải thích" chỉ để sinh lại. Kết quả AI lệch số liệu luật thì số liệu hiển thị là số của luật, không có số sai tới người dùng.

## 3. UC-07 — Chuẩn bị đề xuất, kiểm lại và chuyển "Chờ duyệt"

```mermaid
sequenceDiagram
    autonumber
    actor N as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant AI as AI
    participant D as Dữ liệu
    N->>G: Mở SC-3 hồ sơ ORD-00047 ở trạng thái Phát hiện
    G->>B: GET /api/orders/{order_id}
    B->>D: Đọc hồ sơ, C3, C5
    B->>D: Tự gán người phụ trách có tên theo C5
    B-->>G: Hồ sơ Phát hiện, hành động QT-03, vai trò Kế toán, người phụ trách
    G-->>N: Hiển thị chi tiết và khung AI
    Note over B,AI: Backend tự gọi AI L1 khi mở hồ sơ và khi dữ liệu nguồn của đơn đổi; không còn bước người dùng bấm soạn nháp
    B->>AI: Kết quả luật đã che dữ liệu người mua
    AI-->>B: Nháp yêu cầu đối soát gửi J&T kèm bằng chứng
    B->>L: Kiểm lại số tiền, ngày, mã
    alt Số liệu khớp
        L-->>B: Hợp lệ
        B->>D: Đọc C3 phiên bản hiện hành
        D-->>B: Số cấp và vai trò từng cấp
        B->>D: Lưu nháp AI đã kiểm, chuyển hồ sơ Chờ duyệt cấp 1, ghi nhật ký
        B-->>G: Hồ sơ Chờ duyệt cấp 1, nháp đã kiểm
        G-->>N: Hiển thị Chờ duyệt cấp 1, nháp đã kiểm, chờ duyệt tại SC-4
    else Số liệu lệch
        L-->>B: Chặn nháp AI, trả mẫu theo luật
        B->>D: Đọc C3 phiên bản hiện hành
        D-->>B: Số cấp và vai trò từng cấp
        B->>D: Thay nháp AI bằng mẫu theo luật, chuyển hồ sơ Chờ duyệt cấp 1, ghi nhật ký
        B-->>G: Hồ sơ Chờ duyệt cấp 1, nháp là mẫu theo luật
        G-->>N: Hiện nháp mẫu theo luật; không hiện số lệch của AI
    end
    opt Người có Q2 sửa nháp trước khi duyệt
        N->>G: Sửa nội dung nháp, bấm Lưu
        G->>B: PUT /api/proposals/{action_id}/draft
        alt Thiếu quyền Q2
            B-->>G: 403 ROLE_FORBIDDEN
            G-->>N: Thông báo thiếu quyền Sửa nháp
            B->>D: Ghi nhật ký lần bị chặn
        else Có quyền Q2
            B->>L: Kiểm lại số tiền, ngày, mã
            alt Số liệu lệch
                L-->>B: Chặn
                B-->>G: 422 BUSINESS_RULE_VIOLATION kèm giá trị luật
                G-->>N: Hiện giá trị luật, hồ sơ giữ Chờ duyệt cấp 1
            else Số liệu khớp
                L-->>B: Hợp lệ
                B->>D: Lưu nháp đã sửa, ghi nhật ký
                B-->>G: Nháp đã lưu
                G-->>N: Hiển thị nháp đã sửa, hồ sơ giữ Chờ duyệt cấp 1
            end
        end
    end
```

Ghi chú: hồ sơ ORD-00047 cần 1 cấp, vai trò cấp 1 là Quản lý; hồ sơ ORD-00373 và ORD-01646 cần 2 cấp. Người có Q3 duyệt, từ chối và gửi tại SC-4 (module M4). Nháp AI qua kiểm lại của luật thì hồ sơ chuyển thẳng Chờ duyệt cấp 1; sửa nháp là nhánh tùy chọn của người có Q2, mỗi lần sửa đều đi qua kiểm lại. Khi dữ liệu nguồn của đơn đổi, Backend gọi lại AI L1; kết quả mới được kiểm lại trước khi lưu, nháp lệch bị chặn hoặc thay bằng mẫu theo luật nên không có số sai tới người duyệt.

## 4. UC-09 — Theo dõi, phản hồi hãng và đóng hồ sơ

```mermaid
sequenceDiagram
    autonumber
    actor N2 as Người dùng
    actor N4 as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    participant S as Hệ thống giả lập
    Note over N2,S: Trước đó người duyệt cấp cuối đã bấm gửi, hồ sơ ORD-00047 chuyển Đang theo dõi
    N2->>G: Ghi nhận Hãng đã phản hồi của J&T
    G->>B: POST /api/proposals/{action_id}/carrier-response
    B->>D: Lưu ngày và nội dung phản hồi, ghi nhật ký
    B-->>G: Hãng đã phản hồi
    G-->>N2: Trạng thái giữ Đang theo dõi, còn thiếu 418.460đ
    Note over B,S: Sao kê mới ghi nhận 300.000đ cho ORD-00047
    B->>L: Tính còn thiếu = 418.460đ - 300.000đ
    L-->>B: Còn thiếu 118.460đ
    B->>D: Cập nhật còn thiếu 118.460đ
    B-->>G: Còn thiếu 118.460đ, giữ Đang theo dõi
    Note over B,L: J&T từ chối 118.460đ còn lại, quyết định xóa nợ chờ đủ 2 cấp tại M4
    B->>L: Kiểm điều kiện chuyển Chờ xác nhận đóng
    alt Còn thiếu bằng 0 hoặc quyết định xử lý đã duyệt
        L-->>B: Đủ điều kiện
        B->>D: Cập nhật Chờ xác nhận đóng
        B-->>G: Chờ xác nhận đóng
    else Còn thiếu lớn hơn 0 và chưa có quyết định
        L-->>B: Chưa đủ điều kiện
        B-->>G: Giữ Đang theo dõi, hồ sơ ở lại danh sách việc
    end
    N4->>G: Bấm Xác nhận đóng
    G->>B: POST /api/proposals/{action_id}/close
    alt Thiếu quyền Q4
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>N4: Thông báo thiếu quyền Q4
        B->>D: Ghi nhật ký lần bị chặn
    else Có quyền Q4
        B->>L: Kiểm chứng từ theo C4
        alt Thiếu chứng từ
            L-->>B: Danh sách chứng từ còn thiếu
            B-->>G: 422 BUSINESS_RULE_VIOLATION kèm danh sách
            G-->>N4: Nêu chứng từ còn thiếu, hồ sơ giữ Chờ xác nhận đóng
        else Đủ chứng từ
            L-->>B: Hợp lệ
            B->>D: Cập nhật Đã đóng, ghi nhật ký
            B-->>G: Hồ sơ Đã đóng
            G-->>N4: Hiển thị Đã đóng, hồ sơ rời danh sách việc
        end
    end
```

Ghi chú: không có nhánh tự đóng. Hồ sơ "Chờ xác nhận đóng" chỉ rời trạng thái khi người có Q4 xác nhận và đủ chứng từ C4; thiếu chứng từ thì trả 422 nêu chứng từ còn thiếu (ví dụ hồ sơ xóa nợ thiếu "phản hồi của bên giữ tiền").

## 5. Xác nhận "chờ" với khoản IN_TRANSIT

```mermaid
sequenceDiagram
    autonumber
    actor N3 as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    N3->>G: Mở SC-3 của đơn ORD-02186
    G->>B: GET /api/orders/ORD-02186 (M2)
    B->>D: Đọc đơn, kết quả luật
    D-->>B: IN_TRANSIT, dự kiến 02/12/2026, hạn 03/12/2026
    B-->>G: Nhãn Chưa tới hạn, không đòi
    G-->>N3: Không mở hồ sơ, hiện nút Xác nhận chờ
    N3->>G: Chọn ngày chờ đến, bấm Xác nhận chờ
    G->>B: POST /api/orders/ORD-02186/wait-confirmations (M2, UC-06)
    alt Thiếu quyền Q3
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>N3: Thông báo thiếu quyền Q3
    else Có quyền Q3
        B->>L: Kiểm mã nguyên nhân IN_TRANSIT
        alt Không phải IN_TRANSIT
            L-->>B: Từ chối
            B-->>G: 422 BUSINESS_RULE_VIOLATION
            G-->>N3: Thông báo không áp dụng cho đơn này
        else Là IN_TRANSIT
            L-->>B: Hợp lệ
            B->>D: Ghi xác nhận chờ đến ngày X, ghi nhật ký
            B-->>G: Đã xác nhận chờ
            G-->>N3: Hiển thị trạng thái chờ, không mở hồ sơ
        end
    end
```

Ghi chú: xác nhận "chờ" trên SC-3 gọi API của M2 (D-05), không phải duyệt (BR-19, QT-05), không mở hồ sơ và không đi qua SC-4. Sau ngày 03/12/2026 nếu chưa có tiền, M2 chuyển Quá hạn khi chạy mô phỏng F-12 (T3: 04/12/2026); M3 không tự đổi trạng thái.

## 6. Tổng hợp nhánh lỗi trong sơ đồ

| Luồng | Nhánh lỗi | Mã HTTP | Màn hình hiển thị |
|---|---|---|---|
| UC-05 | Thiếu Q1 | 403 | Thông báo thiếu quyền xem |
| UC-05 | AI không phản hồi | 503 | Khung AI báo không phản hồi; số liệu luật vẫn hiện |
| UC-05, UC-07 | Đầu ra AI lệch số liệu luật | – | Số liệu hiển thị là số của luật; nháp bị chặn hoặc thay bằng mẫu theo luật; không có số sai tới người duyệt |
| UC-07 | Thiếu Q2 khi sửa nháp (tùy chọn) | 403 `ROLE_FORBIDDEN` | Thông báo thiếu quyền Sửa nháp |
| UC-07 | Số liệu nháp lệch giá trị luật | 422 `BUSINESS_RULE_VIOLATION` | Hiện giá trị luật; hồ sơ giữ trạng thái hiện tại (Chờ duyệt cấp 1) |
| UC-09 | Thiếu Q4 khi đóng | 403 `ROLE_FORBIDDEN` | Thông báo thiếu quyền Q4 |
| UC-09 | Thiếu chứng từ C4 | 422 `BUSINESS_RULE_VIOLATION` | Danh sách chứng từ còn thiếu trong `details` |
| Xác nhận chờ (M2) | Thiếu Q3 | 403 `ROLE_FORBIDDEN` | Thông báo thiếu quyền Q3 |
| Xác nhận chờ (M2) | Đơn không phải IN_TRANSIT | 422 `BUSINESS_RULE_VIOLATION` | Thông báo không áp dụng |

## 7. Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Gọi AI L1 | Người dùng bấm giải thích hoặc bấm soạn nháp mới gọi AI (POST explain-draft) | Backend gọi AI ngay khi mở hồ sơ và khi dữ liệu nguồn của đơn đổi; SC-3 đọc kết quả AI đã lưu; nút "Tạo lại giải thích" chỉ để sinh lại | Góp ý mentor 17/12/2026; quyết định 19/12/2026 |
| Nháp sang Chờ duyệt | Bắt buộc người có Q2 sửa nội dung nếu cần, bấm Lưu nháp rồi mới chuyển Chờ duyệt cấp 1 | Nháp AI qua kiểm lại của luật thì chuyển thẳng Chờ duyệt cấp 1; sửa nháp là nhánh tùy chọn (opt) của người có Q2 trước khi duyệt; mỗi lần sửa đi qua kiểm lại | Góp ý mentor 17/12/2026; quyết định 19/12/2026 |
| Người phụ trách | Không nêu trong sơ đồ | Hồ sơ tự gán người phụ trách có tên theo C5 khi mở | Quyết định 19/12/2026 |
| Đầu ra AI lệch số liệu luật | Chặn, hiện giá trị của luật | Số liệu hiển thị là số của luật; nháp bị chặn hoặc thay bằng mẫu theo luật; không có số sai tới người duyệt | Quyết định 19/12/2026 |
| Mã lỗi cuối file | Thiếu Q2 khi lưu nháp; số liệu nháp lệch thì hồ sơ giữ Phát hiện | Thiếu Q2 khi sửa nháp (tùy chọn); số liệu nháp lệch thì hồ sơ giữ trạng thái hiện tại | Quyết định 19/12/2026 |
