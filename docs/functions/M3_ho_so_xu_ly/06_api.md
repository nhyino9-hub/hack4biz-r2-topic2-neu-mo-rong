# M3. Hồ sơ xử lý – 06. Đặc tả API

Tài liệu đặc tả các endpoint module M3 theo quy ước mục 13 của `docs/shared/00_quy_uoc_va_danh_muc.md`: REST, JSON, tiền là số nguyên VND, ngày theo ISO 8601 giờ Việt Nam, tiền tố `/api/v1`. Phạm vi cửa hàng lấy từ phiên đăng nhập; API ghi không nhận `merchant_id` từ client; mọi API ghi kiểm quyền và ghi nhật ký kiểm toán.

## 1. Quy ước chung

| Hạng mục | Quy định |
|---|---|
| Định dạng lỗi | `{"error": {"code": "...", "message": "...", "details": {}}}` |
| Xác thực | Phiên đăng nhập; thiếu phiên trả 401 `UNAUTHENTICATED` |
| Phân quyền | Kiểm Q1–Q5 và vai trò theo C2; thiếu quyền trả 403 `PERMISSION_DENIED`; lần bị chặn ghi nhật ký |
| Phạm vi | Hồ sơ thuộc cửa hàng trong phiên; khác cửa hàng trả 403 `CROSS_TENANT_DENIED`; không tồn tại trả 404 `NOT_FOUND` |
| Tài khoản dịch vụ AI | Chỉ gọi được API đọc dữ liệu đã che; gọi API ghi trả 403 `HARD_RULE_VIOLATION` với `details.rule = 1` |
| Mã trạng thái | `PHAT_HIEN`, `CHO_DUYET`, `DA_DUYET`, `DA_GUI`, `DANG_THEO_DOI`, `CHO_XAC_NHAN_DONG`, `DA_DONG` |
| `case_id` | Cần xác nhận: định dạng mã hồ sơ do Backend sinh; ví dụ trong tài liệu dùng `CASE-ORD-00047` gắn với ORD-00047 (nhóm Backend) |

## 2. Danh sách endpoint

| # | Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|---|
| 1 | GET | `/api/v1/cases/{case_id}` | Q1 | Chi tiết hồ sơ cho SC-3 (phần hồ sơ; đơn và khối tiền đọc từ GET /api/v1/orders/{order_id}, M2) |
| 2 | GET | `/api/v1/cases/{case_id}/documents` | Q1 | Danh sách chứng từ khi đóng theo C4 và trạng thái |
| 3 | POST | `/api/v1/ai/explain-draft` | Q1 (giải thích), Q2 (soạn nháp) | Gọi AI luồng L1: giải thích và soạn nháp từ kết quả luật |
| 4 | PUT | `/api/v1/cases/{case_id}/draft` | Q2 | Lưu nháp; luật kiểm lại; hệ thống tra ma trận và chuyển "Chờ duyệt" nếu hợp lệ |
| 5 | POST | `/api/v1/cases/{case_id}/carrier-response` | Q2 | Ghi nhận "Hãng đã phản hồi" |
| 6 | POST | `/api/v1/cases/{case_id}/close` | Q4 | Xác nhận đóng hồ sơ |

Duyệt, từ chối và gửi thuộc module M4 (`/api/v1/approvals`), không thuộc danh sách endpoint M3. Xác nhận "chờ" với khoản IN_TRANSIT thuộc module M2: `POST /api/v1/orders/{order_id}/hold-confirmation` (UC-06); thao tác trên SC-3, không mở hồ sơ, không thuộc danh sách endpoint M3.

