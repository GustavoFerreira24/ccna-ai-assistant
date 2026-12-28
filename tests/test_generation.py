from urllib.error import URLError

import chromadb
import pytest

from src.generation import NOT_FOUND, answer, ask_ollama
from src.vector_store import get_collection, index_chunks


class KeywordModel:
    """Fake model: texts mentioning 'LAN' point one way, everything else the other."""

    def encode(self, texts):
        return [[1.0, 0.0] if "LAN" in text else [0.0, 1.0] for text in texts]


@pytest.fixture
def collection(tmp_path):
    collection = get_collection(chromadb.PersistentClient(path=str(tmp_path)))
    chunk = {
        "chunk_id": "networking.pptx::slide-3",
        "source": "networking.pptx",
        "location": "slide 3",
        "text": "A LAN connects devices in a limited area.",
    }
    same_slide = {**chunk, "chunk_id": "networking.pptx::slide-3-2"}
    index_chunks([chunk, same_slide], collection, KeywordModel())
    return collection


def test_answer_sends_slides_to_llm_and_returns_sources(collection):
    prompts = []

    def fake_llm(prompt):
        prompts.append(prompt)
        return "It connects nearby devices."

    result = answer("What is a LAN?", collection, KeywordModel(), fake_llm)

    assert "[networking.pptx, slide 3]\nA LAN connects devices in a limited area." in prompts[0]
    assert "Question: What is a LAN?" in prompts[0]
    assert result == {
        "text": "It connects nearby devices.",
        "sources": ["networking.pptx, slide 3"],
    }


def test_llm_is_not_called_when_no_slide_is_relevant(collection):
    def fake_llm(prompt):
        raise AssertionError("LLM should not be called")

    result = answer("How do I bake a cake?", collection, KeywordModel(), fake_llm)

    assert result == {"text": NOT_FOUND, "sources": []}


def test_no_sources_when_llm_finds_no_answer(collection):
    result = answer("Who invented the LAN?", collection, KeywordModel(), lambda _: NOT_FOUND)

    assert result == {"text": NOT_FOUND, "sources": []}


def test_slow_or_dropped_ollama_answer_is_reported_as_url_error(monkeypatch):
    # The command line and the web page only handle URLError.
    for failure in (TimeoutError, ConnectionResetError):
        def fail(*args, **kwargs):
            raise failure

        monkeypatch.setattr("src.generation.urlopen", fail)

        with pytest.raises(URLError):
            ask_ollama("What is a LAN?")
