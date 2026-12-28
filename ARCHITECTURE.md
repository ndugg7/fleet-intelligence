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

## Deployment Blueprint (Render-Only — Complete Isolation)
Both services run independently on **Render Free Tier** (`$0/mo`, zero paid services or Vercel dependency):
- **Backend (`fleet-intelligence-api` — Render Web Service, Docker):**
  - Root directory: `backend` | Dockerfile: `backend/Dockerfile` | Health check: `/api/health`
  - Builds deterministic SQLite DB + 728-doc RAG index during image build (`DATA_DIR=/app/data`).
  - Dynamic `$PORT` binding, sliding-window IP rate limiting (`60/min` API, `15/min` agent), strict `CORS_ORIGINS` locked to the Render Static Site origin.
  - Optional `GEMINI_API_KEY` (server-side secret, `x-goog-api-key` header, `150/day` cap, `18s` timeout); runs transparently in **Structured Tool Engine** mode when unset.
- **Frontend (`fleet-intelligence-web` — Render Static Site):**
  - Root directory: `frontend` | Build command: `npm ci && npm run build` | Publish directory: `dist`
  - Env var: `VITE_API_BASE_URL=https://<backend-service>.onrender.com` (trailing slash auto-stripped in `src/lib/api.ts`).
  - Rewrite rule: `/*` → `/index.html` (SPA Rewrite).
  - Pre-warms `/api/health` on the Landing Page and displays a friendly cold-start banner with automatic retry while the free-tier API wakes up.
- **Optional Future DB:** `docker-compose.yml` (`pgvector/pgvector:pg16`) or a standalone PostgreSQL database via `DATABASE_URL`.
