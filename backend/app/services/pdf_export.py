from __future__ import annotations

import io
import re
from datetime import UTC, datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _clean(text: str) -> str:
    return _CONTROL_RE.sub("", str(text or "")).strip()


def _html_text(text: str) -> str:
    return escape(_clean(text)).replace("\n", "<br/>")


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "kicker": ParagraphStyle(
            "DocMindKicker",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#55514A"),
            spaceAfter=4,
        ),
        "title": ParagraphStyle(
            "DocMindTitle",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=22,
            textColor=colors.HexColor("#111111"),
            spaceAfter=6,
        ),
        "meta": ParagraphStyle(
            "DocMindMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#55514A"),
            spaceAfter=10,
        ),
        "section": ParagraphStyle(
            "DocMindSection",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#111111"),
            spaceBefore=8,
            spaceAfter=4,
        ),
        "headline": ParagraphStyle(
            "DocMindHeadline",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#111111"),
            spaceBefore=4,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "DocMindBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#111111"),
            spaceAfter=6,
        ),
        "cite": ParagraphStyle(
            "DocMindCite",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor("#33312C"),
            leftIndent=10,
            spaceAfter=3,
        ),
    }


def _new_doc(buf: io.BytesIO, title: str) -> SimpleDocTemplate:
    return SimpleDocTemplate(
        buf,
        pagesize=letter,
        title=_clean(title) or "DocMind Export",
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )


