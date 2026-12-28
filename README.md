# Fleet Intelligence
### AI-Powered Partner Operations and Deployment Intelligence Platform

**Author:** Nandlal Duggirala  
**Status:** Independent Proof of Concept (Not affiliated with, endorsed by, or an official product of Meter)

- **Live Public Demo:** https://fleet-intelligence-web-kjql.onrender.com
- **Live Backend API:** https://fleet-intelligence-5o5z.onrender.com (`/api/health`)
- **Public GitHub Repo:** https://github.com/ndugg7/fleet-intelligence

> **Free-Tier Notice:** Hosted on Render Free Tier (`$0/mo`). The first request after 15 minutes of inactivity wakes the API (typically 20–50s); the UI pre-warms `/api/health` on the Landing Page and displays a friendly wake-up banner with automatic retries.  
> **AI Mode Notice:** Runs transparently in **Structured Tool Engine** mode (`live_llm: false`, zero API cost) — every KPI, forecast, correlation, table, chart, and citation is computed live from the database and hybrid RAG index (`728` docs/chunks). Adding a dedicated server-side `GEMINI_API_KEY` automatically activates live Gemini synthesis.

Fleet Intelligence is a full-stack operational decision-support platform designed around the publicly documented objectives of enterprise network deployment partner operations (such as Meter Fleet): maintaining `>=95%` on-time technician arrival, `100%` documentation completeness, `<5%` installation rework, proactive regional capacity forecasting, total-cost commercial governance, and evidence-backed operational investigation.

> **Data Notice:** All operational records (40 partners, 600 technicians, 10,000 historical deployments, 500 upcoming deployments, 2,000 field reports, 1,000 customer feedback records, 800 incidents, 40 agreements) are **100% synthetic** and deterministically reproducible (`seed=20250901`). Public company facts (`PUB-*`) and BLS SOC 49-2022 wage benchmarks (`EXT-*`) are explicitly tagged and documented in [`SOURCES.md`](./SOURCES.md).

---

## Core Questions Answered
1. **What is happening?** Live KPI monitoring against targets across partners, regions, technicians, and contracts.
2. **Why is it happening?** Statistical root-cause correlation signals paired with hybrid RAG retrieval of field reports, incidents, reviews, and meeting notes.
3. **What is likely to happen next?** 6-month regional demand vs. capacity forecasts with 3-month holdout error (MAPE/RMSE) and interactive what-if scenario simulation.
4. **What actions should a manager review?** Structured, advisory recommendations tied to supporting evidence, confidence notes, owners, and follow-up metrics.

---

## Quick Start (Local Development — Zero Cloud Credentials Required)

### Prerequisites
- Python 3.11+ (tested on 3.12.13 via `uv`)
- Node.js 20+ (tested on 24.14.0)

### 1. Backend Setup, Seed & RAG Indexing
```powershell
cd backend
uv venv --python 3.12
uv pip install fastapi uvicorn pydantic pydantic-settings sqlalchemy pandas numpy scipy python-dotenv httpx rank-bm25 pytest pytest-asyncio ruff
.venv\Scripts\python.exe scripts\seed_data.py
.venv\Scripts\python.exe scripts\validate_data.py
.venv\Scripts\python.exe scripts\ingest_kb.py
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`. Vite proxies `/api` requests automatically to `http://127.0.0.1:8000`.

### 3. Optional PostgreSQL + pgvector (Docker)
```powershell
docker compose up -d
```
Copy `.env.example` to `.env` and set `DATABASE_URL=postgresql+psycopg://fleet:fleet_local_dev_password@localhost:5432/fleet_intelligence` (requires installing `psycopg[binary]` and `pgvector`).

### 4. Optional Live Gemini Synthesis
Set `GEMINI_API_KEY` in `.env` (server-side only — never exposed in frontend bundles). When unset, the AI Operations Agent transparently runs in **Structured Tool Engine** mode using live SQL analytics, hybrid BM25 + TF-IDF/SVD RAG, forecasting, and scenario simulation.

---

## Running Automated Tests
```powershell
cd backend
.venv\Scripts\python.exe -m pytest -v
```
Latest verified run: **35 passed, 0 failed** (data integrity, analytics, forecasting, RAG retrieval, 16-question agent benchmark, SQL safety guard, prompt-injection isolation, API endpoints, input length cap, zero API-key exposure). Live production verification passed **11/11 checks** on desktop (`1440x900`) and mobile (`390x844`) with **0 console, CORS, or failed network errors**. See [`TEST_REPORT.md`](./TEST_REPORT.md).

---

## Documentation Index
- [`ARCHITECTURE.md`](./ARCHITECTURE.md) — System architecture, API layout, and deployment notes
- [`DATA_DICTIONARY.md`](./DATA_DICTIONARY.md) — Relational schema & table descriptions
- [`DATA_METHODOLOGY.md`](./DATA_METHODOLOGY.md) — Synthetic correlations, BLS anchors, and seeded scenarios
- [`SOURCES.md`](./SOURCES.md) — Verified public source registry & provenance labels
- [`SECURITY.md`](./SECURITY.md) — Read-only SQL guards, prompt-injection defense, rate limiting, secret handling
- [`LIMITATIONS.md`](./LIMITATIONS.md) — Scope boundaries and known caveats
- [`TEST_REPORT.md`](./TEST_REPORT.md) — Verified automated test and benchmark results
- [`TASKS.md`](./TASKS.md) & [`HANDOFF.md`](./HANDOFF.md) — Backlog and continuation guide
- [`AGENTS.md`](./AGENTS.md) — Developer & AI agent working guide
