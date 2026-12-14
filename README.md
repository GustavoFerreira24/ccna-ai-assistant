# CCNA AI Assistant

Status: early stage, in progress.

A RAG study assistant for the Cisco CCNA exam: ask a question and get an answer grounded in the course material. I'm building it to learn how document ingestion, retrieval, embeddings and LLM APIs work in practice.

## Progress

- [x] Extract text from the course slides (PowerPoint) — `src/extract_pptx.py`
- [x] Split the slides into chunks that keep their source file and slide number — `src/chunking.py`
- [ ] Embeddings and vector search (ChromaDB)
- [ ] Answer generation with an LLM
- [ ] Simple command-line interface

The course materials are private and are not included in the repository.

## Running the tests

```bash
uv venv --python 3.12
uv pip sync --python .venv/bin/python requirements-lock.txt
.venv/bin/python -m pytest -v
```

Design decisions are recorded in [`docs/adr/`](docs/adr/).
