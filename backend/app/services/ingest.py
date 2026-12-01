from __future__ import annotations

import hashlib
import os
import re
import subprocess
import tempfile
from pathlib import Path

from app.config import settings
from app.services.chunking import PageText
from app.services.text_structure import structure_text

OCR_PROMPT = (
    "Transcribe every piece of text on this page exactly as written, including handwriting. "
    "Read numbers, symbols and equations carefully. Preserve line breaks, question numbers "
    "and answers. If the page has two columns, read the whole left column first and then the "
    "right column, so lines are not interleaved. Render matrices and formulas as plain text. "
    "Do not add commentary, summaries or code fences. If the page has no text, return an "
    "empty string."
)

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


def page_image_coverage(page) -> float:
    """Fraction of the page area covered by raster images (a scan is near 1.0)."""
    import fitz

    area = abs(page.rect.width * page.rect.height)
    if not area:
        return 0.0
    covered = 0.0
    try:
        for info in page.get_image_info():
            covered += abs(fitz.Rect(info["bbox"]).get_area())
    except Exception:
        return 0.0
    return min(covered / area, 1.0)


def page_needs_ocr(page, text: str | None = None) -> bool:
    """Decide whether a page should be transcribed.

    A character count alone misses scans that carry a printed header, page
    number or stamp: the text layer is non-empty, but all the substance is a
    picture. So also treat a page as scanned when an image covers most of it
    and the text layer is too sparse to be the page itself.
    """
    raw = page.get_text("text") if text is None else text
    stripped = raw.strip()
    if len(stripped) < settings.ocr_min_chars:
        return True
    if len(stripped) >= settings.ocr_sparse_chars:
        return False
    return page_image_coverage(page) >= settings.ocr_image_coverage


def parse_pdf(path: str) -> list[PageText]:
    import fitz

    pages = []
    with fitz.open(path) as doc:
        if doc.needs_pass:
            raise ValueError("Encrypted PDFs are not supported")
        if len(doc) > settings.max_pages:
            raise ValueError(f"PDF exceeds {settings.max_pages} pages")
        for i, page in enumerate(doc, start=1):
            raw = page.get_text("text")
            words = [list(word[:5]) for word in page.get_text("words")]
            pages.append(PageText(
                page_no=i,
                text=structure_text(raw),
                width=page.rect.width,
                height=page.rect.height,
                words=words,
                is_scanned=page_needs_ocr(page, raw),
            ))
    return pages


