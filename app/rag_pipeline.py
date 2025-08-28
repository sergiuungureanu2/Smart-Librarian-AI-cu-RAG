# app/rag_pipeline.py
from typing import Dict, Any
import chromadb
from chromadb.utils import embedding_functions

from app.config import (
    CHROMA_PATH,
    CHROMA_COLLECTION,
    RAG_TOP_K,
    OPENAI_API_KEY,
    OPENAI_MODEL_EMBEDDING,
)

_client = chromadb.PersistentClient(path=CHROMA_PATH)
_emb_fn = embedding_functions.OpenAIEmbeddingFunction(
    api_key=OPENAI_API_KEY,
    model_name=OPENAI_MODEL_EMBEDDING,
)
_collection = _client.get_or_create_collection(
    name=CHROMA_COLLECTION,
    embedding_function=_emb_fn,
)

def retrieve(query: str, k: int = RAG_TOP_K) -> Dict[str, Any]:
    return _collection.query(
        query_texts=[query],
        n_results=int(k),
        include=["documents", "metadatas", "distances"],
    )

def build_context(results: Dict[str, Any]) -> str:
    if not results or not results.get("documents"):
        return "(Nu s-au găsit pasaje relevante în RAG.)"
    lines = []
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    for doc, meta in zip(docs, metas):
        title = meta.get("title", "(fără titlu)")
        themes_val = meta.get("themes", [])
        if isinstance(themes_val, list):
            themes = ", ".join(themes_val)
        else:
            themes = str(themes_val or "")
        lines.append(f"- {title} | THEMES: {themes}\n{doc}")
    return "\n\n".join(lines)

def top_titles(results: Dict[str, Any]) -> list:
    if not results or not results.get("metadatas"):
        return []
    return [m.get("title") for m in results["metadatas"][0] if m.get("title")]
