# M6. Kênh thu và VPBank – 05. Sơ đồ tuần tự

Tài liệu mô tả trình tự xử lý cho ba luồng chính của module M6: xem khuyến nghị kênh và tư vấn VPBank (UC-10, SC-5), gửi bản tóm tắt mô phỏng (UC-12, SC-6) và RM xem cửa hàng ở chế độ chỉ xem (UC-RM-01). Sơ đồ gồm nhánh thay thế cho lỗi quyền và AI không phản hồi.

## 1. Xem khuyến nghị kênh, phương án VPBank và tư vấn AI L3 (UC-10, SC-5)

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant AI as AI
    participant D as Dữ liệu

    U->>G: Mở SC-5
    G->>B: GET /api/merchants/{merchant_id}/channel-recommendations
    B->>B: Lấy phạm vi cửa hàng từ phiên, kiểm quyền Q1
    alt Thiếu Q1 hoặc ngoài phạm vi cửa hàng
        B-->>G: 403 FORBIDDEN
        G-->>U: Hiển thị lỗi, không có dữ liệu
    else Hợp lệ
        B->>D: Đọc dữ liệu kênh, phí, SLA, tỷ lệ khớp, tiền rủi ro, tuổi nợ
        D-->>B: Dữ liệu kèm bằng chứng từng tiêu chí
        B->>L: Chấm bảy tiêu chí theo P-13
        L-->>B: Điểm, tiêu chí "chưa đủ bằng chứng", kết luận
        B->>L: Kiểm điều kiện phương án VPBank, ghép dịch vụ, lấy phí P-11
        alt Dòng tiền COD
            L-->>B: Gợi ý thu trước MerchantQR hoặc EcomPay cho đơn kênh web
        else Dòng tiền sàn
            L-->>B: Ghi "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp"
        else Đủ điều kiện dịch vụ VPBank
            L-->>B: Dịch vụ gần nhất, so với lựa chọn hàng đầu, trạng thái phí
        else Không đủ điều kiện hoặc hành động cấp đơn
            L-->>B: Không hiện phương án VPBank
        end
        B-->>G: Trả kết quả chấm và phương án
        G-->>U: Hiển thị điểm, kết luận, phương án
        opt Người dùng hỏi AI L3
            G->>B: POST /api/orders/{order_id}/vpbank-suggestion
            B->>AI: Gửi kết quả chấm và tài liệu VPBank còn hiệu lực
            alt AI phản hồi
                AI-->>B: Câu trả lời kèm nguồn trích dẫn
                B->>L: Kiểm lại số tiền, ngày, mã trong đầu ra
                alt Khớp kết quả bộ luật
                    L-->>B: Hợp lệ
                    B-->>G: 200 kèm câu trả lời và nguồn
                    G-->>U: Hiển thị tư vấn kèm nguồn và ngày hiệu lực
                else Lệch kết quả bộ luật
                    L-->>B: Chặn nội dung AI
                    B-->>G: 200 với trạng thái BLOCKED
                    G-->>U: Hiển thị số liệu luật, ẩn nội dung AI
                end
            else AI không phản hồi
                AI-->>B: Quá thời gian
                B-->>G: 503 AI_UNAVAILABLE
                G-->>U: Hiển thị số liệu và kết luận của luật
            end
        end
        B->>D: Lưu kết quả theo cửa hàng, kỳ, phiên bản dữ liệu và luật
    end