def page_image_png(pix, strong: bool = False) -> bytes:
    """Turn a rendered page into a clean image for the vision model.

    Grayscale plus autocontrast removes tint and uneven lighting from phone
    photos/scans, and upscaling small pages makes thin handwriting legible.
    `strong` binarises the image for a retry when the first pass came back thin.
    """
    import io

    from PIL import Image, ImageFilter, ImageOps

    image = Image.open(io.BytesIO(pix.tobytes("png")))
    image = ImageOps.autocontrast(ImageOps.grayscale(image))
    width, height = image.size
    if width < 1600:
        scale = 1600 / width
        image = image.resize((1600, max(int(height * scale), 1)), Image.LANCZOS)
    if strong:
        image = image.point(lambda value: 0 if value < 170 else 255)
    else:
        image = image.filter(ImageFilter.SHARPEN)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def clean_ocr_text(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    text = re.sub(r"^(?:here is|below is)[^\n]*:\s*\n", "", text, flags=re.IGNORECASE)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


async def vision_ocr_pdf(path: str, pages: list[PageText]) -> list[PageText]:
    """Transcribe scanned/handwritten pages with the vision model.

    Only pages flagged as scanned are sent, so digital PDFs cost nothing extra.
    A page that comes back nearly empty is retried once at a higher resolution,
    which is usually what small handwriting needs.
    """
    import asyncio

    import fitz
    from app.providers.llm import get_vision_provider

    provider = get_vision_provider()
    # A scanned paper can have dozens of pages; one request per page in series
    # made a handwritten test painfully slow. A few in flight at once keeps the
    # provider happy and the wall-clock time down, while results stay ordered.
    semaphore = asyncio.Semaphore(max(settings.ocr_concurrency, 1))

    async def transcribe(page) -> tuple[str, bool]:
        async with semaphore:
            text = ""
            failed = False
            for dpi in (settings.ocr_dpi, settings.ocr_retry_dpi):
                try:
                    pix = page.get_pixmap(dpi=dpi)
                    text = clean_ocr_text(await provider.transcribe_image(
                        page_image_png(pix, strong=dpi != settings.ocr_dpi), OCR_PROMPT
                    ))
                except Exception:
                    text = ""
                    failed = True
                if len(text.strip()) >= settings.ocr_min_chars:
                    failed = False
                    break
            return text, failed

    with fitz.open(path) as doc:
        originals = [
            pages[index] if index < len(pages) else PageText(page_no=index + 1, text="")
            for index in range(len(doc))
        ]
        pending = [page for page, original in zip(doc, originals) if original.is_scanned]
        transcribed = await asyncio.gather(*(transcribe(page) for page in pending))
        by_page = {page.number: result for page, result in zip(pending, transcribed)}

    result: list[PageText] = []
    for index, original in enumerate(originals):
        if not original.is_scanned:
            result.append(original)
            continue
        text, failed = by_page.get(index, ("", False))
        if len(text.strip()) < settings.ocr_min_chars:
            text = original.text
        result.append(PageText(
            page_no=index + 1,
            text=structure_text(text),
            width=original.width,
            height=original.height,
            is_scanned=True,
            ocr_applied=len(text.strip()) >= settings.ocr_min_chars,
            ocr_failed=failed,
        ))
    return result


def needs_ocr(path: str) -> bool:
    """Return True when any PDF page has too little text to be usable."""
    import fitz

    with fitz.open(path) as doc:
        return any(page_needs_ocr(page) for page in doc)


def ocr_pdf(path: str) -> str:
    """Run ocrmypdf over a scanned PDF and return the path to the OCR'd PDF."""
    fd, output = tempfile.mkstemp(prefix="docmind-ocr-", suffix=".pdf")
    os.close(fd)
    Path(output).unlink(missing_ok=True)
    command = [
        "ocrmypdf",
        "--force-ocr",
        "--rotate-pages",
        "--deskew",
        "--output-type",
        "pdf",
        "--optimize",
        "0",
        "--jobs",
        "1",
        path,
        output,
    ]
    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=600)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "").strip()[-500:]
            raise RuntimeError(f"OCR failed: {detail}")
    except Exception:
        Path(output).unlink(missing_ok=True)
        raise
    return output


def _docx_blocks(doc):
    """Yield paragraphs and tables in document order (python-docx separates them)."""
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def parse_docx(path: str) -> list[PageText]:
    from docx import Document
    from docx.table import Table

    doc = Document(path)
    blocks: list[str] = []
    for block in _docx_blocks(doc):
        if isinstance(block, Table):
            rows = [
                "| " + " | ".join(" ".join(c.text.split()) for c in row.cells) + " |"
                for row in block.rows
            ]
            if len(rows) > 1:
                separator = "| " + " | ".join("---" for _ in block.columns) + " |"
                rows.insert(1, separator)
            if rows:
                blocks.append("\n".join(rows))
            continue
        text = block.text.strip()
        if not text:
            continue
        style = (block.style.name or "").lower() if block.style is not None else ""
        if style.startswith("heading") or style == "title":
            # Mark headings so the chunker records them as section titles.
            blocks.append(f"## {text}")
        else:
            blocks.append(text)
    text = "\n\n".join(blocks)
    return virtual_pages(text)


def parse_txt(path: str) -> list[PageText]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return virtual_pages(structure_text(text))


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
