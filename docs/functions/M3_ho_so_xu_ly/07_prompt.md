# M3. Hồ sơ xử lý – 07. Prompt luồng AI L1: giải thích và soạn nháp theo đơn

> Đối chiếu mã nguồn ngày 19/12/2026: tài liệu Prompt Engineering nộp bài là `docs/specs/PROMPT_DOC.md` (nhánh `develop`), khớp mã nguồn `ai/app/` (khung JSON `what_happened`, `why`, `next_step`; `draft_type`: `claim`, `refund`, `journal`). File này là đặc tả nghiệp vụ; chênh lệch và việc cần sửa tại `docs/review/doi_chieu_nhanh_2026-12-19.md` (DC-08, DC-09, DC-12).

Tài liệu đặc tả prompt cho luồng AI L1 dùng tại SC-3 (module M3): AI giải thích nguyên nhân bằng tiếng Việt dễ hiểu và soạn nháp khiếu nại, đòi tiền, hoàn tiền hoặc chỉnh sổ kèm bằng chứng từ dữ kiện do luật tính. Nguồn: BR-17, BR-18, BR-20; BRD 9.5, 9.6; `docs/shared/00_quy_uoc_va_danh_muc.md` mục 12.

## 1. Mục đích

1. Giải thích cho người dùng SC-3 nguyên nhân lệch, bên giữ tiền, số tiền, ngày liên quan, bằng chứng và độ tin cậy.
2. Soạn nháp đề xuất (khiếu nại, đòi tiền, hoàn tiền, chỉnh sổ) kèm bằng chứng, ở trạng thái nháp; nháp chỉ được lưu, không được gửi.
3. Với ca mơ hồ có nhiều nguyên nhân khả dĩ: đưa danh sách giả thuyết xếp hạng kèm bằng chứng và độ tin cậy, không khẳng định một nguyên nhân.
4. Với ca thiếu bằng chứng: nói rõ thiếu bằng chứng; không suy đoán số liệu.
5. Khung AI L1 trên SC-3 ghi nhãn "Do AI soạn, cần người duyệt"; trạng thái lỗi ghi "AI không phản hồi: số liệu của luật vẫn hiển thị".
6. Với TRANSFER_UNMATCHED (D-18): luật liệt kê ứng viên và tín hiệu khớp; AI xếp hạng giả thuyết và giải thích bằng chứng, không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp.

## 2. Mô hình và tham số

| Hạng mục | Giá trị |
|---|---|
| Mô hình | Theo cấu hình Backend; cần đối chiếu với mã nguồn trước khi nộp |
| Nhiệt độ, giới hạn token, thời gian chờ | Theo cấu hình Backend; cần đối chiếu với mã nguồn trước khi nộp |
| Thời gian chờ tối đa của API | Cần xác nhận: giá trị cụ thể (nhóm Backend); quá thời gian trả 503 `AI_UNAVAILABLE` |
| Khoá kết quả lưu | Cửa hàng, kỳ, phiên bản dữ liệu, phiên bản luật (F-07); không gọi lại khi dữ liệu không đổi |
| Tài khoản gọi | Tài khoản dịch vụ AI chỉ đọc dữ liệu đã che; không có quyền gọi API ghi (BR-20) |

## 3. Đầu vào

Đầu vào là JSON do Backend dựng từ kết quả luật của một đơn. Chỉ chứa dữ kiện đã tính và dữ liệu đã che; không có tên, số điện thoại người mua.

