from __future__ import annotations

import csv
import io
import json
import logging
import os
import re
import shutil
import signal
import struct
import subprocess
import tempfile
import threading
import time
import zipfile
from contextlib import suppress
from html.parser import HTMLParser
from pathlib import Path

from app.config import settings
from app.services.chunking import PageText
from app.services.font_cleanup import extract_pptx_paragraph_text, extract_pptx_text_frame
from app.services.text_structure import structure_text

logger = logging.getLogger(__name__)

MIME_BY_EXT: dict[str, str] = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".doc": "application/msword",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".ppt": "application/vnd.ms-powerpoint",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".rtf": "application/rtf",
    ".md": "text/markdown",
    ".markdown": "text/markdown",
    ".txt": "text/plain",
    ".log": "text/plain",
    ".csv": "text/csv",
    ".tsv": "text/tab-separated-values",
    ".json": "application/json",
    ".jsonl": "application/x-ndjson",
    ".html": "text/html",
    ".htm": "text/html",
    ".xml": "application/xml",
    ".yaml": "application/yaml",
    ".yml": "application/yaml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}

TEXT_EXTENSIONS = {
    ".txt",
    ".log",
    ".md",
    ".markdown",
    ".csv",
    ".tsv",
    ".json",
    ".jsonl",
    ".html",
    ".htm",
    ".xml",
    ".yaml",
    ".yml",
}

IMAGE_MIMES = {"image/png", "image/jpeg", "image/webp"}
OLE2_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def _split_oversized_block(block: str, size: int) -> list[str]:
    if len(block) <= size:
        return [block]
    parts: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for line in block.split("\n"):
        if len(line) > size:
            if cur:
                parts.append("\n".join(cur))
                cur, cur_len = [], 0
            # Wrap unusually long unbroken lines cleanly at spaces.
            words = line.split(" ")
            wbuf: list[str] = []
            wlen = 0
            for w in words:
                add = len(w) + (1 if wbuf else 0)
                if wlen + add > size and wbuf:
                    parts.append(" ".join(wbuf))
                    wbuf, wlen = [w], len(w)
                else:
                    wbuf.append(w)
                    wlen += add
            if wbuf:
                parts.append(" ".join(wbuf))
            continue
        add = len(line) + (1 if cur else 0)
        if cur_len + add > size and cur:
            parts.append("\n".join(cur))
            cur, cur_len = [line], len(line)
        else:
            cur.append(line)
            cur_len += add
    if cur:
        parts.append("\n".join(cur))
    return parts or [block]


def virtual_pages(text: str, size: int = 2500) -> list[PageText]:
    paragraphs: list[str] = []
    for raw_para in text.split("\n\n"):
        if not raw_para.strip():
            continue
        paragraphs.extend(_split_oversized_block(raw_para, size))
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


def _sniff_zip_mime(data: bytes) -> str | None:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            names = set(zf.namelist())
    except Exception:
        return None
    if "word/document.xml" in names:
        return MIME_BY_EXT[".docx"]
    if "ppt/presentation.xml" in names:
        return MIME_BY_EXT[".pptx"]
    if "xl/workbook.xml" in names:
        return MIME_BY_EXT[".xlsx"]
    return None


def _sniff_ole2_mime(data: bytes) -> str | None:
    try:
        import olefile

        with olefile.OleFileIO(io.BytesIO(data)) as ole:
            if ole.exists("WordDocument"):
                return MIME_BY_EXT[".doc"]
            if ole.exists("PowerPoint Document"):
                return MIME_BY_EXT[".ppt"]
    except Exception:
        return None
    return None


