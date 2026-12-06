from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from app.config import settings
from app.services.chunking import PageText
from app.services.font_cleanup import clean_tesseract_tsv, clean_unicode_pua, extract_pdf_page_text
from app.services.parsers import (
    IMAGE_MIMES,
    MIME_BY_EXT,
    _convert_with_soffice,
    _markdown_table,
    parse_delimited,
    parse_doc,
    parse_docx,
    parse_html,
    parse_json_doc,
    parse_markdown,
    parse_ppt,
    parse_pptx,
    parse_rtf,
    parse_txt,
    parse_xlsx,
    sniff_bytes,
    virtual_pages,
)
from app.services.sandbox import (
    ZIP_MIMES,
    DocumentRejected,
    check_page_limit,
    check_text_size,
    validate_archive_bytes,
    validate_archive_path,
)
from app.services.text_structure import structure_text

OCR_PROMPT = (
    "Transcribe every piece of text on this page exactly as written, including handwriting. "
    "Read numbers, symbols and equations carefully. Preserve line breaks, question numbers "
    "and answers. If the page has two columns, read the whole left column first and then the "
    "right column, so lines are not interleaved. Render matrices and formulas as plain text. "
    "Do not add commentary, summaries or code fences. If the page has no text, return an "
    "empty string."
)

ALLOWED: dict[str, set[str]] = {}
for _ext, _mime in MIME_BY_EXT.items():
    ALLOWED.setdefault(_mime, set()).add(_ext)
PRESENTATION_MIMES: set[str] = {MIME_BY_EXT[".ppt"], MIME_BY_EXT[".pptx"]}


def sniff(data: bytes, ext: str = "") -> str | None:
    return sniff_bytes(data, ext)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_pdf_limits(data: bytes, max_pages: int | None = None) -> None:
    import fitz

    limit = max_pages or settings.max_pages
    try:
        with fitz.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass:
                raise ValueError("Encrypted PDFs are not supported")
            if len(doc) > limit:
                raise ValueError(f"PDF exceeds {limit} pages")
    except ValueError:
        raise
    except Exception:
        return


async def read_upload_bounded(upload, max_mb: int) -> bytes:
    max_bytes = max_mb * 1024 * 1024
    chunks: list[bytes] = []
    total = 0
    step = min(1024 * 1024, max_bytes + 1)
    while True:
        piece = await upload.read(step)
        if not piece:
            break
        total += len(piece)
        if total > max_bytes:
            raise ValueError(f"File exceeds {max_mb}MB limit")
        chunks.append(piece)
    return b"".join(chunks)


def validate_upload(
    data: bytes,
    filename: str,
    *,
    max_mb: int | None = None,
    max_pages: int | None = None,
) -> str:
    limit_mb = max_mb or settings.max_upload_mb
    if len(data) > limit_mb * 1024 * 1024:
        raise ValueError(f"File exceeds {limit_mb}MB limit")
    ext = Path(filename).suffix.lower()
    expected = MIME_BY_EXT.get(ext)
    if not expected:
        raise ValueError("Unsupported file type")
    mime = sniff(data, ext)
    if mime not in ALLOWED:
        raise ValueError("Unsupported file type")
    if ext not in ALLOWED[mime]:
        raise ValueError("Extension does not match content")
    if mime == "application/pdf":
        check_pdf_limits(data, max_pages=max_pages)
    if mime in ZIP_MIMES:
        # OOXML is a ZIP: reject entry-count and decompression bombs before the
        # file is stored or handed to python-docx/pptx/openpyxl.
        validate_archive_bytes(data)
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


_TOC_DOTS_RE = re.compile(r"\.{4,}")


def _clean_cell(val: str | None) -> str:
    return re.sub(r"\s+", " ", clean_unicode_pua(str(val or ""))).strip()


