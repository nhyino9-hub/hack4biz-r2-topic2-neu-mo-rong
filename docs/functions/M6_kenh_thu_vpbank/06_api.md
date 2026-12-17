# M6. Kênh thu và VPBank – 06. Đặc tả API

Tài liệu mô tả endpoint của module M6 theo mục 13 tài liệu quy ước: REST, JSON, tiền là số nguyên VND, ngày theo ISO 8601 giờ Việt Nam, tiền tố `/api/v1`. Phạm vi cửa hàng lấy từ phiên đăng nhập; API ghi không nhận `merchant_id` từ client.

## 1. Tổng hợp endpoint

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/channels/recommendations` | Q1; RM chỉ xem theo phạm vi | Khuyến nghị kênh và kết luận giữ, đổi, thêm, bỏ |
| GET | `/api/v1/channels/{channel_id}/criteria` | Q1; RM chỉ xem theo phạm vi | Chi tiết bảy tiêu chí và bằng chứng của một kênh |
| GET | `/api/v1/vpbank-alternatives` | Q1; RM chỉ xem theo phạm vi | Phương án VPBank theo dòng tiền và điều kiện hiển thị |
| POST | `/api/v1/ai/vpbank-advice` | Q1; RM chỉ xem theo phạm vi | Tư vấn AI L3 bằng RAG có trích nguồn |
| GET | `/api/v1/vpbank-summary/preview` | Q1 | Xem trước bản tóm tắt gửi VPBank (F-14) |
| POST | `/api/v1/vpbank-summary/send` | Q5 | Gửi mô phỏng bản tóm tắt cho VPBank (F-14) |

## 2. GET /api/v1/channels/recommendations

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/channels/recommendations` | Q1; RM chỉ xem với cửa hàng được phân công và đang bật đồng ý "chia sẻ với VPBank" | Lấy khuyến nghị kênh theo cửa hàng, kỳ và ngày đánh giá |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `period` | query | chuỗi `YYYY-MM` | Có | Kỳ chấm kênh |
| `assessment_date` | query | ISO 8601 | Không | Ngày đánh giá; mặc định P-01 (ngày 2026-12-02) |
| `channel_id` | query | chuỗi | Không | Lọc một kênh |

**Ví dụ trả về**

Điểm số để `null` vì BRD v1.1 không công bố điểm của hai cửa hàng; giá trị do bộ luật tính trên dữ liệu cửa hàng.

```json
{
  "merchant_id": "MCH-018",
  "period": "2026-12",
  "assessment_date": "2026-12-02",
  "mode": "STANDARD",
  "data_version": "2026-12-02",
  "rules_version": "m6-brd-1.1",
  "channels": [
    {
      "channel_id": "CH-MCH018-QR",
      "channel_name": "Quầy QR chuyển khoản/VietQR",
      "flow_type": "COUNTER",
      "is_current": true,
      "conclusion": "KEEP",
      "conclusion_label": "Giữ",
      "score": null,
      "criteria": [
        {
          "code": "FEE_VS_CONTRACT",
          "name": "Phí so với hợp đồng",
          "weight": 15,
          "measure": "Phí, hoa hồng, khấu trừ thực tế so với hợp đồng",
          "score": null,
          "evidence_status": "OK",
          "evidence_ref": "EV-CH018-FEE-01"
        },
        {
          "code": "FEE_EFFECTIVE",
          "name": "Phí hiệu dụng tuyệt đối",
          "weight": 15,
          "measure": "Tổng phí gồm phần cố định ÷ giá trị khách trả",
          "score": null,
          "evidence_status": "OK",
          "evidence_ref": "EV-CH018-FEE-02"
        },
        {
          "code": "SETTLEMENT_SPEED",
          "name": "Tốc độ tiền về",
          "weight": 20,
          "score": null,
          "evidence_status": "NO_EVIDENCE",
          "reason": "chưa đủ bằng chứng"
        }
      ],
      "excluded_criteria": ["SETTLEMENT_SPEED"]
    },
    {
      "channel_id": "CH-ECOM-PAY",
      "channel_name": "EcomPay",
      "flow_type": "WEB_GATEWAY",
      "is_current": false,
      "conclusion": "KEEP",
      "conclusion_label": "Giữ",
      "score": null,
      "fee_example": {
        "amount_vnd": 1000000,
        "fee_vnd": 8500,
        "fee_rule": "0,7% + 1.500đ/giao dịch",
        "effective_date": "2026-08-01",
        "vat_included": false,
        "source": "P-11; S-20"
      },
      "excluded_criteria": [
        {
          "code": "SETTLEMENT_SPEED",
          "name": "Tốc độ tiền về",
          "reason": "Thời gian tiền về EcomPay chưa công bố; Cần VPBank xác nhận"
        }
      ]
    }
  ],
  "vpbank_plan_eligible": true,
  "stored_key": {
    "merchant_id": "MCH-018",
    "period": "2026-12",
    "data_version": "2026-12-02",
    "rules_version": "m6-brd-1.1"
  }
}
```

