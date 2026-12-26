# ADR-03: Local Models and Separate Private Documents

**Status:** Accepted

## Context

The course slides are private and must not be published or sent to an external service. The repository is public, and other people should be able to run the project.

The development machine has 16 GB of RAM.

## Decision

Embeddings are computed locally, and answers are written by `llama3.2:3b` running locally in Ollama.

Private and public documents are kept in separate folders and separate database collections. The private folder and the generated database are ignored by Git.

The repository runs end to end with a free textbook licensed under CC BY 4.0.

## Rationale

When everything runs locally, the document text does not leave the machine.

The database also contains the text of the documents, so it needs the same protection as the original files.

A 3-billion-parameter model fits in the available memory.

## Alternatives Considered

- **Hosted model (such as Gemini):** Larger models and no local memory cost, but the slide excerpts would be sent to an external service. It remains an option for public documents only.
- **Larger local model:** Would probably follow instructions better, but needs more memory and answers more slowly.
- **One collection for all documents:** Simpler, but private and public text would appear in the same results.

## Consequences

There are no API keys or usage costs.

The models must be downloaded once. The embedding library may also contact Hugging Face at startup to check the model files, but it does not send documents or questions.

Answers depend on the free memory. They took 4 to 17 seconds under normal conditions, and 23 to 60 seconds with about 2 GB of RAM free.

A small model makes more mistakes than a large one (see [ADR-06](adr-06.md)).
