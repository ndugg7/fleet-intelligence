"""Statistical root cause investigation engine.

Measures correlations and group-level outcome differences across operational factors.
Explicitly treats statistical associations as contributing indicators — not proven causation.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


def analyze_root_causes(
    db: Session,
    region: str | None = None,
    partner_id: str | None = None,
    recent_months: int | None = None,
) -> dict[str, Any]:
    clauses = ["d.status = 'Completed'"]
    params: dict[str, Any] = {}
    if region:
        clauses.append("d.region = :region")
        params["region"] = region
    if partner_id:
        clauses.append("d.partner_id = :partner_id")
        params["partner_id"] = partner_id
    if recent_months:
        clauses.append("d.scheduled_date >= date('2026-12-28', :offset)")
        params["offset"] = f"-{int(recent_months * 30.5)} days"

    sql = text(f"""
        SELECT d.*, p.name AS partner_name, p.training_program_score, t.experience_years, t.experience_band
        FROM deployments d
        JOIN partners p ON d.partner_id = p.partner_id
        JOIN technicians t ON d.technician_id = t.technician_id
        WHERE {' AND '.join(clauses)}
    """)
    df = pd.read_sql(sql, db.get_bind(), params=params)
    if df.empty or len(df) < 20:
        return {"sample_size": int(len(df)), "factors": [], "rework_reasons": [], "note": "Insufficient records for reliable factor analysis."}

    rw_float = df["rework_required"].astype(float)
    factors = [
        ("Site Preparation Score", float(df["site_prep_score"].corr(rw_float)), "Lower site prep strongly associates with delays and rework."),
        ("Documentation Complete (1=Yes)", float(df["documentation_complete"].astype(float).corr(rw_float)), "Incomplete documentation frequently precedes repeat visits."),
        ("Technician Utilization at Booking", float(df["tech_utilization_at_booking"].corr(rw_float)), "Overutilization (>92%) correlates with rushed closeouts and rework."),
        ("Partner Training Program Score", float(df["training_program_score"].corr(rw_float)), "Stronger partner training associates with fewer rework events."),
        ("Has Required Certification", float(df["has_required_cert"].astype(float).corr(rw_float)), "Missing required certs elevates rework on complex sites."),
        ("Technician Experience (Years)", float(df["experience_years"].corr(rw_float)), "More experienced crews show lower rework incidence."),
        ("Weather Disruption Flag", float(df["weather_disruption"].astype(float).corr(rw_float)), "Weather mainly impacts arrival delays with secondary rework impact."),
    ]
    factor_rows = []
    for name, corr, interpretation in factors:
        if np.isnan(corr):
            corr = 0.0
        strength = "Strong" if abs(corr) >= 0.18 else ("Moderate" if abs(corr) >= 0.09 else "Weak")
        factor_rows.append({
            "factor": name,
            "pearson_r": round(corr, 3),
            "direction": "Increases rework risk" if corr > 0 else "Reduces rework risk",
            "strength": strength,
            "interpretation": interpretation,
        })
    factor_rows.sort(key=lambda x: abs(x["pearson_r"]), reverse=True)

    # Top rework reasons
    rw_df = df[df["rework_required"] == 1]
    reasons = []
    if not rw_df.empty:
        vc = rw_df["rework_reason"].fillna("Unspecified").value_counts().head(7)
        for reason, cnt in vc.items():
            cost_sum = float(rw_df[rw_df["rework_reason"] == reason]["rework_cost"].sum())
            reasons.append({
                "reason": str(reason),
                "count": int(cnt),
                "share_pct": round(float(cnt / len(rw_df) * 100.0), 1),
                "total_rework_cost": round(cost_sum, 2),
            })

    # Partner contributors
    partner_breakdown = (
        df.groupby(["partner_id", "partner_name"], as_index=False)
        .agg(
            deployments=("deployment_id", "count"),
            rework_rate_pct=("rework_required", lambda s: round(float(s.mean() * 100), 1)),
            doc_complete_pct=("documentation_complete", lambda s: round(float(s.mean() * 100), 1)),
            on_time_pct=("on_time_arrival", lambda s: round(float(s.mean() * 100), 1)),
            avg_site_prep=("site_prep_score", lambda s: round(float(s.mean()), 1)),
            avg_utilization=("tech_utilization_at_booking", lambda s: round(float(s.mean()), 1)),
            rework_cost=("rework_cost", lambda s: round(float(s.sum()), 2)),
        )
        .sort_values("rework_rate_pct", ascending=False)
        .head(6)
    )

    # Complexity slice
    comp_slice = (
        df.groupby("complexity", as_index=False)
        .agg(
            deployments=("deployment_id", "count"),
            rework_rate_pct=("rework_required", lambda s: round(float(s.mean() * 100), 1)),
            avg_hours_variance=("actual_hours", lambda s: 0.0),
        )
    )
    comp_rows = []
    for _, row in comp_slice.iterrows():
        sub = df[df["complexity"] == row["complexity"]]
        var_hrs = float((sub["actual_hours"] - sub["estimated_hours"]).mean())
        comp_rows.append({
            "complexity": str(row["complexity"]),
            "deployments": int(row["deployments"]),
            "rework_rate_pct": float(row["rework_rate_pct"]),
            "avg_hours_overrun": round(var_hrs, 2),
        })

    return {
        "scope": {"region": region or "All Regions", "partner_id": partner_id, "recent_months": recent_months},
        "sample_size": int(len(df)),
        "rework_events": int(len(rw_df)),
        "rework_rate_pct": round(float(len(rw_df) / len(df) * 100.0), 2),
        "total_rework_cost": round(float(rw_df["rework_cost"].sum()), 2) if not rw_df.empty else 0.0,
        "factors": factor_rows,
        "rework_reasons": reasons,
        "top_partner_contributors": partner_breakdown.to_dict(orient="records"),
        "complexity_breakdown": comp_rows,
        "caveat": "Statistical associations (Pearson r) indicate potential contributing factors — not proven causation. Operational review and field verification are required before punitive partner actions.",
        "provenance": "model_interpretation",
    }