**Mã lỗi**

| HTTP | Mã | Nguyên nhân |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `period` hoặc `assessment_date` sai định dạng |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 403 | `CROSS_TENANT_DENIED` | RM không được phân công cửa hàng |
| 403 | `CONSENT_REQUIRED` | RM mở cửa hàng đã thu hồi đồng ý mục đích "chia sẻ với VPBank" |
| 404 | `NOT_FOUND` | Kỳ không có dữ liệu kênh; dùng khi gọi theo kênh cụ thể; gọi danh sách thì trả 200 với `channels` rỗng |

## 3. GET /api/v1/channels/{channel_id}/criteria

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/channels/{channel_id}/criteria` | Q1; RM chỉ xem theo phạm vi | Chi tiết bảy tiêu chí, trọng số, bằng chứng và tiêu chí bị loại |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `channel_id` | path | chuỗi | Có | Mã kênh trong cửa hàng |
| `period` | query | chuỗi `YYYY-MM` | Có | Kỳ chấm |
| `assessment_date` | query | ISO 8601 | Không | Ngày đánh giá; mặc định P-01 |

**Ví dụ trả về**

```json
{
  "channel_id": "CH-ECOM-PAY",
  "channel_name": "EcomPay",
  "merchant_id": "MCH-018",
  "period": "2026-12",
  "criteria": [
    {
      "code": "FEE_VS_CONTRACT",
      "name": "Phí so với hợp đồng",
      "weight": 15,
      "evidence_status": "NO_EVIDENCE",
      "reason": "chưa đủ bằng chứng"
    },
    {
      "code": "FEE_EFFECTIVE",
      "name": "Phí hiệu dụng tuyệt đối",
      "weight": 15,
      "measure": "Tổng phí gồm phần cố định ÷ giá trị khách trả",
      "evidence_status": "OK",
      "evidence_ref": "P-11: 0,7% + 1.500đ/giao dịch; ví dụ đơn 1.000.000đ = 8.500đ"
    },
    {
      "code": "SETTLEMENT_SPEED",
      "name": "Tốc độ tiền về",
      "weight": 20,
      "measure": "Số ngày làm việc từ giao dịch đến khi tiền về, so với SLA",
      "evidence_status": "NO_EVIDENCE",
      "reason": "Thời gian tiền về chưa công bố; Cần VPBank xác nhận"
    },
    {
      "code": "MATCH_RATE",
      "name": "Tỷ lệ khớp",
      "weight": 20,
      "evidence_status": "NO_EVIDENCE",
      "reason": "chưa đủ bằng chứng"
    },
    {
      "code": "OPEN_EXPOSURE",
      "name": "Tiền đang rủi ro",
      "weight": 15,
      "evidence_status": "NO_EVIDENCE",
      "reason": "chưa đủ bằng chứng"
    },
    {
      "code": "AGEING",
      "name": "Tuổi nợ",
      "weight": 5,
      "evidence_status": "NO_EVIDENCE",
      "reason": "chưa đủ bằng chứng"
    },
    {
      "code": "THIRD_PARTY_CONCENTRATION",
      "name": "Mức phụ thuộc bên thứ ba",
      "weight": 10,
      "evidence_status": "NO_EVIDENCE",
      "reason": "chưa đủ bằng chứng"
    }
  ],
  "excluded_criteria": [
    "FEE_VS_CONTRACT",
    "SETTLEMENT_SPEED",
    "MATCH_RATE",
    "OPEN_EXPOSURE",
    "AGEING",
    "THIRD_PARTY_CONCENTRATION"
  ]
}
```

**Mã lỗi**

| HTTP | Mã | Nguyên nhân |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Kỳ hoặc ngày đánh giá sai định dạng |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 403 | `CROSS_TENANT_DENIED` | RM không được phân công hoặc kênh ngoài phạm vi cửa hàng của phiên |
| 403 | `CONSENT_REQUIRED` | RM mở cửa hàng đã thu hồi đồng ý mục đích "chia sẻ với VPBank" |
| 404 | `NOT_FOUND` | Kênh không thuộc cửa hàng của phiên |

## 4. GET /api/v1/vpbank-alternatives

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/vpbank-alternatives` | Q1; RM chỉ xem theo phạm vi | Lấy phương án VPBank theo dòng tiền, điều kiện hiển thị và câu ghi bắt buộc |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `period` | query | chuỗi `YYYY-MM` | Có | Kỳ chấm |
| `flow_type` | query | enum | Không | `COD`, `MARKETPLACE`, `WEB_GATEWAY`, `BANK_TRANSFER`, `COUNTER`, `LOAN` |
| `channel_id` | query | chuỗi | Không | Kênh đang xét |
| `action_type` | query | enum | Không | `CLAIM`, `REFUND`, `LEDGER_ADJUST` (hành động cấp đơn) |

