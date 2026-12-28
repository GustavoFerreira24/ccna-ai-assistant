# CCNA AI Assistant

Status: working. All the planned features below are complete.

A RAG study assistant for the Cisco CCNA exam: ask a question and get an answer grounded in the course material. I built it to learn how document ingestion, retrieval, embeddings and LLM APIs work in practice.

## Progress

- [x] Extract text from the course slides (PowerPoint) — `src/extract_pptx.py`
- [x] Split the slides into chunks that keep their source file and slide number — `src/chunking.py`
- [x] Extract and split PDF pages — `src/extract_pdf.py`, `src/chunking.py`
- [x] Embeddings and vector search (ChromaDB) — `src/vector_store.py`, `src/retrieval.py`
- [x] Retrieval evaluation — `src/evaluate_retrieval.py` (a correct source in the top 3 for 15/15 textbook questions and 25/30 course questions)
- [x] Answer generation with a local LLM (Ollama) — `src/generation.py`
- [x] Simple web interface (Streamlit) — `app.py`
- [x] Docker image — `Dockerfile`, `compose.yaml`

The course materials are private and are not included in the repository. The project runs end to end with a free textbook instead.

## Running the assistant

1. Install the dependencies (see [Running the tests](#running-the-tests)) and [Ollama](https://ollama.com/), then run `ollama pull llama3.2:3b`.
2. Download [`book.pdf`](https://github.com/SystemsApproach/book/releases/download/v6.1/book.pdf) and save it as `data/documents/public/computer_networks_systems_approach.pdf`.
3. Index it and ask a question:

```bash
.venv/bin/python -m src.vector_store
.venv/bin/python -m src.generation "What is a VLAN?"
```

Or use the web page, which opens at `http://localhost:8501`:

```bash
.venv/bin/python -m streamlit run app.py
```

On Windows, use `.venv/Scripts/python`. To use your own files, put them in `data/documents/private/` (subfolders work) and add `--docs private` to the first two commands (the web page has a selector). Embeddings and answers are computed locally, so documents never leave your machine.

The textbook is *Computer Networks: A Systems Approach* by Larry Peterson and Bruce Davie, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Running with Docker

The container has Python, the libraries and the embedding model. Ollama still runs on your computer, so its model is not downloaded twice.

1. Install [Ollama](https://ollama.com/) and run `ollama pull llama3.2:3b`.
2. Download the textbook as described above.
3. Index it and start the web page, which opens at `http://localhost:8501`:

```bash
docker compose run --rm app python -m src.vector_store
docker compose up
```

Indexing the textbook can take a few minutes. Add `--docs private` to the first command to index your own files. Documents are read from `data/documents/` and are never copied into the image. The container keeps its own index, separate from `data/chroma/`.

On Linux, Ollama only accepts connections from the same machine by default, so it must also listen on the Docker network (see `OLLAMA_HOST` in the Ollama documentation).

## Running the tests

```bash
uv venv --python 3.12
uv pip sync --python .venv/bin/python requirements-lock.txt
.venv/bin/python -m pytest -v
```

## Design decisions

- [ADR-01](docs/adr/adr-01.md): Development environment
- [ADR-02](docs/adr/adr-02.md): RAG pipeline without a framework
- [ADR-03](docs/adr/adr-03.md): Local models and separate private documents
- [ADR-04](docs/adr/adr-04.md): Chunking strategy
- [ADR-05](docs/adr/adr-05.md): Embeddings and vector database
- [ADR-06](docs/adr/adr-06.md): Evaluation and unanswerable questions
- [ADR-07](docs/adr/adr-07.md): Keep the simple search
