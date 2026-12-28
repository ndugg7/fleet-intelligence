# Automated Test & Verification Report

**Date:** 2026-12-28  
**Command:** `backend\.venv\Scripts\python.exe -m pytest -v`  
**Result:** **35 passed, 0 failed** (14.38s)

## Backend Test Summary
| Test Module | Tests | Status | What It Verifies |
|---|---:|---|---|
| `test_data_integrity.py` | 3 | Passed | Exact counts across 13 tables, zero orphan foreign keys, presence of all 3 seeded scenarios |
| `test_analytics.py` | 6 | Passed | 30/25/25/20 scorecard math, overview matches DB totals, PRT-003 risk flags, 3M holdout forecast MAPE/RMSE, monotonic scenario simulator, NE root-cause ranking |
| `test_rag.py` | 2 | Passed | Sentence-aware chunk bounds, hybrid BM25+LSA retrieval with `provenance` and `region` metadata filters |
| `test_agent_benchmark.py` | 18 | Passed | **16 benchmark questions** (NE rework, TX expansion, PRT-011 vs PRT-018, 40% surge, renewals, PIP review, weekly briefing, tech problems, public 95% target, regional snapshots, unauthorized proprietary refusal, DROP TABLE block) + SQL write-guard + `FR-1999` prompt-injection isolation |
| `test_api.py` | 6 | Passed | All FastAPI GET/POST endpoints, 404 handling, downloadable Markdown reports, 400 rejection on write SQL, `96-dim TruncatedSVD` methodology alignment, zero API key exposure on `/api/agent/status`, and 600-char agent input length limit |

## Frontend Build & Security Verification
- **Command:** `cd frontend && npm run build`
- **Result:** Passed (`tsc -b && vite build`, 0 TypeScript errors, 9.73s; `dist/assets/index-BDU_pshP.js`).
- **Secret / Isolation Scan (tracked files + built JS bundle):** `0` bad paths, `0` secret hits, `0` `GEMINI_API_KEY` / `AIza...` / `ghp_...` / unrelated repo references.

## Browser Visual & Functional QA
- All **9 pages** tested live at `http://127.0.0.1:5173` backed by `http://127.0.0.1:8000`: **0 console errors**, **0 failed network requests (4xx/5xx)** across 48 requests.
- Visual defects identified and resolved in follow-up polish commit:
  - Safe React Markdown renderer in AI Operations Agent (eliminates raw `**` / `` ` `` syntax).
  - Horizontal bar chart layout for long category labels in AI Operations Agent (`Top Rework Reasons`).
  - Repositioned `"5% Cap"` reference label on Executive Overview so it never overlaps bars.
  - Added legend on Partner Intelligence trend chart.
  - Added leading `$` tick formatter on Commercial Intelligence scatter X-axis.
  - Left-aligned sidebar navigation items & non-wrapping Source Registry `ID` / `RETRIEVED` columns.
  - Widened Field Intelligence horizontal bar Y-axis and balanced Technician Intelligence renewals card height.
  - Aligned `96-dim TruncatedSVD` description in `/api/knowledge` and removed raw env-var name from public UI/API notices.
  - Updated Landing Page GitHub card with verified private URL `https://github.com/ndugg7/fleet-intelligence`.
  - Auto-reset Capacity Planning scenario sliders on Region change.

## Data Validation Snapshot (`data/validation_report.json`)
- Referential integrity: **0 orphans across all checks (`all_passed: true`)**
- Overall KPIs (10,000 completed): On-time **92.88%**, Doc completeness **94.14%**, Rework **5.91%**, Avg cost **$1,591.28**, Avg CSAT **4.50/5**
- Scenario 1 (NE): Rework **6.52%** (pre-Sep 2026) → **11.79%** (Sep–Dec 2026); `PRT-003`/`PRT-007` Q4 rework **29.01%**
- Scenario 2 (TX): **6/6 shortage months** next 6M, capacity **105/mo**, peak demand **154/mo**, gap **-49**
- Scenario 3 (MW): `PRT-011` ($78/hr, 19.19% rework, $1,419.29 avg total) vs `PRT-018` ($108/hr, 1.78% rework, $1,610.91 avg total)
