# M4. Phê duyệt – 05. Sơ đồ tuần tự

Tài liệu mô tả tuần tự các luồng chính của module M4: mở hàng chờ, duyệt hai cấp và gửi, duyệt một cấp và gửi, dừng ở "Chờ duyệt cấp N", từ chối. Xác nhận "chờ" với khoản IN_TRANSIT không thuộc M4: thực hiện trên SC-3 (M3) qua API của M2. M4 không gọi AI; danh tính và quyền lấy từ phiên đăng nhập (header demo `X-Demo-Actor-Id`, `X-Demo-Role`); API ghi kèm `Idempotency-Key`, `expected_version` (submit, approve, reject); đường dẫn API, mã lỗi và trạng thái theo `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; `backend/CONTRACT.md` v0.2.

Vai trò triển khai: `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5). Trạng thái đề xuất: `PROPOSED` (Phát hiện), `PENDING_APPROVAL` (Chờ duyệt cấp N), `APPROVED` (Đã duyệt), `REJECTED` (từ chối), `SENT` (Đã gửi, đề xuất v0.3).

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md); `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13; `backend/CONTRACT.md` v0.2.

## 1. Mở SC-4 và tra ma trận

```mermaid
sequenceDiagram
    autonumber
    actor ND as Người dùng (APPROVER_L1, APPROVER_L2)
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    ND->>GD: Mở SC-4 Hàng chờ duyệt
    GD->>BE: GET /api/merchants/MCH-011/proposals (X-Demo-Actor-Id, X-Demo-Role)
    BE->>DL: Đọc hồ sơ PENDING_APPROVAL của cửa hàng trong phiên
    DL-->>BE: Danh sách hồ sơ, số cấp yêu cầu, vai trò và người duyệt từng cấp
    alt Thiếu X-Demo-Actor-Id
        BE-->>GD: 401 ACTOR_REQUIRED
        GD-->>ND: Yêu cầu đăng nhập lại
    else Thiếu Q1 hoặc sai X-Demo-Role
        BE-->>GD: 403 ROLE_FORBIDDEN
        GD-->>ND: Thông báo không có quyền xem
    else Đủ Q1
        BE-->>GD: 200 danh sách hồ sơ
        GD-->>ND: Hiển thị hàng chờ theo cấp, số cấp và người duyệt từng cấp
    end
    ND->>GD: Chọn hồ sơ ORD-00373
    GD->>BE: GET /api/orders/ORD-00373 (chi tiết đơn kèm proposal.action_id)
    BE->>DL: Đọc trạng thái, phiên bản C3 đã chốt, người duyệt từng cấp
    DL-->>BE: PENDING_APPROVAL, 2 cấp, cấp 1 Quản lý APPROVER_L1, cấp 2 Chủ cửa hàng APPROVER_L2
    BE-->>GD: 200 chi tiết đơn, proposal.action_id, số cấp, người duyệt từng cấp và next_actions
    GD-->>ND: Hiển thị Chờ duyệt cấp 1; nút [Duyệt], [Từ chối] theo quyền; [Duyệt] khóa khi kiểm lại chưa khớp hoặc thiếu bằng chứng
