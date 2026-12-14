from pathlib import Path

import chromadb

from src.chunking import chunk_by_slide
from src.extract_pptx import extract_slides

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "ccna"
CHROMA_PATH = Path(__file__).resolve().parent.parent / "data" / "chroma"


def get_collection(client):
    # embedding_function=None: we compute embeddings ourselves, Chroma only stores them.
    return client.get_or_create_collection(
        COLLECTION_NAME,
        configuration={"hnsw": {"space": "cosine"}},
        embedding_function=None,
    )


def index_chunks(chunks: list[dict], collection, model) -> None:
    texts = [chunk["text"] for chunk in chunks]

    collection.upsert(
        ids=[chunk["chunk_id"] for chunk in chunks],
        embeddings=model.encode(texts),
        documents=texts,
        metadatas=[
            {"source": chunk["source"], "slide_number": chunk["slide_number"]}
            for chunk in chunks
        ],
    )


if __name__ == "__main__":
    # Imported here: loading PyTorch takes seconds and the tests use a fake model.
    from sentence_transformers import SentenceTransformer

    file_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "documents"
        / "private"
        / "ITN_Module_1.pptx"
    )
    # Same manual exclusion list as in chunking.py; valid for this file only.
    excluded_slides = {
        12, 14, 16, 18, 24, 27, 33, 39,
        40, 42, 48, 53, 59, 64, 67, 68,
    }

    documents = extract_slides(
        file_path, start_slide=12, excluded_slides=excluded_slides
    )
    chunks = chunk_by_slide(documents)

    model = SentenceTransformer(MODEL_NAME)
    collection = get_collection(chromadb.PersistentClient(path=str(CHROMA_PATH)))

    index_chunks(chunks, collection, model)

    print(f"Chunks indexed: {len(chunks)}")
    print(f"Chunks in collection: {collection.count()}")

    sample = collection.get(ids=[chunks[0]["chunk_id"]], include=["embeddings", "metadatas"])
    print(f"\nSample id: {sample['ids'][0]}")
    print(f"Metadata: {sample['metadatas'][0]}")
    print(f"Embedding length: {len(sample['embeddings'][0])}")
