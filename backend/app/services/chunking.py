from __future__ import annotations

import re
from dataclasses import dataclass

import tiktoken

TARGET_TOKENS = 500
OVERLAP_TOKENS = 50


@dataclass
class PageText:
    page_no: int
    text: str
    width: float | None = None
    height: float | None = None
    words: list | None = None


@dataclass
class Chunk:
    text: str
    token_count: int
    page_start: int
    page_end: int
    char_start: int
    char_end: int
    section_title: str | None
    bboxes: list


_encoder_cache = {}


def _encoder():
    if "enc" in _encoder_cache:
        return _encoder_cache["enc"]
    try:
        enc = tiktoken.get_encoding("cl100k_base")
    except Exception:
        enc = None
    _encoder_cache["enc"] = enc
    return enc


def count_tokens(text: str) -> int:
    enc = _encoder()
    return len(enc.encode(text)) if enc else len(text) // 4


def _split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def chunk_pages(pages: list[PageText], target: int = TARGET_TOKENS, overlap: int = OVERLAP_TOKENS) -> list[Chunk]:
    """Structure-aware chunking. Splits on paragraphs then sentences, never mid-sentence.

    Headings start a new chunk so each chunk carries the section it belongs to and
    retrieval can cite the right section.
    """
    chunks: list[Chunk] = []
    buf: list[str] = []
    tokens = 0
    section: str | None = None
    buf_pages: set[int] = set()

    def emit(add_overlap: bool) -> None:
        nonlocal buf, tokens, buf_pages
        if not buf:
            return
        text = " ".join(buf)
        chunks.append(Chunk(
            text=text,
            token_count=count_tokens(text),
            page_start=min(buf_pages) if buf_pages else 1,
            page_end=max(buf_pages) if buf_pages else 1,
            char_start=0,
            char_end=len(text),
            section_title=section,
            bboxes=[],
        ))
        if not add_overlap:
            buf, tokens, buf_pages = [], 0, set()
            return
        kept: list[str] = []
        kept_tokens = 0
        for sentence in reversed(buf):
            n = count_tokens(sentence)
            if kept_tokens + n > overlap:
                break
            kept.insert(0, sentence)
            kept_tokens += n
        buf, tokens = kept, kept_tokens
        if not kept:
            buf_pages = set()

    for page in pages:
        paragraphs = [p.strip() for p in page.text.split("\n\n") if p.strip()]
        for para in paragraphs:
            if para.startswith("#"):
                emit(add_overlap=False)
                section = para.lstrip("#").strip() or section
                buf = [para]
                tokens = count_tokens(para)
                buf_pages = {page.page_no}
                continue
            for sentence in _split_sentences(para):
                n = count_tokens(sentence)
                if tokens + n > target and buf:
                    emit(add_overlap=True)
                    if not buf:
                        buf_pages = set()
                buf.append(sentence)
                tokens += n
                buf_pages.add(page.page_no)
    emit(add_overlap=False)
    return chunks
