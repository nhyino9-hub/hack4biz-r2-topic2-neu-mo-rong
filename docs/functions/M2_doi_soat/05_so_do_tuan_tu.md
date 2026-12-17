# M2. Đối soát – 05. Sơ đồ tuần tự

Tài liệu ghi bốn sơ đồ tuần tự cho các luồng chính của module M2: chạy đối soát và xem SC-2, mô phỏng T3 (F-12), xác nhận "chờ" với khoản IN_TRANSIT, xem dữ liệu đơn tại SC-3. Mỗi sơ đồ có nhánh `alt` cho lỗi quyền hoặc sai trạng thái; M2 không gọi AI.

## 1. Chạy đối soát và xem danh sách đơn lệch

```mermaid
sequenceDiagram
    autonumber
    actor U as Người dùng Q1
    participant UI as Giao diện SC-2
    participant BE as Backend
    participant R as Bộ luật
    participant DB as Dữ liệu
    participant S as Hệ thống giả lập
    participant AI as AI L1 tại M3
    U->>UI: Mở SC-2, chọn bộ lọc
    UI->>BE: GET /api/v1/orders/exceptions?eval_date=2026-12-02
    BE->>BE: Kiểm quyền Q1 và phạm vi cửa hàng theo phiên
    alt Thiếu Q1
        BE-->>UI: 403 PERMISSION_DENIED thiếu Q1
        UI-->>U: Thông báo thiếu quyền
    else Có Q1
        BE->>DB: Đọc kết quả đối soát và dữ liệu nguồn
        DB-->>BE: Bản ghi theo mã cửa hàng
        BE->>R: Áp dụng R-M2-02 đến R-M2-14 tại ngày đánh giá
        R->>S: Tra hợp đồng, SLA và bảng mã nguyên nhân
        S-->>R: Hợp đồng theo ngày hiệu lực, SLA, 22 mã
        R-->>BE: Danh sách đơn, mã nguyên nhân, thứ tự QT
        BE-->>UI: 200 JSON danh sách đơn lệch
        UI-->>U: Hiển thị bảng hai cột trạng thái, IN_TRANSIT là Trong hạn – Chưa tới hạn, không đòi
    end
    Note over AI: M2 không gọi AI. L1 tại M3 chỉ đọc kết quả
```

## 2. Mô phỏng T3 theo ngày đánh giá (F-12, UC-14)

```mermaid
sequenceDiagram
    autonumber
    actor U as Người dùng Q1
    participant UI as Giao diện SC-1
    participant BE as Backend
    participant R as Bộ luật
    participant DB as Dữ liệu
    participant S as Hệ thống giả lập
    U->>UI: Chọn mốc T3 04/12/2026
    UI->>BE: POST /api/v1/reconciliation/simulate với eval_date 2026-12-04
    BE->>BE: Kiểm quyền Q1 và phạm vi cửa hàng theo phiên
    alt Thiếu Q1
        BE-->>UI: 403 PERMISSION_DENIED thiếu Q1
        UI-->>U: Thông báo thiếu quyền
    else Yêu cầu ghi đè chế độ chuẩn
        BE-->>UI: 409 INVALID_STATE yêu cầu ghi đè chế độ chuẩn
    else Hợp lệ
        BE->>DB: Đọc phiên bản dữ liệu và kết quả T2 chuẩn
        DB-->>BE: Dữ liệu theo phiên bản
        BE->>R: Chạy lại bộ luật với ngày đánh giá 04/12/2026
        R->>S: Tra hợp đồng, SLA và bảng mã
        S-->>R: Tham chiếu theo ngày
        R-->>BE: Kết quả mô phỏng, nhãn Mô phỏng
        BE->>DB: Lưu kết quả riêng, không ghi đè T2
        BE-->>UI: 200 JSON kèm khác biệt trước và sau
        UI-->>U: Hiển thị nhãn Mô phỏng, ORD-02186 từ Trong hạn sang Quá hạn
    end
```

Ghi chú: quyền chạy lại đối soát là Q2 (mục 5.1); quyền chạy mô phỏng là Q1 (D-03). Yêu cầu ghi đè chế độ chuẩn trả 409 `INVALID_STATE` theo bộ mã chung mục 13.

## 3. Xác nhận "chờ" với khoản còn trong hạn (UC-06)