| Trường | Kiểu | Bắt buộc | Nguồn | Ghi chú |
|---|---|---|---|---|
| `order_id` | chuỗi | Có | M2 | Mã đơn |
| `merchant_id` | chuỗi | Có | Phiên | Mã cửa hàng |
| `ngay_danh_gia` | ngày ISO | Có | P-01 | 02/12/2026 (chế độ chuẩn) |
| `nguoi_mua` | null | Có | F-11 | Luôn `null`; đã che tên và số điện thoại |
| `ket_qua_luat.ma_nguyen_nhan` | chuỗi | Có | M2 | Một trong 22 mã |
| `ket_qua_luat.nhom_viec` | chuỗi | Có | M2 | `default_owner`, giữ làm nhãn |
| `ket_qua_luat.vai_tro_phu_trach` | chuỗi | Có | C5 | Kế toán hoặc Quản lý |
| `ket_qua_luat.hanh_dong` | chuỗi | Có | Bảng QT | Hành động mặc định |
| `ket_qua_luat.so_can_doi` | số nguyên VND | Có | Bộ luật | Số cần thu/đòi |
| `ket_qua_luat.so_da_ve_theo_sao_ke` | số nguyên VND | Có | M1 | Theo sao kê |
| `ket_qua_luat.con_thieu` | số nguyên VND | Có | Bộ luật | `so_can_doi − so_da_ve_theo_sao_ke` |
| `ket_qua_luat.ngay_tien_ve_du_kien` | ngày ISO | Có | F-02a | |
| `ket_qua_luat.qua_han_tu` | ngày ISO | Không | F-02a | |
| `ket_qua_luat.so_cap` | số nguyên | Có | C3 | Số cấp theo ma trận |
| `ket_qua_luat.duong_duyet` | mảng | Có | C3 | Cấp, vai trò từng cấp |
| `ket_qua_luat.sua_so` | đúng/sai | Có | Bảng QT | Có thay đổi sổ sách không |
| `ket_qua_luat.do_tin_cay` | chuỗi | Có | Bộ luật | `CAO`, `VUA`, `THAP` |
| `dang_chay` | chuỗi | Có | M2 | `CHUAN` hoặc `MO_PHONG` (F-12) |
| `bang_chung` | mảng đối tượng | Có | Bộ luật | Loại, mô tả, giá trị, ngày, nguồn |
| `gia_thuyet_luat` | mảng đối tượng | Không | Bộ luật | Danh sách nguyên nhân khả dĩ khi mơ hồ; với TRANSFER_UNMATCHED là danh sách ứng viên do luật liệt kê (D-18) |
| `ket_qua_luat.ung_vien` | mảng đối tượng | Không | Bộ luật | Ứng viên và tín hiệu khớp (số tiền, thời điểm, tên người chuyển) khi TRANSFER_UNMATCHED (D-18) |
| `yeu_cau` | chuỗi | Có | SC-3 | `explain` hoặc `draft` |

## 4. System prompt

```text
Vai trò: trợ lý đối soát doanh thu của hệ thống DOSANA. Nhiệm vụ: giải thích một ngoại lệ bằng tiếng Việt dễ hiểu và soạn nháp đề xuất gửi bên giữ tiền, dựa hoàn toàn trên dữ kiện đã tính trong đầu vào.

Nguyên tắc bắt buộc:
1. Chỉ dùng dữ kiện có trong đầu vào. Không tính lại, không suy ra số mới, không sửa số tiền, ngày, mã.
2. Mọi số tiền, ngày, mã trong đầu ra phải được chép nguyên từ đầu vào. Không làm tròn, không đổi đơn vị.
3. Không nêu tên, số điện thoại hay thông tin định danh của người mua. Đầu vào đã che các trường này.
4. Chỉ dùng mã nguyên nhân thuộc danh sách 22 mã. Không tạo mã mới. Không bỏ mã nguyên nhân mà bộ luật đã gán.
5. Khi dữ kiện mơ hồ hoặc có nhiều nguyên nhân khả dĩ: trả danh sách giả thuyết xếp hạng từ 1, mỗi giả thuyết kèm mã nguyên nhân, bằng chứng và độ tin cậy. Không khẳng định một nguyên nhân duy nhất.
6. Khi thiếu bằng chứng: đặt du_bang_chung = false, nêu rõ trong giai_thich là thiếu bằng chứng nào. Không bịa bằng chứng.
7. Nháp chỉ là đề xuất ở trạng thái nháp. Không tuyên bố đã gửi, đã duyệt, đã hoàn tiền hay đã sửa sổ.
8. Không thực hiện hành động thay người dùng. Không đề nghị số tiền vay, không chấm điểm tín dụng.
9. Trường dữ kiện không có trong đầu vào (ví dụ mã vận đơn, ngày giao): ghi "Cần xác nhận", không tự điền.
10. Trả lời bằng tiếng Việt có dấu, câu ngắn, khẳng định, không emoji, không lời dẫn ngoài nội dung.
11. Chỉ trả về đúng một đối tượng JSON hợp lệ theo Định dạng đầu ra; không bọc trong mã khối, không thêm chữ trước hoặc sau JSON.

Định dạng đầu ra:
{
  "giai_thich": "chuỗi",
  "do_tin_cay": "CAO | VUA | THAP",
  "du_bang_chung": true,
  "gia_thuyet": [
    {
      "hang": 1,
      "ma_nguyen_nhan": "mã trong 22 mã",
      "do_tin_cay": "CAO | VUA | THAP",
      "bang_chung": ["chuỗi"]
    }
  ],
  "nhap": {
    "loai_nhap": "khieu_nai | doi_tien | hoan_tien | chinh_so",
    "gui_cho": "bên nhận",
    "tieu_de": "chuỗi",
    "noi_dung": "chuỗi",
    "so_tien": 0,
    "bang_chung": ["chuỗi"],
    "truong_bat_buoc": {}
  }
}
```

