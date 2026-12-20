Bản đề xuất của BA ngày 19/12/2026 cho mục Testing trong README.md (nhánh `develop`). Dev dán từ mục "## Testing" trở xuống, điền commit hash và đánh dấu trạng thái sau khi chạy.

## Testing

### Cách chạy kiểm thử

Nguồn: `docs/HUONG_DAN_CHAY_VA_TEST.md` (nhánh `develop`).

| Phần | Lệnh | Kết quả mong đợi |
|---|---|---|
| Backend – cài đặt | `cd backend`, tạo và bật `.venv`, `pip install -e ".[dev]"` | Cài đủ phụ thuộc, gồm `tzdata` cho Windows. |
| Backend – chạy đối soát | `python -m app.cli run` | Đọc 18 bảng, 40 cửa hàng, 2.400 đơn; ghi `backend/.local/reconciliation.sqlite`; in phân bố nguyên nhân gốc, tổng exposure và 4 đơn demo. |
| Backend – kiểm phụ | `python -m app.cli check-dataset`, `python -m app.cli practice`, `python -m app.cli demo` | Theo tài liệu. |
| Backend – bật API | `python -m app.cli serve` | API tại `http://127.0.0.1:8000`; `/health` trả `{"status": "ok"}`. |
| Backend – kiểm thử tự động | `python -m unittest discover -s tests -v` | 85 tests: có `backend/data/` thì 85 pass; không có thì 76 pass, 9 integration tests tự `skipped`. |
| AI | Cần xác nhận: lệnh chạy (Dev) | Tài liệu không nêu lệnh kiểm thử riêng cho dịch vụ AI. |
| Frontend – cài đặt | `cd frontend`, `npm ci` | Cài thư viện Frontend. |
| Frontend – kiểm thử tự động | `npm test` | 37 unit tests: KPI, dòng tiền, Consent Gate, duyệt, CSV check, API client. |
| Frontend – lint | `npm run lint` | 0 lỗi (oxlint). |
| Frontend – build | `npm run build` | Kiểm TypeScript; đóng gói production vào `frontend/dist/`. |

Ghi chú: Mock Mode là `npm run dev` (chỉ cần Node.js 20+, dữ liệu mẫu trong `frontend/public/mock/`). Live API Mode đặt `VITE_API_URL` trỏ `http://127.0.0.1:8000/api` rồi `npm run dev`.

### Commit kiểm thử

- `Commit: <điền hash>`
- Hash là commit trên nhánh `develop` dùng cho cả mã nguồn nộp và video demo; video 3–5 phút quay từ đúng commit này và nêu hash (đề bài mục 8, sản phẩm 9, 10, 11).
- Ngày đánh giá chuẩn: 02/12/2026 (P-01).
- Mốc mô phỏng: 04/12/2026 (T3, `mode = simulation`).
- Quyết định chốt ngày 19/12/2026: `ORD-00047` một người duyệt (Quản lý) rồi Gửi; `ORD-00373` hai người khác nhau; `ORD-02186` không mở hồ sơ, không khiếu nại, xác nhận "chờ"; `ORD-01646` dừng ở "Chờ duyệt cấp 2".
- Vai trò demo qua header `X-Demo-Actor-Id` và `X-Demo-Role`: `SUBMITTER` = Kế toán (Q2); `APPROVER_L1` = Quản lý (Q3); `APPROVER_L2` = Chủ cửa hàng (Q3, Q5). API ghi kèm `Idempotency-Key` và `expected_version` (submit, approve, reject).

### Bốn tình huống demo

Nguồn số liệu: đề bài mục 7; BRD Phụ lục B.1; `docs/wireframe/00_kien_truc_thong_tin.md` mục 5; `docs/functions/M2_doi_soat/08_chay_tu_dong_va_canh_bao.md`. Màn hình SC theo kiến trúc thông tin.

