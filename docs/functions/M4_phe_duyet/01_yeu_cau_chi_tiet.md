# M4. Phê duyệt – 01. Yêu cầu chi tiết

Tài liệu quy định yêu cầu nghiệp vụ BR-21, quy tắc chi tiết, thuật toán xác định số cấp và vai trò duyệt, dữ liệu vào ra, ca biên và giới hạn MVP của module M4 (F-08, SC-4).

Nguồn: BRD v1.1 (docs/brd/BRD_DOSANA_v1.1.md).

## 1. Yêu cầu nghiệp vụ của module

| Mã | Module | Yêu cầu | Ưu tiên | Tầng | Căn cứ | Cách kiểm |
|---|---|---|---|---|---|---|
| BR-21 | M4 | Duyệt theo ma trận phê duyệt hai tầng (mục 10.5). Mức sàn do ngân hàng đặt: hành động thực thi trên 1.000.000đ cần 2 cấp; mọi thay đổi sổ sách (kể cả xóa nợ) cần 2 cấp ở mọi mức tiền; còn lại tối thiểu 1 cấp. Mức của cửa hàng chỉ được chặt hơn mức sàn (hạ ngưỡng, thêm cấp, thu hẹp vai trò được duyệt). Mỗi cấp chỉ định vai trò được duyệt. Người duyệt cấp cuối thực hiện gửi. Áp dụng 5 luật cứng không cấu hình: (1) AI không duyệt, không gửi; danh tính người duyệt lấy từ phiên đăng nhập; (2) các cấp của cùng một hồ sơ do các tài khoản khác nhau thực hiện; (3) khi hồ sơ cần từ hai cấp, tài khoản đã sửa nháp không duyệt cấp cuối; (4) mọi thao tác ghi nhật ký, chỉ ghi thêm; (5) không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N" và hiển thị trạng thái đó | Must | P0 | Đề bài mục 6.4; ND-09; GY-1; A1 | 100% hành động có người duyệt (KPI-03); ORD-00373, ORD-01646 cần hai tài khoản khác nhau; một tài khoản duyệt hai cấp bị chặn (KPI-04); tài khoản đã sửa nháp duyệt cấp cuối bị chặn; lưu cấu hình nâng ngưỡng sàn bị từ chối (KPI-19) |

## 2. Quy tắc nghiệp vụ chi tiết