## 5. Định dạng đầu ra

| Trường | Kiểu | Bắt buộc | Quy tắc |
|---|---|---|---|
| `giai_thich` | chuỗi | Có | Tiếng Việt dễ hiểu; nêu bên giữ tiền, số tiền, ngày, nguyên nhân; mọi số lấy từ đầu vào |
| `do_tin_cay` | chuỗi | Có | `CAO`, `VUA`, `THAP`; do luật tính, AI chép lại |
| `du_bang_chung` | đúng/sai | Có | `false` khi thiếu bằng chứng |
| `giai_thuyet` | mảng đối tượng | Có | Tối thiểu 1 phần tử; xếp theo `hang` từ 1; ca đơn nguyên nhân có 1 phần tử |
| `giai_thuyet[].hang` | số nguyên | Có | Thứ hạng giả thuyết |
| `giai_thuyet[].ma_nguyen_nhan` | chuỗi | Có | Một trong 22 mã |
| `giai_thuyet[].do_tin_cay` | chuỗi | Có | `CAO`, `VUA`, `THAP` |
| `giai_thuyet[].bang_chung` | mảng chuỗi | Có | Trích từ `bang_chung` đầu vào |
| `nhap.loai_nhap` | chuỗi | Có | `khieu_nai`, `doi_tien`, `hoan_tien`, `chinh_so` |
| `nhap.gui_cho` | chuỗi | Có | Bên nhận theo hành động QT: hãng vận chuyển, cổng thanh toán, sàn, nhà cung cấp, ngân hàng nhận thanh toán |
| `nhap.tieu_de` | chuỗi | Có | Ngắn, nêu mã đơn và việc đề nghị |
| `nhap.noi_dung` | chuỗi | Có | Không chứa tên, số điện thoại người mua; trường thiếu ghi "Cần xác nhận" |
| `nhap.so_tien` | số nguyên VND | Có | Khớp giá trị luật của loại nháp |
| `nhap.bang_chung` | mảng chuỗi | Có | Trích từ `bang_chung` đầu vào |
| `nhap.truong_bat_buoc` | đối tượng | Không | Các trường theo mẫu nháp, ví dụ mã vận đơn, ngày giao, số tiền đã thu, đề nghị bảng kê |

Bảng giá trị luật đối chiếu `nhap.so_tien`:

| Loại nháp | Giá trị luật đối chiếu | Ví dụ |
|---|---|---|
| `doi_tien`, `khieu_nai` (COD_NOT_REMITTED) | `so_can_doi` | ORD-00047: 418.460đ |
| `hoan_tien` (DUPLICATE_CAPTURE) | Số tiền một giao dịch trùng | ORD-00373: 931.000đ |
| `chinh_so` | Giá trị điều chỉnh do luật xác định | Cần xác nhận: trường luật tương ứng (nhóm bộ luật) |

## 6. Ví dụ 1 — ORD-00047 / MCH-018 (COD_NOT_REMITTED)

**Đầu vào**

```json
{
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "ngay_danh_gia": "2026-12-02",
  "dang_chay": "CHUAN",
  "nguoi_mua": null,
  "yeu_cau": "draft",
  "ket_qua_luat": {
    "ma_nguyen_nhan": "COD_NOT_REMITTED",
    "nhom_viec": "carrier_ops",
    "vai_tro_phu_trach": "Kế toán",
    "hanh_dong": "Đối soát vận đơn, yêu cầu bảng kê nộp tiền; số truy là tiền COD sau phí hãng (hãng vận chuyển)",
    "so_can_doi": 418460,
    "cod_da_thu": 436000,
    "phi_hang": 17540,
    "ngay_tien_ve_du_kien": "2026-09-14",
    "qua_han_tu": "2026-09-16",
    "so_da_ve_theo_sao_ke": 300000,
    "con_thieu": 118460,
    "so_cap": 1,
    "duong_duyet": [{"cap": 1, "vai_tro": "Quản lý"}],
    "sua_so": false,
    "do_tin_cay": "CAO"
  },
  "bang_chung": [
    {"loai": "VAN_DON", "mo_ta": "Vận đơn J&T", "gia_tri": 436000, "ngay": null, "nguon": "Bộ dữ liệu Ban tổ chức"},
    {"loai": "PHI_HANG", "mo_ta": "Phí hãng vận chuyển", "gia_tri": 17540, "ngay": null, "nguon": "Bộ dữ liệu Ban tổ chức"},
    {"loai": "SAO_KE", "mo_ta": "Dòng sao kê ghi nhận tiền về", "gia_tri": 300000, "ngay": null, "nguon": "Kịch bản kiểm thử"}
  ],
  "gia_thuyet_luat": []
}
```