| Mã | Đơn | Cửa hàng | Bước thao tác (màn hình, vai trò demo `X-Demo-Role`) | Kết quả mong đợi (số tiền, nguyên nhân, trạng thái, số cấp duyệt) | Trạng thái (Đạt/Chưa) |
|---|---|---|---|---|---|
| TS-1 Tiền có nguy cơ | `ORD-00047` | `MCH-018` | SC-0: chọn cửa hàng `MCH-018`.<br>SC-2: mở `ORD-00047`.<br>SC-3: AI L1 tự chạy; `APPROVER_L1` (Quản lý, Q3) bấm [Duyệt].<br>SC-4: người duyệt cấp cuối (Quản lý, Q3) bấm [Gửi]. | `COD_NOT_REMITTED`; COD quá hạn, hạn 15/09/2026.<br>Cần thu 418.460đ; sao kê 300.000đ; còn thiếu 118.460đ.<br>418.460đ ≤ 1.000.000đ và không đổi sổ sách nên 1 cấp duyệt (Quản lý, Q3).<br>Sau Duyệt: Đã duyệt (1/1); sau Gửi: Đã gửi, Đang theo dõi.<br>AI không duyệt, không gửi. | Chưa đánh dấu |
| TS-2 Tiền của khách hàng | `ORD-00373` | `MCH-011` | SC-0: chọn cửa hàng `MCH-011`.<br>SC-2: mở `ORD-00373`.<br>SC-3: AI L1 tự chạy; `APPROVER_L1` (Quản lý) duyệt cấp 1.<br>SC-4: `APPROVER_L2` (Chủ cửa hàng, tài khoản khác) duyệt cấp 2.<br>SC-4: `APPROVER_L2` bấm [Gửi]. | `DUPLICATE_CAPTURE`; thu hai lần 931.000đ; hoàn khách 931.000đ; tiền của khách đang giữ 922.807đ.<br>Hoàn tiền làm đổi sổ sách nên 2 cấp duyệt: cấp 1 Quản lý, cấp 2 Chủ cửa hàng, hai người khác nhau.<br>Sau cấp 1: Chờ duyệt cấp 2 (1/2); đủ 2 cấp: Đã duyệt; sau Gửi: Đã gửi.<br>AI không duyệt, không gửi. | Chưa đánh dấu |
| TS-3 Không mất, không đòi | `ORD-02186` | `MCH-018` | SC-0: chọn cửa hàng `MCH-018`.<br>SC-2: mở `ORD-02186` tại ngày đánh giá chuẩn 02/12/2026.<br>SC-3: AI L1 tự chạy; `APPROVER_L1` (Q3) xác nhận "chờ" tại SC-3, không qua SC-4.<br>F-28: `SUBMITTER` (Q2) bấm [Chạy hằng ngày] với `mode = simulation`, `eval_date = 04/12/2026`; mở cảnh báo AL-02 trên chuông. | 02/12/2026: `IN_TRANSIT`, GHTK, 120.990đ; dự kiến 02/12/2026, hạn 03/12/2026; hiển thị "Đang về – trong hạn".<br>Không mở hồ sơ, khóa khiếu nại, không khiếu nại; không cấp duyệt; ghi nhận xác nhận "chờ" của Q3.<br>04/12/2026 (mô phỏng): chuyển "Quá hạn" từ 04/12/2026; sinh AL-02 mức Trung bình (120.990đ < 1.000.000đ); kết quả gắn nhãn "Mô phỏng", không ghi đè chế độ chuẩn 02/12/2026. | Chưa đánh dấu |
| TS-4 Tự chọn: hộ một tài khoản | `ORD-01646` | `MCH-030` | SC-0: chọn cửa hàng `MCH-030` (hộ một tài khoản).<br>SC-2: mở `ORD-01646`.<br>SC-3: AI L1 tự chạy; `APPROVER_L1` (Quản lý) duyệt cấp 1.<br>SC-4: xem hồ sơ ở "Chờ duyệt cấp 2"; chưa có cấp 2 duyệt. | 2.483.020đ; trên 1.000.000đ nên cần 2 cấp duyệt.<br>Sau cấp 1: dừng ở "Chờ duyệt cấp 2" (1/2).<br>Chưa Gửi; AI không duyệt, không gửi.<br>Cần xác nhận: mã nguyên nhân gốc theo dữ liệu. | Chưa đánh dấu |

### Góc nhìn cửa hàng

Nguồn: BRD Phụ lục B.1; `docs/wireframe/00_kien_truc_thong_tin.md` mục 4 và 5.

**`MCH-018` – Organic Góc Bếp**

| Màn hình | Số liệu / nội dung mong đợi |
|---|---|
| SC-1 Tổng quan cửa hàng | 6 chỉ số theo kênh; bản đồ tiền theo bên giữ; tiền đang rủi ro có `ORD-00047` 418.460đ (`COD_NOT_REMITTED`, quá hạn); không gồm `ORD-02186` 120.990đ (`IN_TRANSIT` còn trong hạn). |
| SC-2 Việc cần xử lý | `ORD-00047` (`COD_NOT_REMITTED`, 418.460đ, Quá hạn); `ORD-02186` ("Trong hạn – Chưa tới hạn, không đòi" tại 02/12/2026). Sau lần chạy mô phỏng 04/12/2026, `ORD-02186` chuyển "Quá hạn" và vào diện cần xử lý. |
| SC-5 Kênh thu và phương án VPBank | 6 chỉ số theo kênh; điểm kênh; kết luận giữ, đổi, thêm, bỏ; dòng COD và sàn theo BR-24 v1.1; phương án VPBank khi đủ điều kiện (đề bài mục 6.3). |

