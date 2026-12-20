# M1. Dữ liệu – 05. Sơ đồ tuần tự

Tài liệu gồm ba sơ đồ tuần tự cho UC-01: nạp tệp có dòng lỗi, nạp lại cùng tệp, và thiếu quyền Q2. Participant dùng chung: Người dùng, Giao diện, Backend, Bộ luật, Dữ liệu. Module M1 không có participant AI và Hệ thống giả lập.

## 1. Nạp tệp có dòng lỗi (UC-01 luồng chính, BR-28)

```mermaid
sequenceDiagram
    actor U as Người dùng Q2
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    U->>G: Mở SC-8, chọn bảng sales_orders, tệp CSV, mode commit
    G->>B: POST /api/merchants/{merchant_id}/imports
    B->>B: Lấy danh tính và mã cửa hàng từ phiên
    B->>B: Kiểm quyền Q2
    alt Không có Q2
        B->>D: Ghi nhật ký lần bị chặn
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>U: Thông báo không đủ quyền nạp dữ liệu
    else Có Q2
        B->>L: Kiểm cấu trúc tệp gồm tiêu đề, mã hóa, số dòng
        L-->>B: Hợp lệ hoặc lỗi cấu trúc
        alt Tệp sai cấu trúc
            B->>D: Lưu lần nạp status REJECTED
            B-->>G: 422 kèm mã lỗi cấu trúc
            G-->>U: Hiển thị lỗi tệp, không ghi dòng nào
        else Tệp hợp lệ
            loop Từng dòng trong tệp
                B->>L: Kiểm cột bắt buộc, kiểu, miền mã, khóa ngoài
                B->>L: So khóa tự nhiên trong tệp và với dữ liệu đã nạp
                L-->>B: Hợp lệ, trùng hoặc lỗi
                alt Dòng hợp lệ
                    B->>D: Ghi bản ghi vào bảng đích theo mode commit
                else Dòng lỗi hoặc trùng
                    B->>B: Ghi nhận số dòng, cột, mã lỗi, không ghi bảng đích
                end
            end
            B->>L: Kiểm tra toàn vẹn với sai số P-06
            L-->>B: Danh sách cảnh báo
            B->>D: Lưu kết quả lần nạp, nhãn ngày đánh giá P-01
            B->>D: Ghi nhật ký kiểm toán
            B-->>G: 201 kèm import_id, bốn bộ đếm, dòng lỗi, cảnh báo
            G-->>U: SC-8 hiển thị hợp lệ, lỗi, thiếu, trùng và cảnh báo
        end
    end
```

Ghi chú: nhánh "Không có Q2" là nhánh lỗi quyền tại R-M1-15. Nhánh "Tệp sai cấu trúc" là từ chối cả tệp tại R-M1-01, R-M1-02. Vòng lặp từng dòng thể hiện R-M1-11: một dòng lỗi không dừng lần nạp.

## 2. Nạp lại cùng tệp (US-01 ca biên, R-M1-10)

```mermaid
sequenceDiagram
    actor U as Người dùng Q2
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant D as Dữ liệu
    U->>G: Chọn lại tệp sales_orders.csv đã nạp, mode commit
    G->>B: POST /api/merchants/{merchant_id}/imports
    B->>L: Kiểm cấu trúc tệp
    L-->>B: Hợp lệ
    loop Từng dòng trong tệp
        B->>L: Kiểm cột bắt buộc, kiểu, miền mã, khóa ngoài
        L-->>B: Đạt
        B->>L: So khóa tự nhiên với dữ liệu đã nạp
        L-->>B: Khóa đã tồn tại, nội dung giống hệt, E_DUP_EXISTING
        B->>B: Không ghi bản ghi, không cộng tiền, không tạo cảnh báo mới
    end
    B->>D: Lưu kết quả lần nạp mới, valid_rows bằng 0
    B->>D: Ghi nhật ký kiểm toán
    B-->>G: Kết quả phân loại giống lần đầu, valid_rows bằng 0
    G-->>U: SC-8 báo dòng trùng, tổng tiền bảng đích không đổi
```

Ghi chú: nhánh khóa đã tồn tại nhưng nội dung khác là `E_CONFLICT`, không ghi đè (R-M1-09, R-M1-20); sơ đồ không vẽ lại nhánh này.

## 3. Thiếu quyền Q2

```mermaid
sequenceDiagram
    actor U as Người dùng chỉ có Q1
    participant G as Giao diện
    participant B as Backend
    participant D as Dữ liệu
    U->>G: Gọi nạp dữ liệu tại SC-8
    G->>B: POST /api/merchants/{merchant_id}/imports
    B->>B: Lấy danh tính từ phiên, kiểm quyền Q2
    alt Thiếu Q2
        B->>D: Ghi nhật ký lần bị chặn
        B-->>G: 403 ROLE_FORBIDDEN
        G-->>U: Thông báo không đủ quyền nạp dữ liệu
    else Có Q2
        B-->>G: Tiếp tục luồng nạp theo sơ đồ 1
    end
```

Ghi chú: không tạo bản ghi lần nạp khi thiếu Q2; nhật ký vẫn ghi lần gọi bị chặn (R-M1-15, R-M1-16).