def build_chat_pdf(
    *,
    title: str,
    document_names: list[str],
    messages: list[dict],
) -> bytes:
    """Build a structured report-style PDF for a DocMind conversation."""
    buf = io.BytesIO()
    doc = _new_doc(buf, title)
    styles = _styles()
    story: list = []

    turns_q = [m for m in messages if m.get("role") == "user"]
    turns_a = [m for m in messages if m.get("role") == "assistant"]
    all_pages: list[int] = []
    seen_pages: set[int] = set()
    for m in turns_a:
        for cite in m.get("citations") or []:
            page = cite.get("page_start")
            if isinstance(page, int) and page not in seen_pages:
                seen_pages.add(page)
                all_pages.append(page)

    story.append(Paragraph("DOCMIND · CONVERSATION BRIEF", styles["kicker"]))
    story.append(Paragraph(_html_text(title or "Conversation Export"), styles["title"]))
    docs_label = ", ".join(document_names) if document_names else "General / Unlinked"
    exported_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    story.append(
        Paragraph(
            _html_text(f"Documents: {docs_label}  |  Exported: {exported_at}"),
            styles["meta"],
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#111111")))
    story.append(Spacer(1, 10))

    # Executive overview block ("summary and all")
    story.append(Paragraph("CONVERSATION SUMMARY", styles["section"]))
    pages_summary = ", ".join(f"p.{p}" for p in all_pages) if all_pages else "None cited"
    overview_rows = [
        ["Questions Asked", str(len(turns_q)), "Assistant Replies", str(len(turns_a))],
        ["Documents", _clean(docs_label)[:60], "Cited Pages", pages_summary[:60]],
    ]
    overview_tbl = Table(overview_rows, colWidths=[1.35 * inch, 2.1 * inch, 1.35 * inch, 2.2 * inch])
    overview_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FBF9F3")),
        ("GRID", (0, 0), (-1, -1), 0.75, colors.HexColor("#111111")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(overview_tbl)

    highlights = [
        (i + 1, _clean(m.get("headline") or ""), _clean(m.get("content") or ""))
        for i, m in enumerate(turns_a)
    ]
    if highlights:
        story.append(Spacer(1, 8))
        for idx, headline, content in highlights:
            snippet = headline or (content.splitlines()[0][:90] if content else "")
            if snippet:
                story.append(Paragraph(_html_text(f"{idx}. {snippet}"), styles["cite"]))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#D2CCBB")))
    story.append(Spacer(1, 10))
    story.append(Paragraph("TRANSCRIPT & EVIDENCE", styles["section"]))

    for msg in messages:
        role = str(msg.get("role") or "user").lower()
        content = _clean(msg.get("content") or "")
        if role == "user":
            story.append(Spacer(1, 6))
            story.append(Paragraph(_html_text(f"QUESTION: {content}"), styles["section"]))
            continue

        headline = _clean(msg.get("headline") or "")
        if headline:
            story.append(Paragraph(_html_text(headline), styles["headline"]))
        story.append(Paragraph(_html_text(content), styles["body"]))

        grounding = msg.get("grounding") or {}
        usage = msg.get("usage") or {}
        meta_bits: list[str] = []
        if grounding.get("total"):
            meta_bits.append(f"Grounded: {grounding.get('supported', 0)}/{grounding['total']} claims")
        if usage.get("model"):
            meta_bits.append(f"Model: {usage['model']}")
        if usage.get("latency_ms"):
            meta_bits.append(f"Latency: {usage['latency_ms']}ms")
        if meta_bits:
            story.append(Paragraph(_html_text("  |  ".join(meta_bits)), styles["meta"]))

        citations = msg.get("citations") or []
        if citations:
            story.append(Paragraph("SOURCES CITED", styles["kicker"]))
            for cite in citations:
                n = cite.get("n", "")
                page = cite.get("page_start", "")
                doc_name = _clean(cite.get("document_name") or "")
                snippet = _clean(cite.get("snippet") or "")[:280]
                prefix = f"[{n}] {doc_name + ' · ' if doc_name else ''}p.{page}: {snippet}"
                story.append(Paragraph(_html_text(prefix), styles["cite"]))

        story.append(Spacer(1, 6))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#D2CCBB")))

    doc.build(story)
    return buf.getvalue()


def build_summary_markdown(*, document_name: str, model: str, result: dict) -> str:
    """Format a structured summary payload as clean Markdown."""
    lines = [
        f"# Summary: {document_name}",
        "",
        f"_Model: {model}_",
        "",
        "## TL;DR",
        "",
        str(result.get("tldr") or "").strip(),
        "",
    ]
    key_points = result.get("key_points") or []
    if key_points:
        lines.extend(["## Key Points", ""])
        for kp in key_points:
            pages = ", ".join(f"p.{p}" for p in (kp.get("pages") or []))
            suffix = f" ({pages})" if pages else ""
            lines.append(f"- {str(kp.get('text') or '').strip()}{suffix}")
        lines.append("")
    action_items = result.get("action_items") or []
    if action_items:
        lines.extend(["## Action Items", ""])
        for ai in action_items:
            parts = [str(ai.get("text") or "").strip()]
            if ai.get("owner"):
                parts.append(f"Owner: {ai['owner']}")
            if ai.get("due"):
                parts.append(f"Due: {ai['due']}")
            if ai.get("pages"):
                parts.append("Pages: " + ", ".join(f"p.{p}" for p in ai["pages"]))
            lines.append("- [ ] " + " — ".join(parts))
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def build_summary_pdf(*, document_name: str, model: str, result: dict) -> bytes:
    """Build a printable PDF report from a structured Summary result."""
    buf = io.BytesIO()
    doc = _new_doc(buf, f"Summary: {document_name}")
    styles = _styles()
    story: list = []

    exported_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    story.append(Paragraph("DOCMIND · DOCUMENT SUMMARY", styles["kicker"]))
    story.append(Paragraph(_html_text(document_name), styles["title"]))
    story.append(
        Paragraph(_html_text(f"Model: {model}  |  Exported: {exported_at}"), styles["meta"])
    )
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#111111")))
    story.append(Spacer(1, 10))

    story.append(Paragraph("TL;DR", styles["section"]))
    story.append(Paragraph(_html_text(str(result.get("tldr") or "")), styles["body"]))

    key_points = result.get("key_points") or []
    if key_points:
        story.append(Spacer(1, 6))
        story.append(Paragraph("KEY POINTS", styles["section"]))
        for kp in key_points:
            pages = ", ".join(f"p.{p}" for p in (kp.get("pages") or []))
            badge = f"[{pages}] " if pages else ""
            story.append(
                Paragraph(_html_text(f"• {badge}{kp.get('text') or ''}"), styles["body"])
            )

    action_items = result.get("action_items") or []
    if action_items:
        story.append(Spacer(1, 6))
        story.append(Paragraph("ACTION ITEMS", styles["section"]))
        for ai in action_items:
            extras = []
            if ai.get("owner"):
                extras.append(f"Owner: {ai['owner']}")
            if ai.get("due"):
                extras.append(f"Due: {ai['due']}")
            if ai.get("pages"):
                extras.append(", ".join(f"p.{p}" for p in ai["pages"]))
            suffix = f" ({' · '.join(extras)})" if extras else ""
            story.append(
                Paragraph(_html_text(f"[ ] {ai.get('text') or ''}{suffix}"), styles["body"])
            )

    doc.build(story)
    return buf.getvalue()
