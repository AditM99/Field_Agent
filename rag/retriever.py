"""
Query the FAISS vector index to retrieve relevant parts for a given symptom query.
"""

import os
from functools import lru_cache

from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

INDEX_PATH = os.path.join(os.path.dirname(__file__), "faiss_index")


@lru_cache(maxsize=1)
def _load_vectorstore() -> FAISS:
    """Load the FAISS index once and cache it in memory."""
    index_path = os.path.normpath(INDEX_PATH)
    if not os.path.exists(index_path):
        raise FileNotFoundError(
            f"FAISS index not found at {index_path}. "
            "Run: python rag/embedder.py"
        )
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    return FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)


def search_parts(query: str, k: int = 5) -> list[dict]:
    """
    Search for relevant parts matching the query.

    Returns a list of dicts with keys:
      - part: the part metadata dict
      - score: similarity score (lower = more similar for L2; higher = more similar for cosine)
    """
    vectorstore = _load_vectorstore()
    results = vectorstore.similarity_search_with_score(query, k=k)

    parts = []
    for doc, score in results:
        parts.append({
            "part": doc.metadata,
            "score": float(score),
        })
    return parts
