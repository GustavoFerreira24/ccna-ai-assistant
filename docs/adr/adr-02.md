# ADR-02: RAG Pipeline Without a Framework

**Status:** Accepted

## Context

The assistant must answer CCNA questions from the study documents and show where each answer came from. A language model alone can invent answers and cannot cite the course material.

One goal of the project is to understand how each part of a RAG system works.

## Decision

We will use Retrieval-Augmented Generation (RAG): search the documents first, then give the best excerpts to the language model.

The pipeline is written in plain Python, without a RAG framework.

## Rationale

With RAG, adding documents only requires indexing them again. The model does not change.

The pipeline is short: extract, split, embed, search, answer. Writing each step directly makes it easy to read, test and explain.

## Alternatives Considered

- **Language model without retrieval:** Simpler, but it cannot cite the course slides and its answers cannot be checked against them.
- **Fine-tuning:** Teaches style and behaviour better than facts, does not provide sources, and must be repeated when the documents change.
- **LangChain or LlamaIndex:** Ready-made integrations, but they hide the steps this project aims to teach.

## Consequences

Each step can be tested and replaced on its own.

Features that a framework provides, such as conversation memory or re-ranking, must be written if they become necessary. Today each question is answered on its own.
