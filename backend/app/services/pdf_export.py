from __future__ import annotations

import html
import io
import re
from datetime import UTC, datetime

import pymupdf

_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_HEADLINE_LINE_RE = re.compile(r"^\s*HEADLINE:\s*[^\n]*(?:\n\s*\n|\n)?", re.IGNORECASE)
_HEADING_RE = re.compile(r"^\s*(#{1,6})\s+(.+?)\s*$")
_HR_RE = re.compile(r"^\s*(?:[-*_]\s*){3,}$")
_TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*(?::?-{2,}:?\s*\|?)?\s*$")
_UL_RE = re.compile(r"^(\s*)[-*•]\s+(.+)$")
_OL_RE = re.compile(r"^(\s*)\d+[.)]\s+(.+)$")
_BQ_RE = re.compile(r"^\s*>\s?(.*)$")
_CITE_MARKER_RE = re.compile(r"\[(\d{1,3})\]")
_BOLD_RE = re.compile(r"\*\*(.+?)\*\*|__(.+?)__")
_ITALIC_RE = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")
_INLINE_CODE_RE = re.compile(r"`([^`\n]+?)`")

_PDF_CSS = """
@page {
  margin: 0;
}
body {
  font-family: "Noto Sans", "Noto Sans Devanagari", "DejaVu Sans", sans-serif;
  font-size: 9.8pt;
  line-height: 1.48;
  color: #111111;
  margin: 0;
}
.kicker {
  font-size: 7.8pt;
  font-weight: bold;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #55514A;
  margin: 0 0 4pt 0;
}
.doc-title {
  font-size: 18pt;
  font-weight: bold;
  line-height: 1.22;
  color: #111111;
  margin: 0 0 6pt 0;
}
.doc-meta {
  font-size: 8.6pt;
  color: #55514A;
  margin: 0 0 10pt 0;
}
.rule-strong {
  height: 1.5pt;
  background-color: #111111;
  margin: 0 0 12pt 0;
}
.rule-soft, .divider {
  height: 0.75pt;
  background-color: #D2CCBB;
  margin: 10pt 0;
}
.section-label {
  font-size: 9.8pt;
  font-weight: bold;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: #111111;
  margin: 10pt 0 6pt 0;
  page-break-after: avoid;
}
table.overview {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  margin: 4pt 0 8pt 0;
}
table.overview td {
  border: 0.75pt solid #111111;
  padding: 5pt 6.5pt;
  font-size: 8.6pt;
  line-height: 1.35;
  vertical-align: top;
  word-wrap: break-word;
}
table.overview td.lbl {
  font-weight: bold;
  width: 19%;
}
table.overview td.val {
  width: 31%;
}
.highlight-list {
  margin: 4pt 0 0 0;
  padding: 0;
  font-size: 8.8pt;
  color: #33312C;
}
.highlight-item {
  margin: 2pt 0;
}
.q-block {
  border: 0.75pt solid #D2CCBB;
  border-left: 3pt solid #2D3BFF;
  padding: 6pt 9pt;
  margin: 10pt 0 6pt 0;
  font-weight: bold;
  font-size: 10.2pt;
  line-height: 1.38;
  page-break-inside: avoid;
  page-break-after: avoid;
}
.ans-headline {
  font-size: 13.5pt;
  font-weight: bold;
  color: #111111;
  border-bottom: 2pt solid #F6E21A;
  padding-bottom: 3pt;
  margin: 6pt 0 8pt 0;
  page-break-after: avoid;
}
.md-h1 {
  font-size: 12.4pt;
  font-weight: bold;
  color: #111111;
  border-bottom: 0.75pt solid #D2CCBB;
  padding-bottom: 2.5pt;
  margin: 12pt 0 5pt 0;
  page-break-after: avoid;
}
.md-h2 {
  font-size: 10.8pt;
  font-weight: bold;
  color: #1F2937;
  margin: 9pt 0 4pt 0;
  page-break-after: avoid;
}
.md-h3 {
  font-size: 10pt;
  font-weight: bold;
  color: #374151;
  margin: 7pt 0 3pt 0;
  page-break-after: avoid;
}
p {
  margin: 0 0 5.5pt 0;
}
ul, ol {
  margin: 2pt 0 6pt 0;
  padding-left: 16pt;
}
li {
  margin: 1.8pt 0;
}
blockquote.md-quote {
  border-left: 2.5pt solid #9CA3AF;
  color: #33312C;
  margin: 5pt 0 7pt 0;
  padding: 4pt 8pt;
  page-break-inside: avoid;
}
pre {
  border: 0.75pt solid #D2CCBB;
  padding: 6pt 8pt;
  font-family: monospace;
  font-size: 8.4pt;
  line-height: 1.38;
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 5pt 0 7pt 0;
  page-break-inside: avoid;
}
code {
  font-family: monospace;
  font-size: 8.8pt;
}
table.md-table {
  width: 100%;
  border-collapse: collapse;
  margin: 6pt 0 9pt 0;
  font-size: 8.7pt;
  line-height: 1.36;
}
table.md-table tr {
  page-break-inside: avoid;
}
table.md-table th, table.md-table td {
  border: 0.75pt solid #111111;
  padding: 4pt 6pt;
  text-align: left;
  vertical-align: top;
  word-wrap: break-word;
}
table.md-table th {
  border-bottom: 1.5pt solid #111111;
  font-weight: bold;
}
.cite-pill {
  color: #2D3BFF;
  font-size: 8pt;
  font-weight: bold;
}
.reply-meta {
  font-size: 8.2pt;
  color: #55514A;
  margin: 7pt 0 6pt 0;
}
.source-card {
  width: 100%;
  border-collapse: collapse;
  margin: 0 0 5pt 0;
  page-break-inside: avoid;
}
.source-card td {
  border: 0.6pt solid #D2CCBB;
  border-left: 2.5pt solid #D97706;
  padding: 4.5pt 7.5pt;
}
.source-head {
  font-size: 8.2pt;
  font-weight: bold;
  color: #111111;
  margin: 0 0 2pt 0;
}
.source-snippet {
  font-size: 8.3pt;
  line-height: 1.38;
  color: #33312C;
  margin: 0;
}
.page-chip {
  color: #2D3BFF;
  font-size: 8.2pt;
  font-weight: bold;
  margin-right: 4pt;
}
"""