**Ví dụ trả về – MCH-018, cổng web và COD**

```json
{
  "merchant_id": "MCH-018",
  "period": "2026-12",
  "shown": true,
  "flow_type": "WEB_GATEWAY",
  "service": {
    "code": "ECOM_PAY",
    "name": "EcomPay",
    "fee_lines": [
      {
        "label": "Thanh toán trực tuyến thẻ nội địa",
        "rate": "0,7% + 1.500đ/giao dịch"
      },
      {
        "label": "Thẻ quốc tế phát hành trong nước",
        "rate": "1,4–2,2%"
      },
      {
        "label": "Thẻ quốc tế phát hành ở nước ngoài",
        "rate": "3,5–3,8%"
      }
    ],
    "effective_date": "2026-08-01",
    "vat_included": false,
    "source": "S-20",
    "unpublished": ["Phí ví", "Thời gian tiền về"]
  },
  "comparison": {
    "top_choice": "Cổng web hiện tại OnePay",
    "contract_note": "Hợp đồng giả lập OnePay: 1,76%",
    "example": {
      "amount_vnd": 1000000,
      "vpbank_fee_vnd": 8500,
      "top_choice_fee_vnd": 17600
    },
    "better_reason": "Tiền về tài khoản VPBank thì đọc sao kê trực tiếp và tự khớp đơn"
  },
  "rules": {
    "fee_unpublished_text": "Cần VPBank xác nhận",
    "excluded_criteria": [
      "Tốc độ tiền về do thời gian tiền về EcomPay chưa công bố"
    ],
    "honest_ranking": "Dịch vụ VPBank đứng đầu cần cùng mức bằng chứng như dịch vụ khác"
  },
  "cod_guidance": {
    "shown": true,
    "text": "Gợi ý thu trước qua MerchantQR hoặc EcomPay cho đơn kênh web để giảm tỷ trọng COD",
    "order_action_note": "Khiếu nại cấp đơn: ngân hàng chỉ hỗ trợ bằng chứng"
  }
}
```

**Ví dụ trả về – MCH-011, dòng tiền sàn**

