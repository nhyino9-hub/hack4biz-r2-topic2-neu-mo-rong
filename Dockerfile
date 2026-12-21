FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install shared runtime dependencies directly (avoids site-packages `app` namespace collision
# between /app/backend/app and /app/ai/app).
RUN pip install --upgrade pip \
    && pip install \
        "fastapi>=0.110,<1.0" \
        "httpx>=0.27,<1.0" \
        "pydantic>=2.6,<3.0" \
        "tzdata>=2024.1" \
        "uvicorn>=0.29,<1.0"

COPY backend/pyproject.toml /app/backend/pyproject.toml
COPY backend/app /app/backend/app
COPY backend/data-manifest.json /app/backend/data-manifest.json
COPY ai/pyproject.toml /app/ai/pyproject.toml
COPY ai/app /app/ai/app
COPY scripts /app/scripts

RUN sed -i 's/\r$//' /app/scripts/start-cloud.sh \
    && chmod +x /app/scripts/start-cloud.sh

EXPOSE 8000

CMD ["/app/scripts/start-cloud.sh"]
