"""Answer generation: Claude when an API key is set, otherwise an extractive fallback."""
from __future__ import annotations

import os
import re

from .chunking import Chunk

SYSTEM = (
    "Answer the question using ONLY the numbered context passages. "
    "Cite sources like [1] after each claim. "
    "If the context does not contain the answer, reply exactly: I don't know based on the provided documents."
)
NO_ANSWER = "I don't know based on the provided documents."
DEFAULT_MODEL = os.environ.get("DOCQA_MODEL", "claude-haiku-4-5")


def build_prompt(question: str, hits: list[tuple[Chunk, float]]) -> str:
    ctx = "\n\n".join(f"[{i}] ({c.source}) {c.text}" for i, (c, _) in enumerate(hits, 1))
    return f"Context:\n{ctx}\n\nQuestion: {question}"


def extractive_answer(question: str, hits: list[tuple[Chunk, float]], n_sentences: int = 2) -> str:
    """Offline fallback: the ``n_sentences`` best-matching sentences of the top passage, with a citation."""
    if not hits:
        return NO_ANSWER
    from .retrieval import tokenize
    q = set(tokenize(question))
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", hits[0][0].text.replace("\n", " ")) if s.strip()]
    ranked = sorted(range(len(sentences)), key=lambda i: (-len(q & set(tokenize(sentences[i]))), -len(sentences[i])))
    keep = sorted(ranked[:n_sentences])  # restore original reading order
    return " ".join(sentences[i] for i in keep) + " [1]"


def generate(question: str, hits: list[tuple[Chunk, float]], use_llm: bool | None = None) -> str:
    if not hits:
        return NO_ANSWER
    if use_llm is None:
        use_llm = bool(os.environ.get("ANTHROPIC_API_KEY"))
    if not use_llm:
        return extractive_answer(question, hits)
    import anthropic  # imported lazily so the offline path needs no dependency

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=DEFAULT_MODEL,
        max_tokens=400,
        system=SYSTEM,
        messages=[{"role": "user", "content": build_prompt(question, hits)}],
    )
    return msg.content[0].text.strip()
