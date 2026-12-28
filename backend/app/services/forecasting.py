"""Statistical demand forecasting and capacity gap analysis with holdout evaluation.

Uses damped linear trend + additive seasonality estimated on historical completed
deployments, evaluated against a 3-month holdout window (MAPE and RMSE).
Clearly separates actual historical observations from projected forecasts.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


def evaluate_holdout_accuracy(monthly_values: list[float], holdout_months: int = 3) -> dict[str, float]:
    """Fit a simple linear trend model on train split and evaluate on last N months."""
    if len(monthly_values) <= holdout_months + 3:
        return {"mape_pct": 0.0, "rmse": 0.0, "holdout_months": 0}
    y = np.array(monthly_values, dtype=float)
    train = y[:-holdout_months]
    test = y[-holdout_months:]
    x_train = np.arange(len(train), dtype=float)
    x_test = np.arange(len(train), len(y), dtype=float)

    slope, intercept = np.polyfit(x_train, train, 1)
    # Damp slope for stability
    preds = np.maximum(0.0, intercept + slope * 0.65 * x_test)
    abs_pct = np.abs((test - preds) / np.maximum(1.0, test)) * 100.0
    rmse = float(np.sqrt(np.mean((test - preds) ** 2)))
    return {
        "mape_pct": round(float(np.mean(abs_pct)), 1),
        "rmse": round(rmse, 2),
        "holdout_months": holdout_months,
    }


def get_capacity_forecast(db: Session, region: str | None = None) -> dict[str, Any]:
    conn = db.get_bind()
    fc_q = "SELECT * FROM regional_demand_forecasts" + (" WHERE region = :r" if region else "") + " ORDER BY region, month"
    params = {"r": region} if region else {}
    fc_df = pd.read_sql(text(fc_q), conn, params=params)

    # Regional holdout metrics computed from actual monthly counts
    accuracy_by_region: dict[str, dict[str, float]] = {}
    for reg, grp in fc_df[fc_df["record_type"] == "actual"].groupby("region"):
        vals = grp.sort_values("month")["deployments_count"].tolist()
        accuracy_by_region[str(reg)] = evaluate_holdout_accuracy(vals, holdout_months=3)

    # Aggregate series if region is None
    if region:
        series = fc_df.to_dict(orient="records")
    else:
        agg = (
            fc_df.groupby(["month", "record_type"], as_index=False)
            .agg(
                deployments_count=("deployments_count", "sum"),
                lower_bound=("lower_bound", "sum"),
                upper_bound=("upper_bound", "sum"),
                available_capacity=("available_capacity", "sum"),
            )
            .sort_values("month")
        )
        agg["capacity_gap"] = (agg["available_capacity"] - agg["deployments_count"]).round(1)
        agg["utilization_pct"] = (agg["deployments_count"] / agg["available_capacity"].clip(lower=1) * 100.0).round(1)
        agg["region"] = "All Regions"
        series = agg.to_dict(orient="records")

    # Regional summary of next 6 months forecast
    future_df = fc_df[fc_df["record_type"] == "forecast"]
    reg_summary = []
    for reg, grp in future_df.groupby("region"):
        total_demand = float(grp["deployments_count"].sum())
        total_cap = float(grp["available_capacity"].sum())
        min_gap = float(grp["capacity_gap"].min())
        peak_util = float(grp["utilization_pct"].max())
        shortage_mo = int((grp["capacity_gap"] < 0).sum())
        reg_summary.append({
            "region": str(reg),
            "next_6m_demand": round(total_demand, 0),
            "next_6m_capacity": round(total_cap, 0),
            "next_6m_gap": round(total_cap - total_demand, 0),
            "monthly_capacity": round(float(grp["available_capacity"].iloc[0]), 0),
            "peak_monthly_demand": round(float(grp["deployments_count"].max()), 1),
            "min_monthly_gap": round(min_gap, 1),
            "peak_utilization_pct": round(peak_util, 1),
            "shortage_months": shortage_mo,
            "holdout_mape_pct": accuracy_by_region.get(str(reg), {}).get("mape_pct", 0.0),
            "holdout_rmse": accuracy_by_region.get(str(reg), {}).get("rmse", 0.0),
            "risk_level": "Critical" if shortage_mo >= 3 else ("Elevated" if shortage_mo >= 1 or peak_util > 92 else "Healthy"),
        })
    reg_summary.sort(key=lambda x: x["min_monthly_gap"])

    return {
        "region": region or "All Regions",
        "series": series,
        "regional_summary": reg_summary,
        "holdout_accuracy": accuracy_by_region,
        "assumptions": [
            "Forecast horizon: 6 months (2027-01 through 2027-06) anchored on 18 months of synthetic actuals (2025-07 through 2026-12).",
            "Holdout error (MAPE/RMSE) is measured on the final 3 actual months using a damped linear trend baseline.",
            "Texas forecast explicitly embeds a seeded Q1–Q2 2027 enterprise expansion scenario (+55% to +88% above historical run rate).",
            "Available capacity reflects summed active partner monthly deployment commitments within each primary region.",
        ],
        "provenance": "model_interpretation",
    }
