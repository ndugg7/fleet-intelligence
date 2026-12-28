"""Tests for KPI engine, partner scorecards, forecasting, scenario simulation, and root cause."""
from app.database import SessionLocal
from app.services.forecasting import evaluate_holdout_accuracy, get_capacity_forecast
from app.services.kpi_engine import compute_scorecard, get_executive_overview, get_partner_detail
from app.services.root_cause import analyze_root_causes
from app.services.scenario import simulate_scenario


def test_scorecard_formula():
    sc = compute_scorecard(on_time_pct=96.0, doc_pct=100.0, rework_pct=2.0, avg_csat=4.6)
    expected = round(0.30 * 96.0 + 0.25 * 100.0 + 0.25 * 90.0 + 0.20 * 92.0, 1)
    assert sc["composite_score"] == expected
    assert sc["standing"] == "Exemplary"


def test_overview_matches_db_totals():
    with SessionLocal() as db:
        ov = get_executive_overview(db)
        assert ov["kpis"]["total_deployments"] == 10000
        assert ov["kpis"]["upcoming_deployments"] == 500
        assert ov["kpis"]["active_partners"] == 40
        assert ov["kpis"]["active_technicians"] == 600
        assert 85.0 <= ov["kpis"]["on_time_arrival_pct"] <= 98.0
        assert ov["kpis"]["forecast_shortage_months"] >= 3


def test_partner_detail_prt003():
    with SessionLocal() as db:
        d = get_partner_detail(db, "PRT-003")
        assert d is not None
        assert d["partner"]["primary_region"] == "Northeast"
        assert len(d["risk_flags"]) >= 1
        assert len(d["recommended_interventions"]) >= 1


def test_holdout_accuracy_and_forecast():
    res = evaluate_holdout_accuracy([100, 102, 105, 107, 110, 111, 114, 116, 118, 121], holdout_months=3)
    assert res["holdout_months"] == 3
    assert res["mape_pct"] < 15.0

    with SessionLocal() as db:
        fc = get_capacity_forecast(db, region="Texas")
        assert len(fc["series"]) == 24
        tx = fc["regional_summary"][0]
        assert tx["shortage_months"] >= 3


def test_scenario_simulator_monotonic():
    with SessionLocal() as db:
        base = simulate_scenario(db, region="Texas", demand_growth_pct=0.0)
        surge = simulate_scenario(db, region="Texas", demand_growth_pct=40.0)
        added = simulate_scenario(db, region="Texas", demand_growth_pct=40.0, additional_monthly_partner_slots=60)
        assert surge["simulated"]["monthly_demand"] > base["simulated"]["monthly_demand"]
        assert surge["simulated"]["monthly_gap"] < base["simulated"]["monthly_gap"]
        assert added["simulated"]["monthly_gap"] > surge["simulated"]["monthly_gap"]


def test_root_cause_identifies_ne_factors():
    with SessionLocal() as db:
        rc = analyze_root_causes(db, region="Northeast", recent_months=4)
        assert rc["sample_size"] > 100
        assert rc["rework_rate_pct"] > 7.0
        assert any(p["partner_id"] in ("PRT-003", "PRT-007") for p in rc["top_partner_contributors"][:3])
