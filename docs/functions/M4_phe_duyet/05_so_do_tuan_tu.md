# M4. Phê duyệt – 05. Sơ đồ tuần tự

Tài liệu mô tả tuần tự các luồng chính của module M4: mở hàng chờ, duyệt hai cấp và gửi, duyệt một cấp và gửi, dừng ở "Chờ duyệt cấp N", từ chối. Xác nhận "chờ" với khoản IN_TRANSIT không thuộc M4: thực hiện trên SC-3 (M3) qua API của M2. M4 không gọi AI; danh tính và quyền lấy từ phiên đăng nhập.

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md).

## 1. Mở SC-4 và tra ma trận

```mermaid
sequenceDiagram
    actor ND as Người dùng
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    ND->>GD: Mở SC-4 Hàng chờ duyệt
    GD->>BE: GET /api/v1/approvals
    BE->>DL: Đọc hồ sơ Chờ duyệt của cửa hàng trong phiên
    DL-->>BE: Danh sách hồ sơ, số cấp yêu cầu, vai trò từng cấp
    alt Thiếu Q1
        BE-->>GD: 403 PERMISSION_DENIED
        GD-->>ND: Thông báo không có quyền xem
    else Đủ Q1
        BE-->>GD: 200 danh sách hồ sơ
        GD-->>ND: Hiển thị hàng chờ theo cấp
    end
    ND->>GD: Chọn hồ sơ ORD-00373
    GD->>BE: GET /api/v1/approvals/ORD-00373
    BE->>BL: Đọc trạng thái và phiên bản C3 đã chốt
    BL-->>BE: 2 cấp, cấp 1 Quản lý, cấp 2 Chủ cửa hàng
    BE-->>GD: 200 chi tiết hồ sơ
    GD-->>ND: Hiển thị Chờ duyệt cấp 1
```

## 2. Duyệt hai cấp và gửi (ORD-00373)

```mermaid
sequenceDiagram
    actor ND as Người dùng
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    participant HT as Hệ thống giả lập
    ND->>GD: Duyệt cấp 1 hồ sơ ORD-00373
    GD->>BE: POST /api/v1/approvals/ORD-00373/decisions
    BE->>BL: Kiểm Q3, vai trò Quản lý, trạng thái Chờ duyệt
    BL->>DL: Ghi nhận duyệt cấp 1 bởi tài khoản A, ghi nhật ký
    DL-->>BL: Đã ghi
    BL-->>BE: Còn cấp 2
    BE-->>GD: 200 Chờ duyệt cấp 2
    GD-->>ND: Hiển thị Chờ duyệt cấp 2
    ND->>GD: Tài khoản A duyệt cấp 2
    GD->>BE: POST /api/v1/approvals/ORD-00373/decisions
    BE->>BL: Kiểm vai trò cấp 2 và luật cứng 2
    alt Tài khoản đã duyệt cấp 1
        BL-->>BE: 403 HARD_RULE_VIOLATION details.rule = 2
        BE->>DL: Ghi nhật ký lần bị chặn
        BE-->>GD: 403 HARD_RULE_VIOLATION details.rule = 2
        GD-->>ND: Hồ sơ giữ Chờ duyệt cấp 2
    else Tài khoản khác có vai trò Chủ cửa hàng
        BL->>DL: Ghi nhận duyệt cấp 2, hồ sơ Đã duyệt, ghi nhật ký
        DL-->>BL: Đã ghi
        BL-->>BE: Đủ 2 cấp
        BE-->>GD: 200 Đã duyệt
        ND->>GD: Người duyệt cấp cuối bấm Gửi
        GD->>BE: POST /api/v1/approvals/ORD-00373/send
        BE->>BL: Kiểm tài khoản là người duyệt cấp cuối
        BL->>HT: Gửi yêu cầu hoàn 931.000đ cho khách
        HT-->>BL: Đã nhận
        BL->>DL: Hồ sơ Đã gửi, rồi Đang theo dõi, ghi nhật ký
        BE-->>GD: 200 Đang theo dõi
        GD-->>ND: Hiển thị Đang theo dõi
    end
```

## 3. Duyệt một cấp và gửi (ORD-00047)