```json
{
  "merchant_id": "MCH-011",
  "period": "2026-12",
  "shown": true,
  "flow_type": "MARKETPLACE",
  "service": null,
  "text": "sàn tự thu tiền, VPBank không có dịch vụ thay thế trực tiếp",
  "note": "Doanh thu thu qua kênh khác của cửa hàng vẫn xét EcomPay, MerchantQR, POS"
}
```

**Mã lỗi**

| HTTP | Mã | Nguyên nhân |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `flow_type` hoặc `action_type` không hợp lệ |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 403 | `CROSS_TENANT_DENIED` | RM không được phân công hoặc cửa hàng ngoài phạm vi phiên |
| 403 | `CONSENT_REQUIRED` | RM mở cửa hàng đã thu hồi đồng ý mục đích "chia sẻ với VPBank" |
| 422 | `BUSINESS_RULE_VIOLATION` | Thiếu biểu phí P-11 hoặc tham số P-13 trong C6 |

## 5. POST /api/v1/ai/vpbank-advice

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/ai/vpbank-advice` | Q1; RM chỉ xem theo phạm vi | Gọi AI luồng L3 tư vấn phương án VPBank bằng RAG có trích nguồn; AI không có quyền ghi |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `period` | body | chuỗi `YYYY-MM` | Có | Kỳ chấm |
| `channel_id` | body | chuỗi | Không | Kênh đang xét; rỗng thì dùng kết quả chấm của cửa hàng |
| `question` | body | chuỗi | Có | Câu hỏi của người dùng về dịch vụ, phí, điều kiện VPBank |

**Ví dụ trả về**

```json
{
  "advice_id": "ADV-M6-0001",
  "merchant_id": "MCH-018",
  "period": "2026-12",
  "status": "OK",
  "answer": "Với thanh toán trực tuyến thẻ nội địa, EcomPay có phí 0,7% + 1.500đ/giao dịch, chưa VAT, theo biểu phí VPBank hiệu lực 01/08/2026. Trên đơn 1.000.000đ, phí là 8.500đ. Thời gian tiền về của EcomPay chưa công bố: Cần VPBank xác nhận.",
  "citations": [
    {
      "doc_id": "VPB-FEE-2026-08",
      "title": "Biểu phí VPBank hiệu lực 01/08/2026",
      "effective_date": "2026-08-01",
      "source": "S-20"
    }
  ],
  "fee_source": "P-11",
  "rule_check": {
    "passed": true,
    "fields_checked": ["amount", "date", "code"]
  },
  "model_config_version": "backend-config",
  "data_version": "2026-12-02",
  "rules_version": "m6-brd-1.1"
}
```

Ví dụ câu hỏi không có tài liệu nguồn:

```json
{
  "advice_id": "ADV-M6-0002",
  "merchant_id": "MCH-018",
  "status": "NO_SOURCE",
  "answer": "chưa có thông tin",
  "citations": [],
  "rule_check": {
    "passed": true,
    "fields_checked": []
  }
}
```

Ví dụ đầu ra bị chặn do lệch số liệu bộ luật:

```json
{
  "advice_id": "ADV-M6-0003",
  "merchant_id": "MCH-018",
  "status": "BLOCKED",
  "answer": null,
  "citations": [],
  "rule_check": {
    "passed": false,
    "fields_checked": ["amount", "date", "code"],
    "reason": "Số tiền trong đầu ra AI lệch kết quả bộ luật"
  }
}
```

**Mã lỗi**

| HTTP | Mã | Nguyên nhân |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu `question` hoặc `period` sai định dạng |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 403 | `CROSS_TENANT_DENIED` | RM không được phân công hoặc cửa hàng ngoài phạm vi phiên |
| 403 | `CONSENT_REQUIRED` | RM mở cửa hàng đã thu hồi đồng ý mục đích "chia sẻ với VPBank" |
| 404 | `NOT_FOUND` | Kỳ không có dữ liệu kênh |
| 422 | `BUSINESS_RULE_VIOLATION` | Đầu ra AI chứa số tiền, ngày, mã lệch kết quả bộ luật; nội dung AI bị chặn |
| 503 | `AI_UNAVAILABLE` | AI không phản hồi hoặc quá thời gian; giao diện dùng số liệu bộ luật |

## 6. GET /api/v1/vpbank-summary/preview

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/vpbank-summary/preview` | Q1 | Xem trước bản tóm tắt F-14; nêu danh sách trường có và không có; cho biết có thể gửi hay không |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `period` | query | chuỗi `YYYY-MM` | Có | Kỳ của bản tóm tắt |

