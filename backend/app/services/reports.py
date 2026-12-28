"""Downloadable operational briefing & review report generators (Markdown).

All numbers are queried live from the database and tagged with data provenance.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from app.services.forecasting import get_capacity_forecast
from app.services.kpi_engine import get_executive_overview, get_partner_detail, get_partner_directory
from app.services.root_cause import analyze_root_causes


def generate_executive_briefing(db: Session, region: str | None = None) -> str:
    ov = get_executive_overview(db, region=region)
    fc = get_capacity_forecast(db, region=region)
    rc = analyze_root_causes(db, region=region, recent_months=4)
    k = ov["kpis"]
    d = ov.get("deltas_recent_4m", {})

    at_risk_lines = "\n".join(
        f"- **{p['partner_id']} — {p['name']}** ({p['region']}): Score **{p['composite_score']}** ({p['standing']}), "
        f"On-Time {p['on_time_pct']}%, Doc {p['doc_complete_pct']}%, Rework {p['rework_pct']}%"
        for p in ov["at_risk_partners"][:6]
    ) or "- No partners currently below watchlist threshold."

    shortage_lines = "\n".join(
        f"- **{s['region']} ({s['month']})**: Forecast {s['forecast_demand']:.0f} vs Capacity {s['available_capacity']:.0f} "
        f"(Gap: **{s['capacity_gap']:.0f}**, Util: {s['utilization_pct']:.1f}%)"
        for s in ov["shortage_alerts"][:6]
    ) or "- No projected monthly shortages across the next 6 months."

    factor_lines = "\n".join(
        f"- **{f['factor']}**: r = {f['pearson_r']} ({f['strength']}) — {f['interpretation']}"
        for f in rc.get("factors", [])[:5]
    )

    scope_label = region or "All Regions"
    return f"""# Fleet Intelligence — Weekly Operational Briefing
**Author / Platform:** Independent PoC by Nandlal Duggirala  
**Generated:** {date.today().isoformat()}  
**Scope:** {scope_label}  
**Data Notice:** Generated from deterministic synthetic operational records (`SYN-001`) combined with public Meter KPI targets (`PUB-005`). Advisory only — subject to human review.

---

## 1. Executive KPI Snapshot
| Metric | Actual | Target | Recent 4M Delta | Status |
|---|---|---|---|---|
| Completed Deployments (18M) | {k['total_deployments']:,} | — | — | Historical |
| Upcoming Scheduled Deployments | {k['upcoming_deployments']:,} | — | — | Pipeline |
| On-Time Technician Arrival | {k['on_time_arrival_pct']}% | ≥ 95.0% | {d.get('on_time_delta', 0):+.1f} pts | {'Meets' if k['on_time_arrival_pct'] >= 95 else 'Below Target'} |
| Documentation Completeness | {k['doc_completeness_pct']}% | 100.0% | {d.get('doc_delta', 0):+.1f} pts | {'Meets' if k['doc_completeness_pct'] >= 99.5 else 'Gap'} |
| Installation Rework Rate | {k['rework_rate_pct']}% | < 5.0% | {d.get('rework_delta', 0):+.1f} pts | {'Meets' if k['rework_rate_pct'] < 5 else 'Above Cap'} |
| Avg Cost / Deployment | ${k['avg_cost_per_deployment']:,.2f} | — | ${d.get('cost_delta', 0):+.2f} | Synthetic |
| Total Rework Cost (18M) | ${k['total_rework_cost']:,.2f} | Minimize | — | Opportunity |
| Active Partners / Technicians | {k['active_partners']} / {k['active_technicians']} | — | — | Coverage |

## 2. Partners Requiring Attention
{at_risk_lines}

## 3. Projected Capacity Shortages (Next 6 Months)
{shortage_lines}

## 4. Contributing Factor Signals (Last 4 Months, Statistical Association)
{factor_lines}

> **Analytical Caveat:** Correlations (Pearson *r*) identify potential contributing factors, not proven causation.

