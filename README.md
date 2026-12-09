# docqa — RAG question answering with built-in evals

**Live demo: https://docqa-14uc.onrender.com** (free tier: the first load after idle can take ~1 minute)

**Case study: https://nazeli01doom.github.io/docqa-rag-evals/**

A small, dependency-free Retrieval-Augmented Generation (RAG) pipeline in Python that answers questions
about a document collection **with source citations**, abstains when the answer is not in the documents,
and ships with an **evaluation suite** that runs in CI.

> Built with Claude Code as an AI pair-programmer; design decisions, evals and review by the author.

## How it works

```
docs (.md) → chunking → BM25 index → top-k retrieval → generation (Claude or offline fallback) → answer + [citations]
```

| Stage | File | Notes |
|---|---|---|
| Chunking | `docqa/chunking.py` | paragraph packing, max 120 words, overlap windows for long paragraphs |
| Retrieval | `docqa/retrieval.py` | Okapi BM25 implemented from scratch, no vector DB needed |
| Generation | `docqa/generation.py` | Claude (`ANTHROPIC_API_KEY`) with a "answer only from context, cite, else say you don't know" prompt; offline extractive fallback |
| Evals | `evals/run_evals.py` | retrieval hit@k, required-fact check, abstention on out-of-scope questions |

## Run it

```bash
pip install -r requirements.txt
python -m docqa.cli "What is the Model Context Protocol?"
python -m evals.run_evals            # offline, deterministic
ANTHROPIC_API_KEY=... python -m evals.run_evals --llm   # evaluate the Claude generator
pytest
python -m docqa.web        # web UI at http://127.0.0.1:8000
```

## Web demo

`docqa/web.py` serves a single-page UI and a JSON API (`GET /api/ask?q=...`) using only the standard library.
Deploy anywhere that runs a `Dockerfile` or `Procfile` (Render, Railway, Fly.io); it binds to `$PORT`.
Set `ANTHROPIC_API_KEY` as an environment variable on the host to use Claude for answers. Questions are capped at 500 characters and are not logged.

## Evals (15 cases, offline generator)

`hit@3 = 1.00 · facts = 1.00 · abstain = 1.00`

The first run scored **0.80**: retrieval was perfect but the answer step picked the wrong sentence in 3
cases (a markdown heading was merged into chunk text, and only one sentence was returned). Evals located
the bug, I fixed chunking and sentence selection, and the score went to 1.00. The suite is small and
written by hand, so treat it as a regression guard, not a benchmark. Every real failure should be added
as a new case.

## Design decisions and trade-offs

- **BM25 instead of embeddings:** exact keyword matching is strong on a small, technical corpus, needs no
  model download or vector DB and is fully deterministic for CI. Next step: hybrid search (BM25 + embeddings) with reranking.
- **Abstention is tested:** out-of-scope questions must return "I don't know…", the failure mode behind
  the Air Canada chatbot case.
- **Retrieval and answer quality are measured separately** so a regression can be traced to the right stage.

## Roadmap

- [ ] Embedding retrieval + reranking, compare hit@k against BM25
- [ ] LLM-as-judge for faithfulness (answer supported by retrieved text)
- [x] Web UI + JSON API (deployment files included)
- [x] Public URL (Render)
- [ ] MCP server exposing `ask` as a tool

The sample corpus in `data/docs/` is original short notes about RAG, agents/MCP and evals.
