"""Ingest verified public company summaries, external benchmarks, SOPs, and synthetic
operational documents into the RAG knowledge base and build the hybrid BM25 + LSA index.
"""
from __future__ import annotations

import sys
from datetime import UTC, date, datetime
from pathlib import Path

from sqlalchemy import text

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.database import SessionLocal
from app.models import KnowledgeChunk, KnowledgeDocument
from app.services.rag import chunk_text, retriever

TODAY = date(2026, 12, 28)

PUBLIC_AND_INTERNAL_DOCS = [
    {
        "doc_id": "KB-PUB-001",
        "title": "Meter Fleet Overview & Standardized Deployment Model",
        "source_type": "public_company",
        "provenance": "public",
        "verification_status": "Verified public info (search summary)",
        "source_url": "https://www.meter.com/fleet",
        "region": None,
        "operational_category": "Company & Process",
        "doc_date": TODAY,
        "content": (
            "Meter Fleet is Meter's curated global installation ecosystem of vetted, owner-operated low-voltage "
            "installation partners and technicians. Technicians receive standardized training on Meter hardware, "
            "software tools, rack layouts, and closeout documentation standards. Meter typically schedules local "
            "technicians 24 to 48 hours ahead of deployments and uses the same partner ecosystem for ongoing "
            "service calls, break-fix maintenance, and hardware refreshes across enterprise locations."
        ),
    },
    {
        "doc_id": "KB-PUB-002",
        "title": "Meter Network Stack — Hardware & Meter Command",
        "source_type": "public_company",
        "provenance": "public",
        "verification_status": "Verified public info (search summary)",
        "source_url": "https://www.meter.com/network",
        "region": None,
        "operational_category": "Product & Hardware",
        "doc_date": TODAY,
        "content": (
            "Meter provides vertically integrated enterprise Network-as-a-Service (NaaS) infrastructure including "
            "custom-designed F-Series firewalls (F1, F2, F3), S-Series multi-gigabit PoE++ switches (S1, S2, S3), "
            "A-Series tri-band Wi-Fi 7 access points, Meter Cellular for indoor coverage, and Meter Command — a "
            "natural-language network management interface. Physical installation quality and accurate port mapping "
            "directly govern software telemetry and customer day-one reliability."
        ),
    },
    {
        "doc_id": "KB-PUB-003",
        "title": "Fleet Partnerships Hiring Mandate & KPI Standards",
        "source_type": "public_company",
        "provenance": "public",
        "verification_status": "Verified public info (search summary)",
        "source_url": "https://jobs.ashbyhq.com/meter/9bb3ea7b-f633-418e-a570-4ab4d9055b90",
        "region": None,
        "operational_category": "KPI Standards",
        "doc_date": TODAY,
        "content": (
            "Public Fleet Partnerships role objectives center on maintaining >=95% on-time technician arrival, "
            "100% documentation completeness, and <5% installation rework. Core responsibilities include "
            "proactive forecasting of partner capacity against projected deployment demand, partner scorecard "
            "reviews and structured improvement plans, commercial rate and MSA negotiation, lowering total cost "
            "without sacrificing quality, and technician recognition and incentive programs."
        ),
    },
    {
        "doc_id": "KB-PUB-004",
        "title": "Meter Partners Ecosystem & Series C Growth Context",
        "source_type": "public_company",
        "provenance": "public",
        "verification_status": "Verified public info (search summary)",
        "source_url": "https://www.meter.com/partners",
        "region": None,
        "operational_category": "Strategic Context",
        "doc_date": date(2025, 6, 15),
        "content": (
            "In June 2025, Meter announced a $170M Series C financing round led by General Catalyst at a $1B valuation "
            "with participation from Baillie Gifford, J.P. Morgan, Microsoft, Sequoia Capital, and Tishman Speyer. "
            "Scaling multi-site enterprise rollouts requires expanding local low-voltage integration partnerships "
            "while holding consistent deployment quality across regions."
        ),
    },
    {
        "doc_id": "KB-EXT-001",
        "title": "BLS OEWS Wage Reference — SOC 49-2022 Telecommunications Installers",
        "source_type": "external_benchmark",
        "provenance": "external",
        "verification_status": "Verified BLS release",
        "source_url": "https://www.bls.gov/oes/",
        "region": None,
        "operational_category": "Commercial Benchmarks",
        "doc_date": TODAY,
        "content": (
            "U.S. Bureau of Labor Statistics OEWS benchmarks for SOC 49-2022 (Telecommunications Equipment Installers "
            "and Repairers, Except Line Installers): May 2023 national median hourly wage $29.46 ($61,270 annual), "
            "mean hourly $30.77, 25th percentile $23.01, 75th percentile $37.61, employment 159,670. "
            "May 2022 state hourly mean benchmarks: Massachusetts $38.41, California $34.23, New York $31.50, "
            "Illinois $29.58, Texas $25.25. Note: contractor billing rates in partner MSAs include overhead, "
            "benefits, licensing, tools, insurance, dispatch, and margin above base W-2 technician wages."
        ),
    },
    {
        "doc_id": "KB-SOP-001",
        "title": "Illustrative SOP: Pre-Dispatch Site Readiness & Closeout Gate",
        "source_type": "sop",
        "provenance": "synthetic",
        "verification_status": "Illustrative synthetic SOP",
        "source_url": None,
        "region": None,
        "operational_category": "Standard Operating Procedure",
        "doc_date": date(2026, 8, 1),
        "content": (
            "[ILLUSTRATIVE SYNTHETIC SOP] Before dispatching low-voltage crews on Medium, High, or Enterprise builds, "
            "dispatch must verify MDF/IDF closet power, GC framing completion, and conduit access 48 hours prior. "
            "Closeout requires three mandatory artifacts: (1) high-resolution rack elevation photos, (2) Fluke Cat6A/fiber "
            "test result exports, and (3) verified as-built switch port mapping. Missing artifacts block final closeout."
        ),
    },
    {
        "doc_id": "KB-SOP-002",
        "title": "Illustrative SOP: Partner Escalation, PIP & Incentive Tiers",
        "source_type": "sop",
        "provenance": "synthetic",
        "verification_status": "Illustrative synthetic SOP",
        "source_url": None,
        "region": None,
        "operational_category": "Standard Operating Procedure",
        "doc_date": date(2026, 9, 10),
        "content": (
            "[ILLUSTRATIVE SYNTHETIC SOP] Partners scoring >=89 composite qualify for Strategic volume expansion and "
            "quarterly technician excellence incentives. Partners scoring <75 or exceeding 6.5% rework for two consecutive "
            "months enter a 30-60-90 day Performance Improvement Plan (PIP) pairing junior technicians with certified leads "
            "and requiring photo-verified port audits before leaving site."
        ),
    },
    {
        "doc_id": "KB-OPS-001",
        "title": "Ops Meeting Note: Northeast Q4 2026 Quality Review (Synthetic)",
        "source_type": "meeting_note",
        "provenance": "synthetic",
        "verification_status": "Synthetic operational record",
        "source_url": None,
        "region": "Northeast",
        "operational_category": "Quality Investigation",
        "doc_date": date(2026, 12, 12),
        "content": (
            "[SYNTHETIC MEETING NOTE] Northeast Ops reviewed rising rework at PRT-003 (Keystone Field Systems) and "
            "PRT-007 (Harborline Cabling Group) since September 2026. Field leads cited three compounding drivers: "
            "(1) several GC retrofits had incomplete MDF prep (scores below 60/100), (2) crews were scheduled above 95% "
            "utilization leaving no buffer for closeout checks, and (3) five newly added junior technicians lacked "
            "Meter Hardware and Fiber certification. Recommendation: institute 48-hour pre-dispatch site-prep gate."
        ),
    },
    {
        "doc_id": "KB-OPS-002",
        "title": "Ops Meeting Note: Texas Q1-Q2 2027 Expansion Readiness (Synthetic)",
        "source_type": "meeting_note",
        "provenance": "synthetic",
        "verification_status": "Synthetic operational record",
        "source_url": None,
        "region": "Texas",
        "operational_category": "Capacity Planning",
        "doc_date": date(2026, 12, 16),
        "content": (
            "[SYNTHETIC MEETING NOTE] Texas enterprise pipeline indicates a 55% to 88% surge in deployments across "
            "Austin, Dallas, Houston, and San Antonio starting January 2027. Current regional partner capacity (~90-100/mo) "
            "cannot absorb projected peak demand without expansion. PRT-015 (Lonestar Fiber & Rack) demonstrated "
            "strong quality (>97% on-time, <3% rework) and can onboard 3+ additional techs with a committed volume addendum. "
            "PRT-024 (Red River Low Voltage) renewal is due in under 60 days."
        ),
    },
]


