# Architecture Overview

## High-Level Flow
```text
[React + TypeScript + Vite + Recharts UI]
                  │  (/api proxy / HTTPS)
                  ▼
[FastAPI API Layer + Rate Limit Middleware]
  ├── /api/overview        ──► KPI Engine (SQLAlchemy + Pandas)
  ├── /api/partners        ──► Partner Directory & 30/25/25/20 Scorecard
  ├── /api/technicians     ──► Operational Tech Intelligence & Certs
  ├── /api/deployments     ──► Statistical Forecast + Scenario Simulator
  ├── /api/commercial      ──► Total Cost, Rate-vs-Quality & BLS Benchmarks
  ├── /api/field-intel     ──► Hybrid RAG Search & Root Cause Analysis
  ├── /api/agent           ──► Tool-Backed Agent (SQL Guard + RAG + LLM)
  ├── /api/knowledge       ──► Source Registry, Schema Counts & Methodology
  └── /api/reports         ──► Downloadable Markdown Briefings
                  │
        ┌─────────┴──────────┐
        ▼                    ▼
[SQLite Default /      [Hybrid RAG Index]
 PostgreSQL+pgvector]  (BM25Okapi + Pure-NumPy
                        TF-IDF/SVD 96-dim RRF)
```

## Key Architectural Decisions
- **Zero-config local fallback:** SQLite (`WAL` mode + `PRAGMA foreign_keys=ON`) + pure-NumPy dense vector / BM25 index works completely offline with no cloud keys.
- **Postgres / pgvector ready:** `docker-compose.yml` provisions `pgvector/pgvector:pg16`; `app/config.py` switches seamlessly via `DATABASE_URL`.
- **Transparent LLM Abstraction:** `app/services/llm.py` supports server-side Gemini REST API synthesis (`GEMINI_API_KEY`). When unset, it transparently runs `structured_fallback` (`live_llm: false`), computing every metric, citation, table, and chart live from the database.
- **Pure-NumPy LSA Embeddings:** Avoids heavy PyTorch downloads and Windows Application Control DLL blocks while providing fast dense semantic similarity fused with BM25 lexical matching via Reciprocal Rank Fusion (55% BM25, 45% dense cosine).

## Deployment Blueprint
- **Frontend:** Vercel (`frontend/`, build command `npm run build`, output `dist/`, env `VITE_API_BASE_URL`).
- **Database:** Supabase PostgreSQL with `pgvector` extension enabled (`DATABASE_URL`).
- **Backend:** Render / Railway / Fly.io container using `backend/Dockerfile` with `GEMINI_API_KEY` set as a server-side secret, CORS locked to Vercel origin, and sliding-window rate limiting enabled.