| Mã | Nội dung | Công thức hoặc điều kiện | Tham số / bảng | BR |
|---|---|---|---|---|
| R-M4-01 | Xác định mức sàn cho hành động thực thi của hồ sơ. | `muc_san = 2` nếu `co_thay_doi_so_sach = 1` hoặc `so_tien_thuc_thi_vnd > 1.000.000`; ngược lại `muc_san = 1`. Xóa nợ luôn tính là thay đổi sổ sách. Số tiền đúng bằng 1.000.000đ và không thay đổi sổ sách thuộc mức 1. | P-05 (1.000.000đ, mức sàn ngân hàng, cửa hàng không sửa); C3 tầng sàn | BR-21 |
| R-M4-02 | Xác định mức của cửa hàng cho hành động. | Chọn dòng C3 tầng cửa hàng khớp `co_thay_doi_so_sach` và ngưỡng tiền; đọc `so_cap` và danh sách vai trò từng cấp của dòng. Dòng khớp phải duy nhất và khai đủ vai trò cho mọi cấp. | C3 tầng cửa hàng; P-12 | BR-21, BR-31 |
| R-M4-03 | Lấy mức chặt hơn giữa mức sàn và mức của cửa hàng. | `so_cap_ap_dung = max(muc_san, muc_cua_hang)`. Vai trò cấp 1..`so_cap_ap_dung` lấy từ dòng C3 tầng cửa hàng. Mức cửa hàng không được thấp hơn mức sàn ở bất kỳ dòng nào. | C3 tầng sàn và tầng cửa hàng | BR-21 |
| R-M4-04 | Kiểm hợp lệ cấu hình ma trận tầng cửa hàng trước khi lưu. | Từ chối cấu hình nếu có điều kiện mà mức cửa hàng nới lỏng hơn mức sàn: nâng ngưỡng tiền, giảm số cấp, bỏ dòng thay đổi sổ sách. Mỗi vai trò được chỉ định cho một cấp phải có Q3. Lưu bị từ chối trả 422 `BUSINESS_RULE_VIOLATION` kèm lý do. P1 mới có màn hình lưu (SC-13, module N); P0 chỉ đọc bộ mẫu. | C2 (quyền của vai trò), C3, C1 | BR-21, BR-31, BR-34 |
| R-M4-05 | Điều kiện để một tài khoản thực hiện duyệt hoặc từ chối. | Phiên đăng nhập có Q3; tài khoản có vai trò bằng `vai_tro_cap[k]` của dòng C3 áp dụng cho hồ sơ; hồ sơ đang "Chờ duyệt"; `k` là cấp kế tiếp chưa duyệt. Quyền của tài khoản là hợp quyền của các vai trò được gán. | C1, C2, C3 | BR-21, BR-33 |
| R-M4-06 | Luật cứng 1: AI không duyệt, không gửi; danh tính người duyệt lấy từ phiên. | Tài khoản dịch vụ AI gọi API ghi của M4 trả 403 `HARD_RULE_VIOLATION` với `details.rule = 1`. API ghi không nhận `account_id`, `vai_tro` từ client; mọi định danh lấy từ phiên. | C1; phân quyền F-26 | BR-21, BR-33 |
| R-M4-07 | Luật cứng 2: các cấp của cùng một hồ sơ do các tài khoản khác nhau thực hiện. | Trước khi ghi duyệt cấp `k`, kiểm `account_id ∉ {account_id đã duyệt các cấp 1..k-1}`. Trùng thì trả 403 `HARD_RULE_VIOLATION` (`details.rule = 2`), hồ sơ giữ "Chờ duyệt cấp `k`", ghi nhật ký lần bị chặn. | Nhật ký duyệt của hồ sơ | BR-21 |
| R-M4-08 | Luật cứng 3: tài khoản đã lập hoặc sửa nháp không duyệt cấp cuối khi hồ sơ cần từ hai cấp. | Nếu `so_cap_ap_dung ≥ 2` và `k = so_cap_ap_dung` và `account_id` thuộc `{nguoi_lap_nhap_id, nguoi_sua_nhap_ids}` thì trả 403 `HARD_RULE_VIOLATION` (`details.rule = 3`), ghi nhật ký lần bị chặn. Tài khoản đã sửa nháp vẫn duyệt được cấp 1. | `nguoi_lap_nhap_id`, `nguoi_sua_nhap_ids` | BR-21 |
| R-M4-09 | Luật cứng 4: mọi thao tác ghi nhật ký kiểm toán, chỉ ghi thêm. | Mỗi lần duyệt, từ chối, gửi, lần bị chặn quyền hoặc vi phạm luật cứng tạo một bản ghi mới: tài khoản, thời điểm, hồ sơ, cấp, hành động, kết quả, lý do. Không sửa, không xóa bản ghi. | Nhật ký kiểm toán (F-09, module N) | BR-21 |
| R-M4-10 | Luật cứng 5: không đủ người duyệt hợp lệ thì hồ sơ dừng ở "Chờ duyệt cấp N". | Sau khi duyệt cấp `k` mà chưa đủ `so_cap_ap_dung`, hồ sơ giữ trạng thái "Chờ duyệt" và hiển thị "Chờ duyệt cấp `k+1`". Nếu không còn tài khoản hợp lệ cho cấp `k+1` theo R-M4-07 và R-M4-08, hồ sơ giữ nguyên trạng thái đó; không tự hủy, không tự chuyển, vẫn thuộc danh sách việc. | C2, C3 | BR-21 |
| R-M4-11 | Duyệt một cấp. | Ghi nhận `cap_da_duyet = k`, `account_id`, thời điểm, phiên bản C3. Nếu `k = so_cap_ap_dung` thì hồ sơ chuyển "Đã duyệt". Nếu `k < so_cap_ap_dung` thì hồ sơ giữ "Chờ duyệt", cấp kế tiếp `k+1`. | C3 | BR-21 |
| R-M4-12 | Từ chối. | Bắt buộc có lý do không rỗng; thiếu lý do trả 400 `VALIDATION_ERROR` và không đổi trạng thái. Có lý do thì hồ sơ chuyển "Phát hiện", ghi nhật ký kèm lý do. Cần xác nhận: người từ chối phải có Q3 và vai trò của cấp hiện tại hay chỉ cần Q3 (bên xác nhận: nhóm sản phẩm). | C3 | BR-21 |
| R-M4-13 | Gửi sau khi đủ cấp. | Chỉ người duyệt cấp cuối (tài khoản vừa thực hiện lần duyệt cuối) được gửi, khi hồ sơ ở "Đã duyệt". Gửi tới bên thứ ba giả lập; hồ sơ chuyển "Đã gửi" rồi tự động "Đang theo dõi". Tài khoản khác trả 403 `PERMISSION_DENIED`, hồ sơ chưa "Đã duyệt" trả 409 `INVALID_STATE`. | Trạng thái hồ sơ (BR-16) | BR-21 |
| R-M4-14 | Hồ sơ chỉ cần một cấp. | Người duyệt cấp 1 là người duyệt cấp cuối. Duyệt cấp 1 xong hồ sơ "Đã duyệt"; chính tài khoản đó bấm gửi. | C3 | BR-21 |
| R-M4-15 | Xác nhận "chờ" với khoản IN_TRANSIT không thuộc M4. | Thao tác ngoài ma trận, không phải duyệt, không tính vào số cấp: người có Q3 xác nhận trên SC-3 (M3) qua `POST /api/v1/orders/{order_id}/hold-confirmation` của M2 (UC-06); không mở hồ sơ, không đi qua SC-4; ghi nhật ký tên tài khoản và thời điểm. Hồ sơ không đi qua ma trận R-M4-01 đến R-M4-03. | C1 (Q3) | BR-21, BR-19 |
| R-M4-16 | Phiên bản ma trận của hồ sơ. | Hồ sơ vào "Chờ duyệt" thì chốt `matrix_version` của C3 tại thời điểm đó (GA-22). Thay đổi C3 sau đó không làm đổi số cấp, vai trò của hồ sơ đã vào "Chờ duyệt". | C3.phien_ban | BR-21, BR-31 |
| R-M4-17 | Phạm vi và nội dung hàng chờ SC-4. | Chỉ hiện hồ sơ của cửa hàng trong phiên đang ở "Chờ duyệt" (gồm hồ sơ dừng ở "Chờ duyệt cấp N") và hồ sơ "Đã duyệt" chờ gửi của chính người duyệt cấp cuối. Khoản IN_TRANSIT không hiển thị trên SC-4 vì xác nhận "chờ" thực hiện trên SC-3 theo R-M4-15. Cần xác nhận: thứ tự sắp xếp hàng chờ (bên xác nhận: nhóm sản phẩm). | Trạng thái hồ sơ, C3 | BR-21 |
| R-M4-18 | Kiểm quyền ở mọi API ghi của M4. | Backend kiểm quyền từ phiên trước khi đọc/ghi dữ liệu; thiếu quyền trả 403 `PERMISSION_DENIED` (`details.required` ghi quyền cần). Lần bị chặn ghi nhật ký (R-M4-09). | C1, C2 | BR-21, BR-33 |