def sniff_bytes(data: bytes, ext: str = "") -> str | None:
    """Identify content MIME from magic bytes / structure (never blindly trusting extension)."""
    if data[:4] == b"%PDF":
        return MIME_BY_EXT[".pdf"]
    if data[:2] == b"PK":
        return _sniff_zip_mime(data)
    if data[:8] == OLE2_MAGIC:
        return _sniff_ole2_mime(data)
    if data.lstrip()[:5].lower() == b"{\\rtf":
        return MIME_BY_EXT[".rtf"]
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return MIME_BY_EXT[".png"]
    if data[:3] == b"\xff\xd8\xff":
        return MIME_BY_EXT[".jpg"]
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return MIME_BY_EXT[".webp"]

    if b"\x00" in data:
        return None
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None

    clean_ext = ext.lower()
    if clean_ext == ".json":
        try:
            json.loads(text)
            return MIME_BY_EXT[".json"]
        except Exception:
            return None
    if clean_ext == ".jsonl":
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return MIME_BY_EXT[".jsonl"]
        try:
            for line in lines[:20]:
                json.loads(line)
            return MIME_BY_EXT[".jsonl"]
        except Exception:
            return None
    if clean_ext in {".html", ".htm", ".xml"}:
        if "<" in text and ">" in text:
            return MIME_BY_EXT[clean_ext]
        return "text/plain"
    if clean_ext in TEXT_EXTENSIONS:
        return MIME_BY_EXT[clean_ext]
    return "text/plain"


def _markdown_table(rows: list[list[str]]) -> str:
    cleaned = [[re.sub(r"\s+", " ", str(cell or "")).strip() for cell in row] for row in rows]
    cleaned = [row for row in cleaned if any(cell for cell in row)]
    if not cleaned:
        return ""
    cols = max(len(row) for row in cleaned)
    padded = [row + [""] * (cols - len(row)) for row in cleaned]
    lines = ["| " + " | ".join(padded[0]) + " |"]
    if len(padded) > 1:
        lines.append("| " + " | ".join("---" for _ in range(cols)) + " |")
        for row in padded[1:]:
            lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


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
            table_md = _markdown_table(
                [[c.text for c in row.cells] for row in block.rows]
            )
            if table_md:
                blocks.append(table_md)
            continue
        text = block.text.strip()
        if not text:
            continue
        style = (block.style.name or "").lower() if block.style is not None else ""
        if style.startswith("heading") or style == "title":
            blocks.append(f"## {text}")
        else:
            blocks.append(text)
    return virtual_pages("\n\n".join(blocks))


def _iter_pptx_shapes(shapes):
    """Yield leaf shapes depth-first, including shapes nested inside groups."""
    for shape in shapes:
        nested = getattr(shape, "shapes", None)
        if nested is not None:
            yield from _iter_pptx_shapes(nested)
        else:
            yield shape


def parse_pptx(path: str) -> list[PageText]:
    from pptx import Presentation

    prs = Presentation(path)
    slide_area = float((prs.slide_width or 1) * (prs.slide_height or 1))
    pages: list[PageText] = []
    for idx, slide in enumerate(prs.slides, start=1):
        blocks: list[str] = []
        title_shape = getattr(slide.shapes, "title", None)
        title_id = getattr(title_shape, "shape_id", None)
        title_text = (
            extract_pptx_text_frame(title_shape.text_frame, single_line=True)
            if title_shape and title_shape.has_text_frame
            else ""
        )
        if title_text:
            blocks.append(f"## Slide {idx}: {title_text}")
        else:
            blocks.append(f"## Slide {idx}")

        body_chars = 0
        pic_area = 0.0
        for shape in _iter_pptx_shapes(slide.shapes):
            if title_id is not None and getattr(shape, "shape_id", None) == title_id:
                continue
            if getattr(shape, "shape_type", None) == 13 or str(
                getattr(shape, "shape_type", "")
            ).startswith("PICTURE"):
                w = float(getattr(shape, "width", 0) or 0)
                h = float(getattr(shape, "height", 0) or 0)
                pic_area += abs(w * h)
                continue
            if getattr(shape, "has_table", False):
                rows = [
                    [extract_pptx_text_frame(cell.text_frame, single_line=True) for cell in row.cells]
                    for row in shape.table.rows
                ]
                table_md = _markdown_table(rows)
                if table_md:
                    blocks.append(table_md)
                    body_chars += len(table_md)
                continue
            if getattr(shape, "has_text_frame", False):
                lines = [
                    extract_pptx_paragraph_text(p)
                    for p in shape.text_frame.paragraphs
                    if p.text.strip()
                ]
                # Skip standalone footer slide numbers when estimating substantive slide text.
                substantive = [line for line in lines if line and line != str(idx)]
                if substantive:
                    joined = "\n".join(substantive)
                    blocks.append(joined)
                    body_chars += len(joined)

        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = extract_pptx_text_frame(slide.notes_slide.notes_text_frame)
            if notes:
                blocks.append(f"Notes: {notes}")

        pic_coverage = min(pic_area / slide_area, 1.0)
        raw_chars = len(title_text) + body_chars
        is_scanned = (pic_coverage >= 0.10 and raw_chars < settings.ocr_min_chars) or (
            raw_chars < settings.ocr_sparse_chars and pic_coverage >= settings.ocr_image_coverage
        )
        pages.append(PageText(page_no=idx, text="\n\n".join(blocks), is_scanned=is_scanned))
    return pages or [PageText(page_no=1, text="")]