def _rows_to_markdown(raw_rows: list[list[str | None]]) -> str:
    non_empty = [
        [c for c in row]
        for row in raw_rows
        if any((c or "").strip() for c in row)
    ]
    if len(non_empty) < 2:
        return ""
    col_count = max(len(r) for r in non_empty)
    if col_count < 2:
        return ""

    # Reject Table-of-Contents leader lines misdetected as 2-column tables.
    populated = [clean for r in non_empty for c in r if (clean := _clean_cell(c))]
    if not populated:
        return ""
    dot_cells = sum(1 for c in populated if _TOC_DOTS_RE.search(c))
    if dot_cells / len(populated) > 0.35:
        return ""

    expanded: list[list[str]] = []
    for row_idx, raw_row in enumerate(non_empty):
        padded = list(raw_row) + [""] * (col_count - len(raw_row))
        split_cols = [
            [_clean_cell(ln) for ln in str(cell or "").splitlines() if _clean_cell(ln)]
            for cell in padded
        ]
        if row_idx >= 1:
            lengths = {len(col) for col in split_cols if col}
            if len(lengths) == 1 and (sub_rows := next(iter(lengths))) >= 2:
                for sub_i in range(sub_rows):
                    expanded.append([col[sub_i] if col else "" for col in split_cols])
                continue
        expanded.append([" / ".join(col) for col in split_cols])

    non_empty_cols = sum(
        1 for col_i in range(col_count) if any(r[col_i] for r in expanded)
    )
    if non_empty_cols < 2 or len(expanded) < 2:
        return ""
    return _markdown_table(expanded)


