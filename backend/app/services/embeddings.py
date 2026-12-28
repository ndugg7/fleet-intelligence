"""Pluggable embedding provider abstraction (pure NumPy offline LSA default).

Supports:
- local_tfidf_svd (default, zero external DLL/network dependencies, fast dense TF-IDF + SVD)
- sentence_transformers (optional BGE / MiniLM when installed via `.[embeddings]`)
- gemini (optional Gemini text-embedding-004 when GEMINI_API_KEY is configured)
"""
from __future__ import annotations

import math
import pickle
import re
from collections import Counter
from pathlib import Path

import numpy as np

from app.config import DATA_DIR

MODEL_PATH = DATA_DIR / "tfidf_svd_model.pkl"

STOP_WORDS = {
    "a", "an", "the", "and", "or", "for", "of", "to", "in", "on", "at", "by", "with",
    "from", "as", "is", "was", "are", "were", "be", "been", "this", "that", "it", "its",
    "not", "no", "into", "about", "after", "before", "over", "under", "between", "all",
    "any", "can", "will", "has", "have", "had", "more", "than", "also", "such", "only",
}


def _tokenize_ngrams(text: str) -> list[str]:
    words = [
        w for w in re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", (text or "").lower())
        if len(w) > 1 and w not in STOP_WORDS
    ]
    tokens = list(words)
    # Add light bigrams for phrase recall (e.g. "site prep", "cable test", "port map")
    for i in range(len(words) - 1):
        tokens.append(f"{words[i]}_{words[i + 1]}")
    return tokens


def _l2_normalize(mat: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    return mat / norms


class LocalTfidfSvdEmbedder:
    """Pure NumPy TF-IDF + Truncated SVD (LSA) embedding model."""

    def __init__(self, n_components: int = 96, max_features: int = 6000):
        self.n_components = n_components
        self.max_features = max_features
        self.vocab: dict[str, int] = {}
        self.idf: np.ndarray | None = None
        self.components: np.ndarray | None = None  # shape (k, vocab_size)
        self.is_fitted = False

    def _vectorize(self, docs_tokens: list[list[str]]) -> np.ndarray:
        n_docs = len(docs_tokens)
        v_size = len(self.vocab)
        mat = np.zeros((n_docs, v_size), dtype=np.float32)
        for i, toks in enumerate(docs_tokens):
            counts = Counter(t for t in toks if t in self.vocab)
            for term, cnt in counts.items():
                mat[i, self.vocab[term]] = 1.0 + math.log(cnt)
        if self.idf is not None:
            mat *= self.idf
        return _l2_normalize(mat)

    def fit_transform(self, texts: list[str]) -> np.ndarray:
        docs_tokens = [_tokenize_ngrams(t) for t in texts]
        n_docs = len(docs_tokens)
        df_counts: Counter[str] = Counter()
        for toks in docs_tokens:
            for term in set(toks):
                df_counts[term] += 1

        top_terms = [t for t, _ in df_counts.most_common(self.max_features)]
        self.vocab = {t: idx for idx, t in enumerate(top_terms)}
        idf_arr = np.array(
            [math.log((1.0 + n_docs) / (1.0 + df_counts[t])) + 1.0 for t in top_terms],
            dtype=np.float32,
        )
        self.idf = idf_arr

        X = self._vectorize(docs_tokens)
        k = max(8, min(self.n_components, X.shape[0] - 1, X.shape[1] - 1))
        # Fast truncated SVD via full SVD on min-dim gram matrix (n_docs ~ 850)
        if X.shape[0] <= X.shape[1]:
            gram = X @ X.T
            eigvals, eigvecs = np.linalg.eigh(gram)
            order = np.argsort(eigvals)[::-1][:k]
            s = np.sqrt(np.maximum(eigvals[order], 1e-8))
            U = eigvecs[:, order]
            dense = U * s
            self.components = ((U / s).T @ X).astype(np.float32)
        else:
            gram = X.T @ X
            eigvals, eigvecs = np.linalg.eigh(gram)
            order = np.argsort(eigvals)[::-1][:k]
            self.components = eigvecs[:, order].T.astype(np.float32)
            dense = X @ self.components.T

        self.is_fitted = True
        return _l2_normalize(dense.astype(np.float32))

    def transform(self, texts: list[str]) -> np.ndarray:
        if not self.is_fitted or self.components is None:
            raise RuntimeError("LocalTfidfSvdEmbedder must be fitted before transform().")
        docs_tokens = [_tokenize_ngrams(t) for t in texts]
        X = self._vectorize(docs_tokens)
        dense = X @ self.components.T
        return _l2_normalize(dense.astype(np.float32))

    def save(self, path: Path = MODEL_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as f:
            pickle.dump(
                {
                    "vocab": self.vocab,
                    "idf": self.idf,
                    "components": self.components,
                    "n_components": self.n_components,
                    "max_features": self.max_features,
                },
                f,
            )

    def load(self, path: Path = MODEL_PATH) -> bool:
        if not path.exists():
            return False
        with path.open("rb") as f:
            data = pickle.load(f)
        self.vocab = data["vocab"]
        self.idf = data["idf"]
        self.components = data["components"]
        self.n_components = data["n_components"]
        self.max_features = data["max_features"]
        self.is_fitted = True
        return True
