from __future__ import annotations
from typing import List, Dict, Any, Tuple
import numpy as np
from src.core.errors import VectorStoreError

class VectorStore:
    def add(self, vectors: np.ndarray, docs: List[Dict[str, Any]]) -> None:
        raise NotImplementedError

    def search(self, query_vec: np.ndarray, top_k: int = 5) -> List[Tuple[float, Dict[str, Any]]]:
        raise NotImplementedError

class InMemoryVectorStore(VectorStore):
    def __init__(self) -> None:
        self.vectors: np.ndarray | None = None
        self.docs: List[Dict[str, Any]] = []

    def add(self, vectors: np.ndarray, docs: List[Dict[str, Any]]) -> None:
        if len(docs) != vectors.shape[0]:
            raise VectorStoreError("Docs and vectors count mismatch.")
        self.vectors = vectors if self.vectors is None else np.vstack([self.vectors, vectors])
        self.docs.extend(docs)

    def search(self, query_vec: np.ndarray, top_k: int = 5):
        if self.vectors is None or not self.docs:
            return []
        q = query_vec.reshape(1, -1)
        scores = (self.vectors @ q.T).reshape(-1)  # cosine-like for normalized vectors
        idx = np.argsort(scores)[::-1][:top_k]
        return [(float(scores[i]), self.docs[i]) for i in idx]

class FaissVectorStore(VectorStore):
    def __init__(self, dim: int) -> None:
        try:
            import faiss  # type: ignore
        except Exception as e:
            raise VectorStoreError("faiss-cpu not installed. Install: pip install faiss-cpu") from e
        self.faiss = faiss
        self.index = faiss.IndexFlatIP(dim)
        self.docs: List[Dict[str, Any]] = []

    def add(self, vectors: np.ndarray, docs: List[Dict[str, Any]]) -> None:
        if len(docs) != vectors.shape[0]:
            raise VectorStoreError("Docs and vectors count mismatch.")
        self.index.add(vectors)
        self.docs.extend(docs)

    def search(self, query_vec: np.ndarray, top_k: int = 5):
        if not self.docs:
            return []
        q = query_vec.reshape(1, -1)
        scores, idx = self.index.search(q, top_k)
        out = []
        for s, i in zip(scores[0], idx[0]):
            if i == -1:
                continue
            out.append((float(s), self.docs[int(i)]))
        return out
