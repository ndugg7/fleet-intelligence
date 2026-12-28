"""Transparent formula-based operational scenario simulator.

Allows managers to adjust demand growth, technician availability, partner
capacity additions, productivity, partner rates, and rework rate assumptions,
returning baseline vs. simulated outcomes with explicit formulas.
"""
from __future__ import annotations

from typing import Any

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


def simulate_scenario(
    db: Session,
    region: str | None = None,
    demand_growth_pct: float = 0.0,
    capacity_change_pct: float = 0.0,
    tech_availability_pct: float = 100.0,
    productivity_gain_pct: float = 0.0,
    rate_change_pct: float = 0.0,
    target_rework_rate_pct: float | None = None,
    additional_monthly_partner_slots: int = 0,
) -> dict[str, Any]:
    conn = db.get_bind()
    r_filter = " AND region = :r" if region and region != "All Regions" else ""
    params = {"r": region} if region and region != "All Regions" else {}

    fc_future = pd.read_sql(
        text(f"SELECT * FROM regional_demand_forecasts WHERE record_type = 'forecast'{r_filter}"),
        conn,
        params=params,
    )
    dep_hist = pd.read_sql(
        text(f"SELECT total_cost, labor_cost, rework_cost, rework_required, actual_hours, on_time_arrival, documentation_complete FROM deployments WHERE status = 'Completed'{r_filter}"),
        conn,
        params=params,
    )

    # Monthly baseline values (averaged over next 6 forecast months)
    months_n = max(1, int(fc_future["month"].nunique())) if not fc_future.empty else 6
    base_monthly_demand = float(fc_future["deployments_count"].sum()) / months_n if not fc_future.empty else 500.0
    base_monthly_capacity = float(fc_future["available_capacity"].sum()) / months_n if not fc_future.empty else 550.0

    base_avg_cost = float(dep_hist["total_cost"].mean()) if not dep_hist.empty else 1450.0
    base_avg_labor = float(dep_hist["labor_cost"].mean()) if not dep_hist.empty else 1050.0
    base_rework_rate = float(dep_hist["rework_required"].mean() * 100.0) if not dep_hist.empty else 4.8
    rw_rows = dep_hist[dep_hist["rework_required"] == 1] if not dep_hist.empty else pd.DataFrame()
    avg_cost_per_rework = float(rw_rows["rework_cost"].mean()) if not rw_rows.empty else 820.0
    base_on_time = float(dep_hist["on_time_arrival"].mean() * 100.0) if not dep_hist.empty else 94.0

    # Simulated demand & capacity formulas
    sim_demand = base_monthly_demand * (1.0 + demand_growth_pct / 100.0)
    effective_capacity_mult = (
        (1.0 + capacity_change_pct / 100.0)
        * (tech_availability_pct / 100.0)
        * (1.0 + productivity_gain_pct / 100.0)
    )
    sim_capacity = base_monthly_capacity * effective_capacity_mult + additional_monthly_partner_slots
    base_gap = base_monthly_capacity - base_monthly_demand
    sim_gap = sim_capacity - sim_demand
    base_util = (base_monthly_demand / max(1.0, base_monthly_capacity)) * 100.0
    sim_util = (sim_demand / max(1.0, sim_capacity)) * 100.0

    # Simulated rework & unit cost formulas
    if target_rework_rate_pct is not None:
        sim_rework_rate = max(0.5, min(25.0, float(target_rework_rate_pct)))
    else:
        # Overutilization above 92% pushes rework upward transparently
        util_penalty = max(0.0, sim_util - 92.0) * 0.14 - max(0.0, base_util - 92.0) * 0.14
        sim_rework_rate = max(0.8, min(25.0, base_rework_rate + util_penalty))

    labor_efficiency_mult = 1.0 / max(0.5, 1.0 + productivity_gain_pct / 100.0)
    sim_labor = base_avg_labor * (1.0 + rate_change_pct / 100.0) * labor_efficiency_mult
    base_expected_rw_cost = (base_rework_rate / 100.0) * avg_cost_per_rework
    sim_expected_rw_cost = (sim_rework_rate / 100.0) * avg_cost_per_rework
    non_labor_non_rw = max(0.0, base_avg_cost - base_avg_labor - base_expected_rw_cost)
    sim_avg_cost = sim_labor + non_labor_non_rw + sim_expected_rw_cost

    # Estimated on-time impact from utilization shift
    sim_on_time = max(70.0, min(99.5, base_on_time - max(0.0, sim_util - 90.0) * 0.22 + max(0.0, base_util - 90.0) * 0.22))

    # Technician headcount equivalent needed if shortage remains (assuming ~1.35 deployments/tech/month)
    est_extra_techs = max(0, int(round(abs(min(0.0, sim_gap)) / 1.35)))

    monthly_spend_base = base_monthly_demand * base_avg_cost
    monthly_spend_sim = sim_demand * sim_avg_cost

    return {
        "region": region or "All Regions",
        "assumptions": {
            "demand_growth_pct": demand_growth_pct,
            "capacity_change_pct": capacity_change_pct,
            "tech_availability_pct": tech_availability_pct,
            "productivity_gain_pct": productivity_gain_pct,
            "rate_change_pct": rate_change_pct,
            "target_rework_rate_pct": target_rework_rate_pct,
            "additional_monthly_partner_slots": additional_monthly_partner_slots,
        },
        "baseline": {
            "monthly_demand": round(base_monthly_demand, 1),
            "monthly_capacity": round(base_monthly_capacity, 1),
            "monthly_gap": round(base_gap, 1),
            "utilization_pct": round(base_util, 1),
            "rework_rate_pct": round(base_rework_rate, 2),
            "on_time_arrival_pct": round(base_on_time, 1),
            "avg_cost_per_deployment": round(base_avg_cost, 2),
            "monthly_total_spend": round(monthly_spend_base, 0),
        },
        "simulated": {
            "monthly_demand": round(sim_demand, 1),
            "monthly_capacity": round(sim_capacity, 1),
            "monthly_gap": round(sim_gap, 1),
            "utilization_pct": round(sim_util, 1),
            "rework_rate_pct": round(sim_rework_rate, 2),
            "on_time_arrival_pct": round(sim_on_time, 1),
            "avg_cost_per_deployment": round(sim_avg_cost, 2),
            "monthly_total_spend": round(monthly_spend_sim, 0),
        },
        "deltas": {
            "monthly_gap_change": round(sim_gap - base_gap, 1),
            "utilization_change_pts": round(sim_util - base_util, 1),
            "unit_cost_change": round(sim_avg_cost - base_avg_cost, 2),
            "monthly_spend_change": round(monthly_spend_sim - monthly_spend_base, 0),
            "estimated_additional_techs_needed": est_extra_techs,
            "quarterly_rework_cost_delta": round((sim_expected_rw_cost - base_expected_rw_cost) * sim_demand * 3.0, 0),
        },
        "formulas": [
            "Simulated Demand = Baseline Forecast Monthly Demand * (1 + demand_growth_pct/100)",
            "Simulated Capacity = Baseline Capacity * (1 + capacity_change/100) * (availability/100) * (1 + productivity/100) + added_slots",
            "Rework Elasticity = +0.14 percentage points per utilization point above 92% (unless overridden)",
            "Unit Cost = Adjusted Labor + Non-Labor Fixed + (Simulated Rework Rate * Avg Cost per Rework Event)",
            "Additional Techs Estimate = ceil(max(0, -Monthly Gap) / 1.35 deployments/tech/month)",
        ],
        "provenance": "scenario_assumption",
    }
