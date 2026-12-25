from __future__ import annotations
from typing import List
import numpy as np
from src.core.errors import LLMError

class Embedder:
    def embed(self, texts: List[str]) -> np.ndarray:
        raise NotImplementedError

class SimpleHashEmbedder(Embedder):
    """
    Offline demo embedder (no external API).
    Not as accurate as real embeddings, but works for project demo.
    """
    def __init__(self, dim: int = 384) -> None:
        self.dim = dim

    def embed(self, texts: List[str]) -> np.ndarray:
        vecs = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for token in (t or "").lower().split():
                h = hash(token) % self.dim
                vecs[i, h] += 1.0
            # normalize
            norm = np.linalg.norm(vecs[i]) + 1e-8
            vecs[i] = vecs[i] / norm
        return vecs

class OpenAIEmbedder(Embedder):
    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise LLMError("OPENAI_API_KEY is missing.")
        self.api_key = api_key
        self.model = model

        try:
            from openai import OpenAI
        except Exception as e:
            raise LLMError("openai package not installed. Install: pip install openai") from e

        self.client = OpenAI(api_key=self.api_key)

    def embed(self, texts: List[str]) -> np.ndarray:
        try:
            resp = self.client.embeddings.create(model=self.model, input=texts)
            data = [d.embedding for d in resp.data]
            return np.array(data, dtype=np.float32)
        except Exception as e:
            raise LLMError(f"Embedding failed: {e}") from e
