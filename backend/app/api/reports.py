"""Downloadable operational reports API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.reports import (
    generate_executive_briefing,
    generate_negotiation_brief,
    generate_partner_review_report,
)

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/executive-briefing", response_class=PlainTextResponse)
def executive_briefing(region: str | None = Query(default=None), db: Session = Depends(get_db)):
    reg = None if region in (None, "", "All Regions") else region
    md = generate_executive_briefing(db, region=reg)
    return PlainTextResponse(
        content=md,
        headers={"Content-Disposition": 'attachment; filename="fleet_executive_briefing.md"'},
    )


@router.get("/partner-review/{partner_id}", response_class=PlainTextResponse)
def partner_review(partner_id: str, db: Session = Depends(get_db)):
    md = generate_partner_review_report(db, partner_id.upper())
    if not md:
        raise HTTPException(status_code=404, detail=f"Partner {partner_id} not found.")
    return PlainTextResponse(
        content=md,
        headers={"Content-Disposition": f'attachment; filename="partner_review_{partner_id.upper()}.md"'},
    )


@router.get("/negotiation-brief", response_class=PlainTextResponse)
def negotiation_brief(db: Session = Depends(get_db)):
    md = generate_negotiation_brief(db)
    return PlainTextResponse(
        content=md,
        headers={"Content-Disposition": 'attachment; filename="commercial_negotiation_brief.md"'},
    )
