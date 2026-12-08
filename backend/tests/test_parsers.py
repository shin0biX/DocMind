from __future__ import annotations

import io
import struct

import pytest
from app.services.chunking import chunk_pages
from app.services.ingest import parse_document, validate_upload, vision_ocr_image


def _make_ole2(stream_name: str, payload: bytes) -> bytes:
    """Build a minimal valid OLE2 Compound Binary File with a single stream >= 4096 bytes."""
    sector_size = 512
    # Pad payload to >= 4096 bytes so it uses regular FAT sectors (not MiniFAT).
    stream_data = payload + b"\x00" * max(4096 - len(payload), 0)
    stream_sectors = (len(stream_data) + sector_size - 1) // sector_size
    stream_data = stream_data.ljust(stream_sectors * sector_size, b"\x00")

    # Layout: Header (512B) | Sec 0: FAT | Sec 1: Directory | Sec 2..: Stream
    header = bytearray(512)
    header[0:8] = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
    struct.pack_into("<HH", header, 0x18, 0x003E, 0x0003)  # minor, major v3
    struct.pack_into("<H", header, 0x1C, 0xFFFE)  # little-endian
    struct.pack_into("<HH", header, 0x1E, 9, 6)  # 512B sector, 64B mini sector
    struct.pack_into("<I", header, 0x2C, 1)  # 1 FAT sector
    struct.pack_into("<I", header, 0x30, 1)  # First dir sector = 1
    struct.pack_into("<I", header, 0x38, 4096)  # MiniStreamCutoff
    struct.pack_into("<II", header, 0x3C, 0xFFFFFFFE, 0)  # no miniFAT
    struct.pack_into("<II", header, 0x44, 0xFFFFFFFE, 0)  # no DIFAT
    for i in range(109):
        struct.pack_into("<I", header, 0x4C + i * 4, 0 if i == 0 else 0xFFFFFFFF)

    fat = bytearray(512)
    struct.pack_into("<I", fat, 0, 0xFFFFFFFD)  # FAT sector itself
    struct.pack_into("<I", fat, 4, 0xFFFFFFFE)  # Dir sector
    for s in range(stream_sectors):
        nxt = (2 + s + 1) if s + 1 < stream_sectors else 0xFFFFFFFE
        struct.pack_into("<I", fat, (2 + s) * 4, nxt)
    for s in range(2 + stream_sectors, 128):
        struct.pack_into("<I", fat, s * 4, 0xFFFFFFFF)

    directory = bytearray(512)
    # Entry 0: Root Entry
    root_name = "Root Entry".encode("utf-16-le") + b"\x00\x00"
    directory[0:len(root_name)] = root_name
    struct.pack_into("<H", directory, 0x40, len(root_name))
    directory[0x42] = 5  # Root Storage
    directory[0x43] = 1  # black
    struct.pack_into("<III", directory, 0x44, 0xFFFFFFFF, 0xFFFFFFFF, 1)  # child = 1
    struct.pack_into("<II", directory, 0x74, 0xFFFFFFFE, 0)

    # Entry 1: Target stream
    e1 = 128
    sname = stream_name.encode("utf-16-le") + b"\x00\x00"
    directory[e1:e1 + len(sname)] = sname
    struct.pack_into("<H", directory, e1 + 0x40, len(sname))
    directory[e1 + 0x42] = 2  # Stream
    directory[e1 + 0x43] = 1
    struct.pack_into("<III", directory, e1 + 0x44, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<II", directory, e1 + 0x74, 2, len(stream_data))

    return bytes(header) + bytes(fat) + bytes(directory) + stream_data


def test_pptx_parsing_slides_tables_and_notes(tmp_path):
    from pptx import Presentation

    prs = Presentation()
    s1 = prs.slides.add_slide(prs.slide_layouts[1])
    s1.shapes.title.text = "Architecture Overview"
    s1.placeholders[1].text = "FastAPI backend with pgvector hybrid retrieval."
    s1.notes_slide.notes_text_frame.text = "Mention RRF + MMR."

    s2 = prs.slides.add_slide(prs.slide_layouts[5])
    s2.shapes.title.text = "Metrics"
    table = s2.shapes.add_table(2, 2, 100, 100, 400, 200).table
    table.cell(0, 0).text = "Metric"
    table.cell(0, 1).text = "Score"
    table.cell(1, 0).text = "Hit@5"
    table.cell(1, 1).text = "90.5%"

    path = tmp_path / "deck.pptx"
    prs.save(str(path))
    data = path.read_bytes()
    mime = validate_upload(data, "deck.pptx")
    assert mime.endswith("presentationml.presentation")

    pages = parse_document(str(path), mime)
    assert len(pages) == 2
    assert "Architecture Overview" in pages[0].text
    assert "Mention RRF + MMR." in pages[0].text
    assert "| Hit@5 | 90.5% |" in pages[1].text
    chunks = chunk_pages(pages)
    assert chunks[0].section_title == "Slide 1: Architecture Overview"

    # Visual Slide Deck extractor captures positioned text, tables, notes, and embedded images.
    import io

    from app.services.chunking import PageText
    from app.services.slides import PPT_MIME, extract_slide_deck
    from PIL import Image
    from pptx.util import Inches

    img_buf = io.BytesIO()
    Image.new("RGB", (60, 40), (30, 64, 175)).save(img_buf, format="PNG")
    img_buf.seek(0)
    s1.shapes.add_picture(img_buf, Inches(1), Inches(3), width=Inches(2))
    prs.save(str(path))
    deck = extract_slide_deck(path.read_bytes(), mime, pages)
    assert deck["source"] == "pptx"
    assert len(deck["slides"]) == 2
    assert deck["slides"][0]["notes"] == "Mention RRF + MMR."
    kinds_s1 = {el["kind"] for el in deck["slides"][0]["elements"]}
    assert {"text", "image"}.issubset(kinds_s1)
    assert any(el["kind"] == "table" for el in deck["slides"][1]["elements"])

    # Legacy .ppt falls back gracefully to 16:9 structured slide cards from extracted pages.
    legacy = extract_slide_deck(b"not-ole2", PPT_MIME, [PageText(page_no=1, text="## Slide 1: Roadmap\n\nLaunch Q1")])
    assert legacy["source"] == "ppt"
    assert legacy["slides"][0]["title"] == "Roadmap"


def test_find_soffice_and_isolated_user_profile(monkeypatch, tmp_path):
    from app.services import parsers

    calls: list[list[str]] = []

    def fake_popen(cmd, **kwargs):
        calls.append(cmd)

        class _Proc:
            returncode = 0

            def communicate(self, timeout=None):
                outdir = cmd[cmd.index("--outdir") + 1]
                out_file = parsers.Path(outdir) / "sample.pdf"
                out_file.write_bytes(b"%PDF-1.4\n%%EOF\n")
                return ("", "")

        return _Proc()

    monkeypatch.setattr(parsers.shutil, "which", lambda _name: None)
    fake_app = tmp_path / "soffice"
    fake_app.write_text("#!/bin/sh\n")
    orig_path = parsers.Path
    monkeypatch.setattr(
        parsers,
        "Path",
        lambda p: fake_app if p == "/Applications/LibreOffice.app/Contents/MacOS/soffice" else orig_path(p),
    )
    assert parsers._find_soffice() == str(fake_app)

    monkeypatch.setattr(parsers.subprocess, "Popen", fake_popen)
    pdf_path = parsers._convert_with_soffice(str(tmp_path / "sample.ppt"), "pdf")
    assert pdf_path is not None and pdf_path.endswith("sample.pdf")
    assert any(arg.startswith("-env:UserInstallation=file://") for arg in calls[0])
    assert "--norestore" in calls[0]
    assert "--nolockcheck" in calls[0]
    parsers.shutil.rmtree(parsers.Path(pdf_path).parent, ignore_errors=True)


def test_xlsx_parsing_creates_markdown_tables(tmp_path):
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Budget"
    ws.append(["Item", "Amount"])
    ws.append(["Server", 1200])
    path = tmp_path / "sheet.xlsx"
    wb.save(str(path))

    data = path.read_bytes()
    mime = validate_upload(data, "sheet.xlsx")
    assert mime.endswith("spreadsheetml.sheet")
    pages = parse_document(str(path), mime)
    assert "## Sheet: Budget" in pages[0].text
    # Cells keep their A1 references so a citation can point at the exact cell.
    assert "A2 Server" in pages[0].text
    assert "B2 1200" in pages[0].text


def test_markdown_csv_json_html_rtf_yaml_parsing(tmp_path):
    md = tmp_path / "guide.md"
    md.write_bytes(b"# Intro\nWelcome to Recto.\n\n## Setup\nRun make up.")
    md_mime = validate_upload(md.read_bytes(), "guide.md")
    assert md_mime == "text/markdown"
    md_pages = parse_document(str(md), md_mime)
    chunks = chunk_pages(md_pages)
    assert any(c.section_title == "Setup" for c in chunks)

    csv_file = tmp_path / "data.csv"
    csv_file.write_bytes(b"name,total\nACME,500\n")
    csv_mime = validate_upload(csv_file.read_bytes(), "data.csv")
    assert csv_mime == "text/csv"
    assert "| ACME | 500 |" in parse_document(str(csv_file), csv_mime)[0].text

    tsv_file = tmp_path / "data.tsv"
    tsv_file.write_bytes(b"col1\tcol2\nalpha\tbeta\n")
    tsv_mime = validate_upload(tsv_file.read_bytes(), "data.tsv")
    assert "| alpha | beta |" in parse_document(str(tsv_file), tsv_mime)[0].text

    js_file = tmp_path / "cfg.json"
    js_file.write_bytes(b'{"project": "Recto", "port": 8000}')
    js_mime = validate_upload(js_file.read_bytes(), "cfg.json")
    assert js_mime == "application/json"
    assert '"project": "Recto"' in parse_document(str(js_file), js_mime)[0].text

    jsonl_file = tmp_path / "items.jsonl"
    jsonl_file.write_bytes(b'{"q": "One"}\n{"q": "Two"}\n')
    jsonl_mime = validate_upload(jsonl_file.read_bytes(), "items.jsonl")
    assert "## Record 2" in parse_document(str(jsonl_file), jsonl_mime)[0].text

    html_file = tmp_path / "page.html"
    html_file.write_bytes(
        b"<html><head><style>body{}</style></head><body><h1>Title</h1><p>Hello world</p>"
        b"<table><tr><th>K</th><th>V</th></tr><tr><td>A</td><td>1</td></tr></table></body></html>"
    )
    html_mime = validate_upload(html_file.read_bytes(), "page.html")
    html_text = parse_document(str(html_file), html_mime)[0].text
    assert "## Title" in html_text
    assert "| A | 1 |" in html_text
    assert "body{}" not in html_text

    rtf_file = tmp_path / "memo.rtf"
    rtf_file.write_bytes(rb"{\rtf1\ansi{\fonttbl\f0 Arial;}\par Hello RTF World\par}")
    rtf_mime = validate_upload(rtf_file.read_bytes(), "memo.rtf")
    assert rtf_mime == "application/rtf"
    assert "Hello RTF World" in parse_document(str(rtf_file), rtf_mime)[0].text


def test_legacy_ppt_and_doc_ole2_parsing(tmp_path):
    # Minimal PowerPoint Document stream: Slide container (0x03EE) + TextCharsAtom (0x0FA0)
    slide_text = "Quarterly Review\rRevenue up 20%".encode("utf-16-le")
    atom = struct.pack("<HHI", 0x0000, 0x0FA0, len(slide_text)) + slide_text
    slide_container = struct.pack("<HHI", 0x000F, 0x03EE, len(atom)) + atom
    ppt_bytes = _make_ole2("PowerPoint Document", slide_container)
    ppt_path = tmp_path / "legacy.ppt"
    ppt_path.write_bytes(ppt_bytes)

    ppt_mime = validate_upload(ppt_bytes, "legacy.ppt")
    assert ppt_mime == "application/vnd.ms-powerpoint"
    ppt_pages = parse_document(str(ppt_path), ppt_mime)
    assert "Quarterly Review" in ppt_pages[0].text

    # Minimal WordDocument stream fallback
    doc_payload = bytearray(512)
    doc_payload[200:227] = b"Legacy Word Document Body!!"
    doc_bytes = _make_ole2("WordDocument", bytes(doc_payload))
    doc_path = tmp_path / "legacy.doc"
    doc_path.write_bytes(doc_bytes)
    doc_mime = validate_upload(doc_bytes, "legacy.doc")
    assert doc_mime == "application/msword"
    doc_pages = parse_document(str(doc_path), doc_mime)
    assert "Legacy Word Document Body" in doc_pages[0].text


@pytest.mark.asyncio
async def test_image_upload_and_vision_ocr(tmp_path, monkeypatch):
    from app.config import settings
    from PIL import Image

    img = Image.new("RGB", (200, 100), "white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    png_bytes = buf.getvalue()
    png_path = tmp_path / "scan.png"
    png_path.write_bytes(png_bytes)

    mime = validate_upload(png_bytes, "scan.png")
    assert mime == "image/png"

    monkeypatch.setattr(settings, "vision_ocr", True)
    monkeypatch.setattr(settings, "llm_provider", "fake")
    pages = await vision_ocr_image(str(png_path))
    assert pages[0].text == "FAKE OCR TEXT"
    assert pages[0].is_scanned is True


def test_spoofed_extensions_rejected(tmp_path):
    from docx import Document

    doc = Document()
    doc.add_paragraph("Real docx")
    docx_path = tmp_path / "real.docx"
    doc.save(str(docx_path))
    docx_bytes = docx_path.read_bytes()

    with pytest.raises(ValueError, match="Extension does not match content"):
        validate_upload(docx_bytes, "spoofed.pptx")

    with pytest.raises(ValueError, match="Unsupported file type"):
        validate_upload(b"plain text", "script.exe")

    with pytest.raises(ValueError, match="Unsupported file type"):
        validate_upload(b"{not valid json", "broken.json")


def test_pptx_group_shapes_control_chars_and_picture_detection(tmp_path):
    from PIL import Image
    from pptx import Presentation
    from pptx.util import Emu

    prs = Presentation()
    s1 = prs.slides.add_slide(prs.slide_layouts[5])
    s1.shapes.title.text = "Part One\x0bOverview"
    grp = s1.shapes.add_group_shape()
    tb = grp.shapes.add_textbox(Emu(100000), Emu(100000), Emu(2000000), Emu(500000))
    tb.text_frame.text = "Grouped\x0bDiagram Label"

    # Slide 2: large picture with no substantive text -> flagged as scanned for OCR.
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    img_path = tmp_path / "diagram.png"
    Image.new("RGB", (400, 300), "white").save(img_path)
    s2.shapes.add_picture(
        str(img_path),
        Emu(0),
        Emu(0),
        width=int(prs.slide_width * 0.8),
        height=int(prs.slide_height * 0.8),
    )

    pptx_path = tmp_path / "groups_and_images.pptx"
    prs.save(str(pptx_path))
    pages = parse_document(str(pptx_path), validate_upload(pptx_path.read_bytes(), pptx_path.name))
    assert len(pages) == 2
    assert "Part One Overview" in pages[0].text
    assert pages[0].text.count("Part One Overview") == 1  # No duplicate title block
    assert "\x0b" not in pages[0].text
    assert "Grouped\nDiagram Label" in pages[0].text
    assert pages[0].is_scanned is False
    assert pages[1].is_scanned is True


def test_kruti_dev_and_symbolic_font_cleanup_in_pptx_and_tsv(tmp_path):
    from app.services.font_cleanup import clean_tesseract_tsv, kruti_to_unicode
    from pptx import Presentation

    assert kruti_to_unicode("Ekkuo") == "मानव"
    assert kruti_to_unicode("eSa") == "मैं"
    assert kruti_to_unicode("“kjhj") == "शरीर"
    assert kruti_to_unicode("lgvfLrRo") == "सहअस्तित्व"
    assert kruti_to_unicode("vko';drk") == "आवश्यकता"

    prs = Presentation()
    s1 = prs.slides.add_slide(prs.slide_layouts[1])
    s1.shapes.title.text = "Legacy Hindi"
    p = s1.placeholders[1].text_frame.paragraphs[0]
    r1 = p.add_run()
    r1.text = "Self "
    r1.font.name = "Arial"
    r2 = p.add_run()
    r2.text = "eSa"
    r2.font.name = "Kruti Dev 010"
    r3 = p.add_run()
    r3.text = "\uf0e0"
    r3.font.name = "Wingdings"

    pptx_path = tmp_path / "kruti.pptx"
    prs.save(str(pptx_path))
    pages = parse_document(str(pptx_path), validate_upload(pptx_path.read_bytes(), pptx_path.name))
    assert "मैं" in pages[0].text
    assert "eSa" not in pages[0].text
    assert "->" in pages[0].text
    assert "\uf0e0" not in pages[0].text

    tsv = (
        "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
        "5\t1\t1\t1\t1\t1\t0\t0\t10\t10\t91\tRIGHT\n"
        "5\t1\t1\t1\t1\t2\t15\t0\t20\t10\t88\tUNDERSTANDING\n"
        "5\t1\t1\t1\t2\t1\t0\t20\t10\t10\t18\t2H\n"
        "5\t1\t1\t1\t3\t1\t0\t40\t10\t10\t22\teee"
    )
    cleaned_ocr = clean_tesseract_tsv(tsv)
    assert cleaned_ocr == "RIGHT UNDERSTANDING"


def test_json_array_html_pre_virtual_pages_and_utf8_bom(tmp_path):
    import json

    items = [{"id": i, "description": "item payload " * 15} for i in range(1, 26)]
    json_path = tmp_path / "records.json"
    json_path.write_text(json.dumps(items), encoding="utf-8-sig")
    j_pages = parse_document(str(json_path), validate_upload(json_path.read_bytes(), json_path.name))
    assert len(j_pages) >= 2
    assert "## Records 1-10" in j_pages[0].text

    txt_path = tmp_path / "bom.txt"
    txt_path.write_bytes(b"\xef\xbb\xbfHello BOM World")
    t_pages = parse_document(str(txt_path), validate_upload(txt_path.read_bytes(), txt_path.name))
    assert t_pages[0].text == "Hello BOM World"

    html_path = tmp_path / "spec.html"
    pre_body = "\n\n".join(f"Section {i}: " + ("specification text " * 20) for i in range(1, 10))
    html_path.write_text(f"<html><body><pre>{pre_body}</pre></body></html>", encoding="utf-8")
    h_pages = parse_document(str(html_path), validate_upload(html_path.read_bytes(), html_path.name))
    assert len(h_pages) >= 2


@pytest.mark.asyncio
async def test_vision_ocr_image_falls_back_to_tesseract(tmp_path, monkeypatch):
    from app.config import settings
    from app.services import ingest
    from PIL import Image

    img_path = tmp_path / "scan.png"
    Image.new("RGB", (200, 100), "white").save(img_path)

    class _FailVision:
        async def transcribe_image(self, _png: bytes, _prompt: str) -> str:
            raise RuntimeError("rate limit")

    monkeypatch.setattr(settings, "vision_ocr", True)
    monkeypatch.setattr(settings, "ocr_enabled", True)
    monkeypatch.setattr("app.providers.llm.get_vision_provider", lambda: _FailVision())
    monkeypatch.setattr(ingest, "tesseract_ocr_image", lambda _p: "Transcribed via Tesseract fallback")

    pages = await vision_ocr_image(str(img_path))
    assert pages[0].ocr_applied is True
    assert pages[0].ocr_failed is False
    assert "Transcribed via Tesseract fallback" in pages[0].text


def test_parse_pdf_extracts_ruled_tables_and_skips_toc_leaders(tmp_path):
    from app.services.ingest import parse_pdf
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

    pdf_path = tmp_path / "tables_and_toc.pdf"
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Table of Contents", styles["Heading2"]),
        Paragraph("1. Overview ........................................................ 2", styles["Normal"]),
        Paragraph("2. Metrics ......................................................... 3", styles["Normal"]),
        Paragraph("Performance Comparison Table", styles["Heading2"]),
        Table(
            [
                ["Model", "Score", "Latency"],
                ["Baseline", "81.2", "18 ms"],
                ["Transformer", "92.4", "11 ms"],
            ],
            style=TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ]),
        ),
    ]
    SimpleDocTemplate(str(pdf_path)).build(story)

    pages = parse_pdf(str(pdf_path))
    assert len(pages) == 1
    txt = pages[0].text
    assert "| Model | Score | Latency |" in txt
    assert "| Transformer | 92.4 | 11 ms |" in txt
    assert "1. Overview ........................................................ 2" in txt
    assert "| --- |" in txt
    assert len(pages[0].words or []) > 5