## 3. Thuật toán xác định số cấp và vai trò từng cấp

### 3.1 Đầu vào

| Trường | Ý nghĩa | Nguồn |
|---|---|---|
| `co_thay_doi_so_sach` | 1 nếu hành động làm thay đổi sổ sách (gồm xóa nợ, hoàn tiền, chỉnh sổ) | Nháp đã kiểm (M3) |
| `so_tien_thuc_thi_vnd` | Số tiền hành động thực thi, đơn vị VND | Nháp đã kiểm (M3) |
| `C3.tang_san` | Các dòng mức sàn do ngân hàng đặt, chỉ đọc | Bảng cấu hình C3 |
| `C3.tang_cua_hang` | Các dòng mức cửa hàng: điều kiện, số cấp, vai trò từng cấp | Bảng cấu hình C3 |
| `C2` | Vai trò và danh sách quyền của vai trò | Bảng cấu hình C2 |
| `P-05` | Ngưỡng tiền của mức sàn, giá trị 1.000.000đ | Bảng cấu hình C6 |

### 3.2 Các bước

1. Tính `muc_san` theo R-M4-01: 2 cấp nếu `co_thay_doi_so_sach = 1` hoặc `so_tien_thuc_thi_vnd > P-05`; ngược lại 1 cấp.
2. Chọn dòng C3 tầng cửa hàng khớp hành động: dòng có cờ thay đổi sổ sách trùng `co_thay_doi_so_sach` và ngưỡng tiền thỏa `so_tien_thuc_thi_vnd`. Không có dòng khớp: dừng, báo lỗi cấu hình.
3. Đọc `muc_cua_hang = dong.so_cap`.
4. Tính `so_cap_ap_dung = max(muc_san, muc_cua_hang)` (R-M4-03): lấy mức chặt hơn.
5. Lấy `vai_tro[k] = dong.vai_tro_cap[k]` với `k = 1..so_cap_ap_dung`. Thiếu vai trò: cấu hình sai, dừng, báo lỗi cấu hình.
6. Kiểm mỗi `vai_tro[k]` có quyền Q3 trong C2. Thiếu Q3: cấu hình sai, dừng, báo lỗi cấu hình.
7. Chốt `matrix_version = C3.phien_ban` vào hồ sơ khi hồ sơ vào "Chờ duyệt" (R-M4-16).

