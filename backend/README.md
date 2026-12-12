# Backend — B1 Reconciliation Engine

Python backend cho bài AI Merchant Revenue Assurance. Engine, loader và test chỉ dùng thư viện chuẩn; FastAPI/Pydantic/uvicorn được khai báo sẵn cho API ở gate sau.

## Dataset

Dataset thô nằm ngoài Git. Mặc định engine đọc `backend/data` và có thể đổi bằng biến môi trường:

```bash
export B1_DATASET_DIR=/duong/dan/toi/backend/data
```

Cấu trúc mong đợi:

```text
backend/data/
  data/revenue_assurance.sqlite     # mở read-only, mode=ro
  reference/*.csv
  practice_set/practice_t2_payouts.csv
```

SQLite được mở read-only. Engine không sửa bảng nguồn và không ghi đè dữ liệu gốc.

## Chạy một lệnh

```bash
cd backend
python3 -m app.cli practice
```

Lệnh này load đủ 18 bảng, kiểm tra số dòng (40 merchants, 2400 sales orders), in báo cáo quarantine, rồi chạy tập luyện tập 50 đơn và in diff nếu sai. Exit code khác 0 khi quarantine có dòng critical hoặc practice không đạt 50/50 net và 50/50 date.

Chỉ kiểm tra dataset:

```bash
python3 -m app.cli check-dataset
```

## Chạy test

```bash
cd backend
python3 -m unittest discover -s tests -v
```

## Phạm vi hiện tại

- Gate 0: `CONTRACT.md`, `data-manifest.json`, gitignore, README.
- Gate 1: loader SQLite read-only, parser nghiêm, quarantine, kiểm tra 18 bảng.
- Gate 2: domain money/calendar/contracts/payout và practice test 50/50.

Chưa gồm reconciliation đa bảng, root cause, exposure, KPI, persistence và API.
