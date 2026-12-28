import json
import os
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen

import chromadb

from src.retrieval import search
from src.vector_store import CHROMA_PATH, MODEL_NAME, docs_parser, get_collection

# Local address on purpose: private slides must not leave this machine.
# compose.yaml changes it, because "localhost" inside a container is the container itself.
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
LLM_NAME = "llama3.2:3b"

TOP_K = 3
MIN_SCORE = 0.30  # Provisional, chosen with src/evaluate_retrieval.py.

NOT_FOUND = "I could not find that in the study documents."
SYSTEM_PROMPT = (
    "You are a CCNA study assistant. Answer using only the excerpts provided. "
    "Do not use outside knowledge. If the excerpts do not contain the answer, "
    f"reply exactly: {NOT_FOUND}"
)


def build_prompt(question: str, chunks: list[dict]) -> str:
    excerpts = "\n\n".join(
        f"[{chunk['source']}, {chunk['location']}]\n{chunk['text']}" for chunk in chunks
    )

    return f"Excerpts:\n{excerpts}\n\nQuestion: {question}"


def ask_ollama(prompt: str) -> str:
    body = {
        "model": LLM_NAME,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {"temperature": 0},
    }
    request = Request(
        OLLAMA_URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urlopen(request, timeout=300) as response:
            return json.load(response)["message"]["content"].strip()
    except (TimeoutError, ConnectionError) as error:
        # urlopen only wraps failures to connect, not failures while waiting for the answer.
        raise URLError(error) from error


def answer(question: str, collection, model, ask_llm=ask_ollama) -> dict:
    chunks = [
        chunk
        for chunk in search(question, collection, model, k=TOP_K)
        if chunk["score"] >= MIN_SCORE
    ]
    if not chunks:
        return {"text": NOT_FOUND, "sources": []}

    text = ask_llm(build_prompt(question, chunks))
    if NOT_FOUND in text:
        return {"text": NOT_FOUND, "sources": []}

    return {
        "text": text,
        # dict.fromkeys drops repeats: two chunks can come from the same page.
        "sources": list(dict.fromkeys(f"{c['source']}, {c['location']}" for c in chunks)),
    }


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer

    parser = docs_parser()
    parser.add_argument("question")
    args = parser.parse_args()

    model = SentenceTransformer(MODEL_NAME)
    collection = get_collection(chromadb.PersistentClient(path=str(CHROMA_PATH)), args.docs)

    try:
        result = answer(args.question, collection, model)
    except URLError as error:
        sys.exit(f"Ollama request failed ({error}). Is it running, with {LLM_NAME} pulled?")

    print(f"Question: {args.question}\n\n{result['text']}")
    if result["sources"]:
        print("\nSources:")
        for source in result["sources"]:
            print(f"- {source}")
