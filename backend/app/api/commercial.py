"""Commercial Intelligence API endpoints (cost, rates, BLS benchmarks, contracts)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.kpi_engine import get_partner_directory

router = APIRouter(prefix="/api/commercial", tags=["commercial"])


@router.get("")
def commercial_overview(region: str | None = Query(default=None), db: Session = Depends(get_db)):
    reg = None if region in (None, "", "All Regions") else region
    partners = get_partner_directory(db, region=reg)

    reg_costs = db.execute(
        text("""
            SELECT o.region,
                   COUNT(*) AS deployments,
                   ROUND(AVG(o.net_cost), 2) AS avg_net_cost,
                   ROUND(SUM(o.rework_cost), 2) AS total_rework_cost,
                   ROUND(SUM(o.overtime_cost), 2) AS total_overtime_cost,
                   ROUND(AVG(o.bls_benchmark_hourly), 2) AS bls_hourly_benchmark,
                   ROUND(AVG(p.base_hourly_rate), 2) AS avg_partner_bill_rate
            FROM operational_costs o
            JOIN partners p ON o.partner_id = p.partner_id
            GROUP BY o.region
            ORDER BY avg_net_cost DESC
        """)
    ).mappings().all()

    bls_rows = db.execute(
        text("SELECT * FROM external_wage_benchmarks ORDER BY region_mapping, hourly_wage_usd DESC")
    ).mappings().all()

    ag_rows = db.execute(
        text("""
            SELECT a.agreement_id, a.partner_id, p.name AS partner_name, p.primary_region AS region,
                   a.renewal_date, a.status, a.contracted_hourly_rate, a.flat_small_site_rate,
                   a.committed_monthly_deployments, a.volume_discount_pct, a.rework_liability_clause,
                   a.penalty_per_sla_miss
            FROM commercial_agreements a
            JOIN partners p ON a.partner_id = p.partner_id
            ORDER BY a.renewal_date ASC
        """)
    ).mappings().all()

    total_spend = sum(p["avg_total_cost"] * p["deployments"] for p in partners)
    total_rework = sum(p["total_rework_cost"] for p in partners)

    return {
        "summary": {
            "total_18m_spend": round(total_spend, 2),
            "total_18m_rework_cost": round(total_rework, 2),
            "rework_share_of_spend_pct": round((total_rework / max(1.0, total_spend)) * 100.0, 2),
            "renewals_due_90d": sum(1 for a in ag_rows if a["status"] in ("Renewal Due", "Under Review")),
            "avg_partner_rate": round(sum(p["base_hourly_rate"] for p in partners) / max(1, len(partners)), 2),
        },
        "regional_cost_comparison": [dict(r) for r in reg_costs],
        "bls_benchmarks": [dict(r) for r in bls_rows],
        "rate_vs_quality": [
            {
                "partner_id": p["partner_id"],
                "name": p["name"],
                "region": p["primary_region"],
                "tier": p["tier"],
                "base_hourly_rate": p["base_hourly_rate"],
                "avg_base_cost": p["avg_base_cost"],
                "avg_total_cost": p["avg_total_cost"],
                "effective_clean_cost": p["effective_clean_cost"],
                "rework_pct": p["rework_pct"],
                "on_time_pct": p["on_time_pct"],
                "doc_complete_pct": p["doc_complete_pct"],
                "composite_score": p["composite_score"],
                "standing": p["standing"],
                "total_rework_cost": p["total_rework_cost"],
            }
            for p in partners
        ],
        "agreements": [{**dict(a), "renewal_date": str(a["renewal_date"])} for a in ag_rows],
        "provenance": "mixed_synthetic_and_bls",
    }
