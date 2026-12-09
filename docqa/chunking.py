from __future__ import annotations
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    source: str   # file name the chunk came from
    index: int    # position inside that file
    text: str


def split_paragraphs(text: str) -> list[str]:
    """Split on blank lines; markdown heading lines (# ...) are dropped, not merged into body text."""
    paras = []
    for p in re.split(r"\n\s*\n", text):
        body = "\n".join(l for l in p.splitlines() if not l.lstrip().startswith("#")).strip()
        if body:
            paras.append(body)
    return paras


def chunk_text(text: str, max_words: int = 120, overlap: int = 20) -> list[str]:
    """Pack paragraphs into chunks of at most ``max_words`` words.

    Paragraphs are never split unless a single paragraph is longer than the limit;
    then it is cut into windows with ``overlap`` words shared between neighbours.
    """
    if overlap >= max_words:
        raise ValueError("overlap must be smaller than max_words")
    chunks: list[str] = []
    current: list[str] = []
    count = 0
    for para in split_paragraphs(text):
        words = para.split()
        if len(words) > max_words:
            if current:
                chunks.append(" ".join(current))
                current, count = [], 0
            step = max_words - overlap
            for start in range(0, len(words), step):
                chunks.append(" ".join(words[start:start + max_words]))
                if start + max_words >= len(words):
                    break
            continue
        if count + len(words) > max_words and current:
            chunks.append(" ".join(current))
            current, count = [], 0
        current.extend(words)
        count += len(words)
    if current:
        chunks.append(" ".join(current))
    return chunks


def load_corpus(directory: str | Path, max_words: int = 120, overlap: int = 20) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(Path(directory).glob("*.md")):
        for i, text in enumerate(chunk_text(path.read_text(encoding="utf-8"), max_words, overlap)):
            chunks.append(Chunk(path.name, i, text))
    return chunks
