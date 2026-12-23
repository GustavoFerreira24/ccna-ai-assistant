from urllib.error import URLError

import chromadb
import streamlit as st

from src.generation import LLM_NAME, answer
from src.vector_store import CHROMA_PATH, MODEL_NAME, get_collection

DOCS_LABELS = {"public": "Public textbook", "private": "My course slides"}


@st.cache_resource(show_spinner="Loading the search model...")
def load_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


@st.cache_resource
def load_client():
    return chromadb.PersistentClient(path=str(CHROMA_PATH))


def show_answer(entry: dict) -> None:
    st.write(entry["text"])
    if entry["sources"]:
        st.caption("Sources: " + "; ".join(entry["sources"]))


st.set_page_config(page_title="CCNA study assistant")
st.title("CCNA study assistant")
st.caption("Answers can be wrong: check the source. Each question is answered on its own.")

docs = st.radio("Search in", list(DOCS_LABELS), format_func=DOCS_LABELS.get, horizontal=True)
collection = get_collection(load_client(), docs)

if collection.count() == 0:
    st.info(f"Nothing indexed here yet. Run: python -m src.vector_store --docs {docs}")
    st.stop()

history = st.session_state.setdefault("history", [])
for entry in history:
    st.chat_message("user").write(entry["question"])
    with st.chat_message("assistant"):
        show_answer(entry)

if question := st.chat_input("Ask a networking question"):
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the documents and writing the answer..."):
                result = answer(question, collection, load_model())
        except URLError:
            st.error(f"Could not get an answer from Ollama. Is it running, with {LLM_NAME} pulled?")
        else:
            history.append({"question": question, **result})
            show_answer(result)