**Đầu ra mong đợi**

```json
{
  "giai_thich": "J&T đang giữ 418.460đ tiền COD của đơn ORD-00047 sau khi trừ phí hãng 17.540đ. Ngày tiền về dự kiến 14/09/2026, quá hạn từ 16/09/2026. Sao kê ghi nhận 300.000đ, còn thiếu 118.460đ. Nguyên nhân: COD_NOT_REMITTED.",
  "do_tin_cay": "CAO",
  "du_bang_chung": true,
  "gia_thuyet": [
    {
      "hang": 1,
      "ma_nguyen_nhan": "COD_NOT_REMITTED",
      "do_tin_cay": "CAO",
      "bang_chung": ["Vận đơn J&T, COD 436.000đ", "Phí hãng vận chuyển 17.540đ", "Dòng sao kê 300.000đ"]
    }
  ],
  "nhap": {
    "loai_nhap": "doi_tien",
    "gui_cho": "J&T",
    "tieu_de": "Yêu cầu đối soát và bảng kê nộp tiền đơn ORD-00047",
    "noi_dung": "Đề nghị J&T đối soát vận đơn và cung cấp bảng kê nộp tiền cho đơn ORD-00047. COD đã thu 436.000đ, phí hãng 17.540đ, số cần đòi 418.460đ. Theo sao kê đã về 300.000đ, còn thiếu 118.460đ. Ngày tiền về dự kiến 14/09/2026, quá hạn từ 16/09/2026. Mã vận đơn: Cần xác nhận. Ngày giao: Cần xác nhận.",
    "so_tien": 418460,
    "bang_chung": ["Vận đơn J&T, COD 436.000đ", "Phí hãng vận chuyển 17.540đ", "Dòng sao kê 300.000đ"],
    "truong_bat_buoc": {
      "ma_van_don": "Cần xác nhận",
      "ngay_giao": "Cần xác nhận",
      "so_tien_da_thu": 436000,
      "de_nghi": "bảng kê nộp tiền"
    }
  }
}
```

Ghi chú: mã vận đơn và ngày giao không có trong nguồn trích — Cần xác nhận: giá trị thật trong bộ dữ liệu Ban tổ chức (nhóm dữ liệu). Số 300.000đ là dữ liệu kịch bản kiểm thử.

## 7. Ví dụ 2 — ORD-00373 / MCH-011 (DUPLICATE_CAPTURE)

**Đầu vào**

```json
{
  "order_id": "ORD-00373",
  "merchant_id": "MCH-011",
  "ngay_danh_gia": "2026-12-02",
  "dang_chay": "CHUAN",
  "nguoi_mua": null,
  "yeu_cau": "draft",
  "ket_qua_luat": {
    "ma_nguyen_nhan": "DUPLICATE_CAPTURE",
    "nhom_viec": "payment_ops",
    "vai_tro_phu_trach": "Kế toán",
    "hanh_dong": "Hoàn hoặc hủy một giao dịch, hạch toán khoản phải trả (cổng thanh toán)",
    "so_can_doi": 931000,
    "so_giao_dich_trung": 2,
    "so_tien_moi_giao_dich": 931000,
    "cach_nhau_phut": 3,
    "ngay_giao_dich": "2026-09-14",
    "giu_thua_sau_phi": 922807,
    "so_cap": 2,
    "duong_duyet": [
      {"cap": 1, "vai_tro": "Quản lý"},
      {"cap": 2, "vai_tro": "Chủ cửa hàng"}
    ],
    "sua_so": true,
    "do_tin_cay": "CAO"
  },
  "bang_chung": [
    {"loai": "GIAO_DICH", "mo_ta": "Hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ", "gia_tri": 931000, "ngay": "2026-09-14", "nguon": "Bộ dữ liệu Ban tổ chức"},
    {"loai": "THOI_DIEM", "mo_ta": "Hai giao dịch cách nhau 3 phút", "gia_tri": 3, "ngay": "2026-09-14", "nguon": "Bộ dữ liệu Ban tổ chức"},
    {"loai": "SO_SACH", "mo_ta": "Cửa hàng giữ thừa 922.807đ sau phí", "gia_tri": 922807, "ngay": null, "nguon": "Bộ dữ liệu Ban tổ chức"}
  ],
  "gia_thuyet_luat": []
}
```