def _overlap_ratio(box_a: tuple[float, float, float, float], box_b: tuple[float, float, float, float]) -> float:
    ix0 = max(box_a[0], box_b[0])
    iy0 = max(box_a[1], box_b[1])
    ix1 = min(box_a[2], box_b[2])
    iy1 = min(box_a[3], box_b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    area_a = max((box_a[2] - box_a[0]) * (box_a[3] - box_a[1]), 1.0)
    area_b = max((box_b[2] - box_b[0]) * (box_b[3] - box_b[1]), 1.0)
    return inter / min(area_a, area_b)


def _extract_pdf_tables(fitz_page, plumber_page) -> list[tuple[tuple[float, float, float, float], str]]:
    """Extract real bordered and horizontal-rule booktabs tables as (bbox, markdown)."""
    found: list[tuple[tuple[float, float, float, float], str]] = []
    if plumber_page is not None:
        try:
            for ptbl in plumber_page.find_tables():
                md = _rows_to_markdown(ptbl.extract())
                if md and ptbl.bbox:
                    found.append((tuple(float(v) for v in ptbl.bbox), md))
        except Exception:
            pass
    try:
        ftbls = fitz_page.find_tables(strategy="lines")
        for ftbl in getattr(ftbls, "tables", []):
            bbox = tuple(float(v) for v in ftbl.bbox)
            if any(_overlap_ratio(bbox, existing) > 0.3 for existing, _ in found):
                continue
            md = _rows_to_markdown(ftbl.extract())
            if md:
                found.append((bbox, md))
    except Exception:
        pass
    return found


def _page_text_with_tables(fitz_page, plumber_page) -> tuple[str, str]:
    """Return (raw_plain_text, structured_page_text_with_markdown_tables)."""
    plain_raw = extract_pdf_page_text(fitz_page)
    tables = _extract_pdf_tables(fitz_page, plumber_page)
    if not tables:
        return plain_raw, structure_text(plain_raw)

    # Preserve legacy Indic font conversion cleanly when page uses Kruti Dev spans.
    from app.services.font_cleanup import is_legacy_hindi_font, is_symbolic_font

    try:
        for entry in fitz_page.get_fonts(full=False):
            fn = entry[3] if len(entry) > 3 else ""
            if is_legacy_hindi_font(fn) or is_symbolic_font(fn):
                return plain_raw, structure_text(plain_raw)
    except Exception:
        pass

    items: list[tuple[float, float, str, bool]] = []
    for bbox, md in tables:
        items.append((bbox[1], bbox[0], md, True))

    try:
        for blk in fitz_page.get_text("blocks"):
            if len(blk) < 5 or (len(blk) >= 7 and blk[6] != 0):
                continue
            bx0, by0, bx1, by1, btext = float(blk[0]), float(blk[1]), float(blk[2]), float(blk[3]), str(blk[4])
            cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
            if any(
                tb[0] - 2 <= cx <= tb[2] + 2 and tb[1] - 2 <= cy <= tb[3] + 2
                for tb, _ in tables
            ):
                continue
            cleaned_blk = clean_unicode_pua(btext).strip()
            if cleaned_blk:
                items.append((by0, bx0, structure_text(cleaned_blk), False))
    except Exception:
        return plain_raw, structure_text(plain_raw)

    if not items:
        return plain_raw, structure_text(plain_raw)
    items.sort(key=lambda item: (round(item[0], 1), item[1]))
    combined = "\n\n".join(text_part for _, _, text_part, _ in items if text_part)
    return plain_raw, combined or structure_text(plain_raw)


def parse_pdf(path: str) -> list[PageText]:
    import fitz

    pages = []
    plumber_doc = None
    try:
        import pdfplumber

        plumber_doc = pdfplumber.open(path)
    except Exception:
        plumber_doc = None

    try:
        with fitz.open(path) as doc:
            if doc.needs_pass:
                raise ValueError("Encrypted PDFs are not supported")
            if len(doc) > settings.max_pages:
                raise ValueError(f"PDF exceeds {settings.max_pages} pages")
            for i, page in enumerate(doc, start=1):
                plumber_page = (
                    plumber_doc.pages[i - 1]
                    if plumber_doc is not None and i - 1 < len(plumber_doc.pages)
                    else None
                )
                plain_raw, formatted_text = _page_text_with_tables(page, plumber_page)
                words = [list(word[:5]) for word in page.get_text("words")]
                pages.append(PageText(
                    page_no=i,
                    text=formatted_text,
                    width=page.rect.width,
                    height=page.rect.height,
                    words=words,
                    is_scanned=page_needs_ocr(page, plain_raw),
                ))
    finally:
        if plumber_doc is not None:
            try:
                plumber_doc.close()
            except Exception:
                pass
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
    text = clean_unicode_pua(text.strip())
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    text = re.sub(r"^(?:here is|below is)[^\n]*:\s*\n", "", text, flags=re.IGNORECASE)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _merge_ocr_text(original_text: str, ocr_text: str) -> str:
    """Keep any existing slide header while appending OCR'd diagram text."""
    existing = original_text.strip()
    cleaned = ocr_text.strip()
    if not existing:
        return cleaned
    first_line = existing.splitlines()[0].strip()
    if first_line.startswith("## Slide") and not cleaned.startswith("## Slide"):
        return f"{existing}\n\n{cleaned}"
    return cleaned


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
        got_ocr = len(text.strip()) >= settings.ocr_min_chars and not failed
        final_text = _merge_ocr_text(original.text, text) if got_ocr else original.text
        result.append(PageText(
            page_no=index + 1,
            text=structure_text(final_text),
            width=original.width,
            height=original.height,
            is_scanned=True,
            ocr_applied=got_ocr,
            ocr_failed=failed,
        ))
    return result


def tesseract_ocr_pdf_pages(path: str, pages: list[PageText]) -> list[PageText]:
    """Run local Tesseract OCR only on scanned pages still lacking OCR text."""
    tesseract_bin = shutil.which("tesseract")
    if not tesseract_bin:
        return pages

    import fitz

    result = list(pages)
    with fitz.open(path) as doc:
        for index, original in enumerate(pages):
            if not original.is_scanned or original.ocr_applied or index >= len(doc):
                continue
            pix = doc[index].get_pixmap(dpi=settings.ocr_dpi)
            fd, png_path = tempfile.mkstemp(prefix="recto-tess-", suffix=".png")
            os.close(fd)
            try:
                pix.save(png_path)
                ocr_text = ""
                for psm in ("3", "6"):
                    proc = subprocess.run(
                        [tesseract_bin, png_path, "stdout", "--psm", psm, "tsv"],
                        check=False,
                        capture_output=True,
                        text=True,
                        timeout=60,
                    )
                    if proc.returncode == 0:
                        candidate = clean_tesseract_tsv(proc.stdout)
                        if len(candidate) > len(ocr_text):
                            ocr_text = candidate
                    if len(ocr_text.strip()) >= settings.ocr_min_chars:
                        break
            finally:
                Path(png_path).unlink(missing_ok=True)
            if len(ocr_text.strip()) >= settings.ocr_min_chars:
                merged = structure_text(_merge_ocr_text(original.text, ocr_text))
                result[index] = PageText(
                    page_no=original.page_no,
                    text=merged,
                    width=original.width,
                    height=original.height,
                    is_scanned=True,
                    ocr_applied=True,
                    ocr_failed=False,
                )
    return result


async def ocr_presentation(path: str, pages: list[PageText]) -> list[PageText]:
    """Transcribe sparse image-only slides of a PPT/PPTX using LibreOffice + OCR."""
    import asyncio

    pdf_path = await asyncio.to_thread(_convert_with_soffice, path, "pdf")
    if not pdf_path:
        return pages
    try:
        updated = pages
        if settings.vision_ocr:
            updated = await vision_ocr_pdf(pdf_path, updated)
        if settings.ocr_enabled and any(p.is_scanned and not p.ocr_applied for p in updated):
            updated = await asyncio.to_thread(tesseract_ocr_pdf_pages, pdf_path, updated)
        # Preserve original non-PDF width/height (None) so downstream provenance aligns.
        return [
            PageText(
                page_no=orig.page_no,
                text=upd.text,
                width=orig.width,
                height=orig.height,
                is_scanned=upd.is_scanned,
                ocr_applied=upd.ocr_applied,
                ocr_failed=upd.ocr_failed,
            )
            for orig, upd in zip(pages, updated)
        ] + updated[len(pages):]
    finally:
        shutil.rmtree(Path(pdf_path).parent, ignore_errors=True)


def needs_ocr(path: str) -> bool:
    """Return True when any PDF page has too little text to be usable."""
    import fitz

    with fitz.open(path) as doc:
        return any(page_needs_ocr(page) for page in doc)


def ocr_pdf(path: str) -> str:
    """Run ocrmypdf over a scanned PDF and return the path to the OCR'd PDF."""
    fd, output = tempfile.mkstemp(prefix="recto-ocr-", suffix=".pdf")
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


def _preprocess_pil_image(image, strong: bool = False) -> bytes:
    import io

    from PIL import Image, ImageFilter, ImageOps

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


def tesseract_ocr_image(path: str) -> str:
    """Run local Tesseract OCR on a standalone image path."""
    tesseract_bin = shutil.which("tesseract")
    if not tesseract_bin:
        return ""
    best = ""
    for psm in ("3", "6"):
        proc = subprocess.run(
            [tesseract_bin, path, "stdout", "--psm", psm, "tsv"],
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode == 0:
            cand = clean_tesseract_tsv(proc.stdout)
            if len(cand) > len(best):
                best = cand
        if len(best.strip()) >= settings.ocr_min_chars:
            break
    return best


async def vision_ocr_image(path: str) -> list[PageText]:
    """Transcribe a standalone uploaded image via vision model with Tesseract fallback."""
    import asyncio

    from PIL import Image

    with Image.open(path) as img:
        width, height = float(img.size[0]), float(img.size[1])
        png_bytes = _preprocess_pil_image(img, strong=False)

    text = ""
    failed = False
    if settings.vision_ocr:
        from app.providers.llm import get_vision_provider

        provider = get_vision_provider()
        try:
            text = clean_ocr_text(await provider.transcribe_image(png_bytes, OCR_PROMPT))
        except Exception:
            text = ""
            failed = True

    if len(text.strip()) < settings.ocr_min_chars and settings.ocr_enabled:
        fallback = await asyncio.to_thread(tesseract_ocr_image, path)
        if len(fallback.strip()) >= settings.ocr_min_chars:
            text = fallback
            failed = False

    return [
        PageText(
            page_no=1,
            text=structure_text(text) if text else "",
            width=width,
            height=height,
            is_scanned=True,
            ocr_applied=len(text.strip()) >= settings.ocr_min_chars,
            ocr_failed=failed,
        )
    ]


def _pages_from_payload(payload: dict) -> list[PageText]:
    return [
        PageText(
            page_no=int(item["page_no"]),
            text=str(item.get("text") or ""),
            width=item.get("width"),
            height=item.get("height"),
            words=item.get("words"),
            is_scanned=bool(item.get("is_scanned")),
            ocr_applied=bool(item.get("ocr_applied")),
            ocr_failed=bool(item.get("ocr_failed")),
        )
        for item in payload.get("pages", [])
    ]


async def parse_bounded(
    path: str,
    mime_type: str,
    *,
    timeout: float | None = None,
    max_pages: int | None = None,
) -> list[PageText]:
    """Parse a document in a killable child process with resource bounds.

    A normal parse costs one process spawn. The alternative — parsing in the
    worker thread — cannot be interrupted, so a malformed file could hold a
    worker slot until the job timeout and then be retried twice more.
    """
    import asyncio
    import json
    import os
    import sys

    if mime_type in ZIP_MIMES:
        await asyncio.to_thread(validate_archive_path, path)

    deadline = timeout or float(settings.parse_timeout_seconds)
    backend_dir = str(Path(__file__).resolve().parents[2])
    # Keep the parent's working directory so relative .env/settings resolve the
    # same way in the child as they did in the worker.
    working_dir = str(Path.cwd())
    fd, out_path = tempfile.mkstemp(prefix="recto-parse-", suffix=".json")
    os.close(fd)
    env = dict(os.environ)
    env["PYTHONPATH"] = backend_dir + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
    )
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "app.services.parse_runner",
        path,
        mime_type,
        out_path,
        cwd=working_dir,
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        try:
            _stdout, stderr = await asyncio.wait_for(proc.communicate(), deadline)
        except TimeoutError:
            proc.kill()
            await proc.wait()
            raise DocumentRejected(
                "parse_timeout",
                f"Parsing did not finish within {deadline:.0f}s and was stopped",
            ) from None
        payload = json.loads(Path(out_path).read_text() or "{}") if Path(out_path).exists() else {}
        if proc.returncode == 3 and "error" in payload:
            detail = payload["error"]
            raise DocumentRejected(
                str(detail.get("code") or "parse_failed"),
                str(detail.get("message") or "Document could not be parsed"),
            )
        if proc.returncode != 0 or "pages" not in payload:
            tail = (stderr or b"").decode("utf-8", "ignore").strip()[-200:]
            raise DocumentRejected(
                "parse_failed", f"Document could not be parsed{(' : ' + tail) if tail else ''}"
            )
        pages = _pages_from_payload(payload)
        check_page_limit(pages, limit=max_pages)
        check_text_size(sum(len(page.text) for page in pages))
        return pages
    finally:
        Path(out_path).unlink(missing_ok=True)


def parse_document(path: str, mime_type: str) -> list[PageText]:
    """Dispatch non-PDF, non-image document parsing by verified MIME type."""
    if mime_type == MIME_BY_EXT[".docx"]:
        return parse_docx(path)
    if mime_type == MIME_BY_EXT[".doc"]:
        return parse_doc(path)
    if mime_type == MIME_BY_EXT[".pptx"]:
        return parse_pptx(path)
    if mime_type == MIME_BY_EXT[".ppt"]:
        return parse_ppt(path)
    if mime_type == MIME_BY_EXT[".xlsx"]:
        return parse_xlsx(path)
    if mime_type == MIME_BY_EXT[".rtf"]:
        return parse_rtf(path)
    if mime_type == MIME_BY_EXT[".md"]:
        return parse_markdown(path)
    if mime_type == MIME_BY_EXT[".csv"]:
        return parse_delimited(path, ",")
    if mime_type == MIME_BY_EXT[".tsv"]:
        return parse_delimited(path, "\t")
    if mime_type == MIME_BY_EXT[".json"]:
        return parse_json_doc(path, is_lines=False)
    if mime_type == MIME_BY_EXT[".jsonl"]:
        return parse_json_doc(path, is_lines=True)
    if mime_type == MIME_BY_EXT[".html"]:
        return parse_html(path)
    return parse_txt(path)


__all__ = [
    "ALLOWED",
    "IMAGE_MIMES",
    "MIME_BY_EXT",
    "PRESENTATION_MIMES",
    "ocr_presentation",
    "parse_bounded",
    "parse_delimited",
    "parse_doc",
    "parse_document",
    "parse_docx",
    "parse_html",
    "parse_json_doc",
    "parse_markdown",
    "parse_pdf",
    "parse_ppt",
    "parse_pptx",
    "parse_rtf",
    "parse_txt",
    "parse_xlsx",
    "sha256",
    "sniff",
    "validate_upload",
    "virtual_pages",
    "vision_ocr_image",
]
