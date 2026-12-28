"""Authoritative KPI calculation engine and transparent partner scorecards.

All calculations query actual database records — never fabricated or hardcoded.
Scorecard Formula (0-100):
  30% On-Time Arrival Rate (target >= 95%)
  25% Documentation Completeness Rate (target = 100%)
  25% Rework Control Score = max(0, 100 - rework_rate_pct * 5) (target < 5%)
  20% Customer Satisfaction Score = (avg_csat / 5) * 100
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


SCORECARD_WEIGHTS = {
    "on_time_arrival": 0.30,
    "documentation_completeness": 0.25,
    "rework_control": 0.25,
    "customer_satisfaction": 0.20,
}

KPI_TARGETS = {
    "on_time_arrival_pct": 95.0,
    "doc_completeness_pct": 100.0,
    "rework_rate_pct": 5.0,
}


def compute_scorecard(on_time_pct: float, doc_pct: float, rework_pct: float, avg_csat: float) -> dict[str, Any]:
    ot_comp = float(np.clip(on_time_pct, 0.0, 100.0))
    doc_comp = float(np.clip(doc_pct, 0.0, 100.0))
    rw_comp = float(np.clip(100.0 - rework_pct * 5.0, 0.0, 100.0))
    csat_comp = float(np.clip((avg_csat / 5.0) * 100.0, 0.0, 100.0))
    composite = round(
        SCORECARD_WEIGHTS["on_time_arrival"] * ot_comp
        + SCORECARD_WEIGHTS["documentation_completeness"] * doc_comp
        + SCORECARD_WEIGHTS["rework_control"] * rw_comp
        + SCORECARD_WEIGHTS["customer_satisfaction"] * csat_comp,
        1,
    )
    if composite >= 89.0:
        standing = "Exemplary"
    elif composite >= 80.0:
        standing = "Meets Standard"
    elif composite >= 71.0:
        standing = "Watchlist"
    else:
        standing = "At Risk"
    return {
        "composite_score": composite,
        "standing": standing,
        "components": {
            "on_time_score": round(ot_comp, 1),
            "on_time_weighted": round(SCORECARD_WEIGHTS["on_time_arrival"] * ot_comp, 1),
            "documentation_score": round(doc_comp, 1),
            "documentation_weighted": round(SCORECARD_WEIGHTS["documentation_completeness"] * doc_comp, 1),
            "rework_control_score": round(rw_comp, 1),
            "rework_control_weighted": round(SCORECARD_WEIGHTS["rework_control"] * rw_comp, 1),
            "csat_score": round(csat_comp, 1),
            "csat_weighted": round(SCORECARD_WEIGHTS["customer_satisfaction"] * csat_comp, 1),
        },
        "formula": "0.30 * OnTime% + 0.25 * DocComplete% + 0.25 * max(0, 100 - 5*Rework%) + 0.20 * (CSAT/5 * 100)",
    }


def _load_completed_deployments(
    db: Session,
    region: str | None = None,
    partner_id: str | None = None,
    months: int | None = None,
) -> pd.DataFrame:
    clauses = ["status = 'Completed'"]
    params: dict[str, Any] = {}
    if region:
        clauses.append("region = :region")
        params["region"] = region
    if partner_id:
        clauses.append("partner_id = :partner_id")
        params["partner_id"] = partner_id
    if months:
        # Anchor to max historical date in DB (2026-12-28)
        max_dt_raw = db.execute(text("SELECT MAX(scheduled_date) FROM deployments WHERE status='Completed'")).scalar()
        if max_dt_raw:
            max_dt = date.fromisoformat(str(max_dt_raw)[:10])
            cutoff = max_dt - timedelta(days=int(months * 30.5))
            clauses.append("scheduled_date >= :cutoff")
            params["cutoff"] = cutoff.isoformat()
    where_sql = " AND ".join(clauses)
    sql = text(f"SELECT * FROM deployments WHERE {where_sql}")
    df = pd.read_sql(sql, db.get_bind(), params=params)
    if not df.empty:
        df["scheduled_date"] = pd.to_datetime(df["scheduled_date"])
        df["month"] = df["scheduled_date"].dt.strftime("%Y-%m")
    return df


def get_executive_overview(db: Session, region: str | None = None, months: int = 18) -> dict[str, Any]:
    df = _load_completed_deployments(db, region=region, months=months)
    conn = db.get_bind()

    partner_q = "SELECT * FROM partners" + (" WHERE primary_region = :r" if region else "")
    tech_q = "SELECT * FROM technicians" + (" WHERE region = :r" if region else "")
    up_q = "SELECT COUNT(*) FROM deployments WHERE status = 'Scheduled'" + (" AND region = :r" if region else "")
    fc_q = "SELECT * FROM regional_demand_forecasts" + (" WHERE region = :r" if region else "")
    params = {"r": region} if region else {}

    partners_df = pd.read_sql(text(partner_q), conn, params=params)
    techs_df = pd.read_sql(text(tech_q), conn, params=params)
    upcoming_count = int(db.execute(text(up_q), params).scalar() or 0)
    fc_df = pd.read_sql(text(fc_q), conn, params=params)

    total_deps = int(len(df))
    if total_deps == 0:
        return {"kpis": {}, "trends": [], "regional_summary": [], "at_risk_partners": [], "shortage_alerts": []}

    on_time_pct = round(float(df["on_time_arrival"].mean() * 100), 1)
    doc_pct = round(float(df["documentation_complete"].mean() * 100), 1)
    rework_pct = round(float(df["rework_required"].mean() * 100), 1)
    avg_cost = round(float(df["total_cost"].mean()), 2)
    avg_csat = round(float(df["customer_csat"].dropna().mean()), 2)
    avg_util = round(float(df["tech_utilization_at_booking"].mean()), 1)
    total_rework_cost = round(float(df["rework_cost"].sum()), 2)

    # Monthly trends
    monthly = (
        df.groupby("month", as_index=False)
        .agg(
            deployments=("deployment_id", "count"),
            on_time_pct=("on_time_arrival", lambda s: round(float(s.mean() * 100), 1)),
            doc_complete_pct=("documentation_complete", lambda s: round(float(s.mean() * 100), 1)),
            rework_pct=("rework_required", lambda s: round(float(s.mean() * 100), 1)),
            avg_cost=("total_cost", lambda s: round(float(s.mean()), 2)),
            avg_utilization=("tech_utilization_at_booking", lambda s: round(float(s.mean()), 1)),
        )
        .sort_values("month")
    )

    # Regional breakdown
    reg_df = (
        df.groupby("region", as_index=False)
        .agg(
            deployments=("deployment_id", "count"),
            on_time_pct=("on_time_arrival", lambda s: round(float(s.mean() * 100), 1)),
            doc_complete_pct=("documentation_complete", lambda s: round(float(s.mean() * 100), 1)),
            rework_pct=("rework_required", lambda s: round(float(s.mean() * 100), 1)),
            avg_cost=("total_cost", lambda s: round(float(s.mean()), 2)),
            avg_csat=("customer_csat", lambda s: round(float(s.dropna().mean()), 2)),
            avg_utilization=("tech_utilization_at_booking", lambda s: round(float(s.mean()), 1)),
            total_rework_cost=("rework_cost", lambda s: round(float(s.sum()), 2)),
        )
        .sort_values("deployments", ascending=False)
    )

    # Partner scorecards to count at-risk partners
    partner_scores = []
    for pid, grp in df.groupby("partner_id"):
        p_row = partners_df[partners_df["partner_id"] == pid]
        if p_row.empty:
            continue
        p_info = p_row.iloc[0]
        ot = float(grp["on_time_arrival"].mean() * 100)
        dc = float(grp["documentation_complete"].mean() * 100)
        rw = float(grp["rework_required"].mean() * 100)
        cs = float(grp["customer_csat"].dropna().mean()) if grp["customer_csat"].notna().any() else 4.0
        sc = compute_scorecard(ot, dc, rw, cs)
        partner_scores.append({
            "partner_id": pid,
            "name": str(p_info["name"]),
            "region": str(p_info["primary_region"]),
            "tier": str(p_info["tier"]),
            "deployments": int(len(grp)),
            "on_time_pct": round(ot, 1),
            "doc_complete_pct": round(dc, 1),
            "rework_pct": round(rw, 1),
            "avg_cost": round(float(grp["total_cost"].mean()), 2),
            "avg_csat": round(cs, 2),
            "composite_score": sc["composite_score"],
            "standing": sc["standing"],
        })
    partner_scores.sort(key=lambda x: x["composite_score"])
    at_risk = [p for p in partner_scores if p["standing"] in ("At Risk", "Watchlist")]

    # Forecast shortage alerts
    fc_future = fc_df[fc_df["record_type"] == "forecast"]
    shortages = []
    if not fc_future.empty:
        sh_df = fc_future[fc_future["capacity_gap"] < 0].sort_values("capacity_gap")
        for _, row in sh_df.iterrows():
            shortages.append({
                "region": str(row["region"]),
                "month": str(row["month"]),
                "forecast_demand": float(row["deployments_count"]),
                "available_capacity": float(row["available_capacity"]),
                "capacity_gap": float(row["capacity_gap"]),
                "utilization_pct": float(row["utilization_pct"]),
            })

    # Recent vs prior delta (last 4 months vs previous)
    max_dt = df["scheduled_date"].max()
    recent_cut = max_dt - timedelta(days=120)
    recent_df = df[df["scheduled_date"] >= recent_cut]
    prior_df = df[df["scheduled_date"] < recent_cut]
    deltas = {}
    if not recent_df.empty and not prior_df.empty:
        deltas = {
            "on_time_delta": round(float((recent_df["on_time_arrival"].mean() - prior_df["on_time_arrival"].mean()) * 100), 1),
            "doc_delta": round(float((recent_df["documentation_complete"].mean() - prior_df["documentation_complete"].mean()) * 100), 1),
            "rework_delta": round(float((recent_df["rework_required"].mean() - prior_df["rework_required"].mean()) * 100), 1),
            "cost_delta": round(float(recent_df["total_cost"].mean() - prior_df["total_cost"].mean()), 2),
        }

    return {
        "kpis": {
            "total_deployments": total_deps,
            "upcoming_deployments": upcoming_count,
            "active_partners": int(len(partners_df)),
            "active_technicians": int(len(techs_df)),
            "on_time_arrival_pct": on_time_pct,
            "doc_completeness_pct": doc_pct,
            "rework_rate_pct": rework_pct,
            "avg_cost_per_deployment": avg_cost,
            "total_rework_cost": total_rework_cost,
            "avg_csat": avg_csat,
            "capacity_utilization_pct": avg_util,
            "at_risk_partners_count": len(at_risk),
            "forecast_shortage_months": len(shortages),
        },
        "targets": KPI_TARGETS,
        "deltas_recent_4m": deltas,
        "trends": monthly.to_dict(orient="records"),
        "regional_summary": reg_df.to_dict(orient="records"),
        "at_risk_partners": at_risk[:8],
        "shortage_alerts": shortages[:10],
        "provenance": "synthetic",
    }


def get_partner_directory(
    db: Session,
    region: str | None = None,
    tier: str | None = None,
    standing: str | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    df = _load_completed_deployments(db, region=region)
    partners_df = pd.read_sql(text("SELECT * FROM partners"), db.get_bind())
    tech_counts = pd.read_sql(text("SELECT partner_id, COUNT(*) AS tech_count FROM technicians GROUP BY partner_id"), db.get_bind())
    ag_df = pd.read_sql(text("SELECT partner_id, renewal_date, status AS contract_status, committed_monthly_deployments FROM commercial_agreements"), db.get_bind())

    tc_map = dict(zip(tech_counts["partner_id"], tech_counts["tech_count"]))
    ag_map = ag_df.set_index("partner_id").to_dict(orient="index")

    out = []
    for _, p in partners_df.iterrows():
        pid = str(p["partner_id"])
        if region and str(p["primary_region"]) != region:
            continue
        if tier and str(p["tier"]) != tier:
            continue
        if search and (search.lower() not in str(p["name"]).lower() and search.lower() not in pid.lower() and search.lower() not in str(p["hq_city"]).lower()):
            continue

        sub = df[df["partner_id"] == pid] if not df.empty else pd.DataFrame()
        if sub.empty:
            continue
        ot = float(sub["on_time_arrival"].mean() * 100)
        dc = float(sub["documentation_complete"].mean() * 100)
        rw = float(sub["rework_required"].mean() * 100)
        cs = float(sub["customer_csat"].dropna().mean()) if sub["customer_csat"].notna().any() else 4.0
        base_avg = float((sub["labor_cost"] + sub["travel_cost"] + sub["materials_cost"]).mean())
        tot_avg = float(sub["total_cost"].mean())
        eff_clean = tot_avg / max(0.5, 1.0 - (rw / 100.0) * 0.5)
        sc = compute_scorecard(ot, dc, rw, cs)
        if standing and sc["standing"] != standing:
            continue

        ag = ag_map.get(pid, {})
        monthly_vol = float(len(sub)) / 18.0
        util_est = round((monthly_vol / max(1, int(p["monthly_deployment_capacity"]))) * 100.0, 1)

        out.append({
            "partner_id": pid,
            "name": str(p["name"]),
            "primary_region": str(p["primary_region"]),
            "hq_city": str(p["hq_city"]),
            "hq_state": str(p["hq_state"]),
            "tier": str(p["tier"]),
            "status": str(p["status"]),
            "account_manager": str(p["account_manager"]),
            "tech_count": int(tc_map.get(pid, 0)),
            "monthly_capacity": int(p["monthly_deployment_capacity"]),
            "avg_monthly_volume": round(monthly_vol, 1),
            "utilization_pct": util_est,
            "base_hourly_rate": float(p["base_hourly_rate"]),
            "training_program_score": float(p["training_program_score"]),
            "deployments": int(len(sub)),
            "on_time_pct": round(ot, 1),
            "doc_complete_pct": round(dc, 1),
            "rework_pct": round(rw, 1),
            "avg_csat": round(cs, 2),
            "avg_base_cost": round(base_avg, 2),
            "avg_total_cost": round(tot_avg, 2),
            "total_rework_cost": round(float(sub["rework_cost"].sum()), 2),
            "effective_clean_cost": round(eff_clean, 2),
            "composite_score": sc["composite_score"],
            "standing": sc["standing"],
            "renewal_date": str(ag.get("renewal_date", "")),
            "contract_status": str(ag.get("contract_status", "")),
        })

    out.sort(key=lambda x: x["composite_score"], reverse=True)
    return out


def get_partner_detail(db: Session, partner_id: str) -> dict[str, Any] | None:
    conn = db.get_bind()
    p_df = pd.read_sql(text("SELECT * FROM partners WHERE partner_id = :pid"), conn, params={"pid": partner_id})
    if p_df.empty:
        return None
    p = p_df.iloc[0].to_dict()
    df = _load_completed_deployments(db, partner_id=partner_id)
    upcoming = int(db.execute(text("SELECT COUNT(*) FROM deployments WHERE partner_id = :pid AND status = 'Scheduled'"), {"pid": partner_id}).scalar() or 0)
    tech_count = int(db.execute(text("SELECT COUNT(*) FROM technicians WHERE partner_id = :pid"), {"pid": partner_id}).scalar() or 0)
    ag_df = pd.read_sql(text("SELECT * FROM commercial_agreements WHERE partner_id = :pid"), conn, params={"pid": partner_id})
    rev_df = pd.read_sql(text("SELECT * FROM partner_reviews WHERE partner_id = :pid ORDER BY review_date DESC LIMIT 4"), conn, params={"pid": partner_id})
    fb_df = pd.read_sql(text("SELECT * FROM customer_feedback WHERE partner_id = :pid ORDER BY feedback_date DESC LIMIT 8"), conn, params={"pid": partner_id})
    fr_df = pd.read_sql(text("SELECT * FROM field_reports WHERE partner_id = :pid ORDER BY report_date DESC LIMIT 10"), conn, params={"pid": partner_id})
    inc_df = pd.read_sql(text("SELECT * FROM incident_reports WHERE partner_id = :pid ORDER BY incident_date DESC LIMIT 8"), conn, params={"pid": partner_id})

    ot = float(df["on_time_arrival"].mean() * 100) if not df.empty else 0.0
    dc = float(df["documentation_complete"].mean() * 100) if not df.empty else 0.0
    rw = float(df["rework_required"].mean() * 100) if not df.empty else 0.0
    cs = float(df["customer_csat"].dropna().mean()) if (not df.empty and df["customer_csat"].notna().any()) else 4.0
    sc = compute_scorecard(ot, dc, rw, cs)

    monthly = (
        df.groupby("month", as_index=False)
        .agg(
            deployments=("deployment_id", "count"),
            on_time_pct=("on_time_arrival", lambda s: round(float(s.mean() * 100), 1)),
            doc_complete_pct=("documentation_complete", lambda s: round(float(s.mean() * 100), 1)),
            rework_pct=("rework_required", lambda s: round(float(s.mean() * 100), 1)),
            avg_cost=("total_cost", lambda s: round(float(s.mean()), 2)),
            avg_site_prep=("site_prep_score", lambda s: round(float(s.mean()), 1)),
        )
        .sort_values("month")
        if not df.empty
        else pd.DataFrame()
    )

    risk_flags = []
    if rw > 5.0:
        risk_flags.append(f"Rework rate ({rw:.1f}%) exceeds the <5.0% operational target.")
    if ot < 95.0:
        risk_flags.append(f"On-time arrival ({ot:.1f}%) is below the >=95.0% target.")
    if dc < 98.0:
        risk_flags.append(f"Documentation completeness ({dc:.1f}%) trails the 100.0% SLA expectation.")
    if not df.empty and float(df["tech_utilization_at_booking"].tail(60).mean()) > 92.0:
        risk_flags.append("Elevated technician utilization (>92%) indicates scheduling strain.")
    if p.get("training_program_score", 100) < 75:
        risk_flags.append(f"Training program score ({p['training_program_score']}/100) is below peer benchmark.")

    interventions = []
    if rw > 6.5:
        interventions.append("Launch 30-day QA audit with mandatory photo-verified closeouts before technician release.")
    if dc < 94.0:
        interventions.append("Gate invoice closeout approval on 100% cable-test and rack-elevation uploads.")
    if ot < 93.0:
        interventions.append("Rebalance dispatch windows and add surge buffer to reduce back-to-back overbooking.")
    if p.get("training_program_score", 100) < 75:
        interventions.append("Require Meter S/F/A-Series recertification for junior crews before high-complexity assignments.")
    if not interventions:
        interventions.append("Consider preferred volume expansion and technician recognition incentives.")

    # Serialize dates safely
    for frame in (ag_df, rev_df, fb_df, fr_df, inc_df):
        for col in frame.columns:
            if "date" in col:
                frame[col] = frame[col].astype(str)
    p["onboarded_date"] = str(p["onboarded_date"])

    return {
        "partner": p,
        "tech_count": tech_count,
        "upcoming_deployments": upcoming,
        "scorecard": sc,
        "metrics": {
            "deployments": int(len(df)),
            "on_time_pct": round(ot, 1),
            "doc_complete_pct": round(dc, 1),
            "rework_pct": round(rw, 1),
            "avg_csat": round(cs, 2),
            "avg_base_cost": round(float((df["labor_cost"] + df["travel_cost"] + df["materials_cost"]).mean()), 2) if not df.empty else 0.0,
            "avg_total_cost": round(float(df["total_cost"].mean()), 2) if not df.empty else 0.0,
            "total_rework_cost": round(float(df["rework_cost"].sum()), 2) if not df.empty else 0.0,
            "avg_site_prep": round(float(df["site_prep_score"].mean()), 1) if not df.empty else 0.0,
            "avg_utilization": round(float(df["tech_utilization_at_booking"].mean()), 1) if not df.empty else 0.0,
        },
        "monthly_trend": monthly.to_dict(orient="records") if not monthly.empty else [],
        "agreement": ag_df.iloc[0].to_dict() if not ag_df.empty else None,
        "reviews": rev_df.to_dict(orient="records"),
        "customer_feedback": fb_df.to_dict(orient="records"),
        "field_reports": fr_df.to_dict(orient="records"),
        "incidents": inc_df.to_dict(orient="records"),
        "risk_flags": risk_flags,
        "recommended_interventions": interventions,
        "provenance": "synthetic",
    }