## 3. GET /api/v1/cases/{case_id}

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/cases/{case_id}` | Q1 | Đọc phần hồ sơ của SC-3: trạng thái, cấp duyệt, nhóm việc, vai trò phụ trách, hành động, nháp, phản hồi hãng, chứng từ. Đơn, khối tiền, nguyên nhân, dòng gốc, công thức, bằng chứng đọc từ GET /api/v1/orders/{order_id} (M2); SC-3 ghép hai nguồn theo `order_id` |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | Có | Mã hồ sơ; phạm vi cửa hàng lấy từ phiên |
| Query | `ngay_danh_gia` | ngày ISO | Không | Mặc định P-01: 02/12/2026; mốc mô phỏng T3: 04/12/2026 (F-12, P1) |

**Ví dụ trả về — ORD-00047 / MCH-018, kịch bản sao kê 300.000đ**

```json
{
  "case_id": "CASE-ORD-00047",
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "trang_thai": "DANG_THEO_DOI",
  "cap_cho_duyet": null,
  "so_cap": 1,
  "duong_duyet": [
    {"cap": 1, "vai_tro": "Quản lý"}
  ],
  "nhom_viec": "carrier_ops",
  "vai_tro_phu_trach": "Kế toán",
  "hanh_dong": "Đối soát vận đơn, yêu cầu bảng kê nộp tiền; gửi J&T",
  "ngay_danh_gia": "2026-12-02",
  "hang_da_phan_hoi": null,
  "co_quyet_dinh_xu_ly": false,
  "nhap": {
    "loai_nhap": "DOI_SOAT_VAN_DON",
    "trang_thai": "NHAP",
    "nguon_tao": "AI_L1",
    "nguoi_sua_cuoi": null
  },
  "chung_tu": {
    "cach_xu_ly": null,
    "du_dieu_kien_dong": false
  }
}
```

Ghi chú: đơn, khối tiền (số tiền ròng, ngày tiền về dự kiến 14/09/2026, hạn 15/09/2026, số đã về theo sao kê 300.000đ, còn thiếu 118.460đ), nguyên nhân COD_NOT_REMITTED, dòng gốc, công thức, bằng chứng và độ tin cậy do `GET /api/v1/orders/{order_id}` (M2) trả về; SC-3 hiển thị ghép hai nguồn (D-06). Số tiền, ngày, mã lấy từ BRD 8.4 và mục 10.8.3; `case_id`, `loai_nhap` là ví dụ minh họa — Cần xác nhận: định dạng `case_id` (nhóm Backend). Trường `con_thieu` = 118.460đ theo kịch bản 300.000đ về; số 300.000đ là dữ liệu kịch bản kiểm thử, không có trong bộ dữ liệu Ban tổ chức.

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Không có phiên đăng nhập |
| 403 | `PERMISSION_DENIED` | Tài khoản thiếu Q1; RM không được xem SC-3 (BR-26) |
| 403 | `CROSS_TENANT_DENIED` | Hồ sơ thuộc cửa hàng khác |
| 404 | `NOT_FOUND` | Hồ sơ không tồn tại |
| 400 | `VALIDATION_ERROR` | `ngay_danh_gia` sai định dạng |
| 503 | `AI_UNAVAILABLE` | Không áp dụng cho API đọc; số liệu luật luôn trả được |

## 4. GET /api/v1/cases/{case_id}/documents

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/api/v1/cases/{case_id}/documents` | Q1 | Danh sách chứng từ bắt buộc theo C4, trạng thái đã có hoặc thiếu, chứng từ còn thiếu |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | Có | Mã hồ sơ |

**Ví dụ trả về — ORD-00047, nhánh xóa nợ 118.460đ đã duyệt 2 cấp, thiếu phản hồi bên giữ tiền**

```json
{
  "case_id": "CASE-ORD-00047",
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "trang_thai": "CHO_XAC_NHAN_DONG",
  "cach_xu_ly": "XOA_NO",
  "chung_tu": [
    {
      "loai": "QUYET_DINH_DA_DUYET",
      "bat_buoc": true,
      "trang_thai": "DA_CO",
      "nguon": "M4",
      "tham_chieu": "Cần xác nhận"
    },
    {
      "loai": "PHAN_HOI_BEN_GIU_TIEN",
      "bat_buoc": true,
      "trang_thai": "THIEU",
      "nguon": "SC-3",
      "tham_chieu": null
    }
  ],
  "du_dieu_kien_dong": false,
  "chung_tu_con_thieu": ["PHAN_HOI_BEN_GIU_TIEN"]
}
```

