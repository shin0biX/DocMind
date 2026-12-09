#!/usr/bin/env python3
"""Generate the Recto vs ChatGPT benchmark corpus.

Deterministic: the same seed and inputs produce byte-identical files (PDF dates
and document metadata are pinned), so corpus_manifest.json hashes can be frozen.

Usage:
    python scripts/generate_corpus.py [--out DIR]
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

rl_config.invariant = 1

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import docs_contracts  # noqa: E402
import docs_financial_2025  # noqa: E402
import docs_financial_2026  # noqa: E402
import docs_governance  # noqa: E402
import docs_operations  # noqa: E402
import docs_workbook  # noqa: E402
import facts as F  # noqa: E402

FIXED_DATE = dt.datetime(2026, 12, 8, 9, 0, 0)
DOCUMENTS = [
    docs_financial_2025.DOCUMENT,
    docs_financial_2026.DOCUMENT,
    docs_contracts.ORIGINAL,
    docs_contracts.REVISED,
    docs_governance.POLICY,
    docs_governance.AUDIT,
    docs_operations.SPEC,
    docs_operations.MINUTES,
    docs_operations.QBR,
]
WORKBOOK = {"filename": "Financial_Statements_FY2026.xlsx", "kind": "xlsx", "title": "Financial Statements FY2026"}

INK = colors.HexColor("#111111")
MUTED = colors.HexColor("#55514A")
RULE = colors.HexColor("#999999")
BONE = colors.HexColor("#EFEBE0")

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10.3, leading=14.6, alignment=TA_JUSTIFY,
                      spaceAfter=6.2, textColor=INK)
BODY_LEFT = ParagraphStyle("bodyl", parent=BODY, alignment=TA_LEFT)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=16, leading=19, spaceBefore=2, spaceAfter=10,
                    textColor=INK)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15, spaceBefore=11, spaceAfter=5,
                    textColor=INK)
COVER_TITLE = ParagraphStyle("ct", fontName="Helvetica-Bold", fontSize=27, leading=31, textColor=INK)
COVER_TYPE = ParagraphStyle("ctype", fontName="Helvetica", fontSize=12, leading=16, textColor=MUTED)
CELL = ParagraphStyle("cell", fontName="Helvetica", fontSize=7.9, leading=10.0, textColor=INK)
CELL_B = ParagraphStyle("cellb", parent=CELL, fontName="Helvetica-Bold")
CELL_R = ParagraphStyle("cellr", parent=CELL, alignment=TA_RIGHT)
CAPTION = ParagraphStyle("cap", fontName="Helvetica-Oblique", fontSize=8, leading=10, textColor=MUTED,
                         spaceBefore=3, spaceAfter=5)
NOTE = ParagraphStyle("note", fontName="Helvetica-Oblique", fontSize=7.6, leading=9.6, textColor=MUTED,
                      spaceBefore=5)
QUOTE = ParagraphStyle("quote", parent=BODY, leftIndent=16, rightIndent=16, fontName="Helvetica-Oblique",
                       spaceBefore=3, spaceAfter=7)


def esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


class NumberedCanvas(pdfcanvas.Canvas):
    """Two-pass canvas so the footer can read 'Page X of Y'."""

    def __init__(self, *args, footer_left: str = "", **kwargs):
        super().__init__(*args, **kwargs)
        self._saved = []
        self.footer_left = footer_left

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved)
        for state in self._saved:
            self.__dict__.update(state)
            self._draw_furniture(total)
            super().showPage()
        super().save()

    def _draw_furniture(self, total: int) -> None:
        if self._pageNumber == 1:
            return
        width, height = A4
        self.setStrokeColor(RULE)
        self.setLineWidth(0.4)
        self.line(50, height - 40, width - 50, height - 40)
        self.setFont("Helvetica", 7)
        self.setFillColor(MUTED)
        self.drawString(50, height - 36, self.footer_left)
        self.drawRightString(width - 50, height - 36, f"{F.COMPANY['legal_name']} \u00b7 {F.COMPANY['company_number']}")
        self.line(50, 38, width - 50, 38)
        self.drawString(50, 27, f"Page {self._pageNumber} of {total}")


def _table(data: dict) -> Table:
    rows = []
    headers = data["headers"]
    for i, row in enumerate([headers] + data["rows"]):
        style = CELL_B if i == 0 else CELL
        cells = []
        for j, value in enumerate(row):
            align = (data.get("align") or [])[j] if j < len(data.get("align") or []) else "LEFT"
            st = CELL_B if i == 0 else (CELL_R if align == "RIGHT" else CELL)
            cells.append(Paragraph(esc(str(value)), st))
        rows.append(cells)
    widths = data.get("widths") or [100 / len(headers)] * len(headers)
    total_width = A4[0] - 100
    col_widths = [total_width * w / sum(widths) for w in widths]
    table = Table(rows, colWidths=col_widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.35, RULE),
        ("BACKGROUND", (0, 0), (-1, 0), BONE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def _cover(data: dict, doc_title: str) -> list:
    story = [Spacer(1, 60 * mm)]
    story.append(Paragraph(esc(data["company"].upper()), ParagraphStyle(
        "cov", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=MUTED)))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(esc(data["doc_type"]), COVER_TYPE))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(esc(data["year"]), COVER_TITLE))
    story.append(Spacer(1, 8 * mm))
    story.append(Table([[Paragraph("<b>Reference</b>", CELL), Paragraph(esc(doc_title), CELL)]],
                       colWidths=[110, A4[0] - 210], style=TableStyle([
                           ("LINEABOVE", (0, 0), (-1, 0), 1.2, INK),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
                           ("TOPPADDING", (0, 0), (-1, -1), 5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                       ])))
    meta_rows = [[Paragraph(f"<b>{esc(k)}</b>", CELL), Paragraph(esc(v), CELL)] for k, v in data["meta"]]
    meta = Table(meta_rows, colWidths=[110, A4[0] - 210], hAlign="LEFT")
    meta.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEBELOW", (0, 0), (-1, -1), 0.25, RULE),
    ]))
    story.append(Spacer(1, 5 * mm))
    story.append(meta)
    story.append(Spacer(1, 40 * mm))
    story.append(Paragraph(esc(data["footnote"]), NOTE))
    return story


def build_pdf(doc: dict, path: Path) -> int:
    title = doc["title"]
    doc_template = BaseDocTemplate(
        str(path), pagesize=A4, leftMargin=50, rightMargin=50, topMargin=52, bottomMargin=48,
        title=title, author=F.COMPANY["legal_name"], subject=title,
        creator="Kestrelvale document generator", invariant=1,
    )
    frame = Frame(50, 48, A4[0] - 100, A4[1] - 100, id="main", showBoundary=0)
    doc_template.addPageTemplates([PageTemplate(id="main", frames=[frame])])

    story: list = []
    for block in doc["blocks"]:
        kind = block[0]
        if kind == "cover":
            story.extend(_cover(block[1], title))
        elif kind == "pagebreak":
            story.append(PageBreak())
        elif kind == "h1":
            story.append(Paragraph(esc(block[1]), H1))
        elif kind == "h2":
            story.append(Paragraph(esc(block[1]), H2))
        elif kind == "p":
            for line in block[1].split("\n"):
                story.append(Paragraph(esc(line).replace("  ", "&nbsp;&nbsp;"), BODY))
        elif kind == "quote":
            story.append(Paragraph(esc(block[1]), QUOTE))
        elif kind == "note":
            story.append(Paragraph(esc(block[1]), NOTE))
        elif kind == "bullets":
            for item in block[1]:
                story.append(Paragraph("\u2022&nbsp;&nbsp;" + esc(item), ParagraphStyle(
                    "bul", parent=BODY, leftIndent=12, bulletIndent=0, spaceAfter=2.5)))
        elif kind == "numbers":
            rows = [[Paragraph(esc(k), CELL), Paragraph(esc(v), CELL_R)] for k, v in block[1]]
            t = Table(rows, colWidths=[A4[0] - 250, 150], hAlign="LEFT")
            t.setStyle(TableStyle([
                ("LINEBELOW", (0, 0), (-1, -1), 0.25, RULE),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ]))
            story.append(Spacer(1, 2))
            story.append(t)
            story.append(Spacer(1, 8))
        elif kind == "table":
            data = block[1]
            if data.get("caption"):
                story.append(Paragraph(esc(data["caption"]), CAPTION))
            story.append(_table(data))
            story.append(Spacer(1, 7))
        elif kind == "cl":
            num, text = block[1], block[2]
            story.append(Paragraph(
                f"<b>{esc(num)}</b>&nbsp;&nbsp;{esc(text)}",
                ParagraphStyle("cl", parent=BODY, leftIndent=22, firstLineIndent=-22, spaceAfter=4.5)))
        elif kind == "risk":
            data = block[1]
            story.append(KeepTogether([
                Paragraph(f"{esc(data['id'])}. {esc(data['title'])}", H2),
                Paragraph(esc(data["body"]), BODY),
            ]))
        else:
            raise ValueError(f"unknown block {kind}")

    doc_template.build(story, canvasmaker=lambda *a, **k: NumberedCanvas(
        *a, footer_left=title, **k))
    import pymupdf
    with pymupdf.open(path) as pdf:
        return pdf.page_count


def _add_page_field(paragraph) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def build_docx(doc: dict, path: Path) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor

    document = Document()
    section = document.sections[0]
    section.left_margin = Cm(2.4)
    section.right_margin = Cm(2.4)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)

    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.28

    header = section.header.paragraphs[0]
    header.text = f"{F.COMPANY['legal_name']} \u00b7 {doc['title']}"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x55, 0x51, 0x4A)

    footer = section.footer.paragraphs[0]
    footer.text = "Page "
    _add_page_field(footer)
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8)

    for block in doc["blocks"]:
        kind = block[0]
        if kind == "h1":
            p = document.add_heading(block[1], level=1)
            p.runs[0].font.size = Pt(16)
            p.runs[0].font.color.rgb = RGBColor(0x11, 0x11, 0x11)
        elif kind == "h2":
            p = document.add_heading(block[1], level=2)
            p.runs[0].font.size = Pt(12)
            p.runs[0].font.color.rgb = RGBColor(0x11, 0x11, 0x11)
        elif kind == "p":
            for line in block[1].split("\n"):
                document.add_paragraph(line)
        elif kind == "quote":
            p = document.add_paragraph(block[1])
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.right_indent = Cm(1.0)
            for run in p.runs:
                run.italic = True
        elif kind == "bullets":
            for item in block[1]:
                document.add_paragraph(item, style="List Bullet")
        elif kind == "table":
            data = block[1]
            if data.get("caption"):
                document.add_paragraph(data["caption"]).runs[0].italic = True
            table = document.add_table(rows=1, cols=len(data["headers"]))
            table.style = "Table Grid"
            for i, head in enumerate(data["headers"]):
                cell = table.rows[0].cells[i]
                cell.text = ""
                run = cell.paragraphs[0].add_run(head)
                run.bold = True
                run.font.size = Pt(8.5)
            for row in data["rows"]:
                cells = table.add_row().cells
                for i, value in enumerate(row):
                    cells[i].text = ""
                    run = cells[i].paragraphs[0].add_run(str(value))
                    run.font.size = Pt(8.5)
            document.add_paragraph()
        elif kind == "pagebreak":
            document.add_page_break()
        else:
            raise ValueError(f"unknown block {kind}")

    props = document.core_properties
    props.title = doc["title"]
    props.author = F.COMPANY["legal_name"]
    props.created = FIXED_DATE
    props.modified = FIXED_DATE
    props.last_modified_by = F.COMPANY["legal_name"]
    props.revision = 1
    document.save(path)


def build_pptx(doc: dict, path: Path) -> int:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.util import Emu, Inches, Pt

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    ink = RGBColor(0x11, 0x11, 0x11)
    bone = RGBColor(0xEF, 0xEB, 0xE0)
    evidence = RGBColor(0xF6, 0xE2, 0x1A)
    muted = RGBColor(0x55, 0x51, 0x4A)
    blank = prs.slide_layouts[6]

    def textbox(slide, left, top, width, height):
        box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        frame = box.text_frame
        frame.word_wrap = True
        return frame

    for index, spec in enumerate(doc["slides"]):
        slide = prs.slides.add_slide(blank)
        if spec.get("layout") == "title":
            bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
            bg.fill.solid()
            bg.fill.fore_color.rgb = ink
            bg.line.fill.background()
            frame = textbox(slide, 0.9, 2.4, 11.5, 1.4)
            p = frame.paragraphs[0]
            p.text = spec["title"]
            p.font.size = Pt(44)
            p.font.bold = True
            p.font.color.rgb = bone
            p.font.name = "Calibri"
            frame2 = textbox(slide, 0.9, 4.0, 11.5, 1.2)
            p2 = frame2.paragraphs[0]
            p2.text = spec.get("subtitle", "")
            p2.font.size = Pt(18)
            p2.font.color.rgb = bone
            bar = slide.shapes.add_shape(1, Inches(0.9), Inches(3.75), Inches(1.6), Inches(0.12))
            bar.fill.solid()
            bar.fill.fore_color.rgb = evidence
            bar.line.fill.background()
        else:
            frame = textbox(slide, 0.6, 0.4, 12.1, 0.9)
            p = frame.paragraphs[0]
            p.text = spec["title"]
            p.font.size = Pt(28)
            p.font.bold = True
            p.font.color.rgb = ink
            p.font.name = "Calibri"
            line = slide.shapes.add_shape(1, Inches(0.6), Inches(1.2), Inches(12.1), Inches(0.04))
            line.fill.solid()
            line.fill.fore_color.rgb = ink
            line.line.fill.background()
            foot = textbox(slide, 0.6, 6.9, 8.0, 0.35)
            fp = foot.paragraphs[0]
            fp.text = f"Kestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review"
            fp.font.size = Pt(9)
            fp.font.color.rgb = muted
            num = textbox(slide, 12.2, 6.9, 0.9, 0.35)
            np_ = num.paragraphs[0]
            np_.text = str(index + 1)
            np_.font.size = Pt(9)
            np_.font.color.rgb = muted

            if spec.get("layout") == "kpi":
                positions = [(0.6, 1.6), (4.8, 1.6), (9.0, 1.6), (0.6, 3.9), (4.8, 3.9), (9.0, 3.9)]
                for (label, value, note), (left, top) in zip(spec["kpis"], positions):
                    box = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(3.8), Inches(2.0))
                    box.fill.solid()
                    box.fill.fore_color.rgb = bone
                    box.line.color.rgb = ink
                    box.line.width = Pt(2)
                    tf = box.text_frame
                    tf.word_wrap = True
                    tf.margin_left = Inches(0.15)
                    tf.margin_top = Inches(0.15)
                    first = tf.paragraphs[0]
                    first.text = label.upper()
                    first.font.size = Pt(11)
                    first.font.bold = True
                    first.font.color.rgb = muted
                    second = tf.add_paragraph()
                    second.text = value
                    second.font.size = Pt(28)
                    second.font.bold = True
                    second.font.color.rgb = ink
                    third = tf.add_paragraph()
                    third.text = note
                    third.font.size = Pt(11)
                    third.font.color.rgb = muted
            elif spec.get("layout") == "table":
                data = spec["table"]
                rows = len(data["rows"]) + 1
                shape = slide.shapes.add_table(rows, len(data["headers"]), Inches(0.6), Inches(1.6),
                                               Inches(12.1), Inches(0.42 * rows))
                table = shape.table
                for i, head in enumerate(data["headers"]):
                    cell = table.cell(0, i)
                    cell.text = head
                    for para in cell.text_frame.paragraphs:
                        for run in para.runs:
                            run.font.bold = True
                            run.font.size = Pt(12)
                for r, row in enumerate(data["rows"], start=1):
                    for c, value in enumerate(row):
                        cell = table.cell(r, c)
                        cell.text = str(value)
                        for para in cell.text_frame.paragraphs:
                            for run in para.runs:
                                run.font.size = Pt(11)
            else:
                frame = textbox(slide, 0.6, 1.6, 12.1, 5.0)
                for i, item in enumerate(spec.get("bullets", [])):
                    p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
                    p.text = item
                    p.level = 0
                    p.font.size = Pt(20)
                    p.font.color.rgb = ink
                    p.space_after = Pt(12)
                    p.text = "\u2022  " + item

        notes = spec.get("notes")
        if notes:
            slide.notes_slide.notes_text_frame.text = notes

    props = prs.core_properties
    props.title = doc["title"]
    props.author = F.COMPANY["legal_name"]
    props.created = FIXED_DATE
    props.modified = FIXED_DATE
    props.revision = 1
    prs.save(path)
    return len(prs.slides)


def build_xlsx(path: Path) -> list[str]:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    wb.remove(wb.active)
    bold = Font(name="Calibri", bold=True, size=10)
    normal = Font(name="Calibri", size=10)
    title_font = Font(name="Calibri", bold=True, size=14)
    header_fill = PatternFill("solid", fgColor="E3DED0")
    thin = Side(style="thin", color="999999")
    border = Border(top=thin, bottom=thin, left=thin, right=thin)

    for sheet_spec in docs_workbook.SHEETS:
        ws = wb.create_sheet(sheet_spec["name"])
        if sheet_spec["name"] == "Index":  # key/value sheet
            for row in sheet_spec["rows"]:
                row_no, text, kind = row[0], row[1], row[2]
                col = row[3] if len(row) > 3 else "A"
                cell = ws[f"{col}{row_no}"]
                cell.value = text
                if kind == "title":
                    cell.font = title_font
                elif kind in ("subtitle", "label"):
                    cell.font = bold if kind == "label" else normal
                else:
                    cell.font = normal
            for col, width in sheet_spec["widths"].items():
                ws.column_dimensions[col].width = width
            continue

        ws["A1"] = sheet_spec["title"][0]
        ws["A1"].font = title_font
        ws["A2"] = sheet_spec["title"][1]
        ws["A2"].font = bold
        ws["A3"] = sheet_spec["title"][2]
        ws["A3"].font = Font(name="Calibri", size=9, italic=True, color="55514A")

        header_row = sheet_spec["header_row"]
        for i, head in enumerate(sheet_spec["headers"], start=1):
            cell = ws.cell(row=header_row, column=i, value=head)
            cell.font = bold
            cell.fill = header_fill
            cell.border = border
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

        cols = ["B", "C", "D", "E"]
        for offset, row_values in enumerate(sheet_spec["rows"]):
            row_no = sheet_spec["start_row"] + offset
            label = row_values[0]
            ws.cell(row=row_no, column=1, value=label).font = bold if label in (
                "Total", "Total segment", "Operating profit", "Total assets", "Total liabilities",
                "Total equity", "Gross profit", "Net assets", "Net increase in cash", "Cash at 31 December",
                "Profit before tax", "Profit for the year") else normal
            for j, value in enumerate(row_values[1:]):
                if j >= len(cols):
                    break
                col = cols[j]
                if isinstance(value, str) and value.startswith("="):
                    value = value.format(c=col)
                cell = ws[f"{col}{row_no}"]
                cell.value = value
                cell.font = normal
                cell.border = border
                if sheet_spec["name"] == "Supplier Spend" and j >= 2:
                    cell.alignment = Alignment(horizontal="left")
                elif isinstance(value, (int, float)) or (isinstance(value, str) and value.startswith("=")):
                    cell.alignment = Alignment(horizontal="right")
                if isinstance(value, (int, float)) or (isinstance(value, str) and value.startswith("=")):
                    if col in sheet_spec.get("percent_cols", []):
                        cell.number_format = "0.0%"
                    elif isinstance(value, (int, float)) and value == 0:
                        cell.number_format = "0"
                    else:
                        cell.number_format = '#,##0;(#,##0)'
            # textual columns beyond the numeric block (supplier sheet)
        if sheet_spec["name"] == "Supplier Spend":
            for offset, supplier in enumerate(F.SUPPLIERS):
                row_no = sheet_spec["start_row"] + offset
                ws[f"E{row_no}"] = supplier[4]
                ws[f"F{row_no}"] = supplier[5]
                ws[f"E{row_no}"].font = normal
                ws[f"F{row_no}"].font = normal
            ws[f"B{sheet_spec['start_row'] + 5}"] = ""
        for col, width in sheet_spec["widths"].items():
            ws.column_dimensions[col].width = width
        for row_no, text in (sheet_spec.get("annotations") or {}).items():
            note_col = sheet_spec.get("notes_col", "F")
            cell = ws[f"{note_col}{row_no}"]
            cell.value = text
            cell.font = Font(name="Calibri", size=9, italic=True, color="55514A")
        ws.freeze_panes = f"A{header_row + 1}"

    wb.properties.title = "Kestrelvale Manufacturing Ltd \u2014 Financial Statements FY2026"
    wb.properties.creator = F.COMPANY["legal_name"]
    wb.properties.created = FIXED_DATE
    wb.properties.modified = FIXED_DATE
    wb.properties.lastModifiedBy = F.COMPANY["legal_name"]
    wb.save(path)
    return wb.sheetnames


def normalise_office_zip(path: Path) -> None:
    """Rewrite an OOXML package with fixed member timestamps and metadata.

    python-docx, python-pptx and openpyxl write zip members with the current
    time, so two runs of the same content produce different bytes. Rewriting
    every member with a pinned timestamp makes the hash reproducible.
    """
    import re
    import zipfile

    fixed = (2026, 12, 8, 9, 0, 0)
    with zipfile.ZipFile(path) as source:
        members = [(info.filename, source.read(info.filename)) for info in source.infolist()]

    rebuilt = []
    for name, blob in members:
        if name == "docProps/core.xml":
            text = blob.decode("utf-8")
            text = re.sub(r"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                          r"\g<1>2026-12-08T09:00:00Z\g<2>", text)
            text = re.sub(r"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                          r"\g<1>2026-12-08T09:00:00Z\g<2>", text)
            blob = text.encode("utf-8")
        rebuilt.append((name, blob))

    temp = path.with_suffix(path.suffix + ".tmp")
    with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as target:
        for name, blob in rebuilt:
            info = zipfile.ZipInfo(name, date_time=fixed)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            target.writestr(info, blob)
    temp.replace(path)


def soffice_pages(path: Path) -> int | None:
    soffice = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if not Path(soffice).exists():
        return None
    with tempfile.TemporaryDirectory() as tmp:
        try:
            subprocess.run(
                [soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(path)],
                check=True, capture_output=True, timeout=180,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return None
        produced = Path(tmp) / (path.stem + ".pdf")
        if not produced.exists():
            return None
        import pymupdf
        with pymupdf.open(produced) as pdf:
            return pdf.page_count


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(ROOT / "corpus"))
    parser.add_argument("--no-page-count", action="store_true", help="skip LibreOffice page counts for DOCX/PPTX")
    args = parser.parse_args()

    F.check()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    entries = []
    for doc in DOCUMENTS + [WORKBOOK]:
        path = out / doc["filename"]
        info: dict = {
            "filename": doc["filename"],
            "kind": doc["kind"],
            "title": doc["title"],
        }
        if doc["kind"] == "pdf":
            info["pages"] = build_pdf(doc, path)
        elif doc["kind"] == "docx":
            build_docx(doc, path)
            normalise_office_zip(path)
            info["pages_converted"] = None if args.no_page_count else soffice_pages(path)
        elif doc["kind"] == "pptx":
            info["slides"] = build_pptx(doc, path)
            normalise_office_zip(path)
            info["pages_converted"] = None if args.no_page_count else soffice_pages(path)
        elif doc["kind"] == "xlsx":
            info["sheets"] = build_xlsx(path)
            normalise_office_zip(path)
        info["bytes"] = path.stat().st_size
        info["sha256"] = sha256(path)
        entries.append(info)
        print(f"  {doc['filename']:<44} {info['bytes']:>9,} bytes  {info.get('pages', info.get('slides', ''))}")

    combined = hashlib.sha256()
    for entry in sorted(entries, key=lambda e: e["filename"]):
        combined.update(entry["sha256"].encode())
        combined.update(entry["filename"].encode())
    manifest = {
        "dataset_version": F.DATASET_VERSION,
        "generation_seed": F.GENERATION_SEED,
        "generated_at_utc": FIXED_DATE.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generator": "scripts/generate_corpus.py",
        "documents": entries,
        "document_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "combined_sha256": combined.hexdigest(),
    }
    manifest_path = out.parent / "corpus_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"\n  corpus: {out}")
    print(f"  manifest: {manifest_path}")
    print(f"  combined sha256: {manifest['combined_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
