"""Knowledge Base, Source Registry, and Methodology API endpoints."""
import json
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import DATA_DIR
from app.database import get_db

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


@router.get("")
def knowledge_overview(db: Session = Depends(get_db)):
    sources = db.execute(text("SELECT * FROM source_registry ORDER BY source_id")).mappings().all()
    doc_counts = db.execute(
        text("""
            SELECT source_type, provenance, COUNT(*) AS doc_count, SUM(chunk_count) AS chunk_count
            FROM knowledge_documents
            GROUP BY source_type, provenance
            ORDER BY doc_count DESC
        """)
    ).mappings().all()

    sample_docs = db.execute(
        text("""
            SELECT doc_id, title, source_type, provenance, verification_status, region, partner_id,
                   operational_category, doc_date, source_url, chunk_count
            FROM knowledge_documents
            ORDER BY CASE provenance WHEN 'public' THEN 1 WHEN 'external' THEN 2 ELSE 3 END, doc_date DESC
            LIMIT 60
        """)
    ).mappings().all()

    tables = [
        "partners", "technicians", "certification_records", "technician_availability",
        "commercial_agreements", "deployments", "documentation_records", "operational_costs",
        "field_reports", "customer_feedback", "incident_reports", "partner_reviews",
        "regional_demand_forecasts", "knowledge_documents", "knowledge_chunks",
        "source_registry", "external_wage_benchmarks",
    ]
    db_counts = {t: int(db.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar() or 0) for t in tables}

    val_path: Path = DATA_DIR / "validation_report.json"
    validation = json.loads(val_path.read_text(encoding="utf-8")) if val_path.exists() else None

    return {
        "sources": [{**dict(s), "retrieval_date": str(s["retrieval_date"])} for s in sources],
        "document_breakdown": [dict(d) for d in doc_counts],
        "documents": [{**dict(d), "doc_date": str(d["doc_date"])} for d in sample_docs],
        "database_counts": db_counts,
        "validation_summary": validation,
        "kpi_definitions": [
            {"kpi": "On-Time Arrival Rate", "target": ">= 95.0%", "formula": "count(on_time_arrival = true) / count(completed_deployments)", "source": "PUB-005 (Meter Fleet Partnerships posting)"},
            {"kpi": "Documentation Completeness", "target": "100.0%", "formula": "count(documentation_complete = true) / count(completed_deployments)", "source": "PUB-005"},
            {"kpi": "Installation Rework Rate", "target": "< 5.0%", "formula": "count(rework_required = true) / count(completed_deployments)", "source": "PUB-005"},
            {"kpi": "Partner Composite Scorecard", "target": ">= 89 Exemplary", "formula": "0.30*OnTime% + 0.25*Doc% + 0.25*max(0, 100-5*Rework%) + 0.20*(CSAT/5*100)", "source": "Fleet Intelligence model formula"},
            {"kpi": "Effective Clean Cost Index", "target": "Lower is better", "formula": "AvgTotalCostInclRework / max(0.5, 1 - 0.5*ReworkRate)", "source": "Fleet Intelligence commercial metric"},
        ],
        "retrieval_methodology": (
            "Hybrid Reciprocal Rank Fusion (RRF): combines BM25Okapi lexical keyword ranking (55% weight) "
            "with L2-normalized TF-IDF + 128-dim TruncatedSVD dense semantic similarity (45% weight) "
            "plus pre-ranking metadata filtering (region, partner_id, source_type, provenance). "
            "Pluggable embedding layer supports BGE/SentenceTransformers or Gemini embeddings via config."
        ),
        "limitations": [
            "All operational data is synthetic (seed 20250901) and does not represent actual Meter partners, technicians, or costs.",
            "Public company facts are sourced from indexed search summaries as of 2026-12-28.",
            "BLS OEWS SOC 49-2022 state benchmarks reflect May 2022 mean wages and national stats reflect May 2023 releases.",
            "Local TF-IDF/SVD embeddings run offline without network downloads; switching to BGE-small or Gemini embeddings requires installing optional dependencies or setting API keys.",
            "Statistical correlations highlight associations, not proven causation; human review is required for operational decisions.",
        ],
    }
