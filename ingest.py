# ingest.py
import json
import re
from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions
from app.config import CHROMA_PATH, CHROMA_COLLECTION, OPENAI_API_KEY, OPENAI_MODEL_EMBEDDING

def _slug(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")

def main():
    load_dotenv()

    emb_fn = embedding_functions.OpenAIEmbeddingFunction(
        api_key=OPENAI_API_KEY,
        model_name=OPENAI_MODEL_EMBEDDING,
    )

    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        embedding_function=emb_fn,
    )

    with open("data/book_summaries.json", "r", encoding="utf-8") as f:
        books = json.load(f)

    for book in books:
        title = book.get("title", "").strip() or "untitled"
        doc = book.get("short_summary") or book.get("summary") or ""
        raw_themes = book.get("themes", [])
        themes_str = ", ".join(raw_themes) if isinstance(raw_themes, list) else str(raw_themes or "")

        meta = {"title": title, "themes": themes_str}

        collection.upsert(
            documents=[doc],
            metadatas=[meta],
            ids=[_slug(title)],
        )

    print(f"Colecția '{CHROMA_COLLECTION}' a fost populată/actualizată.")

if __name__ == "__main__":
    main()
