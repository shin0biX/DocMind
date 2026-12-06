from __future__ import annotations

import base64
import io
import os
import re
import shutil
import tempfile
from contextlib import suppress
from pathlib import Path
from typing import Any

from app.services.font_cleanup import extract_pptx_paragraph_text, extract_pptx_text_frame
from app.services.parsers import _convert_with_soffice

PPTX_MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
PPT_MIME = "application/vnd.ms-powerpoint"

_SAFE_IMAGE_EXTS = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
    "gif": "image/gif",
}


def _rgb_to_hex(color_obj: Any) -> str | None:
    try:
        rgb = getattr(color_obj, "rgb", None)
        if rgb is not None:
            return f"#{rgb}"
    except Exception:
        pass
    return None


def _shape_bg_hex(shape: Any) -> str | None:
    try:
        fill = getattr(shape, "fill", None)
        if fill is not None and getattr(fill, "type", None) == 1:
            return _rgb_to_hex(fill.fore_color)
    except Exception:
        pass
    return None


def _slide_bg_hex(slide: Any) -> str | None:
    try:
        bg = slide.background
        if bg is not None and bg.fill is not None and getattr(bg.fill, "type", None) == 1:
            return _rgb_to_hex(bg.fill.fore_color)
    except Exception:
        pass
    return None


def _encode_image_blob(blob: bytes, ext: str) -> str | None:
    if not blob or len(blob) > 3 * 1024 * 1024:
        return None
    ext_lower = ext.lower().lstrip(".")
    if ext_lower in _SAFE_IMAGE_EXTS:
        mime = _SAFE_IMAGE_EXTS[ext_lower]
        return f"data:{mime};base64,{base64.b64encode(blob).decode('ascii')}"
    # Convert other raster formats (BMP, TIFF) to PNG if Pillow supports them.
    try:
        from PIL import Image

        with Image.open(io.BytesIO(blob)) as im:
            buf = io.BytesIO()
            im.convert("RGBA").save(buf, format="PNG")
            out = buf.getvalue()
            if len(out) <= 3 * 1024 * 1024:
                return f"data:image/png;base64,{base64.b64encode(out).decode('ascii')}"
    except Exception:
        return None
    return None


def _clamp_box(x: float, y: float, w: float, h: float) -> tuple[float, float, float, float]:
    nx = max(0.0, min(0.95, x))
    ny = max(0.0, min(0.95, y))
    nw = max(0.04, min(1.0 - nx, w))
    nh = max(0.04, min(1.0 - ny, h))
    return round(nx, 4), round(ny, 4), round(nw, 4), round(nh, 4)


def _extract_paragraphs(text_frame: Any, is_title: bool) -> list[dict[str, Any]]:
    paras: list[dict[str, Any]] = []
    for para in text_frame.paragraphs:
        text = extract_pptx_paragraph_text(para)
        if not text:
            continue
        font_pt: float | None = None
        bold = is_title
        color: str | None = None
        align = "left"
        try:
            if para.alignment is not None:
                name = str(para.alignment).lower()
                if "center" in name:
                    align = "center"
                elif "right" in name:
                    align = "right"
        except Exception:
            pass
        try:
            if para.font and para.font.size:
                font_pt = round(float(para.font.size.pt), 1)
            if para.font and para.font.bold is not None:
                bold = bool(para.font.bold)
            if para.font and para.font.color:
                color = _rgb_to_hex(para.font.color)
            if not font_pt and para.runs:
                for r in para.runs:
                    if r.font.size:
                        font_pt = round(float(r.font.size.pt), 1)
                        break
                    if r.font.bold is not None:
                        bold = bool(r.font.bold)
                    if not color and r.font.color:
                        color = _rgb_to_hex(r.font.color)
        except Exception:
            pass
        paras.append({
            "text": text,
            "level": int(getattr(para, "level", 0) or 0),
            "bold": bold,
            "font_pt": font_pt,
            "color": color,
            "align": align,
        })
    return paras


