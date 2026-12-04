from __future__ import annotations

import re

# Legacy 8-bit Indic font names whose ASCII codepoints represent Devanagari glyphs.
_LEGACY_HINDI_FONT_RE = re.compile(
    r"\b(?:kruti\s*dev|devlys|chanakya|shusha|kundli|kiran|agra|aps[-_\s]*dv)\b",
    re.IGNORECASE,
)
_SYMBOLIC_FONT_RE = re.compile(
    r"\b(?:wingdings|webdings|symbol|marlett|zapf\s*dingbats)\b",
    re.IGNORECASE,
)

# Symbolic PUA glyphs emitted by Wingdings/Symbol fonts.
_PUA_REPLACEMENTS: dict[str, str] = {
    "\uf0e0": " -> ",
    "\uf0e8": " -> ",
    "\uf0ae": " -> ",
    "\uf0de": " => ",
    "\uf0b7": "• ",
    "\uf0a7": "• ",
    "\uf076": "• ",
    "\uf0d8": "> ",
    "\uf0fc": "✓ ",
    "\uf0fe": "☑ ",
}

# Standard Kruti Dev -> Devanagari Unicode ordered replacement table.
# Word/LibreOffice smart-quote substitution converts straight quotes in Kruti Dev
# text into curly quotes (“ ” ‘ ’), so we normalize those back before mapping.
_KRUTI_SUBS: tuple[tuple[str, str], ...] = (
    # Punctuation / special symbols
    ("ñ", "ज्ञ"),
    ("Ñ", "ज्ञ"),
    ("Q+Z", "फ़्"),
    ("QZ+", "फ़्"),
    ("¼", "("),
    ("½", ")"),
    ("¿", "?"),
    ("¾", "="),
    (")", "द्ध"),
    ("À", "र्"),
    ("Á", "ह"),
    ("Â", "ह्"),
    ("Ã", "हृ"),
    ("Ä", "ह्न"),
    ("Å", "ह्ण"),
    ("Æ", "ह्म"),
    ("Ç", "ह्य"),
    ("È", "ह्ल"),
    ("É", "ह्व"),
    ("Ê", "द्य"),
    ("Ë", "द्द"),
    ("Ì", "द्ध"),
    ("Í", "द्भ"),
    ("Î", "द्म"),
    ("Ï", "द्व"),
    ("Ð", "द्र"),
    ("Ñ", "ज्ञ"),
    ("Ò", "ध्र"),
    ("Ó", "प्र"),
    ("Ô", "त्र"),
    ("Õ", "क्ष"),
    ("Ö", "श्र"),
    ("×", "×"),
    ("Ø", "क्र"),
    ("Ù", "क्त्"),
    ("Ú", "क्त"),
    ("Û", "ख्र"),
    ("Ü", "ग्र"),
    ("Ý", "घ्र"),
    ("Þ", "ङ्क"),
    ("ß", "ङ्ग"),
    ("à", "च्र"),
    ("á", "ज्र"),
    ("â", "झ्र"),
    ("ã", "ञ्"),
    ("ä", "ट्ट"),
    ("å", "ट्ठ"),
    ("æ", "ड्ड"),
    ("ç", "ड्ढ"),
    ("è", "ण"),
    ("é", "त्त्"),
    ("ê", "त्र"),
    ("ë", "थ्र"),
    ("ì", "द्र"),
    ("í", "ध्र"),
    ("î", "न्र"),
    ("ï", "प्र"),
    ("ð", "फ्र"),
    ("ñ", "ब्र"),
    ("ò", "भ्र"),
    ("ó", "म्र"),
    ("ô", "य्र"),
    ("õ", "र"),
    ("ö", "ल्र"),
    ("÷", "व्र"),
    ("ø", "श्र"),
    ("ù", "ष्र"),
    ("ú", "स्र"),
    ("û", "ह्र"),
    ("ü", "क्"),
    ("ý", "ख्"),
    ("þ", "ग्"),
    ("ÿ", "घ्"),
    ("—", "कृ"),
    ("---", "..."),
    ("Øz", "क्र"),
    ("z", "\u094d\u0930"),
    # Multi-character Kruti Dev sequences (longest first)
    ("d+", "क़"),
    ("[k+", "ख़"),
    ("x+", "ग़"),
    ("t+", "ज़"),
    ("M+", "ड़"),
    ("<+", "ढ़"),
    ("Q+", "फ़"),
    (";+", "य़"),
    ("j+", "ऱ"),
    ("u+", "ऩ"),
    ("Ùk", "त्"),
    ("Ù", "त्त्"),
    ("nz", "द्र"),
    ("n~z", "द्र"),
    ("'", "श्"),
    ("vkW", "ऑ"),
    ("vkS", "औ"),
    ("vks", "ओ"),
    ("vk", "आ"),
    ("v", "अ"),
    ("bZ", "ई"),
    ("b", "इ"),
    ("mQ", "ऊ"),
    ("Å", "ऊ"),
    ("m", "उ"),
    (",s", "ऐ"),
    (",", "ए"),
    ("_", "ऋ"),
    ("`", "ृ"),
    ("a", "ं"),
    ("¡", "ँ"),
    ("%", "ः"),
    ("~", "्"),
    # Consonants (full & half forms; full forms with 'k' trailing maatras resolve cleanly later)
    ("D", "क्"),
    ("d", "क"),
    ("[k", "ख"),
    ("[", "ख्"),
    ("X", "ग्"),
    ("x", "ग"),
    ("?k", "घ"),
    ("?", "घ्"),
    ("M", "ङ"),
    ("P", "च्"),
    ("p", "च"),
    ("N", "छ"),
    ("T", "ज्"),
    ("t", "ज"),
    (">", "झ"),
    ("÷", "ञ्"),
    ("V", "ट"),
    ("B", "ठ"),
    ("M", "ड"),
    ("<", "ढ"),
    (".k", "ण"),
    (".", "ण्"),
    ("R", "त्"),
    ("r", "त"),
    ("Fk", "थ"),
    ("F", "थ्"),
    ("n", "द"),
    ("/k", "ध"),
    ("/", "ध्"),
    ("U", "न्"),
    ("u", "न"),
    ("I", "प्"),
    ("i", "प"),
    ("Q", "फ"),
    ("¶", "फ्"),
    ("C", "ब्"),
    ("c", "ब"),
    ("Hk", "भ"),
    ("H", "भ्"),
    ("E", "म्"),
    ("e", "म"),
    (";", "य"),
    ("j", "र"),
    ("Y", "ल्"),
    ("y", "ल"),
    ("O", "व्"),
    ("o", "व"),
    ("'k", "श"),
    ("'", "श्"),
    ("\"k", "ष"),
    ("\"", "ष्"),
    ("L", "स्"),
    ("l", "स"),
    ("g", "ह"),
    ("{k", "क्ष"),
    ("{", "क्ष्"),
    ("=", "त्र"),
    ("«", "त्र्"),
    ("K", "ज्ञ"),
    ("J", "श्र"),
    # Vowels & modifiers
    ("kW", "ॉ"),
    ("kS", "ौ"),
    ("ks", "ो"),
    ("k", "ा"),
    ("S", "ै"),
    ("s", "े"),
    ("h", "ी"),
    ("q", "ु"),
    ("w", "ू"),
    ("f", "ि"),
    ("Z", "र्"),
    ("&", "-"),
    ("@", "/"),
    ("]", ","),
    ("}", "।"),
    ("A", "।"),
)


