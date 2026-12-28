"""
The verified knowledge base, and the retriever over it.

RETRIEVAL IS LEXICAL (BM25), NOT EMBEDDINGS — deliberately.

The service used to load a FAISS index built with sentence-transformers. That
index was never built in this repository (there was no `knowledge_base/`
directory at all), so every deployment logged "FAISS index not found" and ran
with retrieval switched off: answers came from the model's own knowledge or
from hard-coded fallbacks that quoted prices. The health endpoint reported
`vectorstore_loaded: false` the whole time.

The knowledge base is now a few dozen short chunks generated from the site's
own source files. At that size an embedding model (a ~90 MB download plus
torch, a slow cold start, and a build step that evidently did not happen) buys
nothing a word-overlap ranker does not, and BM25 is deterministic, so the
evaluation set in CI can assert *which* chunk answers each question. Everyday
wording ("walk-in", "fuse box", "certifcate") is handled by the word lists in
vocabulary.py. Revisit when the owner supplies enough real documents that
paraphrase matters more than vocabulary: the retriever is one class with one
method to replace.

This is a ranking formula, not a model. Call it that (PRACTICES ML-6).
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from vocabulary import STOPWORDS, Vocabulary, normalise_source, stem

KB_PATH = Path(__file__).resolve().parent / "knowledge_base" / "site_knowledge.json"

# One idea in several words. Expansion only: the original word is kept, so this can widen a match but never
# remove one.
_EXPAND = {
    "fridge": ["refrigeration", "coldroom"],
    "freezer": ["refrigeration", "coldroom"],
    "chiller": ["refrigeration", "coldroom"],
    "refrigeration": ["coldroom"],
    "refrigerated": ["refrigeration", "coldroom"],
    "certificate": ["compliance"],
    "compliance": ["certificate"],
    "cert": ["certificate", "compliance"],
    "wire": ["electrical"],
    "electrician": ["electrical"],
    "electricity": ["electrical"],
    "electric": ["electrical"],
    "loadshedding": ["backup", "generator"],
    "backup": ["generator"],
    "fix": ["repair"],
    "fault": ["repair"],
    "broken": ["repair"],
    "maintain": ["service", "maintenance"],
    "maintenance": ["service"],
    "service": ["maintenance"],
    "fit": ["install"],
    "build": ["install"],
    "built": ["install"],
    "replace": ["upgrade"],
    "upgrade": ["replace"],
    "instal": ["install"],
    "stove": ["oven"],
    "open": ["hour"],
    "close": ["hour"],
    "operating": ["hour"],
    "weekend": ["saturday", "sunday", "hour"],
    "sunday": ["hour"],
    "saturday": ["hour"],
    "located": ["base", "address"],
    "based": ["base", "address"],
    "phone": ["contact"],
    "call": ["phone", "contact"],
    "email": ["contact"],
    "contact": ["phone", "email"],
    "number": ["phone", "contact"],
    "ring": ["phone"],
    "reach": ["phone", "contact"],
    "quotation": ["quote"],
    "enquiry": ["quote"],
    "inquiry": ["quote", "enquiry"],
    "start": ["since"],
    "old": ["since"],
    "long": ["since"],
    "area": ["town", "work"],
    "province": ["area"],
    "process": ["run"],
    "step": ["run"],
    "outside": ["condensing"],
    "outdoor": ["condensing"],
    "blower": ["fans"],
}
_SYNONYMS = {stem(k): [stem(v) for v in vs] for k, vs in _EXPAND.items()}


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for w in re.findall(r"[a-z0-9]+", normalise_source(text)):
        if w in STOPWORDS:
            continue
        s = stem(w)
        tokens.append(s)
        tokens.extend(_SYNONYMS.get(s, []))
    return tokens


def expand(stems) -> set[str]:
    """Stems plus the site's words for the same things. For words already stemmed:
    tokenize() would stem them twice."""
    return set(stems) | {s for t in stems for s in _SYNONYMS.get(t, [])}


@dataclass(frozen=True)
class Chunk:
    id: str
    title: str
    text: str
    ref: str
    #: The same words in quotable pieces, for the mode without a model.
    lines: tuple[str, ...] = ()
    #: "We do", for lines that are entries in a list rather than sentences.
    frame: str | None = None
    summary: str = ""
    #: Searched, never quoted or shown to a visitor.
    keywords: tuple[str, ...] = ()


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class KnowledgeBase:
    """The generated JSON, plus an Okapi BM25 index over title + text."""

    K1 = 1.5
    B = 0.75

    def __init__(self, data: dict):
        self.facts: dict = data["facts"]
        #: Which province a place is in: see places.py.
        self.places: dict[str, list[str]] = data["places"]
        self.chunks: list[Chunk] = [
            Chunk(
                c["id"],
                c["title"],
                c["text"],
                c["ref"],
                tuple(c.get("lines") or [c["text"]]),
                c.get("frame"),
                c.get("summary", ""),
                tuple(c.get("keywords", ())),
            )
            for c in data["chunks"]
        ]
        self.vocabulary = Vocabulary([f"{c.title} {c.text}" for c in self.chunks])
        self._docs = [
            Counter(tokenize(f"{c.title} {c.text} {' '.join(c.keywords)}"))
            for c in self.chunks
        ]
        self._lengths = [sum(d.values()) for d in self._docs]
        self._avg_len = sum(self._lengths) / max(len(self._lengths), 1)
        df: Counter = Counter()
        for d in self._docs:
            df.update(d.keys())
        n = len(self._docs)
        self._idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    @classmethod
    def load(cls, path: Path = KB_PATH) -> "KnowledgeBase":
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def by_id(self, chunk_id: str) -> Chunk | None:
        return next((c for c in self.chunks if c.id == chunk_id), None)

    def search(self, query: str, k: int = 4, prefix: str = "") -> list[Hit]:
        """Best chunks for `query`. `prefix` limits it to ids that start with it."""
        terms = tokenize(self.vocabulary.normalise(query))
        hits = []
        for chunk, doc, length in zip(self.chunks, self._docs, self._lengths):
            if not chunk.id.startswith(prefix):
                continue
            score = 0.0
            for t in set(terms):
                tf = doc.get(t, 0)
                if not tf:
                    continue
                norm = (
                    tf
                    * (self.K1 + 1)
                    / (tf + self.K1 * (1 - self.B + self.B * length / self._avg_len))
                )
                score += self._idf.get(t, 0.0) * norm
            if score > 0:
                hits.append(Hit(chunk, round(score, 4)))
        hits.sort(key=lambda h: (-h.score, h.chunk.id))
        return hits[:k]
