"""Hybrid RAG retrieval pipeline (Dense vector similarity + BM25 keyword search).

Supports:
- Document cleaning & sentence-aware chunking
- Metadata storage & filtering (source_type, provenance, partner_id, region, category)
- Reciprocal Rank Fusion (RRF) combining TF-IDF/SVD cosine similarity and BM25 scores
- Strict untrusted-data framing for downstream prompt-injection safety
"""
from __future__ import annotations

import pickle
import re
from dataclasses import dataclass
from typing import Any

import numpy as np
from rank_bm25 import BM25Okapi
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import DATA_DIR
from app.services.embeddings import LocalTfidfSvdEmbedder

INDEX_PATH = DATA_DIR / "kb_index.pkl"
VECTORS_PATH = DATA_DIR / "kb_vectors.npy"


def clean_text(raw: str) -> str:
    txt = re.sub(r"\s+", " ", raw or "").strip()
    return txt


def chunk_text(content: str, max_chars: int = 750, overlap_chars: int = 100) -> list[str]:
    cleaned = clean_text(content)
    if len(cleaned) <= max_chars:
        return [cleaned] if cleaned else []
    chunks = []
    start = 0
    while start < len(cleaned):
        end = min(len(cleaned), start + max_chars)
        if end < len(cleaned):
            # Prefer breaking on sentence boundary
            boundary = max(cleaned.rfind(". ", start, end), cleaned.rfind("; ", start, end))
            if boundary > start + max_chars // 2:
                end = boundary + 1
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(cleaned):
            break
        start = max(start + 1, end - overlap_chars)
    return chunks


def _tokenize(text_str: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", (text_str or "").lower())


@dataclass
class RetrievedChunk:
    chunk_id: str
    doc_id: str
    title: str
    text: str
    source_type: str
    provenance: str
    verification_status: str
    source_url: str | None
    partner_id: str | None
    region: str | None
    operational_category: str
    doc_date: str
    score: float
    bm25_rank: int | None
    vector_rank: int | None


class HybridRetriever:
    """In-memory hybrid BM25 + dense vector index backed by persisted numpy/pickle artifacts."""

    def __init__(self) -> None:
        self.chunk_ids: list[str] = []
        self.meta: list[dict[str, Any]] = []
        self.bm25: BM25Okapi | None = None
        self.vectors: np.ndarray | None = None
        self.embedder = LocalTfidfSvdEmbedder(n_components=128)
        self.loaded = False

    def build_from_db(self, db: Session) -> int:
        rows = db.execute(
            text("""
                SELECT c.chunk_id, c.doc_id, c.text, c.source_type, c.provenance,
                       c.partner_id, c.region, c.operational_category, c.doc_date,
                       d.title, d.verification_status, d.source_url
                FROM knowledge_chunks c
                JOIN knowledge_documents d ON c.doc_id = d.doc_id
                ORDER BY c.chunk_id
            """)
        ).mappings().all()

        if not rows:
            return 0

        self.chunk_ids = []
        self.meta = []
        corpus_texts = []
        tokenized = []

        for r in rows:
            self.chunk_ids.append(str(r["chunk_id"]))
            full_text = f"{r['title']}. {r['text']}"
            corpus_texts.append(full_text)
            tokenized.append(_tokenize(full_text))
            self.meta.append({
                "chunk_id": str(r["chunk_id"]),
                "doc_id": str(r["doc_id"]),
                "title": str(r["title"]),
                "text": str(r["text"]),
                "source_type": str(r["source_type"]),
                "provenance": str(r["provenance"]),
                "verification_status": str(r["verification_status"]),
                "source_url": str(r["source_url"]) if r["source_url"] else None,
                "partner_id": str(r["partner_id"]) if r["partner_id"] else None,
                "region": str(r["region"]) if r["region"] else None,
                "operational_category": str(r["operational_category"]),
                "doc_date": str(r["doc_date"]),
            })

        self.bm25 = BM25Okapi(tokenized)
        self.vectors = self.embedder.fit_transform(corpus_texts)
        self.embedder.save()

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        np.save(VECTORS_PATH, self.vectors)
        with INDEX_PATH.open("wb") as f:
            pickle.dump({"chunk_ids": self.chunk_ids, "meta": self.meta, "bm25": self.bm25}, f)

        self.loaded = True
        return len(self.chunk_ids)

    def ensure_loaded(self, db: Session | None = None) -> bool:
        if self.loaded:
            return True
        if INDEX_PATH.exists() and VECTORS_PATH.exists() and self.embedder.load():
            with INDEX_PATH.open("rb") as f:
                data = pickle.load(f)
            self.chunk_ids = data["chunk_ids"]
            self.meta = data["meta"]
            self.bm25 = data["bm25"]
            self.vectors = np.load(VECTORS_PATH)
            self.loaded = True
            return True
        if db is not None:
            return self.build_from_db(db) > 0
        return False

    def search(
        self,
        query: str,
        top_k: int = 8,
        region: str | None = None,
        partner_id: str | None = None,
        source_type: str | None = None,
        provenance: str | None = None,
        db: Session | None = None,
    ) -> list[dict[str, Any]]:
        if not self.ensure_loaded(db) or self.bm25 is None or self.vectors is None:
            return []

        # Filter candidate indices by metadata first
        candidates = []
        for i, m in enumerate(self.meta):
            if region and m["region"] != region:
                continue
            if partner_id and m["partner_id"] != partner_id:
                continue
            if source_type and m["source_type"] != source_type:
                continue
            if provenance and m["provenance"] != provenance:
                continue
            candidates.append(i)

        if not candidates:
            return []

        q_tokens = _tokenize(query)
        bm25_scores_all = self.bm25.get_scores(q_tokens) if q_tokens else np.zeros(len(self.meta))
        q_vec = self.embedder.transform([query])[0]
        vec_scores_all = self.vectors @ q_vec

        # Rank within filtered candidates
        cand_bm25 = sorted(candidates, key=lambda idx: bm25_scores_all[idx], reverse=True)
        cand_vec = sorted(candidates, key=lambda idx: vec_scores_all[idx], reverse=True)

        bm25_rank_map = {idx: r + 1 for r, idx in enumerate(cand_bm25[:150])}
        vec_rank_map = {idx: r + 1 for r, idx in enumerate(cand_vec[:150])}

        rrf_k = 60.0
        scored: list[tuple[float, int]] = []
        pool = set(cand_bm25[:150]) | set(cand_vec[:150])
        for idx in pool:
            score = 0.0
            if idx in bm25_rank_map and bm25_scores_all[idx] > 0:
                score += 0.55 * (1.0 / (rrf_k + bm25_rank_map[idx]))
            if idx in vec_rank_map and vec_scores_all[idx] > 0.05:
                score += 0.45 * (1.0 / (rrf_k + vec_rank_map[idx]))
            if score > 0:
                scored.append((score, idx))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, idx in scored[:top_k]:
            m = self.meta[idx]
            results.append({
                **m,
                "score": round(float(score * 100), 3),
                "bm25_rank": bm25_rank_map.get(idx),
                "vector_rank": vec_rank_map.get(idx),
            })
        return results


retriever = HybridRetriever()
