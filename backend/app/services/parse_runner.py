"""Child-process entry point for parsing one document.

Parsing runs in its own process so the worker can kill it at a deadline. A
hostile file cannot pin the worker's event loop or its memory, and a timeout is
a real kill rather than a cancelled coroutine that keeps burning CPU.

Invoked as: python -m app.services.parse_runner <path> <mime> <out.json>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from app.services.ingest import parse_document, parse_pdf
from app.services.sandbox import DocumentRejected


def _page_payload(page) -> dict:
    return {
        "page_no": page.page_no,
        "text": page.text,
        "width": page.width,
        "height": page.height,
        "words": page.words,
        "is_scanned": page.is_scanned,
        "ocr_applied": page.ocr_applied,
        "ocr_failed": page.ocr_failed,
    }


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print("usage: parse_runner <path> <mime> <out.json>", file=sys.stderr)
        return 2
    source, mime_type, out_path = argv[1], argv[2], argv[3]
    try:
        pages = (
            parse_pdf(source)
            if mime_type == "application/pdf"
            else parse_document(source, mime_type)
        )
    except DocumentRejected as exc:
        Path(out_path).write_text(
            json.dumps({"error": {"code": exc.code, "message": exc.message}})
        )
        return 3
    Path(out_path).write_text(
        json.dumps({"pages": [_page_payload(page) for page in pages]}, ensure_ascii=False)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
