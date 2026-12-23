import chromadb

from src.vector_store import CHROMA_PATH, MODEL_NAME, docs_parser, get_collection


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
            "location": metadata["location"],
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

    parser = docs_parser()
    parser.add_argument("question")
    args = parser.parse_args()

    model = SentenceTransformer(MODEL_NAME)
    collection = get_collection(chromadb.PersistentClient(path=str(CHROMA_PATH)), args.docs)

    print(f"Question: {args.question}\n")

    for result in search(args.question, collection, model):
        preview = result["text"][:90].replace("\n", " | ")
        print(f"{result['score']:.2f}  {result['location']:<9}  {preview}")
