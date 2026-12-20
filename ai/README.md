# AI Service — DOSANA Advisory Engine

Dịch vụ AI độc lập (FastAPI, deploy trên Render), chỉ được gọi từ `backend/` (Frontend **không** gọi thẳng).

Tuân thủ cùng cấu trúc **4 tầng + Dependency Injection** với `backend/` (chi tiết tại [`docs/CODE_CONVENTION.md`](../docs/CODE_CONVENTION.md)):

- `app/domain/`: model & guardrail thuần (khóa bản nháp khi `IN_TRANSIT`, cảnh báo *advisory-only*).
- `app/application/`: `LlmProviderPort` (`Protocol`), lỗi ứng dụng (`ConsentRequiredError`, `DraftLockedError`), và `AdvisorService`.
- `app/infrastructure/`: adapter LLM cụ thể (`MockLlmAdapter` mặc định; thêm `GeminiLlmAdapter` / `OpenAiLlmAdapter` tại đây và đổi wiring trong `container.py`).
- `app/api/`: FastAPI route mỏng, dùng `Depends(get_advisor_service)`.
- `app/container.py`: Composition Root.

## Chạy & Kiểm thử

```bash
cd ai
python -m unittest discover -s tests -v
uvicorn app.main:app --host 127.0.0.1 --port 8001
```
