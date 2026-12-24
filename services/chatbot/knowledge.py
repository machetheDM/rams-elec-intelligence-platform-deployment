"""
The verified knowledge base, and the retriever over it.

RETRIEVAL IS LEXICAL (BM25), NOT EMBEDDINGS — deliberately.

The service used to load a FAISS index built with sentence-transformers. That
index was never built in this repository (there was no `knowledge_base/`
directory at all), so every deployment logged "FAISS index not found" and ran
with retrieval switched off: answers came from the model's own knowledge or
from hard-coded fallbacks that quoted prices. The health endpoint reported
`vectorstore_loaded: false` the whole time.

The knowledge base is now about fifteen short chunks generated from the site's
own source files. At that size an embedding model (a ~90 MB download plus
torch, a slow cold start, and a build step that evidently did not happen) buys
nothing a word-overlap ranker does not, and BM25 is deterministic, so the
evaluation set in CI can assert *which* chunk answers each question. Revisit
when the owner supplies enough real documents that paraphrase matters more
than vocabulary — the retriever is one class with one method to replace.

This is a ranking formula, not a model. Call it that (PRACTICES ML-6).
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent / "knowledge_base" / "site_knowledge.json"

# Words that carry no meaning for matching a question to a fact.
_STOPWORDS = frozenset(
    """a an and are as at be but by can could do does for from get got had has have
    how i if in is it its me my of on or our please so that the their them then there
    these they this to us was we what when where which who why will with would you
    your yours am any about tell know want need much some just also""".split()
)

# Visitor vocabulary -> the words the sources use. Expansion only: the original
# word is kept, so this can widen a match but never remove one.
_SYNONYMS = {
    "aircon": ["air", "conditioning"],
    "ac": ["air", "conditioning"],
    "hvac": ["air", "conditioning"],
    "coc": ["certificate", "compliance"],
    "certificate": ["compliance", "coc"],
    "fridge": ["refrigeration", "cold"],
    "fridges": ["refrigeration", "cold"],
    "freezers": ["refrigeration", "cold"],
    "chillers": ["refrigeration", "cold"],
    "freezer": ["refrigeration", "cold"],
    "chiller": ["refrigeration", "cold"],
    "genny": ["generator"],
    "generators": ["generator"],
    "loadshedding": ["load", "shedding", "backup", "generator"],
    "shedding": ["backup", "generator"],
    "inverter": ["backup", "power"],
    "open": ["hours"],
    "opening": ["hours"],
    "closed": ["hours"],
    "weekend": ["saturday", "sunday", "hours"],
    "sunday": ["hours"],
    "saturday": ["hours"],
    "located": ["base", "address"],
    "based": ["base", "address"],
    "location": ["base", "address"],
    "phone": ["contact"],
    "call": ["phone", "contact"],
    "email": ["contact"],
    "contact": ["phone", "email"],
    "number": ["phone", "contact"],
    "reach": ["phone", "contact"],
    "quote": ["quote", "enquiry"],
    "quotation": ["quote", "enquiry"],
    "enquiry": ["quote"],
    "inquiry": ["quote", "enquiry"],
    "wiring": ["electrical", "wiring"],
    "electrician": ["electrical"],
    "db": ["distribution", "board"],
    "started": ["since"],
    "old": ["since"],
    "long": ["since"],
    "province": ["areas"],
    "gauteng": ["areas"],
    "limpopo": ["areas"],
    "polokwane": ["areas", "base"],
    "johannesburg": ["gauteng", "areas"],
    "joburg": ["gauteng", "areas"],
    "pretoria": ["gauteng", "areas"],
    "process": ["runs"],
    "steps": ["runs"],
}


def _stem(word: str) -> str:
    # Deliberately crude: enough that "rooms" meets "room" and "servicing"
    # meets "service", without a dependency.
    for suffix in ("ing", "ed", "es", "s"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("-", ""))
    tokens: list[str] = []
    for w in words:
        if w in _STOPWORDS:
            continue
        stem = _stem(w)
        tokens.append(stem)
        tokens.extend(_stem(s) for s in _SYNONYMS.get(w) or _SYNONYMS.get(stem, []))
    return tokens


@dataclass(frozen=True)
class Chunk:
    id: str
    title: str
    text: str
    ref: str


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class KnowledgeBase:
    """The generated JSON, plus an Okapi BM25 index over title + text."""

    K1 = 1.5
    B = 0.75

    def __init__(self, data: dict):
        self.facts: dict[str, str] = data["facts"]
        self.chunks: list[Chunk] = [
            Chunk(c["id"], c["title"], c["text"], c["ref"]) for c in data["chunks"]
        ]
        self._docs = [Counter(tokenize(f"{c.title} {c.text}")) for c in self.chunks]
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

    def search(self, query: str, k: int = 4) -> list[Hit]:
        terms = tokenize(query)
        hits = []
        for chunk, doc, length in zip(self.chunks, self._docs, self._lengths):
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
