# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("Lipsește OPENAI_API_KEY în .env")

CHROMA_PATH = os.getenv("CHROMA_PATH", ".chroma")
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "book_summaries")

OPENAI_MODEL_CHAT = os.getenv("OPENAI_MODEL_CHAT", "gpt-4o-mini")
OPENAI_MODEL_EMBEDDING = os.getenv("OPENAI_MODEL_EMBEDDING", "text-embedding-3-small")


RAG_TOP_K = int(os.getenv("RAG_TOP_K", 5))
TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", 0.6))
MAX_TOKENS = int(os.getenv("OPENAI_MAX_TOKENS", 600))
