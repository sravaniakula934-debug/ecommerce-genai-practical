from __future__ import annotations
from typing import List, Dict, Any
from src.rag.embeddings import Embedder
from src.rag.vector_store import VectorStore

class Retriever:
    def __init__(self, embedder: Embedder, store: VectorStore, top_k: int = 5):
        self.embedder = embedder
        self.store = store
        self.top_k = top_k

    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        qvec = self.embedder.embed([query])[0]
        results = self.store.search(qvec, top_k=self.top_k)
        # return only docs, keep score in metadata
        out: List[Dict[str, Any]] = []
        for score, doc in results:
            doc2 = {**doc, "score": score}
            out.append(doc2)
        return out
