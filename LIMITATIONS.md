# Known Limitations

1. **Synthetic Operational Data:** All partner, technician, customer, deployment, cost, and document records are fictional (`seed=20250901`). They do not reflect actual Meter performance, pricing, or partner identities.
2. **Public Information Scope:** Meter facts are derived from publicly indexed search summaries as of 2026-12-28 (`PUB-001`–`PUB-006`). Direct HTML scraping was intentionally avoided.
3. **External Data Currency:** BLS OEWS SOC 49-2022 state mean wages reflect May 2022 releases; national stats reflect May 2023. Live runtime calls to BLS, U.S. Census, or NOAA APIs are not performed so the demo stays offline-reliable.
4. **Embedding & LLM Mode:** Without `GEMINI_API_KEY` or `sentence-transformers` installed, retrieval uses offline pure-NumPy TF-IDF + 96-dim SVD fused with BM25, and the agent runs in **Structured Tool Engine** mode (`live_llm: false`). Adding a Gemini key enables LLM synthesis automatically.
5. **Association vs. Causation:** Root-cause Pearson *r* correlations flag contributing associations only; field audits are required before attributing causation or escalating partner contracts.
6. **GitHub & Live Hosting:** `gh` CLI is not installed in the build workstation and no cloud credentials were supplied, so GitHub push and live cloud deployment remain documented manual steps.
7. **In-Memory Rate Limiter:** Suitable for single-instance demos; production multi-worker deployments should swap in Redis-backed rate limiting and authentication.