def _collect_pptx_shapes(
    shapes: Any,
    slide_w: float,
    slide_h: float,
    title_shape: Any,
    elements: list[dict[str, Any]],
) -> None:
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    for shape in shapes:
        if getattr(shape, "shape_type", None) == MSO_SHAPE_TYPE.GROUP and hasattr(shape, "shapes"):
            _collect_pptx_shapes(shape.shapes, slide_w, slide_h, title_shape, elements)
            continue

        left = float(getattr(shape, "left", 0) or 0)
        top = float(getattr(shape, "top", 0) or 0)
        width = float(getattr(shape, "width", 0) or 0)
        height = float(getattr(shape, "height", 0) or 0)
        x, y, w, h = _clamp_box(left / slide_w, top / slide_h, width / slide_w, height / slide_h)

        if getattr(shape, "shape_type", None) == MSO_SHAPE_TYPE.PICTURE:
            try:
                img = shape.image
                uri = _encode_image_blob(img.blob, img.ext)
                if uri:
                    elements.append({
                        "kind": "image",
                        "x": x,
                        "y": y,
                        "w": w,
                        "h": h,
                        "data_uri": uri,
                    })
                    continue
            except Exception:
                pass

        if getattr(shape, "has_table", False):
            rows = [
                [extract_pptx_text_frame(cell.text_frame, single_line=True) for cell in row.cells]
                for row in shape.table.rows
            ]
            if any(any(c for c in r) for r in rows):
                elements.append({
                    "kind": "table",
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "rows": rows,
                })
            continue

        if getattr(shape, "has_text_frame", False):
            title_id = getattr(title_shape, "shape_id", None)
            is_title = title_id is not None and getattr(shape, "shape_id", None) == title_id
            paras = _extract_paragraphs(shape.text_frame, is_title)
            if paras:
                elements.append({
                    "kind": "text",
                    "role": "title" if is_title else "body",
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "bg_color": _shape_bg_hex(shape),
                    "paragraphs": paras,
                })


def _slides_from_pptx_bytes(data: bytes) -> dict[str, Any]:
    from pptx import Presentation

    prs = Presentation(io.BytesIO(data))
    slide_w = float(prs.slide_width or 9144000)
    slide_h = float(prs.slide_height or 5143500)
    aspect_ratio = round(slide_w / max(slide_h, 1.0), 4)
    slides_out: list[dict[str, Any]] = []

    for idx, slide in enumerate(prs.slides, start=1):
        title_shape = getattr(slide.shapes, "title", None)
        title_text = (
            extract_pptx_text_frame(title_shape.text_frame, single_line=True)
            if title_shape is not None and getattr(title_shape, "has_text_frame", False)
            else ""
        )
        elements: list[dict[str, Any]] = []
        _collect_pptx_shapes(slide.shapes, slide_w, slide_h, title_shape, elements)
        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = extract_pptx_text_frame(slide.notes_slide.notes_text_frame)
        slides_out.append({
            "slide_no": idx,
            "bg_color": _slide_bg_hex(slide) or "#FFFFFF",
            "title": title_text or f"Slide {idx}",
            "notes": notes,
            "elements": elements,
        })

    return {
        "aspect_ratio": aspect_ratio,
        "source": "pptx",
        "slides": slides_out,
    }


def _slides_from_pages(pages: list[Any], source: str = "ppt") -> dict[str, Any]:
    """Build 16:9 structured slide elements cleanly from parsed slide text pages."""
    slides_out: list[dict[str, Any]] = []
    for idx, page in enumerate(pages, start=1):
        raw = getattr(page, "text", "") or ""
        blocks = [b.strip() for b in raw.split("\n\n") if b.strip()]
        title = f"Slide {idx}"
        notes = ""
        elements: list[dict[str, Any]] = []
        body_blocks: list[str] = []

        for b_idx, block in enumerate(blocks):
            if b_idx == 0 and block.startswith("## "):
                heading = block.lstrip("#").strip()
                heading = re.sub(r"^Slide\s+\d+\s*:?\s*", "", heading, flags=re.IGNORECASE).strip()
                if heading:
                    title = heading
                continue
            if block.startswith("Notes:"):
                notes = block.removeprefix("Notes:").strip()
                continue
            body_blocks.append(block)

        elements.append({
            "kind": "text",
            "role": "title",
            "x": 0.06,
            "y": 0.07,
            "w": 0.88,
            "h": 0.14,
            "bg_color": None,
            "paragraphs": [{"text": title, "level": 0, "bold": True, "font_pt": 26, "color": "#0F172A", "align": "left"}],
        })

        cursor_y = 0.25
        for block in body_blocks:
            lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
            if lines and lines[0].startswith("|") and len(lines) >= 2 and "---" in lines[1]:
                rows = []
                for row_i, ln in enumerate(lines):
                    if row_i == 1 and re.match(r"^\|?[\s:|-]+\|?$", ln):
                        continue
                    rows.append([c.strip() for c in ln.strip("|").split("|")])
                h = min(0.65, max(0.18, 0.08 + 0.06 * len(rows)))
                if cursor_y < 0.88:
                    elements.append({
                        "kind": "table",
                        "x": 0.06,
                        "y": round(cursor_y, 3),
                        "w": 0.88,
                        "h": round(min(h, 0.94 - cursor_y), 3),
                        "rows": rows,
                    })
                    cursor_y += h + 0.04
            else:
                paras = [
                    {
                        "text": re.sub(r"^[-*•]\s+", "", ln),
                        "level": 1 if re.match(r"^[-*•]\s+", ln) else 0,
                        "bold": False,
                        "font_pt": 15,
                        "color": "#1E293B",
                        "align": "left",
                    }
                    for ln in lines
                ]
                h = min(0.62, max(0.12, 0.06 * len(paras) + 0.04))
                if cursor_y < 0.90:
                    elements.append({
                        "kind": "text",
                        "role": "body",
                        "x": 0.06,
                        "y": round(cursor_y, 3),
                        "w": 0.88,
                        "h": round(min(h, 0.95 - cursor_y), 3),
                        "bg_color": None,
                        "paragraphs": paras,
                    })
                    cursor_y += h + 0.03

        slides_out.append({
            "slide_no": getattr(page, "page_no", idx),
            "bg_color": "#FFFFFF",
            "title": title,
            "notes": notes,
            "elements": elements,
        })

    return {
        "aspect_ratio": 1.7778,
        "source": source,
        "slides": slides_out,
    }