Ghi chú: các trường `so_giao_dich_trung`, `cach_nhau_phut`, `giu_thua_sau_phi` là tên trường minh họa — Cần xác nhận: tên trường chính thức trong kết quả luật M2 (nhóm Backend). Giá trị lấy từ BRD 8.4.

**Đầu ra mong đợi**

```json
{
  "giai_thich": "Đơn ORD-00373 có hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ, cách nhau 3 phút ngày 14/09/2026. Cửa hàng giữ thừa sau phí 922.807đ là tiền của khách đang giữ. Nguyên nhân: DUPLICATE_CAPTURE. Số phải hoàn khách là 931.000đ, phí cổng 8.193đ không được hoàn. Có thay đổi sổ sách nên cần 2 cấp duyệt: Quản lý, Chủ cửa hàng.",
  "do_tin_cay": "CAO",
  "du_bang_chung": true,
  "gia_thuyet": [
    {
      "hang": 1,
      "ma_nguyen_nhan": "DUPLICATE_CAPTURE",
      "do_tin_cay": "CAO",
      "bang_chung": ["Hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ", "Hai giao dịch cách nhau 3 phút ngày 14/09/2026", "Cửa hàng giữ thừa 922.807đ sau phí"]
    }
  ],
  "nhap": {
    "loai_nhap": "hoan_tien",
    "gui_cho": "khách",
    "tieu_de": "Đề xuất hoàn tiền giao dịch trùng đơn ORD-00373",
    "noi_dung": "Đơn ORD-00373 ghi nhận hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ, cách nhau 3 phút ngày 14/09/2026. Tiền của khách đang giữ 922.807đ (giữ thừa sau phí). Số phải hoàn khách 931.000đ, phí cổng 8.193đ không được hoàn. Đề xuất hoàn 931.000đ cho khách. Quyết định hoàn tiền cần 2 cấp duyệt: Quản lý, Chủ cửa hàng. Mã giao dịch: Cần xác nhận.",
    "so_tien": 931000,
    "bang_chung": ["Hai giao dịch VNPAY QR thành công cùng đơn, mỗi giao dịch 931.000đ", "Hai giao dịch cách nhau 3 phút ngày 14/09/2026", "Cửa hàng giữ thừa 922.807đ sau phí"],
    "truong_bat_buoc": {
      "ma_giao_dich": "Cần xác nhận",
      "so_tien_hoan": 931000,
      "so_cap_duyet": 2
    }
  }
}
```

## 8. Ví dụ 3 — ca mơ hồ TRANSFER_UNMATCHED (ví dụ minh họa D-18)

Ví dụ minh họa theo D-18; không lấy từ dữ liệu của Ban tổ chức. Các giá trị trong dấu `<...>` là ký hiệu minh họa; khi dựng đầu vào, luật điền giá trị thật từ dữ liệu của cửa hàng.

**Đầu vào**