def _cell_display(value, formula, computed=None, unsupported: str = "") -> str:
    """One cell rendered as ``<reference> <value>`` markup.

    A workbook cell can hold a formula, a cached result, or both. Keeping the
    formula and its value means a derived figure stays quotable (the value) while
    remaining explainable (the formula). A formula the file never cached is
    evaluated when the function is supported, and otherwise marked as uncomputed
    rather than silently read as an empty cell.
    """
    formula_text = str(formula).strip() if isinstance(formula, str) and formula.startswith("=") else ""
    if value is None and not formula_text:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    rendered = "" if value is None else str(value)
    if formula_text:
        if rendered:
            return f"{formula_text} → {rendered}"
        if computed is not None:
            return f"{formula_text} → {computed} (computed)"
        reason = f" [{unsupported}]" if unsupported else " [uncomputed]"
        return f"{formula_text}{reason}"
    return rendered


def parse_xlsx(path: str) -> list[PageText]:
    from app.services.sandbox import DocumentRejected
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter

    # Two passes: cached values (data_only) and formulas. Without the formula
    # pass, a workbook written programmatically reports every formula cell as
    # None, so "operating profit" looked blank and no cell reference existed.
    wb = load_workbook(path, read_only=True, data_only=True)
    wb_formula = load_workbook(path, read_only=True, data_only=False)
    blocks: list[str] = []
    try:
        if len(wb.worksheets) > settings.max_xlsx_sheets:
            raise DocumentRejected(
                "xlsx_sheets",
                f"Workbook has {len(wb.worksheets)} sheets; the limit is {settings.max_xlsx_sheets}",
            )
        total_cells = 0
        for index, sheet in enumerate(wb.worksheets):
            formula_sheet = (
                wb_formula.worksheets[index]
                if index < len(wb_formula.worksheets)
                else None
            )
            blocks.append(f"## Sheet: {sheet.title}")
            value_rows = list(sheet.iter_rows())
            formula_rows = list(formula_sheet.iter_rows()) if formula_sheet else []
            from app.services.formula import evaluate_sheet

            formulas = {
                cell.coordinate: str(cell.value)
                for row in formula_rows
                for cell in row
                if isinstance(cell.value, str) and cell.value.startswith("=")
            }
            cached = {
                cell.coordinate: cell.value
                for row in value_rows
                for cell in row
                if cell.value is not None
            }
            evaluation = evaluate_sheet(formulas, cached) if formulas else None
            if len(value_rows) > settings.max_xlsx_rows_per_sheet:
                raise DocumentRejected(
                    "xlsx_rows",
                    f"Sheet '{sheet.title}' exceeds {settings.max_xlsx_rows_per_sheet} rows",
                )
            rows: list[list[str]] = []
            for row_no, row in enumerate(value_rows, start=1):
                formula_row = formula_rows[row_no - 1] if row_no - 1 < len(formula_rows) else ()
                cells: list[str] = [str(row_no)]
                for col_no, cell in enumerate(row, start=1):
                    total_cells += 1
                    if total_cells > settings.max_xlsx_cells:
                        raise DocumentRejected(
                            "xlsx_cells",
                            f"Workbook exceeds {settings.max_xlsx_cells} cells",
                        )
                    formula_cell = (
                        formula_row[col_no - 1]
                        if col_no - 1 < len(formula_row)
                        else None
                    )
                    formula_value = getattr(formula_cell, "value", None)
                    # Read-only workbooks hand back EmptyCell for blank cells,
                    # which has no coordinate; derive the reference instead.
                    coordinate = f"{get_column_letter(col_no)}{row_no}"
                    computed = None
                    unsupported = ""
                    if evaluation is not None and cell.value is None:
                        if coordinate in evaluation.values:
                            computed = evaluation.values[coordinate]
                        elif coordinate in evaluation.unsupported:
                            unsupported = f"unsupported: {evaluation.unsupported[coordinate]}"
                    display = _cell_display(
                        cell.value,
                        formula_value,
                        computed,
                        unsupported,
                    )
                    if display:
                        cells.append(f"{cell.coordinate} {display}")
                    else:
                        cells.append("")
                rows.append(cells)

            width = max((len(r) for r in rows), default=1)
            header = ["Row"] + [get_column_letter(i) for i in range(1, width)]
            padded = [r + [""] * (width - len(r)) for r in rows]
            # Split very tall spreadsheets into 50-row table chunks so chunks stay bounded.
            non_empty = [r for r in padded if any(c.strip() for c in r[1:])]
            if not non_empty:
                continue
            for start in range(0, len(non_empty), 50):
                table_md = _markdown_table([header, *non_empty[start:start + 50]])
                if table_md:
                    blocks.append(table_md)
    finally:
        wb.close()
        wb_formula.close()
    return virtual_pages("\n\n".join(blocks))