```mermaid
sequenceDiagram
    autonumber
    actor U as Người dùng Q3
    participant UI as Giao diện SC-3
    participant BE as Backend
    participant R as Bộ luật
    participant DB as Dữ liệu
    U->>UI: Mở ORD-02186, bấm Xác nhận chờ đến ngày X
    UI->>BE: POST /api/v1/orders/ORD-02186/hold-confirmation
    BE->>BE: Kiểm quyền Q3 và phạm vi cửa hàng theo phiên
    alt Thiếu Q3
        BE-->>UI: 403 PERMISSION_DENIED thiếu Q3
        UI-->>U: Thông báo thiếu quyền
    else Chế độ mô phỏng
        BE-->>UI: 409 INVALID_STATE thao tác ghi bị vô hiệu
        UI-->>U: Thông báo chế độ mô phỏng không ghi
    else Có Q3
        BE->>DB: Đọc trạng thái đơn và ngày dự kiến
        DB-->>BE: IN_TRANSIT, dự kiến 02/12/2026, ân hạn 03/12/2026
        BE->>R: Kiểm R-M2-07 và R-M2-15 tại ngày đánh giá
        alt Đơn đã quá hạn
            R-->>BE: Không còn là khoản chờ
            BE-->>UI: 422 BUSINESS_RULE_VIOLATION
        else Còn trong hạn
            R-->>BE: Hợp lệ, không cần cấp duyệt thứ hai
            BE->>DB: Ghi tên tài khoản, thời điểm và nhật ký
            BE-->>UI: 200 xác nhận và ngày kiểm lại sau 03/12/2026
            UI-->>U: Hiển thị xác nhận chờ
        end
    end
```

## 4. Xem dữ liệu đơn tại SC-3 (UC-03, F-02a, D-06)

```mermaid
sequenceDiagram
    autonumber
    actor U as Người dùng Q1
    participant UI as Giao diện SC-3
    participant BE as Backend
    participant R as Bộ luật
    participant DB as Dữ liệu
    participant S as Hệ thống giả lập
    participant AI as AI L1 tại M3
    U->>UI: Mở ORD-00047
    UI->>BE: GET /api/v1/orders/ORD-00047?eval_date=2026-12-02
    BE->>BE: Kiểm quyền Q1 và phạm vi cửa hàng theo phiên
    alt Thiếu Q1
        BE-->>UI: 403 PERMISSION_DENIED thiếu Q1
        UI-->>U: Thông báo thiếu quyền
    else Có Q1
        BE->>DB: Đọc đơn, vận đơn, hợp đồng và phiên bản dữ liệu
        DB-->>BE: COD J&T 436.000đ, hợp đồng 1,5% + 11.000đ
        BE->>R: Tính theo R-M2-04 đến R-M2-08
        R->>S: Tra SLA và ngày làm việc P-02
        S-->>R: SLA 7 ngày làm việc, nghỉ 02/09/2026
        R-->>BE: Số cần đòi 418.460đ, ngày dự kiến 14/09/2026, hạn 15/09/2026
        BE-->>UI: 200 JSON đơn, khối tiền, nguyên nhân, dòng gốc
        UI-->>U: Hiển thị số tiền ròng, ngày dự kiến, hạn, nhãn Quá hạn
    end
    Note over AI: Không gọi AI trong luồng tính tiền. AI L1 đọc khối tiền tại M3
```

## 5. Đối chiếu sơ đồ với yêu cầu

| Sơ đồ | Use case, tính năng | Kết quả chính | Ca lỗi hoặc ca biên có nhánh | BR |
|---|---|---|---|---|
| 1 | UC-04, F-02b | Danh sách đơn lệch theo QT; hai cột trạng thái; IN_TRANSIT hiển thị "Trong hạn – Chưa tới hạn, không đòi" | Thiếu Q1 trả 403 `PERMISSION_DENIED` | BR-03, BR-11, BR-14 |
| 2 | UC-14, F-12 | Mô phỏng T3 04/12/2026, nhãn Mô phỏng, không ghi đè T2 | Thiếu Q1 trả 403 `PERMISSION_DENIED`; ghi đè chế độ chuẩn trả 409 `INVALID_STATE` | BR-10 |
| 3 | UC-06, BR-19 | Xác nhận chờ với Q3, ghi nhật ký, không cần cấp thứ hai | Thiếu Q3 trả 403 `PERMISSION_DENIED`; đơn quá hạn trả 422 `BUSINESS_RULE_VIOLATION`; chế độ mô phỏng trả 409 `INVALID_STATE` | BR-19 |
| 4 | UC-03, F-02a | Đơn, khối tiền, số thực nhận, ngày tiền về dự kiến, hạn, quá hạn, dòng gốc | Thiếu Q1 trả 403 `PERMISSION_DENIED` | BR-07, BR-08 |
