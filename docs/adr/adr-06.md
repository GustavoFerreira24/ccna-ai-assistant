# ADR-06: Evaluation and Unanswerable Questions

**Status:** Accepted

## Context

The search always returns the closest chunks, even when none of them answers the question. A study assistant that invents an answer is worse than one that admits it does not know.

Changes to the pipeline need a measurement, not an impression from a few examples.

## Decision

Retrieval is evaluated separately from the language model, with hand-labelled questions. The main measure is hit rate at 3: how often a correct slide or page is among the first 3 results.

The language model receives those 3 chunks. Two steps protect against invented answers:

1. Chunks with a similarity below 0.30 are discarded. If none remain, the model is not called.
2. The model is told to use only the excerpts, and to reply with a fixed sentence when they do not contain the answer.

## Rationale

If the correct chunk is not retrieved, the model cannot give a grounded answer. Measuring the search alone shows which part failed, and is fast and repeatable.

| | Textbook | Course slides |
|---|---|---|
| Correct source in the first result | 12/15 | 16/30 |
| Correct source in the first 3 | 15/15 | 25/30 |
| Correct source in the first 5 | 15/15 | 26/30 |

Going from 3 to 5 chunks gained one question and would make every prompt longer.

No threshold separates the two groups of questions on the course slides:

| Threshold | Answerable questions kept | Unanswerable questions rejected |
|---|---|---|
| 0.30 | 30/30 | 1/7 |
| 0.40 | 29/30 | 3/7 |
| 0.50 | 26/30 | 6/7 |

A low threshold was chosen because a rejected question cannot be recovered, while the model can still refuse a bad excerpt.

## Alternatives Considered

- **Higher threshold:** Rejects more unanswerable questions, but also blocks some that have an answer.
- **Prompt instruction only:** Simpler, but the model would be called even for questions unrelated to networking.
- **Automatic grading of the answers by another model:** Would measure the final answer, but adds a second model whose own mistakes must be checked.

## Consequences

The threshold removes only the clearly unrelated questions. The rest depends on the language model, which is not fully reliable: with the textbook it refused 5 of 6 unanswerable questions and invented an answer to the other. With the full course, only 4 unanswerable questions were tried, and all were refused.

The quality of the final answers is not measured yet, so the interface shows the sources and warns that answers can be wrong.

The question sets are small and were written by the project itself. The results are useful for comparing versions, not as a general accuracy figure.

The course evaluation can only be repeated by someone who has the slides. The textbook evaluation can be repeated by anyone.
