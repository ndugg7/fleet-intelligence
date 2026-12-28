"""Tests for synthetic dataset counts, referential integrity, and embedded scenarios."""
import pandas as pd
from sqlalchemy import text

from app.database import engine


def test_table_counts_meet_targets():
    with engine.connect() as conn:
        counts = {
            t: int(conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar() or 0)
            for t in [
                "partners", "technicians", "deployments", "field_reports",
                "customer_feedback", "incident_reports", "commercial_agreements",
                "documentation_records", "operational_costs", "partner_reviews",
                "regional_demand_forecasts", "source_registry", "external_wage_benchmarks",
            ]
        }
    assert counts["partners"] == 40
    assert counts["technicians"] == 600
    assert counts["deployments"] == 10500
    assert counts["field_reports"] == 2000
    assert counts["customer_feedback"] == 1000
    assert counts["incident_reports"] == 800
    assert counts["commercial_agreements"] == 40
    assert counts["documentation_records"] == 10000
    assert counts["operational_costs"] == 10000
    assert counts["partner_reviews"] == 40
    assert counts["source_registry"] >= 8
    assert counts["external_wage_benchmarks"] >= 5


def test_referential_integrity_zero_orphans():
    with engine.connect() as conn:
        checks = [
            "SELECT COUNT(*) FROM technicians t LEFT JOIN partners p ON t.partner_id = p.partner_id WHERE p.partner_id IS NULL",
            "SELECT COUNT(*) FROM deployments d LEFT JOIN partners p ON d.partner_id = p.partner_id WHERE p.partner_id IS NULL",
            "SELECT COUNT(*) FROM deployments d LEFT JOIN technicians t ON d.technician_id = t.technician_id WHERE t.technician_id IS NULL",
            "SELECT COUNT(*) FROM field_reports r LEFT JOIN deployments d ON r.deployment_id = d.deployment_id WHERE d.deployment_id IS NULL",
            "SELECT COUNT(*) FROM incident_reports i LEFT JOIN deployments d ON i.deployment_id = d.deployment_id WHERE d.deployment_id IS NULL",
        ]
        for q in checks:
            assert conn.execute(text(q)).scalar() == 0


def test_three_seeded_scenarios_exist():
    with engine.connect() as conn:
        df = pd.read_sql(text("SELECT * FROM deployments WHERE status = 'Completed'"), conn)
        fc = pd.read_sql(text("SELECT * FROM regional_demand_forecasts WHERE region='Texas' AND record_type='forecast'"), conn)

    df["scheduled_date"] = pd.to_datetime(df["scheduled_date"])
    # Scenario 1: NE quality deterioration
    ne_early = df[(df["region"] == "Northeast") & (df["scheduled_date"] < "2026-09-01")]["rework_required"].mean()
    ne_late = df[(df["region"] == "Northeast") & (df["scheduled_date"] >= "2026-09-01")]["rework_required"].mean()
    assert ne_late > ne_early + 0.03

    # Scenario 2: Texas expansion shortage
    assert (fc["capacity_gap"] < 0).sum() >= 3

    # Scenario 3: PRT-011 cheaper base rate but much higher rework than PRT-018
    p11 = df[df["partner_id"] == "PRT-011"]
    p18 = df[df["partner_id"] == "PRT-018"]
    assert p11["labor_cost"].mean() < p18["labor_cost"].mean()
    assert p11["rework_required"].mean() > p18["rework_required"].mean() * 4
