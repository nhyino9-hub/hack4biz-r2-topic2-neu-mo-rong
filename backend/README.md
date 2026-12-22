# Backend — B1 Reconciliation Engine

Python backend cho bài AI Merchant Revenue Assurance. Engine, loader, persistence và test dùng thư viện chuẩn; API dùng FastAPI/Pydantic/uvicorn.

B1 là hệ thống bằng chứng (proof machine), không phải dashboard script: mỗi đơn có expected money, actual money, signed exposure, root cause, evidence, owner, priority, approval level và rule version. B1 chỉ đề xuất — không hoàn tiền, không ghi sổ, không đòi tiền tự động.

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

SQLite nguồn được mở read-only. Engine không sửa bảng nguồn. Output ghi ra database riêng:

```text
backend/.local/reconciliation.sqlite   # gitignored
```

## Chạy một lệnh

```bash
cd backend
python3 -m app.cli run
```

Lệnh `run` thực hiện ingest → reconcile → KPI → persist → report:

- load đủ 18 bảng, kiểm tra 40 merchants / 2400 sales orders,
- chạy reconciliation cho toàn bộ 2400 đơn,
- tính KPI merchant/channel, ageing, non-revenue summary,
- ghi kết quả idempotent vào `backend/.local/reconciliation.sqlite`,
- in phân bố root cause, exposure, unmatched queues và 4 đơn demo.

Output tables: `import_batches`, `reconciliation_results`, `evidence_links`, `merchant_channel_kpis`, `merchant_ageing`, `non_revenue_summary`, `action_proposals`. Các bảng `audit_logs`, `merchant_consents`, `ai_analyses` được tạo rỗng cho B2/B3; B1 không bịa dữ liệu audit/consent/AI.

Chạy lại `run` không nhân đôi results/evidence/proposals và không đổi totals (key `order_id + rule_version + as_of_date`).

## API

```bash
cd backend
python3 -m app.cli serve            # http://127.0.0.1:8000
python3 -m app.cli serve --port 9000
# hoặc
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Endpoints:

```text
# Public (không cần X-Session-Token)
GET  /health
POST /api/auth/demo
POST /api/auth/google
GET  /api/auth/config
POST /api/integrations/zalo/webhook           # xác thực bằng X-Bot-Api-Secret-Token

# Bắt buộc header X-Session-Token (trả về 401 nếu thiếu hoặc token không hợp lệ)
GET  /api/merchants
GET  /api/merchants/{merchant_id}/dashboard
GET  /api/merchants/{merchant_id}/orders
GET  /api/orders/{order_id}
GET  /api/merchants/{merchant_id}/audit-logs   # [] trong B1
GET  /api/merchants/{merchant_id}/consent      # PENDING trong B1
POST /api/orders/{order_id}/explain
POST /api/orders/{order_id}/draft
POST /api/orders/{order_id}/vpbank-suggestion
POST /api/merchants/{merchant_id}/vpbank-advisory
POST /api/merchants/{merchant_id}/period-summary
POST /api/merchants/{merchant_id}/cashflow-summary
POST /api/assistant/query
GET  /api/assistant/investigations/{investigation_id}
```

Mọi endpoint đọc dữ liệu, AI và vận hành dưới `/api/*` (trừ các endpoint public liệt kê ở trên) đều bắt buộc header `X-Session-Token` (lấy qua `POST /api/auth/demo` hoặc `POST /api/auth/google`) và trả về HTTP `401` nếu thiếu hoặc không hợp lệ. Toàn bộ endpoint AI (bao gồm cả `GET /api/assistant/investigations/{investigation_id}`) luôn kiểm tra đồng thuận (consent) từ database (fail-closed `403` khi `PENDING`, `REVOKED` hoặc khi tra cứu consent lỗi) và không tin giá trị consent hay `actor_role` do client gửi lên.

Ví dụ gọi bằng `curl`:

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/demo \
  -H "Content-Type: application/json" \
  -d '{"profile":"merchant_owner"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['session_token'])")

curl -s http://127.0.0.1:8000/api/merchants -H "X-Session-Token: $TOKEN"
curl -s http://127.0.0.1:8000/api/merchants/MCH-018/dashboard -H "X-Session-Token: $TOKEN"
```

Field JSON khớp `frontend/src/domain/types.ts` và `frontend/src/infrastructure/httpRevenueRepository.ts`. Chạy `run` trước khi `serve` để có output database. PII (tên khách/người trả, SĐT, số tài khoản) không được trả về hoặc ghi log. Tenant isolation theo `merchant_id` ở các endpoint merchant.

Frontend dùng `VITE_API_URL` trỏ tới API, ví dụ:

```bash
export VITE_API_URL=http://127.0.0.1:8000/api
```

## Kiểm tra dataset / công thức

```bash
cd backend
python3 -m app.cli check-dataset   # chỉ load và kiểm tra 18 bảng
python3 -m app.cli practice        # practice 50/50 net + date
python3 -m app.cli reconcile       # chạy engine, in phân bố + unmatched queues
python3 -m app.cli demo            # 4 đơn demo
```

## Chạy test

```bash
cd backend
python3 -m unittest discover -s tests -v
```

## Phạm vi B1 (hoàn tất)

- Gate 0: `CONTRACT.md`, `data-manifest.json`, gitignore, README.
- Gate 1: loader SQLite read-only, parser nghiêm, quarantine, kiểm tra 18 bảng.
- Gate 2: domain money/calendar/contracts/payout và practice 50/50.
- Gate 3: trusted-key joins, evidence, actual money, tách adjustment/non-revenue.
- Gate 4: decision table 22 root causes, exposure, priority, approval.
- Gate 5: 21 worked examples, synthetic ORDER_MAPPING_ERROR, 4 đơn demo.
- Gate 6: output SQLite idempotent, KPI merchant/channel, ageing, non-revenue, FastAPI read API.
- Gate 7: invariant test toàn bộ — 2400 results, 40 merchants, KPI khớp results, ageing khớp positive overdue exposure, rerun idempotent, API smoke, không PII.
