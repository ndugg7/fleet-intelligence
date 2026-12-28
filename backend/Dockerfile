FROM python:3.12-slim

WORKDIR /app
ENV DATA_DIR=/app/data \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN mkdir -p /app/data

COPY pyproject.toml ./
RUN pip install --no-cache-dir \
    "fastapi>=0.115.0" \
    "uvicorn[standard]>=0.32.0" \
    "pydantic>=2.9.0" \
    "pydantic-settings>=2.6.0" \
    "sqlalchemy>=2.0.35" \
    "pandas>=2.2.3" \
    "numpy>=2.1.0" \
    "scipy>=1.14.0" \
    "python-dotenv>=1.0.1" \
    "httpx>=0.27.2" \
    "rank-bm25>=0.2.2"

COPY app ./app
COPY scripts ./scripts

RUN python scripts/seed_data.py \
    && python scripts/validate_data.py \
    && python scripts/ingest_kb.py

EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
