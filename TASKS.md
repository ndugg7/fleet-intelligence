# Fleet Intelligence — Live Implementation Backlog

**Project Owner:** Nandlal Duggirala  
**Status Legend:** `[x]` Done | `[~]` In Progress | `[ ]` Pending | `[!]` Blocked

## Phase 1: Foundation
- [x] Inspect local environment (`uv`/Python 3.12.13, Node 24.14.0, Git 2.53.0, Docker 29.6.1)
- [x] Research Meter public sources and BLS SOC 49-2022 external wage benchmarks
- [x] Initialize standalone Git repository (`main`) strictly inside `fleet-intelligence`
- [x] Define SQLAlchemy relational schema (17 tables incl. RAG & source registry)
- [x] Build deterministic synthetic dataset generator (`seed=20250901`) & embed 3 scenarios
- [x] Run data validation script and export `data/validation_report.json` (0 orphans)

## Phase 2: Functional Platform
- [x] Install backend Python dependencies via `uv`
- [x] Implement KPI engine, 30/25/25/20 partner scorecard, forecasting (3M holdout MAPE/RMSE), scenario simulator, root cause analysis
- [x] Build all FastAPI routers & Markdown report exports

## Phase 3: Intelligence Layer
- [x] Implement RAG pipeline (pure-NumPy TF-IDF + 96-dim SVD + BM25 hybrid RRF) and ingest 728 docs/chunks
- [x] Implement pluggable server-side LLM provider (Gemini REST API + transparent Structured Tool Engine fallback)
- [x] Build tool-backed AI Operations Agent with read-only SQL guard & prompt-injection isolation (`FR-1999`)

## Phase 4: Integration, QA & Deployment Prep
- [x] Verify workspace & repository isolation (0 unrelated refs, 0 secrets)
- [x] Create standalone GitHub repository (`https://github.com/ndugg7/fleet-intelligence`, now **public**) and push `main`
- [x] Launch local FastAPI (`:8000`) & Vite (`:5173`) and complete full 9-page browser QA (0 console errors, 0 failed HTTP requests)
- [x] Fix visual polish issues found in browser QA (Markdown rendering, horizontal bar labels, chart labels/legends, `$` ticks, sidebar alignment, table wrapping, slider reset, `96-dim` alignment)
- [x] Pass **35/35** backend pytest tests + clean frontend production build (`0` secret hits in `dist/`)
- [x] Configure Render-only deployment (`render.yaml` reference, `backend/Dockerfile`, removed `frontend/vercel.json`, added cold-start pre-warming, retries, and wake-up banner)
- [x] Re-verify polished UI screenshots in browser (0 console errors, 0 failed HTTP requests)
- [x] Finalize Render Static Site creation + backend `CORS_ORIGINS` + live hosted end-to-end QA (11/11 passed on desktop & mobile, 0 errors)
- [x] Update `README.md`, `HANDOFF.md`, and `TASKS.md` with verified live URLs and final release results
- [ ] Optional: add dedicated project-specific `GEMINI_API_KEY` to Render backend env vars when ready (app runs cleanly in Structured Tool Engine fallback)