```

## 2. Xem trước và gửi bản tóm tắt cho VPBank (UC-12, SC-6)

```mermaid
sequenceDiagram
    participant U1 as Người dùng Q1
    participant U5 as Người dùng Q5
    participant G as Giao diện
    participant B as Backend
    participant L as Bộ luật
    participant AI as AI
    participant D as Dữ liệu
    participant S as Hệ thống giả lập

    U1->>G: Mở xem trước bản tóm tắt tại SC-6
    G->>B: GET /api/merchants/{merchant_id}/vpbank-summary/preview
    B->>D: Đọc CS1–CS5, xếp hạng từ M5 và khuyến nghị từ M6
    D-->>B: Chỉ số đã tính
    B->>AI: Gọi tóm tắt L2 từ chỉ số đã che
    alt AI L2 phản hồi
        AI-->>B: Tóm tắt ba ý
        B->>L: Kiểm nội dung và số liệu tóm tắt
        L-->>B: Hợp lệ
    else AI L2 không phản hồi
        AI-->>B: Quá thời gian
        B->>L: Dựng bản tóm tắt từ chỉ số luật
        L-->>B: Bản tóm tắt không có đoạn AI
    end
    B-->>G: Bản tóm tắt gồm mã cửa hàng, kỳ, số tiền, CS1–CS5, xếp hạng, tóm tắt AI
    G-->>U1: Hiển thị xem trước
    U5->>G: Bấm gửi
    G->>B: POST /api/merchants/{merchant_id}/vpbank-summary/send
    B->>B: Kiểm quyền Q5
    alt Không có Q5
        B-->>G: 403 FORBIDDEN
        G-->>U5: Thông báo không đủ quyền
    else Có Q5
        B->>D: Kiểm đồng ý mục đích "chia sẻ với VPBank"
        D-->>B: Trạng thái đồng ý
        alt Đồng ý đang tắt
            B->>D: Ghi nhật ký lần bị chặn
            B-->>G: 409 CONSENT_NOT_ACTIVE
            G-->>U5: Thông báo cần bật đồng ý trước khi gửi
        else Đồng ý đang bật
            B->>L: Kiểm danh sách nội dung có và không có
            L-->>B: Hợp lệ
            B->>S: Gửi bản tóm tắt mô phỏng
            S-->>B: Xác nhận đã nhận mô phỏng
            B->>D: Ghi nhật ký kiểm toán
            B-->>G: 200 kèm kết quả gửi
            G-->>U5: Hiển thị đã gửi mô phỏng
        end
    end
```

## 3. RM xem cửa hàng ở chế độ chỉ xem (UC-RM-01)

```mermaid
sequenceDiagram
    participant U as Người dùng RM
    participant G as Giao diện
    participant B as Backend
    participant D as Dữ liệu

    U->>G: Mở SC-0
    G->>B: Gọi danh sách cửa hàng được phân công
    B->>D: Lọc cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank"
    D-->>B: Danh sách cửa hàng hợp lệ
    B-->>G: Trả danh sách
    G-->>U: Hiển thị danh sách chọn cửa hàng
    U->>G: Chọn cửa hàng A, mở SC-5
    G->>B: GET /api/merchants/{merchant_id}/channel-recommendations
    B->>D: Kiểm phân công và trạng thái đồng ý của A
    alt A không được phân công hoặc đã thu hồi đồng ý
        B-->>G: 403 RM_SCOPE_DENIED
        G-->>U: Thông báo ngoài phạm vi, quay lại SC-0
    else A hợp lệ
        D-->>B: Dữ liệu của A
        B-->>G: Kết quả chấm kênh và phương án ở chế độ chỉ xem
        G-->>U: Hiển thị SC-5 không có nút ghi, không có dữ liệu người mua
        U->>G: Thử thao tác ghi
        G->>B: Gọi API ghi
        B->>D: Ghi nhật ký lần bị chặn quyền
        B-->>G: 403 FORBIDDEN
        G-->>U: Ẩn thao tác, hiển thị thông báo chỉ xem
    end
```

Ghi chú chung cho cả ba sơ đồ: Backend lấy phạm vi cửa hàng và danh tính tài khoản từ phiên; không nhận `merchant_id` từ client cho API ghi (mục 13 tài liệu quy ước). Mọi lần bị chặn quyền và mọi lần gửi bản tóm tắt đều ghi nhật ký kiểm toán (BR-22, BR-33).
