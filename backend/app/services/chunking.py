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


def _encoder():
    try:
        return tiktoken.get_encoding("cl100k_base")
    except Exception:
        return None


def count_tokens(text: str) -> int:
    enc = _encoder()
    return len(enc.encode(text)) if enc else len(text) // 4


def _split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def chunk_pages(pages: list[PageText], target: int = TARGET_TOKENS, overlap: int = OVERLAP_TOKENS) -> list[Chunk]:
    """Structure-aware chunking. Splits on paragraphs then sentences, never mid-sentence."""
    enc = _encoder()
    chunks: list[Chunk] = []
    buf: list[str] = []
    buf_tokens = 0
    current_section: str | None = None

    for page in pages:
        paragraphs = [p.strip() for p in page.text.split("\n\n") if p.strip()]
        for para in paragraphs:
            if para.startswith("#"):
                current_section = para.lstrip("#").strip()
            sentences = _split_sentences(para)
            for sentence in sentences:
                n = count_tokens(sentence)
                if buf_tokens + n > target and buf:
                    text = " ".join(buf)
                    chunks.append(Chunk(
                        text=text, token_count=buf_tokens, page_start=page.page_no,
                        page_end=page.page_no, char_start=0, char_end=len(text),
                        section_title=current_section, bboxes=[],
                    ))
                    # overlap: keep last sentences up to overlap tokens
                    kept: list[str] = []
                    kept_tokens = 0
                    for s in reversed(buf):
                        sn = count_tokens(s)
                        if kept_tokens + sn > overlap:
                            break
                        kept.insert(0, s)
                        kept_tokens += sn
                    buf = kept
                    buf_tokens = kept_tokens
                buf.append(sentence)
                buf_tokens += n
    if buf:
        text = " ".join(buf)
        chunks.append(Chunk(
            text=text, token_count=buf_tokens, page_start=pages[-1].page_no if pages else 1,
            page_end=pages[-1].page_no if pages else 1, char_start=0, char_end=len(text),
            section_title=current_section, bboxes=[],
        ))
    return chunks
