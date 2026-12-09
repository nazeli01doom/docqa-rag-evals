from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path

from .chunking import Chunk, load_corpus
from .generation import generate
from .retrieval import BM25Index

DEFAULT_DOCS = Path(__file__).resolve().parent.parent / "data" / "docs"


@dataclass
class Answer:
    question: str
    answer: str
    sources: list[Chunk]


class DocQA:
    def __init__(self, docs_dir: str | Path = DEFAULT_DOCS, max_words: int = 120, overlap: int = 20):
        self.chunks = load_corpus(docs_dir, max_words, overlap)
        self.index = BM25Index(self.chunks)

    def retrieve(self, question: str, k: int = 3):
        return self.index.search(question, k)

    def ask(self, question: str, k: int = 3, use_llm: bool | None = None) -> Answer:
        hits = self.retrieve(question, k)
        return Answer(question, generate(question, hits, use_llm), [c for c, _ in hits])