def is_legacy_hindi_font(font_name: str | None) -> bool:
    return bool(font_name and _LEGACY_HINDI_FONT_RE.search(font_name))


def is_symbolic_font(font_name: str | None) -> bool:
    return bool(font_name and _SYMBOLIC_FONT_RE.search(font_name))


def clean_unicode_pua(text: str) -> str:
    """Replace symbolic PUA glyphs cleanly and drop unmapped PUA codepoints."""
    out = text
    for ch, rep in _PUA_REPLACEMENTS.items():
        if ch in out:
            out = out.replace(ch, rep)
    return "".join(ch for ch in out if not ("\ue000" <= ch <= "\uf8ff"))


def clean_symbolic_run(text: str) -> str:
    """Turn Wingdings/Symbol glyph runs into clean arrows/bullets or empty string."""
    cleaned = clean_unicode_pua(text).strip()
    if not cleaned:
        return ""
    if any(sym in cleaned for sym in ("->", "=>", "•", "✓", "☑")):
        return cleaned
    return ""


def kruti_to_unicode(text: str) -> str:
    """Convert Kruti Dev / DevLys ASCII-mapped Hindi text into Unicode Devanagari."""
    if not text or not text.strip():
        return text
    # Leave pure numerals / whitespace untouched so slide numbers don't shift.
    if re.fullmatch(r"[\s\d.:/(),-]+", text):
        return text

    # Normalize Word/LibreOffice smart-quotes back to ASCII Kruti Dev codepoints:
    # left quotes / `'k` sequences represent 'श'/'श्', while other `”`/`’` represent 'ष्' unless followed by 'k' ('श').
    s = (
        text.replace("“", "'")
        .replace("‘", "'")
        .replace("”k", "'k")
        .replace("’k", "'k")
        .replace("”;d", "';d")
        .replace("’;d", "';d")
        .replace("”", '"')
        .replace("’", '"')
        .replace("\u00a0", " ")
    )
    # Remove legacy half+aa combinations that appear at sentence start or inside words.
    s = re.sub(r"([a-zA-Z\"'\[{/H?\.EULICYVPTRDF])k", r"\1k", s)

    # Apply replacements using single-pass left-to-right longest-match scan so output
    # Devanagari/punctuation never gets re-matched by later entries.
    tokens = sorted(_KRUTI_SUBS, key=lambda kv: len(kv[0]), reverse=True)
    result: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        matched = False
        for src, dst in tokens:
            if s.startswith(src, i):
                result.append(dst)
                i += len(src)
                matched = True
                break
        if not matched:
            result.append(s[i])
            i += 1
    out = "".join(result)

    # Resolve half-consonant + 'ा'/matra/anusvara (e.g. 'Ek' -> 'म', AutoCorrect 'Lq' -> 'सु', 'Ekk' -> 'मा').
    out = re.sub(r"([\u0915-\u0939\u0958-\u095f])\u094d\u093e", r"\1", out)
    out = re.sub(r"([\u0915-\u0939\u0958-\u095f])\u094d([\u093f-\u094c\u0902])", r"\1\2", out)
    # Move pre-base short-i matra ('ि') across consonant cluster to after the consonant.
    out = re.sub(
        r"\u093f((?:[\u0915-\u0939\u0958-\u095f]\u094d)*[\u0915-\u0939\u0958-\u095f])",
        "\\1\u093f",
        out,
    )
    # Move post-consonant reph ('र्' = \u0930\u094d at right) before preceding syllable consonant.
    out = re.sub(
        r"([\u0915-\u0939\u0958-\u095f][\u093e-\u094d\u0902]*)\u0930\u094d",
        lambda m: "\u0930\u094d" + m.group(1),
        out,
    )
    # Handle case where anusvara/matra preceded 'Z' -> 'र्'.
    out = out.replace("र्\u0902", "\u0902र्")
    # Fix AutoCorrect 'La'+'k' -> 'स'+'ं'+'ा' ordering edge case ('ंा' never exists legally).
    out = re.sub(r"([\u0915-\u0939\u0958-\u095f])\u0902\u093e", "\\1\u0902", out)
    # Clean standalone trailing halant artifacts before punctuation/space? Keep genuine ones, fix doubles.
    out = re.sub(r"\u094d{2,}", "\u094d", out)
    return out