```

## 2. Duyệt hai cấp và gửi (ORD-00373)

```mermaid
sequenceDiagram
    autonumber
    actor ND as Người dùng (APPROVER_L1, APPROVER_L2)
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    participant HT as Hệ thống giả lập
    ND->>GD: Duyệt cấp 1 hồ sơ ORD-00373 (APPROVER_L1, Quản lý)
    GD->>BE: POST /api/proposals/{action_id}/approve (expected_version, Idempotency-Key)
    BE->>BL: Kiểm Q3, vai trò APPROVER_L1, trạng thái PENDING_APPROVAL, kiểm lại khớp, đủ bằng chứng
    alt Kiểm lại chưa khớp hoặc thiếu bằng chứng
        BL-->>BE: 422 BUSINESS_RULE_VIOLATION
        BE-->>GD: 422 BUSINESS_RULE_VIOLATION
        GD-->>ND: Nút [Duyệt] khóa, hồ sơ giữ Chờ duyệt cấp 1
    else Thiếu Q3 hoặc sai vai trò cấp 1
        BL-->>BE: 403 ROLE_FORBIDDEN
        BE->>DL: Ghi nhật ký lần bị chặn
        BE-->>GD: 403 ROLE_FORBIDDEN
        GD-->>ND: Thông báo không có quyền duyệt cấp 1
    else Đủ điều kiện
        BL->>DL: Ghi nhận duyệt cấp 1 bởi tài khoản A, ghi nhật ký
        DL-->>BL: Đã ghi
        BL-->>BE: Còn cấp 2
        BE-->>GD: 200 PENDING_APPROVAL, Chờ duyệt cấp 2
        GD-->>ND: Hiển thị Chờ duyệt cấp 2
        ND->>GD: Tài khoản A duyệt cấp 2
        GD->>BE: POST /api/proposals/{action_id}/approve (expected_version, Idempotency-Key)
        BE->>BL: Kiểm vai trò cấp 2 (APPROVER_L2) và luật cứng 2
        alt Tài khoản đã duyệt cấp 1
            BL-->>BE: 403 DUPLICATE_APPROVER (luật cứng 2)
            BE->>DL: Ghi nhật ký lần bị chặn
            BE-->>GD: 403 DUPLICATE_APPROVER
            GD-->>ND: Hồ sơ giữ Chờ duyệt cấp 2
        else Tài khoản khác có vai trò Chủ cửa hàng (APPROVER_L2)
            BL->>DL: Ghi nhận duyệt cấp 2, hồ sơ APPROVED, ghi nhật ký
            DL-->>BL: Đã ghi
            BL-->>BE: Đủ 2 cấp
            BE-->>GD: 200 APPROVED (Đã duyệt)
            ND->>GD: Người duyệt cấp cuối (tài khoản B) bấm Gửi
            GD->>BE: POST /api/proposals/{action_id}/send (v0.3, gửi mô phỏng)
            BE->>BL: Kiểm tài khoản B là người duyệt cấp cuối, hồ sơ APPROVED
            BL->>HT: Gửi yêu cầu hoàn 931.000đ cho khách
            HT-->>BL: Đã nhận
            BL->>DL: Hồ sơ SENT (Đã gửi), rồi Đang theo dõi, ghi nhật ký tên người gửi
            BE-->>GD: 200 SENT, Đang theo dõi
            GD-->>ND: Hiển thị Đã gửi rồi Đang theo dõi
        end
    end
```

Ghi chú: đường dẫn `/send` là đề xuất v0.3, gửi mô phỏng, trạng thái `SENT`; hệ thống không tự gửi. `APPROVED` và `REJECTED` là trạng thái cuối trên `action_id`; muốn xử lý lại phải chờ engine tạo đề xuất mới. Sai trạng thái trả 409 `STATE_CONFLICT`; `expected_version` lệch hoặc đề xuất stale trả 409 `PROPOSAL_STALE`.

## 3. Duyệt một cấp và gửi (ORD-00047)

```mermaid
sequenceDiagram
    autonumber
    actor ND as Người dùng (APPROVER_L1, APPROVER_L2)
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    participant HT as Hệ thống giả lập
    ND->>GD: Duyệt cấp 1 hồ sơ ORD-00047 (APPROVER_L1, Quản lý)
    GD->>BE: POST /api/proposals/{action_id}/approve (expected_version, Idempotency-Key)
    BE->>BL: Kiểm Q3, vai trò APPROVER_L1, 1 cấp, kiểm lại khớp, đủ bằng chứng
    alt Thiếu Q3 hoặc sai vai trò
        BL-->>BE: 403 ROLE_FORBIDDEN
        BE->>DL: Ghi nhật ký lần bị chặn
        BE-->>GD: 403 ROLE_FORBIDDEN
        GD-->>ND: Thông báo không có quyền duyệt
    else Kiểm lại chưa khớp hoặc thiếu bằng chứng
        BL-->>BE: 422 BUSINESS_RULE_VIOLATION
        BE-->>GD: 422 BUSINESS_RULE_VIOLATION
        GD-->>ND: Nút [Duyệt] khóa, hồ sơ giữ Chờ duyệt cấp 1
    else Đủ điều kiện
        BL->>DL: Ghi nhận duyệt cấp 1, hồ sơ APPROVED, ghi nhật ký
        DL-->>BL: Đã ghi
        BE-->>GD: 200 APPROVED (Đã duyệt)
        GD-->>ND: Hiện nút [Gửi] cho người duyệt cấp cuối
        ND->>GD: Bấm Gửi
        GD->>BE: POST /api/proposals/{action_id}/send (v0.3, gửi mô phỏng)
        BE->>BL: Kiểm hồ sơ APPROVED và tài khoản là người duyệt cấp cuối
        alt Không phải người duyệt cấp cuối
            BL-->>BE: 403 ROLE_FORBIDDEN
            BE->>DL: Ghi nhật ký lần bị chặn
            BE-->>GD: 403 ROLE_FORBIDDEN
            GD-->>ND: Không gửi, hồ sơ giữ Đã duyệt
        else Hợp lệ
            BL->>HT: Gửi yêu cầu đòi 418.460đ
            HT-->>BL: Đã nhận
            BL->>DL: Hồ sơ SENT (Đã gửi), rồi Đang theo dõi, ghi nhật ký tên người gửi
            BE-->>GD: 200 SENT, Đang theo dõi
            GD-->>ND: Hiển thị Đã gửi rồi Đang theo dõi
        end
    end