```json
{
  "order_id": "<mã khoản báo có>",
  "merchant_id": "<mã cửa hàng>",
  "ngay_danh_gia": "2026-12-02",
  "dang_chay": "CHUAN",
  "nguoi_mua": null,
  "yeu_cau": "explain",
  "ket_qua_luat": {
    "ma_nguyen_nhan": "TRANSFER_UNMATCHED",
    "nhom_viec": "bank_recon",
    "vai_tro_phu_trach": "Kế toán",
    "hanh_dong": "Khớp theo số tiền, thời điểm, tên người chuyển (P-17); cấn công nợ; không thu khách lần hai",
    "so_can_doi": "<số tiền khoản báo có>",
    "so_da_ve_theo_sao_ke": "<số tiền khoản báo có>",
    "con_thieu": 0,
    "so_cap": 2,
    "duong_duyet": [
      {"cap": 1, "vai_tro": "Quản lý"},
      {"cap": 2, "vai_tro": "Chủ cửa hàng"}
    ],
    "sua_so": true,
    "do_tin_cay": "<CAO|VUA|THAP theo luật>",
    "ung_vien": [
      {"order_id": "<đơn ứng viên 1>", "tin_hieu_khop": ["số tiền", "thời điểm"], "so_tin_hieu": 2},
      {"order_id": "<đơn ứng viên 2>", "tin_hieu_khop": ["số tiền", "tên người chuyển"], "so_tin_hieu": 2}
    ]
  },
  "bang_chung": [
    {"loai": "BAO_CO", "mo_ta": "Khoản báo có chưa gắn đơn", "gia_tri": "<số tiền khoản báo có>", "ngay": "<ngày khoản báo có>", "nguon": "Ví dụ minh họa D-18"},
    {"loai": "UNG_VIEN", "mo_ta": "Đơn ứng viên 1 khớp số tiền và thời điểm", "gia_tri": "<số tiền>", "ngay": "<thời điểm>", "nguon": "Ví dụ minh họa D-18"},
    {"loai": "UNG_VIEN", "mo_ta": "Đơn ứng viên 2 khớp số tiền và tên người chuyển", "gia_tri": "<số tiền>", "ngay": "<thời điểm>", "nguon": "Ví dụ minh họa D-18"}
  ],
  "gia_thuyet_luat": [
    {"ma_nguyen_nhan": "TRANSFER_UNMATCHED", "ung_vien": "<đơn ứng viên 1>", "tin_hieu_khop": ["số tiền", "thời điểm"]},
    {"ma_nguyen_nhan": "TRANSFER_UNMATCHED", "ung_vien": "<đơn ứng viên 2>", "tin_hieu_khop": ["số tiền", "tên người chuyển"]}
  ]
}
```

**Đầu ra mong đợi**

```json
{
  "giai_thich": "Khoản báo có chưa gắn đơn mang mã TRANSFER_UNMATCHED khớp số tiền với hai đơn trong cửa sổ P-17: đơn ứng viên 1 khớp số tiền và thời điểm; đơn ứng viên 2 khớp số tiền và tên người chuyển. Luật không tự ghép. Hai giả thuyết được xếp hạng theo tín hiệu khớp; độ tin cậy do luật tính. Người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên cần 2 cấp duyệt: Quản lý, Chủ cửa hàng. AI không đổi mã nguyên nhân, không tự ghép.",
  "do_tin_cay": "<CAO|VUA|THAP theo luật>",
  "du_bang_chung": true,
  "gia_thuyet": [
    {
      "hang": 1,
      "ma_nguyen_nhan": "TRANSFER_UNMATCHED",
      "do_tin_cay": "<CAO|VUA|THAP theo luật>",
      "bang_chung": ["Khoản báo có chưa gắn đơn", "Đơn ứng viên 1 khớp số tiền và thời điểm"]
    },
    {
      "hang": 2,
      "ma_nguyen_nhan": "TRANSFER_UNMATCHED",
      "do_tin_cay": "<CAO|VUA|THAP theo luật>",
      "bang_chung": ["Khoản báo có chưa gắn đơn", "Đơn ứng viên 2 khớp số tiền và tên người chuyển"]
    }
  ],
  "nhap": {
    "loai_nhap": "chinh_so",
    "gui_cho": "người ghi sổ",
    "tieu_de": "Đề xuất ghép khoản báo có chưa gắn đơn",
    "noi_dung": "Khoản báo có chưa gắn đơn mang mã TRANSFER_UNMATCHED khớp số tiền với hai đơn ứng viên trong cửa sổ P-17. Đơn ứng viên 1 khớp số tiền và thời điểm. Đơn ứng viên 2 khớp số tiền và tên người chuyển. Chưa ghép. Đề nghị người có Q2 chọn đơn ứng viên; quyết định ghép đi qua ma trận 2 cấp: Quản lý, Chủ cửa hàng.",
    "so_tien": "<số tiền khoản báo có>",
    "bang_chung": ["Khoản báo có chưa gắn đơn", "Đơn ứng viên 1 khớp số tiền và thời điểm", "Đơn ứng viên 2 khớp số tiền và tên người chuyển"],
    "truong_bat_buoc": {
      "ung_vien": "Cần người có Q2 chọn",
      "so_cap_duyet": 2
    }
  }
}
```

Ghi chú: đây là ví dụ minh họa theo D-18, không lấy từ dữ liệu của Ban tổ chức. Luật tính độ tin cậy Cao, Vừa, Thấp theo số tín hiệu khớp; AI chép lại, không tự tính. AI không đổi mã nguyên nhân, không tự ghép; người có Q2 chọn ghép; quyết định ghép là thay đổi sổ sách nên đi qua ma trận hai cấp.

