import sys
from types import SimpleNamespace
from urllib.error import URLError

import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def run_app(monkeypatch):
    def run(answer, count=1):
        fake_model = SimpleNamespace(SentenceTransformer=lambda name: None)
        monkeypatch.setitem(sys.modules, "sentence_transformers", fake_model)
        monkeypatch.setattr("chromadb.PersistentClient", lambda path: None)
        monkeypatch.setattr(
            "src.vector_store.get_collection",
            lambda client, docs: SimpleNamespace(count=lambda: count),
        )
        monkeypatch.setattr("src.generation.answer", answer)
        return AppTest.from_file("../app.py").run(timeout=30)

    return run


def test_app_shows_answer_and_sources(run_app):
    app = run_app(lambda *_: {"text": "It is a local network.", "sources": ["book.pdf, page 7"]})

    app.chat_input[0].set_value("What is a LAN?").run(timeout=30)

    assert not app.exception
    assert [m.markdown[0].value for m in app.chat_message] == [
        "What is a LAN?",
        "It is a local network.",
    ]
    assert app.chat_message[1].caption[0].value == "Sources: book.pdf, page 7"


def test_app_explains_when_ollama_is_not_running(run_app):
    def offline(*_):
        raise URLError("refused")

    app = run_app(offline)
    app.chat_input[0].set_value("What is a LAN?").run(timeout=30)

    assert "Ollama" in app.error[0].value


def test_app_explains_when_nothing_is_indexed(run_app):
    app = run_app(None, count=0)

    assert "src.vector_store --docs public" in app.info[0].value
    assert not app.chat_input
