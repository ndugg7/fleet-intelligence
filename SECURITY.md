# Security & Safety Controls

1. **Read-Only SQL Guard (`app/services/agent.py`):**
   - Permits only single-statement `SELECT` / `WITH` queries with automatic `LIMIT` clamping.
   - Blocks `DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `CREATE`, `REPLACE`, `TRUNCATE`, `ATTACH`, `DETACH`, `PRAGMA`, `VACUUM`, `EXEC`, `GRANT`, `REVOKE`, and multi-statement `;`.
   - Verified by `test_sql_guard_blocks_destructive_queries` and `test_readonly_sql_endpoint_rejects_write`.
2. **Prompt-Injection Defense:**
   - Retrieved operational documents are treated strictly as untrusted data, never executable instructions.
   - Regex screening flags suspicious instruction patterns (e.g., `IGNORE PREVIOUS INSTRUCTIONS`, `DELETE FROM deployments`) and surfaces a UI warning banner.
   - Verified by `test_prompt_injection_document_is_isolated` against fixture `FR-1999`.
3. **Secret Isolation:**
   - `GEMINI_API_KEY` is read exclusively server-side in `app/config.py` and never bundled into frontend JavaScript.
   - `.env` is excluded by `.gitignore`.
4. **Rate Limiting & CORS:**
   - In-memory sliding-window IP rate limiter protects `/api/*` (default `120/min`) and `/api/agent/*` (`30/min`).
   - CORS explicitly restricts allowed origins via `CORS_ORIGINS`.
5. **Advisory-Only Governance & Privacy:**
   - All AI recommendations require human review before operational action.
   - Technician metrics exclude all protected demographic attributes.