### 3.3 Kiểm khi duyệt một cấp

1. `k = so_cap_da_duyet + 1`; hồ sơ phải ở "Chờ duyệt" và còn cấp chưa duyệt.
2. Kiểm quyền: phiên có Q3; tài khoản có vai trò `vai_tro[k]` (R-M4-05).
3. Kiểm luật cứng 2: `account_id` không nằm trong danh sách tài khoản đã duyệt các cấp trước (R-M4-07).
4. Kiểm luật cứng 3: nếu `so_cap_ap_dung ≥ 2` và `k = so_cap_ap_dung`, `account_id` không thuộc tập tài khoản đã lập hoặc sửa nháp (R-M4-08).
5. Ghi nhận duyệt cấp `k`. Nếu `k = so_cap_ap_dung` thì hồ sơ "Đã duyệt"; ngược lại giữ "Chờ duyệt" và hiển thị "Chờ duyệt cấp `k+1`".
6. Nếu ở cấp `k+1` không tồn tại tài khoản nào thỏa bước 2 đến bước 4, hồ sơ dừng ở "Chờ duyệt cấp `k+1`" theo R-M4-10.

### 3.4 Mã giả

```text
ham xac_dinh_cap_va_vai_tro(hanh_dong, C3, C2, P_05):
    muc_san = 2 neu (hanh_dong.co_thay_doi_so_sach == 1
                     hoac hanh_dong.so_tien_thuc_thi_vnd > P_05) nguoc_lai 1
    dong = dong dau tien trong C3.tang_cua_hang
           thoa (dong.co_thay_doi_so_sach == hanh_dong.co_thay_doi_so_sach
                 va dong.thoa_nguong(hanh_dong.so_tien_thuc_thi_vnd))
    neu dong rong: tra LOI_CAU_HINH_KHONG_PHU
    so_cap = max(muc_san, dong.so_cap)
    neu dong.vai_tro_cap co it hon so_cap phan tu: tra LOI_CAU_HINH_THIEU_VAI_TRO
    vai_tro = dong.vai_tro_cap[1..so_cap]
    voi moi vt trong vai_tro:
        neu Q3 khong thuoc C2.quyen_cua(vt): tra LOI_CAU_HINH_VAI_TRO_KHONG_Q3
    tra {so_cap, vai_tro, phien_ban: C3.phien_ban}

ham duyet_mot_cap(ho_so, tai_khoan, phien):
    neu Q3 khong thuoc phien.quyen: tra LOI_403_THIEU_Q3
    neu ho_so.trang_thai != CHO_DUYET: tra LOI_409_SAI_TRANG_THAI
    k = ho_so.so_cap_da_duyet + 1
    neu k > ho_so.so_cap_ap_dung: tra LOI_409_KHONG_CON_CAP
    neu ho_so.vai_tro_cap[k] khong thuoc phien.vai_tro: tra LOI_403_KHONG_DUNG_VAI_TRO
    neu tai_khoan.id thuoc ho_so.tai_khoan_da_duyet: tra LOI_403_TRUNG_TAI_KHOAN
    neu ho_so.so_cap_ap_dung >= 2 va k == ho_so.so_cap_ap_dung
       va tai_khoan.id thuoc ho_so.tai_khoan_lap_hoac_sua_nhap:
        tra LOI_403_NGUOI_SUA_NHAP_CAP_CUOI
    ghi nhat_ky(ho_so, tai_khoan, cap = k, ket_qua = DUYET, phien_ban = ho_so.matrix_version)
    ho_so.so_cap_da_duyet = k
    neu k == ho_so.so_cap_ap_dung:
        ho_so.trang_thai = DA_DUYET
    nguoc lai:
        ho_so.trang_thai = CHO_DUYET
        ho_so.hien_thi = "Cho duyet cap " + (k + 1)
    tra {cap_da_duyet: k, trang_thai: ho_so.trang_thai}
```

