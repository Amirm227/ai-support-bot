"""FAQ knowledge base with RAG-lite retrieval.

Retrieval is deliberately dependency-free: TF-IDF style keyword scoring over
EN/FA tokens. An optional embedding model can re-rank the keyword shortlist
by implementing :class:`Embedder`; the bot works fully without one.
"""

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

_TOKEN = re.compile(r"[a-z0-9]+|[\u0600-\u06FF]+")
_STOP = {"the", "a", "an", "is", "are", "do", "does", "i", "my", "to", "of", "and", "how"}


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP and len(t) > 1]


@dataclass(frozen=True)
class FaqEntry:
    id: str
    question_en: str
    question_fa: str
    answer_en: str
    answer_fa: str
    keywords: tuple[str, ...] = ()

    def answer(self, language: str) -> str:
        return self.answer_fa if language == "fa" else self.answer_en


@dataclass(frozen=True)
class FaqMatch:
    entry: FaqEntry
    score: float


class Embedder(Protocol):
    async def embed(self, texts: list[str]) -> list[list[float]]: ...


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


class FaqIndex:
    """Keyword index over FAQ entries with optional embedding re-ranking."""

    def __init__(self, entries: list[FaqEntry], embedder: Embedder | None = None) -> None:
        self._entries = entries
        self._embedder = embedder
        self._docs: list[Counter[str]] = []
        doc_freq: Counter[str] = Counter()
        for entry in entries:
            text = " ".join(
                [entry.question_en, entry.question_fa, entry.answer_en, *entry.keywords]
            )
            counts = Counter(tokenize(text))
            self._docs.append(counts)
            doc_freq.update(counts.keys())
        total = max(len(entries), 1)
        self._idf = {t: math.log(1 + total / (1 + df)) for t, df in doc_freq.items()}

    @classmethod
    def from_file(cls, path: Path, embedder: Embedder | None = None) -> "FaqIndex":
        raw = json.loads(path.read_text(encoding="utf-8"))
        entries = [
            FaqEntry(keywords=tuple(item.pop("keywords", [])), **item) for item in raw
        ]
        return cls(entries, embedder=embedder)

    @property
    def entries(self) -> list[FaqEntry]:
        return list(self._entries)

    def search(self, query: str, limit: int = 3) -> list[FaqMatch]:
        terms = Counter(tokenize(query))
        if not terms:
            return []
        scored: list[FaqMatch] = []
        for entry, doc in zip(self._entries, self._docs, strict=True):
            score = sum(
                self._idf.get(term, 0.0) * (1 + math.log(doc[term]))
                for term in terms
                if term in doc
            )
            # Exact keyword hits are a strong signal for short queries.
            score += 2.0 * sum(1 for kw in entry.keywords if kw.lower() in query.lower())
            if score > 0:
                scored.append(FaqMatch(entry, round(score, 4)))
        scored.sort(key=lambda m: m.score, reverse=True)
        return scored[:limit]

    async def search_smart(self, query: str, limit: int = 3) -> list[FaqMatch]:
        """Keyword shortlist, re-ranked by embeddings when configured."""
        shortlist = self.search(query, limit=max(limit * 3, limit))
        if self._embedder is None or not shortlist:
            return shortlist[:limit]
        texts = [query] + [m.entry.question_en for m in shortlist]
        vectors = await self._embedder.embed(texts)
        ranked = sorted(
            shortlist,
            key=lambda m: _cosine(vectors[0], vectors[shortlist.index(m) + 1]),
            reverse=True,
        )
        return ranked[:limit]
