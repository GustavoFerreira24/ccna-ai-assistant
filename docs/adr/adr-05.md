# ADR-05: Embeddings and Vector Database

**Status:** Accepted

## Context

A question and its answer often use different words, so the search should compare meaning and not only exact words. It must run locally on a laptop, over a few thousand chunks.

## Decision

We will use the `all-MiniLM-L6-v2` embedding model, from the `sentence-transformers` library, and store the vectors in ChromaDB.

Chunks and questions are compared with cosine similarity.

## Rationale

The model is small and runs on a CPU. It turns each text into 384 numbers.

ChromaDB runs inside the application, saves to a local folder, and stores each vector with its text, file name and location. No server is needed.

Cosine similarity compares the direction of two vectors. It is the measure this model was designed for.

## Alternatives Considered

- **Keyword search:** Fast and good with exact terms such as "PAT", but misses questions phrased in other words. Combining both was tested later (see [ADR-07](adr-07.md)).
- **Another embedding model:** `bge-small-en-v1.5` was tested later and was slower without finding more correct chunks (see [ADR-07](adr-07.md)). Larger models were not tested.
- **FAISS:** Fast vector search, but text and metadata would have to be stored separately.
- **PostgreSQL with pgvector:** A good fit for an application that already uses PostgreSQL, but requires a server.
- **NumPy array:** Enough at this size, but saving, updating and deleting chunks would have to be written.

## Consequences

The same model must be used for the documents and the questions. Changing it requires indexing everything again.

Some questions fail because their vocabulary differs from the slides. For example, "shorten an IPv6 address" does not find the slides about omitting zeros in the top 3.