def _normalize_breaks(text: str, *, single_line: bool = False) -> str:
    cleaned = (
        text.replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\x0b", " " if single_line else "\n")
    )
    if single_line:
        return " ".join(cleaned.split())
    lines = [" ".join(line.split()) for line in cleaned.split("\n")]
    return "\n".join(line for line in lines if line).strip()


def _convert_run(raw: str, font_name: str | None) -> str:
    if not raw:
        return ""
    if is_legacy_hindi_font(font_name):
        return kruti_to_unicode(raw)
    if is_symbolic_font(font_name):
        return clean_symbolic_run(raw)
    return clean_unicode_pua(raw)


def extract_pptx_paragraph_text(paragraph, *, single_line: bool = False) -> str:
    """Extract a PPTX paragraph preserving <a:br/> line breaks and fixing legacy font runs."""
    runs = list(getattr(paragraph, "runs", []) or [])
    p_el = getattr(paragraph, "_p", None)
    if p_el is None and not runs:
        return _normalize_breaks(clean_unicode_pua(paragraph.text or ""), single_line=single_line)

    parts: list[str] = []
    if p_el is not None:
        run_by_el = {r._r: r for r in runs}
        for child in p_el:
            tag = child.tag
            if tag.endswith("}br"):
                parts.append("\n")
            elif tag.endswith("}r"):
                run = run_by_el.get(child)
                raw = (run.text if run is not None else "") or ""
                font_name = getattr(getattr(run, "font", None), "name", None) if run is not None else None
                converted = _convert_run(raw, font_name)
                if converted:
                    parts.append(converted)
            elif tag.endswith("}fld"):
                fld_txt = "".join(t.text or "" for t in child.iter() if t.tag.endswith("}t"))
                if fld_txt:
                    parts.append(clean_unicode_pua(fld_txt))
    else:
        for run in runs:
            converted = _convert_run(run.text or "", getattr(getattr(run, "font", None), "name", None))
            if converted:
                parts.append(converted)

    return _normalize_breaks("".join(parts), single_line=single_line)


