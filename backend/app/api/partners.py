"""Partner Intelligence API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.kpi_engine import SCORECARD_WEIGHTS, get_partner_detail, get_partner_directory

router = APIRouter(prefix="/api/partners", tags=["partners"])


@router.get("")
def list_partners(
    region: str | None = Query(default=None),
    tier: str | None = Query(default=None),
    standing: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    items = get_partner_directory(db, region=region, tier=tier, standing=standing, search=search)
    return {
        "count": len(items),
        "weights": SCORECARD_WEIGHTS,
        "formula": "0.30 * OnTime% + 0.25 * DocComplete% + 0.25 * max(0, 100 - 5*Rework%) + 0.20 * (CSAT/5 * 100)",
        "items": items,
        "provenance": "synthetic",
    }


@router.get("/{partner_id}")
def partner_detail(partner_id: str, db: Session = Depends(get_db)):
    detail = get_partner_detail(db, partner_id.upper())
    if not detail:
        raise HTTPException(status_code=404, detail=f"Partner {partner_id} not found.")
    return detail
