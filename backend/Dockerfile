FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
RUN pip install --no-cache-dir fastapi uvicorn pydantic pydantic-settings sqlalchemy pandas numpy scipy python-dotenv httpx rank-bm25
COPY app ./app
COPY scripts ./scripts
RUN python scripts/seed_data.py && python scripts/validate_data.py && python scripts/ingest_kb.py
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
