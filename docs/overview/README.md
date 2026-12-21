# overview

Nhìn tổng thể trong năm file:

| File | Trả lời câu hỏi |
|---|---|
| 01_buc_tranh_he_thong | Ai dùng, dữ liệu từ đâu, hệ thống gồm những lớp nào, luồng chạy ra sao (có sơ đồ) |
| 02_chuc_nang_scope_uu_tien | Có những chức năng nào, tầng P0/P1/P2, ưu tiên, trong và ngoài MVP, nhóm nào làm |
| 03_theo_doi_san_pham_nop | 11 sản phẩm đề bài bắt nộp: ai làm, đến đâu |
| 04_vai_tro_ai | AI ở đâu trong hệ thống, giá trị cụ thể của AI: nguyên tắc, luồng, số thao tác, chỉ số, chi phí |
| 05_api_mot_trang | API Specification một trang khớp Backend: quy ước, endpoint theo trạng thái (đã có code, hợp đồng v0.2, đề xuất v0.3), mã lỗi |

Cấu trúc docs/:

```
docs/
├─ overview/    thư mục này
├─ functions/   mỗi module một thư mục, một PR (M1 đến M6 và N)
├─ shared/      dùng chung: phương pháp, quy tắc và tham số, truy vết, phụ lục, tình huống demo
├─ brd/         BRD bản hiện hành BRD_DOSANA_v1.1.md (bản v1.0 giữ để đối chiếu), dàn ý, biên bản chốt
├─ de-bai/      đề bài tiếng Việt
└─ research/, slides/   nội bộ
```

Quy ước PR: một PR chỉ động vào một thư mục module trong `functions/`; thứ dùng chung đặt ở `shared/`.
