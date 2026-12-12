# Quan sát từ bộ dữ liệu giả lập (KHÔNG phải số liệu thị trường)

> Nguồn: `Hg/.../data/revenue_assurance.sqlite` do BTC cấp. Dữ liệu giả, ngoại lệ được cố tình tăng. Chỉ dùng để kiểm tra phân khúc có khớp demo không, **không dùng làm bằng chứng thị trường**.

| Quan sát | Số liệu |
|---|---|
| Số cửa hàng | 40 = 24 công ty (7 vừa, 17 nhỏ) + 16 hộ kinh doanh (12 siêu nhỏ, 4 nhỏ) |
| Có kênh online (WEB hoặc sàn) | Công ty 19/24, hộ 7/16 |
| Có app giao đồ ăn (Grab/ShopeeFood) | Công ty 3/24, hộ 4/16 |
| Bán từ 3 kênh trở lên | Công ty 12/24, hộ 6/16 |
| Chỉ bán tại quầy (POS) | Công ty 4, hộ 5 |
| Có giao hàng COD | Công ty 19, hộ 3 |
| Đơn theo kênh (2.400) | POS 48,8%, WEB 21,5%, Shopee 8,2%, TikTok 7,0%, ShopeeFood 5,1%, Lazada 4,7%, Grab 4,7% |
| Giá trị khách trả theo kênh | POS 530 tr, WEB 467 tr, Shopee 212 tr, TikTok 169 tr, Lazada 119 tr, SFood 22 tr, Grab 19 tr |
| Dòng sao kê không phải doanh thu (lãi, phí TK, góp vốn) | 284 |
| **MCH-018** Organic Góc Bếp | Công ty nhỏ, tạp hóa; kênh POS + WEB; thu qua tiền mặt, thẻ OnePay, MoMo, ZaloPay, VietQR, VNPAY, chuyển khoản, **COD (J&T, GHN, GHTK)** |
| **MCH-011** Denim Dust Studio | Công ty vừa, thời trang; kênh WEB + Shopee + TikTok; thu qua sàn, MoMo, VietQR, thẻ, VNPAY, COD |

**Ràng buộc với việc chọn phân khúc:** cả hai cửa hàng demo bắt buộc đều là **công ty bán đa kênh có online và COD**. Phân khúc nào loại công ty, hoặc chỉ bán tại quầy, sẽ không khớp demo.
