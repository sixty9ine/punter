FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HEADLESS=true \
    PORT=8000

WORKDIR /app

# Playwright's bundled Node.js driver requires libatomic1 on python:3.11-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install --with-deps chromium

COPY app ./app
COPY frontend ./frontend
COPY ["new punter", "./new punter"]

# Ensure cache/history directory exists at runtime
RUN mkdir -p /app/data/cache

EXPOSE 8000

# Honor platform-injected PORT (Railway, Render, Fly.io, etc.)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