def _clean(text: str) -> str:
    return _CONTROL_RE.sub("", str(text or "")).strip()


def _truncate_words(text: str, limit: int) -> str:
    cleaned = re.sub(r"\s+", " ", _clean(text)).strip()
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[:limit].rsplit(" ", 1)[0].strip()
    if not cut:
        cut = cleaned[:limit].strip()
    return f"{cut}…"


def _strip_leading_headline(content: str) -> str:
    return _HEADLINE_LINE_RE.sub("", content, count=1).strip()


def _format_page_ranges(pages: list[int]) -> str:
    if not pages:
        return "None cited"
    ordered = sorted({p for p in pages if isinstance(p, int) and p > 0})
    if not ordered:
        return "None cited"
    if len(ordered) <= 3:
        return ", ".join(f"p.{p}" for p in ordered)

    parts: list[str] = []
    start = end = ordered[0]
    for p in ordered[1:]:
        if p == end + 1:
            end = p
        else:
            parts.append(f"p.{start}–{end}" if end >= start + 2 else ", ".join(f"p.{x}" for x in range(start, end + 1)))
            start = end = p
    parts.append(f"p.{start}–{end}" if end >= start + 2 else ", ".join(f"p.{x}" for x in range(start, end + 1)))
    return ", ".join(parts)


def _resolve_chat_title(title: str, questions: list[str]) -> str:
    clean_title = _clean(title)
    if questions:
        q0 = re.sub(r"\s+", " ", _clean(questions[0])).strip()
        # Recover full readable heading when older records truncated title at 60 chars mid-word.
        if q0 and len(clean_title) == 60 and q0.startswith(clean_title) and len(q0) > 60:
            return _truncate_words(q0, 110)
    return _truncate_words(clean_title, 120) or "Conversation Export"