Ghi chú: bộ mẫu C4 gồm ba trường hợp — tiền về đủ (dòng sao kê khớp, hệ thống tự gắn); xóa nợ (quyết định đã duyệt + phản hồi của bên giữ tiền); hoàn tiền cho khách (chứng từ hoàn tiền + quyết định đã duyệt). Cần xác nhận: mã tham chiếu chứng từ và quy tắc người có Q5 chỉ thêm yêu cầu C4 (nhóm sản phẩm, VPBank).

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Không có phiên đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q1 |
| 403 | `CROSS_TENANT_DENIED` | Hồ sơ thuộc cửa hàng khác |
| 404 | `NOT_FOUND` | Hồ sơ không tồn tại |

## 5. POST /api/v1/ai/explain-draft

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/ai/explain-draft` | Q1 (chế độ `explain`), Q2 (chế độ `draft`) | Gọi AI luồng L1 với kết quả luật đã che dữ liệu người mua; trả giải thích, giả thuyết xếp hạng, nháp, bằng chứng, độ tin cậy; luật kiểm lại đầu ra |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Body | `order_id` | chuỗi | Có | Mã đơn; phạm vi cửa hàng từ phiên |
| Body | `case_id` | chuỗi | Không | Mã hồ sơ nếu có; bắt buộc với chế độ `draft` |
| Body | `che_do` | chuỗi | Có | `explain` hoặc `draft` |
| Body | `ngay_danh_gia` | ngày ISO | Không | Mặc định 02/12/2026 (P-01) |

**Ví dụ đầu vào — ORD-00047**

```json
{
  "order_id": "ORD-00047",
  "case_id": "CASE-ORD-00047",
  "che_do": "draft",
  "ngay_danh_gia": "2026-12-02"
}
```

**Ví dụ trả về — ORD-00047**

```json
{
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "che_do": "draft",
  "do_tin_cay": "CAO",
  "giai_thich": "J&T đang giữ 418.460đ tiền COD sau khi trừ phí hãng 17.540đ. Ngày tiền về dự kiến 14/09/2026, quá hạn từ 16/09/2026. Sao kê ghi nhận 300.000đ, còn thiếu 118.460đ.",
  "gia_thuyet": [
    {
      "hang": 1,
      "ma_nguyen_nhan": "COD_NOT_REMITTED",
      "do_tin_cay": "CAO",
      "bang_chung": ["Vận đơn J&T COD 436.000đ", "Phí hãng 17.540đ", "Sao kê 300.000đ"]
    }
  ],
  "nhap": {
    "loai_nhap": "YEU_CAU_DOI_SOAT",
    "tieu_de": "Yêu cầu đối soát và bảng kê nộp tiền đơn ORD-00047",
    "noi_dung": "Đề nghị J&T đối soát vận đơn, cung cấp bảng kê nộp tiền cho đơn ORD-00047: COD đã thu 436.000đ, phí hãng 17.540đ, số cần đòi 418.460đ, đã về theo sao kê 300.000đ, còn thiếu 118.460đ. Mã vận đơn: Cần xác nhận. Ngày giao: Cần xác nhận.",
    "so_tien": 418460,
    "gui_cho": "J&T",
    "bang_chung": ["van_don_JT", "sao_ke_300000"],
    "trang_thai": "NHAP"
  },
  "kiem_lai": {
    "hop_le": true,
    "gia_tri_luat": {
      "so_can_doi": 418460,
      "con_thieu": 118460,
      "ngay_tien_ve_du_kien": "2026-09-14",
      "qua_han_tu": "2026-09-16"
    }
  },
  "phien_ban_luat": "Cần xác nhận",
  "phien_ban_du_lieu": "Cần xác nhận"
}
```

Ghi chú: đầu ra AI không chứa tên, số điện thoại người mua; nháp chỉ được lưu, không được gửi. Mã vận đơn và ngày giao không có trong nguồn trích — Cần xác nhận: giá trị thật trong bộ dữ liệu Ban tổ chức (nhóm dữ liệu); trường `phien_ban_luat`, `phien_ban_du_lieu` do Backend sinh (nhóm Backend).

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu `order_id`, `che_do` sai, thiếu `case_id` với chế độ `draft` |
| 401 | `UNAUTHENTICATED` | Không có phiên đăng nhập |
| 403 | `PERMISSION_DENIED` | Chế độ `explain` thiếu Q1; chế độ `draft` thiếu Q2 (`details.required`) |
| 403 | `HARD_RULE_VIOLATION` | Tài khoản dịch vụ AI gọi endpoint hoặc gọi API ghi (BR-20, luật cứng 1); `details.rule = 1` |
| 403 | `CROSS_TENANT_DENIED` | Đơn hoặc hồ sơ thuộc cửa hàng khác |
| 404 | `NOT_FOUND` | Đơn hoặc hồ sơ không tồn tại |
| 422 | `BUSINESS_RULE_VIOLATION` | Luật kiểm lại thấy số tiền, ngày hoặc mã trong đầu ra AI lệch giá trị luật; `details` chứa `gia_tri_luat` và `gia_tri_ai`; nháp bị chặn |
| 409 | `INVALID_STATE` | Chế độ `draft` trên hồ sơ không ở "Phát hiện" |
| 503 | `AI_UNAVAILABLE` | AI không phản hồi; `details.so_lieu_luat` vẫn kèm số liệu luật để màn hình hiển thị |

## 6. PUT /api/v1/cases/{case_id}/draft

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| PUT | `/api/v1/cases/{case_id}/draft` | Q2 | Lưu nội dung nháp do AI soạn hoặc tạo nháp thủ công; luật kiểm lại số tiền, ngày, mã; khớp thì hệ thống tra ma trận C3 và chuyển "Chờ duyệt" |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | Có | Mã hồ sơ |
| Body | `loai_nhap` | chuỗi | Có | `khieu_nai`, `doi_tien`, `hoan_tien`, `chinh_so` |
| Body | `tieu_de` | chuỗi | Có | Tiêu đề nháp |
| Body | `noi_dung` | chuỗi | Có | Nội dung nháp; không chứa tên, số điện thoại người mua |
| Body | `so_tien` | số nguyên VND | Có | Phải khớp giá trị luật của đơn |
| Body | `bang_chung` | mảng chuỗi | Có | Tham chiếu dòng gốc, sao kê, chứng từ |

**Ví dụ đầu vào — ORD-00047**

```json
{
  "loai_nhap": "doi_tien",
  "tieu_de": "Yêu cầu đối soát và bảng kê nộp tiền đơn ORD-00047",
  "noi_dung": "Đề nghị J&T đối soát vận đơn, cung cấp bảng kê nộp tiền cho đơn ORD-00047: COD đã thu 436.000đ, phí hãng 17.540đ, số cần đòi 418.460đ, đã về theo sao kê 300.000đ, còn thiếu 118.460đ. Mã vận đơn: Cần xác nhận. Ngày giao: Cần xác nhận.",
  "so_tien": 418460,
  "bang_chung": ["van_don_JT", "sao_ke_300000"]
}
```

**Ví dụ trả về — ORD-00047 chuyển "Chờ duyệt cấp 1"**

```json
{
  "case_id": "CASE-ORD-00047",
  "trang_thai": "CHO_DUYET",
  "cap_cho_duyet": 1,
  "so_cap": 1,
  "duong_duyet": [
    {"cap": 1, "vai_tro": "Quản lý"}
  ],
  "phien_ban_ma_tran": "Cần xác nhận",
  "kiem_lai": {
    "hop_le": true,
    "so_tien_khop": true
  }
}
```

Ghi chú: ORD-00047 dưới 1.000.000đ, không thay đổi sổ sách → 1 cấp, vai trò cấp 1 Quản lý; ORD-00373 (DUPLICATE_CAPTURE, có thay đổi sổ sách) và ORD-01646 (2.483.020đ) cần 2 cấp, lần lượt Quản lý và Chủ cửa hàng. Nếu cửa hàng chỉ có một tài khoản có Q3, hồ sơ ORD-01646 dừng ở "Chờ duyệt cấp 2".

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu trường bắt buộc; `loai_nhap` không hợp lệ; `so_tien` không phải số nguyên |
| 401 | `UNAUTHENTICATED` | Không có phiên đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q2 (`details.required = Q2`) |
| 403 | `CROSS_TENANT_DENIED` | Gọi kèm `merchant_id` khác cửa hàng trong phiên |
| 404 | `NOT_FOUND` | Hồ sơ không tồn tại |
| 409 | `INVALID_STATE` | Hồ sơ không ở "Phát hiện" hoặc nháp đã chuyển duyệt |
| 422 | `BUSINESS_RULE_VIOLATION` | Số tiền, ngày hoặc mã trong nháp lệch giá trị luật; hồ sơ không chuyển "Chờ duyệt"; `details.gia_tri_luat` |
| 422 | `BUSINESS_RULE_VIOLATION` | Nội dung nháp chứa tên hoặc số điện thoại người mua; `details.ly_do = "DU_LIEU_CA_NHAN"` |

## 7. POST /api/v1/cases/{case_id}/carrier-response

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/cases/{case_id}/carrier-response` | Q2 | Ghi nhận "Hãng đã phản hồi": ngày, nội dung; không đổi trạng thái, không đổi "còn thiếu" |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | Có | Mã hồ sơ |
| Body | `ngay_phan_hoi` | ngày ISO 8601 | Có | Ngày bên giữ tiền phản hồi |
| Body | `noi_dung_phan_hoi` | chuỗi | Có | Nội dung phản hồi |