def extract_slide_deck(data: bytes, mime_type: str, pages: list[Any]) -> dict[str, Any]:
    """Return positioned visual slide elements for PPTX/PPT presentations."""
    if mime_type == PPTX_MIME:
        try:
            return _slides_from_pptx_bytes(data)
        except Exception:
            return _slides_from_pages(pages, source="pptx")

    if mime_type == PPT_MIME:
        fd, src_path = tempfile.mkstemp(prefix="recto-ppt-", suffix=".ppt")
        os.close(fd)
        try:
            Path(src_path).write_bytes(data)
            converted = _convert_with_soffice(src_path, "pptx")
            if converted:
                try:
                    return _slides_from_pptx_bytes(Path(converted).read_bytes())
                finally:
                    shutil.rmtree(Path(converted).parent, ignore_errors=True)
        except Exception:
            pass
        finally:
            Path(src_path).unlink(missing_ok=True)
        return _slides_from_pages(pages, source="ppt")

    return _slides_from_pages(pages, source="slides")


async def convert_office_to_pdf_async(
    data: bytes,
    suffix: str,
    *,
    timeout: float,
    soffice_path: str | None = None,
) -> bytes | None:
    """Convert in a cancellable process group, not a thread.

    ``asyncio.wait_for`` cancels the awaiting coroutine, but a thread running
    ``subprocess.run`` keeps the converter alive. Here the process starts in its
    own session: on timeout (or caller cancellation) the whole group is killed,
    so soffice.bin and its children die with the request.
    """
    import asyncio

    from app.services.parsers import _find_soffice, _kill_group_pid

    soffice = soffice_path or _find_soffice()
    if not soffice:
        return None
    work_dir = tempfile.mkdtemp(prefix="recto-prev-")
    profile_dir = tempfile.mkdtemp(prefix="recto-lo-prof-")
    src_path = Path(work_dir) / f"input{suffix or '.pptx'}"
    out_dir = Path(work_dir) / "out"
    out_dir.mkdir()
    proc = None
    try:
        src_path.write_bytes(data)
        spec = "pdf"
        if Path(suffix or "").suffix.lower() in {".ppt", ".pptx", ".odp"}:
            spec = 'pdf:impress_pdf_Export:{"ExportHiddenSlides":{"type":"boolean","value":"true"}}'
        proc = await asyncio.create_subprocess_exec(
            soffice,
            f"-env:UserInstallation=file://{profile_dir}",
            "--headless",
            "--norestore",
            "--nolockcheck",
            "--nodefault",
            "--convert-to",
            spec,
            "--outdir",
            str(out_dir),
            str(src_path),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,
        )
        try:
            await asyncio.wait_for(proc.communicate(), timeout)
        except (TimeoutError, asyncio.CancelledError):
            await asyncio.to_thread(_kill_group_pid, proc.pid)
            with suppress(Exception):
                await asyncio.wait_for(proc.communicate(), 10)
            return None
        if proc.returncode != 0:
            return None
        produced = sorted(out_dir.glob("*.pdf"))
        return produced[0].read_bytes() if produced else None
    except Exception:
        if proc is not None:
            await asyncio.to_thread(_kill_group_pid, proc.pid)
        return None
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)
        shutil.rmtree(profile_dir, ignore_errors=True)


def convert_office_to_pdf(data: bytes, suffix: str) -> bytes | None:
    """Convert a presentation or office file to PDF when LibreOffice is installed."""
    fd, src_path = tempfile.mkstemp(prefix="recto-prev-", suffix=suffix or ".pptx")
    os.close(fd)
    try:
        Path(src_path).write_bytes(data)
        pdf_path = _convert_with_soffice(src_path, "pdf")
        if not pdf_path:
            return None
        try:
            return Path(pdf_path).read_bytes()
        finally:
            shutil.rmtree(Path(pdf_path).parent, ignore_errors=True)
    finally:
        Path(src_path).unlink(missing_ok=True)
