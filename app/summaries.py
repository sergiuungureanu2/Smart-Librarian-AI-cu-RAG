# app/summaries.py
import json
from functools import lru_cache
from pathlib import Path

DATA_PATH = Path("data") / "book_summaries.json"

@lru_cache(maxsize=1)
def _index() -> dict:
    with DATA_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return {item["title"]: item["full_summary"] for item in data}

def get_summary_by_title(title: str) -> str:
    idx = _index()
    return idx.get(title, "Nu am găsit un rezumat complet pentru acest titlu.")
