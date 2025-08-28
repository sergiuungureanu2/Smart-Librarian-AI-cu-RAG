# app/assistant.py
import json
import re
from typing import List
from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_MODEL_CHAT, TEMPERATURE, MAX_TOKENS, RAG_TOP_K
from app.rag_pipeline import retrieve, build_context, top_titles
from app.summaries import get_summary_by_title  

client = OpenAI(api_key=OPENAI_API_KEY)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_summary_by_title",
            "description": "Returnează rezumatul complet pentru titlul exact.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"}
                },
                "required": ["title"]
            }
        }
    }
]

SYSTEM_PROMPT = (
    "Ești un bibliotecar AI. Folosește STRICT contextul RAG ca sursă pentru titluri. "
    "Oferă O recomandare principală (titlu exact) + 1–2 alternative scurte (doar titluri). "
    "Explică în 2–3 propoziții de ce se potrivește cerinței utilizatorului. "
    "După ce alegi recomandarea principală, apelează funcția get_summary_by_title cu titlul exact. "
    "Dacă niciun titlu din RAG nu se potrivește bine, cere clarificări."
)

def _ensure_title_in_rag(chosen: str, candidate_titles: List[str]) -> str:
    if chosen and chosen in candidate_titles:
        return chosen
    return candidate_titles[0] if candidate_titles else chosen

def recommend_and_summarize(user_prompt: str) -> str:
    
    results = retrieve(user_prompt, k=RAG_TOP_K)
    candidates = top_titles(results)
    context = build_context(results)

    if not candidates:
        
        return "Nu am găsit nicio carte potrivită. Poți detalia puțin tema sau genul dorit?"

    
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
        {
            "role": "system",
            "content": (
                "CONTEXT RAG (doar din acesta ai voie să alegi titluri):\n"
                f"{context}\n\n"
                "Titluri candidate (în ordinea relevanței): " + "; ".join(candidates)
            ),
        },
    ]

   
    first = client.chat.completions.create(
        model=OPENAI_MODEL_CHAT,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        tools=TOOLS,
        tool_choice="auto",
        messages=messages,
    )
    msg = first.choices[0].message

    
    if msg.tool_calls:
        
        tc = msg.tool_calls[0]
        name = tc.function.name
        args = json.loads(tc.function.arguments or "{}")

        
        title_arg = args.get("title") or candidates[0]
        title_arg = _ensure_title_in_rag(title_arg, candidates)

       
        tool_result = get_summary_by_title(title_arg)

       
        messages.append({"role": "assistant", "content": msg.content or "", "tool_calls": msg.tool_calls})
        messages.append({
            "role": "tool",
            "tool_call_id": tc.id,
            "name": name,
            "content": tool_result
        })

        final = client.chat.completions.create(
            model=OPENAI_MODEL_CHAT,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
            messages=messages,
        )
        return final.choices[0].message.content


    chosen = _ensure_title_in_rag(candidates[0], candidates)
    summary = get_summary_by_title(chosen)
    explanation = msg.content or f"Îți recomand **{chosen}** pentru că se potrivește cu tema menționată."
    return f"{explanation}\n\n**Rezumat pentru {chosen}:**\n\n{summary}"