def ingest_all() -> dict[str, int]:
    db = SessionLocal()
    try:
        db.execute(text("DELETE FROM knowledge_chunks"))
        db.execute(text("DELETE FROM knowledge_documents"))
        db.commit()

        docs_to_add: list[KnowledgeDocument] = []
        chunks_to_add: list[KnowledgeChunk] = []

        def _add_doc(d: dict) -> None:
            piece_list = chunk_text(d["content"])
            doc_obj = KnowledgeDocument(
                doc_id=d["doc_id"],
                title=d["title"],
                source_type=d["source_type"],
                provenance=d["provenance"],
                verification_status=d["verification_status"],
                source_url=d.get("source_url"),
                partner_id=d.get("partner_id"),
                technician_id=d.get("technician_id"),
                deployment_id=d.get("deployment_id"),
                region=d.get("region"),
                operational_category=d["operational_category"],
                doc_date=d["doc_date"],
                content=d["content"],
                chunk_count=len(piece_list),
                updated_at=datetime.now(UTC),
            )
            docs_to_add.append(doc_obj)
            for idx, piece in enumerate(piece_list):
                chunks_to_add.append(
                    KnowledgeChunk(
                        chunk_id=f"{d['doc_id']}-C{idx + 1:02d}",
                        doc_id=d["doc_id"],
                        chunk_index=idx,
                        text=piece,
                        source_type=d["source_type"],
                        provenance=d["provenance"],
                        partner_id=d.get("partner_id"),
                        region=d.get("region"),
                        operational_category=d["operational_category"],
                        doc_date=d["doc_date"],
                        token_count=len(piece.split()),
                    )
                )

        # 1. Public, external benchmark, SOPs, and meeting notes
        for item in PUBLIC_AND_INTERNAL_DOCS:
            _add_doc(item)

        # 2. Sample rich operational documents from DB (field reports, incidents, feedback, reviews, agreements)
        fr_rows = db.execute(
            text("""
                SELECT report_id, deployment_id, partner_id, technician_id, region, report_date, category, severity, title, body
                FROM field_reports
                WHERE severity IN ('High', 'Medium') OR report_id = 'FR-1999'
                ORDER BY CASE WHEN report_id = 'FR-1999' THEN 0 ELSE 1 END, report_date DESC
                LIMIT 380
            """)
        ).mappings().all()
        for r in fr_rows:
            _add_doc({
                "doc_id": f"KB-{r['report_id']}",
                "title": str(r["title"]),
                "source_type": "field_report",
                "provenance": "synthetic",
                "verification_status": "Synthetic field report",
                "partner_id": r["partner_id"],
                "technician_id": r["technician_id"],
                "deployment_id": r["deployment_id"],
                "region": r["region"],
                "operational_category": str(r["category"]),
                "doc_date": date.fromisoformat(str(r["report_date"])[:10]),
                "content": str(r["body"]),
            })

        inc_rows = db.execute(
            text("""
                SELECT incident_id, deployment_id, partner_id, technician_id, region, incident_date, incident_type, root_cause_category, severity, summary, corrective_action
                FROM incident_reports
                ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END, incident_date DESC
                LIMIT 220
            """)
        ).mappings().all()
        for r in inc_rows:
            _add_doc({
                "doc_id": f"KB-{r['incident_id']}",
                "title": f"Incident {r['incident_id']}: {r['incident_type']} ({r['region']})",
                "source_type": "incident_report",
                "provenance": "synthetic",
                "verification_status": "Synthetic incident report",
                "partner_id": r["partner_id"],
                "technician_id": r["technician_id"],
                "deployment_id": r["deployment_id"],
                "region": r["region"],
                "operational_category": str(r["root_cause_category"]),
                "doc_date": date.fromisoformat(str(r["incident_date"])[:10]),
                "content": f"{r['summary']} Root cause category: {r['root_cause_category']}. Severity: {r['severity']}. Corrective action: {r['corrective_action']}",
            })

        fb_rows = db.execute(
            text("""
                SELECT feedback_id, deployment_id, partner_id, region, feedback_date, csat_score, sentiment, theme, comment
                FROM customer_feedback
                WHERE sentiment IN ('Negative', 'Neutral')
                ORDER BY feedback_date DESC
                LIMIT 160
            """)
        ).mappings().all()
        for r in fb_rows:
            _add_doc({
                "doc_id": f"KB-{r['feedback_id']}",
                "title": f"Customer Feedback {r['feedback_id']} ({r['sentiment']}, CSAT {r['csat_score']}/5)",
                "source_type": "customer_feedback",
                "provenance": "synthetic",
                "verification_status": "Synthetic customer feedback",
                "partner_id": r["partner_id"],
                "deployment_id": r["deployment_id"],
                "region": r["region"],
                "operational_category": str(r["theme"]),
                "doc_date": date.fromisoformat(str(r["feedback_date"])[:10]),
                "content": f"[SYNTHETIC FEEDBACK] Partner {r['partner_id']}, Region {r['region']}, Deployment {r['deployment_id']}. CSAT {r['csat_score']}/5 ({r['sentiment']}). Theme: {r['theme']}. Comment: {r['comment']}",
            })

        rev_rows = db.execute(
            text("""
                SELECT r.review_id, r.partner_id, p.name, p.primary_region, r.review_date, r.review_quarter,
                       r.on_time_rate, r.doc_completeness, r.rework_rate, r.composite_score, r.standing,
                       r.strengths, r.improvement_areas, r.action_plan
                FROM partner_reviews r
                JOIN partners p ON r.partner_id = p.partner_id
            """)
        ).mappings().all()
        for r in rev_rows:
            _add_doc({
                "doc_id": f"KB-{r['review_id']}",
                "title": f"Q4 2026 Partner Review: {r['partner_id']} {r['name']} ({r['standing']})",
                "source_type": "partner_review",
                "provenance": "synthetic",
                "verification_status": "Synthetic partner review",
                "partner_id": r["partner_id"],
                "region": r["primary_region"],
                "operational_category": "Partner Performance Review",
                "doc_date": date.fromisoformat(str(r["review_date"])[:10]),
                "content": (
                    f"[SYNTHETIC REVIEW] {r['partner_id']} ({r['name']}, {r['primary_region']}) — {r['review_quarter']} "
                    f"Standing: {r['standing']}, Composite Score: {r['composite_score']}/100. "
                    f"On-Time: {r['on_time_rate']}%, Doc Completeness: {r['doc_completeness']}%, Rework: {r['rework_rate']}%. "
                    f"Strengths: {r['strengths']} Improvement areas: {r['improvement_areas']} Action plan: {r['action_plan']}"
                ),
            })

        ag_rows = db.execute(
            text("""
                SELECT a.agreement_id, a.partner_id, p.name, p.primary_region, a.effective_date, a.renewal_date,
                       a.status, a.contracted_hourly_rate, a.committed_monthly_deployments, a.rework_liability_clause, a.terms_summary
                FROM commercial_agreements a
                JOIN partners p ON a.partner_id = p.partner_id
            """)
        ).mappings().all()
        for r in ag_rows:
            _add_doc({
                "doc_id": f"KB-{r['agreement_id']}",
                "title": f"Commercial Agreement {r['agreement_id']}: {r['partner_id']} {r['name']} (Renewal {r['renewal_date']})",
                "source_type": "commercial_agreement",
                "provenance": "synthetic",
                "verification_status": "Synthetic commercial agreement",
                "partner_id": r["partner_id"],
                "region": r["primary_region"],
                "operational_category": "Commercial Agreement",
                "doc_date": date.fromisoformat(str(r["effective_date"])[:10]),
                "content": (
                    f"[SYNTHETIC CONTRACT] {r['agreement_id']} with {r['partner_id']} ({r['name']}, {r['primary_region']}). "
                    f"Status: {r['status']}. Renewal Date: {r['renewal_date']}. Contracted Hourly Rate: ${r['contracted_hourly_rate']:.2f}/hr. "
                    f"Committed Monthly Capacity: {r['committed_monthly_deployments']} deployments. "
                    f"Rework Clause: {r['rework_liability_clause']}. {r['terms_summary']}"
                ),
            })

        db.bulk_save_objects(docs_to_add)
        db.bulk_save_objects(chunks_to_add)
        db.commit()

        indexed = retriever.build_from_db(db)
        return {
            "documents_ingested": len(docs_to_add),
            "chunks_created": len(chunks_to_add),
            "chunks_indexed": indexed,
        }
    finally:
        db.close()


if __name__ == "__main__":
    res = ingest_all()
    print("RAG Knowledge Base ingestion complete:")
    for k, v in res.items():
        print(f"  {k}: {v:,}")
