import chromadb

from src.retrieval import search
from src.vector_store import get_collection, index_chunks


class KeywordModel:
    """Fake model: texts mentioning 'LAN' point one way, everything else the other."""

    def encode(self, texts):
        return [[1.0, 0.0] if "LAN" in text else [0.0, 1.0] for text in texts]


CHUNKS = [
    {
        "chunk_id": "networking.pptx::slide-3",
        "source": "networking.pptx",
        "location": "slide 3",
        "text": "A LAN connects devices in a limited area.",
    },
    {
        "chunk_id": "networking.pptx::slide-4",
        "source": "networking.pptx",
        "location": "slide 4",
        "text": "A WAN connects networks over large areas.",
    },
]


def test_search_returns_most_similar_chunk_first(tmp_path):
    collection = get_collection(chromadb.PersistentClient(path=str(tmp_path)))
    index_chunks(CHUNKS, collection, KeywordModel())

    results = search("What is a LAN?", collection, KeywordModel(), k=2)

    assert [r["location"] for r in results] == ["slide 3", "slide 4"]
    assert results[0]["source"] == "networking.pptx"
    assert results[0]["text"] == "A LAN connects devices in a limited area."
    assert results[0]["score"] > results[1]["score"]


def test_search_returns_at_most_k_results(tmp_path):
    collection = get_collection(chromadb.PersistentClient(path=str(tmp_path)))
    index_chunks(CHUNKS, collection, KeywordModel())

    assert len(search("What is a LAN?", collection, KeywordModel(), k=1)) == 1
