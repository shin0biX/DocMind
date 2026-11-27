from __future__ import annotations

import hashlib
from pathlib import Path

from app.config import settings
from app.services.chunking import PageText
from app.services.storage import get_storage

ALLOWED = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "text/plain": ".txt",
}


def sniff(data: bytes) -> str | None:
    if data[:4] == b"%PDF":
        return "application/pdf"
    if data[:2] == b"PK":
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    try:
        data.decode("utf-8")
        return "text/plain"
    except UnicodeDecodeError:
        return None


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_upload(data: bytes, filename: str) -> str:
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise ValueError(f"File exceeds {settings.max_upload_mb}MB limit")
    mime = sniff(data)
    if mime not in ALLOWED:
        raise ValueError("Unsupported file type")
    ext = Path(filename).suffix.lower()
    if ext != ALLOWED[mime]:
        raise ValueError("Extension does not match content")
    return mime


def parse_pdf(path: str) -> list[PageText]:
    import fitz

    pages = []
    with fitz.open(path) as doc:
        if doc.needs_pass:
            raise ValueError("Encrypted PDFs are not supported")
        if len(doc) > settings.max_pages:
            raise ValueError(f"PDF exceeds {settings.max_pages} pages")
        for i, page in enumerate(doc, start=1):
            text = page.get_text("text")
            pages.append(PageText(page_no=i, text=text, width=page.rect.width, height=page.rect.height))
    return pages


def parse_docx(path: str) -> list[PageText]:
    from docx import Document

    doc = Document(path)
    blocks = []
    for p in doc.paragraphs:
        if p.text.strip():
            blocks.append(p.text.strip())
    for table in doc.tables:
        rows = [" | ".join(c.text for c in row.cells) for row in table.rows]
        blocks.append("\n".join(rows))
    text = "\n\n".join(blocks)
    return virtual_pages(text)


def parse_txt(path: str) -> list[PageText]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return virtual_pages(text)


def virtual_pages(text: str, size: int = 2500) -> list[PageText]:
    paragraphs = text.split("\n\n")
    pages: list[PageText] = []
    current: list[str] = []
    total = 0
    for para in paragraphs:
        if total + len(para) > size and current:
            pages.append(PageText(page_no=len(pages) + 1, text="\n\n".join(current)))
            current, total = [], 0
        current.append(para)
        total += len(para)
    if current:
        pages.append(PageText(page_no=len(pages) + 1, text="\n\n".join(current)))
    return pages or [PageText(page_no=1, text="")]
