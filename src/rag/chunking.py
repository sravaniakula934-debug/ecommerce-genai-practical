from __future__ import annotations
from typing import List, Dict, Any

def chunk_text(text: str, chunk_size: int = 450, overlap: int = 50) -> List[str]:
    """
    Simple chunker: character-based with overlap.
    """
    text = text or ""
    if chunk_size <= 0:
        return [text]

    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks

def chunk_documents(docs: List[Dict[str, Any]], chunk_size: int = 450, overlap: int = 50) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for d in docs:
        parts = chunk_text(d["text"], chunk_size=chunk_size, overlap=overlap)
        for i, p in enumerate(parts):
            out.append(
                {
                    "id": f"{d['id']}::c{i}",
                    "text": p,
                    "metadata": {**d.get("metadata", {}), "chunk": i, "parent_id": d["id"]},
                }
            )
    return out
