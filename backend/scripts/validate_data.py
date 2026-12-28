"""Validate synthetic dataset integrity, correlations, and seeded business scenarios."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd
from sqlalchemy import text

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_DIR.parent / "data"
sys.path.insert(0, str(BACKEND_DIR))

from app.database import engine


def validate() -> dict:
    with engine.connect() as conn:
        tables = [
            "partners", "technicians", "certification_records", "technician_availability",
            "commercial_agreements", "deployments", "documentation_records", "operational_costs",
            "field_reports", "customer_feedback", "incident_reports", "partner_reviews",
            "regional_demand_forecasts", "source_registry", "external_wage_benchmarks",
        ]
        counts = {t: int(conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar() or 0) for t in tables}

        # Referential integrity checks
        orphan_techs = conn.execute(text("SELECT COUNT(*) FROM technicians t LEFT JOIN partners p ON t.partner_id = p.partner_id WHERE p.partner_id IS NULL")).scalar()
        orphan_deps = conn.execute(text("SELECT COUNT(*) FROM deployments d LEFT JOIN partners p ON d.partner_id = p.partner_id WHERE p.partner_id IS NULL")).scalar()
        orphan_deps_t = conn.execute(text("SELECT COUNT(*) FROM deployments d LEFT JOIN technicians t ON d.technician_id = t.technician_id WHERE t.technician_id IS NULL")).scalar()
        orphan_reports = conn.execute(text("SELECT COUNT(*) FROM field_reports r LEFT JOIN deployments d ON r.deployment_id = d.deployment_id WHERE d.deployment_id IS NULL")).scalar()
        orphan_inc = conn.execute(text("SELECT COUNT(*) FROM incident_reports i LEFT JOIN deployments d ON i.deployment_id = d.deployment_id WHERE d.deployment_id IS NULL")).scalar()

        # Load completed deployments for KPI & scenario verification
        df = pd.read_sql(
            text("SELECT * FROM deployments WHERE status = 'Completed'"),
            conn,
        )
        fc_df = pd.read_sql(text("SELECT * FROM regional_demand_forecasts"), conn)

    df["scheduled_date"] = pd.to_datetime(df["scheduled_date"])
    overall_kpis = {
        "completed_deployments": int(len(df)),
        "on_time_rate_pct": round(float(df["on_time_arrival"].mean() * 100), 2),
        "doc_completeness_pct": round(float(df["documentation_complete"].mean() * 100), 2),
        "rework_rate_pct": round(float(df["rework_required"].mean() * 100), 2),
        "avg_cost_per_deployment": round(float(df["total_cost"].mean()), 2),
        "avg_csat": round(float(df["customer_csat"].dropna().mean()), 2),
    }

    # Scenario 1: NE quality deterioration in Q4 2026 (Sep-Dec 2026)
    ne_early = df[(df["region"] == "Northeast") & (df["scheduled_date"] < "2026-09-01")]
    ne_recent = df[(df["region"] == "Northeast") & (df["scheduled_date"] >= "2026-09-01")]
    prt3_7_recent = df[(df["partner_id"].isin(["PRT-003", "PRT-007"])) & (df["scheduled_date"] >= "2026-09-01")]

    # Scenario 2: Texas forecast gap
    tx_fc = fc_df[(fc_df["region"] == "Texas") & (fc_df["record_type"] == "forecast")]
    tx_shortage_months = int((tx_fc["capacity_gap"] < 0).sum())
    tx_max_gap = round(float(tx_fc["capacity_gap"].min()), 1)

    # Scenario 3: PRT-011 vs PRT-018 effective cost per clean deployment
    def partner_stats(pid: str) -> dict:
        sub = df[df["partner_id"] == pid]
        base_avg = float((sub["labor_cost"] + sub["travel_cost"] + sub["materials_cost"]).mean())
        tot_avg = float(sub["total_cost"].mean())
        rw_rate = float(sub["rework_required"].mean())
        eff_clean = tot_avg / max(0.5, 1.0 - rw_rate * 0.5)  # adjusted risk-weighted view
        return {
            "partner_id": pid,
            "deployments": int(len(sub)),
            "on_time_pct": round(float(sub["on_time_arrival"].mean() * 100), 2),
            "doc_complete_pct": round(float(sub["documentation_complete"].mean() * 100), 2),
            "rework_pct": round(rw_rate * 100, 2),
            "avg_base_cost": round(base_avg, 2),
            "avg_total_cost_incl_rework": round(tot_avg, 2),
            "effective_clean_cost_index": round(eff_clean, 2),
            "avg_csat": round(float(sub["customer_csat"].dropna().mean()), 2),
        }

    # Correlation checks
    corr_site_prep_rework = round(float(df["site_prep_score"].corr(df["rework_required"].astype(float))), 3)
    corr_util_rework = round(float(df["tech_utilization_at_booking"].corr(df["rework_required"].astype(float))), 3)
    corr_doc_rework = round(float(df["documentation_complete"].astype(float).corr(df["rework_required"].astype(float))), 3)

    report = {
        "generated_date": str(date.today()),
        "table_counts": counts,
        "referential_integrity": {
            "orphan_technicians": int(orphan_techs or 0),
            "orphan_deployments_partner": int(orphan_deps or 0),
            "orphan_deployments_tech": int(orphan_deps_t or 0),
            "orphan_field_reports": int(orphan_reports or 0),
            "orphan_incidents": int(orphan_inc or 0),
            "all_passed": all(v == 0 for v in [orphan_techs, orphan_deps, orphan_deps_t, orphan_reports, orphan_inc]),
        },
        "overall_kpis": overall_kpis,
        "correlations": {
            "site_prep_vs_rework": corr_site_prep_rework,
            "utilization_vs_rework": corr_util_rework,
            "doc_complete_vs_rework": corr_doc_rework,
        },
        "scenarios": {
            "scenario_1_northeast_deterioration": {
                "ne_pre_sep2026_rework_pct": round(float(ne_early["rework_required"].mean() * 100), 2),
                "ne_sep_dec2026_rework_pct": round(float(ne_recent["rework_required"].mean() * 100), 2),
                "prt003_prt007_recent_rework_pct": round(float(prt3_7_recent["rework_required"].mean() * 100), 2),
                "prt003_prt007_recent_doc_pct": round(float(prt3_7_recent["documentation_complete"].mean() * 100), 2),
                "prt003_prt007_recent_avg_site_prep": round(float(prt3_7_recent["site_prep_score"].mean()), 1),
            },
            "scenario_2_texas_expansion": {
                "shortage_months_next_6m": tx_shortage_months,
                "max_monthly_capacity_gap": tx_max_gap,
                "monthly_capacity": float(tx_fc["available_capacity"].iloc[0]) if len(tx_fc) else 0.0,
                "peak_forecast_demand": float(tx_fc["deployments_count"].max()) if len(tx_fc) else 0.0,
            },
            "scenario_3_cost_vs_quality": {
                "PRT-011": partner_stats("PRT-011"),
                "PRT-018": partner_stats("PRT-018"),
            },
        },
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_DIR / "validation_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    rep = validate()
    print(json.dumps(rep, indent=2))
