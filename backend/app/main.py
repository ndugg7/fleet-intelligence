"""FastAPI entry point for Fleet Intelligence."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import (
    agent,
    commercial,
    deployments,
    field_intel,
    knowledge,
    overview,
    partners,
    reports,
    technicians,
)
from app.config import settings
from app.database import SessionLocal, init_db
from app.services.llm import active_llm_mode
from app.services.rag import retriever

_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    with SessionLocal() as db:
        retriever.ensure_loaded(db)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Independent Proof of Concept by Nandlal Duggirala — AI-Powered Partner Operations "
        "and Deployment Intelligence Platform using synthetic operational data and verified public information."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # Lightweight sliding-window IP rate limiter for public demo safety
    client_ip = request.client.host if request.client else "unknown"
    path = request.url.path
    if path.startswith("/api/"):
        is_agent = path.startswith("/api/agent/query") or path.startswith("/api/agent/sql")
        limit = settings.agent_rate_limit_per_minute if is_agent else settings.rate_limit_per_minute
        bucket_key = f"{client_ip}:{'agent' if is_agent else 'api'}"
        now = time.time()
        window = _RATE_BUCKETS[bucket_key]
        while window and now - window[0] > 60.0:
            window.popleft()
        if len(window) >= limit:
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please retry shortly."})
        window.append(now)
    return await call_next(request)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "database_backend": "sqlite" if settings.database_url.startswith("sqlite") else "postgresql",
        "llm_mode": active_llm_mode(),
        "rag_chunks_loaded": len(retriever.chunk_ids),
    }


app.include_router(overview.router)
app.include_router(partners.router)
app.include_router(technicians.router)
app.include_router(deployments.router)
app.include_router(commercial.router)
app.include_router(field_intel.router)
app.include_router(agent.router)
app.include_router(knowledge.router)
app.include_router(reports.router)
