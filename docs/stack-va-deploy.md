# Stack và deploy (chốt 14/12/2026)

| Phần | Công nghệ | Deploy | Thư mục |
|---|---|---|---|
| Frontend | Vite + React 19 + TS | Vercel | `frontend/` |
| Backend | Python, FastAPI | Vercel hoặc Render | `backend/` |
| AI | Python, FastAPI | Render | `ai/` |
| Database | SQLite (máy local) | Neon (Postgres) | |

Luồng gọi: trình duyệt → Frontend (Vercel) → Backend → Database (Neon); Backend → AI (Render) khi cần đề xuất. Frontend **không** gọi thẳng AI hay database.

API giữa frontend và backend theo `backend/CONTRACT.md` (mục 12 ánh xạ trực tiếp sang `frontend/src/domain/types.ts` và `frontend/src/infrastructure/httpRevenueRepository.ts`).

## Cần chốt trong team

1. **SQLite vs Neon.** Neon là Postgres, không phải SQLite. SQLite chỉ dùng chạy local: trên Vercel ổ đĩa chỉ đọc (trừ `/tmp`, mất sau mỗi lần gọi), trên Render free ổ đĩa bị xóa mỗi lần deploy. Đề xuất: backend dùng SQLAlchemy/SQLModel, đọc `DATABASE_URL`; local `sqlite:///./dev.db`, production chuỗi Neon (`postgresql://...?sslmode=require`, dùng chuỗi **pooled** nếu backend chạy trên Vercel). Tránh câu SQL riêng của SQLite.
2. **Backend lên Vercel hay Render.** Vercel: không ngủ, nhưng mỗi request là serverless (cold start, giới hạn kích thước gói, không chạy tác vụ nền). Render free: ngủ sau ~15 phút không dùng, lần gọi đầu chờ khoảng 30–60 giây. Chốt một nơi trước ngày demo; nếu Render thì nhờ người gọi thử 1 lần trước khi trình bày.
3. **AI trên Render free cũng ngủ.** Backend gọi AI nên đặt timeout dài (≥ 60 giây) và trả lỗi rõ ràng, đừng để frontend treo.

## Frontend (Sơn) — cần team báo lại

**Backend báo cho frontend:**
- [ ] URL public của backend (vd. `https://h4b-api.onrender.com`).
- [ ] Đường dẫn dưới prefix `/api/*` theo `backend/CONTRACT.md` (`/api/merchants`, `/api/merchants/{id}/dashboard`, `/api/merchants/{id}/orders`, `/api/orders/{id}`, `/api/merchants/{id}/audit-logs`, `/api/merchants/{id}/consent`), không dấu `/` cuối, danh sách trả **mảng trần**, tiền là số nguyên VND, trường trống trả `null`.
- [ ] Lỗi theo dạng chuẩn FastAPI `{ "detail": "..." }`, `404` khi không tìm thấy, `503` khi chưa khởi tạo DB.
- [ ] Endpoint ghi (phần B: duyệt 2 cấp…) khi nào xong, để frontend bỏ mock.

**Backend cần bật (nếu frontend gọi thẳng URL backend):** CORS cho domain frontend trên Vercel, kể cả bản preview:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_origin_regex=r"https://.*\.vercel\.app",  # thu hẹp lại theo tên project khi đã có
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
```

**Cách frontend nối backend (đề xuất, khỏi lo CORS):** Vercel chuyển tiếp `/api/*` sang `/api/*` của backend (giữ nguyên prefix `/api` vì FastAPI gắn các route dưới `/api/...`). Thêm `frontend/vercel.json` khi có URL backend:

```json
{ "rewrites": [{ "source": "/api/:path*", "destination": "https://<URL-backend>/api/:path*" }] }
```

và đặt biến `VITE_API_URL=/api` trên Vercel. Nếu không dùng rewrite thì đặt `VITE_API_URL=https://<URL-backend>/api` và cấu hình `CORS_ORIGINS` ở backend (backend đọc biến môi trường `CORS_ORIGINS`, ngăn cách bằng dấu phẩy).

**Cấu hình project Vercel cho frontend:**
- Root Directory: `frontend`; Framework: Vite; Build: `npm run build`; Output: `dist`; Node 22.
- `VITE_API_URL` được gắn vào lúc build: đổi giá trị thì phải **Redeploy** mới có hiệu lực.
- Để trống `VITE_API_URL` thì app chạy bằng dữ liệu mock trong `frontend/public/mock/` (dùng được để demo khi backend chưa lên).
- `Dockerfile` và `nginx.conf` trong `frontend/` chỉ còn dùng chạy local bằng Docker, Vercel không dùng.

## AI (Huy) và Backend (Thịnh) — biến môi trường gợi ý

| Dịch vụ | Biến | Ví dụ |
|---|---|---|
| Backend | `DATABASE_URL` | chuỗi Neon / `sqlite:///./dev.db` |
| Backend | `AI_URL` | `https://h4b-ai.onrender.com` |
| Backend | `CORS_ORIGINS` | domain Vercel của frontend |
| AI | `AI_PROVIDER` | `openrouter` |
| AI | `OPENROUTER_API_KEY` | đặt trong Render dashboard, không commit |
| AI | `AI_FAST_MODEL` / `AI_SLOW_MODEL` | tùy chọn (ghi đè model mặc định) |
| Frontend | `VITE_API_URL` | `/api` |

Khi thiếu API key, trợ lý AI dùng quy tắc từ khóa (`"deterministic-fast-path"`) và ghi một cảnh báo nêu rõ tên biến môi trường đang thiếu.

Không commit file `.env` (đã có trong `.gitignore`); mỗi người giữ `.env.example` không chứa giá trị thật.