def _inline_md(raw: str) -> str:
    escaped = html.escape(_clean(raw), quote=True)
    code_spans: list[str] = []

    def _stash_code(match: re.Match) -> str:
        idx = len(code_spans)
        code_spans.append(f"<code>{match.group(1)}</code>")
        return f"\x00CODE{idx}\x00"

    text = _INLINE_CODE_RE.sub(_stash_code, escaped)
    text = _BOLD_RE.sub(lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", text)
    text = _ITALIC_RE.sub(lambda m: f"<em>{m.group(1)}</em>", text)
    text = _CITE_MARKER_RE.sub(r'<span class="cite-pill">[\1]</span>', text)
    for idx, snippet in enumerate(code_spans):
        text = text.replace(f"\x00CODE{idx}\x00", snippet)
    return text


def _split_table_row(line: str) -> list[str]:
    stripped = line.strip().removeprefix("|").removesuffix("|")
    return [cell.strip() for cell in stripped.split("|")]


def _render_list(lines: list[str], start: int) -> tuple[str, int]:
    """Render nested unordered/ordered Markdown lists safely."""
    stack: list[tuple[str, int]] = []
    out: list[str] = []

    def close_to(target_indent: int, target_tag: str | None = None) -> None:
        while stack and (
            stack[-1][1] > target_indent
            or (target_tag is not None and stack[-1][1] == target_indent and stack[-1][0] != target_tag)
        ):
            closing_tag, _ = stack.pop()
            out.append(f"</{closing_tag}>")

    idx = start
    n = len(lines)
    while idx < n:
        ul_m = _UL_RE.match(lines[idx])
        ol_m = _OL_RE.match(lines[idx]) if not ul_m else None
        if not ul_m and not ol_m:
            break
        cur_tag = "ul" if ul_m else "ol"
        match = ul_m or ol_m
        assert match is not None
        indent = len(match.group(1).expandtabs(2))
        close_to(indent, cur_tag)
        if not stack or stack[-1][1] < indent or stack[-1][0] != cur_tag:
            stack.append((cur_tag, indent))
            out.append(f"<{cur_tag}>")
        out.append(f"<li>{_inline_md(match.group(2))}</li>")
        idx += 1

    close_to(-1)
    return "".join(out), idx
def _is_table_header(lines: list[str], idx: int) -> bool:
    if idx + 1 >= len(lines):
        return False
    return "|" in lines[idx] and bool(_TABLE_SEP_RE.match(lines[idx + 1]))


def _render_table(lines: list[str], start: int) -> tuple[str, int]:
    headers = _split_table_row(lines[start])
    idx = start + 2
    rows: list[list[str]] = []
    while idx < len(lines):
        cur = lines[idx].strip()
        if not cur or "|" not in cur or _HR_RE.match(cur):
            break
        rows.append(_split_table_row(cur))
        idx += 1

    cols = max(len(headers), max((len(r) for r in rows), default=0))
    if cols == 0:
        return "", idx

    out = ['<table class="md-table"><thead><tr>']
    for col_i in range(cols):
        cell = headers[col_i] if col_i < len(headers) else ""
        out.append(f"<th>{_inline_md(cell)}</th>")
    out.append("</tr></thead><tbody>")
    for row in rows:
        out.append("<tr>")
        for col_i in range(cols):
            cell = row[col_i] if col_i < len(row) else ""
            out.append(f"<td>{_inline_md(cell)}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out), idx


def _markdown_to_html(text: str) -> str:
    lines = _CONTROL_RE.sub("", text or "").splitlines()
    blocks: list[str] = []
    para_buf: list[str] = []

    def flush_para() -> None:
        if para_buf:
            blocks.append(f"<p>{' '.join(_inline_md(p) for p in para_buf)}</p>")
            para_buf.clear()

    idx = 0
    n = len(lines)
    while idx < n:
        line = lines[idx]
        stripped = line.strip()

        if not stripped:
            flush_para()
            idx += 1
            continue

        if stripped.startswith("```"):
            flush_para()
            code_lines: list[str] = []
            idx += 1
            while idx < n and not lines[idx].strip().startswith("```"):
                code_lines.append(html.escape(lines[idx]))
                idx += 1
            if idx < n:
                idx += 1
            blocks.append(f"<pre><code>{chr(10).join(code_lines)}</code></pre>")
            continue

        if _HR_RE.match(stripped):
            flush_para()
            blocks.append('<div class="divider"></div>')
            idx += 1
            continue

        heading_m = _HEADING_RE.match(line)
        if heading_m:
            flush_para()
            depth = len(heading_m.group(1))
            tag, cls = ("h2", "md-h1") if depth <= 2 else (("h3", "md-h2") if depth == 3 else ("h4", "md-h3"))
            blocks.append(f'<{tag} class="{cls}">{_inline_md(heading_m.group(2))}</{tag}>')
            idx += 1
            continue

        if _is_table_header(lines, idx):
            flush_para()
            table_html, idx = _render_table(lines, idx)
            if table_html:
                blocks.append(table_html)
            continue

        if _BQ_RE.match(line):
            flush_para()
            quote_lines: list[str] = []
            while idx < n and (qm := _BQ_RE.match(lines[idx])) is not None and lines[idx].strip():
                quote_lines.append(_inline_md(qm.group(1)))
                idx += 1
            blocks.append(f'<blockquote class="md-quote">{"<br/>".join(quote_lines)}</blockquote>')
            continue

        if _UL_RE.match(line) or _OL_RE.match(line):
            flush_para()
            list_html, idx = _render_list(lines, idx)
            blocks.append(list_html)
            continue

        para_buf.append(stripped)
        idx += 1

    flush_para()
    return "\n".join(blocks)


def _format_citation_snippet(snippet: str, limit: int = 340) -> str:
    lines: list[str] = []
    for raw in _CONTROL_RE.sub("", snippet or "").splitlines():
        s = raw.strip()
        if not s or _TABLE_SEP_RE.match(s):
            continue
        if "|" in s:
            cells = [c for c in _split_table_row(s) if c]
            s = " · ".join(cells)
        if s.startswith("##"):
            s = s.lstrip("#").strip()
        if s:
            lines.append(s)
    combined = re.sub(r"\s+", " ", " ".join(lines)).strip()
    return _truncate_words(combined, limit)


def _render_html_pdf(*, html_body: str, title: str) -> bytes:
    doc_html = f"<!DOCTYPE html><html><head><meta charset='utf-8'></head><body>{html_body}</body></html>"
    story = pymupdf.Story(html=doc_html, user_css=_PDF_CSS)
    buf = io.BytesIO()
    writer = pymupdf.DocumentWriter(buf)
    mediabox = pymupdf.paper_rect("letter")
    # Leave bottom space (54pt) for page number & brief title footer.
    content_rect = pymupdf.Rect(44, 42, mediabox.width - 44, mediabox.height - 54)
    story.write(writer, lambda _idx, _filled: (mediabox, content_rect, pymupdf.Identity))
    writer.close()

    pdf_doc = pymupdf.open(stream=buf.getvalue(), filetype="pdf")
    clean_title = _truncate_words(title, 70) or "Recto Export"
    footer_title = clean_title.encode("latin-1", "replace").decode("latin-1") if not clean_title.endswith("…") else (clean_title[:-1] + "...").encode("ascii", "ignore").decode("ascii")
    pdf_doc.set_metadata({"title": clean_title, "creator": "Recto"})
    total = len(pdf_doc)
    for page_idx, page in enumerate(pdf_doc, start=1):
        y_line = page.rect.height - 36
        y_text = page.rect.height - 24
        page.draw_line(
            pymupdf.Point(44, y_line),
            pymupdf.Point(page.rect.width - 44, y_line),
            color=(0.82, 0.80, 0.73),
            width=0.6,
        )
        page.insert_text(
            pymupdf.Point(44, y_text),
            f"Recto - {footer_title}" if footer_title else "Recto Export",
            fontsize=8,
            color=(0.33, 0.32, 0.29),
        )
        page_label = f"Page {page_idx} of {total}"
        label_width = pymupdf.get_text_length(page_label, fontsize=8)
        page.insert_text(
            pymupdf.Point(page.rect.width - 44 - label_width, y_text),
            page_label,
            fontsize=8,
            color=(0.33, 0.32, 0.29),
        )
    out = pdf_doc.tobytes(deflate=True)
    pdf_doc.close()
    return out


def build_chat_pdf(
    *,
    title: str,
    document_names: list[str],
    messages: list[dict],
) -> bytes:
    """Build a structured, Unicode-capable report PDF for a Recto conversation."""
    turns_q = [m for m in messages if str(m.get("role") or "").lower() == "user"]
    turns_a = [m for m in messages if str(m.get("role") or "").lower() != "user"]
    all_pages: list[int] = []
    for m in turns_a:
        for cite in m.get("citations") or []:
            page = cite.get("page_start")
            if isinstance(page, int):
                all_pages.append(page)

    resolved_title = _resolve_chat_title(title, [str(m.get("content") or "") for m in turns_q])
    docs_label = ", ".join(document_names) if document_names else "General / Unlinked"
    exported_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    pages_summary = _format_page_ranges(all_pages)

    parts: list[str] = [
        '<p class="kicker">RECTO · CONVERSATION BRIEF</p>',
        f'<h1 class="doc-title">{html.escape(resolved_title)}</h1>',
        f'<p class="doc-meta">Documents: {html.escape(docs_label)}  |  Exported: {exported_at}</p>',
        '<div class="rule-strong"></div>',
        '<p class="section-label">CONVERSATION SUMMARY</p>',
        '<table class="overview"><tbody>',
        (
            f'<tr><td class="lbl">Questions Asked</td><td class="val">{len(turns_q)}</td>'
            f'<td class="lbl">Assistant Replies</td><td class="val">{len(turns_a)}</td></tr>'
        ),
        (
            f'<tr><td class="lbl">Documents</td><td class="val">{html.escape(docs_label)}</td>'
            f'<td class="lbl">Cited Pages</td><td class="val">{html.escape(pages_summary)}</td></tr>'
        ),
        '</tbody></table>',
    ]

    highlights = [
        (i + 1, _clean(m.get("headline") or ""), _strip_leading_headline(_clean(m.get("content") or "")))
        for i, m in enumerate(turns_a)
    ]
    if highlights:
        parts.append('<div class="highlight-list">')
        for idx, headline, body in highlights:
            summary_line = headline or _truncate_words(body.splitlines()[0] if body else "", 95)
            if summary_line:
                parts.append(f'<p class="highlight-item">{idx}. {html.escape(summary_line)}</p>')
        parts.append("</div>")

    parts.extend([
        '<div class="rule-soft"></div>',
        '<p class="section-label">TRANSCRIPT &amp; EVIDENCE</p>',
    ])

    for msg in messages:
        role = str(msg.get("role") or "user").lower()
        content = _clean(msg.get("content") or "")
        if role == "user":
            parts.append(f'<div class="q-block">QUESTION: {html.escape(content)}</div>')
            continue

        headline = _clean(msg.get("headline") or "")
        if headline:
            parts.append(f'<div class="ans-headline">{html.escape(headline)}</div>')

        body_md = _strip_leading_headline(content)
        if body_md:
            parts.append(_markdown_to_html(body_md))

        grounding = msg.get("grounding") or {}
        usage = msg.get("usage") or {}
        meta_bits: list[str] = []
        components = grounding.get("components") or []
        if components and len(components) > 1:
            sup_parts = sum(1 for comp in components if comp.get("status") == "supported")
            meta_bits.append(f"Parts: {sup_parts}/{len(components)} supported")
        elif grounding.get("answer_status") and grounding.get("answer_status") != "supported":
            meta_bits.append(f"Status: {str(grounding['answer_status']).replace('_', ' ')}")
        if grounding.get("total"):
            meta_bits.append(f"Grounded: {grounding.get('supported', 0)}/{grounding['total']} claims")
        if usage.get("model"):
            meta_bits.append(f"Model: {usage['model']}")
        if usage.get("latency_ms"):
            meta_bits.append(f"Latency: {usage['latency_ms']}ms")
        if meta_bits:
            parts.append(f'<p class="reply-meta">{html.escape("  |  ".join(meta_bits))}</p>')

        citations = msg.get("citations") or []
        if citations:
            parts.append('<p class="kicker">SOURCES CITED</p>')
            for cite in citations:
                n = cite.get("n", "")
                page = cite.get("page_start", "")
                doc_name = _clean(cite.get("document_name") or "")
                snippet = _format_citation_snippet(str(cite.get("snippet") or ""))
                head = f"[{n}] {doc_name + ' · ' if doc_name else ''}p.{page}"
                parts.append(
                    '<table class="source-card"><tr><td>'
                    f'<p class="source-head">{html.escape(head)}</p>'
                    f'<p class="source-snippet">{html.escape(snippet)}</p>'
                    "</td></tr></table>"
                )

        parts.append('<div class="rule-soft"></div>')

    return _render_html_pdf(html_body="\n".join(parts), title=resolved_title)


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


_COMPARE_STATUS_LABELS = {
    "contradiction": "CONTRADICTION",
    "aligned": "ALIGNED",
    "unique_a": "ONLY IN A",
    "unique_b": "ONLY IN B",
}


def _compare_status_label(status: object) -> str:
    return _COMPARE_STATUS_LABELS.get(str(status or "").strip().lower(), "FINDING")


def _compare_sources(item: dict, name_a: str, name_b: str):
    for side, fallback, key in (("A", name_a, "source_a"), ("B", name_b, "source_b")):
        source = item.get(key) or {}
        quote = str(source.get("quote") or "").strip()
        if not quote:
            continue
        yield side, source, quote, str(source.get("document_name") or fallback)


def build_compare_markdown(
    *,
    doc_a: dict,
    doc_b: dict,
    topic: str,
    summary: str,
    counts: dict,
    comparisons: list[dict],
) -> str:
    """Format a cross-document comparison report as clean Markdown."""
    name_a = str(doc_a.get("name") or "Document A")
    name_b = str(doc_b.get("name") or "Document B")
    lines = [
        f"# Comparison: {name_a} vs {name_b}",
        "",
        f"_Focus: {(topic or '').strip() or 'Key terms, obligations and figures'}_",
        "",
        "## Summary",
        "",
        str(summary or "").strip(),
        "",
    ]
    if counts:
        lines.extend(
            [
                "## Findings",
                "",
                f"- Contradictions: {int(counts.get('contradiction') or 0)}",
                f"- Aligned: {int(counts.get('aligned') or 0)}",
                f"- Only in {name_a}: {int(counts.get('unique_a') or 0)}",
                f"- Only in {name_b}: {int(counts.get('unique_b') or 0)}",
                "",
            ]
        )
    if comparisons:
        lines.extend(["## Details", ""])
    for item in comparisons:
        label = _compare_status_label(item.get("status"))
        heading = str(item.get("topic") or "").strip() or "Finding"
        lines.extend([f"### {heading} — {label}", ""])
        explanation = str(item.get("explanation") or "").strip()
        if explanation:
            lines.extend([explanation, ""])
        for side, source, quote, doc_label in _compare_sources(item, name_a, name_b):
            page = source.get("page")
            where = f" (p.{page})" if page not in (None, "") else ""
            lines.append(f"- **{side} · {doc_label}{where}:** {quote}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def build_compare_pdf(
    *,
    doc_a: dict,
    doc_b: dict,
    topic: str,
    summary: str,
    counts: dict,
    comparisons: list[dict],
) -> bytes:
    """Build a printable, Unicode-capable PDF report from a comparison report."""
    exported_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    name_a = _clean(str(doc_a.get("name") or "Document A"))
    name_b = _clean(str(doc_b.get("name") or "Document B"))
    focus = _clean(str(topic or "").strip() or "Key terms, obligations and figures")
    parts: list[str] = [
        '<p class="kicker">RECTO · DOCUMENT COMPARISON</p>',
        f'<h1 class="doc-title">{html.escape(name_a)} vs {html.escape(name_b)}</h1>',
        f'<p class="doc-meta">Focus: {html.escape(focus)}  |  Exported: {exported_at}</p>',
        '<div class="rule-strong"></div>',
        '<p class="section-label">SUMMARY</p>',
        _markdown_to_html(str(summary or "")),
    ]
    if counts:
        parts.append('<p class="section-label">FINDINGS</p>')
        parts.append(
            '<table class="overview"><tbody><tr>'
            f'<td class="lbl">Contradictions</td><td class="val">{int(counts.get("contradiction") or 0)}</td>'
            f'<td class="lbl">Aligned</td><td class="val">{int(counts.get("aligned") or 0)}</td>'
            "</tr><tr>"
            f'<td class="lbl">Only in A</td><td class="val">{int(counts.get("unique_a") or 0)}</td>'
            f'<td class="lbl">Only in B</td><td class="val">{int(counts.get("unique_b") or 0)}</td>'
            "</tr></tbody></table>"
        )
    for idx, item in enumerate(comparisons, start=1):
        label = _compare_status_label(item.get("status"))
        heading = _clean(str(item.get("topic") or "").strip() or f"Finding {idx}")
        parts.append(f'<p class="section-label">FINDING {idx} · {html.escape(label)}</p>')
        parts.append(f'<div class="ans-headline">{html.escape(heading)}</div>')
        explanation = str(item.get("explanation") or "").strip()
        if explanation:
            parts.append(_markdown_to_html(explanation))
        for side, source, quote, doc_label in _compare_sources(item, name_a, name_b):
            page = source.get("page")
            head = f"{side} · {doc_label}" + (f" · p.{page}" if page not in (None, "") else "")
            parts.append(
                '<table class="source-card"><tr><td>'
                f'<p class="source-head">{html.escape(head)}</p>'
                f'<p class="source-snippet">{html.escape(_format_citation_snippet(quote))}</p>'
                "</td></tr></table>"
            )
    return _render_html_pdf(html_body="\n".join(parts), title=f"Comparison: {name_a} vs {name_b}")


def build_summary_pdf(*, document_name: str, model: str, result: dict) -> bytes:
    """Build a printable, Unicode-capable PDF report from a structured Summary result."""
    exported_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    parts: list[str] = [
        '<p class="kicker">RECTO · DOCUMENT SUMMARY</p>',
        f'<h1 class="doc-title">{html.escape(_clean(document_name) or "Document Summary")}</h1>',
        f'<p class="doc-meta">Model: {html.escape(_clean(model))}  |  Exported: {exported_at}</p>',
        '<div class="rule-strong"></div>',
        '<p class="section-label">TL;DR</p>',
        _markdown_to_html(str(result.get("tldr") or "")),
    ]

    key_points = result.get("key_points") or []
    if key_points:
        parts.append('<p class="section-label">KEY POINTS</p><ul>')
        for kp in key_points:
            pages = ", ".join(f"p.{p}" for p in (kp.get("pages") or []))
            badge = f'<span class="page-chip">{html.escape(pages)}</span>' if pages else ""
            parts.append(f"<li>{badge}{_inline_md(str(kp.get('text') or ''))}</li>")
        parts.append("</ul>")

    action_items = result.get("action_items") or []
    if action_items:
        parts.append('<p class="section-label">ACTION ITEMS</p><ul>')
        for ai in action_items:
            extras = []
            if ai.get("owner"):
                extras.append(f"Owner: {ai['owner']}")
            if ai.get("due"):
                extras.append(f"Due: {ai['due']}")
            if ai.get("pages"):
                extras.append(", ".join(f"p.{p}" for p in ai["pages"]))
            suffix = f" ({' · '.join(extras)})" if extras else ""
            parts.append(f"<li>☐ {_inline_md(str(ai.get('text') or '') + suffix)}</li>")
        parts.append("</ul>")

    return _render_html_pdf(html_body="\n".join(parts), title=f"Summary: {document_name}")