**Ví dụ đầu vào — ORD-00047**

```json
{
  "ngay_phan_hoi": "YYYY-MM-DD",
  "noi_dung_phan_hoi": "J&T phản hồi về khoản COD đơn ORD-00047"
}
```

**Ví dụ trả về**

```json
{
  "case_id": "CASE-ORD-00047",
  "hang_da_phan_hoi": {
    "ngay_phan_hoi": "YYYY-MM-DD",
    "noi_dung_phan_hoi": "J&T phản hồi về khoản COD đơn ORD-00047",
    "nguoi_ghi_nhan": "từ phiên"
  },
  "trang_thai": "DANG_THEO_DOI",
  "con_thieu": 418460,
  "thay_doi_trang_thai": false
}
```

Ghi chú: nguồn chỉ nêu "J&T phản hồi", không nêu ngày và nội dung cụ thể — Cần xác nhận: ngày, nội dung phản hồi dùng cho demo (nhóm dữ liệu). Trường `nguoi_ghi_nhan` lấy từ phiên đăng nhập. "Hãng đã phản hồi" là chứng từ bắt buộc khi đóng theo nhánh xóa nợ (C4).

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Thiếu ngày hoặc nội dung; ngày sai định dạng |
| 401 | `UNAUTHENTICATED` | Không có phiên đăng nhập |
| 403 | `PERMISSION_DENIED` | Thiếu Q2 (`details.required = Q2`) |
| 403 | `CROSS_TENANT_DENIED` | Hồ sơ thuộc cửa hàng khác |
| 404 | `NOT_FOUND` | Hồ sơ không tồn tại |
| 409 | `INVALID_STATE` | Hồ sơ "Đã đóng" hoặc chưa gửi (chưa ở "Đang theo dõi", "Chờ xác nhận đóng") |