**`MCH-011` – Denim Dust Studio**

| Màn hình | Số liệu / nội dung mong đợi |
|---|---|
| SC-1 Tổng quan cửa hàng | 6 chỉ số theo kênh; bản đồ tiền theo bên giữ; `ORD-00373` (`DUPLICATE_CAPTURE`, 931.000đ); tiền của khách đang giữ 922.807đ. |
| SC-2 Việc cần xử lý | `ORD-00373` ở nhóm ưu tiên 1 (tiền của khách); hai giao dịch 931.000đ; hành động đề xuất hoàn tiền cho khách 931.000đ. |
| SC-5 Kênh thu và phương án VPBank | 6 chỉ số theo kênh; điểm kênh; kết luận giữ, đổi, thêm, bỏ; dòng COD và sàn theo BR-24 v1.1; phương án VPBank khi đủ điều kiện (đề bài mục 6.3). |

### Ca biên và kiểm soát

Nguồn: BRD Phụ lục B.1; `docs/functions/M2_doi_soat/08_chay_tu_dong_va_canh_bao.md` (AC-28-xx); `docs/overview/05_api_mot_trang.md`.

| Mã | Ca | Cách kiểm | Kết quả mong đợi |
|---|---|---|---|
| EB-01 | Tiền đang về trong hạn không bị coi là mất | `MCH-018`, `ORD-02186`, ngày đánh giá 02/12/2026; mở SC-3, SC-11; chạy hằng ngày chế độ chuẩn. | Hiển thị "Đang về – trong hạn"; không sinh AL-02, AL-03, AL-04; không nằm trong `total_at_risk_vnd`; không ghi "mất" (AC-28-02, AC-28-04). |
| EB-02 | Một người không duyệt hai cấp (`DUPLICATE_APPROVER`) | `ORD-00373`; `APPROVER_L1` duyệt cấp 1, rồi gọi tiếp `POST /api/proposals/{action_id}/approve` bằng cùng tài khoản cho cấp 2. | 403 `DUPLICATE_APPROVER`; cấp 2 phải là tài khoản khác. |
| EB-03 | Người đã sửa nháp không duyệt cấp cuối (`SELF_APPROVAL_FORBIDDEN`) | Người có Q2 sửa nháp rồi gọi duyệt cấp cuối `POST /api/proposals/{action_id}/approve` bằng cùng tài khoản. | 403 `SELF_APPROVAL_FORBIDDEN`; cấp cuối phải là người khác. |
| EB-04 | Thiếu quyền (`ROLE_FORBIDDEN`) | Tài khoản không có quyền gọi API ghi (BRD Phụ lục B.1); `X-Demo-Role` RM gọi API ghi. | 403 `ROLE_FORBIDDEN`; không thay đổi dữ liệu. |
| EB-05 | Truy cập cửa hàng khác (`NOT_FOUND`) | Tài khoản `MCH-018` gọi `GET /api/orders/ORD-00373` hoặc API của `MCH-011`; xem chuông, cảnh báo, bản tin. | 404 `NOT_FOUND`; không trả dữ liệu `MCH-011` (AC-28-06). |
| EB-06 | Thu hồi đồng ý thì AI dừng (`CONSENT_REVOKED`) | Bật đồng ý `ai_explanation` bằng `PUT /api/merchants/{merchant_id}/consent`, mở hồ sơ; thu hồi đồng ý rồi gọi `POST /api/orders/{order_id}/explain`. | 403 `CONSENT_REVOKED`; AI dừng; số liệu của luật vẫn hiện; có dòng nhật ký. |
| EB-07 | AI không phản hồi (`AI_UNAVAILABLE`) | Tắt dịch vụ AI hoặc giả lập timeout; mở SC-3 và chạy hằng ngày. | 503 `AI_UNAVAILABLE`; hồ sơ, số liệu luật, cảnh báo, bản tin vẫn hiện; nháp và tóm tắt ghi không có (AC-28-12); không ghi "mất" cho khoản `IN_TRANSIT`. |
| EB-08 | Đầu ra AI lệch số | Giả lập đầu ra AI lệch số tiền hoặc ngày so với kết quả luật. | Đầu ra AI bị bỏ; thay bằng mẫu theo luật; cờ `fallback_used`; số hiển thị đúng số của luật. |
| EB-09 | Dữ liệu người mua bị che trong prompt và log | Gọi `GET /api/orders/ORD-00047`; xem prompt gửi AI, log, nhật ký kiểm toán, bản tin. | Không có tên, số điện thoại, địa chỉ, số tài khoản người mua; `buyer_data_masked = true` (AC-28-05). |
| EB-10 | Nạp lại cùng tệp không cộng đúp | Chạy lại `python -m app.cli run` lần 2; gọi lại `POST /api/merchants/{merchant_id}/imports` cùng tệp (lộ trình). | 2.400 kết quả và tổng exposure không nhân đôi; không tạo bản ghi trùng; chạy lại cùng ngày không tạo cảnh báo trùng (AC-28-08). MVP: nút gửi tệp CSV đang khóa (P1); kiểm bằng lệnh CLI. |
| EB-11 | F-28: ngày 04/12/2026 `ORD-02186` chuyển quá hạn và sinh AL-02 | `MCH-018`; `SUBMITTER` (Q2) gọi `POST /api/merchants/{merchant_id}/daily-runs` với `eval_date = 2026-12-04`, `mode = simulation`, `overwrite_standard = false`. | `ORD-02186` chuyển "Quá hạn" từ 04/12/2026; sinh AL-02 mức Trung bình; kết quả gắn nhãn "Mô phỏng"; kết quả chuẩn 02/12/2026 không đổi (AC-28-03). |
| EB-12 | Nguồn dữ liệu lỗi | Giả lập bộ kết nối lỗi nguồn GHTK; chạy hằng ngày khi đã có kết quả 02/12/2026. | Đúng một AL-00 cho người có Q2; `failed_sources = ["GHTK"]`; giữ kết quả, cảnh báo, bản tin lần chạy trước; không đối soát trên dữ liệu thiếu (AC-28-07). |
| EB-13 | Cảnh báo mô phỏng chỉ đọc; không ghi đè chế độ chuẩn | Gọi `PATCH /api/alerts/{alert_id}` trên cảnh báo mô phỏng; gọi `daily-runs` với `overwrite_standard = true`. | 409 `STATE_CONFLICT`; không đổi dữ liệu chuẩn (AC-28-11). |
| EB-14 | Ngưỡng cảnh báo | Hồ sơ có `open_exposure_vnd` = 2.483.020đ; hồ sơ `IN_TRANSIT` 0đ; giảm ngưỡng cấu hình về 500.000đ. | 2.483.020đ sinh AL-04 mức Trung bình cho Quản lý; 0đ không sinh; hạ ngưỡng thì 418.460đ sinh AL-04 mà không sửa mã; nâng ngưỡng hoặc giảm cấp so với mức sàn bị từ chối (AC-28-10; BRD Phụ lục B.1). |

