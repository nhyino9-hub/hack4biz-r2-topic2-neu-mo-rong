# Kế hoạch giao việc cho agent GPT (research đã chốt, giai đoạn tiếp theo)

## Context
Research đã chốt và tách thành 2 file trong `research/`: `THI_TRUONG.md` (thị trường, đối thủ, VPBank Alternative, số liệu tài chính cho slide) và `KHACH_HANG_MUC_TIEU.md` (khách hàng mục tiêu, quy mô, persona, ca demo, việc còn mở). User đã gật đầu: khách hàng mục tiêu, các số chốt, tách 2 file. Hiện cần dàn ý BRD, chưa cần BRD hoàn chỉnh. Hạn nộp 23:59 23/12/2026.

## Bối cảnh GPT phải đọc (theo thứ tự)
1. `research/README.md`
2. `docs/KHACH_HANG_MUC_TIEU.md` và `docs/THI_TRUONG.md` (nguồn chính, không tự đổi phân khúc hay số chốt)
3. `BRD/00_dan_y_BRD.md` (dàn ý hiện có, giữ số mục và quy ước mã)
4. `De_bai_tieng_Viet.md`; tra thêm `research/04_kiem_chung.md` khi cần nguồn

## Quy tắc cho GPT
- Tiếng Việt, câu ngắn, bullet; không viết dài.
- Chỉ sửa đúng file được giao. Không sửa `docs/THI_TRUONG.md`, `docs/KHACH_HANG_MUC_TIEU.md`, `Hg/`, `De_bai_tieng_Viet.md`.
- Số thị trường chỉ lấy từ THI_TRUONG.md mục 1.1. Số lọc quy mô giữ nhãn [GIẢ ĐỊNH]. Không dùng số dataset giả làm số thị trường.
- Không bịa phí hay SLA VPBank; chưa có thì ghi "chưa công khai, hỏi VPBank".
- Chỗ không chắc ghi cuối file mục "Cần người xác nhận".

## Danh sách việc (2 việc, độc lập, chạy song song)
| # | Việc | File sửa/tạo | Đầu vào | Xong khi |
|---|---|---|---|---|
| G1 | Điền dàn ý BRD §2 (bối cảnh, quy mô, phát biểu vấn đề, ≥10 nỗi đau ND-xx theo dòng tiền) và §3 (phân khúc, loại trừ, persona) bằng bullet ngắn, link về hai file research | `BRD/00_dan_y_BRD.md` chỉ §2–3 | KHACH_HANG_MUC_TIEU.md, THI_TRUONG.md mục 1 | Mỗi ND có kênh, người chịu, nguồn; §3 có ≥4 nhóm loại trừ và 4 persona; không còn "..." ở §2–3 |
| G2 | Rà đồng bộ số liệu: tìm mọi chỗ trong `research/05–08` mâu thuẫn với bảng 1.1 của THI_TRUONG.md (31/32 tỷ USD, COD 16%/77,5%, 3,53 triệu hộ, "không công bố" biểu phí VPBank…) và ghi thành danh sách | `research/_ra_soat/mau_thuan.md` (file mới, không sửa file nguồn) | THI_TRUONG.md, 05–08, 04 | Bảng: file, dòng, nội dung lệch, số đúng theo bản chốt |

## Thứ tự và thời gian
- Giao G1 và G2 cùng lúc.
- Claude rà kết quả, rồi sửa các mâu thuẫn G2 tìm ra (trong 05–08 chỉ thêm dòng "bản nháp, xem THI_TRUONG.md").

## Kiểm tra đầu ra (Claude làm khi nhận)
- Grep "...", "BR-0x", "TODO" trong phần GPT sửa: không còn.
- Mỗi con số thị trường trong §2–3 BRD trùng với THI_TRUONG.md mục 1.1.
- G2: mở 3 dòng ngẫu nhiên xác nhận đúng chỗ lệch.
- Link tương đối trong các file mới mở được.

## Prompt mẫu giao cho GPT
> Bạn là BA hỗ trợ đội thi Hack4Biz 2026 Vòng 2 (AI Merchant Revenue Assurance Agent). Đọc `research/README.md`, `docs/KHACH_HANG_MUC_TIEU.md`, `docs/THI_TRUONG.md`, `BRD/00_dan_y_BRD.md` theo thứ tự đó. Thực hiện việc **G<số>** ở bảng trong kế hoạch, tuân thủ "Quy tắc cho GPT". Chỉ ghi vào file được chỉ định. Cuối cùng liệt kê chỗ không chắc.
