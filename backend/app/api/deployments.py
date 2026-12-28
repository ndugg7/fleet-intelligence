"""Deployments, Capacity Forecasting, and Scenario Simulation API endpoints."""
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.forecasting import get_capacity_forecast
from app.services.scenario import simulate_scenario

router = APIRouter(prefix="/api/deployments", tags=["deployments"])


class ScenarioRequest(BaseModel):
    region: str | None = None
    demand_growth_pct: float = Field(default=0.0, ge=-50.0, le=200.0)
    capacity_change_pct: float = Field(default=0.0, ge=-50.0, le=200.0)
    tech_availability_pct: float = Field(default=100.0, ge=50.0, le=125.0)
    productivity_gain_pct: float = Field(default=0.0, ge=-30.0, le=50.0)
    rate_change_pct: float = Field(default=0.0, ge=-30.0, le=50.0)
    target_rework_rate_pct: float | None = Field(default=None, ge=0.5, le=25.0)
    additional_monthly_partner_slots: int = Field(default=0, ge=0, le=500)


@router.get("/forecast")
def capacity_forecast(region: str | None = Query(default=None), db: Session = Depends(get_db)):
    reg = None if region in (None, "", "All Regions") else region
    return get_capacity_forecast(db, region=reg)


@router.post("/scenario")
def run_scenario(payload: ScenarioRequest, db: Session = Depends(get_db)):
    return simulate_scenario(
        db=db,
        region=payload.region,
        demand_growth_pct=payload.demand_growth_pct,
        capacity_change_pct=payload.capacity_change_pct,
        tech_availability_pct=payload.tech_availability_pct,
        productivity_gain_pct=payload.productivity_gain_pct,
        rate_change_pct=payload.rate_change_pct,
        target_rework_rate_pct=payload.target_rework_rate_pct,
        additional_monthly_partner_slots=payload.additional_monthly_partner_slots,
    )


@router.get("/upcoming")
def upcoming_deployments(region: str | None = Query(default=None), limit: int = Query(default=40, ge=1, le=200), db: Session = Depends(get_db)):
    reg_filter = " AND d.region = :r" if region and region != "All Regions" else ""
    params = {"lim": limit, **({"r": region} if reg_filter else {})}
    rows = db.execute(
        text(f"""
            SELECT d.deployment_id, d.partner_id, p.name AS partner_name, d.technician_id,
                   d.customer_name, d.region, d.city, d.state, d.deployment_type, d.complexity,
                   d.scheduled_date, d.estimated_hours, d.tech_utilization_at_booking, d.total_cost
            FROM deployments d
            JOIN partners p ON d.partner_id = p.partner_id
            WHERE d.status = 'Scheduled'{reg_filter}
            ORDER BY d.scheduled_date ASC
            LIMIT :lim
        """),
        params,
    ).mappings().all()

    by_reg = db.execute(
        text("""
            SELECT region, COUNT(*) AS scheduled_count,
                   ROUND(AVG(tech_utilization_at_booking), 1) AS avg_util_pct,
                   ROUND(SUM(estimated_hours), 0) AS total_est_hours
            FROM deployments
            WHERE status = 'Scheduled'
            GROUP BY region
            ORDER BY scheduled_count DESC
        """)
    ).mappings().all()

    return {
        "regional_pipeline": [dict(r) for r in by_reg],
        "items": [{**dict(r), "scheduled_date": str(r["scheduled_date"])} for r in rows],
        "provenance": "synthetic",
    }
