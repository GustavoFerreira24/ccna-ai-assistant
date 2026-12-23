import argparse
from pathlib import Path

import chromadb

from src.chunking import load_chunks

MODEL_NAME = "all-MiniLM-L6-v2"
DATA_PATH = Path(__file__).resolve().parent.parent / "data"
CHROMA_PATH = DATA_PATH / "chroma"


def docs_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", choices=["public", "private"], default="public")
    return parser


def get_collection(client, name: str = "public"):
    # One collection per documents folder, so private text never mixes with public text.
    # embedding_function=None: we compute embeddings ourselves, Chroma only stores them.
    return client.get_or_create_collection(
        name,
        configuration={"hnsw": {"space": "cosine"}},
        embedding_function=None,
    )


def index_chunks(chunks: list[dict], collection, model) -> None:
    """Make the collection contain exactly these chunks."""
    texts = [chunk["text"] for chunk in chunks]

    collection.upsert(
        ids=[chunk["chunk_id"] for chunk in chunks],
        embeddings=model.encode(texts),
        documents=texts,
        metadatas=[
            {"source": chunk["source"], "location": chunk["location"]}
            for chunk in chunks
        ],
    )

    stale_ids = set(collection.get(include=[])["ids"]) - {c["chunk_id"] for c in chunks}
    if stale_ids:
        collection.delete(ids=list(stale_ids))


if __name__ == "__main__":
    # Imported here: loading PyTorch takes seconds and the tests use a fake model.
    from sentence_transformers import SentenceTransformer

    docs = docs_parser().parse_args().docs
    folder = DATA_PATH / "documents" / docs
    chunks = load_chunks(folder)
    if not chunks:
        raise SystemExit(f"No .pptx or .pdf files with text in {folder}")

    collection = get_collection(chromadb.PersistentClient(path=str(CHROMA_PATH)), docs)
    index_chunks(chunks, collection, SentenceTransformer(MODEL_NAME))

    print(f"Files indexed: {len({chunk['source'] for chunk in chunks})}")
    print(f"Chunks in the {docs} collection: {collection.count()}")
