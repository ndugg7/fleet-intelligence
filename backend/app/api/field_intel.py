"""Field Intelligence API endpoints (search, themes, incidents, feedback)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.rag import retriever
from app.services.root_cause import analyze_root_causes

router = APIRouter(prefix="/api/field-intel", tags=["field-intel"])


@router.get("/summary")
def field_intel_summary(region: str | None = Query(default=None), db: Session = Depends(get_db)):
    reg = None if region in (None, "", "All Regions") else region
    r_clause = " WHERE region = :r" if reg else ""
    params = {"r": reg} if reg else {}

    report_cats = db.execute(
        text(f"SELECT category, severity, COUNT(*) AS cnt FROM field_reports{r_clause} GROUP BY category, severity ORDER BY cnt DESC"),
        params,
    ).mappings().all()

    inc_types = db.execute(
        text(f"SELECT incident_type, COUNT(*) AS cnt, ROUND(SUM(estimated_cost), 2) AS total_cost FROM incident_reports{r_clause} GROUP BY incident_type ORDER BY cnt DESC LIMIT 10"),
        params,
    ).mappings().all()

    fb_themes = db.execute(
        text(f"SELECT theme, sentiment, COUNT(*) AS cnt FROM customer_feedback{r_clause} GROUP BY theme, sentiment ORDER BY cnt DESC LIMIT 12"),
        params,
    ).mappings().all()

    recent_reports = db.execute(
        text(f"SELECT report_id, deployment_id, partner_id, technician_id, region, report_date, category, severity, title, body FROM field_reports{r_clause} ORDER BY report_date DESC LIMIT 20"),
        params,
    ).mappings().all()

    recent_incidents = db.execute(
        text(f"SELECT incident_id, deployment_id, partner_id, region, incident_date, incident_type, root_cause_category, severity, estimated_cost, summary, corrective_action FROM incident_reports{r_clause} ORDER BY incident_date DESC LIMIT 20"),
        params,
    ).mappings().all()

    rc = analyze_root_causes(db, region=reg)

    return {
        "report_categories": [dict(r) for r in report_cats],
        "incident_types": [dict(r) for r in inc_types],
        "feedback_themes": [dict(r) for r in fb_themes],
        "recent_reports": [{**dict(r), "report_date": str(r["report_date"])} for r in recent_reports],
        "recent_incidents": [{**dict(r), "incident_date": str(r["incident_date"])} for r in recent_incidents],
        "root_cause": rc,
        "provenance": "synthetic",
    }


@router.get("/search")
def search_documents(
    q: str = Query(min_length=2),
    region: str | None = Query(default=None),
    partner_id: str | None = Query(default=None),
    source_type: str | None = Query(default=None),
    provenance: str | None = Query(default=None),
    top_k: int = Query(default=10, ge=1, le=25),
    db: Session = Depends(get_db),
):
    hits = retriever.search(
        query=q,
        top_k=top_k,
        region=None if region in (None, "", "All Regions") else region,
        partner_id=partner_id or None,
        source_type=source_type or None,
        provenance=provenance or None,
        db=db,
    )
    return {"query": q, "count": len(hits), "results": hits}
