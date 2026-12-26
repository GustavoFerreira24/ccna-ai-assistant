# ADR-04: Chunking Strategy

**Status:** Accepted

## Context

Documents must be split into chunks before they are indexed. A chunk that is too large mixes several topics, and one that is too small loses its context.

The embedding model reads at most 256 tokens, about 200 words. Text after that limit is ignored by the search.

## Decision

- **Slides:** one chunk per slide.
- **PDF pages:** chunks of 150 words, with 30 words repeated between consecutive chunks. Pages are split separately.

Every chunk keeps its file name and its slide or page number.

Slides without study content are skipped automatically: instructor notes, hidden slides, section titles, and slides that only announce a video or an exercise.

## Rationale

A slide usually covers one idea, so its author has already done the splitting.

A textbook page is longer than the model limit and has no such boundaries. The overlap keeps a sentence that falls on a boundary whole in at least one chunk, as long as it is short enough to fit in the overlap.

The automatic rule replaced a manual list for one file, which did not scale to 47 decks. On the deck that had been reviewed by hand, it kept 42 of the 44 selected slides and added none. The two others are an exercise and a hidden glossary.

## Alternatives Considered

- **Fixed size for everything:** One rule, but it would cut slides in the middle or join unrelated ones.
- **Splitting by topic with a model:** Could follow the content better, but is slower and harder to test.
- **Manual slide lists:** Precise, but must be written again for every file.

## Consequences

Sources can point to an exact slide or page.

About 7% of the slides (107 of 1539 when measured) exceed the model limit, so the end of their text is not searchable. It is still sent to the language model when the slide is found.

A sentence that crosses two PDF pages is cut.

The rule depends on the layout names used in these decks. Slides made with another template may need new names.