```

Ghi chú: ORD-00047 là hồ sơ 1 cấp, không đổi sổ sách; một người có Q3 (`APPROVER_L1`, Quản lý; cửa hàng một chủ là chủ cửa hàng) duyệt cấp 1 và là người duyệt cấp cuối, chính tài khoản đó bấm [Gửi]. Không có bước bắt buộc người có Q2 xem, sửa, lưu nháp trước khi hồ sơ vào hàng chờ.

## 4. Dừng ở "Chờ duyệt cấp 2" khi cửa hàng chỉ có một tài khoản (ORD-01646)

```mermaid
sequenceDiagram
    autonumber
    actor ND as Người dùng (APPROVER_L1, APPROVER_L2)
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    ND->>GD: Duyệt cấp 1 hồ sơ ORD-01646 (APPROVER_L1, Quản lý)
    GD->>BE: POST /api/proposals/{action_id}/approve (expected_version, Idempotency-Key)
    BE->>BL: Kiểm Q3, vai trò APPROVER_L1, 2 cấp, kiểm lại khớp, đủ bằng chứng
    BL->>DL: Ghi nhận duyệt cấp 1 bởi tài khoản duy nhất
    DL-->>BL: Đã ghi
    BL->>DL: Tìm tài khoản khác có vai trò Chủ cửa hàng (APPROVER_L2)
    DL-->>BL: Không có tài khoản hợp lệ khác
    BL-->>BE: Hồ sơ dừng Chờ duyệt cấp 2 (PENDING_APPROVAL)
    BE-->>GD: 200 PENDING_APPROVAL, nhãn Chờ duyệt cấp 2
    GD-->>ND: Hiển thị Chờ duyệt cấp 2, số cấp 2, người duyệt từng cấp, không nút [Gửi]
    Note over BE,DL: Hồ sơ vẫn nằm trong danh sách việc, không tự hủy
```

Ghi chú: ORD-01646 đòi 2.483.020đ, không đổi sổ sách nhưng > 1.000.000đ nên cần 2 cấp; cửa hàng chỉ có một tài khoản được gán cả Quản lý và Chủ cửa hàng. Tài khoản đó duyệt được cấp 1; cấp 2 trùng tài khoản nên hồ sơ dừng ở "Chờ duyệt cấp 2" theo luật cứng 5 (R-M4-10) và vẫn thuộc danh sách việc.

## 5. Từ chối

```mermaid
sequenceDiagram
    autonumber
    actor ND as Người dùng (APPROVER_L1, APPROVER_L2)
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    ND->>GD: Từ chối hồ sơ, để trống lý do
    GD->>BE: POST /api/proposals/{action_id}/reject (expected_version, Idempotency-Key, reason rỗng)
    BE->>BL: Kiểm Q3, vai trò cấp hiện tại, lý do
    BL-->>BE: 422 VALIDATION_ERROR
    BE-->>GD: 422 VALIDATION_ERROR
    GD-->>ND: Yêu cầu nhập lý do
    ND->>GD: Nhập lý do và gửi lại
    GD->>BE: POST /api/proposals/{action_id}/reject kèm reason
    BE->>BL: Kiểm lại điều kiện và luật cứng
    BL->>DL: Đề xuất REJECTED, hồ sơ về Phát hiện, ghi nhật ký kèm lý do
    DL-->>BL: Đã ghi
    BL-->>BE: Cập nhật thành công
    BE-->>GD: 200 REJECTED, Phát hiện
    GD-->>ND: Hồ sơ rời hàng chờ duyệt; engine tạo đề xuất mới