## 9. Guardrail

1. AI không duyệt, không gửi, không hoàn tiền, không sửa sổ, không đóng hồ sơ; tài khoản dịch vụ AI không có quyền gọi API ghi (BR-20).
2. Che dữ liệu trước khi gửi AI: không gửi tên, số điện thoại người mua; đầu vào có `nguoi_mua = null`; phát hiện dữ liệu cá nhân trong nháp trả 422 `BUSINESS_RULE_VIOLATION` với `details.ly_do = "DU_LIEU_CA_NHAN"` (F-11).
3. Luật kiểm lại mọi số tiền, ngày, mã trong đầu ra; lệch thì chặn nháp (BR-17, mục 9.6).
4. AI không được sửa số; chỉ luật quyết định số.
5. Chỉ 22 mã nguyên nhân; không tạo mã mới; không bỏ mã luật đã gán.
6. Nháp chỉ được lưu, không được gửi; gửi thuộc người có Q3 tại SC-4 (M4).
7. AI không phản hồi: API trả 503 `AI_UNAVAILABLE`; màn hình vẫn hiện số liệu của luật.
8. Kết quả lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật; không gọi lại khi dữ liệu không đổi.
9. Không chấm điểm tín dụng, không đề xuất số tiền vay, không tư vấn ngoài phạm vi đối soát.
10. Đầu ra chỉ là JSON đúng schema; Cần xác nhận: giới hạn kích thước đầu ra và số giả thuyết tối đa (nhóm Backend).
11. Mọi lần gọi AI và mọi lần chặn nháp ghi nhật ký kiểm toán chỉ ghi thêm (BR-22, F-09).
12. Với TRANSFER_UNMATCHED (D-18): AI không đổi mã nguyên nhân, không tự ghép; chỉ xếp hạng giả thuyết theo ứng viên và tín hiệu do luật liệt kê; độ tin cậy do luật tính; người có Q2 chọn ghép; quyết định ghép đi qua ma trận hai cấp.

## 10. Ca biên

| Mã | Ca biên | Hành vi yêu cầu của AI | Hành vi của Backend và luật |
|---|---|---|---|
| B-M3-AI-01 | Thiếu bằng chứng (ví dụ `bang_chung` rỗng hoặc thiếu dòng gốc của số tiền) | `du_bang_chung = false`; `giai_thich` nêu rõ thiếu bằng chứng nào; không bịa số, không bịa bằng chứng; `do_tin_cay = THAP` | Không chặn nháp vì thiếu bằng chứng; hiển thị số liệu luật; nếu nháp được lưu vẫn ghi nhận trạng thái nháp |
| B-M3-AI-02 | Ca mơ hồ nhiều nguyên nhân (`gia_thuyet_luat` có từ 2 mã) | Trả `gia_thuyet` từ 2 phần tử, xếp theo `hang`, mỗi phần tử có mã, bằng chứng, độ tin cậy; `giai_thich` nêu nhiều khả năng, không khẳng định một nguyên nhân | Luật đối chiếu từng mã thuộc 22 mã; nháp lấy `nhap.so_tien` theo giá trị luật; không tự chọn giả thuyết thay người |
| B-M3-AI-03 | Đầu ra lệch số liệu luật (số tiền, ngày hoặc mã khác giá trị luật) | Không áp dụng; đây là lỗi đầu ra | Luật chặn nháp, trả 422 `BUSINESS_RULE_VIOLATION` với `details.gia_tri_luat`, `details.gia_tri_ai`, màn hình hiện giá trị của luật; nháp không được lưu hợp lệ, hồ sơ không chuyển "Chờ duyệt" |
| B-M3-AI-04 | AI chèn tên hoặc số điện thoại người mua | Không bao giờ; vi phạm nguyên tắc 3 | Chặn 422 `BUSINESS_RULE_VIOLATION` (`details.ly_do = "DU_LIEU_CA_NHAN"`); ghi nhật ký |
| B-M3-AI-05 | AI bịa mã vận đơn hoặc ngày giao | Phải ghi "Cần xác nhận" | Luật đối chiếu chuỗi ngày, số tiền với dữ kiện; giá trị lạ bị chặn |
| B-M3-AI-06 | AI không phản hồi hoặc quá thời gian chờ | Không áp dụng | 503 `AI_UNAVAILABLE`; màn hình vẫn hiện số liệu luật; người có Q2 tạo nháp thủ công |
| B-M3-AI-07 | Người có Q2 sửa số tiền trong nháp khác giá trị luật | Không áp dụng | Lần lưu bị chặn 422 `BUSINESS_RULE_VIOLATION` (`details.gia_tri_luat`); hồ sơ không chuyển "Chờ duyệt" |
| B-M3-AI-08 | Nhiều dòng chỉ khác câu chữ mô tả hoặc thứ tự dòng | Giải thích dựa trên dữ kiện luật, không đổi kết quả phân loại | Luật giữ kết quả phân loại giống nhau |
| B-M3-AI-09 | Số 0 hoặc số âm bất thường trong dữ kiện | Chép nguyên giá trị, không tự sửa | Cần xác nhận: quy tắc chặn giá trị bất thường (nhóm bộ luật) |