def extract_pptx_text_frame(text_frame, *, single_line: bool = False) -> str:
    """Extract all paragraphs from a PPTX text frame with legacy font cleanup."""
    lines = [
        extract_pptx_paragraph_text(p, single_line=single_line)
        for p in text_frame.paragraphs
    ]
    non_empty = [line for line in lines if line]
    if single_line:
        return " ".join(non_empty)
    return "\n".join(non_empty)


def extract_pdf_page_text(page) -> str:
    """Extract text from a PyMuPDF page, fixing legacy Indic/symbolic fonts when present."""
    has_legacy = False
    try:
        for font_entry in page.get_fonts(full=False):
            font_name = font_entry[3] if len(font_entry) > 3 else ""
            if is_legacy_hindi_font(font_name) or is_symbolic_font(font_name):
                has_legacy = True
                break
    except Exception:
        has_legacy = False

    if not has_legacy:
        return clean_unicode_pua(page.get_text("text"))

    block_texts: list[str] = []
    try:
        page_dict = page.get_text("dict")
    except Exception:
        return clean_unicode_pua(page.get_text("text"))

    for block in page_dict.get("blocks", []):
        if block.get("type") != 0:
            continue
        line_texts: list[str] = []
        for line in block.get("lines", []):
            span_parts: list[str] = []
            for span in line.get("spans", []):
                txt = span.get("text") or ""
                if not txt:
                    continue
                fn = span.get("font") or ""
                if is_legacy_hindi_font(fn):
                    span_parts.append(kruti_to_unicode(txt))
                elif is_symbolic_font(fn):
                    sym = clean_symbolic_run(txt)
                    if sym:
                        span_parts.append(sym)
                else:
                    span_parts.append(clean_unicode_pua(txt))
            joined = "".join(span_parts).strip()
            if joined:
                line_texts.append(joined)
        if line_texts:
            block_texts.append("\n".join(line_texts))
    return "\n\n".join(block_texts)


def clean_tesseract_tsv(tsv_text: str) -> str:
    """Filter low-confidence OCR garbage from Tesseract TSV output while preserving clean words."""
    import csv
    import io

    if not tsv_text.strip():
        return ""
    rows_by_line: dict[tuple[int, int, int], list[tuple[int, str]]] = {}
    reader = csv.DictReader(io.StringIO(tsv_text), delimiter="\t", quoting=csv.QUOTE_NONE)
    for row in reader:
        raw_txt = clean_unicode_pua((row.get("text") or "").strip())
        if not raw_txt:
            continue
        try:
            conf = float(row.get("conf", -1))
            key = (
                int(row.get("block_num", 0)),
                int(row.get("par_num", 0)),
                int(row.get("line_num", 0)),
            )
            word_num = int(row.get("word_num", 0))
        except (TypeError, ValueError):
            continue

        # Accept confident OCR words, plus legible 4+ char ASCII words at moderate confidence.
        is_ascii_word = bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.,:;()/%+-]*", raw_txt))
        is_alnum = any(ch.isalnum() for ch in raw_txt)
        if conf >= 55 or (conf >= 42 and is_ascii_word and len(raw_txt) >= 4):
            if not is_alnum and raw_txt not in {"+", "-", "=", "->", "=>", "&", "/"}:
                continue
            rows_by_line.setdefault(key, []).append((word_num, raw_txt))

    lines_out: list[str] = []
    for key in sorted(rows_by_line):
        words = [w for _, w in sorted(rows_by_line[key])]
        line = " ".join(words).strip()
        # Drop stray single-character/noise fragments (e.g. "e", "=") unless meaningful digit.
        if len(line) <= 2 and not line.isdigit():
            continue
        if any(ch.isalnum() for ch in line):
            lines_out.append(line)
    return "\n".join(lines_out)