@pytest.mark.asyncio
async def test_ocr_presentation_vision_and_tesseract_fallback(tmp_path, monkeypatch):
    import fitz
    from app.config import settings
    from app.services import ingest
    from app.services.chunking import PageText

    pdf_dir = tmp_path / "soffice_out"
    pdf_dir.mkdir()
    pdf_path = pdf_dir / "deck.pdf"
    pdf = fitz.open()
    p1 = pdf.new_page()
    p1.insert_text((72, 72), "Digital slide 1")
    p2 = pdf.new_page()
    p2.insert_text((72, 120), "Harmony in Self and Body", fontsize=28)
    pdf.save(str(pdf_path))
    pdf.close()

    monkeypatch.setattr(ingest, "_convert_with_soffice", lambda _p, _ext: str(pdf_path))
    monkeypatch.setattr(settings, "vision_ocr", True)
    monkeypatch.setattr(settings, "ocr_enabled", True)

    class _FailingVision:
        async def transcribe_image(self, _png: bytes, _prompt: str) -> str:
            raise RuntimeError("vision unsupported")

    monkeypatch.setattr("app.providers.llm.get_vision_provider", lambda: _FailingVision())
    monkeypatch.setattr(
        ingest,
        "tesseract_ocr_pdf_pages",
        lambda _p, pages: [
            PageText(
                page_no=pg.page_no,
                text=(
                    ingest._merge_ocr_text(pg.text, "Harmony in Self and Body Diagram Text")
                    if pg.is_scanned
                    else pg.text
                ),
                width=pg.width,
                height=pg.height,
                is_scanned=pg.is_scanned,
                ocr_applied=pg.is_scanned,
                ocr_failed=False,
            )
            for pg in pages
        ],
    )

    pages = [
        PageText(page_no=1, text="## Slide 1\n\nDigital slide 1", is_scanned=False),
        PageText(page_no=2, text="## Slide 2: Overview", is_scanned=True),
    ]
    out = await ingest.ocr_presentation(str(tmp_path / "deck.pptx"), pages)
    assert out[0].text == pages[0].text
    assert out[1].ocr_applied is True
    assert out[1].ocr_failed is False
    assert out[1].width is None
    assert out[1].text.startswith("## Slide 2: Overview")
    assert "Harmony in Self and Body Diagram Text" in out[1].text
