# ADR-07: Keep the Simple Search

**Status:** Accepted

## Context

On the course slides, the search finds a correct slide in the first 3 results for 25 of 30 questions. In 4 of the 5 failures, a correct slide is found but ranked between 4th and 12th.

The similarity threshold also blocks few unanswerable questions (see [ADR-06](adr-06.md)).

Several improvements were tried and compared with the current search.

## Decision

We will keep the current search: one embedding model, the 3 closest chunks, and the 0.30 threshold. None of the alternatives was clearly better.

## Alternatives Considered

Results on the 30 course questions:

| Search | Correct in first | Correct in first 3 |
|---|---|---|
| **Current** | 16 | 25 |
| Combined with keyword search (16 variants) | 14 to 17 | 22 to 26 |
| Long slides split into parts | 15 | 25 |
| Module title added to each slide | 17 | 23 |
| Average of the slide with and without the title | 18 | 23 |
| Reranking the first 20 results | 19 | 24 |
| Different embedding model (`bge-small-en-v1.5`) | 16 | 23 |

- **Keyword search:** only one of the 16 variants gained a question. With that many attempts and 30 questions, this can be chance.
- **Reranking:** a second model (`ms-marco-MiniLM-L6-v2`) reads the question and each chunk together. It improves the first place, but not the 3 chunks that the language model receives.
- **Different embedding model:** `bge-small-en-v1.5` reads longer texts (512 tokens instead of 256), but found fewer correct slides, with or without its recommended question prefix (23 and 22). On the public textbook it found 14 of 15 in the first 3, against 15. On 30 new questions, many of them informal, it found the right module for 29, against 30. Indexing also took about 4 to 5 times longer.
- **Using the second model to block questions:** it looked much better on the evaluation questions, blocking 11 of 14 unanswerable ones and no answerable ones. It then blocked 4 of 12 answerable questions written in a conversational tone, such as "Can you help me with VLANs? I am lost".

The two ways of blocking were compared again on 60 answerable and 23 unanswerable course questions, including the new ones. At the strictest tested limit that blocks no answerable question, the second model blocks 12 of the 23 and the similarity score blocks 9. The difference does not justify another model to download, load and run.

## Consequences

The pipeline stays small and fast, and the 5 known failures remain.

The evaluation questions are all well written, so they do not represent how a student asks. Future changes should also be tried with short, informal and misspelled questions.

Only one other embedding model was tested, so a larger one could still do better, at a higher cost in time and memory.