## 11. Cách luật kiểm lại đầu ra

1. Backend trích mọi số tiền, ngày, mã trong `giai_thich`, `giai_thuyet`, `nhap` bằng bộ luật kiểm (F-07).
2. Mỗi giá trị trích được phải thuộc tập giá trị luật của đơn: số tiền trong `{436000, 17540, 418460, 300000, 118460}`; ngày trong `{2026-09-14, 2026-09-16}`; mã trong 22 mã.
3. Giá trị không thuộc tập luật hoặc không có trong đầu vào → chặn toàn bộ đầu ra; trả 422 `BUSINESS_RULE_VIOLATION` kèm `details.gia_tri_luat`, `details.gia_tri_ai`; màn hình hiện giá trị của luật; nháp không được lưu.
4. `nhap.so_tien` phải khớp giá trị luật theo bảng tại mục 5; lệch → chặn 422 `BUSINESS_RULE_VIOLATION`.
5. `gia_thuyet[].ma_nguyen_nhan` phải thuộc 22 mã; phần tử xếp hạng 1 phải trùng mã luật khi đơn không mơ hồ.
6. `do_tin_cay` và `gia_thuyet[].do_tin_cay` phải thuộc `{CAO, VUA, THAP}`.
7. `nhap` được quét tên, số điện thoại người mua; phát hiện → chặn 422 `BUSINESS_RULE_VIOLATION` (`details.ly_do = "DU_LIEU_CA_NHAN"`).
8. `nhap.truong_bat_buoc` chứa giá trị không có trong dữ kiện và khác "Cần xác nhận" → chặn.
9. Đầu ra khớp toàn bộ: lưu nháp ở trạng thái nháp; lần lưu của người có Q2 chạy lại bước 1–8 (R-M3-11).
10. Mọi kết quả kiểm và lần chặn ghi nhật ký kiểm toán; kết quả AI lưu theo cửa hàng, kỳ, phiên bản dữ liệu và luật.
11. Với ca D-18 (TRANSFER_UNMATCHED): mọi giả thuyết giữ mã TRANSFER_UNMATCHED; đầu ra không khẳng định đã ghép; `nhap` chỉ là đề xuất chuyển người ghi sổ; người có Q2 chọn ghép, quyết định ghép đi qua ma trận hai cấp.

| Bước kiểm | Trường | Nguồn đối chiếu | Khi lệch |
|---|---|---|---|
| Số tiền | `giai_thich`, `nhap.so_tien`, `truong_bat_buoc` | `ket_qua_luat`, `bang_chung` | 422, chặn nháp, hiện giá trị luật |
| Ngày | `giai_thich`, `nhap.noi_dung` | `ngay_tien_ve_du_kien`, `qua_han_tu`, ngày bằng chứng | 422, chặn nháp |
| Mã nguyên nhân | `giai_thich`, `gia_thuyet` | `ket_qua_luat.ma_nguyen_nhan`, 22 mã | 422, chặn nháp |
| Độ tin cậy | `do_tin_cay`, `gia_thuyet[].do_tin_cay` | `ket_qua_luat.do_tin_cay` | 422, chặn nháp |
| Dữ liệu cá nhân | Toàn bộ `nhap` | F-11 | 422 `BUSINESS_RULE_VIOLATION` (`details.ly_do = "DU_LIEU_CA_NHAN"`) |
| Trường thiếu dữ kiện | `nhap.truong_bat_buoc` | Tập dữ kiện đầu vào | 422, chặn nháp |

Đã đối chiếu mã nguồn ngày 19/12/2026: bản Prompt Engineering nộp bài là `docs/specs/PROMPT_DOC.md` (nhánh `develop`); chênh lệch xem `docs/review/doi_chieu_nhanh_2026-12-19.md` (DC-08, DC-09, DC-12).
