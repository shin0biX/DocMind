from __future__ import annotations

import hashlib
import itertools
import math
import re
from collections import Counter

from app.providers.embeddings.base import EmbeddingProvider

_WORD_RE = re.compile(r"[a-z0-9]+")

# Function words carry no retrieval signal and previously made unrelated questions
# look similar to every chunk. Filtering them separates real content matches.
_STOPWORDS = frozenset({
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "what", "which", "who", "whom", "whose", "how", "why", "when", "where",
    "this", "that", "these", "those", "it", "its", "of", "in", "on", "at",
    "to", "for", "from", "by", "with", "about", "as", "into", "over",
    "after", "before", "and", "or", "but", "if", "then", "than", "so",
    "do", "does", "did", "done", "can", "could", "should", "would", "will",
    "shall", "may", "might", "must", "i", "you", "he", "she", "we", "they",
    "me", "him", "her", "us", "them", "my", "your", "our", "their", "there",
    "here", "also", "any", "some", "more", "most", "please", "tell", "give",
    "show", "find", "list", "explain", "describe", "document", "documents",
    "file", "files", "pdf", "text", "content", "page", "pages", "section",
    "sections",
})


def _stem(word: str) -> str:
    for suf in (
        "ations", "ation", "ments", "ment", "ities", "ity", "ings", "ing", "ies", "es", "ed", "ly", "s"
    ):
        if len(word) > len(suf) + 3 and word.endswith(suf):
            return (word[:-3] + "y") if suf == "ies" else word[: -len(suf)]
    return word


def _tokens(text: str) -> list[str]:
    words = [
        w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS and len(w) > 2
    ]
    stems = [_stem(w) for w in words]
    stem_tokens = [f"st:{s}" for s, w in zip(stems, words) if s != w]
    raw_bigrams = [f"{a}_{b}" for a, b in itertools.pairwise(words)]
    stem_bigrams = [f"sb:{a}_{b}" for a, b in itertools.pairwise(stems)]
    return words + stem_tokens + raw_bigrams + stem_bigrams


class LocalEmbeddingProvider(EmbeddingProvider):
    """Offline embedding model using signed feature hashing over words, stems, and bigrams.

    It is a real vector-space model (sublinear term frequency + L2 normalisation),
    so cosine similarity reflects lexical-semantic overlap instead of random bytes.
    It needs no network, no model download and is fully deterministic.
    """

    def __init__(self, dimension: int = 1536):
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def _embed(self, text: str) -> list[float]:
        vec = [0.0] * self._dimension
        counts = Counter(_tokens(text))
        if not counts:
            return vec
        for token, count in counts.items():
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            index = int.from_bytes(digest[:4], "little") % self._dimension
            sign = 1.0 if digest[4] & 1 else -1.0
            vec[index] += sign * (1.0 + math.log(count))
        norm = math.sqrt(sum(v * v for v in vec))
        if norm:
            vec = [v / norm for v in vec]
        return vec