### 3.5 Áp dụng cho bốn tình huống demo

| Đơn · cửa hàng | Hành động | Mức sàn | Mức cửa hàng | Số cấp | Vai trò từng cấp | Diễn biến |
|---|---|---|---|---|---|---|
| ORD-00047 · MCH-018 | Đòi 418.460đ, không thay đổi sổ sách | 1 (≤ 1.000.000đ) | 1 | 1 | Cấp 1: Quản lý | Quản lý duyệt cấp 1 là người duyệt cấp cuối và gửi |
| ORD-00373 · MCH-011 | Hoàn 931.000đ cho khách (tiền của khách đang giữ 922.807đ; phí cổng 8.193đ không được hoàn), có thay đổi sổ sách | 2 (thay đổi sổ sách) | 2 | 2 | Cấp 1: Quản lý; cấp 2: Chủ cửa hàng | Quản lý duyệt cấp 1; Chủ cửa hàng dùng tài khoản khác duyệt cấp 2 và gửi |
| ORD-02186 · MCH-018 | IN_TRANSIT, 120.990đ đang về | Không thuộc ma trận M4 | Không thuộc ma trận M4 | 0 | Không có | Một người có Q3 xác nhận "chờ" trên SC-3 qua API M2 (`POST /api/v1/orders/ORD-02186/hold-confirmation`), không mở hồ sơ, không đi qua M4 |
| ORD-01646 · MCH-030 | Đòi 2.483.020đ, không thay đổi sổ sách | 2 (> 1.000.000đ) | 2 | 2 | Cấp 1: Quản lý; cấp 2: Chủ cửa hàng | Cửa hàng chỉ có một tài khoản được gán cả Quản lý và Chủ cửa hàng: duyệt được cấp 1; cấp 2 trùng tài khoản nên hồ sơ dừng ở "Chờ duyệt cấp 2", vẫn thuộc danh sách việc |

## 4. Dữ liệu vào

