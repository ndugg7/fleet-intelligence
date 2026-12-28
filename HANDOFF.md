# HANDOFF.md — Continuation Guide

## Current State (2026-12-28)
- **Workspace:** `C:\Users\nandl\.gemini\antigravity\scratch\fleet-intelligence` (strictly isolated)
- **GitHub Repository:** `https://github.com/ndugg7/fleet-intelligence` (**private**, branch `main`)
- **Backend Tests:** **34/34 passed** (`pytest -v`)
- **Frontend Build:** **Passed** (`tsc -b && vite build`, `0` secret hits in `dist/`)
- **Browser QA:** All **9 pages** verified live with **0 console errors** and **0 failed network requests**. All minor visual issues resolved.
- **Live AI Mode:** Ready for Gemini API (`GEMINI_API_KEY` in project-local `.env`); currently running transparently in **Structured Tool Engine** mode (`live_llm: false`).

## Isolated Deployment Blueprint (Zero Paid Resources Required to Start)
Do **not** link or modify any unrelated Vercel, Supabase, or hosting projects.

### Option A — Free-Tier Standalone Cloud Deployment
1. **Backend (Render free Docker service):**
   - Connect **only** `ndugg7/fleet-intelligence` via `render.yaml` (`rootDir: backend`, `Dockerfile`).
   - Add server-side env vars: `GEMINI_API_KEY` (optional, project-specific), `CORS_ORIGINS=https://<your-vercel-domain>.vercel.app`.
   - Health check: `/api/health` (automatically runs SQLite + 728-doc RAG index built inside the image — no external DB required for a read-only demo!).
2. **Frontend (Vercel new standalone project):**
   - Import **only** `ndugg7/fleet-intelligence`, set Root Directory to `frontend` (`frontend/vercel.json` is preconfigured with SPA rewrites and security headers).
   - Set env var `VITE_API_BASE_URL=https://<your-render-service>.onrender.com`.
   - Deploy and update backend `CORS_ORIGINS` with the final Vercel URL.
3. **Optional Supabase PostgreSQL (`pgvector`):** Create a **brand-new** standalone project if persistent Postgres storage is desired; set `DATABASE_URL`.

## Local Run Commands
```powershell
# Backend
cd C:\Users\nandl\.gemini\antigravity\scratch\fleet-intelligence\backend
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

# Frontend
cd C:\Users\nandl\.gemini\antigravity\scratch\fleet-intelligence\frontend
npm run dev
```
