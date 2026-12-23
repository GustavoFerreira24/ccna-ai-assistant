import chromadb

from src.vector_store import get_collection, index_chunks


class FakeModel:
    """Returns fixed vectors so the test does not load the real model."""

    def encode(self, texts):
        return [[float(i), 1.0] for i in range(len(texts))]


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


def test_index_chunks_stores_text_and_metadata(tmp_path):
    collection = get_collection(chromadb.PersistentClient(path=str(tmp_path)))

    index_chunks(CHUNKS, collection, FakeModel())

    stored = collection.get(ids=["networking.pptx::slide-4"])

    assert collection.count() == 2
    assert stored["documents"][0] == "A WAN connects networks over large areas."
    assert stored["metadatas"][0] == {"source": "networking.pptx", "location": "slide 4"}


def test_indexing_twice_does_not_duplicate_chunks(tmp_path):
    collection = get_collection(chromadb.PersistentClient(path=str(tmp_path)))

    index_chunks(CHUNKS, collection, FakeModel())
    index_chunks(CHUNKS, collection, FakeModel())

    assert collection.count() == 2


def test_reindexing_removes_chunks_that_no_longer_exist(tmp_path):
    collection = get_collection(chromadb.PersistentClient(path=str(tmp_path)))

    index_chunks(CHUNKS, collection, FakeModel())
    index_chunks(CHUNKS[:1], collection, FakeModel())

    assert collection.get()["ids"] == ["networking.pptx::slide-3"]
