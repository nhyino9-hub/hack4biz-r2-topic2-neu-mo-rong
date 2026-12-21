# M5. Tổng quan và báo cáo – 05. Sơ đồ tuần tự

File sơ đồ tuần tự Mermaid cho các luồng chính của module M5: tổng quan SC-1, báo cáo kỳ SC-9, sức khỏe dòng tiền SC-10, lịch tiền về SC-11. Sơ đồ có nhánh `alt` cho lỗi quyền hoặc AI không phản hồi.

Participant chung: Người dùng, Giao diện, Backend, Bộ luật, AI, Dữ liệu, Hệ thống giả lập.

## 1. SC-1. Tổng quan cửa hàng (UC-02)

```mermaid
sequenceDiagram
    actor U as Người dùng
    participant UI as Giao diện
    participant BE as Backend
    participant Rules as Bộ luật
    participant DB as Dữ liệu
    U->>UI: Mở SC-1
    UI->>BE: GET /api/merchants/{merchant_id}/dashboard?as_of=02/12/2026
    BE->>Rules: Kiểm Q1 và phạm vi cửa hàng từ phiên
    alt Thiếu Q1 hoặc ngoài phạm vi
        BE-->>UI: 403 error.insufficient_permission
        UI-->>U: Thông báo không đủ quyền
    else Đủ quyền
        Rules->>DB: Đọc kết quả đối soát M2 tại ngày đánh giá P-01
        DB-->>Rules: Chỉ số, ngoại lệ, hồ sơ, số tiền ròng
        Rules->>Rules: Tính 6 chỉ số, bản đồ tiền, danh sách việc theo QT
        alt Tổng bên giữ lệch đang về cộng quá hạn
            BE-->>UI: 422 validation.money_map_mismatch
            UI-->>U: Chặn hiển thị, thông báo lệch và nút tải lại
        else Khớp
            BE-->>UI: 200 dashboard + money_map + tasks
            UI-->>U: Hiển thị số liệu, bộ lọc, nhãn Mô phỏng nếu có
        end
    end
```

## 2. SC-9. Báo cáo đối soát theo kỳ (UC-13)

```mermaid
sequenceDiagram
    actor U as Người dùng
    participant UI as Giao diện
    participant BE as Backend
    participant Rules as Bộ luật
    participant DB as Dữ liệu
    participant AI as AI
    U->>UI: Chọn kỳ, mở SC-9
    UI->>BE: GET /api/merchants/{merchant_id}/reports?from=01/12/2026&to=02/12/2026
    BE->>Rules: Kiểm Q1, kiểm kỳ
    alt Thiếu Q1 hoặc kỳ sai
        BE-->>UI: 403 hoặc 400
        UI-->>U: Thông báo lỗi
    else Hợp lệ
        Rules->>DB: Đọc kết quả đối soát, hồ sơ, trạng thái duyệt của kỳ
        DB-->>Rules: Tổng quan, vấn đề còn tồn, việc đã xử lý
        Rules->>Rules: Kiểm tổng báo cáo khớp màn tổng quan cùng kỳ
        BE-->>UI: 200 report
        UI-->>U: Hiển thị ba khối số liệu
        UI->>BE: POST /api/merchants/{merchant_id}/summaries (type=report, period)
        BE->>Rules: Gửi chỉ số đã tính và dữ liệu đã che
        Rules->>AI: Yêu cầu tóm tắt 3 ý
        alt AI không phản hồi
            AI--xBE: Quá hạn xử lý
            BE-->>UI: 503 ai.timeout
            UI-->>U: Báo cáo vẫn đủ số liệu, thiếu phần tóm tắt
        else AI phản hồi
            AI-->>Rules: Tóm tắt 3 ý
            alt Đầu ra lệch số, ngày hoặc mã
                Rules-->>BE: Chặn tóm tắt, ghi nhật ký
                BE-->>UI: 422 ai.output_mismatch
                UI-->>U: Giữ số liệu luật, báo tóm tắt bị chặn
            else Khớp
                Rules-->>BE: Tóm tắt hợp lệ, lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật
                BE-->>UI: 200 ai_summary
                UI-->>U: Hiển thị tóm tắt 3 ý
            end
        end
    end
```

## 3. SC-10. Sức khỏe dòng tiền (UC-12, P1)

```mermaid
sequenceDiagram
    actor U as Người dùng
    participant UI as Giao diện
    participant BE as Backend
    participant Rules as Bộ luật
    participant DB as Dữ liệu
    participant AI as AI
    actor RM as Người Q5 hoặc RM
    U->>UI: Mở SC-10
    UI->>BE: GET /api/merchants/{merchant_id}/cashflow-health
    BE->>Rules: Kiểm Q1 hoặc RM đang bật đồng ý
    alt Không đủ quyền hoặc RM chưa đồng ý
        BE-->>UI: 403
        UI-->>U: Thông báo không đủ quyền
    else Hợp lệ
        Rules->>DB: Đọc dữ liệu M2 và tham số P-10
        DB-->>Rules: Số thực thu, phải nhận, thu thừa, sai lệch, cấu trúc kênh
        Rules->>Rules: Tính CS1 đến CS5, xếp hạng theo P-10 kèm lý do
        BE-->>UI: 200 health
        UI-->>U: Hiển thị CS1 đến CS5, nhóm thiếu dữ liệu ghi Chưa đủ dữ liệu
        UI->>BE: POST /api/merchants/{merchant_id}/summaries (type=cashflow_health)
        BE->>Rules: Chỉ số đã tính, dữ liệu đã che
        Rules->>AI: Yêu cầu tóm tắt 3 ý
        alt AI không phản hồi
            BE-->>UI: 503 ai.timeout
            UI-->>U: Chỉ số và xếp hạng vẫn hiện, tóm tắt báo không có
        else AI phản hồi và luật kiểm khớp
            BE-->>UI: 200 ai_summary
            UI-->>U: Hiển thị tóm tắt 3 ý
        end
        RM->>UI: Người Q5 xem trước và gửi tại SC-6
        UI->>BE: Gửi mô phỏng khi đồng ý chia sẻ đang bật (F-14)
        BE-->>RM: Kết quả gửi mô phỏng
    end
```

## 4. SC-11. Lịch tiền về (UC-03, P1)

```mermaid
sequenceDiagram
    actor U as Người dùng
    participant UI as Giao diện
    participant BE as Backend
    participant Rules as Bộ luật
    participant DB as Dữ liệu
    actor HS as Hệ thống giả lập
    U->>UI: Mở SC-11, chọn ngày hoặc tuần
    UI->>BE: GET /api/merchants/{merchant_id}/payout-calendar?from=01/12/2026&to=07/12/2026
    BE->>Rules: Kiểm Q1, phạm vi cửa hàng, dải ngày
    alt Thiếu Q1 hoặc dải ngày sai
        BE-->>UI: 403 hoặc 400
        UI-->>U: Thông báo lỗi
    else Hợp lệ
        Rules->>DB: Đọc kết quả F-02a, dòng tiền đã về
        DB-->>Rules: Số tiền ròng, ngày dự kiến, cờ đã có dòng tiền
        Rules->>HS: Đối chiếu dòng tiền về đã ghi nhận
        HS-->>Rules: Danh sách dòng tiền đã về
        Rules->>Rules: Gom theo ngày hoặc tuần, tách quá hạn, loại đơn đã có dòng tiền
        BE-->>UI: 200 calendar + overdue
        UI-->>U: Hiển thị lịch và nhóm quá hạn tách riêng
    end
```
