"""Executive Overview API endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.kpi_engine import get_executive_overview

router = APIRouter(prefix="/api/overview", tags=["overview"])


@router.get("")
def overview(
    region: str | None = Query(default=None),
    months: int = Query(default=18, ge=3, le=24),
    db: Session = Depends(get_db),
):
    return get_executive_overview(db, region=region, months=months)
