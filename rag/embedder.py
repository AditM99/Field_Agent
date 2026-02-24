"""
Build and persist the FAISS vector index from parts_catalog.json.
Run once: python rag/embedder.py
"""

import json
import os
import sys

# Ensure project root is on the path when run directly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

CATALOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "parts_catalog.json")
INDEX_PATH = os.path.join(os.path.dirname(__file__), "faiss_index")


def build_index() -> None:
    # Load catalog
    catalog_path = os.path.normpath(CATALOG_PATH)
    if not os.path.exists(catalog_path):
        raise FileNotFoundError(
            f"Parts catalog not found at {catalog_path}. "
            "Run: python data/generate_catalog.py"
        )

    with open(catalog_path) as f:
        parts = json.load(f)

    print(f"Loaded {len(parts)} parts from catalog")

    # Build text representations for embedding
    texts = []
    metadatas = []
    for part in parts:
        symptoms_str = ", ".join(part["symptoms_addressed"])
        equipment_str = ", ".join(part["compatible_equipment"])
        text = (
            f"{part['name']}. "
            f"{part['description']} "
            f"Symptoms: {symptoms_str}. "
            f"Compatible equipment: {equipment_str}. "
            f"Category: {part['category']}."
        )
        texts.append(text)
        metadatas.append(part)  # Store full part data as metadata

    print("Embedding parts with nomic-embed-text (this may take a minute)...")
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    vectorstore = FAISS.from_texts(texts, embeddings, metadatas=metadatas)

    # Persist index
    index_path = os.path.normpath(INDEX_PATH)
    os.makedirs(index_path, exist_ok=True)
    vectorstore.save_local(index_path)
    print(f"FAISS index saved to {index_path}")


if __name__ == "__main__":
    build_index()
