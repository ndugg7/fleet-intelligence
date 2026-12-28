"""Technician Intelligence API endpoints (operationally relevant metrics only)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter(prefix="/api/technicians", tags=["technicians"])


@router.get("")
def list_technicians(
    region: str | None = Query(default=None),
    experience_band: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=60, ge=10, le=200),
    db: Session = Depends(get_db),
):
    conn = db.get_bind()
    clauses = ["1=1"]
    params: dict = {}
    if region:
        clauses.append("t.region = :region")
        params["region"] = region
    if experience_band:
        clauses.append("t.experience_band = :band")
        params["band"] = experience_band
    if search:
        clauses.append("(LOWER(t.full_name) LIKE :q OR LOWER(t.technician_id) LIKE :q OR LOWER(t.partner_id) LIKE :q)")
        params["q"] = f"%{search.lower()}%"

    rows = db.execute(
        text(f"""
            SELECT t.technician_id, t.partner_id, p.name AS partner_name, t.full_name, t.region,
                   t.home_city, t.home_state, t.experience_years, t.experience_band, t.hourly_cost_basis,
                   COUNT(d.deployment_id) AS deployments,
                   ROUND(AVG(CASE WHEN d.on_time_arrival = 1 THEN 100.0 ELSE 0.0 END), 1) AS on_time_pct,
                   ROUND(AVG(CASE WHEN d.documentation_complete = 1 THEN 100.0 ELSE 0.0 END), 1) AS doc_complete_pct,
                   ROUND(AVG(CASE WHEN d.rework_required = 1 THEN 100.0 ELSE 0.0 END), 1) AS rework_pct,
                   ROUND(AVG(d.customer_csat), 2) AS avg_csat,
                   ROUND(AVG(d.tech_utilization_at_booking), 1) AS avg_utilization
            FROM technicians t
            JOIN partners p ON t.partner_id = p.partner_id
            LEFT JOIN deployments d ON t.technician_id = d.technician_id AND d.status = 'Completed'
            WHERE {' AND '.join(clauses)}
            GROUP BY t.technician_id
            ORDER BY deployments DESC
            LIMIT :lim
        """),
        {**params, "lim": limit},
    ).mappings().all()

    summary = db.execute(
        text("""
            SELECT COUNT(*) AS total_techs,
                   ROUND(AVG(experience_years), 1) AS avg_experience_years,
                   SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END) AS active_techs
            FROM technicians
        """)
    ).mappings().first()

    cert_summary = db.execute(
        text("""
            SELECT status, COUNT(*) AS cnt
            FROM certification_records
            GROUP BY status
        """)
    ).mappings().all()

    reg_dist = db.execute(
        text("""
            SELECT t.region, COUNT(*) AS tech_count,
                   ROUND(AVG(t.hourly_cost_basis), 2) AS avg_hourly_basis,
                   ROUND(AVG(a.utilization_pct), 1) AS upcoming_util_pct
            FROM technicians t
            LEFT JOIN technician_availability a ON t.technician_id = a.technician_id AND a.pto_or_hold = 0
            GROUP BY t.region
            ORDER BY tech_count DESC
        """)
    ).mappings().all()

    # Recognition leaderboard: >= 14 completed deployments, high on-time, doc, low rework
    recognition = db.execute(
        text("""
            SELECT t.technician_id, t.full_name, t.partner_id, p.name AS partner_name, t.region, t.experience_band,
                   COUNT(d.deployment_id) AS deployments,
                   ROUND(AVG(CASE WHEN d.on_time_arrival = 1 THEN 100.0 ELSE 0.0 END), 1) AS on_time_pct,
                   ROUND(AVG(CASE WHEN d.documentation_complete = 1 THEN 100.0 ELSE 0.0 END), 1) AS doc_complete_pct,
                   ROUND(AVG(CASE WHEN d.rework_required = 1 THEN 100.0 ELSE 0.0 END), 1) AS rework_pct,
                   ROUND(AVG(d.customer_csat), 2) AS avg_csat
            FROM technicians t
            JOIN partners p ON t.partner_id = p.partner_id
            JOIN deployments d ON t.technician_id = d.technician_id AND d.status = 'Completed'
            GROUP BY t.technician_id
            HAVING COUNT(d.deployment_id) >= 14
            ORDER BY rework_pct ASC, on_time_pct DESC, doc_complete_pct DESC
            LIMIT 10
        """)
    ).mappings().all()

    exp_certs = db.execute(
        text("""
            SELECT c.cert_id, c.technician_id, t.full_name, t.partner_id, t.region,
                   c.certification_name, c.expiration_date, c.status
            FROM certification_records c
            JOIN technicians t ON c.technician_id = t.technician_id
            WHERE c.status IN ('Expired', 'Expiring Soon')
            ORDER BY c.expiration_date ASC
            LIMIT 25
        """)
    ).mappings().all()

    return {
        "summary": dict(summary) if summary else {},
        "certification_status": [dict(r) for r in cert_summary],
        "regional_distribution": [dict(r) for r in reg_dist],
        "recognition_candidates": [dict(r) for r in recognition],
        "training_renewals": [{**dict(r), "expiration_date": str(r["expiration_date"])} for r in exp_certs],
        "items": [dict(r) for r in rows],
        "note": "Operational metrics only — no protected demographic characteristics are collected or modeled.",
        "provenance": "synthetic",
    }