```mermaid
sequenceDiagram
    actor ND as Người dùng
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    participant HT as Hệ thống giả lập
    ND->>GD: Duyệt cấp 1 hồ sơ ORD-00047
    GD->>BE: POST /api/v1/approvals/ORD-00047/decisions
    BE->>BL: Kiểm Q3, vai trò Quản lý, 1 cấp
    alt Thiếu Q3
        BL-->>BE: 403 PERMISSION_DENIED
        BE->>DL: Ghi nhật ký lần bị chặn
        BE-->>GD: 403 PERMISSION_DENIED
    else Đủ điều kiện
        BL->>DL: Ghi nhận duyệt cấp 1, hồ sơ Đã duyệt, ghi nhật ký
        BE-->>GD: 200 Đã duyệt
        GD-->>ND: Hiện nút Gửi cho người duyệt cấp cuối
        ND->>GD: Bấm Gửi
        GD->>BE: POST /api/v1/approvals/ORD-00047/send
        BE->>BL: Kiểm hồ sơ Đã duyệt và tài khoản là người duyệt cấp cuối
        BL->>HT: Gửi yêu cầu đòi 418.460đ
        HT-->>BL: Đã nhận
        BL->>DL: Hồ sơ Đã gửi, rồi Đang theo dõi, ghi nhật ký
        BE-->>GD: 200 Đang theo dõi
    end
```

## 4. Dừng ở "Chờ duyệt cấp 2" khi cửa hàng chỉ có một tài khoản (ORD-01646)

```mermaid
sequenceDiagram
    actor ND as Người dùng
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    ND->>GD: Duyệt cấp 1 hồ sơ ORD-01646
    GD->>BE: POST /api/v1/approvals/ORD-01646/decisions
    BE->>BL: Kiểm Q3, vai trò Quản lý, 2 cấp
    BL->>DL: Ghi nhận duyệt cấp 1 bởi tài khoản duy nhất
    DL-->>BL: Đã ghi
    BL->>DL: Tìm tài khoản khác có vai trò Chủ cửa hàng
    DL-->>BL: Không có tài khoản hợp lệ khác
    BL-->>BE: Hồ sơ dừng Chờ duyệt cấp 2
    BE-->>GD: 200 trạng thái Chờ duyệt cấp 2
    GD-->>ND: Hiển thị Chờ duyệt cấp 2, không nút Gửi
    Note over BE,DL: Hồ sơ vẫn nằm trong danh sách việc, không tự hủy
```

## 5. Từ chối

```mermaid
sequenceDiagram
    actor ND as Người dùng
    participant GD as Giao diện
    participant BE as Backend
    participant BL as Bộ luật
    participant DL as Dữ liệu
    ND->>GD: Từ chối hồ sơ, để trống lý do
    GD->>BE: POST /api/v1/approvals/ORD-00373/decisions với quyết định REJECT
    BE->>BL: Kiểm Q3, vai trò cấp hiện tại, lý do
    BL-->>BE: 400 VALIDATION_ERROR
    BE-->>GD: 400 VALIDATION_ERROR
    GD-->>ND: Yêu cầu nhập lý do
    ND->>GD: Nhập lý do và gửi lại
    GD->>BE: POST /api/v1/approvals/ORD-00373/decisions với lý do
    BE->>BL: Kiểm lại điều kiện
    BL->>DL: Hồ sơ về Phát hiện, ghi nhật ký kèm lý do
    DL-->>BL: Đã ghi
    BL-->>BE: Cập nhật thành công
    BE-->>GD: 200 Phát hiện
    GD-->>ND: Hồ sơ rời hàng chờ duyệt
```

## 6. Xác nhận "chờ" với khoản IN_TRANSIT (ORD-02186, thuộc M2)

Thao tác không thuộc M4 và không có trên SC-4. Người có Q3 xác nhận "chờ" trên SC-3 (M3), gọi `POST /api/v1/orders/ORD-02186/hold-confirmation` của module M2 (UC-06); không mở hồ sơ, không tính cấp duyệt, không phải duyệt. Xem sơ đồ tuần tự tại module M3 mục 5 và đặc tả API của M2.