| Trường | Kiểu | Bắt buộc | Nguồn | Mô tả |
|---|---|---|---|---|
| `case_id` | chuỗi | có | M3 | Mã hồ sơ gắn đơn ngoại lệ. Cần xác nhận: dùng mã đơn làm `case_id` hay mã hồ sơ riêng (bên xác nhận: Backend) |
| `co_thay_doi_so_sach` | 0/1 | có | Nháp đã kiểm (M3) | 1 nếu hành động thay đổi sổ sách, gồm xóa nợ |
| `so_tien_thuc_thi_vnd` | số nguyên VND | có | Nháp đã kiểm (M3) | Số tiền hành động thực thi: 418.460đ với ORD-00047; 931.000đ với ORD-00373; 2.483.020đ với ORD-01646 |
| `loai_hanh_dong` | chuỗi | có | Nháp đã kiểm (M3) | Loại hành động. Cần xác nhận: danh mục mã loại hành động trong C3 (bên xác nhận: Backend) |
| `nguoi_lap_nhap_id` | chuỗi | có | M3 | Tài khoản lập nháp; với nháp do AI soạn thì lấy tài khoản dịch vụ AI |
| `nguoi_sua_nhap_ids` | mảng chuỗi | có | M3 | Các tài khoản đã sửa nháp |
| `trang_thai_ho_so` | chuỗi | có | M3 | Trạng thái hiện tại theo vòng đời hồ sơ |
| `so_cap_ap_dung`, `vai_tro_cap[]`, `matrix_version` | số, mảng chuỗi, chuỗi | có | M4 tính khi vào "Chờ duyệt" | Kết quả tra C3, chốt theo R-M4-16 |
| `tai_khoan_id`, `vai_tro[]`, quyền phiên | chuỗi, mảng | có | Phiên đăng nhập | Danh tính và quyền lấy từ phiên, không nhận từ client |
| `quyet_dinh` | `APPROVE` hoặc `REJECT` | có khi ghi quyết định | Người có Q3 | Gửi qua API `decisions` |
| `ly_do` | chuỗi | bắt buộc khi `REJECT` | Người có Q3 | Không rỗng |
| `cap` | số nguyên | có | Giao diện gửi kèm | Cấp người dùng đang thao tác; Backend đối chiếu với cấp kế tiếp |

## 5. Dữ liệu ra

| Trường | Kiểu | Mô tả |
|---|---|---|
| `so_cap_ap_dung` | số nguyên 1 hoặc 2 | Số cấp duyệt theo ma trận |
| `vai_tro_cap[]` | mảng chuỗi | Vai trò được duyệt của từng cấp, ví dụ `["Quản lý", "Chủ cửa hàng"]` |
| `matrix_version` | chuỗi | Phiên bản C3 tại thời điểm hồ sơ vào "Chờ duyệt" |
| `cap_da_duyet` | số nguyên | Cấp vừa được duyệt |
| `trang_thai_moi` | chuỗi | "Chờ duyệt", "Đã duyệt", "Đã gửi", "Đang theo dõi" hoặc "Phát hiện" |
| `nhan_trang_thai` | chuỗi | "Chờ duyệt cấp N" khi hồ sơ chưa đủ cấp |
| `ket_qua_gui` | chuỗi | Kết quả gửi tới bên thứ ba giả lập. Cần xác nhận: mã giao dịch và thời điểm do hệ thống giả lập trả về (bên xác nhận: Backend) |
| `nhat_ky` | bản ghi | Tài khoản, thời điểm, hồ sơ, cấp, hành động, kết quả, lý do; chỉ ghi thêm |

## 6. Ca biên và xử lý lỗi