**Ví dụ trả về**

```json
{
  "merchant_id": "MCH-018",
  "merchant_code": "MCH-018",
  "period": "2026-12",
  "amount": {
    "value_vnd": null,
    "status": "Cần xác nhận: tập trường số tiền trong bản tóm tắt (BA)"
  },
  "cs": {
    "cs1": null,
    "cs2": null,
    "cs3": null,
    "cs4": null,
    "cs5": null,
    "status": "Giá trị do M5 cung cấp theo cửa hàng và kỳ"
  },
  "ranking": [
    {
      "channel_name": "Quầy QR chuyển khoản/VietQR",
      "conclusion": "KEEP",
      "reason": "Kênh hiện tại giữ theo điều kiện ưu tiên phí hợp đồng"
    }
  ],
  "ai_summary": {
    "issue": "Còn khoản cần thu của ORD-00047",
    "why": "Đã về 300.000đ trên 418.460đ, còn thiếu 118.460đ",
    "next_action": "Theo dõi khoản còn thiếu đến khi đóng hồ sơ"
  },
  "included_fields": [
    "mã cửa hàng",
    "kỳ",
    "số tiền",
    "CS1–CS5",
    "xếp hạng kèm lý do",
    "tóm tắt AI"
  ],
  "excluded_fields": [
    "dữ liệu cá nhân người mua",
    "giao dịch chi tiết",
    "điểm tín dụng",
    "đề xuất số tiền vay"
  ],
  "consent": {
    "purpose": "chia sẻ với VPBank",
    "active": true
  },
  "can_send": true,
  "required_send_permission": "Q5"
}
```

**Mã lỗi**

| HTTP | Mã | Nguyên nhân |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Kỳ sai định dạng |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1; `details.required = "Q1"` |
| 404 | `NOT_FOUND` | Kỳ không có dữ liệu |

## 7. POST /api/v1/vpbank-summary/send

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/vpbank-summary/send` | Q5 | Gửi mô phỏng bản tóm tắt cho VPBank khi đồng ý mục đích "chia sẻ với VPBank" đang bật; ghi nhật ký |

**Tham số vào**

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `period` | body | chuỗi `YYYY-MM` | Có | Kỳ của bản tóm tắt |
| `preview_token` | body | chuỗi | Có | Mã xác nhận bản xem trước đã kiểm nội dung |

**Ví dụ trả về**

```json
{
  "summary_id": "SUM-M6-0001",
  "merchant_id": "MCH-018",
  "period": "2026-12",
  "status": "SIMULATED_SENT",
  "sent_at": "2026-12-02",
  "sent_by": {
    "account_id": "ACC-DEMO-Q5",
    "permission": "Q5"
  },
  "destination": "VPBank giả lập",
  "consent": {
    "purpose": "chia sẻ với VPBank",
    "active": true
  },
  "audit_log_id": "LOG-M6-0001"
}
```

**Mã lỗi**

| HTTP | Mã | Nguyên nhân |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu `period` hoặc `preview_token` |
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q5; `details.required = "Q5"` |
| 403 | `CONSENT_REQUIRED` | Đồng ý mục đích "chia sẻ với VPBank" đang tắt |
| 409 | `INVALID_STATE` | Thao tác gửi khi thanh trên chung đang ở chế độ mô phỏng |
| 422 | `BUSINESS_RULE_VIOLATION` | Bản tóm tắt chứa trường ngoài danh sách cho phép hoặc thiếu trường bắt buộc |

Cần đối chiếu với Backend trước khi nộp.
