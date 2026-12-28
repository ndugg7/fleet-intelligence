# Automated Test & Verification Report

**Date:** 2026-12-28  
**Command:** `backend\.venv\Scripts\python.exe -m pytest -v`  
**Result:** **32 passed, 0 failed** (5.44s)

## Test Coverage Summary
| Test Module | Tests | Status | What It Verifies |
|---|---:|---|---|
| `test_data_integrity.py` | 3 | Passed | Exact counts across 13 tables, zero orphan foreign keys, presence of all 3 seeded scenarios |
| `test_analytics.py` | 6 | Passed | 30/25/25/20 scorecard math, overview matches DB totals, PRT-003 risk flags, 3M holdout forecast MAPE/RMSE, monotonic scenario simulator, NE root-cause ranking |
| `test_rag.py` | 2 | Passed | Sentence-aware chunk bounds, hybrid BM25+LSA retrieval with `provenance` and `region` metadata filters |
| `test_agent_benchmark.py` | 18 | Passed | **16 benchmark questions** (NE rework, TX expansion, PRT-011 vs PRT-018, 40% surge, renewals, PIP review, weekly briefing, tech problems, public 95% target, regional snapshots, unauthorized proprietary refusal, DROP TABLE block) + SQL write-guard + `FR-1999` prompt-injection isolation |
| `test_api.py` | 3 | Passed | All FastAPI GET/POST endpoints, 404 handling, downloadable Markdown reports, 400 rejection on write SQL |

## Frontend Build Verification
- **Command:** `cd frontend && npm run build`
- **Result:** Passed (`tsc -b && vite build`, 0 TypeScript errors, built in 4.05s; `dist/assets/index-CbN1RilI.js`).

## Data Validation Snapshot (`data/validation_report.json`)
- Referential integrity: **0 orphans across all checks (`all_passed: true`)**
- Overall KPIs (10,000 completed): On-time **92.88%**, Doc completeness **94.14%**, Rework **5.91%**, Avg cost **$1,591.28**, Avg CSAT **4.50/5**
- Scenario 1 (NE): Rework **6.52%** (pre-Sep 2026) → **11.79%** (Sep–Dec 2026); `PRT-003`/`PRT-007` Q4 rework **29.01%**
- Scenario 2 (TX): **6/6 shortage months** next 6M, capacity **105/mo**, peak demand **154/mo**, gap **-49**
- Scenario 3 (MW): `PRT-011` ($78/hr, 19.19% rework, $1,419.29 avg total) vs `PRT-018` ($108/hr, 1.78% rework, $1,610.91 avg total)

## Known Unverified Items
- Interactive browser screenshot QA could not launch directly against a persistent localhost server from the sandbox (Windows sandbox isolates local servers to their spawning command). Running `uvicorn` + `npm run dev` outside the sandbox enables interactive browser review.
- `ruff` check and live Gemini API synthesis test were not run against an external key (no `GEMINI_API_KEY` set).
