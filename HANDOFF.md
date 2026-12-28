# HANDOFF.md — Continuation & Render Deployment Guide

## Current State (2026-12-28)
- **Workspace:** `C:\Users\nandl\.gemini\antigravity\scratch\fleet-intelligence` (strictly isolated)
- **GitHub Repository:** `https://github.com/ndugg7/fleet-intelligence` (**public**, branch `main`)
- **Hosting Strategy:** **Render-only** (free Web Service backend + free Static Site frontend; zero Vercel or external DB dependency)
- **Backend Deployment:** Already created manually on Render Free tier and building (`fleet-intelligence-api`). **Do NOT re-apply `render.yaml` Blueprint** or you will create a duplicate backend.
- **AI Mode:** Transparent **Structured Tool Engine** (`live_llm: false`, zero API spend). Optional dedicated `GEMINI_API_KEY` can be added later to Render backend env vars without redeploying frontend.

## Exact Manual Steps Remaining on Render

### Step 1 — Create Frontend as a **Separate Static Site** (Do NOT use Blueprint)
In Render Dashboard → **New +** → **Static Site**:
- **Repository:** `ndugg7/fleet-intelligence`
- **Branch:** `main`
- **Name:** `fleet-intelligence-web`
- **Root Directory:** `frontend`
- **Build Command:** `npm ci && npm run build`
- **Publish Directory:** `dist`
- **Environment Variable:**
  - `VITE_API_BASE_URL` = `https://<your-existing-backend-service>.onrender.com` *(no trailing slash needed — code also strips it automatically)*
- **Redirects / Rewrites** (after creating, open **Redirects/Rewrites** tab):
  - Source: `/*` | Destination: `/index.html` | Action: **Rewrite**
- **Response Headers** (optional, under **Headers** tab):
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`

### Step 2 — Set Exact CORS on the Existing Backend Web Service
Open your existing backend Web Service → **Environment**:
- `CORS_ORIGINS` = `https://<your-static-site>.onrender.com` *(exact origin, comma-separated if adding localhost for testing)*
- Confirm `DATA_DIR` = `/app/data`, `RATE_LIMIT_PER_MINUTE` = `60`, `AGENT_RATE_LIMIT_PER_MINUTE` = `15`, `GEMINI_DAILY_LIMIT` = `150`, `EMBEDDING_PROVIDER` = `local_tfidf_svd`.
- Save & let Render redeploy/restart.

### Step 3 — Share Both Live URLs for Final End-to-End Public QA
Once both URLs are live:
- Backend: `https://<your-existing-backend-service>.onrender.com`
- Frontend: `https://<your-static-site>.onrender.com`
Share them back so full browser QA runs against the actual deployed app (cold start, all 9 pages, 3 scenarios, reports, mobile & desktop).

## Local Run Commands
```powershell
# Backend
cd C:\Users\nandl\.gemini\antigravity\scratch\fleet-intelligence\backend
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

# Frontend
cd C:\Users\nandl\.gemini\antigravity\scratch\fleet-intelligence\frontend
npm run dev
```