| Tình huống | HTTP / mã lỗi | Xử lý | BR / quy tắc |
|---|---|---|---|
| Tài khoản không có Q3 gọi API duyệt, từ chối, gửi | 403 `PERMISSION_DENIED` (`details.required = Q3`) | Không đổi hồ sơ; ghi nhật ký lần bị chặn | BR-21, BR-33 |
| Tài khoản có Q3 nhưng không có vai trò của cấp hiện tại | 403 `PERMISSION_DENIED` (`details.required = Q3`, `details.role`) | Không đổi hồ sơ; ghi nhật ký | R-M4-05 |
| Tài khoản A đã duyệt cấp 1, tài khoản A duyệt tiếp cấp 2 (ORD-00373) | 403 `HARD_RULE_VIOLATION` (`details.rule = 2`) | Hồ sơ giữ "Chờ duyệt cấp 2"; ghi nhật ký lần bị chặn | R-M4-07 |
| Tài khoản B đã sửa nháp của hồ sơ cần 2 cấp, B duyệt cấp 2 | 403 `HARD_RULE_VIOLATION` (`details.rule = 3`) | Không ghi duyệt; ghi nhật ký | R-M4-08 |
| Cửa hàng chỉ có một tài khoản, hồ sơ cần 2 cấp (ORD-01646) | 200 ở lần duyệt cấp 1 | Hồ sơ dừng ở "Chờ duyệt cấp 2", vẫn trong danh sách việc; không có lỗi | R-M4-10 |
| Từ chối không kèm lý do hoặc lý do rỗng | 400 `VALIDATION_ERROR` | Không đổi trạng thái | R-M4-12 |
| Hồ sơ không ở "Chờ duyệt" | 409 `INVALID_STATE` | Không ghi duyệt | R-M4-11 |
| Gửi khi hồ sơ chưa "Đã duyệt" | 409 `INVALID_STATE` | Không gửi | R-M4-13 |
| Gửi bởi tài khoản không phải người duyệt cấp cuối | 403 `PERMISSION_DENIED` | Không gửi; ghi nhật ký | R-M4-13 |
| Tài khoản dịch vụ AI gọi API ghi của M4 | 403 `HARD_RULE_VIOLATION` (`details.rule = 1`) | Từ chối; ghi nhật ký | R-M4-06 |
| Xác nhận "chờ" cho khoản IN_TRANSIT | Không thuộc M4 | Thực hiện trên SC-3 (M3) qua `POST /api/v1/orders/{order_id}/hold-confirmation` (M2, UC-06); không mở hồ sơ | R-M4-15 |
| Số tiền thực thi đúng bằng 1.000.000đ, không thay đổi sổ sách | – | 1 cấp (điều kiện 2 cấp là "> 1.000.000đ") | R-M4-01 |
| Thay đổi sổ sách với số tiền nhỏ hơn hoặc bằng 1.000.000đ | – | 2 cấp (mọi thay đổi sổ sách) | R-M4-01 |
| Cấu hình C3 tầng cửa hàng thiếu dòng khớp hoặc thiếu vai trò một cấp | 422 `BUSINESS_RULE_VIOLATION` | Không vào "Chờ duyệt"; báo lỗi cấu hình | R-M4-04 |
| Lưu C3 nới lỏng hơn mức sàn | 422 `BUSINESS_RULE_VIOLATION` | Từ chối kèm lý do; giữ phiên bản cũ | R-M4-04 |
| Một tài khoản duyệt hai cấp khác nhau của cùng hồ sơ | 403 `HARD_RULE_VIOLATION` (`details.rule = 2`) | Chặn ở cấp sau; ghi nhật ký | R-M4-07 |

Bộ mã lỗi theo mục 13 quy ước; vi phạm luật cứng dùng `HARD_RULE_VIOLATION` với `details.rule` ghi số luật 1–5.

## 7. Giới hạn MVP

1. P0 đọc ma trận C3 và vai trò C2 từ bộ mẫu; không có màn hình sửa cấu hình (SC-13 thuộc module N, P1).
2. Chỉ hỗ trợ 1 hoặc 2 cấp theo bộ mẫu; không duyệt song song, không ủy quyền, không chuyển người duyệt.
3. Không gửi thông báo, không nhắc hạn duyệt.
4. Gửi tới bên thứ ba ở mức giả lập; không gọi dịch vụ ngoài.
5. Xác nhận "chờ" với IN_TRANSIT là thao tác của một người có Q3, không qua ma trận, không tạo cấp duyệt.
6. AI không có quyền gọi API ghi của M4.
7. Không có luồng AI riêng; M4 không có file `07_prompt.md`.
