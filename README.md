# Smart Librarian – RAG + Tool

Chatbot care recomandă cărți în funcție de teme, folosind ChromaDB (vector store local) + OpenAI (embeddings & chat). După recomandarea principală, un **tool** returnează rezumatul complet al titlului.

## Cerințe
- Python 3.10+
- Cheie OpenAI (`OPENAI_API_KEY`)

## Instalare și rulare

1. **Creează mediul virtual și activează-l:**
     ```bash
     python -m venv .venv
     .venv\Scripts\activate
     ```

2. **Instalează dependențele:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configurează variabilele de mediu:**
   ```bash
   cp .env.example .env
   ```
   Editează `.env` și adaugă cheia ta OpenAI.

4. **Populează baza ChromaDB cu datele din `book_summaries.json`:**
   ```bash
   python ingest.py
   ```

5. **Rulează aplicația Streamlit:**
   ```bash
   streamlit run streamlit_app.py
   ```