## 8. Xác nhận "chờ" với khoản IN_TRANSIT (thuộc module M2)

Không có endpoint xác nhận "chờ" trong module M3. Thao tác trên SC-3 do người có Q3 thực hiện, gọi `POST /api/v1/orders/{order_id}/hold-confirmation` của module M2 (UC-06); không mở hồ sơ, không đi qua SC-4. Yêu cầu, ví dụ và mã lỗi theo đặc tả API của M2. ORD-02186: dự kiến 02/12/2026, hạn 03/12/2026, trong hạn tại 02/12/2026, quá hạn tại T3 04/12/2026 (chế độ mô phỏng).

## 9. POST /api/v1/cases/{case_id}/close

| Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/cases/{case_id}/close` | Q4 | Người có Q4 xác nhận đóng hồ sơ ở "Chờ xác nhận đóng" khi đủ chứng từ C4; không có đường tự đóng |

**Tham số vào**

| Vị trí | Tên | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| Path | `case_id` | chuỗi | Có | Mã hồ sơ |
| Body | `ghi_chu` | chuỗi | Không | Ghi chú xác nhận |

**Ví dụ đầu vào — ORD-00047, nhánh tiền về đủ**

```json
{
  "ghi_chu": "Đủ chứng từ theo C4, xác nhận đóng"
}
```

**Ví dụ trả về**

```json
{
  "case_id": "CASE-ORD-00047",
  "trang_thai": "DA_DONG",
  "con_thieu": 0,
  "chung_tu_da_du": true,
  "chung_tu": [
    {
      "loai": "DONG_SAO_KE_KHOP",
      "bat_buoc": true,
      "trang_thai": "DA_CO",
      "nguon": "hệ thống tự gắn"
    }
  ],
  "roi_danh_sach_viec": true
}
```

Ghi chú: nhánh xóa nợ cần đủ "quyết định đã duyệt + phản hồi của bên giữ tiền"; nhánh hoàn tiền cho khách cần "chứng từ hoàn tiền + quyết định đã duyệt". Thiếu chứng từ trả 422 kèm danh sách còn thiếu, hồ sơ giữ "Chờ xác nhận đóng".

**Mã lỗi**

| HTTP | Mã | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Body sai định dạng |
| 401 | `UNAUTHENTICATED` | Không có phiên đăng nhập |
| 403 | `PERMISSION_DENIED` | Tài khoản không có Q4 (`details.required = Q4`) |
| 403 | `CROSS_TENANT_DENIED` | Hồ sơ thuộc cửa hàng khác |
| 404 | `NOT_FOUND` | Hồ sơ không tồn tại |
| 409 | `INVALID_STATE` | Hồ sơ không ở "Chờ xác nhận đóng" (ví dụ "Đang theo dõi") |
| 422 | `BUSINESS_RULE_VIOLATION` | Thiếu chứng từ theo C4; `details.chung_tu_con_thieu` nêu danh sách loại chứng từ còn thiếu |

## 10. Bảng mã lỗi dùng chung

| Mã | HTTP | Ý nghĩa |
|---|---|---|
| `UNAUTHENTICATED` | 401 | Chưa đăng nhập hoặc phiên hết hạn |
| `PERMISSION_DENIED` | 403 | Thiếu quyền Q1–Q5 theo vai trò; `details.required` ghi quyền cần |
| `HARD_RULE_VIOLATION` | 403 | Vi phạm luật cứng 1–5; `details.rule` ghi số luật |
| `CROSS_TENANT_DENIED` | 403 | Hồ sơ hoặc đơn thuộc cửa hàng khác |
| `CONSENT_REQUIRED` | 403 | Chưa bật đồng ý |
| `VALIDATION_ERROR` | 400 | Dữ liệu vào sai định dạng hoặc thiếu trường bắt buộc |
| `NOT_FOUND` | 404 | Hồ sơ hoặc đơn không tồn tại |
| `INVALID_STATE` | 409 | Trạng thái hồ sơ không cho phép thao tác hoặc ghi trong chế độ mô phỏng |
| `BUSINESS_RULE_VIOLATION` | 422 | Vi phạm quy tắc nghiệp vụ, ví dụ nháp lệch giá trị luật, đầu ra AI lệch số liệu, nháp chứa dữ liệu cá nhân người mua, thiếu chứng từ C4 khi đóng hồ sơ; chi tiết ở `details` |
| `AI_UNAVAILABLE` | 503 | AI không phản hồi; số liệu luật vẫn trả kèm |

Bộ mã lỗi theo mục 13 quy ước; cấu trúc `details` từng endpoint ghi tại bảng mã lỗi của endpoint. Mọi API ghi ghi nhật ký kiểm toán kèm tài khoản từ phiên, mã hồ sơ, trạng thái trước – sau (BR-22, F-09).

Cần đối chiếu với Backend trước khi nộp.
