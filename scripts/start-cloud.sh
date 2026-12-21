#!/usr/bin/env bash
set -euo pipefail

cd /app

# 1. Fetch private dataset bundle (GitHub Private Release or DATA_BUNDLE_URL) if missing
python /app/scripts/bootstrap_data.py

# 2. Start AI Service locally inside the same container (port 8001)
export AI_URL="${AI_URL:-http://127.0.0.1:8001}"
(
  cd /app/ai
  exec env PYTHONPATH=/app/ai uvicorn app.main:app --host 127.0.0.1 --port 8001
) &
AI_PID=$!

# Cleanup AI subprocess on container shutdown
trap 'kill "${AI_PID}" 2>/dev/null || true' EXIT INT TERM

# Wait briefly for AI /health to come up (non-fatal if slow)
for _ in $(seq 1 20); do
  if python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=1)" >/dev/null 2>&1; then
    echo "[start-cloud] AI Service healthy on http://127.0.0.1:8001"
    break
  fi
  sleep 0.5
done

# 3. Start Backend API on Render's assigned $PORT (default 8000)
cd /app/backend
exec env PYTHONPATH=/app/backend uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
