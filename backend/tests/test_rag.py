"""Tests for hybrid BM25 + TF-IDF/SVD RAG retrieval and metadata filtering."""
from app.database import SessionLocal
from app.services.rag import chunk_text, retriever


def test_chunk_text_respects_bounds():
    long_text = "Enterprise network rack buildout complete. " * 40
    chunks = chunk_text(long_text, max_chars=400, overlap_chars=60)
    assert len(chunks) >= 3
    assert all(len(c) <= 450 for c in chunks)


def test_hybrid_retrieval_public_and_scenario_docs():
    with SessionLocal() as db:
        hits_pub = retriever.search("Meter Fleet on-time arrival 95% documentation rework", top_k=5, provenance="public", db=db)
        assert len(hits_pub) >= 1
        assert any(h["doc_id"].startswith("KB-PUB") for h in hits_pub)

        hits_ne = retriever.search("Northeast rework site prep Fluke cable test PRT-003", top_k=5, region="Northeast", db=db)
        assert len(hits_ne) >= 1
        assert all(h["region"] == "Northeast" for h in hits_ne)

        hits_tx = retriever.search("Texas expansion surge PRT-015 Lonestar", top_k=5, region="Texas", db=db)
        assert len(hits_tx) >= 1
        assert any(h["doc_id"] == "KB-OPS-002" or h["partner_id"] == "PRT-015" for h in hits_tx)