def _find_soffice() -> str | None:
    found = shutil.which("soffice") or shutil.which("libreoffice")
    if found:
        return found
    mac_app = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
    return str(mac_app) if mac_app.exists() else None


_SOFFICE_SEMAPHORE = threading.BoundedSemaphore(2)


def _run_soffice(
    soffice: str,
    profile_dir: str,
    tmp_dir: str,
    convert_spec: str,
    target_ext: str,
    path: str,
    *,
    timeout: float = 120,
) -> str | None:
    argv = [
        soffice,
        f"-env:UserInstallation=file://{profile_dir}",
        "--headless",
        "--norestore",
        "--nolockcheck",
        "--nodefault",
        "--convert-to",
        convert_spec,
        "--outdir",
        tmp_dir,
        path,
    ]
    with _SOFFICE_SEMAPHORE:
        # Own session: LibreOffice forks soffice.bin, and killing only the
        # launcher leaves the real converter running. killpg() takes both.
        proc = subprocess.Popen(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        try:
            proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_process_group(proc)
            with suppress(Exception):
                proc.communicate(timeout=10)
            logger.warning("soffice_timeout killed pid=%s", proc.pid)
            return None
        except Exception:
            _kill_process_group(proc)
            return None
    if proc.returncode != 0:
        return None
    produced = list(Path(tmp_dir).glob(f"*.{target_ext}"))
    return str(produced[0]) if produced else None


def _kill_group_pid(pid: int) -> None:
    """SIGTERM then SIGKILL an entire process group, descendants included."""
    try:
        pgid = os.getpgid(pid)
    except ProcessLookupError:
        return
    for sig in (signal.SIGTERM, signal.SIGKILL):
        members = _group_members(pgid)
        if not members:
            return
        # BSD/macOS refuses killpg() across sessions, so signal each member by
        # pid (allowed for our own children and grandchildren) and fall back to
        # the group call where it is permitted.
        for member in members:
            if member in (os.getpid(), pid) and sig == signal.SIGTERM:
                continue
            try:
                os.kill(member, sig)
            except ProcessLookupError:
                continue
        with suppress(ProcessLookupError, PermissionError):
            os.killpg(pgid, sig)
        for _ in range(20):
            if not _group_members(pgid):
                return
            time.sleep(0.1)


def _group_members(pgid: int) -> list[int]:
    try:
        out = subprocess.run(
            ["ps", "-A", "-o", "pid=", "-o", "pgid="],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
    except Exception:
        return []
    members: list[int] = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].isdigit() and int(parts[1]) == pgid:
            members.append(int(parts[0]))
    return members


def _kill_process_group(proc: subprocess.Popen) -> None:
    """Terminate the converter and every descendant it spawned."""
    _kill_group_pid(proc.pid)
    with suppress(Exception):
        proc.wait(timeout=1)


def _convert_with_soffice(path: str, target_ext: str) -> str | None:
    soffice = _find_soffice()
    if not soffice:
        return None
    tmp_dir = tempfile.mkdtemp(prefix="recto-conv-")
    profile_dir = tempfile.mkdtemp(prefix="recto-lo-prof-")
    try:
        specs = [target_ext]
        if target_ext == "pdf" and Path(path).suffix.lower() in {".ppt", ".pptx", ".odp"}:
            # Keep hidden slides aligned 1:1 with python-pptx page numbers.
            specs.insert(
                0,
                'pdf:impress_pdf_Export:{"ExportHiddenSlides":{"type":"boolean","value":"true"}}',
            )
        for spec in specs:
            produced = _run_soffice(soffice, profile_dir, tmp_dir, spec, target_ext, path)
            if produced:
                return produced
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None
    finally:
        shutil.rmtree(profile_dir, ignore_errors=True)


def _ole2_word_text(path: str) -> str:
    import olefile

    with olefile.OleFileIO(path) as ole:
        wd = ole.openstream("WordDocument").read()
        if len(wd) < 0x01AA:
            return ""
        flags = struct.unpack_from("<H", wd, 0x000A)[0]
        tbl_name = "1Table" if (flags >> 9) & 1 else "0Table"
        if not ole.exists(tbl_name):
            runs = re.findall(rb"[ -~\r\n\t]{6,}", wd)
            return "\n".join(r.decode("latin-1", errors="ignore").strip() for r in runs)
        tbl = ole.openstream(tbl_name).read()
        fc_clx, lcb_clx = struct.unpack_from("<II", wd, 0x01A2)
        if fc_clx + lcb_clx <= len(tbl) and lcb_clx > 0:
            clx = tbl[fc_clx:fc_clx + lcb_clx]
            pos = 0
            while pos < len(clx) and clx[pos] == 0x01:
                if pos + 3 > len(clx):
                    break
                cb = struct.unpack_from("<H", clx, pos + 1)[0]
                pos += 3 + cb
            if pos + 5 <= len(clx) and clx[pos] == 0x02:
                lcb = struct.unpack_from("<I", clx, pos + 1)[0]
                pcdt = clx[pos + 5:pos + 5 + lcb]
                n = (len(pcdt) - 4) // 12
                if n > 0:
                    cps = struct.unpack_from(f"<{n + 1}I", pcdt, 0)
                    pcd_offset = (n + 1) * 4
                    parts: list[str] = []
                    for i in range(n):
                        char_count = cps[i + 1] - cps[i]
                        if char_count <= 0:
                            continue
                        fc = struct.unpack_from("<I", pcdt, pcd_offset + i * 8 + 2)[0]
                        compressed = bool(fc & 0x40000000)
                        byte_off = (fc & ~0x40000000) // 2 if compressed else fc
                        byte_len = char_count if compressed else char_count * 2
                        chunk = wd[byte_off:byte_off + byte_len]
                        encoding = "cp1252" if compressed else "utf-16-le"
                        parts.append(chunk.decode(encoding, errors="replace"))
                    raw = "".join(parts)
                    raw = raw.replace("\r\n", "\n").replace("\r", "\n").replace("\x07", " | ")
                    raw = re.sub(r"[\x00-\x08\x0b-\x1f]", "", raw)
                    if raw.strip():
                        return raw
        runs = re.findall(rb"[ -~\r\n\t]{6,}", wd)
        return "\n".join(r.decode("latin-1", errors="ignore").strip() for r in runs)


def parse_doc(path: str) -> list[PageText]:
    converted = _convert_with_soffice(path, "docx")
    if converted:
        try:
            return parse_docx(converted)
        finally:
            shutil.rmtree(Path(converted).parent, ignore_errors=True)

    if Path("/usr/bin/textutil").exists():
        res = subprocess.run(
            ["/usr/bin/textutil", "-convert", "txt", "-stdout", path],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        if res.returncode == 0 and "\x00" not in res.stdout and res.stdout.strip():
            return virtual_pages(structure_text(res.stdout))

    antiword = shutil.which("antiword")
    if antiword:
        res = subprocess.run(
            [antiword, path], capture_output=True, text=True, timeout=60, check=False
        )
        if res.returncode == 0 and "\x00" not in res.stdout and res.stdout.strip():
            return virtual_pages(structure_text(res.stdout))

    return virtual_pages(structure_text(_ole2_word_text(path)))


def _walk_ppt_records(data: bytes, start: int, end: int, slides: list[list[str]], active: int | None) -> int | None:
    pos = start
    while pos + 8 <= end:
        rec_ver_inst, rec_type, rec_len = struct.unpack_from("<HHI", data, pos)
        body_start = pos + 8
        body_end = min(body_start + rec_len, end)
        is_container = (rec_ver_inst & 0x0F) == 0x0F
        if rec_type == 0x03EE:  # Slide container
            slides.append([])
            slide_idx = len(slides) - 1
            _walk_ppt_records(data, body_start, body_end, slides, slide_idx)
        elif rec_type == 0x0FA0:  # TextCharsAtom (UTF-16LE)
            text = data[body_start:body_end].decode("utf-16-le", errors="replace")
            text = text.replace("\r", "\n").replace("\x0b", "\n").strip()
            if text:
                if active is None:
                    slides.append([])
                    active = len(slides) - 1
                slides[active].append(text)
        elif rec_type == 0x0FA8:  # TextBytesAtom (cp1252)
            text = data[body_start:body_end].decode("cp1252", errors="replace")
            text = text.replace("\r", "\n").replace("\x0b", "\n").strip()
            if text:
                if active is None:
                    slides.append([])
                    active = len(slides) - 1
                slides[active].append(text)
        elif is_container:
            active = _walk_ppt_records(data, body_start, body_end, slides, active)
        pos = body_start + rec_len
    return active


def parse_ppt(path: str) -> list[PageText]:
    converted = _convert_with_soffice(path, "pptx")
    if converted:
        try:
            return parse_pptx(converted)
        finally:
            shutil.rmtree(Path(converted).parent, ignore_errors=True)

    import olefile

    slides: list[list[str]] = []
    with olefile.OleFileIO(path) as ole:
        if ole.exists("PowerPoint Document"):
            raw = ole.openstream("PowerPoint Document").read()
            _walk_ppt_records(raw, 0, len(raw), slides, None)

    pages = [
        PageText(page_no=idx, text=f"## Slide {idx}\n\n" + "\n\n".join(texts))
        for idx, texts in enumerate((s for s in slides if s), start=1)
    ]
    return pages or [PageText(page_no=1, text="")]


def parse_markdown(path: str) -> list[PageText]:
    raw = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    # Ensure ATX headings stand as separate blocks so chunk_pages tracks section titles.
    normalized = re.sub(r"(?m)^(#{1,6}\s+.+)$", r"\n\1\n", raw)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized).strip()
    return virtual_pages(normalized)


def parse_delimited(path: str, delimiter: str = ",") -> list[PageText]:
    raw = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    rows = list(csv.reader(io.StringIO(raw), delimiter=delimiter))
    if not rows:
        return [PageText(page_no=1, text="")]
    header, body = rows[0], rows[1:]
    if not body:
        return virtual_pages(_markdown_table([header]))
    blocks = [
        _markdown_table([header, *body[start:start + 50]])
        for start in range(0, len(body), 50)
    ]
    return virtual_pages("\n\n".join(b for b in blocks if b))


def parse_json_doc(path: str, *, is_lines: bool = False) -> list[PageText]:
    raw = Path(path).read_text(encoding="utf-8-sig", errors="replace").strip()
    if not raw:
        return [PageText(page_no=1, text="")]
    if is_lines:
        blocks = []
        for idx, line in enumerate(raw.splitlines(), start=1):
            line = line.strip()
            if not line:
                continue
            try:
                formatted = json.dumps(json.loads(line), indent=2, ensure_ascii=False)
            except Exception:
                formatted = line
            blocks.append(f"## Record {idx}\n\n{formatted}")
        return virtual_pages("\n\n".join(blocks))
    try:
        obj = json.loads(raw)
        formatted = json.dumps(obj, indent=2, ensure_ascii=False)
        if isinstance(obj, list) and len(obj) > 10 and len(formatted) > 2500:
            blocks = [
                f"## Records {start + 1}-{min(start + 10, len(obj))}\n\n"
                + json.dumps(obj[start:start + 10], indent=2, ensure_ascii=False)
                for start in range(0, len(obj), 10)
            ]
            return virtual_pages("\n\n".join(blocks))
        if isinstance(obj, dict) and len(obj) > 1 and len(formatted) > 2500:
            blocks = [
                f"## {key}\n\n{json.dumps(val, indent=2, ensure_ascii=False)}"
                for key, val in obj.items()
            ]
            return virtual_pages("\n\n".join(blocks))
    except Exception:
        formatted = raw
    return virtual_pages(formatted)


class _HTMLBlockParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = 0
        self._blocks: list[str] = []
        self._buf: list[str] = []
        self._in_heading = False
        self._in_pre = False
        self._in_table = False
        self._rows: list[list[str]] = []
        self._row: list[str] = []
        self._cell: list[str] = []
        self._in_cell = False

    def _flush_buf(self) -> None:
        raw_text = "".join(self._buf)
        self._buf.clear()
        if not raw_text.strip():
            return
        if self._in_pre and not self._in_heading:
            for part in re.split(r"\n\s*\n", raw_text.replace("\r\n", "\n")):
                lines = [ln.rstrip() for ln in part.splitlines() if ln.strip()]
                if lines:
                    self._blocks.append("\n".join(lines))
            return
        text = re.sub(r"\s+", " ", raw_text).strip()
        if not text:
            return
        self._blocks.append(f"## {text}" if self._in_heading else text)

    def handle_starttag(self, tag: str, attrs) -> None:
        t = tag.lower()
        if t in {"script", "style", "noscript", "svg"}:
            self._skip += 1
            return
        if self._skip:
            return
        if t in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._flush_buf()
            self._in_heading = True
        elif t == "pre":
            self._flush_buf()
            self._in_pre = True
        elif t == "table":
            self._flush_buf()
            self._in_table = True
            self._rows = []
        elif t == "tr" and self._in_table:
            self._row = []
        elif t in {"th", "td"} and self._in_table:
            self._in_cell = True
            self._cell = []
        elif t in {"p", "div", "section", "article", "li"}:
            self._flush_buf()
            if t == "li":
                self._buf.append("- ")
        elif t == "br":
            self._buf.append("\n")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in {"script", "style", "noscript", "svg"}:
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if t in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._flush_buf()
            self._in_heading = False
        elif t == "pre":
            self._flush_buf()
            self._in_pre = False
        elif t in {"th", "td"} and self._in_table and self._in_cell:
            self._row.append("".join(self._cell).strip())
            self._in_cell = False
        elif t == "tr" and self._in_table:
            if self._row:
                self._rows.append(self._row)
        elif t == "table" and self._in_table:
            self._in_table = False
            md = _markdown_table(self._rows)
            if md:
                self._blocks.append(md)
        elif t in {"p", "div", "section", "article", "li"}:
            self._flush_buf()

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._in_cell:
            self._cell.append(data)
        else:
            self._buf.append(data)

    def blocks(self) -> list[str]:
        self._flush_buf()
        return self._blocks


def parse_html(path: str) -> list[PageText]:
    raw = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    parser = _HTMLBlockParser()
    parser.feed(raw)
    parser.close()
    return virtual_pages("\n\n".join(parser.blocks()))


_RTF_SKIP = {"fonttbl", "colortbl", "stylesheet", "info", "pict", "object", "header", "footer"}
_RTF_TOKEN = re.compile(
    r"\\([a-z]+)(-?\d+)? ?|\\'([0-9a-fA-F]{2})|\\([{}\\])|([{}])|([^\\{}]+)"
)


def parse_rtf(path: str) -> list[PageText]:
    raw = Path(path).read_text(encoding="latin-1", errors="replace")
    out: list[str] = []
    stack: list[bool] = []
    skip = False
    uc_skip = 0
    for match in _RTF_TOKEN.finditer(raw):
        word, param, hex_byte, esc, brace, text = match.groups()
        if brace == "{":
            stack.append(skip)
        elif brace == "}":
            skip = stack.pop() if stack else False
        elif esc:
            if not skip:
                out.append(esc)
        elif hex_byte:
            if not skip:
                if uc_skip > 0:
                    uc_skip -= 1
                else:
                    out.append(bytes.fromhex(hex_byte).decode("cp1252", errors="replace"))
        elif word:
            if word in _RTF_SKIP:
                skip = True
            elif skip:
                continue
            elif word in {"par", "line"}:
                out.append("\n")
            elif word == "tab":
                out.append("\t")
            elif word == "u" and param is not None:
                code = int(param)
                if code < 0:
                    code += 65536
                out.append(chr(code))
                uc_skip = 1
        elif text and not skip:
            clean = text.replace("\r", "").replace("\n", "")
            if uc_skip > 0 and clean:
                clean = clean[uc_skip:]
                uc_skip = 0
            out.append(clean)
    return virtual_pages(structure_text("".join(out)))


def parse_txt(path: str) -> list[PageText]:
    text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    return virtual_pages(structure_text(text))