## 5. Recommended Advisory Actions (Human Review Required)
1. **Northeast Quality Containment:** Enforce 48-hour pre-dispatch site readiness gate and pair uncertified junior technicians with certified leads at `PRT-003` and `PRT-007`.
2. **Texas Expansion Readiness:** Execute volume expansion addendum with high-performing `PRT-015` (Lonestar Fiber & Rack) and complete renewal negotiations ahead of Q1–Q2 2027 surge.
3. **Total-Cost Partner Governance:** Evaluate partner awards on effective total cost (including rework + repeat visits), not lowest nominal hourly rate (`PRT-011` vs `PRT-018`).
"""


def generate_partner_review_report(db: Session, partner_id: str) -> str | None:
    detail = get_partner_detail(db, partner_id)
    if not detail:
        return None
    p = detail["partner"]
    m = detail["metrics"]
    sc = detail["scorecard"]
    ag = detail.get("agreement") or {}

    flags = "\n".join(f"- {f}" for f in detail["risk_flags"]) or "- No active SLA risk flags."
    actions = "\n".join(f"- {a}" for a in detail["recommended_interventions"])

    return f"""# Partner Performance Review — {p['partner_id']} ({p['name']})
**Generated:** {date.today().isoformat()}  
**Region:** {p['primary_region']} ({p['hq_city']}, {p['hq_state']}) | **Tier:** {p['tier']} | **Account Manager:** {p['account_manager']}  
**Data Notice:** Synthetic operational dataset (`SYN-001`). Advisory document for Fleet Partnerships review.

---

## Composite Scorecard: **{sc['composite_score']} / 100 ({sc['standing']})**
Formula: `{sc['formula']}`

- On-Time Arrival: **{m['on_time_pct']}%** (weighted {sc['components']['on_time_weighted']} pts)
- Documentation Completeness: **{m['doc_complete_pct']}%** (weighted {sc['components']['documentation_weighted']} pts)
- Rework Rate: **{m['rework_pct']}%** (weighted {sc['components']['rework_control_weighted']} pts)
- Customer CSAT: **{m['avg_csat']} / 5.0** (weighted {sc['components']['csat_weighted']} pts)

## Commercial & Capacity Snapshot
- Historical Completed Deployments: **{m['deployments']}** | Upcoming Scheduled: **{detail['upcoming_deployments']}**
- Technicians: **{detail['tech_count']}** | Monthly Capacity: **{p['monthly_deployment_capacity']} deployments**
- Base Hourly Rate: **${p['base_hourly_rate']:.2f}/hr** | Avg Total Cost (incl. rework): **${m['avg_total_cost']:,.2f}**
- Cumulative Rework Cost: **${m['total_rework_cost']:,.2f}**
- Contract Renewal Date: **{ag.get('renewal_date', 'N/A')}** ({ag.get('status', 'N/A')})
- Rework Liability Clause: **{ag.get('rework_liability_clause', 'N/A')}**

## Risk Indicators
{flags}

## Recommended Interventions (Subject to Human Review)
{actions}
"""


def generate_negotiation_brief(db: Session) -> str:
    partners = get_partner_directory(db)
    due = sorted(
        [p for p in partners if p.get("contract_status") in ("Renewal Due", "Under Review")],
        key=lambda x: x["renewal_date"],
    )
    rows = "\n".join(
        f"| {p['partner_id']} | {p['name']} | {p['primary_region']} | {p['renewal_date']} | ${p['base_hourly_rate']:.2f} | ${p['effective_clean_cost']:,.0f} | {p['rework_pct']}% | {p['composite_score']} ({p['standing']}) |"
        for p in due[:12]
    )
    return f"""# Commercial Negotiation Preparation Brief
**Generated:** {date.today().isoformat()}  
**Data Notice:** Synthetic commercial agreements (`SYN-001`) anchored to BLS SOC 49-2022 public wage benchmarks (`EXT-001`, `EXT-002`).

| Partner ID | Name | Region | Renewal | Base $/Hr | Effective Clean Cost | Rework % | Score |
|---|---|---|---|---:|---:|---:|---|
{rows}

## Negotiation Principles
- Balance **reliability, documentation discipline, rework liability, capacity commitment, and total cost** — avoid selecting solely on lowest hourly sticker price.
- Pair volume expansion commitments with clear technician certification requirements and rework cost-recovery clauses.
- Benchmark base labor expectations against BLS OEWS SOC 49-2022 regional mean wages while recognizing contractor overhead, insurance, tools, and dispatch margins.
"""
