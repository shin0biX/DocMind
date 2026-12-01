from __future__ import annotations

import re
from dataclasses import dataclass

import tiktoken
from app.services.text_structure import ITEM_RE

TARGET_TOKENS = 500
OVERLAP_TOKENS = 50
WORD_RE = re.compile(r"[a-z0-9]+")


@dataclass
class PageText:
    page_no: int
    text: str
    width: float | None = None
    height: float | None = None
    words: list | None = None
    is_scanned: bool = False
    ocr_applied: bool = False
    ocr_failed: bool = False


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


def _body_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]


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
        text = "\n".join(buf)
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
            if ITEM_RE.match(para) and count_tokens(para) <= 240:
                # A numbered question or answer list item stays a chunk on its own,
                # so "question 8" retrieves exactly that item instead of a blob.
                emit(add_overlap=False)
                chunks.append(Chunk(
                    text=para,
                    token_count=count_tokens(para),
                    page_start=page.page_no,
                    page_end=page.page_no,
                    char_start=0,
                    char_end=len(para),
                    section_title=section,
                    bboxes=[],
                ))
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
    return _fold_heading_only(chunks)


def _fold_heading_only(chunks: list[Chunk]) -> list[Chunk]:
    """Fold chunks that contain nothing but headings into the previous chunk.

    A heading followed by another heading, or a heading just before a numbered
    item, used to become its own chunk: it matched queries on the section name
    and then occupied a retrieval slot with no body text to cite. Folding it into
    the previous chunk keeps short content alive too: the structurer can read a
    line like "Answer: 25%" as a heading, and dropping it lost the answer. It is
    appended, never prepended, so a numbered item's text still starts at its
    number and exact-item lookup keeps working.
    """
    folded: list[Chunk] = []
    for chunk in chunks:
        if _body_lines(chunk.text):
            folded.append(chunk)
            continue
        if not folded:
            continue
        previous = folded[-1]
        previous.text = f"{previous.text}\n{chunk.text}"
        previous.token_count = count_tokens(previous.text)
        previous.page_end = max(previous.page_end, chunk.page_end)
    return folded


def _tokens(text: str) -> list[str]:
    return WORD_RE.findall(text.lower())


def _find_sequence(stream: list[tuple], seq: list[str], start: int = 0) -> int | None:
    """Locate a token sequence in the word stream, tolerating layout noise."""
    n = len(seq)
    if not n or not stream:
        return None
    for i in range(start, max(len(stream) - n, 0) + 1):
        if stream[i][5] == seq[0] and [item[5] for item in stream[i:i + n]] == seq:
            return i
    # Structure normalisation can move a word or two; accept a near match.
    for i in range(start, len(stream)):
        if stream[i][5] != seq[0]:
            continue
        matched = 1
        for k in range(i + 1, min(len(stream), i + 60)):
            if matched >= n:
                break
            if stream[k][5] == seq[matched]:
                matched += 1
        if matched >= min(n, 4):
            return i
    return None


def _locate(text: str, token: str, start: int) -> int:
    lowered = text.lower()
    found = lowered.find(token, start)
    if found == -1:
        found = lowered.find(token)
    return found if found != -1 else 0


def attach_provenance(chunks: list[Chunk], pages: list[PageText]) -> None:
    """Fill chunk bboxes and document-absolute character offsets.

    Bboxes come from the page's word boxes, so a citation can highlight the
    exact passage instead of the whole page. Character offsets are relative to
    the concatenated page text, which is what the DOCX/TXT viewer marks.
    """
    stream: list[tuple] = []
    sizes: dict[int, tuple[float, float]] = {}
    texts: dict[int, str] = {}
    offsets: dict[int, int] = {}
    offset = 0
    for page in pages:
        texts[page.page_no] = page.text
        offsets[page.page_no] = offset
        offset += len(page.text) + 2
        sizes[page.page_no] = (float(page.width or 0), float(page.height or 0))
        for word in page.words or []:
            if len(word) < 5:
                continue
            for token in _tokens(str(word[4])):
                stream.append((
                    int(page.page_no), float(word[0]), float(word[1]),
                    float(word[2]), float(word[3]), token,
                ))

    cursor = 0
    char_cursor: dict[int, int] = {}
    for chunk in chunks:
        tokens = _tokens(chunk.text)
        start = _find_sequence(stream, tokens[:8], cursor) if tokens else None
        if start is None:
            start = _find_sequence(stream, tokens[:8], 0) if tokens else None

        if start is not None:
            count = min(len(tokens), len(stream) - start)
            span = stream[start:start + count]
            cursor = start + 1
            boxes: dict[int, list[float]] = {}
            for page_no, x0, y0, x1, y1, _token in span:
                box = boxes.get(page_no)
                if box is None:
                    boxes[page_no] = [x0, y0, x1, y1]
                else:
                    box[0] = min(box[0], x0)
                    box[1] = min(box[1], y0)
                    box[2] = max(box[2], x1)
                    box[3] = max(box[3], y1)
            chunk.bboxes = []
            for page_no, (x0, y0, x1, y1) in sorted(boxes.items()):
                width, height = sizes.get(page_no, (0.0, 0.0))
                if width <= 0 or height <= 0:
                    continue
                chunk.bboxes.append({
                    "page": page_no,
                    "x0": round(min(max(x0 / width, 0.0), 1.0), 4),
                    "y0": round(min(max(y0 / height, 0.0), 1.0), 4),
                    "x1": round(min(max(x1 / width, 0.0), 1.0), 4),
                    "y1": round(min(max(y1 / height, 0.0), 1.0), 4),
                })
            page_no = span[0][0]
            anchor = span[0][5]
        else:
            page_no = chunk.page_start
            anchor = tokens[0] if tokens else ""

        position = _locate(texts.get(page_no, ""), anchor, char_cursor.get(page_no, 0))
        chunk.char_start = offsets.get(page_no, 0) + position
        chunk.char_end = chunk.char_start + len(chunk.text)
        char_cursor[page_no] = position + 1