Lưu ý ánh xạ mã lỗi theo `docs/overview/05_api_mot_trang.md`: 403 `PERMISSION_DENIED` → `ROLE_FORBIDDEN`; 409 `INVALID_STATE` → `STATE_CONFLICT` / `PROPOSAL_STALE` / `ORDER_IN_TRANSIT_LOCKED`; 403 `HARD_RULE_VIOLATION` luật cứng 2 → `DUPLICATE_APPROVER`; luật cứng 3 → `SELF_APPROVAL_FORBIDDEN`; 403 `CROSS_TENANT_DENIED` → 404 `NOT_FOUND`; 403 `CONSENT_REQUIRED` → `CONSENT_REQUIRED` / `CONSENT_REVOKED`; 401 `UNAUTHENTICATED` → `ACTOR_REQUIRED`; 422 `VALIDATION_ERROR` → lỗi dữ liệu; khung lỗi API ghi `{"detail": {"code", "message"}}`. Trạng thái endpoint theo `docs/overview/05_api_mot_trang.md`: `GET /api/orders/{order_id}` CODE; `POST /api/proposals/{action_id}/approve`, `reject`, `submit`, `send` HĐ; `POST /api/merchants/{merchant_id}/daily-runs`, `GET .../alerts`, `PATCH /api/alerts/{alert_id}` V0.3; imports LT.

### Tự động hóa

- `docs/HUONG_DAN_CHAY_VA_TEST.md` (nhánh `develop`) chỉ nêu lệnh kiểm thử, không nêu tên file test. Cần xác nhận (Dev): danh sách file test cụ thể.
- Backend: `python -m unittest discover -s tests -v`; 85 tests, gồm 76 unit tests và 9 integration tests phụ thuộc `backend/data/`.
- Frontend: `npm test`; 37 unit tests cho KPI, dòng tiền, Consent Gate, duyệt, CSV check, API client.
- AI: chưa có lệnh kiểm thử riêng trong tài liệu. Cần xác nhận (Dev).
- Kiểm thử thủ công: 8 case Happy Case (mục 4 của tài liệu hướng dẫn); Case 8 chỉ chạy ở Live API Mode. Bảng 4 tình huống ở trên là kịch bản kiểm thử demo.
