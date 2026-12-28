"""AI Operations Agent API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.agent import run_agent, run_safe_readonly_sql
from app.services.llm import active_llm_mode

router = APIRouter(prefix="/api/agent", tags=["agent"])


class AgentQueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class SafeSqlRequest(BaseModel):
    sql: str = Field(min_length=6, max_length=1000)


@router.get("/status")
def agent_status():
    return {
        "mode": active_llm_mode(),
        "tools": [
            "hybrid_rag_search",
            "sql_analytics (read-only SELECT/WITH)",
            "statistical_forecasting",
            "root_cause_analysis",
            "scenario_simulator",
            "structured_recommendations",
            "executive_briefing_generator",
        ],
        "safety_controls": [
            "Destructive/mutating SQL blocked by regex & statement guard",
            "Retrieved operational documents framed as untrusted data (prompt-injection flagged)",
            "Advisory outputs require human operational review",
        ],
    }


@router.post("/query")
def query_agent(payload: AgentQueryRequest, db: Session = Depends(get_db)):
    return run_agent(db, payload.question)


@router.post("/sql")
def execute_readonly_sql(payload: SafeSqlRequest, db: Session = Depends(get_db)):
    res = run_safe_readonly_sql(db, payload.sql)
    if not res["ok"]:
        raise HTTPException(status_code=400, detail=res["error"])
    return res
