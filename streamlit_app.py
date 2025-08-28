# streamlit_app.py
import streamlit as st
from app.assistant import recommend_and_summarize

st.set_page_config(page_title="Smart Librarian", page_icon="📚")
st.title(" Smart Librarian – RAG + Tool")

if "history" not in st.session_state:
    st.session_state.history = []

for m in st.session_state.history:
    st.chat_message(m["role"]).markdown(m["content"])

prompt = st.chat_input("Ce te interesează? Ex: prietenie și magie, povești de război…")
if prompt:
    st.chat_message("user").markdown(prompt)
    with st.spinner("Caut recomandări…"):
        reply = recommend_and_summarize(prompt)
    st.chat_message("assistant").markdown(reply)
    st.session_state.history.append({"role": "user", "content": prompt})
    st.session_state.history.append({"role": "assistant", "content": reply})
