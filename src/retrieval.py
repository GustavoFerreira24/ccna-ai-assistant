import sys

import chromadb

from src.vector_store import CHROMA_PATH, MODEL_NAME, get_collection


def search(question: str, collection, model, k: int = 5) -> list[dict]:
    # The question must be embedded with the same model used to index the chunks.
    result = collection.query(
        query_embeddings=model.encode([question]),
        n_results=k,
    )

    return [
        {
            "chunk_id": chunk_id,
            "source": metadata["source"],
            "slide_number": metadata["slide_number"],
            "text": text,
            "score": 1 - distance,  # Chroma returns cosine distance; 1 - distance = similarity.
        }
        for chunk_id, text, metadata, distance in zip(
            result["ids"][0],
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        )
    ]


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer

    question = " ".join(sys.argv[1:]) or "What is the difference between a LAN and a WAN?"

    model = SentenceTransformer(MODEL_NAME)
    collection = get_collection(chromadb.PersistentClient(path=str(CHROMA_PATH)))

    print(f"Question: {question}\n")

    for result in search(question, collection, model):
        preview = result["text"][:90].replace("\n", " | ")
        print(f"{result['score']:.2f}  slide {result['slide_number']:>2}  {preview}")