```

Ghi chú: thiếu quyền hoặc sai vai trò trả 403 `ROLE_FORBIDDEN`; sai trạng thái trả 409 `STATE_CONFLICT`; `expected_version` lệch hoặc đề xuất stale trả 409 `PROPOSAL_STALE`.

## 6. Xác nhận "chờ" với khoản IN_TRANSIT (ORD-02186, thuộc M2)

Thao tác không thuộc M4 và không có trên SC-4. Một người có Q3 xác nhận "chờ" trên SC-3 (M3), gọi `POST /api/orders/ORD-02186/wait-confirmations` của module M2 (UC-06); ngoài ma trận, không phải duyệt, không phải hành động tiền, không mở hồ sơ, không tính cấp duyệt; một người có Q3 được xác nhận nhiều đơn IN_TRANSIT một lần, ghi tên từng đơn. Thiếu quyền trả 403 `ROLE_FORBIDDEN`; đơn không `IN_TRANSIT` trả 409 `STATE_CONFLICT`. Xem sơ đồ tuần tự tại module M3 mục 5 và đặc tả API của M2.

## 7. Thay đổi ngày 19/12/2026

| Nội dung | Trước | Sau | Lý do |
|---|---|---|---|
| Đường dẫn mở hàng chờ và chi tiết | Đường dẫn cũ `approvals`, `approvals/{case_id}` | `GET /api/merchants/{merchant_id}/proposals`, `GET /api/orders/{order_id}` (chi tiết kèm `action_id`) | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Đường dẫn duyệt và từ chối | Đường dẫn cũ `approvals/{case_id}/decisions` | `POST /api/proposals/{action_id}/approve`; `POST /api/proposals/{action_id}/reject` kèm `reason` | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Bước Gửi | Đường dẫn cũ `approvals/{case_id}/send` | `POST /api/proposals/{action_id}/send` (đề xuất v0.3, gửi mô phỏng, trạng thái `SENT`); thao tác riêng của người duyệt cấp cuối; hệ thống không tự gửi | Quyết định 19/12/2026 |
| Mã lỗi | `PERMISSION_DENIED`, `HARD_RULE_VIOLATION`, 400 `VALIDATION_ERROR`, `INVALID_STATE` | `ROLE_FORBIDDEN`, `DUPLICATE_APPROVER` (luật cứng 2), `SELF_APPROVAL_FORBIDDEN` (luật cứng 3), 422 `VALIDATION_ERROR`, 409 `STATE_CONFLICT`, 409 `PROPOSAL_STALE` | Quyết định 19/12/2026; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 13 |
| Xác nhận "chờ" IN_TRANSIT | Gọi API `hold-confirmation` của M2 | `POST /api/orders/{order_id}/wait-confirmations`; một người có Q3, ngoài ma trận, xác nhận nhiều đơn một lần, ghi tên từng đơn (ORD-02186) | Quyết định 19/12/2026 |
| Bên tham gia và vai trò | Nêu chung người có Q3 | Nêu rõ `APPROVER_L1` (Quản lý), `APPROVER_L2` (Chủ cửa hàng), `SUBMITTER` (Kế toán); header demo `X-Demo-Actor-Id`, `X-Demo-Role`; `Idempotency-Key`, `expected_version`; số cấp và người duyệt từng cấp | Quyết định 19/12/2026 |
| Ví dụ theo quyết định | ORD-00373 và ORD-00047 duyệt/gửi; ORD-01646 dừng cấp 2 | ORD-00047 (418.460đ, không đổi sổ) một người duyệt rồi gửi; ORD-00373 (hoàn tiền 931.000đ, đổi sổ) hai người; ORD-01646 dừng ở "Chờ duyệt cấp 2"; ORD-02186 xác nhận "chờ" | Quyết định 19/12/2026 |
